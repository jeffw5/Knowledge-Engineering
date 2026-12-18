"""Program store: GraphDB is the record; a JSON cache in app/state/ keeps the app usable when GraphDB is down.

Every change rewrites the program's own graph (PUT) and nothing else; cross-program links rewrite the cross-program
graph. Nothing here writes the agent registry, the SSOT or the SKL; they are read only.
"""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from . import model, schedule
from .graphdb import GraphDB, GraphError
from .model import G_REG, G_XP, RES, RM, slug


class Store:
    def __init__(self, app_dir: Path):
        self.app_dir = app_dir
        self.roadmap_dir = app_dir.parent
        self.repo_root = self.roadmap_dir.parent
        self.state = app_dir / "state"
        (self.state / "programs").mkdir(parents=True, exist_ok=True)
        self.settings_file = app_dir / "settings.json"
        self.lock = threading.RLock()
        self.programs: dict = {}
        self.links: list = []
        self.pending: set = set()
        self.last_error = ""
        self.source = "cache"
        self._registry = None
        self.removed_dir = self.state / "removed"
        self.drop_file = self.state / "graphs-to-drop.json"

    # ------------------------------------------------------------ settings and GraphDB
    def settings(self) -> dict:
        s = {"graphdb": {"url": "http://localhost:7200", "repository": "value-kb", "enabled": True}, "port": 3002}
        if self.settings_file.exists():
            try:
                for k, v in json.loads(self.settings_file.read_text()).items():
                    if isinstance(v, dict):
                        s.setdefault(k, {}).update(v)
                    else:
                        s[k] = v
            except ValueError:
                pass
        return s

    def save_settings(self, gdb: dict) -> dict:
        s = self.settings()
        s["graphdb"].update({k: v for k, v in gdb.items() if k in ("url", "repository", "enabled")})
        self.settings_file.write_text(json.dumps(s, indent=1))
        return s

    def db(self) -> GraphDB | None:
        g = self.settings()["graphdb"]
        return GraphDB(g["url"], g["repository"]) if g.get("enabled") else None

    def graph_status(self) -> dict:
        db = self.db()
        if not db:
            return {"enabled": False, "ok": False, "text": "GraphDB is switched off in settings; changes stay in the local cache."}
        try:
            n = db.ping()
            return {"enabled": True, "ok": True, "triples": n, "pending": sorted(self.pending) + [f"drop {g}" for g in self._drops()], "source": self.source,
                    "text": f"Connected to {self.settings()['graphdb']['url']} · {self.settings()['graphdb']['repository']}"}
        except GraphError as e:
            return {"enabled": True, "ok": False, "pending": sorted(self.pending) + [f"drop {g}" for g in self._drops()], "source": self.source, "text": str(e)}

    # ------------------------------------------------------------ load
    def load(self) -> None:
        with self.lock:
            cached = {p.stem: json.loads(p.read_text()) for p in (self.state / "programs").glob("*.json")}
            cl = self.state / "cross-program.json"
            clinks = json.loads(cl.read_text()) if cl.exists() else None
            db = self.db()
            if db:
                try:
                    rows = db.select(f"""PREFIX rm: <{RM}> PREFIX dcterms: <http://purl.org/dc/terms/>
SELECT ?g ?id WHERE {{ GRAPH ?g {{ ?p a rm:programme ; rm:managedBy "ke-roadmap-app" ; dcterms:identifier ?id }} }}""")
                    self.drop_pending(db)
                    drop = set(self._drops())
                    got = {}
                    for r in rows:
                        if r["g"] in drop:
                            continue
                        doc = model.from_ntriples(db.get_graph(r["g"]), r["g"])
                        if doc:
                            got[doc["id"]] = doc
                    self.ensure_vocabulary(db)
                    if got:
                        self.programs = got
                        nt = db.get_graph(G_XP)
                        self.links = model.cross_from_ntriples(nt, self.programs) if nt.strip() else (clinks or [])
                        self.source = "graphdb"
                        self._cache_all()
                        return
                except GraphError as e:
                    self.last_error = str(e)
            if cached:
                self.programs, self.links, self.source = cached, clinks or [], "cache"
                return
            from .seed import seed
            self.programs, self.links = seed(self.roadmap_dir, self.registry())
            self.source = "seed"
            for pid in self.programs:
                self.save(pid)
            self.save_links()

    def ensure_vocabulary(self, db: GraphDB) -> list:
        """Append the delivery-roadmap additions and the shapes to GraphDB once. A file counts as loaded when its first
        class is already in the ontology graph (version numbers are left to graphsync, which owns that line)."""
        done = []
        g = self.roadmap_dir / "graphs"
        try:
            for f in sorted(g.glob("delivery-roadmap-*-additions.ttl")):
                text = f.read_text(encoding="utf-8")
                m = re.search(r"^rm:([\w-]+) a owl:Class", text, re.M)
                if m and db.select(f"SELECT ?p WHERE {{ GRAPH <{RM}> {{ <{RM}{m.group(1)}> ?p ?o }} }} LIMIT 1"):
                    continue
                db.post_graph(RM, text)
                done.append(f.name)
            sh = g / "shapes-delivery-roadmap.ttl"
            if sh.exists() and (done or not db.select(f"SELECT ?s WHERE {{ GRAPH <{model.G_SHAPES}> {{ ?s ?p ?o }} }} LIMIT 1")):
                db.put_graph(model.G_SHAPES, sh.read_text(encoding="utf-8"))
                done.append(sh.name)
        except (GraphError, OSError) as e:
            self.last_error = str(e)
        return done

    def reload_from_graphdb(self) -> dict:
        with self.lock:
            old = self.programs, self.links
            self.programs = {}
            for p in (self.state / "programs").glob("*.json"):
                p.rename(p.with_suffix(".bak"))
            try:
                self.load()
            finally:
                for p in (self.state / "programs").glob("*.bak"):
                    if self.source == "graphdb":
                        p.unlink()
                    else:
                        p.rename(p.with_suffix(".json"))
                if not self.programs:
                    self.programs, self.links = old
            return {"source": self.source, "programs": len(self.programs)}

    # ------------------------------------------------------------ save and publish
    def _cache_all(self) -> None:
        for pid, d in self.programs.items():
            (self.state / "programs" / f"{pid}.json").write_text(json.dumps(d, indent=1))
        (self.state / "cross-program.json").write_text(json.dumps(self.links, indent=1))

    def save(self, pid: str) -> dict:
        with self.lock:
            d = self.programs[pid]
            d.setdefault("graph", model.graph_iri(pid))
            schedule.replan(d)
            (self.state / "programs" / f"{pid}.json").write_text(json.dumps(d, indent=1))
            return self._publish(pid)

    def save_links(self) -> dict:
        with self.lock:
            (self.state / "cross-program.json").write_text(json.dumps(self.links, indent=1))
            return self._publish("__links__")

    def _publish(self, key: str) -> dict:
        db = self.db()
        if not db:
            return {"published": False, "reason": "GraphDB switched off"}
        try:
            if key == "__links__":
                db.put_graph(G_XP, model.cross_to_turtle(self.links, self.programs))
            else:
                d = self.programs[key]
                db.put_graph(d["graph"], model.to_turtle(d))
            self.pending.discard(key)
            return {"published": True}
        except GraphError as e:
            self.pending.add(key)
            self.last_error = str(e)
            return {"published": False, "reason": str(e)}

    def publish_pending(self) -> dict:
        with self.lock:
            keys = sorted(self.pending) or list(self.programs) + ["__links__"]
            res = {k: self._publish(k) for k in keys}
            left = self.drop_pending()
            return {"results": res, "pending": sorted(self.pending) + [f"drop {g}" for g in left]}

    # ------------------------------------------------------------ remove, back up and restore programs
    def _drops(self) -> list:
        try:
            return json.loads(self.drop_file.read_text()) if self.drop_file.exists() else []
        except ValueError:
            return []

    def drop_pending(self, db: GraphDB | None = None) -> list:
        """Drop the named graphs of removed programs; any GraphDB could not drop yet stay listed and are retried."""
        left = self._drops()
        db = db or self.db()
        if not db or not left:
            return left
        keep = []
        for g in left:
            if any(d.get("graph") == g for d in self.programs.values()):
                continue                                   # restored or re-created since: the graph is in use again
            try:
                db.delete_graph(g)
            except GraphError as e:
                self.last_error = str(e)
                keep.append(g)
        self.drop_file.write_text(json.dumps(keep, indent=1))
        return keep

    def backup(self, pid: str, why: str) -> str:
        """Keep a removed or replaced program, with the links that touch it, so it can be restored."""
        self.removed_dir.mkdir(exist_ok=True)
        d = self.programs[pid]
        stamp = model.now_iso().replace(":", "").replace("-", "")[:15]
        name = f"{slug(pid)}--{stamp}--{why}.json"
        touch = [l for l in self.links if self.link_touches(l, pid)]
        (self.removed_dir / name).write_text(json.dumps({"why": why, "at": model.now_iso(), "program": d, "links": touch}, indent=1))
        return name

    @staticmethod
    def link_touches(l: dict, pid: str) -> bool:
        return str(l.get("from") or "").split(":")[0] == pid or str(l.get("to") or "").split(":")[0] == pid

    def remove(self, pid: str, delete_exports: bool = True) -> dict:
        """Take a program out of the roadmap: back it up, drop its named graph, drop the links that touch it from the
        cross-program graph, and delete the files Export wrote for it. The project's folder and documents stay."""
        with self.lock:
            d = self.programs[pid]
            saved = self.backup(pid, "removed")
            del self.programs[pid]
            self.pending.discard(pid)
            (self.state / "programs" / f"{pid}.json").unlink(missing_ok=True)
            before = len(self.links)
            self.links = [l for l in self.links if not self.link_touches(l, pid)]
            drops = self._drops()
            if d.get("graph") and d["graph"] not in drops:
                drops.append(d["graph"])
            self.drop_file.write_text(json.dumps(drops, indent=1))
            left = self.drop_pending()
            res = self.save_links()
            files = self.delete_exports(d) if delete_exports else []
            return {"removed": pid, "backup": saved, "linksRemoved": before - len(self.links), "filesDeleted": files,
                    "graphDropped": d.get("graph") not in left, **res}

    def delete_exports(self, d: dict) -> list:
        """Delete what Export wrote for a program (its Turtle file and program.json) and its manifest entry."""
        out, gone = self.roadmap_dir / "graphs", []
        for f in [out / f"{slug(d['id'])}.ttl"] + ([self.roadmap_dir / d["folder"] / "program.json"] if d.get("folder") else []):
            if f.exists():
                f.unlink()
                gone.append(f.relative_to(self.roadmap_dir).as_posix())
        man = out / "graphs.json"
        if man.exists():
            try:
                m = json.loads(man.read_text())
                m["graphs"] = [g for g in m.get("graphs", []) if g.get("graph") != d.get("graph")]
                man.write_text(json.dumps(m, indent=1))
            except ValueError:
                pass
        return gone

    def removed(self) -> list:
        out = []
        files = sorted(self.removed_dir.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True) if self.removed_dir.exists() else []
        for f in files:
            try:
                j = json.loads(f.read_text())
            except ValueError:
                continue
            p = j.get("program", {})
            out.append({"file": f.name, "id": p.get("id"), "label": p.get("label"), "why": j.get("why"), "at": j.get("at"),
                        "deliverables": len(p.get("deliverables", [])), "links": len(j.get("links", [])), "loaded": p.get("id") in self.programs})
        return out

    def restore(self, name: str) -> dict:
        with self.lock:
            f = self.removed_dir / Path(name).name
            if not f.exists():
                raise ValueError(f"No backup named {name}")
            j = json.loads(f.read_text())
            d = j["program"]
            if d["id"] in self.programs:
                raise ValueError(f"{d['id']} is loaded: remove it first, then restore the backup")
            self.programs[d["id"]] = d
            have = {l["id"] for l in self.links}
            back = [l for l in j.get("links", []) if l["id"] not in have and all(
                not x or str(x).split(":")[0] in self.programs for x in (l.get("from"), l.get("to")))]
            self.links += back
            self.drop_file.write_text(json.dumps([g for g in self._drops() if g != d.get("graph")], indent=1))
            res = self.save(d["id"])
            self.save_links()
            return {"restored": d["id"], "links": len(back), **res}

    # ------------------------------------------------------------ registry and SKL (read only)
    def registry(self, refresh: bool = False) -> dict:
        if self._registry is not None and not refresh:
            return self._registry
        out = {}
        db = self.db()
        if db:
            try:
                rows = db.select(f"""PREFIX rm: <{RM}> PREFIX dcterms: <http://purl.org/dc/terms/> PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?c ?id ?label ?grp ?phase ?def ?type WHERE {{ GRAPH <{G_REG}> {{ ?c dcterms:identifier ?id ; skos:prefLabel ?label ; a ?type .
  OPTIONAL {{ ?c rm:inGroup ?grp }} OPTIONAL {{ ?c rm:registryPhase ?phase }} OPTIONAL {{ ?c skos:definition ?def }} FILTER(STRSTARTS(STR(?type), "{RM}")) }} }}""")
                for r in rows:
                    out[r["id"]] = {"id": r["id"], "label": r["label"], "iri": r["c"], "group": (r.get("grp") or "").split("group-")[-1],
                                    "phase": r.get("phase", ""), "description": r.get("def", ""), "type": r["type"].replace(RM, ""),
                                    "deliverables": [], "from": "graphdb"}
            except GraphError as e:
                self.last_error = str(e)
        cat = self.repo_root / "KE Semantic Services" / "registry" / "catalog.json"
        if cat.exists():
            try:
                for cid, e in json.loads(cat.read_text())["entries"].items():
                    o = out.setdefault(cid, {"id": cid, "label": e.get("name") or cid, "iri": G_REG + "component-" + slug(cid),
                                             "group": e.get("group", ""), "phase": e.get("phase", ""), "description": e.get("description", ""),
                                             "type": e.get("type", ""), "from": "catalog.json"})
                    o["deliverables"] = e.get("deliverables", [])
            except (ValueError, KeyError):
                pass
        self._registry = out
        return out

    def skl_services(self) -> list:
        db = self.db()
        if not db:
            return []
        try:
            return db.select("""PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT DISTINCT ?svc ?label ?g WHERE { GRAPH ?g { ?svc a <https://www.insperity.com/ontology/core/service> ; skos:prefLabel ?label } }""")
        except GraphError as e:
            self.last_error = str(e)
            return []

    # ------------------------------------------------------------ export to the repository (GitHub)
    def export(self) -> dict:
        with self.lock:
            out = self.roadmap_dir / "graphs"
            out.mkdir(exist_ok=True)
            files, errs = [], []
            others = {d["graph"] for d in self.programs.values()} | {G_XP}
            manifest = []
            for pid, d in sorted(self.programs.items()):
                ttl = model.to_turtle(d)
                bad = sorted({u for u in re.findall(r"<(https://www\.insperity\.com/resource/delivery-roadmap/[^>]*)>", ttl)
                              if any(u.startswith(o) for o in others if o != d["graph"])})
                if bad:
                    errs.append(f"{pid} references other programs: {bad[:3]}")
                (out / f"{slug(pid)}.ttl").write_text(ttl, encoding="utf-8")
                files.append(f"graphs/{slug(pid)}.ttl")
                manifest.append({"file": f"{slug(pid)}.ttl", "graph": d["graph"], "method": "PUT"})
                if d.get("folder"):
                    f = self.roadmap_dir / d["folder"]
                    f.mkdir(exist_ok=True)
                    (f / "program.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
                    files.append(f"{d['folder']}/program.json")
            (out / "cross-program.ttl").write_text(model.cross_to_turtle(self.links, self.programs), encoding="utf-8")
            files.append("graphs/cross-program.ttl")
            manifest.append({"file": "cross-program.ttl", "graph": G_XP, "method": "PUT"})
            keep = [{"file": f.name, "graph": RM, "method": "POST"} for f in sorted(out.glob("delivery-roadmap-*-additions.ttl"))]
            if (out / "shapes-delivery-roadmap.ttl").exists():
                keep.append({"file": "shapes-delivery-roadmap.ttl", "graph": model.G_SHAPES, "method": "PUT"})
            (out / "graphs.json").write_text(json.dumps({"repository": self.settings()["graphdb"]["repository"], "generated": model.now_iso(),
                                                         "graphs": keep + manifest}, indent=1))
            return {"files": files, "errors": errs}
