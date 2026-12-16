"""Read model over run records, the agent registry and the component registry."""
from __future__ import annotations

import difflib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from ..agents import load_prompt
from ..fsm import ALLOWED_EMISSIONS
from ..registry import GROUPS, SLUGS, TYPES, AgentRegistry, CatalogRegistry

AGENTS = ("ROUTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT", "MAINTENANCE_AGENT")

AGENT_INFO = {
    "ROUTER_AGENT": {
        "name": "Router", "code": "RA", "title": "Hub orchestrator",
        "summary": "Takes the request in, classifies intent, breaks multi-part work into a task graph "
                   "and dispatches exactly one spoke per cycle. Builds nothing itself.",
        "receives": ["New requests", "Approved nodes with work still pending",
                     "Code bugs referred back by Maintenance"],
        "claude_code_tools": "Main session (via /fabric)",
    },
    "BUILDER_AGENT": {
        "name": "Builder", "code": "BA", "title": "System architect & lead developer",
        "summary": "Designs and writes the deliverables (code, ontologies, service specs) and states the "
                   "acceptance criteria the Tester will hold it to.",
        "receives": ["ROUTED: new build work", "NEEDS_REVISION: the Tester's failure diagnostics"],
        "claude_code_tools": "Read, Write, Edit, Glob, Grep, Bash",
    },
    "TESTER_AGENT": {
        "name": "Tester", "code": "TA", "title": "Adversarial QA & validation",
        "summary": "Judges the Builder's work against the acceptance criteria without seeing how it was "
                   "made. The only agent that can approve. Never edits artifacts.",
        "receives": ["IN_TEST: artifacts from the Builder or prompt patches from Maintenance"],
        "claude_code_tools": "Read, Glob, Grep, Bash (no edit tools)",
    },
    "MAINTENANCE_AGENT": {
        "name": "Maintenance", "code": "MA", "title": "Reliability & prompt engineering",
        "summary": "Repairs prompt drift and instruction failures with targeted prompt and configuration "
                   "patches. May not touch code; every patch goes back through the Tester.",
        "receives": ["MAINTENANCE_TUNING: drift diagnostics from the Tester"],
        "claude_code_tools": "Read, Glob, Grep",
    },
}
STALL_AFTER_S = 15 * 60


def _parse_time(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


class RunStore:
    def __init__(self, runs_dir: Path, agents: AgentRegistry, components: CatalogRegistry,
                 active_ids: Callable[[], set[str]] = lambda: set()) -> None:
        self.runs_dir = Path(runs_dir)
        self.agents = agents
        self.components = components
        self.active_ids = active_ids

    # ------------------------------------------------------------------ runs
    def run_dirs(self) -> list[Path]:
        if not self.runs_dir.is_dir():
            return []
        return sorted((d for d in self.runs_dir.iterdir() if (d / "transcript.jsonl").is_file()),
                      key=lambda d: d.name, reverse=True)

    def resolve(self, run_id: str) -> Path | None:
        for d in self.run_dirs():
            if d.name == run_id:
                return d
        return None

    @staticmethod
    def events(run_dir: Path) -> list[dict]:
        out = []
        for line in (run_dir / "transcript.jsonl").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue  # a line still being written
        return out

    def final_payload(self, run_id: str) -> dict | None:
        d = self.resolve(run_id)
        if d is None or not (d / "final_payload.json").exists():
            return None
        return _read_json(d / "final_payload.json")

    def meta(self, run_id: str) -> dict:
        d = self.resolve(run_id)
        return _read_json(d / "meta.json") if d else {}

    def summarise(self, run_dir: Path, events: list[dict] | None = None, active: set[str] | None = None) -> dict:
        events = events if events is not None else self.events(run_dir)
        active = active if active is not None else self.active_ids()
        handoffs = [e for e in events if "payload" in e]
        rejections = [e for e in events if "rejected" in e]
        first = handoffs[0]["payload"] if handoffs else {}
        last = handoffs[-1]["payload"] if handoffs else {}
        meta = _read_json(run_dir / "meta.json")
        last_at = events[-1]["at"] if events else None
        error = (run_dir / "error.txt").read_text(encoding="utf-8") if (run_dir / "error.txt").exists() else None

        if run_dir.name in active:
            status = "running"
        elif (run_dir / "final_payload.json").exists():
            status = "approved"
        elif (run_dir / "last_payload_unapproved.json").exists():
            unapproved = _read_json(run_dir / "last_payload_unapproved.json")
            logs = unapproved.get("feedback_logs") or []
            status = "stopped" if logs and logs[-1].get("message") == "run stopped by the operator" else "failed"
        else:
            t = _parse_time(last_at)
            idle = (datetime.now(timezone.utc) - t).total_seconds() if t else 0
            status = "stalled" if idle > STALL_AFTER_S else "running"

        per_agent = {a: {"handoffs": 0, "rejections": 0} for a in AGENTS}
        for e in handoffs:
            if e["emitted_by"] in per_agent:
                per_agent[e["emitted_by"]]["handoffs"] += 1
        for e in rejections:
            if e["emitted_by"] in per_agent:
                per_agent[e["emitted_by"]]["rejections"] += 1
        tester = [e["payload"] for e in handoffs if e["emitted_by"] == "TESTER_AGENT"]
        sv = (last.get("context_payload") or {}).get("state_variables") or {}
        logs = last.get("feedback_logs") or []
        test_runs = [l for l in logs if l.get("reporter_agent") == "FABRIC_RUNTIME"
                     and l.get("message", "").startswith("pytest")]
        if status == "failed" and not error:
            fails = [r["rejected"] for r in rejections]
            error = fails[-1] if fails else next(
                (l["message"] for l in reversed(logs) if l.get("reporter_agent") == "FABRIC_RUNTIME"), None)
        return {
            "run_id": run_dir.name,
            "request": first.get("original_user_prompt", ""),
            "status": status,
            "error": error,
            "started": events[0]["at"] if events else None,
            "last_activity": last_at,
            "lifecycle_state": last.get("lifecycle_state"),
            "intent_category": last.get("intent_category"),
            "current_agent": last.get("target_agent") if status in ("running", "stalled") else None,
            "steps": sum(v["handoffs"] for v in per_agent.values()),
            "revisions": sum(1 for p in tester if p.get("lifecycle_state") == "NEEDS_REVISION"),
            "escalations": sum(1 for p in tester if p.get("lifecycle_state") == "MAINTENANCE_TUNING"),
            "rejections": len(rejections),
            "per_agent": per_agent,
            "artifact_count": len((last.get("context_payload") or {}).get("artifacts") or []),
            "completed_nodes": sv.get("completed_nodes") or [],
            "pending_nodes": len(sv.get("pending_nodes") or []),
            "prompt_patches": sorted((sv.get("prompt_patches") or {}).keys()),
            "test_runs": {"passed": sum(1 for l in test_runs if l.get("log_level") == "INFO"),
                          "failed": sum(1 for l in test_runs if l.get("log_level") != "INFO")},
            "launched_from": meta.get("launched_from", "cli"),
            "purpose": meta.get("purpose", "build"),
            "component_id": meta.get("component_id"),
            "prompt_versions": meta.get("prompt_versions") or {},
            "model": (meta.get("settings") or {}).get("model"),
        }

    def overview(self) -> dict:
        active = self.active_ids()
        runs = [self.summarise(d, active=active) for d in self.run_dirs()]
        statuses = ("approved", "running", "stalled", "failed", "stopped")
        totals = {s: sum(1 for r in runs if r["status"] == s) for s in statuses}
        last_by_agent: dict[str, str | None] = {a: None for a in AGENTS}
        for d in self.run_dirs():
            for e in self.events(d):
                a = e.get("emitted_by")
                if a in last_by_agent and (last_by_agent[a] or "") < e.get("at", ""):
                    last_by_agent[a] = e["at"]
        agents = {a: {
            "handoffs": sum(r["per_agent"][a]["handoffs"] for r in runs),
            "rejections": sum(r["per_agent"][a]["rejections"] for r in runs),
            "active_runs": [r["run_id"] for r in runs if r["current_agent"] == a and r["status"] == "running"],
            "last_active": last_by_agent[a],
            "prompt_version": self.agents.entry(a)["active_version"],
        } for a in AGENTS}
        steps = [r["steps"] for r in runs if r["status"] == "approved"]
        comps = self.components.list()
        return {
            "runs_dir": str(self.runs_dir.resolve()),
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "totals": {**totals, "runs": len(runs),
                       "revisions": sum(r["revisions"] for r in runs),
                       "rejections": sum(r["rejections"] for r in runs),
                       "avg_steps_to_approve": round(sum(steps) / len(steps), 1) if steps else None,
                       "components": len(comps),
                       "components_deployed": sum(1 for c in comps if c["status"] == "deployed"),
                       "components_planned": sum(1 for c in comps if c["status"] == "planned")},
            "agents": agents,
            "runs": runs,
        }

    def run_detail(self, run_id: str) -> dict | None:
        d = self.resolve(run_id)
        if d is None:
            return None
        events = self.events(d)
        timeline, prev_logs = [], []
        for e in events:
            if "rejected" in e:
                timeline.append({"at": e["at"], "kind": "rejection", "agent": e["emitted_by"],
                                 "reason": e["rejected"], "attempt": e.get("attempt")})
                continue
            p = e["payload"]
            logs = p.get("feedback_logs") or []
            new_logs = [l for l in logs if l not in prev_logs]
            prev_logs = logs
            timeline.append({
                "at": e["at"], "kind": "handoff", "agent": e["emitted_by"],
                "lifecycle_state": p.get("lifecycle_state"), "target_agent": p.get("target_agent"),
                "intent_category": p.get("intent_category"),
                "artifact_count": len(p["context_payload"]["artifacts"]),
                "criteria_count": len(p.get("acceptance_criteria") or []),
                "current_node": (p["context_payload"].get("state_variables") or {}).get("current_node"),
                "new_logs": new_logs,
            })
        last = next((e["payload"] for e in reversed(events) if "payload" in e), {})
        cp = last.get("context_payload") or {}
        summary = self.summarise(d, events)
        linked = [c["id"] for c in self.components.list() if run_id in c.get("runs", [])]
        return {
            "summary": summary,
            "meta": _read_json(d / "meta.json"),
            "timeline": timeline,
            "acceptance_criteria": last.get("acceptance_criteria") or [],
            "artifacts": [{"file_path": a["file_path"], "language": a.get("language", ""),
                           "bytes": len(a.get("content", "").encode("utf-8"))} for a in cp.get("artifacts") or []],
            "state_variables": {k: v for k, v in (cp.get("state_variables") or {}).items() if k != "prompt_patches"},
            "feedback_logs": last.get("feedback_logs") or [],
            "components": linked,
        }

    def artifact(self, run_id: str, path: str) -> dict | None:
        d = self.resolve(run_id)
        if d is None:
            return None
        for e in reversed(self.events(d)):
            if "payload" in e:
                return next((a for a in e["payload"]["context_payload"]["artifacts"] if a["file_path"] == path), None)
        return None

    # --------------------------------------------------------------- agents
    def agents_index(self) -> list[dict]:
        out = []
        for a in AGENTS:
            e = self.agents.entry(a)
            out.append({"agent": a, "slug": SLUGS[a], **AGENT_INFO[a], "active_version": e["active_version"],
                        "versions": len(e["versions"]), "model": e.get("model"),
                        "pending_patches": len(self._patches(a))})
        return out

    def _patches(self, agent: str) -> list[dict]:
        current = self.agents.prompt(agent)
        entry = self.agents.entry(agent)
        adopted_runs = {v["run_id"] for v in entry["versions"] if v.get("source") == "patch" and v.get("run_id")}
        out = []
        for d in self.run_dirs():
            if d.name in adopted_runs or not (d / "final_payload.json").exists():
                continue
            sv = (_read_json(d / "final_payload.json").get("context_payload") or {}).get("state_variables") or {}
            text = (sv.get("prompt_patches") or {}).get(agent)
            if isinstance(text, str) and text.split("RUNTIME CONTRACT")[0].strip() != current:
                proposed = text.split("RUNTIME CONTRACT")[0].strip()
                out.append({"run_id": d.name, "proposed": proposed,
                            "diff": list(difflib.unified_diff(current.splitlines(), proposed.splitlines(),
                                                              f"active v{entry['active_version']}", "proposed",
                                                              lineterm="", n=2))})
        return out

    def agent_detail(self, agent: str) -> dict:
        entry = self.agents.entry(agent)
        prompt = self.agents.prompt(agent)
        recent = []
        for d in self.run_dirs():
            for e in self.events(d):
                if e.get("emitted_by") == agent:
                    recent.append({
                        "run_id": d.name, "at": e["at"],
                        "kind": "rejection" if "rejected" in e else "handoff",
                        "lifecycle_state": e.get("payload", {}).get("lifecycle_state"),
                        "target_agent": e.get("payload", {}).get("target_agent"),
                        "reason": e.get("rejected"),
                    })
        recent.sort(key=lambda r: r["at"] or "", reverse=True)
        handoffs = [r for r in recent if r["kind"] == "handoff"]
        # Which prompt version each recent run used
        usage: dict[int, int] = {}
        for d in self.run_dirs():
            v = (_read_json(d / "meta.json").get("prompt_versions") or {}).get(agent)
            if v:
                usage[v] = usage.get(v, 0) + 1
        versions = [{**v, "runs": usage.get(v["version"], 0), "active": v["version"] == entry["active_version"]}
                    for v in reversed(entry["versions"])]
        return {
            "agent": agent, "slug": SLUGS[agent], **AGENT_INFO[agent],
            "prompt": prompt,
            "active_version": entry["active_version"],
            "model": entry.get("model"),
            "versions": versions,
            "protected_lines": self.agents.protected_lines(agent),
            "runtime_contract": load_prompt("runtime_contract.md"),
            "emits": [{"lifecycle_state": s, "target_agent": t} for s, t in sorted(ALLOWED_EMISSIONS[agent])],
            "stats": {
                "handoffs": len(handoffs),
                "rejections": sum(1 for r in recent if r["kind"] == "rejection"),
                "runs_touched": len({r["run_id"] for r in recent}),
                "last_active": recent[0]["at"] if recent else None,
                "by_state": {s: sum(1 for r in handoffs if r["lifecycle_state"] == s)
                             for s in sorted({r["lifecycle_state"] for r in handoffs})},
            },
            "recent": recent[:25],
            "pending_patches": self._patches(agent),
        }

    def version_text(self, agent: str, version: int) -> str:
        return self.agents.prompt(agent, version)

    # ----------------------------------------------------------- components
    def component_detail(self, cid: str) -> dict:
        c = self.components.get(cid)
        everything = {e["id"]: e for e in self.components.list()}
        active = self.active_ids()
        runs = []
        for rid in reversed(c.get("runs", [])):
            d = self.resolve(rid)
            if d is not None:
                s = self.summarise(d, active=active)
                runs.append({k: s[k] for k in ("run_id", "status", "purpose", "started", "steps", "revisions", "request")})
        brief = lambda e: {k: e[k] for k in ("id", "name", "code", "group", "type", "status", "current_version")}
        return {**c, "group_label": GROUPS[c["group"]], "type_label": TYPES[c["type"]],
                "run_history": runs,
                "dependencies": [brief(everything[d]) for d in c.get("depends_on", []) if d in everything],
                "dependents": [brief(e) for e in everything.values() if cid in (e.get("depends_on") or [])]}
