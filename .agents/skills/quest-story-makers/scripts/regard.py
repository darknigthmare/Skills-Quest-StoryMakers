"""Scène et régie pour l'atlas autonome. Les choix sont ceux du graphe vérifié en Python."""
from comite import examiner
from feuilleton import AXES, BASE, compiler, lire
from parcours import verifier
from retours import rapprocher


def dossier(source=None,lot=None):
    serie=lire(source or BASE/"rappel.json")
    serie.setdefault("sondes",[])
    r=compiler(serie)
    verifier(r["valide"],"Campagne non validée")
    # Les indices de nœud seuls sont éphémères. La sauvegarde repose sur les gestes.
    etats=[[n["scene"],n["details"],n["actions"]] for n in r["noeuds"]]
    return dict(exemple=source is None,serie=serie,etats=etats,debuts=r["entrees"],axes=list(AXES),
                revue=examiner(lire(lot or BASE/"lecture.json")),lecons=rapprocher(lire(BASE/"lecons.json"),[]),
                etudes=lire(BASE/"etudes.json"),echecs=lire(BASE/"echecs.json"))


STYLE = r"""
nav{gap:7px;margin-top:16px}nav button{font-size:14px;padding:8px 11px}header .frame{padding-top:18px;padding-bottom:18px}
@media(max-width:620px){nav{gap:5px;margin-top:12px}nav button{font-size:13px;padding:6px;min-height:37px;flex:auto}#atelier5 .titre5{gap:8px}#atelier5 .chips button{font-size:14px;padding:8px}header .frame{padding:12px 16px}}
#atelier5{--encre:#221e2a;--lueur:#ffd189;--rideau:#802f3c}
#atelier5 .split{display:grid;grid-template-columns:1.55fr 1fr;gap:20px;align-items:start}
#atelier5 .spectacle{background:var(--encre);border-radius:15px;overflow:hidden;color:#fdf1dd}
#atelier5 .acte{padding:clamp(18px,3vw,34px);padding-top:8px}
#atelier5 .acte h2{color:#ffda99;font-size:clamp(27px,3vw,39px);line-height:1.05}
#atelier5 .acte p{font:normal clamp(18px,1.65vw,22px)/1.43 Georgia,serif}
#atelier5 .acte .choix{display:flex;align-items:center;text-align:left;width:100%;margin-top:11px;background:#fff2dc;color:#36222a;border-color:#b9a792;font-size:16px;gap:14px;padding:13px 15px}
#atelier5 .choix b{color:#8e3943;flex:0 0 auto;white-space:nowrap}
#atelier5 .choix:hover{background:#ffcf85;text-decoration:none}
#atelier5 .trace{border-left:3px solid #ffbd74;padding-left:17px;margin:17px 0;color:#ffdaaf}
#atelier5 .trace p{font:normal 15px/1.46 system-ui,sans-serif}
#atelier5 .chart{display:block;width:100%;height:auto}
#atelier5 .curseurs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#atelier5 .curseurs button{min-height:36px;font-size:14px;padding:5px 7px}
#atelier5 .on{background:#813440;color:#fff;border-color:#813440}
#atelier5 summary{cursor:pointer;padding:9px 0;font-weight:650}
#atelier5 details p{font-size:15px}
#atelier5 select{max-width:100%;width:100%;font-size:15px}
#atelier5 .reprise{margin:12px 0 0;display:flex;flex-wrap:wrap;gap:8px}
#atelier5 .review{margin-top:15px;display:grid;gap:14px;grid-template-columns:repeat(3,minmax(0,1fr))}
#atelier5 .legend{border-left:3px solid #963a43;padding:5px 13px;background:#fff8ec;font-size:14px;margin-top:12px}
#atelier5 .titre5{display:flex;justify-content:space-between;gap:15px;align-items:center;flex-wrap:wrap;margin-bottom:18px}
#atelier5 .titre5 h2{font-size:29px;margin:5px 0}
#atelier5 .decors{display:block;width:100%;height:auto}
@media(max-width:900px){#atelier5 .split,#atelier5 .review{grid-template-columns:1fr}#atelier5 .acte p{font-size:18px}#atelier5 .acte .choix{font-size:15px}}
"""

PILOTE = r"""
const V5=JSON.parse($("data").textContent).v5,serie=V5.serie;
const etiquettes=["Action","Exploration","Dialogue","Émotion","Suspense","Spectacle","Trajet","Difficulté"];
const entrees5=Object.keys(serie.entrees);
let suite=[entrees5[0]],comparaison=V5.exemple?7:-1,axe=4,piece=Object.keys(V5.revue.profils)[0],notice="",memo="qsm."+serie.titre+"."+serie.version;
const histo=seq=>{
 if(!Array.isArray(seq)||seq.length<1||seq.length>1001||!seq.every(x=>typeof x==="string")||!Object.hasOwn(V5.debuts,seq[0]))throw Error("Entrée impossible");
 let i=V5.debuts[seq[0]],prev=null;
 return seq.map((id,j)=>{
  let notes=[],suiteEchec=null,lib=serie.entrees[seq[0]].titre;
  if(j){
   let a=prev.actions.find(x=>x.id===id),table=V5.etats[i][2];
   if(!a||!Object.hasOwn(table,id))throw Error("Geste incompatible");
   let [vers,dates]=table[id];i=vers;lib=a.texte;suiteEchec=a.echec;
   notes=[a.effet,...dates.map(k=>serie.calendrier[k].texte)]
  }
  let [n,dt,out]=V5.etats[i],s=serie.scenes[n];prev=s;
  return {s,n,lib,notes,suiteEchec,details:dt.map(k=>s.details[k].texte),gestes:(s.actions||[]).filter(a=>Object.hasOwn(out,a.id))}
 })
};
try{let ancien=localStorage.getItem(memo);if(ancien){const seq=JSON.parse(ancien);histo(seq);suite=seq}}catch(e){notice="Reprise indisponible. Le parcours d’origine est conservé jusqu’au premier choix."}
function jouer5(seq){
 histo(seq);suite=seq;notice="";
 try{localStorage.setItem(memo,JSON.stringify(seq))}catch(e){notice="Stockage local indisponible. Cette partie reste dans la fenêtre."}
 rappel();$("titre-acte").focus({preventScroll:true});$("atelier5").scrollIntoView({block:"start"})
}
function svg5(tag,props={},txt=""){
 let node=document.createElementNS("http://www.w3.org/2000/svg",tag);
 for(const [k,v] of Object.entries(props))node.setAttribute(k,v);
 if(txt)node.textContent=txt;
 return node
}
function decor5(p){
 const soir=p.s.chapitre.startsWith("Extension"),nuit=p.n!=="retour"&&!soir;
 let svg=svg5("svg",{viewBox:"0 0 680 168",class:"decors","aria-hidden":"true"});
 const add=(t,o)=>svg.append(svg5(t,o)),path=(d,fill)=>add("path",{d,fill});
 add("rect",{width:680,height:168,fill:nuit?"#33314a":soir?"#b66653":"#406371"});
 add("circle",{cx:423,cy:soir?87:53,r:soir?60:34,fill:"#ffd398"});
 for(let i=0;i<36;i++)add("circle",{cx:113+(i*137)%446,cy:9+(i*31)%81,r:i%4?.8:1.4,fill:"#ffe5af"});
 for(let i=0;i<26;i++){
  const h=12+i*59%46,x=53+i*23,y=130-h;
  path("M"+x+" 134 v-"+h+" l12 -11 11 11 v"+h+"Z",i%2?"#272534":"#232634");
  for(let j=0;j<h/13-1;j++)add("rect",{x:x+6+(j%2)*8,y:y+4+12*j,width:4,height:6,fill:"#d8a268"})
 }
 path("M0 128H680V168H0Z","#1c2535");
 for(let i=0;i<38;i++)add("rect",{x:87+(i*97)%486,y:131+(i*13)%34,width:3+(i*7)%27,height:1.5,fill:i%4?"#3b5861":"#e9b579"});
 path("M237 132 Q289 140 350 131 L334 144H267Z","#0f1926");
 path("M283 128V53 L244 120Z","#e1a66e");
 path("M288 71L329 122H288Z","#ffd99f");
 if(!soir){
  path("M450 0h3v83h-3Z","#191927");
  path("M433 86q19 12 37 0l-18 17Z","#e5ad60");
  for(let j=0;j<5;j++)add("circle",{cx:435+8*j,cy:84+j%2*4,r:3,fill:"#ffebb6"});
 }
 for(let side of [0,1]){
  const g=svg5("g",{transform:side?"translate(680 0) scale(-1 1)":"translate(0 0)"});
  for(let i=0;i<4;i++)g.append(svg5("path",{d:"M0 0H"+(245-i*36)+" Q175 55 "+(74-i*13)+" 99L"+(123-i*21)+" 168H0Z",fill:["#571e36","#983646","#712338","#421a2e"][i]}));
  g.append(svg5("path",{d:"M0 96Q49 113 91 91L93 96Q55 118 0 102Z",fill:"#e0a45c"}));svg.append(g)
 }
 return svg
}
function courbe(trace){
 const box=el("article"),temps=trace.reduce((s,e)=>s+e.s.minutes,0);
 box.append(el("span","Régie · "+temps+" min prévues","id"),el("h3","Rythme du parcours"));
 const profil=el("select");profil.id="profil-rythme";profil.setAttribute("aria-label","Choisir un profil de référence");
 profil.add(new Option("Parcours en cours uniquement","-1"));
 serie.sondes.forEach((s,i)=>profil.add(new Option("Comparer · "+s.nom,String(i))));
 profil.value=String(comparaison);profil.onchange=()=>{comparaison=Number(profil.value);peindre()};
 const cible=el("div"),options=el("div","","curseurs"),ch=el("div"),vue=el("details");
 function peindre(){
  const svg=svg5("svg",{viewBox:"0 0 360 172",class:"chart",role:"img","aria-label":etiquettes[axe]+" par scène, de zéro à cinq"});
  for(let i=0;i<=5;i++){
   let y=135-23*i;
   svg.append(svg5("line",{x1:24,x2:342,y1:y,y2:y,stroke:"#dce1db"}),svg5("text",{x:6,y:y+4,fill:"#315353","font-size":11},String(i)))
  }
  let x=25,plein=0,alerts=[],coord=[];
  const sonde=serie.sondes[comparaison],autre=sonde?histo([sonde.entree,...(sonde.gestes||[])]):[];
  let duree=autre.reduce((t,e)=>t+e.s.minutes,0),echelle=Math.max(temps,duree);
  const court=axe===2||axe===6?8:16;
  for(let e of trace){
   let v=e.s.rythme[axe],w=e.s.minutes*316/echelle,y=135-23*v;
   plein=v>=4?plein+e.s.minutes:0;
   if(plein>=court&&plein-e.s.minutes<court)alerts.push(e.s.titre);
   const b=svg5("rect",{x,y:20,width:Math.max(1,w-1),height:115,fill:coord.length%4?"#28665a":"#a74945",opacity:.06});
   b.append(svg5("title",{},e.s.titre+" · "+v+"/5 · "+e.s.minutes+" min"));svg.append(b);
   coord.push([x,y],[x+w,y]);x+=w;
  }
  svg.append(svg5("polygon",{points:[...coord,[x,135],[25,135]].join(" "),fill:"#b94846",opacity:.13}),svg5("polyline",{points:coord.join(" "),fill:"none",stroke:"#953542","stroke-width":3}));
  if(autre.length){
   let pts=[],u=25;
   for(let e of autre){const y=135-e.s.rythme[axe]*23;pts.push([u,y]);u+=316*e.s.minutes/echelle;pts.push([u,y])}
   svg.append(svg5("polyline",{points:pts.join(" "),stroke:"#176b62","stroke-width":2,"stroke-dasharray":"5 4",fill:"none"}))
  }
  svg.append(svg5("text",{x:24,y:157,fill:"#48655e","font-size":12},"Départ"),svg5("text",{x:341,y:157,fill:"#48655e","font-size":12,"text-anchor":"end"},echelle+" min"));
  cible.replaceChildren(svg,el("p","Bordeaux · partie en cours"+(autre.length?" · Pointillés verts · "+sonde.nom+" ("+duree+" min)":"") ,"muted"));
  options.replaceChildren(...etiquettes.map((label,j)=>{let b=btn(label,()=>{axe=j;peindre();options.children[j].focus()},axe===j?"on":"");b.setAttribute("aria-pressed",j===axe?"true":"false");return b}));
  ch.replaceChildren(el("p",alerts.length?"Intensité prolongée dès « "+alerts.join(" », « ")+" ». Essayer une respiration avant de couper.":"Aucun passage continu à 4/5 ou plus pendant "+court+" min sur cet axe.","legend"));
  vue.replaceChildren(el("summary","Détail des scènes"),...trace.map(e=>el("p",e.s.titre+" · "+e.s.minutes+" min · "+e.s.rythme[axe]+"/5")))
 }
 peindre();box.append(profil,el("br"),options,cible,ch,vue,el("p","Estimations d’écriture, à confronter à la durée de jeu observée.","muted"));return box
}
function bloc5(t){
 const v=el("div"),head=el("div","","titre5");v.id="atelier5";
 head.append(el("h2",t));v.append(head);root.replaceChildren(v);return [v,head]
}
function rappel(){
 const trace=histo(suite),p=trace.at(-1),[v,h]=bloc5(serie.titre),area=el("div","","split"),scene=el("section","","spectacle"),texte=el("div","","acte");
 const retour=btn("Geste précédent",()=>jouer5(suite.slice(0,-1)));retour.disabled=suite.length<=1;
 const outils=el("div","","chips");
 outils.append(retour,...entrees5.map(k=>btn(serie.entrees[k].titre,()=>jouer5([k]))));
 h.append(outils);
 if(V5.exemple)scene.append(decor5(p));else scene.append(el("br"));scene.append(texte);
 let titre=el("h2",p.s.titre);titre.id="titre-acte";titre.tabIndex=-1;
 texte.append(el("small",p.s.chapitre),titre);
 if(p.notes.length){
  let b=el("div","","trace");if(p.suiteEchec)b.append(el("small",p.suiteEchec+" · La suite se joue ici"));
  for(let n of p.notes)b.append(el("p",n));texte.append(b)
 }
 for(let n of [p.s.texte,...p.details])texte.append(el("p",n));
 p.gestes.forEach((g,i)=>{let b=btn("",()=>jouer5([...suite,g.id]),"choix");b.id="geste-"+g.id;b.append(el("b",String(i+1).padStart(2,"0")),el("span",g.texte));texte.append(b)});
 if(p.s.fin)texte.append(el("br"),el("small","Fin · "+p.s.fin));
 const panneaux=el("aside"),journal=el("details","","carnet");
 journal.append(el("summary","Relire les choix · "+(trace.length-1)));
 for(let [i,e] of trace.entries())journal.append(el("p",e.lib),...e.notes.map(n=>el("p",n,"muted")),btn("Revenir ici",()=>jouer5(suite.slice(0,i+1))));
 const cas=el("details","","carnet");cas.id="essais5";cas.append(el("summary","Explorer les "+serie.sondes.length+" essais · révélations"));
 for(let test of serie.sondes)cas.append(btn(test.nom,()=>jouer5([test.entree,...(test.gestes||[])])));
 cas.hidden=!serie.sondes.length;
 panneaux.append(courbe(trace),journal,cas,el("p",notice||"Reprise automatique si le stockage local est disponible. Un nouveau départ remplace le parcours courant.","muted"));
 area.append(scene,panneaux);v.append(area);v.dataset.etape=p.n
}

function lecture5(){
 const [v,h]=bloc5("La table de lecture"),groupes=V5.revue.profils,sel=el("select");
 sel.id="echantillon";sel.setAttribute("aria-label","Choisir un passage");
 for(const [k,p] of Object.entries(groupes))sel.add(new Option(p.titre,k));
 sel.value=piece;sel.onchange=()=>{piece=sel.value;lecture5();$("echantillon").focus()};h.append(sel);
 const p=groupes[piece],pairs=V5.revue.paires.filter(c=>c.missions.includes(piece));
 v.append(el("p","Neuf lectures guidées à partir des informations de la fiche. Les résultats servent à préparer un essai.","muted"),el("p",p.structure.join(" → "),"key"));
 for(const c of pairs){
  const k=c.missions.find(k=>k!==piece),a=el("div","","legend");
  a.append(el("b",c.diagnostic+" · "+groupes[k].titre),el("p","Trame "+c.structure+" % · Gestes "+c.experience+" %"),el("p",c.essai),btn("Comparer avec ce cas",()=>{piece=k;lecture5()}));v.append(a)
 }
 for(const s of p.signaux)v.append(el("p",s.risque+" · "+s.correction,"legend"));
 let grid=el("section","","review");v.append(grid);
 for(const l of p.lectures){
  const c=el("article");c.append(el("span",l.role+" · "+l.etat,"id"),el("h3",l.question));
  if(l.appui)c.append(el("p",l.appui));c.append(el("p",l.essai,"lesson"));grid.append(c)
 }
}
function revers5(){
 const [v]=bloc5("Après le revers");
 v.append(el("p","Essayer une autre façon de jouer à partir de ce qui a réellement été perdu. Les douze départs ci-dessous sont des propositions originales.","muted"));
 const grid=el("section","","review");v.append(grid);
 for(const l of V5.echecs){const a=el("article");a.append(el("span","Incident","id"),el("h3",l.incident),el("p",l.reprise),el("p",l.trace,"lesson"),el("p",l.limite,"legend"));grid.append(a)}
}
function etudes5(){
 const [v]=bloc5("Pourquoi le geste reste en mémoire");
 v.append(el("p","Neuf lectures de conception. Les essais proposés sont des variations originales et les risques sont des hypothèses.","muted"));
 const grid=el("section","","review");v.append(grid);
 for(const e of V5.etudes){
  const ref=cas.find(c=>c.id===e.cas),c=el("article"),li=el("a","Source complémentaire ↗");
  li.href=e.source;li.rel="noopener noreferrer";li.target="_blank";
  c.append(el("span",ref.jeu,"id"),el("h3",ref.titre),el("p",ref.actions),el("p",e.force,"lesson"),el("p",e.piege,"legend"),el("p",e.test),el("br"),li);
  c.append(btn("Voir "+e.cas,()=>{onglet("cas");$("q").value=e.cas;filtrer();scrollTo(0,0)}));grid.append(c)
 }
}
function lecons5(){
 const [v,h]=bloc5("D’un projet à l’autre"),box=el("section","","review"),sel=el("select");v.append(el("p","Choisir un domaine pour retrouver les principes à essayer sur le jeu ouvert. Aucun fichier du jeu n’est envoyé.","muted"),box);
 sel.id="domaine";sel.setAttribute("aria-label","Domaines");sel.add(new Option("Tous les domaines",""));
 for(let t of [...new Set(V5.lecons.flatMap(l=>l.domaines))].sort())sel.add(new Option(t,t));h.append(sel);
 function f(){box.replaceChildren();for(const l of V5.lecons){
  if(sel.value&&!l.domaines.includes(sel.value))continue;
  const c=el("article");c.append(el("span",l.domaines.join(" / "),"id"),el("h3",l.principe),el("p",l.condition),el("p",l.essai,"lesson"),el("p",l.limite,"legend"));box.append(c)
 }}
 sel.onchange=f;f()
}
"""
