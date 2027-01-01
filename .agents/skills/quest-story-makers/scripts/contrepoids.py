#!/usr/bin/env python3
"""Assembler l'aventure jouable, ses deux héritages et les récits de la vallée."""
import argparse
import json
from pathlib import Path
import sys
import dialogues
import histoires
import heritage
from console_jeu import PAGE, PILOTAGE
from mecanismes import compiler, lire
from parcours import audit, verifier
from paysage import panorama

ASSETS=Path(__file__).resolve().parents[1]/"assets"


def prolonger(c,banque,profil,graine):
    """Relier une conséquence au nouvel épisode qu'elle rend possible, avec ou sans renfort."""
    g=c["graphe"]
    for evenement,issue,episode in (("aiguille","larguer","échelle"),("haleine","couper","germe")):
        if c["id"]!=evenement:
            continue
        noeud=g["scenes"]["fin_"+issue]
        noeud.pop("fin")
        noeud["actions"]=[]
        for aide in ([False,True] if c["cout"] else [False]):
            etat=histoires.appliquer(c["origine"],c,issue,aider=aide)
            lot=histoires.generer(banque,profil,etat,graine,nombre=10)
            suite=next((x for x in lot["contrats"] if x["id"]==episode),None)
            verifier(suite is not None, "Suite manquante après "+issue)
            prefixe="bis_" if not aide else "bis_aide_"
            ajout=suite["graphe"]
            test={"si":["renfort"]} if aide else {"sauf":["renfort"]}
            noeud["actions"].append(dict(id=prefixe+"suite",texte="Poursuivre · "+suite["titre"],
                                        vers=prefixe+ajout["depart"],**test))
            g["faits"]+=[prefixe+x for x in ajout["faits"]]
            for nom,scene in ajout["scenes"].items():
                for a in scene.get("actions",[]):
                    a["vers"]=prefixe+a["vers"]
                    for champ in ("si","sauf","ajoute","retire"):
                        if champ in a:
                            a[champ]=[prefixe+x for x in a[champ]]
                g["scenes"][prefixe+nom]=scene


def paquet(reseau=False,graine=42):
    d=lire(ASSETS/"funiculaire.json")
    profils=lire(ASSETS/"identite.json")
    banque=lire(ASSETS/"histoires.json")
    actions={k:{attr:a[attr] for attr in ("titre","geste","indice","effet","role")}
             for k,a in d["actions"].items()}
    noms=("depart","frein","croisement","arrivee","serres","quais")
    edition=d["version"] if reseau else f'{d["version"]}-g{graine}'
    r=dict(version=edition,reseau=reseau,actions=actions,dialogues={k:dialogues.bande(k) for k in noms},
           epilogues={},suites={},plans={})
    for memoire in (None,"serres","quais"):
        modele=compiler(d,memoire)
        verifier(not modele["sans_issue"] and not modele["fins_absentes"],"Énigme incomplète")
        if not reseau:
            r["plans"][memoire or "aucun"]=modele["graphe"]
        if not memoire:
            continue
        epilogue=heritage.epilogue(memoire)
        pouvoir={"degivrage":"chauffer","voie_service":"service"}[epilogue["pouvoir"]]
        verifier(pouvoir in d["actions"] and pouvoir not in modele["gestes_absents"],"Gain inaccessible")
        r["epilogues"][memoire]=epilogue
        lot=histoires.generer(banque,profils,banque["etats"][memoire],graine=graine,nombre=3)
        verifier(not lot["manquants"],"Situations insuffisantes")
        r["suites"][memoire]=[]
        for c in lot["contrats"]:
            prolonger(c,banque,profils,graine)
            verifier(not audit(c["graphe"])["erreurs"],"Suite injouable — "+c["titre"])
            r["suites"][memoire].append({k:c[k] for k in ("id","titre","accroche","famille","graphe")})
    return r


def produire(reseau=False,graine=42):
    data=json.dumps(paquet(reseau,graine),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    return PAGE.replace("__PAYSAGE__",panorama()).replace("__PILOTAGE__",PILOTAGE).replace("__PAQUET__",data)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sortie",type=Path)
    p.add_argument("--graine",type=int,default=42)
    a=p.parse_args()
    try:
        html=produire(graine=a.graine)
        with a.sortie.open("x",encoding="utf-8") as f:
            f.write(html)
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
