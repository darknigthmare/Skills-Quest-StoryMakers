"""Paiement conditionnel en fin de scène. Seuls les témoins informés peuvent récompenser."""
from copy import deepcopy
from parcours import champs, texte, verifier


def registre(d, contexte, vide=False):
    verifier(isinstance(d, dict) and (d or vide) and
             all(texte(k) and k.strip()==k for k in d), "Table invalide · "+contexte)
    return d


def noms(v, contexte, autorises=None, requis=False):
    verifier(isinstance(v, list) and (v or not requis) and all(texte(x) for x in v)
             and len(v)==len(set(v)), "Liste invalide · "+contexte)
    if autorises is not None:
        verifier(set(v)<=set(autorises), "Référence inconnue · "+contexte)
    return set(v)


def entier(n, contexte, minimum=0, maximum=10**9):
    verifier(type(n) is int and minimum<=n<=maximum, "Entier hors limites · "+contexte)
    return n


def conditions(x, termes, ou):
    positifs=noms(x.get("si",[]),ou,termes)
    negatifs=noms(x.get("sauf",[]),ou,termes)
    verifier(positifs.isdisjoint(negatifs),"Condition contradictoire · "+ou)


def convient(r, monde):
    return set(r.get("si",[]))<=set(monde) and set(r.get("sauf",[])).isdisjoint(monde)


def quantites(d, termes, ou, mini=0):
    verifier(isinstance(d,dict) and set(d)<=set(termes),"Stock inconnu · "+ou)
    for k,v in d.items():
        entier(v,ou+" · "+k,mini)


def valider_paiements(d):
    e=d.get("economie")
    champs(e,"valeurs plafonds acquis stocks budget","économie")
    u=registre(e.get("valeurs"),"valeurs")
    quantites(u,u,"valeurs")
    quantites(e.get("plafonds"),u,"plafonds",1)
    verifier(set(e["plafonds"])==set(u),"Plafond manquant")
    quantites(e.get("acquis"),u,"acquis")
    verifier(all(v<=e["plafonds"][k] for k,v in e["acquis"].items()),"Acquis hors plafond")
    entier(e.get("budget"),"budget")
    stocks=registre(e.get("stocks"),"dotations",True)
    verifier(set(stocks)<=set(d["acteurs"]),"Donateur inconnu")
    for a,r in stocks.items():
        quantites(r,u,a)
    for k,x in registre(d.get("recompenses"),"récompenses",True).items():
        champs(x,"par fins si sauf preuves nature motif lot texte priorite groupe",k)
        verifier(all(texte(x.get(c)) for c in ("texte","nature","motif","par")) and
                 x["par"] in stocks and texte(x.get("groupe",k)), "Paiement incomplet · "+k)
        noms(x.get("fins"),k,d["fins"],True)
        noms(x.get("preuves"),k,d["indices"],True)
        conditions(x,d["faits"],k)
        entier(x.get("priorite",0),k)
        quantites(registre(x.get("lot"),k),u,k,1)
        verifier(set(x["lot"])<=set(stocks[x["par"]]),"Dotation absente · "+k)


def regler(d, fin, faits, memoires, deja=()):
    """Transaction indivisible par lot. Une sauvegarde importe aussi les soldes de départ."""
    ex=d["recompenses"]
    verifier(isinstance(deja,(list,tuple,set,frozenset)), "Historique de paiements invalide")
    verses=noms(list(deja),"paiements antérieurs",ex)
    groupes={ex[k]["groupe"] for k in verses if "groupe" in ex[k]}
    verifier(len(groupes)==sum("groupe" in ex[k] for k in verses),"Historique exclusif incohérent")
    e=deepcopy(d["economie"])
    gains,refus=[],[]
    for k in sorted(ex,key=lambda i:(-ex[i].get("priorite",0),i)):
        x=ex[k]
        if fin not in x["fins"]:
            continue
        a=x["par"]
        agent=d["acteurs"][a]
        institution=d["cultures"][agent["culture"]]
        lot=x["lot"]
        prix=sum(e["valeurs"][u]*n for u,n in lot.items())
        preuves=set(x["preuves"])
        if k in verses:
            motif="déjà versé"
        elif x.get("groupe") in groupes:
            motif="autre issue déjà réglée"
        elif not convient(x,faits):
            motif="condition narrative non tenue"
        elif not preuves<=set(memoires[a]):
            motif="preuve manquante pour "+agent["nom"]
        elif x["nature"] in agent.get("refus",[]):
            motif="refus personnel de "+agent["nom"]
        elif x["nature"] in institution["interdits"]:
            motif="dotation interdite par "+institution["nom"]
        elif any(n>e["stocks"][a].get(u,0) for u,n in lot.items()):
            motif="stock insuffisant"
        elif any(n+e["acquis"].get(u,0)>e["plafonds"][u] for u,n in lot.items()):
            motif="plafond de détention dépassé"
        elif prix>e["budget"]:
            motif="budget de la scène dépassé"
        else:
            for u,n in lot.items():
                e["stocks"][a][u]-=n
                e["acquis"][u]=e["acquis"].get(u,0)+n
            e["budget"]-=prix
            verses.add(k)
            if "groupe" in x:
                groupes.add(x["groupe"])
            gains.append(dict(id=k,par=a,texte=x["texte"],lot=dict(lot),valeur=prix,
                              motif=x["motif"],preuves=[dict(memoires[a][q]) for q in x["preuves"]]))
            continue
        refus.append(dict(id=k,par=a,motif=motif,texte=k+" · "+motif))
    return dict(recompenses=gains,refus=refus,economie=e,verses=sorted(verses))
