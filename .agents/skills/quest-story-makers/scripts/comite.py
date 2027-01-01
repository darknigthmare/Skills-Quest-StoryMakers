#!/usr/bin/env python3
"""Relire un lot avec neuf points de vue et rapprocher les séquences sans leurs noms propres."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
from itertools import combinations
import json
from pathlib import Path
import re
import sys
from corpus import normaliser
from feuilleton import lire, BASE
from parcours import champs, verifier, texte

VOCABULAIRE={
    "trajet":"aller rejoindre rallier revenir traverser marcher conduire courir retourner voyager",
    "prise":"trouver obtenir recuperer recolter prendre ramasser collecter acquerir saisir",
    "remise":"donner rapporter livrer remettre deposer rendre apporter confier",
    "parole":"parler interroger ecouter discuter demander questionner dialoguer",
    "affrontement":"tuer abattre neutraliser eliminer vaincre terrasser detruire combattre",
    "inspection":"inspecter examiner observer regarder fouiller scanner analyser ausculter",
    "actionner":"activer presser declencher actionner appuyer ouvrir utiliser",
    "attente":"attendre patienter temporiser",
    "escorte":"proteger escorter accompagner guider defendre",
    "compter":"compter denombrer recenser inventorier cocher",
    "poursuite":"suivre pister poursuivre pourchasser filer"
}
VERBES={v:canon for canon,vs in VOCABULAIRE.items() for v in vs.split()}
LECTURES=[
    ("Scénario","cause","Qui agirait sans le joueur ?","Laisser le tiers agir dès le premier refus. Rendre sa piste visible depuis le trajet principal."),
    ("Conception du jeu","plaisir","Quel geste essaierais-tu même sans prime ?","Conserver le moment de maîtrise. Allouer les transactions à l’inventaire et supprimer les confirmations."),
    ("Conception du niveau","lieu","Que perdrait cette scène ailleurs ?","Exploiter une propriété du lieu pour une approche imprévue. Montrer son effet depuis l’entrée."),
    ("Continuité","regle","Quelle règle et quelle source rendent cela possible ?","Vérifier la capacité dans le projet et faire respecter la même limite aux personnages adverses."),
    ("Personnages","intime","Quel détail trahit une histoire commune ?","Faire revenir un geste appris ensemble dans des circonstances où sa signification change."),
    ("Joueur pressé","direct","Que se passe-t-il si le but est déjà atteint ?","Accepter la résolution anticipée. Embrayer sur la réaction du bénéficiaire, puis tester le refus."),
    ("Exploratrice","detour","Quelle découverte change la méthode ?","Rendre lisible un autre accès depuis l’obstacle. Raccorder le détour après la partie superflue."),
    ("Complétionniste","trace","Qu’est-ce qui reste après la deuxième visite ?","Montrer une différence durable et signaler une exclusivité avant la décision irréversible."),
    ("Opportuniste","ruse","Quel avantage peut-on détourner ?","Essayer l’outil d’un autre système et une alliance inattendue. Accepter le résultat ou montrer la limite physique.")
]
CLES=[x[1] for x in LECTURES]


def canon(v):
    mots=re.findall("[a-z0-9]+",normaliser(v))
    verifier(mots,"Verbe illisible")
    return next((VERBES[m] for m in mots if m in VERBES),mots[0])


def prepare(m):
    champs(m,"id titre etapes reponses","mission")
    verifier(texte(m.get("id")) and texte(m.get("titre")),"Identité manquante")
    verifier(isinstance(m.get("etapes"),list) and 1<=len(m["etapes"])<=200,"Décrire 1 à 200 gestes")
    reponses=m.get("reponses",{})
    champs(reponses," ".join(CLES),m["id"])
    verifier(all(texte(v) for v in reponses.values()),"Réponse vide")
    squelette=[]
    jouables=[]
    points=[]
    for i,e in enumerate(m["etapes"],1):
        champs(e,"verbe mecanique objet changement secondes repetition deduction","geste")
        verifier(texte(e.get("verbe")) and texte(e.get("objet")),"Verbe et objet requis")
        for nom in ("mecanique","changement","deduction"):
            verifier(nom not in e or texte(e[nom]),"Indication vide")
        sec=e.get("secondes",0)
        n=e.get("repetition",1)
        verifier(type(sec) is int and sec>=0 and type(n) is int and 1<=n<=1000,"Durée ou répétition invalide")
        v=canon(e["verbe"])
        geste=normaliser(e["mecanique"].strip()) if "mecanique" in e else v
        if not squelette or v!=squelette[-1]:
            squelette.append(v)
        if not jouables or geste!=jouables[-1]:
            jouables.append(geste)
        def signal(k,risque,correction):
            points.append(dict(etape=i,axe=k,risque=risque,correction=correction))
        cible=e["objet"]
        if v=="compter" and not e.get("deduction"):
            signal("plaisir","Décompte sans déduction","Automatiser le relevé pour « "+cible+" ». Garder seulement la décision que le résultat rend possible.")
        if n>=3 and not e.get("changement") and not e.get("deduction"):
            signal("plaisir","Même geste répété","Essayer une seule interaction sur « "+cible+" » et vérifier ce qui justifie encore les suivantes.")
        if v in ("trajet","attente") and sec>=45 and not e.get("changement"):
            signal("direct","Temps sans changement déclaré","Retrouver « "+cible+" » sur le chemin d’une autre action ou laisser le joueur couper la transition.")
    if "remise" in squelette and set(squelette)<={"trajet","remise","prise","parole"} and not any(
            x.get("changement") or x.get("mecanique") for x in m["etapes"]):
        signal("plaisir","Course sans contrainte de jeu","Faire varier le moyen de transport ou la décision de remise. Si rien ne change, fusionner ce service avec le passage le plus proche.")
    return dict(structure=squelette,experience=jouables,signaux=points)


def similarite(a,b):
    # La sous-séquence mesure l’ordre. Le recouvrement tient compte des gestes répétés.
    aa,bb=Counter(a),Counter(b)
    commun=sum((aa&bb).values())/sum((aa|bb).values())
    ordre=sum(SequenceMatcher(None,x,y,autojunk=False).ratio() for x,y in ((a,b),(b,a)))/2
    return round(100*(.7*ordre+.3*commun))


def examiner(lot,seuil=72):
    verifier(isinstance(lot,list) and 1<=len(lot)<=350 and type(seuil) is int and 0<=seuil<=100,"Lot ou seuil invalide")
    profils={}
    for m in lot:
        analyse=prepare(m)
        verifier(m["id"] not in profils,"Mission en double")
        avis=[]
        for role,cle,question,idee in LECTURES:
            preuve=m.get("reponses",{}).get(cle,"")
            motifs=[x for x in analyse["signaux"] if x["axe"]==cle]
            manque=len(preuve.strip())<12 or normaliser(preuve.strip()) in ("a completer plus tard","sans commentaire")
            avis.append(dict(role=role,axe=cle,question=question,appui=preuve,
                         etat="réécrire" if motifs else "à documenter" if manque else "à éprouver",
                         essai=motifs[0]["correction"] if motifs else idee))
        profils[m["id"]]=dict(titre=m["titre"],**analyse,lectures=avis)
    paires=[]
    for i,j in combinations(profils,2):
        a,b=profils[i],profils[j]
        brut=similarite(a["structure"],b["structure"])
        sensible=similarite(a["experience"],b["experience"])
        if max(brut,sensible)<seuil:
            continue
        echo=brut>=seuil and sensible<seuil
        paires.append(dict(missions=[i,j],structure=brut,experience=sensible,
                           diagnostic="Même trame, gestes distincts" if echo else "Ressemblance à vérifier",
                           essai="Masquer le butin et vérifier la différence aux commandes." if echo else
                           "Jouer les deux sans noms propres. Déplacer une décision en amont ou fusionner les passages interchangeables."))
    paires.sort(key=lambda x:-x["experience"])
    return dict(profils=profils,paires=paires,seuil=seuil)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("lot",type=Path,nargs="?",default=BASE/"lecture.json")
    p.add_argument("--seuil",type=int,default=72)
    p.add_argument("--strict",action="store_true")
    a=p.parse_args()
    try:
        r=examiner(lire(a.lot),a.seuil)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        sys.exit(int(a.strict and (any(m["signaux"] for m in r["profils"].values()) or
                                   any(x["experience"]>=a.seuil for x in r["paires"]))))
    except (ValueError,OSError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(2)
