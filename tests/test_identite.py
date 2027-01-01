"""Contraintes du jeu, sources, génération reproductible et cohérence des suites."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

S = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from direction import examiner
from histoires import appliquer, carnet, generer, suites
from identite import analyser, charger, evaluer, verifier_profil
from parcours import audit, depart, options


class Identite(unittest.TestCase):
    def setUp(self):
        self.p=charger(S/"assets/identite.json")

    def test_lois_et_gestes(self):
        self.assertEqual(evaluer(self.p,{"verbes":["devier"],"roles":["Pilote"]})["statut"],"compatible")
        diagnostic=evaluer(self.p,{"canon":{"energie":"réserve infinie"},"verbes":["téléportation"]})
        self.assertEqual(len(diagnostic["conflits"]),2)
        self.assertEqual(diagnostic["statut"],"incompatible")
        self.assertEqual(evaluer(self.p,{"verbes":["lire les pensées"]})["statut"],"à vérifier")

    def test_indice_sans_transcription(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"bible.md").write_text("### Local\nLe pilote doit freiner devant la cabine.",encoding="utf-8")
            (p/"mission.js").write_text("// magie\nlet x='présenter le badge';",encoding="utf-8")
            (p/"node_modules").mkdir()
            (p/"node_modules/quest.js").write_text("horreur",encoding="utf-8")
            r=analyser(t)
            self.assertEqual(r["statut"],"indices seuls")
            self.assertEqual(len(r["lus"]),2)
            self.assertIn({"axe":"role","terme":"pilote","fichier":"bible.md","ligne":2},r["indices"])
            self.assertNotIn("doit freiner",str(r))
            self.assertIsNone(r["profil"])
            self.assertEqual(analyser(t,limite=1)["statut"],"partiel")

    def test_profils_incompatibles(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"identite.json").write_text(json.dumps(self.p),encoding="utf-8")
            self.assertEqual(analyser(t)["statut"],"déclaré")
            self.p["canon"]["monde"]="ailleurs"
            (p/"jeu.identite.json").write_text(json.dumps(self.p),encoding="utf-8")
            self.assertEqual(analyser(t)["statut"],"conflit")

    def test_pas_de_sortie_du_depot(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"jeu").mkdir()
            (p/"bible.md").write_text("pilote",encoding="utf-8")
            r=analyser(p/"jeu",["../bible.md"])
            self.assertEqual(r["statut"],"partiel")
            self.assertFalse(r["indices"])

    def test_profil_impossible(self):
        self.p["interdits"].append("Piloter")
        with self.assertRaises(ValueError):
            verifier_profil(self.p)


class Histoires(unittest.TestCase):
    def setUp(self):
        self.p=charger(S/"assets/identite.json")
        self.d=charger(S/"assets/histoires.json")
        self.e=self.d["etats"]["serres"]

    def lot(self,e=None,graine=42):
        r=generer(self.d,self.p,self.e if e is None else e,graine,30)
        return {h["id"]:h for h in r["contrats"]}

    def test_histoire_depuis_deux_choix(self):
        a,b=suites("serres"),suites("quais")
        self.assertTrue(len(a)>=3 and len(b)>=3)
        self.assertTrue(set(h["id"] for h in a).isdisjoint(h["id"] for h in b))
        self.assertTrue(all(set(h)=={"id","titre","accroche","geste","consequence"} for h in a+b))
        with self.assertRaises(ValueError):
            suites("autre")

    def test_reproductible_et_variable(self):
        avant=deepcopy(self.e)
        self.assertEqual(self.lot(),self.lot())
        variantes={self.lot(graine=i)["haleine"]["approche"] for i in range(12)}
        self.assertGreater(len(variantes),1)
        self.assertEqual(self.e,avant)

    def test_reaction_a_la_faune_et_aux_liens(self):
        self.e["faits"].remove("faune")
        self.e["liens"]["Nève"]=-1
        self.assertNotIn("racines",self.lot())
        self.assertNotIn("poele",self.lot())
        self.assertEqual(self.lot()["haleine"]["approche"],"brume")

    def test_contradiction_du_monde(self):
        self.e["faits"].append("ligne")
        with self.assertRaises(ValueError):
            self.lot()

    def test_geste_absent_et_univers_incompatible(self):
        self.p["verbes"].remove("écouter")
        self.assertNotIn("haleine",self.lot())
        self.p["canon"]["monde"]="orbite"
        with self.assertRaises(ValueError):
            self.lot()

    def test_cout_et_offre_perimee(self):
        h=self.lot()["haleine"]
        with self.assertRaises(ValueError):
            appliquer(self.e,h,"renfort")
        suite=appliquer(self.e,h,"renfort",True)
        self.assertEqual(suite["stock"][h["cout"]],0)
        self.assertNotIn("haleine",self.lot(suite))
        with self.assertRaises(ValueError):
            appliquer(suite,h,"renfort",True)

    def test_sans_ressources(self):
        self.e["stock"]={}
        for h in self.lot().values():
            self.assertIsNone(h["cout"])
            self.assertNotIn("renfort",h["issues"])
            self.assertEqual(audit(h["graphe"])["fins"],2)
            self.assertEqual(examiner(carnet(self.p,h))["voies"],2)

    def test_choix_qui_engendre_une_suite(self):
        for etat,incident,issue,suite in (("serres","haleine","couper","germe"),
                                          ("quais","aiguille","larguer","échelle")):
            e=self.d["etats"][etat]
            lot=self.lot(e)
            self.assertNotIn(suite,lot)
            suivant=appliquer(e,lot[incident],issue)
            self.assertIn(suite,self.lot(suivant))
            self.assertNotIn(incident,self.lot(suivant))

    def test_service_suspendu_jusqua_reparation(self):
        e=self.d["etats"]["quais"]
        bloque=appliquer(e,self.lot(e)["aiguille"],"larguer")
        self.assertEqual(list(self.lot(bloque)),["échelle"])
        contrat=self.lot(bloque)["échelle"]
        for issue in contrat["issues"]:
            libre=appliquer(bloque,contrat,issue,aider=issue=="renfort")
            self.assertNotIn("patins_perdus",libre["faits"])
            self.assertIn("loge",self.lot(libre))
            self.assertNotIn("échelle",self.lot(libre))
        soir=appliquer(e,self.lot(e)["fret"],"passer")
        self.assertNotIn("aiguille",self.lot(soir))

    def test_epuisement_sans_remplissage(self):
        r=generer(self.d,self.p,self.e,nombre=18)
        self.assertEqual(r["manquants"],14)
        e=self.e
        for _ in range(12):
            lot=self.lot(e)
            if not lot:
                break
            contrat=next(iter(lot.values()))
            e=appliquer(e,contrat,next(iter(contrat["issues"])))
        self.assertFalse(self.lot(e))
        self.assertEqual(len(e["memoire"]),len({x["id"] for x in e["memoire"]}))

    def test_tous_les_episodes_en_v2_et_v3(self):
        vus=set()
        for e in self.d["etats"].values():
            for graine in range(4):
                selection=self.lot(e)
                for contrat in list(selection.values()):
                    for issue in contrat["issues"]:
                        suivant=appliquer(e,contrat,issue,aider=issue=="renfort")
                        selection.update(self.lot(suivant))
                for k,contrat in selection.items():
                    vus.add(k)
                    graphe=contrat["graphe"]
                    self.assertFalse(audit(graphe)["erreurs"])
                    self.assertFalse(examiner(carnet(self.p,contrat))["constats"])
                    entrees=list(options(graphe,depart(graphe)))
                    choix=list(options(graphe,entrees[0][1]))
                    self.assertFalse(any(c["id"]=="renfort" for c,_ in choix))
        self.assertEqual(vus,set(self.d["situations"]))


if __name__=="__main__":
    unittest.main()
