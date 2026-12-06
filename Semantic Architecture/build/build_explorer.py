"""Build the Semantic Architecture Explorer v7.1 from the master (v71.md) and the 6.2 Explorer source.

Tables on the 7.x pages are read from the master at build time and injected as MASTER data. Diagrams the
Explorer draws itself (data flows, sequences, interface map, Cortex anatomy) are restated here to match
Addendum G. Re-run after any change to the master.
"""
import base64
import json
import re
import sys

sys.path.insert(0, "/home/claude/hsga/work")
W = "/home/claude/hsga/work/"
FIGS = "/home/claude/hsga/figs/"
SRC = "/home/claude/hsga/comp/explorer.html"
OUT = "/home/claude/hsga/comp/explorer71.html"
WB = "https://claude.ai/artifact/RxDFsfMMn32wG3J5spC3bu"
WT = "https://claude.ai/artifact/Q8ecGLiZZrvwHR3Q6bge63"
import os
VERSION, DATE = os.environ.get("SA_VERSION", "7.1"), "6 December 2026"

md = open(W + "v" + VERSION.replace(".", "") + ".md", encoding="utf8").read()
s = open(SRC, encoding="utf8").read()


def clean(c):
    c = c.strip()
    c = re.sub(r"\*\*(.+?)\*\*", r"\1", c)
    c = re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"\1", c)
    return c.replace("`", "").replace("\\_", "_").replace("\\*", "*").replace("~", "")


def table_after(heading, nth=0):
    lines = md.split("\n")
    idx = [i for i, l in enumerate(lines) if l.strip() == heading or l.startswith(heading)]
    if not idx:
        raise SystemExit(f"heading not found: {heading}")
    i = idx[nth] + 1
    while not lines[i].startswith("|"):
        i += 1
    rows = []
    while i < len(lines) and lines[i].startswith("|"):
        if not re.match(r"^\|[\s:|-]+\|$", lines[i]):
            rows.append([clean(c) for c in lines[i].strip().strip("|").split("|")])
        i += 1
    return {"head": rows[0], "rows": rows[1:]}


def list_after(heading):
    sec = md.split(heading, 1)[1].lstrip("\n")
    out = []
    for line in sec.split("\n"):
        m = re.match(r"^\s*(?:\d+\.|-)\s+(.*)", line)
        if m:
            out.append(clean(m.group(1)))
        elif out and not line.strip():
            break
        elif not out and line.strip() and not line.startswith(("-", "1")):
            continue
    return out


def para_after(heading, starts):
    for p in md.split(heading, 1)[1].split("\n\n"):
        if p.startswith(starts):
            return clean(p)
    raise SystemExit(f"paragraph not found: {starts}")


hist = table_after("## 2. Version history")
reg7 = table_after("**Added in version 7.0.** Decisions D32 to D47")
M = {
    "phases": table_after("#### Phases"),
    "contract": table_after("#### Contract fields"),
    "verdicts": table_after("#### Verdict set"),
    "levels": table_after("Outcomes from every session and decision flow down"),
    "gates": table_after("#### Gate set"),
    "grounding": table_after("#### Grounding by mode"),
    "axis1": table_after("#### Axis 1: conversational complexity"),
    "axis2": table_after("#### Axis 2: decision context and consequence"),
    "kclass": table_after("#### Consequence classes and the verdict ceiling"),
    "routing": list_after("#### Routing rule"),
    "lifecycle": table_after("#### Lifecycle steps by phase"),
    "budgets": table_after("#### Budgets"),
    "su": table_after("The RT and DT measures of 6.2 section 16.10"),
    "rollout": table_after("### 16.24 Rollout and calendars"),
    "roles": table_after("#### Two roles for a consumer"),
    "invocation": table_after("#### Invocation services"),
    "insulation": list_after("#### Insulation rules"),
    "consumers": table_after("#### Consumers and their dependencies"),
    "execution": table_after("#### Execution layer: Cortex and Visier as workers"),
    "tcontract": list_after("#### Trigger contract"),
    "triggers": table_after("#### Trigger catalog"),
    "loops": table_after("#### Three review loops"),
    "learning": list_after("#### Recursive learning pipeline"),
    "reviewers": list_after("#### Keeping the reviewers sharp"),
    "redteam": table_after("**Rs mixes two opposite outcomes.**"),
    "together": table_after("**Read them together.**"),
    "signoff": para_after("#### MTBH and the red-team rates", "**Sign-off rule (proposed).**"),
    "mtbhbetween": para_after("#### MTBH and the red-team rates", "**MTBH: between, not to.**"),
    "tiers": table_after("### 17.4 Channel, model gateway and federated orchestration"),
    "train": table_after("Each SKL release runs the same eight stages:"),
    "flows": table_after("### G.1 Data flows"),
    "interfaces": table_after("### G.6 Interfaces"),
    "cortex": table_after("### G.7 Cortex as the execution layer: what the SKL generates"),
    "gates_f": table_after("#### Gates and candidate question types"),
    "sbs": table_after("#### Step 2: run both side by side"),
    "criteria": table_after("#### Step 3: decide at a gate"),
    "prereq": table_after("#### Step 1: governed metrics only"),
    "aroles": table_after("#### Roles", 0),
    "aprinciples": list_after("#### Principles"),
    "decisions": {"head": table_after("### 13.3 Decision register")["head"],
                  "rows": [r for r in reg7["rows"] if re.match(r"D(3[2-9]|4\d)$", r[0])]},
    "history": hist,
}
assert len(M["verdicts"]["rows"]) == 6 and len(M["gates"]["rows"]) == 9 and M["decisions"]["rows"][-1][0] in ("D48", "D49")
assert len(M["routing"]) == 5 and len(M["insulation"]) == 5 and len(M["tcontract"]) == 6, (M["routing"], M["insulation"])
FIGCAP = dict(re.findall(r"!\[\]\(media/(fig\d+)\.png\)\{[^}]*\}\n\n\*(Figure \d+\..*?)\*", md))
MFIG = {k: {"cap": FIGCAP[k], "src": "data:image/svg+xml;base64," +
            base64.b64encode(open(FIGS + k + ".svg", "rb").read()).decode()} for k in ("fig08", "fig09", "fig11", "fig16", "fig27")}


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:100]!r}, found {n}")
    s = s.replace(old, new)


def page_body(pid):
    a = s.index(f"page('{pid}',")
    b = s.index("\n});", a) + 4
    return a, b


def replace_page(pid, js):
    global s
    a, b = page_body(pid)
    s = s[:a] + js.strip() + s[b:]


def J(x):
    return json.dumps(x, ensure_ascii=False)


# ================================================================ shared helpers and data
HELPERS = f"""
/* ===== v{VERSION}: data read from the Semantic Architecture master at build time ===== */
var MASTER={J(M)};
var MFIG={J(MFIG)};
function mesc(x){{return String(x).replace(/[&<>"']/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]}})}}
function MT(k){{var d=MASTER[k];return tbl(d.head.map(mesc),d.rows.map(function(r){{return r.map(function(c,i){{return i===0?'<b>'+mesc(c)+'</b>':mesc(c)}})}}))}}
function ML(k,ordered){{var t=ordered?'ol':'ul';return '<'+t+' class="prose" style="padding-left:20px">'+MASTER[k].map(function(x){{return '<li>'+mesc(x)+'</li>'}}).join('')+'</'+t+'>'}}
function MI(k){{var f=MFIG[k];return '<figure class="mfig"><img src="'+f.src+'" alt="'+mesc(f.cap)+'"><figcaption>'+mesc(f.cap)+'</figcaption></figure>'}}
function CITE(x){{return '<span class="cite">'+x+'</span>'}}
"""
rep("/* ---------- pages ---------- */", HELPERS + "\n/* ---------- pages ---------- */")
rep("</style>", ".mfig{margin:14px 0 18px;padding:12px;background:#fff;border:1px solid var(--line);border-radius:10px}"
    ".mfig img{display:block;width:100%;max-width:880px;margin:0 auto;height:auto}.mfig figcaption{font-size:13px;color:#4B5563;margin-top:8px;font-style:italic}"
    ".cite{display:inline-block;font-size:11.5px;font-weight:700;color:var(--accent);background:var(--blue-bg);border-radius:999px;padding:1px 8px;margin-left:8px;vertical-align:middle;white-space:nowrap}"
    ".mstamp{margin:0 0 18px;padding:10px 14px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;background:var(--surface);font-size:13.5px}\n</style>", 1)

rep("<span>Version 6.2 · Holonic Semantic Governance Architecture · issued 4 Dec 2026</span>",
    f"<span>Version {VERSION} · built {DATE} from the Semantic Architecture v{VERSION} master</span>")
# ================================================================ overview
rep("'<div class=\"card\" style=\"margin-bottom:18px\"><b>Semantic Architecture Explorer version 6.2</b> · issued 4 Dec 2026 · companion to HSGA document version 6.2 · 33 pages · <a href=\"#releasenotes\">Release notes →</a",
    f"'<div class=\"mstamp\"><b>Built from the master.</b> Semantic Architecture Explorer version {VERSION} · built {DATE} from Semantic Architecture v{VERSION} (titled HSGA up to 7.0) · draft. Every page cites the master; where they differ, the master governs. Read the master in the <a href=\"{WB}\" target=\"_blank\" rel=\"noopener\">KE Workbench</a> · <a href=\"#releasenotes\">Release notes →</a")
rep("'HSGA adds a governed layer of shared meaning on top of the systems you already run.",
    "'The Semantic Architecture (titled HSGA up to 7.0) adds a governed layer of shared meaning on top of the systems you already run.")
rep("['n8','Conversational AI and the Context Engine','Twelve-step lifecycle, five enforcement points, four verdicts','6.0',",
    "['n12','SUDA holons on the fabric','One pattern for conversation and decision, nine gates, six verdicts','7.0','Every question and every decision runs the same way: sense, understand, decide, act, with a gate at each step and one verdict. The holons run on the semantic architecture fabric; Snowflake and Visier execute near the data; people sign off what is learned.','Section 16 rebuilt: holon contract at turn, session, case and stream level; two-axis routing; invocation services; triggers from change events; review loops with MTBH and the red-team rates. Decisions D32 to D47.',[['SUDA holon','convai'],['Hosting and triggers','hosting'],['People in the loop','hitl']]],\n"
    f"    ['n14','Phased adoption with IT','Governed metrics first, side by side, decided at gates','7.1','The fabric replaces the Cortex Agents orchestrator one question type at a time, starting with governed metrics. Both paths are measured side by side, and IT decides at each gate. Exploratory analysis stays on Cortex Agents.','Section 16.25: gates F1 to F4, the side-by-side measures (latency, first-pass yield, cost per resolved conversation, gold-set agreement), proposed criteria and roles. D49.',[['Phased adoption','adoption']]],\n"
    f"    ['n13','Built from the master','Explorer, Walkthrough and workbench page generated from one document','7.1','The architecture document is the master. This explorer and the Walkthrough are rebuilt from it, so they cannot drift.','Tables on the 7.x pages are read from the master when the explorer is built; Addendum G holds the system views shown here as clickable diagrams. D48.',[['Release notes','releasenotes']]],\n"
    "    ['n8','Conversational AI and the Context Engine (6.0)','Twelve-step lifecycle, now the step contract inside the SUDA phases','6.0',")
rep("<p class=\"sub\">The Walkthrough is a separate guided overview, also at v6.2. Its tabs map to explorer pages as below. Where the two differ, both follow document v6.1.</p>",
    f"<p class=\"sub\">The Walkthrough is the guided overview; this explorer is the engineering reference. Both are built from the v{VERSION} master. Where either differs from the master, the master governs.</p>")
rep("['Glossary and sources','Glossary and sources','Aligned, extended with v6.2 and downstream terms'],",
    "['Glossary and sources','Glossary and sources','Aligned'],")
rep("'Aligned. The Context Engine is an outbound service in v6.1'", "'Aligned'")
i = s.index("<p class=\"prose\" style=\"margin:8px 0 0\">The Walkthrough was brought to v6.2 on 4 December 2026")
j = s.index("</p>", i)
s = s[:i] + f"<p class=\"prose\" style=\"margin:8px 0 0\">Both pages were rebuilt from the v{VERSION} master on {DATE}. The Walkthrough tab on conversational and decision intelligence matches the SUDA holon pages here; the explorer adds the clickable system views of Addendum G." + s[j:]
rep("<li>Holonic Semantic Governance Architecture v6.2 (with v4.2 reference topology and governance diagram edition)</li>",
    f"<li>Semantic Architecture v{VERSION}, the master (titled HSGA up to 7.0; with the v4.2 reference topology and governance diagram edition)</li>")

# ================================================================ systems architecture
for old, new in [
    ("Channels such as Copilot and Teams, Compass (the agentic fabric built on Snowflake Cortex), the HR 360 agent, Vee and BI. They reach the layer only through the front doors and the MCP and API interfaces.",
     "Channels such as Copilot and Teams, Compass (the experience on the fabric), the HR 360 agent, Vee, exploratory Cortex agents and BI. They are callers: they reach the layer only through the invocation services, the front doors and the MCP and API interfaces (16.13)."),
    ("['cA2','Compass UI','search, assist','gray'],['cA3','HR 360 agent','Cortex-backed','gray']",
     "['cA2','Compass UI','experience','gray'],['cA3','HR 360 agent','MCP, REST','gray']"),
    ("'Compass is the agentic fabric built with Snowflake Cortex. It reaches governed meaning only through MCP and must set the persona\\'s Snowflake role on every Cortex call.'",
     "'Compass is the experience. Its governed questions run as holons on the fabric through submit-turn; the fabric runs Snowflake queries under the persona\\'s role (16.13, D46).'"),
    ("['fB2','Facade API','The one door for programs: REST and GraphQL.','Ten services behind one facade:",
     "['fB2','Facade API','The one door for programs: REST, GraphQL and MCP, including the invocation services.','The invocation services (open-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event, submit-evidence) and ten services behind one facade:"),
    ("['gC3','RDSG gateway','The checkpoint chain every request passes.','L3 gateway holon, stages 0 to 6: RCB, SHACL, SWRL, PEP, UCA, directive, facade.'",
     "['gC3','RDSG gateway','The checkpoint chain every request passes.','L3 gateway holon, stages 0 to 6: RCB, SHACL, SWRL, PEP, UCA, directive, facade. In 7.x the stages run inside the SUDA phases of each holon (16.8, Figure 9).'"),
    ("PASS, COMPLY, FREEZE or HALT. Runtime enforcement of R in Model M.'",
     "the validation matrix at nine gates returns PASS, LOOP, CLARIFY, COMPLY, FREEZE or HALT (16.6). Runtime enforcement of R in Model M.'"),
    ("['tG1','Snowflake','Runs governed views, policies and agents.','Semantic views in SKL_PUB, row-access and masking policies, SKL_P_ roles, Cortex agent specs, search metadata; deploy role owns the schemas.'",
     "['tG1','Snowflake','The execution layer under the fabric (D46).','Semantic views with compiled metric SQL in SKL_PUB, Cortex Search, row-access and masking policies, SKL_P_ roles, search metadata; Cortex Analyst and agents for exploration only; deploy role owns the schemas.'"),
    ("'<p class=\"foot\">Source: HSGA document v6.2 sections 4 to 11, 16 and 17;",
     f"'<p class=\"foot\">Source: Semantic Architecture v{VERSION} sections 4 to 11, 16 and 17, Figure 2 and Figure 11;"),
]:
    rep(old, new)

# ================================================================ data flows (Addendum G.1)
rep("""  var E1=[['e1','Spans and events','from every service','gray'],['e2','Evidence service','OTLP, PROV-O','purple'],['e3','Measures','32, with targets','blue'],['e4','Breaker, gates','MTBH thresholds','red'],
          ['e5','Flags, failures','user, evaluation, drift','amber'],['e6','Change request','one door','teal'],['e7','Council, steward','decide','amber'],['e8','Next release','carries the fix','green']];""",
    """  var E1=[['e1','Spans, gate results','every holon, every gate','gray'],['e2','Evidence service','OTLP, PROV-O','purple'],['e3','Measures','first-pass yield, T','blue'],['e4','Breaker','MTBH; Rp, Rd, Re','red'],
          ['e5','Flags, failures','user, evaluation, drift','amber'],['e6','Trigger holon','case: review, triage','teal'],['e7','Sign-off (HITL)','trustee, steward','amber'],['e8','Next release','or learning set','green']];""")
rep("""   ['e1','Spans and events','Every service reports what it did.','OpenTelemetry spans carry skl.release, skl.rule.uri, skl.persona and a hashed tenant id; events on topics.',[]],""",
    """   ['e1','Spans and gate results','Every holon reports every gate it passed or failed.','OpenTelemetry spans carry skl.release, skl.rule.uri, skl.persona, a hashed tenant id, the holon ID and the gate; verdicts and gate results go out as events.',[]],""")
rep("""   ['e3','Measures','Trust is measured, not assumed.','RT-01 to RT-14 among 32 measures; changed formula is a new version.',[['Guardrails','convguard']]],
   ['e4','Breaker and gates','Measures can stop things.','RT-02, RT-03 and RT-04 feed the domain-level breaker; MTBH thresholds gate release promotion.',[['Measuring trust','measure']]],""",
    """   ['e3','Measures','Trust is measured link by link.','First-pass yield per gate; their product is chain trust T. The SUDA measures SU-01 to SU-13 join the 32 RT and DT measures (16.11).',[['Gates, routing and measures','convguard']]],
   ['e4','Breaker','Measures can stop things.','MTBH in normal operation, kept apart from the red-team rates Rp, Rd and Re. Promotion and learning sign-off need MTBH in control, Re in tolerance and Rp above 0.60 (16.15).',[['People in the loop','hitl']]],""")
rep("""   ['e6','Change request','One door for change.','Validated against URIs at baseVersion and SHACL; draft KGCL change; impact attached.',[['Release train','reltrain']]],
   ['e7','Council and steward','People decide.','Fast path for alternate labels and binding fixes; council for terms, metrics, rules and personas.',[]],
   ['e8','Next release','The fix reaches every consumer the same way.','Rides the next release train.',[]]]);""",
    """   ['e6','Trigger holon','A trigger rule starts a case holon to review or triage it.','The rule names the holon, the service persona and the consequence ceiling (16.14). Changes of meaning become change requests; model, vector and directive changes become learning updates.',[['Hosting and triggers','hosting']]],
   ['e7','Sign-off','People decide.','Trustee on the underwriting console for learning updates; steward fast path or council for changes of meaning. Bad items are excluded at once; good items enter only on sign-off.',[['People in the loop','hitl']]],
   ['e8','Next release','The fix reaches every consumer the same way.','Rides the next release train; MTBH is watched under SPC for four weeks and a signal rolls the package back.',[]]]);""")
rep("N('cb4',420,70,200,48,'Cortex agents','specs, search metadata','teal')", "N('cb4',420,70,200,48,'Fabric workers','Cortex Search, bindings','teal')")
rep("N('cb5',420,130,200,48,'LangSmith','datasets, prompts','teal')", "N('cb5',420,130,200,48,'LangSmith','gold, red-team sets','teal')")
rep("N('cb6',420,190,200,48,'Visier','projections','teal')", "N('cb6',420,190,200,48,'Visier','definitions, C′ queries','teal')")
rep("T(440,324,'difference opens a change request, then the next release','middle')", "T(440,324,'difference raises drift-detected and starts a trigger holon (16.14)','middle')")
rep("""   ['cb4','Cortex agents','Agents configured from the same release.','Agent specifications (instructions, PROFILE), Cortex Search metadata, USAGE grants.',[]],""",
    """   ['cb4','Fabric workers','The workers the fabric calls are configured from the same release.','Cortex Search metadata and USAGE grants, worker bindings; agent specifications for exploratory Cortex agents only (D46).',[]],""")
rep("""   ['cb5','LangSmith','Tests and prompts from the same source.','Datasets and prompts pushed; hand edits detected by the drift job.',[]],""",
    """   ['cb5','LangSmith','Tests and prompts from the same source.','Gold and red-team datasets and prompts pushed; evaluation runs through submit-turn on the fabric (stage 6); hand edits detected by the drift job.',[]],""")
rep("""   ['cb6','Visier','Second target.','Projections published and read back; proves definitions are not Snowflake-shaped.',[]],""",
    """   ['cb6','Visier','Second target and a worker.','Definitions published and read back; the fabric runs governed workforce metrics through Visier\\'s data query tools (pattern C′, D47).',[]],""")
a = s.index("   '<h2>Flow table</h2>'+tbl(['Flow','From','To','Payload','Mode and protocol'],[")
b = s.index("]]))+", a) + len("]]))+")
s = s[:a] + "   '<h2>Flow table'+CITE('G.1')+'</h2>'+MT('flows'))+" + s[b:]
rep("'<p class=\"foot\">Source: HSGA document v6.2 (sections 9, 10, 16, 17) and the SKL Downstream Integration paper.</p>';",
    f"'<p class=\"foot\">Source: Semantic Architecture v{VERSION}, Addendum G.1 (Figures 19 to 21), sections 9, 10, 16 and 17.</p>';")

# ================================================================ sequences (Addendum G.2 to G.5)
S1 = [["u", "Caller", "gray"], ["fd", "Facade", "purple"], ["t", "Turn holon", "blue"], ["ce", "Context Engine", "blue"],
      ["kg", "Graph, index", "teal"], ["da", "decision-api", "amber"], ["w", "Workers", "teal"], ["cb", "Breaker", "red"]]
M1 = [
    ["m1", "u", "fd", "1 submit-turn", "call", "The question arrives with a session handle and who is asking.", "submit-turn with the session handle and the caller's identity token (16.13)."],
    ["m2", "fd", "t", "2 run turn holon", "call", "The fabric starts a turn. Who you are comes from your sign-in, never from your words.", "Persona resolved from the token by the Persona service; the role header must match the persona's projection."],
    ["m3", "t", "cb", "3 G-S", "call", "Sense gate: is the caller known, entitled and safe to hear?", "Identity, tenant, entitlement logged, input screened (injection, personal data). HALT if identity, tenant or entitlement is missing."],
    ["m4", "t", "ce", "4 resolve terms, job, Dr", "call", "The words are matched to agreed meanings and the job behind the question.", "reverse-engineer-prompt, map-to-holons, map-to-jobs, score-relevancy (Dr), classify-intent with R-11 and R-12."],
    ["m5", "ce", "kg", "5 lexicons, mapping", "call", "The customer's own terms are looked up.", "Label resolution through customer, Insperity, domain and core lexicons and the mapping graph."],
    ["m6", "kg", "ce", "concepts", "ret", "The agreed meanings come back.", "Concepts with scope level and match relation."],
    ["m7", "t", "cb", "7 G-U", "call", "Understand gate: is the meaning clear enough to act on?", "Terms anchored, Dr within its persona-weighted tolerance; LOOP once with wider scope, then CLARIFY naming the candidates."],
    ["m8", "t", "t", "8 route, plan, budget", "self", "The system decides what kind of question or decision this is, and how carefully to handle it.", "Two-axis routing (16.7): conversational class C1 to C7 and decision context with consequence class K0 to K4; plan, budget and rule versions pinned (step 4a)."],
    ["m9", "t", "cb", "9 G-D", "call", "Decide gate: is the plan allowed and feasible?", "Plan within budget, tools entitled, mode allowed, rule versions in force; FREEZE for R-12, a stale rule or an irreversible action."],
    ["m10", "t", "da", "10 rules at date", "call", "Eligibility and amounts come from governed rules.", "decision-api resolves rule and parameter versions effective on the question date, with citations."],
    ["m11", "t", "w", "11 query near data", "call", "The numbers are fetched where the data lives, with your own access limits.", "Compiled metric SQL on semantic views and Cortex Search under the persona's SKL_P_ role; Visier data query tools for workforce metrics (C′)."],
    ["m12", "w", "t", "evidence", "ret", "Results come back as evidence, not as an answer.", "Worker output enters the holon as slice evidence and must pass G-A1 and G-A3 like any source."],
    ["m13", "t", "cb", "13 G-A1 to G-A4", "call", "Act gates: sources, generalization, grounding, release.", "Source trust and freshness; population fit; claims entailed by cited evidence; verdict with consequence-weighted tolerances."],
    ["m14", "cb", "t", "14 one of six verdicts", "ret", "Released, retried, asked back, corrected, held for a person, or stopped.", "PASS, LOOP, CLARIFY, COMPLY, FREEZE or HALT; the most severe verdict of any child wins."],
    ["m15", "fd", "u", "15 output, trace ID", "ret", "You see the answer with its sources.", "Output, citations and trace ID; record-answer writes PROV-O and events (step 11)."],
]
S2 = [["c", "Council", "amber"], ["g", "SKL graph", "purple"], ["p", "Release pipeline", "green"], ["n", "Non-prod", "teal"],
      ["fb", "Fabric", "blue"], ["pr", "Production", "teal"], ["br", "Broker", "gray"]]
M2 = [
    ["r1", "c", "g", "1 approve (KGCL)", "call", "The council approves a set of changes.", "Approved KGCL changes form the release candidate."],
    ["r2", "g", "p", "2 tag, manifest", "call", "The release is labelled with exactly what changed.", "Manifest of every URI and version that changed."],
    ["r3", "p", "p", "3 validate, compile, test", "self", "Automatic checks, then each tool's version is written.", "SHACL, metric-to-term references, binding completeness; compile; ANSI lint and size limits."],
    ["r4", "p", "n", "4 deploy", "call", "The new version goes to a safe test environment first.", "Only the dedicated deploy role writes SKL_PUB objects."],
    ["r5", "p", "fb", "5 gold, red-team sets", "call", "Known questions and attacks are run through the real governed path.", "The gold and red-team sets run through submit-turn on the fabric against non-production workers (D46)."],
    ["r6", "fb", "n", "governed queries", "call", "The fabric queries the test environment.", "Queries under persona roles; results checked at the gates."],
    ["r7", "fb", "p", "6 MTBH, Re, Rp gate", "ret", "If trust measures fall short, the release stops.", "Promotion needs MTBH in SPC control, the escape rate Re within tolerance and probe potency Rp above 0.60 (16.15)."],
    ["r8", "p", "pr", "7 promote", "call", "The release goes to production.", "Deploy to production."],
    ["r9", "p", "pr", "read back", "call", "Everything generated is read back and compared.", "Read back every generated object and compare with what was generated."],
    ["r10", "pr", "p", "difference fails", "ret", "A mismatch fails the release.", "Any difference fails the release."],
    ["r11", "p", "br", "8 release.published", "evt", "Everyone interested is told.", "skl.release.published; CloudEvents, notify then pull."],
    ["r12", "br", "fb", "invalidate, re-run", "evt", "Caches refresh and affected questions are re-checked.", "Cached results invalidated; design-time trigger rules re-run affected gold-set questions (16.14)."],
]
S3 = [["d", "Drift job", "red"], ["sn", "Snowflake prod", "teal"], ["br", "Broker", "gray"], ["h", "Trigger holon", "blue"],
      ["cr", "Change request", "blue"], ["co", "Steward, council", "amber"], ["g", "SKL graph", "purple"]]
M3 = [
    ["d1", "d", "sn", "1 read back", "call", "Each night the generated objects are compared with what was shipped.", "Nightly drift job repeats the read-back."],
    ["d2", "sn", "d", "object differs", "ret", "Someone or something changed one in place.", "For example an accepted Semantic View Autopilot suggestion."],
    ["d3", "d", "br", "3 drift-detected", "evt", "The difference is announced.", "skl.projection.drift-detected."],
    ["d4", "br", "h", "4 trigger rule", "evt", "A trigger rule starts a case holon.", "The rule names the holon, the service persona and the consequence ceiling; registered sources only (16.14)."],
    ["d5", "h", "h", "5 compare, impact", "self", "The holon works out what the change would touch.", "Projections, personas and clients attached; the holon never writes a current graph."],
    ["d6", "h", "cr", "6 open proposal", "call", "The difference becomes a proposal, not a quiet edit.", "Proposal names the affected term URIs, with the query as evidence."],
    ["d7", "cr", "cr", "7 validate", "self", "The proposal is checked for form and for the current version.", "Schema; URIs exist at baseVersion, else rejected with the current version; expression parses; SHACL passes."],
    ["d8", "cr", "g", "8 draft KGCL", "call", "It is recorded as a draft change.", "Draft KGCL change; skl.change-request.submitted."],
    ["d9", "cr", "co", "9 route", "call", "Small fixes go to a steward; meaning changes go to the council.", "Alternate labels and binding fixes: steward fast path; term, metric, rule and persona changes: council."],
    ["d10", "co", "cr", "decision", "ret", "People decide: adopt the edit properly or overwrite it.", "Approved changes ride the next release train."],
    ["d11", "cr", "br", "11 decided", "evt", "Everyone is told the outcome.", "skl.change-request.decided."],
]
S4 = [["u", "Analyst", "gray"], ["ag", "Cortex Agent", "blue"], ["an", "Cortex Analyst", "teal"], ["tl", "Custom tool", "amber"],
      ["fd", "Facade", "purple"], ["h", "Decision holon", "blue"], ["cb", "Breaker", "red"]]
M4 = [
    ["t1", "u", "ag", "1 question", "call", "An analyst asks an exploratory question.", "X-Snowflake-Role set to the persona's role, or the default role is used silently."],
    ["t2", "ag", "an", "2 exploratory SQL", "call", "The agent asks for the numbers.", "Cortex Analyst writes SQL over a semantic view (class C7)."],
    ["t3", "an", "ag", "rows", "ret", "Numbers come back, marked as exploratory.", "A lower trust class: never released as a governed metric."],
    ["t4", "ag", "tl", "4 needs a decision", "call", "The agent needs a governed decision.", "A custom tool (stored procedure) or native MCP connector."],
    ["t5", "tl", "fd", "5 invoke-decision", "call", "It asks the fabric, as any caller would.", "invoke-decision; the role header must match the persona's projection or G-S refuses the call. Needs Snowflake outbound access."],
    ["t6", "fd", "h", "6 start case holon", "call", "The decision runs on the fabric, not in the agent.", "Case holon with its consequence class (K0 to K4)."],
    ["t7", "h", "h", "7 SUDA", "self", "Sense, understand, decide, act.", "Same contract as a turn; routing on both axes; rule versions pinned."],
    ["t8", "h", "cb", "8 gates", "call", "Every step is checked.", "G-S to G-A4 evaluated by the breaker as a separate service."],
    ["t9", "cb", "h", "verdict, hold", "ret", "A consequential action waits for a person.", "A K3 action is held until a person approves it through authorize-action; an agent cannot approve."],
    ["t10", "fd", "tl", "verdict, trace ID", "ret", "The result comes back with its trace.", "Verdict, output and trace ID."],
    ["t11", "tl", "ag", "result", "ret", "The agent has the governed answer.", "Result returned to the agent."],
    ["t12", "ag", "u", "12 answer", "ret", "The answer separates governed from exploratory parts.", "The governed part is cited with its trace; the exploratory part is marked as such."],
]
a = s.index("  var s1=seqd('s1',")
b = s.index("  return head('System views','Who calls whom, in order',")
s = s[:a] + f"  var s1=seqd('s1',{J(S1)},{J(M1)});\n  var s2=seqd('s2',{J(S2)},{J(M2)});\n  var s3=seqd('s3',{J(S3)},{J(M3)});\n  var s4=seqd('s4',{J(S4)},{J(M4)});\n" + s[b:]
for old, new in [
    ("['q1','Asking a question','A question is checked for who is asking, understood, answered from governed facts and rules, and only then released.','Twelve-step conversation lifecycle compressed to the key calls.',[['Conversation lifecycle','convai']]],",
     "['q1','Asking a question','A question runs as a turn holon on the fabric: checked for who is asking, understood, routed, answered from governed facts and rules, and only then released.','The twelve steps inside the four SUDA phases, compressed to the calls between components (Figure 22).',[['SUDA holon','convai']]],"),
    ("'Eight-stage release train.',[['Release train','reltrain']]],\n   ['q3'", "'Eight-stage release train; evaluation through the fabric (Figure 23).',[['Release train','reltrain']]],\n   ['q3'"),
    ("'Drift job to change request to decision.'", "'Drift event to trigger holon to change request to decision (Figure 24).'"),
    ("['q4','An agent consulting the layer','An agent asks the layer who the user is and what the rules say, before it answers from data.','Cortex agent calling an SKL custom tool.',[['Snowflake Cortex','cortex']]]]);",
     "['q4','An agent asking for a decision','An analyst\\'s exploratory agent asks the fabric for a governed decision and gets a verdict back.','Exploratory Cortex agent calling invoke-decision (Figure 25).',[['Snowflake Cortex','cortex']]]]);"),
    ("{id:'q4',t:'An agent consulting the layer',s:'Persona and rules first',tag:'scenario 4'}", "{id:'q4',t:'An agent asking for a decision',s:'Caller, not orchestrator',tag:'scenario 4'}"),
    ("TECH('<h2>1 · Conversational request</h2>'+fig('s1',s1,'Dashed arrows are returns or optional replies. Self-calls are internal steps.','Select a message.')+",
     "TECH('<h2>1 · A governed turn'+CITE('G.2')+'</h2>'+fig('s1',s1,'Dashed arrows are returns or events. Self-calls are internal steps.','Select a message.')+"),
    ("'<h2>2 · Publishing a release</h2>'", "'<h2>2 · Publishing a release'+CITE('G.3')+'</h2>'"),
    ("'<h2>3 · Drift becomes a change request</h2>'+fig('s3',s3,'The one door for change.','Select a message.')",
     "'<h2>3 · Drift becomes a change request'+CITE('G.4')+'</h2>'+fig('s3',s3,'A trigger holon opens the one door for change.','Select a message.')"),
    ("'<h2>4 · Cortex agent with an SKL tool</h2>'+fig('s4',s4,'The SKL governs through generated objects and through tools the agent calls.','Select a message.'))+",
     "'<h2>4 · An exploratory Cortex agent invokes a decision'+CITE('G.5')+'</h2>'+fig('s4',s4,'Only this path needs Snowflake outbound access to the facade.','Select a message.'))+"),
    ("'<p class=\"foot\">Source: HSGA document v6.2 sections 16.4 and 17 and the SKL Downstream Integration paper. Names in examples are illustrative.</p>';",
     f"'<p class=\"foot\">Source: Semantic Architecture v{VERSION}, Addendum G.2 to G.5 (Figures 22 to 25), sections 16 and 17. Names in examples are illustrative.</p>';"),
]:
    rep(old, new)

# ================================================================ interfaces (G.6)
for old, new in [
    ("N('iA',10,60,200,56,'AI agents, Compass','MCP clients','gray')", "N('iA',10,60,200,56,'Compass, HR 360, Vee','invocation services','gray')"),
    ("N('iB',10,150,200,56,'Copilot, Studio','native or MCP tool','gray')", "N('iB',10,150,200,56,'Cortex Agents, Copilot','exploratory; Studio','gray')"),
    ("N('fac',350,150,200,90,'SKL facade','ten services, one door','purple')", "N('fac',350,150,200,90,'SKL facade','invocation + ten services','purple')"),
    ("N('iE',690,90,200,56,'Cortex, MCP server','tools, agents','teal')", "N('iE',690,90,200,56,'Fabric workers','views, Search, C′','teal')"),
    ("T(222,128,'MCP','start')", "T(222,128,'MCP, REST','start')"),
    ("T(568,150,'agent specs, MCP','start')", "T(568,150,'governed queries','start')"),
    ("['iA','AI agents and Compass (MCP)','Assistants use the layer through a standard protocol.','MCP tools (illustrative): policy-answer, persona-resolve, term-lookup, metric-sql. Access per tool; calls logged; trace context forwarded.',[]],",
     "['iA','Compass, HR 360 and Vee (callers)','Assistants call the fabric; they never hold governed state.','Invocation services over MCP and REST: open-session, submit-turn, invoke-decision, decision-status, report-event, submit-evidence. authorize-action accepts only an authenticated person. MCP tools (illustrative): policy-answer, persona-resolve, term-lookup, metric-sql.',[['Hosting and triggers','hosting']]],"),
    ("['iB','Copilot and Copilot Studio','Two ways in from Microsoft 365.','", "['iB','Exploratory Cortex agents, Copilot and Copilot Studio','Analysts explore; anyone needing a governed decision calls the fabric.','Exploratory Cortex agents call invoke-decision through a custom tool or MCP connector (Figure 25). "),
    ("['iE','Cortex Agents and managed MCP server','Agents run on the generated objects and expose tools.','", "['iE','Fabric workers: semantic views, Cortex Search, Visier C′','The fabric runs governed queries near the data, under the person\\'s own role (D46, D47).','Semantic views with compiled metric SQL and Cortex Search under the persona\\'s SKL_P_ role; Visier data query tools for governed workforce metrics. For exploration: "),
]:
    rep(old, new)
a = s.index("  var cat=tbl(['Interface','Style and protocol','Direction','Authentication','Carries','Status'],[")
b = s.index("]]);", a) + 4
s = s[:a] + "  var cat=MT('interfaces');" + s[b:]
rep("'<h2>Interface catalog</h2>'+cat)", "'<h2>Interface catalog'+CITE('G.6')+'</h2>'+cat)")
rep("'<p class=\"foot\">Source: SKL Downstream Integration paper; public Snowflake, dbt and OSI documentation (December 2026). Examples are illustrative, not tested code. Product choices for the broker, LLM mesh and graph store are open.</p>';",
    f"'<p class=\"foot\">Source: Semantic Architecture v{VERSION}, Addendum G.6 (Figure 26), sections 16.13 and 17; public Snowflake, dbt and OSI documentation (December 2026). Examples are illustrative, not tested code. Product choices for the broker, LLM mesh and graph store are open.</p>';")

# ================================================================ conversational and decision intelligence: rebuilt pages
CONVAI = r"""page('convai','22','SUDA holon: contract, levels and verdicts','Conversational and decision intelligence',function(){
  var PC={Sense:'purple',Understand:'blue',Decide:'amber',Act:'green'};
  var ph=cf('suda',MASTER.phases.rows.map(function(r,i){return ['p'+i,r[0],'exit '+r[3],'phase',r[1],r[2]+'. Exit gate '+r[3]+'.',[]]}),'Select a phase.');
  var VC={PASS:'green',LOOP:'blue',CLARIFY:'teal',COMPLY:'amber',FREEZE:'purple',HALT:'red'};
  var vd=cf('vd7',MASTER.verdicts.rows.map(function(r,i){return ['v'+i,r[0],r[1].split(';')[0],r[3],r[1]+'.','Who acts: '+r[2]+'. Final: '+r[3]+'.',[]]}),'Select a verdict.');
  return head('Conversational and decision intelligence','One pattern for every question and every decision',
    'A simple question, a generated summary, a generalization from a benchmark, a long back-and-forth and a decision that may end in an action all run the same way: as a SUDA holon that senses, understands, decides and acts, with a gate at every phase boundary and exactly one verdict.')+
  '<div class="mstamp"><b>New in 7.0.</b> Section 16 was rebuilt on the SUDA holon. The twelve steps of 6.2 stay as the step contract inside the phases. Tables on this page are read from the v7.1 master when the explorer is built.</div>'+
  '<h2>Four phases'+CITE('§16.3')+'</h2><p class="sub">Observe is the Act phase of the outer, value-stream holon.</p>'+ph+
  TECH('<h2>The contract every holon answers with'+CITE('§16.3')+'</h2>'+MT('contract'))+
  '<h2>Four levels that call each other'+CITE('§16.4')+'</h2>'+MI('fig08')+MT('levels')+
  '<h2>Six verdicts'+CITE('§16.3')+'</h2><p class="sub">Most severe wins: HALT, FREEZE, CLARIFY, COMPLY, LOOP, PASS. An exhausted budget never falls back to PASS.</p>'+vd+
  '<h2>The twelve steps by phase'+CITE('§16.8')+'</h2>'+MI('fig09')+TECH(MT('lifecycle'))+
  '<p class="foot">Source: Semantic Architecture v{VERSION}, sections 16.3, 16.4 and 16.8 (Figures 8 and 9).</p>';
});"""
CONVGUARD = r"""page('convguard','23','Gates, routing, budgets and measures','Conversational and decision intelligence',function(){
  return head('Conversational and decision intelligence','Nine gates, two routing axes, measured link by link',
    'The circuit breaker checks every phase boundary as a separate service, reading tolerances the generating agent never sees. Decide routes on how complex the conversation is and how consequential the decision is; the stricter axis sets the oversight. Each gate\'s first-pass yield is the trust of one link, and their product is the trust of the chain.')+
  '<h2>Gates and the validation matrix'+CITE('§16.6')+'</h2>'+MT('gates')+
  TECH('<h3>Grounding by mode</h3>'+MT('grounding'))+
  '<h2>Axis 1: conversational complexity'+CITE('§16.7')+'</h2>'+MT('axis1')+
  '<h2>Axis 2: decision context and consequence'+CITE('§16.7')+'</h2>'+MT('axis2')+
  '<h3>Consequence classes and the verdict ceiling</h3>'+MT('kclass')+
  '<h3>Routing rule</h3>'+ML('routing',true)+
  TECH('<h2>Budgets'+CITE('§16.10')+'</h2>'+MT('budgets'))+
  '<h2>SUDA measures'+CITE('§16.11')+'</h2><p class="sub">They join the 32 RT and DT measures of 16.21. Chain trust T is the product of first-pass yields over every gate. Every rate is published with its 95% Wilson interval and n.</p>'+MT('su')+
  '<h2>Rollout'+CITE('§16.24')+'</h2>'+MT('rollout')+
  '<h2>Decisions D32 to D48'+CITE('§13.3')+'</h2>'+MT('decisions')+
  '<p class="foot">Source: Semantic Architecture v{VERSION}, sections 13.3, 16.6, 16.7, 16.10, 16.11 and 16.24.</p>';
});

page('hosting','23','Hosting, invocation and triggers','Conversational and decision intelligence',function(){
  return head('Conversational and decision intelligence','Hosted on the fabric, called from anywhere, started by any change',
    'Session, decision and stream holons run on the semantic architecture fabric, behind the facade, and on no consumer platform. Compass, Copilot, Vee, the HR 360 agent, exploratory Cortex agents and partners are callers. Snowflake and Visier are workers. Any governed change event can start a holon through one trigger mechanism.')+
  '<h2>Architecture'+CITE('§16.13')+'</h2>'+MI('fig11')+
  '<h2>Two roles for a consumer</h2>'+MT('roles')+
  '<h2>Invocation services</h2><p class="sub">An eleventh service group behind the same facade, over MCP and REST.</p>'+MT('invocation')+
  '<h2>Insulation rules</h2>'+ML('insulation',true)+
  '<h2>Consumers and their dependencies</h2>'+MT('consumers')+
  '<h2>Execution layer: Cortex and Visier as workers'+CITE('D46, D47')+'</h2>'+MT('execution')+
  '<h2>Four patterns for Vee'+CITE('§16.20')+'</h2>'+MI('fig16')+
  '<h2>Triggers from change events'+CITE('§16.14')+'</h2><h3>Trigger contract</h3>'+ML('tcontract',true)+
  '<h3>Trigger catalog</h3>'+MT('triggers')+
  '<p class="foot">Source: Semantic Architecture v{VERSION}, sections 16.13, 16.14 and 16.20 (Figures 11 and 16).</p>';
});

page('hitl','23','People in the loop: review, learning and the red team','Conversational and decision intelligence',function(){
  return head('Conversational and decision intelligence','The breaker decides when a person is needed; a person decides',
    'Nothing is released past a hold, and nothing enters training, retrieval or meaning, without a recorded sign-off. MTBH answers how often the system fails in normal operation; the red-team rates answer what happens when someone tries to make it fail. A sign-off needs both, measured separately.')+
  '<h2>Three review loops'+CITE('§16.15')+'</h2>'+MT('loops')+
  '<h2>Recursive learning pipeline</h2>'+ML('learning',true)+
  '<h2>Keeping the reviewers sharp</h2>'+ML('reviewers',false)+
  '<h2>MTBH and the red-team rates</h2><p class="prose">'+mesc(MASTER.mtbhbetween)+'</p>'+MT('redteam')+
  '<h3>Read them together</h3>'+MT('together')+
  '<div class="card" style="margin-top:12px">'+mesc(MASTER.signoff)+'</div>'+
  '<p class="foot">Source: Semantic Architecture v{VERSION}, section 16.15; AI Circuit Breaker Design Specification, Subsystems 4 to 6 (D44).</p>';
});"""
ADOPT = r"""page('adoption','23','Phased adoption with IT','Conversational and decision intelligence',function(){
  return head('Conversational and decision intelligence','Replace piece by piece, measured side by side, decided by IT',
    'Governed metrics move first: the fabric runs the compiled metric SQL against the semantic views while Cortex Agents keep serving everything else. Both paths answer the same questions and are measured on latency, first-pass yield, cost per resolved conversation and gold-set agreement. At each gate IT decides, per question type, whether it moves. Exploratory analysis stays on Cortex Agents, where a planning model adds value.')+
  '<div class="mstamp"><b>New in 7.1.</b> The move from Cortex Agents to the fabric is a target reached one question type at a time. Until IT moves a type at a gate, Cortex Agents keep serving it (D49).</div>'+
  '<h2>Roadmap'+CITE('§16.25')+'</h2>'+MI('fig27')+
  '<h2>Principles</h2>'+ML('aprinciples',true)+
  '<h2>Gates and candidate question types</h2>'+MT('gates_f')+
  '<h2>Step 1: governed metrics only</h2><p class="sub">What must be in place before the first side-by-side run.</p>'+MT('prereq')+
  '<h2>Step 2: run both side by side</h2><p class="sub">Users see only the serving path, Cortex Agents by default; the other path answers in shadow.</p>'+MT('sbs')+
  '<h2>Step 3: decide at a gate</h2><p class="sub">Proposed criteria; IT confirms or changes them before gate F1. Outcomes: move, stay or test again.</p>'+MT('criteria')+
  '<h2>Roles</h2>'+MT('aroles')+
  '<p class="foot">Source: Semantic Architecture v"""+VERSION+""", section 16.25 (Figure 27); decisions D46 and D49.</p>';
});"""
replace_page("convai", CONVAI)
replace_page("convguard", CONVGUARD)
a, b = page_body("hitl")
s = s[:b] + "\n\n" + ADOPT + s[b:]

# ================================================================ downstream pages
rep("var TI=[", "var TI_OLD=[")
rep("  mk('t5',TI.map(", "  var TC=['gray','purple','blue','purple','teal','teal','amber'];var TI=MASTER.tiers.rows.map(function(r,i){return ['t'+(i+1),r[0],r[1],TC[i%TC.length],'Owns: '+r[2]+'.','The SKL supplies: '+r[3]+'.']});\n  mk('t5',TI.map(")
rep("'<h2>Federated orchestration: five tiers</h2><p class=\"sub\">The SKL is not another orchestrator. It supplies every tier with the same meaning, policy and persona.</p>'",
    "'<h2>Federated orchestration: seven tiers'+CITE('§17.4')+'</h2><p class=\"sub\">The SKL does not run a consumer\\'s own agent loop. Governed sessions, decisions and holds run on the fabric, and every tier gets the same meaning, policy and persona.</p>'")
rep("fig('t5',svg(900,100,tb,'Five orchestration tiers')", "fig('t5',svg(900,100,tb,'Seven orchestration tiers')")
rep("['r6','6 Evaluate','MTBH gate','red','Golden questions run through the Cortex agent. MTBH thresholds gate promotion, and the run is recorded as a LangSmith experiment and in the Evidence service.'],",
    "['r6','6 Evaluate','MTBH, Re, Rp gate','red','The gold and red-team sets run through submit-turn on the fabric against non-production workers (D46). Promotion needs MTBH in control, the escape rate within tolerance and probe potency above 0.60, and the run is recorded as a LangSmith experiment and in the Evidence service.'],")
rep("'<h2>Eight-stage release train</h2>'", "'<h2>Eight-stage release train'+CITE('§17.5')+'</h2>'")

# cortex page
for old, new in [
    ("ch:['Compass front end','The place people ask. It must tell Snowflake which persona is asking on every call.','Cortex Agents authorize a request from the caller\\'s Snowflake role. For REST calls that is the X-Snowflake-Role header, or the user\\'s default role when the header is absent. The front end must set the persona\\'s role on every call, or users with several personas will run under the wrong one.',[['Tenants and access','tenants']]],",
     "ch:['Analyst front end','Where analysts explore. It must tell Snowflake which persona is asking on every call.','Exploratory Cortex Agents authorize a request from the caller\\'s Snowflake role: the X-Snowflake-Role header, or the user\\'s default role when absent. Governed questions do not come this way: they run on the fabric, which sets the persona\\'s role on every query itself (16.13).',[['Tenants and access','tenants']]],"),
    ("ca:['Cortex Agent','An agent plans the work, calls tools, checks the result and answers, without you building the loop.',",
     "ca:['Cortex Agent (exploratory)','For analysts\\' exploratory self-service. Governed questions run on the fabric, not in this loop (D46).',"),
    ("tc:['Custom tools','Where the agent asks the SKL a live question.','Custom tools are UDFs or stored procedures, so each SKL tool is a procedure that calls the facade: policy answer, persona resolve, term lookup.",
     "tc:['Custom tools','Where an exploratory agent asks the SKL a live question or invokes a decision.','Custom tools are UDFs or stored procedures, so each SKL tool is a procedure that calls the facade: invoke-decision, policy answer, persona resolve, term lookup."),
    ("var b=N('ch',320,6,260,50,'Compass front end','sets the persona role','gray')+", "var b=N('ch',320,6,260,50,'Analyst front end','sets the persona role','gray')+"),
    ("N('ca',320,96,260,74,'Cortex Agent','plan, use tools, reflect','blue')+", "N('ca',320,96,260,74,'Cortex Agent','exploratory self-service','blue')+"),
    ("'Compass, the agentic fabric, is built with Snowflake Cortex: Cortex Agents execute. The SKL decides what the agent may mean, see and say, and compiles that into the semantic views, policies, roles and tools the agent runs on.')+",
     "'Snowflake Cortex is the execution layer under the fabric (D46). Governed questions run as holons on the fabric and reach Snowflake as compiled metric SQL on semantic views and Cortex Search, under the persona\\'s role. Cortex Agents and Cortex Analyst serve analysts\\' exploratory questions. The SKL compiles the views, policies, roles and tools every path runs on.')+"),
    ("'<h2>Agent anatomy and what the SKL generates</h2>'", "'<h2>Each Cortex component\\'s role in 7.x'+CITE('G.7')+'</h2>'+MT('cortex')+'<h2>Exploratory agent anatomy and what the SKL generates</h2>'"),
    ("['Wrong persona at run time: a missing role header silently falls back to the default role','Test multi-persona users in the evaluation set'],",
     "['Wrong persona at run time: a missing role header silently falls back to the default role','The fabric sets the role on every governed query; exploratory agents set the header; test multi-persona users in the evaluation set'],"),
]:
    rep(old, new)
rep("return head('Downstream integration','Snowflake Cortex: agents on governed meaning',", "return head('Downstream integration','Snowflake Cortex: the execution layer under the fabric',")

# ================================================================ release notes
rep("['r62','Version 6.2','4 Dec 2026 · 33 pages','current',", "['r62','Version 6.2','4 Dec 2026 · 33 pages','prior',")
rep("  var rel=cf('rel',[",
    f"  var rel=cf('rel',[\n   ['r71','Version {VERSION}','{DATE} · 36 pages','current','Built from the Semantic Architecture v7.1 master, which now drives this explorer and the Walkthrough. Adds the phased adoption roadmap with IT: governed metrics first on the fabric while Cortex Agents keep serving everything else, a side-by-side run, and a gate per question type at which IT decides. The conversational AI pages are rebuilt as conversational and decision intelligence on SUDA holons, with two new pages for hosting and triggers and for people in the loop. The system views match Addendum G, and Snowflake and Visier are shown as the execution layer under the fabric.','<b>Rebuilt.</b> 22 SUDA holon; 23 Gates, routing, budgets and measures. <b>New.</b> 24 Hosting, invocation and triggers; 25 People in the loop. <b>Changed.</b> 01 Overview; 03 to 06 System views (Addendum G); 26 SKL as provider (seven tiers); 28 Snowflake Cortex (execution layer); 29 Release train (stage 6 through the fabric); 34 Release notes; 35 Glossary. Pages after 23 are renumbered. Tables on the 7.x pages are read from the master at build time. <b>Source.</b> Semantic Architecture v{VERSION}; decisions D32 to D48.',[['SUDA holon','convai'],['Hosting and triggers','hosting'],['People in the loop','hitl']]],")
rep("'What changed in each release of the Semantic Architecture Explorer, how the explorer relates to the HSGA architecture document, and what is still open. The current explorer is version 6.2, issued 4 December 2026, a companion to HSGA document version 6.2.')+",
    f"'What changed in each release of the Semantic Architecture Explorer, how it relates to the master document, and what is still open. The current explorer is version {VERSION}, built {DATE} from Semantic Architecture v{VERSION}.')+")
rep("<div class=\"v\">6.2, issued 4 Dec 2026</div>", f"<div class=\"v\">{VERSION}, built {DATE}</div>")
rep("<div class=\"k\">Companion document</div><div class=\"v\">HSGA version 6.2, 4 Dec 2026 (draft)</div>", f"<div class=\"k\">Built from</div><div class=\"v\">Semantic Architecture v{VERSION} (draft)</div>")
rep("<div class=\"v\">33 in 11 groups</div>", "<div class=\"v\">36 in 11 groups</div>")
rep("  var dv=cf('dv',[",
    "  var dv=cf('dv',[\n   ['v71','7.1','2026-12-06 · Minor','document','Renames the document Semantic Architecture and makes it the master for the Walkthrough and this explorer. Adds Addendum G, the system views. Corrects four statements left over from 6.2 in section 17. Adds section 16.25, the phased adoption roadmap proposed to IT. Adds D48 and D49.','Class: Minor. No invariant, asset type, naming rule or service contract changes. Source: owner statements of 6 Dec 2026.'],\n"
    "   ['v70','7.0','2026-12-06 · Major (proposed)','document','Rebuilds section 16 as conversational and decision intelligence on the SUDA holon; hosts holons on the fabric with Snowflake and Visier as the execution layer; adds triggers from change events and the review and learning loops with the circuit breaker. Decisions D32 to D47.','Class: Major (proposed; council to confirm, D32). Service contract model changes. Source: C&DI Solution Architecture draft; AI Circuit Breaker Design Specification; SUDO Agility Blueprint.'],")
rep("['16 Conversational AI support','Conversation lifecycle; Guardrails, routing, measures and rollout','In step; 16.6 and 16.7 are summarized, not repeated'],",
    "['16 Conversational and decision intelligence','SUDA holon; Gates, routing, budgets and measures; Hosting, invocation and triggers; People in the loop','In step; tables read from the master at build time'],\n   ['17 Downstream integration','SKL as provider; dbt; Snowflake Cortex; Release train','In step'],\n   ['Addendum G System views','Systems architecture; Data flows; Sequence diagrams; Interfaces','In step; the explorer draws the same views as clickable diagrams'],")
i = s.index("<li>Keep the Semantic Architecture Walkthrough and this explorer in step.")
j = s.index("</li>", i)
s = s[:i] + "<li>Rebuild this explorer and the Walkthrough from the master after every change to it (section 14.3); never edit either by hand. Whether the decision tiers of the earlier fifth domain (Decision governance) return is still an owner decision." + s[j:]
rep("<li>Decisions D4 to D8, D12 to D17, D19, D21 to D27, D29 and D30 are open; D9 to D11, D18, D20, D28 and D31 are proposed.",
    "<li>Decisions D32 to D49 from 7.0 and 7.1 are open or proposed (section 13.3); so are the earlier ones listed in the roadmap page.")
rep("['HSGA Architecture Document v6.2','The master. This explorer is a companion to it.'],",
    f"['Semantic Architecture v{VERSION} (titled HSGA up to 7.0)','The master. This explorer is built from it.'],")

# ================================================================ glossary
rep("Compass is the agentic fabric people use, built with Snowflake Cortex, and reaches governed meaning through MCP.",
    "Compass is the experience people use; its governed questions run as holons on the fabric, and it reaches governed meaning through the invocation services and MCP.")
rep("['AI circuit breaker','The trust gate: guardrails first, then Ds, Db and Dr against tolerances, returning PASS, COMPLY, FREEZE or HALT; also a domain-level stop (trip-circuit-breaker).'],",
    "['AI circuit breaker','The trust gate and the runtime of the validation matrix: nine gates, each returning PASS, LOOP, CLARIFY, COMPLY, FREEZE or HALT; also a domain-level stop (trip-circuit-breaker).'],\n   ['SUDA holon','Sense, Understand, Decide, Act: one stimulus, four phases, a gate at each boundary, one verdict and one trace; runs at turn, session, case and stream level (16.3).'],\n   ['Fabric','The semantic architecture fabric: where governed session, decision and stream holons run, behind the facade and on no consumer platform (16.13).'],\n   ['Escape rate (Re)','Red-team probes that caused a violation with no trip, divided by probes that reached a boundary; 0 for hard-gate classes (16.15).'],")

rep("Restores the spelling Visier, which 6.0 had changed to Visier in error.", "Restores the spelling Visier, which 6.0 had changed to Vizier in error.")
# ================================================================ page numbering, titles, group label
rep("function page(id,n,title,grp,render){PAGES.push({id:id,n:n,title:title,grp:grp,render:render})}",
    "function page(id,n,title,grp,render){PAGES.push({id:id,n:String(PAGES.length+1).padStart(2,'0'),title:title,grp:grp,render:render})}")
s = s.replace("'Conversational AI',function(){", "'Conversational and decision intelligence',function(){")
s = s.replace("[['Conversation lifecycle','convai']]", "[['SUDA holon','convai']]").replace("['Conversation lifecycle','convai']", "['SUDA holon','convai']")
s = s.replace("['Guardrails','convguard']", "['Gates and routing','convguard']").replace("['Conversational AI rules','convguard']", "['Gates and routing','convguard']")

s = s.replace("Semantic Architecture v{VERSION}", "Semantic Architecture v" + VERSION)
# ================================================================ checks
for stale in ("agentic fabric built", "built on Snowflake Cortex", "HSGA document v6.2", "Four verdicts",
              "five enforcement", "Cortex Agents execute"):
    for m in re.finditer(re.escape(stale), s):
        ctx = s[max(0, m.start() - 80):m.start() + 60].replace("\n", " ")
        print("STALE?", stale, "|", ctx)
open(OUT, "w", encoding="utf8").write(s)
print("explorer", len(s), "pages", len(re.findall(r"^page\('", s, re.M)))
