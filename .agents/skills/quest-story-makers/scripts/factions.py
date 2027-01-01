#!/usr/bin/env python3
"""Choisir les initiatives de factions sur un même état, arbitrer et rejouer leur histoire."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from chronique import Monde
from parcours import champs, objet, texte, verifier

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def lire(chemin):
    return json.loads(Path(chemin).read_text("utf-8-sig"), object_pairs_hook=objet)


def _table(t, nom):
    verifier(isinstance(t, dict) and all(texte(k) for k in t), f"Table invalide — {nom}")
    return t


def _quantites(t, nom):
    _table(t, nom)
    verifier(all(type(x) is int and x >= 0 for x in t.values()), f"Quantité invalide — {nom}")
    return t


def verifier_profil(d):
    champs(d, "jours monde factions interventions initiatives", "région")
    jours = d.get("jours")
    verifier(isinstance(jours, list) and jours and all(type(j) is int and 0 <= j <= 1000000 for j in jours)
             and jours[0] == 0 and jours == sorted(set(jours)), "Calendrier invalide")
    monde = Monde(d.get("monde"))
    camps = _table(d.get("factions"), "factions")
    verifier(camps, "Factions absentes")
    for cle, camp in camps.items():
        champs(camp, "nom projet chef reserve conseils", cle)
        verifier(texte(camp.get("nom")) and texte(camp.get("projet")), f"Décrire la faction {cle}")
        _quantites(camp.get("reserve"), cle)
        conseils = _table(camp.get("conseils"), cle)
        verifier(texte(camp.get("chef")) and camp["chef"] in conseils, f"Chef inconnu — {cle}")
        for chef, preferences in conseils.items():
            verifier(chef in monde.memoires, f"Dirigeant absent — {chef}")
            _quantites(preferences, chef)
    choix = _table(d.get("interventions"), "interventions")
    actions = _table(d.get("initiatives"), "initiatives")
    verifier(not choix.keys() & actions.keys() and choix.keys() | actions.keys() == monde.d["actions"].keys(),
             "Chaque action doit avoir exactement un auteur")
    for nom, date in choix.items():
        verifier(type(date) is int and date in jours, f"Date invalide — {nom}")
    for nom, a in actions.items():
        champs(a, "jour camp priorite cause depense recette succession", nom)
        verifier(type(a.get("jour")) is int and a["jour"] in jours, f"Jour inconnu — {nom}")
        verifier(texte(a.get("camp")) and a["camp"] in camps, f"Camp inconnu — {nom}")
        camp = camps[a["camp"]]
        for champ in ("depense", "recette"):
            verifier(_quantites(a.get(champ, {}), nom).keys() <= camp["reserve"].keys(),
                     f"Réserve inconnue — {nom}")
        if "succession" in a:
            verifier(texte(a["succession"]) and a["succession"] in camp["conseils"],
                     f"Remplaçant inconnu — {nom}")
        verifier(type(a.get("priorite")) is int and texte(a.get("cause"))
                 and all(a["cause"] in p for p in camp["conseils"].values()), f"Objectif inconnu — {nom}")
    return monde


class Region:
    """L'autorité de la campagne est la suite de décisions du joueur, y compris ses absences."""

    def __init__(self, profil):
        self.d = deepcopy(profil)
        self.monde = verifier_profil(self.d)
        self.reserves = {c: dict(f["reserve"]) for c, f in self.d["factions"].items()}
        self.chefs = {c: f["chef"] for c, f in self.d["factions"].items()}
        self.registre = []
        self.decisions = []

    @property
    def date(self):
        i = len(self.decisions)
        return self.d["jours"][i] if i < len(self.d["jours"]) else None

    def _plan(self, jour):
        propositions = []
        for nom, a in self.d["initiatives"].items():
            if a["jour"] != jour:
                continue
            camp = a["camp"]
            if not self.monde.possible(nom, self.monde.d["actions"][nom]):
                continue
            if any(self.reserves[camp][r] < q for r, q in a.get("depense", {}).items()):
                continue
            poids = self.d["factions"][camp]["conseils"][self.chefs[camp]][a["cause"]]
            propositions.append((a["priorite"] + poids, camp, nom))
        # Une initiative par camp. En cas d'égalité, identifiants stables, jamais l'ordre du JSON.
        return sorted(propositions, key=lambda x: (-x[0], x[1], x[2]))

    def avancer(self, intervention=None):
        jour = self.date
        verifier(jour is not None, "Dernière échéance déjà jouée")
        verifier(intervention is None or (texte(intervention) and self.d["interventions"].get(intervention) == jour),
                 "Intervention impossible à cette date")
        brouillon = deepcopy(self)
        brouillon._etape(jour, intervention)
        self.__dict__.update(brouillon.__dict__)

    def _etape(self, jour, intervention):
        if jour > self.monde.tour:
            self.monde.jouer("+" + str(jour - self.monde.tour))
        if intervention:
            self.monde.jouer(intervention)
        actifs = set()
        for score, camp, nom in self._plan(jour):
            if camp in actifs:
                continue
            a = self.d["initiatives"][nom]
            ligne = dict(jour=jour, camp=camp, chef=self.chefs[camp], action=nom,
                         objectif=a["cause"], score=score)
            if not self.monde.possible(nom, self.monde.d["actions"][nom]):
                self.registre.append(dict(ligne, issue="devancé"))
                continue
            self.monde.jouer(nom)
            for operation, signe in (("depense", -1), ("recette", 1)):
                for r, q in a.get(operation, {}).items():
                    self.reserves[camp][r] += signe * q
            self.chefs[camp] = a.get("succession", self.chefs[camp])
            self.registre.append(dict(ligne, issue="engagé", reserve=dict(self.reserves[camp]),
                                      direction=self.chefs[camp]))
            actifs.add(camp)
        self.decisions.append(intervention)

    def attendre(self, jusqua=None):
        if jusqua is None:
            jusqua = self.d["jours"][-1]
        verifier(type(jusqua) is int and jusqua in self.d["jours"] and jusqua >= self.monde.tour,
                 "Échéance inconnue ou dépassée")
        while self.date is not None and self.date <= jusqua:
            self.avancer()

    def bilan(self):
        etat = self.monde.bilan()
        etat.pop("disponibles")  # La liste brute inclut aussi les initiatives réservées aux factions.
        etat.update(chefs=self.chefs, reserves=self.reserves, initiatives=self.registre, prochaine=self.date)
        return deepcopy(etat)

    def sauvegarde(self):
        return dict(version=self.d["monde"]["version"], decisions=list(self.decisions))


def reprendre(profil, journal):
    champs(journal, "version decisions", "sauvegarde")
    region = Region(profil)
    verifier(journal.get("version") == region.d["monde"]["version"], "Version différente, migrer la campagne")
    verifier(isinstance(journal.get("decisions"), list) and len(journal["decisions"]) <= len(profil["jours"]),
             "Journal incomplet ou trop long")
    for action in journal["decisions"]:
        region.avancer(action)
    return region


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profil", type=Path, default=ASSETS / "factions.json")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--reprendre", type=Path)
    g.add_argument("--choix", help="Intervention au jour zéro")
    p.add_argument("--jusqua", type=int)
    p.add_argument("--sauver", type=Path)
    p.add_argument("--intervenir", action="append", default=[], metavar="JOUR=ACTION")
    args = p.parse_args()
    try:
        profil = lire(args.profil)
        r = reprendre(profil, lire(args.reprendre)) if args.reprendre else Region(profil)
        if args.choix:
            r.avancer(args.choix)
        for intervention in args.intervenir:
            jour, _, decision = intervention.partition("=")
            jour = int(jour)
            verifier(jour in profil["jours"] and (args.jusqua is None or jour <= args.jusqua),
                     "Intervention hors calendrier")
            while r.date is not None and r.date < jour:
                r.avancer()
            verifier(r.date == jour, "Échéance déjà jouée")
            r.avancer(decision)
        r.attendre(args.jusqua)
        if args.sauver:
            with args.sauver.open("x", encoding="utf-8") as f:
                json.dump(r.sauvegarde(), f, ensure_ascii=False, indent=2)
        print(json.dumps(r.bilan(), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
