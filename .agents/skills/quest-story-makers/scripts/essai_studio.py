"""Rejouer les décisions, le sonar et les deux fins dans l’Atlas exporté, hors ligne."""
import argparse
from pathlib import Path
import tempfile
import json
from itertools import product
from essai_web import navigateur
from observatoire import analyser, charger
from repertoire import catalogue, exiger


def verifier(browser, fichier, tmp):
    erreurs=[]
    lot=catalogue()
    def ouvrir(tactile=False):
        page=browser.new_page(offline=True,accept_downloads=True,has_touch=tactile,
                viewport={"width":390 if tactile else 1320,"height":844 if tactile else 960})
        page.on("pageerror",lambda e:erreurs.append(str(e)))
        page.on("request",lambda r:erreurs.append("Réseau") if r.url.startswith(("http:","https:")) else None)
        page.set_default_timeout(3700)
        page.goto(fichier.resolve().as_uri()+"#v6")
        return page

    def clic(*ids):
        for i in ids:
            p.locator("#"+i).click()

    def voir(texte):
        exiger(texte in p.locator("main").inner_text(),"Absent · "+texte[:80])

    def tenir():
        exiger(p.locator("body").evaluate("n=>n.scrollWidth<=window.innerWidth+1"),"Débordement sur mobile")

    def fleches(sequence):
        for k in sequence:
            p.keyboard.press(dict(N="ArrowUp",S="ArrowDown",E="ArrowRight",O="ArrowLeft")[k])

    def premier(a,b):
        clic("jouer6","tir6","tir6")
        if a:
            clic("tourner0","tourner2")
        else:
            clic("tourner1")
        clic("tir6","suite6","jouer6","sonar6","sonar6","sonar6")
        voir("projecteur accroche")
        fleches("EEE")
        p.reload()
        voir("Position 4 sur 8")
        fleches("SEESEE" if b else "NEEENE")
        voir(lot[1]["voies"][b]["effet"])
        clic("suite6")

    chemins=0
    for a,b,n in list(product(range(2),repeat=3))+[(None,None,0),(None,None,1)]:
        p=ouvrir()
        if a is None:
            clic("solo6")
        else:
            premier(a,b)
            voir(lot[0]["voies"][a]["retour"])
            voir(lot[1]["voies"][b]["retour"])
        clic("jouer6")
        if b==0:
            clic("sonar6","sonar6","sonar6")
            voir("Moteur silencieux")
        fleches("EEEEEEE" if a==1 else "NNEEEEEESSE")
        voir("Dernier feu")
        if n:
            clic("tourner2")
        else:
            clic("tourner0","tourner1")
        clic("tir6")
        voir(lot[2]["voies"][n]["retour"])
        p.reload()
        voir(lot[2]["voies"][n]["retour"])
        p.close()
        chemins+=1
    p=ouvrir(True)
    tenir()
    exiger(p.locator("#compte6").text_content().startswith("0 "),"Collecte avant accord")
    p.locator("#jouer6").tap()
    tenir()
    exiger(p.locator("#compte6").text_content().startswith("0 "),"Collecte implicite")
    p.locator(".suivi6 summary").tap()
    clic("accord6","passer6","tourner1","tir6","memoire0","suite6","jouer6","sonar6")
    tenir()
    p.locator("#est").tap()
    voir("Position 2 sur 8")
    clic("originaux")
    tenir()
    p.locator("#chercher6").fill("detroits")
    exiger(p.locator("#liste6 article").count()==3,"Recherche avec accents")
    clic("nettoyer6")
    familles=p.locator("#famille6 option").all_text_contents()[1:]
    exiger(len(familles)==10,"Familles")
    emotions=p.locator("#emotion6 option").all_text_contents()[1:]
    exiger(len(set(s.casefold() for s in emotions))==len(emotions),"Émotion dupliquée")
    for f in familles:
        p.select_option("#famille6",label=f)
        exiger(p.locator("#liste6 article").count()==10,"Famille · "+f)
    clic("nettoyer6","ouvrirQ001","autre6","ignorer6")
    voir(lot[0]["absence"])
    clic("relire6","suivre6","sauter6","echec6","reprise6","voie1","later6","memoire2")
    voir(lot[0]["echec"]["trace"])
    voir(lot[0]["voies"][1]["retour"])
    tenir()
    clic("accord6")
    with p.expect_download() as save:
        clic("export6")
    f=tmp/"essai.json"
    save.value.save_as(f)
    resultat=analyser(charger(f))
    exiger(resultat["origine"]=="automate" and resultat["evenements"]>=16,"Origine ou relevé incomplet")
    clic("vider6")
    exiger(p.locator("#compte6").text_content().startswith("0 "),"Purge incomplète")
    p.reload()
    voir("Position 2 sur 8")
    p.close()
    # Contrôler chaque carte et les deux retours par les commandes du document.
    p=ouvrir()
    clic("originaux")
    for m in lot:
        res=p.evaluate("""id=>{
            const click=k=>document.getElementById(k).click(),q=document.getElementById("chercher6");
            q.value=id;q.dispatchEvent(new Event("input"));
            click("fiche"+id);
            const texte=()=>document.getElementById("contenu").textContent;
            let vues=[texte()];
            click("auteur6");
            for(let i=0;i<2;i++){
              click("suivre6");click("voie"+i);click("later6");vues.push(texte());click("relire6");
            }
            click("ignorer6");vues.push(texte());click("retour6");
            return vues
        }""",m["id"])
        exiger(m["titre"] in res[0] and m["tests"][1] in res[0] and m["absence"] in res[3]
               and all(v["retour"] in res[i+1] for i,v in enumerate(m["voies"])),m["id"])
    p.close()
    exiger(not erreurs, str(erreurs)[:500])
    return dict(traversees=chemins,fiches=len(lot),retours=2*len(lot),absences=len(lot),
                origine=resultat["origine"],evenements=resultat["evenements"],erreurs=erreurs)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("atlas",type=Path)
    cli.add_argument("--navigateur",type=Path)
    args=cli.parse_args()
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as out,sync_playwright() as pw:
        b=navigateur(pw,args.navigateur)
        try:
            print(json.dumps(verifier(b,args.atlas,Path(out)),ensure_ascii=False))
        finally:
            b.close()
