"""Le joueur doit pouvoir établir l'alibi avec des pièces encore atteignables."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]/".agents"/"skills"/"quest-story-makers"
sys.path.insert(0,str(SKILL/"scripts"))
import instruction as jeu


class EnqueteTests(unittest.TestCase):
    def setUp(self):
        self.d = jeu.lire(jeu.DOSSIER)

    def partie(self,*actions):
        e = jeu.Enquete(self.d)
        for action in actions:
            e.agir(action)
        return e

    def test_collection_et_dossier(self):
        fiches = []
        for n in (3,4,5):
            lot = jeu.lire(SKILL/"assets"/f"missions-{n:02}.json")
            self.assertEqual(len(lot),10)
            fiches.extend(lot)
        self.assertEqual([x["id"] for x in fiches],[f"Q{n:03}" for n in range(21,51)])
        self.assertEqual(len(set(x["titre"] for x in fiches)),30)
        self.assertEqual(fiches[0]["id"],self.d["id"])
        self.assertEqual(fiches[0]["titre"],self.d["titre"])
        for x in fiches:
            with self.subTest(id=x["id"]):
                self.assertNotEqual(x["signal"],x["alternative"])
                self.assertEqual(len(x["voies"]),2)
                for k in ("action","effet","retour"):
                    self.assertNotEqual(x["voies"][0][k],x["voies"][1][k])
                self.assertEqual(set(x["echec"]),{"cause","reprise","trace"})

    def test_vue_sans_corrige(self):
        v = self.partie("voir parka").vue()
        self.assertEqual(v["explication"],"")
        self.assertEqual(set(v["carnet"]),{"parka"})
        self.assertNotIn("verite",v["carnet"]["parka"])
        self.assertNotIn("auteur",v)
        self.assertNotIn("trajet",json.dumps(v["gestes"]))
        self.assertEqual(len(v["analyse"]["possibles"]),3)

    def test_deduction_independante_du_corrige(self):
        dist = jeu.distances(self.d)
        del self.d["auteur"]
        for p in self.d["suspects"].values():
            del p["trajet"]
        resultat = jeu.recouper(self.d,["givre","miroir"],dist)
        self.assertEqual(resultat["possibles"],["Lise"])
        self.assertEqual(resultat["alibis"]["Nadja"],[dict(indice="miroir",disponible=1,trajet_minimum=4)])

    def test_resolution_avant_briefing(self):
        e = self.partie("voir miroir","voir givre","accuser Lise","fin publier")
        self.assertLess(e.temps,self.d["briefing"])
        self.assertEqual(e.vue()["ordre"],"")
        self.assertEqual(e.vue()["explication"],self.d["conclusion"])
        self.assertIn(self.d["sorties"]["publier"]["retour"],e.dernier)
        self.assertEqual(e.commandes(),{})
        with self.assertRaises(ValueError):
            e.agir("fin secourir")

    def test_nom_juste_par_hasard(self):
        e = self.partie("accuser Lise")
        self.assertIsNone(e.retenu)
        self.assertNotIn("fin publier",e.commandes())
        self.assertEqual(e.erreurs,["Lise"])

    def test_fausse_piste_ne_bloque_pas(self):
        e = self.partie("voir parka","accuser Ivo","aller garage","voir treuil",
                        "aller fanal","voir miroir","accuser Lise","fin secourir")
        self.assertEqual(e.recouper()["declarations_contredites"],{"parka":["treuil"]})
        self.assertIn(self.d["sequelles"],e.dernier)
        self.assertEqual(e.fin,"secourir")

    def test_billet_faux_et_amorce_conditionnelle(self):
        e = self.partie("aller abri")
        self.assertNotIn("voir cuivre",e.commandes())
        e = self.partie("aller tribune","voir billet","aller fanal","aller abri","voir cuivre")
        self.assertEqual(e.recouper()["declarations_contredites"],{"billet":["cuivre"]})
        self.assertEqual(len(e.recouper()["possibles"]),3)

    def test_duree_egale_ne_suffit_pas(self):
        e = self.partie("voir parka","aller abri","voir reflet")
        self.assertEqual(e.recouper()["declarations_contredites"],{"parka":["reflet"]})
        self.assertEqual(e.recouper()["alibis"],{})

    def test_chemin_indirect_change_la_deduction(self):
        self.d["pistes"].append(["garage","lac",1])
        self.d["pistes"][1][2] = 2
        e = self.partie("aller abri","voir cire")
        self.assertEqual(e.dist["garage"]["fanal"],3)
        self.assertEqual(e.recouper()["alibis"],{})

    def test_verite_sur_mobile_sans_preuve_de_presence(self):
        e = self.partie("aller garage","voir vente")
        self.assertEqual(e.recouper()["alibis"],{})
        self.assertEqual(e.vue()["ordre"],self.d["ordre"])

    def test_expiration_a_la_fin_du_geste(self):
        e = self.partie("attendre","attendre","attendre")
        self.assertEqual(e.temps,11)
        self.assertNotIn("voir givre",e.commandes())
        self.assertTrue(e.vue()["pertes"])
        with self.assertRaises(ValueError):
            e.agir("voir givre")
        self.assertEqual(e.temps,11)
        e = self.partie("attendre","attendre","voir givre","attendre")
        self.assertIn("Ivo",e.recouper()["alibis"])
        self.assertFalse(e.vue()["pertes"])

    def test_epilogue_optionnel(self):
        e = self.partie("aller lac","voir fissure","voir plongee","aller fanal","aller garage",
                        "voir treuil","accuser Lise","fin publier")
        self.assertIn(self.d["indices"]["fissure"]["epilogue"],e.dernier)
        self.assertNotIn(self.d["sequelles"],e.dernier)

    def test_chaque_solution_annoncee_se_rejoue(self):
        a = jeu.audit(self.d)
        for k,attente,n in (("depart",0,6),("apres_pertes",4,4)):
            res = a[k]
            self.assertTrue(res["independantes"])
            self.assertEqual(res["avant_briefing"],not attente)
            self.assertEqual(len(res["minimum"]),n)
            for cas in res["minimum"]:
                e = self.partie(*(["attendre"]*attente+cas["actions"]))
                self.assertEqual(e.temps,cas["minute"])
                self.assertEqual(sorted(e.observations),cas["indices"])
                e.agir("accuser Lise")
                self.assertEqual(e.retenu,"Lise")

    def test_dossier_non_resoluble_apres_perte(self):
        for k in ("treuil","cire"):
            self.d["indices"][k]["exige"] = "givre"
        rapport = jeu.audit(self.d)
        self.assertTrue(rapport["depart"]["possible"])
        self.assertFalse(rapport["apres_pertes"]["possible"])

    def test_sources_communes(self):
        for p in self.d["indices"].values():
            p["source"] = "Même appareil"
        self.assertFalse(jeu.solutions(self.d)["independantes"])

    def test_exploration_limitee(self):
        with self.assertRaisesRegex(ValueError,"seuil"):
            jeu.solutions(self.d,limite=1)

    def test_refus_incoherences(self):
        for mutation in (
            lambda d:d["indices"]["reflet"].update(refute="vente"),
            lambda d:d["indices"]["reflet"].update(presence=["Ivo",1,"lac"]),
            lambda d:d["indices"]["parka"].update(exige="reflet"),
            lambda d:d["suspects"]["Ivo"]["trajet"].insert(1,[1,"garage"]),
            lambda d:d.update(auteur="Ivo"),
            lambda d:d["chronologie"][0].update(minute=8),
            lambda d:d["lieux"].update(ile="Île isolée"),
            lambda d:d["pistes"].append(["garage","fanal",1]),
            lambda d:d["pistes"][0].__setitem__(2,True),
        ):
            d = deepcopy(self.d)
            d["indices"]["reflet"]["exige"] = "parka"
            mutation(d)
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                jeu.verifier_dossier(d)

    def test_sauvegarde_par_rejeu(self):
        e = self.partie("voir parka","accuser Ivo","aller garage","voir treuil")
        j = e.sauvegarder()
        self.assertEqual(set(j),{"id","version","suite"})
        self.assertEqual(jeu.restaurer(self.d,j).vue(),e.vue())
        for ajout in (dict(version="obsolète"),dict(suite=["fin publier"]),dict(retenu="Ivo")):
            with self.assertRaises(ValueError):
                jeu.restaurer(self.d,dict(j,**ajout))

    def test_cli_sauver_reprendre_sans_ecraser(self):
        def cli(*args):
            return subprocess.run([sys.executable,"-B","-X","utf8",str(SKILL/"scripts"/"instruction.py"),*args],
                                  encoding="utf-8",capture_output=True,timeout=10)
        with tempfile.TemporaryDirectory() as dossier:
            path = str(Path(dossier)/"enquete.json")
            a = cli("--sauver",path,"voir miroir","voir givre")
            self.assertEqual(a.returncode,0,a.stderr)
            self.assertEqual(cli("--sauver",path,"attendre").returncode,2)
            b = cli("--reprendre",path,"accuser Lise","fin publier")
            self.assertEqual(b.returncode,0,b.stderr)
            self.assertEqual(json.loads(b.stdout)["fin"],"publier")


if __name__=="__main__":
    unittest.main()
