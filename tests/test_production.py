"""Régressions sur le catalogue, les douze profils et la continuité d'une saison."""
from pathlib import Path
import json
import sys
import unittest

RACINE = Path(__file__).resolve().parents[1]
SKILL = RACINE / ".agents/skills/quest-story-makers"
sys.path.insert(0, str(SKILL / "scripts"))
from atlas import produire
from atelier import catalogue, choisir, controle
from chronique import Monde, reprendre
from corpus import lire, filtrer
from profils import simuler
from liaisons import verifier_plan
from saison import simuler_saison
from transmission import comparer, preparer


def donnees(nom):
    return json.loads((SKILL / "assets" / (nom + ".json")).read_text("utf-8"))


def monde(commandes=""):
    m = Monde(donnees("ville"))
    for commande in commandes.split():
        m.jouer(commande)
    return m


def offre(m, verbes=None):
    return [r["id"] for r in m.opportunites(donnees("offres"), verbes)["offres"]]


class Conception(unittest.TestCase):
    def test_corpus(self):
        cas = lire()
        self.assertGreaterEqual(len(cas), 510)
        self.assertGreaterEqual(len({c["jeu"] for c in cas}), 115)
        self.assertGreaterEqual(len(filtrer(cas, tags=["fedex"])), 88)
        self.assertEqual(list(range(1, len(cas)+1)), [int(c["id"][1:]) for c in cas])
        self.assertTrue(all(len(c["actions"]) >= 35 and len(c["analyse"]) >= 35 for c in cas))
        for c in cas:
            for url in c["sources"]:
                self.assertRegex(url, r"^https://[^/\s]+/\S+$")
            self.assertTrue(c["tags"])

    def test_lecteur_hors_ligne(self):
        page = produire()
        brut = page.split('<script id="data" type="application/json">')[1].split('</script>')[0]
        paquet = json.loads(brut)
        self.assertNotIn("__DATA__", page)
        self.assertEqual(len(paquet["cas"]), len(lire()))
        self.assertEqual(len(paquet["formes"]), 100)
        self.assertEqual(paquet["mission"], donnees("orage"))
        self.assertNotIn("<", brut)

    def test_archetypes(self):
        a = catalogue()
        self.assertEqual(set(a), {f"A{i:03}" for i in range(1, 101)})
        self.assertEqual(len({x["famille"] for x in a.values()}), 10)
        self.assertEqual(len({x["promesse"] for x in a.values()}), 100)
        self.assertLessEqual({x["cas"] for x in a.values()}, {c["id"] for c in lire()})
        self.assertEqual([x["id"] for x in choisir(["traquer"])], ["A001"])
        self.assertFalse(choisir(["voler"], "combattre"))

    def test_anti_corvee(self):
        avant, apres = controle(donnees("avant-apres"))
        self.assertTrue(avant["bloquants"])
        self.assertEqual(len(avant["a_revoir"]), 3)
        self.assertEqual(apres["decision"], "essayer en jeu")

    def test_une_deduction_legitime_le_nombre(self):
        m = donnees("avant-apres")[1]
        m["etapes"] = [{"verbe": "compter", "deduction": "Placer un orbe selon la fréquence du motif."}]
        self.assertFalse(controle([m])[0]["a_revoir"])
        del m["etapes"][0]["deduction"]
        self.assertTrue(controle([m])[0]["a_revoir"])

    def test_detecte_doublon_de_squelette(self):
        m = donnees("avant-apres")[1]
        autre = dict(m, id="autre")
        self.assertEqual(controle([m, autre])[1]["decision"], "refondre")
        autre["difference"] = "La cible prend le joueur en chasse après le saut."
        self.assertEqual(controle([m, autre])[1]["decision"], "essayer en jeu")

    def test_plan_valide(self):
        r = verifier_plan(donnees("plan"), donnees("passages"))
        self.assertFalse(r["erreurs"])
        self.assertIn("regie +treuil", r["chemin"])

    def test_scene_contournee(self):
        c = donnees("passages")
        c["passages"][1]["obligatoire"] = True
        r = verifier_plan(donnees("plan"), c)
        self.assertIn("bas", r["contournements"]["Raccourci haut"])

    def test_porte_paradoxale(self):
        p = donnees("plan")
        p["goals"]["treuil"]["room"] = "belvedere"
        self.assertFalse(verifier_plan(p, donnees("passages"))["chemin"])

    def test_salle_inconnue(self):
        c = donnees("passages")
        c["passages"][0]["salle"] = "inventee"
        with self.assertRaises(ValueError):
            verifier_plan(donnees("plan"), c)


class Chronologie(unittest.TestCase):
    def test_sans_intervention(self):
        m = monde("+20")
        self.assertTrue({"repli", "greve", "blocus", "mandat"} <= m.faits)
        self.assertNotIn("revanche", m.faits)

    def test_refus_et_reprise(self):
        m = monde("partir +3")
        self.assertIn("treuil", offre(m))
        self.assertEqual(m.bilan(), reprendre(m.d, m.sauvegarde()).bilan())
        with self.assertRaises(ValueError):
            reprendre(m.d, dict(m.sauvegarde(), version="ancienne"))

    def test_secours_ou_expiration(self):
        m = monde("podium +3")
        self.assertEqual(offre(m), ["treuil"])
        self.assertEqual(offre(m, ["lire"]), [])
        m.jouer("treuil")
        m.jouer("+5")
        self.assertIn("atelier", m.faits)
        self.assertNotIn("blocus", m.faits)
        self.assertNotIn("treuil", offre(m))
        self.assertNotIn("treuil", offre(monde("podium +6")))

    def test_temoin_ne_devine_pas(self):
        m = monde("enregistreur inverser")
        self.assertNotIn("preuve", m.memoires["Noa"])
        self.assertNotIn("publier", offre(m))
        m.jouer("confier")
        self.assertIn("Ise", m.memoires["Noa"]["preuve"][0])
        self.assertIn("publier", offre(m))
        m.jouer("publier")
        self.assertNotIn("publier", offre(m))
        self.assertIn("Noa", m.memoires["Vale"]["preuve"][0])

    def test_memoire_passe_et_present(self):
        m = monde("inverser")
        self.assertIn("panne", m.memoires["Noa"])
        self.assertNotIn("panne", m.faits)
        self.assertIn("restitution", m.faits)

    def test_action_unique(self):
        m = monde("enregistreur")
        avant = m.bilan()
        with self.assertRaises(ValueError):
            m.jouer("enregistreur")
        self.assertEqual(avant, m.bilan())

    def test_preuve_indispensable(self):
        m = monde()
        with self.assertRaises(ValueError):
            m.jouer("projeter")
        m.jouer("inverser")
        m.jouer("+18")
        self.assertIn("mandat", m.faits)
        self.assertNotIn("disgrace", m.faits)

    def test_retour_de_saison(self):
        m = monde("enregistreur projeter +18")
        self.assertIn("dlc", m.faits)
        self.assertNotIn("mandat", m.faits)
        self.assertEqual(m.bilan(), monde("enregistreur projeter " + " ".join(["+1"] * 18)).bilan())

    def test_coequipier(self):
        m = monde("couvrir inverser +1")
        self.assertIn("asile", offre(m))
        self.assertNotIn("asile", offre(monde("inverser +1")))
        m.jouer("asile")
        m.jouer("batterie")
        m.jouer("+2")
        self.assertIn("pacte", m.faits)

    def test_decisions_exclusives(self):
        for avant, apres in [("couvrir", "foncer"), ("foncer", "couvrir"),
                             ("inverser +18", "couvrir"), ("partir", "foncer")]:
            with self.subTest(avant=avant, apres=apres), self.assertRaises(ValueError):
                monde(avant).jouer(apres)

    def test_exclusion_et_recours(self):
        self.assertIn("banni", monde("foncer inverser +2").faits)
        self.assertNotIn("banni", monde("foncer enregistreur projeter +2").faits)
        self.assertIn("enquete", monde("enregistreur inverser +13").faits)

    def test_fausse_observation(self):
        d = donnees("ville")
        d["actions"]["podium"]["temoins"] = {"Noa": ["dlc"]}
        m = Monde(d)
        avant = m.bilan()
        with self.assertRaises(ValueError):
            m.jouer("podium")
        self.assertEqual(avant, m.bilan())


class Saison(unittest.TestCase):
    def test_passages(self):
        r = simuler(donnees("orage"), donnees("lectures"))
        self.assertEqual(len(r), 12)
        self.assertTrue(all(len(t["par_issue"]) == 3 and not t["issues_absentes"] for t in r))
        self.assertNotIn("canal/forcer", r[3]["chemin"])
        self.assertIn("canal/aider", r[9]["chemin"])
        self.assertNotIn("grille/plonger", r[10]["chemin"])

    def test_limite_de_promesse(self):
        a = donnees("lectures")
        for nom, item in a["actions"].items():
            if nom.startswith("finale/"):
                item["tags"].append("combat")
        r = simuler(donnees("orage"), a)
        self.assertEqual(r[3]["resultat"], "aucun parcours compatible")
        self.assertIn("fin", r[0])

    def test_annotation_manquante(self):
        a = donnees("lectures")
        del a["actions"]["canal/forcer"]
        with self.assertRaises(ValueError):
            simuler(donnees("orage"), a)

    def test_tous_les_chemins_distincts(self):
        r = simuler_saison(donnees("orage"), donnees("lectures"), donnees("ville"), donnees("saison"), True)
        self.assertEqual(len(r), 66)
        self.assertEqual(len({tuple(l["commandes"]) for l in r}), 15)
        self.assertTrue(all(l["etat"] == "conforme" for l in r))
        self.assertEqual(sum(len(l["horizons"]) for l in r), 396)
        for l in r:
            dernier = l["horizons"][-1]["faits"]
            self.assertEqual("couvrir" in l["commandes"], "ami" in dernier)
            self.assertEqual("foncer" in l["commandes"], "soupcon" in dernier)

    def test_transmission_supprimee(self):
        s = donnees("saison")
        del s["faits"]["alarme"]
        with self.assertRaises(ValueError):
            simuler_saison(donnees("orage"), donnees("lectures"), donnees("ville"), s)


class Transmission(unittest.TestCase):
    def setUp(self):
        self.f = donnees("transmission")
        self.m = donnees("orage")
        self.trace = donnees("trace-exemple")

    def test_cinq_fiches(self):
        r = preparer(self.m, self.f)
        self.assertEqual(len(r["outils"]), 5)
        self.assertEqual(r["outils"]["img2threejs"]["statut"], "en attente d’une image")
        self.assertEqual(r["outils"]["level-design-master"]["demande"]["salles"],
                         ["grille", "atelier", "finale", "libres"])
        self.assertEqual(comparer(r["etapes"], self.trace), [])

    def test_perte_de_preuve(self):
        self.trace[1]["faits"].remove("bobine")
        ecarts = comparer(preparer(self.m, self.f)["etapes"], self.trace)
        self.assertEqual([(e["etape"], e["champ"]) for e in ecarts], [(2, "faits")])

    def test_trajet_illegal(self):
        self.f["actions"][1] = "devier"
        with self.assertRaisesRegex(ValueError, "publier"):
            preparer(self.m, self.f)

    def test_autre_moteur(self):
        self.f["prototype"]["moteur"] = "Godot"
        self.f["objet"]["image"] = "photo.png"
        self.assertIn("hors périmètre", preparer(self.m, self.f)["outils"]["img2threejs"]["statut"])

    def test_retour_incomplet(self):
        attentes = preparer(self.m, self.f)["etapes"]
        self.assertEqual(comparer(attentes, self.trace[:-1])[0]["champ"], "longueur")
        del self.trace[0]["faits"]
        with self.assertRaises(ValueError):
            comparer(attentes, self.trace)

    def test_uniquement_niveau(self):
        r = preparer(self.m, {k: self.f[k] for k in ("titre", "actions", "niveau")})
        self.assertEqual(list(r["outils"]), ["level-design-master"])
        del self.f["reference"]["source"]
        with self.assertRaisesRegex(ValueError, "source"):
            preparer(self.m, self.f)


if __name__ == "__main__":
    unittest.main()
