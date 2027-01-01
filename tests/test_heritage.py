"""Campagnes rivales, témoignages situés et effets actifs à l'expédition suivante."""
import json
from pathlib import Path
import sys
import unittest

S = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers"
sys.path.insert(0, str(S / "scripts"))
from factions import ASSETS, Region, lire, reprendre
from heritage import archive, epilogue, expedition, recompenses, saison
from parcours import audit


class Politique(unittest.TestCase):
    def setUp(self):
        self.p = lire(ASSETS / "factions.json")

    def test_sans_joueur_les_factions_avancent(self):
        r = Region(self.p)
        r.attendre()
        self.assertIn("panne", r.monde.faits)
        self.assertEqual(r.chefs, {"quais": "Maud", "serres": "Rami"})
        self.assertIn("trace_commune", r.monde.faits)
        self.assertNotIn("peage", r.monde.faits)
        self.assertIn("peage", r.monde.memoires["Lise"])

    def test_treuil_unique_et_repli(self):
        r = Region(self.p)
        r.attendre(1)
        self.assertEqual([x["issue"] for x in r.registre], ["engagé", "devancé", "engagé"])
        self.assertIn("benne", r.monde.faits)
        self.assertIn("greffons", r.monde.faits)
        self.assertNotIn("arbres", r.monde.faits)
        self.assertEqual(r.reserves["serres"]["equipes"], 2)

    def test_priorite_depend_du_dirigeant(self):
        self.p["factions"]["serres"]["chef"] = "Rami"
        r = Region(self.p)
        r.attendre(1)
        self.assertIn("arbres", r.monde.faits)
        self.assertNotIn("benne", r.monde.faits)
        self.assertIn("porteurs", r.monde.faits)

    def test_budget_et_transmission(self):
        self.p["factions"]["serres"]["reserve"]["equipes"] = 0
        r = Region(self.p)
        r.avancer("serres")
        r.attendre(1)
        self.assertNotIn("degivrage", r.monde.faits)
        self.assertNotIn("sauves", r.monde.memoires["Lise"])
        r.avancer("publier")
        self.assertEqual(len(r.monde.memoires["Lise"]["sauves"]), 2)
        self.assertIn("Rami", " ".join(r.monde.memoires["Lise"]["sauves"]))
        self.assertIn("Maud", " ".join(r.monde.memoires["Lise"]["sauves"]))

    def test_clivage_ou_pacte(self):
        for choix, charge in (("serres", "peage"), ("quais", "semences_reservees")):
            silo, pacte = saison(choix), saison(choix, True)
            self.assertIn(charge, silo.monde.faits)
            self.assertNotIn(charge, pacte.monde.faits)
            self.assertIn("trace_federation", pacte.monde.faits)
            self.assertEqual(pacte.chefs, {"serres": "Nève", "quais": "Ivo"})

    def test_refus_sans_mutation(self):
        r = Region(self.p)
        r.avancer("serres")
        etat = r.bilan()
        for interdit in ("quais", "publier", "putsch_serres", "inconnu"):
            with self.assertRaises(ValueError):
                r.avancer(interdit)
            self.assertEqual(etat, r.bilan())

    def test_echec_interne_annule_les_effets(self):
        self.p["monde"]["actions"]["antigivre"]["temoins"] = {"Nève": ["ligne"]}
        r = Region(self.p)
        r.avancer("serres")
        etat = r.bilan()
        with self.assertRaisesRegex(ValueError, "ne peut constater"):
            r.avancer()
        self.assertEqual(r.bilan(), etat)

    def test_epuisement(self):
        r = saison(None)
        with self.assertRaises(ValueError):
            r.avancer()
        with self.assertRaises(ValueError):
            r.attendre(30)

    def test_chaque_date_de_chaque_branche(self):
        for choix in (None, "serres", "quais"):
            for publier in (None, "publier"):
                r = Region(self.p)
                for action in (choix, None, publier, None, None, None):
                    r.avancer(action)
                    relu = reprendre(self.p, json.loads(json.dumps(r.sauvegarde())))
                    self.assertEqual(r.bilan(), relu.bilan())
                    self.assertTrue(all(v >= 0 for reserve in r.reserves.values() for v in reserve.values()))
                    actifs = [(i["jour"], i["camp"]) for i in r.registre if i["issue"] == "engagé"]
                    self.assertEqual(len(set(actifs)), len(actifs))

    def test_journal_falsifie(self):
        journal = saison("serres").sauvegarde()
        for changement in (dict(version="ancien"), dict(pouvoir="voie_service"),
                            dict(decisions=["antigivre"]), dict(decisions=[None] * 8)):
            with self.assertRaises(ValueError):
                reprendre(self.p, dict(journal, **changement))

    def test_economie_inconnue(self):
        self.p["initiatives"]["bretelle"]["depense"] = {"charbon": 5}
        with self.assertRaises(ValueError):
            Region(self.p)


class TransmissionHistorique(unittest.TestCase):
    def setUp(self):
        self.d = lire(ASSETS / "heritage.json")

    def test_epilogue_pour_lecteur(self):
        for choix, pouvoir in (("serres", "degivrage"), ("quais", "voie_service"), (None, None)):
            r = epilogue(choix)
            self.assertEqual(r["pouvoir"], pouvoir)
            self.assertTrue(r["gain"] and r["capacite"])
            self.assertEqual(len(r["recits"]), 3)
            self.assertIn("Cinq ans", r["histoire"][-1])

    def test_valeur_sans_gain(self):
        r = Region(lire(ASSETS / "factions.json"))
        r.avancer("quais")
        gains, suite = recompenses(r, self.d)
        self.assertFalse(gains)
        base = expedition(suite, ["marcher", "franchir"])
        self.assertTrue(base["fin"])
        self.assertTrue({"retard", "pont"} <= set(base["faits"]))
        with self.assertRaises(ValueError):
            expedition(suite, ["contourner"])

    def test_commandes_reelles(self):
        _, haut = recompenses(saison("serres"), self.d)
        _, bas = recompenses(saison("quais"), self.d)
        rapide = expedition(haut, ["chauffer", "franchir"])
        self.assertIn("pont", rapide["faits"])
        self.assertNotIn("retard", rapide["faits"])
        repli = expedition(bas, ["contourner"])
        self.assertIn("service", repli["faits"])
        self.assertNotIn("pont", repli["faits"])
        with self.assertRaises(ValueError):
            expedition(haut, ["contourner"])
        with self.assertRaises(ValueError):
            expedition(bas, ["chauffer"])

    def test_les_six_avantages_ont_une_commande(self):
        vus = set()
        for choix in ("serres", "quais", None):
            for publier in (False, True):
                gains, suite = recompenses(saison(choix, publier), self.d)
                self.assertFalse(audit(suite)["erreurs"])
                self.assertEqual(len({g["ouvre"] for g in gains}), len(gains))
                for g in gains:
                    vus.add(g["pouvoir"])
                    self.assertIn(g["ouvre"], expedition(suite, [])["possibles"])
        self.assertEqual(vus, set(self.d["recompenses"]))

    def test_rumeur_sans_effet_sur_les_faits(self):
        r = saison("serres")
        avant = r.bilan()
        a = archive(r, self.d)
        self.assertIn("courant", a["divergences"])
        self.assertNotIn("registre", a["divergences"])
        self.assertEqual(avant, r.bilan())
        self.assertEqual(a, archive(r, self.d))

    def test_le_savoir_n_est_pas_retroactif(self):
        r = saison("serres", True)
        self.d["temoignages"].append(dict(auteur="Lise", jour=1, fait="sauves",
                                           theme="secours", lecture="précoce", texte="Demain.", mode="essai"))
        a = archive(r, self.d)
        self.assertIn("sauves", r.monde.memoires["Lise"])
        self.assertNotIn("Demain.", [t["texte"] for t in a["temoignages"]])
        self.assertTrue(all(t["sources"] for t in a["temoignages"]))

    def test_fausse_recompense(self):
        self.d["recompenses"]["degivrage"]["ouvre"] = "marcher"
        with self.assertRaisesRegex(ValueError, "Aucune commande propre"):
            recompenses(saison("serres"), self.d)

    def test_pas_de_double_attribution(self):
        r = saison("quais")
        archive1 = archive(r, self.d)
        archive2 = archive(reprendre(r.d, r.sauvegarde()), self.d)
        self.assertEqual(archive1, archive2)
        self.assertEqual([a["pouvoir"] for a in archive2["gains"]].count("voie_service"), 1)


if __name__ == "__main__":
    unittest.main()
