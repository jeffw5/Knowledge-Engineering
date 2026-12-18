"""First-run content: MVP1 and the SKL semantic services baseline, from the same sources as step 0.

Reuses KE Roadmap/build/build_program_graphs.py for the inputs and the proposed cross-program links, so the app starts
from exactly the graphs step 0 produced (same IRIs), now as editable program documents.
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

from .model import slug
from .schedule import plan


def _step0(roadmap_dir: Path):
    p = roadmap_dir / "build" / "build_program_graphs.py"
    spec = importlib.util.spec_from_file_location("ke_step0", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def mvp1_doc(b, inp: dict, start, start_src: str, registry: dict) -> dict:
    d = inp["mvp1"]
    dels = sorted((dict(v) for k, v in d.items() if k.startswith("deliverables/")), key=lambda x: [int(n) for n in x["id"].split(".")])
    comps, by_del = [], {}
    for cid, e in sorted(registry.items()):
        hits = [dl for dl in e.get("deliverables", []) if any(x["id"] == dl for x in dels)]
        if hits:
            comps.append({"id": cid, "label": e.get("label") or cid, "source": "registry", "iri": e["iri"], "group": e.get("group", ""),
                          "status": "approved", "count": len(hits), "evidence": "Agent registry lists it for " + ", ".join(hits),
                          "description": e.get("description", "")})
            for dl in hits:
                by_del.setdefault(dl, []).append(cid)
    for x in dels:
        x["proj"] = x["proj"].replace("ISP-", "NSP-")
        x["components"] = sorted(by_del.get(x["id"], []))
        x.setdefault("requires", [])
    return {"id": "mvp1", "label": "MVP1: HR360 on the SKL", "altLabel": "HSGA MVP1 Delivery Tracker", "folder": "MVP1",
            "definition": "A 12-week proof of capability: a governed semantic knowledge layer under the HR360 agent for one domain, Employee Benefits and Retirement Sponsorship.",
            "start": start.isoformat(), "requestedStart": start.isoformat(), "startConfirmed": False,
            "queueStatus": "scheduled", "queuePriority": 20, "planWeeks": 12, "pauses": [],
            "tracks": [{"id": k, "label": l, "definition": ""} for k, l in b.MVP1_TRACKS],
            "packages": [{"id": p, "label": n, "role": r, "definition": ""} for p, (n, r) in b.MVP1_PROJECTS.items()],
            "gates": [{"id": g, "label": n, "week": w, "day": 0 if g == "B-G0" else 4, "acceptance": ""} for g, w, n in b.MVP1_GATES],
            "deliverables": dels, "register": [dict(v) for k, v in d.items() if k.startswith("register/")],
            "components": comps, "log": [],
            "source": {"file": "KE Roadmap/MVP1/data.json", "text": f"MVP1 tracker data; start from {start_src}"}}


def baseline_doc(inp: dict) -> dict:
    b = inp["base"]
    tasks = b["tasks"]
    by = {t["id"]: t for t in tasks}

    def resolve(deps):
        out = []
        for x in deps:
            t = by.get(x)
            if t and t["ws"] == "GATE":
                out += resolve(t["deps"])
            elif t:
                out.append(x)
        return sorted(set(out))
    gates, dels = [], []
    phase_gate = {t["ph"]: t["name"].split(" · ")[0] for t in tasks if t["ws"] == "GATE"}
    for t in tasks:
        if t["ws"] == "GATE":
            gates.append({"id": t["name"].split(" · ")[0], "label": t["name"].split(" · ", 1)[-1],
                          "week": int(round(t["plan"]["e"])) + 1, "day": 0, "acceptance": t.get("accept", "")})
            continue
        buf = t["ws"] == "BUF"
        w = max(1, math.ceil(t["plan"]["e"] - 1e-9))
        dels.append({"id": t["id"], "title": (t["name"] + " " + t["ph"]) if buf else t["name"], "proj": t["ph"],
                     "ws": "BUF" if buf else t["ws"], "gate": phase_gate.get(t["ph"]), "disc": {"Discover": "DT", "Define": "RE-S", "Design": "ODD", "Develop": "SE", "Deliver": "OPR", "Run": "SLM"}.get(t.get("life"), "OPR" if buf else "SE"),
                     "owner": t.get("owner", "Program manager" if buf else ""), "life": t.get("life", ""), "dur": t["dur"],
                     "requires": resolve(t.get("deps", [])), "base": w, "fcst": w, "actual": None, "status": "not-started", "pct": 0,
                     "deps": [], "reasons": [], "reasonNote": "", "evidence": "", "notes": "", "components": [],
                     "deliv": t.get("deliv", ""), "accept": t.get("accept", "")})
    doc = {"id": "skl-services-baseline", "label": "SKL semantic services baseline", "altLabel": "Semantic services baseline (B- gates)",
           "folder": "MVP2", "definition": "Inbound, processing and outbound semantic services set up as the baseline for every later project; Visier first.",
           "start": b["start"], "requestedStart": b["start"], "startConfirmed": True, "queueStatus": "active", "queuePriority": 10,
           "pauses": [{"from": "2026-12-21", "to": "2027-01-03"}],
           "tracks": [{"id": w["id"], "label": w["name"], "definition": w.get("what", "")} for w in b["workstreams"]] + [{"id": "BUF", "label": "Buffers", "definition": "Phase and project buffers"}],
           "packages": [{"id": p["id"], "label": p["name"], "role": "Phase", "definition": p["goal"]} for p in b["phases"]],
           "gates": gates, "deliverables": dels, "components": [], "log": [],
           "register": [{"code": "X1", "kind": "X", "title": "Approved scope change", "owner": "Program manager", "status": "Active", "effect": "", "mitigation": "", "note": ""},
                        {"code": "X2", "kind": "X", "title": "Estimate too low or rework needed", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""},
                        {"code": "X3", "kind": "X", "title": "Other (explain in the note)", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""}],
           "source": {"file": "KE Roadmap/MVP2/PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html", "text": "Baseline PLM dashboard"}}
    p = plan(doc)
    for x in dels:
        x["base"] = x["fcst"] = p[x["id"]]["week"]
    return doc


def seed(roadmap_dir: Path, registry: dict) -> tuple[dict, list]:
    b = _step0(roadmap_dir)
    inp = b.load_inputs(roadmap_dir.parent, roadmap_dir / "graphs")
    start, src = b.pick_mvp1_start(inp["starts"])
    progs = {"mvp1": mvp1_doc(b, inp, start, src, registry), "skl-services-baseline": baseline_doc(inp)}
    links, n = [], 0
    for code, targets, kind, wk, note in b.DEP_LINKS:
        if not targets:
            n += 1
            links.append({"id": f"L{n:03d}", "kind": "external", "from": f"mvp1:item:{code}", "to": None, "neededByWeek": wk, "status": "proposed", "note": note})
        for t in targets:
            n += 1
            links.append({"id": f"L{n:03d}", "kind": "satisfies" if kind == "satisfies" else "partly-satisfies", "from": f"mvp1:item:{code}",
                          "to": f"skl-services-baseline:deliverable:{t}", "neededByWeek": wk, "status": "proposed", "note": note})
    for mid, tid, note in b.SAME_WORK:
        n += 1
        links.append({"id": f"L{n:03d}", "kind": "same-work", "from": f"mvp1:deliverable:{mid}", "to": f"skl-services-baseline:deliverable:{tid}",
                      "neededByWeek": None, "status": "proposed", "note": note})
    n += 1
    links.append({"id": f"L{n:03d}", "kind": "same-gate", "from": "mvp1:gate:B-G0", "to": "skl-services-baseline:gate:G0", "neededByWeek": None,
                  "status": "proposed", "note": "B-G0 in the MVP1 tracker is the baseline's G0 (HR360 roadmap)"})
    return progs, links
