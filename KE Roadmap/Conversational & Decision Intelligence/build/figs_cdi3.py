"""Figures 7 and 8 of the C&DI Solution Architecture v3.0 (c4, c5).

Usage: python3 figs_cdi3.py <outdir>   -> writes c4.svg, c5.svg (convert with ImageMagick: convert -density 220)
Style matches the master's figlib: Liberation Sans, #1F2937 ink, #2F6DB5 blue, #0B1F5C navy.
"""
import sys
from xml.sax.saxutils import escape

INK, QUIET, LINE = "#1F2937", "#4B5563", "#D1D5DB"
BLUE, LBLUE_F, NAVY = "#2F6DB5", "#E3EEFB", "#0B1F5C"
GREEN_F, GREEN_S = "#E6F4EA", "#8CC79C"
GREY_F = "#F7F8FA"
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


class Fig:
    def __init__(self, w, h, title):
        self.w, self.h, self.p = w, h, []
        self.title = title

    def rect(self, x, y, w, h, fill, stroke, sw=1.25, rx=8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=11.5, bold=False, fill=INK, anchor="middle"):
        b = ' font-weight="700"' if bold else ""
        self.p.append(f'<text x="{x}" y="{y}" font-size="{size}"{b} fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')

    def arrow(self, x1, y1, x2, y2, color=QUIET):
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.4" marker-end="url(#a)"/>')

    def box(self, x, y, w, h, name, lines, fill="#FFFFFF", stroke=LINE, sw=1.25, size=12.5):
        self.rect(x, y, w, h, fill, stroke, sw)
        n = len(lines)
        top = y + h / 2 - (n * 14.5) / 2 + 4
        self.text(x + w / 2, top, name, size, True)
        for i, l in enumerate(lines):
            self.text(x + w / 2, top + 15 * (i + 1), l, 10.5, False, QUIET)

    def save(self, path):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="Liberation Sans, Arial, Helvetica, sans-serif"><rect width="100%" height="100%" fill="#FFFFFF"/>'
                f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{QUIET}"/></marker></defs>')
        open(path, "w", encoding="utf8").write(head + "".join(self.p) + "</svg>")


def c4():
    f = Fig(782, 560, "Five profiles, one SUDA contract")
    X0, LW, CW, G = 24, 118, 150, 4
    phases = [("Sense", "G-S"), ("Understand", "G-U"), ("Decide", "G-D"), ("Act", "G-A1 to G-A4")]
    for i, (p, g) in enumerate(phases):
        x = X0 + LW + G + i * (CW + G)
        f.rect(x, 24, CW, 40, NAVY, NAVY, 1, 6)
        f.text(x + CW / 2, 42, p, 13, True, "#FFFFFF")
        f.text(x + CW / 2, 57, "exit gate " + g, 10.5, False, "#DCE6F5")
    rows = [
        ("Intake", "inbound", [["receive-request,", "capture-session, access,", "extract, screen-asset"],
                                ["profile-asset;", "governance-agent,", "mapping-agent"],
                                ["inbound-orchestration-", "agent: approved or", "reused route plan"],
                                ["transform, validate-graph,", "package, load-graph,", "register-asset"]]),
        ("Curation", "processing", [["catalog, release or", "feedback event;", "decide-access"],
                                     ["extract-, match-candidates;", "vocabulary-, mapping-,", "impact-agent"],
                                     ["triage sets the approver;", "release-agent proposes;", "people decide (FREEZE)"],
                                     ["write-labels, register-", "mapping, validate-,", "publish-release"]]),
        ("Publish", "outbound", [["release event;", "target registered"],
                                  ["subscription-agent:", "who is concerned,", "what breaks"],
                                  ["release-agent;", "notice before a", "breaking change"],
                                  ["project-release, parity,", "adapter publish,", "reconcile-target"]]),
        ("Conversation", "outbound serve", [["search-gateway,", "submit-turn;", "resolve-persona"],
                                             ["reverse-engineer-prompt,", "map-to-holons, -jobs,", "score-relevancy (Dr)"],
                                             ["outbound-orchestration-", "agent; query-planning-,", "federation-agent"],
                                             ["retrieve, decision-api,", "generate-answer,", "record-answer"]]),
        ("Decision", "DI profile", [["invoke-decision,", "report-event; service", "persona from trigger"],
                                     ["situation, rules in force,", "desired outcome;", "impact-agent"],
                                     ["Cynefin context, K class,", "options in a sim graph", "within authority"],
                                     ["recommend, hold or act;", "authorize-action;", "receipt"]]),
    ]
    y = 72
    RH = 66
    for name, tier, cells in rows:
        f.rect(X0, y, LW, RH, LBLUE_F, BLUE, 1.25, 6)
        f.text(X0 + LW / 2, y + RH / 2 - 2, name, 13, True)
        f.text(X0 + LW / 2, y + RH / 2 + 14, tier, 10.5, False, QUIET)
        for i, lines in enumerate(cells):
            x = X0 + LW + G + i * (CW + G)
            f.rect(x, y, CW, RH, "#FFFFFF", LINE, 1.1, 6)
            top = y + RH / 2 - (len(lines) * 14) / 2 + 10
            for j, l in enumerate(lines):
                f.text(x + CW / 2, top + 14 * j, l, 10.5, False, INK)
        y += RH + G
    W = LW + 4 * (CW + G)
    y += 6
    f.rect(X0, y, W, 44, "#FFFFFF", NAVY, 1.6, 6)
    f.text(X0 + W / 2, y + 19, "AI circuit breaker: evaluate-decision at every gate of every profile", 12.5, True, NAVY)
    f.text(X0 + W / 2, y + 35, "six verdicts (PASS, LOOP, CLARIFY, COMPLY, FREEZE, HALT); tolerances held by reference; grounding-agent and audit-answer at G-A3",
           10.5, False, QUIET)
    y += 50
    f.rect(X0, y, W, 40, GREY_F, LINE, 1.25, 6)
    f.text(X0 + W / 2, y + 17, "Common to every holon", 12, True)
    f.text(X0 + W / 2, y + 32, "decide-access · track-request · record-usage · exception-agent · resilience-agent · governance-agent · PROV-O trace",
           10.5, False, QUIET)
    y += 46
    f.rect(X0, y, W, 40, GREEN_F, GREEN_S, 1.25, 6)
    f.text(X0 + W / 2, y + 17, "SKL releases pinned in Sense", 12, True)
    f.text(X0 + W / 2, y + 32, "core and domain · lexicons · mapping graph · governance graph · SSOT rules, tolerances, trigger rules, route plans",
           10.5, False, QUIET)
    f.h = y + 52
    f.save(OUT + "/c4.svg")


def c5():
    f = Fig(780, 560, "Profiles joined by events")

    def arr(pts, label=None, lx=0, ly=0, anchor="middle", lines=None):
        d = " ".join(f"{x},{y}" for x, y in pts)
        f.p.append(f'<polyline points="{d}" fill="none" stroke="{QUIET}" stroke-width="1.5"/>')
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        L, Wd = 9, 4.5
        bx, by = x2 - L * math.cos(a), y2 - L * math.sin(a)
        px, py = -math.sin(a) * Wd, math.cos(a) * Wd
        f.p.append(f'<polygon points="{x2},{y2} {bx+px:.1f},{by+py:.1f} {bx-px:.1f},{by-py:.1f}" fill="{QUIET}"/>')
        for i, t in enumerate(lines or ([label] if label else [])):
            f.text(lx, ly + 13 * i, t, 10.5, False, QUIET, anchor)

    f.rect(24, 20, 732, 34, "#FFFFFF", NAVY, 1.4, 6)
    f.text(390, 42, "Every holon is gated by the breaker; a FREEZE or HALT on an intake pauses its source (resilience-agent)", 11.5, True, NAVY)
    f.box(30, 90, 170, 90, "Intake holon", ["inbound: one asset, one", "session or one source run"], LBLUE_F, BLUE)
    f.box(305, 90, 170, 90, "Curation holon", ["processing: one change,", "release or learning update"], LBLUE_F, BLUE)
    f.box(580, 90, 170, 90, "Publish holon", ["outbound: one target,", "one release"], LBLUE_F, BLUE)
    f.box(305, 320, 170, 90, "Conversation holons", ["outbound serve:", "turn and session"], LBLUE_F, BLUE)
    f.box(580, 320, 170, 90, "Decision holon", ["case, started by a", "request or an event"], LBLUE_F, BLUE)
    f.box(580, 470, 170, 66, "Event sources", ["systems of record, schedules,", "metric limits, rule dates"], "#F3F4F6", LINE, 1.25, 12)
    arr([(200, 115), (305, 115)], "catalog event", 252, 108)
    arr([(305, 158), (200, 158)], lines=["release event:", "re-ingest (loop 1)"], lx=252, ly=174)
    arr([(475, 115), (580, 115)], "release event", 527, 108)
    arr([(580, 158), (475, 158)], lines=["drift: change", "request"], lx=527, ly=174)
    arr([(360, 180), (360, 320)], lines=["release pinned", "from next turn"], lx=352, ly=246, anchor="end")
    arr([(420, 320), (420, 180)], lines=["flags, clarified", "terms, value gaps"], lx=428, ly=278, anchor="start")
    arr([(475, 345), (580, 345)], "invoke-decision", 527, 338)
    arr([(580, 388), (475, 388)], "opens a conversation", 527, 404)
    arr([(665, 470), (665, 410)], "trigger rule", 673, 444, anchor="start")
    arr([(640, 320), (640, 230), (450, 230), (450, 180)], lines=["impact case: hold", "or release a change"], lx=545, ly=209)
    f.save(OUT + "/c5.svg")


c4()
c5()
print("ok")
