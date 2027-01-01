#!/usr/bin/env python3
"""Chercher des parcours témoins sous douze ensembles de contraintes explicites."""
import argparse
import heapq
import itertools
import json
import sys
from pathlib import Path
from parcours import audit, depart, objet, options, texte, verifier

# nom, gestes refusés, gestes à rencontrer, coût supplémentaire par marqueur
PROFILS = [
    ("pressé", [], [], {}),
    ("explorateur", [], ["secret"], {}),
    ("agressif", [], ["combat"], {}),
    ("pacifiste", ["combat", "tuer"], [], {}),
    ("infiltration", ["alarme", "combat"], ["discret"], {}),
    ("collectionneur", [], ["butin", "secret"], {}),
    ("sans dialogue", ["parole"], [], {}),
    ("solution connue", ["tutoriel"], ["anticipation"], {}),
    ("contournement", [], ["hors_ordre"], {}),
    ("coopératif", [], ["coordination"], {}),
    ("débutant", ["expert"], [], {"risque": 60, "precision": 40}),
    ("expérimenté", [], ["expert"], {})
]
MARQUES = {t for _, refus, requis, surcout in PROFILS for t in refus + requis + list(surcout)}


def valider_annotations(mission, meta):
    verifier(isinstance(meta, dict) and set(meta) == {"actions", "fins"}, "Annotations attendues")
    fins = meta["fins"]
    verifier(isinstance(fins, list) and fins and all(texte(n) and mission["scenes"].get(n, {}).get("fin")
             for n in fins), "Préciser les fins recherchées")
    toutes = {nom + "/" + a["id"] for nom, s in mission["scenes"].items() for a in s.get("actions", [])}
    verifier(all("/" not in nom for nom in mission["scenes"]) and
             all("/" not in a["id"] for s in mission["scenes"].values() for a in s.get("actions", [])),
             "Le séparateur / est réservé aux clés des annotations")
    ann = meta["actions"]
    verifier(isinstance(ann, dict) and set(ann) == toutes, "Annotations incomplètes ou actions inconnues")
    for cle, item in ann.items():
        verifier(isinstance(item, dict) and set(item) == {"secondes", "tags"}, f"{cle} à documenter")
        verifier(type(item["secondes"]) is int and item["secondes"] > 0, f"{cle} durée invalide")
        tags = item["tags"]
        verifier(isinstance(tags, list) and all(texte(t) and t in MARQUES for t in tags),
                 f"{cle} marqueur inconnu")


def chercher(mission, meta, profil, limite=50000):
    nom, refuse, cible, malus = profil
    initial = (depart(mission), frozenset(cible))
    tas = [(0, 0, initial)]
    meilleur, avant = {initial: 0}, {}
    ordre = itertools.count(1)
    filtres = set()
    while tas:
        cout, _, courant = heapq.heappop(tas)
        if cout != meilleur[courant]:
            continue
        etat, restants = courant
        if etat[0] in meta["fins"] and not restants:
            chemin = []
            while courant != initial:
                courant, cle = avant[courant]
                chemin.append(cle)
            chemin.reverse()
            duree = sum(meta["actions"][c]["secondes"] for c in chemin)
            return dict(profil=nom, resultat="parcours trouvé", fin=etat[0], secondes=duree,
                        chemin=chemin, faits=sorted(etat[1]))
        for action, suite in options(mission, etat):
            cle = etat[0] + "/" + action["id"]
            item = meta["actions"][cle]
            tags = set(item["tags"])
            if tags.intersection(refuse):
                filtres.add(cle)
                continue
            noeud = (suite, restants.difference(tags))
            score = cout + item["secondes"] + sum(malus.get(t, 0) for t in tags)
            if noeud not in meilleur or score < meilleur[noeud]:
                if noeud not in meilleur and len(meilleur) >= limite:
                    raise ValueError(f"{nom} — exploration incomplète à {limite} états")
                meilleur[noeud] = score
                avant[noeud] = (courant, cle)
                heapq.heappush(tas, (score, next(ordre), noeud))
    return dict(profil=nom, resultat="aucun parcours compatible", requis=cible,
                interdits=refuse, actions_filtrees=sorted(filtres))


def simuler(mission, meta):
    rapport = audit(mission)
    verifier(not rapport["erreurs"], "Réparer le graphe avant la simulation. " + str(rapport["erreurs"][:2]))
    valider_annotations(mission, meta)
    sorties = []
    for p in PROFILS:
        resultat = chercher(mission, meta, p)
        variantes = {}
        for fin in meta["fins"]:
            if resultat.get("fin") == fin:
                variantes[fin] = dict(resultat)
            elif "fin" in resultat:
                variantes[fin] = chercher(mission, dict(meta, fins=[fin]), p)
            else:
                variantes[fin] = dict(resultat)
        resultat["par_issue"] = variantes
        resultat["issues_absentes"] = [f for f, v in variantes.items() if "fin" not in v]
        sorties.append(resultat)
    return sorties


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("--fin", help="Restreindre le test à une issue particulière")
    parser.add_argument("--exiger", action="append", choices=[p[0] for p in PROFILS], default=[])
    args = parser.parse_args()
    try:
        m, ann = [json.loads(p.read_text("utf-8-sig"), object_pairs_hook=objet)
                  for p in (args.mission, args.annotations)]
        if args.fin:
            verifier(isinstance(ann, dict) and args.fin in ann.get("fins", []), "Fin inconnue")
            ann["fins"] = [args.fin]
        resultats = simuler(m, ann)
        print(json.dumps(resultats, ensure_ascii=False, indent=2))
        return int(any(p["profil"] in args.exiger and "fin" not in p for p in resultats))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
