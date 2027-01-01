#!/usr/bin/env python3
"""Examiner les routes d'une campagne, ses promesses et les informations de ses personnages."""
import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier


def mots(obj, cle, ici, requis=False):
    val = liste(obj, cle, ici)
    verifier(all(map(texte, val)) and len(val) == len(set(val)) and (val or not requis),
             f"{ici}.{cle} — liste absente, vide ou répétée")
    return val


def valider(d):
    champs(d, "titre canon alias acquis verbes missions", "campagne")
    verifier(texte(d.get("titre")), "Titre manquant")
    for cle in ("canon", "alias"):
        dic = d.get(cle, {})
        verifier(isinstance(dic, dict) and all(texte(k) and texte(v) for k,v in dic.items()),
                 f"{cle} invalide")
    verifier(not set(d.get("alias", {})) & set(d.get("alias", {}).values()), "Alias chaîné ou circulaire")
    mots(d, "verbes", "campagne", True)
    mots(d, "acquis", "campagne")
    missions = {}
    for m in liste(d, "missions", "campagne"):
        champs(m, "id strate apres exclut besoins tension ton enjeu annonce paie voies fin", "mission")
        k = m.get("id")
        verifier(texte(k) and k not in missions, f"Identifiant manquant ou répété — {k}")
        verifier(all(texte(m.get(x)) for x in ("ton","enjeu","strate")), f"{k} — ton, strate ou enjeu")
        verifier(type(m.get("tension")) is int and 1 <= m["tension"] <= 5, f"{k} — tension entre 1 et 5")
        verifier(type(m.get("fin", False)) is bool, f"{k} — fin invalide")
        for cle in ("apres","exclut","besoins","annonce","paie"):
            mots(m, cle, k)
        ids = set()
        for v in liste(m, "voies", k):
            champs(v, "id gestes si sauf donne retire savoir dit monde trajet evolution recompense plafond "
                      "choix variante sauvegarde", k)
            nom = v.get("id")
            verifier(texte(nom) and nom not in ids, f"{k} — voie manquante ou répétée")
            ids.add(nom)
            for cle in ("si","sauf","donne","retire","sauvegarde"):
                mots(v, cle, k)
            verbes = liste(v, "gestes", k)
            verifier(verbes and all(map(texte, verbes)), f"{k} — gestes requis")
            verifier(not set(v.get("donne", [])) & set(v.get("retire", [])), f"{k} — effet contradictoire")
            for champ in ("trajet","recompense","plafond"):
                verifier(type(v.get(champ,0)) in (float,int) and 0 <= v.get(champ,0) < float("inf"),
                         f"{k} — {champ} invalide")
            for champ in ("evolution", "choix", "variante"):
                if champ in v:
                    verifier(texte(v[champ]), f"{k} — {champ} doit décrire un effet")
            for champ in ("savoir","dit","monde"):
                tab = v.get(champ, {})
                verifier(isinstance(tab,dict) and all(texte(i) for i in tab), f"{k} — {champ}")
                for a in tab:
                    if champ == "monde":
                        verifier(texte(tab[a]), f"{k} — {a}")
                    else:
                        mots(tab, a, k, True)
        verifier(ids, f"{k} — aucune voie")
        missions[k] = m
    verifier(missions and any(m.get("fin") for m in missions.values()), "Prévoir une conclusion")
    return missions


def examiner(d, limite=30000):
    missions = valider(d)
    constats, vus, signatures = [], set(), defaultdict(list)
    def noter(p, code, ou, detail, action, chemin=()):
        cle = (code, ou, detail)
        if cle in vus:
            return
        vus.add(cle)
        constats.append(dict(priorite=p, code=code, lieu=ou, detail=detail,
                             corriger=action, route=list(chemin)))
    def nom(n):
        return d.get("alias",{}).get(n,n)
    def temoins(v, cle):
        return {(nom(personne),info) for personne,faits in v.get(cle,{}).items() for info in faits}
    def signature(v):
        return (frozenset(v.get("donne",[])), frozenset(v.get("retire",[])), frozenset(temoins(v,"savoir")),
                v.get("variante"), v.get("recompense"), tuple(sorted(v.get("monde",{}).items())))
    for k,m in missions.items():
        for dep in m.get("apres",[]) + m.get("exclut",[]):
            if dep not in missions or k == dep:
                noter(0,"DEPENDANCE",k,dep,"Corriger la référence avant de tester les branches.")
        offres = {}
        for v in m["voies"]:
            ou = k + "/" + v["id"]
            signatures[tuple(v["gestes"])].append((ou,m["enjeu"],v.get("evolution")))
            if v.get("choix"):
                sig = signature(v)
                if sig in offres:
                    noter(1,"CHOIX",ou,offres[sig],"Distinguer ce qui change ou annoncer un choix d’expression.")
                offres[sig] = ou
            manque = set(v["gestes"]) - set(d["verbes"])
            if manque:
                noter(0,"VERBE",ou,", ".join(sorted(manque)),"Confirmer les commandes disponibles ou remplacer le geste.")
            for fait,valeur in v.get("monde",{}).items():
                attendu = d.get("canon",{}).get(fait)
                if attendu and attendu != valeur:
                    noter(1,"CANON",ou,f"{fait} — {valeur} au lieu de {attendu}",
                          "Vérifier la version de la bible et distinguer croyance, mensonge et vérité.")
            if v.get("trajet",0) > 90 and not v.get("evolution"):
                noter(2,"TRAJET",ou,str(v["trajet"])+" s déclarées sans évolution",
                      "Chronométrer la route directe. Déplacer la remise ou laisser choisir un raccourci.")
            if "plafond" in v and v.get("recompense",0)>v["plafond"]:
                noter(2,"GAIN",ou,f'{v["recompense"]} > {v["plafond"]}',"Comparer au coût du prochain achat utile.")
            if "sauvegarde" in v:
                pertes = set(v.get("donne",[]))-set(v["sauvegarde"])
                if pertes:
                    noter(0,"REPRISE",ou,", ".join(sorted(pertes)),"Rejouer chargement et migration avec ces faits.")
    for gestes, items in signatures.items():
        if len(set(x[0].split("/")[0] for x in items))>1 and len(gestes)>1 and any(not x[2] for x in items):
            noter(2,"DOUBLON",items[-1][0]," → ".join(gestes)+" · "+", ".join(x[0] for x in items),
                  "Comparer enjeu et résistance. Fusionner si changer les noms suffit à produire le doublon.")
    debut = (frozenset(),frozenset(d.get("acquis",[])),frozenset(),frozenset(),())
    file, parents = deque([debut]), {debut:None}
    possibles, finales, fins, bilan = set(), [], set(), Counter()
    def preuve(etat):
        chemin = []
        while parents[etat]:
            etat,voie = parents[etat]
            chemin.append(voie)
        return tuple(reversed(chemin))
    while file:
        etat = file.popleft()
        faits, inventaire, memoire, fils, derniers = etat
        precedent = missions.get(derniers[-1]) if derniers else None
        if precedent and precedent.get("fin"):
            k = precedent["id"]
            fins.add(k)
            if len(finales)<10:
                finales.append(preuve(etat))
            for fil in sorted(fils):
                noter(1,"ABANDON",k,fil,"Donner une réponse, un rappel ou nommer la suite concernée.",preuve(etat))
            continue
        nb = 0
        for k,m in missions.items():
            if k in faits or not faits.issuperset(m.get("apres",[])) or not faits.isdisjoint(m.get("exclut",[])):
                continue
            if not inventaire.issuperset(m.get("besoins",[])):
                continue
            for v in m["voies"]:
                if (not inventaire.issuperset(v.get("si",[])) or not inventaire.isdisjoint(v.get("sauf",[]))
                        or not set(v["gestes"]).issubset(d["verbes"])):
                    continue
                nb += 1
                ou = k+"/"+v["id"]
                if ou not in possibles:
                    bilan[m["strate"]]+=1
                possibles.add(ou)
                transmis = temoins(v, "savoir")
                for qui,info in sorted(temoins(v,"dit")-memoire-transmis):
                    noter(1,"SAVOIR",ou,f"{qui} ignore {info}","Prévoir témoin, message reçu ou réplique conditionnelle.",
                          preuve(etat)+(ou,))
                for fil in sorted(set(m.get("paie",[]))-fils):
                    noter(1,"SANS_AMORCE",ou,fil,"Prévoir une amorce alternative sur ce trajet.",preuve(etat)+(ou,))
                suite = derniers+(k,)
                if len(suite)==3:
                    scenes = [missions[t] for t in suite]
                    if min(i["tension"] for i in scenes)>=4 or len({i["ton"] for i in scenes})==1:
                        noter(2,"RYTHME",k," → ".join(suite),"Essayer un changement de registre ou un répit jouable.",
                              preuve(etat)+(ou,))
                cible = (faits|{k},(inventaire-set(v.get("retire",[])))|set(v.get("donne",[])),
                         memoire|transmis,(fils-set(m.get("paie",[])))|set(m.get("annonce",[])),suite[-2:])
                if cible not in parents:
                    verifier(len(parents)<limite,"Exploration incomplète. Découper la campagne par actes ou relever la limite.")
                    parents[cible]=(etat,ou)
                    file.append(cible)
        if not nb:
            noter(0,"IMPASSE",derniers[-1] if derniers else "départ",", ".join(sorted(inventaire)) or "aucun acquis",
                  "Tester une condition manquante ou une conséquence qui a fermé toutes les issues.",preuve(etat))
    for k,m in missions.items():
        for v in m["voies"]:
            ou = k+"/"+v["id"]
            if ou not in possibles:
                noter(0,"INACCESSIBLE",ou,"Aucun trajet valide","Vérifier les exclusions, ressources et prérequis.")
    return dict(titre=d["titre"],etats=len(parents),voies=len(possibles),strates=dict(bilan),
                fins=sorted(fins),exemples=finales,constats=sorted(constats,key=lambda c:c["priorite"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("campagne",type=Path)
    p.add_argument("--limite",type=int,default=30000)
    a=p.parse_args()
    try:
        r=examiner(json.loads(a.campagne.read_text("utf-8-sig"),object_pairs_hook=objet),a.limite)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        sys.exit(int(any(x["priorite"]<=1 for x in r["constats"])))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
