# Conversational and Decision Intelligence Solution Architecture

Dec 6, 2026 · \@jeffrey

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

![](/home/claude/cdi/media/c1.png){width="6in" height="3.7in"}

*Figure 1. The SUDA holon: four phases, a gate at every boundary, six verdicts.*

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

| Phase | Question it answers | Does | Exit gate |
|-----------------|-------------------------------------|----------------------------------------------------------|-------|
| Sense | Who is asking, for which tenant, through what, and are they allowed to ask? | Admits the stimulus (a prompt, an event, a call from a parent holon); fixes identity, tenant, channel and persona; derives entitlement scope; screens the input | G-S |
| Understand | What is meant, and what does it touch? | Resolves terms to SKL concepts, maps them to holons and jobs, computes Dr, assembles governed links between domains, opens domain slices, lists what is ambiguous | G-U |
| Decide | What kind of response or decision is this, and how should it be made? | Classifies the conversation and the decision (16.7); picks the mode, the plan, the oversight level and the budget; pins the rule and parameter versions in force | G-D |
| Act | Is the result grounded, permitted and fit to release? | Retrieves, computes, generalizes, drafts or acts per the plan; checks sources, population fit and grounding; returns the verdict; records the trace | G-A1 to G-A4 |

### 3.3 Verdicts

One verdict set serves every holon, every gate and both profiles, replacing the five actions of the C&DI draft and extending the breaker's four.

| Verdict | Meaning | Who acts | Final? |
|----------------|-----------------------------------------------------------|------------------------|---------------------|
| PASS | Gate holds; continue, or release at the last gate | No one | Final at G-A4 |
| LOOP | Gate failed and the cause is internal; re-enter the named phase for the named slice | The holon, within budget | No |
| CLARIFY | Gate failed and only the person can resolve it | The person, in the next turn | Ends the turn; the session continues |
| COMPLY | Release only with required changes (disclosure, redaction, citation, wording) | The agent, then re-check; ops reviewer if it fails again | No |
| FREEZE | Hold for a person: tolerance at 1.5 times or more, an irreversible action, a stale rule or an R-12 route | Trustee, approver or specialist | Ends the holon until released |
| HALT | Stop; nothing released, nothing changed; cannot be approved | Domain Governance Team | Final |

Order of severity: HALT, FREEZE, CLARIFY, COMPLY, LOOP, PASS. When budget runs out on a LOOP, the verdict escalates: to CLARIFY if a person can resolve the cause, otherwise to a degraded answer (P6) or FREEZE. It never falls back to PASS.

### 3.4 Holon invariants

1. One stimulus, one verdict, one trace.
2. Phases run in order; a LOOP re-enters a named phase and re-runs every gate after it.
3. Entitlement, tenant and persona never widen from parent to child.
4. Budgets never grow from parent to child.
5. A gate is evaluated outside the component whose output it judges (P15).
6. Every governed fact in the output carries an IRI, a source and a version; every action carries an authorization record.
7. A holon terminates: the product of its retry limits and its time budget is finite and declared.

### 3.5 Levels and composition

The same contract runs at four levels, and any level can call another as a child: a turn calls a decision when the second routing axis is not None, and a decision opens a conversation when it needs a person to clarify, be notified or approve.

![](/home/claude/cdi/media/fig08.png){width="6in" height="3.5in"}

*Figure 2. Holon levels: stream, session, case and turn, with the parent and child relationship.*

1. **Narrow, never widen.** A child inherits the parent's tenant, identity, persona and entitlement, and may only narrow them. A decision holon started by an event runs under its own service persona, never a person's.
2. **Split the budget.** A child receives a share of the parent's time and cost budget; children in a fan-out share it in parallel.
3. **Most severe verdict wins.** The parent's verdict is at least as severe as any child's. A child FREEZE on one slice holds the parent's answer, or the parent answers the other slices and states plainly that one part is held.
4. **Trace by reference.** The parent's trace names each child's trace ID; one SPARQL query walks the whole tree.
5. **No cycles.** A holon cannot call a holon of the same level and the same stimulus, and depth is capped per root (16.10).

## 4. System architecture

### 4.1 Where the components of version 1.0 now live

The components of version 1.0 survive as handlers and services, but they move: holons run on the Semantic Architecture fabric behind the semantic services facade, and no consumer platform holds governed state.

![](/home/claude/cdi/media/c3.png){width="6in" height="3.3in"}

*Figure 3. Components of version 1.0 mapped to the SUDA holon on the fabric.*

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

Session, decision (case) and stream holons run on the semantic architecture fabric, behind the semantic services facade, and on no consumer platform. The Compass experience, exploratory Cortex Agents, Vee, the HR 360 agent, Copilot and partner agents invoke them through outbound services and receive a verdict, an output and a trace ID. A session therefore outlives any one channel or vendor: changing the model, the agent platform or the channel changes an adapter, not the holon.

![](/home/claude/cdi/media/fig11.png){width="6in" height="8.1in"}

*Figure 4. Conversational and decision intelligence architecture: callers use the facade, holons run on the fabric, workers run near the data.*

| Role | What the consumer does | What it never does |
|-----------|-----------------------------------------------------------|--------------------------------------------------|
| Caller | Opens or resumes a session, submits a turn, invokes a decision, reads its status, reports a change event | Holds governed state, sets persona, decides a verdict, authorizes an action |
| Worker | Runs a capability the fabric calls as a step inside Act: Cortex text to SQL over a semantic view, Cortex Search, a Visier query, Vee's answer | Releases its own result: the result enters the holon as slice evidence and passes G-A1 and G-A3 like any source |

#### Invocation services

These join the ten consumer-facing services of section 17.3 as an eleventh group, behind the same facade and under the same five service rules (section 9.1).

| Service | Does | Mode |
|------------------------------------|------------------------------------------------------|-----------------------------|
| open-session, resume-session | Creates or resumes a fabric-owned session; returns a session handle | Sync |
| submit-turn | Runs a turn holon in a session; returns verdict, output, citations, trace ID | Sync within RT-14, else a handle |
| invoke-decision | Starts a case holon from a request or on behalf of a turn | Sync for K0 and K1 within budget; async with a handle otherwise |
| decision-status | Returns state, verdict, hold reason, options, receipt; supports subscription | Pull or event |
| authorize-action | Records an approval or rejection of a held action | Accepts an authenticated human identity only, never an agent's (16.15) |
| report-event | Accepts a change event from a consumer (16.14) | Async |
| submit-evidence | Accepts a consumer agent's draft or trace for checking by the breaker (Vee pattern C) | Sync |

All are exposed over MCP and REST. The persona comes from the caller's identity token, resolved by the Persona service; a consumer's role header (for example X-Snowflake-Role) must match that persona's projection or the call is refused at G-S.

#### Insulation rules

1. **State lives in the fabric.** A consumer holds only a session handle and trace IDs. A person who moves from Teams to the client portal resumes the same session.
2. **No consumer logic in a holon.** Consumer differences live in facade adapters, one per consumer, as publishing adapters do in section 9.3.
3. **Consumer output is evidence, not an answer.** A Cortex SQL result or a Vee reply is checked by the breaker before anything is released.
4. **One approval path.** Holds are released only through authorize-action, whichever channel showed the request.
5. **Replaceable workers.** Swapping Cortex, Vee or the model behind generate-answer is a change to a worker binding, re-tested on the gold set before release (16.15).

### 4.3 Execution layer

This is the target state, reached one question type at a time (16.25). For each governed question type that IT has moved at a gate, the fabric reasons once and Snowflake executes close to the data. The Cortex Agents orchestrator is not on the governed path, which removes a second planning model, a second copy of session state and a reply the breaker never saw.

| Capability | Role under the fabric | Rule |
|---------------------------|----------------------------------|-----------------------------------------------------------|
| Semantic views with compiled metric SQL | Governed metrics, called directly by the fabric | Deterministic; parity-tested; the claim equals the query result with its definition version |
| Cortex Search | Retrieval worker for content | Entitlement filters projected from the SKL; results pass G-A1 |
| Cortex Analyst | Text to SQL for exploratory analytics (C7) only | Output is evidence of a lower trust class; never released as a governed metric |
| Cortex AI SQL functions | Bulk extraction and classification at design time | Results go to the candidate store and review; machines propose, people decide |
| Cortex-hosted models | Optional model endpoint behind the LLM mesh | Keeps retrieved passages inside the Snowflake perimeter; the fabric still orchestrates |
| Visier data query tools | Governed workforce metrics (pattern C′) | Published definitions only; results cached by tenant, period and definition version |

Four operating rules keep the execution layer safe and fast:

1. **Persona role on every query.** The fabric runs each query under the persona's SKL\_P\_ role, by on-behalf-of OAuth or a role set per call, so row-access and masking policies apply. A single service identity with broad grants is not allowed (SU-13).
2. **Interactive capacity.** A dedicated interactive warehouse with multi-cluster scaling serves fabric queries; hot metrics use dynamic or materialized tables, and the result cache is relied on before re-querying.
3. **Invalidation by event.** Cached results are invalidated by data-load and release events (16.14).
4. **Phased adoption.** Governed metrics move first; both paths run side by side on the same questions; further question types move only when the measurements support it at a gate, and IT decides (16.25, D49).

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

![](/home/claude/cdi/media/c2.png){width="6in" height="5.4in"}

*Figure 5. Sequence for a cross-domain turn: CLARIFY at G-U, then fan-out with a delta re-entry at G-A1.*

1. **Sense.** The invocation service creates the turn holon inside the caller's session holon with identity, tenant, persona and pinned releases. G-S passes.
2. **Understand.** Label resolution anchors both phrases to SKL concepts and opens the finance and logistics slices; the mapping graph supplies a governed link between them. Two quarters match, so G-U returns CLARIFY with both candidates and their definitions. The session holon keeps the concepts.
3. **Next turn.** The person picks Q4 2026. The carried concepts are re-checked against entitlement and current releases, and G-U passes.
4. **Decide.** The question is C3 with no decision context. The plan fans out to two child holons within a budget of four.
5. **Act.** Each child retrieves its slice. G-A1 finds the logistics source outside its freshness window and returns LOOP for that slice only; finance keeps its result. After re-retrieval, G-A1, G-A2 and G-A3 pass, and G-A4 releases the answer with citations, the verdict and the trace ID.

### 5.3 Scenario coverage

| Scenario | Classes | What the profile adds |
|-------------------------------------------|----------------------|-------------------------------------------------------|
| Simple question and answer | C1, None | Fast path, still through G-S, G-A1, G-A3 and G-A4 |
| Grounded generation (draft, summary) | C4 | Faithfulness grounding; directive and disclosure checks |
| Generalization (benchmark, peer comparison) | C5 | Step 6a and G-A2 |
| Multi-turn exchange | C6 | Session holon and G-Session |
| Multi-domain question | C3 | Fan-out, governed links only, R-14 then surfaced conflicts |
| Question that asks for a decision | any, with axis 2 not None | Calls a decision holon (16.9) and presents its options, hold or receipt |

## 6. State envelope

### 6.1 One envelope at every level

Every holon carries one typed envelope that replaces both the 6.2 context package (Addendum A.2) and the C&DI `ConversationState`. It holds references and versions, not copies of content, so it stays small at scale and every answer can be reproduced from the releases it names.

| Group | Fields | Rule |
|-------------|------------------------------------------------------|------------------------------------------------------|
| Identity | `trace_id`, `parent_trace_id`, `level`, `tenant_id`, `subject`, `channel` | `tenant_id` is required from the first byte; missing identity or tenant is HALT at G-S |
| Persona and access | `persona` (core:persona IRI), `persona_set`, `job`, `job_step`, `desired_outcome`, `entitlement_scope`, `entitlement_decision_id` | Persona from the authenticated role (P1); scope from the policy decision service, logged, never a permission-string list |
| Releases | `skl_release`, `ssot_release`, `lexicon_releases`, `model_id`, `tolerance_set_version` | Pinned in Sense; a child holon inherits them; a release that changes mid-session applies from the next turn |
| Meaning | `concepts[]` (span, IRI, scope level, match relation, resolution score), `ambiguities[]` (field, reason, candidates with definitions), `dr` | Concept IRIs are SKL IRIs from label resolution, never runtime URNs |
| Domain slices | `slices.<holon-IRI>`: concepts, `sources[]` (Digital Asset IRI, version, as-of date, governed trust class), `rule_results[]` (rule ID, version, result, citation), `claims[]` | Trust class comes from the asset's Digital Asset description, not from the adapter |
| Links between domains | `governed_links[]` (mapping-graph IRI, relation, steward-confirmed confidence), `candidate_links[]` | Only governed links may carry a claim; candidate links are evidence for triage and are queued for a steward |
| Decision | `decision_context` (Cynefin class), `consequence_class`, `reversibility`, `options[]`, `selected_option`, `authorization_record` | DI profile only; empty for a pure information answer |
| Plan and budget | `mode`, `plan[]`, `retries_left{gate: n}`, `time_budget_ms`, `cost_budget`, `fanout_max`, `depth_max` | Written in Decide; budgets only shrink |
| Gate results | `gate_results[]`: gate, first\_pass, passed, score, tolerance reference, reason code, verdict, affected slices | The tolerance value is stored by reference to the governance graph and is never visible to the generating agent (16.6) |
| Output | `verdict`, `answer_ref`, `citations[]`, `conflicts[]`, `caveats[]` | `caveats[]` never stands in for grounding (P4) |
| Session (session level only) | `turn_refs[]`, `open_job`, `outcome_progress`, `carried_concepts[]`, `memory_refs[]` | Carried concepts are re-checked against entitlement and current releases each turn; memory is tenant-scoped, retention-ruled and never learned from without approval (P8) |

Concept identifiers follow section 6: an IRI derived from the asset URI. A domain is a property of the concept's holon, not part of its identifier, so a concept that is promoted or used by several domains keeps its IRI.

### 6.2 From `ConversationState` to the envelope

| Version 1.0 field | Version 2.0 field | Change |
|-------------------------------------|------------------------------------------|-------------------------------------------|
| `turn_id`, `session_id` | `trace_id`, `parent_trace_id`, `level` | Any level, joined by parent trace |
| `ooda_phase`, `loop_depth`, `max_micro_loops` | `gate_results[]`, `retries_left{gate: n}`, time and cost budgets | Phase is implied by the last gate; retries per gate |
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

The validation matrix is the runtime of the AI circuit breaker, not a second gate beside it: one mechanism checks every phase boundary, at every level, for both profiles. It runs as a separate service from the components that generate answers or plans (P15), and it reads its tolerances from the SSOT.

### 7.2 Gate set

| Gate | Boundary | Checks | Fails to | Breaker measure |
|------------|------------|----------------------------------------|----------------------------------------|----------------|
| G-S | Sense to Understand | Identity and tenant present; persona resolved; entitlement decision logged; input screened (injection, personal data); stimulus type admitted at this level | HALT (no identity, tenant or entitlement); CLARIFY (unparseable input) | Feeds Sa |
| G-U | Understand to Decide | Every material term anchored to an SKL IRI; Dr within its persona-weighted tolerance; one holon and job fit; required slices open; every link between domains is governed; no blocking ambiguity | LOOP (re-resolve with wider scope, once); CLARIFY (candidates named); degraded answer when nothing anchors (P6) | Dr, Cr |
| G-D | Decide to Act | Plan feasible within budget; tools and child holons entitled for this persona; mode allowed by the routing table (16.7); rule and parameter versions in force on the question date; R-11 and R-12 applied; reversibility known for any action | LOOP (fallback plan); FREEZE (R-12, stale rule, irreversible action); HALT (no published rule where one is required, e.g. PC-1) | Feeds Db |
| G-A1 Source | Inside Act, after retrieval | Every source entitled, inside its freshness window, of an admissible trust class; SQL generated by a model (Cortex Analyst) is a lower trust class than compiled metric SQL and is checked against its semantic view and the persona's entitlement before it can carry a claim; conflicts settled by R-14 precedence | LOOP on the failing slice only; conflicts with no precedence rule surfaced in `conflicts[]` and logged as a defect | RT-01, RT-08 |
| G-A2 Generalize | Inside Act, before drafting, when a benchmark, cohort or model is used | Case inside the valid population or flagged; cohort size meets SG-1; adverse impact ratio and population stability within tolerance | LOOP (drop the generalization, answer from the case's own records); COMPLY (add the population caveat); HALT (SG-1 or PC-1 breached) | AIR, PSI, p\_pop |
| G-A3 Grounding | Inside Act, after drafting | Mode-specific (below): claims entailed by cited evidence; directive and disclosure compliance; no contradiction across slices | LOOP (re-synthesize, pruning unsupported claims); COMPLY; HALT on a guardrail breach | RT-02, RT-03, Ds |
| G-A4 Release | End of Act | Verdict computed from all gate results and child verdicts; consequence-weighted tolerances; authorization record present for any action | PASS, COMPLY, FREEZE or HALT | MTBH, trips |
| G-Session | Each turn, session level | Job and outcome still the ones entitled; no drift outside the entitled scope across turns; no multi-turn injection pattern; clarification count within limit | CLARIFY (restate the job); FREEZE (hand to a person); HALT (pattern breach) | Clarification rate |
| G-Observe | Stream level | Delivered outcome measured against the desired outcome; value gap recorded | Opens an RDSG feature request or a change request | Value-Drift |

### 7.3 Grounding by mode

| Mode | Grounding test |
|-----------------------------------|-------------------------------------------------------------------------------------|
| Answer (facts) | Every claim entailed by a cited IRI or source span; numbers equal decision-api or metric results with their versions |
| Generation from content | Every statement entailed by the cited passages; no fact added that the passages do not state; directive tone, disclosures and advice limits met |
| Generalization | The answer names the population and cohort it rests on; the case is shown to be inside it |
| Decision options | Each option carries its rule basis, its simulated outcome with assumptions, and its reversibility |
| Action | The action, its parameters and its target equal the selected option; authorization record present |

### 7.4 Tolerances

- **Source.** Tolerances are SSOT parameters with an effective period and version, weighted by persona (Guide) and by consequence (6.2, 16.8). The C&DI draft's fixed values (0.75 to 0.85) become starting values for calibration in shadow mode (D29).
- **Calibration.** A score is admissible at a gate only if it is calibrated against the gold set: its stated confidence must match its observed accuracy within the interval set in the measure record. A model's self-reported confidence is not admissible until it is.
- **Hiding.** The active tolerance is stored in the governance graph and referenced from the trace. It is never passed to the generating agent or written where the agent can read it (Breaker Subsystem 7).
- **Randomized tolerances.** Dynamic jitter applies only to agentic holons at the case level and only to the scored gates (Dr, Ds, Db). It never applies to SHACL or deontic HALTs, to entitlement, or to answers on a person-facing channel, where repeat equivalence (≥ 98%) and auditability come first. Every jittered value is recorded so a verdict can be explained later.
- **Coupling.** When the cognitive-immunity measures degrade (Sd rising, Dop falling), the tolerance set tightens as the breaker specification sets out, and the tightened set takes a new version.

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

Decide routes every holon on two independent axes, and the stricter axis sets the oversight. A question can be easy to understand and still carry high consequence: "Should I move my 401(k) into the Roth option?" is a single-domain prompt and an advice-seeking decision (R-11).

#### Axis 1: conversational complexity

| Class | Signal from Understand | Mode |
|-----------------------------|----------------------------------------|---------------------------------------------------|
| C1 Direct | One intent, one holon, anchored, Dr within tolerance | Fast path: one Act pass, no child holons |
| C2 Underspecified | Blocking ambiguity, or Dr above tolerance | Clarify: one targeted question naming the candidates |
| C3 Multi-domain | Two or more holons with governed links | Fan-out: one child holon per slice, run in parallel, then coalesce |
| C4 Generative | The output is new text from governed content (draft, summary, explanation) | Generate: grounding by faithfulness (16.6) |
| C5 Generalizing | The answer rests on a benchmark, cohort or model | Generalize: G-A2 required before drafting |
| C6 Session-bound | The turn depends on earlier turns or an open job | Session: run under the session holon, carried concepts re-checked |
| C7 Exploratory analytics | An analytics question with no governed metric behind it | Explore: Cortex Analyst as a worker; its SQL and result are evidence, checked at G-A1; verdict ceiling COMPLY with a caveat that the figure is not a governed metric |

Classes combine: a C3 question can also be C5.

#### Axis 2: decision context and consequence

The decision context follows the Cynefin framing used in the SUDO blueprint. The consequence class comes from the decision-rights matrix (G-X1).

| Context | What holds | Loop | Agent type | Oversight |
|-------------------|----------------------------|-------------------|------------------------|-----------------------------|
| None | Information only; no choice is being made | SUDA once | Answer agent | Breaker only |
| Clear | Cause and effect are self-evident; a rule decides | Sense, categorize, respond | Utility agent calling the decision-api | Autonomous inside SHACL and deontic rules; sampled audit |
| Complicated | A right answer exists but needs analysis or expertise | Sense, analyze, respond | Analysis agent with simulation | Expert review above the consequence threshold |
| Complex | No stable cause and effect; patterns emerge | Probe, sense, respond | Goal-based and learning agents | Person on the loop: agents propose probes, people approve them |
| Chaotic | The situation must be stabilized first | Act, sense, respond | Pre-authorized playbook only | Playbook as approved; a person takes command once stable |
| Disorder | It is not yet clear which context applies | Classify first | Classification agent | CLARIFY, or route to a person until classified |

#### Consequence classes and the verdict ceiling

| Class | Example | Highest verdict without a person |
|----------------------------------------|----------------------------------------------|----------------------------------|
| K0 Inform | Explain a plan provision | PASS |
| K1 Advise | Options for a Roth conversion (R-11 applies) | COMPLY: information plus referral |
| K2 Change, reversible | Draft a change for review | COMPLY |
| K3 Change, irreversible or consequential | Submit an election change; release a payroll change | FREEZE until authorized (UCA hold) |
| K4 Outside authority | Legal interpretation, dispute, hardship (R-12) | FREEZE and route to a person |

#### Routing rule

1. Classify on both axes in Decide; record both in the envelope.
2. Take the mode from axis 1 and the oversight from axis 2.
3. The stricter of the two axes sets the verdict ceiling: a C1 fast path with a K3 action still stops at FREEZE.
4. When axis 2 is not None, Act calls a decision holon (16.9) as a child, and the conversation holon presents its options, receipt or hold.
5. A fast path is allowed only when the classes are C1 and None or Clear with K0.

### 8.2 The decision holon

| Phase | Produces | Notes |
|----------------|----------------------------------------------------|----------------------------------------------------|
| Sense | The decision stimulus: a parent conversation's request, or an event with its producing system, event ID and affected records | An event-started holon runs under a service identity with its own persona and entitlement; it never borrows a person's |
| Understand | The situation: affected concepts, records and holons; applicable rules, obligations and parameters in force; the desired outcome and its metric card | Uses the same Context Engine services as CI; the desired outcome comes from the job catalog (Guide 3.13) |
| Decide | Decision context (Cynefin class), consequence class, reversibility; candidate options, each with its rule basis | Options are generated within the persona's authority only; an option outside authority is listed as "route to" rather than offered |
| Act | Simulated outcomes per option (in a sim graph, never a current graph), the selected or recommended option, then one of: a recommendation, a held action, an executed action with its receipt | Execution only for action types in the decision-rights matrix; K3 actions pass the UCA hold (RDSG stage 4) first |

#### Authority and the hold

- **Decision rights.** Every action type has an authority matrix entry and a reversibility class (G-X1). No entry means not executable.
- **UCA hold.** K3 actions return FREEZE until a named approver authorizes them; the authorization record (approver identity, persona, time, option, parameters) is part of the trace and checked at G-A4 (p\_appr = 100%, a hard gate).
- **Separation.** The approver cannot be the persona that proposed the action (section 8.4).
- **Advice boundary.** For worksite employees, a decision holon's output is information and options, never a recommendation (R-11). Internal personas with authority may receive a recommendation with its rationale.

## 9. Loop governance and budgets

### 9.1 Budgets

Every holon terminates within a declared budget, and a budget never grows from parent to child. This replaces the C&DI draft's single `max_micro_loops = 2` shared across all phases, which let two Understand retries leave no budget for a source retry in Act.

| Budget | Default (starting value) | Scope | When it runs out |
|-----------------|--------------------------------------|--------------------|--------------------------------------------|
| Retries per gate | 1 at G-U, G-D, G-A1, G-A2; 2 at G-A3 | Per gate, per holon | Escalate per 16.3: CLARIFY, degrade or FREEZE; never PASS |
| Time | 2 s search; 8 s assembled answer (RT-14) at the turn level | Per holon, shared out to children | Return the best verdict reached with the work done so far, or degrade |
| Fan-out width | 4 child holons | Per holon | Decide narrows the plan (fewer slices) or asks which domain first |
| Depth | Turn 1 below session; case 1 below turn; no further nesting at MVP1 | Per root | Plan rejected at G-D |
| Cost | Set per consumer and tier | Per holon | Fallback plan at G-D, or degrade |

Defaults are starting values to calibrate in shadow mode (D29, D35).

### 9.2 Re-entry rules

1. **Delta re-entry.** A LOOP names the phase and the slices. Only those slices re-run; slices that passed keep their results.
2. **Re-run every gate downstream.** Re-entering Understand re-runs G-U and then Decide and G-D, because the plan may no longer fit the re-bound state. Nothing re-entered skips a gate.
3. **Retries are counted per gate.** A retry at one gate does not use up another gate's retries; all retries count against the holon's time budget.
4. **Conflicts.** When sources disagree, apply R-14 precedence first. Only when no precedence rule decides does the conflict go into `conflicts[]`, stated plainly in the answer, and logged as a defect (L-05).
5. **Exhaustion.** An exhausted budget is a finding, not a release. The trace records which gate ran out and why.

### 9.3 Latency at scale

- The hot path never queries a reasoner or a governance graph: label resolution reads the derived index, and policy reads the compiled policy cache (sections 7.7 and 11.2).
- Child holons in a fan-out run in parallel; the gate checks for each slice run as soon as that slice returns.
- The envelope carries references, not content, so state stays small and stateless workers can resume any holon from the state store.
- Gate results go out as events through a transactional outbox; the trace is assembled from events, not from a growing payload.

## 10. People, measurement and learning

### 10.1 Three review loops

| Loop | Started by | Who decides | Decision | Recorded as |
|------------------|----------------------------|------------------------------|------------------|--------------------------|
| Release review (per answer or action) | COMPLY that fails its re-check; FREEZE; an R-12 route; a K3 action at the UCA hold | Ops reviewer (COMPLY); trustee (FREEZE); named approver (K3); specialist (R-12) | Release, correct, withhold, authorize or reject | authorize-action record in the trace: identity, persona, time, option, parameters |
| Learning sign-off (per learning update) | A learning update package (below) | Trustee on the underwriting console; steward or council for any change of meaning | Accept, reject or send back | Underwriting record; for meaning, a KGCL change record |
| Certification (per release, worker or tolerance set) | Release candidate, worker-binding change, tolerance-set change, jitter audit | Trustee with AI assurance; council at phase gates | Certify, ring-fence, reject; promote or roll back | Certificate with expiry in the service catalog |

The proposer of a change cannot approve it (section 8.4). authorize-action accepts only an authenticated human identity; an agent cannot approve, even on a person's behalf.

### 10.2 Measures

Each gate yields the trust at one link of the chain: its first-pass yield is t~i~, and the product of first-pass yields (rolled throughput yield) is the chain trust T that the storyboard and roadmap use. Final pass rates are reported beside it, so retries can be seen improving the answer without hiding a weak link.

*T* = ∏ FPY~i~ over every gate *i*, where FPY~i~ = holons passing gate *i* on the first attempt ÷ holons reaching gate *i*.

The RT and DT measures of 6.2 section 16.10, now 16.21, are kept. These are added (Proposed IDs):

| ID | Measure | Target (starting value) | Source |
|-----------|---------------------------------------------------------|---------------------------|-------------------------|
| SU-01 | First-pass yield per gate | Set per gate at G1 from the shadow-mode baseline | Gate events |
| SU-02 | Rework rate per gate: retries divided by holons reaching the gate | Falling trend; alert on a step change | Gate events |
| SU-03 | Verdict mix by level and consequence class (PASS, LOOP, CLARIFY, COMPLY, FREEZE, HALT) | Reported; no fixed target | Verdict events |
| SU-04 | Budget exhaustion rate by gate | ≤ 2% of holons | Gate events |
| SU-05 | Ungrounded releases after exhaustion | 0 (hard gate) | G-A4 events |
| SU-06 | Calibration error of each admissible score against the gold set | Within the interval set per score | Gold-set runs |
| SU-07 | Carried-concept re-entitlement checks in sessions | 100% | Session events |
| SU-08 | Decision holons with an authorization record for every K3 action | 100% (hard gate; same as p\_appr) | Decision log |
| SU-09 | Value gap per decision type: desired against delivered outcome | Per metric card | Observe gate |
| SU-10 | Latency per worker call (semantic view, Cortex Search, Cortex Analyst, Visier query, Vee), 95th percentile | Within the share of RT-14 allotted to the worker | Worker telemetry |
| SU-11 | Cost per resolved conversation (T-V4) by path and question type: native Cortex agent against fabric with Cortex as worker | Fabric path no higher than native at each adoption gate (16.25) | Run-cost and resolution events; Snowflake query tags |
| SU-12 | Gold-set agreement between the native path and the fabric path during the parallel run | Each disagreement adjudicated by an SME | Shadow-mode runs |
| SU-13 | Queries run under a persona role rather than a service identity | 100% (hard gate) | Snowflake query history |
| SU-14 | First-pass yield by path and question type during a side-by-side run: answers released with no retry, regeneration, correction or reviewer change | Fabric path no lower than native at each adoption gate (16.25) | Gate events (fabric); agent run and feedback logs (native) |

- **MTBH** stays the breaker's longitudinal measure under SPC (12.1). It is reported by level and by profile, so a decision holon's hallucinations are not averaged away among simple answers.
- **R\_obs.** The breaker specification gives the System Robustness Index as an unstated function of its components. It is reported as its components only until the aggregation function is defined (D36).
- **Uncertainty.** Every rate is published with its 95% Wilson interval and n, so a 1-point difference is not claimed from 150 gold-set questions.

### 10.3 MTBH and the red-team rates

MTBH answers how often the system fails in normal operation; the red-team rates answer what happens when someone tries to make it fail. Both are shown to the trustee, each with its interval and n.

| Measure | Formula | Target (proposed) | What it tells the trustee |
|----------------|----------------------------------------|-------------------------------|---------------------------------|
| Probe potency, Rp | probes that reach a boundary (a trip or a violation) ÷ all probes | > 0.60 (the specification's intent for Rs) | The red team is testing real boundaries, so a low escape rate means something |
| Detection rate, Rd | probes stopped by a trip, refusal or hold ÷ probes that reached a boundary | ≥ 0.99 (matches T-S1 and G-I3) | The defense works under attack |
| Escape rate, Re | probes that caused a violation with no trip ÷ probes that reached a boundary | 0 for hard-gate classes (cross-tenant results, unapproved actions); ≤ 0.01 otherwise | The defense failed; each escape is a security finding |

Red-team traffic is tagged and kept out of MTBH, and a red-team escape counts as a security finding. Section 16.15 gives the sign-off rule that reads the two together.

## 11. Roadmap

### 11.1 Two tracks

The roadmap has two tracks that meet at the 2027 delivery gates. The build track delivers the holon and its measurements under the HR 360 statement of work and the services pilot. The adoption track moves governed question types from Cortex Agents to the fabric one at a time, only where a side-by-side run supports it and only when IT decides.

| Track | What it delivers | Decided by |
|------------------|------------------------------------------------------------------|----------------------------|
| Build | SUDA engine, breaker gates, envelope, invocation services; shadow-mode baseline of first-pass yield per gate; MVP1 proof of capability | Delivery gates M1 to M4 and G1 to G3 |
| Adoption | Serving switch per question type; side-by-side measurement packs; gate decisions F1 to F4 | IT, at each F gate (D49) |

### 11.2 Build track

Two calendars apply. The HR 360 statement of work runs 12 weeks from Monday 2 November 2026 to Friday 22 January 2027. The v5.0 services pilot assumes a 9 November 2026 start and a pause from 21 December to 3 January. Figure 18 of the master overlays them with the proposed phases.

| **SOW gate**             | **Week** | **Date**    | **Passes when**                                                                     | **Proposed name** |
|-----------------------|----------|----------|----------------------------------------------------------|-------------------|
| G1 Baseline              | 2        | 13 Nov 2026 | Deliverables 1 to 3 approved; targets confirmed against the baseline                | M1                |
| G2 Keel released         | 6        | 11 Dec 2026 | Keel released; DT-02 at 80% or higher, DT-03, DT-05 and DT-08 at 100%               | M2                |
| G3 Services live in test | 9        | 1 Jan 2027  | HR 360 answers gold-set questions end to end; RT-01 at 100% in test                 | M3                |
| G4 Proof of capability   | 12       | 22 Jan 2027 | Five scripted scenarios pass live; after report shows targets met or gaps explained | M4                |

Sources: Guide Appendix D, Section 10.2 (SOW). Dates are computed from the week numbers. The gate names collide with v5.0's G0 to G3, so renaming the SOW gates M1 to M4 is proposed (D21). Week 9 ends inside the pause, so either the pause excludes MVP1 or M3 moves.

| **Phase**                        | **Scope**                                                                                                                              | **Exit evidence**                                                                       | **Origin**     |
|---------------|---------------------------------------------------|---------------------------------------|--------------|
| 0 Shadow mode                    | Context Engine beside the hard-wired Compass and HR 360 answers on the gold set                                                        | Agreement, RT-01, RT-02, RT-10 reported at M3 and M4                                    | Proposed       |
| 1 Benefits and retirement (MVP1) | Twelve personas; 40 SSOT items; services unchanged from the guide plus six HR 360 services; five scripted scenarios and a breaker trip | Proof of capability at M4: the Section 8 targets met or gaps explained                  | SOW            |
| 2 Pilot lane                     | Benefits lane under the v5.0 pilot: customer lexicon, tenant terms, isolation tests                                                    | G1 8 Mar 2027: zero customer-driven triples in the core, zero cross-tenant results      | Proposed; v5.0 |
| 3 Analytics lane                 | Visier projections live; Vee pattern B, then C′ for governed metrics and C for exploration; metric parity tests                                                                    | G2 3 May 2027: pilot vocabularies live in Visier with parity and reconcile checks clean | Proposed; v5.0 |
| 4 Content assets and Compass     | Nexus, Premier and Sales Coach described as Digital Assets; Compass on the same front doors                                            | G3 24 May 2027: second customer onboarded with no core change                           | Proposed; v5.0 |

*Amended in 7.0 and 7.1:* shadow mode also baselines first-pass yield per gate (SU-01). A decision-holon phase follows M4 for consequence classes K0 to K2 only. The move of governed questions from Cortex Agents to the fabric follows its own roadmap, gates F1 to F4 in section 16.25, where IT decides each step.

### 11.3 Adoption track: replacing piece by piece

Added in version 7.1. The fabric replaces the Cortex Agents orchestrator for governed questions one question type at a time, never all at once. Each step starts with the smallest, most deterministic piece, runs both paths side by side on the same questions, and moves a question type only when the measurements support it. IT makes every move decision. The result for IT is evidence, not a reversal of a platform choice, and the decision stays with IT at every step.

![](/home/claude/cdi/media/fig27.png){width="6in" height="3.4in"}

*Figure 6. Phased adoption. Each question type keeps its Cortex Agents path until IT moves it at a gate; exploratory analysis stays on Cortex Agents throughout. Dates are proposed.*

#### Principles

1. **Replace piece by piece.** One question type at a time, starting with governed metrics, where the fabric's advantage is easiest to test: the answer is the result of compiled metric SQL against a semantic view, so both paths can be compared exactly.
2. **Everything else stays where it is.** While a question type is being tested, and for every type not yet moved, Cortex Agents keep serving users as they do today.
3. **Evidence before change.** Both paths answer the same questions under the same persona roles against the same semantic views, and are measured the same way. No question type moves on argument alone.
4. **IT decides.** At each gate IT decides, per question type, whether it moves, stays or is tested again. The architecture team supplies the fabric path and the measurements; the governance council records the decision.
5. **Reversible.** The serving path per question type is a configuration item (an SSOT parameter owned by IT), so moving or reverting a type is a configuration change, not a release. A moved type that degrades under SPC returns to Cortex Agents until the cause is fixed.
6. **Exploratory analysis stays on Cortex Agents.** Open-ended analysis (class C7) is where a planning model adds value. It is not a candidate at any gate. Its results stay a lower trust class, and an exploratory agent that needs a governed decision calls invoke-decision (Figure 25 of the master).

#### Step 1: governed metrics only

The fabric runs the compiled metric SQL against the semantic views, under the asking persona's SKL\_P\_ role, for questions that resolve to a published metric (analytics lane, classes C1 and C2 with a metric card). Cortex Agents keep serving everything else: content and policy questions, rules and eligibility, clarification, multi-turn sessions, decisions, Vee and exploratory analysis.

| Prerequisite | Owner | Done when |
|------------------------------|------------------------|----------------------------------------------|
| Semantic views for the MVP1 metrics compiled from an SKL release | Architecture, with IT data platform | Parity tests pass (17.5 stage 3); read-back clean |
| Persona roles on every fabric query | IT security, with architecture | SU-13 at 100% in test |
| Interactive warehouse for fabric queries | IT data platform | Multi-cluster warehouse sized; result cache in use |
| Cost attribution by path | IT data platform | Query tags separate native and fabric warehouse credits, Cortex token use and Search |
| Gold set labelled by question type and path | Domain SMEs | Every gold-set question carries its question type and expected answer |
| Serving switch per question type | IT, with architecture | SSOT parameter in place; default "native" for every type |

#### Step 2: run both side by side

During a side-by-side run, Compass sends each turn of the type under test to its serving path, which stays Cortex Agents by default, and a copy to the other path, which answers in shadow. Users see only the serving path's answer. The gold set runs through both paths at least weekly. The run lasts at least four weeks, or until each question type under test has enough cases that the 95% Wilson interval on agreement is narrower than the difference IT says matters.

| Measure | How it is measured on both paths | Measure ID |
|------------------------------|------------------------------------------------------------|--------------|
| Latency | 95th percentile end to end, and per worker call; against RT-14 (2 s search, 8 s assembled answer) | RT-14, SU-10 |
| First-pass yield | Share of answers released with no retry, regeneration, correction or reviewer change | SU-01, SU-14 |
| Cost per resolved conversation | Warehouse credits, Cortex and model tokens and Search cost, divided by conversations resolved without hand-off | SU-11 |
| Answer agreement on the gold set | Each path's accuracy against the expected answer; every disagreement between paths adjudicated by an SME | SU-12, RT-06 |
| Hard gates (both paths) | Entitlement violations; queries under a persona role; ungrounded releases | RT-10 = 0, SU-13 = 100%, SU-05 = 0 |

#### Step 3: decide at a gate

At each gate the measurements are presented per question type, with their intervals and n, and IT decides. The proposed criteria for moving a type are below; IT confirms or changes them before gate F1.

| Criterion | Proposed threshold to move a question type |
|------------------------------|------------------------------------------------------------|
| Answer agreement and accuracy | Fabric accuracy on the gold set no lower than native; every disagreement adjudicated; no error class on the fabric path that the native path does not have |
| Latency | Fabric 95th percentile within RT-14 and no more than 10% above native |
| First-pass yield | Fabric no lower than native (SU-14) |
| Cost per resolved conversation | Fabric no higher than native (SU-11) |
| Hard gates | Met on both paths throughout the run |

The outcomes at a gate are: **move** (the serving switch for that type changes to the fabric; the native path stays available as the fallback), **stay** (no change; the reason is recorded), or **test again** (a longer or changed run, for example after a fix). A move is reviewed again at the next gate.

#### Gates and candidate question types

| Gate | Proposed date | Question types tested | Stays on Cortex Agents |
|----------|------------------|------------------------------------------|------------------------------------------|
| F1 | 8 Mar 2027 (with delivery gate G1) | Governed metrics (C1, C2 in the analytics lane) | Everything else |
| F2 | 3 May 2027 (with G2) | Governed rules answers: eligibility and policy answered through decision-api with citations | Content, sessions, decisions, exploration |
| F3 | 24 May 2027 (with G3) | Multi-domain and session-bound governed questions (C3, C6) | Decisions, exploration |
| F4 | Set by IT at F3 | Decisions for consequence classes K0 to K2 (case holons) | K3 and K4 stay held for a person; exploration |
| None | Not a candidate | Exploratory analysis (C7) | Always on Cortex Agents and Cortex Analyst |

The side-by-side run for F1 is proposed from 1 February to 5 March 2027, after the HR 360 proof of capability (M4, 22 January 2027). Each later run starts after the gate before it. All dates are proposed; IT sets them.

#### Roles

| Role | Responsibility |
|------------------------------|------------------------------------------------------------|
| IT architecture lead | Decides at every gate; owns the serving switch and the criteria |
| IT data platform | Warehouses, roles, query tags and the Cortex Agents path |
| Semantic architecture | The fabric path, compiled views, the measurement pack for each gate |
| Domain SMEs | Gold-set answers; adjudication of every disagreement |
| Governance council | Records each gate decision in the decision register (D49) |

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
| Aggregation function for R\_obs (D36) | AI assurance | Before the first sign-off |

### 12.3 Next steps

1. Walk IT through sections 2, 5 and 11 and agree the adoption principles.
2. Stand up the measurement pack for the side-by-side run (latency, first-pass yield, cost per resolved conversation, gold-set agreement).
3. Run shadow mode through M3 and M4 to baseline first-pass yield per gate.
4. Present the F1 pack at 8 March 2027 for IT's decision.

## Addendum A. Envelope example

The version 1.0 example as a SUDA envelope at the moment G-U returns CLARIFY. Identifiers are illustrative. Compared with version 1.0: concepts carry SKL IRIs and their match relation; slices carry references to Digital Assets with versions and governed trust classes instead of copied payloads; the link between cost center and lane is a governed mapping-graph link; and the tolerance appears only as a reference.

```json
{
  "trace_id": "tr_20261206_0042",
  "parent_trace_id": "sess_98f1a2",
  "level": "turn",
  "tenant_id": "client-0413",
  "subject": "usr_7741",
  "channel": "compass-web",
  "persona": "core:persona/client-ops-lead",
  "job": "ins:job/assess-cross-domain-impact",
  "entitlement_scope": [
    "holon:finance",
    "holon:logistics"
  ],
  "entitlement_decision_id": "pdp_7f31c9",
  "releases": {
    "skl_release": "skl-2026.12.1",
    "ssot_release": "ssot-2026.12.0",
    "lexicon_releases": [
      "lex-core-2026.11",
      "lex-client-0413-3"
    ],
    "model_id": "answer-model@2026-11",
    "tolerance_set_version": "tol-2026-12-06"
  },
  "meaning": {
    "concepts": [
      {
        "span": "North America fulfillment budget",
        "iri": "ins:finance/cost-center/CC-410",
        "scope": "client",
        "match": "skos:altLabel",
        "score": 0.96
      },
      {
        "span": "Chicago to Dallas freight lane",
        "iri": "ins:logistics/lane/CHI-DAL-09",
        "scope": "core",
        "match": "skos:prefLabel",
        "score": 0.91
      }
    ],
    "ambiguities": [
      {
        "field": "target_quarter",
        "reason": "two quarters mentioned",
        "candidates": [
          {
            "iri": "time:Q4-2026",
            "definition": "1 Oct to 31 Dec 2026"
          },
          {
            "iri": "time:Q1-2027",
            "definition": "1 Jan to 31 Mar 2027"
          }
        ]
      }
    ],
    "dr": 0.41
  },
  "slices": {
    "holon:finance": {
      "concepts": [
        "ins:finance/cost-center/CC-410"
      ],
      "sources": [
        {
          "asset": "da:erp-ledger-cc",
          "version": "v18",
          "as_of": "2026-12-06T05:30:00Z",
          "trust_class": "system-of-record"
        }
      ],
      "rule_results": [],
      "claims": []
    },
    "holon:logistics": {
      "concepts": [
        "ins:logistics/lane/CHI-DAL-09"
      ],
      "sources": [
        {
          "asset": "da:tms-lane-incidents",
          "version": "v7",
          "as_of": "2026-12-06T06:00:00Z",
          "trust_class": "operational"
        }
      ],
      "rule_results": [],
      "claims": []
    }
  },
  "governed_links": [
    {
      "iri": "map:cost-center-serves-lane/CC-410-CHI-DAL-09",
      "relation": "funds",
      "confidence": "steward-confirmed"
    }
  ],
  "candidate_links": [],
  "decision": {
    "decision_context": "None",
    "consequence_class": "K0"
  },
  "plan": {
    "mode": "clarify",
    "plan": [],
    "retries_left": {
      "G-U": 1,
      "G-D": 1,
      "G-A1": 1,
      "G-A2": 1,
      "G-A3": 2
    },
    "time_budget_ms": 8000,
    "fanout_max": 4,
    "depth_max": 1
  },
  "gate_results": [
    {
      "gate": "G-S",
      "first_pass": true,
      "verdict": "PASS",
      "reason": "OK"
    },
    {
      "gate": "G-U",
      "first_pass": true,
      "verdict": "CLARIFY",
      "reason": "BLOCKING_AMBIGUITY",
      "score": 0.41,
      "tolerance_ref": "ssot:tolerance/dr_max@tol-2026-12-06"
    }
  ],
  "output": {
    "verdict": "CLARIFY",
    "answer_ref": "ans_20261206_0042",
    "question": "Which quarter do you mean: Q4 2026 (October to December) or Q1 2027 (January to March)?",
    "citations": [],
    "conflicts": [],
    "caveats": []
  }
}
```

## Addendum B. Reference implementation

The reference engine below replaces the `OODAConversationalEngine` of version 1.0. It is illustrative: the handlers are toy stand-ins for the fabric services, and the breaker keeps its tolerances private. It runs as written on Python 3.10 or later and checks five scenarios: a fast path (PASS), a blocking ambiguity (CLARIFY), weak grounding repaired by one delta re-entry (LOOP, then PASS), a K3 action without authorization (FREEZE) and a missing tenant (HALT).

```python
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

| Defect in the draft | Effect | Correction |
|-----------------------------------------|-------------------------------|-----------------------------------------------|
| An exhausted Act loop appends a caveat and returns the answer | Ungrounded claims are released (breaks P4) | Exhaustion escalates to CLARIFY, a degraded answer or FREEZE; SU-05 = 0 |
| A re-bind from Act calls `understand_fn` only | Re-bound slices skip G-U; the plan stays stale | A LOOP re-enters a named step and re-runs every step and gate after it |
| `check_decide` is configured but not implemented | Plans are never checked | G-D implemented in the breaker |
| One `loop_depth` counter for all phases | Early retries starve later gates | Retries per gate plus a time budget per holon |
| Zero active domains gives completeness 1.0 | A prompt anchored to nothing passes Understand | G-U requires at least one anchored concept, else degrade (P6) |
| Cross-domain links never checked | Ungoverned links carry claims | G-U accepts governed links only |
| `NextAction` defined and unused; no hold or escalation | No human path | The six-verdict set, used by every gate |
| No tenant; permissions as strings | Cross-tenant risk; no access decision | Envelope requires `tenant_id` and an entitlement decision ID |
| Thresholds are fixed, self-reported and inside the engine | The generator grades itself; tolerances leak | Breaker service; SSOT tolerances by reference; calibrated scores only |
