#!/usr/bin/env python3
"""Poser une fois le relais dans les dossiers des agents. Ne remplace aucun skill."""
import argparse
import sys
from pathlib import Path

NOM = "quest-story-makers"
SOURCE = Path(__file__).resolve().parent / "distribution" / NOM
AGENTS = {"codex": ".agents", "claude": ".claude"}
FICHIERS = ("SKILL.md", "resolve.py")


def preparer(racine, agent="both"):
    racine = Path(racine).resolve(strict=True)
    if not racine.is_dir():
        raise ValueError("La destination doit être un dossier existant.")
    payload = {nom: (SOURCE / nom).read_bytes() for nom in FICHIERS}
    plan = []
    for nom, dossier in AGENTS.items():
        if agent not in (nom, "both"):
            continue
        cible = racine / dossier / "skills" / NOM
        if cible.resolve() != cible or any(p.is_symlink() for p in (cible, cible.parent, cible.parent.parent)):
            raise ValueError(f"Lien local à vérifier avant toute installation — {cible}")
        if cible.exists():
            if (not cible.is_dir() or {p.name for p in cible.iterdir()} != set(payload)
                    or any((cible / f).is_symlink() or not (cible / f).is_file()
                           or (cible / f).read_bytes().replace(b"\r\n", b"\n") != b.replace(b"\r\n", b"\n")
                           for f, b in payload.items())):
                raise ValueError(f"Installation différente, conservée intacte — {cible}")
            plan.append((cible, {}))
        else:
            plan.append((cible, payload))
    return plan


def installer(racine, agent="both", simulation=False):
    plan = preparer(racine, agent)
    for cible, fichiers in plan:
        if not fichiers:
            print(f"Déjà relié — {cible}")
            continue
        if simulation:
            print(f"À relier — {cible}")
            continue
        cible.mkdir(parents=True, exist_ok=False)
        for nom, octets in fichiers.items():
            with (cible / nom).open("xb") as fichier:
                fichier.write(octets)
        print(f"Relais installé — {cible}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projet", nargs="?", type=Path)
    parser.add_argument("--user", action="store_true", help="Une seule installation pour ce compte local")
    parser.add_argument("--agent", choices=["codex", "claude", "both"], default="both")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.user == (args.projet is not None):
        parser.error("Indiquer soit --user, soit le chemin du projet.")
    try:
        installer(Path.home() if args.user else args.projet, args.agent, args.dry_run)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
