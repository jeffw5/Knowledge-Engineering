"""Figures for the four Semantic Services solution architectures, drawn with figlib.

Usage: python3 figs_ss.py <figlib dir> <out dir>   → in.svg, pr.svg, ou.svg, ds.svg
"""
import sys

sys.path.insert(0, sys.argv[1])
from figlib import (Fig, INK, QUIET, GREY_FILL, GREY_STROKE, CYAN_FILL, CYAN_STROKE, LBLUE_FILL, LBLUE_STROKE,
                    GOV_FILL, GOV_STROKE, NAVY, BLUE, GREEN, SPINE_FILL, SPINE_STROKE, WHITE)

OUT = sys.argv[2].rstrip("/") + "/"


def inbound():
    f = Fig(900, 470, "Inbound: seven stages from request to catalog event")
    stages = [("1 Request", ["receive-request", "capture-session"]), ("2 Locate", ["locate-asset", "access-asset"]),
              ("3 Land", ["extract-asset", "tenant landing"]), ("4 Screen", ["screen-asset", "fails closed"]),
              ("5 Describe", ["profile-asset", "transform-asset"]), ("6 Load", ["validate-graph", "load-graph"]),
              ("7 Register", ["register-asset", "catalog event"])]
    w, gap, x0 = 114, 9, 24
    for i, (n, ls) in enumerate(stages):
        x = x0 + i * (w + gap)
        f.box(x, 56, w, 74, n, ls, CYAN_FILL if i != 3 else GOV_FILL, CYAN_STROKE if i != 3 else GOV_STROKE,
              ink=NAVY, name_size=12.5, line_size=10.5)
        if i:
            f.line(f"M{x - gap} 93 L{x - 1} 93")
    f.rect(24, 150, 852, 96, GREY_FILL, GREY_STROKE)
    f.text(40, 172, "Six agents decide; every decision passes evaluate-decision (PASS, COMPLY, FREEZE, HALT)", 12, True, QUIET)
    agents = [("orchestration", "route plan per type"), ("governance", "classify, retain"),
              ("validation", "data issue or defect"), ("mapping", "a person approves"),
              ("exception", "recover a step"), ("resilience", "pause, replay")]
    for i, (n, l) in enumerate(agents):
        f.box(36 + i * 139, 182, 132, 52, n, [l], WHITE, GREY_STROKE, name_size=11.5, line_size=10)
    f.rect(24, 264, 852, 70, LBLUE_FILL, LBLUE_STROKE)
    f.text(40, 286, "Stores", 12, True, QUIET)
    for i, n in enumerate(["Per-tenant landing", "Staging (claim check)", "Asset named graphs", "Catalog",
                           "Provenance graph"]):
        f.box(40 + i * 167, 294, 157, 32, n, [], WHITE, LBLUE_STROKE, name_size=11)
    f.box(24, 354, 270, 66, "Triggers", ["session, API, source change,", "schedule, release, feedback"], WHITE, GREY_STROKE,
          name_size=12, line_size=10.5)
    f.box(314, 354, 270, 66, "Hand-off", ["knowledge.catalog.asset.registered.v1", "to processing and search"], WHITE, BLUE,
          name_size=12, line_size=10.5)
    f.box(604, 354, 272, 66, "Learning loops", ["release, decision and feedback events", "re-run only affected steps"],
          WHITE, GREY_STROKE, name_size=12, line_size=10.5, dash=True)
    f.text(24, 450, "Fifteen asset types in five families, each through an approved route plan. No event carries content.",
           11, False, QUIET)
    f.save(OUT + "in.svg")


def processing():
    f = Fig(900, 470, "Processing: six flows between inbound and outbound")
    rows = [("Inbound policy record", "Map to SKL concepts; score; steward below threshold", "Mapping graph"),
            ("Published mapping", "Cross-reference: clause, rule, jurisdiction, tenant", "Governance graph"),
            ("Change to a source or rule", "Impact analysis: rules, answers, tenants, personas", "Change record"),
            ("Client agreement, worksite", "Applicability: what applies, what is allocated", "decision-api inputs"),
            ("Every service's events", "Measurement: compute, version the formula", "Measure observations"),
            ("Identity and tenant", "Tenancy and access: scope; log allow or deny", "Decision events")]
    f.text(24, 62, "Arrives from", 11.5, True, QUIET)
    f.text(274, 62, "Processing step", 11.5, True, QUIET)
    f.text(676, 62, "Writes to", 11.5, True, QUIET)
    for i, (a, b, c) in enumerate(rows):
        y = 72 + i * 58
        f.box(24, y, 226, 46, a, [], GREY_FILL, GREY_STROKE, name_size=11.5)
        f.box(274, y, 380, 46, b, [], CYAN_FILL, CYAN_STROKE, ink=NAVY, name_size=11.5)
        f.box(676, y, 200, 46, c, [], WHITE, LBLUE_STROKE, name_size=11.5)
        f.line(f"M250 {y + 23} L272 {y + 23}")
        f.line(f"M654 {y + 23} L674 {y + 23}")
    f.text(24, 440, "No processing store of its own: the mapping graph, the governance graph and the event topics.", 11,
           False, QUIET)
    f.text(24, 458, "Microservices make no model calls; agents act within closed allowed actions and pass evaluate-decision.",
           11, False, QUIET)
    f.save(OUT + "pr.svg")


def outbound():
    f = Fig(900, 420, "Outbound: the twelve-step request path, run once per turn")
    steps = [("1 Receive", "search-gateway", 0), ("2 Persona", "resolve-persona", 1), ("3 Terms", "map-to-holons", 1),
             ("4 Job", "map-to-jobs", 1), ("5 Retrieve", "mapping graph", 1), ("6 Compute", "decision-api", 2),
             ("7 Rank", "rank-context", 1), ("8 Draft", "generate-answer", 0), ("9 Check", "circuit breaker", 2),
             ("10 Verdict", "RDSG stages", 2), ("11 Record", "record-answer", 3), ("12 Learn", "human review", 3)]
    pal = [(LBLUE_FILL, LBLUE_STROKE), (CYAN_FILL, CYAN_STROKE), (GOV_FILL, GOV_STROKE), (SPINE_FILL, SPINE_STROKE)]
    w, gap = 132, 12
    for i, (n, s, k) in enumerate(steps):
        r, c = divmod(i, 6)
        x = 24 + c * (w + gap) if r == 0 else 24 + (5 - c) * (w + gap)
        y = 60 + r * 120
        f.box(x, y, w, 62, n, [s], pal[k][0], pal[k][1], ink=NAVY, name_size=12.5, line_size=10.5)
        if i and i != 6:
            if r == 0:
                f.line(f"M{x - gap} {y + 31} L{x - 1} {y + 31}")
            else:
                f.line(f"M{x + w + gap} {y + 31} L{x + w + 1} {y + 31}")
    f.line(f"M{24 + 5 * (w + gap) + w / 2} 122 L{24 + 5 * (w + gap) + w / 2} 178")
    for i, (lab, k) in enumerate([("Front doors", 0), ("Context engine", 1), ("Governance spine", 2), ("Telemetry, learning", 3)]):
        f.rect(24 + i * 214, 282, 18, 14, pal[k][0], pal[k][1], rx=3)
        f.text(50 + i * 214, 294, lab, 11.5, False, QUIET)
    f.box(24, 316, 852, 56, "Released knowledge only: SKL core, domains, lexicons, mapping graphs, governance graph",
          ["Entitlements filter first; persona tailors second; verdict PASS, COMPLY, FREEZE or HALT before anything is returned"],
          WHITE, GREY_STROKE, name_size=12, line_size=10.5)
    f.text(24, 400, "Swapping a model, store, channel or approval tool changes one step's implementation, not the contract.",
           11, False, QUIET)
    f.save(OUT + "ou.svg")


def downstream():
    f = Fig(900, 470, "Downstream: author in the SKL, compile for consumers")
    f.box(24, 56, 852, 54, "SKL (authority)", ["terms, metrics over term URIs, rules, personas, golden questions, bindings"],
          CYAN_FILL, CYAN_STROKE, ink=NAVY)
    f.box(24, 128, 852, 44, "Semantic services facade", ["ten services; the only way to the graph"], LBLUE_FILL, LBLUE_STROKE,
          name_size=12.5, line_size=10.5)
    f.line("M450 110 L450 126")
    paths = [("Push", "CI/CD release train, 8 stages"), ("Notify", "broker events, then pull"),
             ("Pull", "facade calls at request time")]
    for i, (n, l) in enumerate(paths):
        x = 24 + i * 290
        f.box(x, 192, 272, 50, n, [l], WHITE, BLUE, name_size=12.5, line_size=10.5)
        f.line(f"M{x + 136} 172 L{x + 136} 190")
    cons = [("Snowflake", ["semantic views,", "policies, roles"]), ("Cortex Agents", ["agent specs,", "custom tools"]),
            ("LLM mesh", ["model entitlements,", "redaction rules"]), ("LangSmith", ["datasets, prompts;", "traces back"]),
            ("Visier", ["second target,", "same release"])]
    for i, (n, ls) in enumerate(cons):
        x = 24 + i * 172
        f.box(x, 270, 160, 70, n, ls, GREY_FILL, GREY_STROKE, name_size=12.5, line_size=10.5)
    f.line("M450 242 L450 268")
    f.box(24, 366, 852, 56, "Return loop: one door for change",
          ["drift, Autopilot edits, failed evaluations and analyst proposals become change requests; traces become evidence"],
          WHITE, GOV_STROKE, dash=True, name_size=12, line_size=10.5)
    f.line("M860 340 L860 364", arrow=True)
    f.text(24, 452, "Nothing is authored in a consumer. A difference on read-back is drift, corrected in the SKL.", 11, False,
           QUIET)
    f.save(OUT + "ds.svg")


inbound(); processing(); outbound(); downstream()
