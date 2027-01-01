#!/usr/bin/env python3
"""Composer une trajectoire émotionnelle et tester une finale à partir des gestes pratiqués."""
import argparse
from collections import deque
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier

SOURCE = Path(__file__).resolve().parents[1] / "assets" / "finale.json"


def lire(path=SOURCE):
    return json.loads(Path(path).read_text("utf-8-sig"), object_pairs_hook=objet)


def bibliotheque(d):
    verifier(isinstance(d, dict), "Objet attendu")
    p=d.get("palette")
    verifier(isinstance(p,dict) and p and len(p)<=100,"Palette absente ou supérieure à cent nuances")
    for nom,x in p.items():
        champs(x,"registre intensite levier signe vigilance",nom)
        verifier(texte(nom) and all(texte(x.get(k)) for k in ("registre","levier","signe","vigilance"))
                 and type(x.get("intensite")) is int and 1<=x["intensite"]<=5,"Nuance incomplète — "+nom)
    return p


def analyser(d,suite):
    p=bibliotheque(d)
    verifier(isinstance(suite,(list,tuple)) and suite and all(texte(x) and x in p for x in suite),
             "Préciser une suite d’émotions de la palette")
    memes=fortes=0
    alertes=[]
    for i,k in enumerate(suite):
        memes=memes+1 if i and p[k]["registre"]==p[suite[i-1]]["registre"] else 1
        fortes=fortes+1 if p[k]["intensite"]>=4 else 0
        if memes==3:
            alertes.append(dict(position=i+1,motif="Registre répété",essai="Inverser qui prend l’initiative."))
        if fortes==3:
            alertes.append(dict(position=i+1,motif="Intensité soutenue",essai="Essayer une respiration jouable ici."))
        if i and k==suite[i-1]:
            alertes.append(dict(position=i+1,motif="Même cible",essai="Essayer un second geste avec une réaction différente."))
    return dict(courbe=[dict(emotion=k,**p[k]) for k in suite],alertes=alertes)


def missions(d, ids, dossier=SOURCE.parent):
    """Aligner dans l’ordre choisi les intentions déclarées du catalogue."""
    verifier(isinstance(ids, (list, tuple)) and ids and all(map(texte, ids)), "Liste de missions attendue")
    index = {}
    for chemin in sorted(Path(dossier).glob("missions-*.json")):
        fiches = lire(chemin)
        verifier(isinstance(fiches, list), "Famille invalide — " + chemin.name)
        for q in fiches:
            verifier(isinstance(q, dict) and all(texte(q.get(k)) for k in ("id", "titre", "emotion")),
                     "Fiche incomplète — " + chemin.name)
            verifier(q["id"] not in index, "Mission dupliquée — " + q["id"])
            index[q["id"]] = q
    for cle in ids:
        verifier(cle in index, "Mission inconnue — " + cle)
    palette = bibliotheque(d)
    nuances = {k.casefold(): k for k in palette}
    suite = []
    for cle in ids:
        nuance = index[cle]["emotion"].strip().casefold()
        verifier(nuance in nuances, "Émotion absente de la palette — " + nuance)
        suite.append(nuances[nuance])
    rapport = analyser(d, suite)
    for cle, ligne in zip(ids, rapport["courbe"]):
        ligne.update(mission=cle, titre=index[cle]["titre"])
    return rapport


def composer(d,taille=5,cible=None,debut=None,interdites=()):
    """Optimiser l’écart aux intensités voulues, avec des changements de registre et sans doublon."""
    p=bibliotheque(d)
    verifier(type(taille) is int and 1<=taille<=12,"Choisir une taille entre 1 et 12")
    verifier(isinstance(interdites,(list,tuple,set)) and all(texte(x) and x in p for x in interdites),
             "Émotion exclue inconnue")
    disponibles=sorted(set(p)-set(interdites))
    verifier(len(disponibles)>=taille and (debut is None or debut in disponibles),"Départ ou nuances insuffisantes")
    if cible is None:
        cible=([2,4,2,5,3]*3)[:taille]
    verifier(isinstance(cible,(list,tuple)) and len(cible)==taille and
             all(type(n) is int and 1<=n<=5 for n in cible),"Courbe invalide")
    candidats=[(0,())]
    for i,valeur in enumerate(cible):
        suivants=[]
        for score,suite in candidats:
            for k in disponibles:
                if k in suite or (i==0 and debut and debut!=k):
                    continue
                malus=abs(p[k]["intensite"]-valeur)*3
                if i and p[suite[-1]]["registre"]==p[k]["registre"]:
                    malus+=5
                if i>=2 and all(p[x]["intensite"]>=4 for x in (*suite[-2:],k)):
                    malus+=4
                suivants.append((score+malus,suite+(k,)))
        candidats=sorted(suivants)[:128]
    cout,suite=candidats[0]
    return dict(cible=list(cible),cout=cout,**analyser(d,suite))


def table(d,k):
    obj=d.get(k)
    verifier(isinstance(obj,dict) and obj and all(map(texte,obj)),k+" absent ou vide")
    return obj


def valider(d):
    champs(d,"mission palette maitrise faits lecons profils depart scenes","finale")
    bibliotheque(d)
    verifier(texte(d.get("mission")),"Mission manquante")
    m=table(d,"maitrise")
    verifier(all(type(x) is int and 2<=x<=50 for x in m.values()),"Pratiquer chaque geste dans au moins deux scènes")
    noms=liste(d,"faits","finale")
    verifier(all(map(texte,noms)) and len(set(noms))==len(noms),"Faits invalides")
    faits=set(noms)
    def verifier_listes(x,cles,n,connus):
        for k in cles:
            a=liste(x,k,n)
            verifier(all(map(texte,a)) and len(set(a))==len(a) and set(a)<=set(connus),n+" / "+k+" invalide")
    def changements(x,n):
        verifier_listes(x,("si","sauf","ajoute","retire"),n,faits)
        for a,b in (("si","sauf"),("ajoute","retire")):
            verifier(not set(x.get(a,[])).intersection(x.get(b,[])),"Contradiction — "+n)
    lecons=table(d,"lecons")
    for k,l in lecons.items():
        champs(l,"texte gestes ajoute retire optionnelle",k)
        verifier(texte(l.get("texte")) and type(l.get("optionnelle",False)) is bool,"Leçon invalide — "+k)
        verifier_listes(l,("gestes",),k,m)
        changements(l,k)
    profils=table(d,"profils")
    for k,seq in profils.items():
        verifier(isinstance(seq,list) and all(texte(t) and t in lecons for t in seq)
                 and len(set(seq))==len(seq),"Une leçon doit être connue et unique — "+k)
    scenes=table(d,"scenes")
    verifier(texte(d.get("depart")) and d["depart"] in scenes,"Départ absent")
    for k,s in scenes.items():
        champs(s,"texte fin actions",k)
        verifier(texte(s.get("texte")) and ("fin" not in s or texte(s["fin"])) and
                 bool(liste(s,"actions",k))!=("fin" in s),"Fin ou actions attendues — "+k)
        ids=set()
        for a in s.get("actions",[]):
            champs(a,"id texte resultat vers gestes si sauf ajoute retire revers",k)
            verifier(all(texte(a.get(n)) for n in ("id","texte","resultat","vers")) and
                     a["vers"] in scenes and a["id"] not in ids and type(a.get("revers",False)) is bool,
                     "Geste incomplet ou cible inconnue — "+k)
            ids.add(a["id"])
            verifier_listes(a,("gestes",),k,m)
            changements(a,k)


def _etat(d,profil,sans=()):
    verifier(texte(profil) and profil in d["profils"],"Profil inconnu")
    verifier(isinstance(sans,(tuple,list,set)) and all(texte(k) and k in d["lecons"] for k in sans),
             "Retrait de leçon invalide")
    pratiques={x:[] for x in d["maitrise"]}
    faits=set()
    for nom in d["profils"][profil]:
        if nom in sans:
            continue
        l=d["lecons"][nom]
        for x in l.get("gestes",[]):
            pratiques[x].append(nom)
        faits.difference_update(l.get("retire",[]))
        faits.update(l.get("ajoute",[]))
    acquis={x for x,v in pratiques.items() if len(v)>=d["maitrise"][x]}
    return (d["depart"],frozenset(faits)),pratiques,acquis


def _options(d,etat,acquis):
    scene,faits=etat
    for a in d["scenes"][scene].get("actions",[]):
        manque=sorted(set(a.get("gestes",[]))-acquis)
        requis=sorted(set(a.get("si",[]))-faits)
        obstacle=sorted(faits.intersection(a.get("sauf",[])))
        destination=(a["vers"],faits.difference(a.get("retire",[])).union(a.get("ajoute",[])))
        motif=dict(gestes=manque,faits=requis,interdits=obstacle)
        yield a,destination,motif if any(motif.values()) else None


def jouer(d,profil,gestes,sans=()):
    valider(d)
    verifier(isinstance(gestes,(list,tuple)) and all(map(texte,gestes)),"Suite de gestes invalide")
    etat,pratiques,acquis=_etat(d,profil,sans)
    historique=[]
    for i,k in enumerate(gestes):
        choix={a["id"]:(a,cible) for a,cible,blocage in _options(d,etat,acquis) if not blocage}
        verifier(k in choix,f"Geste {i+1} impossible — {k} depuis {etat[0]}")
        a,etat=choix[k]
        historique.append(dict(geste=k,effet=a["resultat"],revers=a.get("revers",False)))
    scene,faits=etat
    s=d["scenes"][scene]
    libres={}
    bloques={}
    for a,_,m in _options(d,etat,acquis):
        if m:
            bloques[a["id"]]=m
        else:
            libres[a["id"]]=a["texte"]
    return dict(mission=d["mission"],profil=profil,pratiques=pratiques,acquis=sorted(acquis),
                faits=sorted(faits),etapes=historique,scene=scene,texte=s["texte"],
                choix=libres,bloques=bloques,fin=s.get("fin"))


def _explorer(d,profil,sans,limite):
    initial,_,acquis=_etat(d,profil,sans)
    chemins={initial:[]}
    queue=deque([initial])
    fins={}
    actions=set()
    entraine=set()
    temoins={}
    issues=set()
    retours={}
    revers=[]
    while queue:
        etat=queue.popleft()
        chemin=chemins[etat]
        scene=d["scenes"][etat[0]]
        if "fin" in scene:
            fins.setdefault(scene["fin"],chemin)
            issues.add(etat)
        for a,cible,manque in _options(d,etat,acquis):
            if manque:
                continue
            suite=chemin+[a["id"]]
            actions.add((etat[0],a["id"]))
            entraine.update(a.get("gestes",[]))
            for geste in a.get("gestes",[]):
                temoins.setdefault(geste,suite)
            if a.get("revers"):
                revers.append((cible,suite))
            retours.setdefault(cible,[]).append(etat)
            if cible not in chemins:
                verifier(len(chemins)<limite,"Exploration interrompue, trop d’états")
                chemins[cible]=suite
                queue.append(cible)
    queue=deque(issues)
    while queue:
        for prec in retours.get(queue.popleft(),[]):
            if prec not in issues:
                issues.add(prec)
                queue.append(prec)
    bloques=[dict(scene=e[0],suite=p) for e,p in chemins.items() if e not in issues]
    mauvais=[p for e,p in revers if e not in issues or "fin" in d["scenes"][e[0]]]
    return dict(etats=len(chemins),fins=fins,impasses=bloques,revers_sans_suite=mauvais,pratiques_reprises=temoins,
                acquis_sans_usage=sorted(acquis-entraine)),actions


def audit(d,limite=12000):
    """Explorer profils, suppression de tout le facultatif et retraits indépendants."""
    valider(d)
    verifier(type(limite) is int and limite>0,"Limite invalide")
    refs=set()
    profils={}
    sans={}
    retraits=[]
    anomalies=[]
    for profil,sequence in d["profils"].items():
        r,vus=_explorer(d,profil,[],limite)
        profils[profil]=r
        refs.update(vus)
        facultatif=[k for k in sequence if d["lecons"][k].get("optionnelle")]
        base,_=_explorer(d,profil,facultatif,limite)
        sans[profil]=base["fins"]
        for nom,rapport in (("normal",r),("sans facultatif",base)):
            if not rapport["fins"] or rapport["impasses"] or rapport["revers_sans_suite"]:
                anomalies.append(dict(profil=profil,mode=nom,temoin=(rapport["impasses"]+rapport["revers_sans_suite"])[:1]))
        for k in facultatif:
            test,_=_explorer(d,profil,[k],limite)
            retrait=dict(profil=profil,lecon=k,perdu=sorted(set(r["fins"])-set(test["fins"])),
                         ouvert=sorted(set(test["fins"])-set(r["fins"])))
            retraits.append(retrait)
            if not test["fins"] or test["impasses"] or test["revers_sans_suite"]:
                anomalies.append(dict(profil=profil,mode="sans "+k,temoin=(test["impasses"]+test["revers_sans_suite"])[:1]))
    absents=[n+"/"+a["id"] for n,s in d["scenes"].items() for a in s.get("actions",[])
             if (n,a["id"]) not in refs]
    jamais=sorted(set(d["maitrise"])-{x for r in profils.values() for x in r["pratiques_reprises"]})
    return dict(valide=not (anomalies or absents or jamais),profils=profils,sans_facultatif=sans,
                retraits=retraits,anomalies=anomalies,gestes_inaccessibles=absents,maitrises_ignorees=jamais)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--profil",default="direct")
    p.add_argument("--sans",nargs="*",default=[])
    groupe=p.add_mutually_exclusive_group()
    groupe.add_argument("--jouer",nargs="*")
    groupe.add_argument("--composer",type=int)
    groupe.add_argument("--analyser",nargs="+")
    groupe.add_argument("--audit",action="store_true")
    groupe.add_argument("--missions",nargs="+")
    p.add_argument("--debut")
    p.add_argument("--cible",nargs="+",type=int)
    p.add_argument("--exclure",nargs="+",default=[])
    a=p.parse_args()
    try:
        d=lire(a.source)
        if a.jouer is not None:
            r=jouer(d,a.profil,a.jouer,a.sans)
        elif a.composer is not None:
            r=composer(d,a.composer,a.cible,a.debut,a.exclure)
        elif a.missions:
            r=missions(d,a.missions)
        elif a.analyser:
            r=analyser(d,a.analyser)
        else:
            r=audit(d)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return int(not r.get("valide",True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
