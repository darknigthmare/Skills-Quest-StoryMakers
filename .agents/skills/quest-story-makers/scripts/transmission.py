#!/usr/bin/env python3
"""Préparer les besoins d'un trajet et comparer une trace du prototype aux états attendus."""
import argparse
import json
from pathlib import Path
import sys
from parcours import audit, champs, depart, liste, objet, options, texte, verifier


def lire(f):
    return json.loads(f.read_text(encoding="utf-8-sig"), object_pairs_hook=objet)


def trajet(mission, actions):
    bilan = audit(mission)
    verifier(not bilan["erreurs"], "Mission invalide — " + " / ".join(bilan["erreurs"]))
    verifier(actions and all(map(texte, actions)), "Préciser les actions du trajet")
    etat = depart(mission)
    attentes = []
    for i, ident in enumerate(actions, 1):
        possible = {a["id"]: (a, cible) for a, cible in options(mission, etat)}
        verifier(ident in possible, f"Geste {i} impossible — {etat[0]} / {ident}")
        action, suite = possible[ident]
        attentes.append(dict(de=etat[0], action=ident, geste=action["texte"],
                             scene=suite[0], faits=sorted(suite[1]),
                             autres=sorted(set(possible) - {ident})))
        etat = suite
    return attentes


def preparer(mission, fiche):
    champs(fiche, "titre actions niveau reference technique prototype objet", "fiche")
    verifier(texte(fiche.get("titre")), "Titre manquant")
    etapes = trajet(mission, liste(fiche, "actions", "fiche"))
    outils = lire(Path(__file__).resolve().parents[1] / "assets" / "outils.json")
    fiches = {}

    def joindre(nom, besoin, statut="à vérifier"):
        r = outils[nom]
        lien = "https://github.com/{depot}/blob/{revision_lue}/{entree}".format(**r)
        fiches[nom] = dict(guide_verifie=lien, statut=statut, demande=besoin)

    if "niveau" in fiche:
        verifier(texte(fiche["niveau"]), "Décrire le trajet spatial")
        joindre("level-design-master", dict(trajet=fiche["niveau"],
                salles=[mission["depart"]] + [e["scene"] for e in etapes]))
    for cle, nom, requis in (
        ("reference", "fidelity-followers", "source preserver libre"),
        ("technique", "nextgen-contextual-tech", "cible risque controle"),
        ("prototype", "gamefactory-3a", "moteur genre direction entrees boucle perimetre reussite"),
        ("objet", "img2threejs", "nom dimensions pieces controle"),
    ):
        if cle not in fiche:
            continue
        demande = fiche[cle]
        champs(demande, requis + (" image" if cle == "objet" else ""), cle)
        for k in requis.split():
            verifier(texte(demande.get(k)), f"{cle} — préciser {k}")
        if cle != "objet":
            joindre(nom, demande)
            continue
        image = demande.get("image")
        verifier(image is None or texte(image), "Référence visuelle invalide")
        moteur = fiche.get("prototype", {}).get("moteur", "").lower().replace(".", "")
        statut = ("hors périmètre Three.js" if moteur != "threejs" else
                  "image à vérifier" if image else "en attente d’une image")
        joindre(nom, demande, statut)
    verifier(fiches, "Aucun besoin de production indiqué")
    return dict(titre=fiche["titre"], etapes=etapes, outils=fiches)


def comparer(attentes, trace):
    verifier(isinstance(trace, list), "La trace doit être une liste")
    ecarts = []
    if len(trace) != len(attentes):
        ecarts.append(dict(champ="longueur", attendu=len(attentes), observe=len(trace)))
    for i, ligne in enumerate(trace, 1):
        champs(ligne, "scene action faits", f"Trace {i}")
        for cle in ("scene", "action", "faits"):
            valeur = ligne.get(cle)
            if cle == "faits":
                verifier(isinstance(valeur, list) and all(map(texte, valeur))
                         and len(set(valeur)) == len(valeur), f"Faits invalides à l’étape {i}")
                valeur = sorted(valeur)
            else:
                verifier(texte(valeur), f"Trace {i} — {cle} manquante")
            if i <= len(attentes) and valeur != attentes[i-1][cle]:
                ecarts.append(dict(etape=i, champ=cle, attendu=attentes[i-1][cle], observe=valeur))
    return ecarts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("fiche", type=Path)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    try:
        resultat = preparer(lire(args.mission), lire(args.fiche))
        if args.trace:
            resultat["ecarts"] = comparer(resultat["etapes"], lire(args.trace))
        print(json.dumps(resultat, ensure_ascii=False, indent=2))
        return int(bool(resultat.get("ecarts")))
    except (OSError, ValueError, RecursionError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
