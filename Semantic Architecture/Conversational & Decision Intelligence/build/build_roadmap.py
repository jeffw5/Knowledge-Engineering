"""Rebuild the Conversational AI Roadmap on the SUDA holon and the phased adoption with IT (v7.1, 16.25).

Checked replacements on the uploaded page; fails loudly if the source has drifted.
Usage: python3 -I build_roadmap.py <in.html> <out.html>
"""
import re
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
t = open(SRC, encoding="utf8").read()


def rep(old, new, n=1):
    global t
    assert old in t, ("missing", old[:90])
    t = t.replace(old, new, n)


def sub(pat, new):
    global t
    t2, k = re.subn(pat, lambda m: new, t, count=1, flags=re.S)
    assert k == 1, ("no match", pat[:80])
    t = t2


# ---------------------------------------------------------------- references to the architecture
rep('architecture:"HSGA Figure 8; select any part to explore it"', 'architecture:"Semantic Architecture v7.1, Figure 11; select any part to explore it"')
rep('roadmap:"Five phases with a trust gate after each"', 'roadmap:"Five phases, and the F gates where IT decides what moves"')
rep('ux:"One experience and a twelve-step orchestration contract"', 'ux:"One experience and the SUDA lifecycle as the contract"')
rep('a clickable HSGA architecture map', 'a clickable Semantic Architecture map')
rep("which HSGA lifecycle steps run and the trust check at that link",
    "which SUDA phase, gate and lifecycle steps run, and the verdict and trust check at that link")
rep("Built on the Conversational AI Storyboard and HSGA v6.1 (architecture, Section 16.3, Figure 8; conversation lifecycle, Section 16.4).",
    "Built on the Conversational AI Storyboard, Semantic Architecture v7.1 (section 16: the SUDA holon, hosting in 16.13 and Figure 11, lifecycle in 16.8, phased adoption in 16.25) and the C&amp;DI Solution Architecture 2.0.")
rep("This is HSGA v6.1, Figure 8. The front doors, context engine, governance spine and SKL are four layers of one Semantic Architecture,",
    "This follows Semantic Architecture v7.1, Figure 11: every conversation and decision runs as a SUDA holon on the fabric, behind the front doors, with the AI circuit breaker checking a gate at every phase boundary and Cortex and Visier as workers near the data. The front doors, context engine, governance spine and SKL are four layers of one Semantic Architecture,")
rep("HSGA v6.1, Section 11.1, defines the stages formally", "Semantic Architecture v7.1, section 11.1, defines the stages formally")

rep('<a href="https://ke.enablingvalue.com/Semantic%20Architecture/Conversational-AI-Storyboard/index.html">Open the Conversational AI Storyboard</a>',
    '<a href="index.html">Open the Conversational AI Storyboard</a> · <a href="holon.html">the SUDA holon</a>')

# ---------------------------------------------------------------- overview
rep("The Semantic Architecture is what delivers those links, once, for every tool.</p>",
    "The Semantic Architecture is what delivers those links, once, for every tool: one SUDA holon (Sense, Understand, Decide, Act) runs every question and every decision, with a gate at each phase boundary and one of six verdicts at each gate.</p>")

# ---------------------------------------------------------------- roadmap phases
sub(r"const PH=\[.*?\]\]\];", '''const PH=[["0. Mobilize and govern","Nov 2026 – Jan 2027","Close the foundation gaps and build the holon before anything reaches a person.",["Five-pillar charter; an owner for every measure; persona order agreed; RDF store bought","SUDA holon, state envelope and breaker gates built; shadow mode baselines first-pass yield per gate","Vendor tools inventoried and ring-fenced; HR 360 proof of capability (M4, 22 Jan)"],"M4 passed; charter signed; store bought; gold set labelled by question type",[0,0,0,0,0,0,0,0,0,0]],
["1. One front door, governed metrics","Feb – Mar 2027","One storyboarded experience for internal staff; the first question type tested side by side.",["Front doors, persona and tenant resolution (G-S)","Governed metrics: the fabric runs compiled metric SQL on the semantic views, in shadow; Cortex Agents keep serving","Both paths measured: latency, first-pass yield, cost per resolved conversation, gold-set agreement"],"F1, 8 Mar: IT decides on governed metrics · chain trust ≥ 90%; zero cross-tenant results",[2,2,1,1,1,2,0,1,1,2]],
["2. Governed meaning and rules","Mar – May 2027","The SKL and the breaker gates go into the request path; rules answers tested side by side.",["SKL live on the RDF store; terms anchored at G-U","Policy as SHACL, decision-api, breaker gates G-U to G-A4 live","Client-leader analytics pilot; rules answers in shadow"],"F2, 3 May: IT decides on rules answers · chain trust ≥ 92%; SHACL conformance 100%",[2,2,2,2,2,2,0,2,2,2]],
["3. Scale","May – Aug 2027","All ten function points governed; worksite employees served.",["Generalize step 6a and gate G-A2, with fairness rules","Multi-domain and session questions tested (C3, C6); F3, 24 May","Employee life events; K3 actions held at FREEZE until authorized"],"Chain trust ≥ 95% for every example; F3 decided by IT",[2,2,2,2,2,2,2,2,2,2]],
["4. Decide and operate","From Aug 2027","Decisions run as case holons; trust is run as a service by the operating model.",["Case holons for K0 to K2 once IT moves them at F4; K3 and K4 stay held for a person","One chain-trust dashboard; MTBH with the red-team rates; quarterly recertification","Exploratory analysis stays on Cortex Agents; partner APIs under the same gates"],"≥ 95% sustained for a quarter; F4 decided by IT",[2,2,2,2,2,2,2,2,2,2]]];''')
rep("<h1>Five phases: govern first, open one front door, then light the chain</h1>",
    "<h1>Five phases: govern first, open one front door, then move one question type at a time</h1>")
rep("Each phase widens reach only when chain trust clears its gate. The RDF store purchase is on the critical path: Phase 2 cannot start without it.</p>",
    "Each phase widens reach only when chain trust clears its gate. Alongside, the fabric takes over governed question types from Cortex Agents one at a time, starting with governed metrics, and only when IT decides at a gate. The RDF store purchase is on the critical path: Phase 2 cannot start without it.</p>")
FIG27 = open("/home/claude/hsga/figs/fig27.svg", encoding="utf8").read()
FIG27 = FIG27.replace("<svg ", '<svg role="img" aria-label="Phased adoption timeline: governed metrics, rules answers, multi-domain questions and decisions each stay on Cortex Agents until IT moves them at gates F1 to F4; exploratory analysis stays on Cortex Agents" style="width:100%;height:auto;display:block" ', 1)
rep('<p class="note">The bar in each phase shows the ten function points: blue is governed and measured, gold is interim or advisory. Windows are planning estimates.</p>',
    '''<p class="note">The bar in each phase shows the ten function points: blue is governed and measured, gold is interim or advisory. Dates are proposed; IT sets the F gates.</p>
   <h2>Adopting the holon with IT: replace piece by piece</h2>
   <p>Cortex Agents serve every question today and keep doing so until IT moves a question type. Each step starts with the smallest, most deterministic piece, runs both paths side by side on the same questions under the same persona roles, and moves a type only where the measurements support it. Exploratory analysis stays on Cortex Agents, where a planning model adds value. IT gets evidence instead of a reversal, and the decision stays with them.</p>
   <div class="card" style="background:#fff">FIG27</div>
   <div class="scroll" style="margin-top:12px"><table class="t stack"><thead><tr><th>Gate</th><th>Proposed date</th><th>Question types tested</th><th>Stays on Cortex Agents</th></tr></thead><tbody>
    <tr><td><b>F1</b></td><td>8 Mar 2027, after a side-by-side run from 1 Feb to 5 Mar</td><td>Governed metrics: the fabric runs the compiled metric SQL against the semantic views</td><td>Everything else</td></tr>
    <tr><td><b>F2</b></td><td>3 May 2027</td><td>Governed rules answers through decision-api, with citations</td><td>Content, sessions, decisions, exploration</td></tr>
    <tr><td><b>F3</b></td><td>24 May 2027</td><td>Multi-domain and session-bound governed questions (C3, C6)</td><td>Decisions, exploration</td></tr>
    <tr><td><b>F4</b></td><td>Set by IT at F3</td><td>Decisions for consequence classes K0 to K2 (case holons)</td><td>K3 and K4 stay held for a person; exploration</td></tr>
    <tr><td><b>None</b></td><td>Not a candidate</td><td>Exploratory analysis (C7)</td><td>Always Cortex Agents and Cortex Analyst</td></tr>
   </tbody></table></div>
   <div class="two" style="margin-top:12px">
    <div class="card"><h4>Measured on both paths</h4><ul class="c sm"><li>Latency: 95th percentile end to end and per worker call, against 2 s search and 8 s answer</li><li>First-pass yield: answers released with no retry, regeneration, correction or reviewer change</li><li>Cost per resolved conversation: credits, tokens and Search cost over conversations resolved without hand-off</li><li>Answer agreement on the gold set, with every disagreement adjudicated by an SME</li><li>Hard gates on both paths: no entitlement violations, persona roles on every query, no ungrounded release</li></ul></div>
    <div class="card"><h4>Proposed criteria to move a type</h4><ul class="c sm"><li>Fabric accuracy no lower than native; no new error class</li><li>Fabric latency within target and no more than 10% above native</li><li>First-pass yield no lower; cost per resolved conversation no higher</li><li>Hard gates met throughout the run</li><li>Outcome per type: move, stay or test again. The serving switch is a configuration item IT owns, so a move can be reverted</li></ul></div>
   </div>
   <p class="note">Source: Semantic Architecture v7.1, section 16.25 (decision D49, proposed to IT); C&amp;DI Solution Architecture 2.0, section 11. IT confirms or changes the criteria before F1. <a href="alignment.html">Back to the storyboard: what IT is asked to decide</a>.</p>'''.replace("FIG27", FIG27))

# ---------------------------------------------------------------- orchestration: the SUDA lifecycle
sub(r"const STEPS=\[.*?\]\];", '''const STEPS=[["Receive","Receive prompt, identity and tenant; fail closed","search-gateway; invocation services; tenancy and access","New channels plug into the same gateway","1","Sense · G-S"],
["Persona","Set persona; derive entitlement scope","resolve-persona; policy decision","The identity provider can change; the persona model stays","2","Sense · G-S"],
["Terms","Split prompt; resolve terms through labels and mapping graph","reverse-engineer-prompt, map-to-holons; SKL lexicons","Vocabulary changes land once in the SKL, not in each tool","3","Understand · G-U"],
["Job","Match job, step, outcome; score Dr; flag advice and escalation","map-to-jobs, score-relevancy, classify-intent","The job and outcome catalog grows without changing the experience","4","Understand · G-U"],
["Route","Route on two axes (class C1 to C7; context and consequence K0 to K4); write plan and budget; pin rule versions","Decide planner (was the outbound orchestration agent)","Routing rules and budgets are SSOT parameters; the plan format stays","4a","Decide · G-D"],
["Retrieve","Entitled retrieval: filter, search by meaning, resolve to source","Mapping graph; Cortex Search as a worker; content and systems of record","Sources can move or be replaced; the mapping graph rebinds them","5","Act · G-A1"],
["Compute","decision-api and compiled metric SQL on semantic views, with versions","decision-api; semantic views under the persona role","Calculation engines can change; the decision-api contract stays","6","Act · G-A1"],
["Fit","Check population fit when a benchmark, cohort or model is used","Generalization check","Models and benchmarks can change; the fit test stays","6a","Act · G-A2"],
["Rank","Rank context; send context package and directive","assemble-context, rank-context","Ranking methods can change; the context package format stays","7","Act · G-A2"],
["Draft","Answer agent drafts the answer with citations","generate-answer","The model can be swapped; the circuit breaker holds the bar","8","Act · G-A3"],
["Check","Guardrails first, then grounding, then Ds, Db and Dr","AI circuit breaker (separate service)","Guardrail tools can change; the checks and tolerances stay","9","Act · G-A3"],
["Verdict","Verdict: PASS, LOOP, COMPLY, CLARIFY, FREEZE or HALT; the most severe wins","AI circuit breaker; RDSG stages; human hold","Approval workflows can change; the verdict set stays","10","Act · G-A4"],
["Record","record-answer writes the PROV-O trace and events","Governance graph; measurement","Storage can change; the PROV-O trace format stays","11","Act · G-A4"],
["Learn","User flag enters review; nothing learned without approval","Human spine; three review loops","Review tooling can change; approval before learning stays","12","Observe · G-Observe"]];''')
sub(r"const S2F=\[.*?\];", "const S2F=[[1,2],[2],[3,4],[1,3,4,9],[3,9],[2,5,6],[5,6],[6,7],[5,7],[7,8,10],[8,9],[1,9,10],[10],[1,10]];")


def ins(arr):  # 12 values -> 14: 4a after index 3 (Decide, like step 4), 6a after 6 (like Generalize)
    v = [int(x) for x in arr.split(",")]
    return ",".join(str(x) for x in v[:4] + [v[3]] + v[4:6] + [v[6] if v[6] < 2 else v[6]] + v[6:])


t = re.sub(r"st:\[([0-9,]+)\]", lambda m: "st:[" + ins(m.group(1)) + "]", t)
# Phase 1 has no Fit step yet; Phase 2 marks it the gap
t = t.replace('w:"Months 3–6",st:[2,2,1,1,1,1,0,1,1,1,1,1,2,1]', 'w:"Feb – Mar 2027",st:[2,2,1,1,1,1,1,0,1,1,1,1,2,1]')
assert 'w:"Feb – Mar 2027"' in t
t = t.replace('w:"Months 5–9",st:[2,2,2,2,2,2,2,2,2,2,2,2,2,2],gap:true', 'w:"Mar – May 2027",st:[2,2,2,2,2,2,2,0,2,2,2,2,2,2],gap:true')
assert 'w:"Mar – May 2027"' in t
rep('"Advisory only: no records change, and no computed figures yet"', '"Advisory only: no records change; governed metrics computed by the fabric in shadow while Cortex Agents serve"')
rep('w:"Months 8–12"', 'w:"May – Aug 2027"')
rep('w:"Months 11–15"', 'w:"From Aug 2027"')
sub(r"const IMPL=\[.*?\]\];", '''const IMPL=[["search-gateway with tenant tag","Same, behind the invocation services"],["resolve-persona","Same, with entitlement from the governance graph"],["Interim governed crosswalk","SKL lexicons and mapping graph on the RDF store"],["classify-intent only","map-to-jobs with Dr, clarify, advice and escalation flags"],["Cortex Agents plan every question; the fabric routes governed metrics in shadow","Decide planner routes on two axes; serving switch per question type set by IT"],["Entitled retrieval from authoritative content","Retrieval by meaning through the mapping graph, content and systems of record"],["Cortex Agents compute; the fabric runs compiled metric SQL in shadow","decision-api and compiled metric SQL on semantic views, under the persona role"],["None: no population-fit check yet","Population-fit check at G-A2 (from Phase 3)"],["Basic relevance ranking","assemble and rank context under the directive"],["generate-answer, advisory only","generate-answer under persona directives"],["Basic guardrails and grounding check","AI circuit breaker: guardrails, grounding, then Ds, Db, Dr"],["PASS or HALT only; no actions","Six verdicts at the gates; K3 actions held at FREEZE"],["record-answer PROV-O trace","Same, kept in the governance graph"],["Flags reviewed by hand","Three review loops; nothing learned without approval"]];''')
rep("$('steps').innerHTML=STEPS.map((s,i)=>`<button data-i=\"${i}\" aria-pressed=\"false\"><b>${i+1}</b><span>${s[0]}</span></button>`).join('');",
    "$('steps').innerHTML=STEPS.map((s,i)=>`<button data-i=\"${i}\" aria-pressed=\"false\" title=\"${s[5]}\"><b>${s[4]}</b><span>${s[0]}</span></button>`).join('');")
rep("const ms=M.filter(m=>m[3].includes(i+1));", "const sn=/^\\d+$/.test(STEPS[i][4])?+STEPS[i][4]:0;const ms=M.filter(m=>sn&&m[3].includes(sn));")
rep('<div class="xs mut">Step ${i+1} of 12 · ${p.n}: ${SL[lv]}</div>', '<div class="xs mut">Step ${s[4]} · ${s[5]} · ${p.n}: ${SL[lv]}</div>')
rep("${ms.map(m=>`<li>${m[1]}: ${m[2]}</li>`).join('')||'<li>None of the 30 measures is taken here</li>'}",
    "${ms.map(m=>`<li>${m[1]}: ${m[2]}</li>`).join('')||(s[4]==='4a'?'<li>Verdict mix and budget exhaustion by gate (SU-03, SU-04)</li>':s[4]==='6a'?'<li>Cohort size (SG-1), adverse impact ratio ≥ 0.80, population stability</li>':'<li>None of the 30 measures is taken here</li>')}")
rep("${p.st.filter(v=>v>=2).length} of 12 steps governed", "${p.st.filter(v=>v>=2).length} of 14 steps governed")
rep("Generalize still has no step of its own in this phase; Phase 3 adds a check between steps 6 and 7.",
    "Generalize has no check yet in this phase; Phase 3 turns on step 6a and gate G-A2.")
rep("Includes the generalization check between steps 6 and 7.", "Includes step 6a, the population-fit check at gate G-A2.")
rep("Behind it, the Semantic Architecture runs the twelve-step conversation lifecycle as a fixed contract between interchangeable components.",
    "Behind it, every conversation runs as a SUDA holon: Sense, Understand, Decide and Act, with the lifecycle steps as a fixed contract between interchangeable components and a gate at every phase boundary.")
rep("Pick a phase to see what people get, and how far each of the twelve orchestration steps is built.",
    "Pick a phase to see what people get, and how far each lifecycle step is built: the original twelve plus Decide's routing step 4a and the population-fit step 6a.")
rep("<h2>The orchestration: twelve steps every conversation runs</h2>", "<h2>The orchestration: the SUDA lifecycle every conversation runs</h2>")
rep("Together they cover the twelve orchestration steps from receiving the prompt to learning from feedback.",
    "Together they cover the SUDA lifecycle from receiving the prompt to learning from feedback, gate by gate.")

# ---------------------------------------------------------------- governance: gates and six verdicts
rep("<h2>At run time: the RDSG gateway, seven stages and four verdicts</h2>", "<h2>At run time: SUDA gates, the RDSG stages and six verdicts</h2>")
rep("The pillars and the TOM set the rules at design time; the RDSG enforces them live, on every conversation (lifecycle steps 9 and 10).",
    "The pillars and the TOM set the rules at design time; the AI circuit breaker enforces them live at the SUDA gates, with the RDSG stages mapped onto the gates: stage 0 and 1 at G-U, 2 to 4 at G-D, 5 and 6 at G-A3 and G-A4.")
rep('<h3 style="margin-top:22px">The four verdicts</h3>', '<h3 style="margin-top:22px">The six verdicts</h3>')
rep("After the stages run, the gateway returns one verdict for the answer or action (lifecycle step 10).",
    "Every gate returns one verdict, ordered by severity; the most severe verdict of any gate or child holon is the holon's verdict (lifecycle step 10).")
sub(r"const VD=\[.*?\]\];", '''const VD=[["PASS","#6FB3D2","Every gate is clear; the answer is released as drafted","All gates","The answer, with its sources, as-of date and confidence","Worksite employee: every link passed"],
["LOOP","#9DBBE0","A gate re-enters a named step; only the failed slices re-run, and every later gate runs again. Retries are counted per gate","G-U, G-D, G-A1 to G-A3","Nothing extra; at most a short wait inside the time budget","A stale source re-retrieved for one slice only"],
["COMPLY","#E0C46E","Released only with an obligation the gate requires: a disclosure, a redaction, a citation, a caveat or a referral. Never a substitute for grounding","5 Directive, 6 Facade; K1 advice","The answer, with the required notice or limits","Client leader: aggregates only, for their own company"],
["CLARIFY","#E8D9A8","One question to the person, naming the candidates; what is resolved is kept in the session","G-U, G-Session","A short question with choices","Client leader: voluntary turnover, over which period?"],
["FREEZE","#B79BE6","Held, not lost, until a named person decides; any K3 action needs an authorization record, and an agent can never approve","2 Time, 4 Human hold; G-D, G-A4","“An expert is checking”, with the case routed to the right person","Insperity specialist: payroll change held for approval"],
["HALT","#F08A4B","Stopped; nothing is released and nothing changes","G-S (no identity, tenant or entitlement), 0 Context, 1 Structure, 3 Policy, a guardrail breach","A safe refusal and a hand-off to a person","Any cross-tenant request"]];''')
rep("Alongside the gateway, the AI circuit breaker checks every inference and drafted answer (step 9): guardrails first, then grounding, then the answer's scores.",
    "The AI circuit breaker is a separate service from everything that generates answers: it holds the tolerances by reference, so no agent sees or grades against its own threshold. Inside Act it checks guardrails first, then grounding, then the answer's scores (step 9).")

# ---------------------------------------------------------------- decisions
rep('["Thresholds","What trust level stops an answer, triggers a clarifying question or holds an action for a person?","Below the link target: clarify once. Below the floor or failing a hard rule: HALT. Any irreversible action: hold for a person."]',
    '["Tolerances and verdicts","Which starting tolerances at each gate return CLARIFY, COMPLY or FREEZE, and who owns them?","Tolerances are SSOT parameters held by reference in the breaker; start from the C&amp;DI draft values and calibrate in shadow mode. Below the link target: LOOP once, then CLARIFY. Failing a hard rule: HALT. Any K3 action: FREEZE until a named person authorizes it."],\n["Adoption with IT","Does IT accept phased adoption: governed metrics first, side by side from 1 Feb, decided at F1 on 8 Mar 2027?","Yes, with IT owning the serving switch and the move criteria, confirmed before F1. Exploratory analysis stays on Cortex Agents at every gate (D49)."]')
rep("decisions:\"Eight decisions with proposed answers and notes\"", "decisions:\"Nine decisions with proposed answers and notes\"")

# ---------------------------------------------------------------- menu: wrap, and link the storyboard and the PDF
rep("nav.top .wrap{display:flex;gap:4px 2px;align-items:center;padding:6px max(5vw,16px);overflow-x:auto;scrollbar-width:thin}",
    "nav.top .wrap{display:flex;flex-wrap:wrap;gap:0 2px;align-items:center;padding:4px max(5vw,16px) 6px}\nnav.top .wrap>b{flex:0 0 100%;padding:6px 0 2px}\nnav.top a.x{color:#E0C46E}\n@media(max-width:900px){nav.top{position:static}}")
rep("$('menu').insertAdjacentHTML('beforeend',VIEWS.map(v=>`<a href=\"#${v[0]}\" data-v=\"${v[0]}\">${v[1]}</a>`).join(''));",
    "$('menu').insertAdjacentHTML('beforeend',VIEWS.map(v=>`<a href=\"#${v[0]}\" data-v=\"${v[0]}\">${v[1]}</a>`).join('')+'<a class=\"x\" href=\"overview.html\">Storyboard site</a><a class=\"x\" href=\"https://ke.enablingvalue.com/Semantic%20Architecture/Conversational%20&amp;%20Decision%20Intelligence/CDI_Solution_Architecture_v3.0.pdf\">Solution Architecture (PDF)</a>');")

open(OUT, "w", encoding="utf8").write(t)
left = re.findall(r"HSGA v6\.\d|twelve-step|four verdicts", t)
print("written", len(t), "leftovers:", left)
