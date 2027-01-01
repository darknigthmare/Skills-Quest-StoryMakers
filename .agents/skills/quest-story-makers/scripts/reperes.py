#!/usr/bin/env python3
"""Filtrer les repères V7 et choisir des comparaisons adaptées au jeu local."""
import argparse
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit

SOURCE = Path(__file__).resolve().parents[1] / "assets/reperes.json"
TEXTES = ("id", "jeu", "situation", "observation", "principe", "transposition", "risque", "essai")
FACETTES = ("genres", "modes", "roles", "verbes")


def cle(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", s.replace("œ", "oe")))


def exiger(test, message):
    if not test:
        raise ValueError(message)


def texte(x):
    return isinstance(x, str) and x == x.strip() and bool(cle(x)) and "\ufffd" not in x


def verifier_liste(v, nom, vide=False):
    exiger(isinstance(v, list) and (vide or v) and all(texte(s) for s in v), nom + " · liste de textes attendue")
    exiger(len(set(map(cle, v))) == len(v), nom + " · doublon")
    return set(map(cle, v))


def structure(objet, champs, nom):
    exiger(isinstance(objet, dict) and set(objet) == set(champs), nom + " · champs manquants ou inattendus")


def etiquettes(d):
    # Le public peut enrichir les genres sans modifier ce fichier.
    index = {}
    for g in d["genres"]:
        for s in (g["id"], g["nom"]):
            valeur = cle(s)
            exiger(index.get(valeur, g["id"]) == g["id"], "Genre ambigu · " + s)
            index[valeur] = g["id"]
    return index


def source_valide(url):
    if not texte(url) or any(c.isspace() or ord(c) < 32 or c in "\\<>\"'" for c in url):
        return False
    try:
        p = urlsplit(url)
        return bool(p.scheme == "https" and p.hostname and "." in p.hostname
                    and p.username is None and p.password is None and p.port in (None, 443))
    except ValueError:
        return False


def verifier(d):
    structure(d, ("version", "genres", "cas"), "corpus")
    exiger(type(d["version"]) is int and d["version"] == 1, "Version de corpus inconnue")
    for k in ("genres", "cas"):
        exiger(isinstance(d[k], list) and d[k], k + " · liste vide ou invalide")
    genres = set()
    for g in d["genres"]:
        structure(g, ("id", "nom", "question"), "genre")
        exiger(all(texte(v) for v in g.values()) and re.fullmatch(r"[a-z][a-z0-9-]*", g["id"]),
               "Genre illisible ou identifiant invalide")
        exiger(g["id"] not in genres, "Genre répété · " + g["id"])
        genres.add(g["id"])
    etiquettes(d)
    ids, situations = set(), set()
    for c in d["cas"]:
        structure(c, TEXTES + FACETTES + ("sources",), "repère")
        exiger(all(texte(c[k]) for k in TEXTES), "Repère incomplet")
        ident = c["id"]
        exiger(re.fullmatch(r"[A-Z][A-Z0-9-]*[0-9]", ident) and ident not in ids, "Identifiant de repère · " + ident)
        ids.add(ident)
        couple = (cle(c["jeu"]), cle(c["situation"]))
        exiger(couple not in situations, "Situation déjà référencée · " + ident)
        situations.add(couple)
        for k in FACETTES:
            verifier_liste(c[k], ident + " · " + k)
        exiger(set(c["genres"]) <= genres, ident + " · genre inconnu")
        sources = c["sources"]
        exiger(isinstance(sources, list) and sources, ident + " · source absente")
        urls = set()
        for s in sources:
            structure(s, ("titre", "url"), ident + " · source")
            exiger(texte(s["titre"]) and source_valide(s["url"]) and s["url"] not in urls,
                   ident + " · titre ou URL HTTPS manquants, ambigus ou répétés")
            urls.add(s["url"])
    return d


def objet(paires):
    resultat = {}
    for k, v in paires:
        exiger(k not in resultat, "Clé JSON répétée · " + k)
        resultat[k] = v
    return resultat


def lire(chemin):
    return json.loads(Path(chemin).read_text(encoding="utf-8-sig"), object_pairs_hook=objet)


def charger(chemin=SOURCE):
    return verifier(lire(chemin))


def completer(d, ajout):
    """Étendre en mémoire. Un complément peut pointer vers les genres de la base."""
    structure(ajout, ("version", "genres", "cas"), "complément")
    exiger(type(ajout["version"]) is int and ajout["version"] == d["version"]
           and all(isinstance(ajout[k], list) for k in ("genres", "cas")), "Complément invalide")
    return verifier(dict(version=d["version"], genres=d["genres"] + ajout["genres"], cas=d["cas"] + ajout["cas"]))


def genre_id(index, valeur):
    terme = cle(valeur)
    ident = index.get(terme)
    if ident:
        return ident
    proches = {v for k, v in index.items() if terme and terme in k.split()}
    exiger(len(proches) == 1, "Genre inconnu ou ambigu · " + valeur + ". Consulter --genres.")
    return proches.pop()


def chercher(d, mots="", genre="", mode="", role="", verbe=""):
    """Critères cumulatifs. Le texte libre inclut les explications et le nom des genres."""
    g = genre_id(etiquettes(d), genre) if genre else None
    noms = {f["id"]: f["nom"] for f in d["genres"]}
    filtres = [("modes", mode), ("roles", role), ("verbes", verbe)]
    requete = cle(mots).split()
    resultat = []
    for c in d["cas"]:
        if g and g not in c["genres"]:
            continue
        if any(s and cle(s) not in set(map(cle, c[k])) for k, s in filtres):
            continue
        tokens = [c[k] for k in TEXTES] + [e for k in FACETTES for e in c[k]] + [noms[x] for x in c["genres"]]
        index = cle(" ".join(tokens))
        if all(mot in index for mot in requete):
            resultat.append(c)
    return resultat


def recommander(d, profil, nombre=4):
    """Un angle de comparaison n'est jamais une validation du canon ou de la disponibilité des gestes."""
    exiger(isinstance(profil, dict) and type(nombre) is int and nombre > 0, "Profil ou limite invalide")
    exiger(not set(profil) - set(FACETTES) - {"interdits", "titre", "canon", "lieux", "registres"},
           "Champ de profil inconnu")
    demandes = {k: verifier_liste(profil.get(k, []), k, vide=True) for k in FACETTES + ("interdits",)}
    exiger(any(demandes[k] for k in ("verbes", "genres", "roles")), "Fournir au moins un geste, un rôle ou un genre")
    index = etiquettes(d)
    demandes["genres"] = {cle(genre_id(index, g)) for g in profil.get("genres", [])}
    # Une exclusion vise toutes les facettes homonymes, même si le nom long est employé.
    demandes["interdits"].update({cle(index[v]) for v in demandes["interdits"] if v in index})
    exiger(not any(demandes[k] & demandes["interdits"] for k in FACETTES), "Critères et interdits contradictoires")
    questions = {g["id"]: g["question"] for g in d["genres"]}
    candidats, refus = [], {}
    for c in d["cas"]:
        donnees = {k: set(map(cle, c[k])) for k in FACETTES}
        commun = {k: [v for v in c[k] if cle(v) in demandes[k]] for k in FACETTES}
        if demandes["interdits"] & set().union(*donnees.values()):
            refus[c["id"]] = "facette interdite"
        elif demandes["modes"] and not commun["modes"]:
            refus[c["id"]] = "mode absent"
        elif demandes["verbes"] and not commun["verbes"]:
            refus[c["id"]] = "aucun geste commun"
        elif not (commun["genres"] or commun["roles"] or commun["verbes"]):
            refus[c["id"]] = "aucun point commun explicite"
        else:
            candidats.append((c, commun))
    retenus, jeux, axes = [], set(), set()
    while candidats and len(retenus) < nombre:
        def priorite(item):
            c, commun = item
            return (-len(commun["genres"]), cle(c["jeu"]) in jeux, -len(commun["verbes"]),
                    -len(commun["roles"]), -len(set(c["genres"]) - axes), c["id"])
        c, commun = min(candidats, key=priorite)
        candidats.remove((c, commun))
        jeux.add(cle(c["jeu"]))
        axes.update(c["genres"])
        inconnus = [s for s in c["verbes"] if s not in commun["verbes"]]
        retenus.append(dict(cas=c, correspondances=commun, gestes_a_verifier=inconnus,
                            questions=[questions[g] for g in (commun["genres"] or c["genres"])],
                            statut="piste à adapter"))
    return dict(pistes=retenus, exclus=refus, autres_candidats=len(candidats), manquants=nombre-len(retenus))


def bilan(d):
    return dict(reperes=len(d["cas"]), jeux=len({cle(c["jeu"]) for c in d["cas"]}),
                urls=len({s["url"] for c in d["cas"] for s in c["sources"]}),
                genres={g["id"]:sum(g["id"] in c["genres"] for c in d["cas"]) for g in d["genres"]},
                modes=sorted({m for c in d["cas"] for m in c["modes"]}, key=cle))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mots", nargs="?", default="")
    p.add_argument("--base", type=Path, default=SOURCE)
    p.add_argument("--ajout", type=Path, action="append", default=[])
    for k in ("genre", "mode", "role", "verbe"):
        p.add_argument("--"+k, default="")
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--genres", action="store_true")
    modes.add_argument("--bilan", action="store_true")
    modes.add_argument("--profil", type=Path)
    p.add_argument("--nombre", type=int)
    a = p.parse_args()
    if any([a.mots, a.genre, a.mode, a.role, a.verbe]) and (a.genres or a.bilan or a.profil):
        p.error("Utiliser les filtres pour la recherche seule")
    if a.nombre is not None and (a.nombre <= 0 or a.genres or a.bilan):
        p.error("Une limite positive est possible en recherche ou avec --profil")
    try:
        d = charger(a.base)
        for chemin in a.ajout:
            d = completer(d, lire(chemin))
        if a.genres:
            res = d["genres"]
        elif a.bilan:
            res = bilan(d)
        elif a.profil:
            res = recommander(d, lire(a.profil), a.nombre or 4)
        else:
            res = chercher(d, a.mots, a.genre, a.mode, a.role, a.verbe)[:a.nombre]
        print(json.dumps(res, ensure_ascii=False, indent=2))
    except (OSError, ValueError, RecursionError) as err:
        p.error(str(err))


if __name__ == "__main__":
    main()
