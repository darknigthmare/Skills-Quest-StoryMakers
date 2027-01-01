#!/usr/bin/env python3
"""Rejouer les décisions, faire avancer le monde et garder les témoins distincts."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from parcours import active, champs, liste, objet, texte, verifier


def valider(d):
    champs(d, "version faits acquis habitants actions evenements", "monde")
    verifier(texte(d.get("version")), "Version manquante")
    faits = liste(d, "faits", "monde")
    verifier(faits and all(map(texte, faits)) and len(set(faits)) == len(faits), "Faits invalides")
    noms = set(faits)
    habitants = d.get("habitants")
    verifier(isinstance(habitants, dict) and habitants and all(map(texte, habitants)), "Habitants absents")

    def selection(elements):
        verifier(isinstance(elements, list) and all(texte(x) and x in noms for x in elements),
                 f"Faits inconnus — {elements}")
        return set(elements)

    def savoir(table):
        verifier(isinstance(table, dict), "Registre de mémoire invalide")
        for nom, conditions in table.items():
            verifier(nom in habitants, f"Témoin inconnu — {nom}")
            selection(conditions)

    init = selection(liste(d, "acquis", "monde"))
    for nom, p in habitants.items():
        champs(p, "motif crainte limite faction sait confiance", nom)
        verifier(all(texte(p.get(k)) for k in ("motif", "crainte", "limite", "faction")), nom)
        verifier(selection(p.get("sait", [])) <= init, f"{nom} sait un fait initial non établi")
        verifier(type(p.get("confiance", 0)) is int, "Confiance invalide")

    ids = set()
    for type_ in ("actions", "evenements"):
        table = d.get(type_)
        verifier(isinstance(table, dict), "Table attendue — " + type_)
        for ident, r in table.items():
            verifier(texte(ident) and ident not in ids and not ident.startswith("+"), "Identifiant invalide")
            ids.add(ident)
            champs(r, "texte si sauf sait ajoute retire temoins transmet liens minimum maximum" +
                   (" delai" if type_ == "evenements" else ""), ident)
            verifier(texte(r.get("texte")), "Texte absent — " + ident)
            for gauche, droite in (("si", "sauf"), ("ajoute", "retire")):
                verifier(not selection(r.get(gauche, [])) & selection(r.get(droite, [])), ident)
            savoir(r.get("sait", {}))
            savoir(r.get("temoins", {}))
            for lien in liste(r, "transmet", ident):
                verifier(isinstance(lien, list) and len(lien) == 3 and all(map(texte, lien))
                         and lien[0] in habitants and lien[1] in habitants and lien[2] in noms,
                         f"Transmission invalide — {ident}")
            for cle in ("liens", "minimum", "maximum"):
                liens = r.get(cle, {})
                verifier(isinstance(liens, dict) and all(n in habitants and type(x) is int
                         for n, x in liens.items()), "Relation invalide")
            for n, val in r.get("minimum", {}).items():
                verifier(r.get("maximum", {}).get(n, val) >= val, "Seuils de relation inversés")
            if type_ == "evenements":
                verifier(type(r.get("delai")) is int and r["delai"] >= 0, "Délai invalide")


class Monde:
    def __init__(self, d):
        valider(d)
        self.d = d
        self.tour = 0
        self.faits = set(d.get("acquis", []))
        self.memoires = {n: {f: ["départ"] for f in p.get("sait", [])}
                         for n, p in d["habitants"].items()}
        self.confiance = {n: p.get("confiance", 0) for n, p in d["habitants"].items()}
        self.faits_joues = set()
        self.attente = {}
        self.trace = []
        self.commandes = []
        self.actualiser()

    def possible(self, ident, r):
        return (ident not in self.faits_joues and active(r, self.faits)
                and all(self.confiance[n] >= val for n, val in r.get("minimum", {}).items())
                and all(self.confiance[n] <= val for n, val in r.get("maximum", {}).items())
                and all(set(fs) <= self.memoires[n].keys() for n, fs in r.get("sait", {}).items())
                and all(f in self.memoires[a] for a, b, f in r.get("transmet", [])))

    def appliquer(self, ident, r):
        apres = (self.faits - set(r.get("retire", []))) | set(r.get("ajoute", []))
        for nom, constats in r.get("temoins", {}).items():
            verifier(set(constats) <= apres, f"{nom} ne peut constater ces faits dans {ident}")
        self.faits = apres
        for nom, constats in r.get("temoins", {}).items():
            for f in constats:
                self.memoires[nom].setdefault(f, []).append(f"vu à {self.tour} — {ident}")
        for a, b, f in r.get("transmet", []):
            self.memoires[b].setdefault(f, []).append(f"rapporté par {a} à {self.tour} — {ident}")
        for n, valeur in r.get("liens", {}).items():
            self.confiance[n] += valeur
        self.faits_joues.add(ident)
        self.trace.append({"tour": self.tour, "id": ident, "texte": r["texte"]})

    def actualiser(self):
        # Départager deux faits simultanés par l'ordre d'écriture. Réévaluer après chaque effet.
        while True:
            suivant = None
            for ident, r in self.d["evenements"].items():
                if not self.possible(ident, r):
                    self.attente.pop(ident, None)
                elif self.attente.setdefault(ident, self.tour + r["delai"]) <= self.tour and suivant is None:
                    suivant = ident
            if suivant is None:
                break
            self.appliquer(suivant, self.d["evenements"][suivant])

    def jouer(self, commande):
        verifier(texte(commande), "Commande vide")
        if commande.startswith("+"):
            verifier(commande[1:].isascii() and commande[1:].isdigit(), "Avance invalide")
            duree = int(commande[1:])
            verifier(0 < duree <= 1000000, "Avance invalide")
            fin = self.tour + duree
            while self.tour < fin:
                self.tour = min([fin, *self.attente.values()])
                self.actualiser()
        else:
            r = self.d["actions"].get(commande)
            verifier(r and self.possible(commande, r), f"Action indisponible — {commande}")
            self.appliquer(commande, r)
            self.actualiser()
        self.commandes.append(commande)

    def bilan(self):
        return deepcopy({"tour": self.tour, "faits": sorted(self.faits), "memoires": self.memoires,
                         "confiance": self.confiance, "trace": self.trace, "attente": self.attente,
                         "disponibles": [n for n, r in self.d["actions"].items() if self.possible(n, r)]})

    def opportunites(self, contrats, verbes=None):
        """Recalculer les offres disponibles à partir de la situation, sans les valider."""
        verifier(isinstance(contrats, dict), "Table d’opportunités attendue")
        retenus, ecartes = [], {}
        for ident, proposition in contrats.items():
            champs(proposition, "titre origine acteur verbe accroche alternative", ident)
            verifier(ident in self.d["actions"] and all(texte(proposition.get(k)) for k in
                     ("titre", "origine", "acteur", "verbe", "accroche", "alternative")), ident)
            acteur = proposition["acteur"]
            origine = proposition["origine"]
            verifier(acteur in self.memoires and origine in self.d["faits"], "Personne ou fait inconnu")
            if ident in self.faits_joues or origine not in self.faits:
                ecartes[ident] = "besoin absent ou résolu"
            elif origine not in self.memoires[acteur]:
                ecartes[ident] = "personnage non informé"
            elif not self.possible(ident, self.d["actions"][ident]):
                ecartes[ident] = "occasion expirée ou condition absente"
            elif verbes is not None and proposition["verbe"] not in verbes:
                ecartes[ident] = "verbe indisponible"
            else:
                retenus.append(dict(proposition, id=ident, tour=self.tour,
                                     motif=self.d["habitants"][acteur]["motif"]))
        return {"offres": retenus, "ecartees": ecartes}

    def sauvegarde(self):
        return {"version": self.d["version"], "commandes": list(self.commandes)}


def reprendre(d, journal):
    champs(journal, "version commandes", "journal")
    verifier(journal.get("version") == d.get("version"), "Version différente, migrer le journal")
    verifier("commandes" in journal, "Journal incomplet")
    m = Monde(d)
    for c in liste(journal, "commandes", "journal"):
        m.jouer(c)
    return m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("monde", type=Path)
    parser.add_argument("commandes", nargs="*")
    parser.add_argument("--offres", type=Path)
    parser.add_argument("--verbe", action="append")
    parser.add_argument("--reprendre", type=Path)
    parser.add_argument("--sauver", type=Path)
    args = parser.parse_args()
    try:
        def lire(f):
            return json.loads(f.read_text("utf-8-sig"), object_pairs_hook=objet)
        d = lire(args.monde)
        m = reprendre(d, lire(args.reprendre)) if args.reprendre else Monde(d)
        for c in args.commandes:
            m.jouer(c)
        if args.sauver:
            with args.sauver.open("x", encoding="utf-8") as f:
                json.dump(m.sauvegarde(), f, ensure_ascii=False, indent=2)
        resultat = m.opportunites(lire(args.offres), args.verbe) if args.offres else m.bilan()
        print(json.dumps(resultat, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
