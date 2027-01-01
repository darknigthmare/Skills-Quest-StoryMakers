#!/usr/bin/env python3
"""Lire les contraintes d'un projet local et vérifier une proposition, sans lancer le jeu."""
import argparse
from bisect import bisect_right
from collections import defaultdict, deque
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
from cartographie import importer, liste, trajet
from depot import IGNORER, TYPES, contenu, lire_json
from identite import cle

EXTENSIONS = TYPES | {".c", ".hpp", ".go", ".java", ".kt", ".swift", ".txt", ".rst", ".cfg", ".ini", ".gml"}
DOCS = {".md", ".txt", ".rst", ".ink", ".yarn", ".twee"}
CACHES = {cle(t) for t in IGNORER} | {"coverage", "generated", "intermediate", "binaries", "saved",
                                       "obj", "packages", "temp", "logs", "secrets", "credentials"}
SECRET = re.compile(r"(^|[./_-])(passwd|passwords?|credential[s]?|private|tokens?|secrets?|api[_-]?key|env)([./_-]|$)", re.I)
TEST = re.compile(r"(^|[./_-])(tests?|specs?|__tests__)([./_-]|$)", re.I)
PRIORITE = [
    r"(?:^|/)(?:readme|univers|identite|lore|bible|canon|timeline|chronologie)\b|bible",
    r"quest|mission|story|histoire|narrat|dialog|lore|campagn|world|level|map|input|action|ability|player|gameplay|controller|inventor|regle|rules?|mechanic|game/|culture",
]
NOM = r"[^\W\d][\w-]*"
REGLE = re.compile(r"^(?:r[eè]gle|canon|law|rule)\b\s*[:·-]?\s*([\w][^:=|]{0,80})\s*[:=]\s*(.{1,240})$", re.I)
DATE = re.compile(r"^(?:[ée]v[ée]nement|event|an|year)?\s*(\d{1,6}(?:-\d\d-\d\d)?)\s*(?:[:·–—|]\s*|\s+-\s+)(.{1,144})$", re.I)
SENS = re.compile(r"\b(?:doit|doivent|jamais|interdit[e]?[s]?|incompatible|prohib[ée]|seul[s]?|must|cannot|never|forbidden|may only|only)\b", re.I)
PROJET = re.compile(r"\b(?:propos[eé][eés]*|prévu\w*|hypoth[eè]se|prévision|à implémenter|planned|proposal|proposed|todo|wip)\b", re.I)
THEMES = (
    ("culture", r"\b(?:rituels?|rites?|coutumes?|tabous?|clans?|traditions?|factions?|customs?|creeds?|guildes?|guilds?)\b"),
    ("perception", r"\b(?:entendre|apercevoir|témoin|audible|signaux|vision|witness|sight|can see|can hear)\b"),
    ("accès", r"\b(?:itinéraire|clé|clef|passage|verrou|raccourci|traversée|requires|needs|shortcut|gate|unlock)\b"),
    ("chronologie", r"\b(?:lorsque|avant|après|ensuite|préalable|before|after|during|prerequisite)\b"),
)
BOUTON = re.compile(r"""(?:is_action_(?:just_)?(?:pressed|released)|Get(?:Button(?:Down|Up)?|Axis)|BindAction|actionPressed|isActionDown|wasPressed|input\.on)\s*\(\s*(?:TEXT\()?\s*["']([\w.-]+)["']""", re.I)
FONCTION = re.compile(r"(?:\b(?:def|func|fn|function|fun)\s+|\b(?:public|private|protected|internal|static|void|bool|int|float)\s+(?:[\w<>,.?]+\s+){0,4})("+NOM+r")\s*\(")
FLECHE = re.compile(r"\b(?:let|var|const)\s+("+NOM+r")\s*=\s*(?:async\s*)?\([^)]{0,500}\)\s*(?::[^=]{1,60})?=>")
APPEL = re.compile(r"\b("+NOM+r")\s*\(")
DECL = re.compile(r"""(?:^|[\s{,])(?:actionId|abilityId|weaponId|gearId|action|verb|capability)\s*[:=]\s*["']([\w.-]+)["']""")
PONCT = re.compile(r"^[\s/*#>•-]+")
ACCES = re.compile(r"""(?:^|,)\s*["']?(from|to|gate|de|vers)["']?\s*:\s*(?:["']([^"']{1,150})["']|(null)\b)(?=\s*(?:,|$))""")
LIEN = re.compile(r"""\b(?:from|de)["']?\s*:""")
CIBLE = re.compile(r"""\b(?:to|vers)["']?\s*:""")
MODES = ["test", "déclaré", "entrée", "implémentation", "confirmé", "interdit"]


def _exiger(ok, message):
    if not ok:
        raise ValueError(message)


def _nom(s):
    _exiger(isinstance(s, str) and s.strip() and len(s) <= 300, "Nom vide ou trop long")
    return s.strip()


def _valeur(v):
    _exiger(type(v) in (str, bool, int, float), "Valeur de règle non scalaire")
    return _nom(v if isinstance(v, str) else json.dumps(v, allow_nan=False))


def _instant(d):
    if d is None:
        return None
    d = _valeur(d)
    if re.fullmatch(r"-?\d{1,9}", d):
        return (int(d), 0, 0)
    _exiger(re.fullmatch(r"\d{4}-\d\d-\d\d", d), "Date attendue en année entière ou AAAA-MM-JJ")
    v = date.fromisoformat(d)
    return (v.year, v.month, v.day)


def _autorise(n):
    p = Path(n)
    return (not p.is_absolute() and not p.drive and p.suffix.lower() in EXTENSIONS
            and not n.endswith((".min.js", ".map", "package-lock.json"))
            and not SECRET.search(p.as_posix())
            and all(not x.startswith(".") and cle(x) not in CACHES for x in p.parts))


def _chemins(root, sources, erreurs):
    if sources:
        noms = set()
        for path in sources:
            n = Path(path).as_posix()
            if _autorise(n):
                noms.add(n)
            else:
                erreurs.append("Source refusée · " + Path(n).name)
        return sorted(noms)
    noms = []
    for dossier, dirs, fichiers in os.walk(root, followlinks=False,
                                          onerror=lambda e: erreurs.append("Répertoire inaccessible")):
        d = Path(dossier)
        dirs[:] = sorted(n for n in dirs if not n.startswith(".") and cle(n) not in CACHES
                         and not (d/n).is_symlink() and (d/n).resolve().is_relative_to(root))
        for nom in fichiers:
            relatif = (d/nom).relative_to(root).as_posix()
            if _autorise(relatif) and not (d/nom).is_symlink():
                noms.append(relatif)
    def ordre(n):
        score = next((i for i, pattern in enumerate(PRIORITE) if re.search(pattern, cle(n))), 2)
        return score, bool(TEST.search(n)), n.count("/"), n
    return sorted(noms, key=ordre)


def _vide():
    return dict(regles=[], reperes=[], chronologie=[], actions={},
                carte=dict(lieux=[], liaisons=[], incertitudes=[]))


def _action(r, nom, nature, preuve, requiert=()):
    nom = _nom(nom)
    a = r["actions"].setdefault(nom, dict(niveau=nature, indices=[], requiert=[]))
    if MODES.index(nature) > MODES.index(a["niveau"]):
        a["niveau"] = nature
    a["requiert"] = liste(a["requiert"] + liste(requiert, nom), nom)
    indice = dict(preuve, nature=nature)
    if not any((i["fichier"], i["nature"]) == (indice["fichier"], nature) for i in a["indices"]):
        a["indices"].append(indice)


def _loi(r, k, v, preuve):
    r["regles"].append(dict(cle=_nom(k), valeur=_valeur(v), **preuve))


def _date(r, nom, instant, avant, preuve):
    _instant(instant)
    r["chronologie"].append(dict(id=_nom(nom), date=instant, apres=liste(avant, "apres"), **preuve))


def _texte(r, nom, texte):
    for i, brut in enumerate(texte.splitlines(), 1):
        ligne = PONCT.sub("", brut[:800]).strip().replace("**", "").strip("| ")
        preuve = dict(fichier=nom, ligne=i)
        m = REGLE.match(ligne)
        action = re.match(r"^(?:action|capacité|ability|verbe|verb)\s*[:=]\s*([\w.-]+)\s*$", ligne, re.I)
        evenement = DATE.match(ligne)
        if PROJET.search(ligne):
            r["reperes"].append(dict(nature="proposition", **preuve))
        elif m:
            _loi(r, *m.groups(), preuve)
        elif action:
            _action(r, action[1], "déclaré", preuve)
        elif evenement:
            try:
                _date(r, evenement[2], evenement[1], [], preuve)
            except ValueError:
                r["reperes"].append(dict(nature="date à confirmer", **preuve))
        elif SENS.search(ligne):
            # La prose libre renvoie au passage, sans transformer une croyance en loi.
            r["reperes"].append(dict(nature="règle possible", **preuve))
        else:
            for nature, motif in THEMES:
                if re.search(motif, ligne, re.I):
                    r["reperes"].append(dict(nature=nature, **preuve))
                    break


def _json(r, nom, obj, strict=False):
    if not isinstance(obj, dict):
        _exiger(not strict, "Profil attendu sous forme d’objet")
        return
    if strict:
        permis = "titre roles lieux registres regles canon actions verbes interdits chronologie carte".split()
        _exiger(set(obj) <= set(permis), "Champ de profil inconnu")
    def ref(*chemin):
        return dict(fichier=nom, ligne=None, pointeur="/" + "/".join(
            str(s).replace("~", "~0").replace("/", "~1") for s in chemin))
    for k in ("regles", "canon", "rules"):
        valeurs = obj.get(k, {})
        if isinstance(valeurs, dict):
            for nom_regle, val in valeurs.items():
                if strict or isinstance(val, (str, int, float)):
                    _loi(r, nom_regle, val, ref(k, nom_regle))
        elif strict:
            raise ValueError("Objet de règles attendu")
    for k in ("actions", "verbes", "abilities", "interdits"):
        data = obj.get(k, [])
        if not isinstance(data, (list, dict)):
            _exiger(not strict, "Actions invalides")
            continue
        for key, a in (data.items() if isinstance(data, dict) else enumerate(data)):
            if isinstance(a, str) and isinstance(key, int):
                n, a = a, {}
            elif isinstance(a, dict):
                n = a.get("id", a.get("name", key))
            elif strict:
                raise ValueError("Action invalide")
            else:
                continue
            if strict:
                _exiger(set(a) <= {"id", "requiert", "confirme", "interdit"}, "Champ d’action inconnu")
                for f in ("confirme", "interdit"):
                    _exiger(type(a.get(f, False)) is bool, "Confirmation ou interdit invalide")
            if not isinstance(n, str) and not strict:
                continue
            mode = "interdit" if k == "interdits" or a.get("interdit") is True else (
                "confirmé" if strict and a.get("confirme") is True else "déclaré")
            _action(r, n, mode, ref(k, key), a.get("requiert", a.get("requires", [])))
    for k in ("chronologie", "timeline"):
        elements = obj.get(k, [])
        if not isinstance(elements, list):
            _exiger(not strict, "Liste d’événements attendue")
            continue
        for i, ev in enumerate(elements):
            if not isinstance(ev, dict) or "id" not in ev:
                _exiger(not strict, "Événement sans identifiant")
                continue
            if strict:
                _exiger(set(ev) <= {"id", "date", "apres"}, "Champ de chronologie inconnu")
            _date(r, ev["id"], ev.get("date"), ev.get("apres", ev.get("after", [])), ref(k, i))
    if "carte" in obj or ("nodes" in obj and "edges" in obj) or ("lieux" in obj and "liaisons" in obj):
        plan = obj.get("carte", obj)
        _exiger(isinstance(plan, dict), "Carte invalide")
        avant = ["carte"] if "carte" in obj else []
        arcs = "liaisons" if "liaisons" in plan else "edges"
        r["carte"] = importer(plan, lambda i: ref(*avant, arcs, i), strict)

def _liaisons_code(r, nom, source):
    """Objets de connexions JS/TS statiques, sans évaluer les expressions du jeu."""
    lignes = [m.start() for m in re.finditer("\n", source)]
    lieux = set()
    for m in re.finditer(r"\{([^{}]{1,950})\}", source):
        s = m[1]
        if not LIEN.search(s) or not CIBLE.search(s):
            continue
        props = {k: v if not nul else None for k, v, nul in ACCES.findall(s)}
        de, vers = props.get("from", props.get("de")), props.get("to", props.get("vers"))
        if not de or not vers:
            continue
        if not re.search(r"\b(?:gate|shortcut|condition|requires?|requiert)\b", s) and not re.search(
                r"layout|level|world|map|cart|liaison|connection|graph|rooms?|edges", nom + source[max(0, m.start()-140):m.start()], re.I):
            continue
        ligne = bisect_right(lignes, m.start()) + 1
        conditions = [props["gate"]] if props.get("gate") else []
        possible = True
        if re.search(r"\bgate\b", s) and "gate" not in props:
            possible = False
        for mot in ("requires", "requiert"):
            if re.search(r"\b"+mot+r"\b", s):
                req = re.search(r"""\b"""+mot+r"""["']?\s*:\s*\[([^\]]*)\]""", s)
                if not req or re.sub(r"""["'][\w.:-]+["']|[\s,]""", "", req[1]):
                    possible = False
                else:
                    conditions += re.findall(r"""["']([\w.:-]+)["']""", req[1])
        noms = set(re.findall(r"""(?:^|,)\s*["']?(\w+)["']?\s*:""", s))
        autorises = set("id de vers from to gate shortcut distance action requires requiert".split())
        if not possible or noms - autorises or "..." in s:
            r["carte"]["incertitudes"].append(f"{nom} · ligne {ligne} à relire")
            continue
        lieux.update((de, vers))
        r["carte"]["liaisons"].append(dict(de=de, vers=vers, requiert=sorted(set(conditions)),
                                             fichier=nom, ligne=ligne))
    r["carte"]["lieux"] = sorted(lieux)


def _corps(lignes, i, f, ext):
    """S'arrêter à la fin de la signature plutôt qu'au premier retour à la ligne."""
    extrait = " ".join(l.strip()[:500] for l in lignes[i:i+28])[:3200]
    if re.search(r"\b(?:declare|abstract|extern)\b", extrait[:f.start(1)]):
        return False
    debut = extrait.find("(", f.end(1))
    if debut == -1:
        return False
    profondeur = 0
    chaine = None
    echappe = False
    for pos in range(debut, len(extrait)):
        c = extrait[pos]
        if chaine:
            if c == chaine and not echappe:
                chaine = None
            echappe = c == "\\" and not echappe
        elif c in "\"'`":
            chaine = c
        elif c == "(":
            profondeur += 1
        elif c == ")":
            profondeur -= 1
            if profondeur == 0:
                break
    else:
        return False
    corps = extrait[pos+1:].lstrip()
    if ext in {".py", ".gd", ".gdscript"}:
        m = re.match(r"(?:->[^:]+)?:", corps)
        corps = corps[m.end():].lstrip() if m else ""
    elif ext == ".lua":
        return bool(corps and not re.match(r"end\b", corps))
    else:
        # Retours TS simples, génériques, unions et objets littéraux.
        m = re.match(r"(?::(?:[^;{}]|\{[^{}]*\}(?=\s*(?:\||\{))){1,420})?\s*(?:=>|\{)", corps)
        if not m:
            # Go, Rust, Kotlin et méthodes Java avec annotation de retour.
            m = re.match(r"(?:->\s*[\w:,<>\s]+|[\w.]+|throws\s+[\w,. ]+)?\s*\{", corps)
        if not m:
            return False
        corps = corps[m.end():].lstrip()
        if m[0].endswith("=>") and corps.startswith("{"):
            corps = corps[1:].lstrip()
    return bool(corps and not re.match(r"\}|pass\b|\.\.\.|raise NotImplementedError\b|"
                                       r"throw new NotImplementedException|throw new Error\(.not implemented", corps, re.I))


def _code(r, nom, source, test):
    ext = Path(nom).suffix.lower()
    if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cs", ".cpp", ".java", ".rs", ".kt", ".go", ".swift", ".h", ".hpp"}:
        source = re.sub(r"/\*.*?\*/", lambda m: "\n"*m[0].count("\n"), source, flags=re.S)
        source = re.sub(r"//[^\n]*", "", source)
    if not test and ext in {".ts", ".tsx", ".js", ".jsx", ".mjs"}:
        _liaisons_code(r, nom, source)
    lignes = source.splitlines()
    for i, ligne in enumerate(lignes):
        s = ligne.strip()
        if not s or s.startswith(("#", "--", "//", "/*", "*")) or len(s) > 2500:
            continue
        ref = dict(fichier=nom, ligne=i+1)
        if test:
            for appel in APPEL.findall(s):
                if appel not in {"if", "while", "for", "test", "it", "describe", "expect", "assert", "require", "print"}:
                    _action(r, appel, "test", ref)
            continue
        for n in BOUTON.findall(s):
            _action(r, n, "entrée", ref)
        if ext == ".ini":
            for n in re.findall(r'ActionName\s*=\s*"([\w.-]+)"', s):
                _action(r, n, "entrée", ref)
        for n in DECL.findall(s):
            _action(r, n, "déclaré", ref)
        if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs"}:
            for n in re.findall(r"""(?:[Aa]ction|[Aa]bility|[Gg]ear|[Ww]eapon)s?\.includes\(["']([\w.-]+)["']\)""", s):
                _action(r, n, "déclaré", ref)
        f = FONCTION.search(s) or FLECHE.search(s)
        if not f or s.startswith(('"', "'", '`')):
            continue
        impl = _corps(lignes, i, f, ext)
        _action(r, f[1], "implémentation" if impl else "déclaré", ref)


def _fusion(r, lot):
    for k in ("regles", "reperes", "chronologie"):
        r[k].extend(lot[k])
    for n, a in lot["actions"].items():
        for i in a["indices"]:
            _action(r, n, i["nature"], i, a["requiert"])
    c, ajout = r["carte"], lot["carte"]
    conflits = set(c["lieux"]) & set(ajout["lieux"])
    if conflits and c["liaisons"] and ajout["liaisons"]:
        c["incertitudes"].append("Plusieurs cartes partagent des lieux. Isoler la carte concernée ou fournir un profil.")
    c["lieux"] = sorted(set(c["lieux"] + ajout["lieux"]))
    for k in ("liaisons", "incertitudes"):
        c[k].extend(ajout[k])


def _consistance(r):
    def conflit(motif, preuves):
        r["conflits"].append(dict(motif=motif, indices=preuves))
    groupes = defaultdict(list)
    for loi in r["regles"]:
        groupes[cle(loi["cle"])].append(loi)
    for k, ensemble in groupes.items():
        if len({cle(v["valeur"]) for v in ensemble}) > 1:
            conflit("Règle divergente · " + k, ensemble)
    dates, refs, suite, entrees = {}, defaultdict(list), defaultdict(set), defaultdict(set)
    for e in r["chronologie"]:
        nom = e["id"]
        refs[nom].append(e)
        if e["date"] is not None:
            temps = _instant(e["date"])
            if nom in dates and dates[nom] != temps:
                conflit("Dates divergentes · " + nom, list(refs[nom]))
            dates[nom] = temps
        for avant in e["apres"]:
            suite[avant].add(nom)
            entrees[nom].add(avant)
    for avant, suivants in suite.items():
        if avant not in refs:
            r["incertitudes"].append("Événement antérieur absent · " + avant)
        for suivant in suivants:
            if avant in dates and suivant in dates:
                a, b = dates[avant], dates[suivant]
                if a[0] > b[0] or (a[1] and b[1] and a > b):
                    conflit("Chronologie inversée", refs[avant] + refs[suivant])
    file = deque(sorted(n for n in set(refs) | set(suite) if not entrees[n]))
    while file:
        n = file.popleft()
        for suivant in sorted(suite[n]):
            entrees[suivant].discard(n)
            if not entrees[suivant]:
                file.append(suivant)
    cycle = [e for n, restants in entrees.items() if restants for e in refs[n]]
    if cycle:
        conflit("Cycle de chronologie", cycle)
    r["chronologie"].sort(key=lambda e: (e["date"] is None, _instant(e["date"]), e["id"]))
    for a in r["actions"].values():
        if {"interdit", "confirmé"} <= {i["nature"] for i in a["indices"]}:
            conflit("Action à la fois autorisée et interdite", a["indices"])


def analyser(racine, sources=(), limite=128, profil=None, *, exclure=()):
    """Les chemins explicitement demandés sont relatifs au dossier du projet."""
    root = Path(racine).resolve()
    _exiger(root.is_dir(), "Dossier de projet introuvable")
    _exiger(type(limite) is int and limite > 0, "Limite positive attendue")
    _exiger(isinstance(sources, (list, tuple, set)), "Collection de chemins attendue")
    r = dict(_vide(), lus=[], non_lus=[], conflits=[], incertitudes=[])
    fichiers = _chemins(root, sources, r["non_lus"])
    a_exclure = {Path(p).resolve() for p in exclure}
    if isinstance(profil, (Path, str)):
        a_exclure.add(Path(profil).resolve())
    if a_exclure:
        fichiers = [n for n in fichiers if (root/n).resolve() not in a_exclure]
    r["hors_limite"] = fichiers[limite:]
    for n in fichiers[:limite]:
        lot = _vide()
        try:
            path = root/n
            _exiger(not path.is_symlink() and path.resolve() == path, "Lien symbolique refusé")
            brut = contenu(root, n)
            ext = path.suffix.lower()
            test = bool(TEST.search(n) or re.search(r"(?:^|/)test[_-]|[._-]test\.", n, re.I))
            if ext == ".json" and not test:
                _json(lot, n, lire_json(brut))
            elif ext in DOCS and not test:
                _texte(lot, n, brut)
            elif ext != ".json" and ext not in DOCS:
                _code(lot, n, brut, test)
            _fusion(r, lot)
            r["lus"].append(n)
        except (ValueError, TypeError, RecursionError, RuntimeError, OSError, OverflowError) as e:
            r["non_lus"].append(f"{n} · {type(e).__name__}")
    if profil is not None:
        lot = _vide()
        if isinstance(profil, (str, Path)):
            p = Path(profil)
            donnees = lire_json(p.read_text(encoding="utf-8-sig"))
            nom = p.name
        else:
            donnees, nom = profil, "profil fourni"
        _json(lot, nom, donnees, strict=True)
        if "carte" in donnees:
            r["carte"] = _vide()["carte"]
            r["carte"]["source_profil"] = nom
        _fusion(r, lot)
    _consistance(r)
    r["incertitudes"].extend(r["carte"]["incertitudes"])
    r["statut"] = ("conflit" if r["conflits"] else "partiel" if
                   r["non_lus"] or r["hors_limite"] or r["incertitudes"] else
                   "lu" if r["lus"] or profil else "vide")
    return r

def synthese(rapport):
    """Statistiques à partager à la place du rapport détaillé."""
    r = rapport
    bilan = {k: len(r[k]) for k in ("lus", "non_lus", "hors_limite", "regles", "reperes", "chronologie",
                                      "conflits", "actions", "incertitudes")}
    bilan.update(statut=r["statut"], niveaux={k: sum(a["niveau"] == k for a in r["actions"].values())
                                             for k in MODES},
                 lieux=len(r["carte"]["lieux"]), liaisons=len(r["carte"]["liaisons"]))
    return bilan


def verifier(rapport, besoin):
    """Une compatibilité porte sur les hypothèses explicites, jamais sur une partie entière."""
    _exiger(isinstance(besoin, dict) and set(besoin) <=
            set("regles actions acquis depart arrivee retour apres avant".split()), "Besoin inconnu")
    erreurs, inconnues, voyage = [], [], None
    if rapport["statut"] != "lu":
        inconnues.append("Rapport " + rapport["statut"] + " · revoir les limites")
    if not any(besoin.get(k) for k in ("regles", "actions", "depart", "apres", "avant")):
        inconnues.append("Aucune contrainte à vérifier")
    acquis = liste(besoin.get("acquis", []), "acquis")
    lois = besoin.get("regles", {})
    _exiger(isinstance(lois, dict), "Règles attendues sous forme d’objet")
    for nom, v in lois.items():
        _nom(nom)
        presentes = {cle(q["valeur"]) for q in rapport["regles"] if cle(q["cle"]) == cle(nom)}
        if not presentes or len(presentes) > 1:
            inconnues.append("Règle absente ou divergente · " + nom)
        elif cle(_valeur(v)) not in presentes:
            erreurs.append("Règle contraire · " + nom)
    for nom in liste(besoin.get("actions", []), "actions"):
        a = rapport["actions"].get(nom)
        if not a:
            inconnues.append("Action absente · " + nom)
            continue
        if a["niveau"] == "interdit":
            erreurs.append("Action interdite · " + nom)
        elif a["niveau"] != "confirmé":
            natures = {v["nature"] for v in a["indices"]}
            if not {"entrée", "implémentation"} <= natures:
                inconnues.append("Entrée et implémentation à rapprocher · " + nom)
        if "acquis" in besoin or a["requiert"]:
            manque = sorted(set(a["requiert"]) - set(acquis))
            if manque:
                (erreurs if "acquis" in besoin else inconnues).append(
                    "Prérequis de " + nom + " · " + ", ".join(manque))
    for nom in liste(besoin.get("apres", []), "apres") + liste(besoin.get("avant", []), "avant"):
        if not any(e["id"] == nom for e in rapport["chronologie"]):
            inconnues.append("Événement absent · " + nom)
        elif "acquis" not in besoin:
            inconnues.append("État chronologique inconnu · " + nom)
        elif ((nom in besoin.get("apres", []) and nom not in acquis)
              or (nom in besoin.get("avant", []) and nom in acquis)):
            erreurs.append("Étape hors chronologie · " + nom)
    if {"depart", "arrivee", "retour"} & set(besoin):
        voyage = trajet(rapport["carte"], besoin.get("depart"), besoin.get("arrivee"),
                        acquis, besoin.get("retour", False))
        if voyage["statut"] != "possible":
            if voyage["statut"] == "bloqué" and "acquis" in besoin and rapport["statut"] == "lu":
                erreurs.append(voyage["motif"])
            else:
                inconnues.append(voyage["motif"])
    return dict(statut="incompatible" if erreurs else "à vérifier" if inconnues else "compatible",
                conflits=erreurs, a_verifier=inconnues, trajet=voyage)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("racine", type=Path)
    cli.add_argument("--source", action="append", default=[])
    cli.add_argument("--profil", type=Path)
    cli.add_argument("--besoin", type=Path)
    cli.add_argument("--limite", type=int, default=128)
    cli.add_argument("--synthese", action="store_true", help="Uniquement des compteurs et les statuts")
    a = cli.parse_args()
    try:
        if a.besoin and a.profil and a.profil.resolve() == a.besoin.resolve():
            cli.error("Séparer le profil de référence du besoin à éprouver")
        r = analyser(a.racine, a.source, a.limite, a.profil, exclure=[a.besoin] if a.besoin else [])
        reponse = synthese(r) if a.synthese else r
        if a.besoin:
            verdict = verifier(r, lire_json(a.besoin.read_text(encoding="utf-8-sig")))
            reponse["verification"] = verdict["statut"] if a.synthese else verdict
        print(json.dumps(reponse, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, RecursionError, RuntimeError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
