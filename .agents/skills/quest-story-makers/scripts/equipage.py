#!/usr/bin/env python3
"""Autorité locale pour deux postes, équipier de relève et vote de fin de mission."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
import time
from urllib.parse import urlsplit
from mecanismes import compiler, lire, rejouer
from parcours import champs, objet, texte, verifier

RACINE=Path(__file__).resolve().parents[1]
ROLES=("pilote","aiguilleur")
LIBELLES={"pilote":"Pilote","aiguilleur":"Aiguilleur"}


class Table:
    def __init__(self,d,horloge=time.monotonic,delai=12):
        self.d=d
        self.horloge=horloge
        self.delai=delai
        self.revision=0
        self.presence={}
        self.votes={}
        self.signal=""
        self.verrou=threading.RLock()
        self.modes={v:compiler(d,v) for v in (None,*d.get("variantes",{}))}
        verifier(all(not r["sans_issue"] and not r["fins_absentes"] for r in self.modes.values()),
                 "Scénario à corriger avant l’ouverture de la table")
        self.memoire=None
        self.pos=0
        self.suite=[]
        self.historique=[]

    def noeud(self):
        return self.modes[self.memoire]["graphe"][self.pos]

    def _actualiser(self,role):
        verifier(role in ROLES,"Poste inconnu")
        now=self.horloge()
        for nom in list(self.presence):
            if now-self.presence[nom]>=self.delai:
                self._retirer(nom)
        if role not in self.presence:
            self.revision+=1
            self.votes.clear()
        self.presence[role]=now

    def _retirer(self,role):
        self.presence.pop(role,None)
        self.votes.clear()
        self.signal=""
        self.revision+=1

    def charger(self,sauvegarde):
        with self.verrou:
            champs(sauvegarde,"version suite historique","journal")
            verifier(sauvegarde.get("version")==self.d["version"],"Révision incompatible")
            hist=sauvegarde.get("historique")
            verifier(isinstance(hist,list) and len(hist)<=500,"Historique invalide")
            acquis=None
            for suite in hist:
                mode=self.modes[acquis]
                fin=mode["graphe"][rejouer(mode,suite)]["fin"]
                verifier(fin in self.d["variantes"],"Expédition antérieure inachevée")
                acquis=fin
            pos=rejouer(self.modes[acquis],sauvegarde.get("suite"))
            self.memoire=acquis
            self.pos=pos
            self.historique=[list(l) for l in hist]
            self.suite=list(sauvegarde["suite"])
            self.votes.clear()
            self.signal=""
            self.revision+=1

    def journal(self):
        with self.verrou:
            return dict(version=self.d["version"],suite=list(self.suite),
                        historique=[list(l) for l in self.historique])

    def autre(self,role):
        return ROLES[1-ROLES.index(role)]

    def relais(self,role):
        if self.autre(role) in self.presence:
            return None
        for k in self.noeud()["pistes"]:
            if self.d["actions"][k]["role"]==self.autre(role):
                return k
        return None

    def vue(self,role):
        with self.verrou:
            self._actualiser(role)
            n=self.noeud()
            actions={k:True for k in n["actions"] if self.d["actions"][k]["role"] in (role,"ensemble")}
            etat=dict(n["etat"])
            if role=="aiguilleur":
                etat["tension"]=None
            else:
                etat["tension"]=etat["lest"]-(2 if etat["poste"] in ("gare","rampe") else 3)
                etat.pop("lest")
            return dict(role=role,revision=self.revision,actions=actions,etat=etat,fin=n["fin"],
                        presents=sorted(self.presence),relais=self.relais(role),votes=dict(self.votes),
                        signal=self.signal,tour=len(self.historique)+1,sequence=len(self.suite),
                        dernier=self.suite[-1] if self.suite else None)

    def commande(self,role,req):
        with self.verrou:
            self._actualiser(role)
            champs(req,"action revision","commande")
            k=req.get("action")
            verifier(texte(k),"Commande invalide")
            verifier(type(req.get("revision")) is int and req["revision"]==self.revision,
                     "Le poste a changé. Relire le tableau.")
            if k=="partir":
                self._retirer(role)
                return {"sorti":True}
            if k=="signaler":
                e=self.noeud()["etat"]
                if role=="pilote":
                    delta=e["lest"]-(2 if e["poste"] in ("gare","rampe") else 3)
                    info="Fret trop lourd" if delta>0 else "Fret trop léger" if delta<0 else "Équilibre atteint"
                else:
                    info="Cuve à "+str(25*e["lest"])+" %"
                    if e["poste"]=="aiguille":
                        info+=" · "+("aiguille gelée" if e["glace"]=="gel" and e["voie"]=="face"
                                    else "voies séparées" if e["voie"]!="face" else "levier libre")
                self.signal=LIBELLES[role]+" — "+info
                self.revision+=1
                return self.vue(role)
            n=self.noeud()
            if k=="suivant":
                verifier(n["fin"] in self.d["variantes"] and role=="pilote" and len(self.historique)<500,
                         "Le pilote peut relancer une fois la course terminée.")
                self.memoire=n["fin"]
                self.historique.append(self.suite)
                self.suite=[]
                self.pos=0
            else:
                if k=="relais":
                    k=self.relais(role)
                    verifier(k is not None,"Aucune relève disponible")
                else:
                    verifier(k in n["actions"],"Geste impossible à cet instant")
                    acteur=self.d["actions"][k]["role"]
                    verifier(acteur in (role,"ensemble"),"Ce geste appartient à l’autre poste.")
                    if acteur=="ensemble" and len(self.presence)>1:
                        self.votes[role]=k
                        if self.votes.get(self.autre(role))!=k:
                            self.revision+=1
                            return self.vue(role)
                verifier(len(self.suite)<10000,"Journal trop long")
                self.pos=n["actions"][k]
                self.suite.append(k)
            self.votes.clear()
            self.signal=""
            self.revision+=1
            return self.vue(role)


def serveur(page,table,port=0):
    """Le serveur ne publie ni fichiers ni commandes système. Les deux liens sont locaux."""
    codes={secrets.token_urlsafe(24):r for r in ROLES}
    class Gestion(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def envoyer(self,statut,valeur):
            contenu=valeur if isinstance(valeur,bytes) else json.dumps(valeur,ensure_ascii=False).encode()
            self.send_response(statut)
            self.send_header("Content-Type","text/html; charset=utf-8" if isinstance(valeur,bytes)
                             else "application/json; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Length",str(len(contenu)))
            self.end_headers()
            self.wfile.write(contenu)

        def traitement(self,post):
            if self.headers.get("Host")!=self.server.adresse:
                return self.envoyer(403,{"erreur":"Hôte non admis"})
            url=urlsplit(self.path)
            if not post and url.path=="/":
                return self.envoyer(200,page)
            if url.path!="/poste":
                return self.envoyer(404,{})
            role=codes.get(self.headers.get("X-Poste"))
            if not role:
                return self.envoyer(403,{"erreur":"Lien de poste requis"})
            try:
                if post:
                    longueur=int(self.headers.get("Content-Length","0"))
                    verifier(0<longueur<=2048,"Commande trop volumineuse")
                    req=json.loads(self.rfile.read(longueur).decode(),object_pairs_hook=objet)
                    r=table.commande(role,req)
                else:
                    r=table.vue(role)
            except (ValueError,RecursionError) as e:
                return self.envoyer(409,{"erreur":str(e)})
            self.envoyer(200,r)

        def do_GET(self):
            self.traitement(False)

        def do_POST(self):
            self.traitement(True)
    srv=ThreadingHTTPServer(("127.0.0.1",port),Gestion)
    srv.adresse="127.0.0.1:"+str(srv.server_port)
    srv.liens={role:"http://"+srv.adresse+"/#"+code for code,role in codes.items()}
    return srv


if __name__=="__main__":
    from contrepoids import produire
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reprendre",type=Path)
    p.add_argument("--sauver",type=Path,help="Nouveau journal écrit à l’arrêt par Ctrl+C")
    args=p.parse_args()
    try:
        table=Table(lire(RACINE/"assets/funiculaire.json"))
        if args.reprendre:
            table.charger(lire(args.reprendre))
        with serveur(produire(reseau=True).encode("utf-8"),table) as srv:
            print(json.dumps(srv.liens,indent=2),flush=True)
            try:
                srv.serve_forever()
            except KeyboardInterrupt:
                if args.sauver:
                    with args.sauver.open("x",encoding="utf-8") as f:
                        json.dump(table.journal(),f,ensure_ascii=False)
    except (OSError,ValueError) as e:
        print(e,file=sys.stderr)
        sys.exit(2)
