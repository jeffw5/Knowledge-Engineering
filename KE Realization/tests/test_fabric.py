"""Fabric behaviour with scripted agents (no API calls)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ke_fabric import Fabric, FabricError, HANDOFF_SCHEMA, default_system_prompts, new_payload, validate_payload
from ke_fabric.agents import AgentOutputError, ClaudeAgentRunner, extract_json
from ke_fabric.fsm import TransitionError, check_transition
from ke_fabric.schema import PayloadValidationError
from ke_fabric.workspace import UnsafeArtifactPath, safe_relative_path

PROMPT = "Construct a token bucket rate limiter with unit tests."

GOOD_CODE = "class TokenBucket:\n    def __init__(self, rate):\n        self.rate = rate\n"
GOOD_TEST = "from limiter import TokenBucket\n\ndef test_rate():\n    assert TokenBucket(5).rate == 5\n"
BAD_TEST = "from limiter import TokenBucket\n\ndef test_rate():\n    assert TokenBucket(5).rate == 6\n"


def route(p, state, target, intent=None, **sv):
    p = copy.deepcopy(p)
    p["lifecycle_state"], p["target_agent"] = state, target
    if intent:
        p["intent_category"] = intent
    p["context_payload"]["state_variables"].update(sv)
    return p


def build(p, test=GOOD_TEST):
    p = route(p, "IN_TEST", "TESTER_AGENT")
    p["context_payload"]["artifacts"] = [
        {"file_path": "limiter.py", "content": GOOD_CODE, "language": "python"},
        {"file_path": "test_limiter.py", "content": test, "language": "python"},
    ]
    p["acceptance_criteria"] = ["rate is stored"]
    return p


def log(p, level, msg):
    p["feedback_logs"].append({"timestamp": "2026-11-23T00:00:00+00:00", "reporter_agent": "TESTER_AGENT",
                               "log_level": level, "message": msg, "stack_trace": None})
    return p


class Script:
    """Runner whose behaviour per agent is a queue of functions payload -> payload."""

    def __init__(self, **queues):
        self.queues = {k: list(v) for k, v in queues.items()}
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, agent, system_prompt, payload):
        self.calls.append((agent, payload))
        assert system_prompt.startswith(f"You are the {agent}")
        return self.queues[agent].pop(0)(payload)


def fabric(runner, tmp_path, **kw):
    return Fabric(runner, max_steps=kw.pop("max_steps", 20), run_root=tmp_path, echo=lambda *_: None, **kw)


# ---------------------------------------------------------------- happy path
def test_spec_path_a_success(tmp_path):
    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[build],
        TESTER_AGENT=[lambda p: route(p, "APPROVED", "ROUTER_AGENT")],
    )
    res = fabric(r, tmp_path).run(PROMPT)
    assert [a for a, _ in r.calls] == ["ROUTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT"]
    assert res.payload["lifecycle_state"] == "APPROVED"
    assert res.payload["source_agent"] == "TESTER_AGENT"
    assert (res.run_dir / "workspace" / "limiter.py").read_text() == GOOD_CODE
    lines = (res.run_dir / "transcript.jsonl").read_text().splitlines()
    assert len(lines) == 4  # user + 3 agents


def test_spec_path_b_revision_loop(tmp_path):
    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[lambda p: build(p, BAD_TEST), build],
        TESTER_AGENT=[
            lambda p: log(route(p, "NEEDS_REVISION", "BUILDER_AGENT"), "ERROR", "thread safety bug"),
            lambda p: route(p, "APPROVED", "ROUTER_AGENT"),
        ],
    )
    res = fabric(r, tmp_path).run(PROMPT)
    assert [a for a, _ in r.calls] == ["ROUTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT"]
    # the builder saw the tester's diagnostics on its second turn
    assert any(e["message"] == "thread safety bug" for e in r.calls[3][1]["feedback_logs"])


def test_maintenance_escalation_and_patch_saved(tmp_path):
    prompts = default_system_prompts()
    patched = prompts["BUILDER_AGENT"].split("RUNTIME CONTRACT")[0] + "\nKeep artifacts under 400 lines.\n"

    def maintain(p):
        p = route(p, "IN_TEST", "TESTER_AGENT")
        p["context_payload"]["state_variables"]["prompt_patches"] = {"BUILDER_AGENT": patched}
        return p

    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[build],
        TESTER_AGENT=[lambda p: route(p, "MAINTENANCE_TUNING", "MAINTENANCE_AGENT"),
                      lambda p: route(p, "APPROVED", "ROUTER_AGENT")],
        MAINTENANCE_AGENT=[maintain],
    )
    res = fabric(r, tmp_path).run(PROMPT)
    assert res.prompt_patches == {"BUILDER_AGENT": patched}
    assert (res.run_dir / "prompt_patches" / "builder.md").read_text() == patched


# ------------------------------------------------------------ hub guardrails
def test_builder_cannot_self_approve_and_is_reprompted(tmp_path):
    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[lambda p: route(build(p), "APPROVED", "ROUTER_AGENT"), build],
        TESTER_AGENT=[lambda p: route(p, "APPROVED", "ROUTER_AGENT")],
    )
    res = fabric(r, tmp_path).run(PROMPT)
    retry_payload = r.calls[2][1]
    assert r.calls[2][0] == "BUILDER_AGENT"
    assert "rejected by the hub" in retry_payload["feedback_logs"][-1]["message"]
    assert res.payload["lifecycle_state"] == "APPROVED"


def test_router_cannot_approve(tmp_path):
    r = Script(ROUTER_AGENT=[lambda p: route(p, "APPROVED", "TESTER_AGENT")] * 3)
    with pytest.raises(FabricError, match="ROUTER_AGENT failed"):
        fabric(r, tmp_path).run(PROMPT)


def test_original_prompt_is_immutable(tmp_path):
    def tamper(p):
        p = route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")
        p["original_user_prompt"] = "something easier"
        return p

    r = Script(ROUTER_AGENT=[tamper] * 3)
    with pytest.raises(FabricError, match="immutable field 'original_user_prompt'"):
        fabric(r, tmp_path).run(PROMPT)


def test_feedback_logs_are_append_only(tmp_path):
    def wipe(p):
        p = route(p, "APPROVED", "ROUTER_AGENT")
        p["feedback_logs"] = []
        return p

    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[lambda p: log(build(p), "INFO", "builder note")],
        TESTER_AGENT=[wipe],
    )
    res = fabric(r, tmp_path).run(PROMPT)
    assert any(e["message"] == "builder note" for e in res.payload["feedback_logs"])


def test_tester_may_not_edit_artifacts(tmp_path):
    def sneaky(p):
        p = route(p, "APPROVED", "ROUTER_AGENT")
        p["context_payload"]["artifacts"][0]["content"] = "patched by tester"
        return p

    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[build],
        TESTER_AGENT=[sneaky] * 3,
    )
    with pytest.raises(FabricError, match="TESTER_AGENT modified artifacts"):
        fabric(r, tmp_path).run(PROMPT)


def test_patch_dropping_guardrail_rejected(tmp_path):
    def bad_maintain(p):
        p = route(p, "IN_TEST", "TESTER_AGENT")
        p["context_payload"]["state_variables"]["prompt_patches"] = {
            "BUILDER_AGENT": "You are the BUILDER_AGENT. Do whatever is fastest."}
        return p

    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "MAINTENANCE_TUNING", "MAINTENANCE_AGENT", "PROMPT_OPTIMIZATION")],
        MAINTENANCE_AGENT=[bad_maintain] * 3,
    )
    with pytest.raises(FabricError, match="drops a protected line"):
        fabric(r, tmp_path).run(PROMPT)


def test_max_steps_stops_ping_pong(tmp_path):
    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[build] * 10,
        TESTER_AGENT=[lambda p: route(p, "NEEDS_REVISION", "BUILDER_AGENT")] * 10,
    )
    with pytest.raises(FabricError, match="max_steps=7"):
        fabric(r, tmp_path, max_steps=7).run(PROMPT)
    assert list(tmp_path.glob("*/last_payload_unapproved.json"))


def test_unsafe_artifact_path_rejected(tmp_path):
    def escape(p):
        p = build(p)
        p["context_payload"]["artifacts"][0]["file_path"] = "../../etc/passwd"
        return p

    r = Script(ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
               BUILDER_AGENT=[escape] * 3)
    with pytest.raises(FabricError, match="escapes the workspace"):
        fabric(r, tmp_path).run(PROMPT)


# ------------------------------------------------------------- decomposition
def test_decomposition_walks_every_node(tmp_path):
    nodes = [
        {"node_id": "n1", "intent_category": "SYSTEM_BUILD", "instruction": "build X", "depends_on": []},
        {"node_id": "n2", "intent_category": "SYSTEM_TEST", "instruction": "benchmark X", "depends_on": ["n1"]},
    ]

    def router(p):
        sv = p["context_payload"]["state_variables"]
        pending = sv.get("pending_nodes", nodes)
        nxt, rest = pending[0], pending[1:]
        dispatch = {"SYSTEM_BUILD": ("ROUTED", "BUILDER_AGENT"), "SYSTEM_TEST": ("IN_TEST", "TESTER_AGENT")}
        s, t = dispatch[nxt["intent_category"]]
        return route(p, s, t, nxt["intent_category"], pending_nodes=rest, current_node=nxt)

    r = Script(
        ROUTER_AGENT=[router, router],
        BUILDER_AGENT=[build],
        TESTER_AGENT=[lambda p: route(p, "APPROVED", "ROUTER_AGENT")] * 2,
    )
    res = fabric(r, tmp_path).run("build X and then benchmark it")
    assert res.approved_nodes == ["n1", "n2"]
    assert [a for a, _ in r.calls] == ["ROUTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT", "ROUTER_AGENT", "TESTER_AGENT"]
    assert res.payload["parent_task_id"] is not None


def test_router_must_not_emit_raw_decomposition_node():
    p = new_payload(PROMPT)
    out = route(p, "ROUTED", "BUILDER_AGENT", "DECOMPOSITION_NODE")
    with pytest.raises(TransitionError, match="first concrete sub-task"):
        check_transition("ROUTER_AGENT", p, out)


# ------------------------------------------------------------ real execution
def test_execute_tests_attaches_real_evidence(tmp_path):
    r = Script(
        ROUTER_AGENT=[lambda p: route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[lambda p: build(p, BAD_TEST), build],
        TESTER_AGENT=[lambda p: route(p, "NEEDS_REVISION", "BUILDER_AGENT"),
                      lambda p: route(p, "APPROVED", "ROUTER_AGENT")],
    )
    fabric(r, tmp_path, execute_tests=True).run(PROMPT)
    first, second = [p for a, p in r.calls if a == "TESTER_AGENT"]
    ev1 = [e for e in first["feedback_logs"] if e["reporter_agent"] == "FABRIC_RUNTIME"][-1]
    ev2 = [e for e in second["feedback_logs"] if e["reporter_agent"] == "FABRIC_RUNTIME"][-1]
    assert ev1["log_level"] == "ERROR" and "FAILED" in ev1["message"]
    assert ev2["log_level"] == "INFO" and ev2["message"] == "pytest PASSED"


# -------------------------------------------------------------- unit pieces
def test_schema_matches_spec_and_initial_payload_valid():
    assert HANDOFF_SCHEMA["title"] == "AgenticFabricHandoffPayload"
    assert len(HANDOFF_SCHEMA["required"]) == 10
    validate_payload(new_payload(PROMPT))
    bad = new_payload(PROMPT)
    bad["lifecycle_state"] = "DONE"
    with pytest.raises(PayloadValidationError, match="lifecycle_state"):
        validate_payload(bad)


def test_prompts_are_verbatim_from_spec():
    prompts = default_system_prompts(include_runtime_contract=False)
    assert prompts["ROUTER_AGENT"].startswith("You are the ROUTER_AGENT, the central orchestrator")
    assert "NEVER bypass the verification loop" in prompts["ROUTER_AGENT"]
    assert prompts["BUILDER_AGENT"].endswith("explicitly stated criteria in `acceptance_criteria`.")
    assert "MAINTENANCE_TUNING" in prompts["TESTER_AGENT"]
    assert "IN_TEST" in prompts["MAINTENANCE_AGENT"]
    assert "RUNTIME CONTRACT" not in prompts["BUILDER_AGENT"]
    assert "RUNTIME CONTRACT" in default_system_prompts()["BUILDER_AGENT"]


def test_extract_json_tolerates_fences():
    assert extract_json('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(AgentOutputError):
        extract_json("no json here")


def test_safe_paths():
    assert safe_relative_path("src/core/engine.py").as_posix() == "src/core/engine.py"
    for bad in ("../x", "a/../../x", "C:/x"):
        with pytest.raises(UnsafeArtifactPath):
            safe_relative_path(bad)


def test_claude_runner_uses_streaming_and_detects_truncation():
    class Block:
        type = "text"

        def __init__(self, text):
            self.text = text

    class Msg:
        def __init__(self, text, stop):
            self.content, self.stop_reason, self.usage = [Block(text)], stop, None

    class Stream:
        def __init__(self, msg):
            self.msg = msg

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def get_final_message(self):
            return self.msg

    class Client:
        def __init__(self, msg):
            self.messages = self
            self.msg, self.kwargs = msg, None

        def stream(self, **kw):
            self.kwargs = kw
            return Stream(self.msg)

    c = Client(Msg('{"ok": true}', "end_turn"))
    runner = ClaudeAgentRunner(client=c, models={"ROUTER_AGENT": "claude-haiku-5-5"})
    assert runner("ROUTER_AGENT", "sys", {"x": 1}) == {"ok": True}
    assert c.kwargs["model"] == "claude-haiku-5-5" and c.kwargs["system"] == "sys"
    assert json.loads(c.kwargs["messages"][0]["content"]) == {"x": 1}
    with pytest.raises(AgentOutputError, match="truncated"):
        ClaudeAgentRunner(client=Client(Msg("{", "max_tokens")))("BUILDER_AGENT", "s", {})
