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


def nouveaux(cahier, ids):
    """Les cahiers V3 partagent la source et la leçon à l'échelle d'un groupe."""
    jeu = statut = lecture = url = None
    tags = []
    for ligne in cahier.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("## "):
            titre = re.fullmatch(r"## \[([^]]+)\]\((https://[^\s)]+)\)",ligne)
            if not titre:
                raise ValueError(f"Titre ou source invalide — {ligne}")
            jeu,url = titre.groups()
            statut = lecture = None
            tags = []
        elif ligne.startswith("Série · "):
            _,statut,formes = ligne.split(" · ",2)
            tags = formes.split(", ")
        elif ligne.startswith("Lecture · "):
            lecture = ligne.partition(" · ")[2]
        elif ligne.startswith("| M"):
            ident,titre,actions,details = [v.strip() for v in ligne.strip("|").split("|")]
            if (not re.fullmatch(r"M\d+",ident) or ident in ids or not all(
                    [jeu,url,statut,lecture,titre,actions,details,tags]) or not all(tags)):
                raise ValueError(f"Groupe ou ligne invalide — {cahier.name} · {ident}")
            ids.add(ident)
            precisions = [] if details=="—" else details.split(", ")
            yield dict(id=ident,jeu=jeu,titre=titre,actions=actions,analyse=lecture,
                       statut=statut,tags=tags+precisions,sources=[url],groupe=True)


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
    if source.name=="corpus.md":
        for cahier in sorted(source.parent.glob("cahier-*.md")):
            resultats.extend(nouveaux(cahier,ids))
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
    parser.add_argument("--critiques",action="store_true",help="Lire le recueil de diagnostics et variantes")
    args = parser.parse_args()
    if args.critiques:
        critiques=json.loads((SOURCE.parents[1]/"assets/critiques.json").read_text("utf-8"))
        lignes=[r for r in critiques if normaliser(args.jeu) in normaliser(r["jeu"])]
        if args.json:
            print(json.dumps(lignes,ensure_ascii=False,indent=2))
        else:
            for r in lignes:
                print("{id} · {jeu} · {titre}\n{risque}\n{lecture}\n{correction}\n{essai}\n{source}\n".format(**r))
        return 0 if lignes else 1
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
            if c.get("groupe"):
                print("Lecture commune au groupe · thèmes et statut indicatifs")
            print("\n{id} · {jeu} · {titre} ({statut})\n{actions}\n{analyse}".format(**c))
            print("  ".join(c["sources"]))
    return 0 if choix else 1


if __name__ == "__main__":
    raise SystemExit(main())
