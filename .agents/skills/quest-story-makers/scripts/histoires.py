#!/usr/bin/env python3
"""Composer des scénarios conditionnels, préserver les décisions et produire des graphes V2."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import random
import sys
from identite import charger, evaluer, verifier_profil
from parcours import audit, champs, texte, verifier
from direction import mots, examiner

BASE=Path(__file__).resolve().parents[1]/"assets"


def registre(d,quoi):
    verifier(isinstance(d,dict) and d and all(texte(k) for k in d), quoi+" absent ou vide")
    return d


def valider_etat(e):
    champs(e,"faits liens stock memoire", "état")
    mots(e,"faits","état",True)
    for k in ("liens","stock"):
        verifier(isinstance(e.get(k),dict) and all(texte(p) and type(v) is int and
                 (-3<=v<=3 if k=="liens" else v>=0) for p,v in e[k].items()), f"{k} invalide")
    verifier(isinstance(e.get("memoire"),list),"Mémoire absente")
    for entree in e["memoire"]:
        champs(entree,"id famille geste approche issue","mémoire")
        verifier(all(texte(entree.get(k)) for k in ("id","famille","geste","approche","issue")),
                 "Mémoire incomplète")


def coherent(e,d):
    valider_etat(e)
    verifier(isinstance(d.get("exclusifs",[]),list),"Exclusions invalides")
    for groupe in d.get("exclusifs",[]):
        verifier(isinstance(groupe,list) and len(groupe)>1 and all(map(texte,groupe))
                 and len(set(groupe))==len(groupe),"Groupe de faits invalides")
        verifier(len(set(groupe)&set(e["faits"]))<=1,"Faits incompatibles · "+", ".join(groupe))


def condition(a):
    verifier(not set(mots(a,"si","condition")) & set(mots(a,"sauf","condition")),"Condition impossible")
    minimum=a.get("minimum",{})
    verifier(isinstance(minimum,dict) and all(texte(k) and type(v) is int and -3<=v<=3
             for k,v in minimum.items()), "Relation minimale invalide")


def possible(a,e):
    return (set(a.get("si",[]))<=set(e["faits"]) and set(e["faits"]).isdisjoint(a.get("sauf",[]))
            and all(e["liens"].get(k,-4)>=v for k,v in a.get("minimum",{}).items()))


def valider(d,profil):
    verifier_profil(profil)
    champs(d,"socle exclusifs etats approches situations","banque")
    evaluer(profil,d.get("socle"))
    for e in registre(d.get("etats"),"états").values():
        coherent(e,d)
    for k,o in registre(d.get("approches"),"approches").items():
        champs(o,"texte aide verbe cout effet si sauf minimum",k)
        condition(o)
        verifier(all(texte(o.get(c)) for c in ("texte","aide","verbe","cout","effet")),k+" incomplet")
    for k,h in registre(d.get("situations"),"situations").items():
        champs(h,"titre accroche geste verbe lieu ton famille si sauf minimum approches delai issues",k)
        condition(h)
        verifier(all(texte(h.get(c)) for c in ("titre","accroche","geste","verbe","lieu","ton","famille","delai")),
                 k+" incomplet")
        verifier(set(mots(h,"approches",k,True))<=set(d["approches"]),k+" · approche inconnue")
        issues=registre(h.get("issues"),k)
        verifier(len(issues)>=3 and len({q.get("fait") for q in issues.values()
                 if isinstance(q,dict) and texte(q.get("fait"))})==len(issues),
                 k+" · distinguer les effets et la voie de renfort")
        for nom,choix in issues.items():
            champs(choix,"action verbe consequence fait liens retire",nom)
            verifier(set(mots(choix,"retire",nom))<=set(h.get("si",[])), "Seuls les prérequis établis peuvent être retirés")
            verifier(nom.isidentifier() and all(texte(choix.get(c)) for c in
                     ("action","verbe","consequence","fait")),k+" · réponse incomplète")
            verifier(isinstance(choix.get("liens",{}),dict) and all(texte(i) and type(v) is int and -3<=v<=3
                     for i,v in choix.get("liens",{}).items()),"Variation de lien invalide")
        verifier("renfort" in issues,k+" · prévoir une conséquence réservée à l’entraide")


def fabriquer(k,h,nom,appui,e):
    """Le détour a un coût. Les deux décisions principales restent accessibles sans aide."""
    cout=appui["cout"]
    libre=e["stock"].get(cout,0)>0
    debut=[dict(id="direct",texte=h["geste"],vers="crise")]
    if libre:
        debut.append(dict(id="aider",texte=appui["aide"],vers="retour",ajoute=["renfort"]))
    scenes={"depart":dict(texte=h["accroche"]+" "+appui["texte"],actions=debut)}
    if libre:
        scenes["retour"]=dict(texte=appui["effet"],actions=[dict(id="rejoindre",texte=h["geste"],vers="crise")])
    actions=[]
    scenes["crise"]=dict(texte=h["delai"],actions=actions)
    issues={}
    for i,choix in h["issues"].items():
        if i=="renfort" and not libre:
            continue
        issues[i]=deepcopy(choix)
        actions.append(dict(id=i,texte=choix["action"],vers="fin_"+i,ajoute=["suite_"+i],
                            si=["renfort"] if i=="renfort" else []))
        scenes["fin_"+i]=dict(texte=choix["consequence"],fin=True)
    graphe=dict(depart="depart",faits=["renfort"]+["suite_"+i for i in issues],scenes=scenes)
    bilan=audit(graphe)
    verifier(not bilan["erreurs"],"Scénario sans issue · "+k)
    return dict(id=k,titre=h["titre"],accroche=h["accroche"],geste=h["geste"],consequence=h["delai"],
                ton=h["ton"],verbe_aide=appui["verbe"],
                famille=h["famille"],verbe=h["verbe"],approche=nom,cout=cout if libre else None,
                issues=issues,graphe=graphe,origine=deepcopy(e))


def generer(d,profil,e,graine=0,nombre=3):
    valider(d,profil)
    coherent(e,d)
    verifier(type(nombre) is int and nombre>=1 and type(graine) is int, "Nombre ou graine invalide")
    socle=evaluer(profil,d["socle"])
    verifier(socle["statut"]=="compatible", "Univers incompatible ou incertain · "+
             ", ".join(socle["conflits"]+socle["a_verifier"]))
    rng=random.Random(graine)
    recents=e["memoire"][-4:]
    exclus={item["id"] for item in e["memoire"]}
    deja=[(x["famille"],x["geste"],x["approche"]) for x in recents]
    candidats=[]
    ecartes={}
    for k,h in sorted(d["situations"].items()):
        if k in exclus or any(q["fait"] in e["faits"] for q in h["issues"].values()):
            ecartes[k]="déjà joué ou résolu"
            continue
        if not possible(h,e):
            ecartes[k]="monde ou relation incompatible"
            continue
        if any(len((set(e["faits"]) | {q["fait"]}) & set(groupe))>1
               for q in h["issues"].values() for groupe in d.get("exclusifs",[])):
            ecartes[k]="conséquence contraire à un fait établi"
            continue
        if not all(set(q.get("liens",{}))<=set(e["liens"]) for q in h["issues"].values()):
            ecartes[k]="personnage indisponible"
            continue
        gestes={h["verbe"]}|{q["verbe"] for i,q in h["issues"].items() if i!="renfort"}
        diagnostic=evaluer(profil,dict(verbes=sorted(gestes),lieux=[h["lieu"]],registres=[h["ton"]]))
        if diagnostic["statut"]!="compatible":
            ecartes[k]=diagnostic["conflits"]+diagnostic["a_verifier"]
            continue
        options=[]
        for nom in h["approches"]:
            a=d["approches"][nom]
            if not possible(a,e):
                continue
            if e["stock"].get(a["cout"],0):
                extras={a["verbe"],h["issues"]["renfort"]["verbe"]}
                if evaluer(profil,dict(verbes=sorted(extras)))["statut"]!="compatible":
                    continue
            options.append(nom)
        if not options:
            ecartes[k]="aucune approche compatible"
            continue
        for nom in options:
            profil_route=(h["famille"],h["verbe"],nom)
            candidats.append((k,nom,profil_route,rng.random()))
    resultat=[]
    def cout(item):
        k,nom,route,bruit=item
        repete=sum((j+1)*sum(p for x,y,p in zip(route,ancien,(4,3,1)) if x==y)
                   for j,ancien in enumerate(deja))
        return repete,bruit
    while candidats and len(resultat)<nombre:
        k,nom,route,_=min(candidats,key=cout)
        resultat.append(fabriquer(k,d["situations"][k],nom,d["approches"][nom],e))
        deja.append(route)
        candidats=[x for x in candidats if x[0]!=k]
    return dict(contrats=resultat,ecartes=ecartes,manquants=nombre-len(resultat))


def appliquer(etat,contrat,issue,aider=False):
    """Avancer une branche. Une ancienne offre doit être régénérée après changement du monde."""
    valider_etat(etat)
    verifier(etat==contrat["origine"],"Offre périmée. Recalculer depuis le monde actuel.")
    verifier(type(aider) is bool and texte(issue) and issue in contrat["issues"],"Décision inconnue")
    verifier(issue!="renfort" or aider,"Le renfort exige un geste d’entraide préalable")
    e=deepcopy(etat)
    if aider:
        cout=contrat["cout"]
        verifier(cout and e["stock"].get(cout,0)>0,"Réserve insuffisante")
        e["stock"][cout]-=1
    choix=contrat["issues"][issue]
    for nom,delta in choix.get("liens",{}).items():
        e["liens"][nom]=max(-3,min(3,e["liens"][nom]+delta))
    e["faits"]=[f for f in e["faits"] if f not in choix.get("retire",[])]
    e["faits"].append(choix["fait"])
    e["memoire"].append(dict(id=contrat["id"],famille=contrat["famille"],geste=contrat["verbe"],
                            approche=contrat["approche"],issue=issue))
    valider_etat(e)
    return e


def carnet(profil,contrat):
    """Traduire un épisode en voies de direction, sans annoncer que tous les épisodes coexistent."""
    voies=[]
    for nom,q in contrat["issues"].items():
        for aide in (False,True):
            if (not aide and nom=="renfort") or (aide and not contrat["cout"]):
                continue
            actes=([contrat["verbe_aide"]] if aide else [])+[contrat["verbe"],q["verbe"]]
            effets=[q["fait"]]+(["dépensé_"+contrat["cout"]] if aide else [])
            voies.append(dict(id=nom+("_avec_aide" if aide else "_direct"),
                              gestes=actes,donne=effets,retire=q.get("retire",[]),choix=q["action"],variante=q["consequence"]))
    m=dict(id=contrat["id"],strate="secondaire",ton=contrat["ton"],tension=3,
           enjeu=contrat["consequence"],voies=voies,fin=True)
    d=dict(titre=contrat["titre"],verbes=profil["verbes"],canon=profil["canon"],
           acquis=contrat["origine"]["faits"],missions=[m])
    verifier(not examiner(d)["constats"],"Divergence avec la direction de campagne")
    return d


def suites(choix):
    d=charger(BASE/"histoires.json")
    verifier(texte(choix) and choix in d["etats"],"Choisir serres ou quais")
    r=generer(d,charger(BASE/"identite.json"),d["etats"][choix],graine=42)
    return [{k:h[k] for k in ("id","titre","accroche","geste","consequence")} for h in r["contrats"]]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("choix",nargs="?",default="serres")
    p.add_argument("--profil",type=Path,default=BASE/"identite.json")
    p.add_argument("--banque",type=Path,default=BASE/"histoires.json")
    p.add_argument("--etat",type=Path)
    p.add_argument("--graine",type=int,default=42)
    p.add_argument("--nombre",type=int,default=3)
    p.add_argument("--graphe",type=Path)
    p.add_argument("--carnet",type=Path)
    p.add_argument("--issue",help="Résoudre le premier contrat")
    p.add_argument("--aider",action="store_true")
    p.add_argument("--sauver",type=Path)
    a=p.parse_args()
    try:
        d=charger(a.banque)
        profil=charger(a.profil)
        valider(d,profil)
        verifier(a.etat or a.choix in d["etats"], "État initial inconnu")
        verifier(a.issue or not (a.aider or a.sauver),"Décision requise pour appliquer un effet")
        etat=charger(a.etat) if a.etat else d["etats"][a.choix]
        r=generer(d,profil,etat,a.graine,a.nombre)
        if a.graphe or a.carnet or a.issue:
            verifier(r["contrats"],"Aucune mission disponible")
            contrat=r["contrats"][0]
            if a.issue:
                r["nouvel_etat"]=appliquer(etat,contrat,a.issue,a.aider)
            export=carnet(profil,contrat) if a.carnet else None
            for path,val in ((a.graphe,contrat["graphe"]),(a.carnet,export),(a.sauver,r.get("nouvel_etat"))):
                if path:
                    with path.open("x",encoding="utf-8") as f:
                        json.dump(val,f,ensure_ascii=False,indent=2)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return int(r["manquants"]>0)
    except (OSError,ValueError,RecursionError) as err:
        print(err,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
