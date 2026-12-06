"""Build the C&DI Solution Architecture 2.0 (SUDA holon edition) as markdown.

New prose for the solution-architecture view, plus tables taken verbatim from the master,
Semantic Architecture v7.1 section 16, so the two documents cannot drift. Run, then sg_format.
"""
import json
import re

MASTER = "/home/claude/hsga/work/v71.md"
OUT = "/home/claude/cdi/cdi20.md"
m = open(MASTER, encoding="utf8").read()
s16 = m[m.index("\n## 16."):m.index("\n## 17.")]


def blk(heading, s=s16):
    """Body of a heading (### or ####) up to the next heading of the same or higher level."""
    i = s.index("\n" + heading + "\n")
    lvl = len(heading.split()[0])
    body = s[i + len(heading) + 2:]
    stop = re.search(r"\n#{2,%d} " % lvl, body)
    return (body[:stop.start()] if stop else body).strip("\n")


def table(heading, s=s16):
    """First pipe table under a heading."""
    b = blk(heading, s)
    lines = b.split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("|"))
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "\n".join(lines[start:end])


def prose_after_table(heading):
    b = blk(heading)
    t = table(heading)
    return b[b.index(t) + len(t):].strip("\n")


def fig(name, cap, h):
    return f"![](/home/claude/cdi/media/{name}.png){{width=\"6in\" height=\"{h}in\"}}\n\n*{cap}*"


envelope = {
    "trace_id": "tr_20261206_0042", "parent_trace_id": "sess_98f1a2", "level": "turn",
    "tenant_id": "client-0413", "subject": "usr_7741", "channel": "compass-web",
    "persona": "core:persona/client-ops-lead", "job": "ins:job/assess-cross-domain-impact",
    "entitlement_scope": ["holon:finance", "holon:logistics"],
    "entitlement_decision_id": "pdp_7f31c9",
    "releases": {"skl_release": "skl-2026.12.1", "ssot_release": "ssot-2026.12.0",
                 "lexicon_releases": ["lex-core-2026.11", "lex-client-0413-3"],
                 "model_id": "answer-model@2026-11", "tolerance_set_version": "tol-2026-12-06"},
    "meaning": {
        "concepts": [
            {"span": "North America fulfillment budget", "iri": "ins:finance/cost-center/CC-410",
             "scope": "client", "match": "skos:altLabel", "score": 0.96},
            {"span": "Chicago to Dallas freight lane", "iri": "ins:logistics/lane/CHI-DAL-09",
             "scope": "core", "match": "skos:prefLabel", "score": 0.91}],
        "ambiguities": [{"field": "target_quarter", "reason": "two quarters mentioned",
                         "candidates": [{"iri": "time:Q4-2026", "definition": "1 Oct to 31 Dec 2026"},
                                        {"iri": "time:Q1-2027", "definition": "1 Jan to 31 Mar 2027"}]}],
        "dr": 0.41},
    "slices": {
        "holon:finance": {"concepts": ["ins:finance/cost-center/CC-410"],
                          "sources": [{"asset": "da:erp-ledger-cc", "version": "v18", "as_of": "2026-12-06T05:30:00Z",
                                       "trust_class": "system-of-record"}],
                          "rule_results": [], "claims": []},
        "holon:logistics": {"concepts": ["ins:logistics/lane/CHI-DAL-09"],
                            "sources": [{"asset": "da:tms-lane-incidents", "version": "v7",
                                         "as_of": "2026-12-06T06:00:00Z", "trust_class": "operational"}],
                            "rule_results": [], "claims": []}},
    "governed_links": [{"iri": "map:cost-center-serves-lane/CC-410-CHI-DAL-09", "relation": "funds",
                        "confidence": "steward-confirmed"}],
    "candidate_links": [],
    "decision": {"decision_context": "None", "consequence_class": "K0"},
    "plan": {"mode": "clarify", "plan": [], "retries_left": {"G-U": 1, "G-D": 1, "G-A1": 1, "G-A2": 1, "G-A3": 2},
             "time_budget_ms": 8000, "fanout_max": 4, "depth_max": 1},
    "gate_results": [
        {"gate": "G-S", "first_pass": True, "verdict": "PASS", "reason": "OK"},
        {"gate": "G-U", "first_pass": True, "verdict": "CLARIFY", "reason": "BLOCKING_AMBIGUITY",
         "score": 0.41, "tolerance_ref": "ssot:tolerance/dr_max@tol-2026-12-06"}],
    "output": {"verdict": "CLARIFY",
               "answer_ref": "ans_20261206_0042",
               "question": "Which quarter do you mean: Q4 2026 (October to December) or Q1 2027 (January to March)?",
               "citations": [], "conflicts": [], "caveats": []},
}
ENV = json.dumps(envelope, indent=2)
REF = open("/home/claude/cdi/suda_reference.py", encoding="utf8").read()

md = f"""# Conversational and Decision Intelligence Solution Architecture

Dec 6, 2026 · \\@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | Conversational and Decision Intelligence (C&DI) Solution Architecture |
| Edition | The SUDA holon edition |
| Version | 2.0 Draft, 6 December 2026 |
| Supersedes | Version 1.0, the draft architecture specification of 6 December 2026 built on the OODA loop |
| Master | Semantic Architecture v7.1, section 16. Where this document and the master differ, the master governs and this document is corrected |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Decisions | Architecture decisions remain with IT. Gate decisions for adoption (F1 to F4) are IT's and are recorded as D49 |
| Status of figures | Thresholds, budgets and dates are proposed starting values until baselined in shadow mode |

Section numbers written as 16.x, 17.x or 12.x refer to Semantic Architecture v7.1. Tables marked "from the master" are copied from it by the build script, so they cannot drift.

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 6 Dec 2026 | Draft architecture specification: OODA mapped to Sense, Understand, Decide and Act; micro-loops; typed domain slices; validation matrix; Python reference |
| 2.0 | 6 Dec 2026 | Rebuilt on the SUDA holon: holon levels and composition, the state envelope, nine gates in a separate breaker, six verdicts, two-axis routing with decision intelligence, budgets per gate, fabric hosting with Cortex and Visier as workers, review loops and MTBH, and the phased adoption roadmap with IT. The Python reference is replaced and tested |

### 1.3 What changed from version 1.0

Version 1.0 had the right shape: one pipeline for every kind of conversation, a semantic layer as the shared contract, and checks at every phase boundary. Version 2.0 keeps that shape and makes it governable.

| Version 1.0 | Version 2.0 | Why |
|------------------------------------|------------------------------------------|--------------------------------------------|
| OODA loop renamed Sense, Understand, Decide, Act | SUDA holon: the same four phases as a unit that nests (turn, session, case, stream) | A decision and a session need the same contract as a turn, and their traces must join |
| `ConversationState` with copies of entities and payloads | State envelope of references and versions | Small at scale; every answer reproducible from the releases it names |
| Runtime `urn:sem:` identifiers | SKL concept IRIs from label resolution | One identifier per concept across domains (section 6) |
| Validation matrix inside the engine, fixed thresholds | AI circuit breaker as a separate service; SSOT tolerances held by reference | The generator does not grade itself or see its tolerances |
| `NextAction` with five values, mostly unused | Six verdicts, ordered by severity, the most severe wins | One vocabulary for every gate and level, including a hold for a person |
| One `max_micro_loops` counter | Retries per gate plus time, fan-out, depth and cost budgets | Early retries no longer starve later gates; termination is guaranteed |
| Complexity only (simple, multi-domain, ambiguous) | Two axes: conversational class C1 to C7 and decision context with consequence K0 to K4 | An easy question can carry a high consequence |
| Cross-domain links taken from adapters | Governed links from the mapping graph only | Ungoverned links cannot carry a claim |
| Caveat appended when a loop is exhausted | Exhaustion escalates to CLARIFY, a degraded answer or FREEZE | No ungrounded release (SU-05 = 0) |

## 2. Executive summary

### 2.1 The problem

People ask the same assistant a quick lookup, a question that needs a follow-up, a question that spans benefits and payroll, and a request that changes something. Built separately, each path gets its own logic, its own checks and its own idea of what a term means, and trust breaks at whichever link is weakest.

### 2.2 The answer: one holon for every question and every decision

The SUDA holon is a single unit of work with four phases, Sense, Understand, Decide and Act. A gate at each phase boundary is checked by the AI circuit breaker, which runs apart from the components that generate answers. Every holon ends in one of six verdicts and writes one trace. The same holon runs a turn, a session, a decision case and a stream of change events; a holon can call child holons, which inherit its identity and may only narrow it.

{fig("c1", "Figure 1. The SUDA holon: four phases, a gate at every boundary, six verdicts.", "3.7")}

### 2.3 Design objectives

| Objective | How the SUDA holon meets it |
|-----------------------|------------------------------------------------------------------------|
| Universal repertoire | One contract for lookups, clarification, multi-domain synthesis, generation, generalization, sessions and decisions (classes C1 to C7, consequence K0 to K4) |
| Semantic grounding | Terms resolve to SKL concept IRIs through governed labels; only governed links join domains |
| Verifiable trust | A separate breaker checks every gate against SSOT tolerances; chain trust is the product of first-pass yields |
| Controlled iteration | Retries per gate and budgets for time, fan-out, depth and cost; delta re-entry re-runs only what failed |
| Human authority | FREEZE holds any consequential action until a named person authorizes it; an agent can never approve |
| Insulation from change | Holons run on the fabric; consumers and vendor tools are callers or workers, so a change of model or channel changes an adapter |
| Adoption on evidence | Cortex Agents keep serving until IT moves a question type at a gate, on measurements from a side-by-side run |

## 3. Conceptual architecture

### 3.1 From OODA to SUDA

The OODA loop (observe, orient, decide, act) describes how one agent keeps pace with a changing situation. A governed conversation needs more: a boundary that someone can check, a result that someone can trust, and a way to stop. SUDA keeps OODA's four phases and adds what an enterprise needs at each one.

| OODA | SUDA phase | What SUDA adds | Gate |
|------------|----------------|----------------------------------------------------------------|-------------|
| Observe | Sense | Identity, tenant and entitlement from the first byte; releases pinned for the whole holon; input screened | G-S |
| Orient | Understand | Terms resolved to SKL concepts; domain slices opened per holon; governed links only; ambiguity named with candidates | G-U |
| Decide | Decide | Routing on two axes; plan, budgets and consequence class written once; rule versions in force on the question date | G-D |
| Act | Act | Retrieve, generalize, draft and release, each gated; actions held at FREEZE until authorized | G-A1 to G-A4 |
| (loop) | Observe at stream level | Delivered outcome measured against the desired outcome; value gaps feed change requests | G-Observe |

### 3.2 Phases

{table("#### Phases")}

### 3.3 Verdicts

{blk("#### Verdict set")}

### 3.4 Holon invariants

{blk("#### Holon invariants")}

### 3.5 Levels and composition

{blk("### 16.4 Holon levels and composition").split(chr(10)+"![](")[0].strip()}

{fig("fig08", "Figure 2. Holon levels: stream, session, case and turn, with the parent and child relationship.", "3.5")}

{blk("#### Composition rules")}

## 4. System architecture

### 4.1 Where the components of version 1.0 now live

The components of version 1.0 survive as handlers and services, but they move: holons run on the Semantic Architecture fabric behind the semantic services facade, and no consumer platform holds governed state.

{fig("c3", "Figure 3. Components of version 1.0 mapped to the SUDA holon on the fabric.", "3.3")}

| Component | Responsibility in version 2.0 | Runs as |
|------------------------------|-----------------------------------------------------------------|----------------------|
| Invocation services | Open and resume sessions, submit turns, invoke decisions, authorize held actions, accept events and evidence | Fabric services behind the facade, over MCP and REST |
| Sense handler | Identity, tenant, persona, entitlement decision, pinned releases, input screening | Stateless worker |
| Understand handler | Label resolution against the derived index; concept IRIs; slices and governed links; named ambiguities | Stateless worker over SKL releases |
| Decide handler | Two-axis routing, mode, plan, budgets, consequence class, rule versions | Stateless worker |
| Act handlers | Retrieve, generalize, draft and release; call child holons and workers | Stateless workers; Cortex and Visier as workers near the data |
| AI circuit breaker | Checks every gate against tolerances held by reference; computes verdicts | Separate service; tolerances in the governance graph |
| State store and recorder | Envelope by reference; PROV-O trace and gate events through a transactional outbox | Fabric store |
| Semantic Knowledge Layer | Concepts, labels, mapping graph, governance graph, SSOT rules and parameters | SKL releases |

### 4.2 Hosting and invocation

{blk("### 16.13 Hosting and invocation").split(chr(10)+"![](")[0].strip()}

{fig("fig11", "Figure 4. Conversational and decision intelligence architecture: callers use the facade, holons run on the fabric, workers run near the data.", "8.1")}

{blk("#### Two roles for a consumer")}

#### Invocation services

{blk("#### Invocation services")}

#### Insulation rules

{blk("#### Insulation rules")}

### 4.3 Execution layer

{blk("#### Execution layer: Cortex and Visier as workers")}

## 5. Execution modes and sequence flows

### 5.1 Modes

Decide picks the mode from the conversational class; the consequence class sets the oversight. Four flows cover the cases version 1.0 described and the ones it did not.

| Flow | Classes | What happens | Typical verdict |
|---------------------|-------------|--------------------------------------------------------------------|-----------------|
| Fast path | C1 with None, or Clear and K0 | One pass: Sense, Understand, Decide, one Act pass, no child holons | PASS |
| Clarify | C2 | G-U finds a blocking ambiguity or a high Dr; one question naming the candidates; partial state kept in the session holon | CLARIFY, then PASS next turn |
| Fan-out and coalesce | C3, often with C5 or C6 | One child holon per slice in parallel; gates per slice; delta re-entry for a failed slice only; precedence rules before conflicts are stated | PASS or COMPLY |
| Decision | Any class with a decision context other than None | Act calls a case holon; options with rule basis, outcome and reversibility; K3 and K4 hold for a person | COMPLY or FREEZE, then a receipt |

### 5.2 A cross-domain turn

Figure 5 follows the example of version 1.0 through the SUDA holon: a question that joins a finance cost center and a logistics lane and names two quarters.

{fig("c2", "Figure 5. Sequence for a cross-domain turn: CLARIFY at G-U, then fan-out with a delta re-entry at G-A1.", "5.4")}

1. **Sense.** The invocation service creates the turn holon inside the caller's session holon with identity, tenant, persona and pinned releases. G-S passes.
2. **Understand.** Label resolution anchors both phrases to SKL concepts and opens the finance and logistics slices; the mapping graph supplies a governed link between them. Two quarters match, so G-U returns CLARIFY with both candidates and their definitions. The session holon keeps the concepts.
3. **Next turn.** The person picks Q4 2026. The carried concepts are re-checked against entitlement and current releases, and G-U passes.
4. **Decide.** The question is C3 with no decision context. The plan fans out to two child holons within a budget of four.
5. **Act.** Each child retrieves its slice. G-A1 finds the logistics source outside its freshness window and returns LOOP for that slice only; finance keeps its result. After re-retrieval, G-A1, G-A2 and G-A3 pass, and G-A4 releases the answer with citations, the verdict and the trace ID.

### 5.3 Scenario coverage

{blk("#### Scenario coverage")}

## 6. State envelope

### 6.1 One envelope at every level

{blk("### 16.5 State envelope")}

### 6.2 From `ConversationState` to the envelope

| Version 1.0 field | Version 2.0 field | Change |
|-------------------------------------|------------------------------------------|-------------------------------------------|
| `turn_id`, `session_id` | `trace_id`, `parent_trace_id`, `level` | Any level, joined by parent trace |
| `ooda_phase`, `loop_depth`, `max_micro_loops` | `gate_results[]`, `retries_left{{gate: n}}`, time and cost budgets | Phase is implied by the last gate; retries per gate |
| `user_context.permissions` (strings) | `tenant_id`, `persona`, `entitlement_scope`, `entitlement_decision_id` | A logged access decision, never a permission list |
| (none) | `skl_release`, `ssot_release`, `lexicon_releases`, `model_id`, `tolerance_set_version` | Reproducibility |
| `semantic_binding` | `concepts[]`, `ambiguities[]` with candidate definitions, `dr` | SKL IRIs; candidates carry definitions to show the person |
| `domain_slices.<domain>` with entities and payloads | `slices.<holon-IRI>` with concept, source, rule-result and claim references | References, not copies; trust class from the Digital Asset |
| `trust_score` from the adapter | Governed trust class of the asset | The adapter cannot raise its own trust |
| `cross_domain_links` | `governed_links[]`, `candidate_links[]` | Only governed links carry claims |
| `coalesced_output` | `verdict`, `answer_ref`, `citations[]`, `conflicts[]`, `caveats[]` | Caveats never stand in for grounding |
| `validation_trace` | `gate_results[]` with tolerance references and first-pass flags | Tolerance values never visible to the agent |
| (none) | Decision group: context, consequence, reversibility, options, authorization record | Decision intelligence |

Addendum A gives the version 1.0 example as an envelope.

## 7. Gates and the validation matrix

### 7.1 The breaker checks every boundary

{blk("### 16.6 Gates and the validation matrix").split(chr(10)+"#### ")[0].strip()}

### 7.2 Gate set

{table("#### Gate set")}

### 7.3 Grounding by mode

{table("#### Grounding by mode")}

### 7.4 Tolerances

{blk("#### Tolerances")}

### 7.5 What became of the thresholds of version 1.0

| Version 1.0 checkpoint and threshold | Gate in version 2.0 | Starting tolerance |
|-------------------------------------------|----------------------|-----------------------------------------|
| Sense: `policy_pass`, `parse_conf >= 0.85` | G-S | Identity, tenant and entitlement are hard; parse confidence is a calibrated starting value |
| Understand: `intent_conf >= 0.80`, `entity_conf >= 0.75` | G-U | Dr within the persona-weighted tolerance; every material term anchored |
| Understand: `completeness_score >= 0.80` | G-U | Every required slice open; at least one anchored concept (no pass on zero domains) |
| Decide: `plan_valid`, `est_cost <= budget` | G-D | Plan feasible within budgets; tools entitled; rule versions in force |
| Act: `source_trust >= 0.75`, `staleness_ok` | G-A1 | Admissible trust class and freshness window per Digital Asset |
| Act: `grounding_score >= 0.85`, `contradictions == 0` | G-A3, G-A4 | Mode-specific grounding; R-14 precedence before conflicts are stated |

The values of version 1.0 become starting values, calibrated against the gold set in shadow mode (D29).

## 8. Routing and decision intelligence

### 8.1 Two axes

{blk("### 16.7 Decide: two-axis routing").split(chr(10)+"#### ")[0].strip()}

#### Axis 1: conversational complexity

{blk("#### Axis 1: conversational complexity")}

#### Axis 2: decision context and consequence

{blk("#### Axis 2: decision context and consequence")}

#### Consequence classes and the verdict ceiling

{blk("#### Consequence classes and the verdict ceiling")}

#### Routing rule

{blk("#### Routing rule")}

### 8.2 The decision holon

{blk("#### Phases in the decision holon")}

#### Authority and the hold

{blk("#### Authority and the hold")}

## 9. Loop governance and budgets

### 9.1 Budgets

{blk("### 16.10 Loop governance and budgets").split(chr(10)+"#### ")[0].strip()}

{blk("#### Budgets")}

### 9.2 Re-entry rules

{blk("#### Re-entry rules")}

### 9.3 Latency at scale

{blk("#### Latency at scale")}

## 10. People, measurement and learning

### 10.1 Three review loops

{blk("#### Three review loops")}

### 10.2 Measures

{blk("### 16.11 Measurement")}

### 10.3 MTBH and the red-team rates

MTBH answers how often the system fails in normal operation; the red-team rates answer what happens when someone tries to make it fail. Both are shown to the trustee, each with its interval and n.

{table("#### MTBH and the red-team rates")}

Red-team traffic is tagged and kept out of MTBH, and a red-team escape counts as a security finding. Section 16.15 gives the sign-off rule that reads the two together.

## 11. Roadmap

### 11.1 Two tracks

The roadmap has two tracks that meet at the 2027 delivery gates. The build track delivers the holon and its measurements under the HR 360 statement of work and the services pilot. The adoption track moves governed question types from Cortex Agents to the fabric one at a time, only where a side-by-side run supports it and only when IT decides.

| Track | What it delivers | Decided by |
|------------------|------------------------------------------------------------------|----------------------------|
| Build | SUDA engine, breaker gates, envelope, invocation services; shadow-mode baseline of first-pass yield per gate; MVP1 proof of capability | Delivery gates M1 to M4 and G1 to G3 |
| Adoption | Serving switch per question type; side-by-side measurement packs; gate decisions F1 to F4 | IT, at each F gate (D49) |

### 11.2 Build track

{blk("### 16.24 Rollout and calendars").split(chr(10)+"![](")[0].strip().replace("Figure 18 overlays them with the proposed phases.", "Figure 18 of the master overlays them with the proposed phases.")}

{blk("### 16.24 Rollout and calendars").split("Week 9 ends on 1 January, inside the v5.0 pause.*")[1].strip()}

### 11.3 Adoption track: replacing piece by piece

{blk("### 16.25 Phased adoption with IT: replacing piece by piece").split(chr(10)+"![](")[0].strip()}

{fig("fig27", "Figure 6. Phased adoption. Each question type keeps its Cortex Agents path until IT moves it at a gate; exploratory analysis stays on Cortex Agents throughout. Dates are proposed.", "3.4")}

#### Principles

{blk("#### Principles")}

#### Step 1: governed metrics only

{blk("#### Step 1: governed metrics only")}

#### Step 2: run both side by side

{blk("#### Step 2: run both side by side")}

#### Step 3: decide at a gate

{blk("#### Step 3: decide at a gate")}

#### Gates and candidate question types

{blk("#### Gates and candidate question types")}

#### Roles

{blk("#### Roles")}

### 11.4 Milestones in one view

| Date (proposed) | Milestone | Track |
|----------------|------------------------------------------------------------------|---------|
| 11 Dec 2026 | M2: keel released | Build |
| 1 Jan 2027 | M3: services live in test; shadow mode reports first-pass yield per gate | Build |
| 22 Jan 2027 | M4: proof of capability, five scripted scenarios and a breaker trip | Build |
| 1 Feb to 5 Mar 2027 | Side-by-side run for governed metrics | Adoption |
| 8 Mar 2027 | G1 and F1: pilot lane; IT decides on governed metrics | Both |
| 3 May 2027 | G2 and F2: analytics lane; IT decides on rules answers | Both |
| 24 May 2027 | G3 and F3: second customer; IT decides on multi-domain and session questions | Both |
| Set by IT at F3 | F4: decisions for K0 to K2 | Adoption |

## 12. Decisions, open items and next steps

### 12.1 Decisions this document depends on

| ID | Decision | Status |
|------|------------------------------------------------------------------|-------------|
| D32 to D45 | SUDA holon contract, envelope, gates, verdicts, routing, budgets and measures (section 16) | Proposed in v7.0 |
| D46 | Cortex as the execution layer under the fabric | Target state only from v7.1, reached through D49 |
| D47 | Vee pattern C′ for governed metrics, C for exploration | Proposed |
| D49 | Phased adoption with IT: one question type at a time, side-by-side evidence, IT decides at F1 to F4 | Proposed to IT |

### 12.2 Open items

| Item | Owner | Needed by |
|------------------------------------------------------------------|----------------------|----------------|
| Confirm the move criteria and the side-by-side window for F1 | IT architecture lead | Before 1 Feb 2027 |
| Query tags that separate native and fabric costs | IT data platform | Before 1 Feb 2027 |
| Gold set labelled by question type, with expected answers | Domain SMEs | Before 1 Feb 2027 |
| Starting tolerances calibrated in shadow mode | Semantic architecture | M3 |
| Aggregation function for R\\_obs (D36) | AI assurance | Before the first sign-off |

### 12.3 Next steps

1. Walk IT through sections 2, 5 and 11 and agree the adoption principles.
2. Stand up the measurement pack for the side-by-side run (latency, first-pass yield, cost per resolved conversation, gold-set agreement).
3. Run shadow mode through M3 and M4 to baseline first-pass yield per gate.
4. Present the F1 pack at 8 March 2027 for IT's decision.

## Addendum A. Envelope example

The version 1.0 example as a SUDA envelope at the moment G-U returns CLARIFY. Identifiers are illustrative. Compared with version 1.0: concepts carry SKL IRIs and their match relation; slices carry references to Digital Assets with versions and governed trust classes instead of copied payloads; the link between cost center and lane is a governed mapping-graph link; and the tolerance appears only as a reference.

```json
{ENV}
```

## Addendum B. Reference implementation

The reference engine below replaces the `OODAConversationalEngine` of version 1.0. It is illustrative: the handlers are toy stand-ins for the fabric services, and the breaker keeps its tolerances private. It runs as written on Python 3.10 or later and checks five scenarios: a fast path (PASS), a blocking ambiguity (CLARIFY), weak grounding repaired by one delta re-entry (LOOP, then PASS), a K3 action without authorization (FREEZE) and a missing tenant (HALT).

```python
{REF.rstrip()}
```

Output of `python3 suda_reference.py`:

```text
simple          verdict=PASS     gates=[G-S PASS, G-U PASS, G-D PASS, G-A1 PASS, G-A2 PASS, G-A3 PASS, G-A4 PASS]
ambiguous       verdict=CLARIFY  gates=[G-S PASS, G-U CLARIFY]
weak_grounding  verdict=PASS     gates=[G-S PASS, G-U PASS, G-D PASS, G-A1 PASS, G-A2 PASS, G-A3 LOOP, G-A3 PASS, G-A4 PASS]
action          verdict=FREEZE   gates=[G-S PASS, G-U PASS, G-D FREEZE]
no_tenant       verdict=HALT     gates=[G-S HALT]
all scenarios behave as specified
```

## Addendum C. Corrections to the version 1.0 code

From the master (section 16.12). Each defect is fixed in Addendum B.

{table("#### Corrections to the C&DI reference code")}
"""
md = re.sub(r"\bFigure (8|9|1[0-9]|2[0-9])\b(?! of the master)", r"Figure \1 of the master", md)
md = md.replace("](media/", "](/home/claude/hsga/work/media/")
open(OUT, "w", encoding="utf8").write(md)
print(len(md.split()), "words")
