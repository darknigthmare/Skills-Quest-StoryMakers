#!/usr/bin/env python3
"""Intentions individuelles, perceptions décalées, réactions et récompenses traçables."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from parcours import champs, texte, verifier, objet
from recompenses import (conditions, convient, entier, noms, quantites, registre,
                         regler, valider_paiements)

EXEMPLE=Path(__file__).resolve().parents[1]/"assets"/"acteurs-exemple.json"


def lire(path=EXEMPLE):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),object_pairs_hook=objet)


def _textes(d,liste,k):
    verifier(all(texte(d.get(t)) for t in liste.split()),"Texte manquant · "+k)


def valider(d):
    champs(d,"titre ouverture limite faits debut indices canaux cultures acteurs gestes fins materiel economie recompenses","scène")
    _textes(d,"titre ouverture","scène")
    entier(d.get("limite"),"nombre de tours",1,100)
    faits=noms(d.get("faits"),"faits",requis=True)
    noms(d.get("debut"),"début",faits)
    indices=registre(d.get("indices"),"indices")
    canaux=registre(d.get("canaux"),"canaux")
    verifier(all(texte(x) for x in list(indices.values())+list(canaux.values())),
             "Décrire les indices et les canaux")
    verifier(faits.isdisjoint(indices),"Séparer les indices perçus des faits du monde")
    cultures=registre(d.get("cultures"),"cultures")
    for k,c in cultures.items():
        champs(c,"nom origine usage interdits",k)
        _textes(c,"nom origine usage",k)
        noms(c.get("interdits"),k)
    acteurs=registre(d.get("acteurs"),"acteurs")
    verifier(not {"joueur","passé"}&acteurs.keys(),"Identité réservée · joueur ou passé")
    outils=registre(d.get("materiel"),"matériel",True)
    quantites(outils,outils,"matériel")
    for k,a in acteurs.items():
        champs(a,"nom espece culture role interpretation but sens savoir reserve valeurs actions refus",k)
        _textes(a,"nom espece culture role interpretation but",k)
        verifier(a["culture"] in cultures,"Culture inconnue · "+k)
        noms(a.get("sens"),k,canaux)
        noms(a.get("savoir",[]),k,indices)
        noms(a.get("refus",[]),k)
        entier(a.get("reserve"),k)
        for i,v in registre(a.get("valeurs"),k).items():
            entier(v,i,-20,20)

    def effets(g,ou):
        _textes(g,"texte titre",ou)
        aj=noms(g.get("ajoute",[]),ou,faits)
        sup=noms(g.get("retire",[]),ou,faits)
        verifier(not aj&sup,"Effets contradictoires · "+ou)
        signaux=g.get("signaux",[])
        verifier(isinstance(signaux,list),"Signaux invalides · "+ou)
        for s in signaux:
            champs(s,"indice canal pour duree",ou)
            _textes(s,"indice canal",ou)
            verifier(s["indice"] in indices and s["canal"] in canaux,"Signal inconnu · "+ou)
            noms(s.get("pour",list(acteurs)),ou,acteurs,True)
            entier(s.get("duree",d["limite"]),ou,1,100)

    for k,a in acteurs.items():
        for i,g in registre(a.get("actions"),k,True).items():
            champs(g,"titre texte raison si sauf poids priorite cout recharge ajoute retire signaux",k+" · "+i)
            _textes(g,"raison",i)
            conditions(g,indices,i)
            effets(g,i)
            entier(g.get("priorite",0),i,-1000,1000)
            entier(g.get("cout",0),i)
            if "recharge" in g:
                entier(g["recharge"],i,1,100)
            for v,w in registre(g.get("poids"),i).items():
                verifier(v in a["valeurs"],"Valeur personnelle absente · "+v)
                entier(w,i,-20,20)
    for k,g in registre(d.get("gestes"),"gestes").items():
        champs(g,"titre texte si sauf ajoute retire cout signaux",k)
        conditions(g,faits,k)
        effets(g,k)
        quantites(g.get("cout",{}),outils,k,1)
    for k,f in registre(d.get("fins"),"fins").items():
        champs(f,"texte si sauf terme",k)
        _textes(f,"texte",k)
        conditions(f,faits,k)
        verifier(type(f.get("terme",False)) is bool,"Terme booléen attendu")
    valider_paiements(d)


def _signaux(g,source,tour):
    return [dict(s,source=source,emis=tour) for s in g.get("signaux",[])]


def _initial(d):
    memoires={}
    for k,a in d["acteurs"].items():
        memoires[k]={i:dict(indice=i,source="passé",canal="acquis",emis=0,recu=0,expire=d["limite"])
                     for i in a.get("savoir",[])}
    return dict(tour=0,faits=set(d["debut"]),materiel=dict(d["materiel"]),memoire=memoires,
                reserve={k:a["reserve"] for k,a in d["acteurs"].items()},
                gestes={k:{} for k in d["acteurs"]},attente=[],journal=[],fin=None)


def _choix(d,s):
    if s["fin"] is not None:
        return []
    return [dict(id=k,texte=g["titre"]) for k,g in d["gestes"].items()
            if convient(g,s["faits"]) and all(s["materiel"][r]>=n for r,n in g.get("cout",{}).items())]


def _recevoir(d,s,signaux):
    recus=[]
    for k,a in d["acteurs"].items():
        m=s["memoire"][k]
        for i in [i for i,v in m.items() if v["expire"]<s["tour"]]:
            del m[i]
        for b in signaux:
            if k not in b.get("pour",d["acteurs"]) or b["canal"] not in a["sens"]:
                continue
            if b["source"]==k and "pour" not in b:
                continue
            i=b["indice"]
            rec=dict(indice=i,source=b["source"],canal=b["canal"],emis=b["emis"],
                     recu=s["tour"],expire=s["tour"]+b.get("duree",d["limite"])-1)
            # Une répétition plus ancienne ne remplace jamais une observation plus fraîche.
            if i not in m or m[i]["emis"]<=rec["emis"]:
                m[i]=rec
                recus.append(dict(rec,acteur=k))
    return recus


def _choisir(a,memoire,reserve,derniers,tour):
    """Le décideur ne reçoit ni les faits réels ni les commandes du joueur."""
    options=[]
    for i,g in a["actions"].items():
        if i in derniers and ("recharge" not in g or tour-derniers[i]<g["recharge"]):
            continue
        if not convient(g,memoire) or g.get("cout",0)>reserve:
            continue
        contributions={k:v*a["valeurs"][k] for k,v in g["poids"].items()}
        score=g.get("priorite",0)+sum(contributions.values())
        if score>0:
            options.append(dict(id=i,score=score,contributions=contributions))
    options.sort(key=lambda c:(-c["score"],c["id"]))
    return options


def _tour(d,s,geste):
    verifier(texte(geste) and geste in {c["id"] for c in _choix(d,s)},"Geste impossible · "+str(geste))
    s["tour"]+=1
    t=s["tour"]
    g=d["gestes"][geste]
    s["faits"].difference_update(g.get("retire",[]))
    s["faits"].update(g.get("ajoute",[]))
    for k,n in g.get("cout",{}).items():
        s["materiel"][k]-=n
    recus=_recevoir(d,s,s["attente"]+_signaux(g,"joueur",t))
    s["attente"]=[]
    decisions=[]
    passages=[g["texte"]]
    ajoute,retire=set(),set()
    for k,a in sorted(d["acteurs"].items()):
        mem=s["memoire"][k]
        options=_choisir(a,mem,s["reserve"][k],s["gestes"][k],t)
        if not options:
            continue
        meilleur=options[0]
        i=meilleur["id"]
        acte=a["actions"][i]
        s["reserve"][k]-=acte.get("cout",0)
        s["gestes"][k][i]=t
        ajoute.update(acte.get("ajoute",[]))
        retire.update(acte.get("retire",[]))
        s["attente"].extend(_signaux(acte,k,t))
        passages.append(acte["texte"])
        decisions.append(dict(acteur=a["nom"],identite=k,action=acte["titre"],id=i,
                              raison=acte["raison"],objectif=a["but"],lecture=a["interpretation"],
                              preuves=[dict(mem[v]) for v in acte.get("si",[])],
                              alternatives=options[1:],score=meilleur["score"],poids=meilleur["contributions"]))
    verifier(not ajoute&retire,"Réactions concurrentes sur "+str(sorted(ajoute&retire)))
    s["faits"].difference_update(retire)
    s["faits"].update(ajoute)
    fins=[k for k,f in d["fins"].items() if convient(f,s["faits"]) and
          (not f.get("terme") or t==d["limite"])]
    verifier(len(fins)<=1,"Fins concurrentes · "+", ".join(fins))
    if fins:
        s["fin"]=fins[0]
        passages.append(d["fins"][s["fin"]]["texte"])
    verifier(s["fin"] or t<d["limite"],"Aucune issue au dernier tour")
    s["journal"].append(dict(tour=t,geste=geste,texte=" ".join(passages),decisions=decisions,recus=recus))


def _vue(d,s,deja=()):
    versements=regler(d,s["fin"],s["faits"],s["memoire"],deja)
    choix=_choix(d,s)
    verifier(s["fin"] or choix,"Aucun geste disponible avant la fin")
    passage=s["journal"][-1]["texte"] if s["journal"] else d["ouverture"]
    return dict(titre=d["titre"],ouverture=d["ouverture"],tour=s["tour"],limite=d["limite"],
                fin=s["fin"],texte=passage,choix=choix,journal=s["journal"],faits=sorted(s["faits"]),
                memoire=s["memoire"],reserve=s["reserve"],materiel=s["materiel"],**versements)


def jouer(d,gestes=(),deja=()):
    valider(d)
    verifier(isinstance(gestes,(list,tuple)) and len(gestes)<=d["limite"],"Séquence invalide")
    s=_initial(d)
    for g in gestes:
        _tour(d,s,g)
    return _vue(d,s,deja)

def _compact(d,v):
    def resumer(p):
        origine=p["source"]
        source=d["acteurs"][origine]["nom"] if origine in d["acteurs"] else origine
        return (d["indices"][p["indice"]]+" · "+source+" · "+d["canaux"].get(p["canal"],"avant la scène")
                +" · tour "+str(p["recu"]))
    derniers=v["journal"][-1]["decisions"] if v["journal"] else []
    decisions=[dict(acteur=r["acteur"],action=r["action"],raison=r["raison"],
                    preuves=[resumer(p) for p in r["preuves"]]) for r in derniers]
    return dict(tour=v["tour"],texte=v["texte"],fin=v["fin"],choix=[],decisions=decisions,
                recompenses=[r["texte"] for r in v["recompenses"]],refus=[r["texte"] for r in v["refus"]])


def _explorer(d,limite,construire):
    entier(limite,"limite de parcours",1,50000)
    valider(d)
    visites,erreurs,noeuds=0,[],[]
    fins,gains,actes,possible,refus={},{},{},{},{}
    def visiter(s,chemin):
        nonlocal visites
        verifier(visites<limite,"Exploration incomplète. Réduire la profondeur ou augmenter --limite.")
        visites+=1
        v=_vue(d,s)
        position=len(noeuds)
        if construire:
            noeuds.append(_compact(d,v))
        if v["fin"]:
            fins.setdefault(v["fin"],chemin)
        if v["journal"]:
            for a in v["journal"][-1]["decisions"]:
                actes.setdefault((a["identite"],a["id"]),chemin)
        for r in v["recompenses"]:
            gains.setdefault(r["id"],chemin)
        for r in v["refus"]:
            refus.setdefault(r["id"],{}).setdefault(r["motif"],chemin)
        for option in v["choix"]:
            g=option["id"]
            suite=chemin+[g]
            possible.setdefault(g,suite)
            futur=deepcopy(s)
            _tour(d,futur,g)
            vers=visiter(futur,suite)
            if construire:
                noeuds[position]["choix"].append(dict(option,vers=vers))
        return position
    visiter(_initial(d),[])
    if construire:
        return dict(titre=d["titre"],ouverture=d["ouverture"],limite=d["limite"],depart=0,noeuds=noeuds)
    for x,y,label in ((d["gestes"],possible,"Geste"),(d["fins"],fins,"Fin"),(d["recompenses"],gains,"Dotation")):
        erreurs.extend(label+" inaccessible · "+k for k in sorted(x.keys()-y.keys()))
    inactives=[dict(acteur=k,action=i) for k,a in d["acteurs"].items() for i in a["actions"] if (k,i) not in actes]
    return dict(valide=not erreurs,erreurs=erreurs,etats=visites,fins=fins,recompenses=gains,refus=refus,
                gestes=possible,decisions=[dict(acteur=k,action=i,gestes=c) for (k,i),c in actes.items()],
                actions_inactives=inactives)


def audit(d,limite=12000):
    try:
        return _explorer(d,limite,False)
    except ValueError as exc:
        return dict(valide=False,erreurs=[str(exc)],fins={},recompenses={})


def atlas(d,limite=12000):
    return _explorer(d,limite,True)


def partie(d):
    gestes=[]
    while True:
        v=jouer(d,gestes)
        print("\n"+v["texte"])
        if v["fin"]:
            for r in v["recompenses"]:
                print(r["texte"])
            return
        print(" · ".join(c["id"]+" — "+c["texte"] for c in v["choix"]))
        geste=input("Ton geste (entrée pour quitter) > ").strip()
        if not geste:
            return
        if geste in {c["id"] for c in v["choix"]}:
            gestes.append(geste)
        else:
            print("Ce geste n’est pas disponible.")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scene",type=Path,default=EXEMPLE)
    cli.add_argument("--limite",type=int,default=12000)
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument("--audit",action="store_true")
    mode.add_argument("--atlas",action="store_true")
    mode.add_argument("--jouer",action="store_true")
    cli.add_argument("--deja",action="append",default=[])
    cli.add_argument("gestes",nargs="*")
    a=cli.parse_args()
    if (a.audit or a.atlas or a.jouer) and (a.gestes or a.deja):
        cli.error("Les gestes et les versements antérieurs s’utilisent en lecture directe.")
    try:
        d=lire(a.scene)
        if a.jouer:
            partie(d)
            return 0
        res=(audit(d,a.limite) if a.audit else atlas(d,a.limite) if a.atlas else jouer(d,a.gestes,a.deja))
        print(json.dumps(res,ensure_ascii=False,indent=2))
        return int(a.audit and not res["valide"])
    except (ValueError,OSError,EOFError,RecursionError) as exc:
        print(str(exc),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
