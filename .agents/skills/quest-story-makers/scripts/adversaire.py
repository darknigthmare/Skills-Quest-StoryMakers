#!/usr/bin/env python3
"""Répartir des moyens limités avant chaque sortie, puis traiter ce qui a réellement été observé."""
import argparse
import json
from pathlib import Path
import sys
from parcours import champs, texte, verifier, objet


def simuler(regles, sorties):
    champs(regles,"routes reserve fenetre seuil repos", "profil")
    routes=regles.get("routes")
    verifier(isinstance(routes,dict) and routes and all(texte(k) for k in routes), "Routes absentes")
    def entier(x,mini=0):
        verifier(type(x) is int and x>=mini, "Nombre entier hors bornes")
        return x
    reserve=entier(regles.get("reserve"),1)
    fenetre=entier(regles.get("fenetre"),1)
    repos=entier(regles.get("repos"))
    seuil=entier(regles.get("seuil"),1)
    for k,r in routes.items():
        champs(r,"cout pression reponse parade",k)
        entier(r.get("cout"),1)
        entier(r.get("pression"),1)
        verifier(texte(r.get("reponse")) and texte(r.get("parade")), f"Décrire la riposte de {k}")
    verifier(isinstance(sorties,list), "Sorties attendues")
    stock,passes,liens,blessure=reserve,[],0,False
    rapport=[]
    for i,evenement in enumerate(sorties,1):
        champs(evenement,"route vu incident alerte parade",str(i))
        verite=evenement.get("route")
        verifier(texte(verite) and verite in routes and type(evenement.get("vu")) is bool,"Trajet ou visibilité invalide")
        fait=evenement.get("incident","aucun")
        verifier(fait in ("aucun","secours","humiliation","blessure","réparation","mort"), "Incident invalide")
        for booleen in ("alerte","parade"):
            verifier(type(evenement.get(booleen,False)) is bool, "Booléen attendu")
        # Choisir avant d'enregistrer l'itinéraire courant. L'alerte est une radio publique au départ.
        stock=min(reserve,stock+(repos if i>1 else 0))
        poids={k:sum(j for j,r in enumerate(passes,1) if r==k) for k in routes}
        nombre={k:passes.count(k) for k in routes}
        abordables=[k for k in routes if nombre[k]>=seuil and routes[k]["cout"]<=stock]
        suivi=None
        if evenement.get("alerte") and stock:
            choix="secours commun"
            stock-=1
        elif liens>=2:
            choix="escorte"
        elif abordables:
            suivi=max(sorted(abordables),key=lambda k:(poids[k]*routes[k]["pression"],-routes[k]["cout"]))
            choix=routes[suivi]["reponse"]
            stock-=routes[suivi]["cout"]
        else:
            choix="observer" if stock else "se replier"
        issue="passage libre"
        if suivi:
            issue=("mauvaise anticipation" if suivi!=verite else
                   "contre-mesure réussie" if evenement.get("parade") else "route contestée")
        elif choix in ("secours commun","escorte"):
            issue=choix
        if evenement["vu"]:
            liens=max(-3,min(3,liens+{"secours":2,"humiliation":-2,"blessure":-2,"réparation":1}.get(fait,0)))
        if fait=="blessure":
            blessure=True
        statut=("disparu" if fait=="mort" else "allié" if liens>=2 else "rival" if liens<0 else "indépendant")
        passes=(passes+[verite if evenement["vu"] else None])[-fenetre:]
        rapport.append(dict(sortie=i,signaux=nombre,decision=choix,cible=suivi,
                            reponse_possible=routes[suivi]["parade"] if suivi else None,issue=issue,
                            reserve=stock,lien=liens,statut=statut,sequelles=blessure))
        if fait=="mort":
            break
    return rapport


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("journal",type=Path)
    opt=p.parse_args()
    try:
        d=json.loads(opt.journal.read_text("utf-8-sig"),object_pairs_hook=objet)
        champs(d,"regles sorties","journal")
        print(json.dumps(simuler(d.get("regles"),d.get("sorties")),ensure_ascii=False,indent=2))
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
