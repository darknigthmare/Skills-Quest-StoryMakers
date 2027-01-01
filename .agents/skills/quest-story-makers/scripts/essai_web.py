#!/usr/bin/env python3
"""Jouer des parcours d'interface locaux avec Playwright. Aucune saisie de script dans les scénarios."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from mecanismes import lire
from parcours import champs, texte, verifier

RACINE=Path(__file__).resolve().parents[1]
CATEGORIES=("trajet","action","attente","lecture","reprise","controle")
COMMANDES=("clic","touche","visible","absent","texte","recharger","pause","maintenir")


def valider(d):
    champs(d,"nom largeur hauteur limite essais","banc")
    verifier(texte(d.get("nom")),"Nom du jeu manquant")
    for cle,n in (("limite",5000),("largeur",1280),("hauteur",900)):
        verifier(type(d.get(cle,n)) is int and 100<=d.get(cle,n)<=30000, "Valeur invalide — "+cle)
    verifier(isinstance(d.get("essais"),dict) and d["essais"],"Aucun parcours défini")
    for nom,etapes in d["essais"].items():
        verifier(texte(nom) and isinstance(etapes,list) and 1<=len(etapes)<=600,"Parcours invalide")
        preuves=0
        for e in etapes:
            champs(e,"op cible valeur type ms",nom)
            op=e.get("op")
            verifier(op in COMMANDES and e.get("type","controle") in CATEGORIES, "Étape invalide")
            if op not in ("recharger","pause"):
                verifier(texte(e.get("cible")), "Sélecteur ou touche manquant")
            if op=="texte":
                verifier(texte(e.get("valeur")),"Texte à attendre manquant")
            if op in ("pause","maintenir"):
                verifier(type(e.get("ms")) is int and 0<e["ms"]<=15000,"Durée invalide")
            if op in ("texte","visible","absent"):
                preuves+=1
        verifier(preuves,"Un trajet sans observation ne peut pas valider une mission.")


def navigateur(pw,exe=None):
    if not exe:
        options=[pw.chromium.executable_path]
        if os.name=="nt":
            for k in ("ProgramFiles","ProgramFiles(x86)","LocalAppData"):
                if os.environ.get(k):
                    options.extend(str(Path(os.environ[k])/n) for n in
                                   ("Google/Chrome/Application/chrome.exe","Microsoft/Edge/Application/msedge.exe"))
        else:
            options+=["/usr/bin/chromium","/usr/bin/google-chrome","/usr/bin/chromium-browser"]
        exe=next((x for x in options if Path(x).is_file()),None)
    return pw.chromium.launch(headless=True,executable_path=exe)


def action(page,e):
    op=e["op"]
    c=e.get("cible")
    if op=="clic":
        page.locator(c).click()
    elif op=="touche":
        page.keyboard.press(c)
    elif op=="maintenir":
        page.keyboard.down(c)
        try:
            page.wait_for_timeout(e["ms"])
        finally:
            page.keyboard.up(c)
    elif op=="visible":
        page.locator(c).wait_for(state="visible")
    elif op=="absent":
        page.locator(c).wait_for(state="hidden")
    elif op=="texte":
        page.locator(c).filter(has_text=e["valeur"]).first.wait_for(state="visible")
    elif op=="recharger":
        page.reload(wait_until="domcontentloaded")
    elif op=="pause":
        page.wait_for_timeout(e["ms"])


def parcours(navigateur,entree,d):
    valider(d)
    f=Path(entree).resolve()
    verifier(f.is_file() and f.suffix.lower() in (".html",".htm"),"Fichier HTML local requis")
    resultats=[]
    for nom,etapes in d["essais"].items():
        ctx=navigateur.new_context(offline=True,accept_downloads=False,service_workers="block",
                                  viewport={"width":d.get("largeur",1280),"height":d.get("hauteur",900)})
        page=ctx.new_page()
        page.set_default_timeout(d.get("limite",5000))
        erreurs=[]
        page.on("pageerror",lambda e:erreurs.append(str(e)))
        temps={cat:0 for cat in CATEGORIES}
        termine=0
        chronologie=[]
        try:
            page.goto(f.as_uri(),wait_until="domcontentloaded")
            for n,e in enumerate(etapes,1):
                debut=time.monotonic()
                action(page,e)
                ms=round((time.monotonic()-debut)*1000)
                cat=e.get("type","controle")
                temps[cat]+=ms
                chronologie.append(dict(numero=n,op=e["op"],cible=e.get("cible"),type=cat,ms=ms))
                termine=n
                if erreurs:
                    break
        except Exception as exc:
            erreurs.append(str(exc)[:700])
        finally:
            ctx.close()
        resultats.append(dict(nom=nom,ok=not erreurs and termine==len(etapes),etapes=termine,
                              mesure_ms=temps,chronologie=chronologie,erreurs=erreurs))
    return resultats


@contextmanager
def local():
    from contrepoids import produire
    from equipage import serveur, Table
    table=Table(lire(RACINE/"assets/funiculaire.json"))
    with serveur(produire(reseau=True).encode("utf-8"),table) as srv:
        fil=threading.Thread(target=srv.serve_forever,daemon=True)
        fil.start()
        try:
            yield srv.liens
        finally:
            srv.shutdown()
            fil.join(timeout=3)


def duo(navigateur):
    """Deux fenêtres indépendantes sur la même partie locale. Les cartes ne sont pas simulées."""
    ctx=navigateur.new_context(reduced_motion="reduce")
    erreurs=[]
    faits=[]
    def ouvrir(url):
        page=ctx.new_page()
        page.set_default_timeout(5500)
        page.on("pageerror",lambda e:erreurs.append(str(e)))
        page.goto(url)
        return page
    def voir(p,s):
        p.locator(s).wait_for(state="visible")
    def cliquer(p,k):
        p.locator("#"+k).click()
    def jouer(p,k,n):
        cliquer(p,"act-"+k)
        voir(p,'body[data-sequence="'+str(n)+'"]')
    try:
        with local() as liens:
            pilote=ouvrir(liens["pilote"])
            jouer(pilote,"embarquer",1)
            voir(pilote,"#relais")
            aiguillage=ouvrir(liens["aiguilleur"])
            voir(aiguillage,"#act-vider")
            pilote.locator("#relais").wait_for(state="hidden")
            verifier(not pilote.locator("#act-vider").count(),"Mauvais poste pour la cuve")
            faits.append("arrivée tardive et commandes séparées")
            cliquer(pilote,"signaler")
            voir(aiguillage,"#signal")
            verifier("lourd" in aiguillage.locator("#signal").inner_text(),"Radio absente")
            jouer(aiguillage,"vider",2)
            cliquer(aiguillage,"partir")
            voir(aiguillage,"#rejoindre")
            voir(pilote,"#relais")
            cliquer(pilote,"relais")
            voir(pilote,'body[data-sequence="3"]')
            jouer(pilote,"descendre",4)
            cliquer(aiguillage,"rejoindre")
            voir(aiguillage,'body[data-etape="aiguille"]')
            faits.append("radio, départ, relève puis reconnexion")
            for n,k in enumerate(["vapeur","decaler","remplir","remplir"],5):
                jouer(aiguillage,k,n)
            jouer(pilote,"franchir",9)
            jouer(pilote,"ouvrir",10)
            voir(aiguillage,"#act-quais")
            cliquer(pilote,"act-serres")
            aiguillage.locator("#info").filter(has_text="Un vote").wait_for()
            cliquer(aiguillage,"act-quais")
            pilote.locator("#info").filter(has_text="accord").wait_for()
            jouer(pilote,"quais",11)
            for p in (pilote,aiguillage):
                voir(p,'body[data-issue="quais"]')
            faits.append("désaccord puis choix commun")
            cliquer(pilote,"suivant")
            voir(aiguillage,'body[data-tour="2"]')
            faits.append("deuxième voyage synchronisé")
    except Exception as e:
        erreurs.append(str(e)[:700])
    finally:
        ctx.close()
    return dict(nom="Deux postes",ok=not erreurs,observations=faits,erreurs=erreurs)


def journal_mobile(navigateur,entree):
    """Sauvegarde mobile, avec une commande falsifiée puis restauration du fichier d'origine."""
    erreurs=[]
    faits=[]
    ctx=navigateur.new_context(offline=True,accept_downloads=True,service_workers="block",
                              reduced_motion="reduce",has_touch=True,viewport={"width":390,"height":844})
    try:
        page=ctx.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror",lambda e:erreurs.append(str(e)))
        page.on("dialog",lambda d:d.accept())
        page.goto(Path(entree).resolve().as_uri())
        def tap(id):
            page.locator("#"+id).tap()
        def voir(s):
            page.locator(s).wait_for(state="visible")
        def lire_journal(d):
            page.locator("#importer").set_input_files(dict(name="journal.json",mimeType="application/json",
                                                       buffer=json.dumps(d).encode("utf-8")))
        for k in "embarquer vider vider descendre vapeur decaler remplir remplir franchir ouvrir serres".split():
            tap("act-"+k)
        tap("suite-haleine")
        tap("choix-aider")
        tap("choix-rejoindre")
        tap("choix-couper")
        tap("choix-bis_aide_suite")
        tap("choix-direct")
        tap("choix-famille")
        page.locator("#historique").filter(has_text="Dénouement").wait_for()
        faits.append("Épisode des Serres avec aide, puis dénouement familial sur écran étroit")
        with page.expect_download() as transfert:
            tap("export")
        donnees=json.loads(transfert.value.path().read_text("utf-8"))
        verifier(donnees["carnets"]["1/haleine"][-1]=="famille","Décision perdue dans le fichier")
        tap("reset")
        voir('body[data-etape="gare"]')
        lire_journal(dict(donnees,suite=["descendre"]))
        page.locator("#alerte").filter(has_text="Import refusé").wait_for()
        voir('body[data-etape="gare"]')
        faits.append("Export et rejet d’une commande impossible sans perdre la partie en cours")
        lire_journal(donnees)
        voir('body[data-issue="serres"]')
        page.reload()
        tap("suite-haleine")
        page.locator("#historique").filter(has_text="Dénouement").wait_for()
        tap("precedent")
        voir("#choix-cuisine")
        faits.append("Réimportation, rechargement et retour au choix précédent")
    except Exception as e:
        erreurs.append(str(e)[:700])
    finally:
        ctx.close()
    return dict(nom="Journal tactile",ok=not erreurs,observations=faits,erreurs=erreurs)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jeu",type=Path,help="HTML de confiance, testé hors ligne")
    p.add_argument("--plan",type=Path)
    p.add_argument("--navigateur",type=Path)
    p.add_argument("--duo",action="store_true",help="Tester en plus le serveur de Contrepoids")
    p.add_argument("--journal",action="store_true",help="Tester sur écran étroit le journal de Contrepoids, graine 42")
    p.add_argument("--rapport",type=Path,help="Fichier JSON neuf avec le détail des étapes")
    a=p.parse_args()
    if a.jeu and not a.plan:
        p.error("Fournir le plan correspondant au jeu")
    try:
        from playwright.sync_api import sync_playwright
        from contrepoids import produire
        d=lire(a.plan or RACINE/"assets/parcours-web.json")
        valider(d)
        with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
            f=a.jeu
            if not f:
                f=Path(t)/"contrepoids.html"
                f.write_text(produire(),encoding="utf-8")
            b=navigateur(pw,a.navigateur)
            try:
                resultats=parcours(b,f,d)
                if a.journal:
                    resultats.append(journal_mobile(b,f))
                if a.duo:
                    resultats.append(duo(b))
            finally:
                b.close()
        if a.rapport:
            with a.rapport.open("x",encoding="utf-8") as f:
                json.dump(resultats,f,ensure_ascii=False,indent=2)
        print(json.dumps([{k:v for k,v in x.items() if k!="chronologie"} for x in resultats],
                         ensure_ascii=False,indent=2))
        return int(not all(x["ok"] for x in resultats))
    except ImportError as e:
        print(f"Installer Playwright pour Python et un navigateur Chromium compatible. {e}",file=sys.stderr)
        return 2
    except Exception as e:
        print(e,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
