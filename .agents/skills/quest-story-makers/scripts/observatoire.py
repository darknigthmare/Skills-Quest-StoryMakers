"""Analyser les observations locales consenties de l’Atlas. Une session par fichier."""
import argparse
from collections import Counter
import json
from pathlib import Path
from depot import lire_json
from repertoire import exiger

EVENEMENTS = ("offre","accepter","ignorer","quitter","reprendre","passer_dialogue",
              "observer","agir","retenter","echouer","detour","voie_a","voie_b",
              "retour","souvenir_juste","souvenir_autre","incertain")
ORIGINES = ("lecture","navigation","miroirs")


def analyser(d):
    exiger(isinstance(d,dict) and set(d)=={"format","accord","origine","journal"}
           and d["format"]=="detroits-1" and d["accord"] is True and d["origine"] in ("essai","automate"),
           "Journal non reconnu ou consentement absent")
    journal=d["journal"]
    exiger(isinstance(journal,list) and len(journal)<=5000, "Maximum de 5 000 événements")
    precedent=-1
    compteurs,attentes,delais={},{},{}
    for e in journal:
        exiger(isinstance(e,dict) and set(e)=={"ms","id","scene","fait"},"Événement fermé attendu")
        t,m,s,f=e["ms"],e["id"],e["scene"],e["fait"]
        exiger(type(t) is int and precedent<=t and 0<=t<=604800000,"Temps relatif incohérent")
        precedent=t
        exiger(isinstance(m,str) and m in {f"Q{i:03d}" for i in range(1,101)} and s in ORIGINES
               and f in EVENEMENTS,"Mission, scène ou geste inconnu")
        exiger(s=="lecture" or (s=="navigation" and m in ("Q002","Q003")) or
               (s=="miroirs" and m in ("Q001","Q003")), "Scène étrangère à la mission")
        k=m+" · "+s
        c=compteurs.setdefault(k,Counter())
        c[f]+=1
        if f in ("offre","reprendre","accepter"):
            attentes.clear()
            attentes[k]=t
        if f in ("agir","voie_a","voie_b") and k in attentes:
            delais.setdefault(k,[]).append(t-attentes.pop(k))
        if f in ("ignorer","quitter"):
            attentes.pop(k,None)
    bilans=[]
    for k,c in compteurs.items():
        pistes=[]
        if c["ignorer"] or c["quitter"]:
            pistes.append("Rejouer l’accroche avec un seul indice. Demander ce que la personne a compris.")
        if c["echouer"] or c["retenter"]:
            pistes.append("Observer si la reprise change la tactique ou oblige à refaire le même trajet.")
        if c["incertain"] or c["souvenir_autre"]:
            pistes.append("Montrer la conséquence dans le lieu puis poser la question plus tard.")
        if c["passer_dialogue"]:
            pistes.append("Vérifier si l’action reste compréhensible après avoir coupé la réplique.")
        if c["detour"]:
            pistes.append("Observer le trajet de côté avant de le considérer comme un problème.")
        bilans.append(dict(scene=k,evenements=dict(c),premier_geste_ms=delais.get(k,[]),
                           souvenirs_repondus=c["souvenir_juste"]+c["souvenir_autre"]+c["incertain"],
                           a_revoir=pistes))
    return dict(origine=d["origine"],evenements=len(journal),bilans=bilans,
                limites="Actions observées uniquement. Une fermeture de page non enregistrée reste inconnue.")


def charger(n):
    p=Path(n)
    exiger(p.stat().st_size<=2000000,"Fichier trop volumineux")
    return lire_json(p.read_text(encoding="utf-8-sig"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("journaux",type=Path,nargs="+")
    a=cli.parse_args()
    try:
        sorties={"essai":[],"automate":[]}
        for f in a.journaux:
            r=analyser(charger(f))
            sorties[r["origine"]].append(r)
        print(json.dumps(sorties,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc:
        cli.error(str(exc))
