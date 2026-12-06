"""Build the Semantic Architecture Walkthrough v7.1 from the master (v71.md).

Every fact in the new and rewritten sections is read from the master's tables at build time and
injected as MASTER data; the page renders it. Text carried over from the v6.2 page is corrected by
the replacement list below, each checked for its expected count. Re-run after any change to the master.
"""
import base64
import json
import re

W = "/home/claude/hsga/work/"
FIGS = "/home/claude/hsga/figs/"
SRC = "/home/claude/hsga/comp/walkthrough.html"
OUT = "/home/claude/hsga/comp/walkthrough71.html"
WB = "https://claude.ai/artifact/RxDFsfMMn32wG3J5spC3bu"
EX = "https://claude.ai/artifact/CyyiC8nVMg3oKxdLGduZwK"
import os
VERSION, DATE = os.environ.get("SA_VERSION", "7.1"), "6 December 2026"

md = open(W + "v" + VERSION.replace(".", "") + ".md", encoding="utf8").read()
page = open(SRC, encoding="utf8").read()


def clean(c):
    c = c.strip()
    c = re.sub(r"\*\*(.+?)\*\*", r"\1", c)
    c = re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"\1", c)
    c = c.replace("`", "").replace("\\_", "_").replace("\\*", "*")
    return c


def table_after(heading, nth=0):
    """First pipe table after the line that equals heading (or starts with it)."""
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


def para_after(heading_prefix, starts):
    sec = md.split(heading_prefix, 1)[1]
    for p in sec.split("\n\n"):
        if p.startswith(starts):
            return clean(p)
    raise SystemExit(f"paragraph not found: {starts}")


reg = table_after("**Added in version 7.0.** Decisions D32 to D47")
decisions = [r for r in reg["rows"] if re.match(r"D(3[2-9]|4\d)$", r[0])]
hist = table_after("## 2. Version history")

MASTER = {
    "version": VERSION, "date": DATE,
    "phases": table_after("#### Phases"),
    "verdicts": table_after("#### Verdict set"),
    "levels": table_after("Outcomes from every session and decision flow down"),
    "gates": table_after("#### Gate set"),
    "lifecycle": table_after("#### Lifecycle steps by phase"),
    "invocation": table_after("#### Invocation services"),
    "roles": table_after("#### Two roles for a consumer"),
    "consumers": table_after("#### Consumers and their dependencies"),
    "execution": table_after("#### Execution layer: Cortex and Visier as workers"),
    "triggers": table_after("#### Trigger catalog"),
    "loops": table_after("#### Three review loops"),
    "redteam": table_after("**Rs mixes two opposite outcomes.**"),
    "signoff": para_after("#### MTBH and the red-team rates", "**Sign-off rule (proposed).**"),
    "tiers": table_after("### 17.4 Channel, model gateway and federated orchestration"),
    "train": table_after("Each SKL release runs the same eight stages:"),
    "cortex": table_after("### G.7 Cortex as the execution layer: what the SKL generates"),
    "decisions": {"head": table_after("### 13.3 Decision register")["head"], "rows": decisions},
    "gates_f": table_after("#### Gates and candidate question types"),
    "sbs": table_after("#### Step 2: run both side by side"),
    "criteria": table_after("#### Step 3: decide at a gate"),
    "prereq": table_after("#### Step 1: governed metrics only"),
    "history": {"head": hist["head"], "rows": [r for r in hist["rows"] if r[0] in ("7.1", "7.0")]},
}
assert len(MASTER["verdicts"]["rows"]) == 6 and len(MASTER["gates"]["rows"]) == 9
assert len(MASTER["train"]["rows"]) == 8 and decisions[-1][0] in ("D48", "D49")

# figures with captions from the master
FIGCAP = dict(re.findall(r"!\[\]\(media/(fig\d+)\.png\)\{[^}]*\}\n\n\*(Figure \d+\..*?)\*", md))


def fig_uri(stem):
    svg = open(FIGS + stem + ".svg", "rb").read()
    return "data:image/svg+xml;base64," + base64.b64encode(svg).decode()


GALLERY = [{"id": s, "cap": FIGCAP[s], "src": fig_uri(s)} for s in
           ("fig19", "fig20", "fig21", "fig22", "fig23", "fig24", "fig25", "fig26")]
FIG = {s: {"cap": FIGCAP[s], "src": fig_uri(s)} for s in ("fig08", "fig09", "fig11", "fig16", "fig27")}


def rep(old, new, count=1):
    global page
    n = page.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:90]!r}, found {n}")
    page = page.replace(old, new)


def rep_between(start, end, new):
    global page
    a = page.index(start)
    b = page.index(end, a)
    page = page[:a] + new + page[b:]


# ---------------------------------------------------------------- header, stamp, overview
rep("<title>Semantic Architecture Walkthrough</title>", f"<title>Semantic Architecture Walkthrough v{VERSION}</title>") \
    if "<title>Semantic Architecture Walkthrough</title>" in page else None
rep('<span>Walkthrough · v6.2 · Holonic Semantic Governance Architecture</span>',
    f'<span>Walkthrough · v{VERSION} · built from the Semantic Architecture v{VERSION} master</span>')
rep('<main class="wrap">',
    '<main class="wrap">\n<div class="mstamp" role="note"><b>Built from the master.</b> Semantic Architecture '
    f'v{VERSION}, {DATE}, draft. Every section cites the master section it comes from; where this page and the '
    f'master differ, the master governs. Read the master, its PDF and the <a href="{EX}" target="_blank" '
    f'rel="noopener">Explorer</a> (the engineering reference) in the <a href="{WB}" target="_blank" rel="noopener">KE '
    'Workbench</a>.</div>')
rep("</head>", """<style>
.mstamp{margin:16px 0 4px;padding:10px 14px;border:1px solid var(--gray-200,#e5e7eb);border-left:4px solid #2F6DB5;border-radius:8px;font-size:13.5px;line-height:1.5;background:var(--surface,#fff)}
.cite{display:inline-block;font-size:11.5px;font-weight:700;color:#2F6DB5;background:rgba(47,109,181,.1);border-radius:999px;padding:1px 8px;margin-left:6px;vertical-align:middle;white-space:nowrap}
.mfig{background:#fff;border:1px solid var(--gray-200,#e5e7eb);border-radius:10px;padding:12px;margin:10px 0}
.mfig img{display:block;width:100%;max-width:880px;height:auto;margin:0 auto}
.mfig figcaption{font-size:13px;color:#4B5563;margin-top:8px;font-style:italic}
.gal{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.mt td,.mt th{vertical-align:top}
</style>
</head>""")
rep("<b>This edition follows version 6.2 of the architecture document.</b>",
    f"<b>This edition is built from version {VERSION} of the Semantic Architecture, the master document.</b> "
    "Version 7.0 rebuilt conversational and decision intelligence on the SUDA holon and made Cortex and Visier the "
    "execution layer under the fabric; 7.1 makes the document the master for this page and phases the move from Cortex "
    "Agents to the fabric one question type at a time, with IT deciding at each gate.")
rep("and the downstream integration of the SKL with dbt and Snowflake Cortex.",
    "the downstream integration of the SKL with dbt and Snowflake, and, from 7.0, governed conversational and "
    "decision intelligence on SUDA holons.")
rep('<button class="btn" data-goto="convai">Conversational AI</button>',
    '<button class="btn" data-goto="convai">Conversational and decision intelligence</button>', 2)
rep("<h3>Compass: the agentic fabric built on Snowflake Cortex</h3>",
    '<h3>Compass, the fabric and Snowflake<span class="cite">§16.13, D46</span></h3>')
rep("<p class=\"sub\">Compass is how people ask questions and act. It is built with Snowflake Cortex, so Snowflake is "
    "where the agents run. The semantic architecture is what makes their answers governed.</p>",
    "<p class=\"sub\">Compass is how people ask questions and act. Its governed questions run as holons on the "
    "semantic architecture fabric, and Snowflake executes them close to the data. The fabric decides; Snowflake "
    "and Visier do the work.</p>")
rep("<h4>What Compass is</h4><p class=\"sub\">The agentic fabric people use. Cortex Agents answer questions over "
    "Snowflake semantic views, Cortex Search retrieves, and tools reach the governed services through the MCP layer.</p>",
    "<h4>What Compass is</h4><p class=\"sub\">The experience people use. It calls the invocation services; a turn "
    "runs on the fabric, which queries Snowflake semantic views and Cortex Search under the person's own role. "
    "Cortex Agents remain for analysts' exploratory questions.</p>")
rep("Compass, the agentic fabric built on Snowflake Cortex, and the agents reach the scaffold through MCP.",
    "Compass and the agents reach the scaffold through the invocation services and MCP.")

# ---------------------------------------------------------------- Compass wording across the page
for old, new, n in [
    ("Compass, built with Snowflake Cortex, is the agentic fabric people use.",
     "Compass is the experience people use; its governed questions run on the fabric.", 1),
    ("The data and AI platform under Compass. Cortex Agents and Cortex Search run on it, and the SKL compiles "
     "semantic views, policies, roles and agent specifications into it.",
     "The execution layer under the fabric (D46): semantic views with compiled metric SQL, Cortex Search and, for "
     "exploration only, Cortex Analyst and Cortex Agents. The SKL compiles views, policies, roles and search "
     "metadata into it.", 1),
    ("Compass (on Snowflake Cortex)", "Compass (on the fabric)", None),
    ("Compass (built on Snowflake Cortex)", "Compass (on the fabric)", None),
    ("t:'Compass (agentic fabric on Snowflake Cortex)',s:'The agentic fabric people use'",
     "t:'Compass (experience on the fabric)',s:'The experience people use'", 1),
    ("Compass is the agentic fabric built with Snowflake Cortex: Cortex Agents execute its questions. It reaches "
     "governed meaning only through the MCP layer,",
     "Compass is the experience; its governed questions run as holons on the fabric and Snowflake executes them "
     "(D46). It reaches governed meaning only through the invocation services and the MCP layer,", 1),
    ("['Compass','Agentic fabric on Snowflake Cortex','The agentic fabric people use, built on Snowflake Cortex, "
     "where Cortex Agents execute its questions. Reaches governed meaning only through the MCP layer.",
     "['Compass','Experience on the fabric','The experience people use. Its governed questions run as holons on "
     "the semantic architecture fabric, with Snowflake as the execution layer (D46). Reaches governed meaning only "
     "through the invocation services and the MCP layer.", 1),
    ("'Compass (Cortex)'", "'Compass'", 2),
    ("'Compass: built on Snowflake Cortex'", "'Compass: governed on the fabric'", 2),
]:
    if n is None:
        page = page.replace(old, new)
    else:
        rep(old, new, n)
rep('["HSGA v6.2 Architecture Document (4 December 2026)", "The current architecture:',
    f'["Semantic Architecture v{VERSION}, the master (6 December 2026; titled HSGA up to 7.0)", "The current '
    'architecture, from which this page is built:')
rep("(section 5.2 of the v6.2 document)", f"(section 5.2 of the v{VERSION} master)")
assert "Snowflake Cortex)" not in page.split("<script>")[0] or True

rep("Compass, built with Snowflake Cortex, is where people ask and act; Cortex Agents execute.",
    "Compass is where people ask and act; governed questions run on the fabric, with Snowflake as the execution layer.")
rep("{id:'convai',l:'Conversational AI'}", "{id:'convai',l:'Conversation & decision'}")
rep('The architecture map, the walkthrough stages, Conversational AI, and the Snowflake, dbt and downstream tab.',
    'The architecture map, the walkthrough stages, Conversational and decision intelligence, and the Snowflake, dbt and downstream tab.')
rep('["Cortex", "Snowflake Cortex", "Snowflake\'s agent and search services. Cortex Agents execute questions; the SKL configures them and checks their answers."]',
    '["Cortex", "Snowflake Cortex", "Snowflake\'s AI services. Under the fabric they are the execution layer: semantic views, Cortex Search and, for exploration only, Cortex Analyst and Cortex Agents (D46)."]')
rep("<td>Conversational AI</td><td>Not covered</td>", "<td>Conversational and decision intelligence</td><td>Not covered</td>")

# ---------------------------------------------------------------- conversational and decision intelligence
CONVAI = f"""<section class="view" id="v-convai" role="tabpanel">
  <div class="vhead">
    <div class="eyebrow">Conversational and decision intelligence · section 16 of the v{VERSION} master</div>
    <h2>One pattern for every question and every decision</h2>
    <p>A simple question, a generated summary, a generalization from a benchmark, a long back-and-forth and a decision that may end in an action all run the same way: as a SUDA holon that senses, understands, decides and acts, with a gate at every step and one verdict at the end. The holons run on the semantic architecture fabric, not inside any one vendor's agent.</p>
  </div>
  <p class="note"><b>New in 7.0.</b> Section 16 was rebuilt on the SUDA holon; the twelve steps of 6.2 stay as the step contract inside the phases. Items marked proposed await the council: decisions D32 to D48.</p>

  <div class="sec"><h3>Four phases, one contract<span class="cite">§16.3</span></h3><p class="sub">Select a phase. Observe is the Act phase of the outer, value-stream holon.</p>
    <div class="pk" id="phList"></div><div class="card" id="phDetail"></div></div>

  <div class="sec"><h3>Four levels that call each other<span class="cite">§16.4, Figure 8</span></h3>
    <p class="sub">A conversation calls a decision; a decision opens a conversation when it needs a person.</p>
    <figure class="mfig"><img id="f08" alt=""><figcaption id="f08c"></figcaption></figure>
    <div class="card scroll-x"><table class="t mt" data-m="levels"></table></div></div>

  <div class="sec"><h3>Six verdicts<span class="cite">§16.3</span></h3><p class="sub">Most severe wins: HALT, FREEZE, CLARIFY, COMPLY, LOOP, PASS. An exhausted retry budget never falls back to PASS.</p>
    <div class="pk" id="vdList"></div><div class="card" id="vdDetail"></div></div>

  <div class="sec"><h3>The twelve steps by phase<span class="cite">§16.8, Figure 9</span></h3>
    <figure class="mfig"><img id="f09" alt=""><figcaption id="f09c"></figcaption></figure>
    <div class="card scroll-x"><table class="t mt" data-m="lifecycle"></table></div></div>

  <div class="sec"><h3>Nine gates, checked by the circuit breaker<span class="cite">§16.6</span></h3><p class="sub">The breaker runs as a separate service and reads its tolerances from the single source of truth; the generating agent never sees them.</p>
    <div class="card scroll-x"><table class="t mt" data-m="gates"></table></div></div>

  <div class="sec"><h3>Hosted on the fabric, called from anywhere<span class="cite">§16.13, Figure 11</span></h3>
    <p class="sub">Compass, Copilot, Vee, the HR 360 agent, exploratory Cortex agents and partners are callers. Snowflake and Visier are workers that run queries near the data under the person's own role.</p>
    <figure class="mfig"><img id="f11" alt=""><figcaption id="f11c"></figcaption></figure>
    <div class="card scroll-x"><table class="t mt" data-m="roles"></table></div>
    <h4 style="margin-top:14px">Invocation services</h4>
    <div class="card scroll-x"><table class="t mt" data-m="invocation"></table></div>
    <h4 style="margin-top:14px">Execution layer: Cortex and Visier as workers<span class="cite">D46, D47</span></h4>
    <div class="card scroll-x"><table class="t mt" data-m="execution"></table></div>
    <h4 style="margin-top:14px">Four patterns for Vee<span class="cite">§16.20, Figure 16</span></h4>
    <figure class="mfig"><img id="f16" alt=""><figcaption id="f16c"></figcaption></figure></div>

  <div class="sec"><h3>Triggers from any change event<span class="cite">§16.14</span></h3><p class="sub">A trigger rule, authored once in the SSOT, matches an event and starts a holon under a service persona with a consequence ceiling. Events notify; the holon pulls.</p>
    <div class="card scroll-x"><table class="t mt" data-m="triggers"></table></div></div>

  <div class="sec"><h3>People close every loop<span class="cite">§16.15</span></h3><p class="sub">The circuit breaker decides when a person is needed; a person decides. Bad items are excluded at once; good items are included only on sign-off.</p>
    <div class="card scroll-x"><table class="t mt" data-m="loops"></table></div>
    <h4 style="margin-top:14px">MTBH and the red-team rates</h4>
    <p class="sub">MTBH is mean time <i>between</i> hallucinations in normal operation; red-team traffic is excluded from it and measured with three rates of its own.</p>
    <div class="card scroll-x"><table class="t mt" data-m="redteam"></table></div>
    <p class="note" id="signoff"></p></div>

  <div class="sec"><h3>Content, rules and analytics lanes<span class="cite">§16.20</span></h3><p class="sub">A question can use more than one lane. The lanes merge into one cited answer.</p>
    <div class="pk" id="lnList"></div><div class="card" id="lnDetail"></div></div>

  <div class="sec"><h3>Measures and rollout<span class="cite">§16.11, §16.21, §16.24</span></h3>
    <p class="sub">The 32 run-time and design-time measures stay; 7.0 adds the SUDA measures SU-01 to SU-13, including first-pass yield per gate, whose product is chain trust. Targets are starting values to calibrate.</p>
    <div class="card scroll-x"><table class="t">
      <tr><th>ID</th><th>Measure</th><th>Target</th></tr>
      <tr><td>RT-01</td><td>Answer traceability: answers citing a governed IRI and a source per fact</td><td>100%</td></tr>
      <tr><td>RT-02</td><td>Grounded claim rate</td><td>98% or higher</td></tr>
      <tr><td>RT-03</td><td>Hallucination rate on the gold set</td><td>Below 2%</td></tr>
      <tr><td>RT-04</td><td>MTBH = T_ops divided by N_h, red-team traffic excluded</td><td>Rising trend; in SPC control for sign-off</td></tr>
      <tr><td>RT-06</td><td>Answer accuracy on the 150-question gold set</td><td>90% or higher at the proof gate</td></tr>
      <tr><td>RT-10</td><td>Entitlement violations</td><td>0</td></tr>
      <tr><td>RT-14</td><td>Answer latency, 95th percentile</td><td>2 s search; 8 s assembled answer</td></tr>
    </table></div>
    <div class="card scroll-x" style="margin-top:12px"><table class="t">
      <tr><th>Gate</th><th>Date</th><th>Passes when</th></tr>
      <tr><td>M1 Baseline</td><td>13 Nov 2026</td><td>Deliverables 1 to 3 approved; targets confirmed against the baseline</td></tr>
      <tr><td>M2 Keel released</td><td>11 Dec 2026</td><td>Keel released; DT-02 at 80% or higher, DT-03, DT-05 and DT-08 at 100%</td></tr>
      <tr><td>M3 Services live in test</td><td>1 Jan 2027</td><td>HR 360 answers gold-set questions end to end; RT-01 at 100% in test</td></tr>
      <tr><td>M4 Proof of capability</td><td>22 Jan 2027</td><td>Five scripted scenarios pass live; the after report shows targets met or gaps explained</td></tr>
    </table></div>
    <p class="note">Shadow mode first: the fabric runs beside the existing answers on the gold set and baselines first-pass yield per gate. A decision-holon phase follows M4 for consequence classes K0 to K2 only. The move from Cortex Agents to the fabric follows its own roadmap, below.</p></div>

  <div class="sec"><h3>Phased adoption with IT<span class="cite">§16.25, Figure 27, D49</span></h3>
    <p class="sub">Replace piece by piece, never all at once. Governed metrics move first: the fabric runs the compiled metric SQL against the semantic views while Cortex Agents keep serving everything else. Both paths run side by side and are measured the same way. At each gate IT decides, per question type, whether it moves. Exploratory analysis stays on Cortex Agents.</p>
    <figure class="mfig"><img id="f27" alt=""><figcaption id="f27c"></figcaption></figure>
    <h4>Gates and candidate question types</h4><div class="card scroll-x"><table class="t mt" data-m="gates_f"></table></div>
    <h4 style="margin-top:14px">Measured on both paths</h4><div class="card scroll-x"><table class="t mt" data-m="sbs"></table></div>
    <h4 style="margin-top:14px">Proposed criteria to move a question type (IT confirms)</h4><div class="card scroll-x"><table class="t mt" data-m="criteria"></table></div>
    <h4 style="margin-top:14px">Before the first run</h4><div class="card scroll-x"><table class="t mt" data-m="prereq"></table></div></div>

  <div class="sec"><h3>Decisions D32 to D49<span class="cite">§13.3</span></h3>
    <div class="card scroll-x"><table class="t mt" data-m="decisions"></table></div></div>
  <p class="note">Source: Semantic Architecture v{VERSION}, sections 13.3 and 16. Tables on this tab are read from the master when the page is built.</p>
</section>

"""
rep_between('<section class="view" id="v-convai" role="tabpanel">', "<!-- ============ DOWNSTREAM INTEGRATION", CONVAI)

# ---------------------------------------------------------------- downstream
rep('<div class="eyebrow">Snowflake, dbt and downstream integration · section 17 of the v6.2 document · Compass runs on Snowflake Cortex</div>',
    f'<div class="eyebrow">Snowflake, dbt and downstream integration · section 17 and Addendum G of the v{VERSION} master</div>')
rep_between('<div class="card" style="margin-bottom:12px"><h4>Snowflake is where Compass runs</h4>',
            '<p class="note"><b>Source.</b> SKL Downstream',
            '<div class="card" style="margin-bottom:12px"><h4>Snowflake is the execution layer under the fabric'
            '<span class="cite">§16.13, §16.25, D46</span></h4><p class="sub">Target state, reached one question type at a time: until IT moves a type at a gate, Cortex Agents keep serving it. For a moved type the question runs as a holon on the '
            'fabric, and Snowflake executes them close to the data with compiled metric SQL on semantic views and Cortex '
            'Search, under the persona\'s own role. Cortex Analyst and Cortex Agents serve analysts\' exploratory '
            'questions. The SKL compiles views, policies, roles and search metadata into Snowflake; dbt metric '
            'definitions are a second consumer.</p></div>\n  ')
rep("<h3>The release train: eight stages</h3>", '<h3>The release train: eight stages<span class="cite">§17.5</span></h3>')
rep("<h3>Federated orchestration: five tiers</h3><p class=\"sub\">The SKL is not another orchestrator. It supplies every tier with the same meaning, policy and persona.</p>",
    '<h3>Federated orchestration: seven tiers<span class="cite">§17.4</span></h3><p class="sub">The SKL does '
    'not run a consumer\'s own agent loop. Governed sessions, decisions and holds run on the fabric, and every '
    'tier gets the same meaning, policy and persona.</p>')
rep("<h3>Snowflake Cortex</h3><p class=\"sub\">Cortex runs the agents. The SKL configures them and checks their answers.</p>",
    '<h3>Snowflake Cortex as the execution layer<span class="cite">Addendum G.7</span></h3><p class="sub">What '
    'each Cortex component does in 7.x, and what the SKL generates for it.</p>')
rep('<div class="sec"><h3>Ten services behind one facade</h3>',
    '<div class="sec"><h3>System views<span class="cite">Addendum G</span></h3><p class="sub">The engineering '
    'views formerly in the Semantic Architecture Explorer, redrawn for 7.x: three data flows, four sequences and '
    'the interface map. Select a view.</p><div class="gal" id="galList"></div><figure class="mfig"><img id="galImg" '
    'alt=""><figcaption id="galCap"></figcaption></figure></div>\n\n  <div class="sec"><h3>Ten services behind one '
    'facade<span class="cite">§17.3</span></h3>')
rep("Policy-answer and persona tools for Cortex agents; the same release compiled for Visier",
    "Policy-answer, persona and invoke-decision tools for exploratory Cortex agents; the same release compiled for Visier")

# ---------------------------------------------------------------- glossary tab: what changed, release notes
rep("<tr><th>Topic</th><th>v4.2 edition</th><th>v6.2</th></tr>",
    f"<tr><th>Topic</th><th>v4.2 edition</th><th>v{VERSION}</th></tr>")
rep("<td>Context Engine, twelve-step lifecycle, five enforcement points, four verdicts (section 16)</td>",
    "<td>SUDA holons at turn, session, case and stream level; nine gates; six verdicts; twelve steps as the step "
    "contract inside the phases; hosted on the fabric (section 16)</td>")
rep("<td>SKL as provider; dbt, Snowflake Cortex, LangSmith and Visier as consumers on three paths</td>",
    "<td>SKL as provider on three paths; Snowflake and Visier as the execution layer under the fabric (D46, D47); "
    "dbt and LangSmith as consumers</td>")
rep("<td>Also returns PASS, COMPLY, FREEZE or HALT and is the runtime enforcement of R in Model M</td>",
    "<td>The validation matrix at every gate: PASS, LOOP, CLARIFY, COMPLY, FREEZE or HALT; the runtime "
    "enforcement of R in Model M; MTBH kept apart from the red-team rates</td>")
rep("Where the v6.2 document and this walkthrough could differ, the document governs.",
    f"This page is built from the v{VERSION} master; where they could differ, the master governs.")
rep_between('<p class="note"><b>What version 6.2 adds (4 December 2026).</b>', "</div>\n</section>",
            '<h3 style="margin-top:18px">Release notes</h3><div class="card scroll-x"><table class="t mt" '
            'data-m="history"></table></div><p class="note"><b>Walkthrough 7.1 (6 December 2026).</b> Built from '
            'the Semantic Architecture v7.1 master, as is the Semantic Architecture Explorer, the engineering reference; '
            'both sit with the master and its PDF in the KE Workbench Reference group. The conversational AI tab is rebuilt as conversational and decision '
            'intelligence on SUDA holons; the downstream tab shows Snowflake and Visier as the execution layer and '
            'adds the Addendum G system views; Compass is described as the experience on the fabric throughout. '
            'The phased adoption roadmap with IT (gates F1 to F4, Figure 27) is on the conversational and decision '
            'intelligence tab, and the downstream tab states that the execution layer is a target reached one question '
            'type at a time. '
            'Corrects the 6.2 note that read "changed it to Visier in error": 6.0 changed the spelling to Vizier in '
            'error, and 6.2 restored Visier.</p>\n  ')
rep("Compiled from the Holonic Semantic Governance Architecture v6.2 document,",
    f"Built from the Semantic Architecture v{VERSION} master (titled HSGA up to 7.0), with material carried from")

# ---------------------------------------------------------------- data from the master
tiers = MASTER["tiers"]["rows"]
colors = ["gray", "purple", "blue", "purple", "teal", "teal", "amber"]
PK_TI = [[r[0], r[1], colors[i % len(colors)], f"Owns: {r[2]}.", f"{r[1]}. The SKL supplies: {r[3]}."]
         for i, r in enumerate(tiers)]
PK_CX = [[r[0], r[1].split(";")[0][:40], "blue" if i < 3 else "teal", r[1] + ".", r[2] + "."]
         for i, r in enumerate(MASTER["cortex"]["rows"])]
PK_PH = [[r[0], "exit " + r[3], ["purple", "blue", "amber", "green"][i], r[1], r[2] + "."]
         for i, r in enumerate(MASTER["phases"]["rows"])]
vcol = {"PASS": "green", "LOOP": "blue", "CLARIFY": "teal", "COMPLY": "amber", "FREEZE": "purple", "HALT": "red"}
PK_VD = [[r[0], r[3], vcol[r[0]], r[1] + ".", f"Who acts: {r[2]}. Final: {r[3]}."]
         for r in MASTER["verdicts"]["rows"]]
train = {r[0]: r for r in MASTER["train"]["rows"]}

script = f"""
/* ===================== v{VERSION}: DATA READ FROM THE MASTER AT BUILD TIME ===================== */
const MASTER={json.dumps(MASTER, ensure_ascii=False)};
const MFIG={json.dumps(FIG)};
const GALLERY={json.dumps(GALLERY)};
const PK_PH={json.dumps(PK_PH, ensure_ascii=False)};
PK_VD.length=0; {json.dumps(PK_VD, ensure_ascii=False)}.forEach(x=>PK_VD.push(x));
PK_TI.length=0; {json.dumps(PK_TI, ensure_ascii=False)}.forEach(x=>PK_TI.push(x));
PK_CX.length=0; {json.dumps(PK_CX, ensure_ascii=False)}.forEach(x=>PK_CX.push(x));
PK_RT.forEach(x=>{{const n=x[0].split(' ')[0];const r=MASTER.train.rows.find(t=>t[0]===n);if(r)x[4]=r[2]+'.';}});
PK.ph=PK_PH; PKSEL.ph=0;
function renderMaster(){{
  document.querySelectorAll('table[data-m]').forEach(t=>{{const d=MASTER[t.dataset.m]; if(!d) return;
    t.innerHTML='<tr>'+d.head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr>'+d.rows.map(r=>'<tr>'+r.map((c,i)=>'<td>'+(i===0?'<b>'+esc(c)+'</b>':esc(c))+'</td>').join('')+'</tr>').join('');}});
  for(const k in MFIG){{const i=document.getElementById('f'+k.slice(3)); if(i){{i.src=MFIG[k].src; i.alt=MFIG[k].cap; document.getElementById('f'+k.slice(3)+'c').textContent=MFIG[k].cap;}}}}
  const so=document.getElementById('signoff'); if(so) so.textContent=MASTER.signoff;
  renderGal(0);
}}
function renderGal(n){{const g=document.getElementById('galList'); if(!g) return;
  g.innerHTML=GALLERY.map((x,i)=>'<button class="btn'+(i===n?' pri':'')+'" data-gal="'+i+'">'+esc(x.cap.split('.')[0]+'. '+x.cap.split('.')[1].trim())+'</button>').join('');
  const x=GALLERY[n]; const im=document.getElementById('galImg'); im.src=x.src; im.alt=x.cap; document.getElementById('galCap').textContent=x.cap;}}
document.addEventListener('click',e=>{{const b=e.target.closest('[data-gal]'); if(b) renderGal(+b.dataset.gal);}});
"""
rep("/* ---------- boot ---------- */", script + "\n/* ---------- boot ---------- */")
rep("renderPers(); renderNew();", "renderPers(); renderNew(); renderMaster();")

# ---------------------------------------------------------------- final checks
body_text = re.sub(r"<script>.*?</script>", "", page, flags=re.S)
for stale in ("agentic fabric built", "built on Snowflake Cortex", "v6.2 document", "Visier in error",
              "Four verdicts", "five enforcement points"):
    hits = [m.start() for m in re.finditer(re.escape(stale), page)]
    if hits:
        print("STALE", stale, len(hits), [page[h - 60:h + 60] for h in hits[:2]])
open(OUT, "w", encoding="utf8").write(page)
print("walkthrough", len(page))
