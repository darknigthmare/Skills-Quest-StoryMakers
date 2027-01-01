#!/usr/bin/env python3
"""Enquête de terrain. Reconstituer la présence possible à partir de trajets mesurés."""
import argparse
from heapq import heappop, heappush
from itertools import combinations
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier

BASE=Path(__file__).resolve().parents[1]/"assets"
DOSSIER=BASE/"dossier-021.json"


def lire(path):
    return json.loads(Path(path).read_text("utf-8-sig"),object_pairs_hook=objet)


def minute(x):
    return type(x) is int and x>=0


def cle(v):
    return texte(v) and not any(c.isspace() for c in v)


def voisinage(d):
    routes={k:{} for k in d["lieux"]}
    for a,b,n in d["pistes"]:
        routes[a][b]=routes[b][a]=n
    return routes


def distances(d):
    """Plus court temps entre toutes les positions, y compris via un raccourci."""
    routes=voisinage(d)
    inf=float("inf")
    dist={a:{b:(0 if a==b else routes[a].get(b,inf)) for b in routes} for a in routes}
    for v in routes:
        for a in routes:
            for b in routes:
                dist[a][b]=min(dist[a][b],dist[a][v]+dist[v][b])
    return dist


def verifier_dossier(d):
    champs(d,"id version titre question regle depart debut briefing ordre lieux pistes scene auteur suspects "
           "chronologie indices conclusion sorties sequelles","dossier")
    verifier(all(texte(d.get(k)) for k in ("id","version","titre","question","regle","ordre","conclusion","sequelles")),
             "Dossier incomplet")
    lieux=d.get("lieux")
    verifier(isinstance(lieux,dict) and 2<=len(lieux)<=60 and all(cle(k) and texte(v) for k,v in lieux.items()),
             "Lieux invalides")
    verifier(cle(d.get("depart")) and d["depart"] in lieux,"Départ inaccessible")
    vus=set()
    for p in liste(d,"pistes","carte"):
        verifier(isinstance(p,list) and len(p)==3,"Piste incomplète")
        a,b,n=p
        verifier(cle(a) and cle(b) and a in lieux and b in lieux and a!=b and minute(n) and n>0,"Piste invalide")
        paire=frozenset((a,b))
        verifier(paire not in vus,"Piste répétée")
        vus.add(paire)
    verifier(vus,"Aucune piste")
    dist=distances(d)
    verifier(all(n<float("inf") for n in dist[d["depart"]].values()),"Un lieu est isolé")
    scene=d.get("scene")
    champs(scene,"minute lieu","scène")
    verifier(cle(scene.get("lieu")) and scene["lieu"] in lieux and minute(scene.get("minute")) and
             minute(d.get("debut")) and minute(d.get("briefing")) and
             scene["minute"]<=d["debut"]<=d["briefing"],"Période incohérente")
    suspects=d.get("suspects")
    verifier(isinstance(suspects,dict) and 2<=len(suspects)<=12 and all(map(cle,suspects)) and
             cle(d.get("auteur")) and d["auteur"] in suspects,"Suspects invalides")
    for nom,x in suspects.items():
        champs(x,"mobile conteste trajet",nom)
        verifier(texte(x.get("mobile")) and texte(x.get("conteste")) and liste(x,"trajet",nom),"Portrait incomplet")
        preced=None
        for obs in x["trajet"]:
            verifier(isinstance(obs,list) and len(obs)==2 and minute(obs[0]) and obs[0]<=d["debut"] and
                     cle(obs[1]) and obs[1] in lieux,"Position absente ou future")
            if preced:
                verifier(obs[0]>preced[0] and obs[0]-preced[0]>=dist[preced[1]][obs[1]],
                         "Trajet impossible — "+nom)
            preced=obs
    verifier([scene["minute"],scene["lieu"]] in suspects[d["auteur"]]["trajet"],"L’auteur doit être présent")
    avant=-1
    for x in liste(d,"chronologie","affaire"):
        champs(x,"minute fait","chronologie")
        verifier(texte(x.get("fait")) and minute(x.get("minute")) and avant<=x["minute"]<=d["debut"],
                 "Chronologie invalide")
        avant=x["minute"]
    verifier(avant>=0,"Chronologie vide")
    preuves=d.get("indices")
    verifier(isinstance(preuves,dict) and 1<=len(preuves)<=32 and all(map(cle,preuves)),"Indices invalides")
    for k,p in preuves.items():
        champs(p,"lieu source geste texte cout type temoin verite presence exige refute avant perte epilogue",k)
        verifier(cle(p.get("lieu")) and p["lieu"] in lieux and minute(p.get("cout")) and p["cout"]>0 and
                 all(texte(p.get(f)) for f in ("source","geste","texte")),"Indice incomplet — "+k)
        verifier(p.get("type") in ("constat","declaration"),"Nature invalide")
        constat=p["type"]=="constat"
        if constat:
            verifier("temoin" not in p and "verite" not in p,"Un constat ne porte pas de verdict de sincérité")
        else:
            verifier(texte(p.get("temoin")) and p.get("verite") in ("erreur","falsification","sincere") and
                     "refute" not in p,"Source du témoignage inconnue")
        if "presence" in p:
            a=p["presence"]
            verifier(isinstance(a,list) and len(a)==3 and cle(a[0]) and a[0] in suspects and
                     minute(a[1]) and a[1]<=d["debut"] and cle(a[2]) and a[2] in lieux,"Présence invalide")
            if constat or p["verite"]=="sincere":
                verifier(a[1:] in suspects[a[0]]["trajet"],"Présence non attestée dans la chronologie — "+k)
        for champ in ("refute","exige"):
            if champ in p:
                cible=p[champ]
                verifier(cle(cible) and cible in preuves and cible!=k,"Référence d’indice invalide")
                if champ=="refute":
                    verifier(isinstance(preuves[cible],dict) and preuves[cible].get("type")=="declaration"
                             and preuves[cible].get("verite") in ("erreur","falsification"),"Réfutation injustifiée")
        if "avant" in p or "perte" in p:
            verifier(minute(p.get("avant")) and p["avant"]>d["debut"] and texte(p.get("perte")),"Péremption invalide")
        if "epilogue" in p:
            verifier(texte(p["epilogue"]),"Détail vide")
    for k in preuves:
        parcours=set()
        while "exige" in preuves[k]:
            verifier(k not in parcours,"Indices circulaires")
            parcours.add(k)
            k=preuves[k]["exige"]
    sorties=d.get("sorties")
    verifier(isinstance(sorties,dict) and sorties and all(map(cle,sorties)),"Aucune issue")
    for k,v in sorties.items():
        champs(v,"action effet retour",k)
        verifier(all(texte(v.get(f)) for f in ("action","effet","retour")),"Sortie incomplète")
    return dist


def recouper(d,ids,dist):
    """Ne lire que les observations acquises, jamais les trajets secrets ni le nom du responsable."""
    ps=d["indices"]
    verifier(all(k in ps for k in ids),"Pièce inconnue")
    t,lieu=d["scene"]["minute"],d["scene"]["lieu"]
    confirms=[(i,ps[i]["presence"]) for i in sorted(ids) if ps[i]["type"]=="constat" and "presence" in ps[i]]
    alibis={}
    for i,(nom,h,x) in confirms:
        minimum=dist[x][lieu]
        if minimum>abs(h-t):
            alibis.setdefault(nom,[]).append(dict(indice=i,disponible=abs(h-t),trajet_minimum=minimum))
    doutes={}
    for k in sorted(ids):
        p=ps[k]
        if p["type"]!="declaration":
            continue
        contradicteurs={i for i in ids if ps[i].get("refute")==k}
        if "presence" in p:
            nom,h,x=p["presence"]
            contradicteurs.update(i for i,(n,minute,y) in confirms if nom==n and dist[x][y]>abs(h-minute))
        if contradicteurs:
            doutes[k]=sorted(contradicteurs)
    restants=sorted(set(d["suspects"])-set(alibis))
    return dict(possibles=restants,alibis=alibis,declarations_contredites=doutes)


class Enquete:
    def __init__(self,d):
        self.dist=verifier_dossier(d)
        self.d=d
        self.voisins=voisinage(d)
        self.lieu=d["depart"]
        self.temps=d["debut"]
        self.observations=[]
        self.erreurs=[]
        self.retenu=None
        self.fin=None
        self.suite=[]
        self.dernier=""

    def disponible(self,k):
        p=self.d["indices"][k]
        return (self.lieu==p["lieu"] and k not in self.observations and
                ("avant" not in p or self.temps+p["cout"]<p["avant"]) and
                ("exige" not in p or p["exige"] in self.observations))

    def commandes(self):
        if self.fin:
            return {}
        d=self.d
        r={"aller "+k:d["lieux"][k]+f" · {n} min" for k,n in self.voisins[self.lieu].items()}
        for k,p in d["indices"].items():
            if self.disponible(k):
                r["voir "+k]=p["geste"]+f' · {p["cout"]} min'
        if not self.retenu:
            for n,p in d["suspects"].items():
                r["accuser "+n]=p["mobile"]
        else:
            for k,p in d["sorties"].items():
                r["fin "+k]=p["action"]
        r["attendre"]="Laisser passer une minute."
        return r

    def recouper(self):
        return recouper(self.d,self.observations,self.dist)

    def agir(self,action):
        verifier(len(self.suite)<500 and texte(action) and action in self.commandes(),"Commande impossible")
        d=self.d
        pas=1
        op,_,arg=action.partition(" ")
        if op=="aller":
            pas=self.voisins[self.lieu][arg]
            self.lieu=arg
            msg=d["lieux"][arg]
        elif op=="voir":
            p=d["indices"][arg]
            pas=p["cout"]
            self.observations.append(arg)
            msg=p["texte"]
        elif op=="accuser":
            if self.recouper()["possibles"]==[arg]:
                self.retenu=arg
                msg=d["conclusion"]
            else:
                if arg not in self.erreurs:
                    self.erreurs.append(arg)
                msg=d["suspects"][arg]["conteste"]
        elif op=="fin":
            self.fin=arg
            p=d["sorties"][arg]
            notes=[d["indices"][k]["epilogue"] for k in self.observations if "epilogue" in d["indices"][k]]
            msg=" ".join([p["effet"],*notes,p["retour"]]+([d["sequelles"]] if self.erreurs else []))
        else:
            msg="Une minute s’écoule."
        self.temps+=pas
        self.suite.append(action)
        self.dernier=msg
        return msg

    def vue(self):
        d=self.d
        carnet={k:{f:p[f] for f in ("source","texte","type")} for k,p in d["indices"].items() if k in self.observations}
        pertes=[p["perte"] for k,p in d["indices"].items() if k not in carnet and
                self.lieu==p["lieu"] and "avant" in p and self.temps+p["cout"]>=p["avant"]]
        return dict(titre=d["titre"],question=d["question"],regle=d["regle"],lieu=d["lieux"][self.lieu],
                    minute=self.temps,ordre=d["ordre"] if self.temps>=d["briefing"] and not self.retenu else "",
                    dernier=self.dernier,carnet=carnet,pertes=pertes,analyse=self.recouper(),
                    explication=d["conclusion"] if self.retenu else "",
                    accusations_sans_preuve=list(self.erreurs),retenu=self.retenu,fin=self.fin,gestes=self.commandes())

    def sauvegarder(self):
        return dict(id=self.d["id"],version=self.d["version"],suite=list(self.suite))


def restaurer(d,j):
    champs(j,"id version suite","sauvegarde")
    e=Enquete(d)
    verifier(j.get("id")==d["id"] and j.get("version")==d["version"] and isinstance(j.get("suite"),list)
             and len(j["suite"])<=500,"Sauvegarde incompatible")
    for a in j["suite"]:
        e.agir(a)
    return e


def solutions(d,retard=0,limite=12000):
    """Parcours minimaux réellement accessibles en tenant compte des péremptions."""
    dist=verifier_dossier(d)
    verifier(minute(retard) and minute(limite) and limite>0,"Retard ou limite invalide")
    routes=voisinage(d)
    utiles={k for k,p in d["indices"].items() if p["type"]=="constat" and "presence" in p}
    for k in list(utiles):
        while "exige" in d["indices"][k]:
            k=d["indices"][k]["exige"]
            utiles.add(k)
    depart=(d["depart"],())
    file=[(d["debut"]+retard,depart,())]
    cout={depart:d["debut"]+retard}
    resultat={}
    while file:
        t,etat,actions=heappop(file)
        if t!=cout[etat]:
            continue
        lieu,ids=etat
        if any(set(a)<=set(ids) for a in resultat):
            continue
        reste=recouper(d,ids,dist)["possibles"]
        if len(reste)==1:
            verifier(reste==[d["auteur"]],"Les constats désignent une autre personne")
            resultat[ids]=dict(minute=t,indices=list(ids),actions=list(actions),
                               sources=sorted({d["indices"][k]["source"] for k in ids}))
            continue
        suivants=[(t+m,(v,ids),"aller "+v) for v,m in routes[lieu].items()]
        for k in sorted(utiles.difference(ids)):
            p=d["indices"][k]
            fin=t+p["cout"]
            if lieu!=p["lieu"] or ("avant" in p and fin>=p["avant"]) or ("exige" in p and p["exige"] not in ids):
                continue
            suivants.append((fin,(lieu,tuple(sorted(ids+(k,)))),"voir "+k))
        for fin,dest,geste in suivants:
            if fin<cout.get(dest,float("inf")):
                cout[dest]=fin
                verifier(len(cout)<=limite,"Exploration interrompue au seuil déclaré")
                heappush(file,(fin,dest,actions+(geste,)))
    minimales=[r for ids,r in resultat.items() if not any(set(b)<set(ids) for b in resultat)]
    return dict(possible=bool(minimales),minimum=minimales,
                independantes=any(set(a["sources"]).isdisjoint(b["sources"]) for a,b in combinations(minimales,2)),
                avant_briefing=any(v["minute"]+1<d["briefing"] for v in resultat.values()))


def audit(d):
    verifier_dossier(d)
    attente=max([d["debut"]]+[v.get("avant",d["debut"]) for v in d["indices"].values()])-d["debut"]
    return dict(auteur=d["auteur"],chronologie=d["chronologie"],
                itineraires={k:v["trajet"] for k,v in d["suspects"].items()},
                temoignages={k:v["verite"] for k,v in d["indices"].items() if v["type"]=="declaration"},
                depart=solutions(d),apres_pertes=solutions(d,attente))


def jouer(e):
    print(e.d["titre"],e.d["question"],e.d["regle"],sep="\n")
    print("Saisir une commande proposée. « carnet » présente les pièces et « quitter » suspend la partie.")
    while True:
        v=e.vue()
        print(f'\n{v["lieu"]} · minute {v["minute"]}')
        for ligne in (v["ordre"],v["dernier"],*v["pertes"]):
            if ligne:
                print(ligne)
        if e.fin:
            return
        for commande,label in v["gestes"].items():
            print(f"  {commande} · {label}")
        try:
            a=input("> ").strip()
        except EOFError:
            return
        if a=="quitter":
            return
        if a=="carnet":
            print(json.dumps({k:v[k] for k in ("carnet","analyse")},ensure_ascii=False,indent=2))
        elif a in v["gestes"]:
            e.agir(a)
        else:
            print("Essayer un geste disponible.")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dossier",type=Path,default=DOSSIER)
    g=p.add_mutually_exclusive_group()
    g.add_argument("--auteur",action="store_true",help="Dévoiler la chronologie et les solutions")
    g.add_argument("--jouer",action="store_true")
    p.add_argument("--reprendre",type=Path)
    p.add_argument("--sauver",type=Path)
    p.add_argument("gestes",nargs="*",help="Chaque geste entre guillemets")
    a=p.parse_args()
    try:
        d=lire(a.dossier)
        if a.auteur:
            verifier(not a.gestes and not a.reprendre and not a.sauver,"Audit seul")
            v=audit(d)
            print(json.dumps(v,ensure_ascii=False,indent=2))
            return int(not v["depart"]["possible"] or not v["apres_pertes"]["possible"])
        e=restaurer(d,lire(a.reprendre)) if a.reprendre else Enquete(d)
        for geste in a.gestes:
            e.agir(geste)
        if a.jouer:
            jouer(e)
        else:
            print(json.dumps(e.vue(),ensure_ascii=False,indent=2))
        if a.sauver:
            with a.sauver.open("x",encoding="utf-8") as f:
                json.dump(e.sauvegarder(),f,ensure_ascii=False,indent=2)
        return 0
    except (ValueError,OSError,RecursionError) as err:
        print(err,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
