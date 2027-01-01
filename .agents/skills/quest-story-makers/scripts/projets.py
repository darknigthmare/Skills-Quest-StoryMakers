"""Rejouer les mêmes contrôles sur des dossiers locaux, sans lire de code comme programme."""
import argparse
import json
from pathlib import Path
from repertoire import exiger
from singularite import charger, composer, termes
from univers import analyser, synthese, verifier

# Les identités, faits et chemins n'entrent jamais dans le compte rendu par défaut.
def controle(projet,numero=1,details=False):
    exiger(isinstance(projet,dict) and set(projet)<={
        "racine","sources","profil","limite","scenes","sondes","attendus"} and
        isinstance(projet.get("racine"),str) and projet["racine"].strip(),"Projet invalide")
    exiger(termes(projet.get("sources",[])),"Sources relatives attendues")
    for k in ("sondes","scenes"):
        exiger(isinstance(projet.get(k,[]),list),"Liste attendue · "+k)
    profil=projet.get("profil")
    exiger(profil is None or isinstance(profil,dict),"Profil local en objet JSON attendu")
    r=analyser(projet["racine"],sources=projet.get("sources",()),profil=profil,
               limite=projet.get("limite",128))
    base=synthese(r)
    attendus=projet.get("attendus",{})
    exiger(isinstance(attendus,dict) and set(attendus)<=set(base)-{"niveaux"},"Clé de contrôle inconnue")
    exiger(all(type(base[k]) is type(v) for k,v in attendus.items()),"Type d’attendu invalide")
    divergences=[k for k,v in attendus.items() if base[k]!=v]
    exacts=[]
    for i,essai in enumerate(projet.get("sondes",[]),1):
        exiger(isinstance(essai,dict) and set(essai)=={"besoin","attendu"} and
               essai["attendu"] in ("compatible","incompatible","à vérifier"),"Sonde incomplète")
        check=verifier(r,essai["besoin"])
        if check["statut"]!=essai["attendu"]:
            divergences.append("sonde "+str(i))
        exacts.append(check if details else check["statut"])
    sequences=[]
    for i,test in enumerate(projet.get("scenes",[]),1):
        exiger(isinstance(test,dict) and {"scene","attendu"}<=set(test)<=
               {"scene","attendu","acquis","nombre_voies","autres"} and
               test["attendu"] in ("proposable","à vérifier","suspendu","à retravailler") and
               type(test.get("nombre_voies",0)) is int and test.get("nombre_voies",0)>=0 and
               isinstance(test.get("autres",[]),list) and termes(test.get("acquis",[])),"Scène de contrôle invalide")
        essai=composer(test["scene"],r,test.get("acquis",[]),test.get("autres",[]))
        total=len(essai["voies"])
        if (essai["statut"]!=test["attendu"] or total!=test.get("nombre_voies",total)):
            divergences.append("scène "+str(i))
        sequences.append(essai if details else dict(statut=essai["statut"],voies=total))
    a_revoir=r["statut"]!="lu"
    retour=dict(numero=numero,lecture=base,sondes=exacts,scenes=sequences,ecarts=divergences,
                verdict="écart" if divergences else "à revoir" if a_revoir else
                "conforme aux attentes" if attendus or exacts or sequences else "inventaire seul")
    if details:
        retour["rapport_local"]=r
    return retour


def campagne(projets,details=False):
    exiger(isinstance(projets,list) and projets,"Une liste de projets est nécessaire")
    bilans=[]
    for i,projet in enumerate(projets,1):
        try:
            bilans.append(controle(projet,i,details))
        except (OSError,ValueError,TypeError,KeyError,AttributeError,RecursionError,OverflowError) as e:
            item=dict(numero=i,verdict="illisible",erreur=type(e).__name__)
            if details:
                item["detail_local"]=str(e)
            bilans.append(item)
    return dict(projets=bilans,anomalies=sum(b["verdict"] in ("écart","illisible","à revoir") for b in bilans),
                controles=sum(len(b.get("sondes",[]))+len(b.get("scenes",[])) for b in bilans))


def manifeste(f):
    m=charger(f)
    exiger(isinstance(m,dict) and set(m)=={"projets"} and isinstance(m["projets"],list),
           "Objet contenant la liste projets attendu.")
    for p in m["projets"]:
        if isinstance(p,dict) and isinstance(p.get("racine"),str) and p["racine"].strip():
            p["racine"]=str(Path(f).resolve().parent/p["racine"])
    return m["projets"]


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("racines",type=Path,nargs="*")
    cli.add_argument("--manifeste",type=Path,help="Fichier local de confiance. Voir references/public.md.")
    cli.add_argument("--details-locaux",action="store_true",help="Inclure les chemins et indices privés")
    args=cli.parse_args()
    try:
        exiger(bool(args.racines)!=bool(args.manifeste),"Donner les racines ou un manifeste")
        projets=manifeste(args.manifeste) if args.manifeste else [dict(racine=str(p)) for p in args.racines]
        res=campagne(projets,args.details_locaux)
        print(json.dumps(res,ensure_ascii=False,indent=2))
        raise SystemExit(1 if res["anomalies"] else 0)
    except (ValueError,OSError,RecursionError) as exc:
        cli.error("Manifeste illisible · "+type(exc).__name__)
