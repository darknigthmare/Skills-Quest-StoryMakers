#!/usr/bin/env python3
"""Reconnaître les contraintes d'un projet en gardant la provenance des observations."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from depot import contenu, inventaire, lire_json
from parcours import champs, texte, verifier
from direction import mots

LISTES = ("roles", "verbes", "lieux", "registres", "interdits")
# Un indice de vocabulaire n'autorise jamais, seul, une commande ou une loi du monde.
LEXIQUE = {
    "cadre": ("fantastique", "station orbitale", "colonie", "funiculaire", "apocalypse",
              "cabine", "royaume", "avalanche", "planet", "medieval", "zombie"),
    "culture": ("rite", "rituel", "honneur", "culte", "religion", "faction", "clan",
                "tribu", "alliance", "tradition", "syndicat", "guilde"),
    "population": ("espèce", "population", "survivants", "habitants", "androïde", "elfe",
                   "animaux", "créature", "travailleurs", "citoyens"),
    "ethique": ("violence", "pacifiste", "sacrifice", "vengeance", "sauvetage", "loyauté",
                "entraide", "solidarité", "promesse", "deuil", "maturité", "enfants"),
    "ton": ("humour", "burlesque", "tragédie", "survie", "horreur", "familial", "horror", "comedy"),
    "technologie": ("caméra", "badge", "mécha", "radio", "pompe", "projecteur",
                    "robot", "terminal", "scanner", "drone", "plasma", "vaisseau"),
    "jeu": ("coopération", "multijoueur", "infiltration", "enquête", "chasse",
            "furtivité", "enemies", "combat", "exploration", "diplomatie", "crafting"),
    "role": ("conducteur", "pilote", "aiguilleur", "régisseur", "projectionniste",
             "ingénieur", "chasseur", "chef de char", "diplomate", "médecin", "capitaine"),
    "geste": ("piloter", "parler", "répondre", "saluer", "entrer", "badger", "servir",
              "déplacer", "sauter", "présenter", "régler", "brancher", "négocier",
              "construire", "fuir", "pister", "tirer", "freiner", "cacher", "protéger", "escorter"),
}


def cle(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                   if not unicodedata.combining(c)).replace("’", "'").strip()


TERMES = {cle(t): axe for axe, termes in LEXIQUE.items() for t in termes}
MOT = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(t) for t in sorted(TERMES, key=len, reverse=True))
                 + r")(?!\w)")


def charger(path):
    return lire_json(Path(path).read_text(encoding="utf-8-sig"))


def verifier_profil(d):
    champs(d, "titre canon " + " ".join(LISTES), "identité")
    verifier(texte(d.get("titre")), "Nom du jeu manquant")
    canon = d.get("canon")
    verifier(isinstance(canon, dict) and canon and all(texte(k) and texte(v) for k,v in canon.items()),
             "Établir les lois du monde dans canon")
    for k in LISTES:
        items = mots(d, k, "profil", k != "interdits")
        verifier(len(set(map(cle, items))) == len(items), "Doublon dans " + k)
    verifier(not set(map(cle,d["verbes"])) & set(map(cle,d.get("interdits",[]))),
             "Un geste ne peut être à la fois autorisé et interdit.")
    return d


def evaluer(profil, besoin):
    """Séparer incompatibilités avérées et affirmations encore non documentées."""
    verifier_profil(profil)
    champs(besoin, "canon roles verbes lieux registres themes", "besoin")
    filtres = {cle(v) for v in profil.get("interdits", [])}
    conflits, a_verifier = [], []
    for axe in ("verbes", "roles", "lieux", "registres", "themes"):
        disponibles = set(map(cle, profil.get(axe, [])))
        for terme in mots(besoin, axe, "besoin"):
            if cle(terme) in filtres:
                conflits.append(f"{axe} · {terme} interdit par le projet")
            elif axe != "themes" and cle(terme) not in disponibles:
                a_verifier.append(f"{axe} · {terme} non documenté")
    canon = besoin.get("canon", {})
    verifier(isinstance(canon,dict) and all(texte(k) and texte(v) for k,v in canon.items()),
             "Canon demandé invalide")
    for k, valeur in canon.items():
        reference = profil["canon"].get(k)
        if reference is None:
            a_verifier.append(f"Règle absente · {k}")
        elif cle(reference) != cle(valeur):
            conflits.append(f"{k} · {valeur} contredit {reference}")
    return dict(statut="incompatible" if conflits else "à vérifier" if a_verifier else "compatible",
                conflits=conflits, a_verifier=a_verifier)


def analyser(racine, sources=(), limite=64, profil=None):
    """Lire des repères locaux sans exécuter de code, ni publier de fragments du projet."""
    root = Path(racine).resolve()
    verifier(root.is_dir(), "Dépôt introuvable")
    verifier(type(limite) is int and limite>0, "Limite positive requise")
    if sources:
        chemins, erreurs = sorted(set(sources)), []
    else:
        candidats, erreurs = inventaire(root)
        chemins = sorted(set(candidats) | {f.name for f in root.iterdir()
                         if f.is_file() and (f.name.lower()=="readme.md" or f.name.lower().endswith("identite.json"))})
    chemins.sort(key=lambda s: (not s.lower().endswith("identite.json"), "bible" not in s.lower(),
                                not s.lower().endswith(".md"), s))
    declaration = verifier_profil(charger(profil)) if profil else None
    origine = Path(profil).name if profil else None
    if origine and origine in chemins:
        origine = "profil fourni · " + origine
    lectures, indices, conflits, presents = [], [], [], set()
    for nom in chemins[:limite]:
        try:
            raw = contenu(root, nom)
            if nom.lower().endswith("identite.json"):
                nouveau = verifier_profil(lire_json(raw))
                if declaration is not None and nouveau != declaration:
                    conflits.append(dict(reference=origine, autre=nom, motif="Profils divergents"))
                else:
                    declaration, origine = nouveau, nom
            lectures.append(nom)
            for ligne, chaine in enumerate(raw.splitlines(),1):
                if not chaine.strip():
                    continue
                if chaine.lstrip().startswith(("//", "/*", "<!--")):
                    continue
                for m in MOT.finditer(cle(chaine)):
                    t=m.group()
                    axe=TERMES[t]
                    if (nom,t) in presents:
                        continue
                    presents.add((nom,t))
                    indices.append(dict(axe=axe, terme=t, fichier=nom, ligne=ligne))
        except (ValueError,OSError,RecursionError) as e:
            erreurs.append(f"{nom} · {e}")
    return dict(profil=declaration, source=origine, indices=indices, conflits=conflits,
                axes_sans_indice=sorted(set(LEXIQUE)-{i["axe"] for i in indices}),
                lus=lectures, non_lus=erreurs, hors_limite=chemins[limite:],
                statut="conflit" if conflits else "partiel" if erreurs or chemins[limite:] else
                       "déclaré" if declaration else "indices seuls")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("racine",type=Path)
    p.add_argument("--source",action="append",default=[],help="Chemin relatif ciblé. Répétable.")
    p.add_argument("--limite",type=int,default=64)
    p.add_argument("--profil",type=Path,help="Fichier de contraintes établi pour le projet")
    p.add_argument("--besoin",type=Path,help="Conditions demandées par une mission")
    a=p.parse_args()
    try:
        r=analyser(a.racine,a.source,a.limite,a.profil)
        if a.besoin and r["profil"] and r["statut"]=="déclaré":
            r["diagnostic"]=evaluer(r["profil"],charger(a.besoin))
        print(json.dumps(r,ensure_ascii=False,indent=2))
        if r["statut"] in ("partiel","indices seuls"):
            return 2
        return int(bool(r["conflits"]) or r.get("diagnostic",{}).get("statut","compatible")!="compatible")
    except (ValueError,OSError,RecursionError) as e:
        print(e,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
