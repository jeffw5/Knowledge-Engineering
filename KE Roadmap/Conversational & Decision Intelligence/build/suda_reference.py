"""SUDA holon reference implementation (illustrative).

One stimulus, four phases (Sense, Understand, Decide, Act), a gate at each boundary checked by a separate
breaker, one verdict and one trace. Replaces the OODAConversationalEngine of the 6 December 2026 C&DI draft.
Names follow section 16.5 of Semantic Architecture v7.1. Handlers here are toy stand-ins for the services.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable


class Verdict(IntEnum):                      # ordered by severity; the most severe wins
    PASS = 0
    LOOP = 1
    COMPLY = 2
    CLARIFY = 3
    FREEZE = 4
    HALT = 5


STEPS = [("sense", "G-S"), ("understand", "G-U"), ("decide", "G-D"),
         ("retrieve", "G-A1"), ("generalize", "G-A2"), ("draft", "G-A3"), ("release", "G-A4")]
STEP_NAMES = [s for s, _ in STEPS]


@dataclass
class Budget:
    retries: dict[str, int]                  # per gate; budgets only shrink
    deadline: float                          # monotonic seconds

    def take_retry(self, gate: str) -> bool:
        if self.retries.get(gate, 0) <= 0:
            return False
        self.retries[gate] -= 1
        return True

    def expired(self) -> bool:
        return time.monotonic() > self.deadline


@dataclass
class GateResult:
    gate: str
    verdict: Verdict
    reason: str
    score: float | None = None
    tolerance_ref: str | None = None         # a reference, never the value
    first_pass: bool = True
    reenter: str | None = None
    slices: list[str] = field(default_factory=list)
    person_can_resolve: bool = False


@dataclass
class Envelope:
    tenant_id: str | None
    subject: str | None
    persona: str | None
    level: str = "turn"
    stimulus: str = ""
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    parent_trace_id: str | None = None
    consequence_class: int = 0               # K0 to K4
    concepts: list[dict] = field(default_factory=list)
    ambiguities: list[dict] = field(default_factory=list)
    dr: float = 0.0
    slices: dict[str, dict] = field(default_factory=dict)
    plan: list[str] = field(default_factory=list)
    gate_results: list[GateResult] = field(default_factory=list)
    obligations: list[str] = field(default_factory=list)
    child_traces: list[str] = field(default_factory=list)
    child_verdict: Verdict = Verdict.PASS
    authorization_record: str | None = None
    answer: str | None = None
    citations: list[str] = field(default_factory=list)
    verdict: Verdict | None = None
    budget: Budget | None = None

    def mark_for_rerun(self, slices: list[str]) -> None:
        for s in slices:                     # delta re-entry: only the failed slices
            self.slices.get(s, {}).pop("claims", None)

    def degrade(self) -> None:
        self.answer = "Search results only: no governed answer could be grounded."
        self.citations = []


class Breaker:
    """Separate service. Holds tolerances by reference (SSOT); the agent never sees the values."""

    def __init__(self, tolerances: dict[str, float], version: str):
        self._tol, self.version = tolerances, version

    def _ref(self, key: str) -> str:
        return f"ssot:tolerance/{key}@{self.version}"

    def check(self, gate: str, env: Envelope) -> GateResult:
        if gate == "G-S":
            if not (env.tenant_id and env.subject and env.persona):
                return GateResult(gate, Verdict.HALT, "MISSING_IDENTITY_OR_TENANT")
            return GateResult(gate, Verdict.PASS, "OK")
        if gate == "G-U":
            if not env.concepts:
                return GateResult(gate, Verdict.CLARIFY, "NOTHING_ANCHORED", person_can_resolve=True)
            if env.ambiguities:
                return GateResult(gate, Verdict.CLARIFY, "BLOCKING_AMBIGUITY", person_can_resolve=True)
            ok = env.dr <= self._tol["dr_max"]
            return GateResult(gate, Verdict.PASS if ok else Verdict.LOOP, "OK" if ok else "DR_HIGH",
                              env.dr, self._ref("dr_max"), reenter="understand")
        if gate == "G-D":
            if env.consequence_class >= 3 and not env.authorization_record:
                return GateResult(gate, Verdict.FREEZE, "K3_ACTION_NEEDS_PERSON")
            return GateResult(gate, Verdict.PASS if env.plan else Verdict.LOOP, "OK" if env.plan else "NO_PLAN",
                              reenter="decide")
        if gate == "G-A1":
            bad = [k for k, s in env.slices.items() if s.get("trust", 0) < self._tol["trust_min"]]
            return GateResult(gate, Verdict.LOOP if bad else Verdict.PASS, "LOW_TRUST" if bad else "OK",
                              tolerance_ref=self._ref("trust_min"), reenter="retrieve", slices=bad)
        if gate == "G-A2":
            return GateResult(gate, Verdict.PASS, "NOT_GENERALIZING")
        if gate == "G-A3":
            score = min((s.get("grounding", 0) for s in env.slices.values()), default=0)
            ok = score >= self._tol["grounding_min"]
            weak = [k for k, s in env.slices.items() if s.get("grounding", 0) < self._tol["grounding_min"]]
            return GateResult(gate, Verdict.PASS if ok else Verdict.LOOP, "OK" if ok else "UNGROUNDED_CLAIM",
                              score, self._ref("grounding_min"), reenter="draft", slices=weak)
        if gate == "G-A4":
            worst = max([r.verdict for r in env.gate_results] + [env.child_verdict, Verdict.PASS])
            if env.obligations and worst < Verdict.COMPLY:
                worst = Verdict.COMPLY
            return GateResult(gate, worst if worst != Verdict.LOOP else Verdict.PASS, "RELEASE")
        raise ValueError(gate)


Handler = Callable[[Envelope], Envelope]


class SudaEngine:
    def __init__(self, handlers: dict[str, Handler], breaker: Breaker, recorder: list):
        self.h, self.breaker, self.recorder = handlers, breaker, recorder

    def run(self, env: Envelope) -> Envelope:
        seen: set[str] = set()
        i = 0
        while i < len(STEPS):
            step, gate = STEPS[i]
            if env.budget.expired():
                return self._finish(env, self._exhausted(env, gate))
            env = self.h[step](env)
            r = self.breaker.check(gate, env)
            r.first_pass = gate not in seen
            seen.add(gate)
            env.gate_results.append(r)
            if r.verdict == Verdict.PASS:
                i += 1
            elif r.verdict == Verdict.COMPLY and gate != "G-A4":
                env.obligations.append(r.reason)
                i += 1
            elif r.verdict == Verdict.LOOP and env.budget.take_retry(gate):
                env.mark_for_rerun(r.slices)
                i = STEP_NAMES.index(r.reenter or step)
            elif r.verdict == Verdict.LOOP:
                return self._finish(env, self._exhausted(env, gate))
            else:
                return self._finish(env, r.verdict)
        return self._finish(env, env.gate_results[-1].verdict)

    def call_child(self, parent: Envelope, stimulus: str, level: str = "turn") -> Envelope:
        child = Envelope(parent.tenant_id, parent.subject, parent.persona, level, stimulus,
                         parent_trace_id=parent.trace_id, consequence_class=parent.consequence_class,
                         budget=Budget(dict(parent.budget.retries), parent.budget.deadline))
        done = self.run(child)
        parent.child_traces.append(done.trace_id)
        parent.child_verdict = max(parent.child_verdict, done.verdict)
        return done

    def _exhausted(self, env: Envelope, gate: str) -> Verdict:
        if env.consequence_class >= 3:
            return Verdict.FREEZE
        if any(r.person_can_resolve for r in env.gate_results):
            return Verdict.CLARIFY
        env.degrade()                        # never an ungrounded answer (SU-05 = 0)
        return Verdict.COMPLY

    def _finish(self, env: Envelope, verdict: Verdict) -> Envelope:
        env.verdict = max(verdict, env.child_verdict)
        self.recorder.append({"trace": env.trace_id, "parent": env.parent_trace_id, "level": env.level,
                              "verdict": env.verdict.name,
                              "gates": [(r.gate, r.verdict.name, r.first_pass) for r in env.gate_results]})
        return env


# ----------------------------------------------------------------------------- toy handlers (PEO example)

def make_handlers(scenario: str) -> dict[str, Handler]:
    state = {"drafts": 0}

    def sense(e):
        return e

    def understand(e):
        if scenario == "ambiguous":
            e.concepts = [{"span": "my plan", "iri": None}]
            e.ambiguities = [{"field": "plan", "reason": "two medical plans in force",
                              "candidates": ["ins:plan/PPO-500", "ins:plan/HDHP-2000"]}]
        else:
            e.concepts = [{"span": "add her to my medical plan", "iri": "ins:job/add-dependent-qle"},
                          {"span": "paycheck", "iri": "ins:metric/per-paycheck-premium"}]
            e.dr = 0.12
        return e

    def decide(e):
        e.plan = ["rule:QLE-30-day-window", "metric:per-paycheck-premium-delta"]
        if scenario == "action":
            e.consequence_class = 3          # submit an enrollment change: held for a person
        return e

    def retrieve(e):
        e.slices = {"benefits": {"trust": 0.95, "rule": "QLE-30@v12"},
                    "payroll": {"trust": 0.91, "metric": "premium-delta@v4"}}
        return e

    def generalize(e):
        return e

    def draft(e):
        state["drafts"] += 1
        weak_first = scenario == "weak_grounding" and state["drafts"] == 1
        for k, s in e.slices.items():
            s["grounding"] = 0.70 if (weak_first and k == "payroll") else 0.93
            s["claims"] = [f"{k} claim"]
        e.answer = "You have 30 days from the birth to add your daughter; your per-paycheck premium rises by the governed amount."
        e.citations = ["ins:rule/QLE-30@v12", "ins:metric/premium-delta@v4"]
        return e

    def release(e):
        return e

    return dict(sense=sense, understand=understand, decide=decide, retrieve=retrieve,
                generalize=generalize, draft=draft, release=release)


def demo() -> list[tuple[str, str, int]]:
    breaker = Breaker({"dr_max": 0.35, "trust_min": 0.75, "grounding_min": 0.85}, version="2026-12-06")
    out = []
    for scenario in ["simple", "ambiguous", "weak_grounding", "action", "no_tenant"]:
        log: list = []
        eng = SudaEngine(make_handlers(scenario), breaker, log)
        env = Envelope(None if scenario == "no_tenant" else "client-0413", "emp-7741", "core:persona/worksite-employee",
                       stimulus="We just had a baby. How do I add her to my medical plan?",
                       budget=Budget({"G-U": 1, "G-D": 1, "G-A1": 1, "G-A3": 1}, time.monotonic() + 8.0))
        done = eng.run(env)
        first_pass = sum(1 for r in done.gate_results if r.first_pass and r.verdict == Verdict.PASS)
        out.append((scenario, done.verdict.name, len(done.gate_results)))
        print(f"{scenario:15s} verdict={done.verdict.name:8s} gates={[(g, v) for g, v, _ in log[0]['gates']]}")
    return out


if __name__ == "__main__":
    results = demo()
    assert [v for _, v, _ in results] == ["PASS", "CLARIFY", "PASS", "FREEZE", "HALT"], results
    print("all scenarios behave as specified")
