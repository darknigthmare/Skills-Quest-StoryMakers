#!/usr/bin/env python3
"""Distinguer ce qui est arrivé, ce qui se raconte et les gestes ouverts à la prochaine partie."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from factions import ASSETS, Region, lire, reprendre
from parcours import audit, champs, depart, liste, options, texte, valider, verifier


def _valider(region, d):
    champs(d, "recompenses temoignages suite", "héritage")
    recompenses = d.get("recompenses")
    verifier(isinstance(recompenses, dict) and recompenses, "Récompenses manquantes")
    suite = d.get("suite")
    verifier(isinstance(suite, dict), "Mission de reprise absente")
    valider(suite)
    verifier(not audit(_ouvrir(suite, set(recompenses)))["erreurs"], "Catalogue des gains incohérent")
    verifier(not audit(_ouvrir(suite, set(), set(recompenses)))["erreurs"],
             "La mission de reprise doit rester jouable sans gain")
    verifier(not set(suite.get("acquis", [])) & recompenses.keys(), "Avantage fourni au départ")
    monde = region.monde
    sources = {**monde.d["actions"], **monde.d["evenements"]}
    for nom, gain in recompenses.items():
        champs(gain, "gain capacite preuve ouvre origine", nom)
        verifier(all(texte(gain.get(k)) for k in ("gain", "capacite", "preuve", "ouvre", "origine")),
                 f"Décrire la récompense {nom}")
        verifier(nom in suite["faits"] and gain["preuve"] in sources
                 and nom in sources[gain["preuve"]].get("ajoute", []), f"Attribution impossible — {nom}")
        verifier(not any(nom in a.get("ajoute", []) for s in suite["scenes"].values()
                         for a in s.get("actions", [])), f"Récompense réattribuée par la mission — {nom}")
    for t in liste(d, "temoignages", "héritage"):
        mots = "auteur fait theme lecture texte mode"
        champs(t, mots + " jour", "témoignage")
        verifier(all(texte(t.get(k)) for k in mots.split()) and t["auteur"] in monde.memoires
                 and t["fait"] in monde.d["faits"] and type(t.get("jour")) is int
                 and t["jour"] in region.d["jours"], "Témoignage invalide")


def _ouvrir(suite, acquis, pouvoirs=None):
    mission = deepcopy(suite)
    mission["acquis"] = sorted(set(mission.get("acquis", [])) | acquis)
    # Retirer uniquement les routes explicitement verrouillées par des gains non possédés.
    # L'audit complet, tous gains réunis, garde la responsabilité de repérer les scènes orphelines.
    if pouvoirs is not None:
        interdits = pouvoirs - acquis
        conservees, file = set(), [mission["depart"]]
        while file:
            cle = file.pop()
            if cle in conservees:
                continue
            conservees.add(cle)
            scene = mission["scenes"][cle]
            if not scene.get("fin"):
                scene["actions"] = [a for a in scene["actions"] if interdits.isdisjoint(a.get("si", []))]
                file.extend(a["vers"] for a in scene["actions"])
        mission["scenes"] = {k: v for k, v in mission["scenes"].items() if k in conservees}
        mission["regles"] = [r for r in mission.get("regles", []) if "scene" not in r or r["scene"] in conservees]
    return mission


def _choix(mission):
    return {a["id"]: a["texte"] for a, _ in options(mission, depart(mission))}


def recompenses(region, d):
    """Réduire les événements rejoués à un ensemble. Un rechargement ne paie jamais deux fois."""
    _valider(region, d)
    passe = {evt["id"] for evt in region.monde.trace}
    acquis = {k for k, g in d["recompenses"].items() if k in region.monde.faits and g["preuve"] in passe}
    suite = _ouvrir(d["suite"], acquis, set(d["recompenses"]))
    bilan = audit(suite)
    verifier(not bilan["erreurs"], f"Récompense bloquante — {bilan['erreurs']}")
    gestes = _choix(suite)
    gains = []
    for k in d["recompenses"]:
        if k not in acquis:
            continue
        gain = d["recompenses"][k]
        sans = _ouvrir(d["suite"], acquis - {k})
        verifier(gain["ouvre"] in gestes and gain["ouvre"] not in _choix(sans),
                 f"Aucune commande propre à la récompense — {k}")
        gains.append(dict(pouvoir=k, **gain))
    return gains, suite


def expedition(suite, actions):
    """Appliquer les mêmes préconditions que le simulateur de missions."""
    verifier(isinstance(actions, list) and all(texte(k) for k in actions), "Liste d’actions attendue")
    etat = depart(suite)
    for k in actions:
        possibles = {a["id"]: cible for a, cible in options(suite, etat)}
        verifier(k in possibles, f"Action indisponible — {k} à {etat[0]}")
        etat = possibles[k]
    lieu, faits = etat
    return dict(lieu=lieu, faits=sorted(faits), texte=suite["scenes"][lieu]["texte"],
                fin=bool(suite["scenes"][lieu].get("fin")),
                possibles=[a["id"] for a, _ in options(suite, etat)])


def archive(region, d):
    gains, suite = recompenses(region, d)
    themes, voix = {}, []
    # Reconstituer la mémoire à la date exacte de chaque récit. Un savoir acquis plus tard ne suffit pas.
    journal = region.sauvegarde()
    temoin = Region(region.d)
    for decision in journal["decisions"]:
        jour = temoin.date
        temoin.avancer(decision)
        for t in d["temoignages"]:
            if t["jour"] != jour:
                continue
            sources = temoin.monde.memoires[t["auteur"]].get(t["fait"])
            if sources:
                voix.append(dict(t, sources=list(sources)))
                themes.setdefault(t["theme"], set()).add(t["lecture"])
    return dict(chronologie=deepcopy(region.monde.trace), temoignages=voix,
                divergences={k: sorted(v) for k, v in themes.items() if len(v) > 1},
                gains=gains, commandes=_choix(suite), journal=journal)


def saison(choix, publier=False):
    """Commencer après le sauvetage. None laisse l'accumulateur sans décision."""
    verifier(choix in ("serres", "quais", None) and type(publier) is bool, "Destination ou publication invalide")
    region = Region(lire(ASSETS / "factions.json"))
    region.avancer(choix)
    region.attendre(1)
    region.avancer("publier" if publier else None)
    region.attendre()
    return region


def epilogue(choix, publier=False):
    """Vue légère pour un lecteur. Le premier pouvoir est celui du lendemain du sauvetage."""
    fiche = archive(saison(choix, publier), lire(ASSETS / "heritage.json"))
    premier = next((g for g in fiche["gains"] if g["pouvoir"] in ("degivrage", "voie_service")), None)
    dates = {0: "Au débarquement", 1: "Le lendemain", 7: "Une semaine après", 30: "Un mois après",
             365: "Un an après", 1825: "Cinq ans après"}
    moments = [e for e in fiche["chronologie"] if e["tour"] in (7, 365, 1825)]
    return dict(gain=premier["gain"] if premier else "Aucun équipement",
                capacite=premier["capacite"] if premier else "Le levier manuel reste accessible.",
                pouvoir=premier["pouvoir"] if premier else None,
                histoire=[dates[e["tour"]] + " · " + e["texte"] for e in moments],
                recits=[t["auteur"] + " · " + t["texte"] for t in fiche["temoignages"]])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--choix", choices=["serres", "quais", "absence"])
    source.add_argument("--reprendre", type=Path)
    p.add_argument("--publier", action="store_true", help="Afficher le registre dans la fiction au septième jour")
    p.add_argument("--faire", nargs="+", help="Jouer une suite d’actions de la seconde expédition")
    p.add_argument("--bref", action="store_true")
    args = p.parse_args()
    try:
        if args.reprendre and (args.publier or args.bref):
            p.error("Utiliser --reprendre seul ou avec --faire")
        if args.bref and args.faire:
            p.error("Le résumé ne joue pas la seconde expédition")
        choix = None if args.choix == "absence" else args.choix
        if args.bref:
            rapport = epilogue(choix, args.publier)
        else:
            d = lire(ASSETS / "heritage.json")
            r = (reprendre(lire(ASSETS / "factions.json"), lire(args.reprendre)) if args.reprendre
                 else saison(choix, args.publier))
            rapport = archive(r, d)
            if args.faire:
                rapport["expedition"] = expedition(recompenses(r, d)[1], args.faire)
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
