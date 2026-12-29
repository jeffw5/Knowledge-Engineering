import subprocess, html
OUT = "/home/claude/voc/fig"
F = "font-family='Helvetica, Arial, sans-serif'"
INK, MUTED, LINE = "#1f2933", "#52606d", "#9aa5b1"
BLUE, BLUEF = "#1d4e89", "#e8f0fa"; TEAL, TEALF = "#0f766e", "#e6f4f1"; AMB, AMBF = "#9a5b00", "#fdf3e1"; GRY = "#f4f5f7"; PUR, PURF = "#5b3a8c", "#f0ebf8"
def box(x, y, w, h, title, sub="", stroke=BLUE, fill=BLUEF, r=8, ts=14):
    s = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}' stroke-width='1.5'/>"
    lines = title.split("\n"); ty = y + h/2 - (len(lines)-1)*9 - (7 if sub else 0) + 5
    for i, l in enumerate(lines):
        s += f"<text x='{x+w/2}' y='{ty+i*18}' text-anchor='middle' {F} font-size='{ts}' font-weight='600' fill='{INK}'>{html.escape(l)}</text>"
    if sub:
        for j, l in enumerate(sub.split("\n")):
            s += f"<text x='{x+w/2}' y='{ty+len(lines)*18-2+j*15}' text-anchor='middle' {F} font-size='11.5' fill='{MUTED}'>{html.escape(l)}</text>"
    return s
def arrow(x1, y1, x2, y2, label="", dash=False, lx=None, ly=None, col=LINE):
    d = " stroke-dasharray='5 4'" if dash else ""
    s = f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{col}' stroke-width='1.6' marker-end='url(#a)'{d}/>"
    if label:
        s += f"<text x='{lx if lx is not None else (x1+x2)/2}' y='{ly if ly is not None else (y1+y2)/2-5}' text-anchor='middle' {F} font-size='11' fill='{MUTED}' font-style='italic'>{html.escape(label)}</text>"
    return s
def text(x, y, t, size=12, w="400", col=MUTED, anchor="start"):
    return f"<text x='{x}' y='{y}' text-anchor='{anchor}' {F} font-size='{size}' font-weight='{w}' fill='{col}'>{html.escape(t)}</text>"
def svg(name, W, H, body, title):
    s = f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'><defs><marker id='a' markerWidth='9' markerHeight='9' refX='8' refY='4.5' orient='auto'><path d='M0,0 L9,4.5 L0,9 z' fill='{LINE}'/></marker></defs><rect width='{W}' height='{H}' fill='white'/>"
    s += text(24, 34, title, 17, "700", INK) + body + "</svg>"
    open(f"{OUT}/{name}.svg", "w").write(s)
    subprocess.run(["rsvg-convert", "-z", "2", "-o", f"{OUT}/{name}.png", f"{OUT}/{name}.svg"], check=True)

# A: VOC interview ingestion flow
b = ""
b += box(24, 66, 170, 100, "Document repository", "VOC interview\ntranscript, recording, notes", MUTED, GRY)
stages = [("Receive and\nlocate", "receive-request\nlocate-asset"), ("Access and\nextract", "access-asset\nextract-asset"),
          ("Screen", "personal data\nand consent"), ("Map to the\ninquiry template", "4-D phases,\nnotes, excerpts"),
          ("Code jobs and\nresolve parties", "jobs, steps, outcomes;\nperson, org, title, role"),
          ("Validate, package\nand load", "SHACL shapes;\none graph per class")]
x = 230
for i, (t, sub) in enumerate(stages):
    b += box(x, 66, 150, 100, t, sub, TEAL, TEALF, ts=13)
    b += arrow(x - 34 if i else 196, 116, x - 2, 116)
    x += 184
b += text(230, 192, "VOC Interview Ingestion: an inbound semantic service (planned). People review the coding before the load.", 12, "400", MUTED)
b += box(230, 210, 1070, 210, "", "", BLUE, "#fbfcfe")
b += text(246, 234, "GraphDB repository instances-customer-360: one named graph per class, https://www.insperity.com/graph/customer-360/{class}", 12.5, "600", BLUE)
gs = ["voice-of-the-customer-\ninterview", "persona-interview", "person", "organization", "title", "role", "job", "job-step", "desired-outcome", "persona"]
for i, g in enumerate(gs):
    gx = 246 + (i % 5) * 210; gy = 252 + (i // 5) * 80
    b += box(gx, gy, 196, 64, g, "", BLUE if g != "persona" else PUR, BLUEF if g != "persona" else PURF, ts=12.5)
b += arrow(1178, 168, 1178, 208)
b += box(24, 250, 170, 130, "SKL Core\nand modules", "types every instance:\ncore, appreciative inquiry,\npersona registry", AMB, AMBF, ts=13)
b += arrow(196, 315, 244, 315, "", True)
b += text(24, 450, "The VOC interview document stays in its repository; its IRI is the key every other instance graph links to. The persona graph is assembled by the Persona Registry assembly service.", 12)
svg("fig-a-voc-ingestion", 1324, 470, b, "Figure A. VOC interview ingestion into the Customer 360 instance graphs")

# B: instance graph model around the VOC interview IRI
b = ""
N = {}
def node(k, x, y, t, sub, c=BLUE, f=BLUEF, w=190, h=58):
    global b; N[k] = (x, y, w, h); b += box(x, y, w, h, t, sub, c, f, ts=13)
def link(a, c, lab, side="h", dash=False):
    global b
    ax, ay, aw, ah = N[a]; cx, cy, cw, ch = N[c]
    if side == "h":
        if cx > ax: x1, x2 = ax + aw, cx
        else: x1, x2 = ax, cx + cw
        b += arrow(x1, ay + ah/2, x2, cy + ch/2, lab, dash)
    else:
        if cy > ay: y1, y2 = ay + ah, cy
        else: y1, y2 = ay, cy + ch
        b += arrow(ax + aw/2, y1, cx + cw/2, y2, lab, dash, lx=(ax+aw/2+cx+cw/2)/2 + 6, ly=(y1+y2)/2)
node("voc", 470, 70, "VOC interview", "ai:voice-of-the-customer-interview\nVOC-0001", TEAL, TEALF, 240, 66)
node("pint", 470, 210, "Persona interview", "ai:persona-interview", TEAL, TEALF, 240)
node("note", 860, 210, "Notes and excerpts", "4-D phase; evidence for", TEAL, TEALF, 220)
node("pi", 60, 210, "Persona instance", "pr:persona-instance", PUR, PURF, 220)
node("person", 470, 350, "Person", "core:person (opaque IRI)", BLUE, BLUEF, 240)
node("org", 860, 350, "Organization", "core:organization", BLUE, BLUEF, 220)
node("title", 470, 480, "Title", "core:title (shared)", AMB, AMBF, 240)
node("role", 860, 480, "Role", "core:role (one bearer)", AMB, AMBF, 220)
node("job", 60, 350, "Job", "core:job · functional, emotional", BLUE, BLUEF, 220)
node("step", 60, 480, "Job step", "core:job-step", BLUE, BLUEF, 220)
node("out", 60, 610, "Desired outcome", "core:desired-outcome", BLUE, BLUEF, 220)
link("pint", "voc", "ai:isRecordedIn", "v"); link("pint", "note", "ai:hasInterviewNote"); link("pint", "pi", "ai:interviewsPersonaInstance")
link("pint", "person", "ai:hasInterviewee", "v"); link("person", "org", "core:memberOf"); link("person", "title", "core:hasTitle", "v")
b += arrow(710, 394, 860, 506, "core:hasRole", lx=770, ly=440)
link("title", "role", "core:signifiesRole")
link("pi", "job", "core:performsJob", "v"); link("job", "step", "core:hasStep", "v"); link("step", "out", "core:hasOutcome", "v")
b += arrow(176, 208, 560, 138, "pr:isAssembledFrom", lx=330, ly=158)
b += arrow(282, 250, 468, 372, "pr:representsPerson", lx=380, ly=300)
b += arrow(1000, 410, 1000, 478, "", True); b += text(1010, 450, "core:hasRole", 11)
b += arrow(712, 262, 858, 362, "ai:speaksFor", lx=812, ly=300)
b += box(470, 610, 610, 64, "", "", MUTED, GRY)
b += text(486, 634, "Instance IRIs: https://www.insperity.com/resource/customer-360/{class}/{id}", 12, "600", INK)
b += text(486, 655, "VOC-0001, VOC-0001-j1, VOC-0001-j1-s1, VOC-0001-j1-s1-o1; shared titles such as title/payroll-manager", 11.5)
svg("fig-b-instance-graph-model", 1120, 700, b, "Figure B. The Customer 360 instance graph model, keyed on the VOC interview IRI")

# C: Persona Registry as an assembly
b = ""
parts = [("VOC interview", "isAssembledFrom"), ("Person", "representsPerson"), ("Organization", "representsOrganization"),
         ("Title at interview", "includesTitle"), ("Customer role", "includesRole"), ("Profile attributes", "hasProfileAttribute"),
         ("Jobs, steps, outcomes", "performsJob · hasStep · hasOutcome")]
for i, (p, rel) in enumerate(parts):
    y = 70 + i * 66
    b += box(24, y, 220, 50, p, "", BLUE, BLUEF, ts=13)
    b += arrow(246, y + 25, 452, 290, "", False)
    b += text(256, y + 20, "pr:" + rel if not rel.startswith("performs") else "core:" + rel, 11)
b += box(456, 220, 250, 140, "Persona instance", "one per VOC interview\nlinks to its parts by IRI\ncopies none of them\nstatus Draft · Active · Retired", PUR, PURF)
b += text(470, 388, "Persona Registry: graph /graph/customer-360/persona", 12, "600", PUR)
b += text(470, 406, "Type: pr:hasPersonaType (PEO benchmark persona)", 11.5)
b += text(470, 423, "Category: pr:hasPersonaCategory (reserved, later)", 11.5)
uses = [("Outcome-driven analysis", "JTBD: importance and\nsatisfaction per outcome"), ("Value gap", "from the customer's\npoint of view"),
        ("Pin into the REG", "outcome level of the\nRequirements Engineering Graph")]
for i, (t, s2) in enumerate(uses):
    y = 120 + i * 110
    b += box(820, y, 230, 80, t, s2, TEAL, TEALF, ts=13)
    b += arrow(708, 290, 818, y + 40)
b += text(24, 560, "The assembly service reads the instance graphs, writes one persona instance and records the run (pr:persona-assembly, pr:usedPart) for provenance.", 12)
svg("fig-c-persona-registry-assembly", 1080, 585, b, "Figure C. The Persona Registry as an assembly of parts from the instance graphs")

# D: Title and Role mapped to Person and Organization
b = ""
N.clear()
node("party", 440, 70, "Party", "core:party · BFO object", MUTED, GRY, 220)
node("person", 220, 200, "Person", "core:person", BLUE, BLUEF, 200)
node("org", 680, 200, "Organization", "core:organization", BLUE, BLUEF, 200)
node("role", 220, 380, "Role", "core:role · BFO role\nborne by one party", AMB, AMBF, 220, 70)
node("title", 680, 380, "Title", "core:title · BFO GDC\nshared designation", AMB, AMBF, 220, 70)
b += arrow(320, 198, 500, 130, "subClassOf", dash=True, lx=390, ly=158); b += arrow(780, 198, 600, 130, "subClassOf", dash=True, lx=712, ly=158)
b += arrow(560, 130, 330, 378, "", False); b += text(330, 290, "core:hasRole / roleOf", 12, "600", AMB)
b += arrow(560, 130, 790, 378, "", False); b += text(640, 290, "core:hasTitle / titleOf", 12, "600", AMB)
b += arrow(678, 415, 442, 415, "core:signifiesRole")
b += box(220, 500, 220, 70, "Core role taxonomy 0.2.0", "customer · internal · external", AMB, "white", ts=12.5)
b += box(680, 500, 220, 70, "Core title taxonomy 0.1.0", "executive · management · professional\nadministrative · owner", AMB, "white", ts=12.5)
b += arrow(330, 498, 330, 452, "dcterms:subject", dash=True, lx=380, ly=480); b += arrow(790, 498, 790, 452, "dcterms:subject", dash=True, lx=840, ly=480)
b += text(24, 610, "Domain of hasRole and hasTitle is core:party, so both reach person and organization the same way. Ontology Core 0.2.0.", 12)
svg("fig-d-title-role-party", 1000, 630, b, "Figure D. Title mapped to person and organization the way role is")
print("ok")
