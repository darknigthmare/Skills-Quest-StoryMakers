#!/usr/bin/env python3
"""Lire une ressource publique à une révision unique. Aucune exécution ni écriture."""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request

REPO = "darknigthmare/Skills-Quest-StoryMakers"
HEAD = "https://api.github.com/repos/" + REPO + "/commits/main"
RAW = "https://raw.githubusercontent.com/" + REPO + "/"
BASE = ".agents/skills/quest-story-makers/"
MAX = 1024 * 1024


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Redirection inattendue, vérifier la source centrale.")


def lire(url):
    client = urllib.request.build_opener(Direct)
    req = urllib.request.Request(url, headers={"User-Agent": "QuestStoryMakers/1",
                                               "Cache-Control": "no-cache"})
    with client.open(req, timeout=15) as reponse:
        data = reponse.read(MAX + 1)
    if not data or len(data) > MAX:
        raise ValueError("Réponse vide ou trop volumineuse.")
    return data.decode("utf-8-sig")


def resoudre(chemin="SKILL.md", rev=None, get=lire):
    if not re.fullmatch(r"SKILL\.md|(?:references|assets|scripts)/[A-Za-z0-9_-]+\.(?:md|json|py)", chemin):
        raise ValueError("Ressource hors du dossier autorisé.")
    if rev is None:
        info = json.loads(get(HEAD))
        rev = info.get("sha") if isinstance(info, dict) else None
    if not isinstance(rev, str) or not re.fullmatch(r"[a-f0-9]{40}", rev):
        raise ValueError("Révision centrale invalide.")
    contenu = get(RAW + rev + "/" + BASE + chemin)
    if not contenu.strip() or contenu.lstrip().startswith("<"):
        raise ValueError("Ressource absente ou page HTML inattendue.")
    if chemin == "SKILL.md" and not re.match(r"^---\r?\nname: quest-story-makers\r?\n", contenu):
        raise ValueError("Le guide reçu ne correspond pas au skill.")
    return rev, contenu


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chemin", nargs="?", default="SKILL.md")
    parser.add_argument("--rev", help="Révision complète de la tâche en cours")
    args = parser.parse_args()
    try:
        rev, contenu = resoudre(args.chemin, args.rev)
        print(f"{REPO}@{rev}", file=sys.stderr)
        print(contenu, end="")
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print(f"Lecture centrale impossible — {exc}. Essayer le connecteur GitHub ou le mode hors ligne.",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
