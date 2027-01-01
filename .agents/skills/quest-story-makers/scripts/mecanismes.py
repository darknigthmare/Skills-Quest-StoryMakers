#!/usr/bin/env python3
"""Compiler une énigme déterministe en graphe de gestes et vérifier les reprises."""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier


def lire(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=objet)


def domaine(v):
    return type(v) is int or texte(v)


def regles(d):
    champs(d,"titre version roles variables depart actions fins variantes","énigme")
    verifier(texte(d.get("titre")) and texte(d.get("version")), "Titre et version requis")
    roles=liste(d,"roles","énigme")
    verifier(roles and all(map(texte,roles)) and len(set(roles))==len(roles), "Rôles invalides")
    dom=d.get("variables")
    verifier(isinstance(dom,dict) and dom and all(map(texte,dom)), "Variables requises")
    for k,v in dom.items():
        verifier(isinstance(v,list) and v and all(map(domaine,v)) and len(set(v))==len(v), "Domaine invalide — "+k)

    def motif(m,ici):
        verifier(isinstance(m,dict) and all(k in dom and domaine(v) and v in dom[k] for k,v in m.items()),
                 "Valeur hors domaine — "+ici)
    motif(d.get("depart"),"départ")
    verifier(d["depart"].keys()==dom.keys(),"Départ incomplet")
    for typ in ("variantes","fins","actions"):
        table=d.get(typ,{})
        verifier(isinstance(table,dict) and (table or typ=="variantes") and all(map(texte,table)),typ+" invalide")
        for nom,v in table.items():
            if typ!="actions":
                motif(v,nom)
                verifier(v,"Condition vide — "+nom)
                continue
            champs(v,"role titre geste indice effet cas",nom)
            verifier(v.get("role") in roles and all(texte(v.get(k)) for k in ("titre","geste","indice","effet")),
                     "Décrire le geste et la réponse perceptible — "+nom)
            cas=liste(v,"cas",nom)
            verifier(cas,"Aucun effet — "+nom)
            for c in cas:
                champs(c,"si poser ajouter",nom)
                motif(c.get("si",{}),nom)
                motif(c.get("poser",{}),nom)
                delta=c.get("ajouter",{})
                verifier(isinstance(delta,dict) and all(k in dom and type(n) is int and n for k,n in delta.items())
                         and not set(delta).intersection(c.get("poser",{})), "Variation invalide — "+nom)
                verifier(delta or c.get("poser"),"Geste sans effet — "+nom)
    return dom


def satisfait(etat,si):
    return all(etat[k]==v for k,v in si.items())


def compiler(d,variante=None,sans=(),limite=12000):
    dom=regles(d)
    verifier(variante is None or variante in d.get("variantes",{}),"Variante inconnue")
    verifier(set(sans)<=set(d["actions"]) and type(limite) is int and limite>0,"Filtre ou limite invalide")
    depart=dict(d["depart"])
    if variante is not None:
        depart.update(d["variantes"][variante])
    def cle(e):
        return tuple(e[k] for k in dom)
    file=deque([depart])
    index={cle(depart):0}
    inverse=defaultdict(list)
    parents={0:None}
    def historique(i):
        seq=[]
        while parents[i] is not None:
            i,k=parents[i]
            seq.append(k)
        return list(reversed(seq))
    noeuds,actives,issues=[],set(),{}
    while file:
        etat=file.popleft()
        i=index[cle(etat)]
        fins=[nom for nom,c in d["fins"].items() if satisfait(etat,c)]
        verifier(len(fins)<=1,"Deux conclusions se chevauchent")
        fin=fins[0] if fins else None
        actions={}
        if fin:
            issues.setdefault(fin,historique(i))
        else:
            for nom,a in d["actions"].items():
                if nom in sans:
                    continue
                cas=[c for c in a["cas"] if satisfait(etat,c.get("si",{}))]
                verifier(len(cas)<=1,"Conditions ambiguës — "+nom)
                if not cas:
                    continue
                c=cas[0]
                cible={**etat,**c.get("poser",{})}
                for var,n in c.get("ajouter",{}).items():
                    verifier(type(etat[var]) is int,"Variation non numérique — "+nom)
                    cible[var]+=n
                if any(cible[k] not in dom[k] for k in dom):
                    continue
                verifier(cible!=etat,"Geste sans effet atteignable — "+nom)
                h=cle(cible)
                if h not in index:
                    verifier(len(index)<limite,"Exploration interrompue, réduire les domaines ou augmenter la limite.")
                    index[h]=len(index)
                    parents[index[h]]=(i,nom)
                    file.append(cible)
                actions[nom]=index[h]
                inverse[index[h]].append((i,nom))
                actives.add(nom)
        noeuds.append(dict(etat=etat,actions=actions,fin=fin))
    file=deque(i for i,n in enumerate(noeuds) if n["fin"])
    distances={i:0 for i in file}
    while file:
        j=file.popleft()
        for i,k in inverse[j]:
            if i not in distances:
                distances[i]=distances[j]+1
                file.append(i)
    for i,n in enumerate(noeuds):
        n["distance"]=distances.get(i)
        n["pistes"]=[a for a,j in n["actions"].items() if i in distances and distances.get(j)==distances[i]-1]
    orphelins=[i for i in range(len(noeuds)) if i not in distances]
    absentes=sorted(set(d["fins"])-set(issues))
    return dict(titre=d["titre"],version=d["version"],variante=variante,etats=len(noeuds),
                transitions=sum(len(n["actions"]) for n in noeuds),issues=issues,
                gestes_absents=sorted(set(d["actions"])-actives-set(sans)),fins_absentes=absentes,
                sans_issue=len(orphelins),exemple=historique(orphelins[0]) if orphelins else None,graphe=noeuds)


def rejouer(compilation,suite):
    pos=0
    verifier(isinstance(suite,list) and len(suite)<=10000,"Journal illisible ou trop long")
    for i,k in enumerate(suite,1):
        actions=compilation["graphe"][pos]["actions"]
        verifier(texte(k) and k in actions,f"Étape {i} impossible — {k}")
        pos=actions[k]
    return pos


def bilan(d,variante=None,sans=()):
    r=compiler(d,variante,sans)
    del r["graphe"]
    return r


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("enigme",type=Path)
    p.add_argument("--variante")
    p.add_argument("--sans",action="append",default=[])
    p.add_argument("--faire",nargs="*")
    a=p.parse_args()
    try:
        r=compiler(lire(a.enigme),a.variante,a.sans)
        if a.faire is not None:
            print(json.dumps(r["graphe"][rejouer(r,a.faire)],ensure_ascii=False,indent=2))
        else:
            del r["graphe"]
            print(json.dumps(r,ensure_ascii=False,indent=2))
        sys.exit(int(bool(r["sans_issue"] or r["fins_absentes"])))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
