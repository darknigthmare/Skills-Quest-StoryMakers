from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers/scripts"
sys.path.insert(0, str(SCRIPTS))
import reperes as r


class Reperes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = r.charger()

    def test_socle(self):
        b = r.bilan(self.d)
        self.assertGreaterEqual(b["reperes"],48)
        self.assertGreaterEqual(b["jeux"],39)
        self.assertGreaterEqual(b["urls"],45)
        self.assertGreaterEqual(len(b["genres"]),27)
        self.assertTrue(all(b["genres"].values()))
        self.assertTrue({"raid","conquete","evenement","asymetrie","simulation","extraction"} <= set(b["genres"]))

    def test_chaque_reference_distingue_cas_et_transposition(self):
        for k in ("id","transposition","essai","risque","principe"):
            self.assertEqual(len({r.cle(c[k]) for c in self.d["cas"]}),len(self.d["cas"]))
        for c in self.d["cas"]:
            self.assertNotEqual(c["observation"],c["transposition"])
            self.assertTrue(all(s["url"].startswith("https://") for s in c["sources"]))

    def test_chasse_et_pistage(self):
        a=r.chercher(self.d,genre="chasse")
        self.assertEqual(a,r.chercher(self.d,genre="Traque"))
        self.assertEqual(a,r.chercher(self.d,genre="Chasse et pistage"))
        self.assertIn("Predator: Hunting Grounds",{c["jeu"] for c in a})
        self.assertIn("theHunter: Call of the Wild",{c["jeu"] for c in a})

    def test_recherche_multicritere(self):
        a=r.chercher(self.d,mots="émotion musiquesoon",genre="performance")
        self.assertFalse(a)
        a=r.chercher(self.d,mots="alien DETECTEUR",mode="solo",role="survivant",verbe="sonder")
        self.assertEqual([x["id"] for x in a],["R005"])
        self.assertEqual(r.chercher(self.d,"R005"),a)
        self.assertFalse(r.chercher(self.d,"R005",mode="MMO"))

    def test_genre_inconnu_ou_ambigu(self):
        for genre in ("automoteur inconnu","et"):
            with self.assertRaises(ValueError):
                r.chercher(self.d,genre=genre)

    def test_classes_de_roles(self):
        self.assertTrue(r.chercher(self.d,genre="raid",mode="MMO",role="soigneur"))
        self.assertTrue(r.chercher(self.d,genre="asymetrie",role="poursuivant"))
        self.assertTrue(r.chercher(self.d,genre="simulation",role="pilote"))
        self.assertTrue(r.chercher(self.d,genre="extraction",mode="solo"))

    def test_profil_compare_d_autres_genres_sans_inventer(self):
        p={"modes":["solo"],"genres":["chasse"],"verbes":["pister","anticiper","observer"],"interdits":["courir"]}
        avant=deepcopy(p)
        res=r.recommander(self.d,p)
        self.assertEqual(r.recommander(self.d,p),res)
        self.assertEqual(p,avant)
        self.assertEqual(res["pistes"][0]["cas"]["id"],"R010")
        self.assertIn("accompagner",res["pistes"][1]["gestes_a_verifier"])
        for x in res["pistes"]:
            self.assertTrue(x["questions"])
            self.assertIn("solo",x["correspondances"]["modes"])
            self.assertTrue(x["correspondances"]["verbes"])
            self.assertNotIn("courir",x["cas"]["verbes"])
            self.assertEqual(x["statut"],"piste à adapter")

    def test_profils_trop_larges(self):
        for p in (None, {}, {"verbe":["voir"]}, {"modes":["MMO"]}, {"roles":"marin"}, {"genres":["alpinisme"]},
                  {"verbes":["pister"],"interdits":["Pister"]},
                  {"genres":["traque"],"interdits":["Chasse et pistage"]}):
            with self.assertRaises(ValueError):
                r.recommander(self.d,p)
        for nombre in (0,-1,True,2.1):
            with self.assertRaises(ValueError):
                r.recommander(self.d,{"roles":["vigie"]},nombre)

    def test_aucun_candidat(self):
        b=r.recommander(self.d,{"verbes":["plier le temps"]},nombre=7)
        self.assertFalse(b["pistes"])
        self.assertEqual(b["manquants"],7)
        self.assertEqual(len(b["exclus"]),len(self.d["cas"]))

    def test_interdit_prioritaire(self):
        p={"genres":["horreur"],"interdits":["sonder"]}
        b=r.recommander(self.d,p,nombre=100)
        self.assertEqual(b["exclus"]["R005"],"facette interdite")
        self.assertTrue(all("sonder" not in x["cas"]["verbes"] for x in b["pistes"]))

    def test_url_navigable_et_sans_identifiants(self):
        for url in (None,"file:///a","javascript:alert(1)","https://user@jeu.test/","https://jeu.test:xyz/",
                    "https://jeu.test/ un", "https://jeu.test\\traque","https://[","http://jeu.test"):
            self.assertFalse(r.source_valide(url))
        self.assertTrue(r.source_valide("https://jeu.test/articles/1?choix=coop&langue=fr"))

    def test_erreurs_de_corpus(self):
        for k,v in (("id","r-aa"),("id",1),("titre","t"),("verbes",["pister","Pister"]),
                    ("sources",[]),("sources",[{"url":"https://exemple.com"}]),
                    ("sources",[{"url":"file:///x","titre":"local"}]),("genres",["autres"]),("roles","solo"),
                    ("situation",""),("observation","    "),("principe",None),("essai","invalide\ufffd")):
            x=deepcopy(self.d)
            x["cas"][0][k]=v
            with self.assertRaises(ValueError):
                r.verifier(x)
        for k,v in (("version",True),("genres",{}),("cas",[]),("version",2)):
            with self.assertRaises(ValueError):
                r.verifier({**self.d,k:v})

    def test_ajouter_genre_et_cas_sans_modifier(self):
        exemple=deepcopy(self.d["cas"][0])
        exemple.update(id="PORT-7",jeu="Le pont mobile",situation="La régate des pêcheurs",genres=["regate","simulation"])
        ajout=dict(version=1,genres=[dict(id="regate",nom="Course à la voile",question="Quel vent change la route ?")],cas=[exemple])
        x=r.completer(self.d,ajout)
        self.assertEqual(r.chercher(x,genre="régate"),[exemple])
        self.assertEqual(len(x["cas"]),len(self.d["cas"])+1)
        self.assertNotIn("regate",r.bilan(self.d)["genres"])
        with self.assertRaises(ValueError):
            r.completer(x,ajout)

    def test_collisions_de_corpus(self):
        for k,v in [("genres",[dict(id="nouveau",nom="Traque",question="Quel sentier ?")]),
                    ("cas",[self.d["cas"][0]]),("cas",[{**self.d["cas"][0],"id":"CUSTOM1"}])]:
            with self.assertRaises(ValueError):
                r.completer(self.d,{"version":1,"genres":[],"cas":[],k:v})

    def test_cles_json_dupliquees(self):
        with tempfile.TemporaryDirectory() as dossier:
            f=Path(dossier)/"test.json"
            f.write_text('{"cas":[],"cas":[]}',encoding="utf-8")
            with self.assertRaises(ValueError):
                r.charger(f)

    def test_cli_hors_dossier(self):
        with tempfile.TemporaryDirectory() as dossier:
            f=Path(dossier)/"profil.json"
            f.write_text(json.dumps({"genres":["traque"],"verbes":["pister"]}),encoding="utf-8-sig")
            base=[sys.executable,"-X","utf8","-B",str(SCRIPTS/"reperes.py")]
            p=subprocess.run(base+["--profil",str(f),"--nombre","1"],capture_output=True,cwd=dossier)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(len(json.loads(p.stdout)["pistes"]),1)
            p=subprocess.run(base+["--profil",str(f),"--role","médecin"],capture_output=True,cwd=dossier)
            self.assertEqual(p.returncode,2)
