"""Lecteur hors ligne des cent fiches et mini-campagne Les Détroits de verre."""
from repertoire import catalogue, FAMILLES, ASSETS
from depot import lire_json


def dossier6():
    return dict(missions=[dict(m,emotion=m["emotion"].capitalize()) for m in catalogue()],familles=FAMILLES,
                carte=lire_json((ASSETS/"detroits.json").read_text(encoding="utf-8")))


STYLE6=r"""
.v6{--bleu:#103847;--sable:#f5ca87;--algue:#14675f}
.v6 .scene6{display:grid;grid-template-columns:1.28fr 1fr;align-items:start;gap:clamp(16px,3vw,40px)}
.v6 .scene6>*{min-width:0}
.v6 .poste6{background:var(--bleu);border-radius:14px;overflow:hidden;color:#f5f4e9}
.v6 .poste6 svg{display:block;width:100%;height:auto}
.v6 .poste6 p{padding:10px 20px 16px;font-size:15px;min-height:64px}
.v6 .cap6{font:normal clamp(27px,3.8vw,52px)/1.04 Georgia,serif;letter-spacing:-.7px;margin:9px 0 18px}
.v6 .notes6{line-height:1.52;color:#2d494b}
.v6 blockquote{margin:18px 0;padding-left:17px;border-left:3px solid #ca863b;font:italic 22px/1.35 Georgia,serif;color:#793c28}
.v6 .palette6{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.v6 .palette6 button{flex:1 1 auto}
.v6 .go{background:#0e5955;font-weight:600}
.v6 .pad6{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;margin-top:12px}
.v6 .pad6 button:first-child{grid-column:2}.v6 .pad6 button:nth-child(2){grid-column:1}
.v6 .pad6 button:last-child{grid-column:2}
.v6 button{min-width:0;white-space:normal}
.v6 .passage6{padding:16px 0;border-top:1px solid #b1c2b9;margin-top:12px}
.v6 .carte6{border-top:4px solid #30817a}
.v6 .carte6:nth-child(3n+2){border-color:#ad7043}.v6 .carte6:nth-child(3n){border-color:#365477}
.v6 .carte6 blockquote{font-size:18px}.v6 .carte6 .bottom button{flex:auto}
.v6 .fiche6{max-width:820px;margin:auto}.v6 .fiche6 h3{margin-top:24px}
.v6 .fiche6 article{margin-top:14px}.v6 .fiche6 .go{text-align:left}
.v6 .deux6{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.v6 .suivi6{background:#e2ebe6;padding:14px 18px;border-radius:10px;margin-top:22px}
.v6 .suivi6 summary{cursor:pointer;font-weight:650}.v6 .suivi6 p{font-size:15px;margin-top:10px}
.v6 .actions6{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;margin-bottom:16px}
.v6 .actions6 button{padding:7px 12px;font-size:15px}
.v6 .choix6{display:grid;gap:10px;margin:18px 0}
.v6 #liste6{margin-top:18px}.v6 .cours6{border-left:3px solid #699188;padding-left:12px;font-size:15px;margin:15px 0}
.v6 .petit6{font-size:14px;color:#405c5f}
.v6 button:focus-visible{outline-offset:1px}
@media(max-width:820px){.v6 .scene6,.v6 .deux6{grid-template-columns:1fr}.v6 .scene6{gap:16px}.v6 .cap6{font-size:34px}}
@media(max-width:620px){header .frame{padding:14px 16px 12px}nav{gap:6px;margin-top:13px;flex-wrap:nowrap;overflow-x:auto;padding-bottom:5px}nav button{white-space:nowrap;flex-shrink:0}header .top small{display:none}.v6 .pad6 button{padding:7px 4px}.v6 .suivi6{padding:12px}.v6 .scene6 blockquote{font-size:19px}.v6 .actions6{margin:0 0 10px}.v6 .cap6{font-size:31px}}
"""

PILOTE6=r"""
const V6=JSON.parse($("data").textContent).v6,qu6=V6.missions;
const cle6="detroits-1", voy6={actif:false,log:[],t:0,ouvert:false};
let texte6="",type6="",nuance6="",debut6=0,lecture6=null;
function neuf6(){return {chap:0,phase:"accueil",choix:[],miroirs:[0,1,0],x:0,y:2,pulses:0,sonde:false,gel:false,marques:0,note:"",dialogue:true}}
let d6=neuf6(),stock6=true;
function valide6(d){
 return d&&Number.isInteger(d.chap)&&d.chap>=0&&d.chap<=2&&["accueil","miroirs","navigation","fin"].includes(d.phase)
 &&!(d.phase==="navigation"&&!d.chap)&&!(d.phase==="miroirs"&&d.chap===1)
 &&Array.isArray(d.choix)&&d.choix.length===d.chap+Number(d.phase==="fin")&&d.choix.every(x=>[0,1,null].includes(x))
 &&Array.isArray(d.miroirs)&&d.miroirs.length===3&&d.miroirs.every(x=>[0,1].includes(x))
 &&[d.x,d.y,d.pulses,d.marques].every(Number.isInteger)&&d.x>=0&&d.x<8&&d.y>=0&&d.y<5&&d.pulses>=0&&d.pulses<=2&&d.marques>=0
 &&[d.gel,d.sonde,d.dialogue].every(x=>typeof x==="boolean")&&typeof d.note==="string"&&d.note.length<500
}
try{const resume=JSON.parse(localStorage.getItem(cle6));if(valide6(resume))d6=resume}catch(e){stock6=false}
function sauver6(){try{localStorage.setItem(cle6,JSON.stringify(d6));stock6=true}catch(e){stock6=false}}
function b6(id,t,f,c=""){let b=btn(t,f,c);b.id=id;return b}
function bloc6(c=""){return el("div","",c)}
function rangee6(...noeuds){let n=bloc6("palette6");n.append(...noeuds);return n}
function amorce6(){root.replaceChildren();let v=bloc6("v6");root.append(v);return v}
function noter6(f,id,sc){
 if(!voy6.actif)return;
 let ms=Math.round(performance.now()-voy6.t);
 if(ms>604800000||voy6.log.length>=5000){voy6.actif=false;return}
 voy6.log.push({ms,id:id||qu6[d6.chap].id,scene:sc||((d6.phase==="navigation"||d6.phase==="miroirs")?d6.phase:d6.chap===1?"navigation":"miroirs"),fait:f});
 let n=$("compte6");if(n){n.textContent=voy6.log.length+" événements en mémoire.";$("export6").disabled=$("vider6").disabled=false}
}
function sortir6(){
 if(mode==="detroits"&&["navigation","miroirs"].includes(d6.phase))noter6("quitter");
 if(mode==="originaux"&&lecture6&&lecture6.etat==="jouer")noter6("quitter",lecture6.m.id,"lecture")
}
function suivi6(v){
 let box=el("details","","suivi6");box.open=voy6.ouvert;box.ontoggle=()=>{voy6.ouvert=box.open};
 const rendre=()=>{
 box.replaceChildren(el("summary",voy6.actif?"Observation en cours · arrêter ou exporter":"Test de jeu local · "+(voy6.log.length?"en pause":"désactivé")));
 let txt=el("p","Avec ton accord, ce test garde en mémoire les actions, le numéro de mission et les temps relatifs dans les deux onglets V6. Aucun texte saisi ni envoi. Le rechargement efface les observations. La partie se sauvegarde séparément dans ce navigateur.");
 let compteur=el("p",voy6.log.length+" événements en mémoire.");compteur.id="compte6";
 let dem=b6("accord6",voy6.actif?"Arrêter":voy6.log.length?"Reprendre l’observation":"J’accepte de commencer",()=>{
 if(!voy6.actif&&!voy6.log.length)voy6.t=performance.now();voy6.actif=!voy6.actif;rendre();
 if(voy6.actif&&mode==="detroits"&&d6.phase!=="fin")noter6(d6.phase==="accueil"?"offre":"reprendre")
 if(voy6.actif&&mode==="originaux"&&lecture6&&["offre","jouer"].includes(lecture6.etat))noter6("reprendre",lecture6.m.id,"lecture")
 },voy6.actif?"":"go");
 let vider=b6("vider6","Effacer le relevé",()=>{voy6.actif=false;voy6.log=[];rendre()});
 let enregistrer=b6("export6","Exporter le JSON",()=>{
 let s=JSON.stringify({format:"detroits-1",accord:true,origine:navigator.webdriver?"automate":"essai",journal:voy6.log});
 let lien=el("a");lien.download="observations-detroits.json";lien.href=URL.createObjectURL(new Blob([s],{type:"application/json"}));lien.click();setTimeout(()=>URL.revokeObjectURL(lien.href),1000)
 });
 box.append(txt,compteur,rangee6(dem,vider,enregistrer));
 function etat(){enregistrer.disabled=vider.disabled=!voy6.log.length}
 etat();box.ontoggle=()=>{voy6.ouvert=box.open;etat()}
 };rendre();v.append(box)
}
function souvenir6(v,m,num,sc){
 let n=bloc6("passage6");n.append(el("p","De mémoire, qu’est-ce qui a changé après ton passage ?","key"));
 let rep=bloc6("choix6");for(let j of [0,1,2])rep.append(b6("memoire"+j,j===2?"Je ne sais plus":m.voies[j].retour,()=>{
 noter6(j===2?"incertain":num===j?"souvenir_juste":"souvenir_autre",m.id,sc);
 n.replaceChildren(el("p","Plus tard","id"),el("p",m.voies[num].retour))
 }));n.append(rep);v.append(n)
}
function horizon6(fin=false){
 let svg=svg5("svg",{viewBox:"0 0 640 355",role:"img","aria-label":"Une immense lune sur le détroit glacé, un phare et une flottille."});
 const a=(t,p)=>svg.append(svg5(t,p)),path=(d,fill)=>a("path",{d,fill});
 let defs=svg5("defs"),g=svg5("linearGradient",{id:"ciel6",x2:"0",y2:"1"});
 for(let [offset,color] of [[0,"#102d48"],[.56,fin?"#da775b":"#547d92"],[1,"#ebbc89"]])g.append(svg5("stop",{offset,"stop-color":color}));
 defs.append(g);svg.append(defs);a("rect",{width:640,height:255,fill:"url(#ciel6)"});
 for(let i=0;i<78;i++)a("circle",{cx:(i*173)%640,cy:(i*i*31)%163,r:i%7?0.85:1.6,fill:"#f1eee0",opacity:.78});
 a("circle",{cx:428,cy:143,r:90,fill:fin?"#ffdb93":"#d7e5df"});
 for(let i=0;i<4;i++)path("M0 "+(53+i*6)+" Q135 12 235 "+(72+i*3)+" T640 40 L640 45 Q340 "+(165+i*4)+" 227 "+(76+i*4)+" T0 "+(70+i*5)+"Z",["#75d7b51e","#9debc52e","#91eece22","#80dad622"][i]);
 path("M0 175L74 114 126 186 203 142 267 198 331 163 393 199 533 98 625 168 640 146V244H0Z","#557888");
 path("M390 201L533 98 602 151 551 135 535 143 516 128 470 167 479 148Z","#bbd7da");
 path("M0 184L90 127 129 184 167 174 260 219 339 209 416 223 531 173 553 188 640 144V258H0Z","#22495c");
 path("M0 239H640V355H0Z","#165168");
 for(let i=0;i<126;i++)a("path",{d:"M"+((i*71)%640)+" "+(243+(i*i*11)%112)+"h"+(8+i%32),stroke:i%2?"#72b3bc":"#326c80","stroke-width":1.6,opacity:.7});
 for(let i=0;i<22;i++)a("path",{d:"M"+(391+Math.sin(i*8)*26)+" "+(242+i*5)+"h"+(i%6*10+12),stroke:"#ffe5b1","stroke-width":2,opacity:.73});
 path("M0 214L61 192 147 200 193 233 243 249 250 270 112 261 0 282Z","#0f2c3b");
 path("M100 202L113 95H137L149 207Z","#fff1d2");path("M124 95H137L149 207H129Z","#af7871");
 path("M108 143L142 130 145 149 105 165Z","#ac4939");path("M105 100V78L125 61 145 78V102Z","#102d3a");
 path("M123 89L642 20V139Z","#fff3b438");a("rect",{x:111,y:81,width:28,height:14,fill:"#ffda7c"});
 for(let [x,y,z] of [[322,266,1],[506,286,1.3],[555,248,.65]]){
 let h=svg5("g",{transform:"translate("+x+" "+y+") scale("+z+")"});
 h.append(svg5("path",{d:"M-36 0L42 -5 28 9H-24Z M-13 0V-15H7V0Z M-2 -10V-47H0V-10Z",fill:"#0f2931"}),svg5("path",{d:"M0 -46L19 -40 0 -35Z",fill:"#fba75d"}),svg5("rect",{x:-9,y:-12,width:12,height:5,fill:"#ffd684"}));svg.append(h)}
 path("M0 308L123 319 157 344 275 355H0ZM640 293L567 318 501 317 439 355H640Z","#0e3041");return svg
}
function miroir6(){
 let svg=svg5("svg",{viewBox:"0 0 640 382",role:"img","aria-label":d6.note||"Coupe de la tour et trajet du rayon."});
 const a=(t,p,txt)=>svg.append(svg5(t,p,txt)),rev=d6.chap===2,C=x=>rev?640-x:x,or="#ffca70",fond="#103847",
 lab=(x,y,t,c="#f0f3e5",z=18)=>a("text",{x:C(x),y,fill:c,"font-size":z,"font-weight":600,"text-anchor":"middle"},t);
 for(let i=0;i<32;i++)a("path",{d:"M"+i*22+" 0v380",stroke:"#244a57"});
 for(let y=0;y<382;y+=22)a("path",{d:"M0 "+y+"h640",stroke:"#244a57"});
 a("rect",{x:C(240)-56,y:18,width:112,height:348,rx:54,fill:"#0f2938",stroke:"#47717d","stroke-width":3});
 let [s,h,b]=d6.miroirs,arrive=s?b===1:h===0,yy=s?311:71;
 for(let j=0;j<2;j++){
 let y=j?311:71;
 a("path",{d:"M"+C(80)+" "+y+"H"+C(534),stroke:"#6e9299","stroke-dasharray":"6 6","stroke-width":2});
 a("rect",{x:C(87)-40,y:y-25,width:80,height:50,rx:6,fill:"#536876",stroke:"#bacacc"});
 lab(87,y+6,"Glace","#fff");
 a("rect",{x:C(519)-87,y:y-29,width:174,height:58,rx:12,fill:arrive&&j===s?"#efb25c":"#24616e",stroke:or,"stroke-width":2});
 lab(519,y+6,(rev?["Port libre","Cap"]:["Planeur","Treuil"])[j],arrive&&j===s?fond:"#fff",21)}
 for(let i=0;i<d6.marques&&i<12;i++)lab(57+i*6,130+i%2*13,"✳","#afddea",16);
 if(!d6.gel){
 const ray="M"+C(82)+" 191H"+C(240)+"V"+yy+"H"+C(arrive?432:127);
 for(let w of [18,6,2])a("path",{d:ray,stroke:w===2?"#fff6b8":or,fill:"none","stroke-width":w,opacity:w===18?.15:1});
 }
 a("circle",{cx:C(82),cy:191,r:26,fill:d6.gel?"#6396a6":or});lab(82,246,d6.gel?"Gel":"Foyer");
 [191,71,311].forEach((y,i)=>{
 a("circle",{cx:C(240),cy:y,r:32,fill:fond,stroke:"#a1cad0","stroke-width":3});
 const d=d6.miroirs[i]?20:-20;
 a("path",{d:"M"+C(220)+" "+(y-d)+" L"+C(260)+" "+(y+d),stroke:"#fff3d3","stroke-width":7,"stroke-linecap":"round"});
 lab(302,y+6,["A","B","C"][i],or,22)});
 lab(475,190,rev?"Dernier feu":"Feu de veille","#94d4ca",20);
 lab(475,220,d6.gel?"Lentille givrée":"Rayon de visée","#f0f4e3",18);
 return svg
}
function obstacle6(x,y){
 if(x<0||x>7||y<0||y>4)return true;
 return (d6.chap===1?["10","11","13","21","23","24","40","42","44","50","63"]:
 ["11","13","21","22","23","33","41","43","51","54","63"]).includes(""+x+y)
 &&!(d6.chap===2&&d6.choix[0]===1&&(""+x+y)===V6.carte.breche)
}
function carte6(){
 let svg=svg5("svg",{viewBox:"0 0 640 394",role:"img","aria-label":"Carte de navigation. Colonne "+(d6.x+1)+", ligne "+(d6.y+1)});
 const a=(t,p,txt)=>svg.append(svg5(t,p,txt)),large=d6.chap===2,portee=large&&d6.choix[1]===1?2:1,or="#f8cb81";
 for(let j=0;j<5;j++)for(let i=0;i<8;i++){
 let x=28+73*i,y=17+73*j,vis=d6.sonde||(large&&d6.choix[0]===0)||Math.max(Math.abs(d6.x-i),Math.abs(d6.y-j))<=portee,
 port=i===7&&(j===0||j===4)&&!large,tour=(""+i+j)===V6.carte.tour&&large;
 a("rect",{x,y,width:69,height:69,rx:7,fill:port||tour?"#eac58b":vis?"#1a5868":"#295063",stroke:port||tour?"#ffebc1":"#346072"});
 if(tour||port){
 a("path",{d:"M"+(x+24)+" "+(y+34)+"h22l-5 -19h-12Z",fill:"#12374b"});
 a("text",{x:x+34,y:y+54,"font-size":16,"font-weight":"bold","text-anchor":"middle",fill:"#102f41"},tour?"Tour":j?"Balise":"Refuge")
 }else if(d6.x===i&&d6.y===j){
 a("ellipse",{cx:x+34,cy:y+37,rx:26,ry:12,fill:or});
 a("path",{d:"M"+(x+28)+" "+(y+31)+"v-14h14v4h-9v10 M"+(x+14)+" "+(y+34)+"l-8 -7v19l8 -7",fill:or});
 for(let k=0;k<3;k++)a("circle",{cx:x+23+10*k,cy:y+37,r:3.3,fill:"#0f3443"});
 }else if(vis&&obstacle6(i,j)){
 a("path",{d:"M"+(x+7)+" "+(y+49)+"l18 -29 8 11 8 -19 20 37Z",fill:"#b7d5d9"});
 a("path",{d:"M"+(x+34)+" "+(y+32)+"l7 -20 20 37h-11Z",fill:"#7398aa"});
 }else if(!vis){
 for(let k=0;k<3;k++)a("path",{d:"M"+(x+10+(k%2)*10)+" "+(y+23+10*k)+"h39",stroke:"#507082","stroke-linecap":"round","stroke-width":4});
 }else a("path",{d:"M"+(x+15)+" "+(y+36)+"q10 -7 20 0t20 0",stroke:"#498491","stroke-width":3,fill:"none"})
 }
 return svg
}
function rep6(){
 let d=d6;
 if(d.phase==="navigation"){
 const b=["nord","sud","ouest","est"].filter((_,i)=>obstacle6(d.x+[0,0,-1,1][i],d.y+[-1,1,0,0][i]));
 return "Position "+(d.x+1)+" sur 8, rang "+(d.y+1)+" sur 5. "+(b.length?"Accès barré vers "+b.join(", ")+". ":"Passage libre. ")+(d.chap===2&&d.choix[1]===0?"Moteur silencieux.":"Émissions sur place · "+d.pulses+" / 3.")
 }
 if(d.phase==="miroirs"){
 let [s,h,b]=d.miroirs;
 return d.gel?"Lentille bloquée par le givre.":(s?"L’étage bas":"L’étage haut")+" renvoie la lumière vers "+((s?b:!h)?(d.chap===2?s?"le cap":"le port":s?"le treuil":"le planeur"):"la glace")+"."
 }
 return d.phase==="fin"?(d.marques?"Cicatrices du voyage · "+d.marques:"Une traversée sans accroc."):"Archipel du Grand Verre · À la veille de la nuit polaire."
}
function raf6(id){
 sauver6();let pos=window.scrollY;detroits6();if(id&&$(id)){$(id).focus({preventScroll:true});window.scrollTo(0,pos)}else if(window.scrollY>root.offsetTop){root.scrollIntoView()}
}
function debutJeu6(){
 d6.phase=d6.chap?"navigation":"miroirs";noter6("accepter");raf6()
}
function gain6(n){
 noter6(n?"voie_b":"voie_a");noter6("retour");d6.choix.push(n);d6.phase="fin";raf6()
}
function avance6(x,y,id){
 noter6("agir");let d=d6;
 if(obstacle6(d.x+x,d.y+y)){noter6("retenter");d.note="La coque frôle un obstacle. Cherche un passage latéral."}
 else{
 if(x<0)noter6("detour");
 d.sonde=false;d.pulses=0;d.x+=x;d.y+=y;d.note="";
 if(d.chap===1&&d.x===7&&[0,4].includes(d.y)){gain6(d.y===0?0:1);return}
 if(d.chap===2&&(""+d.x+d.y)===V6.carte.tour){
 d.phase="miroirs";d.miroirs=[1,1,0];d.note="Tu atteins la tour. Ici, le foyer éclaire depuis la droite.";noter6("offre");raf6();return}
 }
 raf6(id)
}
function emission6(){
 noter6("observer");let d=d6;d.sonde=true;
 if(d.chap===2&&d.choix[1]===0){d.note="Saël étouffe le moteur. La passe entière se dessine."}
 else if(++d.pulses>=3){
 d.x=0;d.y=2;d.pulses=0;d.sonde=false;d.marques++;d.note="Un projecteur accroche la coque. Une barge te ramène à l’entrée. Avance entre deux émissions.";noter6("echouer")
 }else d.note="Le relief restera visible jusqu’au prochain mouvement.";
 raf6("sonar6")
}
function tirer6(){
 let d=d6,[s,h,b]=d.miroirs;
 if(d.gel){d.gel=false;d.note="Le givre cède. La marque restera sur la pierre.";noter6("retenter");raf6("tir6");return}
 noter6("agir");if(s?b:!h){gain6(s);return}
 d.gel=true;d.marques++;d.note="La pierre éclate et couvre la lentille de givre.";noter6("echouer");raf6("tir6")
}
function passage6(reset=false,libre=false){
 let d=neuf6();
 if(libre){d.chap=2;d.choix=[null,null]}
 else if(!reset){d.chap=d6.chap+1;d.choix=[...d6.choix];d.marques=d6.marques}
 d6=d;noter6("offre");raf6()
}
function detroits6(){
 let d=d6,m=qu6[d.chap],v=amorce6(),jeu=bloc6("scene6"),g=bloc6(),h=bloc6("notes6"),haut=bloc6("actions6");
 haut.append(el("span","Les Détroits de verre   /   "+(d.chap+1)+" sur 3","id"),b6("voir100","Parcourir les 100 missions",()=>onglet("originaux")));
 v.append(haut,jeu);jeu.append(g,h);
 let vue=bloc6("poste6"),leg=el("p",(d.note&&d.phase!=="fin"?d.note+" ":"")+rep6());leg.setAttribute("role","status");
 vue.append(d.phase==="navigation"?carte6():d.phase==="miroirs"?miroir6():horizon6(d.phase==="fin"),leg);g.append(vue);
 h.append(el("div",m.lieu,"key"),el("h2",m.titre,"cap6"));
 if(d.phase==="accueil"){
 h.append(el("p",m.condition),el("p",m.signal),el("p",m.alternative),el("blockquote","« "+m.replique+" »"),el("p",m.pnj,"petit6"));
 h.append(rangee6(b6("jouer6",["Prendre le phare","Plonger dans la brume","Guider le convoi"][d.chap],debutJeu6,"go")));
 if(!d.chap)g.append(el("p","Une mini-campagne à deux commandes, la lumière et le sonar. À chaque escale, choisis qui tu aides ou ce que tu emportes. Tes décisions se retrouveront dans la dernière baie.","cours6"),
 b6("solo6","Essayer la finale sans aide",()=>passage6(false,true)))
 }else if(d.phase==="fin"){
 const n=d.choix[d.chap],issue=m.voies[n];
 h.append(el("p",issue.effet,"copy"));
 if(voy6.actif)souvenir6(h,m,n,d.chap===1?"navigation":"miroirs");
 else h.append(el("p",issue.retour,"cours6"));
 h.append(rangee6(b6("suite6",d.chap<2?"Vers "+qu6[d.chap+1].lieu:"Repartir du phare",()=>passage6(d.chap===2),"go"),
 b6("refaire6","Rejouer cette étape",()=>{let x=neuf6();x.chap=d.chap;x.choix=d.choix.slice(0,-1);d6=x;noter6("reprendre");raf6()})));
 if(d.chap===2)g.append(el("p",n?"La flotte met le cap sur le large.":"Au port, les lumières s’allument une à une.","cours6"));
 }else{
 if(d.phase==="miroirs"){
 h.append(el("p",d.chap?"Choisis l’avenir du convoi. Éclaire le port pour accueillir les familles, ou le cap pour franchir le blocus.":"Il reste une charge de chaleur. Réveille le planeur de la fille d’Orme ou libère les ouvriers du treuil."),el("p","A choisit un étage. B et C renvoient le rayon. Suis la lumière avant de décharger le foyer.","cours6"));
 let actions=rangee6(...["A · Centre","B · Haut","C · Bas"].map((t,i)=>{
 let b=b6("tourner"+i,t,()=>{d.miroirs[i]=1-d.miroirs[i];d.note="";noter6("agir");raf6("tourner"+i)});b.disabled=d.gel;return b
 }));g.append(actions,rangee6(b6("tir6",d.gel?"Ventiler la lentille":"Libérer la chaleur",tirer6,"go")))
 }else{
 h.append(el("p",d.chap===1?"Au nord-est, récupère Saël au refuge. Au sud-est, la balise peut te fournir une optique. Tu ne pourras atteindre qu’une des deux.":"Rejoins la tour au milieu du bord est pour indiquer le cap aux navires."),el("p","Les triangles sont des récifs. Le sonar révèle la route jusqu’au prochain mouvement. Trois émissions sur place attirent la patrouille.","cours6"));
 let pad=bloc6("pad6");
 for(let [i,t,x,y] of [["nord","↑ Nord",0,-1],["ouest","← Ouest",-1,0],["sonar6","Sonar",0,0],["est","Est →",1,0],["sud","↓ Sud",0,1]])pad.append(b6(i,t,i==="sonar6"?emission6:()=>avance6(x,y,i),i==="sonar6"?"go":""));
 g.append(pad,el("p","Flèches pour naviguer · S pour sonder","petit6"))
 }
 if(d.dialogue)h.append(el("blockquote","« "+m.replique+" »"),b6("passer6","Masquer la réplique",()=>{d.dialogue=false;noter6("passer_dialogue");raf6()}));
 }
 if(d.chap===2){
 let rec=bloc6("passage6");rec.append(el("span","À bord","key"));for(let i of [0,1])rec.append(el("p",d.choix[i]===null?["Sans carte ni brèche dans la digue.","Sans pilote ni longue-vue."][i]:qu6[i].voies[d.choix[i]].retour,"petit6"));h.append(rec)}
 if(d.chap||d.phase!=="accueil"){
 let reset=el("details","","passage6");reset.append(el("summary","Recommencer"),rangee6(b6("zero6","Effacer cette partie et revenir au phare",()=>{noter6("quitter");passage6(true)})));h.append(reset)}
 h.append(el("p",stock6?"Progression conservée dans ce navigateur.":"Stockage indisponible. Garde cet onglet ouvert pour poursuivre.","petit6"));suivi6(v)
}
document.addEventListener("keydown",e=>{
 if(mode!=="detroits"||d6.phase!=="navigation"||e.altKey||e.ctrlKey||e.metaKey||e.repeat)return;
 let id=({ArrowUp:"nord",ArrowDown:"sud",ArrowLeft:"ouest",ArrowRight:"est",s:"sonar6",S:"sonar6"})[e.key];if(id&&$(id)){e.preventDefault();$(id).click()}
});
function originaux6(){
 let v=amorce6();
 if(lecture6){lire6(v);return}
 v.append(el("div","Dix familles · Cent créations","id"),el("h2","Quel geste te donne envie de jouer ?","cap6"),el("p","Choisis une scène pour en essayer les décisions en texte ou examiner sa conception. Les trois premières ont aussi une version jouable aux commandes.","notes6"));
 let filtre=bloc6("tools"),q=el("input"),f=el("select"),emo=el("select");
 q.id="chercher6";q.type="search";q.placeholder="Chercher un geste, un lieu, un numéro…";q.setAttribute("aria-label","Rechercher une mission");q.value=texte6;
 function options(sel,id,lab,liste,val){sel.id=id;sel.setAttribute("aria-label",lab);sel.add(new Option(lab,""));for(let a of liste)sel.add(new Option(a,a));sel.value=val}
 options(f,"famille6","Toutes les familles",V6.familles,type6);options(emo,"emotion6","Toutes les émotions",[...new Set(qu6.map(m=>m.emotion))].sort((a,b)=>a.localeCompare(b,"fr")),nuance6);
 let res=el("p","","key"),l=bloc6("grid"),nav=bloc6("pager");res.id="resultats6";res.setAttribute("aria-live","polite");l.id="liste6";
 let filtrer=()=>{debut6=0;texte6=q.value;type6=f.value;nuance6=emo.value;afficher()};
 q.oninput=f.onchange=emo.onchange=filtrer;
 filtre.append(q,f,emo,b6("nettoyer6","Effacer",()=>{q.value=f.value=emo.value="";filtrer()}));v.append(filtre,res,l,nav);suivi6(v);
 function afficher(){
 let mots=norm(texte6.trim()).split(/\s+/),lot=qu6.filter(m=>(!type6||m.famille===type6)&&(!nuance6||m.emotion===nuance6)&&mots.every(x=>norm(JSON.stringify(Object.values(m))).includes(x)));
 l.replaceChildren();nav.replaceChildren();res.textContent=lot.length?"Missions "+(debut6+1)+" à "+Math.min(debut6+12,lot.length)+" sur "+lot.length:"Aucune mission. Essaie un autre filtre.";
 for(let m of lot.slice(debut6,debut6+12)){
 let card=el("article","","carte6"),bas=bloc6("bottom");
 let ouvrir=etat=>{lecture6={m,etat,indice:0,perte:false,parle:true};if(etat==="offre")noter6("offre",m.id,"lecture");originaux6();root.scrollIntoView()};
 bas.append(b6("ouvrir"+m.id,"Essayer le choix",()=>ouvrir("offre"),"go"),b6("fiche"+m.id,"Fiche",()=>ouvrir("auteur")));
 card.append(el("div",m.id+" · "+m.famille,"id"),el("h3",m.titre),el("p",m.geste),el("blockquote","« "+m.replique+" »"),el("p",m.emotion+" · "+m.role,"petit6"),bas);l.append(card)}
 for(let s of [-1,1]){let b=btn(s<0?"← Précédentes":"Suivantes →",()=>{debut6+=12*s;afficher();filtre.scrollIntoView()});b.disabled=s<0?!debut6:debut6+12>=lot.length;nav.append(b)}
 }afficher()
}
function lire6(v){
 let a=lecture6,m=a.m,n=bloc6("fiche6"),t=bloc6("actions6"),journal=f=>noter6(f,m.id,"lecture");
 function etat(x,f){if(f)journal(f);a.etat=x;originaux6()}
 let fermer=()=>{if(a.etat==="jouer")journal("quitter");lecture6=null;originaux6();let b=$("ouvrir"+m.id);if(b)b.focus()};
 t.append(b6("retour6","← Répertoire",fermer),el("div",m.id+" · "+m.famille,"id"),b6("auteur6",a.etat==="auteur"?"Essayer le choix":"Voir la fiche",()=>{if(a.etat==="jouer")journal("quitter");if(a.etat==="auteur"){a.perte=false;a.parle=true;etat("offre","offre")}else etat("auteur")}));
 v.append(n);n.append(t,el("h2",m.titre,"cap6"),el("div",m.univers+"  /  "+m.lieu,"key"),el("p",m.condition,"copy"));
 if(a.etat==="auteur"){
 n.append(el("p",m.role+" · "+m.emotion,"id"),el("p",m.pnj),el("blockquote","« "+m.replique+" »"),
 el("h3","Trouver son chemin sans marqueur"),el("p",m.signal),el("p",m.alternative),el("p","Masquer un indice puis l’autre. Où la personne se dirige-t-elle ?","cours6"),
 el("h3","Le geste et sa difficulté"),el("p",m.geste),el("p",m.obstacle));
 let voies=bloc6("deux6");for(let x of m.voies){let ar=el("article");ar.append(el("b",x.action),el("p",x.effet),el("p",x.retour,"lesson"));voies.append(ar)}n.append(voies,
 el("h3","En cas d’échec"),el("p",m.echec.cause),el("p",m.echec.reprise),el("p",m.echec.trace),el("h3","Sans intervention"),el("p",m.absence));
 for(let [k,l] of [["besoins","À prévoir"],["tests","À tester"]]){n.append(el("h3",l));for(let s of m[k])n.append(el("p",s,"cours6"))}
 if(["Q001","Q002","Q003"].includes(m.id))n.append(rangee6(btn("Rejoindre Les Détroits de verre",()=>onglet("detroits"),"go")));
 let cmd=({Q021:"instruction.py --jouer",Q051:"initiatives.py --jouer",Q091:"finale.py --profil direct --jouer arrimer deriver alleger hisser"})[m.id];
 if(cmd)n.append(el("p","Version étendue dans le dépôt · python scripts/"+cmd,"cours6"));
 }else if(a.etat==="offre"){
 n.append(el("p",a.indice?m.alternative:m.signal),rangee6(b6("suivre6","Suivre la piste",()=>etat("jouer","accepter"),"go"),
 b6("autre6","Changer de point de vue",()=>{a.indice=1-a.indice;etat("offre","observer")}),b6("ignorer6","Poursuivre ma route",()=>etat("absence","ignorer"))))
 }else if(a.etat==="jouer"){
 if(a.parle)n.append(el("blockquote","« "+m.replique+" »"),b6("sauter6","Passer la réplique",()=>{a.parle=false;etat("jouer","passer_dialogue")}));
 n.append(el("p",m.geste,"cours6"),el("p",m.obstacle));
 let options=bloc6("choix6");m.voies.forEach((v,i)=>options.append(b6("voie"+i,v.action,()=>{a.num=i;etat("issue",i?"voie_b":"voie_a")},"go")));
 if(!a.perte)options.append(b6("echec6","Essayer le revers",()=>etat("revers","echouer")));n.append(options)
 }else if(a.etat==="revers"){
 n.append(el("p",m.echec.cause),rangee6(b6("reprise6",m.echec.reprise,()=>{a.perte=true;etat("jouer","retenter")},"go")))
 }else if(a.etat==="issue"){
 n.append(el("p",m.voies[a.num].effet),rangee6(b6("later6","Revenir plus tard",()=>etat("retour","retour"),"go")))
 }else{
 if(a.etat==="absence")n.append(el("p",m.absence));
 else if(voy6.actif)souvenir6(n,m,a.num,"lecture");
 else n.append(el("p",m.voies[a.num].retour));
 if(a.perte)n.append(el("p",m.echec.trace,"cours6"));
 n.append(rangee6(b6("relire6","Reprendre au départ",()=>{a.perte=false;a.parle=true;etat("offre","reprendre")}),btn("Autre mission",fermer,"go")))
 }
 suivi6(v)
}
"""
