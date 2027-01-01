#!/usr/bin/env python3
"""Répercussions différées, interventions directes et ordres aux équipages."""
from copy import deepcopy
from pathlib import Path
import argparse
import json
import sys
from parcours import champs, texte, verifier
from feuilleton import BASE, lire, ok


def mots(obj, champs_texte):
    for k in champs_texte.split():
        verifier(texte(obj.get(k)), "Texte absent — "+k)


def table(obj, nom):
    v=obj.get(nom)
    verifier(isinstance(v,dict) and v and all(texte(k) and len(k.split())==1 and k.strip()==k for k in v),
             "Table absente ou identifiants invalides — "+nom)
    return v


def liste(v):
    verifier(isinstance(v,list) and all(map(texte,v)) and len(set(v))==len(v),"Faits invalides")
    return set(v)


def valider(d):
    champs(d,"titre version ouverture faits reserve equipes libres reactions offres","monde")
    mots(d,"titre version ouverture")
    liste(d.get("faits"))
    ressources=table(d,"reserve")
    def quantites(q,mini=0):
        verifier(isinstance(q,dict) and set(q)<=set(ressources) and
                 all(type(v) is int and v>=mini for v in q.values()),"Stock ou coût invalide")
    def entier(x):
        verifier(type(x) is int and 1<=x<=1000,"Durée ou seuil hors limites")
    def regle(r):
        for x,y in (("si","sauf"),("ajoute","retire")):
            verifier(not liste(r.get(x,[]))&liste(r.get(y,[])),"Conditions ou effets incompatibles")
        quantites(r.get("gagne",{}),1)
    def effet(r):
        champs(r,"texte ajoute retire gagne","résultat")
        mots(r,"texte")
        regle(r)
    quantites(ressources)
    equipes=table(d,"equipes")
    competences=set()
    for e in equipes.values():
        champs(e,"nom caractere talents","équipe")
        mots(e,"nom")
        verifier(e.get("caractere") in ("prudent","audacieux","autonome"),"Tempérament inconnu")
        for k,v in table(e,"talents").items():
            verifier(type(v) is int and 0<=v<=1000,"Compétence invalide")
            competences.add(k)
    for r in table(d,"libres").values():
        champs(r,"titre trace si sauf ajoute retire gagne","action libre")
        mots(r,"titre trace")
        regle(r)
    offres=table(d,"offres")
    ids=set()
    issues=set()
    verifier(isinstance(d.get("reactions"),list) and d["reactions"],"Réactions requises")
    for r in d["reactions"]:
        champs(r,"id apres texte si sauf ajoute retire gagne offre","réaction")
        mots(r,"id texte")
        verifier(r["id"] not in ids,"Réaction dupliquée")
        ids.add(r["id"])
        regle(r)
        entier(r.get("apres"))
        if "offre" in r:
            verifier(texte(r["offre"]) and r["offre"] in offres,"Offre inconnue")
            issues.add(r["offre"])
    verifier(issues==set(offres),"Offre sans déclencheur")
    for o in offres.values():
        champs(o,"titre delai absence ordres","offre")
        mots(o,"titre")
        entier(o.get("delai"))
        effet(o.get("absence"))
        for k,a in table(o,"ordres").items():
            champs(a,"titre talent niveau duree cout reussite alarme secours perte repli","ordre")
            mots(a,"titre talent alarme secours perte")
            verifier(a["talent"] in competences,"Compétence inconnue")
            entier(a.get("niveau"))
            entier(a.get("duree"))
            verifier(a["duree"]<=o["delai"],"Ordre plus long que la fenêtre de départ")
            quantites(a.get("cout",{}),1)
            effet(a.get("reussite"))
            if "repli" in a:
                verifier(texte(a["repli"]) and a["repli"] in o["ordres"] and k!=a["repli"],"Repli impossible")


class Region:
    def __init__(self,profil):
        valider(profil)
        self.d=deepcopy(profil)
        self.temps=0
        self.faits=set(profil["faits"])
        self.stock=profil["reserve"].copy()
        self.commandes=[]
        self.traces=[]
        self.attente={}
        self.vues=set()
        self.offres={}
        self.equipes={nom:"disponible" for nom in profil["equipes"]}
        self.tentes=set()
        self._armer()

    def _dire(self,msg):
        self.traces.append({"temps":self.temps,"texte":msg})

    def _appliquer(self,x):
        self.faits.difference_update(x.get("retire",[]))
        self.faits.update(x.get("ajoute",[]))
        for k,v in x.get("gagne",{}).items():
            self.stock[k]+=v
        self._dire(x.get("texte") or x["trace"])

    def _armer(self):
        for r in self.d["reactions"]:
            k=r["id"]
            if k in self.vues or not ok(r,self.faits):
                self.attente.pop(k,None)
            else:
                self.attente.setdefault(k,self.temps+r["apres"])

    def _payer(self,a):
        for k,v in a.get("cout",{}).items():
            verifier(self.stock[k]>=v,"Ressource insuffisante — "+k)
        for k,v in a.get("cout",{}).items():
            self.stock[k]-=v

    def _fin(self,k,reussi,perte=False):
        offre=self.offres[k]
        o=self.d["offres"][k]
        eq=offre.get("equipe")
        if eq:
            self.equipes[eq]="perdu" if perte else "disponible"
        if reussi:
            self._appliquer(o["ordres"][offre["ordre"]]["reussite"])
            offre["etat"]="résolue"
        else:
            self._appliquer(o["absence"])
            offre["etat"]="équipe perdue" if perte else "expirée"

    def _tick(self):
        self.temps+=1
        # Un équipage à l’heure limite peut encore agir avant que le site soit inaccessible.
        for k,x in self.offres.items():
            if x["etat"]=="en route" and self.temps>=x["arrivee"]:
                a=self.d["offres"][k]["ordres"][x["ordre"]]
                if x["capable"]:
                    self._fin(k,True)
                else:
                    x.update(etat="détresse",limite=self.temps+2)
                    self._dire(a["alarme"]+" Relève possible jusqu’au tour "+str(x["limite"])+" exclu.")
            elif x["etat"]=="détresse" and self.temps>=x["limite"]:
                self._dire(self.d["offres"][k]["ordres"][x["ordre"]]["perte"])
                self._fin(k,False,True)
            elif x["etat"]=="ouverte" and self.temps>=x["expiration"]:
                self._fin(k,False)
        for r in self.d["reactions"]:
            i=r["id"]
            if self.attente.get(i)!=self.temps:
                continue
            self.attente.pop(i)
            if not ok(r,self.faits):
                continue
            self.vues.add(i)
            k=r.get("offre")
            if k and k in self.offres:
                continue
            self._appliquer(r)
            if k:
                o=self.d["offres"][k]
                self.offres[k]=dict(etat="ouverte",expiration=self.temps+o["delai"],source=i)
        self._armer()

    def _mission(self,k,eq,geste):
        x=self.offres.get(k)
        verifier(x and x["etat"]=="ouverte","Offre indisponible")
        ordres=self.d["offres"][k]["ordres"]
        verifier(geste in ordres,"Ordre inconnu")
        a=ordres[geste]
        demande=geste
        if not eq:
            self._payer(a)
            x.update(ordre=geste)
            self._fin(k,True)
            return
        verifier(self.equipes.get(eq)=="disponible","Équipage absent ou occupé")
        e=self.d["equipes"][eq]
        def possible(action):
            return e["talents"].get(action["talent"],0)>=action["niveau"]
        if not possible(a):
            if e["caractere"]=="prudent":
                self._dire(e["nom"]+" · Ordre refusé. Il manque la maîtrise de « "+a["talent"]+" ».")
                return
            if e["caractere"]=="autonome":
                repli=a.get("repli")
                if not repli or not possible(ordres[repli]):
                    self._dire(e["nom"]+" · Aucun détour possible avec les moyens actuels. Retour à quai.")
                    return
                geste=repli
                a=ordres[geste]
        verifier(self.temps+a["duree"]<=x["expiration"],"Trop tard pour atteindre le site par cette voie")
        self._payer(a)
        self.equipes[eq]="en mission"
        x.update(etat="en route",equipe=eq,ordre=geste,arrivee=self.temps+a["duree"],capable=possible(a))
        self._dire(e["nom"]+(" · Initiative de l’équipage. " if demande!=geste else " · Départ. ")+a["titre"])

    def _executer(self,cmd):
        vx=cmd.split()
        op=vx[0]
        if op=="agir" and len(vx)==2:
            k=vx[1]
            a=self.d["libres"].get(k)
            verifier(a and k not in self.tentes and ok(a,self.faits),"Action indisponible")
            self.tentes.add(k)
            self._appliquer(a)
        elif op=="attendre" and len(vx)==2:
            dt=int(vx[1])
            verifier(1<=dt<=1000,"Avance limitée à 1–1 000 tours")
            for _ in range(dt):
                self._tick()
        elif op=="ordre" and len(vx)==4:
            self._mission(vx[1],vx[2],vx[3])
        elif op=="intervenir" and len(vx)==3:
            self._mission(vx[1],None,vx[2])
        elif op=="secourir" and len(vx)==2:
            k=vx[1]
            x=self.offres.get(k)
            verifier(x and x["etat"]=="détresse","Aucune alarme active pour cette offre")
            self._dire(self.d["offres"][k]["ordres"][x["ordre"]]["secours"])
            self._fin(k,True)
        else:
            raise ValueError("Commande inconnue")
        self._armer()

    def agir(self,commande):
        verifier(texte(commande) and len(commande)<=200 and len(self.commandes)<2000,"Commande ou journal invalide")
        n=len(self.traces)
        self._executer(commande)
        self.commandes.append(commande)
        return deepcopy(self.traces[n:])

    def choix(self):
        choix={"agir "+k:a["titre"] for k,a in self.d["libres"].items() if k not in self.tentes and ok(a,self.faits)}
        for k,x in self.offres.items():
            o=self.d["offres"][k]
            if x["etat"]=="détresse":
                choix["secourir "+k]="Intervenir en personne avant le tour "+str(x["limite"])+"."
            if x["etat"]!="ouverte":
                continue
            for g,a in o["ordres"].items():
                prix=", ".join(f"{n} {m}" for m,n in a.get("cout",{}).items()) or "aucun"
                info=a["titre"]+" Moyens demandés · "+prix
                if all(self.stock[k]>=v for k,v in a.get("cout",{}).items()):
                    choix[f"intervenir {k} {g}"]=info
                for eq,etat in self.equipes.items():
                    if etat!="disponible":
                        continue
                    e=self.d["equipes"][eq]
                    f=f"ordre {k} {eq} {g}"
                    try:
                        essai=deepcopy(self)
                        essai._mission(k,eq,g)
                    except ValueError:
                        continue
                    choix[f]=e["nom"]+" · "+e["caractere"]+" · "+info+" · "+a["talent"]+" "+str(e["talents"].get(a["talent"],0))+"/"+str(a["niveau"])+" · "+str(a["duree"])+" tours"
                    if essai.offres[k].get("ordre",g)!=g:
                        recours=o["ordres"][essai.offres[k]["ordre"]]
                        prix=", ".join(f"{n} {m}" for m,n in recours.get("cout",{}).items()) or "aucun"
                        choix[f]+=" · Repli possible. "+recours["titre"]+" Moyens de repli · "+prix
        choix["attendre 1"]="Voir le tour suivant"
        return choix

    def vue(self):
        return deepcopy(dict(temps=self.temps,stock=self.stock,faits=sorted(self.faits),equipes=self.equipes,
                             offres=self.offres,traces=self.traces,choix=self.choix()))

    def journal(self):
        return dict(version=self.d["version"],commandes=self.commandes.copy())


def reprendre(d,j):
    champs(j,"version commandes","journal")
    verifier(j.get("version")==d["version"] and isinstance(j.get("commandes"),list)
             and len(j["commandes"])<=2000,"Journal incompatible")
    r=Region(d)
    for c in j["commandes"]:
        r.agir(c)
    return r

def jouer(r):
    print(r.d["titre"]+"\n"+r.d["ouverture"])
    if r.traces:
        print(r.traces[-1]["texte"])
    while True:
        print("\nTour",r.temps,"·",r.stock)
        for k,x in r.offres.items():
            print(k,r.d["offres"][k]["titre"],x["etat"],"· limite initiale",x["expiration"])
        choix=r.choix()
        if len(choix)==1 and not r.attente and not any(
                x["etat"] in ("ouverte","en route","détresse") for x in r.offres.values()):
            print("Fin de cette escale.")
            return
        for i,(cmd,description) in enumerate(choix.items(),1):
            print(i,description,"["+cmd+"]")
        try:
            val=input("Geste ou numéro, q pour quitter > ").strip()
        except EOFError:
            return
        if val=="q":
            return
        try:
            if val.isdecimal() and 1<=int(val)<=len(choix):
                val=list(choix)[int(val)-1]
            for t in r.agir(val):
                print("Tour",t["temps"],"·",t["texte"])
        except ValueError as exc:
            print(exc)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--monde",type=Path,default=BASE/"initiatives.json")
    p.add_argument("--reprendre",type=Path)
    p.add_argument("--sauver",type=Path)
    p.add_argument("--jouer",action="store_true")
    p.add_argument("commandes",nargs="*",help="Une commande par argument entre guillemets")
    a=p.parse_args()
    try:
        d=lire(a.monde)
        r=reprendre(d,lire(a.reprendre)) if a.reprendre else Region(d)
        for c in a.commandes:
            r.agir(c)
        if a.jouer:
            jouer(r)
        else:
            print(json.dumps(r.vue(),ensure_ascii=False,indent=2))
        if a.sauver:
            with a.sauver.open("x",encoding="utf-8") as f:
                json.dump(r.journal(),f,ensure_ascii=False,indent=2)
        return 0
    except (ValueError,OSError) as exc:
        print(exc,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
