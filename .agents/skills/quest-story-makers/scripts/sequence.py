#!/usr/bin/env python3
"""Éprouver les fenêtres de réaction, la lisibilité et la reprise de séquences jouables."""
import argparse
import json
from pathlib import Path
import sys
from parcours import champs, texte, verifier, liste, objet
from direction import mots


def tester(d):
    champs(d,"nom duree rythme indices conclusion voies", "séquence")
    def temps(t):
        verifier(type(t) in (float,int) and 0<=t<float("inf"),"Temps invalide")
        return t
    verifier(texte(d.get("nom")) and texte(d.get("conclusion")),"But ou conclusion absent")
    duree=temps(d.get("duree"))
    rythme=temps(d.get("rythme"))
    verifier(rythme>0 and duree>0,"Durée et marge strictement positives")
    indices=d.get("indices")
    verifier(isinstance(indices,dict) and indices,"Indices absents")
    for cle,indice in indices.items():
        champs(indice,"sens trace",cle)
        verifier(texte(indice.get("sens")) and texte(indice.get("trace")),"Décrire la trace et son interprétation")
    resultats=[]
    noms=set()
    for voie in liste(d,"voies","séquence"):
        champs(voie,"nom reprise acquis signaux gestes issue", "voie")
        nom=voie.get("nom")
        verifier(texte(nom) and nom not in noms and texte(voie.get("issue")), "Nom, issue ou doublon")
        noms.add(nom)
        reprise=temps(voie.get("reprise",0))
        verifier(reprise<=duree, "Reprise hors de la scène")
        acquis=mots(voie,"acquis",nom)
        verifier(set(acquis)<=set(indices),"Indice inconnu à la reprise")
        signaux=liste(voie,"signaux",nom)
        for signal in signaux:
            champs(signal,"indice debut fin canal",nom)
            verifier(texte(signal.get("indice")) and signal["indice"] in indices and
                     signal.get("canal") in ["image","son","texte","vibration"],"Signal invalide")
            verifier(temps(signal.get("debut"))<temps(signal.get("fin"))<=duree,"Signal hors scène")
        arbitrages=[]
        gestes=liste(voie,"gestes",nom)
        verifier(gestes,"Décrire au moins un geste")
        for geste in gestes:
            champs(geste,"nom ouvre ferme execution exige acteur",nom)
            verifier(texte(geste.get("nom")) and texte(geste.get("acteur")),"Geste ou rôle manquant")
            verifier(temps(geste.get("ouvre"))<temps(geste.get("ferme"))<=duree and temps(geste.get("execution"))>0,
                     "Fenêtre hors scène")
            verifier(set(mots(geste,"exige",nom))<=set(indices),"Indice requis inconnu")
        for coupe in (None,"son","image"):
            dispo={}
            for geste in gestes:
                role=geste["acteur"]
                debut=max(reprise,geste["ouvre"],dispo.get(role,0))
                raisons=[]
                for indice in geste.get("exige",[]):
                    if indice in acquis:
                        continue
                    options=[max(s["debut"],reprise)+rythme for s in signaux
                             if s["indice"]==indice and s["canal"]!=coupe
                             and max(s["debut"],reprise)+rythme<=s["fin"]]
                    if not options:
                        raisons.append(f"Signal absent ou trop bref — {indice}")
                    else:
                        debut=max(debut,min(options))
                fin=debut+geste["execution"]
                dispo[role]=fin
                if fin>geste["ferme"]+1e-8:
                    raisons.append("Geste trop tardif")
                arbitrages.append(dict(mode="référence" if coupe is None else "sans "+coupe,
                                       geste=geste["nom"],acteur=role,marge=round(geste["ferme"]-fin,3),alertes=raisons))
        resultats.append(dict(voie=nom,issue=voie["issue"],essais=arbitrages))
    verifier(noms,"Déclarer une voie")
    return resultats


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sequence",type=Path)
    opt=p.parse_args()
    try:
        r=tester(json.loads(opt.sequence.read_text("utf-8-sig"),object_pairs_hook=objet))
        print(json.dumps(r,ensure_ascii=False,indent=2))
        sys.exit(int(any(g["alertes"] for v in r for g in v["essais"])))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
