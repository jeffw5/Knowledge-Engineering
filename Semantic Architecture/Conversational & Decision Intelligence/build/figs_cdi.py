"""Figures for the C&DI Solution Architecture (SUDA holon edition)."""
import subprocess
import sys
sys.path.insert(0, "/home/claude/hsga/figs")
from figlib import *

OUT = "/home/claude/cdi/media/"
RED = "#B03A2E"
AMBER_F, AMBER_S = "#FBF1D9", "#D9B25A"
RED_F, RED_S = "#FBEAE8", "#E3A39B"
GREEN_F, GREEN_S = "#E6F4EA", "#8CC79C"


def holon():
    f = Fig(760, 470, "One SUDA holon: four phases, a gate at every boundary, one verdict")
    # envelope band
    f.rect(24, 52, 712, 34, GOV_FILL, GOV_STROKE, 1, rx=6)
    f.text(380, 74, "State envelope: identity, persona, releases, meaning, slices, plan and budget, gate results, output",
           11.5, False, INK, "middle", maxw=700)
    phases = [("Sense", ["identity, tenant,", "entitlement, releases"], "G-S"),
              ("Understand", ["terms to SKL concepts,", "slices, governed links"], "G-U"),
              ("Decide", ["two-axis routing,", "plan, budgets, K class"], "G-D"),
              ("Act", ["retrieve, generalize,", "draft, release"], "G-A1 to G-A4")]
    X = [24, 206, 388, 570]
    for (name, lines, gate), x in zip(phases, X):
        f.box(x, 110, 166, 84, name, lines, LBLUE_FILL, LBLUE_STROKE, name_size=14)
        if x < 570:
            f.diamond(x + 166 + 8, 152, 8, NAVY)
        f.text(x + 83, 214, gate, 11.5, True, NAVY, "middle", maxw=160)
    for x in X[:-1]:
        pass
    # breaker
    f.rect(24, 232, 712, 50, "#FFFFFF", NAVY, 1.4, rx=6)
    f.text(380, 253, "AI circuit breaker (separate service): checks every gate against SSOT tolerances held by reference",
           12, True, NAVY, "middle", maxw=700)
    f.text(380, 271, "The generating agent never sees a tolerance; scores are calibrated, not self-reported", 11, False, QUIET,
           "middle", maxw=700)
    # verdicts
    vs = [("PASS", "next step or release", GREEN_F, GREEN_S),
          ("LOOP", "re-enter a named step; delta only", LBLUE_FILL, LBLUE_STROKE),
          ("COMPLY", "answer with an obligation", CYAN_FILL, CYAN_STROKE),
          ("CLARIFY", "ask the person one question", AMBER_F, AMBER_S),
          ("FREEZE", "hold for a person to decide", RED_F, RED_S),
          ("HALT", "stop; nothing released", "#F3D6D2", RED)]
    f.text(24, 312, "Six verdicts, ordered by severity; the most severe verdict of any gate or child holon wins", 12, True,
           INK, maxw=712)
    for i, (v, s, fill, st) in enumerate(vs):
        x = 24 + i * 120
        f.box(x, 324, 112, 58, v, [s] if len(s) < 19 else [s[:s.rfind(' ', 0, 19)], s[s.rfind(' ', 0, 19) + 1:]],
              fill, st, name_size=12.5, line_size=10)
    f.text(24, 412, "Levels: turn, session, case (decision) and stream. A child holon inherits tenant, persona and", 11.5, False,
           QUIET, maxw=712)
    f.text(24, 428, "releases, may only narrow them, and receives a share of the parent's budget. Every holon writes one PROV-O",
           11.5, False, QUIET, maxw=712)
    f.text(24, 444, "trace that names its children, so one query walks the whole tree.", 11.5, False, QUIET, maxw=712)
    f.save(OUT + "c1.svg")


def sequence():
    lanes = ["Caller", "Invocation", "Sense", "Understand", "SKL", "Decide", "Act", "Breaker"]
    W = 760
    f = Fig(W, 700, "Sequence: a cross-domain turn with one clarification and one delta re-entry")
    x0, dx = 60, 92
    X = [x0 + i * dx for i in range(len(lanes))]
    for x, l in zip(X, lanes):
        f.rect(x - 44, 48, 88, 30, LBLUE_FILL if l not in ("Breaker", "SKL", "Caller") else
               (GOV_FILL if l == "SKL" else ("#FFFFFF" if l == "Breaker" else GREY_FILL)),
               NAVY if l == "Breaker" else LBLUE_STROKE, 1.2, rx=5)
        f.text(x, 67, l, 10.5, True, INK, "middle", maxw=84)
        f.parts.append(f'<path d="M{x} 78V672" stroke="#D5DBE1" stroke-width="1" stroke-dasharray="3 3"/>')
    I = {l: i for i, l in enumerate(lanes)}
    y = [96]

    def msg(a, b, s, dash=False, color=EDGE):
        xa, xb = X[I[a]], X[I[b]]
        yy = y[0]
        f.line(f"M{xa} {yy}H{xb + (-4 if xb > xa else 4)}", color, 1.2, dash)
        lx = min(xa, xb) + 6
        n0 = len(f.parts)
        if lx + est_width(s, 9.5, False) > W - 40:
            f.text(xa - 6, yy - 4, s, 9.5, False, INK, "end", maxw=xa - 10)
        else:
            f.text(lx, yy - 4, s, 9.5, False, INK)
        f.parts[n0] = f.parts[n0].replace("<text ", '<text stroke="#FFFFFF" stroke-width="3" paint-order="stroke" ', 1)
        y[0] += 26

    def note(lane, s, color=NAVY):
        x = X[I[lane]]
        f.text(x - 8, y[0] - 2, s, 9.5, True, color, "end", maxw=x - 20)
        y[0] += 20

    msg("Caller", "Invocation", "turn: stimulus, identity, tenant")
    msg("Invocation", "Sense", "envelope, pinned releases")
    msg("Sense", "Breaker", "G-S")
    note("Breaker", "PASS")
    msg("Sense", "Understand", "resolve terms")
    msg("Understand", "SKL", "labels, concepts, governed links")
    msg("SKL", "Understand", "IRIs, slices; two quarters match", True)
    msg("Understand", "Breaker", "G-U")
    note("Breaker", "CLARIFY: which quarter?", RED)
    msg("Breaker", "Caller", "one question with candidates; partial state kept", True, RED)
    msg("Caller", "Understand", "next turn: Q4 2026 (session holon carries concepts)")
    msg("Understand", "Breaker", "G-U")
    note("Breaker", "PASS")
    msg("Understand", "Decide", "C3 multi-domain; K0 information")
    msg("Decide", "Breaker", "G-D: plan, fan-out 2, budgets")
    note("Breaker", "PASS")
    msg("Decide", "Act", "child holons: finance slice, logistics slice")
    msg("Act", "Breaker", "G-A1 source trust per slice")
    note("Breaker", "LOOP logistics only (stale): delta re-entry", BLUE)
    msg("Act", "Breaker", "G-A1, G-A2, G-A3 grounding")
    note("Breaker", "PASS")
    msg("Act", "Breaker", "G-A4 release: most severe verdict wins")
    note("Breaker", "PASS")
    msg("Act", "Caller", "answer, citations, verdict, trace ID", True)
    f.save(OUT + "c2.svg")


def components():
    f = Fig(760, 420, "From the 6 December draft to the fabric: where each component now lives")
    rows = [("API Gateway and Session Router", "Invocation services behind the semantic services facade; session holon"),
            ("Sense Worker", "Sense phase handler; entitlement from the policy decision service"),
            ("Understand Worker", "Understand handler; label resolution against SKL releases"),
            ("Decide Planner", "Decide handler; two-axis routing (C1 to C7, Cynefin and K0 to K4)"),
            ("Act Executor", "Act handlers; Cortex and Visier as workers near the data"),
            ("Validation Matrix, Loop Controller", "AI circuit breaker as a separate service; budgets per gate"),
            ("State and Memory Store", "State envelope and session holon; PROV-O trace via outbox"),
            ("Multi-Domain Semantic Layer", "SKL: concepts, mapping graph, governance graph, SSOT rules"),
            ("Domain Adapters, Tools, Sub-Agents", "Child holons per slice; Digital Asset trust classes")]
    f.text(24, 62, "In the draft", 12, True, QUIET, maxw=240)
    f.text(300, 62, "In the SUDA holon on the Semantic Architecture fabric", 12, True, QUIET, maxw=440)
    for i, (a, b) in enumerate(rows):
        y = 74 + i * 36
        f.rect(24, y, 250, 28, GREY_FILL, GREY_STROKE, 1, rx=4)
        f.text(34, y + 19, a, 11, True, INK, maxw=232)
        f.line(f"M278 {y + 14}H296", EDGE, 1.2)
        f.rect(300, y, 436, 28, LBLUE_FILL, LBLUE_STROKE, 1, rx=4)
        f.text(310, y + 19, b, 11, False, INK, maxw=420)
    f.save(OUT + "c3.svg")


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    holon(); sequence(); components()
    for n in ("c1", "c2", "c3"):
        subprocess.run(["rsvg-convert", "-z", "2.3", OUT + n + ".svg", "-o", OUT + n + ".png"], check=True)
    for n in ("fig08", "fig11", "fig27"):
        subprocess.run(["cp", "/home/claude/hsga/figs/" + n + ".png", OUT + n + ".png"], check=True)
    print("ok")
