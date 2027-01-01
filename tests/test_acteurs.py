"""Une fausse alerte dans le col. Aucun appel réseau ni lancement du jeu hôte."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers/scripts"
sys.path.insert(0,str(S))
from acteurs import lire, jouer, audit, atlas, valider

D=lire()
QUAI="sonder decrocher rebondir".split()
GLISSE="eclairer decrocher temporiser rebondir".split()


def partie(commandes,d=D,deja=()):
    return jouer(d,commandes.split(),deja)


def ids(v):
    return [c["id"] for c in v["choix"]]


class Perception(unittest.TestCase):
    def test_information_locale_puis_corne_differee(self):
        v=partie("eclairer")
        self.assertIn("silhouette",v["memoire"]["odran"])
        self.assertEqual(v["memoire"]["seve"],{})
        self.assertNotIn("volet",v["faits"])
        v=partie("eclairer decrocher")
        self.assertIn("volet",v["faits"])
        self.assertNotIn("rebondir",ids(v))
        self.assertIn("coque",v["memoire"]["odran"])
        self.assertEqual(set(v["memoire"]["seve"]),{"danger"})
        p=v["memoire"]["seve"]["danger"]
        self.assertEqual((p["source"],p["canal"],p["emis"],p["recu"]),("odran","corne",1,2))
        v=partie("eclairer decrocher temporiser")
        self.assertNotIn("volet",v["faits"])
        self.assertIn("rebondir",ids(v))
        self.assertEqual(v["reserve"]["seve"],0)
        self.assertEqual(jouer(D,GLISSE)["fin"],"quai")

    def test_canal_coupe(self):
        d=deepcopy(D)
        d["acteurs"]["seve"]["sens"]=["rail"]
        v=partie("eclairer decrocher temporiser",d)
        self.assertEqual(v["memoire"]["seve"],{})
        self.assertNotIn("rebondir",ids(v))

    def test_destinataire_explicite(self):
        d=deepcopy(D)
        d["gestes"]["sonder"]["signaux"][0]["pour"]=["odran"]
        v=partie("sonder",d)
        self.assertNotIn("pouls",v["memoire"]["odran"])
        self.assertNotIn("pouls",v["memoire"]["seve"])
        self.assertIn("volet",v["faits"])

    def test_un_indice_expire_sans_effacer_son_effet_physique(self):
        v=partie("sonder decrocher")
        self.assertEqual(v["memoire"]["seve"],{})
        self.assertIn("filet",v["faits"])

    def test_la_meme_invitation_peut_etre_refusee(self):
        v=partie("longer tendre")
        self.assertIn("partager",ids(v))
        self.assertEqual(v["materiel"]["longe"],0)
        autre=partie("eclairer tendre")
        self.assertNotIn("partager",ids(autre))
        reaction=next(a for a in autre["journal"][-1]["decisions"] if a["identite"]=="odran")
        self.assertEqual(reaction["id"],"eviter")
        self.assertEqual(reaction["alternatives"][0]["id"],"hisser")

    def test_valeurs_individuelles_et_non_espece(self):
        d=deepcopy(D)
        d["acteurs"]["seve"]["espece"]="Machine sous-marine"
        self.assertEqual(partie("sonder",d),partie("sonder"))
        d["acteurs"]["seve"]["valeurs"]["prudence"]=8
        self.assertIn("volet",partie("sonder",d)["faits"])

    def test_rival_change_de_priorite(self):
        d=deepcopy(D)
        d["acteurs"]["odran"]["valeurs"]["audace"]=9
        self.assertIn("partager",ids(partie("eclairer tendre",d)))
        d["acteurs"]["odran"]["reserve"]=1
        self.assertNotIn("partager",ids(partie("eclairer tendre",d)))

    def test_pas_de_lecture_directe_des_faits(self):
        d=deepcopy(D)
        d["acteurs"]["odran"]["actions"]["alerter"]["si"]=["sous_la_mue"]
        with self.assertRaises(ValueError):
            valider(d)

    def test_pas_de_reaction_sur_un_fait_cache(self):
        d=deepcopy(D)
        d["gestes"]["sonder"]["ajoute"].append("enveloppe_ouverte")
        a=partie("sonder")
        b=partie("sonder",d)
        self.assertNotEqual(a["faits"],b["faits"])
        self.assertEqual(a["journal"],b["journal"])

    def test_consommation_et_recharge(self):
        d=deepcopy(D)
        a=d["acteurs"]["odran"]
        a["actions"]["alerter"]["recharge"]=2
        v=partie("eclairer tendre temporiser",d)
        self.assertEqual(v["reserve"]["odran"],0)
        self.assertEqual([x["id"] for e in v["journal"] for x in e["decisions"] if x["identite"]=="odran"],
                         ["alerter","eviter","alerter"])

    def test_pas_de_replique_en_aveugle(self):
        d=deepcopy(D)
        d["acteurs"]["odran"]["sens"]=[]
        self.assertEqual(partie("eclairer",d)["journal"][0]["decisions"],[])


class Attribution(unittest.TestCase):
    def setUp(self):
        self.d=deepcopy(D)
        self.r=self.d["recompenses"]["envol"]

    def paiement(self,deja=()):
        return jouer(self.d,QUAI,deja)

    def refus(self,motif):
        v=self.paiement()
        self.assertIn(motif,v["refus"][0]["motif"])
        self.assertFalse(v["recompenses"])
        self.assertEqual(v["economie"],self.d["economie"])

    def test_paiement_justifie(self):
        v=self.paiement()
        self.assertEqual(v["verses"],["envol"])
        self.assertEqual(v["economie"]["budget"],1)
        self.assertEqual(v["economie"]["stocks"]["seve"]["cle"],0)
        self.assertEqual(v["economie"]["acquis"],{"cle":1})
        self.assertEqual(v["recompenses"][0]["preuves"][0]["indice"],"rebond")

    def test_temoignage_absent_ou_perime(self):
        self.r["preuves"]=["pouls"]
        self.refus("preuve")
        self.r["preuves"]=["main"]
        self.refus("preuve")

    def test_contradiction_de_recit(self):
        self.r["si"]=["cable_tranche"]
        self.refus("narrative")

    def test_coutume_et_refus_personnel(self):
        self.r["nature"]="commerce_de_mue"
        self.refus("interdite")
        self.r["nature"]="medaille"
        self.refus("personnel")

    def test_cout_total_et_plafond(self):
        self.r["lot"]["atelier"]=1
        self.refus("budget")
        self.d["economie"]["acquis"]={"atelier":1}
        self.refus("plafond")

    def test_lot_indivisible(self):
        self.r["lot"]["atelier"]=1
        self.d["economie"]["stocks"]["seve"]["atelier"]=0
        self.refus("stock")

    def test_exclusivite_et_priorite(self):
        self.r["groupe"]="insigne"
        self.d["recompenses"]["bis"]=dict(self.r,lot={"atelier":1},priorite=10)
        v=self.paiement()
        self.assertEqual(v["verses"],["bis"])
        self.assertIn("autre issue",v["refus"][0]["motif"])
        self.assertEqual(self.paiement(["envol"])["verses"],["envol"])
        with self.assertRaises(ValueError):
            self.paiement(["bis","envol"])

    def test_pas_de_double_paiement(self):
        v=self.paiement()
        self.d["economie"]=v["economie"]
        deux=self.paiement(v["verses"])
        self.assertEqual(deux["economie"],v["economie"])
        self.assertIn("déjà",deux["refus"][0]["motif"])

    def test_historique_inconnu(self):
        with self.assertRaises(ValueError):
            self.paiement(["inconnue"])

    def test_dotation_inatteignable(self):
        self.r["preuves"]=["main"]
        r=audit(self.d)
        self.assertFalse(r["valide"])
        self.assertIn("envol",r["refus"])


class Parcours(unittest.TestCase):
    def test_quatre_fins_et_tous_les_gestes(self):
        r=audit(D)
        self.assertTrue(r["valide"])
        self.assertEqual(set(r["fins"]),set(D["fins"]))
        self.assertEqual(len(r["decisions"]),8)
        self.assertEqual(r["actions_inactives"],[])
        for fin,chemin in r["fins"].items():
            self.assertEqual(jouer(D,chemin)["fin"],fin)

    def test_chaque_noeud_du_lecteur_concorde(self):
        g=json.loads(json.dumps(atlas(D)))
        visites=set()
        def test(i,chemin):
            self.assertNotIn(i,visites)
            visites.add(i)
            n=g["noeuds"][i]
            v=jouer(D,chemin)
            self.assertEqual((n["tour"],n["fin"],n["texte"]),(v["tour"],v["fin"],v["texte"]))
            self.assertEqual(n["recompenses"],[r["texte"] for r in v["recompenses"]])
            self.assertEqual([o["id"] for o in n["choix"]],ids(v))
            for o in n["choix"]:
                test(o["vers"],chemin+[o["id"]])
        test(g["depart"],[])
        self.assertEqual(len(visites),43)

    def test_impasse(self):
        d=deepcopy(D)
        d["materiel"]["couteau"]=0
        d["gestes"].pop("lacher")
        self.assertFalse(audit(d)["valide"])

    def test_limite_exploration(self):
        self.assertFalse(audit(D,2)["valide"])
        with self.assertRaises(ValueError):
            atlas(D,2)

    def test_deux_fins_incompatibles(self):
        d=deepcopy(D)
        d["fins"]["autre"]=dict(d["fins"]["quai"])
        self.assertIn("concurrentes",audit(d)["erreurs"][0])

    def test_interdire_les_commandes_trichees(self):
        for suite in ("rebondir","longer decrocher rebondir","eclairer tendre partager",
                      "longer tendre partager plonger"):
            with self.assertRaises(ValueError):
                partie(suite)

    def test_rejet_des_identifiants_invalides(self):
        for k,v in (("limite",True),("faits",["pouls"]),("debut",["faute"]),("canaux",[]),
                    ("materiel",{"longe":-1}),("inconnu",0)):
            self.assertFalse(audit(dict(D,**{k:v}))["valide"])

    def test_pas_de_modification_de_la_banque(self):
        original=deepcopy(D)
        v=jouer(D,GLISSE)
        v["verses"].clear()
        v["economie"].clear()
        v["recompenses"][0]["lot"].clear()
        self.assertEqual(original,D)

    def test_commande(self):
        a=subprocess.run([sys.executable,"-B","-X","utf8",str(S/"acteurs.py"),*GLISSE],
                         check=True,stdout=subprocess.PIPE)
        self.assertEqual(json.loads(a.stdout)["fin"],"quai")
