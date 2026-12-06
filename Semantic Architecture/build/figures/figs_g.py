"""Addendum G figures (19 to 26) for Semantic Architecture v7.1.

Ported from the retired Semantic Architecture Explorer (pages 04, 05, 06, 26)
and updated for 7.x: fabric-hosted holons, Cortex and Visier as workers (D46,
D47), six verdicts, the gate set of 16.6 and the review loops of 16.15.
"""
import sys
sys.path.insert(0, "/home/claude/hsga/figs")
from figlib import *
from figs import band, NEW, BLUEBOX, NAVYBOX, GREENBOX, LBLUEBOX, GOVBOX, CYANBOX, DASHBOX, GREYBOX, \
    SPINEBOX, PLAIN, HL_FILL
from xml.sax.saxutils import escape

OUT = "/home/claude/hsga/figs/"
RED = "#B03A2E"
AMBER_FILL, AMBER_STROKE = "#FBF1D9", "#D9B25A"
AMBERBOX = {"fill": AMBER_FILL, "stroke": AMBER_STROKE}
REDBOX = {"fill": "#FBEAE8", "stroke": "#E3A39B"}


def halo_text(f, x, y, s, size=11.5, bold=False, fill=INK, anchor="start", maxw=None):
    if maxw is not None and est_width(s, size, bold) > maxw:
        raise ValueError(f"text too wide: {s!r}")
    wt = ' font-weight="700"' if bold else ""
    f.parts.append(f'<text x="{x}" y="{y}" font-size="{size}"{wt} fill="{fill}" text-anchor="{anchor}" '
                   f'stroke="#FFFFFF" stroke-width="4" stroke-linejoin="round" paint-order="stroke">'
                   f'{escape(s)}</text>')


def para(f, y, s, size=11, maxw=712, lh=16):
    words, line, out = s.split(), "", []
    for w in words:
        t = (line + " " + w).strip()
        if est_width(t, size, False) > maxw:
            out.append(line); line = w
        else:
            line = t
    out.append(line)
    for i, l in enumerate(out):
        f.text(24, y + i * lh, l, size, False, QUIET, maxw=maxw)
    return len(out)


def chain(f, y, items, x0=24, x1=736, h=60, gap=22):
    """A row of boxes joined by arrows. items: (name, line, style)."""
    n = len(items)
    w = (x1 - x0 - gap * (n - 1)) / n
    xs = []
    for i, (name, line, style) in enumerate(items):
        x = x0 + i * (w + gap)
        f.box(round(x, 1), y, round(w, 1), h, name, [line] if line else [], **style)
        xs.append(x)
        if i:
            f.line(f"M{x - gap + 1:.1f} {y + h / 2}H{x - 2:.1f}")
    return xs, w


# ---------------------------------------------------------------- data flows

def fig_flow_meaning():
    f = Fig(760, 300, "Flow 1. Meaning supply chain: sources to governed, scoped graphs")
    top = [("Sources", "docs, feeds", GREYBOX), ("Admission", "tenant, provenance", LBLUEBOX),
           ("Extract, screen", "PII fails closed", LBLUEBOX), ("Candidates", "terms, evidence", CYANBOX)]
    bot = [("Match, triage", "match relations", CYANBOX), ("Review (HITL)", "people decide", AMBERBOX),
           ("Release", "versioned, KGCL", GOVBOX), ("Graphs, index", "scoped, derived", GOVBOX)]
    xs, w = chain(f, 56, top)
    xs2, _ = chain(f, 176, bot)
    f.line(f"M{xs[3] + w / 2:.1f} 116V146H{xs2[0] + w / 2:.1f}V174")
    f.text(380, 140, "candidates from extraction and from Cortex AI SQL functions go to matching", 11, False,
           QUIET, "middle", maxw=600)
    para(f, 262, "Admission and screening run before any model sees content. Machines propose and people "
                 "decide: nothing reaches a current graph without a recorded review "
                 "decision.")
    f.save(OUT + "fig19.svg")


def fig_flow_compile():
    f = Fig(760, 430, "Flow 2. Compile, deliver and read back, with the return loop")
    f.box(24, 150, 130, 70, "SKL release", ["approved KGCL"], **GOVBOX)
    f.box(186, 150, 150, 70, "Validate, compile", ["binding per target"], **CYANBOX)
    targets = [("Snowflake", "views, policies, SKL_P_ roles"), ("Fabric workers", "Cortex Search, bindings"),
               ("Visier", "definitions, C′ queries"), ("LangSmith", "gold and red-team sets"),
               ("OSI YAML", "neutral export")]
    for i, (n, l) in enumerate(targets):
        y = 48 + i * 62
        f.box(366, y, 196, 50, n, [l], **(DASHBOX if n == "OSI YAML" else CYANBOX))
        f.line(f"M336 185C350 185 350 {y + 25} 364 {y + 25}")
        if n != "OSI YAML":
            f.line(f"M562 {y + 25}C576 {y + 25} 576 185 586 185")
    f.box(588, 150, 148, 70, "Read-back, drift", ["per deploy, nightly"], **REDBOX)
    f.line("M662 220V372H89V222", dash=True)
    halo_text(f, 380, 366, "a difference raises skl.projection.drift-detected and starts a holon (16.14)", 11,
              anchor="middle", maxw=560)
    f.line("M154 185H184")
    para(f, 404, "Evaluation (stage 6) runs the gold and red-team sets through submit-turn on the fabric, "
                 "not through a Cortex agent (D46).")
    f.save(OUT + "fig20.svg")


def fig_flow_learning():
    f = Fig(760, 310, "Flow 3. Evidence, measurement and learning, closed by people")
    top = [("Spans, gate results", "every holon, every gate", GREYBOX), ("Evidence", "OTLP, PROV-O", GOVBOX),
           ("Measures", "first-pass yield, T", LBLUEBOX), ("Breaker", "MTBH; Rp, Rd, Re", NAVYBOX)]
    bot = [("Flags, failures", "user, eval, drift", AMBERBOX), ("Trigger holon", "case: review, triage", NEW),
           ("Sign-off (HITL)", "trustee, steward", AMBERBOX), ("Next release", "or learning set", GREENBOX)]
    xs, w = chain(f, 56, top)
    xs2, _ = chain(f, 176, bot)
    f.line(f"M{xs[3] + w / 2:.1f} 116V146H{xs2[0] + w / 2:.1f}V174")
    f.text(380, 140, "a trip, a breach or a flag starts a holon through a trigger rule", 11, False, QUIET,
           "middle", maxw=600)
    para(f, 268, "Learning policy (16.15): a bad item is excluded at once; a good item is included only on "
                 "sign-off. Red-team traffic counts toward Rp, Rd and Re, never toward MTBH. Sign-off needs MTBH "
                 "in control, Re within tolerance and Rp above 0.60.")
    f.save(OUT + "fig21.svg")


# ---------------------------------------------------------------- sequences

STYLE = {"gray": GREYBOX, "gov": GOVBOX, "blue": BLUEBOX, "lblue": LBLUEBOX, "cyan": CYANBOX,
         "navy": NAVYBOX, "amber": AMBERBOX, "green": GREENBOX, "new": NEW, "red": REDBOX}


def sequence(path, title, parts, msgs, phases=None, foot=None, W=760):
    """parts: [(key, name, sub, style)]; msgs: [(n, from, to, label, kind)] kind call|ret|self|evt.
    phases: [(label, first_msg_index, last_msg_index)]"""
    left = 96 if phases else 24
    n = len(parts)
    R = W - 24
    colw = (R - left) / n
    xs = {k: left + colw * (i + 0.5) for i, (k, *_r) in enumerate(parts)}
    step = 34
    y0 = 130
    h = y0 + step * len(msgs) + 4 + (40 if foot else 0)
    f = Fig(W, h, title)
    ybot = y0 + step * len(msgs) - 6
    if phases:
        for j, (lab, a, b) in enumerate(phases):
            ya, yb = y0 + step * a - 22, y0 + step * b + 10
            f.rect(24, ya, R - 24, yb - ya, "#F7F9FC" if j % 2 == 0 else "#FFFFFF", "#E3E7EE", 1, rx=4)
            f.text(30, (ya + yb) / 2 + 4, lab, 11, True, BLUE, maxw=66)
    for k, name, sub, st in parts:
        x = xs[k]
        f.parts.append(f'<path d="M{x:.1f} 100V{ybot}" stroke="#C3C9D2" stroke-width="1.2" '
                       f'stroke-dasharray="4 4" fill="none"/>')
        f.box(round(x - colw / 2 + 2, 1), 52, round(colw - 4, 1), 46, name, [sub] if sub else [],
              name_size=11, line_size=10, **STYLE[st])
    for i, (num, a, b, label, kind) in enumerate(msgs):
        y = y0 + step * i
        lab = f"{num}  {label}"
        if kind == "self":
            x = xs[a]
            f.line(f"M{x:.1f} {y - 6}h26v12h-24", color=BLUE)
            space = R - (x + 32)
            anchor_x, anc = x + 32, "start"
            if est_width(lab, 11, False) > space:
                anchor_x, anc = x - 6, "end"
            halo_text(f, anchor_x, y + 4, lab, 11, anchor=anc, maxw=712)
            continue
        xa, xb = xs[a], xs[b]
        color = {"call": INK, "ret": EDGE, "evt": GREEN}[kind]
        dash = kind == "ret"
        d = 1 if xb > xa else -1
        f.line(f"M{xa + 2 * d:.1f} {y}H{xb - 3 * d:.1f}", color=color, dash=dash)
        mid = (xa + xb) / 2
        wlab = est_width(lab, 11, False)
        lx = max(left + wlab / 2 + 2, min(R - wlab / 2 - 2, mid))
        halo_text(f, lx, y - 6, lab, 11, fill=INK if kind != "evt" else GREEN, anchor="middle", maxw=712)
    if foot:
        para(f, h - 22, " ".join(foot), maxw=R - 24)
    f.save(path)


def fig_seq_turn():
    parts = [("c", "Caller", "Compass", "gray"), ("fd", "Facade", "invocation", "cyan"),
             ("t", "Turn holon", "fabric", "blue"), ("ce", "Context", "Engine", "lblue"),
             ("kg", "Graph", "lexicons", "gov"), ("da", "decision", "api", "gov"),
             ("w", "Workers", "near the data", "new"), ("cb", "Circuit", "breaker", "navy")]
    m = [("1", "c", "fd", "submit-turn: handle, token", "call"),
         ("2", "fd", "t", "run turn; persona from token", "call"),
         ("3", "t", "cb", "G-S: identity, role match", "call"),
         ("4", "t", "ce", "resolve terms, job, Dr", "call"),
         ("5", "ce", "kg", "lexicons, mapping graph", "call"),
         ("6", "kg", "ce", "concepts, match relation", "ret"),
         ("7", "t", "cb", "G-U (CLARIFY if Dr high)", "call"),
         ("8", "t", "t", "route on two axes; plan, budget (4a)", "self"),
         ("9", "t", "cb", "G-D: plan, rule versions", "call"),
         ("10", "t", "da", "rules and parameters at date", "call"),
         ("11", "t", "w", "views, Search, C′ under SKL_P_ role", "call"),
         ("12", "w", "t", "results as slice evidence", "ret"),
         ("13", "t", "cb", "G-A1 to G-A4", "call"),
         ("14", "cb", "t", "verdict: one of six", "ret"),
         ("15", "fd", "c", "output, citations, trace ID", "ret")]
    sequence(OUT + "fig22.svg", "Sequence 1. A governed turn on the fabric", parts, m,
             phases=[("Sense", 0, 2), ("Understand", 3, 6), ("Decide", 7, 8), ("Act", 9, 14)], W=860,
             foot=["The breaker runs as a separate service (P15). Worker output enters the holon as evidence "
                   "and is never released as is."])


def fig_seq_release():
    parts = [("co", "Council", "approves", "amber"), ("g", "SKL graph", "KGCL", "gov"),
             ("p", "Release", "pipeline", "green"), ("n", "Non-prod", "targets", "cyan"),
             ("fb", "Fabric", "submit-turn", "blue"), ("pr", "Production", "targets", "cyan"),
             ("br", "Broker", "CloudEvents", "gray")]
    m = [("1", "co", "g", "approve changes (KGCL)", "call"),
         ("2", "g", "p", "tag release, manifest", "call"),
         ("3", "p", "p", "validate, compile, contract-test", "self"),
         ("4", "p", "n", "deploy (deploy role only)", "call"),
         ("5", "p", "fb", "gold and red-team sets", "call"),
         ("6", "fb", "n", "governed queries", "call"),
         ("7", "fb", "p", "MTBH, Re, Rp: gate", "ret"),
         ("8", "p", "pr", "promote", "call"),
         ("9", "p", "pr", "read back every object", "call"),
         ("10", "pr", "p", "any difference fails", "ret"),
         ("11", "p", "br", "skl.release.published", "evt"),
         ("12", "br", "fb", "invalidate caches, re-run triggers", "evt")]
    sequence(OUT + "fig23.svg", "Sequence 2. Publishing a release through eight stages", parts, m,
             foot=["Stage 6 now evaluates through the fabric (D46). Promotion needs MTBH in control, Re within "
                   "tolerance and Rp above 0.60 (16.15)."])


def fig_seq_drift():
    parts = [("d", "Drift job", "nightly", "red"), ("sn", "Snowflake", "production", "cyan"),
             ("br", "Broker", "events", "gray"), ("h", "Holon", "trigger, case", "blue"),
             ("cr", "Change", "request", "lblue"), ("co", "Steward,", "council", "amber"),
             ("g", "SKL graph", "KGCL", "gov")]
    m = [("1", "d", "sn", "read back generated objects", "call"),
         ("2", "sn", "d", "object differs", "ret"),
         ("3", "d", "br", "skl.projection.drift-detected", "evt"),
         ("4", "br", "h", "trigger rule matches; service persona", "evt"),
         ("5", "h", "h", "compare and assess impact", "self"),
         ("6", "h", "cr", "open proposal with evidence", "call"),
         ("7", "cr", "cr", "validate at baseVersion; SHACL", "self"),
         ("8", "cr", "g", "draft KGCL change", "call"),
         ("9", "cr", "co", "route: fast path or council", "call"),
         ("10", "co", "cr", "decision", "ret"),
         ("11", "cr", "br", "skl.change-request.decided", "evt")]
    sequence(OUT + "fig24.svg", "Sequence 3. Drift becomes a change request through a trigger", parts, m,
             foot=["The holon runs under the service persona its trigger rule names, and never writes a current "
                   "graph (16.14)."])


def fig_seq_cortex():
    parts = [("u", "Analyst", "", "gray"), ("ag", "Cortex Agent", "exploratory", "lblue"),
             ("an", "Cortex", "Analyst", "cyan"), ("tl", "Custom tool", "or MCP", "amber"),
             ("fd", "Facade", "invoke-decision", "cyan"), ("h", "Decision", "holon, fabric", "blue"),
             ("cb", "Circuit", "breaker", "navy")]
    m = [("1", "u", "ag", "question; X-Snowflake-Role", "call"),
         ("2", "ag", "an", "exploratory SQL (C7)", "call"),
         ("3", "an", "ag", "rows: lower trust class", "ret"),
         ("4", "ag", "tl", "needs a governed decision", "call"),
         ("5", "tl", "fd", "invoke-decision; role must match", "call"),
         ("6", "fd", "h", "start case holon (K class)", "call"),
         ("7", "h", "h", "Sense, Understand, Decide, Act", "self"),
         ("8", "h", "cb", "gates G-S to G-A4", "call"),
         ("9", "cb", "h", "verdict; hold if K3", "ret"),
         ("10", "fd", "tl", "verdict, output, trace ID", "ret"),
         ("11", "tl", "ag", "result", "ret"),
         ("12", "ag", "u", "answer; governed part cited", "ret")]
    sequence(OUT + "fig25.svg", "Sequence 4. An exploratory Cortex agent invokes a decision", parts, m,
             foot=["Only this path needs Snowflake outbound access. A held action is released only by a person "
                   "through authorize-action."])


# ---------------------------------------------------------------- interfaces

def fig_interfaces():
    f = Fig(760, 560, "Interface map: one facade, three paths out, one door back")
    f.box(300, 48, 160, 50, "Identity", ["OIDC, SCIM"], **GREYBOX)
    callers = [("Compass", "experience"), ("Copilot, Teams", "Studio agent"), ("Cortex Agents", "exploratory"),
               ("Vee, HR 360", "MCP, REST"), ("Apps, ops", "REST, GraphQL")]
    for i, (n, l) in enumerate(callers):
        y = 118 + i * 62
        f.box(24, y, 170, 50, n, [l], **GREYBOX)
        f.line(f"M194 {y + 25}C230 {y + 25} 240 270 278 270")
    f.rect(280, 130, 200, 290, HL_FILL, BLUE, 2)
    f.text(380, 156, "Semantic services facade", 13, True, BLUE, "middle", maxw=190)
    for j, (n, l) in enumerate([("Invocation", "sessions, decisions"), ("Ten services", "definition to evaluation"),
                                ("Change request", "the one door"), ("serve-tools", "MCP")]):
        f.box(296, 172 + j * 60, 168, 48, n, [l], **(BLUEBOX if j == 0 else LBLUEBOX))
    f.line("M380 98V128")
    targets = [("Snowflake", "DDL, policies, roles"), ("Fabric workers", "views, Search, C′"),
               ("Visier", "definitions, queries"), ("LangSmith", "datasets, OTLP"), ("OSI YAML", "export")]
    for i, (n, l) in enumerate(targets):
        y = 118 + i * 62
        f.box(566, y, 170, 50, n, [l], **(DASHBOX if n == "OSI YAML" else CYANBOX))
        f.line(f"M480 270C520 270 530 {y + 25} 564 {y + 25}")
    f.box(196, 450, 170, 50, "Broker", ["CloudEvents, webhook"], **SPINEBOX)
    f.box(394, 450, 170, 50, "Evidence", ["OTLP, PROV-O"], **SPINEBOX)
    f.line("M340 420V448")
    f.line("M420 420V448")
    para(f, 530, "Callers use the facade; the release train pushes to targets; events notify and consumers "
                 "pull. Legacy adapters sit under the workers and are not drawn.")
    f.save(OUT + "fig26.svg")


if __name__ == "__main__":
    for fn in (fig_flow_meaning, fig_flow_compile, fig_flow_learning, fig_seq_turn, fig_seq_release,
               fig_seq_drift, fig_seq_cortex, fig_interfaces):
        fn()
    print("ok")


# ---------------------------------------------------------------- 7.2: phased adoption (Figure 27)

def fig_adoption():
    f = Fig(760, 430, "Phased adoption: one question type at a time, decided by IT")
    X0, MW = 196, 90                     # Jan 2027 starts at X0; one month is MW wide
    def x(m, d):                         # m: 1 = Jan 2027
        return X0 + (m - 1 + (d - 1) / 30.0) * MW
    XE = x(7, 1)
    for i, mo in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun"]):
        f.text(X0 + i * MW + MW / 2, 60, mo + " 2027" if i == 0 else mo, 11, True, QUIET, "middle", maxw=MW)
        f.parts.append(f'<path d="M{X0 + i * MW:.1f} 68V318" stroke="#E3E7EE" stroke-width="1"/>')
    f.parts.append(f'<path d="M{XE:.1f} 68V318" stroke="#E3E7EE" stroke-width="1"/>')
    GREYF, GREYS = "#E9ECF0", "#B8C0CC"
    SBSF, SBSS = "#DCEAF8", "#7FA7D6"
    rows = [  # label, sub, native_end, sbs, gate, gate_label, after
        ("Governed metrics", "C1, C2 analytics", (3, 8), ((2, 1), (3, 5)), (3, 8), "F1", True),
        ("Rules answers", "decision-api", (5, 3), ((3, 9), (4, 30)), (5, 3), "F2", True),
        ("Multi-domain, sessions", "C3, C6", (5, 24), ((5, 4), (5, 21)), (5, 24), "F3", True),
        ("Decisions K0 to K2", "case holons", None, None, None, "F4", False),
        ("Exploratory analysis", "C7", None, None, None, None, False),
    ]
    for i, (lab, sub, nend, sbs, gate, glab, after) in enumerate(rows):
        y = 84 + i * 46
        f.text(24, y + 15, lab, 12, True, INK, maxw=166)
        f.text(24, y + 30, sub, 10.5, False, QUIET, maxw=166)
        ne = x(*nend) if nend else XE
        f.rect(X0, y + 4, ne - X0, 30, GREYF, GREYS, 1, rx=4)
        if i == 4:
            f.text(X0 + 10, y + 23, "Cortex Agents and Cortex Analyst, at every gate: a planning model adds value",
                   11, False, INK, maxw=XE - X0 - 20)
        elif i == 3:
            f.text(X0 + 10, y + 23, "Cortex Agents; F4 date set by IT at F3; K3 and K4 stay held for a person",
                   11, False, INK, maxw=XE - X0 - 20)
        if sbs:
            a, b = x(*sbs[0]), x(*sbs[1])
            f.rect(a, y + 10, b - a, 18, SBSF, SBSS, 1, rx=3)
        if after:
            g = x(*gate)
            f.rect(g + 8, y + 4, XE - g - 8, 30, "#FFFFFF", BLUE, 1.3, dash=True, rx=4)
            f.text((g + 8 + XE) / 2, y + 23, "fabric if moved", 10.5, False, BLUE, "middle", maxw=XE - g - 14)
        if gate:
            g = x(*gate)
            f.diamond(g, y + 19, 9, NAVY)
            f.text(g, y - 1, glab, 11, True, NAVY, "middle", maxw=30)
    # legend
    ly = 330
    f.rect(24, ly, 34, 16, GREYF, GREYS, 1, rx=3); f.text(64, ly + 12, "Cortex Agents serving", 11, maxw=150)
    f.rect(200, ly + 3, 34, 11, SBSF, SBSS, 1, rx=2); f.text(240, ly + 12, "side by side: fabric answers in shadow", 11, maxw=236)
    f.rect(494, ly, 34, 16, "#FFFFFF", BLUE, 1.3, dash=True, rx=3); f.text(534, ly + 12, "fabric serving after a move", 11, maxw=200)
    f.diamond(31, ly + 40, 7, NAVY); f.text(44, ly + 44, "IT gate: move, stay or test again; a move can be reverted by configuration", 11, maxw=690)
    f.text(24, ly + 76, "Dates are proposed and set by IT. Side-by-side runs measure latency, first-pass yield, cost per resolved conversation", 11, False, QUIET, maxw=712)
    f.text(24, ly + 92, "and gold-set agreement on both paths (section 16.25).", 11, False, QUIET, maxw=712)
    f.save(OUT + "fig27.svg")
