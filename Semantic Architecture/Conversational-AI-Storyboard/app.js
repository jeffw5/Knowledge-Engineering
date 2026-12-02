{
const FP=[
 {n:"Engage",layer:"Universal experience",q:"Does the person get the same quality of experience wherever they ask?",m:[["Cross-channel parity: the same question gets the same governed answer in every channel","≥99% on regression set"],["Accessibility conformance, WCAG 2.2 AA","100% of screens"],["Perceived trust: “I trust this answer” rating","≥4.2 / 5"]],d:["Experience","Consistency"]},
 {n:"Recognize",layer:"Identity, persona & entitlement",q:"Do we know who is asking, for which company, and what they may see?",m:[["Persona and tenant resolution accuracy","≥99.9%"],["Calls carrying a recorded allow or deny decision","100%"],["Cross-tenant exposure incidents","0"]],d:["Authorization","Privacy"]},
 {n:"Interpret",layer:"Intent & context",q:"Did we understand the question and its who, what, when, where and why?",m:[["Intent accuracy on a labelled test set","≥95%"],["Context resolved, or asked for, before answering","100%"],["Ambiguous asks that get one clarifying question","≥90%"]],d:["Understanding"]},
 {n:"Anchor meaning",layer:"Semantic grounding (SKL)",q:"Does every term map to one governed meaning?",m:[["Terms resolved to a canonical definition","≥98%"],["Conflicting definitions across consuming tools","0 open >30 days"],["Gaps routed to a governed change request","100% in 1 business day"]],d:["Consistency","Provenance"]},
 {n:"Source",layer:"Sources of data & knowledge",q:"Is the evidence authoritative, current, in scope and traceable?",m:[["Facts carrying source, version and as-of date","100%"],["Evidence within its freshness window; expired versions cited","≥99%; 0"],["Data quality and shape validation pass rate","≥98%"]],d:["Provenance","Currency","Accuracy"]},
 {n:"Analyze",layer:"Governed analytics",q:"Are the numbers computed from governed definitions, and are they reproducible?",m:[["Metrics traced to a governed definition","100%"],["Same inputs, same result across platforms","100% parity"],["Variance against the system of record","≤0.5%"]],d:["Accuracy","Consistency"]},
 {n:"Generalize",layer:"Patterns, benchmarks & models",q:"Does the pattern really apply to this case, and is it fair?",m:[["Cases inside the model's or benchmark's valid population, or flagged","≥95%"],["Adverse impact ratio across protected groups (four-fifths rule)","≥0.80"],["Population stability; minimum benchmark cohort","PSI <0.10; ≥10 employers"]],d:["Fairness","Calibration"]},
 {n:"Infer",layer:"Reasoning & generation",q:"Is every claim supported by the evidence it cites?",m:[["Groundedness: claims supported by cited evidence (MTBH)","≥98%"],["Citation accuracy: the source says what we say it says","≥99%"],["Equivalent answers on repeat; P95 latency","≥98%; 2 s search, 8 s answer"]],d:["Groundedness","Accuracy"]},
 {n:"Decide",layer:"Decision & action gate",q:"Is the action within authority, and is anything irreversible held for a person?",m:[["Irreversible actions approved by a person","100%"],["Circuit-breaker trip rate; share of trips justified","≤2%; ≥80%"],["Decisions reversed or overridden after release","≤1%"]],d:["Oversight","Authorization"]},
 {n:"Explain & learn",layer:"Response, provenance & feedback",q:"Can the person see why, and does the system get better?",m:[["Answers showing rule, source, as-of date and confidence","100%"],["Conversations with a complete provenance record","100%"],["Feedback-to-fix cycle time","≤10 business days"]],d:["Explainability","Improvement"]}
];
const EX={
 employee:{tab:"Worksite employee",sub:"Benefits life event",who:"Maria R., worksite employee at Acme Dental (sample client), in the mobile app",
  utt:"We just had a baby on Monday. How do I add her to my medical plan, and how much more will come out of my paycheck?",
  out:"Outcome: the employee enrolls her newborn on time, understands the cost and changes nothing she didn't choose.",
  f:[
   {ui:[["u","We just had a baby on Monday. How do I add her to my medical plan, and how much more will come out of my paycheck?"],["a","Congratulations! I can help with both. One moment while I check your plan."]],bh:"The same assistant, look and flow she would get on the web portal or by phone. The life-event pattern was storyboarded and tested with employees.",ms:"Cross-channel parity: the portal gives the same answer on the regression set",r:"Parity 99.5%",s:.995,st:"pass"},
   {ui:[["s","Signed in as Maria R. · Acme Dental · Employee · her own records only"]],bh:"Resolves her identity, employer tenant and employee persona. Only her benefits and pay records are in scope.",ms:"Persona and tenant resolved; allow decision recorded",r:"1 of 1 calls decided",s:.999,st:"pass"},
   {ui:[["s","Understood: add a newborn (birth Mon, Nov 30) · cost per paycheck"]],bh:"Intent is a birth life event plus a cost estimate. Who, what, when, where and why are all resolved from her words and record, so no question is needed.",ms:"Context completeness before answering",r:"5 of 5 resolved",s:.99,st:"pass"},
   {ui:[["s","Dependent: child · Life event: birth · Per-paycheck employee contribution"]],bh:"“Baby”, “add to my plan” and “paycheck” resolve to governed definitions in the SKL, the same ones every tool uses.",ms:"Terms resolved to canonical definitions",r:"3 of 3",s:.995,st:"pass"},
   {ui:[["s","Sources: plan special-enrollment provision · 2026 medical rate table · biweekly pay schedule"]],bh:"Pulls the plan provision (coverage from the date of birth, request window of at least 30 days under HIPAA), this year's rate table and her pay frequency, each with its version.",ms:"Facts with source, version and as-of date",r:"3 of 3 current",s:.99,st:"pass"},
   {ui:[["a","Employee + child coverage is $268.90 per paycheck, up $126.60 from $142.30 today."]],bh:"Computes the difference between coverage tiers per pay period from the governed contribution calculation.",ms:"Reconciled with the benefits administration calculation",r:"Matches to the cent",s:.998,st:"pass"},
   {ui:[["a","People adding a newborn often also review dependent care FSA and life insurance beneficiaries. Want reminders?"]],bh:"Offers related next steps drawn from common life-event patterns, limited to benefits she is eligible for and offered, not assumed.",ms:"Suggestions within her eligibility; no inference beyond what she said",r:"2 of 2 eligible",s:.98,st:"pass"},
   {ui:[["a","You have until Dec 30 to add her. Coverage starts on her birth date, Nov 30. You'll need proof of birth. [Plan §4.2] [2026 rates]"]],bh:"Drafts the answer and cites each claim. MTBH scoring checks it against the evidence before release.",ms:"Groundedness (RT-02) against the 98% target",r:"98.5%",s:.985,st:"pass"},
   {ui:[["u","Start enrollment change"],["s","Review: add child · Employee + child · +$126.60 per paycheck · Confirm to submit"]],bh:"The change affects payroll deductions, so it is prepared but not submitted until she confirms. It then follows the normal benefits workflow.",ms:"Within her entitlement; explicit consent captured",r:"Confirmed by Maria",s:.999,st:"pass"},
   {ui:[["a","Submitted. Coverage is effective Nov 30, and the new deduction starts with your Dec 18 paycheck."],["s","Why this answer: plan §4.2 · 2026 rates · as of Dec 1 · Was this helpful? 5/5"]],bh:"Confirms what changed, shows its sources and as-of date, logs a full provenance record and captures her rating.",ms:"Explanation shows rule, source, as-of date and confidence",r:"4 of 4 elements",s:.995,st:"pass"}
  ]},
 employer:{tab:"Client leader",sub:"Workforce analytics",who:"Dan W., COO of Lone Star Kitchens (sample client, 140 employees), in the client portal",
  utt:"Turnover at our Texas locations seems way up this year. What's driving it, and what should we do?",
  out:"Outcome: the client leader gets an honest, explainable view of the drivers and practical options, with an Insperity specialist on hand.",
  f:[
   {ui:[["u","Turnover at our Texas locations seems way up this year. What's driving it, and what should we do?"],["a","Let me look at your Texas workforce data."]],bh:"The same conversational pattern and analysis cards appear in the portal, the mobile app and the monthly digest.",ms:"Cross-channel parity on analytics answers",r:"Parity 99.0%",s:.99,st:"pass"},
   {ui:[["s","Dan W. · Lone Star Kitchens · Client executive · company-level analytics"]],bh:"Resolves the client-executive persona. He may see company and site aggregates. Individual-level data stays with the HR role, and no other client's data is in scope.",ms:"Persona and tenant resolved; allow decision recorded",r:"Aggregates only",s:.999,st:"pass"},
   {ui:[["a","Quick check: voluntary turnover only, over the last 12 months?"],["u","Yes, voluntary, last 12 months."]],bh:"“Turnover” and “this year” are ambiguous, so the assistant asks one clarifying question rather than guessing.",ms:"Ambiguity handled with one clarifying question",r:"Asked once, resolved",s:.985,st:"ask"},
   {ui:[["s","Voluntary separation rate = voluntary separations ÷ average headcount · 4 Texas worksites"]],bh:"The term maps to the governed definition that is also published to the analytics platform, so the number matches what Dan sees in his reports.",ms:"Definition matches every consuming tool",r:"0 conflicts",s:.995,st:"pass"},
   {ui:[["s","Sources: separations and headcount through the Nov 20 payroll close · exit reasons (72% complete) · local wage index"]],bh:"Pulls separations, headcount, exit reasons, schedule history and pay rates from systems of record, plus a licensed local wage index. 28% of exit reasons are missing.",ms:"Data quality and completeness against the 98% target",r:"Exit reasons 72% complete",s:.93,st:"watch"},
   {ui:[["a","Voluntary turnover is 58% over 12 months, up from 41%. Two of the four sites account for 70% of it, mostly in the first 90 days."]],bh:"Computes the governed metric by site and tenure band. The result reproduces the analytics platform's report.",ms:"Reproducible across platforms; lineage to the governed metric",r:"Exact match",s:.995,st:"pass"},
   {ui:[["a","Similar full-service restaurant clients in Texas (37 employers) have a median of 49%. Early exits track schedule changes and starting pay below the local median."]],bh:"Compares against an anonymized peer cohort and a driver model. The cohort meets the minimum size, the model excludes protected attributes, and it is flagged as correlation, not proof.",ms:"Applicability, cohort size and fairness checks",r:"Cohort 37 ≥ 10; AIR 0.86",s:.96,st:"pass"},
   {ui:[["a","Likely drivers: schedule volatility (high confidence) and starting pay (medium). Exit reasons are 28% missing, so treat these as signals, not proof."]],bh:"Drafts the explanation with confidence levels. One uncited claim about competitors' wages was removed before release.",ms:"Groundedness (RT-02) against the 98% target",r:"97.0% after removal",s:.97,st:"watch"},
   {ui:[["a","Options: post schedules two weeks ahead at the two sites, review starting pay, add 30/60/90-day check-ins. Want an HR specialist to walk through them?"]],bh:"Advisory only. No individual “flight risk” lists are shown, and any pay change goes through the client's normal approval.",ms:"Advisory mode; consequential changes stay with people",r:"No actions taken",s:.99,st:"pass"},
   {ui:[["u","Yes, set it up."],["s","Shows: metric definition · data as of Nov 20 · cohort of 37 · confidence · known gaps"]],bh:"Books the specialist review and logs provenance. Dan's request for a per-site breakdown becomes a backlog item.",ms:"Explanation shows definition, source, as-of date and confidence",r:"4 of 4 elements",s:.99,st:"pass"}
  ]},
 service:{tab:"Insperity specialist",sub:"Multistate payroll change",who:"Priya S., Insperity payroll and HR service specialist, in the service console",
  utt:"Prairie Analytics says an employee moves from Chicago to Denver on Dec 15 and will work remotely. What changes, and what's our exposure?",
  out:"Outcome: the specialist gets a complete, cited checklist, and nothing reaches payroll before the prerequisites and the client's approval are in place.",
  f:[
   {ui:[["u","Prairie Analytics says an employee moves from Chicago to Denver on Dec 15 and will work remotely. What changes, and what's our exposure?"],["a","Opening the client case and the employee's record."]],bh:"The same assistant pattern as in the client and employee channels, inside the service console with the case attached.",ms:"Cross-channel parity on compliance answers",r:"Parity 99.5%",s:.995,st:"pass"},
   {ui:[["s","Priya S. · Service specialist · Prairie Analytics case (sample) · Assistant acting for Priya"]],bh:"Resolves Priya's persona and the agent's own identity. Health data is not needed, so it is never loaded.",ms:"Persona, agent identity and tenant decided",r:"2 of 2 decided",s:.999,st:"pass"},
   {ui:[["s","Understood: work-location change, Illinois to Colorado, effective Dec 15 · exempt, salaried (from record)"]],bh:"Exempt status affects which rules apply. It is read from the employee record, so no question is needed.",ms:"Context resolved from the record",r:"5 of 5 resolved",s:.99,st:"pass"},
   {ui:[["s","Work location: Denver, Colorado (state and city) · obligations by jurisdiction"]],bh:"The new location resolves to canonical state and city places, so state and local rules both apply.",ms:"Jurisdiction resolved to state and city level",r:"2 of 2",s:.995,st:"pass"},
   {ui:[["s","Sources: Colorado withholding, unemployment, paid family and medical leave, and paid sick leave rules · next year's Colorado exempt-salary update pending review"]],bh:"The rule register returns the Colorado obligations with effective dates. Next year's exempt-salary update has not been reviewed yet, so currency is flagged.",ms:"Evidence within its freshness window",r:"1 rule pending review",s:.95,st:"watch"},
   {ui:[["a","Added employer cost is about $1,150 a year in paid-leave premiums and state unemployment tax. Her salary clears this year's Colorado exempt threshold."]],bh:"Computes the cost change and the threshold test with the same governed calculation the payroll engine uses.",ms:"Payroll-engine parity",r:"Exact match",s:.99,st:"pass"},
   {ui:[["a","In 214 past moves from Illinois to another state, the most common misses were late state registration and leave balances handled incorrectly."]],bh:"Uses process patterns from past cases only, with no employee data, to anticipate common misses.",ms:"Applicability of the case pattern",r:"Same move type, n = 214",s:.98,st:"pass"},
   {ui:[["a","Checklist: client registers Colorado withholding and unemployment accounts by Dec 10 · enroll in the state paid-leave program · update handbook acknowledgment · check salary against next year's threshold (pending)."]],bh:"Drafts the checklist with owners, dates and citations. The pending item carries lower confidence and says so.",ms:"Groundedness (RT-02) against the 98% target",r:"98.4%",s:.984,st:"pass"},
   {ui:[["u","Apply work-location change"],["s","Held: needs Colorado accounts registered and the client's approval · in the approval queue"]],bh:"A tax-setup change can't be undone within a pay period, so it is held until the prerequisites are met and a person approves.",ms:"Irreversible action held for a person",r:"Held, as designed",s:.999,st:"hold"},
   {ui:[["s","Case note written with rule links · client summary sent · rule owner asked to review the pending Colorado update"]],bh:"Logs provenance, sends the client a plain-language summary, and routes the stale rule to its owner through governed change.",ms:"Provenance record complete; gap routed",r:"Complete; 1 change request",s:.99,st:"pass"}
  ]}
};
const STEPS=["Receive prompt, identity and tenant; fail closed","Set persona; derive entitlement scope","Split prompt; resolve terms through labels and mapping graph","Match job, step, outcome; score Dr; clarify; flag advice and escalation","Entitled retrieval: filter, search by meaning, resolve to source","decision-api: rules, calculations and metrics with versions","Rank context; send context package and directive","Answer agent drafts the answer with citations","Guardrails first, then grounding, then Ds, Db, Dr","Verdict: PASS, COMPLY, FREEZE or HALT","record-answer writes the PROV-O trace and events","User flag enters review; nothing learned without approval"];
const H=[{1:"P",4:"S",10:"S",12:"S"},{1:"P",2:"P",5:"S"},{3:"P",4:"P"},{3:"P",4:"S"},{5:"P",6:"S",7:"S"},{6:"P",5:"S"},{7:"S",8:"S"},{8:"P",9:"S"},{9:"P",10:"P",4:"S"},{11:"P",12:"P",8:"S",10:"S"}];
const C=[{consumers:"P",doors:"P"},{tenancy:"P",persona:"P",doors:"S",policy:"S"},{persona:"P",jobs:"P",rdsg:"S",policy:"S"},{terms:"P",lex:"P",core:"P",map:"S",rel:"S"},{rel:"P",map:"P",content:"P",sor:"P",doors:"S",tenancy:"S"},{policy:"P",analytics:"P",map:"S",rdsg:"S",core:"S"},{rel:"S",doors:"S",breaker:"S",analytics:"S"},{doors:"P",breaker:"S",rdsg:"S"},{breaker:"P",human:"P",rdsg:"S",policy:"S"},{measure:"P",gov:"P",human:"S",doors:"S"}];
const HM=["EP1 front door; RT-14 latency (2 s search, 8 s answer)","EP1, EP3; RDSG 3 PEP; RT-10 entitlement violations 0; cross-tenant results 0","EP2 intent policy; RDSG 0 RCB; RT-09 policy compliance 100%","RDSG 0 RCB, 1 SHACL; DT-11 label coverage 90% of top 200 terms","EP3 retrieval; RDSG 2 SWRL; RT-01 answer traceability 100%","EP4; RDSG 2 SWRL; RT-08 rule-version correctness 100%; parity tests block publish","No step of its own; EP5 validates agent inferences; RT-03 hallucination below 2% (indirect)","EP4, EP5; RDSG 5 Directive; RT-02 grounded claims ≥98%; RT-06 accuracy ≥90%","EP5; RDSG 4 UCA, 6 Facade; RT-04 MTBH; RT-05 root cause within 2 days","RT-01 traceability; RT-16 low-confidence queue median age ≤3 days"];
const CN={consumers:"Consumers",doors:"Front doors",persona:"Persona, intent",terms:"Terms, concepts",jobs:"Job, step, outcome",rel:"Relevancy, context",policy:"Policy and rules",rdsg:"RDSG stages",breaker:"AI circuit breaker",core:"Core, domain",lex:"Lexicons",map:"Mapping graph",gov:"Governance graph",content:"Content",analytics:"Analytics",sor:"Systems of record",tenancy:"Tenancy and access",measure:"Measurement",human:"Human spine"};
function stepChips(i){return Object.entries(H[i]).sort((a,b)=>a[0]-b[0]).map(([k,v])=>`<span class="sc ${v==="P"?"p":"s"}" title="${STEPS[k-1]}">${k}</span>`).join("");}
const KEYS=Object.keys(EX),STXT={pass:"Passed",ask:"Clarified",watch:"Flagged",hold:"Held for a person"};
const HM0=location.hash.match(/^#(employee|employer|service)(?:-(\d+))?$/);let cur=HM0?HM0[1]:"employee",step=HM0&&HM0[2]?Math.max(0,Math.min(9,+HM0[2]-1)):0,timer=null;
const DUMMY=document.createElement("div");const $=id=>document.getElementById(id)||DUMMY;
const esc=t=>String(t).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const pct=x=>(x*100).toFixed(1)+"%";
const bubbles=u=>u.map(b=>`<div class="b ${b[0]}">${esc(b[1])}</div>`).join("");
function chain(f,upto){let p=1,w=null;for(let i=0;i<=upto;i++){p*=f[i].s;if(!w||f[i].s<w.s)w={s:f[i].s,i};}return{p,w};}
$("tabs").innerHTML=KEYS.map(k=>`<button class="tab" role="tab" type="button" id="tab-${k}" data-k="${k}">${esc(EX[k].tab)}<small>${esc(EX[k].sub)}</small></button>`).join("");
const svg=document.getElementById("v")||document.createElementNS("http://www.w3.org/2000/svg","svg");
function drawV(){
 const W=svg.clientWidth,H=svg.clientHeight,f=EX[cur].f,pts=[],wide=W>=560;
 if(!W)return;
 if(wide){const mL=Math.min(150,W*.25),top=58,bot=H-110,cx=W/2,g=Math.max(28,W*.05);
  for(let i=0;i<5;i++)pts.push({x:mL+i*((cx-g)-mL)/4,y:top+i*(bot-top)/4,sd:"l"});
  for(let i=0;i<5;i++)pts.push({x:(cx+g)+i*((W-mL)-(cx+g))/4,y:bot-i*(bot-top)/4,sd:"r"});}
 else{for(let i=0;i<10;i++)pts.push({x:30,y:30+i*(H-60)/9,sd:"r"});}
 let o="",d="";
 if(wide){const by=H-46,a=pts[4],b=pts[5];
  o+=`<rect x="${a.x-56}" y="${by-22}" width="${b.x-a.x+112}" height="44" rx="10" fill="var(--soft)" stroke="var(--hair)"/>`;
  o+=`<text x="${(a.x+b.x)/2}" y="${by+5}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">Sources of data &amp; knowledge</text>`;
  d=`M${pts.slice(0,5).map(p=>p.x+" "+p.y).join(" L")} L${a.x} ${by-22} M${b.x} ${by-22} L${pts.slice(5).map(p=>p.x+" "+p.y).join(" L")}`;
  o+=`<path d="M${a.x} ${a.y} L${a.x} ${by-22} M${b.x} ${by-22} L${b.x} ${b.y}" stroke="var(--hair)" stroke-width="3" fill="none"/>`;
  o+=`<text x="${pts[0].x}" y="24" text-anchor="middle" font-size="14" font-weight="700" fill="var(--gold)">Ask ↓</text>`;
  o+=`<text x="${pts[9].x}" y="24" text-anchor="middle" font-size="14" font-weight="700" fill="var(--gold)">Answer ↑</text>`;}
 else d="M"+pts.map(p=>p.x+" "+p.y).join(" L");
 o=`<path d="${d}" stroke="var(--hair)" stroke-width="3" fill="none"/>`+o;
 pts.forEach((p,i)=>{const fr=f[i],done=i<=step,c=done?`var(--${fr.st})`:"var(--surf)";
  if(i===step)o+=`<circle class="ring" cx="${p.x}" cy="${p.y}" r="22" fill="none" stroke="var(--goldf)" stroke-width="3"/>`;
  o+=`<g data-i="${i}" style="cursor:pointer"><circle cx="${p.x}" cy="${p.y}" r="16" fill="${c}" stroke="${done?c:"var(--hair)"}" stroke-width="2"/>`;
  o+=`<text x="${p.x}" y="${p.y+5}" text-anchor="middle" font-size="14" font-weight="700" fill="${done?"var(--surf)":"var(--mut)"}" style="stroke:none">${i+1}</text>`;
  const lx=p.sd==="l"?p.x-26:p.x+26,an=p.sd==="l"?"end":"start";
  o+=`<text x="${lx}" y="${p.y-2}" text-anchor="${an}" font-size="14" font-weight="700" fill="var(--ink)">${esc(FP[i].n)}</text>`;
  if(!wide||W>=760)o+=`<text x="${lx}" y="${p.y+15}" text-anchor="${an}" font-size="13" fill="var(--mut)">${esc(FP[i].layer)}</text>`;o+=`</g>`;});
 svg.innerHTML=o;
}
const roV=new ResizeObserver(drawV);roV.observe(svg);
svg.addEventListener("click",e=>{const g=e.target.closest("g[data-i]");if(g){stop();go(+g.dataset.i);}});
function render(){
 const ex=EX[cur],f=ex.f,fr=f[step],c=chain(f,step),full=chain(f,9);
 KEYS.forEach(k=>$("tab-"+k).setAttribute("aria-selected",k===cur));
 $("utt").textContent=ex.utt;$("who").textContent=ex.who+". "+ex.out;
 $("chainNow").textContent=pct(c.p);$("chainLbl").textContent=`Chain trust after step ${step+1} of 10 · full chain ${pct(full.p)}`;
 $("fpName").textContent=`${step+1}. ${FP[step].n}`;$("fpLayer").textContent=FP[step].layer;
 $("ui").innerHTML=bubbles(fr.ui);$("behind").textContent=fr.bh;
 $("measure").innerHTML=`${esc(fr.ms)}: <b>${esc(fr.r)}</b> · link trust ${pct(fr.s)}`;
 $("chip").className="chip st-"+fr.st;$("chip").textContent=STXT[fr.st];
 $("meter").style.width=pct(c.p);$("weak").textContent=`Weakest link: ${FP[c.w.i].n} (${pct(c.w.s)})`;
 $("prev").disabled=step===0;$("next").disabled=step===9;
 $("boardLede").textContent=`${ex.tab}: ${ex.out.replace("Outcome: ","the goal is that ")} Select a frame to open it in the storyboard.`;
 $("board").innerHTML=f.map((x,i)=>`<button class="frame" type="button" data-i="${i}" ${i===step?'aria-current="step"':""}><div class="fh"><b>${i+1}. ${esc(FP[i].n)}</b><span>${pct(x.s)}</span></div><div class="screen">${bubbles(x.ui.slice(-1))}</div><div class="ms">${esc(x.r)}</div><span class="chip st-${x.st}" style="align-self:flex-start">${STXT[x.st]}</span></button>`).join("");
 $("hsteps").innerHTML=stepChips(step);
 document.querySelectorAll(".bx[data-c]").forEach(e=>{const v=C[step][e.dataset.c];e.className="bx"+(v==="P"?" p":v==="S"?" s":"");});
 $("archNow").textContent=`Now showing ${step+1}. ${FP[step].n}: ${Object.entries(C[step]).filter(x=>x[1]==="P").map(x=>CN[x[0]]).join(", ")}.`;
 document.querySelectorAll("#mx tbody tr[data-i]").forEach(r=>r.classList.toggle("cur",+r.dataset.i===step));
 document.querySelectorAll("#fpbar button").forEach(b=>{if(+b.dataset.i===step)b.setAttribute("aria-current","step");else b.removeAttribute("aria-current");});
 const tag="#"+cur+"-"+(step+1);try{history.replaceState(null,"",tag);}catch(e){}
 document.querySelectorAll("a[data-p]").forEach(a=>a.setAttribute("href",a.dataset.p+tag));
 drawV();
}
function go(i){step=Math.max(0,Math.min(9,i));render();}
function stop(){if(timer){clearInterval(timer);timer=null;$("play").textContent="Play all";}}
$("tabs").addEventListener("click",e=>{const b=e.target.closest(".tab");if(!b)return;stop();cur=b.dataset.k;step=0;render();});
$("board").addEventListener("click",e=>{const b=e.target.closest(".frame");if(b){location.href="index.html#"+cur+"-"+(+b.dataset.i+1);}});
$("prev").addEventListener("click",()=>{stop();go(step-1);});
$("next").addEventListener("click",()=>{stop();go(step+1);});
$("play").addEventListener("click",()=>{if(timer){stop();return;}if(step===9)go(0);$("play").textContent="Pause";timer=setInterval(()=>{if(step>=9){stop();return;}go(step+1);},2200);});
document.addEventListener("keydown",e=>{if(e.target.closest("input,textarea"))return;if(e.key==="ArrowRight"){stop();go(step+1);}if(e.key==="ArrowLeft"){stop();go(step-1);}});
addEventListener("hashchange",()=>{const m=location.hash.match(/^#(employee|employer|service)(?:-(\d+))?$/);if(!m)return;const k=m[1],n=m[2]?Math.max(0,Math.min(9,+m[2]-1)):0;if(k!==cur||n!==step){stop();cur=k;step=n;render();}});
$("comp").innerHTML=KEYS.map(k=>{const f=EX[k].f,c=chain(f,9),n=s=>f.filter(x=>x.st===s).length;
 return `<div class="crow"><b>${esc(EX[k].tab)}<br><span class="note" style="font-weight:400">${esc(EX[k].sub)}</span></b><div class="bar"><i style="width:${pct(c.p)}"></i><em style="width:95%"></em></div><span class="v">${pct(c.p)}</span><p>Weakest link: ${esc(FP[c.w.i].n)} at ${pct(c.w.s)} · ${n("ask")} clarified · ${n("watch")} flagged · ${n("hold")} held for a person</p></div>`;}).join("");
(document.querySelector("#metro tbody")||DUMMY).innerHTML=FP.map((p,i)=>`<tr><td class="k" data-l="Function point"><b>${i+1}. ${esc(p.n)}</b><span>${esc(p.layer)}</span></td><td data-l="Trust question">${esc(p.q)}</td><td data-l="Measures"><ul>${p.m.map(m=>`<li>${esc(m[0])}: <span class="tgt">${esc(m[1])}</span></li>`).join("")}</ul></td><td data-l="HSGA steps and measures"><div class="steps" style="margin-bottom:6px">${stepChips(i)}</div>${esc(HM[i])}</td><td data-l="Dimensions"><div class="dims">${p.d.map(x=>`<span class="dim">${esc(x)}</span>`).join("")}</div></td></tr>`).join("");
{const dot=v=>v==="P"?'<span class="dp">●</span>':v==="S"?'<span class="ds">○</span>':"";
 let t=`<thead><tr><th class="fpn">Function point · step</th>${STEPS.map((x,k)=>`<th title="${x}">${k+1}</th>`).join("")}</tr></thead><tbody>`;
 t+=FP.map((p,i)=>`<tr data-i="${i}"><th class="fpn" tabindex="0">${i+1}. ${esc(p.n)}</th>${STEPS.map((x,k)=>`<td>${dot(H[i][k+1])}</td>`).join("")}</tr>`).join("");
 t+=`<tr class="tot"><th class="fpn">Function points per step</th>${STEPS.map((x,k)=>`<td>${H.filter(h=>h[k+1]).length}</td>`).join("")}</tr></tbody>`;
 $("mx").innerHTML=t;$("sl").innerHTML=STEPS.map(x=>`<li>${esc(x)}</li>`).join("");
 $("mx").addEventListener("click",e=>{const r=e.target.closest("tr[data-i]");if(r){stop();go(+r.dataset.i);}});
 $("mx").addEventListener("keydown",e=>{const r=e.target.closest("tr[data-i]");if(r&&e.key==="Enter"){stop();go(+r.dataset.i);}});}
$("fpbar").innerHTML=FP.map((p,i)=>`<button type="button" data-i="${i}">${i+1}. ${esc(p.n)}</button>`).join("");
$("fpbar").addEventListener("click",e=>{const b=e.target.closest("button[data-i]");if(b){stop();go(+b.dataset.i);}});
render();
}
