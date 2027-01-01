"""V4 · Les informations, le jeu et les pistes caméra doivent rester synchronisés."""
from pathlib import Path
import json
import math
import shutil
import subprocess
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from dialogues import Conversation, charger, analyser, bande, restaurer
from mise_en_scene import REGIE, MOTEURS, conduite, exporter, convertir, piste, echantillon

EVENEMENTS=("depart","frein","croisement","arrivee","serres","quais")


class Repliques(unittest.TestCase):
    def test_bandes(self):
        for scene in EVENEMENTS:
            bloc=bande(scene)
            self.assertIn(len(bloc),(1,2,3))
            self.assertTrue(all(set(l)=={"voix","texte"} for l in bloc))
        self.assertEqual(analyser(charger()),[])

    def test_une_replique_entendue_ou_ratee(self):
        c=Conversation()
        c.agir(dict(op="ouvrir",scene="traversee"))
        c.agir(dict(op="couper"))
        self.assertNotIn("banc",c.savoirs["Nève"])
        self.assertFalse(c.journal)
        c.agir(dict(op="reprendre"))
        c.agir(dict(op="passer"))
        self.assertNotIn("banc",c.savoirs["Nève"])
        self.assertIsNone(c.lire())
        c=Conversation()
        c.agir(dict(op="ouvrir",scene="traversee"))
        c.agir(dict(op="entendu"))
        self.assertIn("banc",c.savoirs["Nève"])
        self.assertEqual(c.lire()["voix"],"Nève")

    def test_pas_de_reponse_orpheline(self):
        self.assertEqual(bande("arrivee",{"absents":["Ivo"]}),[])
        self.assertEqual(bande("depart",{"absents":["Ivo"]}),[])
        self.assertEqual(len(bande("arrivee",{"absents":["Nève"]})),1)

    def test_urgence_et_reprise(self):
        c=Conversation()
        c.agir(dict(op="ouvrir",scene="depart"))
        c.agir(dict(op="entendu"))
        c.agir(dict(op="ouvrir",scene="frein"))
        c.agir(dict(op="entendu"))
        c.agir(dict(op="couper"))
        copie=restaurer(json.loads(json.dumps(c.sauvegarder())))
        self.assertIsNone(copie.lire())
        self.assertEqual(copie.agir(dict(op="reprendre"))["voix"],"Ivo")
        self.assertIn("J’entends ta vitre",copie.agir(dict(op="entendu"))["texte"])
        self.assertEqual(len(copie.journal),3)

    def test_interruption_trop_tard(self):
        c=Conversation()
        c.agir(dict(op="ouvrir",scene="depart"))
        c.agir(dict(op="couper"))
        c.agir(dict(op="contexte",ajoute=["passe"]))
        self.assertIsNone(c.lire())
        with self.assertRaises(ValueError):
            c.agir(dict(op="ouvrir",scene="depart"))

    def test_relation_et_contexte(self):
        self.assertEqual(bande("auxiliaire"),[])
        self.assertEqual(len(bande("auxiliaire",{"liens":{"Ivo":2}})),2)
        self.assertNotEqual(bande("depart"),bande("depart",{"ajoute":["familier"]}))

    def test_contradiction_sans_modification(self):
        c=Conversation()
        c.agir(dict(op="contexte",ajoute=["serres"]))
        with self.assertRaisesRegex(ValueError,"contradictoire"):
            c.agir(dict(op="contexte",ajoute=["quais"]))
        self.assertEqual(c.faits,{"serres"})

    def test_mensonge_non_certifie(self):
        d=charger()
        d["scenes"]["retour"]["lignes"][0]["transmet"]=["verriere"]
        with self.assertRaisesRegex(ValueError,"mensonge"):
            analyser(d)

    def test_dialogue_interchangeable(self):
        d=charger()
        lignes=d["scenes"]["depart"]["lignes"]
        lignes[1]["texte"]=lignes[0]["texte"].upper()
        self.assertTrue(analyser(d))

    def test_verification_reprise(self):
        j=Conversation().sauvegarder()
        j.update(version="ancienne")
        with self.assertRaises(ValueError):
            restaurer(j)


class Regie(unittest.TestCase):
    def test_conduites_et_sources(self):
        for evenement in EVENEMENTS:
            c=conduite(evenement)
            self.assertEqual([p["replique"] for p in c["plans"]],bande(evenement))
            self.assertEqual(c,json.loads(exporter(c,"json")))
            for m in MOTEURS:
                sortie=exporter(c,m)
                self.assertNotIn("__PLAN__",sortie)
                self.assertIn("return -1",sortie)

    def test_plans_et_temps(self):
        c=conduite("depart")
        lignes=piste(c,"three")
        self.assertEqual(echantillon(lignes,4)["index"],1)
        self.assertAlmostEqual(echantillon(lignes,2)["position"][0],1.35)
        self.assertIsNone(echantillon(lignes,c["duree"]))
        self.assertIsNone(echantillon(lignes,-1))

    def test_hors_champ(self):
        p=conduite("depart",hors_champ=["Ivo"])["plans"][0]
        self.assertEqual(p["vise"],"banc")
        self.assertEqual(p["replique"]["voix"],"Ivo")
        self.assertFalse(p["jeu"]["visible"])
        self.assertIsNone(p["jeu"]["geste"])
        c=conduite("depart",contexte={"absents":["Nève"]})
        self.assertEqual(len(c["plans"]),1)
        self.assertEqual(c["duree"],4)
        with self.assertRaisesRegex(ValueError,"Aucune réplique"):
            conduite("depart",contexte={"absents":["Ivo","Nève"]})

    def test_vecteurs(self):
        v=[1,2,-3]
        self.assertEqual(convertir(v,"three"),v)
        self.assertEqual(convertir(v,"godot"),v)
        self.assertEqual(convertir(v,"unity"),[1,2,3])
        self.assertEqual(convertir(v,"unreal"),[300,100,200])
        c=conduite("frein")
        angle=piste(c,"unreal",1.5)[0][-1]
        self.assertAlmostEqual(math.tan(math.radians(angle)/2),1.5*math.tan(math.radians(25)))
        self.assertAlmostEqual(piste(c,"unreal",1)[0][-1],50)
        with self.assertRaises(ValueError):
            piste(c,"unreal",float("nan"))

    def test_intersection_camera(self):
        r=charger(REGIE)
        p=r["scenes"]["depart"]["plans"][0]
        p.update(dep=[-1,2,0],fin=[1,2,0])
        r["points"]["Ivo"]=[0,3,0]
        with self.assertRaisesRegex(ValueError,"indéterminé"):
            conduite("depart",r)

    def test_cadrage_invalide(self):
        r=charger(REGIE)
        p=r["scenes"]["depart"]["plans"][0]
        p["champ"]=float("nan")
        with self.assertRaises(ValueError):
            conduite("depart",r)

    @unittest.skipUnless(shutil.which("node"),"Node indisponible")
    def test_lecteur_es_module(self):
        c=conduite("depart")
        code=exporter(c,"three")+"""
const camera={position:{set(...p){this.xyz=p}},lookAt(...v){this.cible=v},
              updateProjectionMatrix(){this.updates=(this.updates||0)+1}};
const index=applyShot(camera,2,[10,20,30]);
console.log(JSON.stringify({index,p:camera.position.xyz,c:camera.cible,a:camera.fov,
    autre:applyShot(camera,4.0),fin:applyShot(camera,10.5),n:camera.updates}));
"""
        proc=subprocess.run(["node","--input-type=module"],input=code,capture_output=True,
                            encoding="utf-8",check=True,timeout=10)
        values=json.loads(proc.stdout)
        self.assertEqual(values["index"],0)
        self.assertEqual(values["autre"],1)
        self.assertEqual(values["fin"],-1)
        self.assertEqual(values["n"],2)
        self.assertEqual(values["a"],43)
        self.assertAlmostEqual(values["p"][0],11.35)
        self.assertAlmostEqual(values["c"][2],28.3)


if __name__=="__main__":
    unittest.main()
