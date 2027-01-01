"""Essais de direction, de continuité, d’export et de lecture des projets."""
from copy import deepcopy
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from feuilleton import BASE, AXES, bilan, compiler, lire, suivre, restaurer, mesurer
from comite import canon, examiner, similarite
from retours import preparer, rapprocher
from regard import dossier
from corpus import lire as corpus, filtrer
from atelier import catalogue


class Lecture(unittest.TestCase):
    def setUp(self):
        self.lot=lire(BASE/"lecture.json")
        self.r=examiner(self.lot)

    def test_sans_habillage(self):
        self.assertEqual(self.r["profils"]["arme"]["structure"],self.r["profils"]["mallette"]["structure"])
        self.assertEqual(self.r["paires"][0]["experience"],100)
        self.assertEqual(canon("Récupérer l’épée"),canon("Obtenir"))
        self.assertEqual(canon("rapporter"),canon("livrer"))

    def test_nuance(self):
        c=self.r["paires"][1]
        self.assertEqual(c["structure"],100)
        self.assertLess(c["experience"],72)
        self.assertFalse(self.r["profils"]["cage"]["signaux"])

    def test_ordre(self):
        self.assertLess(similarite(["a","b","c"],["c","b","a"]),70)
        self.assertEqual(similarite(["a","b"],["b","a","a"]),similarite(["b","a","a"],["a","b"]))

    def test_neuf_lectures(self):
        for p in self.r["profils"].values():
            self.assertEqual(len(set(x["role"] for x in p["lectures"])),9)
        self.assertTrue(all(x["etat"]=="à éprouver" for x in self.r["profils"]["rappel"]["lectures"]))

    def test_pas_de_decompte_sans_jeu(self):
        self.assertTrue(self.r["profils"]["registre"]["signaux"])
        self.assertFalse(self.r["profils"]["cloche"]["signaux"])

    def test_charge(self):
        for changement in ({"etapes":[]},{"reponses":{"faux":"ok"}},{"id":""},{"etapes":[{"verbe":"!","objet":"corps"}]}):
            with self.assertRaises(ValueError):
                examiner([dict(self.lot[0],**changement)])
        with self.assertRaises(ValueError):
            examiner(self.lot+self.lot)
        with self.assertRaises(ValueError):
            examiner(self.lot,101)


class Serie(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=lire(BASE/"rappel.json")
        cls.r=compiler(cls.d)

    def etat(self,suite):
        return self.r["noeuds"][suivre(self.r,suite.split())[-1]]

    def test_sondes(self):
        self.assertTrue(self.r["valide"])
        self.assertEqual(len(self.r["essais"]),17)
        self.assertEqual(len(self.r["issues"]),2)
        self.assertGreaterEqual(len(self.r["reprises"]),3)
        self.assertFalse(self.r["impasses"])

    def test_troupe_autonome(self):
        x=self.etat("soir attendre")
        self.assertLessEqual({"partie","troupe"},set(x["faits"]))
        self.assertNotIn("ami",x["faits"])
        self.assertEqual(x["temps"],4)

    def test_retour_de_clef(self):
        x=self.etat("soir seul clef")
        self.assertIn("ponton",x["actions"])
        self.assertNotIn("ponton",self.etat("soir seul couper")["actions"])
        self.assertIn("ecluse",self.etat("soir seul clef forcer")["actions"])

    def test_allie(self):
        x=self.etat("soir main connivence")
        self.assertIn("vide",x["faits"])
        self.assertNotIn("fouille",x["faits"])
        self.assertIn("casque",self.etat("soir main connivence uniforme afficher")["actions"])

    def test_transfert(self):
        self.assertIn("chenal",self.etat("soir main couper forcer attente")["actions"])
        self.assertIn("chenal",self.etat("soir main clef forcer attente")["actions"])

    def test_aide_et_deuil(self):
        for choix,oui,non in (("sortir","vide","soin"),("soulever","soin","vide")):
            x=self.etat("soir main saut remonter "+choix+" taire")
            self.assertIn(oui,x["actions"])
            self.assertNotIn(non,x["actions"])
            self.assertNotIn("signe",x["actions"])

    def test_entree_tardive(self):
        x=self.etat("iles")
        self.assertEqual(set(x["actions"]),{"archives","inventer"})
        self.assertEqual(x["faits"],["inconnu"])

    def test_sauvegardes_aux_bifurcations(self):
        for x in self.r["essais"]:
            traj=x["parcours"]
            cible=suivre(self.r,traj)
            for i in range(1,len(traj)+1):
                j={"version":self.r["version"],"suite":traj[:i]}
                self.assertEqual(restaurer(self.r,json.loads(json.dumps(j))),cible[:i])
        for j in (dict(version="4",suite=["soir"]),dict(version=self.r["version"],suite=["iles","signe"]),
                  dict(version=self.r["version"],suite=["soir"],faits=["clef"])):
            with self.assertRaises(ValueError):
                restaurer(self.r,j)

    def test_tous_les_chemins(self):
        pile=[[k] for k in self.r["entrees"]]
        fins=Counter()
        vus=set()
        while pile:
            seq=pile.pop()
            self.assertLess(len(seq),15)
            i=suivre(self.r,seq)[-1]
            vus.add(i)
            n=self.r["noeuds"][i]
            if n["actions"]:
                pile.extend(seq+[g] for g in n["actions"])
                continue
            b=bilan(self.d,self.r,seq)
            self.assertTrue(b["etapes"][-1]["fin"])
            self.assertEqual(len(b["courbe"]["moyennes"]),len(AXES))
            if seq[0]=="soir":
                self.assertEqual(len({"partie","morte","prise"}&set(n["faits"])),1)
                faits=set(n["faits"])
                if "partie" in faits:
                    self.assertEqual("legende" in faits,"affiche" in faits)
                    self.assertEqual("censure" in faits,"secret" in faits)
            fins[seq[0]]+=1
        self.assertEqual(len(vus),len(self.r["noeuds"]))
        self.assertGreater(fins["soir"],100)
        self.assertEqual(fins["iles"],3)

    def test_impasse(self):
        d=deepcopy(self.d)
        for a in d["scenes"]["galerie"]["actions"]:
            a["si"]=["jamais"]
        r=compiler(d)
        self.assertTrue(r["impasses"])
        self.assertFalse(r["valide"])
        self.assertTrue(r["exemple"])
        self.assertTrue(r["gestes_absents"])

    def test_incompatibilites(self):
        d=deepcopy(self.d)
        d["entrees"]["iles"]["faits"].append("partie")
        with self.assertRaises(ValueError):
            compiler(d)
        with self.assertRaises(ValueError):
            compiler(self.d,limite=4)

    def test_calendrier_et_effets(self):
        for k,v in (("a",-1),("sauf",["jamais","jamais"]),("retire",["fouille"])):
            d=deepcopy(self.d)
            d["calendrier"][0][k]=v
            with self.assertRaises(ValueError):
                compiler(d)

    def test_alertes(self):
        es=[dict(rythme=[1,1,1,2,3,1,4,0],minutes=4,scene=str(i)) for i in range(3)]
        r=mesurer(es)
        self.assertEqual(r["alertes"],[dict(axe="trajet",scene="1",minutes=8)])
        es[1]["rythme"][6]=0
        self.assertFalse(mesurer(es)["alertes"])
        self.assertEqual(mesurer(es)["moyennes"]["trajet"],2.67)


class Retours(unittest.TestCase):
    def setUp(self):
        self.reg=lire(BASE/"lecons.json")
        self.ret=lire(BASE/"retour-exemple.json")
        self.p=preparer(self.reg,self.ret)

    def test_confidentialite(self):
        self.ret["observations"][0].update(note="Donnée privée",session="/tmp/nom-prive")
        self.assertEqual(self.p,preparer(self.reg,self.ret))
        with self.assertRaises(ValueError):
            preparer(self.reg,dict(self.ret,projet="test"))

    def test_separer_les_preuves(self):
        entree=dict(self.ret["observations"][0],preuve="prototype",resultat="contredit")
        rapport=preparer(self.reg,{"observations":[entree]})
        resultat={x["code"]:x for x in rapprocher(self.reg,[self.p,rapport])}[entree["lecon"]]
        self.assertTrue(resultat["decision"].startswith("contradiction"))
        self.assertEqual(set(resultat["constats"]),{"prototype","modele"})

    def test_doublons(self):
        self.assertEqual(self.p,preparer(self.reg,dict(observations=self.ret["observations"]*2)))
        self.ret["observations"].append(dict(self.ret["observations"][0],resultat="incertain"))
        with self.assertRaises(ValueError):
            preparer(self.reg,self.ret)

    def test_paquets_invalides(self):
        for k in (dict(self.p,revision="x"),dict(self.p,texte="inconnu"),
                  dict(self.p,synthese={"objet":{"modele":{"confirme":-1,"incertain":0,"contredit":0}}})):
            with self.assertRaises(ValueError):
                rapprocher(self.reg,[k])

    def test_domaines(self):
        self.assertTrue(rapprocher(self.reg,[],["enquete"]))
        self.assertTrue(all("coop" in r["domaines"] for r in rapprocher(self.reg,[],["coop"])))
        with self.assertRaises(ValueError):
            rapprocher(self.reg,[],["secret"])


class Recherche(unittest.TestCase):
    def test_etudes(self):
        x=dossier()
        self.assertEqual(len(x["etudes"]),9)
        cas={c["id"] for c in corpus()}
        self.assertLessEqual({c["cas"] for c in x["etudes"]},cas)
        self.assertTrue(all(x["source"].startswith("https://") for x in x["etudes"]))

    def test_couverture(self):
        cas=corpus()
        self.assertGreaterEqual(len(cas),5000)
        self.assertGreaterEqual(len({c["jeu"] for c in cas}),500)
        self.assertGreaterEqual(len(filtrer(cas,tags=["fedex"])),300)
        self.assertEqual(len({c["actions"] for c in cas}),len(cas))
        self.assertEqual(len({c["nom"] for c in catalogue().values()}),250)

    def test_bibliotheque(self):
        self.assertEqual(len(lire(BASE/"echecs.json")),12)
        for r in lire(BASE/"echecs.json"):
            self.assertTrue(all(r.get(n) for n in ("incident","reprise","trace","limite")))


if __name__=="__main__":
    unittest.main()
