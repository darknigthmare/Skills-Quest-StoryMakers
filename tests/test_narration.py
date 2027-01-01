"""Essais de direction, de déduction et de raccord au projet."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

S = Path(__file__).resolve().parents[1] / ".agents/skills/quest-story-makers"
sys.path.insert(0,str(S/"scripts"))
from direction import examiner
from depot import scanner, pointer
from terrain import charger, compiler, rejouer
from enquete import deduire, etablir


def donnees(f):
    return charger(S/"assets"/(f+".json"))


class Direction(unittest.TestCase):
    def setUp(self):
        self.d=donnees("amarres.campagne")
        self.m=self.d["missions"]

    def codes(self):
        return {r["code"] for r in examiner(self.d)["constats"]}

    def test_tous_les_arcs(self):
        r=examiner(self.d)
        self.assertEqual(r["constats"],[])
        self.assertEqual(r["fins"],["maison","offshore"])
        self.assertEqual(r["voies"],11)
        self.assertEqual(len(r["strates"]),5)

    def test_information_par_branche(self):
        del self.m[3]["voies"][0]["savoir"]
        r=next(c for c in examiner(self.d)["constats"] if c["code"]=="SAVOIR")
        self.assertIn("lame/toit",r["route"])
        self.assertNotIn("lame/sillage",r["route"])

    def test_alias_et_omniscience(self):
        self.d["alias"]={}
        self.assertIn("SAVOIR",self.codes())

    def test_revelation_et_fil_perdu(self):
        self.m[0]["annonce"]=["autre"]
        self.assertTrue({"SANS_AMORCE","ABANDON"}<=self.codes())

    def test_fausse_alternative(self):
        self.m[1]["voies"][1]["donne"]=["grille"]
        self.assertTrue({"CHOIX","REPRISE","INACCESSIBLE"}<=self.codes())

    def test_canon_et_economie(self):
        self.m[0]["voies"][0].update(monde={"clinique":"souterraine"},trajet=140,recompense=23,plafond=9)
        self.assertTrue({"CANON","TRAJET","GAIN"}<=self.codes())

    def test_repetitions_et_rythme(self):
        self.m[0]["tension"]=5
        self.m[1]["voies"][1]["gestes"]=["piloter","tracter"]
        self.assertTrue({"DOUBLON","RYTHME"}<=self.codes())

    def test_blocage_et_capacites(self):
        self.d["verbes"].remove("tracter")
        self.m[1]["apres"]=["inconnu"]
        self.assertTrue({"VERBE","IMPASSE","INACCESSIBLE","DEPENDANCE"}<=self.codes())

    def test_limite_ne_valide_pas(self):
        with self.assertRaises(ValueError):
            examiner(self.d,2)

    def test_contradiction_locale(self):
        self.m[0]["voies"][0]["retire"]=["sillage"]
        with self.assertRaises(ValueError):
            examiner(self.d)


class Terrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aff=donnees("affaire")
        cls.d=donnees("terrain")
        cls.r=compiler(cls.d,cls.aff)

    def jouer(self,commandes):
        return rejouer(self.r,commandes.split())[0]

    def test_six_fins(self):
        self.assertEqual(len(self.r["fins"]),6)
        for k,route in self.r["fins"].items():
            e,_=rejouer(self.r,route)
            self.assertTrue(e["fin"])
            self.assertEqual(e["lieu"],k)
        for cle in ("erreurs","actions_absentes","reactions_absentes"):
            self.assertFalse(self.r[cle])

    def test_observation_conditionnelle(self):
        self.assertIn("dette",self.jouer("aider")["faits"])
        e=self.jouer("couper")
        self.assertIn("secours",e["temoins"]["Mara"])
        self.assertNotIn("visage",e["temoins"]["Mara"])
        self.assertNotIn("dette",e["faits"])

    def test_reaction_du_capitaine(self):
        self.assertIn("tirer",[a["id"] for a in self.jouer("couper direct")["actions"]])
        e=self.jouer("couper filmer")
        self.assertNotIn("vedette",e["faits"])
        self.assertNotIn("tirer",[a["id"] for a in e["actions"]])
        self.assertIn("derive",[a["id"] for a in e["actions"]])

    def test_indice_tardif_apres_filature(self):
        for option in ("filmer", "direct"):
            e=self.jouer(f"couper {option} derive brassard prouver")
            self.assertGreaterEqual(set(e["faits"]),{"preuve","echouage","patients"})
            self.assertEqual(e["liens"]["Sol"],-1)

    def test_sauvetage_et_enquete_independants(self):
        e=self.jouer("couper direct tirer vague")
        self.assertIn("patients",e["faits"])
        self.assertFalse(e["dossier"]["unique"])
        e=self.jouer("couper bas tirer subir prouver")
        self.assertIn("preuve",e["faits"])
        self.assertNotIn("patients",e["faits"])

    def test_confiance_et_rupture(self):
        route="couper tenir lier main "
        self.assertTrue(self.jouer(route+"reserver aide")["fin"])
        with self.assertRaises(ValueError):
            self.jouer(route+"sol aide")

    def test_revanche_ou_reparation(self):
        route="doubler direct derive toit reserver "
        self.assertEqual(self.jouer(route+"duel")["lieu"],"revanche")
        self.assertEqual(self.jouer(route+"reparer")["lieu"],"reprise")

    def test_rumeur_et_preuves_independantes(self):
        self.assertEqual(len(deduire(self.aff,["bonnet","ordre"])["possibles"]),3)
        r=etablir(self.aff)
        self.assertTrue(r["sources_independantes"])
        self.assertFalse(r["indices_indispensables"])
        self.assertEqual(r["preuves_minimales"],self.r["preuves_accessibles"])
        self.assertEqual(len(r["preuves_minimales"]),4)
        for p in r["preuves_minimales"]:
            self.assertEqual(deduire(self.aff,p)["possibles"],[self.aff["auteur"]])

    def test_rumeur_en_preuve(self):
        a=deepcopy(self.aff)
        a["preuves"]["bonnet"]["ecarte"]=["Sol"]
        with self.assertRaises(ValueError):
            etablir(a)

    def test_accusation_injustifiee(self):
        with self.assertRaises(ValueError):
            self.jouer("couper direct tirer vague prouver")
        _,notes=rejouer(self.r,"couper direct tirer vague var".split())
        self.assertIn("Faute de preuves",notes[-1])

    def test_ressource_consomme(self):
        with self.assertRaises(ValueError):
            self.jouer("aider direct tirer")

    def test_journal_reproductible(self):
        trajet="doubler tenir derive main prouver reparer".split()
        copie=json.loads(json.dumps(trajet))
        self.assertEqual(rejouer(self.r,trajet),rejouer(self.r,copie))

    def test_sans_pilotage(self):
        r=compiler(self.d,self.aff,sans=["piloter"])
        self.assertTrue(r["erreurs"])
        self.assertTrue(r["actions_absentes"])

    def test_souvenir_impossible(self):
        d=deepcopy(self.d)
        d["lieux"]["cale"]["actions"]["aider"]["temoins"]["Mara"].append("preuve")
        with self.assertRaisesRegex(ValueError,"Témoignage impossible"):
            compiler(d,self.aff)

    def test_boucle_sans_sortie(self):
        d=deepcopy(self.d)
        d["lieux"]["cale"]["actions"]={"boucle":dict(verbe="attendre",vers="cale",texte="Attendre",effet="Rien")}
        self.assertEqual(compiler(d,self.aff)["erreurs"][0]["sans_issue"],1)


class Depot(unittest.TestCase):
    def test_vrais_fichiers(self):
        r=scanner(S,donnees("controle"))
        self.assertFalse(r["constats"])
        self.assertEqual(len(r["analyses"]),4)
        self.assertEqual(r["analyses"][-1]["divergences"],0)

    def test_json_et_alternative(self):
        self.assertEqual(pointer({"a/b":[{"~":2}]},"/a~1b/0/~0"),2)
        with self.assertRaises(ValueError):
            pointer([1],"/-1")

    def test_sources_et_titres(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"mission.js").write_text("// libere() \nif(a) retient()",encoding="utf-8")
            (p/"bible.md").write_text("### Mara / L’Amirale",encoding="utf-8")
            r=scanner(t,{"attentes":[dict(fichier=f,contient=mot,motif=mot) for f,mot in
                       [("mission.js","libere()"),("mission.js","retient()"),("bible.md","Mara /")]]})
            self.assertEqual(r["indices"][0]["lignes"],[2])
            self.assertEqual(len(r["indices"]),2)
            self.assertEqual(r["constats"][0]["code"],"INDICE_ABSENT")

    def test_traversee_et_ambiguites(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            (p/"bad.quest.json").write_text('{"depart":"ici","depart":"la"}',encoding="utf-8")
            (p/"zone.campagne.json").write_text(json.dumps(donnees("amarres.campagne")),encoding="utf-8")
            self.assertEqual(len(scanner(t)["analyses"]),1)
            r=scanner(t,dict(missions=["../autre.json","bad.quest.json"]))
            self.assertEqual([x["code"] for x in r["constats"]],["NON_LU"]*2)

    def test_trace_alteree(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            trace=donnees("trace-exemple")
            trace[1]["faits"]=[]
            for n,s in [("journal",trace),("orage",donnees("orage"))]:
                (p/n).write_text(json.dumps(s),encoding="utf-8")
            r=scanner(t,dict(traces=[dict(fichier="orage",trace="journal",actions=["plonger","extraire","publier"])]))
            self.assertEqual(r["constats"][0]["detail"]["etape"],2)


if __name__=="__main__":
    unittest.main()
