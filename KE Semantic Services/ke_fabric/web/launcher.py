"""Starts and stops fabric runs from the web interface, and keeps operator settings."""
from __future__ import annotations

import importlib.util
import json
import os
import threading
from pathlib import Path
from typing import Callable

from ..agents import AgentRunner, ClaudeAgentRunner
from ..registry import AgentRegistry, RegistryError, _atomic_write
from ..runtime import Fabric, FabricError

DEFAULT_SETTINGS = {
    "model": os.environ.get("KE_FABRIC_MODEL", "claude-sonnet-5-5"),
    "router_model": "",
    "max_tokens": 32000,
    "max_steps": 40,
    "max_retries": 2,
    "execute_tests": False,
    "runtime_contract": True,
    "ke_workbench_dir": "",
}
LIMITS = {"max_tokens": (1024, 128000), "max_steps": (3, 200), "max_retries": (0, 5)}


class Settings:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()

    def get(self) -> dict:
        with self._lock:
            stored = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        return {**DEFAULT_SETTINGS, **{k: v for k, v in stored.items() if k in DEFAULT_SETTINGS}}

    def update(self, fields: dict) -> dict:
        cur = self.get()
        for k, v in fields.items():
            if k not in DEFAULT_SETTINGS:
                continue
            if k in LIMITS:
                lo, hi = LIMITS[k]
                try:
                    v = int(v)
                except (TypeError, ValueError):
                    raise RegistryError(f"{k} must be a whole number") from None
                if not lo <= v <= hi:
                    raise RegistryError(f"{k} must be between {lo} and {hi}")
            elif k in ("execute_tests", "runtime_contract"):
                v = bool(v)
            else:
                v = str(v or "").strip()
                if k == "model" and not v:
                    raise RegistryError("model is required")
            cur[k] = v
        with self._lock:
            _atomic_write(self.path, json.dumps(cur, indent=2))
        return cur


def environment_status() -> dict:
    has_sdk = importlib.util.find_spec("anthropic") is not None
    has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
    has_pytest = importlib.util.find_spec("pytest") is not None
    has_schema = importlib.util.find_spec("jsonschema") is not None
    problems = []
    if not has_schema:
        problems.append("The jsonschema package is not installed (activate .venv, then pip install -e .).")
    if not has_sdk:
        problems.append("The anthropic package is not installed in this Python environment (pip install -e .).")
    if not has_key:
        problems.append("ANTHROPIC_API_KEY is not set in the shell that started the server.")
    return {"anthropic_sdk": has_sdk, "api_key_set": has_key, "pytest": has_pytest, "jsonschema": has_schema,
            "ready": not problems, "problems": problems}


RunnerFactory = Callable[[dict, dict], AgentRunner]


def claude_runner_factory(settings: dict, models: dict) -> AgentRunner:
    return ClaudeAgentRunner(model=settings["model"], max_tokens=settings["max_tokens"], models=models)


class RunManager:
    """Runs fabric requests on background threads so the browser stays responsive."""

    def __init__(self, runs_dir: Path, agents: AgentRegistry, settings: Settings,
                 runner_factory: RunnerFactory | None = None,
                 on_finish: Callable[[str, dict], None] | None = None) -> None:
        self.runs_dir = Path(runs_dir)
        self.agents = agents
        self.settings = settings
        self.runner_factory = runner_factory
        self.on_finish = on_finish
        self._active: dict[str, tuple[threading.Thread, threading.Event]] = {}
        self._lock = threading.Lock()

    def active_ids(self) -> set[str]:
        with self._lock:
            return {rid for rid, (t, _) in self._active.items() if t.is_alive()}

    def start(self, request: str, artifacts: list[dict], meta: dict) -> str:
        request = (request or "").strip()
        if not request:
            raise RegistryError("the request is empty")
        if len(request) > 50_000:
            raise RegistryError("the request is longer than 50,000 characters")
        s = self.settings.get()
        factory = self.runner_factory
        if factory is None:
            env = environment_status()
            if not env["ready"]:
                raise RegistryError(" ".join(env["problems"]))
            factory = claude_runner_factory
        models = self.agents.models()
        if s["router_model"] and "ROUTER_AGENT" not in models:
            models["ROUTER_AGENT"] = s["router_model"]
        runner = factory(s, models)
        prompts = self.agents.system_prompts(include_runtime_contract=s["runtime_contract"])
        fabric = Fabric(runner, prompts, max_steps=s["max_steps"], max_retries=s["max_retries"],
                        execute_tests=s["execute_tests"], run_root=self.runs_dir, echo=lambda *_: None)
        meta = {**meta, "settings": {k: s[k] for k in ("model", "max_steps", "max_retries", "execute_tests",
                                                      "runtime_contract")},
                "models": {a: models.get(a, s["model"]) for a in prompts},
                "prompt_versions": self.agents.active_versions()}

        started = threading.Event()
        holder: dict = {}
        stop = threading.Event()

        def on_start(run_dir):
            holder["run_id"] = run_dir.name
            with self._lock:
                self._active[run_dir.name] = (threading.current_thread(), stop)
            started.set()

        def work():
            outcome = {"approved": False, "error": None}
            try:
                fabric.run(request, artifacts, meta=meta, on_start=on_start, stop_event=stop)
                outcome["approved"] = True
            except FabricError as exc:
                outcome["error"] = str(exc)
            except Exception as exc:  # API errors, network, SDK
                outcome["error"] = f"{type(exc).__name__}: {exc}"
                rid = holder.get("run_id")
                if rid:
                    d = self.runs_dir / rid
                    if not (d / "last_payload_unapproved.json").exists() and not (d / "final_payload.json").exists():
                        (d / "error.txt").write_text(outcome["error"], encoding="utf-8")
                        (d / "last_payload_unapproved.json").write_text("{}", encoding="utf-8")
            finally:
                started.set()
                rid = holder.get("run_id")
                with self._lock:
                    self._active.pop(rid, None)
                if rid and self.on_finish:
                    try:
                        self.on_finish(rid, {**outcome, "meta": meta})
                    except Exception:
                        pass

        t = threading.Thread(target=work, name="ke-fabric-run", daemon=True)
        t.start()
        started.wait(timeout=10)
        if "run_id" not in holder:
            raise RegistryError("the run did not start")
        return holder["run_id"]

    def stop(self, run_id: str) -> bool:
        with self._lock:
            entry = self._active.get(run_id)
        if not entry:
            return False
        entry[1].set()
        return True
