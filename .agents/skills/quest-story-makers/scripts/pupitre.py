"""Données publiques et vues de l’Atlas. Aucun import de dossier de jeu dans le HTML."""
from itertools import product
from tempfile import TemporaryDirectory
import acteurs
import reperes
from repertoire import ASSETS
from singularite import charger, composer, diagnostic
from univers import analyser

DEMONSTRATIONS = (
    ("oreille","Infiltration sonore",["salle_ouverte","corde","diapason","fin_du_bal"],7),
    ("course","Course en équipe",["coéquipière"],1),
    ("cuisine","Enquête culinaire",["glace"],1),
)


def dossier7():
    pieces=[]
    with TemporaryDirectory() as dossier:
        for id_,genre,acquis,initial in DEMONSTRATIONS:
            profil=charger(ASSETS/("profil-"+id_+".json"))
            scene=charger(ASSETS/("scene-"+id_+".json"))
            r=analyser(dossier,profil=profil)
            if r["statut"]!="lu":
                raise ValueError("Vérifier le profil "+id_)
            etats={}
            for bits in product([0,1],repeat=len(acquis)):
                effet=[v for bit,v in zip(bits,acquis) if bit]
                index=sum(x<<i for i,x in enumerate(bits))
                etats[index]=composer(scene,r,effet)
            pieces.append(dict(id=id_,genre=genre,profil=profil,scene=scene,acquis=acquis,
                               initial=initial,etats=etats))
    c=charger(ASSETS/"corvee.json")
    modele=acteurs.lire()
    if not acteurs.audit(modele)["valide"]:
        raise ValueError("Vérifier La dernière mue")
    return dict(pieces=pieces,mue=acteurs.atlas(modele),corpus=reperes.charger(),
                corvee=dict(scene=c,alertes=diagnostic(c)))


STYLE7=r"""
nav{gap:7px;margin-top:16px}nav button{font-size:14px;padding:8px 11px;min-height:40px}
header .frame{padding-top:18px;padding-bottom:18px}
.s7{--or:#a15826;--mer:#1a5559;--pierre:#e6e9df;--coquille:#fffcf3;min-width:0}
.s7 .ligne7{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:11px;margin:0 0 16px}
.s7 .ligne7 h2{margin:0}.s7 h2{letter-spacing:-.7px}.s7 .deux7{display:grid;grid-template-columns:1.16fr 1fr;gap:clamp(16px,3vw,34px);align-items:start}
.s7 .deux7>*{min-width:0}.s7 .mue7{border-radius:14px;overflow:hidden;background:#182f42;color:#f8eed5}.mue7 svg{display:block;width:100%;height:auto}.mue7 figcaption{padding:15px 20px;font-size:15px;color:#eddfc9}
.s7 .mue7 .petit7{color:#eac18a}.s7 .petit7{font-size:12px;letter-spacing:1.8px;font-weight:700;color:var(--or);text-transform:uppercase}
.s7 .caps7{font-size:14px;font-weight:550;color:#486261}
.s7 .roman7{font:normal clamp(18px,1.8vw,22px)/1.44 Georgia,serif;color:#19363b;margin:8px 0 16px}
.s7 button{min-width:0;white-space:normal}.s7 button[aria-pressed=true]{color:white;background:#114f50}
.s7 .pad7{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch;margin:14px 0}
.s7 .pad7 button{flex-grow:1}.s7 .geste7{display:flex;align-items:center;gap:14px;width:100%;text-align:left;padding:13px 15px;margin:9px 0;background:#fffdf7;line-height:1.38;border:1px solid #bec9c1;border-left:4px solid #296864;border-radius:6px}
.s7 .geste7:hover{background:#e2eee6;text-decoration:none}.geste7 span:first-child{flex:none;white-space:nowrap;font:bold 19px/1 Georgia;color:#975024}
.s7 details{border-top:1px solid #bdcbc1;padding:13px 0;margin-top:8px}.s7 summary{cursor:pointer;color:#174e4e;font-weight:650}
.s7 details p{font-size:15px;margin:8px 0}.s7 .note7{padding:16px 18px;border-left:4px solid #b47539;border-radius:0 8px 8px 0;background:#ede7d9;margin-top:12px}
.s7 .ok7{background:#dcebe1;border-left-color:#297269}.s7 .note7 p{font-size:15px}
.s7 .filtres7{display:flex;flex-wrap:wrap;align-items:center;gap:9px;margin:17px 0}
.s7 .filtres7>*{min-width:135px}.s7 .filtres7 select{max-width:290px;flex:1}
.s7 .carte7{background:var(--coquille);border-top:4px solid #1f6060}.s7 .carte7 h3{margin:13px 0 10px}
.s7 .carte7 .muted{margin:5px 0;font-size:14px}.s7 .carte7 details{margin-top:16px}
.s7 .carte7 a{display:block;margin-top:10px}.s7 .lock7{display:grid;gap:8px;margin:16px 0}
.s7 .lock7 label{border:1px solid #bdc9bc;border-radius:8px;background:#fffcf6;display:flex;align-items:center;gap:11px;padding:11px;cursor:pointer}
.s7 input[type=checkbox]{flex:none;width:20px;min-width:20px;height:20px;min-height:20px;accent-color:#216b64}
.s7 .choix7{background:#fffdfa;border-radius:12px;padding:20px;border:1px solid #cbd4ce;margin-bottom:12px}
.s7 .route7{font-size:14px;color:#275d58;font-weight:600;margin-top:7px}.s7 details .route7{display:block;color:#9c4a24}
.s7 .fil7{display:grid;gap:6px;grid-template-columns:repeat(4,1fr);margin:7px 0 18px}.s7 .fil7 span{height:5px;border-radius:4px;background:#d2d7cd}
.s7 .fil7 span.plein7{background:#a25c32}.s7 .pad7 button:disabled{opacity:.42}
@media(max-width:820px){.s7 .deux7{grid-template-columns:1fr}.s7 .ligne7{margin-bottom:12px}.s7 .mue7 figcaption{padding:10px 14px;font-size:14px}.s7 .geste7{font-size:15px}.s7 .filtres7 select{max-width:100%}.s7 .choix7{padding:15px}}
@media(max-width:620px){.s7 .filtres7>*{width:100%;flex:auto}.s7 .roman7{font-size:18px}.s7 .ligne7{gap:8px}header .frame{padding:14px 16px 8px}nav button{min-height:44px}}
"""

PILOTE7=r"""
const sept=JSON.parse($("data").textContent).v7;
let etapes7=[sept.mue.depart],memo7=false,ex7=0,etat7=sept.pieces[0].initial;
let f7={s:"",genre:"",role:"",mode:"",verbe:"",page:0};
function zone7(){root.replaceChildren();let v=el("section","","s7");root.append(v);return v}
function div7(c,...ns){let d=el("div","",c);d.append(...ns);return d}
function touche7(id,t,f,c=""){let b=btn(t,f,c);b.id=id;return b}
function pli7(t,ns){let d=el("details");d.append(el("summary",t),...ns);return d}
function cadre7(t,info){return div7("ligne7",el("h2",t),el("span",info,"petit7"))}
function dessin7(node){
 let svg=svg5("svg",{viewBox:"0 0 680 385",role:"img","aria-label":"Une nacelle sur un câble au-dessus de falaises de grès. Lio est prise dans un lambeau de soie qui ressemble à un oiseau."});
 let add=(t,o,p=svg,txt="")=>{let e=svg5(t,o,txt);p.append(e);return e},path=(d,fill,p=svg,extra={})=>add("path",{d,fill,...extra},p),line=(d,stroke,w=2,p=svg)=>path(d,"none",p,{stroke,"stroke-width":w,"stroke-linecap":"round"});
 let def=add("defs",{}),g=add("linearGradient",{id:"jour7",x2:0,y2:1},def);
 let nuit=node.fin==="derive",aube=node.fin==="quai",fond="#142c3d",sable="#ffdfa1";
 [nuit?"#192f4a":aube?"#427e89":"#576894","#de8171","#ffcc88"].forEach((col,i)=>add("stop",{offset:i*.5,"stop-color":col},g));
 add("rect",{width:680,height:385,fill:"url(#jour7)"});
 add("circle",{cx:490,cy:127+node.tour*12,r:84,fill:sable,opacity:.94});
 for(let i=0;i<16;i++){let x=i*113%680,y=(i*i*73)%211;line("M"+x+" "+y+"q39 -9 76 -6",i%2?"#fbe7c348":"#fbe7c376",1+i%3)}
 path("M0 152L79 105 93 141 134 121 198 201 237 146 258 174 294 152 344 227 378 187 404 203 455 166 480 200 526 176 568 224 639 141 680 144V385H0Z","#b3666d");
 path("M0 208L85 150 178 203 220 181 267 236 293 215 362 271 401 263 445 216 483 249 574 166 680 246V385H0Z","#735271");
 path("M0 226L164 233 201 281 274 265 349 310 419 279 449 289 540 225 680 245V385H0Z","#444261");
 let offset=[0,24,55,77,95][node.tour]||0;
 for(let i=0;i<8;i++){let x=(i*93+offset)%674;line("M"+x+" "+(265+i*14)+"q-34 7 -85 4","#eab19544",4)}
 for(let side of [0,1]){
 let c=add("g",{transform:side?"translate(680 58) scale(-.87 1)":"translate(0 0)"});
 path("M0 88L41 95 120 117 117 143 149 146 167 178 139 212 164 249 198 239 223 275 212 292 249 321 273 400H0Z","#25344b",c);
 path("M0 131L86 162 106 241 129 262 152 309 182 302 203 338 185 404H0Z",fond,c);
 path("M12 78L68 93 122 109 118 130 69 111 47 113Z","#56405a",c);
 line("M97 112L97 46H83V110M85 62L96 89M84 91L97 67",fond,5,c);
 for(let i=0;i<3;i++){let x=35+i*20;line("M"+x+" 108V"+(65+i%2*13),fond,2,c);path("M"+x+" "+(65+i%2*13)+"l-21 2 20 8Z","#fbb267",c)}
 for(let i=0;i<16;i++){let x=i*29%124;line("M"+x+" "+(176+i*13)+"l12 6","#5d5a7044",3,c)}
 }
 line("M0 24 Q305 103 680 88",fond,4);line("M0 30 Q305 109 680 94","#f2bb8a",1.3);
 const pose=(x,y,z,personne)=>{
 let c=add("g",{transform:"translate("+x+" "+y+") scale("+z+")"});
 path("M-12 0H12L10 10H-10Z",fond,c);
 line("M-8 9L-34 69M8 9L34 69M0 8V48",fond,3,c);
 path("M-40 61L39 61 24 83H-23Z",fond,c);path("M-34 65H31L26 71H-29Z",personne?"#ed743d":"#6cbdbe",c);
 add("circle",{cx:8,cy:38,r:7,fill:fond},c);path("M4 42L13 43 23 62H-2Z",fond,c);line("M10 48L24 42 33 51",fond,4,c);
 line("M-16 82L-18 97M19 82L21 97M-31 97H31",fond,3,c);
 path("M4 44Q-25 34 -43 45L-20 45 -33 52 4 48Z",personne?"#ffd384":"#84dcd0",c);
 };
 pose(578-node.tour*24,90,.63,false);
 let x=node.fin?355:222+node.tour*29;
 pose(x,Math.round(24+x*.225-.0002*x*x),1.02,true);
 const libere=etapes7.some((v,i)=>i>0&&sept.mue.noeuds[etapes7[i-1]].choix.some(c=>c.id==="decrocher"&&c.vers===v));
 if(!node.fin){
 let c=add("g",{transform:"translate(410 139) rotate("+(-15+node.tour*10)+")"});
 line("M18 -45V6","#eac79e",1,c);
 path("M-98 -22Q-27 -12 -15 5L-6 0 6 8Q28 -26 86 -36L51 -9 64 -10 18 12 23 27 3 19 -4 54 -18 15 -50 2 -41 11Z","#fce2bccc",c,{stroke:"#fff3d4","stroke-width":1.8});
 for(let i=0;i<4;i++){line("M-4 9L"+(-88+i*16)+" "+(-17+i*7),"#b76868",1,c);line("M6 9L"+(76-i*12)+" "+(-30+i*7),"#b76868",1,c)}
 if(!libere){
 line("M-9 10Q-21 31 -8 63L-17 73","#f9ead9",2,c);add("circle",{cx:-9,cy:67,r:6,fill:fond},c);path("M-10 73L-3 72 3 89H-17Z",fond,c);line("M-7 75L-18 60M-8 85L-14 102M-5 85L6 97",fond,3,c)}
 }
 for(let i=0;i<9;i++)line("M"+(247+i*22)+" "+(323+i%3*3)+"q28 25 57 29","#ae9897",1);
 line("M197 289Q350 418 537 278","#e7ad89",3);
 if(node.fin)for(let i=0;i<26;i++)add("circle",{cx:200+((19*i*i)%282),cy:62+((71*i)%228),r:i%3+1,fill:sable});
 return svg
}
function mue7(){
 const d=sept.mue,idx=etapes7[etapes7.length-1],s=d.noeuds[idx],v=zone7(),rejouer=(chemin)=>{etapes7=chemin;mue7();if(window.scrollY>root.offsetTop)root.scrollIntoView()};
 let gauche=el("div"),droite=el("div"),bande=div7("mue7",dessin7(s)),l=el("figcaption");
 l.append(el("span","Falaises de soie  /  "+(s.fin?"Épilogue":"Rafale "+(s.tour+1)+" sur "+d.limite),"petit7"),el("div",s.fin?"Le col gardera la trace de ton passage.":"Le câble cédera à la quatrième rafale."));
 bande.append(l);gauche.append(bande);
 let actions=div7("pad7",touche7("annuler7","← Un geste",()=>rejouer(etapes7.slice(0,-1))),touche7("debut7","Recommencer",()=>rejouer([d.depart])),touche7("atelier7","Tester une scène",()=>onglet("conception")));
 actions.firstChild.disabled=actions.children[1].disabled=etapes7.length===1;
 let trace=pli7("Ce que les personnages ont perçu",[]);trace.id="decisions7";trace.open=memo7;
 trace.ontoggle=()=>{if(trace.isConnected)memo7=trace.open};
 if(!s.tour)trace.append(el("p","Choisis un geste pour voir qui l’a perçu, par quel moyen et ce que cette personne en déduit."));
 for(let j=1;j<etapes7.length;j++){
 const tour=d.noeuds[etapes7[j]];
 if(!tour.decisions.length)trace.append(el("p","Rafale "+j+" · Pas de nouvelle réaction."));
 for(let a of tour.decisions)trace.append(div7("note7",el("span","Rafale "+j+" · "+a.acteur,"petit7"),el("p",a.action),el("p",a.raison),el("p",a.preuves.join(" / "),"muted")))
 }
 let fil=div7("fil7");for(let j=0;j<d.limite;j++)fil.append(el("span","",j<s.tour?"plein7":""));
 droite.append(el("div",s.fin?"Après la course":"Que fais-tu ?","petit7"),fil,el("p",s.texte,"roman7"));
 for(let [i,c] of s.choix.entries()){
 let b=touche7("agir7-"+c.id,"",()=>rejouer([...etapes7,c.vers]),"geste7");
 b.append(el("span","0"+(i+1)),el("span",c.texte));droite.append(b)
 }
 if(s.fin){droite.dataset.fin=s.fin;
 for(let texte of s.recompenses)droite.append(div7("note7 ok7",el("span","Reconnaissance","petit7"),el("p",texte)));
 for(let texte of s.refus)droite.append(div7("note7",el("span","Refus","petit7"),el("p",texte)));
 droite.append(div7("pad7",touche7("autrefin7","Essayer une autre décision",()=>rejouer(etapes7.slice(0,-1)),"go")))}
 droite.append(trace);gauche.append(actions);
 v.append(cadre7(d.titre,"Récit jouable   /   4 issues"),div7("deux7",gauche,droite));
}
function sauver7(p,k){
 let u=URL.createObjectURL(new Blob([JSON.stringify(p[k],null,2)+"\n"],{type:"application/json"})),a=el("a");
 a.href=u;a.download=k+"-"+p.id+".json";a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)
}
function conception7(){
 let d=sept.pieces[ex7],s=d.scene,b=d.etats[etat7],v=zone7(),gauche=el("div"),droite=el("div"),list=div7("pad7");
 v.append(cadre7("Une mission à l’épreuve du jeu","Atelier   /   3 univers"),el("p","Retire un objet ou change le moment du récit. Les chemins et les actions disponibles sont recalculés pour chaque combinaison."),list);
 sept.pieces.forEach((p,i)=>{
 let t=touche7("exemple7-"+p.id,p.genre,()=>{ex7=i;etat7=p.initial;conception7()});
 t.setAttribute("aria-pressed",i===ex7?"true":"false");list.append(t)});
 let cases=div7("lock7");
 d.acquis.forEach((q,i)=>{
 let l=el("label"),c=el("input");c.type="checkbox";c.id="acquis7-"+i;
 c.checked=!!(etat7&(1<<i));c.onchange=()=>{etat7^=(1<<i);conception7();$(c.id).focus({preventScroll:true})};
 let titres={salle_ouverte:"La salle a ouvert ses portes",corde:"Corde dans les coulisses",diapason:"Diapason en poche",fin_du_bal:"Le bal est terminé","coéquipière":"Coéquipière encore en course",glace:"Glace disponible"};
 l.append(c,el("span",titres[q]||q));cases.append(l)});
 gauche.append(el("span",s.lieu+" · "+s.role,"petit7"),el("h3",s.titre),el("p",s.amorce,"roman7"),el("p",s.obstacle),cases,
 pli7("Si tu passes ton chemin",[el("p",s.absence)]),
 pli7("Indices sans marqueur",s.indices.map(x=>el("p",x))),
 pli7("Adapter dans mon projet",[el("p","Exporte les deux fichiers. Vérifie les actions autorisées et les règles avec tes propres sources, puis remplace les exemples. Le guide du dépôt décrit la procédure."),
 div7("pad7",touche7("profil7","Exporter le profil",()=>sauver7(d,"profil")),touche7("scene7","Exporter la scène",()=>sauver7(d,"scene"))) ]));
 let statut=el("div",b.voies.length+" voie"+(b.voies.length>1?"s":"")+" · "+b.statut,"petit7");statut.id="verdict7";statut.setAttribute("role","status");droite.append(statut,el("br"));
 for(let c of b.voies){
 let carte=div7("choix7",el("b",c.texte));
 if(c.trajet.length)carte.append(el("p",c.trajet.join(" → "),"route7"));
 carte.append(pli7("Révéler la suite",[el("p",c.effet),el("p",c.retour,"lesson")]));droite.append(carte)
 }
 if(!b.voies.length)droite.append(el("p","La scène est suspendue. Rétablis sa condition d’entrée ou reviens avant la fin du bal.","roman7"));
 if(b.ecartees.length){
 let bloc=div7("note7",el("b","Voies retirées"));
 for(let a of b.ecartees){
 let x=s.voies.find(v=>v.id===a.id);bloc.append(el("p",x.texte),el("div",a.raison+" · "+a.motifs.join(" / "),"caps7"))
 }droite.append(bloc)}
 v.append(div7("deux7",gauche,droite));
 let exemple=sept.corvee;
 v.append(pli7("Pourquoi « Compter les dalles de la cour » échoue ici ?",[
 el("p","La seule conséquence prévue est une prime, puis de l’expérience. Le test signale trois problèmes."),
 ...exemple.alertes.map(c=>div7("note7",el("b",c.detail),el("p",c.essai))),
 div7("note7 ok7",el("b","Un comptage utile"),el("p","Dans un beffroi, les coups de cloche décalés révèlent lequel des engrenages a perdu une dent. Le joueur peut le bloquer avant que la passerelle ne pivote. Retirer le décalage supprimerait la déduction."))]))
}
function reperes7(){
 let d=sept.corpus,v=zone7(),form=div7("filtres7"),q=el("input"),res=el("div","","caps7"),cards=div7("grid"),nav=div7("pager");
 let axes=Object.fromEntries(d.genres.map(x=>[x.id,x]));
 v.append(cadre7("Genres et références","48 situations   /   39 jeux"),el("p","Cherche une décision ou un geste. Chaque cas présente son contexte, une transposition originale et un essai à mener dans ton propre jeu. Certaines analyses dévoilent des moments de jeu."),form,res,cards,nav);
 q.id="mots7";q.type="search";q.placeholder="Jeu, geste, situation…";q.setAttribute("aria-label","Chercher une situation");q.value=f7.s;q.oninput=()=>{f7.s=q.value;f7.page=0;rendre()};form.append(q);
 for(let [k,label] of [["genre","Tous les genres"],["mode","Tous les modes"],["role","Tous les rôles"],["verbe","Tous les gestes"]]){
 let sel=el("select");sel.id=k+"7";sel.setAttribute("aria-label",label);sel.add(new Option(label,""));
 let choix=k==="genre"?d.genres.map(g=>[g.nom,g.id]):[...new Set(d.cas.flatMap(c=>c[k+"s"]))].map(x=>[x,x]);
 for(let [t,id] of choix.sort((a,b)=>a[0].localeCompare(b[0],"fr")))sel.add(new Option(t,id));
 sel.value=f7[k];sel.onchange=()=>{f7[k]=sel.value;f7.page=0;rendre()};form.append(sel)
 }
 form.append(touche7("effacer7","Effacer",()=>{f7={s:"",genre:"",role:"",mode:"",verbe:"",page:0};reperes7()}));
 cards.id="cartes7";res.setAttribute("aria-live","polite");
 function rendre(){
 cards.replaceChildren();nav.replaceChildren();let ms=norm(f7.s.trim()).split(/\s+/);
 let retenus=d.cas.filter(c=>["genre","mode","role","verbe"].every(k=>!f7[k]||c[k+"s"].includes(f7[k]))&&ms.every(m=>norm([c.id,c.jeu,c.situation,c.roles,c.verbes,c.modes,c.observation,c.principe,c.transposition,...c.genres.map(g=>axes[g].nom)].join(" ")).includes(m)));
 res.textContent=retenus.length+" résultats"+(f7.genre?" · "+axes[f7.genre].question:"")+(retenus.length?"":" · Essaie un filtre de moins.");
 res.style.marginBottom="17px";
 for(let c of retenus.slice(f7.page*9,f7.page*9+9)){
 let a=el("article","","carte7"),liens=[];
 a.append(el("span",c.id+" · "+c.jeu,"petit7"),el("h3",c.situation),el("p",c.modes.join(" / ")+" · "+c.roles.join(", "),"muted"),el("p",c.observation),el("p",c.principe,"lesson"));
 for(let ref of c.sources){let l=el("a",ref.titre+" ↗");l.href=ref.url;l.rel="noopener noreferrer";l.target="_blank";liens.push(l)}
 a.append(pli7("Transposer et tester",[el("p",c.transposition),el("p","Risque · "+c.risque,"lesson"),el("p",c.essai)]),
  pli7("Sources et versions",liens),div7("chips",...c.verbes.map(x=>el("span",x))));cards.append(a)
 }
 if(retenus.length>9){for(let z of [-1,1]){
 let b=btn(z<0?"← Page précédente":"Page suivante →",()=>{f7.page+=z;rendre();form.scrollIntoView()});b.disabled=z<0?!f7.page:(f7.page+1)*9>=retenus.length;nav.append(b);
 if(z<0)nav.append(el("span",(f7.page+1)+" / "+Math.ceil(retenus.length/9)))
 }}
 }rendre()
}
"""
