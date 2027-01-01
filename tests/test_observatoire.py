import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers/scripts"))
from observatoire import analyser


class Observations(unittest.TestCase):
    def donnees(self,*faits):
        return dict(format="detroits-1",accord=True,origine="automate",journal=[
            dict(id="Q003",ms=t*300,scene="navigation",fait=f) for t,f in enumerate(faits)])

    def test_decision(self):
        b=analyser(self.donnees("offre","accepter","observer","agir","agir","echouer","retenter","voie_b",
                                 "retour","incertain"))
        self.assertEqual(b["origine"],"automate")
        r=b["bilans"][0]
        self.assertEqual(r["premier_geste_ms"],[600])
        self.assertEqual(r["souvenirs_repondus"],1)
        self.assertEqual(len(r["a_revoir"]),2)

    def test_reprise(self):
        r=analyser(self.donnees("offre","ignorer","agir","reprendre","agir","quitter"))["bilans"][0]
        self.assertEqual(r["premier_geste_ms"],[300])
        self.assertNotIn("voie_b",r["evenements"])

    def test_limites(self):
        for k,v in [("accord",False),("accord",1),("origine","sondage"),("format","2"),("nom","privé"),
                    ("journal",[{}]*5001)]:
            d=self.donnees("agir")
            d[k]=v
            with self.assertRaises(ValueError):
                analyser(d)

    def test_pas_de_donnee_libre(self):
        for k,v in [("id","Q101"),("id","Q001"),("ms",False),("ms",-2),("ms",0),
                    ("fait","texte libre"),("coordonnees",[0,0]),("scene","cabine")]:
            d=self.donnees("offre","observer","agir")
            d["journal"][-1][k]=v
            with self.assertRaises(ValueError):
                analyser(d)
