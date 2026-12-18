"""KE Roadmap app: HTTP API and pages (standard library only).

    python3 roadmap_server.py            # http://127.0.0.1:3002/
Listens on 127.0.0.1 only. Writes must carry the X-KE-RM header and come from the same origin.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import threading
import traceback
import urllib.parse
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import intake, model, schedule
from .model import now_ms, slug
from .store import Store

WEB = Path(__file__).resolve().parent.parent / "web"
SEEDED = {"mvp1", "skl-services-baseline"}          # built from their tracker and PLM sources, not from a PDF
QUEUE_KEYS = ("start", "requestedStart", "startConfirmed", "queueStatus", "queuePriority", "pauses")
PROGRESS_KEYS = ("status", "pct", "actual", "fcst", "reasons", "reasonNote", "evidence", "notes")


def carry_over(old: dict, new: dict) -> dict:
    """Keep what people entered (queue settings, progress, component decisions, register status) when a program is
    rebuilt from its source. Matching is by ID; anything whose ID the source no longer has is reported, not kept."""
    for k in QUEUE_KEYS:
        if k in old:
            new[k] = old[k]
    new["log"] = old.get("log", []) + new.get("log", [])
    nd = {x["id"]: x for x in new.get("deliverables", [])}
    kept, lost = 0, []
    for x in old.get("deliverables", []):
        touched = x.get("status", "not-started") != "not-started" or x.get("pct") or x.get("actual") or x.get("evidence") or x.get("notes") or x.get("fcst") != x.get("base")
        y = nd.get(x["id"])
        if y is None:
            if touched:
                lost.append(x["id"])
            continue
        if touched:
            for k in PROGRESS_KEYS:
                if k in x and (k != "notes" or x.get("notes")):
                    y[k] = x[k]
            kept += 1
    nc = {c["id"]: c for c in new.get("components", [])}
    for c in old.get("components", []):
        if c["id"] in nc:
            for k in ("status", "gate"):
                if k in c:
                    nc[c["id"]][k] = c[k]
        elif c.get("status") in ("approved", "rejected"):
            new.setdefault("components", []).append(c)       # added or rejected by hand: keep the decision
    nr = {r["code"]: r for r in new.get("register", [])}
    for r in old.get("register", []):
        if r["code"] in nr:
            for k in ("status", "note", "mitigation", "owner"):
                if r.get(k):
                    nr[r["code"]][k] = r[k]
    return {"progressKept": kept, "progressLost": lost}


class App:
    def __init__(self, app_dir: Path):
        self.store = Store(app_dir)
        self.store.load()
        self.extractions: dict = {}
        for pid in list(self.store.programs):      # additive and idempotent: picks up new registry links on every start
            try:
                self.sync_components(pid)
            except Exception as e:  # noqa: BLE001 - a registry problem must not stop the app
                self.store.last_error = f"Component sync for {pid}: {e}"

    # -------------------------------------------------------------- views
    def programs(self) -> list:
        return [{"id": p, "label": d["label"], "folder": d.get("folder", ""), "queueStatus": d.get("queueStatus"),
                 "deliverables": len(d.get("deliverables", [])), "start": d.get("start"), "startConfirmed": d.get("startConfirmed"),
                 "source": (d.get("source") or {}).get("file", "")}
                for p, d in sorted(self.store.programs.items(), key=lambda kv: (kv[1].get("queuePriority", 50), kv[0]))]

    def roadmap(self, slip: float = 0, today: str | None = None) -> dict:
        h = schedule.harmonize(self.store.programs, self.store.links, date.fromisoformat(today) if today else None, slip)
        for p in h["programs"]:
            p["register"] = [{"code": r["code"], "title": r.get("title", "")} for r in self.store.programs[p["id"]].get("register", [])]
        h["graphdb"] = self.store.graph_status()
        return h

    def meta(self, pid: str) -> dict:
        d = self.store.programs[pid]
        h = schedule.harmonize(self.store.programs, self.store.links)
        r = next((p for p in h["programs"] if p["id"] == pid), {})
        return {k: d.get(k) for k in ("id", "label", "altLabel", "folder", "definition", "graph", "queueStatus", "queuePriority",
                                      "tracks", "packages", "gates", "pauses", "planWeeks", "source")} | {
            "effectiveStart": r.get("effectiveStart"), "heldBy": r.get("heldBy", []), "planned": schedule.is_planned(d),
            "components": d.get("components", []),
            "links": [l for l in h["links"] if l["fromProgram"] == pid or l.get("toProgram") == pid]}

    def records(self, pid: str) -> dict:
        d = self.store.programs[pid]
        out = {f"deliverables/{x['id']}": x for x in d.get("deliverables", [])}
        out.update({f"register/{r['code']}": r for r in d.get("register", [])})
        out.update({f"slips/{i}": l for i, l in enumerate(d.get("log", []))})
        out["config/plan"] = {"start": d.get("start") or d.get("requestedStart"), "confirmed": bool(d.get("startConfirmed")),
                              "rebaselined": d.get("rebaselined"), "rebaselinedBy": d.get("rebaselinedBy")}
        return out

    # -------------------------------------------------------------- writes
    def put_record(self, pid: str, path: str, body: dict) -> dict:
        d = self.store.programs[pid]
        kind, _, key = path.partition("/")
        if kind == "deliverables":
            body["id"] = key
            body.setdefault("requires", [])
            body.setdefault("components", [])
            lst = d["deliverables"]
            i = next((i for i, x in enumerate(lst) if x["id"] == key), None)
            if i is None:
                lst.append(body)
            else:
                lst[i] = {**lst[i], **body}
        elif kind == "register":
            body["code"] = key
            body.setdefault("kind", key[:1])
            lst = d["register"]
            i = next((i for i, x in enumerate(lst) if x["code"] == key), None)
            if i is None:
                lst.append(body)
            else:
                lst[i] = {**lst[i], **body}
        elif kind == "config" and key == "plan":
            st = body.get("start")
            if st:
                d["start"] = d["requestedStart"] = st
            d["startConfirmed"] = bool(body.get("confirmed"))
            if d["startConfirmed"] and d.get("queueStatus") in ("intake", "queued", "scheduled"):
                d["queueStatus"] = "active"
            elif st and d.get("queueStatus") in ("intake", "queued"):
                d["queueStatus"] = "scheduled"
            for k in ("rebaselined", "rebaselinedBy"):
                if body.get(k):
                    d[k] = body[k]
        else:
            raise KeyError(path)
        return self.store.save(pid)

    def delete_record(self, pid: str, path: str) -> dict:
        d = self.store.programs[pid]
        kind, _, key = path.partition("/")
        if kind == "deliverables":
            d["deliverables"] = [x for x in d["deliverables"] if x["id"] != key]
            for x in d["deliverables"]:
                x["requires"] = [r for r in x.get("requires", []) if r != key]
        elif kind == "register":
            d["register"] = [x for x in d["register"] if x["code"] != key]
        return self.store.save(pid)

    def add_slip(self, pid: str, body: dict) -> dict:
        d = self.store.programs[pid]
        body.setdefault("at", now_ms())
        d["log"].insert(0, body)
        return self.store.save(pid)

    def set_queue(self, pid: str, body: dict) -> dict:
        d = self.store.programs[pid]
        if "requestedStart" in body:
            d["requestedStart"] = body["requestedStart"] or None
            if d.get("queueStatus") != "active":
                d["start"] = d["requestedStart"]
            if d.get("queueStatus") in ("intake", "queued") and d["requestedStart"]:
                d["queueStatus"] = "scheduled"
        if "queuePriority" in body:
            d["queuePriority"] = int(body["queuePriority"])
        if "startConfirmed" in body:
            d["startConfirmed"] = bool(body["startConfirmed"])
            if d["startConfirmed"]:
                d["start"] = body.get("start") or d.get("requestedStart") or d.get("start")
                if d.get("queueStatus") in ("intake", "queued", "scheduled"):
                    d["queueStatus"] = "active"
        if body.get("queueStatus") in model.QUEUE_STATUS:
            d["queueStatus"] = body["queueStatus"]
        if "prerequisites" in body:
            self.store.links = [l for l in self.store.links if not (l["kind"] == "starts-after" and l["from"] == f"{pid}:programme")]
            for i, g in enumerate(body["prerequisites"], 1):
                self.store.links.append({"id": f"{pid}-start-{i}", "kind": "starts-after", "from": f"{pid}:programme", "to": g,
                                         "neededByWeek": None, "status": "approved", "note": "Queue rule: starts after this gate passes"})
            self.store.save_links()
        return self.store.save(pid)

    def put_link(self, lid: str, body: dict) -> dict:
        if body.get("kind") not in model.LINK_KINDS:
            raise ValueError("kind must be one of " + ", ".join(model.LINK_KINDS))
        body["id"] = lid
        i = next((i for i, l in enumerate(self.store.links) if l["id"] == lid), None)
        if i is None:
            self.store.links.append(body)
        else:
            self.store.links[i] = {**self.store.links[i], **body}
        return self.store.save_links()

    def delete_link(self, lid: str) -> dict:
        self.store.links = [l for l in self.store.links if l["id"] != lid]
        return self.store.save_links()

    # -------------------------------------------------------------- components
    def sync_components(self, pid: str, save: bool = True) -> dict:
        """Link registry components to a program: by the program's deliverable IDs the registry names, and by the gate
        date a registry phase names (e.g. 'G1 8 Mar 2027' → the program's gate planned that day). Adds, never removes."""
        d = self.store.programs[pid]
        reg = self.store.registry(refresh=True)
        h = schedule.harmonize(self.store.programs, self.store.links)
        r = next((p for p in h["programs"] if p["id"] == pid), None)
        gate_by_date = {g["planned"]: g["id"] for g in (r or {}).get("gates", [])}
        dels = {x["id"]: x for x in d.get("deliverables", [])}
        have = {c["id"]: c for c in d.setdefault("components", [])}
        added, linked = [], 0
        for cid, e in sorted(reg.items()):
            hits = [dl for dl in e.get("deliverables", []) if dl in dels]
            pd = schedule.phase_date(e.get("phase", ""))
            gate = gate_by_date.get(pd.isoformat()) if pd else None
            if not hits and not gate:
                continue
            why = "Agent registry: " + ("builds " + ", ".join(hits) if hits else f"phase {e.get('phase', '')}")
            c = have.get(cid)
            if not c:
                c = {"id": cid, "label": e.get("label") or cid, "source": "registry", "iri": e["iri"], "group": e.get("group", ""),
                     "status": "approved", "count": len(hits), "evidence": why, "description": e.get("description", "")}
                d["components"].append(c)
                have[cid] = c
                added.append(cid)
            c["phase"] = e.get("phase", "")
            if gate:
                c["gate"] = gate
            for dl in hits:
                if cid not in dels[dl].setdefault("components", []):
                    dels[dl]["components"].append(cid)
                    linked += 1
        res = {"added": added, "linkedToDeliverables": linked, "total": len(d["components"])}
        if save and (added or linked):
            res.update(self.store.save(pid))
        return res

    def unassigned_components(self) -> list:
        used = {c["id"] for d in self.store.programs.values() for c in d.get("components", []) if c.get("status") != "rejected"}
        return [{"id": k, "label": e.get("label"), "group": e.get("group"), "phase": e.get("phase", "")}
                for k, e in sorted(self.store.registry().items()) if k not in used]

    def propose_components(self, pid: str, body: dict) -> dict:
        repo = self.store.repo_root
        p = (repo / body["path"]).resolve()
        if repo.resolve() not in p.parents or not p.exists():
            raise ValueError("Pick a PDF inside the repository")
        text, how = intake.read_document(p)
        res = intake.propose(text, self.store.registry(), self.store.skl_services())
        have = {c["id"] for c in self.store.programs[pid].get("components", [])}
        for k in ("reuse", "skl", "new"):
            res[k] = [dict(c, status="proposed") for c in res[k] if c["id"] not in have]
        res.update({"read": how, "file": p.name})
        return res

    def add_components(self, pid: str, body: dict) -> dict:
        d = self.store.programs[pid]
        have = {c["id"] for c in d.setdefault("components", [])}
        n = 0
        for c in body.get("components", []):
            if c.get("status") == "approved" and c["id"] not in have:
                d["components"].append({k: c.get(k) for k in ("id", "label", "source", "iri", "group", "count", "evidence", "description", "phase")} | {"status": "approved"})
                have.add(c["id"])
                n += 1
        return {"added": n, **self.store.save(pid)}

    def set_component(self, pid: str, cid: str, body: dict) -> dict:
        d = self.store.programs[pid]
        c = next((c for c in d.get("components", []) if c["id"] == cid), None)
        if not c:
            raise KeyError(cid)
        for k in ("status", "gate"):
            if k in body:
                c[k] = body[k]
        return self.store.save(pid)

    def pdfs(self) -> list:
        out = []
        for p in sorted(self.store.roadmap_dir.rglob("*.pdf")):
            if any(x in intake.SKIP_DIRS or x in ("app", "graphs") for x in p.relative_to(self.store.roadmap_dir).parts):
                continue
            out.append({"path": p.relative_to(self.store.repo_root).as_posix(), "name": p.name})
        return out

    # -------------------------------------------------------------- remove and reload a program
    def remove_program(self, pid: str) -> dict:
        self.store.programs[pid]                      # KeyError → 404
        return self.store.remove(pid)

    def _rebuild(self, pid: str) -> tuple[dict, list]:
        """A fresh program document from the program's own source, plus any links the source proposes."""
        old = self.store.programs[pid]
        if pid in SEEDED:
            from .seed import seed
            progs, links = seed(self.store.roadmap_dir, self.store.registry(refresh=True))
            return progs[pid], [l for l in links if self.store.link_touches(l, pid)]
        src = (old.get("source") or {}).get("file") or ""
        p = (self.store.repo_root / src).resolve() if src else None
        if not p or self.store.repo_root.resolve() not in p.parents or not p.exists():
            raise ValueError(f"The source document of {pid} ({src or 'none recorded'}) is not in the repository. "
                             "Load a new Solution Architecture PDF in Project intake and choose to replace the project.")
        text, _ = intake.read_document(p)
        res = intake.propose(text, self.store.registry(refresh=True), self.store.skl_services())
        prev = {c["id"]: c.get("status") for c in old.get("components", [])}
        comps = [dict(c, status=prev.get(c["id"], c["status"])) for c in res["reuse"] + res["skl"] + res["new"]]
        req = {"name": old["label"], "id": pid, "folder": old.get("folder") or old["label"], "altLabel": old.get("altLabel", ""),
               "definition": old.get("definition", ""), "path": p.relative_to(self.store.repo_root.resolve()).as_posix(),
               "requestedStart": old.get("requestedStart"), "priority": old.get("queuePriority", 50), "pauses": old.get("pauses", []),
               "components": comps}
        doc, links = intake.build_program(req, self.store.roadmap_dir, self.store.repo_root,
                                          {k: v for k, v in self.store.programs.items() if k != pid}, self.store.registry())
        return doc, links

    def reload_program(self, pid: str, body: dict) -> dict:
        """Rebuild a program from its source (the tracker and PLM files for the seeded programs, the Solution
        Architecture PDF for the others), keeping people's entries unless keepProgress is false. The old version is
        kept as a backup that can be restored."""
        keep = body.get("keepProgress", True)
        old = self.store.programs[pid]
        new, seed_links = self._rebuild(pid)
        new["graph"] = old.get("graph") or new.get("graph")
        kept = carry_over(old, new) if keep else {"progressKept": 0, "progressLost": []}
        saved = self.store.backup(pid, "reloaded")
        self.store.programs[pid] = new
        refs = self._refs()
        have = {(l.get("kind"), l.get("from"), l.get("to")) for l in self.store.links}
        added = [l for l in seed_links if (l["kind"], l["from"], l.get("to")) not in have]
        for i, l in enumerate(added):
            l["id"] = f"L{now_ms():x}{i}"
        self.store.links += added
        before = len(self.store.links)
        self.store.links = [l for l in self.store.links if not self.store.link_touches(l, pid) or self._resolves(l, refs)]
        dangling = before - len(self.store.links)
        res = self.store.save(pid)
        self.store.save_links()
        sync = self.sync_components(pid)
        return {"reloaded": pid, "from": (new.get("source") or {}).get("file"), "backup": saved, "deliverables": len(new.get("deliverables", [])),
                "linksAdded": len(added), "linksDropped": dangling, "componentsAdded": len(sync.get("added", [])), **kept, **res}

    def _refs(self) -> set:
        out = set()
        for pid, d in self.store.programs.items():
            out.add(f"{pid}:programme")
            out |= {f"{pid}:deliverable:{x['id']}" for x in d.get("deliverables", [])}
            out |= {f"{pid}:gate:{g['id']}" for g in d.get("gates", [])}
            out |= {f"{pid}:item:{r['code']}" for r in d.get("register", [])}
        return out

    @staticmethod
    def _resolves(l: dict, refs: set) -> bool:
        return all(not x or x in refs for x in (l.get("from"), l.get("to")))

    # -------------------------------------------------------------- intake
    def extract(self, body: dict) -> dict:
        repo = self.store.repo_root
        if body.get("upload") and not str(body["upload"].get("name", "")).lower().endswith(".pdf"):
            raise ValueError("Project intake takes a PDF: Solution Architecture (Project Name).pdf")
        if body.get("upload"):
            tmp = self.store.state / "uploads"
            tmp.mkdir(exist_ok=True)
            p = tmp / Path(body["upload"]["name"]).name
            import base64
            p.write_bytes(base64.b64decode(body["upload"]["data"]))
        else:
            p = (repo / body["path"]).resolve()
            if repo.resolve() not in p.parents or not p.exists():
                raise ValueError("Pick a document inside the repository")
        text, how = intake.read_document(p)
        res = intake.propose(text, self.store.registry(refresh=True), self.store.skl_services(), bool(body.get("useClaude")))
        import re as _re
        name = body.get("name") or _re.sub(r"\s*[(:·-]?\s*solution architecture.*$", "", res["title"] or p.stem, flags=_re.I).strip() or p.stem
        caps = "".join(w[0] for w in name.replace("&", " ").split() if w[:1].isupper())
        pid = slug(body.get("id") or (caps if len(name) > 20 and len(caps) >= 2 else name))
        rel = p.relative_to(repo.resolve()).parts if repo.resolve() in p.parents else ()
        folder = rel[1] if len(rel) > 2 and rel[0] == "KE Roadmap" else name
        plan = intake.parse_plan(text)
        if plan:
            rec = plan["record"]
            name = body.get("name") or rec.get("name") or name
            pid = slug(body.get("id") or rec.get("program id") or pid)
            folder = rec.get("folder") or folder
            plan = {"deliverables": len(plan["deliverables"]), "gates": [g["id"] for g in plan["gates"]], "links": len(plan["links"]),
                    "requestedStart": intake._date(rec.get("requested start", "")), "priority": rec.get("queue priority", ""),
                    "startsAfter": intake._list(rec.get("starts after", "")),
                    "components": sorted({c for x in plan["deliverables"] for c in x["components"]})}
            named = set(plan["components"])
            for k in ("reuse", "skl", "new"):      # the plan names its components; other mentions wait for a decision
                res[k] = [dict(c, status="approved" if c["id"] in named else "proposed") for c in res[k]]
        res.update({"read": how, "chars": len(text), "file": p.name, "uploadRef": p.name if body.get("upload") else None,
                    "suggest": {"name": name, "id": pid, "folder": folder}, "plan": plan})
        return res

    def create(self, body: dict) -> dict:
        if body.get("upload") is None and body.get("uploadRef"):
            p = self.store.state / "uploads" / Path(body["uploadRef"]).name
            import base64
            body["upload"] = {"name": p.name, "data": base64.b64encode(p.read_bytes()).decode()}
        pid = slug(body.get("id") or body.get("name", ""))
        replaced = None
        existing = self.store.programs
        if pid in self.store.programs:
            if not body.get("replace"):
                raise ValueError(f"A program with id {pid} already exists. Choose to replace it, or give the new project another ID.")
            existing = {k: v for k, v in self.store.programs.items() if k != pid}
        doc, links = intake.build_program(body, self.store.roadmap_dir, self.store.repo_root, existing, self.store.registry())
        if pid in self.store.programs:
            old = self.store.programs[pid]
            replaced = self.store.backup(pid, "replaced")
            doc["graph"] = old.get("graph") or doc["graph"]
            if old.get("folder") and old.get("folder") != doc.get("folder"):
                self.store.delete_exports(old)
        self.store.programs[doc["id"]] = doc
        refs = self._refs()
        self.store.links = [l for l in self.store.links if not self.store.link_touches(l, pid) or self._resolves(l, refs)]
        have = {(l.get("kind"), l.get("from"), l.get("to")): l for l in self.store.links}
        ids = {l["id"] for l in self.store.links}
        for l in links:
            if (l.get("kind"), l.get("from"), l.get("to")) in have:
                continue
            if l["id"] in ids:
                l["id"] = f"L{now_ms():x}{len(ids)}"
            ids.add(l["id"])
            self.store.links.append(l)
        r = self.store.save(doc["id"])
        self.store.save_links()
        return {"id": doc["id"], "folder": doc["folder"], "replaced": replaced, **r}


def make_handler(app: App):
    class H(BaseHTTPRequestHandler):
        server_version = "KERoadmap/1.0"

        def log_message(self, fmt, *args):
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, default=str).encode(), "application/json")

        def _err(self, code: int, msg: str) -> None:
            self._json({"error": msg}, code)

        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n) or b"{}") if n else {}

        def _write_ok(self) -> bool:
            if self.headers.get("X-KE-RM") != "1":
                return False
            o = self.headers.get("Origin")
            return not o or o == f"http://{self.headers.get('Host')}"

        def do_GET(self):  # noqa: N802
            u = urllib.parse.urlparse(self.path)
            q = dict(urllib.parse.parse_qsl(u.query))
            p = [urllib.parse.unquote(x) for x in u.path.split("/") if x]
            try:
                if not p:
                    self.send_response(302)
                    self.send_header("Location", "/web/roadmap.html")
                    self.end_headers()
                    return
                if p[0] == "web":
                    f = (WEB / "/".join(p[1:])).resolve()
                    if WEB not in f.parents or not f.is_file():
                        return self._err(404, "not found")
                    return self._send(200, f.read_bytes(), (mimetypes.guess_type(f.name)[0] or "application/octet-stream") + ("; charset=utf-8" if f.suffix in (".html", ".js", ".css") else ""))
                if p[0] != "api":
                    return self._err(404, "not found")
                with app.store.lock:
                    if p[1:] == ["status"]:
                        return self._json({"graphdb": app.store.graph_status(), "programs": len(app.store.programs), "source": app.store.source})
                    if p[1:] == ["settings"]:
                        return self._json(app.store.settings())
                    if p[1:] == ["roadmap"]:
                        return self._json(app.roadmap(float(q.get("slip", 0) or 0), q.get("today")))
                    if p[1:] == ["programs"]:
                        return self._json(app.programs())
                    if len(p) == 3 and p[1] == "programs":
                        return self._json(app.store.programs[p[2]])
                    if len(p) == 4 and p[1] == "programs" and p[3] == "meta":
                        return self._json(app.meta(p[2]))
                    if len(p) == 4 and p[1] == "programs" and p[3] == "records":
                        return self._json(app.records(p[2]))
                    if len(p) == 4 and p[1] == "programs" and p[3] == "turtle":
                        return self._send(200, model.to_turtle(app.store.programs[p[2]]).encode(), "text/turtle; charset=utf-8")
                    if p[1:] == ["links"]:
                        return self._json(app.store.links)
                    if p[1:] == ["removed"]:
                        return self._json(app.store.removed())
                    if p[1:] == ["registry"]:
                        return self._json(app.store.registry())
                    if p[1:] == ["pdfs"]:
                        return self._json(app.pdfs())
                    if p[1:] == ["registry", "unassigned"]:
                        return self._json(app.unassigned_components())
                    if p[1:] == ["intake", "candidates"]:
                        return self._json(intake.candidates(app.store.repo_root))
                return self._err(404, "not found")
            except KeyError as e:
                return self._err(404, f"unknown {e}")
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                return self._err(500, str(e))

        def _write(self, method: str):
            if not self._write_ok():
                return self._err(403, "write refused: missing X-KE-RM header or cross-origin request")
            u = urllib.parse.urlparse(self.path)
            p = [urllib.parse.unquote(x) for x in u.path.split("/") if x]
            try:
                b = self._body() if method != "DELETE" else {}
                with app.store.lock:
                    if p[:2] == ["api", "programs"] and len(p) == 3 and method == "DELETE":
                        return self._json(app.remove_program(p[2]))
                    if p[:2] == ["api", "programs"] and len(p) == 4 and p[3] == "reload" and method == "POST":
                        return self._json(app.reload_program(p[2], b))
                    if p[:2] == ["api", "removed"] and len(p) == 4 and p[3] == "restore" and method == "POST":
                        return self._json(app.store.restore(p[2]))
                    if p[:2] == ["api", "programs"] and len(p) >= 5 and p[3] == "records":
                        path = "/".join(p[4:])
                        if method == "DELETE":
                            return self._json(app.delete_record(p[2], path))
                        if path == "slips" and method == "POST":
                            return self._json(app.add_slip(p[2], b))
                        return self._json(app.put_record(p[2], path, b))
                    if p[:2] == ["api", "programs"] and len(p) == 5 and p[3] == "components" and p[4] == "sync":
                        return self._json(app.sync_components(p[2]))
                    if p[:2] == ["api", "programs"] and len(p) == 5 and p[3] == "components" and p[4] == "propose":
                        return self._json(app.propose_components(p[2], b))
                    if p[:2] == ["api", "programs"] and len(p) == 4 and p[3] == "components":
                        return self._json(app.add_components(p[2], b))
                    if p[:2] == ["api", "programs"] and len(p) == 5 and p[3] == "components":
                        return self._json(app.set_component(p[2], p[4], b))
                    if p[:2] == ["api", "programs"] and len(p) == 4 and p[3] == "queue":
                        return self._json(app.set_queue(p[2], b))
                    if p[:2] == ["api", "links"] and len(p) == 3:
                        return self._json(app.delete_link(p[2]) if method == "DELETE" else app.put_link(p[2], b))
                    if p == ["api", "intake", "extract"]:
                        return self._json(app.extract(b))
                    if p == ["api", "intake", "create"]:
                        return self._json(app.create(b))
                    if p == ["api", "export"]:
                        return self._json(app.store.export())
                    if p == ["api", "publish"]:
                        return self._json(app.store.publish_pending())
                    if p == ["api", "reload"]:
                        return self._json(app.store.reload_from_graphdb())
                    if p == ["api", "settings"]:
                        return self._json(app.store.save_settings(b.get("graphdb", b)))
                return self._err(404, "not found")
            except KeyError as e:
                return self._err(404, f"unknown {e}")
            except (ValueError, RuntimeError) as e:
                return self._err(400, str(e))
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                return self._err(500, str(e))

        def do_POST(self):  # noqa: N802
            self._write("POST")

        def do_PUT(self):  # noqa: N802
            self._write("PUT")

        def do_DELETE(self):  # noqa: N802
            self._write("DELETE")
    return H


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="KE Roadmap app")
    ap.add_argument("--app-dir", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--open", action="store_true")
    a = ap.parse_args(argv)
    app = App(Path(a.app_dir))
    port = a.port or app.store.settings().get("port", 3002)
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(app))
    gs = app.store.graph_status()
    print(f"KE Roadmap on http://127.0.0.1:{port}/  ·  data from {app.store.source}  ·  {gs['text']}")
    if a.open:
        threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{port}/web/roadmap.html")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
