"""Passer d'une fiche à un plan Level Design Master et relire le plan après modification."""
import argparse
from collections import defaultdict, deque
import json
from math import isclose, isfinite
from pathlib import Path
from depot import lire_json
from repertoire import ASSETS, exiger, fiche


def planifier(m, distances=(18,12,24,16,14,30), vitesse=3, rapide=6, temps=(24,48,30,36,32,12)):
    """Esquisse en mètres. Les deux approches sont alternatives, le pivot est commun."""
    exiger(len(distances)==len(temps)==6 and all(type(x) in (float,int) and isfinite(x) and x>0
           for x in [*distances,*temps,vitesse,rapide]) and rapide>=vitesse, "Mesures invalides")
    noms = ["entree","indice","haut","bas","choix","retour"]
    zones = [m["lieu"],"Repérage","Accès A","Accès B","Point de bascule","Après-coup"]
    lignes = [m["condition"],m["signal"],m["voies"][0]["effet"],m["voies"][1]["effet"],
              m["obstacle"],m["univers"]]
    noeuds = {k:dict(zone=z,beat=b,objective=k in ("indice","choix")) for k,z,b in zip(noms,zones,lignes)}
    seuil = "Franchir le seuil malgré l’obstacle. " + m["obstacle"]
    actions = [m["geste"],m["voies"][0]["action"],seuil,m["voies"][1]["action"],
               seuil,"Rejoindre la sortie de " + m["lieu"]]
    noeuds["bas"]["beat"] = m["alternative"]+" "+noeuds["bas"]["beat"]
    liens = [(0,1),(1,2),(2,4),(1,3),(3,4),(4,5)]
    edges = [dict({"from":noms[a],"to":noms[b]},distance=distances[i], action=actions[i],
                  play_s=temps[i], rush_play_s=temps[i]*0.5,
                  needs=["indice"] if a in (2,3) else ["choix"] if a==4 else [])
             for i,(a,b) in enumerate(liens)]
    return dict(name=m["id"]+" · "+m["titre"]+" · esquisse", unit="m", speed=vitesse,rush_speed=rapide,
                start=noms[0],exit=noms[-1],nodes=noeuds, main=[noms[i] for i in [0,1,2,4,5]],
                explore=[noms[i] for i in [0,1,3,4,5]], edges=edges,
                targets=dict(main_min_s=100,main_max_s=220,rush_min_s=42,max_wait_s=5))


def detroit(breche=False):
    """Utiliser exactement les récifs et la brèche du plateau Q003 de l'Atlas."""
    carte=charger(ASSETS/"detroits.json")
    murs=set(carte["passe"])
    if breche:
        murs.remove(carte["breche"])
    tour=carte["tour"]
    noeuds={str(x)+str(y):dict(zone="Eaux du détroit") for y in range(5) for x in range(8)
            if str(x)+str(y) not in murs}
    noeuds[tour]=dict(zone="Lanterne",objective=True,beat="La tour éclaire depuis la droite")
    noeuds[carte["entree"]]["beat"]="Les récifs apparaissent à portée du sonar"
    if breche:
        noeuds[carte["breche"]]["beat"]="Le remorqueur a ouvert la digue"
    liens=[]
    for a in noeuds:
        if a==tour:
            continue
        x,y=map(int,a)
        for i,j in [(0,1),(1,0),(0,-1),(-1,0)]:
            b=str(x+i)+str(y+j)
            if b in noeuds:
                liens.append({"from":a,"to":b,"distance":1})
    noeuds["feu"]=dict(zone="Mer libre")
    liens.append({"from":tour,"to":"feu","distance":0,"needs":[tour],
                  "action":"Orienter le feu du port ou du cap","play_s":12,"rush_play_s":3})
    plan=dict(name="Q003 · Passe du Grand Verre · "+("ouverte" if breche else "fermée"),unit="cases",
              speed=1,rush_speed=2,start=carte["entree"],exit="feu",nodes=noeuds,edges=liens,
              main=carte["route"]+["feu"],targets=dict(main_min_s=15,main_max_s=36,rush_min_s=5))
    if breche:
        plan["explore"]=carte["remorqueur"]+["feu"]
    return plan


def graphe(p):
    nodes, arcs = p["nodes"], {}
    exiger(isinstance(nodes,dict) and p["start"] in nodes and p["exit"] in nodes
           and p["start"] != p["exit"], "Départ ou arrivée absent")
    for e in p["edges"]:
        a,b = e["from"],e["to"]
        exiger(a in nodes and b in nodes and a!=b and a!=p["exit"] and (a,b) not in arcs
               and isinstance(e.get("needs",[]),list) and set(e.get("needs",[])) <= nodes.keys(),
               "Liaison ou prérequis invalide")
        for k in ("speed","rush_speed","distance","play_s","rush_play_s","wait_s"):
            n = e.get(k,p.get(k,0))
            exiger(type(n) in (float,int) and isfinite(n) and (n>0 if k.endswith("speed") else n>=0),
                   "Mesure invalide · "+k)
        exiger(e.get("rush_speed",p["rush_speed"])>=e.get("speed",p["speed"]) and
               e.get("rush_play_s",0)<=e.get("play_s",0), "Allure rapide incohérente")
        arcs[a,b]=e
    return arcs


def mesurer(p, arcs, chemin, rapide=False):
    vus, t, distance, points = {p["start"]}, 0, 0, {}
    exiger(chemin and chemin[0]==p["start"] and chemin[-1]==p["exit"],"Extrémités incohérentes")
    k = "rush_speed" if rapide else "speed"
    for a,b in zip(chemin,chemin[1:]):
        e = arcs.get((a,b))
        exiger(e and vus.issuperset(e.get("needs",[])), "Trajet invalide ou verrouillé · "+str((a,b)))
        t+=e["distance"]/e.get(k,p[k])+e.get("rush_play_s" if rapide else "play_s",0)
        distance+=e["distance"]
        vus.add(b)
        if b!=p["exit"]:
            points.setdefault(b,round(t*1000))
    return t,distance,points


def objectifs(p, rapport, minimum=None, maximum=100000):
    """Produire un placement au format objectives.py à partir des passages vérifiés."""
    relire(p,rapport=rapport)
    routes,sites = {},{}
    if minimum is None:
        minimum=2000 if p["unit"]=="cases" else 10000
    exiger(type(minimum)==type(maximum)==int and 0<minimum<=maximum,"Fenêtre invalide")
    for nom,r in rapport["routes"].items():
        t,_,points=mesurer(p,graphe(p),r["path"],nom=="rush")
        fin=round(1000*t)
        routes[nom]=dict(end_ms=fin,min_gap_ms=minimum,max_gap_ms=maximum)
        for k,at in points.items():
            if 0<at<fin:
                sites.setdefault(k,dict(zone=p["nodes"][k]["zone"],at_ms={}))["at_ms"][nom]=at
    communs=[k for k in sites if sites[k]["at_ms"].keys()==routes.keys()]
    buts=list(dict.fromkeys(k for k in p["main"] if p["nodes"][k].get("objective")))
    exiger(buts and set(buts)<=set(communs), "Jalon absent d’une route ou placé à une extrémité")
    goals=[dict(id=k,current=k,candidates={c:abs(communs.index(c)-communs.index(k))
            for c in communs if c==k or (c not in buts and abs(communs.index(c)-communs.index(k))==1)})
           for k in buts]
    return dict(name=p["name"],routes=routes,sites=sites,goals=goals,max_moves=1)


def relire(p, fermer=(), rapport=None):
    nodes, arcs = p["nodes"],graphe(p)
    fermes = {tuple(x) for x in fermer}
    exiger(fermes<=arcs.keys(),"Fermeture d’une liaison inconnue")
    requis = {k for e in arcs.values() for k in e.get("needs",[])}
    buts = {k for k,v in nodes.items() if v.get("objective")}
    jalons = requis | buts
    entree,sortie=p["start"],p["exit"]
    origin=(entree,frozenset({entree} & jalons))
    file,parents,avant,apres=deque([origin]),{origin:None},defaultdict(list),defaultdict(set)
    for (a,b),e in arcs.items():
        if (a,b) not in fermes:
            avant[a].append((b,e))
    fins=[]
    while file:
        etat=file.popleft()
        a,vus=etat
        if a==sortie:
            fins.append(etat)
        for b,e in avant[a]:
            if vus.issuperset(e.get("needs",[])):
                suivant=(b,vus|({b}&jalons))
                apres[suivant].add(etat)
                if suivant not in parents:
                    exiger(len(parents)<50000, "Découper le plan par actes")
                    parents[suivant]=etat
                    file.append(suivant)
    file=deque(fins)
    utiles=set(fins)
    while file:
        for x in apres[file.popleft()]:
            if x not in utiles:
                utiles.add(x)
                file.append(x)
    actifs={k for k,v in parents}
    retour={"nom":p["name"],"sortie":bool(fins),
            "inaccessibles":sorted(nodes.keys()-actifs),
            "pieges":sorted({k for k,v in parents.keys()-utiles}),
            "contournables":sorted({j for k,v in fins for j in buts-v}),
            "detours":[],"indices":[],"alertes":[],"solution":[]}
    if fins:
        etat=fins[0]
        while etat is not None:
            retour["solution"].append(etat[0])
            etat=parents[etat]
        retour["solution"].reverse()
    for k,node in nodes.items():
        if k in actifs and node.get("beat"):
            retour["indices"].append(dict(lieu=k,repere=node["beat"]))
        for b,e in avant[k]:
            if b not in p["main"] and any((a==k and vus.issuperset(e.get("needs",[]))
                and (b,vus|({b}&jalons)) in utiles) for a,vus in utiles):
                retour["detours"].append(dict(depuis=k,vers=b,zone=nodes[b]["zone"],
                     action=e.get("action"),cout_s=e["distance"]/e.get("speed",p["speed"])+e.get("play_s",0),
                     question="Quel changement verra-t-on en rejoignant la route principale ?"))
    if not fins:
        retour["alertes"].append("Aucune sortie. Rétablir un accès ou écrire une reprise avant le verrou.")
    elif retour["pieges"]:
        retour["alertes"].append("Prévoir une reprise depuis " + ", ".join(retour["pieges"]))
    if retour["contournables"]:
        retour["alertes"].append("Prévoir la suite sans les jalons contournés.")
    if rapport is not None:
        exiger(rapport["name"]==p["name"] and rapport["unit"]==p["unit"] and
               {"main","rush"}<=rapport["routes"].keys()<= {"main","rush","explore"} and
               ("explore" in rapport["routes"])==("explore" in p),"Rapport incompatible ou incomplet")
        for nom,r in rapport["routes"].items():
            chemin=r["path"]
            exiger(nom=="rush" or chemin==p[nom],"Trajet de référence modifié")
            t,d,_=mesurer(p,arcs,chemin,nom=="rush")
            exiger(isclose(t,r["active_s"],abs_tol=.001) and isclose(d,r["distance"],abs_tol=.001),
                   "Mesures périmées · "+nom)
        retour["audit_avant_fermetures"]=dict(statut=rapport["status"],problemes=rapport["issues"])
    return retour


def charger(n):
    return lire_json(Path(n).read_text(encoding="utf-8-sig"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    modes=cli.add_mutually_exclusive_group(required=True)
    modes.add_argument("--mission")
    modes.add_argument("--plan")
    modes.add_argument("--detroit",choices=["ferme","ouvert"])
    cli.add_argument("--mesures",help="Fichier JSON avec distances, temps, vitesse et rapide")
    cli.add_argument("--fermer",nargs=2,action="append",default=[])
    cli.add_argument("--audit")
    cli.add_argument("--objectifs",action="store_true")
    cli.add_argument("--sortie",type=Path)
    a=cli.parse_args()
    try:
        if a.detroit:
            exiger(not (a.fermer or a.audit or a.objectifs or a.mesures),"Relire le plan exporté avec --plan")
            res=detroit(a.detroit=="ouvert")
        elif a.mission:
            exiger(not (a.fermer or a.audit or a.objectifs),"Utiliser --plan pour la relecture")
            res=planifier(fiche(a.mission),**(charger(a.mesures) if a.mesures else {}))
        else:
            exiger(not a.mesures and (not a.objectifs or (a.audit and not a.fermer)),
                   "Les objectifs demandent un audit du plan sans fermeture simulée")
            p=charger(a.plan)
            audit=charger(a.audit) if a.audit else None
            res=objectifs(p,audit) if a.objectifs else relire(p,a.fermer,audit)
        s=json.dumps(res,ensure_ascii=False,indent=2,allow_nan=False)
        if a.sortie:
            with a.sortie.open("x",encoding="utf-8") as f:
                f.write(s+"\n")
        else:
            print(s)
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        cli.error(str(exc))
