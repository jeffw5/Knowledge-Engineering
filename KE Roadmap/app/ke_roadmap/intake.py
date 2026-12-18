"""Inbound project intake: a Solution Architecture document becomes a queued program.

1. Read the PDF: only PDFs are listed and accepted. When a Markdown copy sits beside it (the build scripts write
   both), its text is used; else the PDF's text through pypdf, pdftotext or macOS PDFKit, whichever is available.
2. Propose components: reused from the agent registry, reused from SKL services in GraphDB, and new ones the
   document names that neither holds. Optionally ask Claude for more (ANTHROPIC_API_KEY), still only as proposals.
3. On approval, create the program folder in KE Roadmap, a first plan from the approved components, and the
   queue entry with its requested start and prerequisite gates. When the document carries a delivery plan (see
   parse_plan: Program record, Tracks, Phases, Gates, Delivery plan and Links to other programs tables), the program
   is built from that plan instead of the template, and its proposed cross-program links come with it. New components are recorded in the program graph as
   component requests; the Semantic Services workbench builds them, the roadmap never edits the registry.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

from .model import graph_iri, slug

SKIP_DIRS = {".git", "legacy", "_to_delete", "node_modules", ".venv", "__pycache__", "archive", "_previous"}
STOP = {"end-to-end", "side-by-side", "run-time", "design-time", "first-pass", "read-back", "multi-domain", "multi-turn",
        "per-domain", "per-agent", "per-tenant", "cross-domain", "cross-tenant", "fail-closed", "open-ended", "well-known",
        "case-by-case", "one-to-one", "many-to-many", "real-time", "near-real-time", "long-running", "high-level", "low-level",
        "top-down", "bottom-up", "follow-up", "built-in", "opt-in", "opt-out", "re-entry", "re-run", "sign-off", "hand-off",
        "fan-out", "drill-down", "break-glass", "self-service", "step-by-step", "x-snowflake-role", "pre-load", "co-pilot"}


def candidates(repo_root: Path) -> list:
    out = []
    for p in repo_root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts) or not p.is_file():
            continue
        if p.suffix.lower() == ".pdf" and re.search(r"solution[\s_-]*architecture", p.name, re.I):
            rel = p.relative_to(repo_root).as_posix()
            out.append({"path": rel, "name": p.name, "size": p.stat().st_size, "markdown": p.with_suffix(".md").exists()})
    return sorted(out, key=lambda x: x["path"])


def _pdf_text(p: Path) -> tuple[str, str]:
    try:
        import pypdf  # type: ignore
        r = pypdf.PdfReader(str(p))
        return clean_pdf_text("\n".join((pg.extract_text() or "") for pg in r.pages)), "pypdf"
    except ImportError:
        pass
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return clean_pdf_text(r.stdout), "pdftotext"
    if shutil.which("osascript"):
        js = ("ObjC.import('PDFKit');var d=$.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(" + json.dumps(str(p)) + "));"
              "d?d.string.js:''")
        r = subprocess.run(["osascript", "-l", "JavaScript", "-e", js], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return clean_pdf_text(r.stdout), "macOS PDFKit"
    raise RuntimeError("Can't read this PDF here: install pypdf (pip3 install pypdf) or poppler (brew install poppler), or give the Markdown version.")


def read_document(p: Path) -> tuple[str, str]:
    """Reads a PDF. When the build scripts left a Markdown copy beside it, that copy's text is used (cleaner tables)."""
    if p.suffix.lower() != ".pdf":
        raise ValueError("Project intake takes a PDF: Solution Architecture (Project Name).pdf")
    md = p.with_suffix(".md")
    if md.exists():
        return md.read_text(encoding="utf-8", errors="replace"), f"markdown sibling ({md.name})"
    return _pdf_text(p)


def _evidence(text: str, needle: str) -> str:
    for line in text.splitlines():
        if re.search(_pat(needle), line, re.I):
            line = re.sub(r"\s+", " ", re.sub(r"[|*`#>]+", " ", line)).strip()
            i = line.lower().find(needle.lower())
            a = max(0, i - 90)
            return ("…" if a else "") + line[a:a + 220] + ("…" if len(line) > a + 220 else "")
    return ""


def _pat(needle: str) -> str:
    parts = needle.split("-")
    body = r"[-\s]".join(re.escape(p) for p in parts) if len(parts) > 1 else re.escape(needle)
    return r"(?<![\w-])" + body + r"(?![\w-])"


def _count(text: str, needle: str) -> int:
    return len(re.findall(_pat(needle), text, re.I))


def clean_pdf_text(text: str) -> str:
    """Rejoin names split across lines ('validate-\ngraph'), and spell out lists like
    'query-planning, federation and explanation agents' as query-planning-agent, federation-agent, explanation-agent."""
    text = re.sub(r"([a-z0-9])-[ \t]*\n[ \t]*([a-z])", r"\1-\2", text)
    def agents(m):
        names = re.split(r",\s*|\s+and\s+", m.group(1))
        return m.group(0) + " (" + ", ".join(n.strip().replace(" ", "-") + "-agent" for n in names if n.strip()) + ")"
    return re.sub(r"\b((?:[a-z][\w-]*,\s*)+[a-z][\w-]*\s+and\s+[a-z][\w-]*)\s+agents\b", agents, text)


ADJ_END = ("-facing", "-purpose", "-level", "-offs", "-bound", "-based", "-driven", "-hosted", "-time", "-domain",
           "-wide", "-only", "-aware", "-specific", "-grained", "-scoped", "-free", "-ready", "-safe", "-like")
ASSET = re.compile(r"^(vocabulary|taxonomy|ontology|lexicon|mapping)-(core|domain|enterprise|customer)-")


def _new_names(text: str, known: set) -> dict:
    found = {}
    tok = r"(?<![\w-])[a-z][a-z0-9]*(?:-[a-z0-9]+)+(?![\w-])"
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and not re.fullmatch(r"[-:\s]*", cells[0]):
                for t in re.findall(tok, cells[0].replace("*", "").replace("`", "")):
                    found[t] = found.get(t, 0) + 1
    for t in re.findall(r"(?<![\w-])((?:vocabulary|taxonomy|ontology|lexicon|mapping)-(?:core|domain|enterprise|customer)-[a-z0-9]+(?:-[a-z0-9]+)*)", text):
        found[t] = found.get(t, 0) + 1
    for t in re.findall(r"`([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`", text):
        found[t] = found.get(t, 0) + 1
    for t in re.findall(r"(?<![\w-])([a-z][a-z0-9]*(?:-[a-z0-9]+)*-agent)(?![\w-])", text):
        found[t] = found.get(t, 0) + 1
    for t in re.findall(r"(?<![\w-])([a-z][a-z0-9]*(?:-[a-z0-9]+)+)\s+(?:service|microservice|agent|endpoint|tool)s?\b", text):
        found[t] = found.get(t, 0) + 1
    out = {}
    for t in found:
        if t in known or t in STOP or len(t) < 6 or re.search(r"\d{2,}", t) or t.count("-") > 4 or t.endswith(ADJ_END):
            continue
        if t.split("-")[0] in {"re", "pre", "non", "co", "sub", "self", "per", "cross", "multi", "x"}:
            continue
        n = _count(text, t)
        if n:
            out[t] = n
    return out


def _claude(text: str, known: list) -> list:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")
    prompt = ("From this solution architecture, list every agent, microservice or platform component it needs. "
              "For each give: name (lowercase-hyphenated), kind (agent|microservice|foundation), one-sentence description, "
              "and reuse_of: the exact name from the known registry list if it is the same component, else null. "
              "Reply with a JSON array only.\n\nKnown registry components: " + ", ".join(known) + "\n\nDocument:\n" + text[:180000])
    body = json.dumps({"model": os.environ.get("KE_ROADMAP_MODEL", "claude-sonnet-5-5"), "max_tokens": 8000,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.loads(r.read())
    raw = "".join(b.get("text", "") for b in out.get("content", []))
    m = re.search(r"\[.*\]", raw, re.S)
    return json.loads(m.group(0)) if m else []


def propose(text: str, registry: dict, skl: list, use_claude: bool = False) -> dict:
    reuse = []
    for cid, e in registry.items():
        n = max(_count(text, cid), _count(text, e.get("label") or cid))
        if n:
            reuse.append({"id": cid, "label": e.get("label") or cid, "source": "registry", "iri": e["iri"], "group": e.get("group", ""),
                          "phase": e.get("phase", ""), "type": e.get("type", ""), "count": n, "evidence": _evidence(text, cid),
                          "description": e.get("description", ""), "status": "approved"})
    skl_hits = []
    for s in skl:
        lab = s.get("label", "")
        if len(lab) >= 6 and lab.lower() not in {r["label"].lower() for r in reuse}:
            n = _count(text, lab)
            if n:
                skl_hits.append({"id": slug(lab), "label": lab, "source": "skl", "iri": s["svc"], "group": "SKL service",
                                 "count": n, "evidence": _evidence(text, lab), "description": "", "status": "approved"})
    known = set(registry) | {slug(s.get("label", "")) for s in skl}
    names = sorted(_new_names(text, known).items(), key=lambda kv: (-kv[1], kv[0]))
    new = [{"id": t, "label": t, "source": "new", "iri": None, "group": "New", "count": n, "evidence": _evidence(text, t),
            "description": "", "status": "proposed"} for t, n in names if not ASSET.match(t)]
    skl_hits += [{"id": t, "label": t, "source": "skl-asset", "iri": None, "group": "SKL asset", "count": n, "evidence": _evidence(text, t),
                  "description": "SKL asset named by the document (naming standard: type-tier-name); new content for the SKL if it does not exist yet",
                  "status": "proposed"} for t, n in names if ASSET.match(t)]
    note = ""
    if use_claude:
        try:
            have = {c["id"] for c in reuse + new}
            for c in _claude(text, sorted(registry)):
                name = slug(c.get("name", ""))
                if not name or name in have:
                    continue
                ro = c.get("reuse_of")
                if ro and ro in registry:
                    e = registry[ro]
                    reuse.append({"id": ro, "label": e.get("label") or ro, "source": "registry", "iri": e["iri"], "group": e.get("group", ""),
                                  "count": 0, "evidence": "Proposed by Claude: " + c.get("description", ""), "description": e.get("description", ""), "status": "proposed"})
                else:
                    new.append({"id": name, "label": name, "source": "new", "iri": None, "group": "New", "count": 0, "type": c.get("kind", ""),
                                "evidence": "Proposed by Claude", "description": c.get("description", ""), "status": "proposed"})
                have.add(name)
        except Exception as e:  # noqa: BLE001 - optional step; report and carry on
            note = f"Claude proposals skipped: {e}"
    reuse.sort(key=lambda c: (-c["count"], c["id"]))
    return {"reuse": reuse, "skl": skl_hits, "new": new, "note": note,
            "title": next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("# ")), "")}


# ---------------------------------------------------------------- delivery plan carried in the document
PLAN_TABLES = {
    "tracks": ("track id", "track"),
    "phases": ("phase id", "phase"),
    "gates": ("gate id", "gate"),
    "deliverables": ("id", "deliverable", "phase", "track", "gate", "weeks"),
    "links": ("kind", "this program", "other program"),
}
LINK_KINDS = {"satisfies", "partly-satisfies", "same-work", "same-gate", "external", "starts-after"}


def _cells(line: str) -> list:
    return [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]


def _tables(text: str):
    """Yield (heading, header, rows) for each Markdown pipe table, with the nearest heading above it."""
    heading, lines = "", text.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("#"):
            heading = ln.lstrip("#").strip()
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            head = [h.lower() for h in _cells(ln)]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            yield heading, head, rows
            continue
        i += 1


def _empty(v: str) -> bool:
    return v.strip().lower() in ("", "-", "–", "—", "none", "n/a")


def _list(v: str) -> list:
    return [] if _empty(v) else [x.strip().strip("`") for x in re.split(r"[,;]", v) if x.strip() and not _empty(x)]


def parse_plan(text: str) -> dict | None:
    """The delivery plan a Solution Architecture carries, or None. Tables are recognised by their header row:
    Program record (Field | Value, under a heading with 'Program record'), Tracks (Track ID | Track | …),
    Phases (Phase ID | Phase | …), Gates (Gate ID | Gate | Passes when …), Delivery plan (ID | Deliverable | Phase |
    Track | Gate | Weeks | Requires | Owner | Components …) and Links to other programs (Kind | This program |
    Other program | Note). Weeks are working weeks; Requires lists deliverable IDs of this program."""
    out = {"record": {}, "tracks": [], "phases": [], "gates": [], "deliverables": [], "links": []}
    for heading, head, rows in _tables(text):
        col = {h: k for k, h in enumerate(head)}
        get = lambda r, name: r[col[name]] if name in col and col[name] < len(r) else ""
        if "program record" in heading.lower() and head[:2] == ["field", "value"]:
            out["record"].update({get(r, "field").lower(): get(r, "value") for r in rows})
            continue
        kind = next((k for k, need in PLAN_TABLES.items() if all(n in col for n in need) and head[0] == need[0]), None)
        if not kind:
            continue
        for r in rows:
            if kind == "tracks":
                out["tracks"].append({"id": get(r, "track id"), "label": get(r, "track"), "definition": get(r, "what it delivers") or get(r, "owner")})
            elif kind == "phases":
                out["phases"].append({"id": get(r, "phase id"), "label": get(r, "phase"), "role": "Phase", "definition": get(r, "outcome")})
            elif kind == "gates":
                out["gates"].append({"id": get(r, "gate id"), "label": get(r, "gate"), "acceptance": get(r, "passes when"),
                                     "target": get(r, "target date")})
            elif kind == "deliverables":
                w = re.sub(r"[^0-9.]", "", get(r, "weeks")) or "1"
                out["deliverables"].append({"id": get(r, "id"), "title": get(r, "deliverable"), "proj": get(r, "phase"), "ws": get(r, "track"),
                                            "gate": get(r, "gate"), "dur": float(w), "requires": _list(get(r, "requires")),
                                            "owner": get(r, "owner"), "components": _list(get(r, "components")),
                                            "disc": get(r, "discipline") or "SE"})
            elif kind == "links":
                k = get(r, "kind").lower().replace(" ", "-")
                if k in LINK_KINDS:
                    out["links"].append({"kind": k, "from": get(r, "this program"), "to": None if _empty(get(r, "other program")) else get(r, "other program"),
                                         "note": get(r, "note")})
    return out if out["deliverables"] and out["gates"] else None


def _date(v: str):
    m = re.search(r"\d{4}-\d{2}-\d{2}", v or "")
    return m.group(0) if m else None


def _pauses(v: str) -> list:
    ds = re.findall(r"\d{4}-\d{2}-\d{2}", v or "")
    return [{"from": ds[i], "to": ds[i + 1]} for i in range(0, len(ds) - 1, 2)]


GROUP_TRACK = {"ss-inbound": ("IN", "Inbound services"), "ss-processing": ("PR", "Processing services"),
               "ss-outbound": ("OU", "Outbound services"), "ss-common": ("CO", "Common services"),
               "SKL service": ("SK", "SKL services"), "SKL asset": ("SK", "SKL services and assets"), "New": ("NEW", "New components")}


def build_program(req: dict, roadmap_dir: Path, repo_root: Path, existing: dict, registry: dict | None = None) -> tuple[dict, list]:
    pid = slug(req.get("id") or req["name"])
    if pid in existing:
        raise ValueError(f"A program with id {pid} already exists")
    folder = (req.get("folder") or req["name"]).strip().replace("/", "-")
    fdir = roadmap_dir / folder
    fdir.mkdir(parents=True, exist_ok=True)
    src = ""
    if req.get("upload"):
        name = Path(req["upload"]["name"]).name
        (fdir / name).write_bytes(base64.b64decode(req["upload"]["data"]))
        src = f"KE Roadmap/{folder}/{name}"
    elif req.get("path"):
        p = (repo_root / req["path"]).resolve()
        if repo_root.resolve() not in p.parents:
            raise ValueError("The document must be inside the repository")
        if fdir.resolve() not in p.parents:
            for q in [p] + ([p.with_suffix(".md")] if p.with_suffix(".md").exists() else []):
                shutil.copy2(q, fdir / q.name)
            src = f"KE Roadmap/{folder}/{p.name}"
        else:
            src = p.relative_to(repo_root).as_posix()
    plan = None
    if src and req.get("usePlan", True):
        try:
            plan = parse_plan(read_document(repo_root / src)[0])
        except (OSError, ValueError, RuntimeError):
            plan = None
    if plan:
        return _program_from_plan(pid, folder, src, plan, req, registry or {}, existing)
    comps = [c for c in req.get("components", []) if c.get("status") == "approved"]
    rej = [c for c in req.get("components", []) if c.get("status") == "rejected"]
    tracks, seen = [], set()
    for c in comps:
        tid, tl = GROUP_TRACK.get(c.get("group", ""), ("NEW", "New components") if c["source"] == "new" else ("CO", "Common services"))
        c["_track"] = tid
        if tid not in seen:
            seen.add(tid)
            tracks.append({"id": tid, "label": tl, "definition": ""})
    tracks = [{"id": "GOV", "label": "Governance and design", "definition": ""}] + sorted(tracks, key=lambda t: ["IN", "PR", "OU", "CO", "SK", "NEW"].index(t["id"]))
    tracks.append({"id": "DEL", "label": "Delivery", "definition": ""})
    packages = [{"id": "P0", "label": "Design and contracts", "role": "Phase", "definition": "Approve the solution architecture and agree each component's contract."},
                {"id": "P1", "label": "Build and integrate", "role": "Phase", "definition": "Configure reused components and build new ones."},
                {"id": "P2", "label": "End-to-end test", "role": "Phase", "definition": "Prove the solution end to end in test."},
                {"id": "P3", "label": "Release", "role": "Phase", "definition": "Release and hand over."}]
    gates = [{"id": "G0", "label": "Design approved", "week": 2, "day": 4, "acceptance": "Solution architecture approved; contracts agreed"},
             {"id": "G1", "label": "Components built", "week": 4, "day": 4, "acceptance": "Every component built or configured and tested"},
             {"id": "G2", "label": "Live in test", "week": 6, "day": 4, "acceptance": "End-to-end scenarios pass in test"},
             {"id": "G3", "label": "Released", "week": 7, "day": 4, "acceptance": "Released and handed over"}]
    blank = {"base": 1, "fcst": 1, "actual": None, "status": "not-started", "pct": 0, "deps": [], "reasons": [], "reasonNote": "",
             "evidence": "", "notes": "", "components": [], "owner": ""}
    dels = [dict(blank, id="00.1", title="Solution architecture approved", proj="P0", ws="GOV", gate="G0", disc="ODD", dur=1, requires=[], owner="Semantic architect"),
            dict(blank, id="00.2", title="Component contracts agreed", proj="P0", ws="GOV", gate="G0", disc="RE-S", dur=1, requires=["00.1"], owner="Semantic architect")]
    n, build = 0, []
    reuse_groups = {}
    for c in comps:
        if c["source"] in ("registry", "skl"):
            reuse_groups.setdefault(c["_track"], []).append(c)
    for tid, cs in sorted(reuse_groups.items(), key=lambda kv: ["IN", "PR", "OU", "CO", "SK", "NEW"].index(kv[0])):
        n += 1
        tl = next(t["label"] for t in tracks if t["id"] == tid)
        dels.append(dict(blank, id=f"01.{n}", title=f"Configure and integrate reused {tl.lower()} ({len(cs)})", proj="P1", ws=tid, gate="G1",
                         disc="SE", dur=float(req.get("reuseWeeks", 2)), requires=["00.2"], components=sorted(c["id"] for c in cs),
                         notes="Reused: " + ", ".join(sorted(c["id"] for c in cs))))
        build.append(f"01.{n}")
    for c in comps:
        if c["source"] in ("registry", "skl"):
            continue
        n += 1
        asset = c["source"] == "skl-asset"
        dels.append(dict(blank, id=f"01.{n}", title=("Author SKL asset " if asset else "Build ") + c["id"], proj="P1", ws=c["_track"], gate="G1",
                         disc="KE" if asset else "SE", dur=float(req.get("newWeeks", 2)), requires=["00.2"], components=[c["id"]],
                         notes=("New SKL content, released through the change lifecycle. " if asset else "New component: request it from the Semantic Services workbench. ") + (c.get("description") or "")[:300]))
        build.append(f"01.{n}")
    dels.append(dict(blank, id="02.1", title="End-to-end test of the solution", proj="P2", ws="DEL", gate="G2", disc="OPR", dur=2,
                     requires=build or ["00.2"]))
    dels.append(dict(blank, id="03.1", title="Release and handover", proj="P3", ws="DEL", gate="G3", disc="SLM", dur=1, requires=["02.1"]))
    for c in comps:
        c.pop("_track", None)
    start = req.get("requestedStart") or None
    doc = {"id": pid, "graph": graph_iri(pid), "label": req["name"], "altLabel": req.get("altLabel", ""), "folder": folder,
           "definition": req.get("definition", ""), "start": start, "requestedStart": start, "startConfirmed": False,
           "queueStatus": "scheduled" if start else "queued", "queuePriority": int(req.get("priority", 50)), "pauses": req.get("pauses", []),
           "tracks": tracks, "packages": packages, "gates": gates, "deliverables": dels,
           "register": [{"code": "X1", "kind": "X", "title": "Approved scope change", "owner": "Program owner", "status": "Active", "effect": "", "mitigation": "", "note": ""},
                        {"code": "X2", "kind": "X", "title": "Estimate too low or rework needed", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""},
                        {"code": "X3", "kind": "X", "title": "Other (explain in the note)", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""}],
           "components": comps + [dict(c, status="rejected") for c in rej], "log": [],
           "source": {"file": src, "text": f"Created by project intake from {src}"}}
    links = []
    for i, g in enumerate(req.get("prerequisites", []), 1):
        links.append({"id": f"{pid}-start-{i}", "kind": "starts-after", "from": f"{pid}:programme", "to": g, "neededByWeek": None,
                      "status": "approved", "note": "Queue rule: starts after this gate passes"})
    return doc, links


REGISTER_X = [{"code": "X1", "kind": "X", "title": "Approved scope change", "owner": "Program owner", "status": "Active", "effect": "", "mitigation": "", "note": ""},
              {"code": "X2", "kind": "X", "title": "Estimate too low or rework needed", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""},
              {"code": "X3", "kind": "X", "title": "Other (explain in the note)", "owner": "Deliverable owner", "status": "Active", "effect": "", "mitigation": "", "note": ""}]


def _program_from_plan(pid: str, folder: str, src: str, plan: dict, req: dict, registry: dict, existing: dict) -> tuple[dict, list]:
    """Build the program from the delivery plan the document carries. The document's program record sets the queue
    entry unless the intake form gave a value; components named in the plan are reused from the registry when it
    holds them and requested as new otherwise; reviewed proposals the plan does not name are kept too."""
    rec = plan["record"]
    ids = {x["id"] for x in plan["deliverables"]}
    for x in plan["deliverables"]:
        bad = [r for r in x["requires"] if r not in ids]
        if bad:
            raise ValueError(f"Delivery plan: {x['id']} requires {', '.join(bad)}, which the plan does not list")
    gate_ids = {g["id"] for g in plan["gates"]}
    blank = {"actual": None, "status": "not-started", "pct": 0, "deps": [], "reasons": [], "reasonNote": "", "evidence": "", "notes": ""}
    dels = []
    for x in plan["deliverables"]:
        if x["gate"] not in gate_ids:
            raise ValueError(f"Delivery plan: {x['id']} names gate {x['gate']}, which the Gates table does not list")
        w = max(1, int(round(x["dur"])))
        dels.append(dict(blank, **{k: x[k] for k in ("id", "title", "proj", "ws", "gate", "dur", "requires", "owner", "components", "disc")}, base=w, fcst=w))
    reviewed = {c["id"]: c for c in req.get("components", [])}
    comps, seen = [], set()
    for x in plan["deliverables"]:
        for cid in x["components"]:
            if cid in seen:
                continue
            seen.add(cid)
            e, c = registry.get(cid), reviewed.get(cid, {})
            if c.get("status") == "rejected":
                comps.append(dict(c))
                continue
            if e:
                comps.append({"id": cid, "label": e.get("label") or cid, "source": "registry", "iri": e.get("iri"), "group": e.get("group", ""),
                              "phase": e.get("phase", ""), "status": "approved", "count": 0, "evidence": "Named in the delivery plan",
                              "description": e.get("description", "")})
            else:
                comps.append({"id": cid, "label": cid, "source": "new", "iri": None, "group": "New", "status": "approved", "count": 0,
                              "evidence": "Named in the delivery plan; not in the agent registry", "description": c.get("description", "")})
    for cid, c in reviewed.items():
        if cid not in seen and c.get("status") in ("approved", "rejected"):
            comps.append(dict(c))
    start = req.get("requestedStart") or _date(rec.get("requested start", ""))
    prio = req.get("priority")
    prio = int(prio) if prio not in (None, "", 50) else int(re.sub(r"[^0-9]", "", rec.get("queue priority", "")) or prio or 50)
    doc = {"id": pid, "graph": graph_iri(pid), "label": req.get("name") or rec.get("name") or pid,
           "altLabel": req.get("altLabel") or rec.get("short name", ""), "folder": folder,
           "definition": req.get("definition") or rec.get("definition", ""),
           "start": start, "requestedStart": start, "startConfirmed": False,
           "queueStatus": "scheduled" if start else "queued", "queuePriority": prio,
           "pauses": req.get("pauses") or _pauses(rec.get("planned pauses", "")),
           "tracks": plan["tracks"] or [{"id": t, "label": t, "definition": ""} for t in sorted({x["ws"] for x in dels})],
           "packages": plan["phases"],
           "gates": [{"id": g["id"], "label": g["label"], "week": 1, "day": 4, "acceptance": g["acceptance"]} for g in plan["gates"]],
           "deliverables": dels, "register": [dict(r) for r in REGISTER_X], "components": comps, "log": [],
           "source": {"file": src, "text": f"Created by project intake from the delivery plan in {src}"}}
    links = []
    pre = list(req.get("prerequisites") or []) or _list(rec.get("starts after", ""))

    def ref(v: str) -> str:
        v = v.strip()
        return f"{pid}:programme" if v in ("", "programme", "program") else f"{pid}:{v}"
    for i, g in enumerate(pre, 1):
        links.append({"id": f"{pid}-start-{i}", "kind": "starts-after", "from": f"{pid}:programme", "to": g, "neededByWeek": None,
                      "status": "approved", "note": "Queue rule: starts after this gate passes"})
    skipped = []
    for i, l in enumerate(plan["links"], 1):
        to = l["to"]
        if to and to.split(":")[0] not in existing:
            skipped.append(to)
            continue
        links.append({"id": f"{pid}-x{i}", "kind": l["kind"], "from": ref(l["from"]), "to": to, "neededByWeek": None,
                      "status": "proposed", "note": l["note"]})
    if skipped:
        doc["source"]["text"] += f"; links to programs not loaded were left out: {', '.join(sorted(set(skipped)))}"
    return doc, links
