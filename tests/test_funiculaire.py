"""Cohérence, variantes, aide et retour d'un coéquipier dans Contrepoids."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from mecanismes import compiler, lire, rejouer
from equipage import Table
from contrepoids import produire, paquet

D=lire(S/"assets/funiculaire.json")
COURSE="embarquer vider vider descendre vapeur decaler remplir remplir franchir ouvrir".split()


class Enigme(unittest.TestCase):
    def test_tous_les_chemins(self):
        for heritage in (None,"serres","quais"):
            r=compiler(D,heritage)
            self.assertEqual(r["sans_issue"],0)
            self.assertEqual(set(r["issues"]),{"serres","quais"})
            for noeud in r["graphe"]:
                if noeud["fin"]:
                    self.assertFalse(noeud["actions"])
                else:
                    self.assertTrue(noeud["pistes"])
                    for k in noeud["pistes"]:
                        suivant=r["graphe"][noeud["actions"][k]]
                        self.assertEqual(suivant["distance"]+1,noeud["distance"])

    def test_recompenses_effectives(self):
        for heritage,outil,n in ((None,None,11),("serres","chauffer",10),("quais","service",9)):
            r=compiler(D,heritage)
            self.assertEqual(r["graphe"][0]["distance"],n)
            for k,chemin in r["issues"].items():
                if outil:
                    self.assertIn(outil,chemin)
                self.assertEqual(r["graphe"][rejouer(r,chemin)]["fin"],k)
            self.assertEqual(r["graphe"][rejouer(r,COURSE+["serres"])]["fin"],"serres")

    def test_avance_possible_et_erreur(self):
        r=compiler(D)
        with self.assertRaises(ValueError):
            rejouer(r,["descendre"])
        a=COURSE[:4]+["remplir","remplir","vapeur","decaler","franchir","ouvrir"]
        self.assertEqual(rejouer(r,COURSE),rejouer(r,a))

    def test_verifier_les_issues_et_limites(self):
        r=compiler(D,sans=["remplir"])
        self.assertTrue(r["sans_issue"])
        self.assertTrue(r["fins_absentes"])
        with self.assertRaises(ValueError):
            compiler(D,limite=4)

    def test_valeurs_malformees(self):
        for v in (None,True,9,{}):
            d=deepcopy(D)
            d["depart"]["lest"]=v
            with self.assertRaises(ValueError):
                compiler(d)

    def test_ambiguite(self):
        d=deepcopy(D)
        d["actions"]["embarquer"]["cas"]*=2
        with self.assertRaisesRegex(ValueError,"ambigu"):
            compiler(d)

    def test_aucun_bonus_sans_decision(self):
        r=compiler(D)
        for k in ("service","chauffer"):
            with self.assertRaises(ValueError):
                rejouer(r,COURSE[:4]+[k])

    def test_aucune_fin_precoce(self):
        for fin in ("serres","quais"):
            with self.assertRaises(ValueError):
                rejouer(compiler(D),COURSE[:8]+[fin])


class Coop(unittest.TestCase):
    def setUp(self):
        self.temps=0
        self.t=Table(D,lambda:self.temps,12)
        self.t.vue("pilote")
        self.t.vue("aiguilleur")
    def faire(self,role,k):
        return self.t.commande(role,dict(revision=self.t.revision,action=k))
    def avancer(self):
        for k in COURSE:
            self.faire(D["actions"][k]["role"],k)

    def test_privacite(self):
        a,b=self.t.vue("pilote"),self.t.vue("aiguilleur")
        self.assertNotIn("lest",a["etat"])
        self.assertIsNone(b["etat"]["tension"])
        self.assertEqual(a["actions"],{"embarquer":True})
        self.assertFalse(b["actions"])
        self.faire("pilote","signaler")
        self.assertIn("lourd",self.t.vue("aiguilleur")["signal"])

    def test_autorite(self):
        with self.assertRaises(ValueError):
            self.faire("aiguilleur","embarquer")
        self.faire("pilote","embarquer")
        with self.assertRaises(ValueError):
            self.faire("pilote","vider")

    def test_commandes_rejouees(self):
        self.faire("pilote","embarquer")
        commande=dict(action="vider",revision=self.t.revision)
        self.t.commande("aiguilleur",commande)
        with self.assertRaises(ValueError):
            self.t.commande("aiguilleur",commande)
        self.assertEqual(self.t.vue("aiguilleur")["etat"]["lest"],3)

    def test_vote_et_conflit(self):
        self.avancer()
        self.faire("pilote","serres")
        self.faire("aiguilleur","quais")
        self.assertFalse(self.t.noeud()["fin"])
        self.faire("pilote","quais")
        self.assertEqual(self.t.noeud()["fin"],"quais")
        self.faire("pilote","suivant")
        self.assertEqual(self.t.memoire,"quais")
        self.assertEqual(self.t.vue("aiguilleur")["tour"],2)

    def test_releve_et_retour(self):
        self.faire("pilote","embarquer")
        self.faire("aiguilleur","partir")
        self.assertEqual(self.t.vue("pilote")["relais"],"vider")
        self.faire("pilote","relais")
        etat=self.t.vue("aiguilleur")
        self.assertEqual(etat["etat"]["lest"],3)
        with self.assertRaises(ValueError):
            self.faire("pilote","relais")

    def test_expiration_puis_reconnexion(self):
        self.temps+=8
        self.t.vue("pilote")
        self.temps+=5
        vue=self.t.vue("pilote")
        self.assertEqual(vue["presents"],["pilote"])
        self.t.vue("aiguilleur")
        self.assertEqual(len(self.t.vue("pilote")["presents"]),2)

    def test_rechargement_et_sabotage_du_journal(self):
        self.avancer()
        for role in ("pilote","aiguilleur"):
            self.faire(role,"serres")
        self.faire("pilote","suivant")
        self.faire("pilote","embarquer")
        copie=self.t.journal()
        autre=Table(D)
        autre.charger(copie)
        self.assertEqual(autre.noeud(),self.t.noeud())
        copie["historique"][0].pop()
        with self.assertRaises(ValueError):
            autre.charger(copie)
        self.assertEqual(autre.journal(),self.t.journal())

    def test_journal_incompatible(self):
        with self.assertRaises(ValueError):
            self.t.charger(dict(version="3.0",suite=[],historique=[]))

    def test_depart_pendant_vote(self):
        self.avancer()
        self.faire("pilote","serres")
        self.faire("aiguilleur","partir")
        self.assertFalse(self.t.votes)
        self.faire("pilote","quais")
        self.assertEqual(self.t.noeud()["fin"],"quais")


class Edition(unittest.TestCase):
    def test_integration_des_histoires(self):
        contenu=produire()
        d=json.loads(contenu.split('<script id="materiel" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(d["dialogues"]),6)
        for branche in ("serres","quais"):
            self.assertEqual(len(d["suites"][branche]),3)
            self.assertEqual(len(d["epilogues"][branche]["recits"]),3)
            self.assertEqual(len(d["epilogues"][branche]["histoire"]),3)
        self.assertNotIn("__PILOTAGE__",contenu)

    def test_versions(self):
        self.assertFalse(paquet(True)["plans"])
        self.assertEqual(paquet(False)["plans"]["aucun"],compiler(D)["graphe"])
        self.assertEqual(paquet(graine=1),paquet(graine=1))


if __name__=="__main__":
    unittest.main()
