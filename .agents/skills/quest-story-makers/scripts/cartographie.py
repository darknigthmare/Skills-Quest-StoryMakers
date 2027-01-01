"""Vérifier ensemble l'aller et le retour, portes, objets à usage unique et raccourcis."""
from collections import defaultdict, deque

MAX_ETATS = 25000


def liste(valeur, nom):
    if (not isinstance(valeur, (list, tuple, set, frozenset))
            or any(not isinstance(e, str) or not e.strip() for e in valeur)):
        raise ValueError(f"{nom} attend une collection d'identifiants")
    return sorted(set(valeur))


def _valide(arc, lieux):
    if not isinstance(arc, dict) or any(not isinstance(arc.get(k), str) or arc[k] not in lieux for k in ("de", "vers")):
        raise ValueError("Extrémité de liaison inconnue")
    if set(arc) - set("de vers requiert consomme donne interdit jalons fichier ligne pointeur".split()):
        raise ValueError("Condition de liaison inconnue")
    for cle in ("requiert", "consomme", "donne", "interdit", "jalons"):
        liste(arc.get(cle, []), cle)
    if not set(arc.get("jalons", ())) <= lieux:
        raise ValueError("Jalon de niveau absent")
    if set(arc.get("interdit", ())) & (set(arc.get("requiert", ())) | set(arc.get("consomme", ()))):
        raise ValueError("Accès contradictoire")


def trajet(carte, depart, arrivee, acquis=(), retour=False):
    """Minimiser les franchissements. Tenir compte des effets à chaque passage."""
    if type(retour) is not bool or not all(isinstance(s, str) and s.strip() for s in (depart, arrivee)):
        raise ValueError("Préciser départ, destination et retour booléen")
    if not isinstance(carte, dict) or not isinstance(carte.get("liaisons", []), list):
        raise ValueError("Carte invalide")
    lieux = set(liste(carte.get("lieux", []), "lieux"))
    moyens = frozenset(liste(acquis, "acquis"))
    reponse = dict(statut="inconnu", chemin=[], passages=[], manquants=[], blocages=[],
                   retour=retour, atteinte=False, acquis_fin=[], etats=0)
    if depart not in lieux or arrivee not in lieux:
        return dict(reponse, motif="Lieu non documenté")
    if carte.get("incertitudes"):
        return dict(reponse, motif="Conditions de carte à préciser")
    arcs = defaultdict(list)
    jalons = set()
    for a in carte.get("liaisons", []):
        _valide(a, lieux)
        arcs[a["de"]].append(a)
        jalons.update(a.get("jalons", ()))
    if not arcs and depart != arrivee:
        return dict(reponse, motif="Aucune liaison documentée")
    origine = (depart, moyens, frozenset({depart} & jalons), depart == arrivee)
    precedent = {origine: (None, None)}
    file = deque([origine])
    blocages = set()
    while file:
        etat = file.popleft()
        ici, clefs, visites, atteint = etat
        reponse["etats"] += 1
        reponse["atteinte"] |= atteint
        if atteint and (not retour or ici == depart):
            chemin, passages = [], []
            while etat is not None:
                chemin.append(etat[0])
                etat, lien = precedent[etat]
                if lien:
                    passages.append(lien)
            return dict(reponse, statut="possible", chemin=chemin[::-1], passages=passages[::-1],
                        acquis_fin=sorted(clefs), motif="Chemin dans la carte fournie")
        for a in arcs[ici]:
            manque = (set(a.get("requiert", ())) | set(a.get("consomme", ()))) - clefs
            obstacle = set(a.get("interdit", ())) & clefs
            etapes = set(a.get("jalons", ())) - visites
            if manque or obstacle or etapes:
                blocages.add((ici, a["vers"], atteint, tuple(sorted(manque)),
                              tuple(sorted(obstacle)), tuple(sorted(etapes))))
                continue
            cible = a["vers"]
            suite = (cible, (clefs - set(a.get("consomme", ()))) | set(a.get("donne", ())),
                     visites | ({cible} & jalons), atteint or cible == arrivee)
            if suite not in precedent:
                if len(precedent) >= MAX_ETATS:
                    return dict(reponse, motif="Trop d'états, isoler un acte")
                precedent[suite] = (etat, a)
                file.append(suite)
    # Les obstacles vus sont des pistes à examiner, pas la liste des objets à collecter.
    indices = sorted(x for x in blocages if x[2] == reponse["atteinte"])
    reponse["blocages"] = [dict(de=a, vers=b, manquants=list(m), interdits=list(i), jalons=list(j))
                            for a, b, _, m, i, j in indices]
    return dict(reponse, statut="bloqué", manquants=sorted({v for x in indices for v in x[3]}),
                motif="Retour impossible" if reponse["atteinte"] else "Aller impossible")


def importer(carte, preuve, strict=False):
    """Accepter une carte Quest ou des nodes/edges, y compris les needs de Level Design Master."""
    if not isinstance(carte, dict):
        raise ValueError("Objet carte attendu")
    if strict and set(carte) - {"lieux", "liaisons", "nodes", "edges"}:
        raise ValueError("Champ de carte inconnu")
    lieux = carte.get("lieux", carte.get("nodes", []))
    if isinstance(lieux, dict):
        lieux = list(lieux.keys())
    if not isinstance(lieux, list):
        raise ValueError("Liste de lieux attendue")
    lieux = liste([v.get("id") if isinstance(v, dict) else v for v in lieux], "lieux")
    liaisons = carte.get("liaisons", carte.get("edges", []))
    if not isinstance(liaisons, list):
        raise ValueError("Liste de liaisons attendue")
    arcs, incertitudes = [], []
    alias = {"requiert": "requires", "interdit": "forbids", "donne": "grants",
             "consomme": "consumes", "jalons": "needs"}
    permis = (set(alias) | set(alias.values()) |
              set("id de vers from to gate shortcut distance speed rush_speed play_s rush_play_s action wait_s optional".split()))
    for i, entree in enumerate(liaisons):
        if not isinstance(entree, dict):
            raise ValueError("Liaison invalide")
        if set(entree) - permis:
            if strict:
                raise ValueError("Condition de carte inconnue")
            incertitudes.append(f"Liaison {i} à revoir")
        a = dict(de=entree.get("de", entree.get("from")), vers=entree.get("vers", entree.get("to")),
                 **preuve(i))
        for k, cle in alias.items():
            val = entree.get(k, entree.get(cle, []))
            if k in entree and cle in entree:
                raise ValueError("Condition dupliquée")
            if val != [] or k == "requiert":
                a[k] = liste(val, k)
        if entree.get("gate") is not None:
            a["requiert"] = liste(a["requiert"] + [entree["gate"]], "gate")
        _valide(a, set(lieux))
        arcs.append(a)
    return dict(lieux=lieux, liaisons=arcs, incertitudes=incertitudes)
