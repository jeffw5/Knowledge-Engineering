"""Hub-and-spoke execution loop (spec section 7.1, step 2), hardened.

Beyond the reference loop in the spec, the runtime:
- validates every handoff against the schema and the lifecycle FSM, and sends rejected
  handoffs back to the same agent with the reason (bounded retries);
- stamps `source_agent` with the agent that actually ran and refuses changes to
  `task_id`, `parent_task_id` and `original_user_prompt`;
- keeps `feedback_logs` append-only so no agent can erase earlier diagnostics;
- caps total steps so a revision ping-pong cannot run forever;
- walks decomposed DAGs: after each APPROVED node, control returns to the Router for the next;
- optionally runs the Builder's tests for real before the Tester rules;
- writes a full audit trail (every payload) plus the approved artifacts to a run directory.
"""
from __future__ import annotations

import copy
import json
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .agents import AgentOutputError, AgentRunner, default_system_prompts
from .executor import run_python_tests
from .fsm import TransitionError, check_transition
from .schema import AGENTS, PayloadValidationError, new_payload, validate_payload
from .workspace import UnsafeArtifactPath, safe_relative_path, write_artifacts

RUNTIME = "FABRIC_RUNTIME"


class FabricError(RuntimeError):
    def __init__(self, message: str, payload: dict | None = None):
        super().__init__(message)
        self.payload = payload


@dataclass
class FabricResult:
    payload: dict
    steps: int
    run_dir: Path | None
    approved_nodes: list[str] = field(default_factory=list)
    prompt_patches: dict[str, str] = field(default_factory=dict)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def runtime_log(level: str, message: str, trace: str | None = None) -> dict:
    return {"timestamp": _now(), "reporter_agent": RUNTIME, "log_level": level,
            "message": message, "stack_trace": trace}


class Fabric:
    def __init__(
        self,
        runner: AgentRunner,
        system_prompts: dict[str, str] | None = None,
        *,
        max_steps: int = 40,
        max_retries: int = 2,
        execute_tests: bool = False,
        run_root: Path | None = Path("runs"),
        echo: Callable[[str], None] = print,
    ) -> None:
        self.runner = runner
        self.prompts = system_prompts or default_system_prompts()
        missing = set(AGENTS) - set(self.prompts)
        if missing:
            raise ValueError(f"missing system prompts for {sorted(missing)}")
        self.max_steps = max_steps
        self.max_retries = max_retries
        self.execute_tests = execute_tests
        self.run_root = run_root
        self.echo = echo
        self._stop: threading.Event | None = None

    # ------------------------------------------------------------------ public
    def run(self, user_prompt: str, artifacts: list[dict] | None = None,
            working_directory: str = "/workspace", *,
            meta: dict | None = None,
            on_start: Callable[[Path | None], None] | None = None,
            stop_event: "threading.Event | None" = None) -> FabricResult:
        """Run one request to APPROVED.

        meta: written to <run>/meta.json (who launched it, prompt versions, linked component...).
        on_start: called with the run directory as soon as it exists.
        stop_event: when set, the run stops before the next handoff (an in-flight agent call finishes first).
        """
        payload = new_payload(user_prompt, working_directory, artifacts)
        validate_payload(payload)
        run_dir = self._open_run_dir(payload["task_id"])
        if run_dir is not None and meta is not None:
            (run_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        self._record(run_dir, "USER", payload)
        self._stop = stop_event
        if on_start is not None:
            on_start(run_dir)
        try:
            return self._loop(payload, run_dir)
        except FabricError as exc:
            if run_dir is not None and not (run_dir / "last_payload_unapproved.json").exists():
                self._finish(run_dir, exc.payload or payload, approved=False)
            raise

    def _loop(self, payload: dict, run_dir: Path | None) -> FabricResult:
        approved_nodes: list[str] = []
        patches: dict[str, str] = {}
        steps = 0
        while True:
            if steps >= self.max_steps:
                self._finish(run_dir, payload, approved=False)
                raise FabricError(f"stopped after max_steps={self.max_steps} without APPROVED", payload)
            if self._stop is not None and self._stop.is_set():
                payload = copy.deepcopy(payload)
                payload["feedback_logs"].append(runtime_log("WARN", "run stopped by the operator"))
                self._finish(run_dir, payload, approved=False)
                raise FabricError("stopped by the operator", payload)
            steps += 1
            agent = payload["target_agent"]
            self.echo(f"[FABRIC] step {steps}: -> {agent} | state {payload['lifecycle_state']}")

            outbound = payload
            if agent == "TESTER_AGENT" and self.execute_tests:
                outbound = self._attach_execution_evidence(payload)

            payload = self._dispatch(agent, outbound, run_dir)

            if payload["lifecycle_state"] != "APPROVED":
                continue

            # ---- APPROVED by the tester
            sv = payload["context_payload"]["state_variables"]
            patches.update(self._collect_patches(sv))
            node = sv.get("current_node")
            if isinstance(node, dict) and node.get("node_id"):
                approved_nodes.append(node["node_id"])
                done = sv.setdefault("completed_nodes", [])
                if node["node_id"] not in done:
                    done.append(node["node_id"])
            sv["current_node"] = None
            pending = [n for n in sv.get("pending_nodes", []) or []
                       if not (isinstance(n, dict) and n.get("node_id") in sv.get("completed_nodes", []))]
            sv["pending_nodes"] = pending
            if not pending:
                self.echo(f"[FABRIC] complete: APPROVED after {steps} steps")
                self._finish(run_dir, payload, approved=True, patches=patches)
                return FabricResult(payload, steps, run_dir, approved_nodes, patches)

            # Hand control back to the hub for the next DAG node.
            self.echo(f"[FABRIC] node approved; {len(pending)} node(s) pending -> ROUTER_AGENT")
            payload = copy.deepcopy(payload)
            payload["parent_task_id"] = payload["task_id"]
            payload["task_id"] = str(uuid.uuid4())
            payload["source_agent"] = "TESTER_AGENT"
            payload["target_agent"] = "ROUTER_AGENT"
            payload["lifecycle_state"] = "ROUTED"
            payload["acceptance_criteria"] = []
            payload["feedback_logs"].append(runtime_log(
                "INFO", f"node approved; dispatch the next ready node from pending_nodes ({len(pending)} left)"))
            self._record(run_dir, RUNTIME, payload)

    # --------------------------------------------------------------- internals
    def _dispatch(self, agent: str, inbound: dict, run_dir: Path | None) -> dict:
        attempt_input = inbound
        last_error = ""
        for attempt in range(self.max_retries + 1):
            try:
                raw = self.runner(agent, self.prompts[agent], copy.deepcopy(attempt_input))
                out = self._normalise(agent, inbound, raw)
                validate_payload(out)
                check_transition(agent, inbound, out)
                self._check_patch_invariants(inbound, out)
                for art in out["context_payload"]["artifacts"]:
                    safe_relative_path(art["file_path"])
                self._record(run_dir, agent, out)
                return out
            except (AgentOutputError, PayloadValidationError, TransitionError, UnsafeArtifactPath) as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                self.echo(f"[FABRIC] rejected {agent} handoff (attempt {attempt + 1}): {last_error}")
                self._record_rejection(run_dir, agent, attempt + 1, last_error)
                attempt_input = copy.deepcopy(inbound)
                attempt_input["feedback_logs"].append(runtime_log(
                    "ERROR",
                    f"Your previous handoff was rejected by the hub: {last_error}. "
                    "Re-emit a corrected AgenticFabricHandoffPayload.",
                ))
        raise FabricError(f"{agent} failed to produce a valid handoff: {last_error}", inbound)

    @staticmethod
    def _normalise(agent: str, inbound: dict, raw: dict) -> dict:
        out = copy.deepcopy(raw)
        for key in ("task_id", "parent_task_id", "original_user_prompt"):
            if key in out and out[key] != inbound[key]:
                raise TransitionError(f"{agent} altered immutable field {key!r}")
        out["task_id"] = inbound["task_id"]
        out["parent_task_id"] = inbound["parent_task_id"]
        out["original_user_prompt"] = inbound["original_user_prompt"]
        out["source_agent"] = agent
        # Append-only feedback log.
        prior = inbound["feedback_logs"]
        new = [e for e in out.get("feedback_logs", []) or [] if e not in prior]
        out["feedback_logs"] = copy.deepcopy(prior) + new
        return out

    def _check_patch_invariants(self, inbound: dict, payload: dict) -> None:
        """Spec 6.3 preservation invariant: role definitions and guardrails survive any prompt patch."""
        patches = payload["context_payload"]["state_variables"].get("prompt_patches")
        before = inbound["context_payload"]["state_variables"].get("prompt_patches")
        if patches != before and payload["source_agent"] != "MAINTENANCE_AGENT":
            raise TransitionError(f"{payload['source_agent']} may not write prompt_patches")
        if not patches:
            return
        if not isinstance(patches, dict):
            raise TransitionError("state_variables.prompt_patches must be an object keyed by agent name")
        for target, text in patches.items():
            if target not in AGENTS or not isinstance(text, str):
                raise TransitionError(f"invalid prompt patch entry {target!r}")
            for line in _invariant_lines(self.prompts[target]):
                if line not in text:
                    raise TransitionError(
                        f"prompt patch for {target} drops a protected line: {line[:90]!r}")

    def _attach_execution_evidence(self, payload: dict) -> dict:
        result = run_python_tests(payload["context_payload"]["artifacts"])
        out = copy.deepcopy(payload)
        if not result.ran:
            out["feedback_logs"].append(runtime_log("INFO", f"test execution: {result.output}"))
        else:
            level = "INFO" if result.passed else "ERROR"
            verdict = "PASSED" if result.passed else f"FAILED (exit {result.returncode})"
            out["feedback_logs"].append(runtime_log(level, f"pytest {verdict}", result.output))
            self.echo(f"[FABRIC] executed builder tests: {verdict}")
        return out

    @staticmethod
    def _collect_patches(state_variables: dict) -> dict[str, str]:
        p = state_variables.get("prompt_patches") or {}
        return {k: v for k, v in p.items() if isinstance(v, str)}

    # ------------------------------------------------------------- run record
    def _open_run_dir(self, task_id: str) -> Path | None:
        if self.run_root is None:
            return None
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        d = Path(self.run_root) / f"{stamp}-{task_id[:8]}"
        d.mkdir(parents=True, exist_ok=True)
        return d

    @staticmethod
    def _record(run_dir: Path | None, actor: str, payload: dict) -> None:
        if run_dir is None:
            return
        with (run_dir / "transcript.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": _now(), "emitted_by": actor, "payload": payload}, ensure_ascii=False) + "\n")

    @staticmethod
    def _record_rejection(run_dir: Path | None, agent: str, attempt: int, reason: str) -> None:
        if run_dir is None:
            return
        with (run_dir / "transcript.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": _now(), "emitted_by": agent, "rejected": reason,
                                 "attempt": attempt}, ensure_ascii=False) + "\n")

    @staticmethod
    def _finish(run_dir: Path | None, payload: dict, approved: bool, patches: dict | None = None) -> None:
        if run_dir is None:
            return
        name = "final_payload.json" if approved else "last_payload_unapproved.json"
        (run_dir / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        if approved:
            write_artifacts(payload["context_payload"]["artifacts"], run_dir / "workspace")
            for agent, text in (patches or {}).items():
                pdir = run_dir / "prompt_patches"
                pdir.mkdir(exist_ok=True)
                (pdir / f"{agent.split('_')[0].lower()}.md").write_text(text, encoding="utf-8")


def _invariant_lines(prompt: str) -> list[str]:
    """Role declaration plus every hard guardrail line (NEVER / ALWAYS / must)."""
    lines = [ln.strip() for ln in prompt.splitlines() if ln.strip()]
    keep = [lines[0]] if lines else []
    for ln in lines[1:]:
        if ln.startswith("RUNTIME CONTRACT"):
            break
        if ln.startswith("- NEVER") or ln.startswith("- ALWAYS") or ln.startswith("- You must") \
                or ln.startswith("- ALL "):
            keep.append(ln)
    return keep
