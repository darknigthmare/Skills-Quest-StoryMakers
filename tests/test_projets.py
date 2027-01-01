"""Campagnes anonymisées et recommandations sur des mondes fictifs, sans dépendance réseau."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

S=Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers/scripts"
sys.path.insert(0,str(S))
from conseiller import ANGLES, preparer, selection
from projets import campagne, controle, manifeste
import reperes


def monde():
    return dict(titre="Les auréoles de cuivre",
                regles={"lumière":"une étincelle par matin"},
                actions={"polir":{"confirme":True},
                         "déplier":{"confirme":True,"requiert":["éventail"]},
                         "briser":{"interdit":True}},
                carte={"lieux":["verrière","lanterne"],"liaisons":[
                    {"de":"verrière","vers":"lanterne","requiert":["éventail"]}]})


def scene():
    return dict(id="P1",titre="Midi à mi-hauteur",role="orfèvre",lieu="verrière",
                amorce="Le cadran montre deux soleils.",obstacle="La lanterne tourne dans le vent.",
                absence="Le vitrail noircit.",indices=["Un reflet tombe hors du cadran."],
                regles={"lumière":"une étincelle par matin"},voies=[
                    dict(id="p",geste="polir",texte="Polir la face nord.",effet="Le soleil se dédouble.",
                         retour="Les écoliers lisent sur le mur."),
                    dict(id="d",geste="déplier",texte="Déplier la toile sous le reflet.",
                         vers="lanterne",requiert=["éventail"],effet="La lanterne projette le ciel.",
                         retour="Le grenier devient un observatoire.")])


def corpus():
    def cas(i,jeu,verbes,genre="optique",role="orfèvre",mode="solo"):
        return dict(id="Z"+str(i),jeu=jeu,situation="Leçon "+str(i),genres=[genre],roles=[role],
                    modes=[mode],verbes=verbes,observation="La brume absorbe les reflets.",
                    principe="Une ombre déplaçable révèle la position du soleil.",
                    transposition="Tendre une bâche entre deux pans de mur.",
                    risque="Les deux directions paraissent identiques.",
                    essai="Masquer la boussole.",sources=[dict(titre="Exemple fictif",
                                                        url="https://example.org/cas/"+str(i))])
    return dict(version=1,genres=[dict(id="optique",nom="Optique",question="Où va le reflet ?"),
                                  dict(id="fuite",nom="Fuite",question="Qui voit la sortie ?")],
                cas=[cas(1,"Mille feux",["polir","déplier"]),cas(2,"Mille feux",["polir"]),
                     cas(3,"Lanterne pâle",["éclairer"],role="veilleur"),
                     cas(4,"Lueur",["polir","déplier","briser"]),cas(5,"La trappe",["fuir"],"fuite"),
                     cas(6,"Lueur",["relayer"],mode="duo")])


class Dossiers(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.r=Path(temp.name)
        self.a=self.r/"domaine-secret"
        self.a.mkdir()
        self.b=self.r/"deuxieme"
        self.b.mkdir()
        (self.a/"notes-privees.md").write_text("Nom de travail confidentiel · secret-882",encoding="utf-8")
        self.projet=dict(racine=str(self.a),sources=["notes-privees.md"],profil=monde())

    def fichier(self,data):
        f=self.r/"confidentiel.json"
        f.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
        return f

    def commande(self,script,*args):
        return subprocess.run([sys.executable,"-B","-X","utf8",str(S/(script+".py")),*map(str,args)],
                              cwd=self.b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              encoding="utf-8",timeout=30)


class Multiples(Dossiers):
    def test_isoler_les_univers(self):
        a=dict(self.projet,sondes=[dict(besoin=dict(actions=["polir"]),attendu="compatible")])
        b=deepcopy(a)
        b["racine"]=str(self.b)
        b["sources"]=[]
        b["profil"]["actions"]["polir"]={"interdit":True}
        b["sondes"][0]["attendu"]="incompatible"
        r=campagne([a,b,a])
        self.assertEqual((r["anomalies"],r["controles"]),(0,3))
        self.assertEqual([x["sondes"][0] for x in r["projets"]],["compatible","incompatible","compatible"])

    def test_synthese_sans_noms_ni_contenus(self):
        p=dict(self.projet,scenes=[dict(scene=scene(),attendu="proposable",nombre_voies=1)],
               sondes=[dict(besoin=dict(regles={"lumière":"en plein jour"}),attendu="incompatible")])
        r=campagne([p])
        self.assertEqual((r["controles"],r["anomalies"]),(2,0))
        extrait=json.dumps(r,ensure_ascii=False)
        for t in (self.a.name,"notes-privees","secret-882","lumière","verrière","orfèvre","éventail",
                  "Midi à mi-hauteur","polir","déplier","rapport_local","juridiction"):
            self.assertNotIn(t,extrait)
        local=json.dumps(campagne([p],details=True),ensure_ascii=False)
        for t in ("notes-privees","rapport_local","lumière","polir","Midi à mi-hauteur"):
            self.assertIn(t,local)

    def test_une_erreur_ne_masque_pas_les_autres(self):
        lot=[dict(racine=str(self.r/"nom-prive-introuvable")),None,
             dict(self.projet,profil={"champ-indesirable":"source-interne"}),self.projet]
        r=campagne(lot)
        self.assertEqual([v["numero"] for v in r["projets"]],[1,2,3,4])
        self.assertEqual(r["anomalies"],3)
        self.assertEqual(r["projets"][-1]["verdict"],"inventaire seul")
        self.assertNotIn("nom-prive",json.dumps(r))
        self.assertNotIn("champ-indesirable",json.dumps(r))
        self.assertIn("detail_local",campagne(lot,True)["projets"][0])

    def test_sondes_de_droit_et_de_trajet(self):
        requis=dict(actions=["déplier"],depart="verrière",arrivee="lanterne")
        p=dict(self.projet,attendus=dict(statut="lu",actions=3,liaisons=1),
               sondes=[dict(besoin=requis,attendu="à vérifier"),
                       dict(besoin=dict(requis,acquis=[]),attendu="incompatible"),
                       dict(besoin=dict(requis,acquis=["éventail"]),attendu="compatible"),
                       dict(besoin=dict(actions=["briser"]),attendu="incompatible")])
        self.assertEqual(controle(p)["verdict"],"conforme aux attentes")

    def test_filtrer_les_voies(self):
        p=dict(self.projet,scenes=[dict(scene=scene(),attendu="proposable",nombre_voies=1),
                                   dict(scene=scene(),attendu="proposable",acquis=["éventail"],nombre_voies=2)])
        r=controle(p)
        self.assertFalse(r["ecarts"])
        self.assertEqual([x["voies"] for x in r["scenes"]],[1,2])

    def test_identifier_chaque_ecart(self):
        p=dict(self.projet,attendus=dict(actions=14),
               sondes=[dict(besoin=dict(actions=["polir"]),attendu="incompatible")],
               scenes=[dict(scene=scene(),attendu="suspendu")])
        r=controle(p)
        self.assertEqual(r["ecarts"],["actions","sonde 1","scène 1"])
        self.assertEqual(r["verdict"],"écart")

    def test_projet_vide_et_source_absente(self):
        a,b=campagne([dict(racine=str(self.b)),dict(self.projet,sources=["introuvable.md"])])["projets"]
        self.assertEqual([a["lecture"]["statut"],b["lecture"]["statut"]],["vide","partiel"])
        self.assertEqual(a["verdict"],"à revoir")

    def test_pas_d_execution(self):
        (self.a/"game.py").write_text("raise RuntimeError('EXÉCUTÉ')",encoding="utf8")
        r=controle(dict(self.projet,sources=["game.py"]))
        self.assertEqual(r["lecture"]["lus"],1)

    def test_attendus_mal_formes(self):
        for mod in (dict(attendus={"lus":True}),dict(attendus={"niveaux":{}}),dict(attendus={"mystere":2}),
                    dict(sondes=[{"attendu":"oui"}]),dict(scenes=[{}]),dict(sources=["source","source"]),
                    dict(profil="secret.md"),dict(export=True)):
            with self.subTest(mod=mod),self.assertRaises(ValueError):
                controle(dict(self.projet,**mod))

    def test_aucun_champ_faux_ne_vaudra_une_liste_vide(self):
        for invalide in ({}, "", False, None):
            for cle in ("sondes","scenes"):
                with self.subTest(cle=cle,invalide=invalide),self.assertRaises(ValueError):
                    controle(dict(self.projet,**{cle:invalide}))

    def test_rejeter_booleen_pour_nombre_de_voies_et_autres_incorrect(self):
        for donnees in (dict(nombre_voies=True),dict(nombre_voies=-1),dict(nombre_voies=1.0),dict(autres={})):
            essai=dict(scene=scene(),attendu="proposable",**donnees)
            with self.subTest(donnees=donnees),self.assertRaises(ValueError):
                controle(dict(self.projet,scenes=[essai]))

    def test_details_locaux_en_option_uniquement(self):
        f=self.fichier({"projets":[self.projet]})
        normal=self.commande("projets","--manifeste",f)
        local=self.commande("projets","--manifeste",f,"--details-locaux")
        self.assertEqual((normal.returncode,local.returncode),(0,0))
        self.assertNotIn("notes-privees",normal.stdout+normal.stderr)
        self.assertIn("notes-privees",local.stdout)
        self.assertIn("rapport_local",json.loads(local.stdout)["projets"][0])

    def test_manifeste_relatif_et_commande(self):
        f=self.fichier(dict(projets=[dict(self.projet,racine=self.a.name,attendus={"lus":1})]))
        self.assertEqual(Path(manifeste(f)[0]["racine"]).resolve(),self.a.resolve())
        r=self.commande("projets","--manifeste",f)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)["anomalies"],0)
        self.assertNotIn(self.a.name,r.stdout+r.stderr)

    def test_manifeste_invalide_sans_divulgation(self):
        for objet in ([],{"projets":[]},{"projets":"domaine-secret"},{"projets":[{}],"cache":"privé"}):
            f=self.fichier(objet)
            r=self.commande("projets","--manifeste",f)
            self.assertEqual(r.returncode,2)
            self.assertNotIn("confidentiel",r.stderr)
            self.assertNotIn(self.a.name,r.stderr)

    def test_cle_repetee_dans_manifeste(self):
        f=self.fichier({})
        f.write_text('{"projets":[],"projets":[{}]}',encoding="utf8")
        with self.assertRaises(ValueError):
            manifeste(f)

    def test_statut_et_options_exclusives(self):
        f=self.fichier({"projets":[self.projet]})
        self.assertEqual(self.commande("projets",self.a,"--manifeste",f).returncode,2)
        r=self.commande("projets",self.b)
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)["anomalies"],1)


class Rapprochements(Dossiers):
    def test_les_orientations_du_guide_menent_a_un_genre(self):
        d=reperes.charger()
        for angle,genres in ANGLES.items():
            self.assertTrue(selection(d,genres,[],[]),angle)

    def test_priorite_du_geste_et_diversite_des_jeux(self):
        d=reperes.verifier(corpus())
        voisins=selection(d,["optique"],["polir","deplier"],["BRISER"],maximum=4)
        self.assertEqual([v["id"] for v in voisins],["Z1","Z3","Z6","Z2"])
        self.assertEqual(voisins[0]["gestes_communs"],["polir","déplier"])
        self.assertNotIn("transposition",voisins[0])

    def test_roles_modes_et_refus(self):
        r=selection(corpus(),["optique"],[],["briser"],role="orfevre",mode="SOLO")
        self.assertEqual([v["id"] for v in r],["Z1","Z2"])
        self.assertEqual(selection(corpus(),[],[],[]),[])
        self.assertEqual(selection(corpus(),[],[],[],mode="inconnu"),[])

    def test_maximum_et_genre_inconnus(self):
        for maximum in (0,-1,True,21):
            with self.assertRaises(ValueError):
                selection(corpus(),[],[],[],maximum=maximum)
        with self.assertRaises(ValueError):
            selection(corpus(),["inconnu"],[],[])

    def test_dossier_inconnu_ne_devine_pas_le_genre(self):
        r=preparer(self.b,corpus=corpus())
        self.assertIsNone(r["orientation"])
        self.assertFalse(r["cas"] or r["gestes"] or r["axes"])
        self.assertTrue(r["a_preciser"])

    def test_orientation_confirmee_par_un_choix_explicite(self):
        r=preparer(self.b,profil=monde(),genres=["optique"],corpus=corpus(),scenes=[scene()])
        self.assertEqual(r["axes"],["optique"])
        self.assertEqual(set(r["gestes"]),{"polir"})
        self.assertEqual(r["interdits"],["briser"])
        self.assertEqual(len(r["simulations"][0]["voies"]),1)
        r=preparer(self.b,profil=monde(),genres=["optique"],acquis=["éventail"],corpus=corpus())
        self.assertIn("déplier",r["gestes"])

    def test_automatique_et_surcharge_du_genre(self):
        (self.b/"README.md").write_text("Chasse, proie, rite.",encoding="utf8")
        r=preparer(self.b)
        self.assertEqual(r["orientation"],"Traque rituelle")
        self.assertTrue(r["appuis"] and r["cas"])
        r=preparer(self.b,genres=["fuite"],corpus=corpus())
        self.assertEqual([v["id"] for v in r["cas"]],["Z5"])

    def test_angle_automatique_hors_du_corpus_personnalise(self):
        (self.b/"README.md").write_text("Chasse, proie, rite.",encoding="utf8")
        r=preparer(self.b,corpus=corpus())
        self.assertEqual(r["orientation"],"Traque rituelle")
        self.assertFalse(r["axes"] or r["cas"])
        self.assertTrue(r["a_preciser"])
        with self.assertRaises(ValueError):
            preparer(self.b,corpus=corpus(),genres=["traque"])

    def test_un_projet_partiel_ne_fixe_pas_orientation(self):
        (self.b/"README.md").write_text("Chasse, proie, rite.",encoding="utf8")
        r=preparer(self.b,sources=["README.md","absent.md"])
        self.assertIsNone(r["orientation"])
        self.assertEqual(r["inventaire"]["statut"],"partiel")

    def test_corpus_local_et_commande(self):
        f=self.fichier(corpus())
        r=self.commande("conseiller",self.b,"--genre","optique","--mode","duo","--corpus",f)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual([v["id"] for v in json.loads(r.stdout)["cas"]],["Z6"])
