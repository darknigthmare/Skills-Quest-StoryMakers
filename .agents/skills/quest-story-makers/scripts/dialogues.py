#!/usr/bin/env python3
"""Éditer et jouer une conversation conditionnelle. Seule une réplique terminée fait foi."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from parcours import champs, liste, objet, texte, verifier

SOURCE = Path(__file__).resolve().parents[1] / "assets/dialogues.json"


def charger(fichier=SOURCE):
    return json.loads(Path(fichier).read_text("utf-8-sig"), object_pairs_hook=objet)


def groupe(obj, cle, domaine, ou):
    items = liste(obj, cle, ou)
    verifier(all(texte(i) and i in domaine for i in items) and len(items) == len(set(items)),
             f"{ou} — {cle} contient un doublon ou un élément inconnu")
    return set(items)


def _possibles(d, faits):
    return not any(len(set(g) & faits) > 1 for g in d.get("exclus", []))


def _conditions(d, elem, ou):
    demande = groupe(elem, "si", d["faits"], ou)
    bloque = groupe(elem, "sauf", d["faits"], ou)
    verifier(not demande & bloque and _possibles(d, demande), ou+" — conditions contradictoires")
    seuil = elem.get("affinite", -3)
    verifier(type(seuil) is int and -3 <= seuil <= 3, ou+" — affinité hors bornes")


def _ok(elem, faits, lien=0):
    return (faits.issuperset(elem.get("si", [])) and faits.isdisjoint(elem.get("sauf", []))
            and lien >= elem.get("affinite", -3))


def analyser(d):
    champs(d, "version voix details faits exclus scenes", "conversation")
    verifier(texte(d.get("version")), "Version manquante")
    for cle in ("voix", "details", "scenes"):
        table = d.get(cle)
        verifier(isinstance(table, dict) and table and all(texte(k) for k in table), f"Table {cle} invalide")
    verifier(all(texte(v) for v in d["details"].values()), "Vérité d'auteur vide")
    faits = liste(d, "faits", "conversation")
    verifier("faits" in d and all(map(texte, faits)) and len(faits)==len(set(faits)), "Faits invalides")
    for g in liste(d, "exclus", "conversation"):
        verifier(isinstance(g, list) and all(texte(k) and k in faits for k in g)
                 and len(set(g)) == len(g) and len(g) > 1, "Exclusion invalide")
    indices = {}
    alertes = []
    for nom, voix in d["voix"].items():
        champs(voix, "metier registre secret geste sait", nom)
        verifier(all(texte(voix.get(k)) for k in ("metier","registre","secret","geste")),
                 nom+" — préciser la direction de voix")
        groupe(voix, "sait", d["details"], nom)
    for nom, scene in d["scenes"].items():
        champs(scene, "lignes si sauf expire", nom)
        _conditions(d, scene, nom)
        expire = groupe(scene, "expire", faits, nom)
        verifier(not expire.intersection(scene.get("si",[])), nom+" — scène déjà périmée")
        verifier(liste(scene, "lignes", nom), nom+" — dialogue vide")
        for i, l in enumerate(scene["lignes"]):
            ou=f"{nom}/{i+1}"
            champs(l, "voix texte jeu si sauf affinite connait transmet mensonge alternative reprend repond presents", ou)
            verifier(texte(l.get("voix")) and l["voix"] in d["voix"] and texte(l.get("texte"))
                     and texte(l.get("jeu")), ou+" — voix, réplique ou intention absente")
            _conditions(d,l,ou)
            declares = {k:groupe(l,k,d["details"],ou) for k in ("connait","mensonge","transmet")}
            verifier(declares["mensonge"].isdisjoint(declares["transmet"]),ou+" — mensonge certifié comme fait")
            verifier(declares["mensonge"] | declares["transmet"] <= declares["connait"],
                     ou+" — préciser la source de l’information")
            groupe(l,"presents",d["voix"],ou)
            if "repond" in l:
                verifier(type(l["repond"]) is int and 1 <= l["repond"] <= i,
                         ou+" — réponse sans réplique antérieure")
            if "reprend" in l:
                verifier(texte(l["reprend"]), ou+" — reprise vide")
            if "alternative" in l:
                alt=l["alternative"]
                champs(alt, "texte si sauf affinite", ou)
                verifier(texte(alt.get("texte")), ou+" — variante sans texte")
                _conditions(d,alt,ou)
            for variante in (l, l.get("alternative",{})):
                besoins = set(scene.get("si",[])) | set(l.get("si",[])) | set(variante.get("si",[]))
                interdits = expire | set(scene.get("sauf",[])) | set(l.get("sauf",[])) | set(variante.get("sauf",[]))
                verifier(_possibles(d, besoins) and not besoins & interdits, ou+" — combinaison impossible")
            phrase = re.sub(r"\W+"," ",l["texte"].casefold()).strip()
            if phrase in indices:
                alertes.append(f"{ou} — formulation également prononcée à {indices[phrase]}")
            indices[phrase]=ou
            if len(phrase.split()) > 25 or any(t in phrase for t in ("comme tu le sais", "ton objectif est", "tu dois maintenant")):
                alertes.append(ou+" — exposition à relire à voix haute")
    return alertes


class Conversation:
    """Le dernier événement ouvert prend la parole. La pile reprend à la première ligne inachevée."""
    def __init__(self, d=None):
        self.d = deepcopy(d) if d is not None else charger()
        self.alertes = analyser(self.d)
        self.savoirs = {nom:set(v.get("sait",[])) for nom,v in self.d["voix"].items()}
        self.faits = set()
        self.absents = set()
        self.liens = {nom:0 for nom in self.savoirs}
        self.pile = []
        self.journal = []
        self.terminees = set()
        self.historique = []

    def _active(self, scene):
        return _ok(scene,self.faits) and self.faits.isdisjoint(scene.get("expire",[]))

    def _nettoyer(self):
        valides=[]
        for etat in self.pile:
            scene = self.d["scenes"][etat["id"]]
            if not self._active(scene):
                continue
            while etat["n"] < len(scene["lignes"]):
                l=scene["lignes"][etat["n"]]
                qui=l["voix"]
                if (qui not in self.absents and self.absents.isdisjoint(l.get("presents",[]))
                        and ("repond" not in l or l["repond"] in etat["recues"])
                        and _ok(l,self.faits,self.liens[qui])
                        and self.savoirs[qui].issuperset(l.get("connait",[]))):
                    valides.append(etat)
                    break
                etat["n"]+=1
                etat["interrompue"]=False
        self.pile=valides

    def lire(self):
        if not self.pile or self.pile[-1]["pause"]:
            return None
        e=self.pile[-1]
        l=self.d["scenes"][e["id"]]["lignes"][e["n"]]
        qui=l["voix"]
        alt=l.get("alternative")
        if alt and _ok(alt,self.faits,self.liens[qui]):
            s=alt["texte"]
        elif e["interrompue"]:
            s=l.get("reprend",l["texte"])
        else:
            s=l["texte"]
        return {"voix":qui,"texte":s}

    def agir(self, action):
        champs(action,"op scene ajoute retire absents liens","action")
        op=action.get("op")
        if op=="contexte":
            champs(action,"op ajoute retire absents liens",op)
            add=groupe(action,"ajoute",self.d["faits"],op)
            rem=groupe(action,"retire",self.d["faits"],op)
            futur=(self.faits-rem)|add
            verifier(_possibles(self.d,futur) and rem.isdisjoint(add),"Contexte contradictoire")
            liens=action.get("liens",{})
            verifier(isinstance(liens,dict) and all(k in self.savoirs and type(v) is int and -3<=v<=3
                                                    for k,v in liens.items()), "Relation invalide")
            if "absents" in action:
                self.absents=groupe(action,"absents",self.savoirs,op)
            self.faits=futur
            self.liens.update(liens)
        elif op=="ouvrir":
            champs(action,"op scene",op)
            nom=action.get("scene")
            verifier(texte(nom) and nom in self.d["scenes"],"Événement inconnu")
            verifier(nom not in self.terminees and all(e["id"]!=nom for e in self.pile),
                     "Conversation déjà ouverte ou achevée")
            verifier(self._active(self.d["scenes"][nom]),"Événement indisponible")
            ancien=self.pile[-1] if self.pile else None
            self.pile.append(dict(id=nom,n=0,pause=False,interrompue=False,recues=set()))
            self._nettoyer()
            if ancien and self.pile and self.pile[-1]["id"]==nom:
                ancien["interrompue"]=True
        else:
            champs(action,"op","commande")
            verifier(op in ("couper","reprendre","entendu","passer") and self.pile, "Commande sans scène")
            e=self.pile[-1]
            verifier(e["pause"]==(op=="reprendre"),"État de pause incompatible")
            if op=="couper":
                e.update(pause=True,interrompue=True)
            elif op=="reprendre":
                e["pause"]=False
            else:
                lignes=self.d["scenes"][e["id"]]["lignes"]
                l=lignes[e["n"]]
                if op=="entendu":
                    self.journal.append(self.lire())
                    e["recues"].add(e["n"]+1)
                    for qui,mem in self.savoirs.items():
                        if qui not in self.absents:
                            mem.update(l.get("transmet",[]))
                e["n"]+=1
                e["interrompue"]=False
                if e["n"]==len(lignes):
                    self.terminees.add(e["id"])
        self._nettoyer()
        self.historique.append(deepcopy(action))
        return self.lire()

    def sauvegarder(self):
        return dict(version=self.d["version"],actions=deepcopy(self.historique))


def restaurer(journal, d=None):
    conversation=Conversation(d)
    champs(journal,"version actions","journal")
    verifier("actions" in journal and journal.get("version")==conversation.d["version"],"Version du dialogue incompatible")
    for action in liste(journal,"actions","journal"):
        conversation.agir(action)
    return conversation


def bande(evenement, contexte=None, d=None):
    c=Conversation(d)
    if contexte is not None:
        champs(contexte,"ajoute retire absents liens","contexte")
        c.agir(dict(op="contexte",**contexte))
    c.agir(dict(op="ouvrir",scene=evenement))
    while c.lire():
        c.agir(dict(op="entendu"))
    return c.journal


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", nargs="?")
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--fait",action="append",default=[])
    p.add_argument("--absent",action="append",default=[])
    p.add_argument("--journal",type=Path)
    p.add_argument("--audit",action="store_true")
    a=p.parse_args()
    try:
        profil=charger(a.source)
        if a.audit:
            resultat=dict(alertes=analyser(profil))
        elif a.journal:
            c=restaurer(charger(a.journal),profil)
            resultat=dict(entendu=c.journal,maintenant=c.lire())
        else:
            resultat=bande(a.scene,dict(ajoute=a.fait,absents=a.absent),profil)
        print(json.dumps(resultat,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(2)
