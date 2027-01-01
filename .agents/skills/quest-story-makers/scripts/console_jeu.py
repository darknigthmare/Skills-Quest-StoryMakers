"""Présentation du poste de conduite pour la maquette autonome et les deux fenêtres locales."""
PAGE = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contrepoids · Ligne des Serres</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142e36;background:#e4e6de;font:16px/1.48 system-ui,sans-serif}
header{background:#102831;color:#fbf5dc}main,.bar{width:min(1200px,96%);margin:0 auto}
.bar,.row,.route,.head,.tools,.tag{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.bar{padding:14px 0}.brand{display:flex;gap:12px;align-items:center}.brand span,.label,small,.station,.tag,.mono{font:700 12px/1.36 ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:1.55px}
.brand b{display:block;font:800 clamp(18px,3vw,26px)/1 system-ui;letter-spacing:-.9px}.brand span{color:#f4c18b;font-size:10px}
button,input,summary{font:inherit}button,summary{cursor:pointer}button{background:#fdfbf1;color:#0f3239;font-size:15px;font-weight:650;border:1px solid #90a29d;min-height:44px;padding:10px 15px;border-radius:7px;line-height:1.25;transition:background .15s,transform .15s}
button:hover:enabled{background:#ffdfaf;color:#182f33;transform:translateY(-1px)}button:active:enabled{transform:translateY(1px)}
button:focus-visible,summary:focus-visible{outline:3px solid #da6016;outline-offset:3px}
button:disabled{opacity:.48;cursor:default}.primary,.tools button[aria-pressed=true]{background:#126054;color:white;border-color:#126054}
#postes button,.toolbar button{color:#fff7e2;background:transparent;border-color:#587278;font-size:13px}
#postes button[aria-pressed=true]{background:#f7d8a1;color:#173b40;border-color:#f7d8a1}
#postes{display:flex;gap:6px;flex-wrap:wrap}.intro{margin:18px 0 12px;align-items:flex-end}h1,h2,h3,p{margin:0}h1,h2{font:normal clamp(23px,3vw,34px)/1.14 Georgia,serif;letter-spacing:-.4px}h3{font-size:18px}
#objectif{max-width:820px}#voyage{color:#476063}.label{color:#586c65}article,.feuille{background:#fffdf5;border-radius:10px;border:1px solid #c9cfc5;padding:20px}
.pano{position:relative;background:#264657;overflow:hidden;border-radius:12px 12px 0 0}
#vallee{display:block;width:100%;height:auto}.radio{padding:13px 20px;display:grid;grid-template-columns:120px auto;gap:12px;border-radius:0 0 12px 12px;background:#102831;color:#fbf6e8}
.radio .label{color:#ffca85;margin-top:3px}#dialogue span{color:#f4bb7d;font-weight:700}
#dialogue{font-size:15px}.panel{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:14px;margin:14px 0}
article{min-width:0}.control{display:flex;flex-direction:column;justify-content:space-between;gap:13px}.control .row,.line{gap:9px}
#actions,.line{display:flex;align-items:stretch;flex-wrap:wrap}#actions{gap:9px}#actions button{flex:1 1 124px}#actions button:first-child:last-child{padding:15px}
.label strong{color:#974311}#info,#alerte,.note,footer{font-size:14px;color:#425d60}
#alerte{color:#943b16;font-weight:650}#alerte:empty,#info:empty,#signal:empty{display:none}
#signal{padding:8px 12px;background:#f8e7c6;color:#633f15;border-radius:5px;margin-top:8px}
.instrument{display:flex;flex-direction:column;gap:9px}#mesures{display:grid;grid-template-columns:1.45fr 1fr;gap:16px;margin-top:6px}
.measure{display:flex;flex-direction:column;gap:10px;justify-content:flex-end}
.track,.cuves{height:16px;position:relative;border-radius:4px}.track{background:linear-gradient(to right,#c9dbe5,#b6cdcb 38%,#20816c 38%,#20816c 62%,#dec598 62%,#e89064)}
.needle{position:absolute;height:28px;width:7px;background:#102831;border:2px solid #fffdf5;top:-6px;transform:translateX(-50%);border-radius:4px;box-shadow:0 0 0 1px #163c3f}.cuves{display:flex;gap:3px}.cuves i{flex:1;background:#d7e1dc;border-radius:3px}.cuves .plein{background:#277399}
#historique h2{margin-bottom:10px}#historique{margin:14px 0}#historique p{margin:5px 0}
.contrats{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr));margin-top:14px}.contrats h3{margin:6px 0}
details{margin-top:12px;border-top:1px solid #c6d1c9;padding-top:10px}summary{font-weight:650}
footer{padding:8px 0 24px}.note{margin:8px 0}.note b{color:#174c4b}
#indice{background:#fff2cf;border-left:4px solid #c6803c;color:#653712;padding:10px;margin-top:10px}#indice:empty{display:none}
[hidden]{display:none!important}.compact{min-height:38px;font-size:14px;padding:8px 11px}.row.left{justify-content:flex-start}.danger{color:#a0390f}
#alerte:not(:empty){padding:10px;font-size:15px;border:1px solid #dfb194;border-radius:6px}
@media(min-width:1000px){.pano{max-height:348px}#vallee{margin-top:-.6%}}
@media(max-width:800px){.panel,.contrats{grid-template-columns:1fr}.panel{gap:8px}.radio{grid-template-columns:1fr;gap:3px}.radio .label{display:none}.control{order:-1}article,.feuille{padding:15px}.brand b{font-size:20px}#postes button{min-height:40px;padding:8px}.radio{padding:12px 15px}main,.bar{width:94%}#postes{gap:5px}}
@media(max-width:540px){#vallee g[font-family]{display:none}.bar{padding:11px 0}.brand span{font-size:9px}.intro{gap:6px;margin-top:14px}#postes{width:100%}#postes button{flex:1;padding:8px 4px}#dialogue{font-size:14px}#mesures{gap:10px}.label{font-size:11px}.mono{letter-spacing:.8px}.panel{margin-top:8px}#voyage{font-size:11px}button{font-size:14px}#actions button{padding:11px 8px}#vallee{width:100%;margin-left:0}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body><header><div class="bar"><div class="brand">
<svg width="48" height="42" viewBox="0 0 48 42" aria-hidden="true"><rect width="48" height="42" rx="6" fill="#ef783e"/><g stroke="#112e36" stroke-width="3" fill="none"><path d="M5 31l38 -12M10 26V15l9 -3h16l4 4v5M20 13v11m8 -11v9"/></g><circle cx="14" cy="31" r="3" fill="#102730"/><circle cx="34" cy="25" r="3" fill="#102730"/></svg>
<div><b>CONTREPOIDS</b><span>Ligne des Serres &nbsp; / &nbsp; 04</span></div></div>
<nav id="postes" aria-label="Équipage"></nav></div></header>
<main><div class="intro row"><h1 id="objectif">Redescendre avant la nuit</h1><p id="voyage" class="mono"></p></div>
<div class="pano">__PAYSAGE__</div>
<section class="radio"><div class="label">● &nbsp; Canal 4</div><div id="dialogue" aria-live="polite"></div></section>
<p id="alerte" role="status"></p><div class="panel">
<article class="instrument"><div class="row"><span class="label">Instruments</span><strong id="aiguilleTexte"></strong></div>
<div id="mesures"></div><div id="message" aria-live="polite"></div><div id="signal" role="status"></div></article>
<article class="control"><div class="row"><span id="poste" class="label"></span><button class="compact" id="aider">Demander un indice</button></div><div id="actions"></div>
<p id="info"></p><div id="outils" class="line"></div><div id="indice" role="status"></div></article>
</div>
<section id="historique" hidden></section>
<footer><div class="row"><div id="fichier" class="line"></div><div class="mono">Quest &amp; StoryMakers / V4</div></div>
<details id="mode"><summary>Comment jouer et reprendre la partie</summary>
<p class="note"><b>Solo</b> · Dans le poste unique, pilote le frein et règle l’eau du fret. La cabine orange descend. La bleue lui sert de contrepoids. Vise la bande centrale. Le givre et le croisement imposent ensuite de séparer leurs voies.</p>
<p class="note"><b>Duo sur le même écran</b> · Les deux joueurs se passent le poste. Le pilote lit la traction, l’aiguilleur règle la cuve et la voie. Transmets ta lecture par radio avant de passer la main. Le choix final doit être partagé.</p>
<p class="note"><b>Deux fenêtres</b> · Le serveur local fourni avec le projet attribue un poste à chaque navigateur. Quand l’autre poste est absent, la relève peut exécuter son prochain geste sur demande. Une reconnexion rend ses commandes au joueur.</p>
<p class="note"><b>Sauvegarde</b> · Dans cette édition autonome, enregistre un journal à conserver puis importe-le depuis ce même écran. Le journal conserve les commandes, les voyages et les choix des carnets de cette édition. La reprise automatique dans le navigateur dépend de la disponibilité du stockage local.</p>
<p class="note">La durée de lecture est libre. Les dialogues sont sous-titrés. Les mouvements des cabines suivent le réglage de réduction des animations de ton appareil.</p>
</details><input type="file" id="importer" accept=".json,application/json" hidden></footer>
</main><script id="materiel" type="application/json">__PAQUET__</script>
<script>__PILOTAGE__</script></body></html>"""

PILOTAGE = r"""
"use strict";
const D=JSON.parse(document.getElementById("materiel").textContent), $=id=>document.getElementById(id);
const mk=(tag,txt="",cl="")=>{const x=document.createElement(tag);x.textContent=txt;if(cl)x.className=cl;return x};
function bouton(t,fn,id,cl=""){const b=mk("button",t,cl);if(id)b.id=id;b.onclick=fn;return b}
const roles={solo:"Solo",pilote:"Pilote",aiguilleur:"Aiguilleur"},cle="qsm.contrepoids."+D.version,jeton=location.hash.slice(1);
let local={version:D.version,historique:[],suite:[],carnets:{}},joueur="solo",votes={},signal="",etat=null,requete=false,differe=null;
let mouv=0,derniereVue="",alarme="",cadre=0,ouvert=null,anim=0;
function alerte(t){$("alerte").textContent=t;alarme=t}
function etape(h,suite){
 let n=D.plans[h][0];if(!Array.isArray(suite)||suite.length>10000)throw Error("Longueur de trajet invalide.");
 for(const k of suite){
  if(typeof k!=="string"||!Object.hasOwn(n.actions,k))throw Error("Action impossible dans le journal.");
  n=D.plans[h][n.actions[k]]
 }
 return n
}
function carnet(h,k,suite){
 const c=D.suites[h].find(x=>x.id===k);if(!c||!Array.isArray(suite)||suite.length>40)throw Error("Carnet inconnu.");
 const faits=new Set(c.graphe.acquis||[]);let s=c.graphe.scenes[c.graphe.depart];
 const choix=()=> (s.actions||[]).filter(a=>(a.si||[]).every(k=>faits.has(k))&&!(a.sauf||[]).some(k=>faits.has(k)));
 for(const id of suite){
  let a=choix().find(x=>x.id===id);if(!a)throw Error("Passage du carnet impossible.");
  for(const z of a.retire||[])faits.delete(z);
  for(const z of a.ajoute||[])faits.add(z);
  s=c.graphe.scenes[a.vers]
 }
 return {s,choix:choix()}
}
function verifier(j){
 if(!j||j.version!==D.version||!Array.isArray(j.historique)||j.historique.length>500||!j.carnets||Array.isArray(j.carnets)||typeof j.carnets!=="object")throw Error("Édition ou journal incompatible.");
 let h="aucun",droits=[];
 for(const a of j.historique){const n=etape(h,a);if(!n.fin)throw Error("Une expédition est inachevée.");h=n.fin;droits.push(h)}
 const n=etape(h,j.suite);if(n.fin)droits.push(n.fin);
 for(const [id,p] of Object.entries(j.carnets)){
  const [numero,k,...fin]=id.split("/"),gain=droits[Number(numero)-1];
  if(!gain||String(Number(numero))!==numero||fin.length)throw Error("Carnet sans voyage.");
  carnet(gain,k,p)
 }
 return n
}
function garder(){try{localStorage.setItem(cle,JSON.stringify(local))}catch(e){alerte("Le stockage local est indisponible. Enregistre le journal dans un fichier.")}}
function importer(j){verifier(j);local=j;etat=null;votes={};signal="";ouvert=null;derniereVue="";alerte("");renduLocal()}
function renduLocal(){
 const n=verifier(local);
 const role=joueur,actions=Object.fromEntries(Object.keys(n.actions).filter(k=>role==="solo"||[role,"ensemble"].includes(D.actions[k].role)).map(k=>[k,true]));
 rendu({...n,role,actions,presents:role==="solo"?[role]:["pilote","aiguilleur"],signal,votes,tour:local.historique.length+1,sequence:local.suite.length,dernier:local.suite.at(-1)})
}
function radioMessage(v){
 const e=v.etat,delta=e.lest-(e.poste==="rampe"||e.poste==="gare"?2:3);
 if(v.role==="pilote")return "Pilote — "+(delta===0?"Équilibre atteint":delta>0?"Fret trop lourd":"Fret trop léger");
 return "Aiguilleur — Cuve à "+e.lest*25+" %"+(e.poste==="aiguille"?" · "+(e.voie!=="face"?"voies séparées":e.glace==="gel"?"aiguille gelée":"levier libre"):"")
}
function action(k){
 if(mouv||!etat)return;
 if(D.reseau){sync(k);return}
 alerte("");
 if(k==="signaler"){signal=radioMessage(etat);renduLocal();return}
 if(k==="suivant"){
  if(!etat.fin)return;
  if(local.historique.length>=500){alerte("Journal rempli. Exporte-le avant de commencer une nouvelle partie.");return}
  local.historique.push(local.suite);local.suite=[];ouvert=null
 }else{
  if(!Object.hasOwn(etat.actions,k))return;
  if(D.actions[k].role==="ensemble"&&joueur!=="solo"){
   votes[joueur]=k;
   if(votes.pilote!==votes.aiguilleur){renduLocal();return}
  }
  if(local.suite.length>=10000){alerte("Trop de commandes. Reprends le départ.");return}
  local.suite.push(k)
 }
 votes={};signal="";garder();renduLocal()
}
async function sync(k){
 if(!D.reseau)return;
 if(requete){
  if(k&&requete==="lecture"&&!differe)differe={k,revision:etat.revision};
  return
 }
 requete=k?"action":"lecture";
 try{
  const req={headers:{"X-Poste":jeton},cache:"no-store"};
  if(k){req.method="POST";req.body=JSON.stringify({action:k,revision:etat.revision})}
  const rep=await fetch("/poste",req),v=await rep.json();
  if(!rep.ok)throw Error(v.erreur);
  if(v.sorti){clearInterval(cadre);$("actions").replaceChildren(bouton("Reprendre mon poste",()=>location.reload(),"rejoindre"));$("outils").replaceChildren();$("aider").hidden=true;alerte("Poste libéré. Un équipier de relève peut prendre la suite.");return}
  if(!etat||etat.revision!==v.revision){alerte("");rendu(v)}
 }catch(e){alerte("Liaison locale · "+e.message)}finally{
  requete=false;
  if(differe){
   const attente=differe;differe=null;
   if(etat?.revision===attente.revision)sync(attente.k);
   else alerte("L’équipage a changé la situation. Vérifie ton geste avant de recommencer.")
  }
 }
}
function radio(v){
 const ev={gare:"depart",rampe:"frein",aiguille:"croisement",quai:"croisement",choix:"arrivee",fin:v.fin}[v.etat.poste];
 const el=$("dialogue");el.replaceChildren();const lines=ev==="croisement"&&v.etat.voie==="service"?[{voix:"Ivo",texte:"Le fret passe sous la montagne. On ne verra que ses feux."},{voix:"Nève",texte:"Mon frère lui fera signe quand même."}]:D.dialogues[ev];for(const [i,l] of lines.entries()){
  if(i)el.append(document.createTextNode("  ·  "));el.append(mk("span",l.voix+"  "),document.createTextNode(l.texte))
 }
}
function dessiner(p,voie){
 const x=150+930*p,y=101+.176327*x,xf=1080-930*p;
 let d=0;
 if(voie==="ecart")d=-21*Math.min(1,Math.max(0,1.66-Math.abs(xf-598)/111));
 if(voie==="service")d=47*Math.min(1,Math.max(0,1.6-Math.abs(xf-610)/189));
 $("rouge").setAttribute("transform","translate("+x+" "+y+") rotate(10)");
 $("fret").setAttribute("transform","translate("+(xf-d*.174)+" "+(101+.176327*xf+d*.985)+") rotate(10)")
}
function decor(v,avant){
 const e=v.etat;
 const point=s=>({gare:0,rampe:0,aiguille:.32,quai:1,choix:1,fin:1})[s.etat.poste];
 const p=point(v),a=avant?point(avant):p;
 $("cuve").setAttribute("width",v.role!=="pilote"&&Number.isFinite(e.lest)?e.lest*10:0);
 $("aiguille").setAttribute("stroke",e.glace==="gel"?"#c0f1ff":"#ff9356");
 $("feu").setAttribute("fill",e.voie==="face"?"#ff855b":"#82fac0");
 for(const id of ["voieS","voieT"])$(id).setAttribute("opacity",e.voie==="service"?1:e.heritage==="quais"?.55:.14);
 cancelAnimationFrame(anim);mouv=0;
 const duree=(p>a&&v.tour===avant?.tour&&!matchMedia("(prefers-reduced-motion: reduce)").matches)?(p===1?1500:820):0;
 if(!duree){dessiner(p,e.voie);return}
 const debut=performance.now();mouv=1;document.body.dataset.motion="1";
 function avancer(t){
  const u=Math.min(1,(t-debut)/duree);dessiner(a+(p-a)*u*u*(3-2*u),e.voie);
  if(u<1)anim=requestAnimationFrame(avancer);else{mouv=0;document.body.dataset.motion="0";commandes(etat)}
 }
 anim=requestAnimationFrame(avancer)
}
function instruments(v){
 const e=v.etat,delta=e.tension??(e.lest-(["gare","rampe"].includes(e.poste)?2:3)),m=$("mesures");m.replaceChildren();
 const affiche=v.role!=="aiguilleur",cuve=v.role!=="pilote";
 m.style.gridTemplateColumns=affiche&&cuve?"1.45fr 1fr":"1fr";
 if(affiche){
  const b=mk("div","","measure"),t=mk("div","","track"),needle=mk("i","","needle");
  needle.style.left=Math.max(4,Math.min(96,50+delta*17))+"%";t.append(needle);
  b.append(mk("span","Tension du câble","label"),t,mk("strong",delta?delta<0?"Fret trop léger":"Fret trop lourd":"Équilibre atteint"));m.append(b)
 }
 if(cuve){
  const b=mk("div","","measure"),g=mk("div","","cuves");
  for(let i=0;i<4;i++)g.append(mk("i","",i<e.lest?"plein":""));
  b.append(mk("span","Cuve de fret","label"),g,mk("strong",(e.lest*25)+" % d’eau"));m.append(b)
 }
 $("aiguilleTexte").textContent={gare:"Portes ouvertes",rampe:"À quai",aiguille:e.voie==="service"?"Galerie ouverte":e.voie==="ecart"?"Voies séparées":e.glace==="gel"?"Aiguille gelée":"Levier libre",quai:"À quai",choix:"Rame vide",fin:v.fin==="quais"?"Service rétabli":"Ligne à l’arrêt"}[e.poste];
 $("message").textContent=v.dernier?D.actions[v.dernier].effet:"Après l’avalanche, un dernier groupe attend en montagne. Ramène-le aux Quais dans la cabine orange.";
 $("signal").textContent=v.signal||""
}
function aide(v){
 if(D.reseau)return v.role==="pilote"?"Lis la tension et transmets-la. Un voyant de croisement orange signale que les voies se font face.":"Demande au pilote le sens de la tension. Si le fret est lourd, vide la cuve. Si le fret tire trop peu, remplis-la. Pense au coût de la vapeur.";
 const n=verifier(local),k=n.pistes[0];
 return k?D.actions[k].indice:"Consulte le carnet du voyage pour choisir une suite."
}
function commandes(v){
 const e=v.etat,group=$("actions"),outils=$("outils");group.replaceChildren();outils.replaceChildren();
 $("poste").textContent=v.role==="solo"?"Poste de conduite":roles[v.role]+" · "+(D.reseau?(v.presents.length===2?"binôme présent":"en relève"):"écran partagé");
 $("aider").hidden=!!v.fin;$("aider").onclick=()=>{$("indice").textContent=$("indice").textContent?"":aide(v)};
 if(mouv){group.append(mk("p","Cabines en mouvement…","mono"));return}
 const actes=Object.keys(v.actions);
 for(const k of actes){
   const b=bouton(D.actions[k].titre,()=>action(k),"act-"+k,actes.length===1||["vapeur","decaler","service","chauffer","franchir","descendre"].includes(k)?"primary":"");
   b.dataset.geste=D.actions[k].geste;
   if(v.votes?.[v.role]===k){b.textContent+=" ✓";b.setAttribute("aria-pressed","true")}
   group.append(b)
 }
 const appui={gare:"La cabine bleue sert de contrepoids à la cabine orange.",rampe:"Le réservoir du fret permet de régler la tension. Le frein ne se libère qu’au centre du cadran.",aiguille:e.voie==="face"?"Les cabines arrivent sur la même voie. Sépare-les avant de repartir. Le dégivrage à la vapeur consomme de l’eau.":"La pente se raidit après le pont. Vérifie la tension une dernière fois.",quai:"Attends que tous les voyageurs soient sur le quai.",choix:"Un seul accumulateur pour la nuit. Les arbres des Serres sont en fleurs. Aux Quais, les équipes de relève attendent de remonter.",fin:"Explore une suite dans les carnets ou rejoue la descente avec l’avantage acquis."};
 $("info").textContent=appui[e.poste];
 if(!actes.length&&!v.fin)group.append(mk("p","À l’autre poste de jouer.","label"));
 if(v.fin){
  if(!D.reseau||v.role==="pilote")group.append(bouton("Repartir avec cet avantage",()=>action("suivant"),"suivant","primary"));
  else group.append(mk("p","Le pilote peut relancer une expédition."))
 }
 if(v.role!=="solo"&&!v.fin){
  outils.append(bouton("Transmettre par radio",()=>action("signaler"),"signaler","compact"));
  if(v.relais)outils.append(bouton("Relève · "+D.actions[v.relais].titre,()=>action("relais"),"relais","compact"));
  if(!D.reseau)outils.append(bouton("Passer la main",()=>changer(v.role==="pilote"?"aiguilleur":"pilote"),"main","compact primary"));
  const vts=Object.values(v.votes);
  if(vts.length)$("info").textContent=vts.length===2?"Pas d’accord sur la destination. L’un de vous peut réviser son choix.":"Un vote pour "+(vts[0]==="serres"?"les Serres":"les Quais")+". L’autre équipier doit confirmer ou proposer autre chose."
 }
}
function changer(r){
 if(mouv||D.reseau)return;
 if(joueur==="solo"||r==="solo")votes={};
 joueur=r;alerte("");renduLocal()
}
function afficherRecits(v){
 const h=$("historique");h.replaceChildren();h.hidden=!v.fin&&v.tour===1;
 if(h.hidden)return;
 if(v.fin){
  const final=D.epilogues[v.fin],bloc=mk("article");
  bloc.append(mk("div","Avantage débloqué","label"),mk("h2",final.gain),mk("p",v.fin==="quais"?"Dévie le fret par la galerie de service sans dégivrer l’aiguille ni puiser dans la cuve.":final.capacite));
  for(const [lib,liste] of [["Ce qu’il reste cinq ans après",final.histoire],["Ce qu’on raconte dans les gares",final.recits]]){
   const note=mk("details");note.append(mk("summary",lib));for(const t of liste)note.append(mk("p",t));bloc.append(note)
  }
  h.append(bloc)
 }
 const gains=[];
 if(!D.reseau){
  let g="aucun";for(const s of local.historique){g=etape(g,s).fin;gains.push(g)}
 }
 if(v.fin)gains.push(v.fin);
 if(!gains.length){h.hidden=!v.fin;return}
 const partie=mk("section","","feuille");partie.style.marginTop="12px";
 partie.append(mk("h2","Carnets de la vallée"),mk("p",D.reseau?"Chaque poste peut explorer ces récits séparément.":"Chaque carnet explore une suite possible. Selon tes décisions, un autre épisode peut se débloquer. Les choix restent dans le journal du voyage.","note"));
 const onglets=mk("div","","line"),zone=mk("div");
 partie.append(onglets,zone);h.append(partie);
 let courant=ouvert&&gains[ouvert.i-1]?ouvert.i:gains.length;
 function choisir(i,vers=null){
  courant=i;ouvert={i};onglets.replaceChildren();zone.replaceChildren();
  if(gains.length>1)for(let no=1;no<=gains.length;no++)onglets.append(bouton("Voyage "+no,()=>choisir(no),null,"compact "+(no===i?"primary":"")));
  const gain=gains[i-1],items=D.suites[gain],liste=mk("div","","contrats");
  if(!vers){
   for(const c of items){
    let key=(D.reseau?v.tour:i)+"/"+c.id,hist=local.carnets[key]||[],t=carnet(gain,c.id,hist).s;
    const card=mk("article");card.append(mk("span",c.famille,"label"),mk("h3",c.titre),mk("p",c.accroche),bouton(hist.length?t.fin?"Relire l’issue":"Continuer":"S’engager",()=>choisir(i,c.id),"suite-"+c.id,"compact"));
    liste.append(card)
   }
   zone.append(liste);return
  }
  const key=(D.reseau?v.tour:i)+"/"+vers,c=items.find(n=>n.id===vers),actions=local.carnets[key]||[],vignette=carnet(gain,vers,actions);
  const passage=mk("article");passage.append(mk("h3",c.titre),mk("p",vignette.s.texte));
  for(const a of vignette.choix){
   passage.append(bouton(a.texte,()=>{local.carnets[key]=actions.concat(a.id);if(!D.reseau)garder();choisir(i,vers)},"choix-"+a.id,"primary"))
  }
  if(vignette.s.fin)passage.append(mk("div","Dénouement","label"));
  passage.append(bouton("Retour aux carnets",()=>choisir(i),"retour","compact"));
  if(actions.length)passage.append(bouton("Revenir au geste précédent",()=>{local.carnets[key]=actions.slice(0,-1);if(!D.reseau)garder();choisir(i,vers)},"precedent","compact"));
  zone.append(passage)
 }
 choisir(courant)
}
function rendu(v){
 const ancien=etat;etat=v;const e=v.etat;
 const titres={gare:"Redescendre avant la nuit",rampe:"Trouver le point d’équilibre",aiguille:"Franchir le croisement",quai:"Mettre les passagers à l’abri",choix:"À qui laisser l’accumulateur ?",fin:v.fin==="serres"?"Une nuit sous verre":"La ligne reprend vie"};
 $("objectif").textContent=titres[e.poste];$("voyage").textContent="Voyage "+String(v.tour).padStart(2,"0")+" / "+(D.epilogues[e.heritage]?.gain||"Hiver 01");
 document.body.dataset.etape=e.poste;document.body.dataset.issue=v.fin||"";document.body.dataset.role=v.role;document.body.dataset.tour=v.tour;document.body.dataset.sequence=v.sequence;
 $("indice").textContent="";
 const nav=$("postes");nav.replaceChildren();
 if(D.reseau){nav.append(mk("span",roles[v.role],"mono"),bouton("Quitter le poste",()=>action("partir"),"partir","compact"))}
 else for(const [k,nom] of Object.entries(roles)){
  const b=bouton(k==="solo"?nom:"Duo · "+nom,()=>changer(k),"role-"+k);b.setAttribute("aria-pressed",k===joueur?"true":"false");nav.append(b)
 }
 if(!ancien||ancien.sequence!==v.sequence||ancien.tour!==v.tour||ancien.role!==v.role||ancien.etat.heritage!==e.heritage){
  document.body.dataset.motion="0";decor(v,ancien)
 }
 radio(v);instruments(v);commandes(v);
 const index=[v.tour,v.fin,e.heritage].join("-");
 if(derniereVue!==index){derniereVue=index;afficherRecits(v)}
}
function fichier(){
 const menu=$("fichier");if(D.reseau){menu.append(mk("p","Partie sur le serveur local. Les deux postes partagent la descente.","note"));return}
 menu.append(bouton("Exporter",()=>{
  const lien=mk("a");lien.href=URL.createObjectURL(new Blob([JSON.stringify(local)],{type:"application/json"}));
  lien.download="contrepoids-journal.json";lien.click();setTimeout(()=>URL.revokeObjectURL(lien.href),2000)
 },"export","compact"),bouton("Importer",()=>$("importer").click(),"import","compact"),bouton("Recommencer la descente",()=>{
   if(!confirm("Revenir au départ de cette descente ? Les voyages précédents resteront enregistrés."))return;
   const copie=JSON.parse(JSON.stringify(local));
   for(const k of Object.keys(copie.carnets))if(k.startsWith((copie.historique.length+1)+"/"))delete copie.carnets[k];
   copie.suite=[];importer(copie);garder()
 },"reset","compact"));
 $("importer").onchange=async e=>{try{
  const f=e.target.files[0];if(!f)return;if(f.size>10000000)throw Error("Fichier trop volumineux.");
  const j=JSON.parse(await f.text());verifier(j);if(!confirm("Charger ce journal et remplacer le parcours local ?"))return;importer(j);garder()
 }catch(err){alerte("Import refusé · "+err.message)}finally{e.target.value=""}}
}
fichier();
if(D.reseau){
 if(!jeton)alerte("Utilise l’un des deux liens imprimés par le serveur.");
 else{sync();cadre=setInterval(()=>sync(),450)}
}else{
 try{const ancien=localStorage.getItem(cle);if(ancien)importer(JSON.parse(ancien));else renduLocal()}
 catch(err){alerte("Reprise indisponible. Tu peux importer un journal valide.");renduLocal()}
}

"""
