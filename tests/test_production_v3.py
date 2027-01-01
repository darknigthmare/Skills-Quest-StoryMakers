"""Vérifier les contre-mesures, les séquences jouables et la couverture du lecteur."""
import json
from pathlib import Path
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from adversaire import simuler
from sequence import tester
from atlas import produire
from corpus import lire,filtrer


def fichier(nom):
    return json.loads((S/"assets"/(nom+".json")).read_text("utf-8"))


class Adversaire(unittest.TestCase):
    def setUp(self):
        d=fichier("convois")
        self.regles=d["regles"]
        self.sorties=d["sorties"]

    def test_anticipe_un_trajet_deja_vu(self):
        r=simuler(self.regles,self.sorties)
        self.assertIsNone(r[1]["cible"])
        self.assertEqual(r[2]["issue"],"mauvaise anticipation")
        self.assertEqual(r[2]["cible"],"tunnel")
        self.assertEqual(r[3]["decision"],"secours commun")
        self.assertEqual(r[3]["reserve"],0)
        self.assertEqual(r[-1]["decision"],"escorte")
        self.assertTrue(r[-1]["sequelles"])

    def test_pas_de_lecture_du_choix_courant(self):
        attendu=simuler(self.regles,self.sorties)[2]
        self.sorties[2].update(route="tunnel",parade=True)
        apres=simuler(self.regles,self.sorties)[2]
        self.assertEqual(attendu["decision"],apres["decision"])
        self.assertEqual(apres["issue"],"contre-mesure réussie")

    def test_inconnu(self):
        self.sorties[0]["vu"]=False
        r=simuler(self.regles,self.sorties)
        self.assertEqual(r[0]["lien"],0)
        self.assertIsNone(r[2]["cible"])

    def test_fin_de_vie(self):
        self.sorties[1]["incident"]="mort"
        r=simuler(self.regles,self.sorties)
        self.assertEqual(len(r),2)
        self.assertEqual(r[-1]["statut"],"disparu")

    def test_oubli(self):
        self.regles["fenetre"]=1
        self.assertFalse(any(l["cible"] for l in simuler(self.regles,self.sorties)))


class Sequence(unittest.TestCase):
    def setUp(self):
        self.d=fichier("lame")

    def test_marges(self):
        r=tester(self.d)
        self.assertEqual(sum(len(v["essais"]) for v in r),21)
        self.assertFalse(any(t["alertes"] for v in r for t in v["essais"]))

    def test_signal_unique(self):
        self.d["voies"][0]["signaux"].pop(1)
        erreurs=[s["mode"] for s in tester(self.d)[0]["essais"] if s["alertes"]]
        self.assertEqual(set(erreurs),{"sans image"})

    def test_reprise_incomplete(self):
        self.d["voies"][2]["acquis"]=[]
        self.assertTrue(all(s["alertes"] for s in tester(self.d)[2]["essais"]))

    def test_conflit_de_gestes(self):
        self.d["voies"][0]["gestes"][1]["execution"]=8
        self.assertLess(tester(self.d)[0]["essais"][1]["marge"],0)

    def test_hors_bornes(self):
        self.d["voies"][0]["signaux"][0]["fin"]=30
        with self.assertRaises(ValueError):
            tester(self.d)


class Atlas(unittest.TestCase):
    def test_correspondance(self):
        cas=lire()
        self.assertGreaterEqual(len(cas),2000)
        self.assertGreaterEqual(len({x["jeu"] for x in cas}),300)
        self.assertEqual(sum(bool(x.get("groupe")) for x in cas),len(cas)-510)
        self.assertGreaterEqual(len(filtrer(cas,tags=["fedex"])),100)
        self.assertEqual(len({(c["jeu"],c["actions"]) for c in cas}),len(cas))

    def test_dossier_sans_solution(self):
        paquet=json.loads(produire().split('id="data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(paquet["critiques"]),13)
        self.assertEqual(len({c["id"] for c in paquet["critiques"]}),13)
        self.assertNotIn("auteur",paquet["port"])
        self.assertTrue(all(len(item)==3 for item in paquet["port"]["preuves"].values()))
        lieux=paquet["port"]["lieux"]
        self.assertEqual(len({x["lieu"] for x in lieux if x["fin"]}),6)
        for lieu in lieux:
            for a in lieu["a"]:
                self.assertIn(a[1],range(len(lieux)))


if __name__=="__main__":
    unittest.main()
