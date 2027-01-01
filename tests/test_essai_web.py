"""Contrats des plans de test et exhaustivité des embranchements proposés au navigateur."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from contrepoids import paquet
from essai_web import valider
from mecanismes import lire
from parcours import depart, options


class Banc(unittest.TestCase):
    def setUp(self):
        self.plan={"nom":"Maquette","essais":{"Parcours":[{"op":"visible","cible":"#fin"}]}}

    def test_plans_livres(self):
        p=lire(S/"assets/parcours-web.json")
        valider(p)
        self.assertEqual(len(p["essais"]),4)
        self.assertEqual(sum(map(len,p["essais"].values())),114)

    def test_demander_une_preuve(self):
        self.plan["essais"]["Parcours"]=[dict(op="clic",cible="#fin")]
        with self.assertRaisesRegex(ValueError,"observation"):
            valider(self.plan)

    def test_commandes_bornees(self):
        for invalide in (dict(op="executer",cible="script"),dict(op="touche"),
                         dict(op="pause",ms=30000),dict(op="maintenir",cible="w",ms=-1),
                         dict(op="texte",cible="#fin"),dict(op="visible",cible="#fin",type="inconnu"),
                         dict(op="clic",cible="#fin",script="f()")):
            p=deepcopy(self.plan)
            p["essais"]["Parcours"].insert(0,invalide)
            with self.assertRaises(ValueError):
                valider(p)

    def test_mesures_et_reprise(self):
        self.plan["essais"]["Parcours"].extend([
            dict(op="maintenir",cible="ArrowUp",ms=800,type="trajet"),
            dict(op="touche",cible="Space",type="action"),
            dict(op="recharger",type="reprise"),
            dict(op="absent",cible="#porte")])
        valider(self.plan)

    def test_limites_du_banc(self):
        for cle,valeur in (("hauteur",True),("limite",0),("largeur",90000),("essais",{})):
            with self.assertRaises(ValueError):
                valider(dict(self.plan,**{cle:valeur}))


def chemins(g):
    pile=[(depart(g),[])]
    while pile:
        etat,p=pile.pop()
        if len(p)>40:
            raise AssertionError("Carnet trop long pour la reprise")
        suite=list(options(g,etat))
        if not suite:
            if not g["scenes"][etat[0]].get("fin"):
                raise AssertionError("Impasse")
            yield p,etat[1]
        else:
            for a,cible in suite:
                pile.append((cible,p+[a["id"]]))


class Carnets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=paquet()
        cls.r={c["id"]:list(chemins(c["graphe"])) for items in cls.d["suites"].values() for c in items}

    def test_deux_episodes_sous_condition(self):
        for k,issue in (("haleine","couper"),("aiguille","larguer")):
            liaisons=set()
            for p,faits in self.r[k]:
                suites=[m for m in p if m in ("bis_suite","bis_aide_suite")]
                self.assertEqual(len(suites),int(issue in p))
                if not suites:
                    continue
                attendu="bis_aide_" if p[0]=="aider" else "bis_"
                self.assertEqual(suites[0],attendu+"suite")
                self.assertIn("suite_"+issue,faits)
                self.assertIn(attendu+"suite_"+p[-1],faits)
                liaisons.add(suites[0])
            self.assertEqual(liaisons,{"bis_suite","bis_aide_suite"})

    def test_tous_les_carnets(self):
        self.assertEqual(len(self.r),6)
        for pistes in self.r.values():
            self.assertGreaterEqual(len(pistes),2)
            self.assertEqual(len(pistes),len({tuple(p) for p,_ in pistes}))
        self.assertGreaterEqual(sum(map(len,self.r.values())),30)

    def test_journal_par_edition(self):
        self.assertNotEqual(self.d["version"],paquet(graine=85)["version"])
        self.assertEqual(self.d["version"],paquet(graine=42)["version"])


if __name__=="__main__":
    unittest.main()
