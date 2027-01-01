#!/usr/bin/env python3
"""Campagne à échéances et reprises. Compiler aussi les chemins inattendus et les débuts de DLC."""
from collections import deque
from pathlib import Path
import argparse
import json
import sys
from parcours import champs, texte, verifier, liste, objet

BASE=Path(__file__).resolve().parents[1]/"assets"
AXES=("action","exploration","parole","emotion","suspense","spectacle","trajet","difficulte")


def lire(path):
    return json.loads(Path(path).read_text("utf-8-sig"),object_pairs_hook=objet)


def ok(regle,faits):
    return set(regle.get("si",[]))<=faits and not faits.intersection(regle.get("sauf",[]))


def effet(faits,regle):
    return faits.difference(regle.get("retire",[])).union(regle.get("ajoute",[]))


def valider(d):
    champs(d,"titre version entrees scenes calendrier exclusifs sondes","série")
    verifier(texte(d.get("titre")) and texte(d.get("version")),"Titre ou version absent")
    scenes=d.get("scenes")
    verifier(isinstance(scenes,dict) and scenes and all(map(texte,scenes)),"Aucune scène")
    verifier(isinstance(d.get("entrees"),dict) and d["entrees"],"Aucune entrée")
    def noms(x,k,i):
        v=liste(x,k,i)
        verifier(all(map(texte,v)) and len(set(v))==len(v),"Faits invalides — "+i)
        return set(v)
    def regle(x,i):
        for a,b in (("si","sauf"),("ajoute","retire")):
            verifier(not noms(x,a,i)&noms(x,b,i),"Contradiction — "+i)
    for k,e in d["entrees"].items():
        champs(e,"scene faits temps titre",k)
        verifier(texte(k) and texte(e.get("titre")) and texte(e.get("scene")) and e.get("scene") in scenes and
                 type(e.get("temps")) is int and e["temps"]>=0,"Entrée invalide")
        noms(e,"faits",k)
    for v in liste(d,"exclusifs","série"):
        verifier(isinstance(v,list) and len(v)>1 and all(map(texte,v)) and len(v)==len(set(v)),"Exclusivité invalide")
    derniere=0
    for x in liste(d,"calendrier","série"):
        champs(x,"a si sauf ajoute retire texte","échéance")
        verifier(type(x.get("a")) is int and derniere<=x["a"] and x["a"]>0 and texte(x.get("texte")),"Calendrier non ordonné")
        derniere=x["a"]
        regle(x,"échéance")
    for nom,s in scenes.items():
        champs(s,"titre chapitre texte details actions fin rythme minutes",nom)
        verifier(all(texte(s.get(x)) for x in ("titre","chapitre","texte")),"Texte absent — "+nom)
        v=s.get("rythme")
        verifier(isinstance(v,list) and len(v)==len(AXES) and all(type(n) is int and 0<=n<=5 for n in v)
                 and type(s.get("minutes")) is int and s["minutes"]>0,"Rythme invalide — "+nom)
        for t in liste(s,"details",nom):
            champs(t,"texte si sauf",nom)
            verifier(texte(t.get("texte")),"Détail vide")
            regle(t,nom)
        ids=set()
        verifier(texte(s.get("fin"))!=bool(liste(s,"actions",nom)),"Fin ou actions attendues — "+nom)
        for a in s.get("actions",[]):
            champs(a,"id texte vers si sauf ajoute retire duree effet echec",nom)
            verifier(all(texte(a.get(k)) for k in ("texte","effet","id","vers")) and
                     a["vers"] in scenes and a["id"] not in ids,"Geste ou cible invalide — "+nom)
            ids.add(a["id"])
            verifier("echec" not in a or texte(a["echec"]),"Rebond manquant")
            verifier(type(a.get("duree",1)) is int and a.get("duree",1)>=0,"Durée invalide")
            regle(a,nom)
    for i,sonde in enumerate(liste(d,"sondes","série")):
        champs(sonde,"nom entree gestes si sauf scene","essai")
        verifier(texte(sonde.get("nom")) and texte(sonde.get("entree")) and sonde.get("entree") in d["entrees"] and
                 texte(sonde.get("scene")) and sonde.get("scene") in scenes and all(map(texte,liste(sonde,"gestes","essai"))),"Essai invalide")
        regle(sonde,"essai")


def compiler(d,limite=18000):
    """Le dernier instant utile borne l’horloge. Les conditions passées ne sont jamais rejouées."""
    valider(d)
    verifier(type(limite) is int and limite>0,"Limite invalide")
    file=deque()
    index={}
    entree={}
    scenes=d["scenes"]
    calendrier=d.get("calendrier",[])
    fin=max([0]+[r["a"] for r in calendrier]+[x["temps"] for x in d["entrees"].values()])
    parents={}
    def chemin(i):
        seq=[]
        while parents[i][0] is not None:
            i,a=parents[i]
            seq.append(a)
        return [parents[i][1]]+list(reversed(seq))
    def ajouter(nom,faits,t,parent,geste):
        etat=(nom,frozenset(faits),min(fin,t))
        for contraires in d.get("exclusifs",[]):
            verifier(len(faits.intersection(contraires))<=1,"Faits incompatibles — "+nom+" / "+geste)
        if etat not in index:
            verifier(len(index)<limite,"Exploration interrompue. Réduire les états ou augmenter la limite.")
            i=len(index)
            parents[i]=parent,geste
            index[etat]=i
            file.append(etat)
        return index[etat]
    for k,e in d["entrees"].items():
        entree[k]=ajouter(e["scene"],set(e.get("faits",[])),e["temps"],None,k)
    vus=set()
    dates=set()
    noeuds=[]
    inverse={}
    issues={}
    avertissements=[]
    rebonds={}
    while file:
        n,f,t=etat=file.popleft()
        i=index[etat]
        s=scenes[n]
        effets=[k for k,x in enumerate(s.get("details",[])) if ok(x,f)]
        sortie={}
        if s.get("fin"):
            issues.setdefault(s["fin"],chemin(i))
        for a in s.get("actions",[]):
            if not ok(a,f):
                continue
            k=a["id"]
            vus.add((n,k))
            faits=effet(f,a)
            h=t+a.get("duree",1)
            monde=[]
            for j,x in enumerate(calendrier):
                if t<x["a"]<=h and ok(x,faits):
                    faits=effet(faits,x)
                    monde.append(j)
                    dates.add(j)
            dest=ajouter(a["vers"],faits,h,i,k)
            sortie[k]=[dest,monde]
            inverse.setdefault(dest,[]).append(i)
            if "echec" in a:
                rebonds.setdefault((n,k),chemin(i)+[k])
                if scenes[a["vers"]].get("fin"):
                    avertissements.append("Échec sans reprise — "+n+" / "+k)
        noeuds.append(dict(scene=n,details=effets,temps=t,faits=sorted(f),actions=sortie))
    atteints={n for n,_,_ in index}
    manquants=[n+"/"+a["id"] for n,s in scenes.items() for a in s.get("actions",[]) if (n,a["id"]) not in vus]
    file=deque(i for i,s in enumerate(noeuds) if scenes[s["scene"]].get("fin"))
    possibles=set(file)
    while file:
        for i in inverse.get(file.popleft(),[]):
            if i not in possibles:
                possibles.add(i)
                file.append(i)
    orphelins=[i for i in range(len(noeuds)) if i not in possibles]
    r=dict(titre=d["titre"],version=d["version"],entrees=entree,noeuds=noeuds,issues=issues,
           reprises=list(rebonds.values()),inaccessibles=sorted(set(scenes)-atteints),gestes_absents=manquants,
           dates_absentes=sorted(set(range(len(calendrier)))-dates),impasses=len(orphelins),
           exemple=chemin(orphelins[0]) if orphelins else [],anomalies=sorted(set(avertissements)))
    r["essais"]=[]
    for s in d.get("sondes",[]):
        suite=[s["entree"]]+s.get("gestes",[])
        try:
            cible=noeuds[suivre(r,suite)[-1]]
            succes=cible["scene"]==s["scene"] and ok(s,set(cible["faits"]))
            motif="" if succes else "Scène ou faits attendus absents"
        except ValueError as exc:
            succes=False
            motif=str(exc)
        r["essais"].append(dict(nom=s["nom"],ok=succes,motif=motif,parcours=suite))
    r["valide"]=not any((orphelins,manquants,r["inaccessibles"],r["dates_absentes"],avertissements,
                        any(not x["ok"] for x in r["essais"])))
    return r


def suivre(r,suite):
    verifier(isinstance(suite,list) and 1<=len(suite)<=1001 and all(map(texte,suite))
             and suite[0] in r["entrees"],"Entrée ou parcours invalide")
    chemin=[r["entrees"][suite[0]]]
    for i,k in enumerate(suite[1:],1):
        a=r["noeuds"][chemin[-1]]["actions"]
        verifier(k in a,f"Geste {i} impossible — {k}")
        chemin.append(a[k][0])
    return chemin


def restaurer(r,journal):
    champs(journal,"version suite","journal")
    verifier(journal.get("version")==r["version"],"Sauvegarde incompatible")
    return suivre(r,journal.get("suite"))


def bilan(d,r,suite):
    etapes=[]
    for p,i in enumerate(suivre(r,suite)):
        n=r["noeuds"][i]
        s=d["scenes"][n["scene"]]
        notes=[]
        if p:
            a=next(x for x in precedent["actions"] if x["id"]==suite[p])
            notes=[a["effet"]]+[d["calendrier"][j]["texte"] for j in source["actions"][suite[p]][1]]
        etapes.append(dict(scene=n["scene"],temps=n["temps"],titre=s["titre"],effets=notes,
                           texte=[s["texte"]]+[s["details"][j]["texte"] for j in n["details"]],
                           gestes=list(n["actions"]),fin=s.get("fin"),minutes=s["minutes"],rythme=s["rythme"]))
        precedent,source=s,n
    return dict(parcours=suite,etapes=etapes,faits=n["faits"],courbe=mesurer(etapes))


def mesurer(etapes):
    """Moyennes pondérées par durée et alertes contiguës, sur le seul chemin observé."""
    total=sum(e["minutes"] for e in etapes)
    verifier(total>0,"Aucune durée")
    moyennes={}
    alertes=[]
    for j,k in enumerate(AXES):
        somme=serie=0
        for e in etapes:
            v=e["rythme"][j]
            somme+=e["minutes"]*v
            serie=serie+e["minutes"] if v>=4 else 0
            seuil=8 if k in ("trajet","parole") else 16
            if serie>=seuil and serie-e["minutes"]<seuil:
                alertes.append(dict(axe=k,scene=e["scene"],minutes=serie))
        moyennes[k]=round(somme/total,2)
    return dict(minutes=total,moyennes=moyennes,alertes=alertes)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--serie",type=Path,default=BASE/"rappel.json")
    g=p.add_mutually_exclusive_group()
    g.add_argument("--chemin",nargs="+",help="Entrée puis gestes")
    g.add_argument("--reprendre",type=Path)
    p.add_argument("--suite",nargs="+",default=[])
    p.add_argument("--sauver",type=Path)
    a=p.parse_args()
    try:
        d=lire(a.serie)
        r=compiler(d)
        seq=a.chemin
        if a.reprendre:
            j=lire(a.reprendre)
            restaurer(r,j)
            seq=j["suite"]
        if seq:
            seq=seq+a.suite
            sortie=bilan(d,r,seq)
            if a.sauver:
                with a.sauver.open("x",encoding="utf-8") as f:
                    json.dump(dict(version=d["version"],suite=seq),f,ensure_ascii=False)
        else:
            verifier(not a.sauver and not a.suite,"Choisir une entrée ou une sauvegarde")
            sortie={k:v for k,v in r.items() if k!="noeuds"}
            sortie.update(etats=len(r["noeuds"]),transitions=sum(len(n["actions"]) for n in r["noeuds"]))
        print(json.dumps(sortie,ensure_ascii=False,indent=2))
        return int(not r["valide"])
    except (OSError,ValueError,RecursionError) as exc:
        print(exc,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
