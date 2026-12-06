import sys
sys.path.insert(0, "/home/claude/hsga/figs")
from figlib import *

OUT = "/home/claude/hsga/figs/"
HL_FILL = "#EEF3FB"


def band(f, y0, h, label, tag, dash=False, hl=False):
    if hl:
        f.rect(24, y0, 712, h, HL_FILL, BLUE, 2)
        f.text(40, y0 + 26, label, 13, True, BLUE, maxw=440)
    else:
        f.rect(24, y0, 712, h, "#F7F8FA" if not dash else "none", GREY_STROKE, 1.25, dash)
        f.text(40, y0 + 26, label, 13, True, INK, maxw=440)
    if tag:
        f.text(720, y0 + 26, tag, 11.5, False, QUIET, "end", maxw=260)


def down(f, y1, y2, label=None, x=380):
    f.line(f"M{x} {y1}V{y2}")
    if label:
        f.text(x + 12, (y1 + y2) / 2 + 4, label, 11.5, False, QUIET, maxw=340)


X3 = [40, 272, 504]
X4 = [40, 214, 388, 562]


def row3(f, y, items, **kw):
    for x, it in zip(X3, items):
        name, line, style = it
        f.box(x, y, 216, 52, name, [line], **{**kw, **style})


def row4(f, y, items):
    for x, it in zip(X4, items):
        name, line, style = it
        f.box(x, y, 158, 52, name, [line], **style)


PLAIN = {}
NEW = {"fill": LBLUE_FILL, "stroke": BLUE, "sw": 2}
BLUEBOX = {"fill": BLUE, "stroke": BLUE, "ink": WHITE, "sub": WHITE}
NAVYBOX = {"fill": NAVY, "stroke": NAVY, "ink": WHITE, "sub": WHITE}
GREENBOX = {"fill": GREEN, "stroke": GREEN, "ink": WHITE, "sub": WHITE}
LBLUEBOX = {"fill": LBLUE_FILL, "stroke": LBLUE_STROKE}
GOVBOX = {"fill": GOV_FILL, "stroke": GOV_STROKE}
CYANBOX = {"fill": CYAN_FILL, "stroke": CYAN_STROKE}
DASHBOX = {"fill": GREY_FILL, "stroke": "#C9CDD4", "dash": True}
GREYBOX = {"fill": GREY_FILL, "stroke": GREY_STROKE}
SPINEBOX = {"fill": SPINE_FILL, "stroke": SPINE_STROKE}


def fig_architecture():
    f = Fig(760, 1048, "One governed spine carries every source to every consumer")
    band(f, 48, 108, "Sources and connectivity", "L1, L2")
    row3(f, 88, [("Operational systems", "L1 holons with twin identity", PLAIN),
                 ("Connectivity", "L2 adapters, events, CDC", PLAIN),
                 ("Execution layer", "Snowflake and Visier as workers", NEW)])
    down(f, 156, 192, "land and screen")
    band(f, 192, 108, "Semantic services", "12 services, 5 functions, invocation")
    row4(f, 232, [("Inbound", "ingest, screen", PLAIN), ("Processing", "match, review, release", PLAIN),
                  ("Outbound", "labels, publishing", PLAIN), ("Invocation", "sessions, decisions", NEW)])
    down(f, 300, 336, "write scoped graphs")
    band(f, 336, 108, "Knowledge graph and data fabric", "L4, one named graph per asset")
    row4(f, 376, [("Domain core", "immutable concepts", PLAIN), ("Lexicons", "scoped and extension", PLAIN),
                  ("Mapping graph", "mediation holon", PLAIN), ("Governance graph", "audit and decisions", PLAIN)])
    down(f, 444, 480, "validated by shapes and rules")
    band(f, 480, 108, "Semantic governance and compiled rules", "L5")
    row3(f, 520, [("Rules written once", "SHACL, SWRL, deontic", PLAIN),
                  ("Compile", "one source, many targets", PLAIN),
                  ("Compiled outputs", "SQL, OPA, filters, tolerances", PLAIN)])
    down(f, 588, 624, "compiled rules and tolerances at every gate")
    band(f, 624, 124, "SUDA holons on the fabric", "L3, from a turn to a value stream", hl=True)
    row4(f, 664, [("Sense", "identity, persona", BLUEBOX), ("Understand", "RDSG 0 RCB, 1 SHACL", BLUEBOX),
                  ("Decide", "2 SWRL, 3 PEP, 4 UCA", BLUEBOX), ("Act", "5 Directive, 6 Facade", BLUEBOX)])
    for x in (198, 372, 546):
        f.line(f"M{x} 690H{x + 15}", color=BLUE)
    f.text(380, 738, "The circuit breaker checks a gate at every phase boundary and returns one verdict",
           11.5, False, QUIET, "middle", maxw=680)
    down(f, 748, 784, "one verdict, certified output")
    band(f, 784, 108, "Consumers", "L6, L7")
    row3(f, 824, [("Interfaces", "HITL, explorer, RBAC", PLAIN),
                  ("AI agents and channels", "call the invocation services", PLAIN),
                  ("Publishing targets", "Visier and other consumers", PLAIN)])
    band(f, 916, 108, "Cross-cutting spines", "apply at every layer above", dash=True)
    row3(f, 956, [("Human spine", "reviewers, trustee, council", PLAIN),
                  ("Measurement", "first-pass yield, MTBH, red team", PLAIN),
                  ("Tenancy and access", "persona role on every query", PLAIN)])
    f.save(OUT + "fig02.svg")


def fig_holon_levels():
    f = Fig(760, 444)
    o = -28
    f.rect(24, 52 + o, 712, 404, "#F7F8FA", GREY_STROKE)
    f.text(40, 78 + o, "Value-stream holon", 13, True)
    f.rect(48, 96 + o, 252, 244, "none", "#9CA3AF", 1.25, dash=True)
    f.text(64, 120 + o, "Session holon", 13, True)
    f.text(64, 138 + o, "open job, outcome progress, G-Session", 11.5, False, QUIET, maxw=228)
    f.box(64, 152 + o, 220, 76, "Turn holon", ["prompt in, one verdict out", "fan-out: child turn per slice"])
    f.box(64, 248 + o, 220, 76, "Child turn holons", ["one per domain slice (C3)", "run in parallel, then coalesce"])
    f.box(499, 92 + o, 150, 40, "Event or schedule", [], fill=GREY_FILL, name_size=12.5)
    f.rect(436, 156 + o, 276, 140, LBLUE_FILL, BLUE, 2)
    f.text(574, 180 + o, "Decision holon (case)", 13, True, INK, "middle", maxw=260)
    for i, s in enumerate(["Sense: request or event", "Understand: situation, rules, outcome",
                           "Decide: context, consequence, options", "Act: simulate, recommend, hold or act"]):
        f.text(452, 204 + o + 16 * i, s, 11.5, False, INK, maxw=250)
    f.text(452, 274 + o, "K3 actions wait at the UCA hold", 11.5, False, QUIET, maxw=250)
    f.rect(48, 364 + o, 664, 76, "#E9ECF1", GREY_STROKE)
    f.text(380, 388 + o, "Observe (the stream holon's Act)", 13, True, INK, "middle", maxw=640)
    f.text(380, 406 + o, "delivered outcome against desired outcome; a gap becomes an RDSG request",
           11.5, False, QUIET, "middle", maxw=640)
    f.text(380, 422 + o, "tolerances recalibrated; nothing learned without approval", 11.5, False, QUIET,
           "middle", maxw=640)
    f.line(f"M174 {228 + o}V{248 + o}")
    f.line(f"M574 {132 + o}V{156 + o}")
    f.line(f"M174 {340 + o}V{364 + o}")
    f.line(f"M574 {296 + o}V{364 + o}")
    f.line(f"M284 {180 + o}H436", color=BLUE, sw=1.8)
    f.line(f"M436 {212 + o}H284", color=BLUE, sw=1.8)
    f.text(360, 172 + o, "calls a decision", 11.5, False, INK, "middle")
    f.text(360, 204 + o, "opens a conversation", 11.5, False, INK, "middle")
    f.save(OUT + "fig08.svg")


VERD = [("PASS", "release", "#6FB3D2"), ("LOOP", "re-enter", "#D1D5DB"), ("CLARIFY", "ask a person", "#C7DDF6"),
        ("COMPLY", "with changes", "#E0C46E"), ("FREEZE", "hold", "#B79BE6"), ("HALT", "stop", "#F08A4B")]


def fig_lifecycle():
    f = Fig(760, 980)
    def pband(y0, h, name):
        f.rect(24, y0, 712, h, "#F7F8FA", GREY_STROKE)
        f.text(40, y0 + 24, name, 13, True, BLUE, maxw=200)
    def gate(yc, name):
        f.line(f"M380 {yc - 24}V{yc - 9}", arrow=False)
        f.diamond(380, yc, 9, NAVY)
        f.line(f"M380 {yc + 9}V{yc + 24}")
        f.text(396, yc + 4, name, 11.5, True, NAVY)
    # Sense
    pband(24, 108, "Sense")
    f.box(40, 64, 332, 52, "1 Receive", ["prompt, identity, tenant; fail closed"])
    f.box(388, 64, 332, 52, "2 Persona", ["persona and entitlement scope, logged"])
    f.line("M372 90H387")
    gate(156, "G-S")
    pband(180, 108, "Understand")
    f.box(40, 220, 332, 52, "3 Terms", ["label resolution and the mapping graph"])
    f.box(388, 220, 332, 52, "4 Job and Dr", ["job, step, outcome; Dr; R-11 and R-12 flags"])
    f.line("M372 246H387")
    gate(312, "G-U")
    pband(336, 108, "Decide")
    f.box(40, 376, 520, 52, "4a Route and plan (new in 7.0)",
          ["two axes; mode, budget and child holons; rule versions pinned"], fill=LBLUE_FILL, stroke=BLUE, sw=2)
    f.text(724, 406, "LOOP: re-enter a phase", 11.5, False, QUIET, "end")
    gate(468, "G-D")
    pband(492, 232, "Act")
    r1 = [("5 Retrieve", "entitled, by meaning", None), ("6 Compute", "rules and metrics", "gate G-A1"),
          ("6a Population fit", "new in 7.0", "gate G-A2"), ("7 Rank", "context and directive", None)]
    r2 = [("8 Draft", "with citations", None), ("9 Check", "guardrails, grounding", "gate G-A3"),
          ("10 Verdict", "one of six", "gate G-A4"), ("11 Record", "PROV-O trace, events", None)]
    for row, y in ((r1, 532), (r2, 640)):
        for i, (x, (n, l, g)) in enumerate(zip(X4, row)):
            st = {"fill": LBLUE_FILL, "stroke": BLUE, "sw": 2} if n.startswith("6a") else {}
            f.box(x, y, 158, 52, n, [l], **st)
            if g:
                f.text(x + 79, y + 67, g, 11, True, NAVY, "middle")
            if i < 3:
                f.line(f"M{x + 158} {y + 26}H{x + 173}")
    f.line("M641 584V616H119V639")
    # loop back from Act to Understand
    f.line("M736 608H750V234H737", dash=True)
    f.line("M380 724V756")
    f.rect(24, 756, 712, 100, "#F7F8FA", GREY_STROKE)
    f.text(40, 780, "Verdict: the most severe of every gate and child holon", 13, True, INK, maxw=680)
    for i, (n, l, c) in enumerate(VERD):
        x = 44 + i * 114
        f.box(x, 792, 102, 48, n, [l], fill=c, stroke=c, name_size=12, line_size=11)
    f.line("M380 856V888")
    f.box(24, 888, 712, 60, "12 Learn (stream holon)",
          ["flags and outcomes go to review; nothing is learned without sign-off"], fill=SPINE_FILL,
          stroke=SPINE_STROKE)
    f.save(OUT + "fig09.svg")


def fig_ci_di_architecture():
    f = Fig(760, 1032)
    band(f, 24, 108, "Callers", "call the invocation services")
    for i, (n, l) in enumerate([("Compass", "experience"), ("Copilot", "and Teams"), ("HR 360 agent", "benefits"),
                                ("Vee", "Visier's agent"), ("Partners", "MCP and REST")]):
        f.box(40 + i * 138, 64, 124, 52, n, [l], fill=GREY_FILL)
    down(f, 132, 168, "invoke")
    band(f, 168, 132, "Front doors and invocation services", "the only entry points")
    f.box(40, 208, 680, 76, "Facade", [
        "search-gateway, assemble-answer, generate-answer, serve-tools (MCP), serve-graph",
        "open-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event"],
        **CYANBOX)
    down(f, 300, 336, "run as SUDA holons")
    band(f, 336, 108, "SUDA holons on the fabric", "one contract at every level", hl=True)
    row4(f, 376, [("Turn", "prompt to verdict", BLUEBOX), ("Session", "open job, memory", BLUEBOX),
                  ("Decision", "options, hold or act", BLUEBOX), ("Stream", "outcomes, learning", BLUEBOX)])
    down(f, 444, 480, "gated at every phase boundary")
    band(f, 480, 108, "Context engine and governance spine", "")
    row4(f, 520, [("Context engine", "persona, terms, Dr", LBLUEBOX), ("Policy and rules", "SSOT, decision-api", GOVBOX),
                  ("RDSG, 7 stages", "inside the phases", GOVBOX), ("Circuit breaker", "six verdicts", NAVYBOX)])
    down(f, 588, 624, "governed meaning")
    band(f, 624, 108, "Semantic knowledge layer (SKL)", "")
    row4(f, 664, [("Core, domain", "versioned meaning", GREENBOX), ("Lexicons", "scoped names", GREENBOX),
                  ("Mapping graph", "binds assets", GREENBOX), ("Governance graph", "rules, audit, changes", GREENBOX)])
    down(f, 732, 768, "workers run near the data; the estate stays in place")
    band(f, 768, 108, "Execution layer and existing estate", "", dash=True)
    row4(f, 808, [("Snowflake", "views, Cortex Search", NEW), ("Visier", "data query, Ask Vee", NEW),
                  ("Content", "Nexus, Premier, plans", DASHBOX), ("Systems of record", "HRIS, payroll, CRM", DASHBOX)])
    band(f, 900, 108, "Cross-cutting", "apply at every layer", dash=True)
    row3(f, 940, [("Tenancy and access", "persona role on every query", GREYBOX),
                  ("Measurement", "first-pass yield, MTBH, red team", LBLUEBOX),
                  ("Human spine", "reviewers, trustee, council", SPINEBOX)])
    f.save(OUT + "fig11.svg")


def fig_lanes():
    f = Fig(760, 572)
    f.box(200, 24, 360, 56, "Governed concept (keel)", ["IRI, definition, relations; labels in lexicons"],
          **GREENBOX)
    lanes = [
        ("Content lane", [("Digital Asset", "concepts and steps it covers"),
                          ("Passage retrieval", "Cortex Search, by concept IRI"),
                          ("Source precedence", "R-14: plan doc, SPD, FAQ")],
         ("Bound source", "Nexus, Premier, plan documents")),
        ("Rules lane", [("decision-api", "rule and parameter versions"),
                        ("Rule or calculation", "R and K, effective dates"),
                        ("Result and citation", "the model never computes")],
         ("Bound source", "HRIS, payroll, recordkeeper")),
        ("Analytics lane", [("Metric definition", "symbolic, over concept IRIs"),
                            ("Implementation", "semantic view or Visier metric"),
                            ("Entitled result", "persona role, SG-1, version")],
         ("Execution layer", "Snowflake, Visier, 23 reports")),
    ]
    y0 = 120
    for i, (lab, boxes, bound) in enumerate(lanes):
        x = 24 + i * 244
        f.rect(x, y0, 224, 324, "none", "#C9CDD4", 1.25, dash=True)
        f.text(x + 12, y0 + 24, lab, 12.5, True, QUIET)
        for j, (n, l) in enumerate(boxes):
            by = y0 + 40 + j * 72
            st = NEW if (i == 2 and j == 1) or (i == 0 and j == 1) else LBLUEBOX
            f.box(x + 12, by, 200, 52, n, [l], **st)
            if j < 2:
                f.line(f"M{x + 112} {by + 52}V{by + 71}")
        f.box(x + 12, y0 + 256, 200, 52, bound[0], [bound[1]], **(NEW if i == 2 else DASHBOX))
        f.line(f"M{x + 112} {y0 + 324}V{y0 + 359}")
    f.line("M380 80V119")
    f.line("M260 80V100H136V119")
    f.line("M500 80V100H624V119")
    f.box(24, 480, 712, 64, "assemble-context and assemble-answer",
          ["one entitled answer; citations to IRIs, sources and versions; traced by record-answer (PROV-O)"],
          **CYANBOX)
    f.save(OUT + "fig15.svg")


def fig_vee():
    f = Fig(760, 404)
    cols = [
        ("A: Vee calls fabric", [("User question", "asked in Visier", GREYBOX), ("Vee", "MCP client, if able",
                                  {"fill": VEE, "stroke": VEE}),
                                 ("Fabric holon", "turn or decision", BLUEBOX),
                                 ("Circuit breaker", "if reply is shared", NAVYBOX)], "unconfirmed (D27)"),
        ("B: SKL publishes", [("SKL authority", "terms, metrics", GREENBOX),
                              ("Publishing", "project, reconcile", {"fill": "#0B3B2C", "stroke": "#0B3B2C",
                                                                    "ink": WHITE, "sub": WHITE}),
                              ("Visier", "read-only", GREYBOX), ("Vee", "uses projections",
                                                                 {"fill": VEE, "stroke": VEE})], "in place"),
        ("C: fabric asks Vee", [("User question", "any channel", GREYBOX), ("Fabric holon", "Understand, Decide", BLUEBOX),
                                ("Ask Vee", "Vee's full pipeline", {"fill": VEE, "stroke": VEE}),
                                ("Circuit breaker", "checks Vee's reply", NAVYBOX)], "exploratory questions"),
        ("C′: fabric queries", [("User question", "any channel", GREYBOX),
                                    ("Fabric holon", "Understand, Decide", BLUEBOX),
                                    ("Data query tools", "published metrics", LBLUEBOX),
                                    ("Circuit breaker", "value equals result", NAVYBOX)], "governed metrics (D47)"),
    ]
    for i, (lab, boxes, status) in enumerate(cols):
        x = 24 + i * 182
        if i == 3:
            f.rect(x, 24, 166, 356, HL_FILL, BLUE, 2)
        else:
            f.rect(x, 24, 166, 356, "none", "#C9CDD4", 1.25, dash=True)
        f.text(x + 12, 48, lab, 12, True, BLUE if i == 3 else QUIET, maxw=150)
        for j, (n, l, st) in enumerate(boxes):
            by = 64 + j * 72
            f.box(x + 12, by, 142, 52, n, [l], **st)
            if j < 3:
                f.line(f"M{x + 83} {by + 52}V{by + 71}")
        f.text(x + 83, 362, status, 11.5, True, BLUE if i == 3 else QUIET, "middle", maxw=150, italic=True)
    f.save(OUT + "fig16.svg")


def fig_calendar():
    f = Fig(760, 476)
    x0, ppd = 200, 536 / 242
    X = lambda d: x0 + d * ppd
    months = [("Nov", 0), ("Dec", 30), ("Jan", 61), ("Feb", 92), ("Mar", 120), ("Apr", 151), ("May", 181),
              ("Jun", 212), ("Jul", 242)]
    f.rect(X(50), 52, X(63) - X(50), 384, "#EEF0F4", "none", 0, rx=0)
    f.text((X(50) + X(63)) / 2, 66, "pause", 11, False, QUIET, "middle")
    for m, d in months:
        f.parts.append(f'<line x1="{X(d):.1f}" y1="52" x2="{X(d):.1f}" y2="436" stroke="#D1D5DB" stroke-dasharray="3 4"/>')
        f.text(X(d), 40, m, 12, False, QUIET, "middle")
    def bar(d1, d2, y, fill, stroke, h=18):
        f.rect(round(X(d1), 1), y - h / 2, round(X(d2) - X(d1), 1), h, fill, stroke, 1.25, rx=h / 2)
    def gates(items, y, color):
        for i, (lab, d) in enumerate(items):
            f.diamond(round(X(d), 1), y, 8, color)
            f.text(round(X(d), 1), y - 16 if i % 2 else y + 26, lab, 11.5, False, INK, "middle")
    f.text(24, 108, "HR 360 MVP1", 13, True)
    f.text(24, 126, "statement of work", 11.5, False, QUIET)
    bar(1, 82, 112, "#E3EEFB", "#8DBDEB")
    gates([("G1 13 Nov", 12), ("G2 11 Dec", 40), ("G3 1 Jan", 61), ("G4 22 Jan", 82)], 112, BLUE)
    f.text(X(1), 168, "SOW Week 1 starts 2 Nov. Week 9 ends 1 Jan, inside the 21 Dec to 3 Jan pause.", 11, False,
           QUIET)
    f.text(24, 222, "HSGA pilot", 13, True)
    f.text(24, 240, "v5.0 planning dates", 11.5, False, QUIET)
    bar(8, 204, 228, "#E4F3E8", "#7CC48F")
    gates([("G0 21 Dec", 50), ("G1 8 Mar", 127), ("G2 3 May", 183), ("G3 24 May", 204)], 228, GREEN)
    f.text(24, 302, "Proposed phases", 13, True)
    f.text(24, 320, "conversational and decision", 11.5, False, QUIET)
    f.text(24, 336, "intelligence", 11.5, False, QUIET)
    bar(15, 82, 300, "#7DC31E", "#7DC31E", 22)
    f.text(X(82) + 8, 304, "Shadow mode on the gold set", 11.5, False, INK)
    bar(85, 127, 338, BLUE, BLUE, 22)
    f.text(X(127) + 8, 342, "Pilot benefits lane", 11.5, False, INK)
    bar(183, 241, 376, VEE, VEE, 22)
    f.text(X(183) - 8, 380, "Analytics lane (Visier, Vee)", 11.5, False, INK, "end")
    bar(204, 241, 414, NAVY, NAVY, 22)
    f.text(X(204) - 8, 418, "Content assets", 11.5, False, INK, "end")
    f.text(X(0), 460, "Phases are proposed. Dates: HR 360 SOW calendar and HSGA v5.0 planning dates.", 11, False,
           QUIET)
    f.save(OUT + "fig18.svg")


for fn in (fig_architecture, fig_holon_levels, fig_lifecycle, fig_ci_di_architecture, fig_lanes, fig_vee,
           fig_calendar):
    fn()
print("ok")
