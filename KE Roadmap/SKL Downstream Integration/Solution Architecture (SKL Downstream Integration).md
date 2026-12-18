# SKL Downstream Integration Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | SKL Downstream Integration: Snowflake, Cortex and LangSmith. Solution architecture and program plan |
| Program | SKL Downstream Integration, one of four Semantic Services programs under the SKL Semantic Services Baseline in the KE Roadmap |
| Version | 1.0 Draft, 17 December 2026 |
| Sources | SKL Downstream Integration: Snowflake, Cortex and LangSmith (16 Nov 2026); SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026), section 5. Both in the `Semantic Services` folder |
| Assumptions from the source | The graph store is GraphDB; Microsoft Copilot is the channel in front of Cortex Agents; model calls pass through an LLM mesh; LangSmith is used for tracing and evaluation only; the broker is Kafka-compatible with a webhook adapter |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`) |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Program plan | Section 8 is the program's plan. KE Roadmap's project intake reads it, and Reload from source rebuilds the program from it |
| Status of estimates | The source plan has six increments and no durations or dates. The weeks in section 8 are planning estimates proposed here, to be replaced by the team's. Vendor capabilities are as the source checked them in November 2026 |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First issue: the downstream integration plan brought into the layout of the C&DI Solution Architecture v3.0, with the registry components and a delivery plan the KE Roadmap loads |

### 1.3 How this program sits under the baseline

The baseline's outbound publishing workstream (W6) builds the publishing contract and the Visier adapter, and plans a second target adapter on the same contract for G3 (W6-07). This program is that second target and more: Snowflake semantic views, Cortex agent specifications and run-time tools, the LLM mesh and LangSmith. It waits for the baseline's G2, when the publish route is live to Visier with parity and reconcile checks clean. Because the baseline expects a second target by G3 (24 May 2027) and this program cannot start before G2 (3 May 2027), the same-work link between W6-07 and the vertical slice will show as a conflict until one of them moves (decision SS-3).

## 2. Executive summary

### 2.1 Purpose

The SKL is the provider of meaning, rules, metrics and personas. Snowflake, Cortex and LangSmith are consumers: they receive generated projections through CI/CD, change notices through a message broker, and on-demand answers through the semantic services facade. Nothing is authored in a consumer.

### 2.2 Five decisions carry the design

1. Author in the SKL, compile for consumers. Semantic views, access policies, agent instructions and evaluation datasets are build outputs of an SKL release.
2. Metrics are written against validated semantic terms. Physical columns appear only in per-platform bindings, never in a metric.
3. Three distribution paths: a CI/CD release train for static projections, broker events for change notification, and facade calls for anything resolved at request time.
4. One door for change. Consumers propose changes through a Change Request service; only an approved KGCL change updates the graph.
5. Persona is an SKL concept. Snowflake receives it as roles, grants, policies and agent instructions through a Persona service.

![](media/ds.png){width="6in" height="3.13in"}

*Figure 1. Downstream: three paths out of the facade, five consumers, one return loop.*

## 3. Scope

In scope: compiling SKL releases for Snowflake (semantic views, access policies, roles and grants, entitlement tables), Cortex Agents (specifications and run-time tools), the LLM mesh (model entitlements and redaction rules) and LangSmith (datasets, prompts and evaluation); the release train, the event topics and the drift job; the Change Request and Persona services; and the vendor-independence controls. Out of scope: the inbound admission path (the existing inbound baseline); orchestration beyond one LangGraph sub-workflow; and the skills ontology (ESCO mapping), until its handling is decided.

## 4. Conceptual architecture

### 4.1 Federated orchestration

| Tier | Product | Owns | What the SKL supplies |
|----------------|----------------------|--------------------------------|------------------------------------------|
| Channel | Microsoft 365 Copilot, Teams | User session and intent routing | The signed-in user's persona; generated agent descriptions |
| Semantic and governance services | SKL facade | Meaning, policy answers, persona resolution, evidence | Provider for all other tiers |
| Model gateway | LLM mesh | Model routing, credentials, prompt-level guardrails, cost | Persona-to-model entitlements; redaction rules compiled from SKL sensitivity tags |
| Execution | Cortex Agents | Text-to-SQL on semantic views, search, tool calls | Semantic views, access policies, agent specifications, run-time tools |
| Sub-orchestration, only where needed | LangGraph | One multi-step workflow outside Snowflake | SKL tools as explicit steps; never the top-level router |

How Copilot reaches Cortex decides whether the SKL is in the request path. With the native Teams and Copilot integration, Copilot talks to the agent directly and the SKL governs through compiled projections and the tools the agent calls. With a Copilot Studio agent that uses the Cortex agent as an MCP tool, the Studio agent can call the SKL policy-answer service first. Use the Studio pattern where a policy check or a Simplex hold is required, and the native pattern for analytics questions. A W3C trace id should pass from channel to facade to mesh to Cortex; where a hop does not forward headers, the facade issues a correlation id.

### 4.2 Fit with the Frameworks outbound tier

The Frameworks document names Vizier (Visier) as the first target and shows Snowflake, Cortex and LangSmith as further adapters under the same contract: every target implements publish, validate, reconcile, status and rollback, and adding a target adds an adapter and changes no service. Gates OUT-G3 Parity and OUT-G4 Reconciled apply to every publish.

## 5. System architecture

### 5.1 Semantic services catalog

| Service | Direction | Mode | What it carries |
|----------------------|------------|-----------------|------------------------------------------------|
| Admission | Inbound | Batch, event | Customer documentation, handbooks, content and data feeds (existing inbound baseline) |
| Change request | Inbound | API, event | Proposals from consumers and the ops screens, as KGCL change records |
| Evidence | Inbound | OTLP, event | Traces, decisions, evaluation scores, drift reports (OpenTelemetry in, PROV-O) |
| Binding | Processing | Internal | Semantic term to physical column, one binding set per platform |
| Projection | Processing | Push | Compilers per target and the signed release manifest |
| Definition | Outbound | Pull, push | Terms, labels, definitions, hierarchies by URI (REST, GraphQL, MCP tool) |
| Metric and calculation | Outbound | Pull, push | Metric expressions over term URIs, grain, filters, version; OSI export |
| Rule and policy | Outbound | Pull, push | LKIF norms, SHACL constraints, effective dates; policy answers for a context |
| Persona and entitlement | Outbound | Pull, push | Personas, jobs, entitlements, autonomy level, assignments |
| Evaluation | Outbound, inbound | Push, event | MTBH dimensions, thresholds and golden question sets out; scores back |

### 5.2 Metrics bound to terms, not columns

A metric is defined once against term URIs; a separate binding says where each term lives on each platform; the compiler joins the two. Moving platforms means writing new bindings, not new metrics. Preferred labels become names, alternate labels become synonyms, and the definition, URI and version go in the comment. Four rules make this hold: validation rejects any metric expression that contains a physical name; a metric whose terms lack a binding on a target is not published there; expressions compile to ANSI SQL by default, with Snowflake dialect as a flagged exception; and after each deploy the pipeline reads the view back and fails the release on any difference. One view per domain or persona keeps within semantic view limits.

### 5.3 The release train

Each release runs eight stages: tag, validate, compile, contract-test, deploy to non-production, evaluate (golden questions through the Cortex agent, MTBH thresholds gate promotion), promote and verify (read back every generated object), and announce. A nightly drift job repeats the read-back; a difference raises a drift event and opens a change request, so an in-place edit, such as an accepted Semantic View Autopilot suggestion, is either adopted properly or overwritten.

### 5.4 Events

Topics include `skl.release.published`, `skl.term.changed`, `skl.metric.changed`, `skl.rule.changed`, `skl.persona.changed`, `skl.projection.deployed`, `skl.projection.drift-detected`, `skl.change-request.submitted` and `.decided`, and `skl.evaluation.completed`. Events notify and consumers then pull: an event carries URI, version, release and effective date, never the definition. Every topic uses the CloudEvents envelope, with the same payload by webhook; a transactional outbox writes the graph commit and the event together; ordering is per entity, keyed on the URI; and future-dated changes are announced ahead with effectiveFrom.

### 5.5 Change requests and personas

A consumer never edits meaning; it submits a proposal that names semantic terms (term.create, term.update, altLabel.add, metric.create, metric.update, rule.update, binding.update, persona.update). The caller presents an OIDC token from Entra; the proposal is validated synchronously, recorded as a draft KGCL change, assessed for impact, and routed: alternate labels and binding fixes to a steward fast path, the rest to the Semantic Governance Council. Persona is defined once in the SKL; a Snowflake role in the reserved SKL_P_ namespace and a Cortex agent's instructions are generated projections of it. Only SKL_P_ roles may hold grants on SKL_PUB objects, and nobody grants or edits those roles by hand. The Compass front end must set the persona's role on every Cortex call (the X-Snowflake-Role header), or users with several personas run under the wrong one.

### 5.6 LangSmith: observe and execute, never define

LangSmith shows traces, runs experiments, stores prompts and collects annotations; the SKL keeps the system-of-record trace (through a second OpenTelemetry exporter to the Evidence service), the MTBH dimensions, thresholds and golden question sets, and the prompt templates. Every span carries skl.release, skl.rule.uri, skl.persona and a hashed tenant id. A failed evaluation or a reviewer annotation becomes a change request with its trace.

### 5.7 Components

Components the delivery plan names, from the KE Semantic Services agent registry. The registry phase is the phase the registry plans the component in.

| Component | Tier | Type | Delivered in | Registry phase |
|------------------------|----------|-----------|--------------|--------------------------|
| snowflake-target-adapter | Outbound | Microservice | DI-1.1 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| project-release | Outbound | Microservice | DI-1.1 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| register-binding | Processing | Microservice | DI-1.1 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| validate-release | Processing | Microservice | DI-2.1 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| publish-release | Outbound | Microservice | DI-2.1 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| export-release | Outbound | Microservice | DI-2.1 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| notify-consumers | Outbound | Microservice | DI-2.2 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| reconcile-target | Outbound | Microservice | DI-2.2 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| event-backbone | Common | Foundation | DI-2.2 | Phase 0, Foundations, G0 21 Dec 2026 |
| resolve-persona | Outbound | Microservice | DI-3.1 | Later, outbound serving (after G3) |
| submit-change-request | Processing | Microservice | DI-3.2 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| impact-agent | Processing | Agent | DI-3.2 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| langsmith-evaluation-adapter | Outbound | Microservice | DI-4.1 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| record-evidence | Common | Microservice | DI-4.1 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| cortex-agent-adapter | Outbound | Microservice | DI-5.1 | Phase 3, Operational routes & scale, G3 24 May 2027 |
| serve-tools | Outbound | Microservice | DI-5.1 | Later, outbound serving (after G3) |
| vizier-target-adapter | Outbound | Microservice | DI-5.2 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |

Not in the registry under these names; loading the program records them as component requests for the Semantic Services workbench:

| Proposed component | Delivered in |
|--------------------|--------------|
| persona-service | DI-3.1 |
| decision-api | DI-5.1 |

## 6. Vendor independence

| Asset | Authored in | Rebuilt from the SKL |
|------------------------------------------|------------|----------------------|
| Terms, definitions, hierarchies | SKL | Yes |
| Metric and calculation logic | SKL | Yes |
| Rules and policy | SKL | Yes |
| Personas and entitlements | SKL | Yes |
| Golden questions and MTBH thresholds | SKL | Yes |
| Agent orchestration, search indexes, compute, trace viewer | Vendor | No: accepted runtime dependency |

Five controls run at every phase gate: a regeneration test (drop SKL_PUB in non-production, rebuild from the release, pass the evaluation set); a second target (compile the same release for Visier); a portability report counting Snowflake-only constructs; exclusive ownership of generated objects by the deploy role; and an OSI YAML export on every release. Snowflake's OSI import is in preview, so the direct DDL compiler stays the primary path.

## 7. Risks

| Risk | Mitigation |
|--------------------------------------------------|------------------------------------------------------------|
| Two sources of truth: in-place edits tolerated once multiply | Exclusive deploy role and the drift job, in increments 1 and 2, not later |
| Agents answer policy questions from data alone | The golden question set includes cases that fail without the rule tool |
| Wrong persona at run time from a missing role header | Multi-persona users in the evaluation set |
| Preview features (OSI import, some agent capabilities) change | Nothing on the critical path depends on them |
| The baseline expects a second target by G3, but this program starts after G2 | Decision SS-3 |

## 8. Program plan

This section is the program's plan in the KE Roadmap. It has no requested start: the program is queued and starts the Monday after the baseline's G2 is forecast to pass. The increments are the source's; the decisions gate (D-G0) and the weeks are proposed here, and LangSmith (DI-4.1) also waits for the Change Request service, because a failed evaluation becomes a change request.

#### Program record

| Field | Value |
|-------|-------|
| Program ID | skl-downstream-integration |
| Name | SKL Downstream Integration |
| Short name | Snowflake, Cortex and LangSmith |
| Folder | SKL Downstream Integration |
| Definition | Snowflake, Cortex Agents, the LLM mesh and LangSmith consume compiled SKL releases, change notices and facade calls; nothing is authored in a consumer. |
| Requested start | none (queued) |
| Queue priority | 40 |
| Planned pauses | none |
| Starts after | skl-services-baseline:gate:G2 |

#### Tracks

| Track ID | Track | Owner |
|----------|-------|-------|
| GV | Decisions and controls | Semantic architect |
| CP | Compilation and release train | Semantic engineers |
| EV | Events and change requests | Platform engineering |
| PE | Persona service | Semantic engineers with Security |
| LS | Evaluation and tracing | KE lead |
| RT | Run-time tools | Semantic engineers |

#### Phases

| Phase ID | Phase | Outcome |
|----------|-------|---------|
| I0 | Decisions | The open decisions that change the build settled |
| I1 | Vertical slice | One domain compiled to a Snowflake semantic view and read back |
| I2 | Release train and broker | Eight CI/CD stages, event topics, outbox and nightly drift job |
| I3 | Persona and change | Persona service v1 and the Change Request service |
| I4 | LangSmith | Dual trace export, MTBH datasets and the evaluation gate |
| I5 | Run-time tools and second target | Policy-answer and persona-resolve tools for Cortex; the same release compiled for Visier |

#### Gates

| Gate ID | Gate | Passes when | Target date |
|--------|----------------|--------------------------------------------------|------------|
| D-G0 | Decisions | LLM mesh product, Copilot-to-Cortex pattern, trace context, LangSmith hosting, Snowflake callout, broker and Autopilot ownership decided | – |
| D-G1 | Vertical slice | About ten terms and three metrics compiled to a semantic view; read-back check passes; validation rejects a physical name in a metric | – |
| D-G2 | Release train live | Eight stages run on a release; events published through the outbox; the nightly drift job opens a change request on a forced edit | – |
| D-G3 | Persona and change | One persona projected as role, grants, entitlement table and agent instructions; change requests validated and routed | – |
| D-G4 | Evaluation gate | Golden questions run through the Cortex agent; MTBH thresholds gate promotion; runs recorded in LangSmith and the Evidence service | – |
| D-G5 | Run-time tools and second target | Policy-answer and persona-resolve tools callable by a Cortex agent; same release compiled for Visier; the five vendor-independence controls pass | – |

#### Delivery plan

Weeks are working weeks. Requires lists the deliverables that must finish first.

| ID | Deliverable | Phase | Track | Gate | Weeks | Requires | Owner | Components |
|-------|----------------------------------|------|------|------|------|----------|--------------|----------------------|
| DI-0.1 | Settle the open decisions: LLM mesh, Copilot-to-Cortex pattern per use case, trace context, LangSmith SaaS or self-hosted, Snowflake callout, broker, Autopilot | I0 | GV | D-G0 | 2 | – | Semantic architect with Platform and Security | – |
| DI-1.1 | Vertical slice: one domain, about ten terms and three metrics, Snowflake bindings, semantic view compiler and read-back check, run by hand | I1 | CP | D-G1 | 4 | DI-0.1 | Semantic engineers | snowflake-target-adapter, project-release, register-binding |
| DI-2.1 | Release train: the eight CI/CD stages with an exclusive deploy role for SKL_PUB | I2 | CP | D-G2 | 4 | DI-1.1 | Semantic engineers | validate-release, publish-release, export-release |
| DI-2.2 | Event topics with CloudEvents, transactional outbox and webhook delivery; nightly drift job | I2 | EV | D-G2 | 3 | DI-1.1 | Platform engineering | notify-consumers, reconcile-target, event-backbone |
| DI-3.1 | Persona service v1: persona model, then roles, grants, entitlement table and generated instructions for one agent | I3 | PE | D-G3 | 4 | DI-2.1 | Semantic engineers with Security | persona-service, resolve-persona |
| DI-3.2 | Change Request service: API, validation, routing, and automatic intake from drift and Autopilot | I3 | EV | D-G3 | 4 | DI-2.2 | Semantic engineers | submit-change-request, impact-agent |
| DI-4.1 | LangSmith: dual trace export, MTBH datasets from the release train, evaluation gate | I4 | LS | D-G4 | 3 | DI-2.1, DI-3.2 | KE lead | langsmith-evaluation-adapter, record-evidence |
| DI-5.1 | Run-time tools: policy-answer and persona-resolve as Cortex custom tools, or published lookup tables | I5 | RT | D-G5 | 3 | DI-3.1, DI-3.2 | Semantic engineers | cortex-agent-adapter, serve-tools, decision-api |
| DI-5.2 | Second target: the same release compiled for Visier | I5 | CP | D-G5 | 2 | DI-2.1 | Semantic engineers | vizier-target-adapter |
| DI-5.3 | Vendor-independence controls: regeneration test, second target, portability report, exclusive ownership, OSI export | I5 | GV | D-G5 | 1 | DI-4.1, DI-5.1, DI-5.2 | Semantic architect | – |

#### Links to other programs

Proposed links, recorded in the cross-program graph when the program is loaded. A link to a program that is not loaded is left out until it is.

| Kind | This program | Other program | Note |
|------------|------------------|------------------------------|------------------------------|
| same-work | deliverable:DI-1.1 | skl-services-baseline:deliverable:W6-07 | The baseline's second target adapter on the same contract; Snowflake is the candidate |
| satisfies | deliverable:DI-5.2 | skl-services-baseline:deliverable:W6-05 | Compiling for Visier needs the Visier adapter |
| satisfies | deliverable:DI-3.1 | outbound-semantic-services:deliverable:O-2 | The persona service builds on resolve-persona and the entitlement scope |
| satisfies | deliverable:DI-5.1 | processing-semantic-services:deliverable:P-2 | The policy-answer tool calls the decision-api's applicability logic |

## 9. Decisions and next steps

### 9.1 Open decisions

| ID | Decision | Owner (proposed) |
|------|------------------------------------------------------------------|----------------------|
| DI-D1 | Which product implements the LLM mesh, and whether Cortex Agents' own model calls can be routed through it | Enterprise Architecture |
| DI-D2 | Which Copilot-to-Cortex pattern applies to each use case: native integration, or Copilot Studio with the agent as an MCP tool | Semantic architect |
| DI-D3 | Whether Copilot and Cortex forward trace context headers, or a correlation id is needed | Platform engineering |
| DI-D4 | LangSmith as SaaS or self-hosted, and its trace retention against CPEO and SOC evidence periods | Security, Compliance |
| DI-D5 | Whether Snowflake may call out to the SKL facade; if not, run-time tools read published lookup tables | Security, Platform |
| DI-D6 | Broker product and operating team | Platform engineering |
| DI-D7 | Whether Semantic View Autopilot is enabled, and who owns the semantic views that exist today | Data platform owner |
| SS-3 | Whether Snowflake is the baseline's second target for G3 (start this program earlier), or the baseline's W6-07 moves after G3 | Executive sponsor |

The skills ontology (ESCO mapping) stays out of scope until its handling is decided, as the MVP2 solution architecture also records.

### 9.2 Next steps

1. Load this program in KE Roadmap (Project intake) and approve or reject its proposed links.
2. Settle SS-3, then set a requested start if the program moves ahead of the baseline's G2.
3. Close DI-D1 to DI-D7 (DI-0.1) before the vertical slice starts.
