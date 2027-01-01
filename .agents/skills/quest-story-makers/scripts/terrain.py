#!/usr/bin/env python3
"""Jouer ou vérifier un scénario avec facultés, témoins, rivaux et déduction."""
import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from direction import mots
from enquete import deduire, etablir
from parcours import champs, liste, objet, texte, verifier


def charger(path):
    return json.loads(Path(path).read_text("utf-8-sig"), object_pairs_hook=objet)


@dataclass(frozen=True)
class Etat:
    lieu: str
    faits: frozenset
    souvenirs: frozenset
    liens: tuple


def valider(d, affaire):
    etablir(affaire)
    champs(d,"titre version debut acquis verbes faits personnages lieux reactions exigences","scénario")
    for cle in ("titre","version","debut"):
        verifier(texte(d.get(cle)),cle+" manquant")
    lieux, pers = d.get("lieux"), d.get("personnages")
    verifier(isinstance(lieux,dict) and d["debut"] in lieux and isinstance(pers,dict),"Décor incomplet")
    faits = set(mots(d,"faits","scénario",True)) | set(affaire["preuves"])
    verbes = set(mots(d,"verbes","scénario",True))
    verifier(set(mots(d,"acquis","scénario"))<=faits, "Acquis inconnu")
    for nom,fiche in pers.items():
        champs(fiche,"veut limite habitude",nom)
        verifier(all(texte(fiche.get(c)) for c in ("veut","limite","habitude")), "Personnage incomplet")
    def commun(a,ici):
        for k in ("si","sauf","ajoute","retire"):
            verifier(set(mots(a,k,ici))<=faits, f"{ici} — fait inconnu dans {k}")
        for oui,non in (("si","sauf"),("ajoute","retire")):
            verifier(not set(a.get(oui,[])) & set(a.get(non,[])), ici+" — conditions incompatibles")
        for k in ("temoins","lien","minimum"):
            tab=a.get(k,{})
            verifier(isinstance(tab,dict) and set(tab)<=pers.keys(),ici+" — personnage inconnu")
            for nom,v in tab.items():
                if k=="temoins":
                    verifier(set(mots(tab,nom,ici,True))<=faits, ici+" — souvenir inconnu")
                else:
                    verifier(type(v) is int and -3<=v<=3,ici+" — relation hors bornes")
        if "deduction" in a:
            verifier(type(a["deduction"]) is bool,ici+" — déduction attendue")
        verifier(texte(a.get("texte")),ici+" — texte absent")
    base = "texte si sauf ajoute retire temoins lien minimum deduction"
    for lieu,b in lieux.items():
        champs(b, "texte actions fin",lieu)
        actions = b.get("actions",{})
        verifier(texte(b.get("texte")) and isinstance(actions,dict) and type(b.get("fin",False)) is bool
                 and bool(actions)!=b.get("fin",False),lieu+" — actions ou fin attendues")
        for k,a in actions.items():
            champs(a,base+" vers verbe effet accusation",k)
            verifier(texte(k) and texte(a.get("vers")) and a["vers"] in lieux and a.get("verbe") in d["verbes"]
                     and texte(a.get("effet")),lieu+" — action incomplète")
            if "accusation" in a:
                verifier(a["accusation"] in affaire["suspects"],"Accusé inconnu")
            commun(a,k)
    ids=set()
    for r in liste(d,"reactions","scénario"):
        champs(r,base+" id lieu acteur sait", "réaction")
        rid=r.get("id")
        verifier(texte(rid) and rid not in ids and texte(r.get("lieu")) and r["lieu"] in lieux and
                 texte(r.get("acteur")) and r["acteur"] in pers, "Réaction sans identité, lieu ou acteur")
        ids.add(rid)
        verifier(set(mots(r,"sait",rid,True))<=faits, "Savoir invalide")
        commun(r,rid)
    verifier(set(mots(d,"exigences","scénario")) <= {k for k,v in lieux.items() if v.get("fin")},
             "Conclusion inconnue")
    return verbes


def memoire(etat, acteur):
    return {f for q,f in etat.souvenirs if acteur==q}


def dossier(e,affaire):
    return deduire(affaire, e.faits & affaire["preuves"].keys())


def possible(e,a,affaire):
    return (e.faits.issuperset(a.get("si",[])) and e.faits.isdisjoint(a.get("sauf",[]))
            and all(dict(e.liens)[k]>=n for k,n in a.get("minimum",{}).items())
            and ("deduction" not in a or dossier(e,affaire)["unique"]==a["deduction"]))


def effets(etat,a):
    faits = (etat.faits-set(a.get("retire",[])))|set(a.get("ajoute",[]))
    souvenirs=set(etat.souvenirs)
    for nom,infos in a.get("temoins",{}).items():
        verifier(set(infos)<=faits, f"Témoignage impossible pour {nom} — {set(infos)-faits}")
        souvenirs.update((nom,f) for f in infos)
    liens=tuple((nom,max(-3,min(3,v+a.get("lien",{}).get(nom,0)))) for nom,v in etat.liens)
    return Etat(a.get("vers",etat.lieu),faits,frozenset(souvenirs),liens)


def jouer(e,a,d,affaire):
    verifier(possible(e,a,affaire),"Action indisponible")
    notes=[a["effet"]]
    dus=[]
    if "accusation" in a:
        if a["accusation"]!=affaire["auteur"]:
            notes.append("La reconstitution du lendemain innocente la personne désignée. Le tort reste à réparer.")
        elif not dossier(e,affaire)["unique"]:
            notes.append("Tu avais vu juste. Faute de preuves, la commission a classé le dossier.")
        else:
            notes.append("Les preuves résistent au contre-interrogatoire. Le procès-verbal est rectifié.")
    e=effets(e,a)
    acteurs=set()
    for r in d["reactions"]:
        q=r["acteur"]
        if (q not in acteurs and e.lieu==r["lieu"] and memoire(e,q).issuperset(r["sait"])
                and possible(e,r,affaire)):
            e=effets(e,r)
            acteurs.add(q)
            dus.append(r["id"])
            notes.append(r["texte"])
    return e,notes,dus


def compiler(d,affaire,sans=(),limite=12000):
    verbes=valider(d,affaire)
    verifier(set(sans)<=verbes and limite>0,"Capacité inconnue ou limite invalide")
    depart=Etat(d["debut"],frozenset(d.get("acquis",[])),frozenset(),tuple((n,0) for n in d["personnages"]))
    numero={depart:0}
    file=deque([depart])
    parents={0:None}
    def route(i):
        chemin=[]
        while parents[i]:
            i,k=parents[i]
            chemin.append(k)
        return list(reversed(chemin))
    graphe, fins, erreurs, deja, reactions, actifs=[],{},[],set(),set(),set()
    retours={}
    terminaux=set()
    preuves=set()
    while file:
        e=file.popleft()
        i=numero[e]
        bloc=d["lieux"][e.lieu]
        carnet=dossier(e,affaire)
        if carnet["unique"]:
            preuves.add(tuple(ind["id"] for ind in carnet["dossier"]))
        actions=[]
        for k,a in bloc.get("actions",{}).items():
            if a["verbe"] in sans or not possible(e,a,affaire):
                continue
            cible,notes,vus=jouer(e,a,d,affaire)
            reactions.update(vus)
            actifs.add(e.lieu+"/"+k)
            if cible not in numero:
                verifier(len(numero)<limite,"Graphe incomplet. Réduire le périmètre ou relever la limite.")
                numero[cible]=len(numero)
                parents[numero[cible]]=(i,k)
                file.append(cible)
            j=numero[cible]
            retours.setdefault(j,set()).add(i)
            actions.append(dict(id=k,texte=a["texte"],vers=j,notes=notes))
        if bloc.get("fin"):
            terminaux.add(i)
            fins.setdefault(e.lieu,route(i))
        elif not actions and e.lieu not in deja:
            erreurs.append(dict(impasse=e.lieu,route=route(i)))
            deja.add(e.lieu)
        graphe.append(dict(lieu=e.lieu,texte=bloc["texte"],fin=bool(bloc.get("fin")),actions=actions,
                           faits=sorted(e.faits),liens=dict(e.liens),dossier=carnet,
                           temoins={n:sorted(memoire(e,n)) for n in d["personnages"]}))
    retour=deque(terminaux)
    viables=set(terminaux)
    while retour:
        for i in retours.get(retour.popleft(),set())-viables:
            viables.add(i)
            retour.append(i)
    perdus=set(range(len(graphe)))-viables
    if perdus:
        erreurs.append(dict(sans_issue=len(perdus),route=route(min(perdus))))
    for k in d.get("exigences",[]):
        if k not in fins:
            erreurs.append(dict(fin_inaccessible=k))
    absents=sorted({n+"/"+a for n,b in d["lieux"].items() for a in b.get("actions",{})}-actifs)
    impossibles=sorted({r["id"] for r in d["reactions"]}-reactions)
    sol=etablir(affaire)["preuves_minimales"]
    faisables=[s for s in sol if any(set(s)<=set(p) for p in preuves)]
    return dict(titre=d["titre"],version=d["version"],question=affaire["question"],etats=len(graphe),
                fins=fins,terminaux=len(terminaux),actions=len(actifs),reactions=sorted(reactions),
                actions_absentes=absents,reactions_absentes=impossibles,preuves_accessibles=faisables,
                erreurs=erreurs,graphe=graphe)


def rejouer(r,chemin):
    i=0
    notes=[]
    for k in chemin:
        act=next((x for x in r["graphe"][i]["actions"] if x["id"]==k),None)
        verifier(act is not None, f"{k} impossible à {r['graphe'][i]['lieu']}")
        i=act["vers"]
        notes.extend(act["notes"])
    return r["graphe"][i], notes


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    p.add_argument("affaire",type=Path)
    p.add_argument("--sans",action="append",default=[])
    p.add_argument("--faire",nargs="+",default=[])
    p.add_argument("--jouer",action="store_true")
    p.add_argument("--sauver",type=Path)
    p.add_argument("--reprendre",type=Path)
    a=p.parse_args()
    try:
        r=compiler(charger(a.scene),charger(a.affaire),a.sans)
        suite=[]
        if a.reprendre:
            sauvegarde=charger(a.reprendre)
            champs(sauvegarde,"version titre sans suite","reprise")
            verifier(sauvegarde.get("version")==r["version"] and sauvegarde.get("titre")==r["titre"]
                     and sauvegarde.get("sans")==sorted(a.sans) and isinstance(sauvegarde.get("suite"),list),
                     "Contexte de sauvegarde différent")
            suite=sauvegarde["suite"]
        suite=suite+a.faire
        e,notes=rejouer(r,suite)
        if a.jouer:
            while True:
                print(*notes,e["texte"],sep="\n")
                if e["fin"]:
                    break
                for action in e["actions"]:
                    print(action["id"],"·",action["texte"])
                try:
                    k=input("Action, ? pour le dossier, q pour quitter > ").strip()
                except EOFError:
                    break
                if k=="q":
                    break
                if k=="?":
                    for piece in e["dossier"]["dossier"]:
                        print(piece["nature"],"·",piece["observation"])
                act=next((x for x in e["actions"] if x["id"]==k),None)
                if act:
                    suite.append(k)
                    e,notes=r["graphe"][act["vers"]],act["notes"]
                else:
                    notes=[]
        elif suite:
            print(json.dumps(dict(arrivee=e,journal=notes),ensure_ascii=False,indent=2))
        else:
            print(json.dumps({k:v for k,v in r.items() if k!="graphe"},ensure_ascii=False,indent=2))
        if a.sauver:
            with a.sauver.open("x",encoding="utf-8") as f:
                json.dump(dict(titre=r["titre"],version=r["version"],sans=sorted(a.sans),suite=suite),f,ensure_ascii=False)
        return int(bool(r["erreurs"]))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
