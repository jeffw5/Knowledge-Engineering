"""Rebuild the Conversational AI Storyboard on the SUDA holon (Semantic Architecture v7.1, section 16).

Reads the uploaded storyboard from SRC, writes the rebuilt one to DST. Every change is a checked replacement,
so a source that has drifted fails loudly instead of being half-patched.
"""
import os
import re
import shutil
import sys

SRC = sys.argv[1]
DST = sys.argv[2]
if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST)


def rd(n):
    return open(os.path.join(DST, n), encoding="utf8").read()


def wr(n, s):
    open(os.path.join(DST, n), "w", encoding="utf8").write(s)


def rep(s, old, new, count=1):
    assert s.count(old) >= 1, ("missing", old[:80])
    return s.replace(old, new) if count == 0 else s.replace(old, new, count)


PAGES = [("overview.html", "Overview"), ("index.html", "Storyboard"), ("holon.html", "SUDA holon"), ("architecture.html", "Architecture"),
         ("lifecycle.html", "Lifecycle"), ("frames.html", "Frames"), ("trust.html", "Trust measures"),
         ("alignment.html", "Alignment")]
ROADMAP = "Conversational%20AI%20Roadmap.html"


def nav(cur):
    a = "".join(f'<a class="pg" href="{p}" data-p="{p}"{" aria-current=page" if p == cur else ""}>{t}</a>' for p, t in PAGES)
    a += f'<a class="pg rm" href="{ROADMAP}#roadmap">Roadmap</a>'
    a += f'<a class="pg rm doc" href="solution.html"{" aria-current=page" if cur == "solution.html" else ""}>Solution Architecture</a>'
    return (f'<nav class="site" aria-label="Pages"><div class="wrap"><a class="brand" href="index.html" '
            f'data-p="index.html">Conversational AI Storyboard</a>{a}</div></nav>')


def pnav(cur):
    if cur not in [p for p, _ in PAGES]:
        return ""
    i = [p for p, _ in PAGES].index(cur)
    out = []
    if i > 0:
        p, t = PAGES[i - 1]
        out.append(f'<a href="{p}" data-p="{p}"><small>Previous</small>{t}</a>')
    if i < len(PAGES) - 1:
        p, t = PAGES[i + 1]
        out.append(f'<a class="r" href="{p}" data-p="{p}"><small>Next</small>{t}</a>')
    else:
        out.append(f'<a class="r" href="{ROADMAP}#roadmap"><small>Next</small>Roadmap: adoption with IT</a>')
    return f'<nav class="pnav" aria-label="Previous and next page">{"".join(out)}</nav>'


FOOT = ("Conversational AI lifecycle storyboard · working draft prepared by Jeffrey Wallk, Sr. Semantic Architect, for "
        "discussion with IT and analytics leaders. Architecture decisions remain with IT. Rebuilt on the SUDA holon of "
        "Semantic Architecture v7.1 (section 16) and the C&amp;DI Solution Architecture 2.0. Client names, people, "
        "figures, rule citations and targets are illustrative samples. The function points are vendor-neutral.")


NAVCSS = ('<style id="navwrap">.site .wrap{display:flex;flex-wrap:wrap;overflow-x:visible;row-gap:0;padding-block:4px 6px}'
          '.site .brand{flex-basis:100%;padding:6px 0 2px}.site a.pg{flex:none;padding:8px 10px;min-height:44px}'
          '.site a.rm{color:var(--goldf)}@media(max-width:900px){.site{position:static}}</style>')


def frame(page, s):
    s = re.sub(r'<style id="navwrap">.*?</style>', '', s, flags=re.S)
    s = s.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">' + NAVCSS, 1)
    s = re.sub(r'<nav class="site".*?</nav>', nav(page), s, count=1, flags=re.S)
    s = re.sub(r'<nav class="pnav".*?</nav>', pnav(page), s, count=1, flags=re.S)
    s = re.sub(r"<footer><div class=\"wrap\">.*?</div></footer>", f'<footer><div class="wrap">{FOOT}</div></footer>',
               s, count=1, flags=re.S)
    return s


# ------------------------------------------------------------------ app.js
js = rd("app.js")

js = rep(js, "const STEPS=[", '''const PH=[["Sense","G-S"],["Sense","G-S"],["Understand","G-U"],["Understand","G-U"],["Act","G-A1"],["Act","G-A1"],["Act","G-A2"],["Act","G-A3"],["Decide","G-D, held at G-A4"],["Act, Observe","G-A4, G-Observe"]];
const VERD={pass:"PASS",ask:"CLARIFY",watch:"COMPLY",hold:"FREEZE"};
const VTIP={pass:"Passed the gate on the first attempt",ask:"One question to the person, naming the candidates",watch:"Released with an obligation: below target, flagged and caveated after its retry ran out",hold:"Held until a named person authorizes it"};
const GATE={"G-S":"Identity, tenant, persona and entitlement decision present; input screened","G-U":"Every material term anchored to an SKL concept; Dr within tolerance; governed links only; no blocking ambiguity","G-A1":"Sources entitled, fresh and of an admissible trust class; compiled metric SQL checked against its semantic view","G-A2":"Case inside the valid population; cohort size; adverse impact and stability within tolerance","G-A3":"Every claim entailed by cited evidence; directive and disclosure met; no contradiction across slices","G-D, held at G-A4":"Plan within budget and entitlement; consequence class set; any K3 action needs an authorization record before release","G-A4, G-Observe":"Most severe verdict wins; trace recorded; delivered outcome measured against the desired outcome"};
const RT={employee:{c:"C1 Direct, C6 session-bound",x:"Clear: a rule decides (30-day special enrollment window)",k:"K3 at step 9: the enrollment change is held until Maria authorizes it herself",m:"Fast path for the answer; a case holon for the change"},
 employer:{c:"C2 at step 3, then C3 multi-domain and C5 generalizing",x:"Complicated: a right answer needs analysis",k:"K1 Advise: verdict ceiling COMPLY, information plus a specialist on hand",m:"Clarify, then fan-out to child holons per driver, with G-A2 before drafting"},
 service:{c:"C3 multi-domain (payroll tax, benefits, state rules)",x:"Complicated: rules and analysis across domains",k:"K3 at step 9: payroll changes are held for the client's approval",m:"Fan-out; a case holon holds the payroll change at FREEZE"}};
const STEPS=[''')
# lifecycle steps of v7.1 16.8: twelve plus 4a and 6a
js = re.sub(r'const STEPS=\[.*?\];\n', '''const STEPS=["Receive prompt, identity and tenant; fail closed (Sense, G-S)","Set persona; derive entitlement scope (Sense, G-S)","Split prompt; resolve terms through labels and mapping graph (Understand, G-U)","Match job, step, outcome; score Dr; flag R-11 and R-12 (Understand, G-U)","Route on two axes; write plan and budget; pin rule versions (Decide, G-D)","Entitled retrieval: filter, search by meaning, resolve to source (Act, G-A1)","decision-api and compiled metric SQL on semantic views, with versions (Act, G-A1)","Check population fit for benchmarks, cohorts and models (Act, G-A2)","Rank context; send context package and directive (Act, G-A2)","Draft the answer with citations (Act, G-A3)","Guardrails, then grounding, then Ds, Db, Dr (Act, G-A3)","Verdict: PASS, LOOP, COMPLY, CLARIFY, FREEZE or HALT (Act, G-A4)","record-answer writes the PROV-O trace and events (Act, G-A4)","User flag enters review; nothing learned without approval (Observe)"];
const SK=["1","2","3","4","4a","5","6","6a","7","8","9","10","11","12"];
const SPH=["S","S","U","U","D","A","A","A","A","A","A","A","A","O"];
''', js, count=1, flags=re.S)
# H re-keyed: string keys, with 4a (Decide) and 6a (Generalize, the gap now closed)
js = re.sub(r"const H=\[.*?\];\n", '''const H=[{1:"P",4:"S",11:"S",12:"S"},{1:"P",2:"P",5:"S"},{3:"P",4:"P","4a":"S"},{3:"P",4:"S"},{5:"P",6:"S",7:"S"},{6:"P",5:"S","6a":"S"},{"6a":"P",7:"S",8:"S"},{8:"P",9:"P",10:"S"},{"4a":"P",10:"P",11:"S",4:"S"},{11:"P",12:"P",10:"S",9:"S"}];
''', js, count=1, flags=re.S)
js = rep(js, 'const C=[{consumers:"P",doors:"P"}', 'const C=[{consumers:"P",doors:"P",sense:"S"}')
js = re.sub(r"const C=\[.*?\];\n", '''const C=[{consumers:"P",doors:"P",sense:"S"},{tenancy:"P",sense:"P",persona:"P",doors:"S",policy:"S",breaker:"S"},{persona:"P",jobs:"P",understand:"P",rdsg:"S",policy:"S"},{terms:"P",lex:"P",core:"P",understand:"P",map:"S",rel:"S",breaker:"S"},{act:"P",rel:"P",map:"P",content:"P",sor:"P",workers:"S",tenancy:"S",breaker:"S"},{act:"P",policy:"P",analytics:"P",workers:"P",map:"S",core:"S",breaker:"S"},{act:"P",rel:"S",breaker:"P",analytics:"S",workers:"S"},{act:"P",doors:"S",breaker:"P",rdsg:"S"},{decide:"P",breaker:"P",human:"P",rdsg:"S",policy:"S",doors:"S"},{act:"P",measure:"P",gov:"P",human:"S",doors:"S",breaker:"S"}];
''', js, count=1, flags=re.S)
js = re.sub(r"const HM=\[.*?\];\n", '''const HM=["G-S; RT-14 latency (2 s search, 8 s answer); SU-01 first-pass yield","G-S; RT-10 entitlement violations 0; cross-tenant results 0; SU-13 persona roles 100%","G-U; RT-09 policy compliance 100%; SU-03 verdict mix (CLARIFY share)","G-U; DT-11 label coverage 90% of top 200 terms; SU-06 calibration of Dr","G-A1; RT-01 answer traceability 100%; SU-10 worker latency","G-A1; RT-08 rule-version correctness 100%; parity tests block publish; SU-12 gold-set agreement","G-A2 (step 6a, new in 7.0); SG-1 cohort size; adverse impact ratio ≥0.80","G-A3; RT-02 grounded claims ≥98%; RT-06 accuracy ≥90%; SU-05 ungrounded releases 0","G-D sets K class; G-A4 holds K3; SU-08 authorization record 100%; RT-05 root cause within 2 days","G-A4 and G-Observe; RT-01 traceability; RT-16 queue age ≤3 days; MTBH under SPC; SU-09 value gap"];
''', js, count=1, flags=re.S)
js = rep(js, 'rdsg:"RDSG stages"', 'rdsg:"RDSG stages at the gates",sense:"Sense",understand:"Understand",decide:"Decide",act:"Act",workers:"Execution workers"')
js = re.sub(r'function stepChips\(i\)\{.*?\}\n',
            'function stepChips(i){return SK.map((k,j)=>H[i][k]?`<span class="sc ${H[i][k]==="P"?"p":"s"}" title="${STEPS[j]}">${k}</span>`:"").join("");}\n',
            js, count=1, flags=re.S)
js = rep(js, 'const KEYS=Object.keys(EX),STXT={pass:"Passed",ask:"Clarified",watch:"Flagged",hold:"Held for a person"};',
         'const KEYS=Object.keys(EX),STXT=VERD;')
# V labels carry the gate
js = rep(js, '''o+=`<text x="${lx}" y="${p.y-2}" text-anchor="${an}" font-size="14" font-weight="700" fill="var(--ink)">${esc(FP[i].n)}</text>`;''',
         '''o+=`<text x="${lx}" y="${p.y-2}" text-anchor="${an}" font-size="14" font-weight="700" fill="var(--ink)">${esc(FP[i].n)} <tspan font-weight="600" fill="var(--gold)" font-size="12">${esc(PH[i][1].split(",")[0])}</tspan></text>`;''')
js = rep(js, '''$("fpName").textContent=`${step+1}. ${FP[step].n}`;$("fpLayer").textContent=FP[step].layer;''',
         '''$("fpName").textContent=`${step+1}. ${FP[step].n}`;$("fpLayer").textContent=FP[step].layer;
 $("suda").innerHTML=["Sense","Understand","Decide","Act"].map(n=>`<span class="ph${PH[step][0].startsWith(n)||(n==="Act"&&PH[step][0].includes("Act"))?" on":""}">${n}</span>`).join("")+`<span class="gt">${esc(PH[step][1])}</span>`;
 $("gatechk").textContent=GATE[PH[step][1]]||"";
 const rt=RT[cur];$("route").innerHTML=step>=3?`<b>${esc(rt.m)}.</b> Class ${esc(rt.c)} · ${esc(rt.x)} · ${esc(rt.k)}.`:`Decide routes after Understand passes G-U (step 4).`;''')
js = rep(js, '$("chip").className="chip st-"+fr.st;$("chip").textContent=STXT[fr.st];',
         '$("chip").className="chip st-"+fr.st;$("chip").textContent=STXT[fr.st];$("chip").title=VTIP[fr.st];')
js = rep(js, '`Chain trust after step ${step+1} of 10 · full chain ${pct(full.p)}`',
         '`Chain trust (product of first-pass yields) after gate ${step+1} of 10 · full chain ${pct(full.p)}`')
js = rep(js, '<span class="chip st-${x.st}" style="align-self:flex-start">${STXT[x.st]}</span>',
         '<span class="chip st-${x.st}" style="align-self:flex-start" title="${VTIP[x.st]}">${PH[i][1].split(",")[0]} · ${STXT[x.st]}</span>')
js = rep(js, '${n("ask")} clarified · ${n("watch")} flagged · ${n("hold")} held for a person',
         '${n("ask")} CLARIFY · ${n("watch")} COMPLY · ${n("hold")} FREEZE')
# trust table column: gate first
js = rep(js, '<td data-l="HSGA steps and measures">', '<td data-l="SUDA gate, steps and measures">')
# lifecycle matrix: string keys and a phase row
js = re.sub(r'let t=`<thead><tr><th class="fpn">Function point · step</th>.*?\$\("mx"\)\.innerHTML=t;',
            '''const PHN={S:"Sense",U:"Understand",D:"Decide",A:"Act",O:"Observe"};let grp=[];SPH.forEach((p,k)=>{if(grp.length&&grp[grp.length-1][0]===p)grp[grp.length-1][1]++;else grp.push([p,1]);});
 let t=`<thead><tr class="phr"><th class="fpn">SUDA phase</th>${grp.map(g=>`<th colspan="${g[1]}" class="ph-${g[0]}">${PHN[g[0]]}</th>`).join("")}</tr><tr><th class="fpn">Function point · step</th>${SK.map((k,j)=>`<th title="${STEPS[j]}">${k}</th>`).join("")}</tr></thead><tbody>`;
 t+=FP.map((p,i)=>`<tr data-i="${i}"><th class="fpn" tabindex="0">${i+1}. ${esc(p.n)} <small>${esc(PH[i][1])}</small></th>${SK.map(k=>`<td>${dot(H[i][k])}</td>`).join("")}</tr>`).join("");
 t+=`<tr class="tot"><th class="fpn">Function points per step</th>${SK.map(k=>`<td>${H.filter(h=>h[k]).length}</td>`).join("")}</tr></tbody>`;
 $("mx").innerHTML=t;''', js, count=1, flags=re.S)
js = rep(js, '$("sl").innerHTML=STEPS.map(x=>`<li>${esc(x)}</li>`).join("");',
         '$("sl").innerHTML=STEPS.map((x,j)=>`<li value="${parseInt(SK[j])}"><b>${SK[j]}</b> ${esc(x)}</li>`).join("");')
# holon page: verdict strip per example and gate table
js = rep(js, '$("fpbar").innerHTML=FP.map(', '''if(document.getElementById("vmix")){$("vmix").innerHTML=KEYS.map(k=>{const f=EX[k].f;return `<div class="vrow"><b>${esc(EX[k].tab)}<span class="note">${esc(EX[k].sub)}</span></b><div class="vchips">${f.map((x,i)=>`<a class="chip st-${x.st}" href="index.html#${k}-${i+1}" title="${esc(FP[i].n)}: ${VTIP[x.st]}">${i+1} ${PH[i][1].split(",")[0]} ${STXT[x.st]}</a>`).join("")}</div><p class="note">${esc(RT[k].m)} · ${esc(RT[k].k)}</p></div>`;}).join("");
 $("gtab").innerHTML=FP.map((p,i)=>`<tr><td data-l="Function point"><b>${i+1}. ${esc(p.n)}</b></td><td data-l="Phase">${esc(PH[i][0])}</td><td data-l="Gate"><b>${esc(PH[i][1])}</b></td><td data-l="What the breaker checks">${esc(GATE[PH[i][1]])}</td></tr>`).join("");}
$("fpbar").innerHTML=FP.map(''')
js = rep(js, "const mL=Math.min(150,W*.25)", "const mL=Math.min(178,W*.28)")
wr("app.js", js)

# ------------------------------------------------------------------ style.css
css = rd("style.css")
css += """
/* SUDA holon additions */
.suda{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.suda .ph{font-size:13px;font-weight:600;border:1px solid var(--hair);border-radius:999px;padding:2px 10px;color:var(--mut)}
.suda .ph.on{background:var(--navy);border-color:var(--navy);color:#E7EEF7}
:root[data-theme=dark] .suda .ph.on{background:var(--goldf);color:#0A1424}
.suda .gt{font-size:13px;font-weight:700;color:var(--gold);margin-left:4px}
.route{font-size:14px;line-height:1.45;border-left:3px solid var(--goldf);padding:4px 0 4px 10px}
tr.phr th{font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--mut);border-bottom:2px solid var(--hair)}
.mx th.fpn small{display:block;font-weight:600;color:var(--gold);font-size:12px}
ol.sl{list-style:none;padding-left:0}
ol.sl li b{color:var(--gold);margin-right:4px}
.holonfig{background:#fff;border:1px solid var(--hair);border-radius:12px;padding:10px}
.holonfig img{display:block;width:100%;height:auto}
.vrow{display:grid;grid-template-columns:200px minmax(0,1fr);gap:6px 16px;padding:12px 0;border-bottom:1px solid var(--hair)}
.vrow>b span{display:block;font-weight:400}
.vrow p{grid-column:2}
.vchips{display:flex;flex-wrap:wrap;gap:6px}
.vchips a.chip{text-decoration:none;font-size:12px}
.lv{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:12px}
.lv div{background:var(--surf);border:1px solid var(--hair);border-radius:12px;padding:12px 14px;font-size:14px}
.lv h3{font-size:18px;margin-bottom:4px}
table.gtbl{width:100%;border-collapse:collapse;font-size:14px}
table.gtbl th,table.gtbl td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--hair)}
table.gtbl th{font-size:13px;color:var(--mut)}
.fgates{width:100%;border-collapse:collapse;font-size:14px;margin-top:10px}
.fgates th,.fgates td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--hair)}
.fgates th{font-size:13px;color:var(--mut)}
.site a.rm{color:var(--goldf)}
.site .wrap{flex-wrap:wrap;overflow-x:visible;row-gap:0;padding-block:4px 6px}
.site .brand{flex-basis:100%;padding:6px 0 2px}
.site a.pg{padding:8px 10px;min-height:44px}
@media(max-width:900px){.site{position:static}}
.agenda{background:var(--surf);border-top:1px solid var(--hair)}
ol.ag{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:12px;counter-reset:ag}
ol.ag li{counter-increment:ag;border:1px solid var(--hair);border-radius:12px;padding:12px 14px;background:var(--bg)}
ol.ag a{display:flex;justify-content:space-between;gap:10px;text-decoration:none;color:var(--ink);margin-bottom:4px}
ol.ag a b::before{content:counter(ag) ". ";color:var(--gold)}
ol.ag a span{font-size:13px;color:var(--mut);white-space:nowrap}
ol.ag p{font-size:14px;color:var(--mut)}
.doclink{margin-top:14px;max-width:980px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}
.doclink a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:10px;background:var(--navy);color:#fff;font-weight:600;text-decoration:none}
.doclink span{font-size:14px;color:var(--mut);flex:1 1 300px}
.ovflow{display:grid;gap:10px;max-width:980px}
.of-col{display:grid;gap:8px}
.of-box{border:1px solid var(--hair);border-radius:12px;padding:12px 14px;background:var(--surf)}
.of-box b{display:block;font-size:15px}.of-box span{display:block;font-size:14px;color:var(--mut)}
.of-box.sw{border:2px solid var(--goldf)}
.of-box.fab{background:var(--navy);border-color:var(--navy);color:#E7EEF7}.of-box.fab span{color:#C6D4E6}
.of-box.skl{background:color-mix(in srgb,var(--pass) 14%,var(--surf));border-color:var(--pass)}
.of-arrow{text-align:center;color:var(--gold);font-weight:700}
.of-split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.5fr);gap:10px}
.of-workers{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.of-workers i{font-style:normal;font-size:13px;border:1px solid #3A5680;border-radius:999px;padding:2px 9px;color:#E7EEF7}
.ben{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:12px;margin-top:12px}
.ben>div{background:var(--bg);border:1px solid var(--hair);border-radius:12px;padding:14px 16px}
.ben h3{font-size:20px;margin-bottom:6px}.ben ul{margin:0;padding-left:18px;font-size:14px;line-height:1.5}.ben li{margin-bottom:6px}
ol.steps4{list-style:none;margin:14px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:10px;counter-reset:s4}
ol.steps4 li{counter-increment:s4;background:var(--bg);border:1px solid var(--hair);border-top:3px solid var(--goldf);border-radius:10px;padding:12px 14px}
ol.steps4 b{display:block}ol.steps4 b::before{content:counter(s4) ". ";color:var(--gold)}
ol.steps4 span{display:block;font-size:13px;color:var(--gold);font-weight:600;margin:2px 0 6px}
ol.steps4 p{font-size:14px;color:var(--mut)}
ul.deps{columns:2 320px;font-size:15px;padding-left:18px}ul.deps li{margin-bottom:6px;break-inside:avoid}
@media(max-width:600px){.of-split{grid-template-columns:1fr}}
@media(max-width:760px){.vrow{grid-template-columns:1fr}.vrow p{grid-column:1}}
"""
wr("style.css", css)

# ------------------------------------------------------------------ index.html
h = frame("index.html", rd("index.html"))
h = rep(h, "<h1>Trust is a chain: design the conversation once, then measure every link</h1>",
        "<h1>One SUDA holon behind every conversation: trust measured at every gate</h1>")
h = re.sub(r'<p class="sub">.*?</p>', '<p class="sub">A storyboard of the Conversational AI lifecycle in ten function points, rebuilt on the SUDA holon of Semantic Architecture v7.1: Sense, Understand, Decide and Act, with a gate at every boundary checked by the AI circuit breaker and one of six verdicts at each. It follows three PEO conversations from the universal experience down to the sources and back up to a decision, and shows the gate, the verdict and the trust measure at each step. The function points are independent of any vendor or tool.</p>', h, count=1, flags=re.S)
h = re.sub(r'<div class="legend">.*?</div>\n', '<div class="legend"><span style="--c:var(--pass)">PASS</span><span style="--c:var(--ask)">CLARIFY</span><span style="--c:var(--watch)">COMPLY, flagged</span><span style="--c:var(--hold)">FREEZE, held for a person</span></div>\n', h, count=1, flags=re.S)
h = rep(h, '<div><div class="lbl">HSGA lifecycle steps (v6.1, 16.4)</div><div class="steps" id="hsteps"></div></div>',
        '<div><div class="lbl">SUDA phase and gate</div><div class="suda" id="suda"></div><p class="note" id="gatechk" style="margin-top:6px"></p></div>\n'
        '        <div><div class="lbl">Decide routed this conversation</div><p class="route" id="route"></p></div>\n'
        '        <div><div class="lbl">Lifecycle steps (v7.1, 16.8)</div><div class="steps" id="hsteps"></div></div>')
h = rep(h, '<p class="note">Working draft', '<p class="note"><a href="overview.html" style="color:var(--goldf)">New here? Start with the overview</a> · Working draft')
h = rep(h, '<div><div class="lbl">Trust check</div>', '<div><div class="lbl">Trust check at the gate</div>')
AGENDA = """<section class="band agenda" aria-labelledby="ag">
  <div class="wrap">
    <h2 id="ag">Walking IT leaders through it: about 45 minutes</h2>
    <p class="lede">One path through the storyboard and the roadmap. Each stop says what to show and what to ask.</p>
    <ol class="ag">
      <li><a href="overview.html"><b>Overview</b><span>5 min</span></a><p>What changed, what it buys Compass in performance, scale and complexity, how it uses Snowflake, Visier and Copilot, and how Compass adopts it.</p></li>
      <li><a href="index.html#service-1"><b>Storyboard</b><span>10 min</span></a><p>Play the Insperity specialist from frame 1. Stop at 5 Source (COMPLY: one source below target, flagged) and 9 Decide (FREEZE: the payroll change waits for the client's approval). Then switch to the client leader to show CLARIFY at frame 3.</p></li>
      <li><a href="holon.html"><b>SUDA holon</b><span>6 min</span></a><p>One unit of work for every question and decision: four phases, a gate at each boundary, six verdicts, the most severe wins. The breaker is a separate service, so nothing grades itself.</p></li>
      <li><a href="architecture.html#service-6"><b>Architecture</b><span>5 min</span></a><p>Holons run on the fabric; Cortex and Visier are workers near the data. Nothing moves today: Cortex Agents keep serving.</p></li>
      <li><a href="trust.html"><b>Trust measures</b><span>4 min</span></a><p>Chain trust is the product of first-pass yields at the gates, so a weak link shows where a single tool's report would not.</p></li>
      <li><a href="ROADMAP#roadmap"><b>Roadmap: adoption with IT</b><span>10 min</span></a><p>Governed metrics first, side by side from 1 February; the four measures on both paths; IT decides at F1 on 8 March 2027, then F2 to F4. Exploratory analysis stays on Cortex Agents.</p></li>
      <li><a href="alignment.html"><b>Alignment</b><span>5 min</span></a><p>What IT is asked to decide: the F1 criteria and window, who owns the tolerances, and which question types to test first.</p></li>
    </ol>
  </div>
</section>
""".replace("ROADMAP", ROADMAP)
h = rep(h, "</main>", AGENDA + "</main>")
wr("index.html", h)

# ------------------------------------------------------------------ overview.html (new)
_b = rd("frames.html")
ov = _b[:_b.index("<header")] + open("/home/claude/cdi/overview_body.html", encoding="utf8").read().replace("ROADMAP", ROADMAP) + _b[_b.index('<div class="wrap"><nav class="pnav"'):]
wr("overview.html", frame("overview.html", ov))

# ------------------------------------------------------------------ solution.html (new): the PDF inside the frame
import json as _json
_m = _json.load(open("/home/claude/cdi/pages/meta.json"))
_sb = open("/home/claude/cdi/solution_body.html", encoding="utf8").read().replace("METAJSON", _json.dumps(_m)).replace("PDFURL", "https://ke.enablingvalue.com/Semantic%20Architecture/Conversational%20&amp;%20Decision%20Intelligence/CDI_Solution_Architecture_v3.0.pdf")
_f = rd("frames.html")
_sol = _f[:_f.index("<header")] + _sb + _f[_f.index('<footer'):]
_sol = re.sub(r'<script src="app.js"></script>', '', _sol)
wr("solution.html", frame("solution.html", _sol))

# ------------------------------------------------------------------ holon.html (new)
base = rd("frames.html")
head = base[:base.index("<header")]
tail = base[base.index('<div class="wrap"><nav class="pnav"'):]
holon = head + '''<header class="subhead"><div class="wrap"><h1>The SUDA holon: one unit of work behind every frame</h1><p>Every frame of the storyboard is a step inside one holon. Sense, Understand, Decide and Act run in order; at each boundary the AI circuit breaker, a separate service, checks a gate against tolerances it holds by reference and returns one of six verdicts. The most severe verdict wins. The same holon runs a turn, a session, a decision case and a stream of change events.</p></div></header>
<main>
<section class="band">
  <div class="wrap">
    <div class="holonfig"><img src="holon.svg" alt="The SUDA holon: a state envelope over four phases, Sense, Understand, Decide and Act, with gates G-S, G-U, G-D and G-A1 to G-A4, an AI circuit breaker that checks every gate, and six verdicts from PASS to HALT"></div>
  </div>
</section>
<section class="band" style="padding-top:0">
  <div class="wrap">
    <h2>What each verdict means</h2>
    <div class="tw scroll"><table class="gtbl"><thead><tr><th>Verdict</th><th>What happens</th><th>In the storyboard</th></tr></thead><tbody>
      <tr><td><span class="chip st-pass">PASS</span></td><td>The holon moves to the next step, or releases at the end of Act.</td><td>Most frames</td></tr>
      <tr><td><b>LOOP</b></td><td>Re-enter a named step and re-run every gate after it; only the failed slices re-run; retries are counted per gate.</td><td>Inside a frame: a frame shows the verdict that stood after any retry</td></tr>
      <tr><td><span class="chip st-watch">COMPLY</span></td><td>Release with an obligation: a caveat, a disclosure, a referral or a flag. Never a substitute for grounding.</td><td>Dan's evidence and draft, Priya's sources</td></tr>
      <tr><td><span class="chip st-ask">CLARIFY</span></td><td>Ask the person one question that names the candidates; the session holon keeps what is already resolved.</td><td>Dan's turnover question: voluntary only, over which period?</td></tr>
      <tr><td><span class="chip st-hold">FREEZE</span></td><td>Hold for a named person to decide. Any K3 action waits for an authorization record; an agent can never approve.</td><td>Priya's payroll change</td></tr>
      <tr><td><b>HALT</b></td><td>Stop and release nothing: missing identity or tenant, a guardrail breach or a deontic violation.</td><td>None of the three examples</td></tr>
    </tbody></table></div>
  </div>
</section>
<section class="band" style="background:var(--surf);border-block:1px solid var(--hair)">
  <div class="wrap">
    <h2>The gate behind each function point</h2>
    <p class="lede">The ten function points map onto the four phases through the lifecycle steps of section 16.8. Generalize, the weakest link in the earlier storyboard, now has its own step (6a) and gate (G-A2).</p>
    <div class="tw scroll"><table class="gtbl stack"><thead><tr><th style="width:20%">Function point</th><th style="width:12%">Phase</th><th style="width:14%">Gate</th><th>What the breaker checks</th></tr></thead><tbody id="gtab"></tbody></table></div>
  </div>
</section>
<section class="band">
  <div class="wrap">
    <h2>Verdicts in the three conversations</h2>
    <p class="lede">Each chip is one frame: its gate and the verdict that stood there. Select a chip to open the frame.</p>
    <div id="vmix"></div>
  </div>
</section>
<section class="band" style="padding-top:0">
  <div class="wrap">
    <h2>Four levels, one contract</h2>
    <p class="lede">A holon can call child holons. A child inherits the parent's tenant, persona and releases, may only narrow them, and takes a share of its budget; the parent's trace names every child's trace.</p>
    <div class="lv">
      <div><h3>Turn</h3>One question and its answer. Maria's question is a turn; Dan's clarification is a second turn.</div>
      <div><h3>Session</h3>The conversation around the turns: the open job, carried concepts re-checked each turn. Dan's session keeps "voluntary, last 12 months" once he answers.</div>
      <div><h3>Case</h3>A decision with options, consequence and authority. Maria's enrollment change and Priya's payroll change each run as a case holon, held until a person authorizes.</div>
      <div><h3>Stream</h3>Change events and outcomes over time. Prairie Analytics' address change arrives as an event; Observe compares delivered and desired outcomes.</div>
    </div>
    <p class="note" style="margin-top:14px">Source: Semantic Architecture v7.1, sections 16.3 to 16.11; C&amp;DI Solution Architecture 2.0, sections 3 to 9.</p>
  </div>
</section>
</main>
''' + tail
holon = frame("holon.html", holon)
wr("holon.html", holon)
shutil.copy("/home/claude/cdi/media/c1.svg", os.path.join(DST, "holon.svg"))

# ------------------------------------------------------------------ architecture.html
a = frame("architecture.html", rd("architecture.html")).replace("Vizier", "Visier")
a = re.sub(r'<header class="subhead">.*?</header>', '<header class="subhead"><div class="wrap"><h1>The architecture behind each function point</h1><p>Conversational and decision intelligence on the Semantic Architecture fabric (v7.1, Figure 11). Consumers call invocation services; SUDA holons run on the fabric; the AI circuit breaker checks every gate; Cortex and Visier run as workers near the data. The components that deliver the current function point are filled; the ones that contribute are outlined.</p></div></header>', a, count=1, flags=re.S)
a = rep(a, '<b>Consumers</b>', '<b>Consumers: callers today, workers where the fabric calls them</b>')
a = rep(a, '<div class="bx" data-c="doors"><b>Conversation front doors</b><small>search-gateway, assemble-answer, generate-answer, serve-tools (MCP), serve-graph</small></div>',
        '<div class="bx" data-c="doors"><b>Invocation services and front doors</b><small>open-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event, submit-evidence; search-gateway, assemble-answer, serve-tools (MCP)</small></div>')
a = re.sub(r'<div class="lay"><b>Context engine \(outbound service\)</b>.*?</div></div>\n',
           '''<div class="lay"><b>SUDA holon on the fabric (turn, session, case, stream)</b><div class="row"> <div class="bx" data-c="sense">Sense<small>identity, tenant, entitlement, pinned releases · G-S</small></div><div class="bx" data-c="understand">Understand<small>terms to SKL concepts, slices, governed links · G-U</small></div><div class="bx" data-c="decide">Decide<small>two-axis routing, plan, budgets, K class · G-D</small></div><div class="bx" data-c="act">Act<small>retrieve, generalize, draft, release · G-A1 to G-A4</small></div></div><div class="row" style="margin-top:8px"> <div class="bx" data-c="persona">Persona, intent<small>resolve-persona, classify-intent</small></div><div class="bx" data-c="terms">Terms, concepts<small>reverse-engineer-prompt, map-to-holons</small></div><div class="bx" data-c="jobs">Job, step, outcome<small>map-to-jobs</small></div><div class="bx" data-c="rel">Relevancy, context<small>score-relevancy, assemble-context, rank-context</small></div></div></div>
''', a, count=1, flags=re.S)
a = rep(a, '<div class="bx" data-c="rdsg">RDSG stages 0 to 6<small>context, structure, time, policy, human hold, directive, facade</small></div><div class="bx" data-c="breaker">AI circuit breaker<small>validates agent inferences and drafted answers</small></div>',
        '<div class="bx" data-c="rdsg">RDSG stages 0 to 6<small>enforced at the gates: context, structure, time, policy, human hold, directive, facade</small></div><div class="bx" data-c="breaker">AI circuit breaker<small>separate service; nine gates, six verdicts; tolerances by reference</small></div>')
a = rep(a, '<div class="lay" style="margin-bottom:0"><b>Existing estate: bound, not moved</b>',
        '<div class="lay"><b>Execution layer: workers near the data</b><div class="row"> <div class="bx" data-c="workers">Cortex Search<small>retrieval worker</small></div><div class="bx" data-c="workers">Semantic views<small>compiled metric SQL under the persona role</small></div><div class="bx" data-c="workers">Cortex Analyst<small>exploration (C7); lower trust class</small></div><div class="bx" data-c="workers">Visier, Vee<small>queries and answers as evidence</small></div></div></div>\n      <div class="flow">↕</div>\n      <div class="lay" style="margin-bottom:0"><b>Existing estate: bound, not moved</b>')
a = re.sub(r'<p class="note" style="margin-top:10px">Source: HSGA v6.1.*?</p>',
           '<p class="note" style="margin-top:10px">Source: Semantic Architecture v7.1, section 16.13 and Figure 11; C&amp;DI Solution Architecture 2.0, section 4. Today Cortex Agents serve every question type; each governed type moves to the fabric only when IT decides at a gate (see Alignment).</p>',
           a, count=1, flags=re.S)
wr("architecture.html", a)

# ------------------------------------------------------------------ lifecycle.html
l = frame("lifecycle.html", rd("lifecycle.html"))
l = re.sub(r'<header class="subhead">.*?</header>', '<header class="subhead"><div class="wrap"><h1>Function points mapped to the SUDA lifecycle</h1><p>Every request runs the same lifecycle steps, grouped by SUDA phase (v7.1, section 16.8): the original twelve plus Decide\'s routing step 4a and the population-fit step 6a. A filled dot marks the step that delivers a function point; an open dot marks a step that contributes. The current frame\'s row is highlighted; select a row to jump to it.</p></div></header>', l, count=1, flags=re.S)
l = re.sub(r'<p class="gap">.*?</p>', '<p class="gap"><b>Gap closed in v7.0:</b> Generalize had no step of its own. Step 6a now checks population fit whenever a benchmark, cohort or driver model is used, and gate G-A2 holds it to cohort size (SG-1), adverse impact and population stability before anything is drafted. The fairness rules it enforces (PC-1, SG-1) still need authoring.</p>', l, count=1, flags=re.S)
wr("lifecycle.html", l)

# ------------------------------------------------------------------ frames.html
f = frame("frames.html", rd("frames.html"))
f = rep(f, "All ten frames of the selected example on one board.", "All ten frames of the selected example on one board, each with its gate and verdict.")
wr("frames.html", f)

# ------------------------------------------------------------------ trust.html
t = frame("trust.html", rd("trust.html"))
t = rep(t, "the trust question, measures, HSGA steps and measures for each of", "the trust question, measures, SUDA gate and measures for each of")
t = rep(t, "End-to-end trust is the product of the trust at each function point, so ten links at 99% each deliver about 90%.",
        "End-to-end trust is the product of the first-pass yield at each gate (SU-01), so ten gates at 99% each deliver about 90%. Every rate is published with its interval and n.")
t = rep(t, "HSGA steps and measures</th>", "SUDA gate and measures</th>")
wr("trust.html", t)

# ------------------------------------------------------------------ alignment.html
g = frame("alignment.html", rd("alignment.html"))
g = rep(g, "<li>Trust measured at all ten function points and rolled into one chain number.</li>",
        "<li>One SUDA holon for every question and decision: a gate at every phase boundary and one verdict vocabulary.</li>\n<li>Trust measured at every gate and rolled into one chain number.</li>")
g = rep(g, '<section class="band" style="padding-top:0">', '''<section class="band" style="background:var(--surf);border-block:1px solid var(--hair)">
  <div class="wrap">
    <h2>Adopting the holon with IT: one question type at a time</h2>
    <p class="lede">Cortex Agents keep serving every question today. The fabric takes over one governed question type at a time, starting with governed metrics, only after both paths answer the same questions side by side and only when IT decides. Exploratory analysis stays on Cortex Agents, where a planning model adds value. IT gets evidence instead of a reversal, and the decision stays with them.</p>
    <div class="tw scroll"><table class="fgates stack"><thead><tr><th style="width:9%">Gate</th><th style="width:20%">Proposed date</th><th>Question types tested</th><th style="width:30%">Stays on Cortex Agents</th></tr></thead><tbody>
      <tr><td data-l="Gate"><b>F1</b></td><td data-l="Proposed date">8 Mar 2027, after a side-by-side run from 1 Feb</td><td data-l="Tested">Governed metrics: the fabric runs the compiled metric SQL against the semantic views</td><td data-l="Stays">Everything else</td></tr>
      <tr><td data-l="Gate"><b>F2</b></td><td data-l="Proposed date">3 May 2027</td><td data-l="Tested">Governed rules answers through decision-api, with citations</td><td data-l="Stays">Content, sessions, decisions, exploration</td></tr>
      <tr><td data-l="Gate"><b>F3</b></td><td data-l="Proposed date">24 May 2027</td><td data-l="Tested">Multi-domain and session-bound governed questions (C3, C6)</td><td data-l="Stays">Decisions, exploration</td></tr>
      <tr><td data-l="Gate"><b>F4</b></td><td data-l="Proposed date">Set by IT at F3</td><td data-l="Tested">Decisions for consequence classes K0 to K2</td><td data-l="Stays">K3 and K4 stay held for a person; exploration</td></tr>
      <tr><td data-l="Gate"><b>None</b></td><td data-l="Proposed date">Not a candidate</td><td data-l="Tested">Exploratory analysis (C7)</td><td data-l="Stays">Always Cortex Agents and Cortex Analyst</td></tr>
    </tbody></table></div>
    <p class="note" style="margin-top:10px">Both paths are measured on latency, first-pass yield, cost per resolved conversation and answer agreement on the gold set. At each gate IT moves a type, keeps it or tests again; the serving switch is a configuration item IT owns, so a move can be reverted. Source: Semantic Architecture v7.1, section 16.25 (D49); C&amp;DI Solution Architecture 2.0, section 11.</p>
  </div>
</section>
<section class="band">''')
g = rep(g, "<li><b>Thresholds.</b> What trust level stops an answer, triggers a clarifying question or holds an action for a person?</li>",
        "<li><b>Tolerances and verdicts.</b> Which starting tolerances at each gate return CLARIFY, COMPLY or FREEZE, and who owns them as SSOT parameters?</li>\n<li><b>Adoption gate F1.</b> Does IT accept the move criteria and the 1 February to 5 March side-by-side run for governed metrics?</li>")
wr("alignment.html", g)
print("rebuilt", sorted(os.listdir(DST)))
