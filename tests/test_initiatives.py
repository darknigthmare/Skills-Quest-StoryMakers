"""Le Croissant, de la première trace de cloche aux chantiers de la marée suivante."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from initiatives import Region, reprendre, lire, BASE, valider

D=lire(BASE/"initiatives.json")


def jouer(*commandes,d=D):
    r=Region(d)
    for cmd in commandes:
        r.agir(cmd)
    return r


def alerte(*commandes,d=D):
    return jouer("agir cloche","attendre 2",*commandes,d=d)


class Origines(unittest.TestCase):
    def test_autre_quai(self):
        r=jouer("agir quai","attendre 20")
        self.assertNotIn("troupeau",r.faits)
        self.assertEqual(r.offres,{})

    def test_annulation_avant_reaction(self):
        r=jouer("agir cloche","agir regagner","attendre 20")
        self.assertNotIn("troupeau",r.faits)
        self.assertFalse(r.offres)
        with self.assertRaises(ValueError):
            r.agir("agir cloche")

    def test_signal_avant_offre(self):
        r=jouer("agir cloche","attendre 1")
        self.assertIn("troupeau",r.faits)
        self.assertNotIn("Q051",r.offres)
        r.agir("attendre 1")
        self.assertEqual(r.offres["Q051"]["source"],"appels")
        self.assertIn("Qui a touché",r.traces[-1]["texte"])

    def test_ce_que_sila_sait(self):
        r=jouer("agir cloche","agir avertir","attendre 2")
        self.assertEqual(r.offres["Q051"]["source"],"aveu")
        self.assertNotIn("appels",r.vues)
        self.assertNotIn("Qui a touché",r.traces[-1]["texte"])

    def test_pas_de_recompense_a_repetition(self):
        r=alerte("attendre 6","intervenir barque cueillir","agir poste","attendre 1")
        self.assertEqual(r.stock["toile"],1)
        self.assertIn("atelier",r.faits)
        r.agir("attendre 100")
        self.assertEqual(r.stock["toile"],1)
        with self.assertRaises(ValueError):
            r.agir("intervenir barque cueillir")

    def test_expiration_puis_phare(self):
        r=alerte("attendre 5")
        self.assertEqual(r.offres["Q051"]["etat"],"expirée")
        self.assertNotIn("barque",r.offres)
        r.agir("attendre 6")
        self.assertIn("phare",r.faits)
        self.assertNotIn("barque_sauvee",r.faits)
        with self.assertRaises(ValueError):
            r.agir("intervenir Q051 mat")


class Ordres(unittest.TestCase):
    def test_intervention_directe(self):
        r=alerte("intervenir Q051 mat","attendre 1","intervenir passerelle arrimer")
        self.assertIn("flotteurs",r.faits)
        self.assertEqual(r.stock,{"poulie":0,"amarre":0,"toile":1})

    def test_fini_les_actions_de_maree_basse(self):
        for voie in ("mat","remorquer"):
            r=alerte("intervenir Q051 "+voie)
            for cmd in ("agir quai","agir avertir","agir regagner"):
                self.assertNotIn(cmd,r.choix())

    def test_refus_preserve_les_moyens(self):
        r=alerte("ordre Q051 bateliers mat")
        self.assertEqual(r.stock,D["reserve"])
        self.assertEqual(r.offres["Q051"]["etat"],"ouverte")
        self.assertIn("refusé",r.traces[-1]["texte"])

    def test_autonomie(self):
        r=alerte()
        self.assertIn("Repli",r.choix()["ordre Q051 gabiers remorquer"])
        r.agir("ordre Q051 gabiers remorquer")
        self.assertEqual(r.stock,{"poulie":0,"amarre":1,"toile":1})
        r.agir("attendre 3")
        self.assertIn("pont",r.faits)
        self.assertIn("passerelle",r.offres)
        self.assertNotIn("reouverture",r.offres)

    def test_aucun_repli(self):
        d=deepcopy(D)
        d["equipes"]["gabiers"]["talents"]["levage"]=0
        r=alerte("ordre Q051 gabiers remorquer",d=d)
        self.assertEqual(r.equipes["gabiers"],"disponible")
        self.assertEqual(r.offres["Q051"]["etat"],"ouverte")

    def test_limite(self):
        r=alerte("attendre 3","ordre Q051 bateliers remorquer","attendre 2")
        self.assertIn("chenal",r.faits)
        self.assertNotIn("dispersion",r.faits)
        r.agir("attendre 1")
        self.assertIn("reouverture",r.offres)

    def test_trop_tard(self):
        r=alerte("attendre 4")
        with self.assertRaises(ValueError):
            r.agir("ordre Q051 bateliers remorquer")
        self.assertEqual(r.stock,D["reserve"])
        r.agir("intervenir Q051 remorquer")
        self.assertIn("chenal",r.faits)

    def test_moyens_insuffisants(self):
        d=deepcopy(D)
        d["reserve"]["poulie"]=0
        r=alerte(d=d)
        for c in ("intervenir Q051 mat","ordre Q051 gabiers remorquer"):
            self.assertNotIn(c,r.choix())
            with self.assertRaises(ValueError):
                r.agir(c)
        self.assertEqual(r.equipes["gabiers"],"disponible")

    def test_pas_de_double_envoi(self):
        r=alerte("ordre Q051 bateliers remorquer")
        bilan=r.vue()
        with self.assertRaises(ValueError):
            r.agir("ordre Q051 fratrie mat")
        self.assertEqual(bilan,r.vue())

    def test_secours_et_reprise(self):
        r=alerte("ordre Q051 fratrie remorquer","attendre 2")
        self.assertEqual("détresse",r.offres["Q051"]["etat"])
        self.assertIn("secourir Q051",r.choix())
        p=reprendre(D,json.loads(json.dumps(r.journal())))
        p.agir("attendre 1")
        p.agir("secourir Q051")
        self.assertIn("chenal",p.faits)
        self.assertEqual(p.equipes["fratrie"],"disponible")
        self.assertEqual(p.stock["amarre"],0)

    def test_disparition(self):
        r=alerte("ordre Q051 fratrie remorquer","attendre 5")
        self.assertEqual(r.equipes["fratrie"],"perdu")
        self.assertIn("barque",r.offres)
        self.assertNotIn("ordre barque fratrie cueillir",r.choix())
        with self.assertRaises(ValueError):
            r.agir("secourir Q051")

    def test_tous_les_ordres_annonces(self):
        for r in (alerte(),alerte("attendre 6"),alerte("intervenir Q051 mat","attendre 1"),
                  alerte("intervenir Q051 remorquer","attendre 1")):
            for cmd in r.choix():
                clone=reprendre(D,r.journal())
                clone.agir(cmd)
                clone.agir("attendre 10")
                self.assertEqual(clone.vue(),reprendre(D,clone.journal()).vue())


class Revision(unittest.TestCase):
    def test_journal(self):
        for j in (dict(version="ancien",commandes=[]),dict(version=D["version"],commandes=["secourir Q051"]),
                  dict(version=D["version"],commandes=[],stock={"toile":7})):
            with self.assertRaises(ValueError):
                reprendre(D,j)

    def test_profil(self):
        for k in ("offres","equipes","reserve","reactions"):
            d=deepcopy(D)
            d[k]=None
            with self.assertRaises(ValueError):
                valider(d)
        d=deepcopy(D)
        d["offres"]["Q051"]["ordres"]["remorquer"]["repli"]="inconnu"
        with self.assertRaises(ValueError):
            valider(d)

    def test_lien_avec_la_banque(self):
        q=lire(BASE/"missions-06.json")[0]
        self.assertEqual(q["id"],"Q051")
        self.assertEqual(q["titre"],D["offres"]["Q051"]["titre"])
        self.assertEqual(len(q["voies"]),len(D["offres"]["Q051"]["ordres"]))

    def test_commande_invalide(self):
        r=Region(D)
        for c in ("","rien","attendre -3","attendre 1001","ordre inconnue inconnu inconnu"):
            with self.assertRaises(ValueError):
                r.agir(c)
        self.assertEqual(r.temps,0)
        self.assertEqual(r.commandes,[])


if __name__=="__main__":
    unittest.main()
