import sys
import tempfile
from pathlib import Path
import unittest
from copy import deepcopy

RACINE=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(RACINE/"scripts"))
from singularite import charger, composer, diagnostic, eprouver, valider
from univers import analyser


class Singularite(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.scene=charger(RACINE/"assets/scene-oreille.json")
        self.profil=charger(RACINE/"assets/profil-oreille.json")
        self.acquis=["salle_ouverte","corde","diapason"]
        self.corvee=charger(RACINE/"assets/corvee.json")

    def rapport(self,p=None):
        return analyser(self.temp.name,profil=p or self.profil)

    def test_sans_prime(self):
        self.assertEqual({a["code"] for a in diagnostic(self.corvee)},{"indifferent","quota","prime"})
        self.assertEqual(diagnostic(self.scene),[])

    def test_anglais(self):
        self.corvee["voies"][0].update(texte="Collect ten gems",effet="100 gold",retour="20 XP")
        self.assertIn("quota",{a["code"] for a in diagnostic(self.corvee)})

    def test_nombre_utile(self):
        v=self.scene["voies"][0]
        v.update(texte="Compter les pulsations avant de couper la corde.",deduction="Le rythme indique la tension.")
        self.assertEqual(diagnostic(self.scene)[0]["code"],"quota")
        v.update(perte="Sans la mesure, le frein lâche.")
        self.assertEqual(diagnostic(self.scene),[])

    def test_habillage(self):
        une=deepcopy(self.corvee)
        une.update(id="autre",lieu="Lune",role="Pilote")
        une["voies"][0]["texte"]="Compter les dalles de la Lune."
        self.assertIn("permutation",{a["code"] for a in diagnostic(une,[self.corvee])})
        self.assertNotIn("permutation",{a["code"] for a in diagnostic(une,[self.scene])})

    def test_meme_resultat(self):
        v=self.scene["voies"]
        v[0].update(retour=v[1]["retour"],effet=v[1]["effet"])
        self.assertEqual(composer(self.scene,self.rapport(),self.acquis)["statut"],"à retravailler")

    def test_pas_de_spoiler(self):
        b=composer(self.scene,self.rapport(),self.acquis)
        self.assertEqual(b["statut"],"proposable")
        self.assertEqual(len(b["scene"]["choix"]),3)
        self.assertTrue(all(set(c)=={"id","texte"} for c in b["scene"]["choix"]))
        for v in b["voies"]:
            self.assertNotIn(v["retour"],str(b["scene"]))
        self.assertNotIn("recompenses",b["scene"])

    def test_retrait_et_chronologie(self):
        b=eprouver(self.scene,self.rapport(),self.acquis)
        self.assertEqual([len(x["voies"]) for x in b["retraits"]],[2,2,0])
        self.assertEqual(b["sans_regles"]["statut"],"à vérifier")
        self.assertEqual(composer(self.scene,self.rapport(),self.acquis+["fin_du_bal"])["statut"],"suspendu")

    def test_acquis_inconnu(self):
        del self.profil["actions"]["frapper"]
        b=composer(self.scene,self.rapport(),self.acquis)
        self.assertIsNone(b["scene"])
        self.assertEqual(b["statut"],"à vérifier")
        self.assertEqual(len(b["voies"]),2)

    def test_lieu_sans_retour(self):
        s=charger(RACINE/"assets/scene-cuisine.json")
        p=charger(RACINE/"assets/profil-cuisine.json")
        d=self.rapport(p)
        self.assertEqual(len(composer(s,d,["glace"])["voies"]),3)
        s["voies"][1]["retour_requis"]=True
        self.assertEqual(len(composer(s,d,["glace"])["voies"]),2)

    def test_geste_interdit_reste_ferme(self):
        p=charger(RACINE/"assets/profil-course.json")
        s=charger(RACINE/"assets/scene-course.json")
        s["voies"][1]["geste"]="raccourcir"
        b=composer(s,self.rapport(p),["coéquipière"])
        self.assertEqual([v["id"] for v in b["voies"]],["abri"])
        self.assertEqual(b["ecartees"][0]["raison"],"incompatible")

    def test_loi_et_condition(self):
        self.scene["regles"]["echo"]="immédiat"
        self.assertIsNone(composer(self.scene,self.rapport(),self.acquis)["scene"])
        self.scene["voies"][0]["regles"]={"echo":"interdit"}
        with self.assertRaises(ValueError):
            valider(self.scene)

    def test_aucun_monde(self):
        self.assertIsNone(composer(self.scene,analyser(self.temp.name),self.acquis)["scene"])

    def test_champs_inconnus(self):
        for k,v in [("voies",[]),("indices","x"),("id",None),("nom","x"),("apres",False)]:
            with self.assertRaises(ValueError):
                valider(dict(self.scene,**{k:v}))

    def test_meme_identifiant(self):
        self.scene["voies"][0]["id"]=self.scene["voies"][1]["id"]
        with self.assertRaises(ValueError):
            valider(self.scene)
