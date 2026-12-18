/* Project intake: a Solution Architecture document becomes a queued program with a proposed component list. */
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(method,url,body){const r=await fetch(url,{method,headers:{'Content-Type':'application/json','X-KE-RM':'1'},body:body===undefined?undefined:JSON.stringify(body)});
  const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||('HTTP '+r.status));return j;}
const S={step:1,cands:[],res:null,src:null,busy:false,err:'',R:null};
const SEC=[['reuse','Reused from the agent registry','Already specified in the Semantic Services workbench; the project configures and integrates them.'],
  ['skl','Reused or authored in the SKL','SKL services found in GraphDB, and SKL assets the document names (vocabularies, taxonomies, ontologies).'],
  ['new','New components','Named by the document but in neither the registry nor the SKL. Approved ones become component requests for the workbench to build; reject what is not a component.']];

function banner(){$('#banners').innerHTML=S.err?`<div class="banner err">${esc(S.err)}</div>`:'';}
async function init(){
  try{S.cands=await api('GET','/api/intake/candidates');S.R=await api('GET','/api/roadmap');}catch(e){S.err=e.message;}
  const g=S.R&&S.R.graphdb;$('#hmeta').innerHTML=g?`<span class="pillg ${g.ok?'ok':''}"><i></i>${g.ok?'GraphDB connected':'GraphDB offline'}</span>`:'';
  render();}
function render(){banner();if(S.step===1)step1();else step2();}

function step1(){
  $('#view').innerHTML=`<div class="eb">Step 1 of 2</div><h2>Load a Solution Architecture</h2>
  <p class="lead">Pick a Solution Architecture PDF from the repository, or upload one. The intake reads it (using the Markdown copy beside the PDF when there is one), then proposes the components the project needs: reused from the agent registry, reused or authored in the SKL, and new ones. Nothing is created until you approve.</p>
  <div class="grid g2"><div class="card"><h3>From the repository</h3>${S.cands.length?`<table class="prop">${S.cands.map((c,i)=>`<tr><td><input type="radio" name="cand" value="${i}" id="c${i}"></td><td><label for="c${i}"><b>${esc(c.name)}</b><div class="small muted">${esc(c.path)}</div></label></td></tr>`).join('')}</table>`:'<div class="empty">No PDF named “Solution Architecture” found in the repository.</div>'}</div>
  <div class="card"><h3>Upload</h3><p class="small">A PDF, for example <code>Solution Architecture (Project Name).pdf</code>. It is copied into the new project's folder when you create the project.</p><input type="file" id="up" accept=".pdf,application/pdf"></div></div>
  <div class="toolbar" style="margin-top:14px"><label class="small"><input type="checkbox" id="claude"> Also ask Claude for components the names don't reveal (needs ANTHROPIC_API_KEY where the app runs)</label><span style="margin-left:auto"></span><button class="btn pri" id="go">Read and propose</button></div><div id="msg" class="small"></div>`;
  $('#go').onclick=async()=>{const f=$('#up').files[0],c=document.querySelector('input[name=cand]:checked');
    if(!f&&!c){$('#msg').innerHTML='<span class="err">Pick a PDF or upload one first.</span>';return;}
    if(f&&!/\.pdf$/i.test(f.name)){$('#msg').innerHTML='<span class="err">Project intake takes a PDF.</span>';return;}
    $('#go').disabled=true;$('#msg').textContent='Reading the document and matching components…';
    try{let body={useClaude:$('#claude').checked};
      if(f){const data=await new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(String(r.result).split(',')[1]);r.onerror=no;r.readAsDataURL(f);});body.upload={name:f.name,data};S.src={upload:true,name:f.name};}
      else{body.path=S.cands[+c.value].path;S.src={path:body.path,name:S.cands[+c.value].name};}
      S.res=await api('POST','/api/intake/extract',body);S.step=2;S.err='';render();}
    catch(e){$('#msg').innerHTML='<span class="err">'+esc(e.message)+'</span>';$('#go').disabled=false;}};
}

function step2(){
  const r=S.res,sg=r.suggest;
  const gates=[];(S.R?S.R.programs:[]).forEach(p=>p.gates.forEach(g=>gates.push({ref:`${p.id}:gate:${g.id}`,label:`${p.label} · ${g.id} ${g.label} (${g.forecast})`})));
  const counts=k=>`${r[k].filter(c=>c.status==='approved').length} of ${r[k].length} approved`;
  $('#view').innerHTML=`<div class="eb">Step 2 of 2 · ${esc(r.file)} · read from ${esc(r.read)} · ${r.chars.toLocaleString()} characters</div><h2>Review the proposal</h2>
  ${r.note?`<div class="banner">${esc(r.note)}</div>`:''}
  ${r.plan?`<div class="banner"><b>This document carries its own delivery plan:</b> ${r.plan.deliverables} deliverables, gates ${esc(r.plan.gates.join(', '))}, ${r.plan.links} proposed links to other programs${r.plan.startsAfter.length?`, starts after ${esc(r.plan.startsAfter.join(', '))}`:''}. The program is built from that plan, not the template; the ${r.plan.components.length} components it names are added (reused from the registry or requested as new), and anything you approve below is added to them. Leave the start and priority empty to use the document's.</div>`:''}
  <div class="card"><h3>Project</h3><div class="frow"><div class="f"><label>Name</label><input id="pname" value="${esc(sg.name)}"></div><div class="f"><label>Program ID (graph name)</label><input id="pid" value="${esc(sg.id)}"></div><div class="f"><label>Folder in KE Roadmap</label><input id="pfolder" value="${esc(sg.folder)}"></div></div>
   <div class="frow"><div class="f"><label>Requested start (optional)</label><input type="date" id="pstart" value="${esc(r.plan&&r.plan.requestedStart||'')}"></div><div class="f"><label>Queue priority (1 first)</label><input type="number" id="pprio" value="${esc(r.plan&&parseInt(r.plan.priority)||50)}" min="1" max="99"></div><div class="f"><label>Working weeks: reused group / new component</label><div style="display:flex;gap:6px"><input type="number" id="wr" value="2" min="0.5" step="0.5"><input type="number" id="wn" value="2" min="0.5" step="0.5"></div></div></div>
   <div id="repl"></div>
   <div class="f"><label>Starts after these gates (queue rule)</label><select id="ppre" multiple size="5">${gates.map(g=>`<option value="${esc(g.ref)}" ${r.plan&&r.plan.startsAfter.includes(g.ref)?'selected':''}>${esc(g.label)}</option>`).join('')}</select><div class="small muted">Hold Cmd to pick several. With no requested start, the project starts the Monday after the last of these gates is forecast to pass.</div></div></div>
  ${SEC.map(([k,title,help])=>`<div class="sec card"><div style="display:flex;align-items:baseline;gap:10px"><h3 style="margin:0">${title}</h3><span class="small muted" id="cnt-${k}">${counts(k)}</span><span style="margin-left:auto"></span><button class="btn small" data-all="${k}" data-v="approved">Approve all</button><button class="btn small" data-all="${k}" data-v="rejected">Reject all</button></div>
   <p class="small muted" style="margin:4px 0 8px">${help}</p>${r[k].length?`<div class="scroll" style="max-height:420px"><table class="prop"><tr><th>Decision</th><th>Component</th><th class="num">Mentions</th><th>Where the document names it</th></tr>
   ${r[k].map((c,i)=>`<tr><td><span class="seg"><button data-k="${k}" data-i="${i}" data-v="approved" class="${c.status==='approved'?'on':''}">Approve</button><button data-k="${k}" data-i="${i}" data-v="rejected" class="${c.status==='rejected'?'on':''}">Reject</button></span></td>
    <td><b class="mono">${esc(c.id)}</b>${c.label&&c.label!==c.id?`<div class="small">${esc(c.label)}</div>`:''}<div class="small muted">${esc([c.group,c.type,c.phase].filter(Boolean).join(' · '))}</div></td><td class="num">${c.count}</td><td class="ev">${esc(c.evidence||c.description||'')}</td></tr>`).join('')}</table></div>`:'<div class="empty">None found.</div>'}
   ${k==='new'?`<div class="toolbar" style="margin-top:8px"><input id="addn" placeholder="add a component name, e.g. submit-turn"><button class="btn small" id="addb">Add</button></div>`:''}</div>`).join('')}
  <div class="toolbar sec"><button class="btn" id="back">Back</button><span style="margin-left:auto"></span><span id="msg" class="small"></span><button class="btn pri" id="create">Create project and queue it</button></div>`;
  document.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{const c=r[b.dataset.k][+b.dataset.i];c.status=b.dataset.v;b.parentNode.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));$('#cnt-'+b.dataset.k).textContent=counts(b.dataset.k);});
  document.querySelectorAll('[data-all]').forEach(b=>b.onclick=()=>{r[b.dataset.all].forEach(c=>c.status=b.dataset.v);keep();step2();});
  $('#addb').onclick=()=>{const n=$('#addn').value.trim().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');if(!n)return;r.new.unshift({id:n,label:n,source:'new',group:'New',count:0,evidence:'Added by hand',status:'approved'});keep();step2();};
  $('#back').onclick=()=>{S.step=1;render();};
  const vals={};const keep=()=>{['pname','pid','pfolder','pstart','pprio','wr','wn'].forEach(k=>{if($('#'+k))vals[k]=$('#'+k).value;});S.vals=vals;};
  if(S.vals)Object.entries(S.vals).forEach(([k,v])=>{if($('#'+k))$('#'+k).value=v;});
  const exists=()=>{const id=$('#pid').value.trim().toLowerCase();return (S.R?S.R.programs:[]).find(p=>p.id===id);};
  const repl=()=>{const p=exists();$('#repl').innerHTML=p?`<div class="banner" style="margin:6px 0"><label><input type="checkbox" id="preplace" style="width:auto" ${S.replace?'checked':''}> Replace the loaded program <b>${esc(p.label)}</b> (${esc(p.id)}) with this one.</label> The current version is kept and can be restored from Roadmap › Programs; links that still fit are kept.</div>`:'';
    if($('#preplace'))$('#preplace').onchange=e=>{S.replace=e.target.checked;};};
  $('#pid').addEventListener('input',repl);repl();
  $('#create').onclick=async()=>{
    const name=$('#pname').value.trim(),id=$('#pid').value.trim();if(!name||!id){$('#msg').innerHTML='<span class="err">Give the project a name and an ID.</span>';return;}
    $('#create').disabled=true;$('#msg').textContent='Creating the folder, the program graph and the queue entry…';
    const body={name,id,folder:$('#pfolder').value.trim()||name,requestedStart:$('#pstart').value||null,priority:+$('#pprio').value||50,
      reuseWeeks:+$('#wr').value||2,newWeeks:+$('#wn').value||2,prerequisites:[...$('#ppre').selectedOptions].map(o=>o.value),
      components:[...r.reuse,...r.skl,...r.new],definition:r.title||'',replace:!!($('#preplace')&&$('#preplace').checked)};
    if(exists()&&!body.replace){$('#msg').innerHTML='<span class="err">That ID is already loaded: tick Replace, or change the ID.</span>';$('#create').disabled=false;return;}
    if(S.src.upload)body.uploadRef=r.uploadRef;else body.path=S.src.path;
    try{const res=await api('POST','/api/intake/create',body);location.href='tracker.html?program='+encodeURIComponent(res.id);}
    catch(e){$('#msg').innerHTML='<span class="err">'+esc(e.message)+'</span>';$('#create').disabled=false;}};
}
init();
