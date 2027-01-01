#!/usr/bin/env python3
"""Explorer les situations et les faits d'une mission sans exécuter de code du jeu."""
import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path


def verifier(ok, message):
    if not ok:
        raise ValueError(message)


def objet(paires):
    resultat = {}
    for cle, valeur in paires:
        verifier(cle not in resultat, f"Clé JSON dupliquée : {cle}")
        resultat[cle] = valeur
    return resultat


def texte(x):
    return isinstance(x, str) and bool(x.strip())


def champs(obj, permis, ou):
    verifier(isinstance(obj, dict), f"{ou} doit être un objet")
    surplus = set(obj) - set(permis.split())
    verifier(not surplus, f"{ou} : champ(s) inconnu(s) {sorted(surplus)}")


def liste(obj, cle, ou):
    val = obj.get(cle, [])
    verifier(isinstance(val, list), f"{ou}.{cle} doit être une liste")
    return val


def valider(d):
    champs(d, "depart faits acquis scenes regles", "mission")
    scenes = d.get("scenes")
    verifier(isinstance(scenes, dict) and scenes, "Déclarer des scènes")
    verifier(texte(d.get("depart")) and d["depart"] in scenes, "Départ inconnu")
    noms = liste(d, "faits", "mission")
    verifier(all(map(texte, noms)) and len(noms) == len(set(noms)), "Faits invalides ou dupliqués")
    faits = set(noms)

    def groupe(obj, cle, ou):
        seq = liste(obj, cle, ou)
        verifier(all(map(texte, seq)), f"{ou}.{cle} : fait invalide")
        verifier(len(seq) == len(set(seq)), f"{ou}.{cle} : doublon")
        inconnus = set(seq) - faits
        verifier(not inconnus, f"{ou}.{cle} : faits inconnus {sorted(inconnus)}")
        return set(seq)

    def paire(obj, gauche, droite, ou):
        commun = groupe(obj, gauche, ou) & groupe(obj, droite, ou)
        verifier(not commun, f"{ou} : {gauche}/{droite} incompatibles {sorted(commun)}")

    groupe(d, "acquis", "mission")
    for nom, scene in scenes.items():
        verifier(texte(nom), "Nom de scène manquant")
        champs(scene, "texte fin actions", nom)
        verifier(texte(scene.get("texte")), f"{nom} : texte manquant")
        fin = scene.get("fin", False)
        actions = liste(scene, "actions", nom)
        verifier(type(fin) is bool and fin != bool(actions),
                 f"{nom} : prévoir des actions ou déclarer une fin sans action")
        ids = set()
        for a in actions:
            champs(a, "id texte vers si sauf ajoute retire", nom)
            ident = a.get("id")
            verifier(texte(ident) and ident not in ids, f"{nom} : identifiant absent ou répété")
            ids.add(ident)
            ou = f"{nom}/{ident}"
            verifier(texte(a.get("texte")), f"{ou} : texte manquant")
            verifier(texte(a.get("vers")) and a["vers"] in scenes, f"{ou} : destination inconnue")
            paire(a, "si", "sauf", ou)
            paire(a, "ajoute", "retire", ou)
    for i, r in enumerate(liste(d, "regles", "mission")):
        ou = f"Règle {i + 1}"
        champs(r, "scene si sauf exige interdit message", ou)
        if "scene" in r:
            verifier(texte(r["scene"]) and r["scene"] in scenes, f"{ou} : scène inconnue")
        verifier(texte(r.get("message")), f"{ou} : message manquant")
        paire(r, "si", "sauf", ou)
        paire(r, "exige", "interdit", ou)
        verifier(r.get("exige") or r.get("interdit"), f"{ou} : contrôle vide")


def depart(d):
    return d["depart"], frozenset(d.get("acquis", []))


def active(obj, faits):
    return faits.issuperset(obj.get("si", [])) and faits.isdisjoint(obj.get("sauf", []))


def options(d, etat):
    nom, faits = etat
    for a in d["scenes"][nom].get("actions", []):
        if active(a, faits):
            suite = faits.difference(a.get("retire", [])).union(a.get("ajoute", []))
            yield a, (a["vers"], suite)


def chemin(parents, etat):
    ids = []
    while parents[etat] is not None:
        etat, action = parents[etat]
        ids.append(action)
    return " → ".join(reversed(ids)) or "(départ)"


def audit(d, limite=25000):
    """Explorer les états atteignables puis remonter depuis toutes les fins."""
    valider(d)
    verifier(limite >= 1, "Limite positive requise")
    debut = depart(d)
    parents = {debut: None}
    file = deque([debut])
    precedents = defaultdict(set)
    fins, passages, controlees = set(), set(), set()
    erreurs, alertes = {}, {}
    transitions = 0
    while file:
        etat = file.popleft()
        nom, faits = etat
        for i, r in enumerate(d.get("regles", [])):
            if r.get("scene", nom) == nom and active(r, faits):
                controlees.add(i)
                if (not faits.issuperset(r.get("exige", []))
                        or not faits.isdisjoint(r.get("interdit", []))):
                    erreurs.setdefault(f"Règle {i + 1} à {nom} — " + r["message"], etat)
        if d["scenes"][nom].get("fin"):
            fins.add(etat)
            continue
        vues = {}
        for a, cible in options(d, etat):
            ident = a["id"]
            passages.add((nom, ident))
            transitions += 1
            if cible in vues:
                alertes.setdefault(f"{nom} — {vues[cible]} et {ident} ont le même effet modélisé", etat)
            vues[cible] = ident
            precedents[cible].add(etat)
            if cible not in parents:
                verifier(len(parents) < limite, f"Exploration incomplète à {limite} états. Réduire le modèle ou relever --limite.")
                parents[cible] = (etat, ident)
                file.append(cible)
        if not vues:
            erreurs.setdefault(f"Impasse à {nom}", etat)

    # Une boucle avec sortie est licite. Une région fermée sans fin est un blocage.
    sortables = set(fins)
    file.extend(fins)
    while file:
        for p in precedents[file.popleft()]:
            if p not in sortables:
                sortables.add(p)
                file.append(p)
    for etat in parents:
        if etat not in sortables:
            erreurs.setdefault(f"Aucune fin accessible depuis {etat[0]}", etat)
    scenes_vues = {etat[0] for etat in parents}
    for nom, scene in d["scenes"].items():
        if nom not in scenes_vues:
            erreurs[f"Scène inaccessible — {nom}"] = None
        else:
            for a in scene.get("actions", []):
                if (nom, a["id"]) not in passages:
                    erreurs[f"Action inaccessible — {nom}/{a['id']}"] = None
    for i, r in enumerate(d.get("regles", [])):
        if i not in controlees:
            alertes[f"Règle {i + 1} jamais activée — " + r["message"]] = None

    def details(items):
        return [msg if e is None else f"{msg} | chemin : {chemin(parents, e)}"
                for msg, e in items.items()]

    return {"etats": len(parents), "transitions": transitions, "fins": len(fins),
            "erreurs": details(erreurs), "alertes": details(alertes)}


def jouer(d):
    etat = depart(d)
    while True:
        print("\n" + d["scenes"][etat[0]]["texte"])
        choix = list(options(d, etat))
        if not choix:
            return
        for i, (action, _) in enumerate(choix, 1):
            print(f"  {i}. {action['texte']}")
        while True:
            try:
                reponse = input("Numéro ou q pour quitter > ").strip().lower()
            except EOFError:
                return
            if reponse == "q":
                return
            if reponse in {str(n) for n in range(1, len(choix) + 1)}:
                etat = choix[int(reponse) - 1][1]
                break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("--limite", default=25000, type=int)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--jouer", action="store_true")
    mode.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        d = json.loads(args.mission.read_text(encoding="utf-8-sig"), object_pairs_hook=objet)
        rapport = audit(d, args.limite)
    except (OSError, ValueError, RecursionError) as exc:
        if args.json:
            print(json.dumps({"erreur": str(exc)}, ensure_ascii=False))
        else:
            print(f"Contrôle interrompu — {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
    else:
        print("{etats} états, {transitions} transitions, {fins} états finaux.".format(**rapport))
        for cle, prefixe in [("erreurs", "Erreur"), ("alertes", "À relire")]:
            for msg in rapport[cle]:
                print(f"{prefixe} — {msg}")
    if rapport["erreurs"]:
        return 1
    if args.jouer:
        jouer(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
