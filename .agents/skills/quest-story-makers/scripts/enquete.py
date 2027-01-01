#!/usr/bin/env python3
"""Tester les preuves minimales d'une affaire et distinguer déduction et simple soupçon."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier
from direction import mots


def verifier_affaire(d):
    champs(d,"question suspects auteur preuves chronologie", "affaire")
    candidats = set(mots(d,"suspects","affaire",True))
    verifier(texte(d.get("question")) and texte(d.get("auteur")) and d["auteur"] in candidats
             and len(candidats)>1, "Suspects ou auteur invalides")
    preuves = d.get("preuves")
    verifier(isinstance(preuves,dict) and 1<=len(preuves)<=18,"Prévoir 1 à 18 indices par déduction")
    for cle,p in preuves.items():
        champs(p,"observation source nature ecarte",cle)
        verifier(all(texte(x) for x in (cle,p.get("source"),p.get("observation"))), "Indice incomplet")
        verifier(p.get("nature") in ("constat","témoignage","rumeur"),"Nature d’indice inconnue")
        rejet = set(mots(p,"ecarte",cle))
        verifier(rejet <= candidats and d["auteur"] not in rejet, f"{cle} — contradiction dans les preuves")
        verifier(not rejet or p["nature"]=="constat", f"{cle} — un témoignage exige une vérification")
    moment = -1
    for e in liste(d,"chronologie","affaire"):
        champs(e,"minute fait", "chronologie")
        verifier(type(e.get("minute")) is int and e["minute"] >= moment and texte(e.get("fait")),
                 "Chronologie incohérente")
        moment = e["minute"]


def deduire(d, indices):
    restants = set(d["suspects"])
    dossier = []
    for k in sorted(set(indices)):
        verifier(k in d["preuves"],f"Indice inconnu — {k}")
        p=d["preuves"][k]
        restants.difference_update(p.get("ecarte",[]))
        dossier.append(dict(id=k,**p))
    return dict(possibles=sorted(restants), dossier=dossier, unique=len(restants)==1)


def etablir(d):
    verifier_affaire(d)
    candidats = [k for k,p in d["preuves"].items() if p.get("ecarte")]
    solutions=[]
    for n in range(1,len(candidats)+1):
        for choix in combinations(candidats,n):
            if any(set(a).issubset(choix) for a in solutions):
                continue
            if deduire(d,choix)["unique"]:
                solutions.append(choix)
    verifier(solutions,"Aucune déduction complète dans les preuves")
    fragiles=set.intersection(*(set(a) for a in solutions))
    independantes=any(set(d["preuves"][i]["source"] for i in a).isdisjoint(
                      d["preuves"][i]["source"] for i in b) for a,b in combinations(solutions,2))
    return dict(preuves_minimales=[list(a) for a in solutions], indices_indispensables=sorted(fragiles),
                sources_independantes=independantes)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("affaire",type=Path)
    p.add_argument("indices",nargs="*")
    p.add_argument("--auteur",action="store_true",help="Dévoiler les voies de résolution")
    a=p.parse_args()
    try:
        d=json.loads(a.affaire.read_text("utf-8-sig"),object_pairs_hook=objet)
        verifier_affaire(d)
        print(json.dumps(etablir(d) if a.auteur else deduire(d,a.indices),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(2)
