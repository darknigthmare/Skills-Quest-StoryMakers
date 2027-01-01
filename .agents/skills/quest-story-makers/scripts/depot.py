#!/usr/bin/env python3
"""Inventorier un dépôt en lecture seule et comparer les données de missions aux déclarations."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from direction import examiner
from parcours import audit, champs, objet, texte, verifier
from transmission import comparer, trajet

IGNORER = {".git",".agents",".claude",".cache","node_modules","vendor","__pycache__","dist",
           ".venv","venv","build","target","Library","Temp","coverage","obj"}
CANDIDAT = re.compile(r"(quest|mission|dialog|journal|narrat|episode|chapter|campagn|campaign|story|objective|scenario|companions?|contrat|bible|enquete|quete|qu[êe]te)", re.I)
TYPES = {".json",".ts",".tsx",".js",".jsx",".mjs",".cs",".gd",".tres",".lua",".py",".yaml",".yml",
         ".csv",".ink",".yarn",".md",".cpp",".h",".gdscript",".tscn",".twee",".toml",".rs",".ron"}
LIMITE = 2_000_000


def lire_json(f):
    return json.loads(f, object_pairs_hook=objet)


def contenu(racine, relatif):
    verifier(texte(relatif) and not Path(relatif).is_absolute(), "Chemin relatif attendu")
    p = (racine/relatif).resolve()
    verifier(p.is_relative_to(racine) and p.is_file(), f"Fichier absent ou hors du dépôt — {relatif}")
    verifier(p.stat().st_size <= LIMITE, f"Fichier trop lourd pour cet adaptateur — {relatif}")
    return p.read_text("utf-8-sig")


def inventaire(root):
    erreurs, fichiers = [], []
    def erreur(e):
        erreurs.append(str(e))
    for base, repertoires, noms in os.walk(root, followlinks=False, onerror=erreur):
        repertoires[:] = sorted(n for n in repertoires if n not in IGNORER and not n.startswith(".")
                                and not (Path(base)/n).is_symlink()
                                and (Path(base)/n).resolve().is_relative_to(root))
        for nom in sorted(noms):
            p = Path(base)/nom
            if (not p.is_symlink() and p.suffix.lower() in TYPES and not nom.startswith(".")
                    and not nom.endswith((".min.js",".map")) and CANDIDAT.search(p.relative_to(root).as_posix())):
                fichiers.append(p.relative_to(root).as_posix())
    return fichiers, erreurs


def pointer(d, chemin):
    verifier(texte(chemin) and chemin.startswith("/"), "Chemin JSON attendu, par exemple /missions/0/id")
    for cle in chemin[1:].split("/"):
        cle = cle.replace("~1","/").replace("~0","~")
        if isinstance(d, list):
            verifier(cle.isdigit() and int(cle)<len(d), f"Position absente — {chemin}")
            d = d[int(cle)]
        else:
            verifier(isinstance(d, dict) and cle in d, f"Clé absente — {chemin}")
            d = d[cle]
    return d


def scanner(racine, contrat=None):
    racine = Path(racine).resolve()
    verifier(racine.is_dir(), "Dossier de jeu introuvable")
    noms, erreurs = inventaire(racine)
    if contrat is None:
        contrat = dict(campagnes=[n for n in noms if n.endswith(".campagne.json")],
                       missions=[n for n in noms if n.endswith(".quest.json")])
    champs(contrat, "campagnes missions attentes traces", "contrat")
    for k in contrat:
        verifier(isinstance(contrat[k],list), f"Liste requise pour {k}")
    rapport = dict(candidats=noms, analyses=[],indices=[],constats=[],non_lus=erreurs)
    def signal(p, code, ou, detail, action):
        rapport["constats"].append(dict(priorite=p,code=code,lieu=ou,detail=detail,corriger=action))
    for typ in ("campagnes","missions","attentes","traces"):
        for t in contrat.get(typ, []):
            path = t if isinstance(t,str) else t.get("fichier") if isinstance(t,dict) else None
            try:
                raw = contenu(racine,path)
                if typ == "campagnes":
                    bilan = examiner(lire_json(raw))
                    for c in bilan.pop("constats"):
                        rapport["constats"].append(dict(c,lieu=path+"#"+c["lieu"]))
                    rapport["analyses"].append(dict(fichier=path,**bilan))
                elif typ == "missions":
                    bilan = audit(lire_json(raw))
                    for message in bilan.pop("erreurs"):
                        signal(0,"MISSION",path,message,"Rejouer les actions indiquées et réparer l’état bloquant.")
                    for message in bilan.pop("alertes"):
                        signal(2,"A_REVOIR",path,message,"Comparer les effets réellement observés des alternatives.")
                    rapport["analyses"].append(dict(fichier=path,**bilan))
                elif typ == "attentes":
                    champs(t,"fichier motif contient chemin valeur",typ)
                    verifier(texte(t.get("motif")), "Décrire l’engagement vérifié")
                    if "contient" in t:
                        terme = t["contient"]
                        verifier(texte(terme) and "\n" not in terme and "chemin" not in t and "valeur" not in t,
                                 "Une seule ligne littérale par attente")
                        commentaires = ("<!--",) if path.lower().endswith(".md") else ("//","#","/*","*","<!--")
                        lignes=[i for i,l in enumerate(raw.splitlines(),1) if terme in l
                                and not l.lstrip().startswith(commentaires)]
                        if lignes:
                            rapport["indices"].append(dict(fichier=path,lignes=lignes,motif=t["motif"]))
                        else:
                            signal(1,"INDICE_ABSENT",path,t["motif"],"Chercher un renommage ou tester le comportement manquant.")
                    else:
                        verifier("valeur" in t, "Valeur de référence manquante")
                        val = pointer(lire_json(raw), t.get("chemin"))
                        if json.dumps(val,sort_keys=True)!=json.dumps(t["valeur"],sort_keys=True):
                            signal(1,"VALEUR",path+"#"+t["chemin"],t["motif"],"Réconcilier la donnée et le contrat du jeu.")
                        else:
                            rapport["indices"].append(dict(fichier=path,chemin=t["chemin"],motif=t["motif"]))
                else:
                    champs(t,"fichier actions trace",typ)
                    verifier(isinstance(t.get("actions"),list), "Préciser les actions du parcours de référence")
                    reference = trajet(lire_json(raw),t["actions"])
                    retour = lire_json(contenu(racine,t.get("trace")))
                    ecarts = comparer(reference,retour)
                    rapport["analyses"].append(dict(fichier=path,trace=t["trace"],divergences=len(ecarts)))
                    for ecart in ecarts:
                        signal(0,"TRACE",t["trace"],ecart,"Reproduire la première divergence avant de corriger les suivantes.")
            except (ValueError,OSError,RecursionError) as e:
                signal(1,"NON_LU",path or typ,str(e),"Corriger le chemin ou fournir un export pris en charge.")
    rapport["constats"].sort(key=lambda s:s["priorite"])
    rapport["portee"]=("Contrôle partiel sur données, extraits ou traces. Les lignes seules ne prouvent pas le comportement."
                       if rapport["analyses"] or rapport["indices"] else "Inventaire seul. Aucun parcours validé.")
    return rapport


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("racine",type=Path)
    p.add_argument("--contrat",type=Path)
    a=p.parse_args()
    try:
        resultat=scanner(a.racine,lire_json(a.contrat.read_text("utf-8-sig")) if a.contrat else None)
        print(json.dumps(resultat,ensure_ascii=False,indent=2))
        if not (resultat["analyses"] or resultat["indices"]) or resultat["non_lus"]:
            sys.exit(2)
        sys.exit(int(any(c["priorite"]<=1 for c in resultat["constats"])))
    except (OSError,ValueError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(2)
