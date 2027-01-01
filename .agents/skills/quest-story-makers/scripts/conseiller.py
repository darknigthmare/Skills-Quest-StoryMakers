"""Préparer une conception locale avec sources, contraintes, modèles voisins et essais de retrait."""
import argparse
from collections import Counter
import json
from pathlib import Path
from ancrage import analyser_jeu
from identite import cle
from repertoire import exiger
from singularite import charger, composer, eprouver
from univers import analyser, synthese, verifier

# Chaque orientation est révocable. Un genre explicite passe avant ces suggestions.
ANGLES = {
    "Traque rituelle":["traque","infiltration"],
    "Opération de secours":["escouade","extraction"],
    "Survie itinérante":["survie","logistique"],
    "Exploration de seuils":["exploration","enigme"],
    "Enquête spectrale":["enquete","horreur"],
    "Équipage blindé":["cooperation","simulation"],
    "Poursuite temporelle":["enigme","exploration","sf"],
    "Comédie d’imposture":["social","infiltration"]
}


def selection(d,axes,gestes,interdits,role="",mode="",maximum=3):
    """Sélectionner un principe et son test, sans transposer automatiquement le décor du cas."""
    exiger(type(maximum) is int and 1<=maximum<=20,"Choisir 1 à 20 cas")
    exiger(set(axes)<={a["id"] for a in d["genres"]},"Genre inconnu")
    buts={cle(k) for k in gestes}
    interdit={cle(k) for k in interdits}
    choix=[]
    for c in d["cas"]:
        if mode and cle(mode) not in map(cle,c["modes"]):
            continue
        if role and cle(role) not in map(cle,c["roles"]):
            continue
        partage=[g for g in c["verbes"] if cle(g) in buts]
        famille=[a for a in axes if a in c["genres"]]
        if (not famille and not partage and not (mode or role)) or interdit.intersection(map(cle,c["verbes"])):
            continue
        if axes and not famille:
            continue
        poids=5*len(partage)+(3 if axes and axes[0] in famille else 0)+len(famille)
        choix.append((poids,c,famille,partage))
    retenus=[]
    while choix and len(retenus)<maximum:
        deja={q["jeu"] for q in retenus}
        item=min(choix,key=lambda t:(t[1]["jeu"] in deja,-t[0],t[1]["id"]))
        choix.remove(item)
        _,c,famille,partage=item
        retenus.append(dict(id=c["id"],jeu=c["jeu"],axes=famille,gestes_communs=partage,
                             principe=c["principe"],risque=c["risque"],essai=c["essai"],sources=c["sources"]))
    return retenus


def preparer(racine,sources=(),profil=None,scenes=(),acquis=(),genres=(),mode="",role="",limite=128,corpus=None,exclure=()):
    """Les diagnostics détaillés contiennent des chemins locaux. Ne pas les diffuser tels quels."""
    import reperes
    d=reperes.verifier(corpus) if corpus is not None else reperes.charger()
    r=analyser(racine,sources,limite,profil,exclure=exclure)
    # Limiter l’analyse lexicale aux fichiers déjà admis par le lecteur de projet.
    angle=analyser_jeu(racine,r["lus"],limite) if r["lus"] else None
    candidat=angle["orientation"] if angle and r["statut"]=="lu" else None
    indices=next((x for x in angle["hypotheses"] if x["nom"]==candidat),None) if angle else None
    axes=list(genres or (indices or {}).get("axes") or ANGLES.get(candidat,[]))
    if corpus is not None and not genres:
        axes=[x for x in axes if x in {g["id"] for g in d["genres"]}]
    faits=list(dict.fromkeys(acquis))
    gestes=[]
    refus=[]
    for k,item in r["actions"].items():
        if item["niveau"]=="interdit":
            refus.append(k)
        elif verifier(r,dict(actions=[k],acquis=faits))["statut"]=="compatible":
            gestes.append(k)
    voisins=selection(d,axes,gestes,refus,role,mode)
    points=[]
    if not axes and not voisins:
        points.append("Aucun rapprochement étayé. Choisir un geste concret et un genre ou élargir le corpus.")
    if not gestes:
        points.append("Vérifier une commande dans le jeu ou renseigner un profil avant d’engager le scénario.")
    if not r["regles"]:
        points.append("Aucune règle explicite reconnue. Consulter les passages repérés avant de proposer une coutume.")
    if not r["carte"]["liaisons"]:
        points.append("Les déplacements restent à établir si l’objectif exige un trajet.")
    if r["statut"]!="lu":
        points.append("Résoudre les contradictions ou compléter la lecture avant de retenir une scène.")
    simulations=[]
    for i,s in enumerate(scenes):
        b=composer(s,r,faits,[autre for j,autre in enumerate(scenes) if i!=j])
        b["retraits"]=eprouver(s,r,faits)["retraits"]
        simulations.append(b)
    return dict(inventaire=synthese(r),orientation=candidat,
                appuis=indices["indices"] if indices else [],question=indices["question"] if indices else None,
                reperes=r["reperes"][:24],autres_reperes=max(0,len(r["reperes"])-24),
                categories=dict(Counter(x["nature"] for x in r["reperes"])),regles=r["regles"],
                chronologie=r["chronologie"],conflits=r["conflits"],
                gestes={g:r["actions"][g]["indices"] for g in gestes},interdits=refus,axes=axes,
                cas=voisins,a_preciser=points,simulations=simulations)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("racine",type=Path)
    p.add_argument("--source",action="append",default=[])
    p.add_argument("--profil",type=Path)
    p.add_argument("--scene",type=Path,action="append",default=[])
    p.add_argument("--acquis",action="append",default=[])
    p.add_argument("--genre",action="append",default=[])
    p.add_argument("--role",default="")
    p.add_argument("--mode",default="")
    p.add_argument("--limite",type=int,default=128)
    p.add_argument("--corpus",type=Path)
    a=p.parse_args()
    try:
        if a.profil and any(a.profil.resolve()==s.resolve() for s in a.scene):
            p.error("Séparer le profil et les scènes.")
        reponse=preparer(a.racine,a.source,a.profil,[charger(f) for f in a.scene],
                         a.acquis,a.genre,a.mode,a.role,a.limite,charger(a.corpus) if a.corpus else None,
                         exclure=a.scene+([a.corpus] if a.corpus else []))
        print(json.dumps(reponse,ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        p.error(str(exc))
