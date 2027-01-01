"""Proposer un angle narratif à partir des sources locales. Le canon déclaré reste prioritaire."""
import argparse
import json
from pathlib import Path
import re
from depot import contenu, inventaire, lire_json
from identite import analyser, cle
from repertoire import ASSETS, catalogue


def origine(nom):
    if re.search(r"(^|[/.])(tests?|spec)([/.]|$)", nom, re.I):
        return "test"
    if nom.lower().endswith((".md",".txt",".rst")):
        return "bible"
    if nom.lower().endswith((".json",".yml",".yaml",".ink",".yarn",".csv",".twee")):
        return "données"
    return "code"


def analyser_jeu(racine, sources=(), limite=64, profil=None):
    root = Path(racine).resolve()
    if not sources and root.is_dir():
        candidats, erreurs = inventaire(root)
        # Ajouter les points d'entrée et les fichiers de mécaniques aux scénarios.
        import os
        from depot import IGNORER, TYPES
        for base, dirs, noms in os.walk(root, followlinks=False, onerror=lambda e: erreurs.append(str(e))):
            dirs[:] = [n for n in dirs if n not in IGNORER and not n.startswith(".")
                       and not (Path(base)/n).is_symlink() and (Path(base)/n).resolve().is_relative_to(root)]
            for nom in noms:
                p = Path(base)/nom
                if (not p.is_symlink() and (p.suffix.lower() in TYPES or p.suffix.lower() == ".txt")
                    and re.search(r"^(readme|main|game|player|gameplay|lore|bible|world|identite|mechanics)[._-]",nom,re.I)
                    and not nom.startswith(".") and not nom.endswith(".min.js")):
                    candidats.append(p.relative_to(root).as_posix())
        sources = sorted(set(candidats))
    else:
        erreurs = []
    etat = analyser(root,sources,limite,profil)
    livres = lire_json((ASSETS/"empreintes.json").read_text(encoding="utf-8"))
    index = {x["id"]:x for x in catalogue()}
    termes = {t for livre in livres for groupe in livre["indices"] for t in groupe}
    pattern = re.compile(r"(?<!\w)(?:"+"|".join(re.escape(s) for s in sorted(termes,key=len,reverse=True))+r")(?!\w)")
    exclus = {cle(t) for t in (etat["profil"] or {}).get("interdits",[])}
    faits = {}
    for nom in etat["lus"]:
        if nom.lower().endswith("identite.json"):
            continue
        canal = origine(nom)
        if canal == "test":
            continue
        for i, ligne in enumerate(contenu(root,nom).splitlines(),1):
            if (ligne.lstrip().startswith(("//","/*","<!--"))
                or (nom.lower().endswith((".py",".gd",".yml",".yaml",".toml")) and ligne.lstrip().startswith("#"))):
                continue
            texte = cle(re.sub(r"([a-z])([A-Z])",r"\1 \2",ligne).replace("_"," "))
            for hit in pattern.finditer(texte):
                t = hit.group()
                if t in exclus:
                    continue
                if re.search(r"(?:\bsans|\baucun[e]?|\bpas de|\bno|\bwithout)\s+$",texte[:hit.start()]):
                    continue
                faits.setdefault((t,canal),dict(terme=t,fichier=nom,ligne=i,nature=canal))
    angles = []
    for modele in livres:
        groupes = modele["indices"]
        if not all(any(t in gr for t,_ in faits) for gr in groupes):
            continue
        preuves = [v for (t,_),v in faits.items() if any(t in gr for gr in groupes)]
        canaux = {p["nature"] for p in preuves}
        source = index[modele["exemple"]]
        angles.append(dict(**{k:v for k,v in modele.items() if k != "indices"},
                           rapprochement=source["geste"], indices=preuves,
                           appui="croisé" if "code" in canaux and len(canaux)>1 else "à confirmer",
                           termes_distincts=len({p["terme"] for p in preuves})))
    angles.sort(key=lambda a:(a["appui"]!="croisé",-a["termes_distincts"],a["nom"]))
    erreurs.extend(etat["non_lus"])
    conflit = bool(etat["conflits"])
    partiel = bool(erreurs or etat["hors_limite"])
    return dict(canon=etat["profil"], source=etat["source"], conflits=etat["conflits"],
                orientation=None if conflit or partiel or not angles or
                (len(angles)>1 and all(angles[0][k]==angles[1][k] for k in ("appui","termes_distincts")))
                else angles[0]["nom"], hypotheses=angles, lus=etat["lus"],
                non_lus=erreurs, hors_limite=etat["hors_limite"],
                axes_a_preciser=etat["axes_sans_indice"], statut="conflit" if conflit else
                "partiel" if partiel else "hypothèses" if angles else "inconnu",
                consigne="Vérifier le geste dans le jeu et dans les interdits du canon avant de retenir la piste.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("racine",type=Path)
    p.add_argument("--source",action="append",default=[])
    p.add_argument("--limite",type=int,default=64)
    p.add_argument("--profil",type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(analyser_jeu(a.racine,a.source,a.limite,a.profil),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc:
        p.error(str(exc))
