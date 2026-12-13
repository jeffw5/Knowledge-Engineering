"""Build the SAE Explorer (one self-contained HTML page) from the SAE master markdown.

Usage: python3 build_explorer.py <sae.md> <out.html>
The page reuses the Semantic Architecture Explorer's stylesheet (sa_style.css) and states the version it was built from.
"""
import json, re, sys
from parse_sae import parse

src, out = sys.argv[1], sys.argv[2]
doc = parse(src)
css = open('sa_style.css', encoding='utf-8').read()
m = re.search(r'Version (\d+\.\d+)', doc['title'])
version = m.group(1) if m else '?'
model = json.dumps(doc, ensure_ascii=False).replace('</', '<\\/')

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SAE Explorer</title>
<meta name="claude:search" content="An interactive explorer of the Semantic Architecture Ecosystem, a meta-architecture over five architecture documents. Readers click through diagrams of the member architectures, ownership, dependency edges, the shared lifecycle and the change flow, and filter the decision register and meta-checks. It looks like a documentation site with a sidebar, clickable diagrams and a business or technical lens.">
<style>
__CSS__
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}
.filters input[type=text]{max-width:280px}
.st{display:inline-block;font-family:var(--mono);font-size:11px;padding:1px 9px;border-radius:99px;border:1px solid var(--line)}
.st.Proposed{border-color:var(--amber);color:var(--amber)}.st.Open{border-color:var(--red);color:var(--red)}.st.Decided{border-color:var(--green);color:var(--green)}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:0 0 22px}
ol.flow{padding-left:20px;color:var(--ink2);max-width:76ch}ol.flow li{margin-bottom:6px}
.sectag{font-family:var(--mono);font-size:11px;color:var(--muted)}
main:focus{outline:none}
</style>
</head>
<body data-aud="biz">
<header class="top">
  <div class="brand"><b>SAE Explorer</b><span>Semantic Architecture Ecosystem · built from SAE __VERSION__ (12 December 2026)</span></div>
  <div class="spacer"></div>
  <div class="seg" role="group" aria-label="Audience lens">
    <button id="aud-biz" aria-pressed="true">Business view</button>
    <button id="aud-tech" aria-pressed="false">Technical view</button>
  </div>
  <button class="iconbtn" id="themebtn" aria-label="Toggle light and dark theme">Theme</button>
</header>
<div class="shell">
  <nav class="side" id="nav" aria-label="Explorer pages"></nav>
  <main id="main" tabindex="-1"></main>
</div>
<script id="model" type="application/json">__MODEL__</script>
<script>
(function(){
"use strict";
var M=JSON.parse(document.getElementById('model').textContent);
var $=function(s){return document.querySelector(s)};
var DET={};

/* ---------- model access ---------- */
function sec(n){return M.sections.filter(function(s){return s.title.indexOf(n+'.')===0||s.title.indexOf(n+' ')===0})[0]}
function sub(n){var top=sec(n.split('.')[0]);if(!top)return null;return top.subs.filter(function(s){return s.title.indexOf(n+' ')===0})[0]}
function subNamed(top,name){var s=sec(top);return s?s.subs.filter(function(x){return x.title.indexOf(name)===0})[0]:null}
function blocks(x){return x?x.blocks:[]}
function tables(x){return blocks(x).filter(function(b){return b.t==='table'})}
function lists(x){return blocks(x).filter(function(b){return b.t==='ul'||b.t==='ol'})}
function paras(x){return blocks(x).filter(function(b){return b.t==='p'})}
function strip(h){var d=document.createElement('div');d.innerHTML=h;return d.textContent}

/* ---------- renderers ---------- */
function tableHtml(t,opts){
  opts=opts||{};
  var h='<div class="tblwrap"><table class="tbl"'+(opts.id?' id="'+opts.id+'"':'')+'><thead><tr>';
  t.head.forEach(function(c){h+='<th>'+c+'</th>'});
  h+='</tr></thead><tbody>';
  t.rows.forEach(function(r,i){
    h+='<tr data-row="'+i+'">';
    r.forEach(function(c,j){
      if(opts.statusCol===j){c='<span class="st '+strip(c)+'">'+c+'</span>'}
      h+='<td>'+c+'</td>'});
    h+='</tr>'});
  return h+'</tbody></table></div>';
}
function blockHtml(b){
  if(b.t==='p')return '<p class="prose">'+b.html+'</p>';
  if(b.t==='table')return tableHtml(b);
  var tag=b.t==='ol'?'ol':'ul';
  return '<'+tag+' class="flow">'+b.items.map(function(i){return '<li>'+i+'</li>'}).join('')+'</'+tag+'>';
}
function sectionHtml(x,opts){
  if(!x)return '';
  opts=opts||{};
  var h=opts.noTitle?'':'<h2>'+x.title+'</h2>';
  x.blocks.forEach(function(b){h+=blockHtml(b)});
  return h;
}

/* ---------- svg helpers (as in the Semantic Architecture Explorer) ---------- */
function N(id,x,y,w,h,label,sub,c){
  var cy=y+h/2, ly=sub?cy-4:cy+5, sy=cy+14;
  return '<g class="node" data-id="'+id+'" tabindex="0" role="button" aria-label="'+label+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="9" class="c-'+c+'"/>'+
    '<text class="nl" x="'+(x+w/2)+'" y="'+ly+'">'+label+'</text>'+(sub?'<text class="ns" x="'+(x+w/2)+'" y="'+sy+'">'+sub+'</text>':'')+'</g>';
}
function E(x1,y1,x2,y2,st){return '<line class="edge '+(st||'')+'" x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" marker-end="url(#ar)"/>'}
function T(x,y,s,anchor){return '<text class="lab" x="'+x+'" y="'+y+'"'+(anchor?' text-anchor="'+anchor+'"':'')+'>'+s+'</text>'}
function svg(w,h,body,alt){
  return '<svg viewBox="0 0 '+w+' '+h+'" role="group" aria-label="'+alt+'"><defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--muted)"/></marker></defs>'+body+'</svg>';
}
function fig(id,svgHtml,caption,hint){
  return '<figure><div class="diagram" data-dia="'+id+'">'+svgHtml+'</div><div class="detail" data-panel="'+id+'" aria-live="polite"><div class="hint">'+(hint||'Select any box in the diagram to see what it is and why it matters.')+'</div></div><figcaption>'+caption+'</figcaption></figure>';
}
function cardsFig(id,items,hint){
  var h='<div class="cards" data-dia="'+id+'">';
  items.forEach(function(it){h+='<button class="cardbtn node" data-id="'+it.id+'" aria-pressed="false" data-filter="'+(it.f||'')+'"><b>'+it.t+'</b><span>'+it.s+'</span>'+(it.tag?'<span class="tag">'+it.tag+'</span>':'')+'</button>'});
  return h+'</div><div class="detail" data-panel="'+id+'" aria-live="polite" style="margin-top:12px"><div class="hint">'+(hint||'Select a card for the detail.')+'</div></div>';
}
function showDetail(dia,id){
  var d=(DET[dia]||{})[id]; var panel=document.querySelector('[data-panel="'+dia+'"]'); if(!d||!panel)return;
  var h='<h3>'+d.t+'</h3>';
  h+='<p class="biz"><span class="lens">Business view</span>'+d.biz+'</p>';
  h+='<p class="tech"><span class="lens">Technical view</span>'+d.tech+'</p>';
  if(d.links){h+='<div class="links">';d.links.forEach(function(l){h+='<a href="#'+l[1]+'">'+l[0]+' →</a>'});h+='</div>'}
  panel.innerHTML=h;
  var dg=document.querySelector('[data-dia="'+dia+'"]');
  dg.querySelectorAll('.node').forEach(function(n){var on=n.getAttribute('data-id')===id;n.classList.toggle('sel',on);if(n.tagName==='BUTTON')n.setAttribute('aria-pressed',on?'true':'false')});
}
document.addEventListener('click',function(e){
  var n=e.target.closest('.node');if(!n)return;var dg=n.closest('[data-dia]');if(!dg)return;
  showDetail(dg.getAttribute('data-dia'),n.getAttribute('data-id'));
});
document.addEventListener('keydown',function(e){
  if(e.key!=='Enter'&&e.key!==' ')return;var n=e.target.closest&&e.target.closest('g.node');if(!n)return;
  e.preventDefault();var dg=n.closest('[data-dia]');showDetail(dg.getAttribute('data-dia'),n.getAttribute('data-id'));
});

/* ---------- members ---------- */
var MEMBERS=[
  {id:'sem',sub:'5.1',owner:'Semantic',lc:'Semantic',chg:'Semantic Architecture',c:'blue',label:'Semantic',s:'meaning · SKL'},
  {id:'req',sub:'5.2',owner:'Requirements',lc:'Requirements',chg:'Requirements Engineering Architecture',c:'teal',label:'Requirements Engineering',s:'engineering intent · REG'},
  {id:'gov',sub:'5.3',owner:'Governance',lc:'Governance',chg:'Governance Architecture',c:'amber',label:'Governance (SSOT)',s:'logic · SSOT'},
  {id:'tom',sub:'5.4',owner:'Operating model',lc:'Operating model',chg:'Target Operating Model',c:'purple',label:'Target Operating Model',s:'roles · people'},
  {id:'era',sub:'5.5',owner:'Engineering realization',lc:'Engineering realization',chg:'Engineering Realization',c:'green',label:'Engineering Realization (ERA)',s:'build · test · deploy'}
];
function rowStarting(t,prefix){if(!t)return null;for(var i=0;i<t.raw.length;i++){if(t.raw[i][0].indexOf(prefix)===0)return {raw:t.raw[i],html:t.rows[i],head:t.head}}return null}
function kv(r,skip){if(!r)return '';var h=[];r.head.forEach(function(k,i){if(i>=(skip||1))h.push('<b>'+k+':</b> '+r.html[i])});return h.join('<br>')}
function memberDetail(mb){
  var s=sub(mb.sub);
  var owners=rowStarting(tables(sub('6.1'))[0],mb.owner);
  var lc=rowStarting(tables(sub('9.2'))[0],mb.lc);
  var ch=rowStarting(tables(sec('13'))[0],mb.chg);
  var tech=kv(owners);
  if(lc)tech+='<br><b>Meta-lifecycle:</b> '+lc.html.slice(1).join(' → ');
  if(ch)tech+='<br><b>Adopting version:</b> '+ch.html[2];
  return {t:s?s.title.replace(/^5\.\d /,''):mb.label,biz:s?paras(s).map(function(p){return p.html}).join(' '):'',tech:tech,
    links:[['Authority map','authority'],['Meta-lifecycle','lifecycle'],['Adoption','adoption']]};
}

/* ---------- pages ---------- */
var PAGES=[
 {id:'home',g:'Overview',n:'Ecosystem at a glance',r:pHome},
 {id:'members',g:'Overview',n:'Member architectures',r:pMembers},
 {id:'authority',g:'Rules',n:'Authority map',r:pAuthority},
 {id:'header',g:'Rules',n:'Common header',r:pHeader},
 {id:'deps',g:'Rules',n:'Dependency graph',r:pDeps},
 {id:'lifecycle',g:'Rules',n:'Meta-lifecycle',r:pLifecycle},
 {id:'change',g:'Rules',n:'Change flow',r:pChange},
 {id:'checks',g:'Rules',n:'Meta-checks',r:pChecks},
 {id:'tools',g:'Rules',n:'Tools',r:pTools},
 {id:'adoption',g:'Adoption',n:'Member adoption',r:pAdoption},
 {id:'decisions',g:'Adoption',n:'Decision register',r:pDecisions},
 {id:'risks',g:'Adoption',n:'Risks and open questions',r:pRisks},
 {id:'history',g:'Reference',n:'Version history',r:pHistory},
 {id:'maint',g:'Reference',n:'Maintenance guide',r:pMaint},
 {id:'glossary',g:'Reference',n:'Glossary',r:pGlossary}
];
function head(eyebrow,title,lede){return '<div class="eyebrow">'+eyebrow+'</div><h1 class="page">'+title+'</h1>'+(lede?'<p class="lede">'+lede+'</p>':'')}
function stamp(){return '<div class="mstamp">Built from <b>'+M.title+'</b>, the master document. This page is generated: change the master, then rebuild.</div>'}
function firstP(x){var p=paras(x)[0];return p?p.html:''}

function pHome(){
  var dec=decisionsAll(), cnt={};dec.forEach(function(d){cnt[d.status]=(cnt[d.status]||0)+1});
  var mc=tables(sec('11'))[0];
  var h=head('Semantic Architecture Ecosystem','Ecosystem at a glance',firstP(sec('3')))+stamp();
  h+='<div class="tiles">'+
    tile('Version',M.title.replace(/.*Version /,''))+tile('Status',strip(rowStarting(tables(sec('1'))[0],'Status').html[1]).split('.')[0])+
    tile('Member architectures','5')+tile('Meta-checks',mc?mc.rows.length:'')+
    tile('Decisions',dec.length+' ('+(cnt.Proposed||0)+' proposed, '+(cnt.Open||0)+' open)')+'</div>';
  DET.eco={};
  MEMBERS.forEach(function(mb){DET.eco[mb.id]=memberDetail(mb)});
  var s4=sec('4');
  DET.eco.sae={t:'SAE meta-architecture',biz:firstP(s4),tech:'Authority map (6), common header (7), dependency graph (8), meta-lifecycle (9), change flow (10) and meta-checks (11). The Semantic Architecture hosts it as its meta-model and governance graph.',links:[['Authority map','authority'],['Change flow','change'],['Meta-checks','checks']]};
  var pj=rowStarting(tables(sub('6.1'))[0],'Personas');
  DET.eco.pj={t:'Personas and Jobs',biz:'Outside the five members, referenced by the SKL and the REG.',tech:kv(pj),links:[['Authority map','authority']]};
  var b='';
  b+=N('sem',20,30,200,72,'Semantic','meaning · SKL · hosts the SAE','blue');
  b+=N('req',240,30,200,72,'Requirements Engineering','engineering intent · REG','teal');
  b+=N('gov',460,30,200,72,'Governance (SSOT)','rules · logic · calculations','amber');
  b+=N('tom',680,30,200,72,'Target Operating Model','roles · people · measures','purple');
  b+=E(120,102,120,168)+E(340,102,340,168)+E(560,102,560,168)+E(780,102,780,168);
  b+=T(130,140,'release')+T(350,140,'release')+T(570,140,'release')+T(790,140,'assign');
  b+=N('sae',20,170,860,72,'SAE meta-architecture','authority map · header · edges · meta-lifecycle · change flow · meta-checks','coral');
  b+=E(450,242,450,298);
  b+=T(460,276,'pinned, released versions');
  b+=N('era',240,300,420,72,'Engineering Realization (ERA)','build · test · deploy · two lanes · Virtual Team','green');
  b+=N('pj',700,300,180,72,'Personas and Jobs','outside the five','gray');
  b+='<path class="edge dash" d="M240 336 H70 V244" marker-end="url(#ar)"/>'+T(155,328,'findings, results','middle');
  h+='<h2>The five members and the meta-architecture</h2>'+fig('eco',svg(900,390,b,'SAE ecosystem diagram'),'Four architectures release artifacts; the meta-architecture pins versions and walks impact across them; the ERA builds only from released, pinned versions.');
  var fl=sub('4.1'), inv=sub('4.2');
  h+=sectionHtml(fl)+sectionHtml(inv);
  return h;
}
function tile(k,v){return '<div class="tile"><div class="k">'+k+'</div><div class="v">'+v+'</div></div>'}

function pMembers(){
  var s=sec('5');
  var h=head('Overview','Member architectures',firstP(s))+stamp();
  DET.mem={};
  var items=MEMBERS.map(function(mb){DET.mem[mb.id]=memberDetail(mb);var ch=rowStarting(tables(sec('13'))[0],mb.chg);
    return {id:mb.id,t:mb.label,s:mb.s,tag:ch?strip(ch.html[2]).split(';')[0]:''}});
  h+=cardsFig('mem',items,'Select a member for what it owns, its store and lifecycle, and its adopting version.');
  return h;
}
function pAuthority(){var s=sec('6');return head('Rules','Authority map',firstP(s))+stamp()+sectionHtml(sub('6.1'))+sectionHtml(sub('6.2'))}
function pHeader(){var s=sec('7');return head('Rules','Common artifact header',firstP(s))+stamp()+sectionHtml(sub('7.1'))+sectionHtml(sub('7.2'))}
function pDeps(){
  var s=sec('8');var h=head('Rules','Dependency graph',firstP(s))+stamp();
  var t=tables(sub('8.1'))[0];DET.edge={};
  var cols={Breaks:'red','Requires review':'amber',Informs:'gray'};
  var items=t.raw.map(function(r,i){var id='e'+i;DET.edge[id]={t:r[0],biz:t.rows[i][1],tech:'Example: '+t.rows[i][2]};return {id:id,t:r[0],s:r[1]}});
  h+='<h2>8.1 Edge types and propagation</h2>'+cardsFig('edge',items,'Select an edge type.');
  paras(sub('8.1')).forEach(function(p){h+='<p class="prose" style="margin-top:12px">'+p.html+'</p>'});
  var b='';
  b+=N('rc',330,150,240,64,'Running component','in production','coral');
  b+=N('de',20,40,250,60,'Design element + baseline','REG','teal');
  b+=N('ss',630,40,250,60,'SSOT item versions','Governance','amber');
  b+=N('sk',20,260,250,60,'SKL snapshot','Semantic','blue');
  b+=N('to',630,260,250,60,'Owner role','TOM','purple');
  b+=N('br',330,300,240,60,'Build run','ERA','green');
  b+=E(330,170,270,96)+E(570,170,630,96)+E(330,200,270,270)+E(570,200,630,270)+E(450,214,450,298);
  DET.real={};var rp=paras(sub('8.2')).map(function(p){return p.html}).join(' ');
  [['de','Design element and baseline'],['ss','SSOT item versions'],['sk','SKL snapshot'],['to','Owner role'],['br','Build run'],['rc','Running component']].forEach(function(x){DET.real[x[0]]={t:x[1],biz:rp,tech:'Meta-check MC-08 blocks a running component that lacks any of these realizes edges.',links:[['Meta-checks','checks']]}});
  h+='<h2>8.2 Realizes edges</h2>'+fig('real',svg(900,380,b,'Realizes edges'),'Every running component links to everything it was built from, so the impact walk reaches production.');
  h+=sectionHtml(sub('8.3'))+sectionHtml(sub('8.4'));
  return h;
}
function pLifecycle(){
  var s=sec('9');var h=head('Rules','Meta-lifecycle',firstP(s))+stamp();
  var t=tables(sub('9.1'))[0];DET.lc={};var b='';var cols=['gray','amber','green','coral','red'];
  t.raw.forEach(function(r,i){var id='s'+i,x=20+i*176;b+=N(id,x,40,150,64,r[0],'',cols[i]);if(i<4)b+=E(x+150,72,x+174,72);
    DET.lc[id]={t:r[0],biz:t.rows[i][1],tech:'May another member reference it? '+t.rows[i][2],links:[['Mapping by member','lifecycle']]}});
  h+=fig('lc',svg(900,140,b,'Meta-lifecycle states'),'Five shared states; each member maps its own states onto them.','Select a state.');
  h+=sectionHtml(sub('9.2'));
  return h;
}
function pChange(){
  var s=sec('10');var h=head('Rules','Change flow and causal impact',firstP(s))+stamp();
  var st=lists(sub('10.1'))[0];DET.cf={};var b='';var cols=['blue','coral','coral','purple','green'];
  st.items.forEach(function(it,i){var id='c'+i,x=20+i*178;var name=strip(it).split('.')[0];b+=N(id,x,40,164,64,name,'step '+(i+1),cols[i%5]);if(i<st.items.length-1)b+=E(x+164,72,x+176,72);
    DET.cf[id]={t:(i+1)+'. '+name,biz:it,tech:i===2||i===3?'The impact set is disposed under the severity table (10.2); TOM 1.6 proposes who disposes it and how quickly (E13).':'Section 10.1, step '+(i+1)+'.',links:[['Decision register','decisions']]}});
  b+='<path class="edge dash" d="M814 104 V124 H102 V108" marker-end="url(#ar)"/>'+T(450,138,'an unpredicted effect becomes a new edge','middle');
  h+=fig('cf',svg(900,150,b,'Change flow steps'),'Five steps; observed effects feed back as new edges.','Select a step.');
  h+=sectionHtml(sub('10.2'))+sectionHtml(sub('10.3'))+sectionHtml(sub('10.4'));
  return h;
}
function pChecks(){
  var s=sec('11');var h=head('Rules','Meta-checks',firstP(s))+stamp();
  var t=tables(s)[0];DET.mc={};
  var items=t.raw.map(function(r,i){DET.mc[r[0]]={t:r[0]+' '+r[1],biz:'Fails when '+t.rows[i][2].replace(/^./,function(c){return c.toLowerCase()})+'.',tech:'Effect: '+r[3]+'.'};return {id:r[0],t:r[0]+' · '+r[1],s:r[2],tag:r[3],f:r[3]}});
  h+='<div class="filters" role="group" aria-label="Filter meta-checks"><button class="tab" data-mcf="" aria-pressed="true">All</button><button class="tab" data-mcf="Blocks" aria-pressed="false">Blocks</button><button class="tab" data-mcf="Warns" aria-pressed="false">Warns</button></div>';
  h+=cardsFig('mc',items,'Select a meta-check.');
  paras(s).slice(1).forEach(function(p){h+='<p class="prose" style="margin-top:12px">'+p.html+'</p>'});
  return h;
}
function pTools(){var s=sec('12');var h=head('Rules','Tools and external systems',firstP(s))+stamp();tables(s).forEach(function(t){h+=tableHtml(t)});return h+sectionHtml(sub('12.1'))+sectionHtml(sub('12.2'))}
function pAdoption(){
  var s=sec('13');var h=head('Adoption','Member adoption',firstP(s))+stamp();
  tables(s).forEach(function(t){h+=tableHtml(t)});paras(s).slice(1).forEach(function(p){h+='<p class="prose">'+p.html+'</p>'});
  h+=sectionHtml(sub('14.1'));return h;
}
function decisionsAll(){
  var out=[];tables(sub('14.2')).forEach(function(t){t.raw.forEach(function(r,i){out.push({id:r[0],text:t.rows[i][1],status:r[2],note:t.rows[i][3]})})});return out;
}
function pDecisions(){
  var s=sub('14.2');var h=head('Adoption','Decision register','Every decision the SAE depends on, with its status. Only the council moves a decision to Decided.')+stamp();
  var d=decisionsAll();
  h+='<div class="filters"><button class="tab" data-df="" aria-pressed="true">All ('+d.length+')</button>';
  ['Proposed','Open','Decided'].forEach(function(x){var n=d.filter(function(y){return y.status===x}).length;h+='<button class="tab" data-df="'+x+'" aria-pressed="false">'+x+' ('+n+')</button>'});
  h+='<input type="text" id="dq" placeholder="Search decisions" aria-label="Search decisions"></div>';
  h+='<div class="tblwrap"><table class="tbl" id="dt"><thead><tr><th>ID</th><th>Decision</th><th>Status</th><th>Note</th></tr></thead><tbody>';
  d.forEach(function(x){h+='<tr data-st="'+x.status+'"><td>'+x.id+'</td><td>'+x.text+'</td><td><span class="st '+x.status+'">'+x.status+'</span></td><td>'+x.note+'</td></tr>'});
  return h+'</tbody></table></div>';
}
function pRisks(){return head('Adoption','Risks and open questions','')+stamp()+sectionHtml(sub('14.3'))+sectionHtml(sub('14.4'))}
function pHistory(){var s=sec('2');var h=head('Reference','Version history',firstP(s))+stamp();tables(s).forEach(function(t){h+=tableHtml(t)});paras(s).slice(1).forEach(function(p){h+='<p class="prose">'+p.html+'</p>'});s.subs.forEach(function(x){h+=sectionHtml(x)});h+=sectionHtml(subNamed('1','Versioning rules'));return h}
function pMaint(){var s=sec('15');var h=head('Reference','Maintenance guide',firstP(s))+stamp();s.subs.forEach(function(x){h+=sectionHtml(x)});return h+sectionHtml(sec('16'))}
function pGlossary(){
  var s=M.sections.filter(function(x){return x.title.indexOf('Addendum A')===0})[0];
  var h=head('Reference','Glossary','')+stamp()+'<div class="filters"><input type="text" id="gq" placeholder="Search terms" aria-label="Search terms"></div>';
  tables(s).forEach(function(t){h+=tableHtml(t,{id:'gt'})});return h;
}

/* ---------- shell ---------- */
function nav(){
  var h='',g='';
  PAGES.forEach(function(p,i){if(p.g!==g){g=p.g;h+='<div class="grp">'+g+'</div>'}h+='<a href="#'+p.id+'" data-p="'+p.id+'"><i>'+String(i+1).padStart(2,'0')+'</i>'+p.n+'</a>'});
  $('#nav').innerHTML=h;
}
function go(){
  var id=(location.hash||'#home').slice(1);var i=PAGES.findIndex(function(p){return p.id===id});if(i<0)i=0;var p=PAGES[i];
  var h;try{h=p.r()}catch(err){h=head('Error','This page could not be built','The master document may have changed shape: '+err.message)}
  var prev=PAGES[i-1],next=PAGES[i+1];
  h+='<div class="pager">'+(prev?'<a href="#'+prev.id+'"><small>Previous</small>'+prev.n+'</a>':'<span></span>')+(next?'<a href="#'+next.id+'"><small>Next</small>'+next.n+'</a>':'<span></span>')+'</div>';
  h+='<p class="foot">SAE Explorer, generated from '+M.title+'. Companion to the SAE document, the deck and the change list; it states nothing the document does not.</p>';
  $('#main').innerHTML=h;
  document.querySelectorAll('#nav a').forEach(function(a){a.setAttribute('aria-current',a.getAttribute('data-p')===p.id?'page':'false')});
  window.scrollTo(0,0);$('#main').focus({preventScroll:true});
  wire();
}
function wire(){
  var dq=$('#dq');
  function fd(){var on=document.querySelector('[data-df][aria-pressed="true"]');var st=on?on.getAttribute('data-df'):'';var q=(dq&&dq.value||'').toLowerCase();
    document.querySelectorAll('#dt tbody tr').forEach(function(r){var ok=(!st||r.getAttribute('data-st')===st)&&(!q||r.textContent.toLowerCase().indexOf(q)>=0);r.style.display=ok?'':'none'})}
  document.querySelectorAll('[data-df]').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('[data-df]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});fd()})});
  if(dq)dq.addEventListener('input',fd);
  document.querySelectorAll('[data-mcf]').forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-mcf');document.querySelectorAll('[data-mcf]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    document.querySelectorAll('[data-dia="mc"] .cardbtn').forEach(function(c){c.style.display=(!f||c.getAttribute('data-filter')===f)?'':'none'})})});
  var gq=$('#gq');if(gq)gq.addEventListener('input',function(){var q=gq.value.toLowerCase();document.querySelectorAll('#gt tbody tr').forEach(function(r){r.style.display=r.textContent.toLowerCase().indexOf(q)>=0?'':'none'})});
}
function setAud(a){document.body.setAttribute('data-aud',a);$('#aud-biz').setAttribute('aria-pressed',a==='biz');$('#aud-tech').setAttribute('aria-pressed',a==='tech');try{localStorage.setItem('sae-aud',a)}catch(e){}}
$('#aud-biz').addEventListener('click',function(){setAud('biz')});
$('#aud-tech').addEventListener('click',function(){setAud('tech')});
$('#themebtn').addEventListener('click',function(){var r=document.documentElement;var cur=r.getAttribute('data-theme');var dark=cur?cur==='dark':matchMedia('(prefers-color-scheme:dark)').matches;var nt=dark?'light':'dark';r.setAttribute('data-theme',nt);try{localStorage.setItem('sae-theme',nt)}catch(e){}});
try{var a=localStorage.getItem('sae-aud');if(a)setAud(a);var th=localStorage.getItem('sae-theme');if(th)document.documentElement.setAttribute('data-theme',th)}catch(e){}
window.addEventListener('hashchange',go);
nav();go();
})();
</script>
</body>
</html>
'''
html = HTML.replace('__CSS__', css).replace('__MODEL__', model).replace('__VERSION__', version)
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes; version', version)
