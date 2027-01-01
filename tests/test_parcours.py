"""Régressions sur les parcours et les deux points d'entrée du skill."""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/quest-story-makers"
sys.path.insert(0, str(SKILL / "scripts"))
import parcours as p


class Parcours(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((SKILL / "assets/sirene.json").read_text(encoding="utf-8"),
                            object_pairs_hook=p.objet)
        self.s = self.d["scenes"]

    def suivre(self, *actions):
        e = p.depart(self.d)
        for action in actions:
            choix = {a["id"]: cible for a, cible in p.options(self.d, e)}
            self.assertIn(action, choix)
            e = choix[action]
        return e

    def test_modele_complet(self):
        self.assertEqual(p.audit(self.d), {
            "etats": 20, "transitions": 25, "fins": 6, "erreurs": [], "alertes": []
        })

    def test_memorise_ouverture(self):
        bas = self.suivre("appeler", "tenir", "esquiver", "traverser", "guider", "detourner", "fermer")
        haut = self.suivre("toits", "guider", "detourner", "fermer")
        self.assertEqual(bas[0], haut[0])
        self.assertEqual(bas[1] - haut[1], {"ouvert"})

    def test_refus_et_retrait(self):
        self.assertEqual(self.suivre("toits", "renoncer"), ("route", frozenset({"refuge"})))
        self.assertEqual(self.suivre("appeler", "couper"), self.suivre())

    def test_reprise_et_saut(self):
        self.assertEqual(self.suivre("toits", "guider"),
                         self.suivre("toits", "guider", "attendre", "manquer", "reprendre"))
        self.assertEqual(self.suivre("toits", "guider", "attendre", "sauter")[0], "falaises")

    def test_capture_injustifiee_reproductible(self):
        self.s["bassin"]["actions"][0]["ajoute"] = []
        erreurs = "\n".join(p.audit(self.d)["erreurs"])
        self.assertIn("après la capture", erreurs)
        self.assertIn("toits → guider → detourner → fermer", erreurs)

    def test_impasse_sur_une_seule_variante(self):
        self.s["breche"]["actions"][0]["sauf"] = ["ouvert"]
        erreurs = "\n".join(p.audit(self.d)["erreurs"])
        self.assertIn("Impasse à breche", erreurs)
        self.assertIn("Action inaccessible", erreurs)

    def test_boucle_fermee(self):
        for a in self.s["bassin"]["actions"]:
            a["vers"] = "bassin"
        erreurs = p.audit(self.d)["erreurs"]
        self.assertTrue(any("Aucune fin accessible depuis bassin" in e for e in erreurs))

    def test_choix_identiques_a_relire(self):
        self.s["phare"]["actions"].append(dict(self.s["phare"]["actions"][1], id="ignorer"))
        resultat = p.audit(self.d)
        self.assertFalse(resultat["erreurs"])
        self.assertIn("même effet", resultat["alertes"][0])

    def test_regle_jamais_verifiee(self):
        self.d["regles"][0]["si"] = ["bac"]
        self.assertIn("jamais activée", p.audit(self.d)["alertes"][0])

    def test_action_inaccessible(self):
        self.s["phare"]["actions"][1]["si"] = ["ouvert"]
        self.assertTrue(any("phare/toits" in e for e in p.audit(self.d)["erreurs"]))

    def test_limite_explicite(self):
        with self.assertRaisesRegex(ValueError, "incomplète"):
            p.audit(self.d, limite=4)

    def test_donnees_invalides(self):
        action = self.s["phare"]["actions"][0]
        for champ, valeur in (("vers", "ailleurs"), ("si", ["absent"]), ("si", "bac"),
                              ("retire", ["signal"]), ("id", "toits"), ("ajouter", [])):
            with self.subTest(champ=champ), patch.dict(action, {champ: valeur}):
                with self.assertRaises(ValueError):
                    p.audit(self.d)

    def test_cle_double(self):
        with self.assertRaisesRegex(ValueError, "dupliquée"):
            json.loads('{"a": 0, "a": 1}', object_pairs_hook=p.objet)

    def test_lecture_interactive(self):
        sortie = StringIO()
        with patch("builtins.input", side_effect=["?", "2", "1", "1", "1"]), redirect_stdout(sortie):
            p.jouer(self.d)
        self.assertIn("Le quai reste ouvert", sortie.getvalue())

    def test_exemple_documente(self):
        doc = (SKILL / "references/etats.md").read_text(encoding="utf-8")
        exemple = doc.split("```json")[1].split("```")[0]
        self.assertFalse(p.audit(json.loads(exemple))["erreurs"])

    def test_points_entree_et_liens(self):
        claude = ROOT / ".claude/skills/quest-story-makers/SKILL.md"
        for path in (SKILL / "SKILL.md", claude):
            entete = path.read_text(encoding="utf-8").split("---")[1]
            self.assertIn("name: quest-story-makers\n", entete)
            self.assertIn("description: ", entete)
        for path in [ROOT / "README.md", claude, *SKILL.rglob("*.md")]:
            for lien in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not lien.startswith(("https://", "#")):
                    self.assertTrue((path.parent / lien).exists(), f"{path.name} → {lien}")


if __name__ == "__main__":
    unittest.main()
