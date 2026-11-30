"""Lifecycle state machine (spec 2.2) and per-agent routing rules (spec 3.3, 4.2, 5.2/5.3, 6.2/6.3).

The Router Hub rejects unsanctioned state jumps. That check is deterministic code here,
not something left to a model's judgement.
"""
from __future__ import annotations

# For each agent that just ran: the (lifecycle_state, target_agent) pairs it may emit.
ALLOWED_EMISSIONS: dict[str, set[tuple[str, str]]] = {
    # Routing matrix 3.3. The router dispatches to exactly one spoke and never approves.
    "ROUTER_AGENT": {
        ("ROUTED", "BUILDER_AGENT"),              # SYSTEM_BUILD
        ("NEEDS_REVISION", "BUILDER_AGENT"),      # BUG_FIX
        ("IN_TEST", "TESTER_AGENT"),              # SYSTEM_TEST
        ("MAINTENANCE_TUNING", "MAINTENANCE_AGENT"),  # PROMPT_OPTIMIZATION
    },
    # 4.2: always hand to the tester in IN_TEST.
    "BUILDER_AGENT": {("IN_TEST", "TESTER_AGENT")},
    # 5.2 / 5.3: approve, send back for revision, or escalate prompt drift.
    "TESTER_AGENT": {
        ("APPROVED", "ROUTER_AGENT"),
        ("NEEDS_REVISION", "BUILDER_AGENT"),
        ("MAINTENANCE_TUNING", "MAINTENANCE_AGENT"),
    },
    # 6.2 / 6.3: everything returns to the tester; code bugs go back via the router.
    "MAINTENANCE_AGENT": {
        ("IN_TEST", "TESTER_AGENT"),
        ("NEEDS_REVISION", "ROUTER_AGENT"),
    },
}

# Router intent -> required (state, target). Matrix 3.3.
ROUTER_INTENT_DISPATCH: dict[str, tuple[str, str]] = {
    "SYSTEM_BUILD": ("ROUTED", "BUILDER_AGENT"),
    "BUG_FIX": ("NEEDS_REVISION", "BUILDER_AGENT"),
    "SYSTEM_TEST": ("IN_TEST", "TESTER_AGENT"),
    "PROMPT_OPTIMIZATION": ("MAINTENANCE_TUNING", "MAINTENANCE_AGENT"),
}


class TransitionError(ValueError):
    """Raised when an agent emits a transition the hub does not sanction."""


def check_transition(agent: str, before: dict, after: dict) -> None:
    """Validate the handoff produced by `agent` given the payload it received."""
    state, target = after["lifecycle_state"], after["target_agent"]
    allowed = ALLOWED_EMISSIONS.get(agent)
    if allowed is None:
        raise TransitionError(f"unknown agent {agent!r}")
    if target == agent:
        raise TransitionError(f"{agent} may not hand off to itself")
    if (state, target) not in allowed:
        pairs = ", ".join(f"{s}->{t}" for s, t in sorted(allowed))
        raise TransitionError(
            f"{agent} emitted lifecycle_state={state} target_agent={target}; allowed: {pairs}"
        )

    if agent == "ROUTER_AGENT":
        intent = after["intent_category"]
        if intent == "DECOMPOSITION_NODE":
            # The router must resolve a decomposition into the first concrete node in the same cycle.
            raise TransitionError(
                "ROUTER_AGENT must dispatch the first concrete sub-task (store the remaining nodes in "
                "context_payload.state_variables.pending_nodes) instead of emitting DECOMPOSITION_NODE"
            )
        expected = ROUTER_INTENT_DISPATCH[intent]
        if (state, target) != expected:
            raise TransitionError(
                f"intent {intent} must be dispatched as lifecycle_state={expected[0]} "
                f"target_agent={expected[1]}, got {state}->{target}"
            )

    if state == "APPROVED" and agent != "TESTER_AGENT":
        raise TransitionError("only TESTER_AGENT may set APPROVED")

    if agent == "MAINTENANCE_AGENT":
        # 6.3 scope restriction: maintenance may not touch code artifacts.
        if _artifact_map(before) != _artifact_map(after):
            raise TransitionError(
                "MAINTENANCE_AGENT modified code artifacts; it may change prompts and configuration "
                "in context_payload.state_variables only"
            )

    if agent == "TESTER_AGENT":
        # The tester judges; it does not rewrite the builder's code.
        if _artifact_map(before) != _artifact_map(after):
            raise TransitionError("TESTER_AGENT modified artifacts; it must only render a verdict")


def _artifact_map(payload: dict) -> dict[str, str]:
    return {a["file_path"]: a["content"] for a in payload["context_payload"]["artifacts"]}
