"""Tester l’Atlas exporté dans un navigateur local avec Playwright."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from essai_web import navigateur
from pupitre import dossier7
from repertoire import exiger


def parcourir(navigateur,html):
    donnees=dossier7()
    erreurs=[]
    g=donnees["mue"]
    page=navigateur.new_page(offline=True,accept_downloads=True,viewport=dict(width=1320,height=950))
    page.set_default_timeout(3700)
    page.on("pageerror",lambda e:erreurs.append(str(e)))
    page.on("request",lambda r:erreurs.append("Accès réseau") if r.url.startswith(("http:","https:")) else None)
    page.goto(html.resolve().as_uri())
    page.locator("#agir7-sonder").wait_for()
    chemins=[]
    def suivre(i,actions):
        n=g["noeuds"][i]
        if n["fin"]:
            chemins.append([actions,n["fin"],n["texte"],n["recompenses"]])
        for a in n["choix"]:
            suivre(a["vers"],actions+[a["id"]])
    suivre(g["depart"],[])
    resultat=page.evaluate("""finales=>{
       const b=k=>document.getElementById(k).click();
       let vues=0;
       for(const [gestes,id,texte,gains] of finales){
         b("debut7");
         for(const g of gestes){
            b("agir7-"+g);
            if(document.querySelector("#decisions7 .note7")) vues++;
         }
         const v=document.querySelector("main [data-fin]");
         if(!v||v.dataset.fin!==id||!v.textContent.includes(texte)||gains.some(g=>!v.textContent.includes(g)))
           return {erreur:gestes};
         b("annuler7");
         if(document.querySelector("main [data-fin]")) return {erreur:gestes};
       }
       return {vues};
    }""",chemins)
    exiger(resultat.get("vues",0)>0,"Parcours divergent · "+str(resultat))
    page.locator("#atelier7").click()
    nombre=0
    with TemporaryDirectory() as dossier:
        for p in donnees["pieces"]:
            page.locator("#exemple7-"+p["id"]).click()
            page.locator("summary").filter(has_text="Adapter dans mon projet").click()
            for k in ("profil","scene"):
                with page.expect_download() as save:
                    page.locator("#"+k+"7").click()
                nom=Path(dossier)/(k+".json")
                save.value.save_as(nom)
                exiger(json.loads(nom.read_text(encoding="utf-8"))==p[k],"Export modifié")
            for bits,e in p["etats"].items():
                for j,q in enumerate(p["acquis"]):
                    page.locator("#acquis7-"+str(j)).set_checked(bool(bits & (1<<j)))
                exiger(e["statut"] in page.locator("#verdict7").text_content(),"Statut discordant")
                exiger(page.locator(".choix7").count()==len(e["voies"]),"Voie en trop ou en moins")
                for v in e["voies"]:
                    exiger(v["retour"] in page.locator("main").text_content(),"Retour absent")
                nombre+=1
    page.locator("#reperes").click()
    page.select_option("#genre7","traque")
    exiger(page.locator("#cartes7 article").count()>0,"Filtre de genre vide")
    page.locator("#effacer7").click()
    cases=donnees["corpus"]["cas"]
    echec=page.evaluate("""cas=>{
      const q=document.getElementById("mots7");
      for(const c of cas){
         q.value=c.id;q.dispatchEvent(new Event('input'));
         let a=document.querySelectorAll("#cartes7 article");
         if(a.length!==1||!a[0].textContent.includes(c.transposition)||
         !c.sources.every(s=>Array.from(a[0].querySelectorAll('a')).some(x=>x.getAttribute('href')===s.url)))
            return c.id
      }
      return ""
    }""",cases)
    exiger(not echec,"Référence absente "+echec)
    page.close()
    mobile=navigateur.new_page(offline=True,has_touch=True,viewport=dict(width=390,height=844))
    mobile.set_default_timeout(4200)
    mobile.on("pageerror",lambda e:erreurs.append(str(e)))
    mobile.goto(html.resolve().as_uri())
    for sel in ("#agir7-eclairer","#decisions7 summary","#agir7-decrocher","#atelier7",
                "#exemple7-cuisine","#acquis7-0","#reperes","#cartes7 article:first-child summary"):
        mobile.locator(sel).first.tap()
        exiger(mobile.evaluate("document.body.scrollWidth <= innerWidth+1"),"Débordement tactile · "+sel)
    mobile.close()
    exiger(not erreurs,str(erreurs)[:500])
    return dict(parcours=len(chemins),fins=len({c[1] for c in chemins}),configurations=nombre,
                situations=len(cases),exports=len(donnees["pieces"])*2,erreurs=erreurs)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("atlas",type=Path)
    cli.add_argument("--navigateur",type=Path)
    a=cli.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=navigateur(pw,a.navigateur)
        try:
            print(json.dumps(parcourir(b,a.atlas),ensure_ascii=False))
        finally:
            b.close()
