#!/usr/bin/env python3
"""Croiser les promesses narratives et les salles d'un plan Level Design Master."""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
import sys
from parcours import champs, liste, objet, texte, verifier


def verifier_plan(plan, contrat, limite=50000):
    verifier(isinstance(plan, dict), "Plan invalide")
    salles, objectifs = plan.get("rooms"), plan.get("goals", {})
    verifier(isinstance(salles, dict) and salles and isinstance(objectifs, dict), "rooms ou goals absent")
    verifier(all(texte(c) for c in [*salles, *objectifs]), "Identifiants invalides")

    def lieu(cle):
        verifier(texte(cle) and cle in salles, f"Salle inconnue — {cle}")
        return cle

    def besoins(valeurs):
        verifier(isinstance(valeurs, list) and all(texte(k) and k in objectifs for k in valeurs),
                 f"Objectif inconnu — {valeurs}")
        return frozenset(valeurs)

    debut, sortie = lieu(plan.get("start")), lieu(plan.get("exit"))
    requis = besoins(plan.get("required", []))
    points, liaisons = defaultdict(list), defaultdict(list)
    for cle, obj in objectifs.items():
        verifier(isinstance(obj, dict), "Objectif invalide")
        points[lieu(obj.get("room"))].append(cle)
    for lien in liste(plan, "links", "plan"):
        champs(lien, "a b needs alternative", "lien")
        a, b = lieu(lien.get("a")), lieu(lien.get("b"))
        acces = besoins(lien.get("needs", []))
        liaisons[a].append((b, acces))
        liaisons[b].append((a, acces))
    champs(contrat, "acquis passages", "contrat")
    engagements = liste(contrat, "passages", "contrat")
    for p in engagements:
        champs(p, "nom salle avec sans obligatoire", "passage")
        verifier(texte(p.get("nom")) and type(p.get("obligatoire", False)) is bool, "Passage invalide")
        lieu(p.get("salle"))
        verifier(not besoins(p.get("avec", [])) & besoins(p.get("sans", [])), "Conditions incompatibles")

    def satisfait(p, salle, acquis):
        return (p["salle"] == salle and acquis.issuperset(p.get("avec", []))
                and acquis.isdisjoint(p.get("sans", [])))

    def explorer(interdit=None):
        depart = (debut, besoins(contrat.get("acquis", [])))
        q, parents = deque(), {}
        if interdit is None or not satisfait(interdit, *depart):
            q.append(depart)
            parents[depart] = None
        fin = None
        while q:
            s, acquis = etat = q.popleft()
            if s == sortie and acquis >= requis:
                fin = fin or etat
                continue
            voisins = [(autre, acquis) for autre, req in liaisons[s] if acquis >= req]
            voisins.extend((s, acquis | {cle}) for cle in points[s] if cle not in acquis)
            for v in voisins:
                if v in parents or (interdit and satisfait(interdit, *v)):
                    continue
                verifier(len(parents) < limite, "Plan trop vaste pour une exploration complète")
                parents[v] = etat
                q.append(v)
        chemin = []
        while fin is not None:
            precedent = parents[fin]
            nouveau = sorted(fin[1] - precedent[1]) if precedent else []
            chemin.append(fin[0] + (" +" + nouveau[0] if nouveau else ""))
            fin = precedent
        return parents, list(reversed(chemin))

    vus, trajet = explorer()
    erreurs, detours = [], {}
    if not trajet:
        erreurs.append("Sortie impossible avec les objectifs obligatoires.")
    for p in engagements:
        if not any(satisfait(p, *v) for v in vus):
            erreurs.append(p["nom"] + " — scène inaccessible dans cet état.")
        elif p.get("obligatoire") and trajet:
            _, autre = explorer(p)
            if autre:
                erreurs.append(p["nom"] + " — la sortie reste possible sans la scène.")
                detours[p["nom"]] = autre
    return dict(etats=len(vus), chemin=trajet, contournements=detours, erreurs=erreurs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("contrat", type=Path)
    args = parser.parse_args()
    try:
        rapport = verifier_plan(*(json.loads(f.read_text("utf-8-sig"), object_pairs_hook=objet)
                                  for f in (args.plan, args.contrat)))
        print(json.dumps(rapport, indent=2, ensure_ascii=False))
        return int(bool(rapport["erreurs"]))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
