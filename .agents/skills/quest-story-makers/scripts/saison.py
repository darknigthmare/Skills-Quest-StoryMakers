#!/usr/bin/env python3
"""Relier les chemins de test d'une mission aux suites automatiques de la campagne."""
import argparse
import json
from pathlib import Path
import sys
from parcours import objet, champs, texte, verifier, depart, options, chemin as trace
from chronique import Monde, reprendre
from profils import simuler


def etats_finaux(mission, fins):
    """Un témoin par état final distinct, y compris les routes non optimales."""
    from collections import deque
    initial = depart(mission)
    parents, q = {initial: None}, deque([initial])
    while q:
        etat = q.popleft()
        if etat[0] in fins:
            fin, faits = etat
            yield {"profil":  "état · " + ",".join(sorted(faits)),
                   "par_issue": {fin: {"fin": fin, "faits": faits, "chemin": trace(parents, etat)}}}
            continue
        for action, suite in options(mission, etat):
            if suite not in parents:
                verifier(len(parents) < 25000, "Exploration des issues interrompue")
                parents[suite] = (etat, etat[0] + "/" + action["id"])
                q.append(suite)


def simuler_saison(mission, annotations, monde, contrat, toutes=False):
    champs(contrat, "faits fins horizons attendus transmission", "saison")
    for k in ("faits", "fins", "attendus"):
        verifier(isinstance(contrat.get(k), dict), f"Table absente — {k}")
    temps = contrat.get("horizons")
    verifier(isinstance(temps, list) and temps and all(type(t) is int and 0 <= t <= 1000000 for t in temps)
             and sorted(set(temps)) == temps, "Horizons croissants attendus")
    parcours = simuler(mission, annotations)
    if toutes:
        parcours.extend(etats_finaux(mission, annotations["fins"]))
    Monde(monde)
    verifier(set(contrat["faits"]) <= set(mission.get("faits", [])), "Fait source inconnu")
    verifier(set(contrat["attendus"]) == set(contrat["fins"]) == set(annotations["fins"]),
             "Déclarer toutes les issues testées et leurs conséquences attendues")
    for action in [*contrat["faits"].values(), *contrat["fins"].values()]:
        verifier(texte(action) and action in monde["actions"], "Action de campagne absente")
    for liste in contrat["attendus"].values():
        verifier(isinstance(liste, list) and all(texte(f) and f in monde["faits"] for f in liste),
                 "Effet attendu inconnu")
    copie_faits = contrat.get("transmission", {})
    verifier(isinstance(copie_faits, dict) and set(copie_faits) <= set(contrat["faits"]) and
             all(texte(f) and f in monde["faits"] for f in copie_faits.values()),
             "Correspondance de faits invalide")
    rapport = []
    for p in parcours:
        for fin, chemin in p["par_issue"].items():
            ligne = {"profil": p["profil"], "fin": fin}
            rapport.append(ligne)
            if "fin" not in chemin:
                ligne["etat"] = "inaccessible"
                continue
            bascule = [a for f, a in contrat["faits"].items() if f in chemin["faits"]]
            bascule.append(contrat["fins"][fin])
            m, suite = Monde(monde), []
            for commande in bascule:
                m.jouer(commande)
            for source, cible in copie_faits.items():
                verifier((source in chemin["faits"]) == (cible in m.faits),
                         f"Fait non conservé — {source} vers {cible}")
            for t in temps:
                if t != m.tour:
                    m.jouer("+" + str(t - m.tour))
                sauvegarde = json.loads(json.dumps(m.sauvegarde()))
                copie = reprendre(monde, sauvegarde)
                verifier(copie.bilan() == m.bilan(), f"Reprise divergente après {fin} au tour {t}")
                suite.append({"tour": t, "faits": sorted(m.faits), "options": m.bilan()["disponibles"]})
            manque = sorted(set(contrat["attendus"][fin]) - m.faits)
            ligne.update(etat="écart" if manque else "conforme", commandes=bascule,
                         chemin=chemin["chemin"], horizons=suite, absents=manque)
    return rapport


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for nom in ("mission", "annotations", "monde", "contrat"):
        parser.add_argument(nom, type=Path)
    parser.add_argument("--toutes", action="store_true", help="Ajouter chaque état final accessible")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        lignes = simuler_saison(*(json.loads(f.read_text("utf-8-sig"), object_pairs_hook=objet)
                                  for f in (args.mission, args.annotations, args.monde, args.contrat)), toutes=args.toutes)
        if args.json:
            print(json.dumps(lignes, ensure_ascii=False, indent=2))
        else:
            for r in lignes:
                print(r["profil"], r["fin"], r["etat"], ", ".join(r.get("absents", [])), sep=" · ")
        return int(any(r["etat"] != "conforme" for r in lignes))
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
