#!/usr/bin/env python3
"""Sélection locale et capitalisation de constats codés. Ne communique avec aucun service."""
import argparse
from pathlib import Path
import json
import sys
from parcours import champs, liste, texte, verifier
from feuilleton import BASE, lire

PREUVES=("modele","prototype","observation")
ISSUES=("confirme","contredit","incertain")


def catalogue(d):
    champs(d,"revision lecons","registre")
    verifier(texte(d.get("revision")) and isinstance(d.get("lecons"),dict) and d["lecons"],"Registre incomplet")
    for cle,v in d["lecons"].items():
        champs(v,"domaines condition principe essai limite",cle)
        verifier(texte(cle) and all(texte(v.get(k)) for k in ("condition","principe","essai","limite")),"Leçon incomplète")
        tags=liste(v,"domaines",cle)
        verifier(tags and all(map(texte,tags)) and len(tags)==len(set(tags)),"Domaines invalides")
    return d["lecons"]


def preparer(registre,retour):
    """Exclure les notes du jeu par construction, y compris les identifiants de test."""
    cat=catalogue(registre)
    champs(retour,"observations","retour local")
    lignes=liste(retour,"observations","retour local")
    verifier(lignes,"Aucun retour")
    groupes={}
    for x in lignes:
        champs(x,"lecon preuve resultat note session","observation")
        cle=x.get("lecon")
        verifier(texte(cle) and cle in cat and x.get("preuve") in PREUVES and x.get("resultat") in ISSUES,
                 "Leçon ou constat inconnu")
        verifier(texte(x.get("note")) and texte(x.get("session")),"Documenter l’essai dans les notes locales")
        k=(cle,x["preuve"],x["session"])
        verifier(k not in groupes or groupes[k]==x["resultat"],"Deux verdicts pour une même session")
        groupes[k]=x["resultat"]
    resume={}
    for (cle,preuve,_),r in groupes.items():
        resume.setdefault(cle,{}).setdefault(preuve,dict.fromkeys(ISSUES,0))[r]+=1
    return dict(revision=registre["revision"],synthese=resume)


def rapprocher(registre,paquets,domaines=()):
    cat=catalogue(registre)
    verifier(set(domaines)<={t for x in cat.values() for t in x["domaines"]},"Domaine inconnu")
    stats={k:{} for k in cat}
    for p in paquets:
        champs(p,"revision synthese","synthèse")
        verifier(p.get("revision")==registre["revision"] and isinstance(p.get("synthese"),dict)
                 and p["synthese"],"Révision ou synthèse incompatible")
        for cle,g in p["synthese"].items():
            verifier(cle in cat and isinstance(g,dict) and g and set(g)<=set(PREUVES),"Groupe inconnu")
            for preuve,ligne in g.items():
                verifier(isinstance(ligne,dict) and set(ligne)==set(ISSUES) and
                         all(type(n) is int and n>=0 for n in ligne.values()) and sum(ligne.values())>0,"Bilan invalide")
                total=stats[cle].setdefault(preuve,dict.fromkeys(ISSUES,0))
                for k,v in ligne.items():
                    total[k]+=v
    revue=[]
    for cle,v in cat.items():
        if domaines and not set(domaines).intersection(v["domaines"]):
            continue
        r=stats[cle]
        etat="essai proposé"
        if any(x["contredit"] for x in r.values()):
            etat="contradiction à instruire"
        elif any(x["incertain"] for x in r.values()):
            etat="à reproduire"
        elif r:
            etat="à relire en contexte"
        revue.append(dict(code=cle,decision=etat,constats=r,**v))
    return revue


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registre",type=Path,default=BASE/"lecons.json")
    p.add_argument("--local",type=Path,help="Notes privées du jeu")
    p.add_argument("--ecrire",type=Path,help="Nouvelle synthèse sans texte libre")
    p.add_argument("--domaine",action="append",default=[])
    p.add_argument("syntheses",type=Path,nargs="*")
    a=p.parse_args()
    try:
        base=lire(a.registre)
        paquets=[lire(x) for x in a.syntheses]
        verifier(a.local or not a.ecrire,"Il faut un retour local pour exporter")
        verifier(len(set(x.resolve() for x in a.syntheses))==len(a.syntheses),"Même synthèse sélectionnée deux fois")
        if a.local:
            candidat=preparer(base,lire(a.local))
            paquets.append(candidat)
        resultat=rapprocher(base,paquets,a.domaine)
        if a.ecrire:
            with a.ecrire.open("x",encoding="utf-8") as f:
                json.dump(candidat,f,ensure_ascii=False,indent=2)
        print(json.dumps(resultat,ensure_ascii=False,indent=2))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        return 2
    return int(any(x["decision"].startswith("contradiction") for x in resultat))


if __name__=="__main__":
    sys.exit(main())
