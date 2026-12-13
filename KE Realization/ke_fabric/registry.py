"""Agent and component registries, stored as plain files under registry/.

registry/
  agents.json                     Virtual Team: active prompt version and model per agent
  prompts/<agent>/v<N>.md         every Virtual Team prompt version (never overwritten)
  catalog.json                    Semantic Services agents and microservices (inbound, processing,
                                  outbound, and common/shared): spec, contract, status, versions
  catalog/<id>/v<N>/...           the files of each approved build

Both registries are safe for concurrent use inside one process and write atomically.
"""
from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path

from .agents import PROMPT_FILES, load_prompt
from .runtime import _invariant_lines
from .schema import AGENTS
from .workspace import safe_relative_path, write_artifacts

SLUGS = {a: f.removesuffix(".md") for a, f in PROMPT_FILES.items()}
SLUG_TO_AGENT = {v: k for k, v in SLUGS.items()}

# Semantic Services catalog (the Virtual Team itself is the AgentRegistry above).
GROUPS = {
    "ss-inbound": "Semantic Services · Inbound",
    "ss-processing": "Semantic Services · Processing",
    "ss-outbound": "Semantic Services · Outbound",
    "ss-common": "Semantic Services · Common (shared)",
}
TYPES = {"agent": "Agent", "microservice": "Microservice", "calculation": "SSOT calculation",
         "foundation": "Platform foundation"}
STATUSES = ["planned", "approved", "deployed", "retired"]


class RegistryError(ValueError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


# ============================================================== agents
def _noop(*_a, **_k) -> None:
    return None


class AgentRegistry:
    def __init__(self, root: Path, on_change=None) -> None:
        self.root = Path(root)
        self.file = self.root / "agents.json"
        self._lock = threading.RLock()
        self._emit = on_change or _noop
        with self._lock:
            if not self.file.exists():
                self._seed()

    def _seed(self) -> None:
        data = {"agents": {}}
        for agent in AGENTS:
            text = load_prompt(PROMPT_FILES[agent])
            self._prompt_path(agent, 1).parent.mkdir(parents=True, exist_ok=True)
            self._prompt_path(agent, 1).write_text(text + "\n", encoding="utf-8")
            data["agents"][agent] = {
                "active_version": 1, "model": None,
                "versions": [{"version": 1, "created_at": _now(), "source": "spec",
                              "note": "Verbatim from the specification", "run_id": None}],
            }
        self._save(data)

    def _load(self) -> dict:
        return json.loads(self.file.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        _atomic_write(self.file, json.dumps(data, indent=2, ensure_ascii=False))

    def _prompt_path(self, agent: str, version: int) -> Path:
        return self.root / "prompts" / SLUGS[agent] / f"v{version}.md"

    @staticmethod
    def _check_agent(agent: str) -> None:
        if agent not in AGENTS:
            raise RegistryError(f"unknown agent {agent!r}")

    # ---------------------------------------------------------- reading
    def entry(self, agent: str) -> dict:
        self._check_agent(agent)
        with self._lock:
            return self._load()["agents"][agent]

    def prompt(self, agent: str, version: int | None = None) -> str:
        e = self.entry(agent)
        v = version or e["active_version"]
        path = self._prompt_path(agent, v)
        if not path.exists():
            raise RegistryError(f"{agent} has no version {v}")
        return path.read_text(encoding="utf-8").strip()

    def active_versions(self) -> dict[str, int]:
        with self._lock:
            return {a: e["active_version"] for a, e in self._load()["agents"].items()}

    def models(self) -> dict[str, str]:
        with self._lock:
            return {a: e["model"] for a, e in self._load()["agents"].items() if e.get("model")}

    def system_prompts(self, include_runtime_contract: bool = True) -> dict[str, str]:
        contract = load_prompt("runtime_contract.md") if include_runtime_contract else ""
        return {a: (f"{self.prompt(a)}\n\n{contract}" if contract else self.prompt(a)) for a in AGENTS}

    @staticmethod
    def protected_lines(agent: str) -> list[str]:
        """Role line and guardrails from the specification; every version must keep them."""
        return _invariant_lines(load_prompt(PROMPT_FILES[agent]))

    # ---------------------------------------------------------- writing
    def add_version(self, agent: str, text: str, *, source: str = "edit", note: str = "",
                    run_id: str | None = None, activate: bool = True) -> int:
        self._check_agent(agent)
        text = (text or "").replace("\r\n", "\n").strip()
        if not text:
            raise RegistryError("the prompt is empty")
        if "RUNTIME CONTRACT" in text:
            raise RegistryError("leave out the runtime contract; the runtime appends it to every prompt")
        missing = [ln for ln in self.protected_lines(agent) if ln not in text]
        if missing:
            raise RegistryError("these protected lines from the specification must stay word for word: "
                                + " | ".join(missing))
        with self._lock:
            data = self._load()
            e = data["agents"][agent]
            for v in e["versions"]:
                if self._prompt_path(agent, v["version"]).read_text(encoding="utf-8").strip() == text:
                    raise RegistryError(f"identical to version {v['version']}; activate that version instead")
            new_v = max(v["version"] for v in e["versions"]) + 1
            self._prompt_path(agent, new_v).write_text(text + "\n", encoding="utf-8")
            e["versions"].append({"version": new_v, "created_at": _now(), "source": source,
                                  "note": note.strip(), "run_id": run_id})
            if activate:
                e["active_version"] = new_v
            self._save(data)
        kind = "prompt.adopt" if source == "patch" else "prompt.version"
        self._emit(kind, agent, f"{agent} prompt v{new_v}" + (f": {note.strip()}" if note.strip() else ""), version=new_v)
        return new_v

    def activate(self, agent: str, version: int) -> None:
        self._check_agent(agent)
        with self._lock:
            data = self._load()
            e = data["agents"][agent]
            if not any(v["version"] == version for v in e["versions"]):
                raise RegistryError(f"{agent} has no version {version}")
            e["active_version"] = version
            self._save(data)
        self._emit("prompt.activate", agent, f"{agent} now uses prompt v{version}", version=version)

    def set_model(self, agent: str, model: str | None) -> None:
        self._check_agent(agent)
        model = (model or "").strip() or None
        if model and not re.fullmatch(r"[A-Za-z0-9._:-]{3,80}", model):
            raise RegistryError("model must be a model id such as claude-sonnet-5-5")
        with self._lock:
            data = self._load()
            data["agents"][agent]["model"] = model
            self._save(data)
        self._emit("agent.model", agent, f"{agent} model set to {model or 'the fabric default'}")


# ============================================================ catalog
class CatalogRegistry:
    """Semantic Services agents and microservices, grouped by stage.

    An entry starts as a specification (planned) and gains a version each time an approved
    run is saved to it. The Virtual Team builds, re-tests and extends entries.
    """

    SPEC_FIELDS = ("name", "code", "group", "type", "description", "owner", "inputs", "outputs",
                   "guardrails", "system_prompt", "depends_on")

    def __init__(self, root: Path, on_change=None) -> None:
        self.root = Path(root)
        self.file = self.root / "catalog.json"
        self._lock = threading.RLock()
        self._emit = on_change or _noop
        # Set by the web app: entry id → SSOT items (rules, constraints, calcs) linked to it by Design Intake.
        self.ssot_lookup = None

    def _load(self) -> dict:
        if not self.file.exists():
            return {"entries": {}}
        return json.loads(self.file.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        _atomic_write(self.file, json.dumps(data, indent=2, ensure_ascii=False))

    def _dir(self, eid: str, version: int) -> Path:
        return self.root / "catalog" / eid / f"v{version}"

    # ---------------------------------------------------------- reading
    def list(self) -> list[dict]:
        with self._lock:
            entries = list(self._load()["entries"].values())
        order = {g: i for i, g in enumerate(GROUPS)}
        return sorted(entries, key=lambda e: (order.get(e["group"], 9), e["type"], e["name"].lower()))

    def get(self, eid: str) -> dict:
        with self._lock:
            e = self._load()["entries"].get(eid)
        if e is None:
            raise RegistryError(f"no registry entry {eid!r}")
        return e

    def files(self, eid: str, version: int | None = None) -> list[dict]:
        e = self.get(eid)
        v = version or e["current_version"]
        if not v:
            return []
        ver = next((x for x in e["versions"] if x["version"] == v), None)
        if ver is None:
            raise RegistryError(f"{eid} has no version {v}")
        base = self._dir(eid, v)
        return [{"file_path": f["file_path"], "language": f["language"],
                 "content": (base / safe_relative_path(f["file_path"])).read_text(encoding="utf-8")}
                for f in ver["files"]]

    # ------------------------------------------------------- validation
    def _validate(self, fields: dict, data: dict, eid: str | None) -> dict:
        out: dict = {}
        if "name" in fields:
            name = str(fields["name"]).strip()
            if not 2 <= len(name) <= 120:
                raise RegistryError("name must be 2–120 characters")
            out["name"] = name
        if "code" in fields:
            code = str(fields["code"] or "").strip().upper()
            if code and not re.fullmatch(r"[A-Z0-9]{2,4}", code):
                raise RegistryError("code must be 2–4 letters or digits")
            out["code"] = code
        if "group" in fields:
            if fields["group"] not in GROUPS:
                raise RegistryError(f"group must be one of {', '.join(GROUPS)}")
            out["group"] = fields["group"]
        if "type" in fields:
            if fields["type"] not in TYPES:
                raise RegistryError(f"type must be one of {', '.join(TYPES)}")
            out["type"] = fields["type"]
        if "status" in fields:
            if fields["status"] not in STATUSES:
                raise RegistryError(f"status must be one of {', '.join(STATUSES)}")
            out["status"] = fields["status"]
        for k, limit in (("description", 6000), ("owner", 120), ("inputs", 4000), ("outputs", 4000),
                         ("guardrails", 6000), ("system_prompt", 20000), ("phase", 80), ("source", 300)):
            if k in fields:
                val = str(fields[k] or "").replace("\r\n", "\n").strip()
                if len(val) > limit:
                    raise RegistryError(f"{k} is longer than {limit} characters")
                out[k] = val
        if "deliverables" in fields:
            ds = fields["deliverables"] or []
            if isinstance(ds, str):
                ds = [d.strip() for d in re.split(r"[,\s]+", ds) if d.strip()]
            ds = list(dict.fromkeys(str(d).strip() for d in ds))
            for d in ds:
                if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\-]{0,23}", d):
                    raise RegistryError(f"{d!r} is not a roadmap deliverable ID")
            out["deliverables"] = ds
        if "depends_on" in fields:
            deps = fields["depends_on"] or []
            if isinstance(deps, str):
                deps = [d.strip() for d in deps.split(",") if d.strip()]
            deps = list(dict.fromkeys(str(d) for d in deps))
            for d in deps:
                if d == eid:
                    raise RegistryError("an entry cannot depend on itself")
                if d not in data["entries"]:
                    raise RegistryError(f"unknown dependency {d!r}")
            out["depends_on"] = deps
        return out

    @staticmethod
    def _auto_code(name: str, taken: set[str]) -> str:
        words = re.findall(r"[A-Za-z0-9]+", name)
        base = "".join(w[0] for w in words[:3]).upper() or "SV"
        base = (base + "X")[:max(2, len(base))][:3]
        code, n = base, 2
        while code in taken:
            code, n = f"{base[:2]}{n}", n + 1
        return code

    def _snapshot(self, eid: str, version: int, final_payload: dict, run_id: str,
                  prompt_versions: dict | None, note: str) -> dict:
        arts = final_payload["context_payload"]["artifacts"]
        if not arts:
            raise RegistryError("that run produced no artifacts to save")
        write_artifacts(arts, self._dir(eid, version))
        return {
            "version": version, "created_at": _now(), "run_id": run_id,
            "spec_revision": None,
            "request": final_payload["original_user_prompt"],
            "acceptance_criteria": final_payload.get("acceptance_criteria") or [],
            "files": [{"file_path": a["file_path"], "language": a.get("language", ""),
                       "bytes": len(a["content"].encode("utf-8"))} for a in arts],
            "prompt_versions": prompt_versions or {},
            "note": note.strip(),
        }

    # ---------------------------------------------------------- writing
    def create(self, fields: dict, final_payload: dict | None = None, run_id: str | None = None,
               prompt_versions: dict | None = None) -> dict:
        with self._lock:
            data = self._load()
            meta = self._validate({"group": "ss-inbound", "type": "agent", "description": "", "owner": "",
                                   "inputs": "", "outputs": "", "guardrails": "", "system_prompt": "",
                                   "phase": "", "source": "", "depends_on": [], **fields}, data, None)
            if "name" not in meta:
                raise RegistryError("name is required")
            base = re.sub(r"[^a-z0-9]+", "-", meta["name"].lower()).strip("-")[:48] or "entry"
            eid, n = base, 2
            while eid in data["entries"]:
                eid, n = f"{base}-{n}", n + 1
            if not meta.get("code"):
                meta["code"] = self._auto_code(meta["name"], {e.get("code") for e in data["entries"].values()})
            now = _now()
            entry = {"id": eid, **meta, "status": meta.get("status") or ("approved" if final_payload else "planned"),
                     "created_at": now, "updated_at": now, "current_version": None, "versions": [], "runs": [],
                     "spec_revision": 1, "spec_history": []}
            if final_payload is not None:
                entry["versions"].append(self._snapshot(eid, 1, final_payload, run_id or "", prompt_versions,
                                                        "Registered from run"))
                entry["current_version"] = 1
                entry["runs"].append(run_id)
            data["entries"][eid] = entry
            self._save(data)
        self._emit("entry.create", eid, f"Added {entry['name']} ({GROUPS[entry['group']]}, {entry['type']})"
                   + (f" from run {run_id}" if final_payload is not None else ""))
        return entry

    def add_version(self, eid: str, final_payload: dict, run_id: str,
                    prompt_versions: dict | None = None, note: str = "") -> dict:
        with self._lock:
            data = self._load()
            e = data["entries"].get(eid)
            if e is None:
                raise RegistryError(f"no registry entry {eid!r}")
            if any(v["run_id"] == run_id for v in e["versions"]):
                raise RegistryError(f"run {run_id} is already saved as a version of {e['name']}")
            v = max([x["version"] for x in e["versions"]] or [0]) + 1
            snap = self._snapshot(eid, v, final_payload, run_id, prompt_versions, note)
            snap["spec_revision"] = e.get("spec_revision", 1)
            e["versions"].append(snap)
            e["current_version"] = v
            if e["status"] == "planned":
                e["status"] = "approved"
            e["updated_at"] = _now()
            if run_id not in e["runs"]:
                e["runs"].append(run_id)
            self._save(data)
        self._emit("entry.version", eid, f"{e['name']} v{v} saved from run {run_id}" + (f": {note.strip()}" if note.strip() else ""),
                   version=v)
        return e

    def update(self, eid: str, fields: dict) -> dict:
        with self._lock:
            data = self._load()
            e = data["entries"].get(eid)
            if e is None:
                raise RegistryError(f"no registry entry {eid!r}")
            meta = self._validate(fields, data, eid)
            if "current_version" in fields:
                v = int(fields["current_version"])
                if not any(x["version"] == v for x in e["versions"]):
                    raise RegistryError(f"{e['name']} has no version {v}")
                e["current_version"] = v
            if meta.get("code") == "":
                meta.pop("code")
            changed = [k for k in self.SPEC_FIELDS if k in meta and meta[k] != e.get(k)]
            why = str(fields.get("change_requirement") or "").strip()[:40]
            if changed:
                e.setdefault("spec_history", []).append({
                    "revision": e.get("spec_revision", 1), "replaced_at": _now(),
                    "spec": {k: e.get(k) for k in self.SPEC_FIELDS},
                    **({"replaced_under": why} if why else {})})
                e["spec_revision"] = e.get("spec_revision", 1) + 1
            status_changed = "status" in meta and meta["status"] != e["status"]
            phase_changed = "phase" in meta and meta["phase"] != e.get("phase", "")
            links_changed = "deliverables" in meta and meta["deliverables"] != e.get("deliverables", [])
            e.update(meta)
            e["updated_at"] = _now()
            self._save(data)
        if changed:
            self._emit("entry.update", eid, f"{e['name']} spec revision {e['spec_revision']} ({', '.join(changed)})"
                       + (f" under {why}" if why else " (no requirement named)"), revision=e["spec_revision"],
                       requirement=why or None)
        if status_changed:
            self._emit("entry.status", eid, f"{e['name']} is now {e['status']}")
        if phase_changed:
            self._emit("entry.status", eid, f"{e['name']} moved to {e['phase'] or 'no phase'}")
        if "current_version" in fields:
            self._emit("entry.current", eid, f"{e['name']} current version set to v{e['current_version']}")
        if links_changed:
            self._emit("entry.links", eid, f"{e['name']} is built by {', '.join(e['deliverables']) or 'no roadmap deliverable'}")
        return e

    def add_requirement(self, eid: str, req: dict) -> dict:
        """Stamp an approved requirement on an entry (Design Intake). One stamp per requirement ID; a newer
        document version replaces the older stamp. Requirements are lineage, not specification: no spec revision."""
        with self._lock:
            data = self._load()
            e = data["entries"].get(eid)
            if e is None:
                raise RegistryError(f"no registry entry {eid!r}")
            reqs = [r for r in e.get("requirements") or [] if r.get("id") != req["id"]]
            reqs.append(req)
            e["requirements"] = sorted(reqs, key=lambda r: r["id"])
            e["updated_at"] = _now()
            self._save(data)
        self._emit("entry.requirement", eid, f"{e['name']} is justified by {req['id']} ({req.get('doc_title', '')} v{req.get('doc_version', '')})")
        return e

    def remove_requirement(self, eid: str, rid: str, extraction: str | None = None) -> None:
        with self._lock:
            data = self._load()
            e = data["entries"].get(eid)
            if e is None:
                raise RegistryError(f"no registry entry {eid!r}")
            before = e.get("requirements") or []
            e["requirements"] = [r for r in before if not (r.get("id") == rid and (extraction is None or r.get("extraction") == extraction))]
            if len(e["requirements"]) == len(before):
                return
            e["updated_at"] = _now()
            self._save(data)
        self._emit("entry.requirement", eid, f"{e['name']}: requirement {rid} withdrawn")

    def link_run(self, eid: str, run_id: str) -> None:
        with self._lock:
            data = self._load()
            e = data["entries"].get(eid)
            if e and run_id not in e["runs"]:
                e["runs"].append(run_id)
                e["updated_at"] = _now()
                self._save(data)

    # ------------------------------------------------- runs for an entry
    def spec_text(self, e: dict) -> str:
        entries = self._load()["entries"]
        parts = [f"Purpose: {e['description'] or '(not written yet)'}"]
        if e.get("inputs"):
            parts.append(f"Inputs:\n{e['inputs']}")
        if e.get("outputs"):
            parts.append(f"Outputs:\n{e['outputs']}")
        if e.get("guardrails"):
            parts.append(f"Guardrails (must hold and be tested):\n{e['guardrails']}")
        if e.get("depends_on"):
            deps = []
            for d in e["depends_on"]:
                x = entries.get(d)
                if x:
                    have = f"v{x['current_version']} supplied under {d}/" if x.get("current_version") else "not built yet"
                    deps.append(f"- {x['name']} ({TYPES[x['type']].lower()}, {GROUPS[x['group']]}; {have})")
            parts.append("Depends on:\n" + "\n".join(deps))
        if e["type"] == "agent" and e.get("system_prompt"):
            parts.append(f"The agent's system prompt (implement it faithfully):\n{e['system_prompt']}")
        if self.ssot_lookup is not None:
            try:
                links = self.ssot_lookup(e["id"])
            except Exception:  # noqa: BLE001 — the SSOT section is advisory; never block a build on it
                links = []
            if links:
                verb = {"Applies": "applies", "Enforces": "enforces", "Reads": "reads", "Computes": "computes",
                        "Defines": "implements"}
                parts.append("SSOT items (SSOT Rules & Standards Map) — implement and test each one:\n" + "\n".join(
                    f"- {x['id']} ({x['kind'].lower()}, {verb.get(x['mode'], x['mode'].lower())}): {x['name']}"
                    + (f" — {x['logic']}" if x.get("logic") else "") + (f" [target {x['target']}]" if x.get("target") else "")
                    for x in links))
        if e.get("source"):
            parts.append(f"Specified in: {e['source']}")
        conventions = self.root / "build_conventions.md"
        if conventions.exists():
            parts.append("Build conventions for every Semantic Services component:\n"
                         + conventions.read_text(encoding="utf-8").strip())
        return "\n\n".join(parts)

    def _dependency_files(self, e: dict) -> list[dict]:
        out = []
        for d in e.get("depends_on") or []:
            for f in self.files(d) if self._load()["entries"].get(d) else []:
                out.append({**f, "file_path": f"{d}/{f['file_path']}"})
        return out

    def run_request(self, eid: str, mode: str, instruction: str = "") -> tuple[str, list[dict]]:
        """Compose the request and starting artifacts for building or running an entry again."""
        e = self.get(eid)
        kind = TYPES[e["type"]].lower()
        label = f"{kind} '{e['name']}' in {GROUPS[e['group']]}"
        instruction = instruction.strip()
        spec = self.spec_text(e)
        if mode == "build":
            req = (f"Build the {label} of the KE Semantic Services architecture.\n\n{spec}\n\n"
                   "Deliver complete implementation files and tests, and state acceptance criteria that prove "
                   "the contract and every guardrail hold.")
            if instruction:
                req += f"\n\nAdditional requirements: {instruction}"
            return req, self._dependency_files(e)
        ver = next((x for x in e["versions"] if x["version"] == e["current_version"]), None)
        if ver is None:
            raise RegistryError(f"{e['name']} has no approved build yet; build it first")
        criteria = "\n".join(f"- {x}" for x in ver["acceptance_criteria"]) or "- (none recorded)"
        if mode == "retest":
            req = (f"Verify the {label} (v{ver['version']}) supplied as artifacts against its specification and "
                   f"acceptance criteria. Do not change it; report any defect.\n\n{spec}\n\n"
                   f"Acceptance criteria:\n{criteria}")
            if instruction:
                req += f"\n\nAlso check: {instruction}"
            return req, self.files(eid) + self._dependency_files(e)
        if mode == "extend":
            if not instruction:
                raise RegistryError("say what the extension should add")
            req = (f"Extend the {label} (v{ver['version']}) supplied as artifacts. Keep its specification and "
                   f"existing acceptance criteria passing.\n\nChange requested: {instruction}\n\n{spec}\n\n"
                   f"Existing acceptance criteria:\n{criteria}")
            return req, self.files(eid) + self._dependency_files(e)
        raise RegistryError("mode must be build, retest or extend")
