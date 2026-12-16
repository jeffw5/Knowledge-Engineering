"""Semantic Services Workbench web interface: a KE Workbench-style shell for running and operating the fabric.

    python -m ke_fabric.web            # http://127.0.0.1:8765, using ./runs and ./registry
    python -m ke_fabric.web --open     # and open the browser
    python -m ke_fabric.web --demo     # sample data in a temporary folder, no API calls

Binds to localhost. Write requests must carry the X-KE-VT header and a same-origin Origin,
so other websites open in your browser cannot drive it.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from ..history import ChangeLog, Git
from ..intake import KINDS as INTAKE_KINDS
from ..intake import STAGES as INTAKE_STAGES
from ..intake import ClaudeExtractor, IntakeError, IntakeStore, demo_extractor, extraction_context
from ..crosswalk import Crosswalk, CrosswalkError, make_snapshot, rules_map_snapshot, ttl_from_html
from ..graphsync import ONTOLOGY_UPDATE, GraphDB, GraphError, GraphSync
from ..ssot import CALC_DOMAINS, FUNCTIONS, LIFECYCLES, RULE_TYPES, Workbench, WorkbenchError, find_workbenches
from ..library import CATEGORIES, DOC_STATUSES, DocLibrary
from ..registry import GROUPS, SLUG_TO_AGENT, STATUSES, TYPES, AgentRegistry, CatalogRegistry, RegistryError
from ..releases import NOTES_DOC, ReleaseManager
from ..schema import HANDOFF_SCHEMA
from ..workspace import UnsafeArtifactPath, safe_relative_path
from .data import RunStore
from .launcher import RunManager, Settings, environment_status

# The interface lives at the top of the Semantic Services Workbench folder, like the KE Workbench:
# index.html, assets/, tools/. Only those are served as static files.
STATIC_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIRS = {"assets", "tools"}
STATIC_SUFFIXES = {".html", ".css", ".js", ".svg", ".png", ".ico"}
MAX_BODY = 36 * 1024 * 1024   # documents up to 25 MB, sent base64-encoded
MAX_CONTEXT_BYTES = 2 * 1024 * 1024


class App:
    """Everything the handlers need, wired once."""

    def __init__(self, home: Path, runner_factory=None, demo: bool = False, extractor_factory=None) -> None:
        self.home = Path(home).resolve()
        self.demo = demo
        self.runs_dir = self.home / "runs"
        self.log = ChangeLog(self.home / "registry" / "changelog.jsonl")
        self.agents = AgentRegistry(self.home / "registry", on_change=self.log.add)
        self.components = CatalogRegistry(self.home / "registry", on_change=self.log.add)
        self.library = DocLibrary(self.home / "docs", on_change=self.log.add)
        self.settings = Settings(self.home / "registry" / "settings.json")
        self.releases = ReleaseManager(self.home, self.agents, self.components, self.library, self.log)
        self.git = Git(self.home)
        self._workbench: Workbench | None = None
        self._extracting: set[str] = set()
        self.intake = IntakeStore(self.home / "intake", self.components, on_change=self.log.add,
                                  ssot_index=self._ssot_index)
        self.components.ssot_lookup = self.intake.ssot_for_entry
        self.releases.intake = self.intake
        self.crosswalk = Crosswalk(self.home / "crosswalk", on_change=self.log.add)
        self.releases.crosswalk = self.crosswalk
        self.extractor_factory = extractor_factory
        self._seed()
        # GraphDB sync: the registry writes its graph, and slips and SSOT changes are flagged across portfolios.
        self.sync = GraphSync(self.home, self.components, log=self.log)
        log_add = self.log.add

        def on_registry_change(kind, target, summary, **data):
            out = log_add(kind, target, summary, **data)
            self.sync.on_change(kind, target, summary, **data)
            return out
        self.components._emit = on_registry_change
        self.manager = RunManager(self.runs_dir, self.agents, self.settings, runner_factory,
                                  on_finish=self._on_finish)
        self.store = RunStore(self.runs_dir, self.agents, self.components, self.manager.active_ids)

    def _seed(self) -> None:
        """First start in a folder: put the reference documents in the library and cut release 1.0.0."""
        if not self.library.exists():
            spec = next((p for folder in (self.home, STATIC_ROOT) for p in sorted(folder.glob("*.pdf"))
                         if "specification" in p.name.lower()), None)
            if spec is not None:
                self.library.add({"title": "Virtual Engineering Team & Agentic Fabric Specification",
                                  "category": "Specification", "status": "approved", "owner": "KE Architecture",
                                  "summary": "The specification the Virtual Team implements: hub-and-spoke agents, "
                                             "handoff schema, lifecycle state machine and agent prompts."},
                                 spec.name, spec.read_bytes(), "Original specification", did="agentic-fabric-specification")
            design = Path(__file__).resolve().parents[1] / "seed" / "KE_Virtual_Team_Design.md"
            self.library.add({"title": "KE Virtual Team — Design", "category": "Design", "status": "approved",
                              "owner": "KE Architecture",
                              "summary": "How the Virtual Team, the Semantic Services catalog, version control and the "
                                         "workbench interface are designed."},
                             design.name, design.read_bytes(), "Design as built for release 1.0.0",
                             did="ke-virtual-team-design")
        self.releases.seed()

    def _on_finish(self, run_id: str, outcome: dict) -> None:
        cid = (outcome.get("meta") or {}).get("component_id")
        if cid:
            self.components.link_run(cid, run_id)

    # ------------------------------------------------------------ actions
    def start_run(self, body: dict) -> dict:
        artifacts = []
        for f in body.get("files") or []:
            path = str(f.get("file_path", "")).strip()
            safe_relative_path(path)
            artifacts.append({"file_path": path, "content": str(f.get("content", "")),
                              "language": str(f.get("language") or "text")})
        comp_ids = [c for c in body.get("component_ids") or [] if isinstance(c, str)]
        for cid in comp_ids:
            files = self.components.files(cid)
            prefix = f"{cid}/" if len(comp_ids) > 1 else ""
            artifacts += [{**a, "file_path": prefix + a["file_path"]} for a in files]
        if sum(len(a["content"].encode("utf-8")) for a in artifacts) > MAX_CONTEXT_BYTES:
            raise RegistryError("context files exceed 2 MB; attach fewer or smaller files")
        meta = {"launched_from": "web", "purpose": body.get("purpose") or "build",
                "context_components": comp_ids, "context_files": [a["file_path"] for a in artifacts]}
        if len(comp_ids) == 1:
            meta["component_id"] = comp_ids[0]
        run_id = self.manager.start(str(body.get("request", "")), artifacts, meta)
        if meta.get("component_id"):
            self.components.link_run(meta["component_id"], run_id)
        return {"run_id": run_id}

    def rerun(self, run_id: str) -> dict:
        d = self.store.resolve(run_id)
        if d is None:
            raise RegistryError("no such run")
        first = next((e["payload"] for e in self.store.events(d) if "payload" in e), None)
        if first is None:
            raise RegistryError("that run has no recorded request")
        old = self.store.meta(run_id)
        meta = {"launched_from": "web", "purpose": old.get("purpose", "build"), "rerun_of": run_id,
                "context_components": old.get("context_components", []),
                "context_files": [a["file_path"] for a in first["context_payload"]["artifacts"]]}
        if old.get("component_id"):
            meta["component_id"] = old["component_id"]
        new_id = self.manager.start(first["original_user_prompt"], first["context_payload"]["artifacts"], meta)
        if meta.get("component_id"):
            self.components.link_run(meta["component_id"], new_id)
        return {"run_id": new_id}

    def run_component(self, cid: str, body: dict) -> dict:
        mode = body.get("mode", "")
        request, artifacts = self.components.run_request(cid, mode, str(body.get("instruction", "")))
        entry = self.components.get(cid)
        meta = {"launched_from": "web", "purpose": mode, "component_id": cid,
                "component_version": entry["current_version"],
                "context_files": [a["file_path"] for a in artifacts]}
        run_id = self.manager.start(request, artifacts, meta)
        self.components.link_run(cid, run_id)
        return {"run_id": run_id}

    def _approved(self, run_id: str) -> dict:
        final = self.store.final_payload(run_id)
        if final is None:
            raise RegistryError("only an approved run can be saved to the registry")
        return final

    ENTRY_FIELDS = ("name", "code", "group", "type", "status", "description", "owner", "inputs", "outputs",
                    "guardrails", "system_prompt", "depends_on", "phase", "source", "deliverables",
                    "change_requirement")

    def register_component(self, body: dict) -> dict:
        fields = {k: body[k] for k in self.ENTRY_FIELDS if k in body}
        run_id = str(body.get("run_id") or "")
        if not run_id:
            return self.components.create(fields)
        final = self._approved(run_id)
        return self.components.create(fields, final, run_id, self.store.meta(run_id).get("prompt_versions"))

    def component_version(self, cid: str, body: dict) -> dict:
        run_id = str(body.get("run_id", ""))
        final = self._approved(run_id)
        return self.components.add_version(cid, final, run_id, self.store.meta(run_id).get("prompt_versions"),
                                           str(body.get("note", "")))

    def adopt_patch(self, agent: str, run_id: str) -> dict:
        patch = next((p for p in self.store._patches(agent) if p["run_id"] == run_id), None)
        if patch is None:
            raise RegistryError("no pending patch for this agent from that run")
        v = self.agents.add_version(agent, patch["proposed"], source="patch", run_id=run_id,
                                    note=f"Maintenance patch approved by the Tester in run {run_id}")
        return {"version": v}

    # ---------------------------------------------------- documents
    @staticmethod
    def _decode(body: dict) -> tuple[str, bytes]:
        name = str(body.get("filename") or "")
        try:
            data = base64.b64decode(str(body.get("data_base64") or ""), validate=True)
        except ValueError:
            raise RegistryError("file data is not valid base64") from None
        return name, data

    def add_document(self, body: dict) -> dict:
        name, data = self._decode(body)
        fields = {k: body[k] for k in ("title", "category", "status", "owner", "summary") if k in body}
        return self.library.add(fields, name, data, str(body.get("note", "")))

    def add_document_version(self, did: str, body: dict) -> dict:
        if did == NOTES_DOC:
            raise RegistryError("release notes are generated by the Releases tool")
        name, data = self._decode(body)
        return self.library.add_version(did, name, data, str(body.get("note", "")))

    # ----------------------------------------------------- releases
    def releases_view(self) -> dict:
        cur = self.releases.current()
        return {"current": cur, "releases": self.releases.releases(), "unreleased": self.releases.unreleased(),
                "suggest": self.releases.suggest(), "snapshot": self.releases.snapshot()}

    def cut_release(self, body: dict) -> dict:
        version = str(body.get("version", "")).strip()
        commit, tag = bool(body.get("git_commit")), bool(body.get("git_tag"))
        if (commit or tag) and not self.git.available():
            raise RegistryError("this folder is not inside a Git repository")
        if tag and not commit:
            raise RegistryError("tagging needs the release committed first")
        git_info = {"tag": f"vt-v{version}"} if tag else None
        rel = self.releases.cut(version, str(body.get("title", "")), str(body.get("notes", "")), git_info)
        out = {"release": rel}
        if commit:
            try:
                out["commit"] = self.git.commit(f"Semantic Services Workbench release {version}: {rel['title']}")
                if tag:
                    self.git.tag(f"vt-v{version}", f"Semantic Services Workbench {version}: {rel['title']}")
                    out["tag"] = f"vt-v{version}"
            except RuntimeError as exc:
                out["git_error"] = str(exc)
        return out

    # ------------------------------------------------- design intake
    def workbench(self) -> Workbench | None:
        folder = self.settings.get().get("ke_workbench_dir") or ""
        if not folder:
            self._workbench = None
            return None
        if self._workbench is None or str(self._workbench.folder) != str(Path(folder).expanduser().resolve()):
            try:
                self._workbench = Workbench(folder)
            except WorkbenchError:
                self._workbench = None
        return self._workbench

    def _ssot_index(self) -> dict | None:
        wb = self.workbench()
        try:
            return wb.index() if wb else None
        except (OSError, ValueError):
            return None

    def workbench_view(self) -> dict:
        folder = self.settings.get().get("ke_workbench_dir") or ""
        out = {"configured": folder, "candidates": [], "status": None, "error": None}
        if folder:
            try:
                out["status"] = Workbench(folder).status()
            except (WorkbenchError, OSError, ValueError) as exc:
                out["error"] = str(exc)
        else:
            out["candidates"] = find_workbenches(self.home)
        return out

    def set_workbench(self, folder: str) -> dict:
        folder = str(folder or "").strip()
        if folder:
            Workbench(folder)   # raises WorkbenchError if the Rules Map is not there
        before = self.settings.get().get("ke_workbench_dir")
        self.settings.update({"ke_workbench_dir": folder})
        if before != folder:
            self.log.add("settings.update", "settings", f"KE Workbench folder set to {folder or '(none)'}")
        return self.workbench_view()

    def full_overlay(self) -> dict:
        """The SSOT pre-load: approved design-intake items plus the approved crosswalk."""
        ov = self.intake.overlay()
        if self.crosswalk.exists():
            ov.update(self.crosswalk.contribution())
        return ov

    def find_peo_map(self) -> tuple[dict, dict, int]:
        """The PEO Standards & Compliance Map in the library: (doc, ttl files, version)."""
        for d in self.library.list():
            path, ver = self.library.path(d["id"], d["current_version"])
            if not ver["filename"].lower().endswith((".html", ".htm")):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if 'data-file="peo-standards.ttl"' in text:
                return d, ttl_from_html(text), ver["version"]
        raise CrosswalkError("add the PEO Standards & Compliance Map (the .html page) to the Document Library first")

    def install_peo_map(self) -> dict:
        """Put the PEO Standards & Compliance Map (and its guide) in the KE Workbench's sidebar."""
        wb = self.workbench()
        if wb is None:
            raise RegistryError("set the KE Workbench folder first (Design Intake, 03 Publish)")
        doc, _, version = self.find_peo_map()
        path, _ = self.library.path(doc["id"], version)
        out = {"map": wb.install_tool(
            tool_id="peo-standards-compliance-map", code="PM", filename="peo-standards-compliance-map.html",
            content=path.read_bytes(), title="PEO Standards & Compliance Map", group="rules", after="ssot-rules-map",
            desc="Federal, state, county and municipal employment law for a PEO: which standards apply at a worksite and "
                 "headcount, what each requires, who carries it, and how laws yield to each other. The source of the laws "
                 "in the SSOT crosswalk.",
            functions=["Impact visualization"], std=["3.5"])}
        guide = next((d for d in self.library.list() if d["id"] != doc["id"] and "PEO Standards" in d["title"]
                      and "Guide" in d["title"]), None)
        if guide:
            gpath, _ = self.library.path(guide["id"], guide["current_version"])
            if gpath.suffix.lower() in (".html", ".htm"):
                out["guide"] = wb.install_tool(
                    tool_id="peo-standards-compliance-map-guide", code="PG", filename="peo-standards-compliance-map-guide.html",
                    content=gpath.read_bytes(), title="PEO Standards & Compliance Map — Guide", group="reference",
                    after="guide", desc="How executives, legal, compliance, risk and technical leaders use the PEO Standards & "
                                        "Compliance Map.")
        self.log.add("ssot.install-tool", doc["id"], f"Added {doc['title']} v{version}"
                     + (" and its guide" if "guide" in out else "") + " to the KE Workbench (Rules & logic)")
        return {**out, **self.workbench_view()}

    def build_crosswalk(self) -> dict:
        doc, ttls, version = self.find_peo_map()
        wb = self.workbench()
        if wb is not None:
            rm, rm_src = make_snapshot(wb.data()), f"KE Workbench Rules Map ({wb.page})"
        else:
            rm, rm_src = rules_map_snapshot(), "Rules Map snapshot bundled with the Virtual Team (KE Workbench folder not set)"
        return self.crosswalk.build(ttls, rm, self.intake.overlay(), sources={
            "peo_map": {"doc_id": doc["id"], "title": doc["title"], "version": version}, "rules_map": rm_src})

    def intake_view(self) -> dict:
        ov = self.full_overlay()
        return {"extractions": self.intake.list(), "kinds": INTAKE_KINDS, "stages": INTAKE_STAGES,
                "rule_types": RULE_TYPES, "lifecycles": LIFECYCLES, "functions": FUNCTIONS,
                "calc_domains": CALC_DOMAINS,
                "overlay": {**{k: len(ov[k]) for k in ("rules", "econs", "ecalcs", "consumers", "rows")},
                            "std": len(ov.get("std", [])),
                            "std_links": sum(len(v) for v in ov.get("stdLinks", {}).values())
                            + sum(len([x for x in r[5].split("; ") if x]) for r in ov.get("std", []))},
                "workbench": self.workbench_view(), "running": sorted(self._extracting)}

    def start_extraction(self, body: dict) -> dict:
        did = str(body.get("doc_id") or "")
        doc = self.library.get(did)
        version = int(body.get("version") or doc["current_version"])
        path, ver = self.library.path(did, version)
        if self.extractor_factory is not None:
            extractor, by = self.extractor_factory(self.settings.get()), "custom"
        elif self.demo:
            extractor, by = demo_extractor, "demo"
        else:
            env = environment_status()
            if not (env["anthropic_sdk"] and env["api_key_set"]):
                raise RegistryError("extraction calls Claude: " + " ".join(
                    p for p in env["problems"] if "anthropic" in p or "API" in p))
            st = self.settings.get()
            extractor, by = ClaudeExtractor(st["model"], int(st["max_tokens"])), "claude"
        xid = self.intake.begin(doc, version, ver["filename"], by)
        ctx = extraction_context(self.components.list(), self._ssot_index(), self.intake.approved_refs())
        kwargs = {"filename": ver["filename"], "media_type": ver.get("media_type") or "", "data": path.read_bytes(),
                  "title": doc["title"], "context": ctx, "instructions": str(body.get("instructions") or "")}
        self._extracting.add(xid)

        def work():
            try:
                self.intake.run(xid, extractor, **kwargs)
            finally:
                self._extracting.discard(xid)

        if body.get("wait"):
            work()
        else:
            threading.Thread(target=work, name=f"extract-{xid}", daemon=True).start()
        return {"extraction_id": xid}

    def publish_overlay(self) -> dict:
        wb = self.workbench()
        if wb is None:
            raise RegistryError("set the KE Workbench folder first")
        ov = self.full_overlay()
        out = wb.publish(ov)
        self.log.add("ssot.publish", "ssot-preload",
                     f"Published the SSOT pre-load to the KE Workbench Rules Map: {len(ov['rules'])} rules, "
                     f"{len(ov['econs'])} constraints, {len(ov['ecalcs'])} calcs, {len(ov['consumers'])} consumers, "
                     f"{len(ov['rows'])} links, {len(ov.get('std', []))} crosswalk authorities"
                     + (" (loader installed)" if out["loader_installed_now"] else ""))
        return out

    def status(self) -> dict:
        env = environment_status()
        if self.demo:
            env = {**env, "ready": True, "problems": [], "demo": True}
        cur = self.releases.current()
        return {"environment": env, "settings": self.settings.get(), "demo": self.demo,
                "release": cur["version"] if cur else None,
                "home": str(self.home), "active_runs": sorted(self.manager.active_ids())}


def make_handler(app: App):
    class Handler(BaseHTTPRequestHandler):
        server_version = "KEVirtualTeam/1.0"

        def log_message(self, fmt, *args):
            pass

        # ------------------------------------------------------- plumbing
        def _send(self, status: int, body: bytes, ctype: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; "
                             "frame-src 'self'; frame-ancestors 'self'; connect-src 'self'; object-src 'self'")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, obj, status: int = 200) -> None:
            self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _error(self, status: int, msg: str) -> None:
            self._json({"error": msg}, status)

        def _static(self, rel: str) -> None:
            parts = rel.split("/")
            if not (rel == "index.html" or (len(parts) > 1 and parts[0] in STATIC_DIRS)):
                return self._error(404, "not found")
            target = (STATIC_ROOT / rel).resolve()
            if STATIC_ROOT not in target.parents or target.suffix not in STATIC_SUFFIXES or not target.is_file():
                return self._error(404, "not found")
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or target.suffix == ".js":
                ctype += "; charset=utf-8"
            self._send(200, target.read_bytes(), ctype)

        def _file(self, path: Path, ver: dict, download: bool) -> None:
            data = path.read_bytes()
            ctype = ver.get("media_type") or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            # Library documents are content, not part of the app: HTML and SVG never run script here.
            if "html" in ctype:
                # HTML documents (interactive maps, guides) may run their own script, but only in a sandbox with an
                # opaque origin: no access to the workbench, its storage or its API, no network calls of their own.
                self.send_header("Content-Security-Policy",
                                 "sandbox allow-scripts allow-popups allow-popups-to-escape-sandbox; default-src 'none'; "
                                 "script-src 'unsafe-inline' https://cdnjs.cloudflare.com https://cdn.jsdelivr.net; "
                                 "style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
                                 "img-src 'self' data: https:; connect-src 'none'; form-action 'none'; base-uri 'none'")
            elif "svg" in ctype:
                self.send_header("Content-Security-Policy", "sandbox; default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'")
            disp = "attachment" if download or not ctype.startswith(("application/pdf", "image/", "text/")) else "inline"
            self.send_header("Content-Disposition", f'{disp}; filename="{path.name}"')
            self.end_headers()
            self.wfile.write(data)

        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                raise RegistryError("request body too large")
            raw = self.rfile.read(n) if n else b"{}"
            try:
                data = json.loads(raw or b"{}")
            except json.JSONDecodeError:
                raise RegistryError("body must be JSON") from None
            if not isinstance(data, dict):
                raise RegistryError("body must be a JSON object")
            return data

        def _write_allowed(self) -> bool:
            if self.headers.get("X-KE-VT") != "1":
                return False
            origin = self.headers.get("Origin")
            host = self.headers.get("Host", "")
            return origin is None or origin in (f"http://{host}", f"https://{host}")

        # ---------------------------------------------------------- routes
        def do_HEAD(self) -> None:  # noqa: N802
            self.do_GET()

        def do_GET(self) -> None:  # noqa: N802
            url = urlparse(self.path)
            parts = [unquote(p) for p in url.path.strip("/").split("/") if p]
            q = parse_qs(url.query)
            try:
                if not parts:
                    return self._static("index.html")
                if parts == ["favicon.ico"]:
                    return self._send(204, b"", "image/x-icon")
                if parts[0] != "api":
                    return self._static("/".join(parts))
                api = parts[1:]
                if api == ["status"]:
                    return self._json(app.status())
                if api == ["settings"]:
                    return self._json(app.settings.get())
                if api == ["overview"]:
                    return self._json(app.store.overview())
                if api == ["schema"]:
                    return self._json(HANDOFF_SCHEMA)
                if len(api) == 2 and api[0] == "runs":
                    d = app.store.run_detail(api[1])
                    return self._json(d) if d else self._error(404, "no such run")
                if len(api) == 3 and api[0] == "runs" and api[2] == "artifact":
                    a = app.store.artifact(api[1], (q.get("path") or [""])[0])
                    return self._json(a) if a else self._error(404, "no such artifact")
                if api == ["agents"]:
                    return self._json(app.store.agents_index())
                if len(api) >= 2 and api[0] == "agents" and api[1] in SLUG_TO_AGENT:
                    agent = SLUG_TO_AGENT[api[1]]
                    if len(api) == 2:
                        return self._json(app.store.agent_detail(agent))
                    if len(api) == 4 and api[2] == "versions":
                        return self._json({"version": int(api[3]), "prompt": app.store.version_text(agent, int(api[3]))})
                if api == ["library"]:
                    return self._json({"docs": app.library.list(), "categories": CATEGORIES, "statuses": DOC_STATUSES})
                if len(api) == 2 and api[0] == "library":
                    return self._json(app.library.get(api[1]))
                if len(api) == 3 and api[0] == "library" and api[2] == "file":
                    v = int((q.get("version") or ["0"])[0]) or None
                    path, ver = app.library.path(api[1], v)
                    return self._file(path, ver, bool(q.get("download")))
                if api == ["changelog"]:
                    return self._json(app.log.entries(limit=int((q.get("limit") or ["500"])[0])))
                if api == ["releases"]:
                    return self._json(app.releases_view())
                if len(api) == 3 and api[0] == "releases" and api[2] == "manifest":
                    return self._json(app.releases.manifest(api[1]))
                if api == ["git"]:
                    return self._json(app.git.status())
                if api == ["intake"]:
                    return self._json(app.intake_view())
                if len(api) == 2 and api[0] == "intake":
                    return self._json(app.intake.get(api[1]))
                if api == ["ssot", "overlay"]:
                    return self._json(app.full_overlay())
                if api == ["ssot", "overlay.js"]:
                    ov = json.dumps(app.full_overlay(), ensure_ascii=False).replace("</", "<\\/")
                    body = f"window.SSOT_PRELOAD = {ov};\n".encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/javascript; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Content-Disposition", 'attachment; filename="ssot-preload.js"')
                    self.end_headers()
                    return self.wfile.write(body)
                if api == ["ssot", "workbench"]:
                    return self._json(app.workbench_view())
                if api == ["crosswalk"]:
                    if not app.crosswalk.exists():
                        return self._json({"built_at": None})
                    return self._json(app.crosswalk.view())
                if len(api) == 3 and api[:2] == ["crosswalk", "authority"]:
                    return self._json(app.crosswalk.authority(api[2]))
                if api == ["crosswalk.ttl"]:
                    body = app.crosswalk.turtle().encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/turtle; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Content-Disposition", 'attachment; filename="ssot-crosswalk.ttl"')
                    self.end_headers()
                    return self.wfile.write(body)
                if api == ["components"]:
                    return self._json(app.components.list())
                if api == ["sync"]:
                    return self._json({**app.sync.status(), "summary": app.sync.summary()})
                if api == ["sync", "impact"]:
                    cid = (q.get("component") or [""])[0]
                    return self._json(app.sync.component_view(cid) if cid else app.sync.impact.get("records", []))
                if api == ["sync", "consumers"]:
                    return self._json(app.sync.consumers())
                if api == ["sync", "domains"]:
                    return self._json(app.sync.domains())
                if api == ["catalog"]:
                    return self._json({"groups": GROUPS, "types": TYPES, "statuses": STATUSES})
                if len(api) == 2 and api[0] == "components":
                    detail = app.store.component_detail(api[1])
                    detail["ssot"] = app.intake.ssot_for_entry(api[1])
                    detail["sync"] = app.sync.component_view(api[1])
                    return self._json(detail)
                if len(api) == 3 and api[0] == "components" and api[2] == "files":
                    v = int((q.get("version") or ["0"])[0]) or None
                    path = (q.get("path") or [""])[0]
                    files = app.components.files(api[1], v)
                    if path:
                        f = next((f for f in files if f["file_path"] == path), None)
                        return self._json(f) if f else self._error(404, "no such file")
                    return self._json([{k: f[k] for k in ("file_path", "language")} for f in files])
                return self._error(404, "not found")
            except (RegistryError, IntakeError, WorkbenchError, CrosswalkError, ValueError) as exc:
                return self._error(400, str(exc))
            except Exception as exc:
                return self._error(500, f"{type(exc).__name__}: {exc}")

        def do_POST(self) -> None:  # noqa: N802
            self._write("POST")

        def do_PUT(self) -> None:  # noqa: N802
            self._write("PUT")

        def _write(self, method: str) -> None:
            if not self._write_allowed():
                return self._error(403, "write requests must come from the Semantic Services Workbench pages")
            parts = [unquote(p) for p in urlparse(self.path).path.strip("/").split("/") if p]
            api = parts[1:] if parts[:1] == ["api"] else None
            try:
                body = self._body()
                if api is None:
                    return self._error(404, "not found")
                if method == "PUT" and api == ["settings"]:
                    before = app.settings.get()
                    after = app.settings.update(body)
                    diff = [f"{k} {before[k]} → {after[k]}" for k in after if before.get(k) != after[k]]
                    if diff:
                        app.log.add("settings.update", "settings", "Fabric settings: " + ", ".join(diff))
                    return self._json(after)
                if method == "POST" and api == ["library"]:
                    return self._json(app.add_document(body), 201)
                if method == "POST" and len(api) == 3 and api[0] == "library" and api[2] == "versions":
                    return self._json(app.add_document_version(api[1], body), 201)
                if method == "PUT" and len(api) == 2 and api[0] == "library":
                    return self._json(app.library.update(api[1], body))
                if method == "POST" and api == ["releases"]:
                    return self._json(app.cut_release(body), 201)
                if method == "POST" and api == ["git", "commit"]:
                    try:
                        return self._json({"commit": app.git.commit(str(body.get("message", "")))}, 201)
                    except RuntimeError as exc:
                        return self._error(400, str(exc))
                if method == "POST" and api == ["runs"]:
                    return self._json(app.start_run(body), 201)
                if method == "POST" and len(api) == 3 and api[0] == "runs" and api[2] == "stop":
                    return self._json({"stopping": app.manager.stop(api[1])})
                if method == "POST" and len(api) == 3 and api[0] == "runs" and api[2] == "rerun":
                    return self._json(app.rerun(api[1]), 201)
                if len(api) >= 2 and api[0] == "agents" and api[1] in SLUG_TO_AGENT:
                    agent = SLUG_TO_AGENT[api[1]]
                    if method == "PUT" and len(api) == 2:
                        app.agents.set_model(agent, body.get("model"))
                        return self._json(app.store.agent_detail(agent))
                    if method == "POST" and api[2:] == ["versions"]:
                        v = app.agents.add_version(agent, str(body.get("prompt", "")), source="edit",
                                                   note=str(body.get("note", "")))
                        return self._json({"version": v}, 201)
                    if method == "POST" and api[2:] == ["activate"]:
                        app.agents.activate(agent, int(body.get("version", 0)))
                        return self._json({"active_version": int(body["version"])})
                    if method == "POST" and api[2:] == ["adopt"]:
                        return self._json(app.adopt_patch(agent, str(body.get("run_id", ""))), 201)
                if method == "POST" and api == ["intake"]:
                    return self._json(app.start_extraction(body), 201)
                if len(api) >= 2 and api[0] == "intake":
                    xid = api[1]
                    if method == "POST" and api[2:] == ["approve-all"]:
                        kinds = [k for k in body.get("kinds") or [] if k in INTAKE_KINDS]
                        return self._json(app.intake.approve_all(xid, kinds or None))
                    if method == "POST" and api[2:] == ["rematch"]:
                        app.intake.rematch(xid)
                        return self._json(app.intake.get(xid))
                    if len(api) == 4 and api[2] == "items":
                        if method == "PUT":
                            return self._json(app.intake.edit(xid, api[3], body.get("fields") or {}))
                    if len(api) == 5 and api[2] == "items" and method == "POST":
                        act = api[4]
                        if act == "approve":
                            return self._json(app.intake.approve(xid, api[3], str(body.get("mode") or "auto")))
                        if act == "reject":
                            return self._json(app.intake.reject(xid, api[3], str(body.get("note") or "")))
                        if act == "reopen":
                            return self._json(app.intake.reopen(xid, api[3]))
                if method == "POST" and api == ["crosswalk", "build"]:
                    return self._json(app.build_crosswalk(), 201)
                if method == "POST" and api == ["crosswalk", "approve-all"]:
                    return self._json(app.crosswalk.approve_all(origin=body.get("origin") or None,
                                                                key=body.get("key") or None, rule=body.get("rule") or None))
                if method == "POST" and len(api) == 4 and api[:2] == ["crosswalk", "links"]:
                    return self._json(app.crosswalk.decide(api[2], api[3], body.get("relation") or None))
                if method == "PUT" and api == ["ssot", "workbench"]:
                    return self._json(app.set_workbench(str(body.get("folder") or "")))
                if method == "POST" and api == ["ssot", "publish"]:
                    return self._json(app.publish_overlay(), 201)
                if method == "POST" and api == ["ssot", "install-peo-map"]:
                    return self._json(app.install_peo_map(), 201)
                if method == "POST" and api == ["ssot", "uninstall"]:
                    wb = app.workbench()
                    if wb is None:
                        raise RegistryError("set the KE Workbench folder first")
                    changed = wb.uninstall()
                    if changed:
                        app.log.add("ssot.uninstall", "ssot-preload", "Removed the SSOT pre-load loader from the Rules Map")
                    return self._json(app.workbench_view())
                if method == "POST" and api == ["components"]:
                    return self._json(app.register_component(body), 201)
                if api[:1] == ["sync"]:
                    if method == "PUT" and api == ["sync", "settings"]:
                        g = app.sync.set_settings(body)
                        app.log.add("settings.update", "graphdb", f"GraphDB sync {'on' if g['enabled'] else 'off'}: {g['url']} / {g['repository']}")
                        return self._json(g)
                    if method == "POST" and api == ["sync", "run"]:
                        return self._json(app.sync.run(force=bool(body.get("force"))))
                    if method == "POST" and api == ["sync", "ontology"]:
                        s = app.sync.settings()
                        GraphDB(s["url"], s["repository"]).update(ONTOLOGY_UPDATE)
                        app.log.add("sync.ontology", "graphdb", "Delivery roadmap ontology 0.3.0 written to GraphDB")
                        return self._json({"ok": True})
                    if method == "POST" and len(api) == 4 and api[1] == "consumers":
                        comps = body.get("components")
                        return self._json(app.sync.decide_consumer(api[2], api[3], comps if isinstance(comps, list) else None))
                    if method == "POST" and len(api) == 4 and api[1] == "domains":
                        doms = body.get("domains")
                        return self._json(app.sync.decide_domain(api[2], api[3], doms if isinstance(doms, list) else None))
                if len(api) >= 2 and api[0] == "components":
                    if method == "PUT" and len(api) == 2:
                        fields = {k: body[k] for k in (*app.ENTRY_FIELDS, "current_version") if k in body}
                        return self._json(app.components.update(api[1], fields))
                    if method == "POST" and api[2:] == ["versions"]:
                        return self._json(app.component_version(api[1], body), 201)
                    if method == "POST" and api[2:] == ["run"]:
                        return self._json(app.run_component(api[1], body), 201)
                return self._error(404, "not found")
            except (RegistryError, IntakeError, WorkbenchError, CrosswalkError, UnsafeArtifactPath, ValueError, KeyError) as exc:
                return self._error(400, str(exc).strip("'"))
            except GraphError as exc:
                return self._error(502, str(exc))
            except Exception as exc:
                return self._error(500, f"{type(exc).__name__}: {exc}")

    return Handler


def serve(home: Path, host: str = "127.0.0.1", port: int = 8765, runner_factory=None,
          demo: bool = False, extractor_factory=None) -> ThreadingHTTPServer:
    app = App(home, runner_factory, demo, extractor_factory)
    httpd = ThreadingHTTPServer((host, port), make_handler(app))
    httpd.app = app  # type: ignore[attr-defined]
    app.sync.start()   # does nothing until GraphDB sync is switched on
    return httpd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ke_fabric.web", description="Semantic Services Workbench web interface")
    ap.add_argument("--home", type=Path, default=Path("."),
                    help="folder holding runs/ and registry/ (default: current folder)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1", help="keep 127.0.0.1 unless you mean to expose it")
    ap.add_argument("--open", action="store_true", help="open the interface in your browser")
    ap.add_argument("--demo", action="store_true",
                    help="sample runs and components in a temporary folder; runs use scripted agents, no API calls")
    args = ap.parse_args(argv)
    factory = None
    if args.demo:
        import tempfile

        from .demo import demo_runner_factory, make_demo_home

        args.home = make_demo_home(Path(tempfile.mkdtemp(prefix="ke_vt_demo_")))
        factory = demo_runner_factory
    httpd = serve(args.home, args.host, args.port, factory, demo=args.demo)
    url = f"http://{args.host}:{httpd.server_address[1]}/"
    print(f"Semantic Services Workbench: {url}")
    print(f"  home: {Path(args.home).resolve()}{'  (demo data)' if args.demo else ''}")
    print("  Ctrl+C to stop")
    if args.open:
        threading.Timer(0.6, webbrowser.open, [url]).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0
