#!/usr/bin/env python3
"""Choisir une situation et examiner un lot de missions avant production."""
import argparse
import json
import re
import sys
from pathlib import Path
from corpus import normaliser
from parcours import objet, texte, verifier

RACINE = Path(__file__).resolve().parents[1]
AXES = {
    "envie": "Décrire ce qui attire avant l’annonce du gain.",
    "singularite": "Relier le geste à un lieu, un usage ou un personnage irremplaçable.",
    "geste": "Décrire trente secondes de jeu au lieu de résumer le scénario.",
    "initiative": "Essayer le raccourci évident et la solution déjà réalisée.",
    "cause": "Identifier la cause et ce qui arrive sans intervention.",
    "temps": "Couper l’attente et les retours à vide.",
    "souvenir": "Faire vivre le meilleur moment aux commandes.",
    "trace": "Montrer ce qui change dans le monde ou sa compréhension.",
    "variation": "Comparer la mission à ses voisines sans noms propres.",
    "gain": "Relier l’issue à ce que le joueur vient de faire."
}


def catalogue():
    famille = ""
    resultat = {}
    racine = RACINE / "references"
    cahiers = [racine/"archetypes.md", *sorted(racine.glob("formes-*.md"))]
    for ligne in (l for cahier in cahiers for l in cahier.read_text(encoding="utf-8").splitlines()):
        if ligne.startswith("## "):
            famille = ligne[3:]
        if re.match(r"^\| A\d{3} \|", ligne):
            champs = [c.strip() for c in ligne.strip("|").split("|")]
            verifier(len(champs) == 7 and all(champs) and champs[0] not in resultat,
                     "Archétype vide ou en double")
            resultat[champs[0]] = dict(zip(("id", "nom", "verbe", "promesse", "variante",
                                             "risque", "cas"), champs), famille=famille)
    return dict(sorted(resultat.items()))


def choisir(verbes=(), famille=""):
    possibles = {normaliser(v) for v in verbes}
    return [v for v in catalogue().values() if normaliser(famille) in normaliser(v["famille"])
            and (not possibles or normaliser(v["verbe"]) in possibles)]


def controle(lot):
    verifier(isinstance(lot, list) and lot, "Fournir une liste non vide")
    vus, signatures, revue = set(), {}, []
    for m in lot:
        verifier(isinstance(m, dict) and texte(m.get("id")) and m["id"] not in vus,
                 "Identifiant absent ou répété")
        vus.add(m["id"])
        preuves, etapes = m.get("preuves", {}), m.get("etapes")
        verifier(isinstance(preuves, dict) and not set(preuves) - AXES.keys(), "Axe inconnu")
        verifier(isinstance(etapes, list) and etapes, "Étapes manquantes")
        manques = {k: v for k, v in AXES.items() if not texte(preuves.get(k))
                   or normaliser(preuves[k].strip()) in ("oui", "ok", "a faire", "todo", "...")}
        corrections, bloquants, gestes = [], [], []
        for i, e in enumerate(etapes, 1):
            verifier(isinstance(e, dict) and texte(e.get("verbe")), "Verbe manquant")
            v = normaliser(e["verbe"].strip())
            gestes.append(v)
            n = e.get("fois", 1)
            verifier(type(n) is int and n >= 1, "Fréquence invalide")
            prefixe = f"Étape {i} ({v})"
            if v in {"compter", "cocher", "pointer", "scanner", "inventorier", "recenser", "verifier"}:
                if not texte(e.get("deduction")):
                    corrections.append(prefixe + " — automatiser le relevé et commencer à la décision.")
            if n > 1 and not texte(e.get("evolution")):
                corrections.append(prefixe + " — fusionner les répétitions ou en varier la tactique.")
            if v in {"retourner", "rapporter", "livrer", "attendre", "escorter", "collecter"}:
                if not texte(e.get("jeu")):
                    corrections.append(prefixe + " — résoudre sur place ou faire jouer le trajet.")
            if e.get("deja_fait") == "recommencer":
                bloquants.append(prefixe + " — accepter l’état existant ou expliciter la remise à zéro.")
            if i > 1 and gestes[-2] == v and not texte(e.get("evolution")):
                corrections.append(prefixe + " — même geste consécutif sans évolution renseignée.")
        conflits = m.get("contradictions", [])
        verifier(isinstance(conflits, list) and all(texte(x) for x in conflits), "Contradictions invalides")
        bloquants.extend(conflits)
        cle = tuple(gestes)
        if cle in signatures and not texte(m.get("difference")):
            corrections.append("Même suite de gestes que " + signatures[cle] +
                               " — varier la stratégie, justifier une routine ou fusionner.")
        signatures[cle] = m["id"]
        decision = ("corriger" if bloquants else "refondre" if corrections else
                    "documenter" if manques else "essayer en jeu")
        revue.append(dict(id=m["id"], decision=decision, bloquants=bloquants,
                          a_revoir=corrections, axes_sans_preuve=manques))
    return revue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbe", action="append", default=[])
    parser.add_argument("--famille", default="")
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    try:
        if args.audit:
            data = controle(json.loads(args.audit.read_text("utf-8-sig"), object_pairs_hook=objet))
            code = int(any(m["decision"] != "essayer en jeu" for m in data))
        else:
            data = choisir(args.verbe, args.famille)
            code = int(not data)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return code
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
