#!/usr/bin/env python3
"""Vérifier dans un navigateur local chaque geste de contrôle et les rubriques du lecteur."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from essai_web import navigateur, parcours
from feuilleton import BASE, lire


def plan(d):
    tests={}
    def clic(selecteur):
        return dict(op="clic",cible=selecteur,type="action")
    def voir(selecteur):
        return dict(op="visible",cible=selecteur)
    for sonde in d["sondes"]:
        etapes=[clic("#rappel")]
        if sonde["entree"]=="iles":
            etapes.append(clic('#atelier5 .titre5 button:last-child'))
        for geste in sonde["gestes"]:
            etapes.append(clic("#geste-"+geste))
        cible='#atelier5[data-etape="'+sonde["scene"]+'"]'
        etapes.extend([voir(cible),dict(op="recharger",type="reprise"),clic("#rappel"),voir(cible)])
        if sonde["gestes"]:
            etapes.extend([clic('#atelier5 .titre5 button:first-child'),voir("#geste-"+sonde["gestes"][-1])])
        tests[sonde["nom"]]=etapes
    for sujet,section,c in (("courbe","rappel","#profil-rythme"),("filtre","cas","#filtreA"),
                             ("formes","formes","#vue"),("avis","regie5","#echantillon"),
                             ("études","etudes5",".review article"),("échecs","revers5",".review article"),
                             ("réemploi","lecons5","#domaine"),("diagnostics","risques",".grid article"),
                             ("enquête","terrain",".stage"),("course","jeu",".stage")):
        tests["Accès · "+sujet]=[clic("#"+section),voir(c+":first-child" if c.endswith("article") else c)]
    return dict(nom="Atlas V5",essais=tests,largeur=1240,hauteur=940,limite=4500)


def supplement(b,jeu):
    erreurs=[]
    ctx=b.new_context(viewport=dict(width=390,height=844),has_touch=True,offline=True)
    p=ctx.new_page()
    p.set_default_timeout(3700)
    p.on("pageerror",lambda e:erreurs.append(str(e)))
    def verifier(s):
        if not p.locator(s).first.is_visible():
            raise ValueError("Élément manquant — "+s)
        if p.locator("body").bounding_box()["width"]+1 < p.locator("body").evaluate("el=>el.scrollWidth"):
            raise ValueError("Débordement sur écran étroit")
    try:
        p.goto(jeu.resolve().as_uri())
        p.locator("#rappel").tap()
        verifier("#geste-main")
        for geste in ("main","saut","remonter","soulever","taire","soin"):
            p.locator("#geste-"+geste).tap()
        verifier('#atelier5[data-etape="salut"]')
        p.locator("#profil-rythme").select_option("-1")
        p.locator(".curseurs button").last.tap()
        verifier(".chart")
        if p.locator(".chart polyline").count()!=1:
            raise ValueError("L’ancienne comparaison reste visible")
        p.locator("#profil-rythme").select_option("0")
        if p.locator(".chart polyline").count()!=2:
            raise ValueError("Comparaison absente")
        p.locator("#regie5").tap()
        p.locator("#echantillon").select_option("cage")
        verifier(".legend")
        p.locator("#etudes5").tap()
        p.locator(".review article button").first.tap()
        if p.locator("#q").input_value()!="M01":
            raise ValueError("Fiche liée introuvable")
        p.locator("#q").fill("M5070")
        verifier("#vue article")
        p.locator("#formes").tap()
        p.locator("#q").fill("A250")
        verifier("#vue article")
        p.locator("#lecons5").tap()
        p.locator("#domaine").select_option("coop")
        verifier(".review article")
    except Exception as e:
        erreurs.append(str(e)[:800])
    finally:
        ctx.close()
    return dict(nom="Exploration tactile et comparaison",ok=not erreurs,erreurs=erreurs)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas",type=Path)
    p.add_argument("--navigateur",type=Path)
    p.add_argument("--rapport",type=Path)
    a=p.parse_args()
    try:
        from playwright.sync_api import sync_playwright
        from atlas import produire
        with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
            jeu=a.atlas or (Path(t)/"atlas.html")
            if not a.atlas:
                jeu.write_text(produire(),encoding="utf-8")
            b=navigateur(pw,a.navigateur)
            try:
                resultats=parcours(b,jeu,plan(lire(BASE/"rappel.json")))
                resultats.append(supplement(b,jeu))
            finally:
                b.close()
        if a.rapport:
            with a.rapport.open("x",encoding="utf-8") as f:
                json.dump(resultats,f,ensure_ascii=False,indent=2)
        erreurs={x["nom"]:x["erreurs"] for x in resultats if not x["ok"]}
        print(json.dumps(dict(essais=len(resultats),erreurs=erreurs),ensure_ascii=False,indent=2))
        return int(bool(erreurs))
    except Exception as e:
        print(e,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
