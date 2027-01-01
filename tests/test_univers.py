"""Le périmètre, la provenance, les conditions d'accès et les retours du lecteur public."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]/".agents/skills/quest-story-makers"
sys.path.insert(0, str(BASE/"scripts"))
from univers import analyser, synthese, trajet, verifier


class Projet(unittest.TestCase):
    def setUp(self):
        rep = tempfile.TemporaryDirectory()
        self.addCleanup(rep.cleanup)
        self.root = Path(rep.name)

    def ecrire(self, n, data):
        p = self.root/n
        p.parent.mkdir(parents=True, exist_ok=True)
        s = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
        p.write_text(s, encoding="utf-8-sig")
        return p

    def analyse(self, **kw):
        return analyser(self.root, **kw)

    def test_sans_sources(self):
        r = self.analyse()
        self.assertEqual(r["statut"], "vide")
        self.assertEqual(verifier(r, {"actions": ["franchir"]})["statut"], "à vérifier")
        self.assertEqual(verifier(r, {})["statut"], "à vérifier")

    def test_lecture_sans_execution(self):
        marque = self.root/"marque"
        self.ecrire("mission.py", f"open({str(marque)!r},'w').close()\ndef orienter(): return 10")
        self.assertIn("orienter", self.analyse()["actions"])
        self.assertFalse(marque.exists())

    def test_bornes(self):
        self.ecrire("README.md", "Règle escale = admise")
        self.ecrire("code.py", "def escale(): pass")
        r = self.analyse(limite=1)
        self.assertEqual(r["statut"], "partiel")
        self.assertEqual(r["hors_limite"], ["code.py"])
        self.assertEqual(verifier(r, {"regles": {"escale":"admise"}})["statut"], "à vérifier")
        for l in (-1, 0, False, 2.0):
            with self.assertRaises(ValueError):
                self.analyse(limite=l)

    def test_chemins(self):
        for f in ("../ailleurs.py", "secret.json", ".git/notes.md", "node_modules/code.js",
                  "private/chapitre.md", str(self.root/"x.md"), "x.png", "absent.txt"):
            with self.subTest(f=f):
                r = self.analyse(sources=[f])
                self.assertEqual(r["statut"], "partiel")
                self.assertFalse(r["lus"])
        self.ecrire("private/chapitre.md", "Règle clef = E")
        self.ecrire("src/.env", "clef=mot-secret")
        self.assertEqual(self.analyse()["statut"], "vide")

    def test_donnees_illisibles(self):
        self.ecrire("bible.json", '{"rules":{}, "rules":{}}')
        self.ecrire("mission.md", "m" * 2000001)
        (self.root/"bible.md").write_bytes(b"\xff")
        r = self.analyse()
        self.assertEqual(len(r["non_lus"]), 3)
        self.assertFalse(r["regles"])

    def test_lore_provenance(self):
        self.ecrire("L.md", "# Les quais\n**Règle transit** = silencieux\nCanon Porte : bleue\n"
                            "Les guildes imposent la relève.\nProposé · un nouveau rite.\n"
                            "Les étrangers ne doivent jamais toucher le sable.")
        r = self.analyse()
        self.assertEqual([x["ligne"] for x in r["regles"]], [2,3])
        self.assertEqual([x["nature"] for x in r["reperes"]], ["culture","proposition","règle possible"])
        self.assertEqual(verifier(r, {"regles":{"porte":"BLEUE"}})["statut"], "compatible")
        self.assertEqual(verifier(r, {"regles":{"porte":"rouge"}})["statut"], "incompatible")
        self.assertEqual(verifier(r, {"regles":{"rituel":"libre"}})["statut"], "à vérifier")

    def test_lore_incompatible(self):
        self.ecrire("bible.md", "Règle marée = descendante")
        self.ecrire("canon.json", {"canon":{"maree":"montante"}})
        r = self.analyse()
        self.assertEqual(r["statut"], "conflit")
        self.assertEqual(len(r["conflits"][0]["indices"]), 2)
        self.assertEqual(verifier(r, {"regles":{"marée":"descendante"}})["statut"], "à vérifier")

    def test_dates(self):
        self.ecrire("lore.md", "2098-04-03 — Fête\n2097 : Exil\n2098-02-31 : Date douteuse")
        r = self.analyse()
        self.assertEqual([x["id"] for x in r["chronologie"]], ["Exil","Fête"])
        self.assertEqual(r["reperes"][0]["nature"], "date à confirmer")
        self.assertEqual(verifier(r, dict(apres=["Exil"],avant=["Fête"],acquis=["Exil"]))["statut"], "compatible")
        self.assertEqual(verifier(r, dict(avant=["Exil"],acquis=["Exil"]))["statut"], "incompatible")
        self.assertEqual(verifier(r, dict(apres=["Exil"]))["statut"], "à vérifier")

    def test_chronologie_divergente(self):
        for chrono in ([dict(id="r", date=3),dict(id="r",date=2)],
                       [dict(id="a",date=1,apres=["b"]),dict(id="b",date=3)],
                       [dict(id="a",apres=["b"]),dict(id="b",apres=["a"])]):
            r = self.analyse(profil=dict(chronologie=chrono))
            self.assertEqual(r["statut"], "conflit")
            self.assertEqual(len(r["conflits"][0]["indices"]), 2)

    def test_antecedent_absent(self):
        r = self.analyse(profil={"chronologie":[{"id":"fuite","apres":["rupture"]}]})
        self.assertEqual(r["statut"], "partiel")
        self.assertIn("rupture", r["incertitudes"][0])

    def test_indice_seul(self):
        self.ecrire("README.md", "Action : eviter")
        self.ecrire("tests/mission.spec.ts", "expect(eviter()).toBe(true)")
        self.ecrire("entree.gd", 'if Input.is_action_just_pressed("eviter"): return')
        r = self.analyse()
        self.assertEqual(r["actions"]["eviter"]["niveau"], "entrée")
        self.assertEqual({i["nature"] for i in r["actions"]["eviter"]["indices"]}, {"test","déclaré","entrée"})
        self.assertEqual(verifier(r, {"actions":["eviter"]})["statut"], "à vérifier")

    def test_geste_et_entree(self):
        self.ecrire("src/game.gd", 'if Input.is_action_pressed("filer"): filer()\nfunc filer():\n  speed += 2')
        self.ecrire("src/jeu.cs", 'if (Input.GetButtonDown("Saut")) Saut();\npublic void Saut() { jump(); }')
        r = self.analyse()
        self.assertEqual(verifier(r, dict(actions=["filer","Saut"]))["statut"], "compatible")

    def test_pas_de_verbe_depuis_fonction_isolee(self):
        self.ecrire("src/mission.ts", "export function tourner() { return 5; }\nconst lever = () => true")
        self.ecrire("tests/game.test.js", "test('a',()=>tourner());")
        r = self.analyse()
        self.assertEqual(r["actions"]["tourner"]["niveau"], "implémentation")
        self.assertEqual(r["actions"]["lever"]["niveau"], "implémentation")
        self.assertEqual(verifier(r, dict(actions=["tourner"]))["statut"], "à vérifier")

    def test_stubs_et_commentaires(self):
        self.ecrire("main.ts", "// function aile() { ouvrir(); }\n/* function secret(){ return 1 } */"
                               "\ndeclare function ouvrir(p:number):number;\nfunction fermer() {}")
        self.ecrire("player.py", "# def non(): return\n\ndef franchir(): pass")
        r = self.analyse()
        self.assertTrue(all(v["niveau"] == "déclaré" for v in r["actions"].values()))
        self.assertEqual(set(r["actions"]), {"ouvrir", "fermer", "franchir"})

    def test_confirmation_expresse(self):
        fic = self.ecrire("projet.json", {"actions":{"voler":{"requiert":["plumes"],"confirme":True}}})
        self.assertEqual(self.analyse()["actions"]["voler"]["niveau"], "déclaré")
        r = self.analyse(profil=fic)
        self.assertEqual(r["actions"]["voler"]["niveau"], "confirmé")
        self.assertEqual(verifier(r, dict(actions=["voler"]))["statut"], "à vérifier")
        self.assertEqual(verifier(r, dict(actions=["voler"],acquis=[]))["statut"], "incompatible")
        self.assertEqual(verifier(r, dict(actions=["voler"],acquis=["plumes"]))["statut"], "compatible")

    def test_veto_profil(self):
        self.ecrire("game.py", "def sauter(): return True")
        r = self.analyse(profil=dict(interdits=["sauter"]))
        self.assertEqual(verifier(r, dict(actions=["sauter"]))["statut"], "incompatible")
        r = self.analyse(profil=dict(interdits=["sauter"], actions={"sauter":{"confirme":True}}))
        self.assertEqual(r["statut"], "conflit")

    def test_anonymat(self):
        self.ecrire("secretstyle/MON_JEU.md", "Règle secretstyle = rose\nAction : voler")
        s = synthese(self.analyse())
        self.assertEqual((s["lus"],s["actions"],s["regles"]), (1,1,1))
        for mot in ("MON_JEU", "secretstyle", "rose", "voler"):
            self.assertNotIn(mot, json.dumps(s))

    def test_profil_invalide(self):
        for profil in [{"actions":{"a":{"confirme":"oui"}}}, {"regles":{"p":{}}},
                       {"carte":{"lieux":["v"],"liaisons":[{"de":"v","vers":"v","locked":True}]}},
                       {"reglesok":{}}, {"chronologie":[{"date":"hier","id":"p"}]}]:
            with self.assertRaises(ValueError):
                self.analyse(profil=profil)
        with self.assertRaises(ValueError):
            verifier(self.analyse(), {"action":["inconnue"]})

    def test_carte_ts(self):
        self.ecrire("level.ts", """export const LINKS = [
            {id:"a",from:"quai",to:"anse",gate:null},
            {id:"b",from:"quai",to:"plage",gate:"saut"},
            {id:"c",from:"anse",to:"plage",gate:null,shortcut:true},
        ]""")
        r = self.analyse()
        c = r["carte"]
        self.assertEqual(len(c["liaisons"]),3)
        self.assertEqual(trajet(c,"quai","plage")["chemin"],["quai","anse","plage"])
        self.assertEqual(trajet(c,"quai","plage",["saut"])["chemin"],["quai","plage"])
        self.assertEqual(trajet(c,"quai","plage",["saut"],True)["statut"],"bloqué")
        self.assertEqual(trajet(c,"quai","dune")["statut"],"inconnu")

    def test_condition_non_litterale(self):
        self.ecrire("level.ts", 'const links = [{from:"a",to:"b",gate: weather()},{from:"a",to:"b",gate:null}]')
        r = self.analyse()
        self.assertEqual(r["statut"],"partiel")
        self.assertEqual(trajet(r["carte"],"a","b")["statut"],"inconnu")

    def test_map_ldm(self):
        plan = {"nodes":{"A":{},"B":{},"C":{}},
                "edges":[{"from":"A","to":"B","distance":40},
                         {"from":"B","to":"A","distance":40},
                         {"from":"A","to":"C","needs":["B"],"distance":5}]}
        self.ecrire("level.json",plan)
        t = trajet(self.analyse()["carte"],"A","C",["B"])
        self.assertEqual(t["chemin"],["A","B","A","C"])
        self.assertEqual(t["passages"][-1]["pointeur"],"/edges/2")

    def test_reconcilier_les_cartes(self):
        c = {"lieux":["m","p"],"liaisons":[dict(de="m",vers="p")]}
        self.ecrire("a.json",c)
        self.ecrire("b.json",c)
        self.assertEqual(self.analyse()["statut"],"partiel")
        r = self.analyse(profil={"carte":c})
        self.assertEqual(len(r["carte"]["liaisons"]),1)
        self.assertEqual(r["statut"],"lu")

    def test_retour_change_aller(self):
        r = self.analyse(profil=BASE/"assets/univers-exemple.json")
        c = r["carte"]
        t = trajet(c,"quai","bac",["jeton","crochet"])
        self.assertEqual(t["chemin"],["quai","bac"])
        aller_retour = trajet(c,"quai","bac",["jeton","crochet"],True)
        self.assertEqual(aller_retour["chemin"],["quai","atelier","écluse","bac","quai"])
        self.assertIn("jeton",aller_retour["acquis_fin"])
        self.assertNotIn("amarre",aller_retour["acquis_fin"])
        cdt = dict(depart="quai",arrivee="bac",acquis=["jeton"],retour=True)
        self.assertEqual(verifier(r,cdt)["statut"],"incompatible")
        self.assertTrue(verifier(r, cdt)["trajet"]["atteinte"])

    def test_blocages(self):
        c = self.analyse(profil=BASE/"assets/univers-exemple.json")["carte"]
        t = trajet(c,"quai","bac",["crochet","vannes_ouvertes"])
        self.assertEqual(t["statut"], "bloqué")
        self.assertIn("jeton", t["manquants"])
        self.assertTrue(any("vannes_ouvertes" in x["interdits"] for x in t["blocages"]))

    def test_depassement_conservateur(self):
        c = self.analyse(profil=BASE/"assets/univers-exemple.json")["carte"]
        with patch("cartographie.MAX_ETATS",1):
            self.assertEqual(trajet(c,"quai","bac",["jeton"])["statut"],"inconnu")

    def test_capacite_pas_transmise_deux_fois(self):
        c = {"lieux":["A","B"],"liaisons":[dict(de=a,vers=b,consomme=["passe"]) for a,b in ("AB","BA")]}
        self.assertFalse(trajet(c,"A","B",["passe"])["acquis_fin"])
        self.assertEqual(trajet(c,"A","B",["passe"],True)["statut"], "bloqué")

    def test_cli(self):
        p = self.ecrire("essai.json", dict(actions=["nager"],depart="quai",arrivee="bac",
                                           acquis=["jeton"],retour=False))
        cmd = [sys.executable,"-B","-X","utf8",str(BASE/"scripts/univers.py"),str(self.root),
               "--profil",str(BASE/"assets/univers-exemple.json"),"--besoin",str(p),"--synthese"]
        j = json.loads(subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8").stdout)
        self.assertEqual(j["verification"],"compatible")
        self.assertNotIn("nager", json.dumps(j))

    def test_signature_multiligne_ts(self):
        self.ecrire("movement.ts", """
export function jet(
  mode: "cable" | "vent",
  outils: Pick<Equipement, "poulie">,
): number {
  return 3;
}
export function filtre(
  test: (key:string)=>boolean,
  point: {x:number, y:number},
): { x:number; y: number } {
  return point;
}
export function statut(
  nom: string,
): boolean;
export function fantome(
  nom: string,
): boolean {}
export function suite(){return true}
""")
        a = self.analyse()["actions"]
        for n in ("jet", "filtre", "suite"):
            self.assertEqual(a[n]["niveau"], "implémentation")
        for n in ("statut", "fantome"):
            self.assertEqual(a[n]["niveau"], "déclaré")

    def test_le_besoin_ne_se_valide_jamais_lui_meme(self):
        p = self.ecrire("scene.json", dict(regles={"marée":"basse"}))
        cmd = [sys.executable,"-B","-X","utf8",str(BASE/"scripts/univers.py"),str(self.root),
               "--besoin",str(p),"--synthese"]
        j = json.loads(subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8").stdout)
        self.assertEqual(j["verification"],"à vérifier")
        self.assertEqual(j["regles"],0)

    def test_condition_avec_expression(self):
        self.ecrire("carte.ts", 'const links = [{from:"a",to:"b",gate:"saut-" + saison}]')
        r = self.analyse()
        self.assertEqual(r["statut"],"partiel")
        self.assertFalse(r["carte"]["liaisons"])
