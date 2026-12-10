# SKL Delivery Portfolio, Registry and SSOT Lineage — Requirements v1.0

**Status:** draft · **Owner:** Jeffrey Wallk · **Date:** 10 December 2026 · **Anchored in:** Semantic Architecture v7.1 (6 Dec 2026)

## 1. Purpose

These requirements are the source of record for the changes made on 9 and 10 December 2026 to the Semantic Architecture Roadmap, the KE Virtual Team Agent Registry, the SSOT couplings in GraphDB and the KE Virtual Team Workbench. They were written after the changes, from the conversation in which they were asked for, so that each change can be traced to a requirement, each requirement to the person's request, and each requirement to the section of Semantic Architecture v7.1 it rests on.

Where v7.1 does not yet cover a requirement, the requirement names a change request (CR) for v7.2, held in *Semantic Architecture v7.1 — Change Requests for v7.2*. Updating the architecture is the next step; v7.1 remains the anchor until then.

Loaded into Design Intake, each requirement is a proposal until a person approves it. Approving one stamps it on the registry entries it names, which become traceable to it.

## 2. Requirements

### Delivery portfolio

#### REQ-PLM-01 One roadmap for the whole semantic architecture

**Requirement.** The delivery portfolio shall hold every track of Semantic Architecture v7.1 and the C&DI solution architecture v3.0 in one roadmap, the Semantic Architecture Roadmap: HR 360 MVP1, governance and decisions, inbound, processing and outbound services, the C&DI SUDA holon and breaker, SKL releases, publishing lanes, downstream integration and the IT adoption gates.

**Rationale.** Separate trackers drifted from the architecture; the C&DI work builds on the semantic services and has to be planned against them.

**Anchored in v7.1.** §13.2 (pilot gates, HR 360 MVP1 track); §16.24 (rollout and calendars); §16.25 (phased adoption, F1 to F4); §17.9 (increments)

**Acceptance.** 10 tracks, 70 packages, 14 gates and 152 deliverables, each deliverable in one package and one track and due at one gate; every package traces to a section of v7.1 or C&DI v3.0.

**Origin.** P-01 (see section 3).

**Implemented in.** Semantic Architecture Roadmap (claude.ai artifact and ~/Claude/semantic-architecture-roadmap/index.html)

**Status.** Implemented

#### REQ-PLM-02 MVP1 carve-out is the baseline, starting 1 February 2027

**Requirement.** The HR 360 MVP1 track shall start on Monday 1 February 2027 and serve as the baseline for the rest of the roadmap: pilot gates G0 to G3 keep the dates of v7.1, MVP1 gates M1 to M4 follow the new start, and the F1 to F4 adoption gates and decision holons follow M4.

**Rationale.** The statement-of-work start moved; planning against the v7.1 dates of 2 November 2026 would show every MVP1 deliverable late from day one.

**Anchored in v7.1.** §13.2 (HR 360 MVP1 track; D21, D22); §16.24

**Acceptance.** Programme week 1 is 23 Nov 2026 (unconfirmed, flagged as such); MVP1 starts in week 11; M1 12 Feb, M3 2 Apr, M4 23 Apr 2027; G0 to G3 unchanged.

**Origin.** P-01, P-02 (see section 3).

**Implemented in.** Semantic Architecture Roadmap: gates and plan

**Status.** Implemented · **Change request.** CR-01; CR-09 · **Related.** REQ-PLM-01

#### REQ-PLM-03 Deliverables carry status, forecast and the reasons for any slip

**Requirement.** Each deliverable shall record status, percent complete, owner, evidence, baseline week and forecast week; moving a forecast past its baseline shall require a reason from the register of dependencies, risks, assumptions and other causes, and every move shall be kept in a change log.

**Rationale.** Slippage without reasons cannot be managed; the briefing deck's risks and assumptions are the register.

**Anchored in v7.1.** §13.3 (decision register); §13.4 (risks and mitigations)

**Acceptance.** 54 register items (15 dependencies, 25 risks, 11 assumptions, 3 other causes); a forecast later than baseline cannot be saved without a reason; the Slippage view ranks reasons by slip-weeks.

**Origin.** P-03 (see section 3).

**Implemented in.** Semantic Architecture Roadmap: Deliverables, Slippage and Register views

**Status.** Implemented

#### REQ-PLM-04 The roadmap is held as triples in the SKL

**Requirement.** The roadmap shall be held as RDF triples under the SKL's IRIs: the delivery roadmap ontology in its own graph and the roadmap in a separate data graph, with a Turtle export and import that round-trip without loss.

**Rationale.** The SKL is the source of record; a roadmap outside it cannot be queried with, or linked to, the registry and the SSOT.

**Anchored in v7.1.** §6.3 (asset names); §6.4 (graph classes and IRIs); §14.3 (keep in step)

**Acceptance.** Ontology <https://www.insperity.com/ontology/delivery-roadmap/>; data <https://www.insperity.com/resource/delivery-roadmap/semantic-architecture-roadmap/>; export then import gives the same store (152 deliverables, 54 register items, 3,276 data triples).

**Origin.** P-04 (see section 3).

**Implemented in.** roadmap.ttl, roadmap-ontology.ttl, roadmap-data.ttl; ttl.js in the roadmap page

**Status.** Implemented · **Change request.** CR-02; CR-03

#### REQ-PLM-05 The roadmap page reads and writes GraphDB

**Requirement.** When GraphDB is available, the roadmap page shall load the roadmap graph from it and write each change back within seconds, without changing GraphDB's own settings; without GraphDB it shall keep working from the Turtle file.

**Rationale.** The desktop holds the SKL in GraphDB; the roadmap must be maintained there, not in a copy.

**Anchored in v7.1.** §6.4; §8.1 (repositories and topology)

**Acceptance.** serve.py serves the page and passes /graphdb/ to GraphDB; the page shows 'Saved to GraphDB' after each change; reload from GraphDB returns the same deliverables.

**Origin.** P-05 (see section 3).

**Implemented in.** ~/Claude/semantic-architecture-roadmap/serve.py and index.html

**Status.** Implemented · **Change request.** CR-02 · **Related.** REQ-PLM-04

#### REQ-PLM-06 Every load is recorded in the change log

**Requirement.** Every load or regeneration of the roadmap, registry, coupling or impact graphs shall add a PROV-O change record to <https://www.insperity.com/graph/change-log>, in the shape of the existing ingestion records.

**Rationale.** Lineage of the graphs themselves, alongside the lineage of decisions.

**Anchored in v7.1.** §6.4 (change records); §14.2 (amendment steps)

**Acceptance.** A ChangeRecord with prov:Activity, dcterms:ProvenanceStatement, label, description, creator, start and end time, used and generated graphs.

**Origin.** P-05, P-12, P-13 (see section 3).

**Implemented in.** graph/change-log in value-kb

**Status.** Implemented

### Registry and roadmap

#### REQ-REG-01 Deliverables are classified by what they build

**Requirement.** Each build deliverable shall be classified by what it builds: SKL content (ontologies, vocabularies, lexicons, shapes, rules, calculations, mappings), microservices and platform, agents, or governance and operations (nothing to build).

**Rationale.** A delivery plan is only useful to builders when it says which components and SKL releases each deliverable produces.

**Anchored in v7.1.** §9.1 (the services); §10.1 (right home by layer); §11.3 (agents); §17.3 (ten services)

**Acceptance.** About 31 SKL, 44 microservice and platform, 21 agent and 56 governance or operations deliverables; the classification is recorded in the registry-to-roadmap spreadsheet.

**Origin.** P-06, P-08 (see section 3).

**Implemented in.** Agent registry to roadmap mapping (Claude Sheet)

**Status.** Implemented

#### REQ-REG-02 Registry entries name the deliverables that build them

**Requirement.** Each Agent Registry entry shall name the roadmap deliverables that build it, and the registry graph in GraphDB shall link each entry to those deliverables (rm:builtBy) and to the gate its build phase stands for (rm:plannedAtGate). The registry owns these links.

**Rationale.** Without the links, a slip in the roadmap cannot be seen on the components, and a component's phase cannot be checked against the roadmap.

**Anchored in v7.1.** §9.1; §13.2; §16.24

**Acceptance.** 78 entries carry a 'Built by roadmap deliverables' field; the registry graph has 104 builtBy links; an entry with a 'Later' phase has no planned gate.

**Origin.** P-07, P-11, P-12 (see section 3).

**Registry entries it justifies (78).** access-asset, agent-base, assemble-context, audit-answer, capture-session, check-inferred-types, classify-intent, collect-feedback, cortex-agent-adapter, decide-access, evaluate-decision, event-backbone, exception-agent, extract-asset, extract-candidates, generate-answer, governance-agent, grounding-agent, holon-runtime, impact-agent, inbound-orchestration-agent, langsmith-evaluation-adapter, learning-agent, llm-gateway, load-graph, locate-asset, map-schema, map-to-holons, map-to-jobs, mapping-agent, match-candidates, materialize-inferences, microservice-base, notify-consumers, outbound-orchestration-agent, package-graph, profile-asset, project-release, promote-feedback, propose-mapping, publish-release, raise-change-request, rank-context, receive-request, reconcile-target, record-answer, record-evidence, register-asset, register-binding, register-mapping, release-agent, resilience-agent, resolve-label, resolve-persona, retrieve-context, reverse-engineer-prompt, route-plan-registry, route-query, schema-registry, score-relevancy, screen-asset, search-gateway, search-vector, send-notification, serve-tools, snowflake-target-adapter, stage-feedback, submit-change-request, trace-feedback, track-request, transform-asset, validate-graph, validate-mapping, validate-release, validation-agent, vizier-target-adapter, vocabulary-agent, write-labels

**Implemented in.** registry/catalog.json (deliverables field); agent-registry graph in value-kb

**Status.** Implemented · **Change request.** CR-02 · **Related.** REQ-SYNC-01

#### REQ-REG-03 Components planned later than the roadmap needs them are flagged

**Requirement.** The portfolio shall show every registry component whose planned gate falls after the earliest gate of a deliverable that builds it, and every component no deliverable builds.

**Rationale.** The registry's phases came from the inbound roadmap and never included the MVP1 carve-out.

**Anchored in v7.1.** §13.2; §16.24 (MVP1 calendar)

**Acceptance.** Saved GraphDB query 'Roadmap: components planned later than needed' returns 20 components (18 marked Later but needed by M3 or M1; 2 needed at G1 but planned for G2); 'registry components no deliverable builds' returns 15.

**Origin.** P-07, P-11 (see section 3).

**Implemented in.** Saved queries in the GraphDB Workbench

**Status.** Implemented · **Related.** REQ-REG-02

#### REQ-REG-04 The SUDA engine is a platform foundation: holon-runtime

**Requirement.** The SUDA engine shall be registered as one platform foundation, holon-runtime: a deterministic loop that runs any holon through Sense, Understand, Decide and Act from a step table, calls evaluate-decision at every gate, applies budgets and LOOP re-entry, combines verdicts so the most severe wins, and keeps the state envelope and the session. The work of each phase is done by existing registry components, on which it depends.

**Rationale.** The reference engine was being read as a new orchestration service; v7.1 describes it as one loop whose gates are judged outside it and whose phases are staffed by existing agents and services.

**Anchored in v7.1.** §16.3 (SUDA holon contract); §16.4 (levels); §16.9 (agents and services); §16.12 (reference engine); §16.13 (hosting and invocation)

**Acceptance.** holon-runtime exists (type foundation, group Common, code HR) with 23 dependencies and guardrails for determinism, outside gate evaluation, budgets, verdict order, narrowing and one-stimulus-one-verdict-one-trace; it is built by CD-ENG.1, CD-ENG.2 and H-1.1.

**Origin.** P-09, P-10 (see section 3).

**Registry entries it justifies (1).** holon-runtime

**Implemented in.** registry entry holon-runtime; SUDA phases sheet

**Status.** Implemented · **Change request.** CR-04 · **Related.** REQ-REG-05

#### REQ-REG-05 Orchestration has one boundary

**Requirement.** holon-runtime shall own phase order, budgets and verdicts and never decide content; outbound-orchestration-agent shall decide only inside the Decide phase (answer, ask one clarifying question, or call a decision); route-query shall return the domain holons as the plan and never run them.

**Rationale.** Three components could otherwise each be built as an orchestrator.

**Anchored in v7.1.** §16.7 (two-axis routing); §16.12; §11.3

**Acceptance.** The boundary is a guardrail on all three entries and a rule in outbound-orchestration-agent's system prompt (spec revision 2).

**Origin.** P-09, P-10 (see section 3).

**Registry entries it justifies (3).** holon-runtime, outbound-orchestration-agent, route-query

**Implemented in.** registry entries holon-runtime, outbound-orchestration-agent (r2), route-query (r2)

**Status.** Implemented · **Change request.** CR-04 · **Related.** REQ-REG-04

#### REQ-REG-06 Components the roadmap builds are added to the registry

**Requirement.** The registry shall gain the components that roadmap deliverables build but the registry lacks: the eight invocation services, decision-api, the Persona service, dialogue state, the measure harness, the run-time issue queue, the release-train broker, Teams and Copilot session surfaces, the decision-holon micro-agents, and the DMN rules and calculations as SSOT calculation entries; and the agents v7.1 §11.3 names but neither list holds (compliance monitoring, ontology alignment, rule projection).

**Rationale.** 18 build deliverables build no registry component, so their work cannot be built, tested or traced by the Virtual Team.

**Anchored in v7.1.** §16.13 (invocation services); §10.3 (Decision API); §17.3 (ten services); §11.3 (eight agents)

**Acceptance.** The query 'build deliverables that build no registry component' returns none, or only deliverables a person has marked as not building a component.

**Origin.** P-07 (see section 3).

**Status.** Proposed · **Change request.** CR-07 · **Related.** REQ-REG-02

### Portfolio sync

#### REQ-SYNC-01 Each system writes only its own graph

**Requirement.** The roadmap page shall write only the roadmap graph, the KE Workbench only the SSOT Rules Map graph, and the KE Virtual Team only the registry graph, which it shall rewrite on every registry change; the coupling and impact graphs are derived and written only by the KE Virtual Team.

**Rationale.** One owner per graph keeps every fact traceable to the system that asserted it and prevents two writers overwriting each other.

**Anchored in v7.1.** §9.1 (the five service rules); §6.4

**Acceptance.** A registry edit appears in the registry graph within seconds of saving; no system writes another's graph.

**Origin.** P-13 (see section 3).

**Implemented in.** ke_fabric/graphsync.py; registry/graphdb.json

**Status.** Implemented · **Change request.** CR-02

#### REQ-SYNC-02 A slip is flagged everywhere it reaches

**Requirement.** A deliverable whose forecast is later than its baseline shall be flagged on the registry components it builds, on the run-time SSOT items those components apply or enforce, on its roadmap package and track, and on enterprise services reached through approved holon links. Flags shall never change another system's dates or phases.

**Rationale.** Slippage recorded in the PLM must be visible across the portfolios without one system overriding another.

**Anchored in v7.1.** §9.4 (operations extensions: triage, simulation); §17.6 (notify, then pull)

**Acceptance.** The impact graph holds one rm:impact per cause and target; the registry shows ⚑ on affected entries and the roadmap page lists the impact per deliverable; each new slip adds a change-log record.

**Origin.** P-13 (see section 3).

**Implemented in.** impact graph in value-kb; Agent Registry: Roadmap & SSOT tab; roadmap page: Impact across portfolios

**Status.** Implemented · **Change request.** CR-05 · **Related.** REQ-SYNC-01

### SSOT couplings

#### REQ-SSOT-01 SSOT items carry their binding time and their couplings

**Requirement.** Every rule, constraint and calculation in the SSOT Rules Map shall be typed in GraphDB with its binding time (design-time, run-time or both, from its lifecycle stage) and linked to the Rules Map consumers that apply, enforce, read, compute or publish it.

**Rationale.** Rules, constraints, logic and calculations guide behaviour at build time, at run time, or both; the coupling decides what a change or a slip affects.

**Anchored in v7.1.** §10.1 (right home by layer; C, R, K, L item types); §10.2 (governance pipeline); §16.14 (trigger rules)

**Acceptance.** 351 items typed (250 rules, 51 constraints, 50 calculations); 856 consumer-item links in five modes; lifecycle stages Run and Run-Time map to run-time, Discover to Deliver and Design-Time to design-time, mixed stages to both.

**Origin.** P-13 (see section 3).

**Implemented in.** ssot-couplings graph in value-kb; graphsync.couplings_ttl

**Status.** Implemented · **Change request.** CR-06

#### REQ-SSOT-02 Design-time inputs are released before the build that uses them

**Requirement.** A design-time SSOT item coupled to a component shall be released (status Register or Released) before a deliverable that builds that component is due; an unreleased one shall be flagged once the build is within the readiness horizon (default four weeks).

**Rationale.** Design-time rules guide how a component is built; building on an unreleased rule bakes in a draft.

**Anchored in v7.1.** §10.2 (version declaration, CI); §14.4

**Acceptance.** The impact graph carries 'design input not released' flags; each new one adds a change-log line.

**Origin.** P-13 (see section 3).

**Implemented in.** graphsync.compute_impact

**Status.** Implemented · **Change request.** CR-06 · **Related.** REQ-SSOT-01

#### REQ-SSOT-03 A changed SSOT item flags what must be re-tested

**Requirement.** When an SSOT item's content changes, the components coupled to it and the deliverables that build them shall be flagged for re-test for 30 days.

**Rationale.** A rule changed in one place and not re-tested where it is enforced is the silent drift v7.1 sets out to prevent.

**Anchored in v7.1.** §10.2; §10.3 (drift becomes a build failure); §17.6 (skl.rule.changed)

**Acceptance.** A content hash per item is compared between runs; a change produces 'SSOT change' flags on components and deliverables and a change-log line.

**Origin.** P-13 (see section 3).

**Implemented in.** graphsync.compute_impact

**Status.** Implemented · **Change request.** CR-05 · **Related.** REQ-SSOT-01

#### REQ-SSOT-04 Rules Map consumers match registry components only when a person approves

**Requirement.** The Rules Map's own consumers (MS-01 to MS-25, AG-01 to AG-38) shall be matched to Agent Registry components through a reviewed crosswalk; only approved matches couple SSOT items to registry components.

**Rationale.** The Rules Map and the registry name components differently; machines propose and people decide.

**Anchored in v7.1.** §11.3 (no agent approves an action); §9.4 (review screens)

**Acceptance.** 63 rows proposed (41 with a match, 22 with none, which are registry gaps); approve, edit and reject in the Agent Registry's Portfolio sync section.

**Origin.** P-13 (see section 3).

**Implemented in.** registry/ssot_consumers.json; Agent Registry: 05 · Portfolio sync

**Status.** Implemented · **Change request.** CR-07 · **Related.** REQ-REG-06

#### REQ-SSOT-05 SSOT holons reach enterprise services only through approved links

**Requirement.** SSOT holons shall be linked to enterprise service domains only by approved links; only approved links carry run-time impact to the enterprise services in those domains.

**Rationale.** Enterprise services carry no structural link to rules or components today.

**Anchored in v7.1.** §5 (holonic structure); §5.2 (four governance domains)

**Acceptance.** Client Relationship holon proposed for the customer care, pricing, partner and channel, and marketing domains; the other holons wait for services to exist in GraphDB.

**Origin.** P-13 (see section 3).

**Implemented in.** registry/service_domains.json

**Status.** Implemented · **Change request.** CR-10

### Lineage

#### REQ-LIN-01 Every registry change traces to an approved requirement

**Requirement.** Design Intake shall take requirement documents as well as design documents; approving a requirement shall stamp its ID, document version and anchor on each registry entry it names, and every spec edit shall record the requirement it carries out (or be logged as having none).

**Rationale.** The registry is a source of record; a change without a requirement has no justification and no lineage.

**Anchored in v7.1.** §14.2 (amendment steps); §14.4 (record facts with their source; mark inferred as proposed)

**Acceptance.** Design Intake has a 'requirement' kind; approved requirements appear on each entry's Requirements & roadmap tab; spec history shows 'under REQ-…' or 'no requirement named'; the registry graph links entries to requirements (rm:justifiedBy).

**Origin.** P-14 (see section 3).

**Implemented in.** ke_fabric/intake.py (requirement kind); ke_fabric/registry.py (requirements, change_requirement); tools/design-intake.js; tools/agent-registry.js

**Status.** Implemented · **Change request.** CR-08

#### REQ-LIN-02 Requirements rest on the Semantic Architecture; gaps become change requests

**Requirement.** Every requirement shall name the section(s) of the Semantic Architecture it rests on; where the architecture does not cover it, a change request for the next version shall be raised and named on the requirement.

**Rationale.** The Semantic Architecture is the master (v7.1 §14.3): the ecosystem's tools follow it, not the other way round.

**Anchored in v7.1.** §1 (versioning rules); §14.1 (change classes); §14.2; §14.3

**Acceptance.** This document anchors every requirement; CR-01 to CR-10 are held in 'Semantic Architecture v7.1 — Change Requests for v7.2' and loaded into Design Intake.

**Origin.** P-14 (see section 3).

**Implemented in.** Semantic Architecture v7.1 — Change Requests for v7.2

**Status.** Implemented · **Change request.** CR-08 · **Related.** REQ-LIN-01

#### REQ-LIN-03 The KE Virtual Team Workbench is versioned like the KE Workbench

**Requirement.** Each change to the KE Virtual Team Workbench shall be released with a version, release notes and a manifest that pins every prompt, entry, document and Design Intake decision; the superseded copies of changed files shall be kept in legacy/<previous version>/; the release shall be committed and tagged vt-v<version> in the Knowledge-Engineering repository.

**Rationale.** The ecosystem evolves together; a tool change that is not released cannot be traced or rolled back.

**Anchored in v7.1.** §1 (versioning rules); §14.3 (keep in step)

**Acceptance.** Release 2.3.0 records the GraphDB sync and requirements lineage; legacy/2.2.0/ holds the four files it replaced; the commit and tag are made from the Releases tool.

**Origin.** P-14 (see section 3).

**Implemented in.** releases/2.3.0/manifest.json; legacy/2.2.0/; RELEASE_NOTES.md

**Status.** In progress · **Change request.** CR-08

#### REQ-LIN-04 The KE Virtual Team design is kept in step

**Requirement.** The KE Virtual Team — Design document shall describe the portfolio sync, the requirements lineage and the versioning rule, as a new version in the Document Library.

**Rationale.** The architecture of the Virtual Team Workbench is part of the ecosystem's record.

**Anchored in v7.1.** §14.3

**Acceptance.** KE Virtual Team — Design version 3 in the Document Library, with sections on portfolio sync and requirements lineage.

**Origin.** P-14 (see section 3).

**Implemented in.** docs/ke-virtual-team-design v3

**Status.** Implemented · **Change request.** CR-08 · **Related.** REQ-LIN-03

## 3. Origin: the requests that led to the changes

| Ref | When | The request, in the person's words | Notes | Requirements |
|---|---|---|---|---|
| P-01 | 9 Dec 2026 | “rebuild this so it reflects the updates for the semantic architecture and more recent CDI that needs to get built atop the semantic architect. Also, call this the semantic architecture roadmap” | Answers: rebuild the tracker; shift everything after MVP1. | REQ-PLM-01, REQ-PLM-02 |
| P-02 | 9 Dec 2026 | “rebuild this using a start date of 2/1/2027” |  | REQ-PLM-02 |
| P-03 | 9 Dec 2026 | “We also need to show slippage and reasons (leveraging the risks and assumptions in the briefing deck)” |  | REQ-PLM-03 |
| P-04 | 9 Dec 2026 | “This needs to be built using a set of triples that can be warehoused in the graphdb in the SKl. in lieu of being connected, we need the data to be exported as a ttl that feeds the roadmap” |  | REQ-PLM-04 |
| P-05 | 9 Dec 2026 21:13 | “i am working from my desktop which has the graphdb loaded so we can build the portfolio using the graphdb” |  | REQ-PLM-05, REQ-PLM-06 |
| P-06 | 9 Dec 2026 22:04 | “how does the list of deliverables map to the skl updates, agents and microservices I need to build for the semantic services” |  | REQ-REG-01 |
| P-07 | 9 Dec 2026 22:21 | “how does this list of agents & services map to the list in the Agent registry” |  | REQ-REG-02, REQ-REG-03, REQ-REG-06 |
| P-08 | 9 Dec 2026 22:34 | “Create a spreadsheet from your last answer.” |  | REQ-REG-01 |
| P-09 | 10 Dec 2026 06:15 | “is the suda engine an orchestration service? I thought it was comprised of existing agents and services” |  | REQ-REG-04, REQ-REG-05 |
| P-10 | 10 Dec 2026 07:50 | “yes, make these changes and update the Virtual Team registry to reflect those changes.” |  | REQ-REG-04, REQ-REG-05 |
| P-11 | 10 Dec 2026 08:29 | “this way the triples for the registry can be mapped to the triples in the roadmap?” |  | REQ-REG-02, REQ-REG-03 |
| P-12 | 10 Dec 2026 08:42 | “yes” | Approval to link registry triples to roadmap triples in GraphDB. | REQ-PLM-06, REQ-REG-02 |
| P-13 | 10 Dec 2026 08:55 | “The roadmap needs to sync with the registry going forward so any slippage that is recorded in the PLM needs to be reflected across the portfolios. Also, the roadmap needs to keep the SSOT in sync since there are dependencies and couplings between Rules, Constraints, Logic, and Calcs and the agents and services since these guide behavior during design-time (build) and/or run-time (emergent & dynamic)” | Answers: sync logic in the KE Virtual Team server; registry canonical with a reviewed crosswalk; flag the impact only; show it on registry components, SSOT items, roadmap tracks and packages, and enterprise service portfolios. | REQ-PLM-06, REQ-SYNC-01, REQ-SYNC-02, REQ-SSOT-01, REQ-SSOT-02, REQ-SSOT-03, REQ-SSOT-04, REQ-SSOT-05 |
| P-14 | 10 Dec 2026 09:14 | “All of these need to be tied to defined requirements and anchored by the Semantic Architecture v7.1 … all of the prompts that led to the changes in the registry should be tied back to requirements documents that need to be generated and loaded into the Design Intake for the KE Virtual Team so that we maintain the lineage and source of record to justify change to the registry.” |  | REQ-LIN-01, REQ-LIN-02, REQ-LIN-03, REQ-LIN-04 |

## 4. Registry changes and their requirements

| Change to the Agent Registry | Date | Requirement |
|---|---|---|
| holon-runtime added (platform foundation, 23 dependencies, guardrails) | 10 Dec 2026 07:50 | REQ-REG-04, REQ-REG-05 |
| outbound-orchestration-agent: boundary guardrail and system-prompt rule (spec r2) | 10 Dec 2026 07:50 | REQ-REG-05 |
| route-query: boundary guardrail (spec r2) | 10 Dec 2026 07:50 | REQ-REG-05 |
| 78 entries: 'Built by roadmap deliverables' filled from the mapping | when the 2.3.0 server first starts | REQ-REG-02 |
| Registry graph written to GraphDB on every change | from 2.3.0 | REQ-SYNC-01 |
| Requirements stamped on entries; spec edits name their requirement | from 2.3.0 | REQ-LIN-01 |

## 5. Traceability to Semantic Architecture v7.1

| Requirement | v7.1 sections | Change request |
|---|---|---|
| REQ-PLM-01 | §13.2 (pilot gates, HR 360 MVP1 track); §16.24 (rollout and calendars); §16.25 (phased adoption, F1 to F4); §17.9 (increments) | — |
| REQ-PLM-02 | §13.2 (HR 360 MVP1 track; D21, D22); §16.24 | CR-01; CR-09 |
| REQ-PLM-03 | §13.3 (decision register); §13.4 (risks and mitigations) | — |
| REQ-PLM-04 | §6.3 (asset names); §6.4 (graph classes and IRIs); §14.3 (keep in step) | CR-02; CR-03 |
| REQ-PLM-05 | §6.4; §8.1 (repositories and topology) | CR-02 |
| REQ-PLM-06 | §6.4 (change records); §14.2 (amendment steps) | — |
| REQ-REG-01 | §9.1 (the services); §10.1 (right home by layer); §11.3 (agents); §17.3 (ten services) | — |
| REQ-REG-02 | §9.1; §13.2; §16.24 | CR-02 |
| REQ-REG-03 | §13.2; §16.24 (MVP1 calendar) | — |
| REQ-REG-04 | §16.3 (SUDA holon contract); §16.4 (levels); §16.9 (agents and services); §16.12 (reference engine); §16.13 (hosting and invocation) | CR-04 |
| REQ-REG-05 | §16.7 (two-axis routing); §16.12; §11.3 | CR-04 |
| REQ-REG-06 | §16.13 (invocation services); §10.3 (Decision API); §17.3 (ten services); §11.3 (eight agents) | CR-07 |
| REQ-SYNC-01 | §9.1 (the five service rules); §6.4 | CR-02 |
| REQ-SYNC-02 | §9.4 (operations extensions: triage, simulation); §17.6 (notify, then pull) | CR-05 |
| REQ-SSOT-01 | §10.1 (right home by layer; C, R, K, L item types); §10.2 (governance pipeline); §16.14 (trigger rules) | CR-06 |
| REQ-SSOT-02 | §10.2 (version declaration, CI); §14.4 | CR-06 |
| REQ-SSOT-03 | §10.2; §10.3 (drift becomes a build failure); §17.6 (skl.rule.changed) | CR-05 |
| REQ-SSOT-04 | §11.3 (no agent approves an action); §9.4 (review screens) | CR-07 |
| REQ-SSOT-05 | §5 (holonic structure); §5.2 (four governance domains) | CR-10 |
| REQ-LIN-01 | §14.2 (amendment steps); §14.4 (record facts with their source; mark inferred as proposed) | CR-08 |
| REQ-LIN-02 | §1 (versioning rules); §14.1 (change classes); §14.2; §14.3 | CR-08 |
| REQ-LIN-03 | §1 (versioning rules); §14.3 (keep in step) | CR-08 |
| REQ-LIN-04 | §14.3 | CR-08 |
