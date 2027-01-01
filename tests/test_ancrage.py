"""Vérifier l'origine des rapprochements et les invariants des fiches de mission."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]/".agents"/"skills"/"quest-story-makers"
sys.path.insert(0,str(SKILL/"scripts"))
from ancrage import analyser_jeu
from repertoire import ASSETS, FAMILLES, catalogue, chercher, fiche, reperage, verifier


def cli(script,*args):
    return subprocess.run([sys.executable,"-B","-X","utf8",str(SKILL/"scripts"/script),*args],
                          encoding="utf-8",capture_output=True,timeout=20)


class AncrageTests(unittest.TestCase):
    def setUp(self):
        rep = tempfile.TemporaryDirectory()
        self.addCleanup(rep.cleanup)
        self.root = Path(rep.name)/"jeu"
        self.root.mkdir()
        self.profil = dict(titre="Les rives",canon={"mer":"gelée"},roles=["marin"],lieux=["lac"],
                           verbes=["nager"],registres=["tragédie"],interdits=["chasse","clan"])

    def fichier(self,nom,contenu):
        chemin = self.root/nom
        chemin.parent.mkdir(parents=True,exist_ok=True)
        if isinstance(contenu,dict):
            contenu = json.dumps(contenu,ensure_ascii=False)
        chemin.write_text(contenu,encoding="utf-8")
        return chemin

    def test_huit_empreintes_avec_deux_canaux(self):
        cas = [
            ("Traque rituelle","hunt","honneur"),
            ("Opération de secours","squad","navette"),
            ("Survie itinérante","shelter","infectés"),
            ("Exploration de seuils","gate","coordonnées"),
            ("Enquête spectrale","ghost","enquête"),
            ("Équipage blindé","turret","équipage"),
            ("Poursuite temporelle","timeline","fugitif"),
            ("Comédie d’imposture","suspicion","caméra"),
        ]
        fiches = {m["id"]:m for m in catalogue()}
        for nom,code,bible in cas:
            with self.subTest(nom=nom):
                self.fichier("game.py",f"raise RuntimeError('Lecture seule')\n{code}_active = True")
                self.fichier("lore.md",f"# Règles du monde\n\n{bible} MON_SECRET_1234")
                result = analyser_jeu(self.root)
                self.assertEqual(result["orientation"],nom)
                self.assertEqual(result["statut"],"hypothèses")
                self.assertIsNone(result["canon"])
                angle = result["hypotheses"][0]
                self.assertEqual(angle["rapprochement"],fiches[angle["exemple"]]["geste"])
                self.assertEqual(angle["appui"],"croisé")
                self.assertEqual(angle["termes_distincts"],2)
                self.assertEqual({(p["fichier"],p["ligne"]) for p in angle["indices"]},
                                 {("game.py",2),("lore.md",3)})
                self.assertNotIn("MON_SECRET_1234",json.dumps(result))

    def test_aucun_indice(self):
        v = analyser_jeu(self.root)
        self.assertEqual(v["statut"],"inconnu")
        self.assertFalse(v["hypotheses"])
        self.assertIsNone(v["orientation"])

    def test_un_groupe_ne_suffit_pas(self):
        self.fichier("README.md","Chasse, traque, trophée, chasse.")
        self.assertFalse(analyser_jeu(self.root)["hypotheses"])

    def test_noms_composes_et_doublons(self):
        self.fichier("player.cs","void HuntPrey() {}\nvoid huntPrey() {}")
        v = analyser_jeu(self.root)["hypotheses"][0]
        self.assertEqual(v["appui"],"à confirmer")
        self.assertEqual(v["termes_distincts"],2)
        self.assertEqual(len(v["indices"]),2)
        self.assertEqual(set(i["ligne"] for i in v["indices"]),{1})

    def test_sans_faux_positifs_par_sous_chaine(self):
        self.fichier("lore.md","Le chasseur clandestin jouera de l’orgue.")
        self.assertFalse(analyser_jeu(self.root)["hypotheses"])

    def test_negations_proches(self):
        for phrase in ("sans chasse","aucune chasse","pas de chasse","no hunt","without hunt"):
            with self.subTest(phrase=phrase):
                self.fichier("lore.md",f"Le clan du nord. {phrase}.")
                self.assertFalse(analyser_jeu(self.root)["hypotheses"])

    def test_commentaires_et_tests_ecartes(self):
        self.fichier("game.py","  # chasse clan")
        self.fichier("player.ts"," // soupçon caméra\n/* chasse clan */")
        self.fichier("lore.md","<!-- chasse clan -->")
        self.fichier("tests/quest.py","hunt_prey()")
        self.fichier("spec/main.gd","chasse_clan()")
        self.fichier("node_modules/main.js","huntPrey()")
        self.fichier(".agents/quest.md","chasse clan")
        v = analyser_jeu(self.root)
        self.assertFalse(v["hypotheses"])
        self.assertNotIn(".agents/quest.md",v["lus"])
        self.assertNotIn("node_modules/main.js",v["lus"])

    def test_interdits_du_profil_non_recycles(self):
        self.fichier("identite.json",self.profil)
        v = analyser_jeu(self.root)
        self.assertEqual(v["canon"],self.profil)
        self.assertFalse(v["hypotheses"])
        self.fichier("game.py","chasse_clan()")
        self.assertIsNone(analyser_jeu(self.root)["orientation"])

    def test_deux_profils_divergents(self):
        self.fichier("identite.json",self.profil)
        self.fichier("world/identite.json",dict(self.profil,canon={"mer":"ouverte"}))
        self.fichier("lore.md","tourelle et tireur")
        v = analyser_jeu(self.root)
        self.assertEqual(v["statut"],"conflit")
        self.assertIsNone(v["orientation"])
        self.assertTrue(v["conflits"])

    def test_profil_explicitement_fourni(self):
        p = self.fichier("mon-profil.json",self.profil)
        self.fichier("lore.md","Chasse et clan")
        v = analyser_jeu(self.root,sources=["lore.md"],profil=p)
        self.assertEqual(v["canon"],self.profil)
        self.assertEqual(v["lus"],["lore.md"])
        self.assertIsNone(v["orientation"])

    def test_egalite_et_preference_pour_appui_croise(self):
        self.fichier("lore.md","chasse clan, navette escouade")
        self.assertIsNone(analyser_jeu(self.root)["orientation"])
        self.fichier("lore.md","chasse clan trophée, navette escouade")
        self.assertEqual(analyser_jeu(self.root)["orientation"],"Traque rituelle")
        self.fichier("player.cs","void ActiverNavette() {}")
        self.assertEqual(analyser_jeu(self.root)["orientation"],"Opération de secours")

    def test_limite_ne_masque_pas_une_lecture_partielle(self):
        self.fichier("bible.md","chasse clan")
        self.fichier("world.json",{"nom":"nuage"})
        v = analyser_jeu(self.root,limite=1)
        self.assertEqual(v["hors_limite"],["world.json"])
        self.assertTrue(v["hypotheses"])
        self.assertEqual(v["statut"],"partiel")
        self.assertIsNone(v["orientation"])
        for n in (False,0,-1):
            with self.assertRaises(ValueError):
                analyser_jeu(self.root,limite=n)

    def test_source_absente_hors_depot_trop_lourde_ou_profil_invalide(self):
        self.fichier("../voisin.md","horde et faim")
        self.fichier("game.py","hunt_prey()")
        self.fichier("lore.md"," " * 2_000_001)
        self.fichier("identite.json",'{"titre": "A", "titre": "B"}')
        for path in ("absent.md","../voisin.md","lore.md","identite.json"):
            with self.subTest(path=path):
                v = analyser_jeu(self.root,sources=[path,"game.py"])
                self.assertEqual(v["statut"],"partiel")
                self.assertIsNone(v["orientation"])
                self.assertEqual(v["lus"],["game.py"])
                self.assertTrue(v["non_lus"])

    def test_cli_sources_ciblees_et_limite_invalide(self):
        self.fichier("arc.ink","fugitif à travers chaque époque")
        self.fichier("game.py","hunt_prey()")
        a = cli("ancrage.py",str(self.root),"--source","arc.ink")
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertEqual(json.loads(a.stdout)["orientation"],"Poursuite temporelle")
        self.assertEqual(cli("ancrage.py",str(self.root),"--limite","0").returncode,2)


class RepertoireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lot = catalogue()

    def test_distribution_et_recherche(self):
        self.assertEqual(len(self.lot),100)
        self.assertEqual([x["id"] for x in self.lot],[f"Q{i:03}" for i in range(1,101)])
        self.assertEqual(len(set(FAMILLES)),10)
        for f in FAMILLES:
            self.assertEqual(len(chercher(self.lot,famille=f)),10)
        self.assertEqual(chercher(self.lot,"FANAL fantomes","enquetes","doute"),[fiche("q021")])
        self.assertEqual(chercher(self.lot,"FANAL fantomes","traques"),[])
        self.assertFalse(chercher(self.lot,"fanal introuvable_comme_terme"))
        with self.assertRaises(ValueError):
            fiche("Q999")

    def test_reperage_essaie_les_deux_signaux(self):
        for m in self.lot:
            with self.subTest(mission=m["id"]):
                v = reperage(m)
                self.assertEqual(v["retour_apres_absence"],m["absence"])
                self.assertEqual(v["verdict"].casefold(),"à essayer en jeu")
                self.assertEqual(len(v["essais"]),2)
                a,b = v["essais"]
                self.assertEqual((a["masquer"],a["conserver"]),(m["signal"],m["alternative"]))
                self.assertEqual((b["masquer"],b["conserver"]),(m["alternative"],m["signal"]))
                self.assertEqual(a["intention_a_comparer_apres"],m["geste"])

    def test_fiche_incomplete_ou_artificielle(self):
        for changer in (
            lambda m:m.pop("geste"),
            lambda m:m.update(titre="  "),
            lambda m:m.update(id="Q099"),
            lambda m:m.update(signal="Voir le marqueur de quête dans le ciel."),
            lambda m:m.update(alternative="Clignotement de la minicarte."),
            lambda m:m.update(alternative=m["signal"].upper()),
            lambda m:m.update(besoins=m["besoins"][:1]),
            lambda m:m.update(tests=["A","a"]),
            lambda m:m["voies"][1].update(retour=m["voies"][0]["retour"]),
            lambda m:m["echec"].pop("trace"),
        ):
            m = deepcopy(self.lot[0])
            del m["famille"]
            changer(m)
            with self.subTest(changer=changer),self.assertRaises(ValueError):
                verifier(m,1)

    def test_catalogue_corrompu_et_copie_inter_familles(self):
        with tempfile.TemporaryDirectory() as dossier:
            rep = Path(dossier)
            for p in ASSETS.glob("missions-??.json"):
                (rep/p.name).write_bytes(p.read_bytes())
            p = rep/"missions-10.json"
            lot = json.loads(p.read_text(encoding="utf-8-sig"))
            for k in ("titre","geste","replique","absence"):
                modifie = deepcopy(lot)
                modifie[-1][k] = self.lot[0][k].upper()
                p.write_text(json.dumps(modifie),encoding="utf-8")
                with self.subTest(champ=k),self.assertRaises(ValueError):
                    catalogue(rep)
            p.write_text(json.dumps(lot[:-1]),encoding="utf-8")
            with self.assertRaises(ValueError):
                catalogue(rep)

    def test_cli_resume_detail_et_reperage(self):
        for args,champ in (((),"famille"),(("--details",),"voies"),(("--reperage",),"essais")):
            v = cli("repertoire.py","Q021","--famille","enquetes",*args)
            self.assertEqual(v.returncode,0,v.stderr)
            liste = json.loads(v.stdout)
            self.assertEqual([x["id"] for x in liste],["Q021"])
            self.assertIn(champ,liste[0])


if __name__=="__main__":
    unittest.main()
