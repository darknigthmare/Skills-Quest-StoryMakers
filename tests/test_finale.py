"""Finales, preuves de pratique, palette de rythme et accès aux missions."""
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers"
sys.path.insert(0, str(SKILL / "scripts"))
import finale


class Trajectoires(unittest.TestCase):
    def setUp(self):
        self.d = finale.lire()

    def test_tout_le_catalogue_est_couvert(self):
        ids = [f"Q{n:03}" for n in range(1, 101)]
        r = finale.missions(self.d, ids)
        self.assertEqual([x["mission"] for x in r["courbe"]], ids)
        self.assertEqual(r["courbe"][90]["titre"], "Les ailes de sel")
        self.assertGreaterEqual(len(finale.bibliotheque(self.d)), 64)

    def test_ordre_et_repetitions_preserves(self):
        r = finale.missions(self.d, ["Q091", "Q091", "Q011"])
        self.assertEqual(r["courbe"][2]["emotion"], "émerveillement")
        self.assertEqual(r["alertes"][0]["position"], 2)

    def test_trois_signaux_de_monotonie(self):
        r = finale.analyser(self.d, ["suspense", "suspense", "horreur"])
        self.assertEqual([x["position"] for x in r["alertes"]], [2, 3, 3])
        self.assertFalse(finale.analyser(self.d, ["suspense", "réconfort", "horreur"])["alertes"])

    def test_composition_contrainte(self):
        cible = [2, 4, 1, 5, 2]
        r = finale.composer(self.d, 5, cible, "curiosité", ["horreur"])
        self.assertEqual(r["cout"], 0)
        self.assertEqual([x["intensite"] for x in r["courbe"]], cible)
        suite = [x["emotion"] for x in r["courbe"]]
        self.assertEqual(suite[0], "curiosité")
        self.assertNotIn("horreur", suite)
        self.assertEqual(len(set(suite)), 5)

    def test_contraintes_impossibles(self):
        for kwargs in ({"taille": 13}, {"cible": [True] * 5}, {"debut": "humour", "interdites": ["humour"]},
                       {"interdites": list(self.d["palette"])}, {"cible": [1]}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                finale.composer(self.d, **kwargs)

    def test_identifiants_invalides(self):
        with self.assertRaises(ValueError):
            finale.missions(self.d, ["Qxxx"])
        with self.assertRaises(ValueError):
            finale.analyser(self.d, ["émotion à explorer"])
        self.d["palette"]["joie"]["intensite"] = True
        with self.assertRaises(ValueError):
            finale.bibliotheque(self.d)


class DernierVirage(unittest.TestCase):
    debut = ["arrimer", "deriver"]

    def setUp(self):
        self.d = finale.lire()

    def test_joueur_presse(self):
        fin = finale.jouer(self.d, "direct", self.debut + ["alleger", "hisser"])
        self.assertEqual(fin["fin"], "crête")
        self.assertEqual(fin["pratiques"]["appui"], ["cour", "dune"])
        self.assertEqual(fin["faits"], [])

    def test_pratique_manquante_signalee(self):
        r = finale.jouer(self.d, "direct", [], ["lagune"])
        self.assertEqual(r["bloques"]["arrimer"]["gestes"], ["arrimage"])
        self.assertEqual(r["acquis"], ["appui"])

    def test_interdire_de_compter_deux_fois_la_meme_lecon(self):
        self.d["profils"]["direct"].append("lagune")
        with self.assertRaises(ValueError):
            finale.valider(self.d)

    def test_aucun_acquis_en_un_essai(self):
        self.d["maitrise"]["appui"] = 1
        with self.assertRaises(ValueError):
            finale.valider(self.d)

    def test_alliance_rompue(self):
        geste = self.debut + ["remorquer", "galerie"]
        self.assertEqual(finale.jouer(self.d, "allie", geste)["fin"], "galerie")
        self.assertEqual(finale.jouer(self.d, "brouille", self.debut)["bloques"]["remorquer"]["faits"],
                         ["alliance"])
        with self.assertRaises(ValueError):
            finale.jouer(self.d, "brouille", geste)

    def test_prisme_deux_usages(self):
        a = finale.jouer(self.d, "explorateur", self.debut + ["alleger", "refleter"])
        b = finale.jouer(self.d, "complet", self.debut + ["remorquer", "baliser"])
        self.assertEqual((a["fin"], b["fin"]), ("deux feux", "feu mobile"))
        self.assertNotIn("prisme", a["faits"])
        self.assertNotIn("prisme", b["faits"])

    def test_erreur_reparable_et_trace(self):
        r = finale.jouer(self.d, "direct", self.debut + ["virer", "securiser", "guider"])
        self.assertEqual(r["fin"], "miroirs")
        self.assertTrue(r["etapes"][2]["revers"])
        self.assertIn("opaque", r["faits"])

    def test_aucune_action_apres_la_fin(self):
        with self.assertRaises(ValueError):
            finale.jouer(self.d, "direct", self.debut + ["alleger", "hisser", "arrimer"])

    def test_rejouer_les_chemins_de_preuve(self):
        r = finale.audit(self.d)
        self.assertTrue(r["valide"])
        self.assertEqual(len(r["profils"]["complet"]["fins"]), 5)
        for profil, donnees in r["profils"].items():
            self.assertEqual(set(r["sans_facultatif"][profil]), {"crête", "miroirs"})
            for fin, chemin in donnees["fins"].items():
                self.assertEqual(finale.jouer(self.d, profil, chemin)["fin"], fin)

    def test_effet_mesurable_du_retrait(self):
        pertes = {(x["profil"], x["lecon"]): x for x in finale.audit(self.d)["retraits"]}
        self.assertEqual(pertes["complet", "prisme"]["perdu"], ["deux feux", "feu mobile"])
        self.assertEqual(pertes["brouille", "rupture"]["ouvert"], ["galerie"])

    def test_option_rendue_indispensable_par_erreur(self):
        self.d["scenes"]["depart"]["actions"][0]["si"] = ["alliance"]
        r = finale.audit(self.d)
        self.assertFalse(r["valide"])
        self.assertIn("sans passeur", {x["mode"] for x in r["anomalies"]})

    def test_impasse_cyclique(self):
        self.d["scenes"]["balancement"]["actions"][0]["vers"] = "brouillard"
        r = finale.audit(self.d)
        self.assertFalse(r["valide"])
        self.assertEqual(r["profils"]["direct"]["revers_sans_suite"], [self.debut + ["virer"]])

    def test_revers_sans_geste_de_rattrapage(self):
        self.d["scenes"]["croisement"]["actions"][2]["vers"] = "secours"
        r = finale.audit(self.d)
        self.assertFalse(r["valide"])
        self.assertIn("brouillard/securiser", r["gestes_inaccessibles"])
        self.assertTrue(r["profils"]["direct"]["revers_sans_suite"])

    def test_geste_prepare_jamais_rendu_utile(self):
        self.d["maitrise"]["plonger"] = 2
        for lecon in ("cour", "dune"):
            self.d["lecons"][lecon]["gestes"].append("plonger")
        r = finale.audit(self.d)
        self.assertFalse(r["valide"])
        self.assertIn("plonger", r["maitrises_ignorees"])

    def test_limite_explicite(self):
        with self.assertRaisesRegex(ValueError, "trop d’états"):
            finale.audit(self.d, limite=3)


if __name__ == "__main__":
    unittest.main()
