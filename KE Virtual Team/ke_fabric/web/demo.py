"""Demo data and a scripted stand-in for Claude, for trying the interface without API calls.

    python -m ke_fabric.web --demo
"""
from __future__ import annotations

import copy
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..agents import default_system_prompts
from ..runtime import Fabric, FabricError

LIMITER = '''"""src/rate_limiter.py — token bucket. Depends on: threading, time."""
import threading
import time


class TokenBucket:
    def __init__(self, capacity: int, refill_per_s: float):
        if capacity <= 0 or refill_per_s <= 0:
            raise ValueError("capacity and refill rate must be positive")
        self.capacity, self.rate = capacity, refill_per_s
        self._tokens, self._last = float(capacity), time.monotonic()
        self._lock = threading.Lock()

    def try_consume(self, n: int = 1) -> bool:
        with self._lock:
            now = time.monotonic()
            self._tokens = min(self.capacity, self._tokens + (now - self._last) * self.rate)
            self._last = now
            if self._tokens >= n:
                self._tokens -= n
                return True
            return False
'''
TESTS = '''"""tests/test_rate_limiter.py — depends on: src/rate_limiter.py, threading."""
import threading
from rate_limiter import TokenBucket


def test_never_exceeds_capacity_under_contention():
    b = TokenBucket(100, 0.0001)
    wins = []
    threads = [threading.Thread(target=lambda: wins.append(b.try_consume())) for _ in range(500)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert sum(wins) == 100
'''
SHACL = '''# shapes/advisory.ttl — depends on: ontology/hr-advisory.ttl
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix hra: <https://example.org/hr-advisory#> .

hra:AdvisoryCaseShape a sh:NodeShape ;
    sh:targetClass hra:AdvisoryCase ;
    sh:property [ sh:path hra:hasClient ; sh:minCount 1 ; sh:maxCount 1 ] ;
    sh:property [ sh:path hra:openedOn ; sh:datatype <http://www.w3.org/2001/XMLSchema#date> ; sh:minCount 1 ] .
'''


def _route(p, state, target, intent=None, **sv):
    p = copy.deepcopy(p)
    p["lifecycle_state"], p["target_agent"] = state, target
    if intent:
        p["intent_category"] = intent
    p["context_payload"]["state_variables"].update(sv)
    return p


def _log(p, agent, level, msg, trace=None):
    p["feedback_logs"].append({"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                               "reporter_agent": agent, "log_level": level, "message": msg, "stack_trace": trace})
    return p


def _build(files, criteria):
    def f(p):
        p = _route(p, "IN_TEST", "TESTER_AGENT")
        p["context_payload"]["artifacts"] = [{"file_path": k, "content": v, "language": lang}
                                             for k, (v, lang) in files.items()]
        p["acceptance_criteria"] = criteria
        return p
    return f


class _Script:
    def __init__(self, **queues):
        self.q = {k: list(v) for k, v in queues.items()}

    def __call__(self, agent, system_prompt, payload):
        time.sleep(0.02)
        return self.q[agent].pop(0)(payload)


def make_demo_runs(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    quiet = dict(run_root=root, echo=lambda *_: None)
    limiter_files = {"src/rate_limiter.py": (LIMITER, "python"), "tests/test_rate_limiter.py": (TESTS, "python")}
    crit = ["try_consume is atomic under 500 concurrent callers", "tokens never exceed capacity",
            "refill rate is configurable and validated", "constructor rejects non-positive values"]

    # 1. Spec 7.2 path B: one revision cycle, then approved.
    buggy = dict(limiter_files)
    buggy["src/rate_limiter.py"] = (LIMITER.replace("with self._lock:", "if True:"), "python")
    Fabric(_Script(
        ROUTER_AGENT=[lambda p: _route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[_build(buggy, crit), _build(limiter_files, crit)],
        TESTER_AGENT=[
            lambda p: _log(_route(p, "NEEDS_REVISION", "BUILDER_AGENT"), "TESTER_AGENT", "ERROR",
                           "Race in try_consume: token read and decrement are not under the lock; "
                           "500-thread test admitted 103 calls for capacity 100.",
                           "AssertionError: assert 103 == 100"),
            lambda p: _log(_route(p, "APPROVED", "ROUTER_AGENT"), "TESTER_AGENT", "INFO",
                           "All 4 criteria verified; lock now covers refill and consume."),
        ],
    ), **quiet).run("Construct a robust Python rate-limiter module using the Token Bucket algorithm. It must "
                    "support high-concurrency environments, thread-safe token consumption, and configurable "
                    "refill rates. Include complete units tests.")
    time.sleep(1.1)

    # 2. Decomposed request with a hub rejection and a maintenance patch.
    prompts = default_system_prompts()
    patched = prompts["BUILDER_AGENT"].split("RUNTIME CONTRACT")[0].rstrip() + (
        "\n- When the task concerns RDF, emit Turtle with every prefix declared and one shape per target class.")
    nodes = [
        {"node_id": "shapes", "intent_category": "SYSTEM_BUILD", "instruction": "Write SHACL shapes", "depends_on": []},
        {"node_id": "validate", "intent_category": "SYSTEM_TEST", "instruction": "Validate sample data", "depends_on": ["shapes"]},
    ]

    def router(p):
        sv = p["context_payload"]["state_variables"]
        pending = sv.get("pending_nodes", nodes)
        nxt = pending[0]
        s, t = {"SYSTEM_BUILD": ("ROUTED", "BUILDER_AGENT"), "SYSTEM_TEST": ("IN_TEST", "TESTER_AGENT")}[nxt["intent_category"]]
        return _route(p, s, t, nxt["intent_category"], pending_nodes=pending[1:], current_node=nxt)

    def maintain(p):
        p = _route(p, "IN_TEST", "TESTER_AGENT")
        p["context_payload"]["state_variables"]["prompt_patches"] = {"BUILDER_AGENT": patched}
        return _log(p, "MAINTENANCE_AGENT", "INFO", "Added an RDF output rule to the Builder prompt; guardrails intact.")

    Fabric(_Script(
        ROUTER_AGENT=[lambda p: _route(p, "ROUTED", "BUILDER_AGENT", "DECOMPOSITION_NODE"), router, router],
        BUILDER_AGENT=[_build({"shapes/advisory.ttl": (SHACL, "turtle")},
                              ["every AdvisoryCase has exactly one client", "openedOn is an xsd:date"])],
        TESTER_AGENT=[
            lambda p: _log(_route(p, "MAINTENANCE_TUNING", "MAINTENANCE_AGENT"), "TESTER_AGENT", "WARN",
                           "Builder omitted the xsd prefix (instruction drift on RDF output conventions)."),
            lambda p: _route(p, "APPROVED", "ROUTER_AGENT"),
            lambda p: _log(_route(p, "APPROVED", "ROUTER_AGENT"), "TESTER_AGENT", "INFO",
                           "12 sample cases validated; 0 violations."),
        ],
        MAINTENANCE_AGENT=[maintain],
    ), **quiet).run("Build SHACL shapes for the HR Advisory 360 case model and then validate them against the sample cases.")
    time.sleep(1.1)

    # 3. A run that fails: the builder keeps self-approving.
    try:
        Fabric(_Script(
            ROUTER_AGENT=[lambda p: _route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
            BUILDER_AGENT=[lambda p: _route(_build({"svc/lookup.py": ("pass\n", "python")}, [])(p), "APPROVED", "ROUTER_AGENT")] * 3,
        ), max_retries=2, **quiet).run("Implement the SKL alternate-label lookup service.")
    except FabricError:
        pass
    time.sleep(1.1)

    # 4. A run still in progress (Tester is working on it).
    f = Fabric(_Script(
        ROUTER_AGENT=[lambda p: _route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")],
        BUILDER_AGENT=[_build({"publish/visier_export.py": ("# publish/visier_export.py\n", "python")},
                              ["export matches Visier column contract"])],
        TESTER_AGENT=[lambda p: (_ for _ in ()).throw(KeyboardInterrupt())],
    ), **quiet)
    try:
        f.run("Build the outbound Visier publishing job from the semantic knowledge layer.")
    except KeyboardInterrupt:
        pass
    newest = max((d for d in root.iterdir() if d.is_dir()), key=lambda d: d.name)
    tr = newest / "transcript.jsonl"
    old = datetime.now(timezone.utc).replace(microsecond=0)
    lines = []
    for i, line in enumerate(tr.read_text(encoding="utf-8").splitlines()):
        e = json.loads(line)
        e["at"] = (old - timedelta(minutes=22 - i)).isoformat()
        lines.append(json.dumps(e, ensure_ascii=False))
    tr.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root


def make_demo_home(home: Path) -> Path:
    """runs/ with sample history; registry/ with the Virtual Team and a sample Semantic Services catalog."""
    from ..registry import AgentRegistry, CatalogRegistry

    runs = make_demo_runs(home / "runs")
    AgentRegistry(home / "registry")
    cat = CatalogRegistry(home / "registry")
    approved = sorted(d for d in runs.iterdir() if (d / "final_payload.json").exists())
    pv = {"ROUTER_AGENT": 1, "BUILDER_AGENT": 1, "TESTER_AGENT": 1, "MAINTENANCE_AGENT": 1}
    for d in approved:
        (d / "meta.json").write_text(json.dumps({"launched_from": "cli", "purpose": "build",
                                                 "prompt_versions": pv}), encoding="utf-8")
    final = lambda d: json.loads((d / "final_payload.json").read_text(encoding="utf-8"))

    lineage = cat.create({"name": "Lineage & Provenance Service", "code": "LP", "group": "ss-common", "type": "microservice",
                          "description": "Records where every triple came from and which service produced it; used by all stages.",
                          "inputs": "Triples plus producing service and source record id",
                          "outputs": "PROV-O provenance graph entries",
                          "guardrails": "- Append-only: never rewrite provenance"})
    cat.create({"name": "Policy Enforcement Agent", "code": "PE", "group": "ss-common", "type": "agent",
                "description": "Checks every inbound, processing and outbound action against governance policy (PEP) before it commits.",
                "inputs": "Proposed action with its context", "outputs": "Permit or deny with the policy that decided",
                "guardrails": "- Deny when no policy applies\n- Log every decision",
                "system_prompt": "You are the Policy Enforcement Agent. Decide permit or deny for each proposed action using only the governed policies supplied, and cite the policy."})
    shacl = cat.create({"name": "SHACL Validation Service", "code": "SV", "group": "ss-inbound", "type": "microservice",
                        "description": "Validates inbound records against the HR Advisory 360 shapes before they reach the SKL.",
                        "inputs": "RDF graph of one inbound record (Turtle or JSON-LD)",
                        "outputs": "SHACL validation report; conforms true/false",
                        "guardrails": "- Never pass a record whose report has violations\n- Report every violation, not just the first",
                        "owner": "KE Architecture"}, final(approved[1]), approved[1].name, pv)
    cat.create({"name": "Source Connector Service", "code": "SC", "group": "ss-inbound", "type": "microservice",
                "description": "Pulls HR source records from the payroll and benefits systems on a schedule.",
                "inputs": "Source system, change window", "outputs": "Raw records with lineage metadata"})
    cat.create({"name": "Intake Classification Agent", "code": "IC", "group": "ss-inbound", "type": "agent",
                "description": "Classifies each inbound record by domain and routes it to the right mapping.",
                "inputs": "Raw record with lineage", "outputs": "Record tagged with domain, confidence and route",
                "guardrails": "- Below 0.8 confidence, send to human review\n- Never drop a record silently",
                "system_prompt": "You are the Intake Classification Agent. Classify each inbound HR record into exactly one domain of the SKL ontology and explain the evidence in one sentence.",
                "depends_on": [shacl["id"], lineage["id"]]})
    alt = cat.create({"name": "Alternate-Label Lookup Service", "code": "AL", "group": "ss-processing", "type": "microservice",
                      "description": "Resolves any SKOS prefLabel, altLabel or hiddenLabel to its concept URI.",
                      "inputs": "Label text, optional scheme", "outputs": "Concept URI and which label type matched"})
    cat.create({"name": "Semantic Mapping Agent", "code": "SM", "group": "ss-processing", "type": "agent",
                "description": "Maps classified records onto SKL ontology classes and properties.",
                "inputs": "Classified record", "outputs": "RDF triples in the SKL named graph",
                "guardrails": "- Only use terms that exist in the governed vocabularies\n- Every triple carries provenance",
                "system_prompt": "You are the Semantic Mapping Agent. Map each field to a governed SKL term; when no term fits, propose one for review instead of inventing it.",
                "depends_on": [alt["id"]]})
    limiter = cat.create({"name": "Outbound Rate Limiter", "code": "RL", "group": "ss-outbound", "type": "microservice",
                          "status": "deployed",
                          "description": "Thread-safe token bucket guarding calls from outbound services to partner APIs.",
                          "inputs": "Call request", "outputs": "Allow or defer", "owner": "KE Architecture"},
                         final(approved[0]), approved[0].name, pv)
    cat.create({"name": "Visier Publishing Agent", "code": "VP", "group": "ss-outbound", "type": "agent",
                "description": "Publishes SKL metrics to Visier in its column contract on a schedule.",
                "inputs": "SKL metric graph", "outputs": "Visier import file and a publish log",
                "guardrails": "- Never publish a metric without a governed definition",
                "system_prompt": "You are the Visier Publishing Agent. Publish only governed metrics and log every row you skip with the reason.",
                "depends_on": [limiter["id"]]})
    return home


class DemoAgent:
    """Plays all four roles with canned behaviour and pauses, so live monitoring can be seen.

    Builds go through one revision cycle; re-tests go straight to the Tester.
    """

    def __init__(self, delay: float = 1.6) -> None:
        self.delay = delay

    def __call__(self, agent, system_prompt, payload):
        time.sleep(self.delay)
        p = copy.deepcopy(payload)
        if agent == "ROUTER_AGENT":
            if p["lifecycle_state"] == "NEEDS_REVISION":
                return _route(p, "NEEDS_REVISION", "BUILDER_AGENT", "BUG_FIX")
            if p["original_user_prompt"].startswith("Verify"):
                return _route(p, "IN_TEST", "TESTER_AGENT", "SYSTEM_TEST")
            return _route(p, "ROUTED", "BUILDER_AGENT", "SYSTEM_BUILD")
        if agent == "BUILDER_AGENT":
            p = _route(p, "IN_TEST", "TESTER_AGENT")
            arts = {a["file_path"]: a for a in p["context_payload"]["artifacts"]}
            n = sum(1 for l in p["feedback_logs"] if l["reporter_agent"] == "TESTER_AGENT")
            arts["DEMO_OUTPUT.md"] = {"file_path": "DEMO_OUTPUT.md", "language": "markdown", "content": (
                "# Demo output (scripted agent, no API call)\n\n"
                f"Request:\n\n> {p['original_user_prompt'][:600]}\n\nRevision: {n}\n")}
            p["context_payload"]["artifacts"] = list(arts.values())
            p["acceptance_criteria"] = p["acceptance_criteria"] or [
                "output addresses every requirement in the request", "existing artifacts keep passing"]
            return p
        if agent == "TESTER_AGENT":
            revised = any(l["reporter_agent"] == "TESTER_AGENT" and l["log_level"] == "ERROR" for l in p["feedback_logs"])
            if not revised and not p["original_user_prompt"].startswith("Verify"):
                return _log(_route(p, "NEEDS_REVISION", "BUILDER_AGENT"), "TESTER_AGENT", "ERROR",
                            "Demo: first pass misses one acceptance criterion; sending back once.")
            return _log(_route(p, "APPROVED", "ROUTER_AGENT"), "TESTER_AGENT", "INFO",
                        "Demo: all acceptance criteria verified.")
        return _route(p, "IN_TEST", "TESTER_AGENT")


def demo_runner_factory(settings: dict, models: dict):
    return DemoAgent()


if __name__ == "__main__":
    import sys
    out = make_demo_runs(Path(sys.argv[1] if len(sys.argv) > 1 else "demo_runs"))
    print(json.dumps(sorted(p.name for p in out.iterdir())))
