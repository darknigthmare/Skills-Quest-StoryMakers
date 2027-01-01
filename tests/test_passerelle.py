"""Vérifications locales du contrat de plan et du retour des mesures de trajet."""
from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

S = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers/scripts"
sys.path.insert(0, str(S))
from passerelle import graphe, mesurer, objectifs, planifier, relire
from repertoire import catalogue

MISSIONS = catalogue()


def rapport_type(plan):
    """Mesures de référence calculées à la main pour l’esquisse par défaut."""
    return dict(name=plan["name"], unit="m", status="within_model", issues=[], routes={
        "main": dict(path=list(plan["main"]), distance=84, active_s=142),
        "rush": dict(path=list(plan["explore"]), distance=78, active_s=65),
        "explore": dict(path=list(plan["explore"]), distance=78, active_s=130)
    })


class Esquisse(unittest.TestCase):
    def setUp(self):
        self.m = MISSIONS[50]
        self.p = planifier(self.m)

    def test_toutes_les_fiches(self):
        self.assertEqual(len(MISSIONS), 100)
        for mission in MISSIONS:
            with self.subTest(id=mission["id"]):
                p = json.loads(json.dumps(planifier(mission), allow_nan=False))
                self.assertIn(mission["id"], p["name"])
                self.assertIn(mission["titre"], p["name"])
                self.assertEqual(p["nodes"][p["start"]]["zone"], mission["lieu"])
                self.assertEqual(p["unit"], "m")
                self.assertNotEqual(p["main"], p["explore"])
                r = rapport_type(p)
                lecture = relire(p, rapport=r)
                self.assertTrue(lecture["sortie"])
                for k in ("pieges", "alertes", "inaccessibles", "contournables"):
                    self.assertFalse(lecture[k])
                self.assertEqual([x["id"] for x in objectifs(p, r)["goals"]], ["indice","choix"])

    def test_deux_indications_et_deux_actions(self):
        r = relire(self.p)
        reperes = " ".join(x["repere"] for x in r["indices"])
        for k in ("signal", "alternative"):
            self.assertIn(self.m[k], reperes)
        for voie in self.m["voies"]:
            self.assertIn(voie["action"], [e["action"] for e in self.p["edges"]])
            self.assertNotIn(voie["retour"], [e["action"] for e in self.p["edges"]])
        self.assertEqual(r["detours"][0]["action"], self.m["voies"][1]["action"])
        self.assertAlmostEqual(r["detours"][0]["cout_s"], 36 + 16 / 3)

    def test_mesures_personnelles(self):
        p = planifier(self.m, distances=[10]*6, vitesse=2, rapide=5, temps=[4]*6)
        for rapide, total in ((False, 36), (True, 16)):
            t, distance, points = mesurer(p, graphe(p), p["main"], rapide)
            self.assertEqual((t,distance), (total,40))
            self.assertEqual(points["choix"], 750 * total)
        p["edges"][0].update(speed=1, rush_speed=2, wait_s=15)
        self.assertEqual(mesurer(p, graphe(p), p["main"])[0], 41)
        self.assertEqual(mesurer(p, graphe(p), p["main"], True)[0], 19)

    def test_mesures_refusees(self):
        for args in (dict(distances=[1]*5), dict(temps=[0]*6), dict(vitesse=True), dict(rapide=1),
                     dict(vitesse=float("nan")), dict(distances=[float("inf")]*6)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                planifier(self.m, **args)

    def test_routes_alterees(self):
        for mod in ({"from":"retour"}, {"to":"entree"}, {"needs":["fantome"]},
                    {"distance":-1}, {"speed":False}, {"play_s":float("inf")}):
            p = deepcopy(self.p)
            p["edges"][0].update(mod)
            with self.subTest(mod=mod), self.assertRaises(ValueError):
                relire(p)
        self.p["edges"].append(deepcopy(self.p["edges"][0]))
        with self.assertRaises(ValueError):
            relire(self.p)


class Relecture(unittest.TestCase):
    def setUp(self):
        self.p = planifier(MISSIONS[0])

    def test_fermeture_avant_bifurcation(self):
        r = relire(self.p, fermer=[("indice","haut")])
        self.assertEqual(r["inaccessibles"], ["haut"])
        self.assertFalse(r["pieges"])
        self.assertEqual(r["solution"], self.p["explore"])
        self.assertNotIn("haut", [x["lieu"] for x in r["indices"]])

    def test_piege_apres_bifurcation(self):
        r = relire(self.p, fermer=[("haut","choix")])
        self.assertEqual(r["pieges"], ["haut"])
        self.assertTrue(r["alertes"])
        self.assertTrue(r["sortie"])
        self.assertEqual(r["solution"], self.p["explore"])

    def test_aucune_sortie(self):
        r = relire(self.p, fermer=[("choix","retour")])
        self.assertFalse(r["sortie"])
        self.assertFalse(r["solution"])
        self.assertTrue(r["alertes"])
        self.assertEqual(r["inaccessibles"], ["retour"])

    def test_fermeture_inconnue(self):
        with self.assertRaises(ValueError):
            relire(self.p, fermer=[("indice","sortie")])

    def test_contournement_par_nouvel_acces(self):
        self.p["edges"].append({"from":"indice","to":"retour","distance":1})
        r = relire(self.p)
        self.assertEqual(r["contournables"], ["choix"])
        self.assertTrue(r["alertes"])
        self.p["edges"][-1]["needs"] = ["choix"]
        self.assertEqual(relire(self.p)["contournables"], [])

    def test_retour_en_arriere_avec_nouveau_prerequis(self):
        self.p["edges"].append({"from":"haut","to":"indice","distance":2})
        for e in self.p["edges"]:
            if e["to"] == "bas":
                e["needs"] = ["haut"]
        r = relire(self.p, fermer=[("haut","choix")])
        self.assertEqual(r["solution"], ["entree","indice","haut","indice","bas","choix","retour"])
        self.assertFalse(r["pieges"])
        with self.assertRaises(ValueError):
            mesurer(self.p, graphe(self.p), self.p["explore"])


class Correspondance(unittest.TestCase):
    def setUp(self):
        self.p = planifier(MISSIONS[-1])
        self.r = rapport_type(self.p)

    def test_millisecondes_et_jalons_communs(self):
        d = objectifs(self.p, self.r)
        self.assertEqual(d["sites"]["indice"]["at_ms"], dict(main=30000,rush=15000,explore=30000))
        self.assertEqual(d["sites"]["choix"]["at_ms"], dict(main=120000,rush=54000,explore=108000))
        self.assertEqual(d["routes"]["rush"]["end_ms"], 65000)
        self.assertEqual(d["sites"]["bas"]["at_ms"], dict(explore=71333,rush=35667))
        self.assertNotIn("retour", d["sites"])
        for goal in d["goals"]:
            self.assertEqual(goal["candidates"][goal["current"]], 0)
            for k in goal["candidates"]:
                self.assertEqual(d["sites"][k]["at_ms"].keys(), d["routes"].keys())

    def test_rapport_incompatible(self):
        for mod in ({"unit":"km"}, {"name":"Autre mission"}, {"routes":{"main":{},"rush":{}}}):
            with self.subTest(mod=mod), self.assertRaises(ValueError):
                objectifs(self.p, dict(self.r, **mod))

    def test_rapport_perime(self):
        for mod in ({"active_s":140}, {"distance":85}, {"path":self.p["explore"]}):
            r = deepcopy(self.r)
            r["routes"]["main"].update(mod)
            with self.subTest(mod=mod), self.assertRaises(ValueError):
                objectifs(self.p, r)
        self.p["edges"][0]["rush_play_s"] += 1
        with self.assertRaises(ValueError):
            relire(self.p, rapport=self.r)

    def test_jalon_exclusif(self):
        self.p["nodes"]["haut"]["objective"] = True
        with self.assertRaises(ValueError):
            objectifs(self.p, self.r)

    def test_fenetre_invalide(self):
        for lo,hi in ((0,1), (12,11), (True,15), (10.5,20)):
            with self.subTest(lo=lo,hi=hi), self.assertRaises(ValueError):
                objectifs(self.p, self.r, lo, hi)

    def test_cli_de_bout_en_bout(self):
        def lancer(*args):
            return subprocess.run([sys.executable,"-B",str(S/"passerelle.py"),*args],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        with tempfile.TemporaryDirectory() as t:
            plan = Path(t)/"plan.json"
            audit = Path(t)/"audit.json"
            audit.write_text(json.dumps(self.r), encoding="utf-8")
            sortie = Path(t)/"buts.json"
            cmd = ["--mission","Q100","--sortie",str(plan)]
            self.assertEqual(lancer(*cmd).returncode, 0)
            original = plan.read_bytes()
            self.assertEqual(json.loads(original), self.p)
            self.assertNotEqual(lancer(*cmd).returncode, 0)
            self.assertEqual(plan.read_bytes(), original)
            cmd = ["--plan",str(plan),"--audit",str(audit),"--objectifs","--sortie",str(sortie)]
            self.assertNotEqual(lancer(*cmd, "--fermer","indice","bas").returncode, 0)
            self.assertFalse(sortie.exists())
            self.assertEqual(lancer(*cmd).returncode, 0)
            self.assertEqual(json.loads(sortie.read_bytes()), objectifs(self.p, self.r))


if __name__ == "__main__":
    unittest.main()
