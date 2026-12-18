#!/usr/bin/env python3
"""Builds one named graph per program, plus the cross-program mapping graph, for the KE Roadmap.

Step 0 of the roadmap harmonization (portfolio of portfolios, Business Architecture decision B3).

Each program owns one graph and only its own IRIs:

  MVP1: HR360 on the SKL           <…/resource/delivery-roadmap/mvp1/>
  SKL semantic services baseline   <…/resource/delivery-roadmap/skl-services-baseline/>

Everything that crosses programs lives in one graph that only points at the others:

  cross-program mapping            <…/resource/delivery-roadmap/cross-program/>

The vocabulary is the existing delivery-roadmap ontology (rm:, v0.1.0, written by the Semantic Architecture
Roadmap page and read by ke_fabric/graphsync.py). This build adds a few terms (v0.2.0 additions) and SHACL shapes.
Weeks are the source of truth; dates are derived from each program's start and are informational.

Superseded for day-to-day use by the KE Roadmap app (KE Roadmap/app), which now owns these program graphs in GraphDB
and seeds itself from this module on first run. Run this script only to regenerate the step 0 report or snapshots;
its graph files would overwrite the app's edits if loaded, so the loader command refuses to run without --force.

Usage (from the repository root, or pass --root):
  python3 "KE Roadmap/build/build_program_graphs.py"            # writes KE Roadmap/graphs/*.ttl and the report
  python3 "KE Roadmap/build/build_program_graphs.py" --check    # also runs SHACL if rdflib and pyshacl are installed

Inputs (read-only):
  KE Roadmap/MVP1/data.json                                     MVP1 deliverables and register
  KE Roadmap/MVP1/MVP1_Tracker_offline.html                     newer start date, if present (embedded seed)
  KE Roadmap/MVP2/PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html   baseline tasks (via node)
  KE Roadmap/Semantic Architecture Roadmap.html                 track/package/gate reference (via node)
  KE Semantic Services/registry/catalog.json                    agent registry (components and their deliverables)
If node is not installed, the snapshots in KE Roadmap/graphs/src/ are used instead.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SKL = "https://www.insperity.com/"
RM = SKL + "ontology/delivery-roadmap/"
CORE = SKL + "ontology/core/"
RES = SKL + "resource/delivery-roadmap/"
G_MVP1 = RES + "mvp1/"
G_BASE = RES + "skl-services-baseline/"
G_XP = RES + "cross-program/"
G_SA = RES + "semantic-architecture-roadmap/"      # owned by the roadmap page; referenced, never written
G_REG = RES + "agent-registry/"                    # owned by graphsync; referenced, never written
G_SHAPES = SKL + "shapes/delivery-roadmap/"
BA = "https://enablingvalue.com/ont/ba#"           # Atlas namespace; provisional until BA decision B2 settles

PROGRAM_GRAPHS = {"mvp1": G_MVP1, "skl-services-baseline": G_BASE}
NS = {"rm": RM, "core": CORE, "xp": G_XP, "mvp1": G_MVP1, "base": G_BASE, "sa": G_SA, "reg": G_REG, "ba": BA,
      "sh": "http://www.w3.org/ns/shacl#", "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
      "rdfs": "http://www.w3.org/2000/01/rdf-schema#", "owl": "http://www.w3.org/2002/07/owl#",
      "xsd": "http://www.w3.org/2001/XMLSchema#", "skos": "http://www.w3.org/2004/02/skos/core#",
      "dcterms": "http://purl.org/dc/terms/", "prov": "http://www.w3.org/ns/prov#"}

STATUS = [("not-started", "Not started"), ("in-progress", "In progress"), ("at-risk", "At risk"),
          ("blocked", "Blocked"), ("done", "Done")]
DISC = {"DT": "Discover", "RE-P": "Define · policy", "RE-S": "Define · service and trust", "ODD": "Design",
        "KE": "Develop · knowledge", "DE": "Develop · data", "SE": "Develop · systems", "OPR": "Deliver · operations",
        "GOV": "Run · governance", "SLM": "Run · service lifecycle"}
LIFE_TO_DISC = {"Discover": "DT", "Define": "RE-S", "Design": "ODD", "Develop": "SE", "Deliver": "OPR", "Run": "SLM"}
KCLS = {"D": "dependency", "R": "risk", "A": "assumption", "X": "other-cause"}

# ---------------------------------------------------------------- MVP1 reference (from the MVP1 tracker page)
MVP1_PROJECTS = {
    "NSP-01": ("Core ontology", "Core slice"), "NSP-02": ("SSOT rules", "Core slice"),
    "NSP-03": ("Benefits data intake", "Core slice"), "NSP-04": ("Naming and personas", "Seed"),
    "NSP-05": ("Change governance", "Seed"), "NSP-06": ("Payroll concepts", "Seed"),
    "NSP-07": ("Benefits domain", "Core slice"), "NSP-08": ("Rule validation", "Core slice"),
    "NSP-10": ("Grounding and circuit breaker", "Core slice"), "NSP-12": ("HR360 on the SKL", "Core slice"),
    "NSP-13": ("Legal norms", "Seed"), "NSP-15": ("HR360 integration path", "Seed"),
    "NSP-16": ("Client concepts", "Seed"), "NSP-21": ("Operations Workbench", "Core slice")}
MVP1_TRACKS = [("S", "Semantic services"), ("G", "Governance"), ("O", "Operating model"), ("A", "HR360 agent")]
MVP1_GATES = [("M-G1", 2, "Baseline"), ("M-G2", 6, "Keel released"), ("B-G0", 8, "Architecture decided"),
              ("M-G3", 9, "Services live in test"), ("M-G4", 12, "Proof of capability")]

# ---------------------------------------------------------------- cross-program links (proposed by the architect)
# MVP1 register dependency -> baseline task(s) that deliver it. kind: satisfies (exact) or partly (close).
DEP_LINKS = [
    ("D1", ["W2-01", "W2-04"], "partly", 1, "Sandbox store and the security review; the formal Enterprise Architecture approval is outside both plans"),
    ("D2", [], "external", 1, "End-user computing migration; no task in either plan delivers it"),
    ("D3", ["W2-05"], "satisfies", 2, "DEV is the first environment of the baseline release pipeline"),
    ("D4", ["W2-06", "W8-05"], "partly", 3, "Service identities, isolation and policy enforcement; no baseline task stands up the agentic fabric itself (MVP1 R5)"),
    ("D5", ["W3-02"], "satisfies", 3, "Ingestion framework; mappings (needed by week 7) come from MVP1 03.5"),
    ("D6", ["W6-02", "W6-07"], "partly", 9, "Publishing contract and the second-target adapter; HR360 through MCP is not named as a baseline target"),
    ("D7", [], "external", 1, "Executive sponsor; no task in either plan delivers it"),
]
# The same piece of work planned in both programs: (mvp1 deliverable, baseline task, note).
SAME_WORK = [
    ("04.1", "W1-03", "Naming and URI rules in both plans"),
    ("05.1", "W1-02", "Change lifecycle in both plans"),
    ("05.2", "W1-02", "Council charter is part of W1-02"),
    ("05.3", "W1-02", "Seating the council is the B-G0 criterion of W1-02"),
    ("21.1", "W7-01", "Measure model and measures design"),
    ("21.3", "W7-02", "Measure telemetry and dashboards"),
    ("03.3", "W3-02", "Inbound flow and the ingestion framework"),
    ("04.3", "W8-05", "Entitlement filter and the policy decision service"),
]
# Gates that are the same decision in two plans (local id, other graph, other id).
SAME_GATES = [
    (G_MVP1, "B-G0", G_BASE, "G0"), (G_BASE, "G0", G_SA, "G0"), (G_BASE, "G1", G_SA, "G1"),
    (G_BASE, "G2", G_SA, "G2"), (G_BASE, "G3", G_SA, "G3"),
    (G_MVP1, "M-G1", G_SA, "M1"), (G_MVP1, "M-G2", G_SA, "M2"), (G_MVP1, "M-G3", G_SA, "M3"), (G_MVP1, "M-G4", G_SA, "M4"),
]
# Class alignment to the Business Architecture metamodel (BA 2.0, section 4.1).
BA_ALIGN = [("programme", "Portfolio"), ("track", "Program"), ("package", "Initiative"),
            ("deliverable", "WorkPackage"), ("gate", "Gate"), ("risk", "Risk")]


def slug(s) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "x"


def lit(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f'"{v}"^^xsd:decimal'
    s = str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return f'"{s}"'


def dlit(d: date) -> str:
    return f'"{d.isoformat()}"^^xsd:date'


def iri(u: str) -> str:
    return f"<{u}>"


class Turtle:
    """Collects subjects as (subject, [(predicate, object or [objects])]) and writes compact Turtle."""

    def __init__(self, header: str, prefixes: list[str]):
        self.header, self.prefixes, self.subjects = header, prefixes, []

    def add(self, s: str, pos: list) -> None:
        keep = []
        for p, o in pos:
            if o is None or o == "" or o == []:
                continue
            os_ = o if isinstance(o, list) else [o]
            keep.append((p, [x if isinstance(x, str) else lit(x) for x in os_]))
        self.subjects.append((s, keep))

    def text(self) -> str:
        out = [self.header] + [f"@prefix {p}: <{NS[p]}> ." for p in self.prefixes] + [""]
        for s, pos in self.subjects:
            body = " ;\n  ".join(f"{p} {', '.join(os)}" for p, os in pos)
            out.append(f"{s}\n  {body} .\n")
        return "\n".join(out)


# ---------------------------------------------------------------- calendar helpers
def mvp1_week_end(start: date, w: int) -> date:
    d = start + timedelta(days=7 * w - 1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def mvp1_week_start(start: date, w: int) -> date:
    return start + timedelta(days=7 * (w - 1))


def base_date(start: date, e: float) -> date:
    return start + timedelta(days=round(e * 7))


def base_finish(start: date, e: float) -> date:
    return base_date(start, e) - timedelta(days=3)


# ---------------------------------------------------------------- inputs
def run_node(script: Path, src: Path, dst: Path) -> bool:
    node = shutil.which("node")
    if not node or not src.exists():
        return False
    r = subprocess.run([node, str(script), str(src), str(dst)], capture_output=True, text=True)
    if r.returncode != 0:
        print("node extract failed:", r.stderr.strip()[:400], file=sys.stderr)
        return False
    return True


def load_inputs(root: Path, out: Path) -> dict:
    here = Path(__file__).resolve().parent
    srcdir = out / "src"
    srcdir.mkdir(parents=True, exist_ok=True)
    plm = root / "KE Roadmap" / "MVP2" / "PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html"
    sar = root / "KE Roadmap" / "Semantic Architecture Roadmap.html"
    run_node(here / "extract_baseline.js", plm, srcdir / "skl-services-baseline.json")
    run_node(here / "extract_sa_roadmap.js", sar, srcdir / "semantic-architecture-roadmap.json")
    base = json.loads((srcdir / "skl-services-baseline.json").read_text())
    sa = json.loads((srcdir / "semantic-architecture-roadmap.json").read_text())

    mvp1 = json.loads((root / "KE Roadmap" / "MVP1" / "data.json").read_text())
    start_sources = {"KE Roadmap/MVP1/data.json": mvp1.get("config/plan", {}).get("start")}
    off = root / "KE Roadmap" / "MVP1" / "MVP1_Tracker_offline.html"
    if off.exists():
        m = re.search(r'id="mvp1-seed" type="application/json">(.*?)</script>', off.read_text(encoding="utf-8"), re.S)
        if m:
            seed = json.loads(m.group(1))
            start_sources["KE Roadmap/MVP1/MVP1_Tracker_offline.html"] = seed.get("config/plan", {}).get("start")
            snap = seed.get("meta/snapshot", {}).get("at")
            if snap:
                start_sources["_offline_snapshot"] = datetime.fromtimestamp(snap / 1000, timezone.utc).isoformat()
    reg = json.loads((root / "KE Semantic Services" / "registry" / "catalog.json").read_text())["entries"]
    return {"mvp1": mvp1, "base": base, "sa": sa, "reg": reg, "starts": start_sources}


def pick_mvp1_start(starts: dict) -> tuple[date, str]:
    """The offline tracker is the newer snapshot and agrees with the Semantic Architecture Roadmap; prefer it."""
    for k in ("KE Roadmap/MVP1/MVP1_Tracker_offline.html", "KE Roadmap/MVP1/data.json"):
        if starts.get(k):
            return date.fromisoformat(starts[k]), k
    return date(2027, 2, 1), "default"


# ---------------------------------------------------------------- program graph: MVP1
def common_schemes(t: Turtle, ns: str) -> None:
    t.add(f"{ns}:scheme-status", [("a", "skos:ConceptScheme"), ("skos:prefLabel", lit("Deliverable status"))])
    for k, l in STATUS:
        t.add(f"{ns}:status-{k}", [("a", "skos:Concept"), ("skos:inScheme", f"{ns}:scheme-status"),
                                   ("skos:notation", lit(k)), ("skos:prefLabel", lit(l))])
    t.add(f"{ns}:scheme-discipline", [("a", "skos:ConceptScheme"), ("skos:prefLabel", lit("PLM disciplines"))])
    for k, l in DISC.items():
        t.add(f"{ns}:discipline-{slug(k)}", [("a", "skos:Concept"), ("skos:inScheme", f"{ns}:scheme-discipline"),
                                             ("skos:notation", lit(k)), ("skos:prefLabel", lit(l))])


def build_mvp1(d: dict, start: date, start_src: str, gen: str) -> Turtle:
    t = Turtle(f"# MVP1: HR360 on the SKL · program graph {G_MVP1}\n# Generated {gen} by build_program_graphs.py from KE Roadmap/MVP1. Weeks are the source of truth; rm:*Date values are derived.\n",
               ["mvp1", "rm", "core", "skos", "dcterms", "prov", "xsd", "rdfs"])
    t.add(iri(G_MVP1), [("a", "prov:Entity"), ("dcterms:title", lit("MVP1: HR360 on the SKL · program graph")),
                        ("dcterms:source", lit(start_src)), ("prov:generatedAtTime", f'"{gen}"^^xsd:dateTime')])
    cfg = d.get("config/plan", {})
    t.add("mvp1:programme", [("a", "rm:programme"), ("dcterms:identifier", lit("MVP1")),
                             ("skos:prefLabel", lit("MVP1: HR360 on the SKL")),
                             ("skos:altLabel", lit("HSGA MVP1 Delivery Tracker")),
                             ("rm:startDate", dlit(start)), ("rm:startConfirmed", lit(bool(cfg.get("confirmed")))),
                             ("rm:planWeeks", 12)])
    common_schemes(t, "mvp1")
    for i, (k, l) in enumerate(MVP1_TRACKS, 1):
        t.add(f"mvp1:track-{slug(k)}", [("a", "rm:track"), ("dcterms:identifier", lit(k)), ("skos:prefLabel", lit(l)),
                                        ("rm:order", i), ("rm:inProgramme", "mvp1:programme")])
    for i, (p, (name, role)) in enumerate(MVP1_PROJECTS.items(), 1):
        t.add(f"mvp1:package-{slug(p)}", [("a", "rm:package"), ("dcterms:identifier", lit(p)), ("skos:prefLabel", lit(name)),
                                          ("rm:role", lit(role)), ("rm:order", i), ("rm:inProgramme", "mvp1:programme")])
    for g, wk, name in MVP1_GATES:
        gd = mvp1_week_start(start, wk) if g == "B-G0" else mvp1_week_end(start, wk)
        t.add(f"mvp1:gate-{slug(g)}", [("a", "rm:gate"), ("dcterms:identifier", lit(g)), ("skos:prefLabel", lit(name)),
                                       ("rm:week", wk), ("rm:dayOffset", 0 if g == "B-G0" else (gd - mvp1_week_start(start, wk)).days),
                                       ("rm:date", dlit(gd)), ("rm:inProgramme", "mvp1:programme")])
    for r in sorted((v for k, v in d.items() if k.startswith("register/")), key=lambda r: (("DRAX".index(r["kind"])), int(re.sub(r"\D", "", r["code"]) or 0))):
        t.add(f"mvp1:item-{slug(r['code'])}", [("a", f"rm:{KCLS.get(r['kind'], 'register-item')}"),
              ("dcterms:identifier", lit(r["code"])), ("skos:prefLabel", lit(r.get("title") or r["code"])),
              ("rm:owner", lit(r["owner"]) if r.get("owner") else None),
              ("rm:registerStatus", lit(r["status"]) if r.get("status") else None),
              ("rm:likelihood", lit(r["L"]) if r.get("L") else None), ("rm:impact", lit(r["I"]) if r.get("I") else None),
              ("rm:effect", lit(r["effect"]) if r.get("effect") else None),
              ("rm:mitigation", lit(r["mitigation"]) if r.get("mitigation") else None),
              ("skos:note", lit(r["note"]) if r.get("note") else None), ("rm:inProgramme", "mvp1:programme")])
    dels = sorted((v for k, v in d.items() if k.startswith("deliverables/")), key=lambda x: [int(n) for n in x["id"].split(".")])
    for x in dels:
        t.add(f"mvp1:deliverable-{slug(x['id'])}", [
            ("a", "rm:deliverable"), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x["title"])),
            ("rm:inProgramme", "mvp1:programme"),
            ("rm:inPackage", f"mvp1:package-{slug(x['proj'].replace('ISP-', 'NSP-'))}"),
            ("rm:inTrack", f"mvp1:track-{slug(x['ws'])}"), ("rm:atGate", f"mvp1:gate-{slug(x['gate'])}"),
            ("rm:discipline", f"mvp1:discipline-{slug(x['disc'])}" if x.get("disc") else None),
            ("rm:owner", lit(x["owner"]) if x.get("owner") else None),
            ("rm:baselineWeek", int(x["base"])), ("rm:forecastWeek", int(x["fcst"])),
            ("rm:actualWeek", int(x["actual"]) if x.get("actual") else None),
            ("rm:baselineDate", dlit(mvp1_week_end(start, int(x["base"])))),
            ("rm:forecastDate", dlit(mvp1_week_end(start, int(x["fcst"])))),
            ("rm:status", f"mvp1:status-{x.get('status') or 'not-started'}"), ("rm:percentComplete", int(x.get("pct") or 0)),
            ("rm:dependsOn", [f"mvp1:item-{slug(c)}" for c in x.get("deps", [])]),
            ("rm:slipReason", [f"mvp1:item-{slug(c)}" for c in x.get("reasons", [])]),
            ("rm:reasonNote", lit(x["reasonNote"]) if x.get("reasonNote") else None),
            ("rm:evidence", lit(x["evidence"]) if x.get("evidence") else None),
            ("skos:note", lit(x["notes"]) if x.get("notes") else None)])
    return t


# ---------------------------------------------------------------- program graph: SKL semantic services baseline
def build_baseline(b: dict, gen: str) -> tuple[Turtle, dict]:
    start = date.fromisoformat(b["start"])
    t = Turtle(f"# SKL semantic services baseline · program graph {G_BASE}\n# Generated {gen} by build_program_graphs.py from the PLM Lifecycle Dashboard (KE Roadmap/MVP2). Weeks count from 0 at the start; the year-end pause is inside the plan.\n",
               ["base", "rm", "core", "skos", "dcterms", "prov", "xsd", "rdfs"])
    t.add(iri(G_BASE), [("a", "prov:Entity"), ("dcterms:title", lit("SKL semantic services baseline · program graph")),
                        ("dcterms:source", lit("KE Roadmap/MVP2/PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html")),
                        ("prov:generatedAtTime", f'"{gen}"^^xsd:dateTime')])
    t.add("base:programme", [("a", "rm:programme"), ("dcterms:identifier", lit("SKL-BASE")),
                             ("skos:prefLabel", lit("SKL semantic services baseline")),
                             ("skos:altLabel", lit("Semantic services baseline (B- gates)")),
                             ("rm:startDate", dlit(start)), ("rm:startConfirmed", lit(True)),
                             ("rm:pauseFrom", dlit(date(2026, 12, 21))), ("rm:pauseTo", dlit(date(2027, 1, 3)))])
    common_schemes(t, "base")
    for i, w in enumerate(b["workstreams"], 1):
        t.add(f"base:track-{slug(w['id'])}", [("a", "rm:track"), ("dcterms:identifier", lit(w["id"])), ("skos:prefLabel", lit(w["name"])),
                                              ("skos:definition", lit(w.get("what", ""))), ("rm:order", i), ("rm:inProgramme", "base:programme")])
    for i, p in enumerate(b["phases"], 1):
        t.add(f"base:package-{slug(p['id'])}", [("a", "rm:package"), ("dcterms:identifier", lit(p["id"])), ("skos:prefLabel", lit(p["name"])),
                                                ("skos:definition", lit(p["goal"])), ("rm:role", lit("Phase")), ("rm:order", i),
                                                ("rm:inProgramme", "base:programme")])
    gates, tasks = {}, {}
    for x in b["tasks"]:
        if x["ws"] == "GATE":
            gid = x["name"].split(" · ")[0]
            gd = base_date(start, x["plan"]["e"])
            gates[x["id"]] = gid
            t.add(f"base:gate-{slug(gid)}", [("a", "rm:gate"), ("dcterms:identifier", lit(gid)),
                                             ("skos:prefLabel", lit(x["name"].split(" · ", 1)[-1])),
                                             ("rm:week", int(round(x["plan"]["e"])) + 1), ("rm:dayOffset", 0), ("rm:date", dlit(gd)),
                                             ("rm:inProgramme", "base:programme"),
                                             ("rm:acceptance", lit(x.get("accept", "")) if x.get("accept") else None)])
    phase_gate = {x["ph"]: gates[x["id"]] for x in b["tasks"] if x["ws"] == "GATE"}
    for x in b["tasks"]:
        if x["ws"] in ("GATE", "BUF"):
            continue
        e = x["plan"]["e"]
        due = math.ceil(e - 1e-9)
        tasks[x["id"]] = {"e": e, "finish": base_finish(start, e), "name": x["name"], "ph": x["ph"]}
        t.add(f"base:deliverable-{slug(x['id'])}", [
            ("a", "rm:deliverable"), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x["name"])),
            ("rm:inProgramme", "base:programme"), ("rm:inPackage", f"base:package-{slug(x['ph'])}"),
            ("rm:inTrack", f"base:track-{slug(x['ws'])}"),
            ("rm:atGate", f"base:gate-{slug(phase_gate[x['ph']])}" if x["ph"] in phase_gate else None),
            ("rm:discipline", f"base:discipline-{slug(LIFE_TO_DISC.get(x.get('life'), 'SE'))}"),
            ("rm:lifecycleStage", lit(x.get("life", ""))), ("rm:owner", lit(x.get("owner", ""))),
            ("rm:durationWeeks", float(x["dur"]) if x["dur"] != int(x["dur"]) else int(x["dur"])),
            ("rm:plannedStartDate", dlit(base_date(start, x["plan"]["s"]))),
            ("rm:baselineWeek", due), ("rm:forecastWeek", due),
            ("rm:baselineDate", dlit(base_finish(start, e))), ("rm:forecastDate", dlit(base_finish(start, e))),
            ("rm:status", "base:status-not-started"), ("rm:percentComplete", 0),
            ("rm:requires", [f"base:deliverable-{slug(dd)}" for dd in x.get("deps", []) if not dd.startswith(("M-", "BF-"))]),
            ("rm:onCriticalPath", lit(bool(x.get("crit")))), ("rm:slackWeeks", float(x.get("slack", 0))),
            ("rm:deliverableText", lit(x.get("deliv", ""))), ("rm:acceptance", lit(x.get("accept", "")))])
    return t, {"start": start, "tasks": tasks, "gates": gates}


# ---------------------------------------------------------------- cross-program mapping graph
def build_cross(inp: dict, mvp1_start: date, base_info: dict, gen: str) -> tuple[Turtle, list]:
    t = Turtle(f"# Cross-program mapping · {G_XP}\n# Generated {gen} by build_program_graphs.py. The only graph that points from one program to another.\n# Every link is proposed until a person approves it (rm:mappingStatus).\n",
               ["xp", "mvp1", "base", "sa", "reg", "rm", "ba", "skos", "dcterms", "prov", "xsd", "rdfs"])
    t.add(iri(G_XP), [("a", "prov:Entity"), ("dcterms:title", lit("Cross-program mapping for the KE Roadmap")),
                      ("dcterms:hasPart", [iri(G_MVP1), iri(G_BASE)]), ("dcterms:references", [iri(G_SA), iri(G_REG)]),
                      ("prov:generatedAtTime", f'"{gen}"^^xsd:dateTime')])
    issues = []
    reg_text = {r["code"]: r for k, r in inp["mvp1"].items() if k.startswith("register/")}
    n = 0
    for code, targets, kind, need_wk, note in DEP_LINKS:
        need = mvp1_week_end(mvp1_start, need_wk)
        if not targets:
            n += 1
            t.add(f"xp:link-{n:03d}", [("a", "rm:cross-program-link"), ("rm:linkKind", "rm:link-external"),
                  ("rm:fromItem", f"mvp1:item-{slug(code)}"), ("rm:neededByWeek", need_wk), ("rm:neededByDate", dlit(need)),
                  ("rm:mappingStatus", "rm:mapping-proposed"), ("skos:note", lit(note))])
            issues.append({"type": "external-dependency", "code": code, "title": reg_text.get(code, {}).get("title", ""), "need": need, "note": note})
            continue
        for tid in targets:
            n += 1
            fin = base_info["tasks"][tid]["finish"]
            late = (fin - need).days
            t.add(f"xp:link-{n:03d}", [("a", "rm:cross-program-link"),
                  ("rm:linkKind", "rm:link-satisfies" if kind == "satisfies" else "rm:link-partly-satisfies"),
                  ("rm:fromItem", f"mvp1:item-{slug(code)}"), ("rm:toItem", f"base:deliverable-{slug(tid)}"),
                  ("rm:neededByWeek", need_wk), ("rm:neededByDate", dlit(need)), ("rm:plannedFinishDate", dlit(fin)),
                  ("rm:slackDays", -late), ("rm:mappingStatus", "rm:mapping-proposed"), ("skos:note", lit(note))])
            issues.append({"type": "dependency", "code": code, "title": reg_text.get(code, {}).get("title", ""), "task": tid,
                           "task_name": base_info["tasks"][tid]["name"], "need_wk": need_wk, "need": need, "finish": fin,
                           "slack": -late, "kind": kind, "note": note})
    for mid, tid, note in SAME_WORK:
        n += 1
        t.add(f"xp:link-{n:03d}", [("a", "rm:cross-program-link"), ("rm:linkKind", "rm:link-same-work"),
              ("rm:fromItem", f"mvp1:deliverable-{slug(mid)}"), ("rm:toItem", f"base:deliverable-{slug(tid)}"),
              ("rm:mappingStatus", "rm:mapping-proposed"), ("skos:note", lit(note))])
        t.add(f"mvp1:deliverable-{slug(mid)}", [("skos:closeMatch", f"base:deliverable-{slug(tid)}")])
    pref = {G_MVP1: "mvp1", G_BASE: "base", G_SA: "sa"}
    for g1, a, g2, b in SAME_GATES:
        t.add(f"{pref[g1]}:gate-{slug(a)}", [("skos:exactMatch", f"{pref[g2]}:gate-{slug(b)}")])
    sa_pk = set(inp["sa"]["packages"])
    for p in MVP1_PROJECTS:
        if p in sa_pk:
            t.add(f"mvp1:package-{slug(p)}", [("skos:exactMatch", f"sa:package-{slug(p)}")])
    # registry components that build MVP1 deliverables, and phase conflicts with the MVP1 gate they serve
    mvp1_dels = {v["id"]: v for k, v in inp["mvp1"].items() if k.startswith("deliverables/")}
    gate_wk = {g: wk for g, wk, _ in MVP1_GATES}
    for cid, e in sorted(inp["reg"].items()):
        for dl in e.get("deliverables", []):
            if dl in mvp1_dels:
                t.add(f"reg:component-{slug(cid)}", [("rm:builtBy", f"mvp1:deliverable-{slug(dl)}")])
                g = mvp1_dels[dl]["gate"]
                need = mvp1_week_end(mvp1_start, gate_wk.get(g, 12))
                if e["phase"].startswith("Later"):
                    issues.append({"type": "registry-phase", "component": cid, "kind": e["type"], "deliverable": dl,
                                   "gate": g, "need": need, "phase": e["phase"]})
    for rmc, bac in BA_ALIGN:
        t.add(f"rm:{rmc}", [("skos:closeMatch", f"ba:{bac}")])
    return t, issues


# ---------------------------------------------------------------- ontology additions and shapes
def ontology_additions(gen: str) -> str:
    cls = [("cross-program-link", "Cross-program link", "A proposed or approved link from an item in one program graph to an item in another. Lives only in the cross-program graph.", "prov:Entity")]
    obj = [("inProgramme", "in programme", "The programme a track, package, gate, deliverable or register item belongs to."),
           ("requires", "requires", "Finish-to-start dependency on another deliverable. Inside a program graph it names the same program; across programs it is stated only in the cross-program graph."),
           ("fromItem", "from item", "The item in the program that needs or overlaps."),
           ("toItem", "to item", "The item in the other program."),
           ("linkKind", "link kind", "satisfies, partly satisfies, same work, or external."),
           ("mappingStatus", "mapping status", "proposed, approved or rejected.")]
    dat = [("planWeeks", "Planned length in weeks"), ("pauseFrom", "First day of a planned pause"), ("pauseTo", "Last day of a planned pause"),
           ("acceptance", "Acceptance criterion"), ("lifecycleStage", "PLM lifecycle stage"), ("durationWeeks", "Working weeks"),
           ("plannedStartDate", "Derived planned start"), ("onCriticalPath", "On the critical path at plan time"),
           ("slackWeeks", "Slack in weeks at plan time"), ("deliverableText", "What the task delivers"),
           ("neededByWeek", "Week of the needing program by which the item is needed"), ("neededByDate", "Derived date it is needed"),
           ("plannedFinishDate", "Derived planned finish of the satisfying item"), ("slackDays", "Days between planned finish and need; negative is late")]
    out = [f"# delivery-roadmap ontology · additions for one graph per program (step 0) · {gen}",
           "# POST (append) to the ontology graph; does not replace existing terms. No owl:versionInfo: graphsync owns the version line.", ""]
    out += [f"@prefix {p}: <{NS[p]}> ." for p in ("rm", "rdfs", "owl", "skos", "dcterms", "prov", "xsd")] + [""]
    out.append(f"<{RM}> skos:changeNote \"Program graphs (step 0, {gen[:10]}): programme membership, deliverable-to-deliverable dependencies, cross-program links and plan attributes, for one graph per program (KE Roadmap step 0).\" .\n")
    for c, l, d, sup in cls:
        out.append(f"rm:{c} a owl:Class ; rdfs:label {lit(l)} ; skos:definition {lit(d)} ; rdfs:subClassOf {sup} ; rdfs:isDefinedBy <{RM}> .")
    for p, l, d in obj:
        out.append(f"rm:{p} a owl:ObjectProperty ; rdfs:label {lit(l)} ; skos:definition {lit(d)} ; rdfs:isDefinedBy <{RM}> .")
    for p, l in dat:
        out.append(f"rm:{p} a owl:DatatypeProperty ; rdfs:label {lit(l)} ; rdfs:isDefinedBy <{RM}> .")
    for p in ("onCriticalPath", "slackWeeks"):
        pass
    out.append("")
    out.append("rm:scheme-link-kind a skos:ConceptScheme ; skos:prefLabel \"Cross-program link kind\" .")
    for k, l in [("satisfies", "Satisfies"), ("partly-satisfies", "Partly satisfies"), ("same-work", "Same work in both plans"), ("external", "Delivered by neither plan")]:
        out.append(f"rm:link-{k} a skos:Concept ; skos:inScheme rm:scheme-link-kind ; skos:prefLabel {lit(l)} .")
    out.append("rm:scheme-mapping-status a skos:ConceptScheme ; skos:prefLabel \"Mapping status\" .")
    for k in ("proposed", "approved", "rejected"):
        out.append(f"rm:mapping-{k} a skos:Concept ; skos:inScheme rm:scheme-mapping-status ; skos:prefLabel {lit(k.capitalize())} .")
    return "\n".join(out) + "\n"


def shapes(gen: str) -> str:
    return f"""# SHACL shapes for the delivery-roadmap program graphs · {G_SHAPES} · {gen}
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix rm: <{RM}> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix rmsh: <{G_SHAPES}> .

rmsh:ProgrammeShape a sh:NodeShape ; sh:targetClass rm:programme ;
  sh:property [ sh:path dcterms:identifier ; sh:minCount 1 ; sh:maxCount 1 ] ;
  sh:property [ sh:path skos:prefLabel ; sh:minCount 1 ] ;
  sh:property [ sh:path rm:startDate ; sh:maxCount 1 ; sh:datatype xsd:date ] ;
  sh:property [ sh:path rm:requestedStart ; sh:maxCount 1 ; sh:datatype xsd:date ] .

rmsh:GateShape a sh:NodeShape ; sh:targetClass rm:gate ;
  sh:property [ sh:path dcterms:identifier ; sh:minCount 1 ; sh:maxCount 1 ] ;
  sh:property [ sh:path rm:week ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:integer ; sh:minInclusive 1 ] ;
  sh:property [ sh:path rm:inProgramme ; sh:minCount 1 ; sh:class rm:programme ] .

rmsh:DeliverableShape a sh:NodeShape ; sh:targetClass rm:deliverable ;
  sh:property [ sh:path dcterms:identifier ; sh:minCount 1 ; sh:maxCount 1 ] ;
  sh:property [ sh:path skos:prefLabel ; sh:minCount 1 ] ;
  sh:property [ sh:path rm:inProgramme ; sh:minCount 1 ; sh:maxCount 1 ; sh:class rm:programme ] ;
  sh:property [ sh:path rm:inPackage ; sh:maxCount 1 ; sh:class rm:package ] ;
  sh:property [ sh:path rm:atGate ; sh:maxCount 1 ; sh:class rm:gate ] ;
  sh:property [ sh:path rm:baselineWeek ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:integer ; sh:minInclusive 1 ] ;
  sh:property [ sh:path rm:forecastWeek ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:integer ; sh:minInclusive 1 ] ;
  sh:property [ sh:path rm:status ; sh:minCount 1 ; sh:maxCount 1 ] ;
  sh:property [ sh:path rm:requires ; sh:class rm:deliverable ] .

rmsh:CrossProgramLinkShape a sh:NodeShape ; sh:targetClass rm:cross-program-link ;
  sh:property [ sh:path rm:fromItem ; sh:minCount 1 ; sh:maxCount 1 ] ;
  sh:property [ sh:path rm:toItem ; sh:maxCount 1 ] ;
  sh:property [ sh:path rm:linkKind ; sh:minCount 1 ; sh:maxCount 1 ;
                sh:in ( rm:link-satisfies rm:link-partly-satisfies rm:link-same-work rm:link-same-gate rm:link-external rm:link-starts-after ) ] ;
  sh:property [ sh:path rm:mappingStatus ; sh:minCount 1 ; sh:maxCount 1 ;
                sh:in ( rm:mapping-proposed rm:mapping-approved rm:mapping-rejected ) ] .
"""


# ---------------------------------------------------------------- insulation check (stdlib)
IRI_RE = re.compile(r"<([^>\s]+)>")


def expand(ttl: str) -> set[str]:
    pref = dict(re.findall(r"@prefix (\w+): <([^>]+)> \.", ttl))
    found = set(IRI_RE.findall(ttl))
    body = re.sub(r'"(?:[^"\\]|\\.)*"', '""', ttl)
    for p, local in re.findall(r"(?<![\w:<])(\w+):([A-Za-z0-9][\w.-]*)", body):
        if p in pref:
            found.add(pref[p] + local)
    return found


def insulation(graphs: dict[str, str]) -> list[str]:
    errs = []
    for g, ttl in graphs.items():
        for u in expand(ttl):
            if u.startswith(RES) and not u.startswith(g) and u != g:
                errs.append(f"{g} references {u}")
    return errs


# ---------------------------------------------------------------- report
def fmt(d: date) -> str:
    return f"{d.day} {d.strftime('%b %Y')}"


def report(inp, mvp1_start, start_src, base_info, issues, checks, gen) -> str:
    st = inp["starts"]
    sa = inp["sa"]
    sa_start = date.fromisoformat(sa["defaultStart"])
    sa_g = {g["g"]: sa_start + timedelta(days=7 * (g["wk"] - 1) + g.get("day", 0)) for g in sa["gates"]}
    starts = [("HR360 statement of work; HSGA Build-Out PLM Roadmap (3 Nov); C&DI v3.0 section 11.2", date(2026, 11, 2)),
              ("MVP1 briefing deck; KE Roadmap/MVP1/data.json", date.fromisoformat(st["KE Roadmap/MVP1/data.json"])),
              ("Semantic Architecture Roadmap (M1 at its week 12, start " + fmt(sa_start) + ")", sa_g["M1"] - timedelta(days=11)),
              ("MVP1_Tracker_offline.html (newest snapshot)", date.fromisoformat(st.get("KE Roadmap/MVP1/MVP1_Tracker_offline.html", "2027-02-01")))]
    L = [f"# KE Roadmap harmonization: step 0 report", "",
         f"Generated {gen[:10]} by `KE Roadmap/build/build_program_graphs.py`. Inputs are read from the repository; nothing in it was changed.", "",
         "## What step 0 built", "",
         "| Graph | IRI | Owner | Contents |", "|---|---|---|---|",
         f"| MVP1 program | `{G_MVP1}` | MVP1 tracker | {checks['counts']['mvp1']} |",
         f"| SKL baseline program | `{G_BASE}` | Baseline PLM dashboard | {checks['counts']['base']} |",
         f"| Cross-program mapping | `{G_XP}` | Portfolio office (proposed) | {checks['counts']['xp']} |",
         f"| Ontology additions (program graphs) | `{RM}` (appended) | Semantic architect | Programme membership, `rm:requires`, `rm:cross-program-link`, plan attributes |",
         f"| Shapes | `{G_SHAPES}` | Semantic architect | Programme, gate, deliverable and cross-program link shapes |", "",
         f"Checks: insulation {'passed' if not checks['insulation'] else 'FAILED (' + str(len(checks['insulation'])) + ')'} (no program graph references another program's IRIs); "
         f"SHACL {checks['shacl']}.", "",
         "## Finding 1: MVP1 has four start dates", "",
         "Weeks are the same in every source; only week 1 moves. The graphs use the newest source and mark the start unconfirmed.", "",
         "| Source | Week 1 | M-G4 (week 12) |", "|---|---|---|"]
    for s, d in starts:
        L.append(f"| {s} | {fmt(d)} | {fmt(mvp1_week_end(d, 12))} |")
    cands = sorted({d for _, d in starts})
    L += ["", f"Used: **{fmt(mvp1_start)}** from `{start_src}`. Everything downstream that assumes 22 January 2027 for M-G4 is stale under this start, including the C&DI adoption track (side-by-side run for F1 proposed from 1 February, after M4) and the HR360 roadmap's MVP2 window (February to May).", "",
          "## Finding 2: what MVP1 needs from the baseline", "",
          "Each MVP1 dependency (D1 to D7) is linked to the baseline task that delivers it. Slack is the baseline task's planned finish against the MVP1 week that needs it, for each candidate MVP1 start.", "",
          "| MVP1 item | Baseline task | Needed in MVP1 week | Baseline finish | " + " | ".join(f"Slack if week 1 = {fmt(d)}" for d in cands) + " |",
          "|---|---|---|---|" + "---|" * len(cands)]
    for i in issues:
        if i["type"] == "dependency":
            cells = []
            for d in cands:
                s = (mvp1_week_end(d, i["need_wk"]) - i["finish"]).days
                cells.append(f"**{-s} days late**" if s < 0 else f"{s} days")
            L.append(f"| {i['code']} {i['title']} | {i['task']} {i['task_name']}{' (partly)' if i['kind'] != 'satisfies' else ''} | {i['need_wk']} | {fmt(i['finish'])} | " + " | ".join(cells) + " |")
    L += ["", "Delivered by neither plan:", ""]
    for i in issues:
        if i["type"] == "external-dependency":
            L.append(f"- {i['code']} {i['title']}: {i['note']}.")
    L += ["", "Two links are only partial and need an owner decision:", "",
          "- **D4, the service layer on the agentic fabric.** The baseline builds isolation and policy enforcement, but no task stands up the fabric. MVP1 risk R5 already proposes deterministic microservices behind the same interfaces as the fallback.",
          "- **D6, the HR360 coupling.** The baseline's outbound work targets Visier first; the second target (W6-07) is not named. If HR360 through MCP is that second target, W6-07 has to finish by MVP1 week 9.", "",
          "## Finding 3: the same work is planned twice", "",
          "These MVP1 deliverables and baseline tasks describe the same piece of work. Each pair needs one owner; the other plan should reference it rather than deliver it again. With MVP1 starting 1 February, every baseline task here finishes before MVP1 begins, so MVP1 would consume them rather than build them.", "",
          "| MVP1 | Baseline | Note |", "|---|---|---|"]
    mv = {v["id"]: v for k, v in inp["mvp1"].items() if k.startswith("deliverables/")}
    for mid, tid, note in SAME_WORK:
        L.append(f"| {mid} {mv[mid]['title']} (MVP1 week {mv[mid]['base']}, {mv[mid]['gate']}) | {tid} {base_info['tasks'][tid]['name']} (finishes {fmt(base_info['tasks'][tid]['finish'])}) | {note} |")
    L += ["", "## Finding 4: B-G0 in the MVP1 tracker is the baseline's G0", "",
          f"The HR360 roadmap defines B-G0 as the baseline's G0 (council seated, label architecture decided), fixed on 21 Dec 2026. The MVP1 tracker places it at MVP1 week 8, which is {fmt(mvp1_week_start(mvp1_start, 8))} under the start used. The mapping graph states `mvp1:gate-b-g0 skos:exactMatch base:gate-g0`, so the tracker's week-8 placement is a forecast slip of the baseline gate, or a separate MVP1 checkpoint that needs a new ID. MVP1 deliverables 05.2 and 05.3 (council charter, council seated) sit on it.", "",
          "## Finding 5: the agent registry schedules MVP1 components after MVP1", "",
          "These registry components build MVP1 deliverables but carry a registry phase after the baseline's G3 (24 May 2027).", "",
          "| Component | Type | Builds MVP1 deliverable | MVP1 gate | Needed by | Registry phase |", "|---|---|---|---|---|---|"]
    for i in issues:
        if i["type"] == "registry-phase":
            L.append(f"| {i['component']} | {i['kind']} | {i['deliverable']} | {i['gate']} | {fmt(i['need'])} | {i['phase']} |")
    L += ["", "## Finding 6: what MVP2 is", "",
          "The sources name two different things MVP2:", "",
          "- The HSGA Build-Out PLM Roadmap (3 Nov 2026) and Business Architecture 2.0 section 6.2: MVP2 is HR360 in production for Benefits and Retirement plus the next domain module (proposed February to May 2027), separate from the semantic services baseline.",
          "- The repository: `KE Roadmap/MVP2/` holds the baseline PLM dashboard, the alternate-label proposal and the SKL-as-SSOT proposal.", "",
          "The graphs treat the baseline as its own program (`skl-services-baseline`) and leave MVP2 unbuilt until this is settled.", "",
          "## How this maps to the Business Architecture", "",
          "Business Architecture 2.0 holds the HSGA build-out as one change program with three views (phases, releases, tracks) until decision B3 reconciles them. Step 0 is the releases view made concrete: each release is a program graph, typed with the delivery-roadmap classes and aligned to the BA metamodel at class level in the mapping graph:", "",
          "| delivery-roadmap | Business Architecture 2.0 |", "|---|---|"]
    for a, b in BA_ALIGN:
        L.append(f"| `rm:{a}` | `ba:{b}` |")
    L += ["", f"The alignment uses the Atlas namespace `{BA}`, which is provisional until BA decision B2 (where business instances live) settles. Instance-level roll-up to the portfolio of portfolios is step 4.", "",
          "## Decisions needed before step 1", "",
          "1. Which MVP1 start date is current (Finding 1).",
          "2. Who owns each pair of duplicated work (Finding 3).",
          "3. Whether B-G0 at MVP1 week 8 is a slip of the baseline's G0 or a separate checkpoint (Finding 4).",
          "4. Whether HR360 is the baseline's second target, and who builds the fabric for D4 (Finding 2).",
          "5. Re-phase the registry components in Finding 5, or move the MVP1 deliverables they build.",
          "6. What MVP2 is (Finding 6).", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- main
def count(ttl: str, cls: str) -> int:
    return len(re.findall(rf"\n  a {re.escape(cls)}\b", ttl))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None, help="repository root (default: two levels above this script)")
    ap.add_argument("--out", default=None, help="output folder (default: KE Roadmap/graphs)")
    ap.add_argument("--report", default=None, help="report path (default: KE Roadmap/Roadmap Harmonization Step 0.md)")
    ap.add_argument("--check", action="store_true", help="run SHACL with rdflib and pyshacl if installed")
    a = ap.parse_args()
    root = Path(a.root) if a.root else Path(__file__).resolve().parents[2]
    out = Path(a.out) if a.out else root / "KE Roadmap" / "graphs"
    out.mkdir(parents=True, exist_ok=True)
    gen = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    inp = load_inputs(root, out)
    mvp1_start, start_src = pick_mvp1_start(inp["starts"])
    t_mvp1 = build_mvp1(inp["mvp1"], mvp1_start, start_src, gen)
    t_base, base_info = build_baseline(inp["base"], gen)
    t_xp, issues = build_cross(inp, mvp1_start, base_info, gen)

    files = {"mvp1.ttl": t_mvp1.text(), "skl-services-baseline.ttl": t_base.text(), "cross-program.ttl": t_xp.text(),
             "delivery-roadmap-program-graphs-additions.ttl": ontology_additions(gen), "shapes-delivery-roadmap.ttl": shapes(gen)}
    for f, s in files.items():
        (out / f).write_text(s, encoding="utf-8")
    (out / "graphs.json").write_text(json.dumps({"repository": "value-kb", "generated": gen, "graphs": [
        {"file": "delivery-roadmap-program-graphs-additions.ttl", "graph": RM, "method": "POST"},
        {"file": "shapes-delivery-roadmap.ttl", "graph": G_SHAPES, "method": "PUT"},
        {"file": "mvp1.ttl", "graph": G_MVP1, "method": "PUT"},
        {"file": "skl-services-baseline.ttl", "graph": G_BASE, "method": "PUT"},
        {"file": "cross-program.ttl", "graph": G_XP, "method": "PUT"}]}, indent=1), encoding="utf-8")

    ins = insulation({G_MVP1: files["mvp1.ttl"], G_BASE: files["skl-services-baseline.ttl"]})
    checks = {"insulation": ins, "shacl": "not run (use --check with rdflib and pyshacl installed)", "counts": {
        "mvp1": f"1 programme, {count(files['mvp1.ttl'], 'rm:deliverable')} deliverables, {len(MVP1_PROJECTS)} packages, {len(MVP1_GATES)} gates, {sum(count(files['mvp1.ttl'], 'rm:' + k) for k in KCLS.values())} register items",
        "base": f"1 programme, {count(files['skl-services-baseline.ttl'], 'rm:deliverable')} tasks, {len(inp['base']['phases'])} phases, {len(base_info['gates'])} gates, {len(inp['base']['workstreams'])} workstreams",
        "xp": f"{count(files['cross-program.ttl'], 'rm:cross-program-link')} cross-program links, gate and package matches, registry build links, BA class alignment"}}
    if a.check:
        try:
            import rdflib
            from pyshacl import validate
            data = rdflib.Graph()
            for f in ("delivery-roadmap-program-graphs-additions.ttl", "mvp1.ttl", "skl-services-baseline.ttl", "cross-program.ttl"):
                data.parse(data=files[f], format="turtle")
            sg = rdflib.Graph().parse(data=files["shapes-delivery-roadmap.ttl"], format="turtle")
            conforms, _, text = validate(data, shacl_graph=sg, inference="none")
            checks["shacl"] = "passed" if conforms else "FAILED"
            if not conforms:
                print(text[:4000], file=sys.stderr)
            checks["triples"] = len(data)
        except ImportError:
            pass
    rp = Path(a.report) if a.report else root / "KE Roadmap" / "Roadmap Harmonization Step 0.md"
    rp.write_text(report(inp, mvp1_start, start_src, base_info, issues, checks, gen), encoding="utf-8")
    print(json.dumps({"out": str(out), "report": str(rp), "mvp1_start": str(mvp1_start), "insulation_errors": len(ins),
                      "shacl": checks["shacl"], "triples": checks.get("triples")}, indent=1))
    return 1 if ins or checks["shacl"] == "FAILED" else 0


if __name__ == "__main__":
    sys.exit(main())
