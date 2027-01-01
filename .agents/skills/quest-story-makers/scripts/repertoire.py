"""Cent missions originales et essais de repérage sans marqueur."""
import argparse
import json
from pathlib import Path
import re
from identite import cle
from depot import lire_json

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FAMILLES = ["Principales", "Secondaires", "Enquêtes", "Traques", "Infiltration",
            "Survie", "Exploration", "Diplomatie", "Compagnons", "Livraisons"]
CHAMPS = "id titre univers role lieu condition signal alternative pnj replique geste obstacle absence emotion".split()


def exiger(test, message):
    if not test:
        raise ValueError(message)


def textes(obj, cles, nom):
    exiger(isinstance(obj, dict) and set(obj) == set(cles), nom + " · champs inattendus ou manquants")
    for k in cles:
        exiger(isinstance(obj[k], str) and cle(obj[k]) and "\ufffd" not in obj[k], nom + " · " + k)


def verifier(m, numero):
    label = f"Q{numero:03d}"
    exiger(isinstance(m, dict) and set(m) == set(CHAMPS + ["voies", "echec", "besoins", "tests"]), label)
    textes({k:m[k] for k in CHAMPS}, CHAMPS, label)
    exiger(m["id"] == label, label + " · numéro")
    for k in ("besoins", "tests", "voies"):
        x = m[k]
        exiger(isinstance(x, list) and len(x) == 2, label + " · " + k)
        if k != "voies":
            exiger(all(isinstance(v, str) and cle(v) for v in x) and cle(x[0]) != cle(x[1]), label + " · " + k)
    for v in m["voies"]:
        textes(v, ("action","effet","retour"), label)
    for k in ("action","effet","retour"):
        exiger(cle(m["voies"][0][k]) != cle(m["voies"][1][k]), label + " · branches identiques")
    textes(m["echec"], ("cause","reprise","trace"), label)
    exiger(cle(m["signal"]) != cle(m["alternative"]), label + " · indice copié")
    for k in ("signal","alternative"):
        exiger(not re.search(r"\b(hud|minicarte|marqueur de quete|point d'objectif)\b", cle(m[k])),
               label + " · repère hors du monde")
    return m


def catalogue(dossier=ASSETS):
    lot = []
    for i, famille in enumerate(FAMILLES, 1):
        js = lire_json((dossier / f"missions-{i:02d}.json").read_text(encoding="utf-8-sig"))
        exiger(isinstance(js, list) and len(js) == 10, "Dix fiches attendues · " + famille)
        for m in js:
            lot.append(dict(verifier(m, len(lot)+1), famille=famille))
    for k in ("titre", "geste", "replique", "absence"):
        exiger(len(set(cle(m[k]) for m in lot)) == len(lot), "Doublon · " + k)
    return lot


def chercher(lot, mots="", famille="", emotion=""):
    return [m for m in lot if (not famille or cle(famille) == cle(m["famille"]))
            and (not emotion or cle(emotion) == cle(m["emotion"]))
            and all(t in cle(json.dumps(m,ensure_ascii=False)) for t in cle(mots).split())]


def fiche(code):
    for m in catalogue():
        if m["id"] == code.upper():
            return m
    raise ValueError("Identifiant inconnu · " + code)


def reperage(m):
    """Les deux signaux sont des hypothèses à éprouver, parfois dans la même modalité."""
    return dict(id=m["id"], mise_en_place=m["condition"], lieu=m["lieu"],
                essais=[dict(masquer=m[a], conserver=m[b],
                             observer="Sans objectif affiché, où va la personne et que tente-t-elle ?",
                             intention_a_comparer_apres=m["geste"])
                        for a,b in (("signal","alternative"), ("alternative","signal"))],
                retour_apres_absence=m["absence"], verdict="À essayer en jeu")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mots",nargs="?",default="")
    p.add_argument("--famille",default="")
    p.add_argument("--emotion",default="")
    p.add_argument("--reperage",action="store_true")
    p.add_argument("--details",action="store_true")
    a = p.parse_args()
    res = chercher(catalogue(),a.mots,a.famille,a.emotion)
    print(json.dumps([reperage(m) if a.reperage else m if a.details else
                      {k:m[k] for k in ("id","titre","famille","emotion")} for m in res],
                     ensure_ascii=False,indent=2))
