#!/usr/bin/env python3
"""Exporter le lecteur local du corpus, des archétypes et de la finale jouable."""
import argparse
import json
from pathlib import Path
import sys
from atelier import RACINE, catalogue
from corpus import lire
from pupitre import dossier7, STYLE7, PILOTE7
from studio import dossier6, STYLE6, PILOTE6
from regard import dossier, STYLE, PILOTE
from parcours import audit
from terrain import charger, compiler

PAGE = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quest & StoryMakers · Carnet de conception</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f2eb;color:#192f31;font:16px/1.53 system-ui,sans-serif}
header{background:#112e31;color:white;border-bottom:5px solid #e1aa53}
.frame{max-width:1230px;margin:auto;padding:26px 34px}
.top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
h1,h2,h3,p{margin:0}h1{font:normal clamp(27px,4vw,42px)/1.2 Georgia,serif}h2{font:normal clamp(28px,4vw,44px)/1.1 Georgia,serif;margin:14px 0}
h3{font:600 23px/1.15 Georgia,serif;margin:9px 0 15px}p+p{margin-top:11px}
small,.key,legend,.id{font-weight:700;font-size:12px;letter-spacing:1.2px;text-transform:uppercase}
small{color:#f2ca89}.id{color:#93511c}.key{color:#55716e}
button,select,input{font:inherit;border:1px solid #aebdb6;padding:10px 14px;border-radius:6px;color:inherit;background:#fff;cursor:pointer;min-height:44px}
:focus-visible{outline:3px solid #cc7025;outline-offset:3px}
nav,.tools,.pager,.line,.chips{display:flex;gap:9px;flex-wrap:wrap;align-items:center}
nav{margin-top:24px}nav button{background:transparent;color:#fff;border-color:#587372}
nav button[aria-pressed=true]{background:#e8c486;color:#102c2d;border-color:#e8c486}
button:hover{border-color:#b9622a;text-decoration:underline}button:disabled{opacity:.52;cursor:default}
input{cursor:text;flex:2;min-width:190px}select{max-width:260px;min-width:150px;flex:1}
.tools{margin:20px 0}.line{justify-content:space-between;margin:18px 0}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
article{background:white;border:1px solid #d5dad3;border-radius:10px;padding:22px;display:flex;flex-direction:column;overflow-wrap:anywhere}
article p{font-size:15px}.lesson{padding-top:14px;margin-top:16px;border-top:1px solid #e2e7e1;color:#2c5355}
.chips{margin:18px 0 4px;gap:5px}.chips span{padding:3px 9px;border-radius:4px;background:#edf3ee;font-size:13px;color:#24534e}
.bottom{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;padding-top:18px;margin-top:auto}
a{color:#14635f;text-underline-offset:3px;font-size:14px}
button.active,.go{background:#12514e;color:white;border-color:#12514e}
.muted{color:#526a68;font-size:15px}.pager{justify-content:center;margin:25px 0}
.story{max-width:820px;margin:12px auto}.stage{background:#fff;border:1px solid #ccd5ce;padding:clamp(20px,4vw,48px);border-radius:12px;margin:22px 0}
.copy{font:normal clamp(21px,3vw,27px)/1.55 Georgia,serif;margin:18px 0 28px}
.stage button{display:block;width:100%;text-align:left;margin:10px 0;padding:16px}
footer{border-top:1px solid #cfdbd6;color:#4f6766;font-size:13px}
.carnet{background:#e3ebe5;border-left:4px solid #347268;padding:16px 21px;margin:18px 0}.carnet summary{cursor:pointer;font-weight:650}.carnet p{margin:12px 0 0}.carnet b{color:#18554e}.recap{border-bottom:1px solid #d5dad3;padding-bottom:14px}.recap p{font-size:15px;color:#365856}.stage button:hover{background:#edf5f2}html{overflow-wrap:anywhere}
@media(max-width:940px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.grid{grid-template-columns:1fr}.frame{padding:20px 16px}.tools>*{flex:1 1 100%;max-width:none}nav button{padding:8px 10px;font-size:14px}article{padding:18px}}
</style></head>
<body><header><div class="frame"><div class="top"><h1>Quest &amp; StoryMakers</h1><small>Atelier narratif &nbsp; / &nbsp; 07</small></div>
<nav aria-label="Sections"><button id="mue">La dernière mue</button><button id="conception">Tester une scène</button><button id="reperes">Genres et références</button><button id="detroits">Les Détroits de verre</button><button id="originaux">100 originales</button><button id="rappel">Le troisième rappel</button><button id="cas">Corpus</button><button id="formes">Archétypes</button><button id="jeu">Les Voleurs de foudre</button><button id="terrain">Les Amarres</button><button id="risques">Diagnostics</button><button id="revers5">Revers</button><button id="regie5">Comité</button><button id="etudes5">Analyses</button><button id="lecons5">Transferts</button></nav>
</div></header>
<main id="contenu" class="frame"></main><footer><div class="frame">Lecture locale · Les liens des sources ouvrent un site externe. Les analyses de conception sont des interprétations. Attention aux révélations sur les jeux.</div></footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const {cas,formes,mission,critiques,port}=JSON.parse(document.getElementById("data").textContent);
const root=document.getElementById("contenu"),$=id=>document.getElementById(id);
function el(tag,txt="",cls=""){const n=document.createElement(tag);n.textContent=txt;if(cls)n.className=cls;return n}
function btn(t,f,c=""){const b=el("button",t,c);b.onclick=f;return b}
function norm(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/’/g,"'")}
let mode="cas",selection=[],compare=false,page=0,scene=mission.depart,facts=new Set(mission.acquis||[]),historyStack=[];
function onglet(id){if(mode!==id)sortir6();mode=id;page=0;selection=[];compare=false;for(const b of document.querySelectorAll("nav button"))b.setAttribute("aria-pressed",b.id===mode?"true":"false");if(mode==="mue")mue7();else if(mode==="conception")conception7();else if(mode==="reperes")reperes7();else if(mode==="detroits")detroits6();else if(mode==="originaux")originaux6();else if(mode==="rappel")rappel();else if(mode==="revers5")revers5();else if(mode==="regie5")lecture5();else if(mode==="etudes5")etudes5();else if(mode==="lecons5")lecons5();else if(mode==="jeu")recit();else if(mode==="terrain")maree();else if(mode==="risques")revoir();else bibliotheque()}
for(const id of ["cas","formes","jeu","terrain","risques","rappel","revers5","regie5","etudes5","lecons5","detroits","originaux","mue","conception","reperes"])$(id).onclick=()=>onglet(id);
function select(nom,label,options){const s=el("select");s.id=nom;s.setAttribute("aria-label",label);s.add(new Option(label,""));for(const x of Array.from(new Set(options)).sort((a,b)=>a.localeCompare(b,"fr")))s.add(new Option(x,x));s.onchange=filtrer;return s}
function filtrer(){page=0;compare=false;peindre()}
function bibliotheque(){
 const m=mode==="cas",data=m?cas:formes;
 const titre=el("h2",m?"Missions à la loupe":"Situations à jouer");
 const info=el("p",m?cas.length+" cas issus de "+new Set(cas.map(x=>x.jeu)).size+" jeux. Comparez jusqu’à trois situations. Dans les groupes, les thèmes et le statut sont communs à plusieurs cas.":formes.length+" archétypes. Repérez le geste, puis la condition qui peut le rendre intéressant.","muted");
 const bar=el("div","","tools"),q=el("input");q.id="q";q.type="search";q.placeholder=m?"Titre, jeu, geste ou numéro…":"Promesse ou situation…";q.setAttribute("aria-label","Recherche");q.oninput=filtrer;
 bar.append(q,select("filtreA",m?"Tous les jeux":"Toutes les familles",data.map(x=>x.jeu||x.famille)),select("filtreB",m?"Toutes les mécaniques":"Tous les verbes",data.flatMap(x=>x.tags||[x.verbe])));
 if(m)bar.append(select("statut","Tous les statuts",data.map(x=>x.statut)));
 bar.append(btn("Effacer",()=>onglet(mode)));
 const region=el("div");region.id="vue";root.replaceChildren(titre,info,bar,region);peindre()
}
function peindre(){
 const m=mode==="cas",data=m?cas:formes,texte=norm($("q").value.trim()),a=$("filtreA").value,b=$("filtreB").value,s=m?$("statut").value:"";
 let lignes=compare?selection.map(id=>data.find(x=>x.id===id)):data.filter(x=>(!a||a===(x.jeu||x.famille))&&(!b||(x.tags||[x.verbe]).includes(b))&&(!s||s===x.statut)&&(!texte||(/^[am]\d{2,}$/i.test(texte)?x.id.toLowerCase()===texte:norm(Object.values(x).join(" ")).includes(texte))));
 const vue=$("vue"),line=el("div","","line"),counter=el("p",lignes.length+" résultat"+(lignes.length===1?"":"s"),"key");counter.setAttribute("aria-live","polite");line.append(counter);
 const aff=btn(compare?"Retour aux résultats":"Comparer ("+selection.length+"/3)",()=>{compare=!compare;peindre()},"go");aff.disabled=!compare&&selection.length<2;line.append(aff);
 const grid=el("section","","grid");vue.replaceChildren(line,grid);
 if(!lignes.length)vue.append(el("p","Aucun résultat pour cette combinaison. Modifiez la recherche ou effacez les filtres."));
 for(const x of lignes.slice(compare?0:page*12,compare?3:(page+1)*12)){
  const card=el("article"),tab=el("div","","bottom"),chips=el("div","","chips");
  card.append(el("div",x.id+"  /  "+(x.statut||x.verbe),"id"),el("p",x.jeu||x.famille,"key"),el("h3",x.titre||x.nom),el("p",x.actions||x.promesse),el("p",x.groupe?"Lecture du groupe · "+x.analyse:x.analyse||x.variante,"lesson"));
  if(!m)card.append(el("p",x.risque,"muted"));
  for(const tag of x.tags||[x.verbe])chips.append(el("span",tag));card.append(chips);
  if(m){for(const [i,url] of x.sources.entries()){const link=el("a",i?"Complément":"Source ↗");link.href=url;link.target="_blank";link.rel="noopener noreferrer";tab.append(link)}}
  else tab.append(btn("Voir "+x.cas,()=>{onglet("cas");$("q").value=x.cas;filtrer();scrollTo(0,0)}));
  const actif=selection.includes(x.id),choose=btn(actif?"Retirer":"Sélectionner",()=>{selection=actif?selection.filter(y=>y!==x.id):selection.concat(x.id);if(selection.length<2)compare=false;peindre()},actif?"active":"");
  choose.disabled=!actif&&selection.length>=3;tab.append(choose);card.append(tab);grid.append(card)
 }
 if(!compare&&lignes.length>12){
 const nav=el("div","","pager"),move=dir=>{page+=dir;peindre();scrollTo(0,0)};
 const prev=btn("Précédent",()=>move(-1)),next=btn("Suivant",()=>move(1));
 prev.disabled=!page;next.disabled=(page+1)*12>=lignes.length;nav.append(prev,el("span",(page+1)+" / "+Math.ceil(lignes.length/12)),next);vue.append(nav)}
}
function recit(){
 const wrap=el("section","","story"),bloc=el("div","","stage"),s=mission.scenes[scene];
 wrap.append(el("h2","Les Voleurs de foudre"),el("p","Finale interactive · Maquette textuelle de course. Les choix représentent des gestes au volant.","muted"));
 bloc.append(el("span",s.fin?"Dénouement":"Passage "+(historyStack.length+1),"id"),el("p",s.texte,"copy"));
 for(const a of s.actions||[]){
 if(!(a.si||[]).every(k=>facts.has(k))||(a.sauf||[]).some(k=>facts.has(k)))continue;
 bloc.append(btn(a.texte,()=>{historyStack.push([scene,[...facts]]);for(const k of a.retire||[])facts.delete(k);for(const k of a.ajoute||[])facts.add(k);scene=a.vers;recit()}))}
 const line=el("div","","line"),undo=btn("Geste précédent",()=>{const dernier=historyStack.pop();scene=dernier[0];facts=new Set(dernier[1]);recit()});undo.disabled=!historyStack.length;
 line.append(undo,btn("Recommencer",()=>{historyStack=[];scene=mission.depart;facts=new Set(mission.acquis||[]);recit()},"go"));wrap.append(bloc,line);root.replaceChildren(wrap);scrollTo(0,0)
}
const parcours=[],refs=port.textes;
function maree(){
 const scene=port.lieux[parcours.length?parcours.at(-1)[1]:0],wrap=el("section","","story"),bloc=el("div","","stage");
 wrap.append(el("h2","Les Amarres"),el("p","Remorquage et enquête · Six dénouements. Le temps avance à chaque manœuvre. Lire les pièces du dossier ne coûte rien.","muted"));
 if(parcours.length){
 const precedent=el("div","","recap");precedent.setAttribute("aria-live","polite");
 for(const note of parcours.at(-1)[2])precedent.append(el("p",refs[note]));bloc.append(precedent)}
 bloc.append(el("p",scene.fin?"Épilogue":"Manœuvre "+(parcours.length+1),"id"),el("p",refs[scene.t],"copy"));
 const dossier=el("details","","carnet");dossier.append(el("summary","Dossier du frein · "+scene.p.length+" pièces"),el("p",port.question));
 for(const k of scene.p){const piece=port.preuves[k],texte=el("p");texte.append(el("b",piece[0]+" · "+piece[1]+" — "),document.createTextNode(piece[2]));dossier.append(texte)}
 if(scene.lieu==="audience")dossier.open=true;
 bloc.append(dossier);
 for(const a of scene.a){const choice=btn(refs[a[0]],()=>{parcours.push(a);maree()});choice.dataset.action=a[3];bloc.append(choice)}
 const line=el("div","","line"),undo=btn("Manœuvre précédente",()=>{parcours.pop();maree()});undo.disabled=!parcours.length;
 line.append(undo,btn("Recommencer",()=>{parcours.length=0;maree()},"go"));
 if(scene.fin){const journal=el("details","","carnet");journal.append(el("summary","Relire le parcours"));
 for(const a of parcours){journal.append(el("p",refs[a[0]],"key"));for(const note of a[2])journal.append(el("p",refs[note]))}bloc.append(journal)}
 wrap.append(bloc,line);root.replaceChildren(wrap);scrollTo(0,0)
}
function revoir(){
 const grid=el("div","","grid");
 root.replaceChildren(el("h2","Quand la mission perd son joueur"),el("p","13 analyses, dont deux contre-exemples. Chaque correction est une proposition à essayer. Les sources décrivent le jeu ou une critique située.","muted"),el("br"),grid);
 for(const r of critiques){
 const card=el("article"),li=el("a","Source ↗");li.href=r.source;li.rel="noopener noreferrer";li.target="_blank";
 card.append(el("span",r.id+" / "+r.risque,"id"),el("p",r.jeu,"key"),el("h3",r.titre),el("p",r.lecture),el("p",r.correction,"lesson"),el("p",r.essai,"muted"),el("br"),li);grid.append(card)}
}
__PILOTE__
onglet(!V5.exemple || location.hash==="#v5"?"rappel":location.hash==="#v6"?"detroits":location.hash==="#genres"?"reperes":location.hash==="#atelier"?"conception":"mue")
</script></body></html>"""


def produire(serie=None,lot=None):
    mission = json.loads((RACINE / "assets/orage.json").read_text(encoding="utf-8"))
    if audit(mission)["erreurs"]:
        raise ValueError("Corriger la mission avant export.")
    mystere = charger(RACINE / "assets/affaire.json")
    r = compiler(charger(RACINE / "assets/terrain.json"),mystere)
    if r["erreurs"]:
        raise ValueError("Corriger les issues de la mission.")
    index = {}
    def cle(s):
        return index.setdefault(s,len(index))
    lieux = [dict(t=cle(e["texte"]), fin=e["fin"], lieu=e["lieu"],
                  p=[i["id"] for i in e["dossier"]["dossier"]],
                  a=[[cle(a["texte"]),a["vers"],[cle(s) for s in a["notes"]],a["id"]] for a in e["actions"]])
             for e in r["graphe"]]
    port = dict(question=mystere["question"],textes=list(index),lieux=lieux,
                preuves={k:[i["nature"],i["source"],i["observation"]] for k,i in mystere["preuves"].items()})
    paquet = dict(v7=dossier7(),v6=dossier6(),v5=dossier(serie,lot),cas=lire(), formes=list(catalogue().values()), mission=mission,port=port,
                  critiques=charger(RACINE / "assets/critiques.json"))
    return PAGE.replace("</style>",STYLE+STYLE6+STYLE7+"</style>").replace("__PILOTE__",PILOTE+PILOTE6+PILOTE7).replace("__DATA__", json.dumps(paquet, ensure_ascii=False, separators=(",",":")).replace("<", "\\u003c"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sortie", type=Path)
    p.add_argument("--serie",type=Path,help="Campagne locale au format de rappel.json")
    p.add_argument("--lot",type=Path,help="Missions à relire au format de lecture.json")
    args = p.parse_args()
    fichier = args.sortie
    try:
        page = produire(args.serie,args.lot)
        with fichier.open("x", encoding="utf-8") as f:
            f.write(page)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
