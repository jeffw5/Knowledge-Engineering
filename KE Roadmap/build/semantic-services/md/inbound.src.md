# Inbound Semantic Services Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | Inbound Semantic Services: solution architecture and program plan |
| Program | Inbound Semantic Services, one of four Semantic Services programs under the SKL Semantic Services Baseline in the KE Roadmap |
| Version | 1.0 Draft, 17 December 2026 |
| Sources | Inbound Semantic Services Architecture v1.0 (19 Nov 2026); Inbound Semantic Services Implementation Roadmap v1.0 (19 Nov 2026); Semantic Services (Inbound Components), the earlier ingestion-pipeline outline; SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026), section 3. All in the `Semantic Services` folder |
| Governed by | HSGA v6.1 and the Semantic Governance Guide v2.4, through the Design Frameworks document |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`) |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Decisions | D32 to D42 stay in the registers of the source documents; this document gathers them in section 9 |
| Program plan | Section 8 is the program's plan. KE Roadmap's project intake reads it, and Reload from source rebuilds the program from it |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First issue: the inbound architecture and implementation roadmap brought into the layout of the C&DI Solution Architecture v3.0, with the registry components and a delivery plan the KE Roadmap loads |

### 1.3 How this program sits under the baseline

The SKL Semantic Services Baseline plans inbound, processing and outbound work against the four pilot gates G0 to G3. This program carries the inbound tier in the detail of its own roadmap: the same gates, the five phases and the eight workstreams. It does not replace the baseline's inbound workstream (W3). The overlap is recorded as proposed links in the cross-program graph (section 8): same-gate links for G0 to G3 and same-work links between this plan's deliverables and the baseline's W3 and W7 items. Which plan owns each shared item is for the council to settle (decision SS-1).

## 2. Executive summary

### 2.1 Purpose

Inbound is the governed front door of the SKL. It takes any digital asset from any channel, lands it per tenant, screens it before anything else reads it, describes it with a governed record in its own named graph, and announces it with a catalog event. It never interprets terms or changes a vocabulary, taxonomy, ontology or shape; processing does that, and people decide.

### 2.2 The answer

One set of single-purpose microservices, directed by six agents that decide and never write to the SKL, runs every asset type through an approved route plan. A new asset type adds a route, not a microservice. Real-time sessions and headless runs call the same microservices through the same topics. Every decision passes the AI circuit breaker gateway (evaluate-decision) before it takes effect.

![](media/in.png){width="6in" height="3.13in"}

*Figure 1. Inbound: seven stages from request to catalog event.*

### 2.3 Delivery in one view

Five phases take inbound from contracts to live learning in nine months. Phases 0 to 3 end at the pilot gates G0 (21 Dec 2026), G1 (8 Mar 2027), G2 (3 May 2027) and G3 (24 May 2027); phase 4 runs after G3 and is proposed. The year-end pause runs from 21 December 2026 to 3 January 2027.

| Phase | Dates | Ends at |
|-----------------------------|------------------------|------------|
| 0 Foundations | 23 Nov to 18 Dec 2026 | G0 |
| 1 Pilot routes | 4 Jan to 5 Mar 2027 | G1 |
| 2 Normative routes and Loop 1 | 9 Mar to 30 Apr 2027 | G2 |
| 3 Operational routes and scale | 5 Apr to 21 May 2027 | G3 |
| 4 Learning live (Proposed) | 25 May to 27 Aug 2027 | Phase review, Aug 2027 |

## 3. Scope

| In scope | Out of scope |
|--------------------------------------------------|--------------------------------------------------|
| Fifteen asset types in five families, each onboarded through an approved route plan | Processing (candidates, matching and triage, lexicon, review, release) and outbound (search, context engine, conversational AI, publishing), consumed through their events and contracts |
| The inbound microservices, the agents that decide inside them, and the stores they write | Choice of graph store, speech-to-text, OCR and model provider beyond the broker and LLM adapters decided here |
| Real-time sessions, and headless runs triggered by API, source change, schedule, release or feedback | The persona and job catalog, which Personas & Jobs owns |
| Learning built into ingestion: release-triggered re-ingestion, decisions that teach routes, coverage gaps that become intake, all bounded | Changes to systems of record: sources are bound, not moved |
| Contracts, topics, gates, controls and measures for inbound work | Staffing numbers and budgets, which follow the pilot |

## 4. Conceptual architecture

### 4.1 Flow

1. Request and route. A request arrives from a session, an API, a source change notice, a schedule or a release; the inbound-orchestration-agent picks the approved route plan for the asset type.
2. Land and screen. Content is landed per tenant with checksum and provenance, then screened. Screening fails closed.
3. Describe. The asset is profiled and transformed into a governed record with the metadata template and approved mapping, validated with its shapes, and loaded into its own named graph.
4. Register and hand off. The catalog is updated and `knowledge.catalog.asset.registered.v1` is published. Processing and the search indexes pick it up.
5. Learn. Release, decision and feedback events bring assets back through only the steps they affect.

### 4.2 Governing rules

Eleven rules from the standards govern every choice. Four shape inbound most:

| Rule | Consequence for inbound |
|----------------------------------------------|------------------------------------------------------------|
| R1: every graph is reached only through a service | No service accepts a raw query or a caller-supplied graph IRI |
| R2: microservices do the work, agents decide | Agents act only by publishing events and never write to the SKL |
| R4: the core holds meaning, lexicons hold names | Onboarding a customer adds no triples to a core or domain graph |
| R10: machines propose, people decide | Nothing learned at run time becomes authoritative without change control |

### 4.3 Design principles

One route per asset type; one contract, two modes; inbound registers and processing interprets; screen before anything reads, with no content in any event (claim check); every asset becomes a Digital Asset with a catalog record; stamp what was known (route-plan, mapping, shapes and SKL release versions on every load); learning is a governed change; recursion is bounded by idempotency, a fixpoint and a depth limit.

## 5. System architecture

### 5.1 Microservices and agents

The twelve standard microservices, screen-asset and the proposed capture-session do the work; six agents decide. Each is built once and reused by every route.

| Agent | Decides | Escalates to |
|------------------------------|------------------------------------------------------------|------------------|
| inbound-orchestration-agent | The route for each asset: steps, connector, mapping and shapes; in a session, when to ask the person | Onboarding lead |
| governance-agent | Classification, access restrictions, retention and licensing | Privacy Office, Compliance |
| validation-agent | Whether a shape violation is a correctable data issue or a real defect | Data steward |
| mapping-agent | How an unfamiliar schema maps to SKL classes; proposes only, a person approves | Data steward |
| exception-agent | How to recover from a failed event | Platform operator |
| resilience-agent | When a source is unhealthy: pause, throttle, resume, replay | Platform operator |

Every decision leaves as a decision envelope; evaluate-decision returns PASS, COMPLY, FREEZE or HALT. A HALT is deterministic and cannot be approved.

### 5.2 Shared service contract

Each request carries caller identity and tenant context; a policy decision (decide-access) is logged before any read or write; graph access is parameterized; each service has one command topic in and one completed and one failed topic out; it is idempotent on correlation identifier plus step plus content checksum; it retries three times with back-off and jitter, then publishes a failed event with an error category. Logs never hold asset content, credentials or personal data.

### 5.3 Reference implementation

The implementation roadmap adopts the event-driven solution architecture's abstract event bus (an in-memory transport for development, tests, dry and shadow runs; a broker adapter for test, stage and production, D39) and its LLM provider strategy (agents reach Claude, Copilot or Snowflake Cortex only through the LLM gateway, D40). It changes the parts that conflict with the inbound rules: events follow the `knowledge.inbound.{step}` naming and carry a staging location and checksum instead of content; no microservice calls a model; agents return structured responses within their allowed actions; every step has a failure path and an idempotency key; and the production broker adapter moves into phase 1 (D42).

The earlier inbound components outline (extraction from Google Cloud, transformation to RDF with Gemini enrichment, staging, validation and loading into Metaphactory and GraphDB) is superseded by this design: its extraction, transformation, validation and loading steps map to extract-asset, transform-asset, validate-graph and load-graph, and model calls move out of the pipeline into agents behind the gateway.

### 5.4 Components

{{COMPONENTS}}

## 6. Operating modes and learning

| Mode | Started by | Time budget | On failure |
|----------------|----------------------------------|----------------------------|------------------------------|
| Real-time session | A person in a provisioned screen, Teams or Copilot, through capture-session | Preview within 8 s at the 95th percentile (proposed) | Ask the person, or degrade to a document capture |
| Event-driven | An API call or a source change notice | Each step within its service level | exception-agent action; dead-letter after retries |
| Scheduled | A nightly delta, crawl or periodic reconciliation | Within the batch window | exception-agent action; next window |

Three learning loops keep the SKL current. Loop 1 re-ingests what a release affects (impact-agent decides the set); loop 2 reuses approved mappings and route plans; loop 3 routes feedback to the learning-agent. Each runs in shadow before it goes live, and recursion is bounded: depth limit 3 and a per-tenant budget (D35).

## 7. Gates and measures

### 7.1 Inbound gates

| Gate | Passes when |
|------------------------|------------------------------------------------------------|
| IN-G1 Source admitted | The source is registered, the tenant ID is issued and written data permission is on file |
| IN-G2 Screened | Screening cleared the item, or the item is in quarantine |
| IN-G3 Valid | The shapes for the asset type pass in validate-graph |
| IN-G4 Registered | The catalog entry, the PROV-O record and the catalog event all exist |
| IN-G5 Route approved | The asset type's route plan is approved and has passed its shadow run (proposed) |

### 7.2 Phase exit measures

| Measure | Target | Gate |
|------------------------------------------------------------|-------------------|------|
| Records carrying provenance | 100% across all source types | G1 |
| Personal-data leaks in the red-team set | 0 | G1 |
| Customer-driven triples added to the core per onboarding | 0 | G1, G3 |
| Agent decisions within allowed actions on the golden set | 100% | G1 |
| Transport parity: suite results identical on both transports | 100% | G1 |
| Session preview latency, 95th percentile | 8 s or less | G1 (pilot mode) |
| Pipeline runs without manual intervention | 99.5% or higher | G2 |
| Re-ingestion chains ending at a fixpoint within the depth limit | Level set at G1 | G2 |

## 8. Program plan

This section is the program's plan in the KE Roadmap. The tables follow the format project intake reads; durations come from the implementation roadmap's phase dates, so with a 23 November 2026 start and the year-end pause the gates fall in the weeks of 21 December, 8 March, 3 May and 24 May. Phase 4 is proposed in the source and is planned here so the program has an end.

{{PLAN}}

## 9. Decisions, risks and next steps

### 9.1 Decisions

| ID | Decision | Status | Needed by |
|------|------------------------------------------------------------------|-------------|------------|
| D32 | Adopt the route-plan format as the format the Frameworks document leaves open | Proposed | G0 |
| D33 | Hold the 15 asset types in five families as a core taxonomy | Proposed | G0 |
| D34 | Add capture-session as the inbound microservice for real-time sessions | Proposed | G0 |
| D35 | Release-triggered re-ingestion with depth limit 3 and a per-tenant budget set at G1 | Proposed | G1 |
| D36 | Session previews keep provisional labels in the preview and candidate store; nothing is served until released | Proposed | G1 |
| D37 | Express the Agent & Service Map ingestion agents as Guide components | Proposed | G0 |
| D38 | Persona terms captured in sessions: lexicons for labels, the registry for definitions | Open | G1 |
| D39 | Abstract event bus with an in-memory transport; a broker adapter chosen for test, stage and production | Proposed | 15 Jan 2027 |
| D40 | Agents reach models only through the LLM gateway and the provider interface | Proposed | G0 |
| D41 | Choose each agent's provider from golden-set results; test Cortex for the mapping-agent | Proposed | G2 |
| D42 | Move the production broker adapter into phase 1 | Proposed | G0 |
| SS-1 | Owner of each item this plan shares with the SKL Semantic Services Baseline (same-work links in section 8) | Open | G0 |

G0 is 21 December 2026. As of this document the program's Phase 0 should be closing; its actual state is not recorded in the sources and should be set in the Project Tracker when the program is loaded.

### 9.2 Risks

| Risk | Mitigation |
|--------------------------------------------------|------------------------------------------------------------|
| In-memory semantics differ from the broker, so tests pass locally and fail in stage | Transport parity suite from phase 1; idempotency keys; ordering asserted only within a source partition |
| Screened-out content reaches a model through an agent prompt | Agents receive references and screened extracts only; contract test on every LLM request; gateway logs in the red team |
| Provider behaviour drifts after a model update | Pinned model versions; golden set rerun on every change; evaluate-decision on every decision |
| A route for a new asset type mis-describes assets at scale | Gate IN-G5: shadow run and approval before first use; route plans versioned and rolled back |
| Re-ingestion runs away or spikes cost | Idempotency, fixpoint, depth limit 3, per-tenant budget, learning pause |
| Only three weeks between G2 and G3 | Phase 3 starts on 5 April, overlapping phase 2 |
| Broker choice slips | Phase 1 starts on the in-memory bus; the adapter lands behind the same interface by mid-February |
| Operational sources (CMDB, API catalogs, BPMN) not available | Routes fall back to documents that describe the systems, services and processes |

### 9.3 Open questions

Kafka or SQS for the broker, and who operates it; where the LLM gateway runs and which providers it supports; which graph store hosts the asset named graphs in development and stage; which speech-to-text and OCR adapters serve the media routes; whether Teams and Copilot session surfaces are in scope before G3; who approves route-plan versions; the per-tenant re-ingestion budget and the escalation floor that pauses learning; the five dimensions of Dr used by evaluate-decision.

### 9.4 Next steps

1. Load this program in KE Roadmap (Project intake) and approve or reject its proposed links to the baseline and MVP1.
2. Set the actual state of Phase 0 in the Project Tracker and confirm the start.
3. Settle SS-1 so each shared item has one owner.
4. Take D32, D34, D37, D40 and D42 to the council before G0.
