/* Semantic Architecture Roadmap: the portfolio view over every program graph.
   Reads /api/roadmap (harmonized by the server from GraphDB); writes only through the API. */
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const D=s=>{const [y,m,d]=String(s).split('-').map(Number);return new Date(Date.UTC(y,m-1,d));};
const iso=d=>d.toISOString().slice(0,10);
const fmt=s=>s?D(s).toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'}):'—';
const fmtY=s=>s?D(s).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}):'—';
const days=(a,b)=>Math.round((D(b)-D(a))/864e5);
async function api(method,url,body){const r=await fetch(url,{method,headers:{'Content-Type':'application/json','X-KE-RM':'1'},body:body===undefined?undefined:JSON.stringify(body)});
  const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||('HTTP '+r.status));return j;}

const VIEWS=[['roadmap','Roadmap'],['queue','Queue'],['links','Links & conflicts'],['programs','Programs'],['settings','Settings']];
const S={view:'roadmap',R:null,slip:0,group:'track',crit:true,showLinks:true,open:{},openG:{},level:'groups',msg:''};
const PCOL=['#2E6E8E','#7A5AA6','#2E7D5B','#B8842B','#4F6D8F','#B23A3A','#12305A','#3F7A57'];
const QS={intake:'Intake',queued:'Queued',scheduled:'Scheduled',active:'Active',closed:'Closed'};
const KL={'satisfies':'Satisfies','partly-satisfies':'Partly satisfies','same-work':'Same work','same-gate':'Same gate','external':'External','starts-after':'Starts after'};

function route(){const h=location.hash.slice(1);S.view=VIEWS.some(v=>v[0]===h)?h:'roadmap';render();}
window.addEventListener('hashchange',route);
async function load(){try{S.R=await api('GET','/api/roadmap?slip='+S.slip);S.err='';}catch(e){S.err=e.message;}render();}

function render(){
  $('#nav').innerHTML=VIEWS.map(([k,l])=>`<a href="#${k}" class="${S.view===k?'on':''}">${l}</a>`).join('');
  const R=S.R;
  const g=R&&R.graphdb;
  $('#hmeta').innerHTML=R?`<span class="pillg ${g&&g.ok?'ok':''}"><i></i>${g&&g.ok?'GraphDB connected':'GraphDB offline'}</span><br>Today ${fmtY(R.today)}${R.span?` · portfolio ${fmt(R.span.from)} to ${fmtY(R.span.to)}`:''}`:'Loading…';
  let b='';
  if(S.err)b+=`<div class="banner err">${esc(S.err)}</div>`;
  if(g&&!g.ok)b+=`<div class="banner err"><b>GraphDB is not reachable.</b> The roadmap shows the app's local cache. ${esc(g.text)}</div>`;
  if(g&&g.pending&&g.pending.length)b+=`<div class="banner">${g.pending.length} change set(s) wait to be published to GraphDB (Settings).</div>`;
  if(S.msg)b+=`<div class="banner">${esc(S.msg)}</div>`;
  $('#banners').innerHTML=b;
  if(!R){return;}
  ({roadmap:vRoadmap,queue:vQueue,links:vLinks,programs:vPrograms,settings:vSettings})[S.view]();
}

/* ---------------- roadmap ---------------- */
const SCOL={'not-started':'#C5D0DD','in-progress':'#2E6E8E','at-risk':'#B8842B','blocked':'#B23A3A','done':'#2E7D5B'};
const SLAB={'not-started':'Not started','in-progress':'In progress','at-risk':'At risk','blocked':'Blocked','done':'Done'};
const SORD=['done','in-progress','at-risk','blocked','not-started'];
function rollup(ds){const n=ds.length||1,c={};ds.forEach(d=>c[d.status]=(c[d.status]||0)+1);
  return {n:ds.length,done:c.done||0,pct:Math.round(ds.reduce((a,d)=>a+(d.pct||0),0)/n),counts:c,slipped:ds.filter(d=>d.slip>0).length,
    overdue:ds.filter(d=>d.overdue).length,crit:ds.some(d=>d.crit),start:ds.map(d=>d.start).sort()[0],due:ds.map(d=>d.due).sort().pop(),
    worst:['blocked','at-risk','in-progress','not-started','done'].find(k=>c[k])||'not-started'};}
function groups(p){
  const key=S.group==='package'?'proj':'ws';
  const names=S.group==='package'?Object.fromEntries(p.packages.map(x=>[x.id,x.label])):Object.fromEntries(p.tracks.map(x=>[x.id,x.label]));
  const ord=(S.group==='package'?p.packages:p.tracks).map(x=>x.id);
  const m={};p.deliverables.forEach(d=>{const k=d[key]||'—';(m[k]=m[k]||[]).push(d);});
  return Object.keys(m).sort((a,b)=>(ord.indexOf(a)+1||99)-(ord.indexOf(b)+1||99)).map(k=>({id:k,label:names[k]||k,ds:m[k].sort((a,b)=>a.due.localeCompare(b.due)||a.id.localeCompare(b.id,undefined,{numeric:true})),...rollup(m[k])}));
}
const isOpenP=pid=>S.open[pid]!==false;
const isOpenG=(pid,gid)=>!!(S.openG||{})[pid+'|'+gid];
function setLevel(l){S.level=l;S.open={};S.openG={};(S.R?S.R.programs:[]).forEach(p=>{S.open[p.id]=l!=='programs';if(l==='deliverables')groups(p).forEach(g=>S.openG[p.id+'|'+g.id]=true);});render();}
function vRoadmap(){
  const R=S.R,P=R.programs;
  const sch=P.filter(p=>p.effectiveStart);
  const cc=t=>R.conflicts.filter(c=>c.type===t).length;
  const tile=(n,l,cls,go)=>`<button class="tile ${cls||''}" ${go?`onclick="location.hash='${go}'"`:''}><b>${n}</b><span>${l}</span></button>`;
  const all=rollup(sch.flatMap(p=>p.deliverables));
  const tiles=`<div class="tiles">${tile(P.length,'programs')}${tile(P.filter(p=>p.queueStatus==='active').length,'active','good','queue')}${tile(P.filter(p=>['intake','queued','scheduled'].includes(p.queueStatus)).length,'waiting in the queue','','queue')}${tile(all.done+' / '+all.n,'deliverables done','good')}${tile(all.pct+'%','complete, portfolio')}${tile(cc('held'),'held by a prerequisite',cc('held')?'warn':'','queue')}${tile(cc('link-late'),'cross-program links late',cc('link-late')?'bad':'','links')}${tile(cc('gate-slip'),'gates forecast late',cc('gate-slip')?'warn':'','links')}${tile(R.span?fmtY(R.span.to):'—','portfolio finish')}</div>`;
  const lv=S.level||'groups';
  const ctl=`<div class="toolbar" style="margin-top:14px"><span class="small muted">Expand to</span><span class="seg"><button data-lvl="programs" class="${lv==='programs'?'on':''}">Programs</button><button data-lvl="groups" class="${lv==='groups'?'on':''}">${S.group==='package'?'Packages':'Tracks'}</button><button data-lvl="deliverables" class="${lv==='deliverables'?'on':''}">Deliverables</button></span>
   <span class="small muted" style="margin-left:8px">Roll up by</span><span class="seg"><button data-grp="track" class="${S.group==='track'?'on':''}">Track</button><button data-grp="package" class="${S.group==='package'?'on':''}">Package</button></span>
   <label class="small"><input type="checkbox" id="crit" ${S.crit?'checked':''}> Critical path</label><label class="small"><input type="checkbox" id="lnk" ${S.showLinks?'checked':''}> Cross-program links</label>
   <span class="small muted" style="margin-left:8px">Stress planned tasks</span><input type="range" id="slip" min="0" max="50" step="5" value="${S.slip}" style="width:110px"><b class="mono" id="slipv">${S.slip}%</b>
   <span style="margin-left:auto"></span><button class="btn" onclick="location.hash='queue'">Set start dates</button><a class="btn pri" href="intake.html">Add a project</a></div>`;
  $('#view').innerHTML=`<div class="eb">Portfolio · ${P.length} programs · harmonized ${fmtY(R.today)}</div><h2>One roadmap, every program</h2>
  <p class="lead">Each program keeps its own graph and its own dates. The roadmap starts each one on its requested date, or later when it waits for another program's gate, then shows where the programs need each other. Click ▸ on a program or a ${S.group==='package'?'package':'track'} to open its rollup down to the deliverables.</p>
  ${tiles}${ctl}<div class="card scroll" style="padding:8px 0">${gantt(sch)}</div>
  ${P.filter(p=>!p.effectiveStart).length?`<p class="small muted">Not drawn (no start date and no prerequisite): ${P.filter(p=>!p.effectiveStart).map(p=>esc(p.label)).join(', ')}.</p>`:''}
  <div class="sec grid g2"><div class="card"><h3>Conflicts</h3>${conflictList(8)}</div><div class="card"><h3>Gates across the portfolio</h3>${gateTable()}</div></div>`;
  document.querySelectorAll('[data-grp]').forEach(b=>b.onclick=()=>{S.group=b.dataset.grp;S.openG={};if(S.level==='deliverables')setLevel('deliverables');else render();});
  document.querySelectorAll('[data-lvl]').forEach(b=>b.onclick=()=>setLevel(b.dataset.lvl));
  $('#crit').onchange=e=>{S.crit=e.target.checked;render();};$('#lnk').onchange=e=>{S.showLinks=e.target.checked;render();};
  let t;$('#slip').oninput=e=>{$('#slipv').textContent=e.target.value+'%';clearTimeout(t);t=setTimeout(()=>{S.slip=+e.target.value;load();},250);};
  document.querySelectorAll('[data-tog]').forEach(g=>g.addEventListener('click',()=>{const id=g.dataset.tog;S.open[id]=!isOpenP(id);S.level='custom';render();}));
  document.querySelectorAll('[data-togg]').forEach(g=>g.addEventListener('click',()=>{const k=g.dataset.togg;S.openG=S.openG||{};S.openG[k]=!S.openG[k];S.level='custom';render();}));
}
function miniBar(x,y,w,r){let o=`<rect x="${x}" y="${y}" width="${w}" height="6" rx="3" fill="#EEF2F7"/>`,cx=x;
  SORD.forEach(k=>{const n=r.counts[k]||0;if(!n)return;const ww=w*n/(r.n||1);o+=`<rect x="${cx}" y="${y}" width="${ww}" height="6" fill="${SCOL[k]}"><title>${SLAB[k]}: ${n}</title></rect>`;cx+=ww;});return o;}
function gantt(P){
  if(!P.length)return '<div class="empty">No program has a start date yet. Set one in the Queue.</div>';
  const R=S.R;const from=D(R.span.from),to=D(R.span.to);
  const mon=d=>{const x=new Date(d);x.setUTCDate(x.getUTCDate()-((x.getUTCDay()+6)%7));return x;};
  const a=mon(from),z=new Date(to);z.setUTCDate(z.getUTCDate()+14);
  const LW=400,NW=230,WW=Math.max(14,Math.min(34,980/Math.max(1,(z-a)/6048e5))),weeks=Math.ceil((z-a)/6048e5);
  const X=s=>LW+((D(s)-a)/6048e5)*WW,W=LW+weeks*WW+150;
  const rows=[];
  P.forEach((p,i)=>{const col=PCOL[i%PCOL.length];rows.push({kind:'p',p,col,r:rollup(p.deliverables)});
    if(isOpenP(p.id))groups(p).forEach(gr=>{rows.push({kind:'g',p,gr,col});if(isOpenG(p.id,gr.id))gr.ds.forEach(d=>rows.push({kind:'d',p,gr,d,col}));});});
  const RH=22,top=40,H=top+rows.length*RH+16;
  let ax='',bgs='',body='';
  const pz=new Set();P.forEach(p=>(p.pauses||[]).forEach(z2=>pz.add(z2.from+'|'+z2.to)));
  pz.forEach(k=>{const [f,t2]=k.split('|');ax+=`<rect x="${X(f)}" y="${top-6}" width="${Math.max(2,X(t2)-X(f)+WW/7)}" height="${H-top}" fill="#F3EEDD" opacity=".8"/>`;});
  for(let w=0;w<=weeks;w++){const d=new Date(a);d.setUTCDate(d.getUTCDate()+7*w);const x=LW+w*WW;
    ax+=`<line x1="${x}" x2="${x}" y1="${top-6}" y2="${H-8}" stroke="${d.getUTCDate()<=7?'#D3DCE7':'#EEF2F7'}"/>`;
    if(d.getUTCDate()<=7)ax+=`<text x="${x+3}" y="${top-14}" font-size="10.5" fill="#5E7188">${d.toLocaleDateString('en-GB',{month:'short',year:d.getUTCMonth()===0||w===0?'2-digit':undefined,timeZone:'UTC'})}</text>`;}
  ax+=`<text x="${NW+8}" y="${top-14}" font-size="10" fill="#5E7188">status</text><text x="${LW-10}" y="${top-14}" font-size="10" fill="#5E7188" text-anchor="end">done</text>`;
  const today=R.today;if(D(today)>=a&&D(today)<=z)ax+=`<line x1="${X(today)}" x2="${X(today)}" y1="${top-10}" y2="${H-8}" stroke="#20344B" stroke-width="1.5"/><text x="${X(today)+3}" y="${H-10}" font-size="10" fill="#20344B">today</text>`;
  const rowY={};
  const tr=(t,n)=>t.length>n?t.slice(0,n-1)+'…':t;
  const after=(x,y,txt,fill)=>`<text x="${x+4}" y="${y+15}" font-size="10" fill="${fill||'#5E7188'}">${txt}</text>`;
  rows.forEach((r,i)=>{const y=top+i*RH;
    bgs+=`<rect x="0" y="${y}" width="${W}" height="${RH}" fill="${r.kind==='p'?'#EEF2F7':i%2?'#fff':'#F9FAFC'}"/>`;
    if(r.kind==='p'){const p=r.p,ru=r.r;rowY[p.id]=y;
      const held=p.requestedStart&&p.effectiveStart>p.requestedStart,end=X(p.finish)+WW*.6;
      body+=`<g class="row"><rect class="bg" x="0" y="${y}" width="${W}" height="${RH}" fill="transparent"/>
      <text x="8" y="${y+15}" font-size="12" font-weight="700" fill="#0B1F3A" style="cursor:pointer" data-tog="${esc(p.id)}">${isOpenP(p.id)?'▾':'▸'} ${esc(tr(p.label,22))}<title>${esc(p.label)}</title></text>
      <a href="tracker.html?program=${encodeURIComponent(p.id)}"><text x="${NW-6}" y="${y+15}" font-size="10.5" text-anchor="end" fill="#2E6E8E">tracker ›</text></a>
      ${miniBar(NW+8,y+8,110,ru)}<text x="${LW-10}" y="${y+15}" font-size="11" font-weight="700" text-anchor="end" fill="#0B1F3A">${ru.pct}%</text>
      ${held?`<rect x="${X(p.requestedStart)}" y="${y+7}" width="${Math.max(2,X(p.effectiveStart)-X(p.requestedStart))}" height="8" fill="none" stroke="#B8842B" stroke-dasharray="3 2"/>`:''}
      <rect x="${X(p.effectiveStart)}" y="${y+5}" width="${Math.max(3,end-X(p.effectiveStart))}" height="12" rx="3" fill="${r.col}" opacity="${p.queueStatus==='active'?.9:.45}"><title>${esc(p.label)}: ${fmtY(p.effectiveStart)} to ${fmtY(p.finish)} · ${QS[p.queueStatus]||p.queueStatus}${held?' · held from '+fmtY(p.requestedStart):''} · ${ru.done}/${ru.n} done, ${ru.pct}% complete</title></rect>
      ${p.gates.map(gt=>{const gx=X(gt.forecast),late=gt.lateDays>0;return `${late?`<path d="M${X(gt.planned)} ${y+4}l5 7l-5 7l-5 -7z" fill="none" stroke="#7E6319"/>`:''}<path d="M${gx} ${y+3}l6 8l-6 8l-6 -8z" fill="${late?'#B23A3A':'#C8A951'}" stroke="#fff"><title>${esc(gt.id)} ${esc(gt.label)}: ${fmtY(gt.forecast)}${late?` (${gt.lateDays} days after plan ${fmtY(gt.planned)})`:''}</title></path>`;}).join('')}
      ${after(end+6,y,`${ru.done}/${ru.n}${ru.slipped?` · ${ru.slipped} slipped`:''}${ru.overdue?` · ${ru.overdue} overdue`:''}`,ru.overdue||ru.slipped?'#B23A3A':'#5E7188')}</g>`;}
    else if(r.kind==='g'){const gr=r.gr,k=r.p.id+'|'+gr.id;rowY[k]=y;const open=isOpenG(r.p.id,gr.id);
      const crit=S.crit&&gr.crit,end=X(gr.due)+WW*.6;
      body+=`<g class="row"><rect class="bg" x="0" y="${y}" width="${W}" height="${RH}" fill="transparent"/>
      <text x="20" y="${y+15}" font-size="11.5" fill="#20344B" style="cursor:pointer" data-togg="${esc(k)}">${open?'▾':'▸'} <tspan class="mono" font-size="10.5" fill="#5E7188">${esc(gr.id)}</tspan> ${esc(tr(gr.label,24))}</text>
      ${miniBar(NW+8,y+8,110,gr)}<text x="${LW-10}" y="${y+15}" font-size="10.5" text-anchor="end" fill="#20344B">${gr.pct}%</text>
      <rect x="${X(gr.start)}" y="${y+6}" width="${Math.max(3,end-X(gr.start))}" height="10" rx="3" fill="${r.col}" opacity="${.38+.55*gr.done/(gr.n||1)}" stroke="${crit?'#B23A3A':gr.overdue?'#B8842B':'none'}" stroke-width="${crit?1.6:1}"><title>${esc(gr.label)}: ${gr.n} deliverables, ${gr.done} done, ${gr.pct}% complete${gr.slipped?`, ${gr.slipped} slipped`:''}${gr.overdue?`, ${gr.overdue} overdue`:''}${crit?' · on the critical path':''} · ${fmt(gr.start)} to ${fmtY(gr.due)}</title></rect>
      ${after(end+4,y,`${gr.done}/${gr.n}${gr.slipped?` · ${gr.slipped} slipped`:''}`,gr.slipped?'#B23A3A':'#5E7188')}</g>`;}
    else{const d=r.d;rowY[r.p.id+'#'+d.id]=y;const crit=S.crit&&d.crit,end=X(d.due)+WW*.6;
      body+=`<g class="row"><rect class="bg" x="0" y="${y}" width="${W}" height="${RH}" fill="transparent"/>
      <a href="tracker.html?program=${encodeURIComponent(r.p.id)}#deliverables"><text x="40" y="${y+15}" font-size="11" fill="#20344B"><tspan class="mono" font-size="10" fill="#5E7188">${esc(d.id)}</tspan> ${esc(tr(d.title,26))}<title>${esc(d.id)} ${esc(d.title)}${d.owner?' · '+esc(d.owner):''}</title></text></a>
      <rect x="${NW+8}" y="${y+6}" width="10" height="10" rx="2" fill="${SCOL[d.status]||'#C5D0DD'}"/><text x="${NW+22}" y="${y+15}" font-size="10" fill="#5E7188">${SLAB[d.status]||d.status}</text>
      <text x="${LW-10}" y="${y+15}" font-size="10.5" text-anchor="end" fill="#20344B">${d.pct}%</text>
      ${d.slip>0?`<rect x="${X(d.baseDue)}" y="${y+8}" width="${WW*.6}" height="6" fill="none" stroke="#9AA9BC" stroke-dasharray="2 2"><title>Baseline ${fmtY(d.baseDue)}</title></rect>`:''}
      <rect x="${X(d.start)}" y="${y+7}" width="${Math.max(3,end-X(d.start))}" height="8" rx="2" fill="${SCOL[d.status]==='#C5D0DD'?r.col:SCOL[d.status]}" opacity="${d.status==='not-started'?.45:.85}" stroke="${crit?'#B23A3A':d.overdue?'#B8842B':'none'}" stroke-width="${crit?1.5:1}"><title>${esc(d.id)} ${esc(d.title)} · ${SLAB[d.status]} ${d.pct}% · due ${fmtY(d.due)}${d.slip>0?` (baseline ${fmtY(d.baseDue)}, +${d.slip} wk)`:''}${crit?' · critical path':''}${d.overdue?' · overdue':''}</title></rect>
      ${d.slip>0||d.overdue?after(end+4,y,`${d.slip>0?'+'+d.slip+' wk':''}${d.overdue?' overdue':''}`,'#B23A3A'):''}</g>`;}
  });
  let ln='';
  if(S.showLinks){R.links.forEach(l=>{
    if(!['satisfies','partly-satisfies','starts-after'].includes(l.kind)||l.status==='rejected')return;
    const rowOf=(pid,kind,id)=>{const p=S.R.programs.find(x=>x.id===pid);if(!p)return null;if(!isOpenP(pid)||kind!=='deliverable')return rowY[pid];
      if(rowY[pid+'#'+id]!=null)return rowY[pid+'#'+id];const d=p.deliverables.find(x=>x.id===id);const k=d?(S.group==='package'?d.proj:d.ws):null;return rowY[pid+'|'+k]??rowY[pid];};
    if(l.kind==='starts-after'){const ty=rowY[l.toProgram],fy=rowY[l.fromProgram];const p=S.R.programs.find(x=>x.id===l.fromProgram);if(ty==null||fy==null||!l.providerDate||!p)return;
      const x1=X(l.providerDate),x2=X(p.effectiveStart);ln+=`<path d="M${x1} ${ty+11} C${x1+20} ${ty+11},${x2-20} ${fy+11},${x2} ${fy+11}" fill="none" stroke="#7E6319" stroke-width="1.4" stroke-dasharray="4 3"><title>${esc(l.fromProgram)} starts after ${esc(l.toProgram)} ${esc(l.toId)}</title></path>`;return;}
    if(!l.neededBy||!l.providerDate)return;
    const ty=rowOf(l.toProgram,'deliverable',l.toId),fy=rowOf(l.fromProgram,l.from.split(':')[1],l.fromId);if(ty==null||fy==null)return;
    const late=l.slackDays<0,x1=X(l.providerDate),x2=X(l.neededBy);
    ln+=`<path d="M${x1} ${ty+11} C${x1+30} ${ty+11},${x2-30} ${fy+11},${x2} ${fy+11}" fill="none" stroke="${late?'#B23A3A':'#2E7D5B'}" stroke-width="${late?1.8:1.1}" opacity=".8"><title>${esc(l.fromProgram)} ${esc(l.fromId)} needs ${esc(l.toProgram)} ${esc(l.toId)} by ${fmtY(l.neededBy)}; forecast ${fmtY(l.providerDate)} (${l.slackDays<0?(-l.slackDays)+' days late':l.slackDays+' days slack'})</title></path><circle cx="${x2}" cy="${fy+11}" r="3" fill="${late?'#B23A3A':'#2E7D5B'}"/>`;});}
  return `<svg class="gantt" viewBox="0 0 ${W} ${H}" style="width:100%;min-width:${Math.min(W,1200)}px;display:block" role="img" aria-label="Harmonized roadmap of all programs with expandable rollups">${bgs}${ax}${body}${ln}</svg>
  <div class="legend" style="padding:0 12px">${SORD.map(k=>`<span><i style="background:${SCOL[k]};height:8px"></i>${SLAB[k]}</span>`).join('')}<span><i style="background:#C8A951;height:8px"></i>Gate forecast</span><span><i style="background:#B23A3A"></i>Critical path / late</span><span><i style="background:#2E7D5B"></i>Link with slack</span><span><i style="background:#7E6319"></i>Starts after a gate</span><span><i style="background:#F3EEDD;height:10px"></i>Planned pause</span></div>`;
}
function conflictList(lim){const c=S.R.conflicts;if(!c.length)return '<div class="empty">No conflicts.</div>';
  return `<ul class="conf small" style="margin:0;padding-left:18px">${c.slice(0,lim||999).map(x=>`<li class="t-${esc(x.type)}">${esc(x.text)}</li>`).join('')}</ul>${lim&&c.length>lim?`<p class="small"><a href="#links">All ${c.length} conflicts</a></p>`:''}`;}
function gateTable(){const rows=[];S.R.programs.forEach(p=>p.gates.forEach(g=>rows.push({p,g})));rows.sort((a,b)=>a.g.forecast.localeCompare(b.g.forecast));
  return `<div class="scroll" style="max-height:330px"><table><tr><th>Date</th><th>Program</th><th>Gate</th><th>Status</th></tr>${rows.map(({p,g})=>`<tr><td class="mono">${fmtY(g.forecast)}</td><td class="small">${esc(p.label)}</td><td><b>${esc(g.id)}</b> <span class="small">${esc(g.label)}</span></td><td>${g.lateDays>0?`<span class="slip p">+${g.lateDays} d</span>`:'<span class="slip z">on plan</span>'}</td></tr>`).join('')}</table></div>`;}

/* ---------------- queue ---------------- */
function allGates(except){const out=[];S.R.programs.forEach(p=>{if(p.id!==except)p.gates.forEach(g=>out.push({ref:`${p.id}:gate:${g.id}`,label:`${p.label} · ${g.id} ${g.label}`}));});return out;}
function vQueue(){
  const R=S.R;const P=[...R.programs].sort((a,b)=>(a.queuePriority-b.queuePriority)||String(a.effectiveStart||'9').localeCompare(String(b.effectiveStart||'9')));
  const pre=p=>R.links.filter(l=>l.kind==='starts-after'&&l.fromProgram===p.id);
  $('#view').innerHTML=`<div class="eb">Queue</div><h2>When each program can start</h2>
  <p class="lead">Give a program a requested start, and the gates it must wait for. Its harmonized start is the later of the two: a program can't start before the gates it depends on are forecast to pass. Confirming the start makes the program active; from then on its forecasts belong to the people updating it in the tracker.</p>
  <div class="card scroll" style="padding:0"><table class="q"><tr><th class="num">Priority</th><th>Program</th><th>Status</th><th>Requested start</th><th>Starts after</th><th>Harmonized start</th><th>Finish</th><th>Confirmed</th><th></th></tr>
  ${P.map(p=>`<tr data-p="${esc(p.id)}"><td class="num"><input type="number" min="1" max="99" value="${p.queuePriority}" data-k="queuePriority" style="width:56px;border:1px solid var(--hair);border-radius:6px;padding:3px 6px"></td>
   <td><b>${esc(p.label)}</b><div class="small muted">${esc(p.folder?'KE Roadmap/'+p.folder:'')}</div></td>
   <td><select data-k="queueStatus">${Object.entries(QS).map(([k,l])=>`<option value="${k}" ${p.queueStatus===k?'selected':''}>${l}</option>`).join('')}</select></td>
   <td><input type="date" data-k="requestedStart" value="${esc(p.requestedStart||'')}" ${p.queueStatus==='active'?'title="Active: change the start in the tracker Setup"':''}></td>
   <td>${pre(p).map(l=>`<span class="chip">${esc(l.toProgram)} ${esc(l.toId)}<button data-unpre="${esc(l.to)}" title="Remove">×</button></span>`).join('')}<select data-addpre><option value="">Add a gate…</option>${allGates(p.id).filter(g=>!pre(p).some(l=>l.to===g.ref)).map(g=>`<option value="${esc(g.ref)}">${esc(g.label)}</option>`).join('')}</select></td>
   <td>${p.effectiveStart?`<b>${fmtY(p.effectiveStart)}</b>${p.heldBy.length&&p.requestedStart&&p.effectiveStart>p.requestedStart?`<div class="small" style="color:var(--rev)">held ${days(p.requestedStart,p.effectiveStart)} days</div>`:p.heldBy.length&&!p.requestedStart?'<div class="small muted">from its prerequisites</div>':''}`:'<span class="muted small">waiting: no date</span>'}</td>
   <td>${p.finish?fmtY(p.finish):'—'}</td>
   <td><input type="checkbox" data-k="startConfirmed" ${p.startConfirmed?'checked':''}></td>
   <td><a class="btn small" href="tracker.html?program=${encodeURIComponent(p.id)}">Tracker</a></td></tr>`).join('')}</table></div>
  <div id="qmsg" class="small" style="margin-top:6px"></div>`;
  const save=async(pid,body)=>{try{await api('PUT','/api/programs/'+encodeURIComponent(pid)+'/queue',body);$('#qmsg').innerHTML='<span class="ok">Saved to the program graph.</span>';await load();}catch(e){$('#qmsg').innerHTML='<span class="err">'+esc(e.message)+'</span>';}};
  document.querySelectorAll('tr[data-p]').forEach(tr=>{const pid=tr.dataset.p,p=R.programs.find(x=>x.id===pid);
    tr.querySelectorAll('[data-k]').forEach(i=>i.onchange=()=>{const k=i.dataset.k;save(pid,{[k]:i.type==='checkbox'?i.checked:i.type==='number'?+i.value:i.value||null});});
    const cur=()=>pre(p).map(l=>l.to);
    const add=tr.querySelector('[data-addpre]');add.onchange=()=>{if(add.value)save(pid,{prerequisites:[...cur(),add.value]});};
    tr.querySelectorAll('[data-unpre]').forEach(b=>b.onclick=()=>save(pid,{prerequisites:cur().filter(x=>x!==b.dataset.unpre)}));});
}

/* ---------------- links and conflicts ---------------- */
function refs(){const out=[];S.R.programs.forEach(p=>{out.push({ref:`${p.id}:programme`,label:`${p.label} (whole program)`});
  (p.register||[]).forEach(r=>out.push({ref:`${p.id}:item:${r.code}`,label:`${p.label} · ${r.code} ${r.title}`}));
  p.deliverables.forEach(d=>out.push({ref:`${p.id}:deliverable:${d.id}`,label:`${p.label} · ${d.id} ${d.title}`}));
  p.gates.forEach(g=>out.push({ref:`${p.id}:gate:${g.id}`,label:`${p.label} · gate ${g.id} ${g.label}`}));});return out;}
function vLinks(){
  const R=S.R;const L=R.links.filter(l=>l.kind!=='starts-after');
  const opt=refs().map(r=>`<option value="${esc(r.ref)}">${esc(r.label.length>90?r.label.slice(0,89)+'…':r.label)}</option>`).join('');
  $('#view').innerHTML=`<div class="eb">Cross-program</div><h2>Where programs need each other</h2>
  <p class="lead">Links live only in the cross-program graph, so each program graph stays insulated. Slack is the providing item's forecast against the date the needing program needs it. Approve a link to make it part of the plan.</p>
  <div class="card"><h3>Conflicts</h3>${conflictList()}</div>
  <div class="sec card scroll" style="padding:0"><table><tr><th>Link</th><th>Kind</th><th>Needs</th><th>From</th><th>Needed by</th><th>Forecast</th><th>Slack</th><th>Status</th><th></th></tr>
  ${L.map(l=>`<tr data-l="${esc(l.id)}"><td class="mono">${esc(l.id)}</td><td><span class="tag">${KL[l.kind]||esc(l.kind)}</span></td>
   <td><b>${esc(l.fromProgram)}</b> ${esc(l.fromId||'')}<div class="small muted">${esc(l.fromTitle||'')}</div></td>
   <td>${l.toProgram?`<b>${esc(l.toProgram)}</b> ${esc(l.toId||'')}<div class="small muted">${esc(l.toTitle||'')}</div>`:'<span class="muted small">neither plan</span>'}<div class="small">${esc(l.note||'')}</div></td>
   <td class="mono">${l.neededBy?fmtY(l.neededBy):'—'}</td><td class="mono">${l.providerDate?fmtY(l.providerDate):'—'}</td>
   <td>${l.slackDays==null?'<span class="slip z">—</span>':l.slackDays<0?`<span class="slip p">${-l.slackDays} d late</span>`:`<span class="slip n">${l.slackDays} d</span>`}</td>
   <td><select data-st>${['proposed','approved','rejected'].map(s=>`<option ${l.status===s?'selected':''}>${s}</option>`).join('')}</select></td><td><button class="btn small" data-del>Delete</button></td></tr>`).join('')||'<tr><td colspan="9" class="empty">No links.</td></tr>'}</table></div>
  <div class="sec card"><h3>Add a link</h3><div class="grid g2"><div class="f"><label>The item that needs something</label><select id="lf">${opt}</select></div><div class="f"><label>The item that provides it</label><select id="lt"><option value="">(none: delivered by neither plan)</option>${opt}</select></div></div>
   <div class="frow"><div class="f"><label>Kind</label><select id="lk">${Object.entries(KL).filter(([k])=>k!=='starts-after').map(([k,l])=>`<option value="${k}">${l}</option>`).join('')}</select></div><div class="f"><label>Needed by week (of the needing program)</label><input id="lw" type="number" min="1" placeholder="optional"></div><div class="f"><label>Note</label><input id="ln"></div></div>
   <button class="btn pri" id="ladd">Add link</button> <span id="lmsg" class="small"></span></div>`;
  document.querySelectorAll('tr[data-l]').forEach(tr=>{const id=tr.dataset.l,l=R.links.find(x=>x.id===id);
    tr.querySelector('[data-st]').onchange=async e=>{await api('PUT','/api/links/'+encodeURIComponent(id),{kind:l.kind,from:l.from,to:l.to,neededByWeek:l.neededByWeek,note:l.note,status:e.target.value});load();};
    tr.querySelector('[data-del]').onclick=async e=>{if(!e.target.dataset.sure){e.target.dataset.sure=1;e.target.textContent='Click again';return;}await api('DELETE','/api/links/'+encodeURIComponent(id));load();};});
  $('#ladd').onclick=async()=>{const id='L'+Date.now().toString(36);try{await api('PUT','/api/links/'+id,{kind:$('#lk').value,from:$('#lf').value,to:$('#lt').value||null,neededByWeek:+$('#lw').value||null,note:$('#ln').value,status:'proposed'});load();}catch(e){$('#lmsg').innerHTML='<span class="err">'+esc(e.message)+'</span>';}};
}

/* ---------------- programs: remove, reload, restore ---------------- */
async function vPrograms(){
  let rm=[],P=[];try{[rm,P]=await Promise.all([api('GET','/api/removed'),api('GET','/api/programs')]);}catch(e){S.err=e.message;}
  $('#view').innerHTML=`<div class="eb">Programs</div><h2>Remove or reload a program</h2>
  <p class="lead"><b>Reload</b> rebuilds a program from its source: MVP1 from its tracker data, the SKL services baseline from its PLM dashboard, and every other program from the Solution Architecture PDF it was created from. People's entries (queue settings, status and progress, component decisions, register status) are kept by ID unless you untick the box. <b>Remove</b> takes a program off the roadmap: its graph is dropped from GraphDB, the links that touch it leave the cross-program graph, and its exported files are deleted. Its folder and documents stay. Either way the previous version is kept below and can be restored. To load a program from a different PDF, use <a href="intake.html">Project intake</a> and choose to replace it.</p>
  <div class="card scroll" style="padding:0"><table><tr><th>Program</th><th>Source</th><th class="num">Deliverables</th><th>Status</th><th></th></tr>
  ${P.map(p=>`<tr data-p="${esc(p.id)}"><td><b>${esc(p.label)}</b><div class="small mono muted">${esc(p.id)}</div></td><td class="small">${esc(p.source||'')}</td><td class="num">${p.deliverables}</td><td>${esc(QS[p.queueStatus]||p.queueStatus||'')}</td>
   <td style="white-space:nowrap"><label class="small"><input type="checkbox" data-keep checked style="width:auto"> keep progress</label> <button class="btn small" data-reload>Reload from source</button> <button class="btn small" data-rm>Remove</button></td></tr>`).join('')||'<tr><td colspan="5" class="empty">No programs loaded.</td></tr>'}</table></div>
  <div id="pmsg" class="small" style="margin:6px 0">${S.pmsg?`<span class="${S.pmsg[1]?'err':'ok'}">${esc(S.pmsg[0])}</span>`:''}</div>
  <div class="sec card scroll" style="padding:0"><h3 style="padding:12px 12px 0">Removed and earlier versions</h3><table><tr><th>When (UTC)</th><th>Program</th><th>Why</th><th class="num">Deliverables</th><th class="num">Links</th><th></th></tr>
  ${rm.map(r=>`<tr><td class="mono small">${esc((r.at||'').replace('T',' ').slice(0,16))}</td><td><b>${esc(r.label||r.id)}</b><div class="small mono muted">${esc(r.id)}</div></td><td>${esc(r.why||'')}</td><td class="num">${r.deliverables}</td><td class="num">${r.links}</td>
   <td>${r.loaded?'<span class="small muted">loaded: remove it to restore this version</span>':`<button class="btn small" data-restore="${esc(r.file)}">Restore</button>`}</td></tr>`).join('')||'<tr><td colspan="6" class="empty">Nothing removed yet.</td></tr>'}</table></div>`;
  const m=(t,bad)=>{S.pmsg=[t,bad];$('#pmsg').innerHTML=`<span class="${bad?'err':'ok'}">${esc(t)}</span>`;};
  const sure=(b,txt)=>{if(b.dataset.sure)return true;b.dataset.sure=1;b.textContent=txt;setTimeout(()=>{if(b.isConnected){delete b.dataset.sure;b.textContent=b.dataset.label;}},5000);return false;};
  document.querySelectorAll('tr[data-p]').forEach(tr=>{const pid=tr.dataset.p;
    const rl=tr.querySelector('[data-reload]'),rmb=tr.querySelector('[data-rm]');rl.dataset.label=rl.textContent;rmb.dataset.label=rmb.textContent;
    rl.onclick=async()=>{if(!sure(rl,'Click again to reload'))return;rl.disabled=true;m('Reloading '+pid+'…');
      try{const r=await api('POST','/api/programs/'+encodeURIComponent(pid)+'/reload',{keepProgress:tr.querySelector('[data-keep]').checked});
        m(`Reloaded ${pid} from ${r.from}: ${r.deliverables} deliverables, progress kept on ${r.progressKept}${r.progressLost.length?`, not found in the source: ${r.progressLost.join(', ')}`:''}; ${r.linksAdded} links added, ${r.linksDropped} dangling links dropped.${r.published?'':' Not yet in GraphDB: '+(r.reason||'')}`);await load();}
      catch(e){m(e.message,true);rl.disabled=false;}};
    rmb.onclick=async()=>{if(!sure(rmb,'Click again to remove '+pid))return;rmb.disabled=true;
      try{const r=await api('DELETE','/api/programs/'+encodeURIComponent(pid));
        m(`Removed ${pid}: ${r.linksRemoved} links removed${r.filesDeleted.length?', deleted '+r.filesDeleted.join(', '):''}.${r.graphDropped?' Its graph is dropped from GraphDB.':' GraphDB could not be reached; the graph will be dropped when it is.'}`);await load();}
      catch(e){m(e.message,true);rmb.disabled=false;}};});
  document.querySelectorAll('[data-restore]').forEach(b=>b.onclick=async()=>{b.disabled=true;
    try{const r=await api('POST','/api/removed/'+encodeURIComponent(b.dataset.restore)+'/restore');m(`Restored ${r.restored} with ${r.links} links.`);await load();}catch(e){m(e.message,true);b.disabled=false;}});
}

/* ---------------- settings ---------------- */
async function vSettings(){
  const s=await api('GET','/api/settings');const g=S.R.graphdb||{};
  $('#view').innerHTML=`<div class="eb">Settings</div><h2>GraphDB and GitHub</h2>
  <p class="lead">GraphDB is the record: every change rewrites that program's own graph, and nothing else. The app keeps a local cache so it keeps working when GraphDB is down, and publishes what's pending when it's back. Export writes Turtle and program.json files into the KE Roadmap folder for Git.</p>
  <div class="grid g2"><div class="card"><h3>GraphDB</h3>
   <div class="f"><label>Server</label><input id="gu" value="${esc(s.graphdb.url)}"></div><div class="f"><label>Repository</label><input id="gr" value="${esc(s.graphdb.repository)}"></div>
   <div class="f"><label><input type="checkbox" id="ge" ${s.graphdb.enabled?'checked':''} style="width:auto"> Use GraphDB</label></div>
   <button class="btn pri" id="gsave">Save</button> <span class="small ${g.ok?'ok':'err'}">${esc(g.text||'')}</span></div>
  <div class="card"><h3>Actions</h3>
   <div class="toolbar"><button class="btn pri" id="aexp">Export to GitHub folder</button><button class="btn" id="apub">Publish pending to GraphDB</button><button class="btn" id="arel">Reload from GraphDB</button></div>
   <p class="small muted">Reload replaces the local cache with what GraphDB holds. Data came from: <b>${esc(g.source||'')}</b>.</p><div id="amsg" class="small"></div></div></div>`;
  const m=t=>{$('#amsg').textContent=t;};
  $('#gsave').onclick=async()=>{await api('PUT','/api/settings',{graphdb:{url:$('#gu').value.trim(),repository:$('#gr').value.trim(),enabled:$('#ge').checked}});await load();};
  $('#aexp').onclick=async()=>{try{const r=await api('POST','/api/export');m(r.errors.length?'Exported with problems: '+r.errors.join('; '):'Exported '+r.files.length+' files: '+r.files.join(', '));}catch(e){m(e.message);}};
  $('#apub').onclick=async()=>{try{const r=await api('POST','/api/publish');m(r.pending.length?'Still pending: '+r.pending.join(', '):'Everything is published.');load();}catch(e){m(e.message);}};
  $('#arel').onclick=async e=>{if(!e.target.dataset.sure){e.target.dataset.sure=1;e.target.textContent='Click again to replace the cache';return;}try{const r=await api('POST','/api/reload');m('Loaded '+r.programs+' programs from '+r.source+'.');load();}catch(x){m(x.message);}};
}

route();load();setInterval(()=>{if(!document.hidden&&S.view==='roadmap')load();},30000);
