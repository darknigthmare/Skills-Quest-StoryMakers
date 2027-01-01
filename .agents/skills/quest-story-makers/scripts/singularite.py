"""Relire une mission, tester ses variantes et ne retenir que les voies soutenues par le projet."""
import argparse
from copy import deepcopy
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
from depot import lire_json
from identite import cle
from repertoire import exiger

QUOTA = re.compile(r"\b(?:compt(?:er|ez|e)|count|kill|collect|gather|ramass\w*|collect\w*|recuper\w*|elimin\w*|tuer|tuez|recolt\w*|trouv\w*|chercher|abatt\w*)\s+(?:(?:les|des|the|exactement)\s+)?(?:\d+|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|plusieurs|five|three|ten|all|tous|toutes)\b")
COMPTAGE = re.compile(r"\b(?:compter|comptez|count|denombrer|recenser)\b")
PRIME = re.compile(r"(?:[+\d ]*|recevoir |gagner |earn |gain )\d*\s*(?:points?|cr[eé]dits?|exp|xp|po|or|gold|monnaie|butin|coins?)[ .!]*$")
CHAMPS = "id titre role lieu amorce obstacle absence".split()
VOIE = "id geste texte effet retour".split()


def charger(n):
    p=Path(n)
    exiger(p.stat().st_size<=2000000,"Fichier de conception trop lourd.")
    return lire_json(p.read_text(encoding="utf-8-sig"))


def chaine(v):
    return isinstance(v,str) and 0<len(v.strip())<=2000


def termes(liste):
    return isinstance(liste,list) and all(chaine(v) for v in liste) and len(liste)==len(set(liste))


def valider(s):
    exiger(isinstance(s,dict) and all(chaine(s.get(k)) for k in CHAMPS),"Fiche incomplète · "+" ".join(CHAMPS))
    exiger(set(s)<=set(CHAMPS+["noms","regles","indices","voies","famille","apres","avant"]),"Champ de fiche inconnu")
    exiger(isinstance(s.get("regles",{}),dict) and all(chaine(k) and chaine(v)
           for k,v in s.get("regles",{}).items()),"Règles attendues en texte")
    for k in ("noms","indices","apres","avant"):
        exiger(termes(s.get(k,[])),k+" · liste de textes distincts attendue")
    exiger(isinstance(s.get("voies"),list) and 0<len(s["voies"])<=64,"Une à 64 voies par scène")
    ids=set()
    for v in s["voies"]:
        exiger(isinstance(v,dict) and all(chaine(v.get(k)) for k in VOIE) and
               set(v)<=set(VOIE+["vers","requiert","retour_requis","deduction","perte","regles"]),
               "Voie invalide · "+" ".join(VOIE))
        exiger(v["id"] not in ids, "Voie en double")
        ids.add(v["id"])
        for k in ("vers","deduction","perte"):
            exiger(k not in v or chaine(v[k]),"Texte attendu · "+k)
        exiger(type(v.get("retour_requis",False)) is bool and
               (not v.get("retour_requis") or "vers" in v),"Destination requise pour le retour")
        exiger(termes(v.get("requiert",[])),"Conditions invalides")
        exiger(isinstance(v.get("regles",{}),dict) and all(chaine(k) and chaine(t)
               for k,t in v.get("regles",{}).items()),"Règles de voie invalides")
        exiger(all(k not in s.get("regles",{}) or s["regles"][k]==t for k,t in v.get("regles",{}).items()),
               "Deux valeurs de la même règle dans la scène et la voie")
    return s


def masque(s,txt):
    # Remplacer explicitement les noms propres. Conserver verbes, effets et contraintes.
    x=cle(txt)
    for nom in sorted([s["role"],s["lieu"],*s.get("noms",[])],key=len,reverse=True):
        x=re.sub(r"(?<!\w)"+re.escape(cle(nom))+r"(?!\w)","@",x)
    return " ".join(re.findall(r"[\w@]+",x))


def empreinte(s):
    return sorted(masque(s," ".join(v[k] for k in ("texte","effet","retour"))) for v in s["voies"])


def diagnostic(s,autres=()):
    valider(s)
    signaux=[]
    def signal(code,detail,essai,voie=None):
        signaux.append(dict(code=code,detail=detail,essai=essai,voie=voie))
    if not s.get("indices"):
        signal("hors_monde","Aucun signe local déclaré.","Enlever le journal. Quelle trace attire l’attention ?")
    if len({masque(s,x["effet"]+" "+x["retour"]) for x in s["voies"]})<len(s["voies"]):
        signal("convergence","Deux décisions ont le même effet immédiat et le même retour.",
               "Jouer chaque voie puis revenir sur le lieu. Fusionner les doublons ou écrire la différence.")
    for v in s["voies"]:
        texte=cle(v["texte"])
        if (QUOTA.search(texte) or COMPTAGE.search(texte)) and not (
               v.get("deduction") and v.get("perte") and cle(v["deduction"])!=cle(v["perte"])):
            signal("quota","Une quantité remplace peut-être une décision.",
                   "Changer le nombre. Quelle déduction, contrainte physique ou stratégie disparaît ?",v["id"])
        if PRIME.fullmatch(cle(v["effet"])) and PRIME.fullmatch(cle(v["retour"])):
            signal("prime","La prime constitue les deux conséquences.",
                   "Retirer la prime. Qu’est-ce que cet acte permet encore ?",v["id"])
        if cle(v["effet"])==cle(s["absence"]) and cle(v["retour"])==cle(s["absence"]):
            signal("inaction","Même effet que si le joueur partait.",
                   "Montrer qui intervient à sa place et ce que cette personne ne peut pas faire.",v["id"])
    e=empreinte(s)
    for o in autres:
        valider(o)
        a=empreinte(o)
        ratio=SequenceMatcher(None,"\n".join(e),"\n".join(a),autojunk=False).ratio()
        if e==a or (len(e)==len(a) and ratio>=0.88):
            signal("permutation","Actions et retours très proches de "+o["id"]+" après retrait des noms.",
                   "Échanger les lieux. Quelle loi rend une solution impossible dans le second monde ?")
    if not s.get("regles") and not any(v.get("vers") or v.get("requiert") or v.get("regles") for v in s["voies"]):
        signal("indifferent","Aucune dépendance au monde n’est démontrée.",
               "Changer la capacité, le témoin ou une règle du lieu et comparer les voies restantes.")
    return signaux


def composer(s,rapport,acquis=(),autres=()):
    """Contrôler chaque voie séparément. Ne jamais inventer un accès pour combler un manque."""
    from univers import verifier
    alertes=diagnostic(s,autres)
    exiger(isinstance(acquis,(tuple,list,set,frozenset)) and all(chaine(x) for x in acquis),"Acquis invalides")
    disponibles, ecarts=[],[]
    for v in s["voies"]:
        manque=sorted(set(v.get("requiert",[]))-set(acquis))
        if manque:
            ecarts.append(dict(id=v["id"],raison="prérequis absent",motifs=manque))
            continue
        besoin=dict(actions=[v["geste"]],regles={**s.get("regles",{}),**v.get("regles",{})},
                    acquis=sorted(set(acquis)))
        for date in ("apres","avant"):
            if s.get(date):
                besoin[date]=s[date]
        if v.get("vers"):
            besoin.update(depart=s["lieu"],arrivee=v["vers"],retour=v.get("retour_requis",False))
        bilan=verifier(rapport,besoin)
        if bilan["statut"]!="compatible":
            ecarts.append(dict(id=v["id"],raison=bilan["statut"],
                               motifs=bilan["conflits"]+bilan["a_verifier"]))
            continue
        if bilan.get("trajet") and bilan["trajet"]["statut"]!="possible":
            ecarts.append(dict(id=v["id"],raison="accès à revoir",motifs=[bilan["trajet"]["statut"]]))
            continue
        disponibles.append(dict(id=v["id"],texte=v["texte"],effet=v["effet"],retour=v["retour"],
                                 trajet=(bilan.get("trajet") or {}).get("chemin",[])))
    # Ne pas masquer des défauts de conception derrière une route facultative fermée.
    arbitrage=[a for a in alertes if not a["voie"] or any(d["id"]==a["voie"] for d in disponibles)]
    incomplet=rapport.get("statut") in ("partiel","vide") or bool(rapport.get("non_lus") or rapport.get("hors_limite"))
    conflit=bool(rapport.get("conflits")) or rapport.get("statut")=="conflit"
    if conflit:
        etat="suspendu"
    elif not disponibles:
        etat="à vérifier" if any(x["raison"]=="à vérifier" for x in ecarts) else "suspendu"
    elif arbitrage:
        etat="à retravailler"
    elif incomplet or any(x["raison"]=="à vérifier" for x in ecarts):
        etat="à vérifier"
    else:
        etat="proposable"
    scene=None
    if etat=="proposable":
        scene=dict(titre=s["titre"],amorce=s["amorce"],indices=s.get("indices",[]),
                   obstacle=s["obstacle"],choix=[{"id":x["id"],"texte":x["texte"]} for x in disponibles])
    return dict(id=s["id"],statut=etat,scene=scene,voies=disponibles,ecartees=ecarts,
                a_revoir=alertes,absence=s["absence"],sources_partielles=incomplet,conflit=conflit)


def eprouver(s,rapport,acquis):
    """Retirer un acquis à la fois et confronter la scène au même monde sans ses lois."""
    def bilan(r,a):
        d=composer(s,r,a)
        return dict(statut=d["statut"],voies=[v["id"] for v in d["voies"]])
    normal=bilan(rapport,acquis)
    variantes=[]
    for k in sorted(set(acquis)):
        variantes.append(dict(sans=k,**bilan(rapport,set(acquis)-{k})))
    r=deepcopy(rapport)
    r["regles"]=[]
    return dict(normal=normal,retraits=variantes,sans_regles=bilan(r,acquis),
                a_essayer="Rejouer les chemins modifiés avec une sauvegarde antérieure au déblocage.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    p.add_argument("--autre",action="append",default=[],type=Path)
    p.add_argument("--projet",type=Path)
    p.add_argument("--source",action="append",default=[])
    p.add_argument("--profil",type=Path)
    p.add_argument("--acquis",action="append",default=[])
    p.add_argument("--essais",action="store_true")
    args=p.parse_args()
    try:
        if args.profil and args.profil.resolve()==args.scene.resolve():
            p.error("Séparer la scène et le profil.")
        s=charger(args.scene)
        autres=[charger(t) for t in args.autre]
        if args.projet or args.profil:
            from univers import analyser
            if args.projet:
                r=analyser(args.projet,sources=args.source,profil=args.profil,exclure=[args.scene,*args.autre])
            else:
                import tempfile
                with tempfile.TemporaryDirectory() as t:
                    r=analyser(t,profil=args.profil)
            reponse=composer(s,r,args.acquis,autres)
            if args.essais:
                reponse["essais"]=eprouver(s,r,args.acquis)
        else:
            exiger(not(args.source or args.acquis or args.essais),"Donner un projet ou un profil pour simuler.")
            reponse=dict(a_revoir=diagnostic(s,autres),statut="lecture éditoriale seule")
        print(json.dumps(reponse,ensure_ascii=False,indent=2))
    except (ValueError,OSError,TypeError,KeyError) as exc:
        p.error(str(exc))
