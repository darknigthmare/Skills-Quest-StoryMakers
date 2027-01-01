"""Le chemin court existe exactement quand le remorqueur est disponible."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers/scripts"))
from passerelle import detroit, relire, mesurer, graphe


class Carte(unittest.TestCase):
    def test_deux_etats(self):
        for etat,n in [(False,11),(True,7)]:
            p=detroit(etat)
            r=relire(p)
            self.assertEqual(r["pieges"],[])
            self.assertEqual(r["inaccessibles"],[])
            self.assertEqual(mesurer(p,graphe(p),r["solution"])[1],n)
            self.assertEqual("22" in r["solution"],etat)
            self.assertEqual(p["nodes"]["72"]["objective"],True)

    def test_passage_nord_condamne(self):
        for etat in [False,True]:
            r=relire(detroit(etat),[("00","10")])
            self.assertEqual(r["sortie"],etat)
            self.assertEqual("22" in r["solution"],etat)

    def test_tour_obligatoire(self):
        r=relire(detroit(True),[("72","feu")])
        self.assertFalse(r["sortie"])

    def test_vitesse_inversee(self):
        p=detroit()
        p["edges"][0]["speed"]=4
        with self.assertRaises(ValueError):
            relire(p)
