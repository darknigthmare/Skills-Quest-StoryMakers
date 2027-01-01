#!/usr/bin/env python3
"""Filtrer les études de cas sans dupliquer la source Markdown."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "references/corpus.md"


def normaliser(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.casefold())
                   if not unicodedata.combining(c))


def lire(source=SOURCE):
    resultats = []
    ids = set()
    source = Path(source)
    cahiers = [source]
    if source.name == "corpus.md":
        cahiers.extend(sorted(source.parent.glob("corpus-*.md")))
    for ligne in (l for cahier in cahiers for l in cahier.read_text(encoding="utf-8").splitlines()):
        if not re.match(r"^\| M\d", ligne):
            continue
        fiche, genre, actions, analyse = [v.strip() for v in ligne.strip("|").split("|")]
        ident, jeu, liens = fiche.split(" · ", 2)
        titre = re.match(r"^\[([^]]+)\]", liens)
        urls = re.findall(r"\]\((https://[^) ]+)\)", liens)
        statut, tags = genre.split(" · ", 1)
        if (not re.fullmatch(r"M\d{2,}", ident) or ident in ids or not titre or not urls
                or not all((jeu, statut, tags, actions, analyse))):
            raise ValueError(f"Fiche incomplète ou dupliquée — {ident}")
        ids.add(ident)
        resultats.append(dict(id=ident, jeu=jeu, titre=titre[1], statut=statut,
                              tags=tags.split(", "), actions=actions, analyse=analyse, sources=urls))
    if not resultats:
        raise ValueError("Corpus vide")
    return sorted(resultats, key=lambda ligne: int(ligne["id"][1:]))


def filtrer(cas, jeu="", statut="", tags=(), ids=()):
    requis = {normaliser(tag) for tag in tags}
    voulus = {i.upper() for i in ids}
    return [c for c in cas if (not voulus or c["id"] in voulus)
            and normaliser(jeu) in normaliser(c["jeu"])
            and normaliser(statut) in normaliser(c["statut"])
            and requis.issubset({normaliser(t) for t in c["tags"]})]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jeu", default="")
    parser.add_argument("--statut", default="")
    parser.add_argument("--tag", action="append", default=[], help="Répéter pour croiser les formes")
    parser.add_argument("--id", nargs="+", default=[])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--bilan", action="store_true", help="Compter les entrées, jeux et sources du filtre")
    parser.add_argument("--tags", action="store_true", help="Lister les formes disponibles")
    args = parser.parse_args()
    cas = lire()
    if args.tags:
        print(", ".join(sorted({t for c in cas for t in c["tags"]})))
        return 0
    inconnus = {i.upper() for i in args.id} - {c["id"] for c in cas}
    if inconnus:
        parser.error(f"Cas inconnus {sorted(inconnus)}")
    choix = filtrer(cas, args.jeu, args.statut, args.tag, args.id)
    if args.bilan:
        print(json.dumps({"cas": len(choix), "jeux": len({c["jeu"] for c in choix}),
                          "sources": len({u for c in choix for u in c["sources"]}),
                          "fedex": len(filtrer(choix, tags=["fedex"]))}, ensure_ascii=False))
    elif args.json:
        print(json.dumps(choix, ensure_ascii=False, indent=2))
    else:
        print(f"{len(choix)} cas dans {len({c['jeu'] for c in choix})} jeux")
        for c in choix:
            print("\n{id} · {jeu} · {titre} ({statut})\n{actions}\n{analyse}".format(**c))
            print("  ".join(c["sources"]))
    return 0 if choix else 1


if __name__ == "__main__":
    raise SystemExit(main())
