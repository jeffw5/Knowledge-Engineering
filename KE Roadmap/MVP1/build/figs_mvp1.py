"""Figures for the MVP1 Solution Architecture (c1 to c3), drawn with figlib in the Semantic Architecture palette.

Usage: python3 figs_mvp1.py <figlib dir> <out dir>
"""
import sys

sys.path.insert(0, sys.argv[1])
from figlib import (Fig, INK, QUIET, EDGE, GREY_FILL, GREY_STROKE, CYAN_FILL, CYAN_STROKE, LBLUE_FILL,
                    LBLUE_STROKE, GOV_FILL, GOV_STROKE, NAVY, BLUE, SPINE_FILL, SPINE_STROKE, WHITE)

OUT = sys.argv[2].rstrip("/") + "/"


def c1():
    f = Fig(900, 640, "MVP1: a light scaffold between AI and the systems of record")
    # consumers
    f.rect(24, 52, 852, 92, GREY_FILL, GREY_STROKE)
    f.text(40, 74, "AI and consumers", 12, True, QUIET)
    for i, (n, l) in enumerate([("HR360 agent", "the MVP1 consumer"), ("Compass", "AI layer"),
                                ("Copilot and other LLMs", "agents built later"), ("Operations Workbench", "32 measures")]):
        f.box(40 + i * 208, 84, 196, 50, n, [l], WHITE, BLUE if i == 0 else GREY_STROKE, sw=2 if i == 0 else 1.25)
    # MCP
    f.box(24, 160, 852, 44, "MCP layer", ["search facade, decision-api and persona tools: AI never reads the graph directly"],
          LBLUE_FILL, LBLUE_STROKE)
    f.line("M450 144 L450 158")
    f.line("M450 204 L450 220")
    # SKL
    f.rect(24, 222, 852, 236, CYAN_FILL, CYAN_STROKE, 1.6)
    f.text(40, 246, "Semantic knowledge layer (SKL)", 14, True, NAVY)
    cols = [("Inbound", ["receive, screen,", "map, register"]),
            ("Processing", ["validate, decide,", "resolve persona"]),
            ("Outbound", ["search, assemble,", "ground, record"])]
    for i, (n, ls) in enumerate(cols):
        f.box(40 + i * 280, 258, 260, 70, n, ls, WHITE, CYAN_STROKE)
    f.line("M300 293 L318 293")
    f.line("M580 293 L598 293")
    f.box(40, 342, 820, 46, "RDF store (governed graph)",
          ["core, unifying, legal-norm and benefits ontologies · 40 SSOT items · 12 personas"], WHITE, CYAN_STROKE)
    f.box(40, 398, 400, 48, "Benefits vector partition", ["released content only"], WHITE, CYAN_STROKE)
    f.box(460, 398, 400, 48, "AI circuit breaker", ["grounding check per claim, breaker per domain"], WHITE,
          GOV_STROKE)
    # API
    f.box(24, 474, 852, 44, "API layer", ["how the scaffold reaches the systems of record"],
          LBLUE_FILL, LBLUE_STROKE)
    f.line("M450 458 L450 472", both=True)
    f.line("M450 518 L450 534", both=True)
    f.rect(24, 536, 852, 70, GREY_FILL, GREY_STROKE)
    f.text(40, 558, "Systems of record", 12, True, QUIET)
    for i, n in enumerate(["SAP (ERP)", "Salesforce (CRM)", "SharePoint (CMS)", "Workday (HCM)", "PEO products",
                           "Third-party tools"]):
        f.box(40 + i * 139, 566, 131, 32, n, [], WHITE, GREY_STROKE, name_size=11)
    f.text(24, 628, "MVP1 loads extracts and documents through inbound services; live connectors through the API layer come in MVP2.",
           11, False, QUIET)
    f.save(OUT + "c1.svg")


def c2():
    f = Fig(900, 470, "One governed answer: benefits sources in, a traced answer out")
    f.rect(24, 52, 250, 380, GREY_FILL, GREY_STROKE)
    f.text(40, 76, "Inbound sources (MVP1)", 12, True, QUIET)
    for i, n in enumerate(["Plan documents and SPDs", "FAQs, regulatory references", "Client plan selections",
                           "Workday / HRScale benefits", "Payroll deduction codes", "Recordkeeper feed",
                           "De-identified HR360 logs"]):
        f.box(40, 88 + i * 46, 218, 36, n, [], WHITE, GREY_STROKE, name_size=11.5)
    f.line("M274 240 L300 240")
    f.box(302, 52, 170, 380, "SKL", ["synthetic or", "de-identified data", "only", "", "shapes C-01 to C-12", "rules R-01 to R-14",
                                       "calculations", "K-01 to K-08", "", "tenant tag,", "provenance and", "classification",
                                       "on every asset"], CYAN_FILL, CYAN_STROKE, ink=NAVY)
    steps = [("1  HR360 resolves persona and intent", "persona from identity, never from the prompt"),
             ("2  MCP call to the search facade", "contract agreed by week 4 (12.1)"),
             ("3  Entitlement filter (R-13), then search", "decision-api for rules and calculations"),
             ("4  Assemble, ground every claim", "circuit breaker per domain"),
             ("5  Record the answer", "PROV-O trace and measures")]
    for i, (n, l) in enumerate(steps):
        y = 52 + i * 78
        f.box(500, y, 376, 62, n, [l], WHITE, BLUE if i in (2, 3) else GREY_STROKE, align="left")
        if i:
            f.line(f"M688 {y - 16} L688 {y - 2}")
    f.line("M472 240 L498 240", both=True)
    f.text(24, 456, "Steps 2 to 5 run in the SKL's outbound services; HR360 owns step 1 and shows the answer.", 11, False,
           QUIET)
    f.save(OUT + "c2.svg")


def c3():
    f = Fig(900, 430, "Twelve weeks, five gates (plan held in weeks)")
    x0, wk = 210, 53
    gates = [(2, "M-G1 Baseline"), (6, "M-G2 Keel released"), (8, "B-G0 Architecture"), (9, "M-G3 Live in test"),
             (12, "M-G4 Proof")]
    yb = 78 + 9 * 30 + 6
    for i, (w, lab) in enumerate(gates):
        x = x0 + w * wk
        f.line(f"M{x} 70 L{x} {yb}", BLUE, 1.0, dash=True, arrow=False)
    for w in range(1, 13):
        f.text(x0 + (w - 0.5) * wk, 64, f"W{w}", 11, True, QUIET, "middle")
    rows = [("NSP-01 Core ontology", [(1, 2, "CQs, ORSD"), (3, 6, "v0.5"), (7, 11, "v1.0 in stage")]),
            ("NSP-02 SSOT rules", [(3, 6, "40 SSOT items"), (7, 8, "flows, policy")]),
            ("NSP-03 Benefits intake", [(1, 2, "access"), (3, 7, "inbound flow, mappings")]),
            ("NSP-07 Benefits domain", [(1, 2, "gold set"), (3, 6, "v0.5"), (7, 11, "v1.0")]),
            ("NSP-08 Validation", [(4, 6, "validate-graph"), (7, 9, "decision-api")]),
            ("NSP-10 Grounding, breaker", [(5, 6, "thresholds"), (7, 12, "grounding, breaker, MTBH")]),
            ("NSP-12 HR360 on the SKL", [(3, 4, "facade"), (5, 9, "gold set end to end"), (10, 12, "live demo")]),
            ("NSP-21 Ops Workbench", [(4, 5, "32 measures"), (6, 9, "review, queue")]),
            ("Seeds: 04, 05, 06, 13, 15, 16", [(1, 8, "naming, personas, council, legal norms, MCP path")])]
    for r, (name, bars) in enumerate(rows):
        y = 78 + r * 30
        f.text(24, y + 17, name, 11.5, r < 8, INK if r < 8 else QUIET)
        for a, b, lab in bars:
            seed = r == 8
            f.rect(x0 + (a - 1) * wk + 2, y + 4, (b - a + 1) * wk - 4, 20, GREY_FILL if seed else CYAN_FILL,
                   GREY_STROKE if seed else CYAN_STROKE, rx=4)
            f.text(x0 + (a - 1) * wk + 8, y + 18, lab, 10.5, False, NAVY, maxw=(b - a + 1) * wk - 12)
    for i, (w, lab) in enumerate(gates):
        x = x0 + w * wk
        f.diamond(x, yb + 10, 7, BLUE)
        f.text(x, yb + 32 + (i % 2) * 15, lab, 11, True, BLUE, "end" if w == 12 else "middle")
    f.text(24, 420, "Gate weeks from the HSGA PLM tracker. Blue bars: the eight core projects; grey bar: the six seed projects.", 11, False,
           QUIET)
    f.save(OUT + "c3.svg")


c1(); c2(); c3()
