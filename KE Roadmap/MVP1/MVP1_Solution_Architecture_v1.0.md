# MVP1 Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | MVP1 Solution Architecture: HR360 on a governed semantic knowledge layer |
| Program | MVP1, the first program of the KE Roadmap (MVP1, then MVP2, then Conversational and Decision Intelligence) |
| Version | 1.0 Draft, 17 December 2026 |
| Anchor source | NSP-01 Core Ontology: MVP1 Deliverables (6 Nov 2026). Its four deliverables (01.1 to 01.4) are carried into section 7 without change of title, gate, week or owner |
| Companion sources | HSGA MVP1 Briefing (18 Nov 2026), for scope, architecture, governance, team, risks and decisions; the MVP1 tracker data (`MVP1/data.json`), for the 48 deliverables and the register of dependencies, risks and assumptions |
| Master | Semantic Architecture v7.1. Where this document and the master differ, the master governs and this document is corrected |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`), for the agents and microservices named in section 5 |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Decisions | Architecture decisions remain with IT; scope and gate decisions with the executive sponsor |
| Status of figures | Targets, weeks and dates are planning values until the gold-set baseline is measured at M-G1 |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First solution architecture for MVP1, written in the layout of the C&DI Solution Architecture v3.0 from NSP-01, the MVP1 briefing and the MVP1 tracker |

### 1.3 How the sources are used

NSP-01 is the only MVP1 source written as a deliverable specification, with purpose, contents, acceptance and evidence for each item. This document uses it in two ways: section 7 carries its four deliverables as written, and its pattern (gate, discipline, owner, dependencies, proposed contents and acceptance) is the model for how the other 44 MVP1 deliverables should be specified before baselining. NSP-01 itself says that purpose, contents, acceptance and evidence are a proposed elaboration; the same holds here.

| Source | What this document takes from it |
|---------------------------|------------------------------------------------------------------|
| NSP-01 Core Ontology: MVP1 Deliverables | Deliverables 01.1 to 01.4, their acceptance and evidence, the three-ontology keel and its scope |
| HSGA MVP1 Briefing | The problem and the after state, headline targets, architecture and integration views, governance domains, team, the 14-project carve-out, dependencies, risks, open questions and decisions |
| MVP1 tracker (`data.json`) | All 48 deliverables with gate, week, owner and dependencies; D1 to D7, R1 to R11, A1 to A9 |
| Agent registry | Component names, tiers and the registry phase each is planned in |

### 1.4 Dates and the start-date question

The plan is held in weeks. The sources give three different start dates, and none is confirmed: NSP-01 dates its gates from a 2 November 2026 start; the briefing and the tracker configuration use 1 December 2026 (marked unconfirmed); the offline tracker and the KE Roadmap app seed use 1 February 2027. As of 17 December 2026 no MVP1 deliverable has started, so the first two cannot hold. This document quotes weeks; section 11.3 shows the gate dates under each candidate start, and confirming the start is decision M1-D3 (section 12).

## 2. Executive summary

### 2.1 The problem

HR360 answers benefits and retirement questions from content held apart from any shared definitions. Nobody measures how accurate, grounded or hallucination-free those answers are. When a plan or a rule changes, the answers change only when someone edits content, no answer shows which source or rule produced it, and the line between information and advice depends on how a prompt was worded.

### 2.2 The answer: governed answers on one domain first

MVP1 is a 12-week proof of capability. HR360 answers benefits questions from one governed source of meaning, the semantic knowledge layer (SKL), reached through a search facade over the MCP layer and never by reading the graph. Under the SKL sits a keel of three ontologies (core, unifying and legal-norm, from NSP-01) and the benefits domain ontology, with 40 SSOT items (rules, constraints, calculations and logic flows) and 12 personas. Every claim is grounding-checked, a circuit breaker runs per domain, and every answer is stored with its trace. Five gates close the program; the last is a live demonstration and the MVP2 recommendation.

![](media/c1.png){width="6in" height="4.27in"}

*Figure 1. MVP1 architecture: the SKL as a light scaffold between AI consumers and the systems of record.*

### 2.3 Design objectives and headline targets

The targets come from the statement of work, as restated in the briefing, and are confirmed against the measured baseline at M-G1.

| Objective | Target at M-G4 | How the architecture meets it |
|-----------------------|----------------|------------------------------------------------------------------------|
| Accurate answers | At least 90% on the gold set, and 20 points above baseline | One governed vocabulary and rule set; the 150-question gold set frozen at M-G1 |
| No invented content | Hallucination below 2% | grounding-agent checks every claim; the breaker trips per domain |
| Grounded claims | At least 98% of claims grounded in an approved source | Search runs over released content only; claims cite IRIs or sources |
| Traceable answers | 100% traceable to sources and rules | record-answer writes a PROV-O trace for every answer |
| Policy and entitlements | Advice and escalation policy followed 100%; zero entitlement violations | Rules R-11 and R-12; entitlement filter R-13 runs before any search |
| Response time | 95th-percentile answer at most 8 seconds | Facade contract and vector partition sized for the gold set |
| Resolution | First-contact resolution up 15 points | Complete, sourced answers per persona |
| Change propagation | One business day from an approved plan or rule change to every answer | One change lifecycle; released versions read by every answer |

### 2.4 What MVP1 hands to the larger roadmap

MVP1 leaves six things the rest of the roadmap builds on: a measured before-and-after baseline on 32 measures; a core ontology v1.0 that later domains import unchanged; a rule pattern (40 items with test vectors) that becomes the template for the full rule register; an inbound-to-outbound service chain running end to end; tuned breaker thresholds; and a recommendation for MVP2's domain and production path.

## 3. Scope

### 3.1 In and out

| In MVP1 | Not in MVP1 |
|--------------------------------------------------|--------------------------------------------------|
| Benefits domain only, 2 to 3 plans: health and welfare, 401(k) MEP, COBRA, qualifying life events | ORSD templates for all six IP asset types, and the federation pattern for the other five domain holons (NSP-01) |
| Core, unifying and legal-norm ontologies; benefits domain ontology | Tenant isolation (NSP-11) and publishing (NSP-20), which belong to the SKL Semantic Services Baseline |
| 40 SSOT items, 12 personas, the entitlement filter | Harmonization (NSP-09) and employer agents (NSP-17), which belong to MVP2 |
| Synthetic or de-identified data, loaded from extracts and documents | Live connectors through the API layer, transactions and production (MVP2 or later) |
| HR360 through the MCP layer, in TEST (M-G3) and STAGE (M-G4) | Ten Phase 2 and 3 projects |

### 3.2 The carve-out: 14 of 28 roadmap projects

| Kind | Projects | What MVP1 takes |
|-----------|------------------------------------------------|------------------------------------------------------|
| Core slice (8) | NSP-01 Core ontology; NSP-02 SSOT rules; NSP-03 Benefits data intake; NSP-07 Benefits domain (anchor); NSP-08 Rule validation and decision-api; NSP-10 Grounding and circuit breaker; NSP-12 HR360 on the SKL; NSP-21 Operations Workbench (pulled forward) | A benefits-only piece of each ships by M-G4 |
| Seed (6) | NSP-04 Naming rules and 12 personas; NSP-05 Change records and council; NSP-06 Payroll deduction concepts; NSP-13 Legal norms for benefits; NSP-15 HR360 integration path; NSP-16 Client and plan sponsorship | Only the patterns and reference concepts benefits answers need |
| Not in MVP1 (14) | Baseline track: NSP-11, NSP-20. MVP2: NSP-09, NSP-17. Later: ten Phase 2 and 3 projects | Stay on the roadmap, re-planned from MVP1 evidence |

Every dependency of a core project is inside MVP1, at least as a seed, so MVP1 can be delivered on its own.

### 3.3 Assumptions

| ID | Assumption | If it fails | Owner |
|------|--------------------------------------------------|--------------------------------------------------|----------------------|
| A1 | Scope stays at 2 to 3 benefits plans | More plans multiply rules, mappings and test vectors | Benefits SME, KE lead |
| A2 | Synthetic or de-identified data only | Personal data would need privacy controls MVP1 does not build | Data steward |
| A3 | No transactions: the agent explains and points to where to act | Transactions need the Simplex action gate (MVP2 or later) | HR360 product owner |
| A4 | HR360 integrates through the MCP layer | A different path changes the outbound coupling work | HR360 product owner |
| A5 | Named team in place at the stated commitments | Fewer people or hours stretch every workstream | Executive sponsor |
| A6 | Benefits SMEs give 4 to 6 hours a week; gold set fixed by week 2 | Rule approval and gold set slip | Executive sponsor |
| A7 | Baseline-track work before B-G0 limited to architecture and benchmark | The shared team is pulled off MVP1 | KE lead |
| A8 | Holiday calendar as planned | Fewer working days in the holiday weeks | Client lead |
| A9 | Open decisions closed in week 1 (plans, sources, integration path) | Weeks 1 and 2 are spent deciding rather than building | Executive sponsor |

## 4. Conceptual architecture

### 4.1 A thin layer of meaning, not a new system of record

The SKL holds meaning (concepts, relations, rules, calculations and personas) and points to data in the systems that already own it. AI consumers above it ask through one MCP layer; the systems of record below it are reached through one API layer. Nothing above the SKL holds its own copy of a definition, and nothing in the SKL replaces a transactional system.

### 4.2 Design rules

| Rule | Consequence |
|------------------------------------------------|----------------------------------------------------------------|
| HR360 calls the search facade, never the graph | One contract to test; graph changes do not reach the agent |
| The entitlement filter (R-13) runs before search | An answer can only draw on content the persona may see |
| Every claim is grounding-checked; a breaker runs per domain | An ungrounded claim cannot reach a user; a failing domain is isolated |
| The answer trace is stored as PROV-O | Every answer is reproducible from the releases and rules it names |
| Release, answer, flag and breaker events go on the event bus (Kafka) | Measures and the issue queue read events, not logs |
| MVP1 loads extracts and documents | Live connectors through the API layer wait for MVP2 |
| Persona comes from the authenticated identity, never the prompt | Prompt wording cannot widen what an answer may contain |

### 4.3 The keel: three ontologies from NSP-01

The keel is the shared foundation every domain imports. NSP-01 delivers it in three parts:

| Ontology | Holds | Used by |
|--------------------|------------------------------------------------------------|----------------------------------|
| Core | Enterprise concepts and shared patterns | Every domain ontology, starting with benefits (07.3) |
| Unifying | Cross-domain concepts and the alignments between domains | Later domain holons and the federation pattern (after MVP1) |
| Legal-norm | The structure of obligations, permissions and prohibitions that govern benefits answers | NSP-13 legal norms (ERISA, ACA, COBRA, Section 125) and the advice policy (R-11, R-12) |

The benefits domain ontology (NSP-07), the SSOT rules (NSP-02), the persona vocabulary (NSP-04) and the legal norms (NSP-13) all build on the keel, which is why it is released first, at M-G2 ("Keel released").

## 5. System architecture

### 5.1 Layers

| Layer | MVP1 content | Owner |
|--------------------|------------------------------------------------------------|----------------------|
| AI and consumers | HR360 agent; Operations Workbench for measures. Compass and Copilot agents later | HR360 product owner; Enterprise Analytics |
| MCP layer | Search facade, decision-api and persona tools (serve-tools) | Semantic services engineer |
| SKL services | Inbound, processing and outbound services (section 5.2) | Semantic services engineer |
| SKL content | RDF store with the keel, benefits ontology, 40 SSOT items, 12 personas; benefits vector partition | Knowledge engineers |
| Trust | AI circuit breaker, grounding-agent, measures | KE lead, Compliance |
| API layer | Not used for live reads in MVP1; extracts and documents are loaded | Platform |
| Systems of record | SAP, Salesforce, SharePoint, Workday, PEO products and third-party tools | Their owners |

### 5.2 Components from the agent registry

The components MVP1 needs, with the tracker deliverable each one serves. "Registry phase" is the phase the registry currently plans the component in; where that phase falls after the MVP1 gate that needs it, the registry and MVP1 disagree and one of them must move (decision M1-D5).

| Component | Tier | Type | Serves | Needed at | Registry phase |
|------------------------|-----------|-------------|--------------|-----------|-------------------------------------|
| receive-request | Inbound | Microservice | 03.3 | M-G3 | Phase 1, G1 8 Mar 2027 |
| register-asset | Inbound | Microservice | 03.3 | M-G3 | Phase 1, G1 8 Mar 2027 |
| validate-graph | Inbound | Microservice | 08.1 | M-G2 | Phase 1, G1 8 Mar 2027 |
| map-schema | Processing | Microservice | 03.5 | M-G3 | Phase 1, G1 8 Mar 2027 |
| validate-mapping | Processing | Microservice | 03.5 | M-G3 | Phase 1, G1 8 Mar 2027 |
| raise-change-request | Processing | Microservice | 05.1 | M-G2 | Phase 1, G1 8 Mar 2027 |
| decide-access | Common | Microservice | 04.3 (R-13) | M-G3 | Phase 0, G0 21 Dec 2026 |
| resolve-persona | Outbound | Microservice | 12.2 | M-G3 | Later, after G3 |
| classify-intent | Outbound | Microservice | 12.2 | M-G3 | Later, after G3 |
| search-vector | Outbound | Microservice | 07.4 | M-G3 | Later, after G3 |
| serve-tools | Outbound | Microservice | 15.1 | M-G1 (path), M-G3 (live) | Later, after G3 |
| grounding-agent | Outbound | Agent | 10.2 | M-G3 | Later, after G3 |
| record-answer | Outbound | Microservice | 12.4 | M-G3 | Later, after G3 |
| holon-runtime | Common | Foundation | 12.3 | M-G3 | MVP1, M3 2 Apr 2027 |

The inbound flow of 03.3 runs from receive-request to register-asset, so the registry's other inbound steps (screen-asset, extract-asset, load-graph and the validation-agent and mapping-agent) run inside it. Three MVP1 components have no registry entry under the names the MVP1 sources use:

| Name in MVP1 | Nearest registry entry | Proposal |
|------------------------|----------------------------------|------------------------------------------------------------|
| decision-api (08.2), for rules R-01 to R-14 and calculations K-01 to K-08 | evaluate-decision is the breaker's gateway, not a rule engine | Add decision-api to the registry as a processing microservice |
| search facade (12.1) | query-graph and serve-graph mention "the facade" | Add the facade as an outbound microservice that composes search-vector, query-graph and decision-api |
| assemble-answer | generate-answer (also called assemble-answer, HSGA D24) | Use generate-answer and record the alias |

### 5.3 Environments and lifecycle

| Environment | Use in MVP1 |
|----------------|------------------------------------------------------------|
| DEV | Build and unit test (D3, needed week 2) |
| TEST | Gold set end to end (M-G3, week 9) |
| STAGE | SKL v1.0 and the live demonstration (M-G4, week 12) |
| PRD | Not in MVP1; production from MVP2 |

Every asset follows one change lifecycle: propose, author, review, validate, approve and release, publish, reconcile, learn. Two releases carry the program: v0.5 at week 6 (M-G2: keel, benefits, personas and SSOT through the pipeline) and v1.0 at week 11 in stage. Each release is scored at its gate on the ten PLM disciplines, like every roadmap project.

## 6. Sequence flows

### 6.1 Benefits sources in

MVP1 loads seven kinds of source: plan documents and SPDs; FAQs and regulatory references; client plan selections; Workday and HRScale benefits data; payroll deduction codes; the recordkeeper feed; and de-identified HR360 logs. Each passes the inbound flow (receive, screen, extract, map, validate, load, register) and arrives with a tenant tag, provenance and classification. Mappings are reviewed by a knowledge engineer and the benefits data steward (03.5). Only synthetic or de-identified data is loaded (A2).

### 6.2 One governed answer

![](media/c2.png){width="6in" height="3.13in"}

*Figure 2. Benefits sources in, a traced answer out.*

| Step | What happens | Component | Check |
|------|------------------------------------------------------------|------------------------|---------------------------|
| 1 | HR360 resolves the persona from the authenticated identity and classifies the intent | resolve-persona, classify-intent | Persona never taken from the prompt |
| 2 | HR360 calls the search facade through the MCP layer | serve-tools, search facade | Contract agreed by week 4 (12.1) |
| 3 | The entitlement filter runs, then search and, where a rule or calculation applies, the decision-api | decide-access, search-vector, decision-api | R-13 before search; rules and calculations from SSOT only |
| 4 | The answer is assembled and every claim is grounding-checked; the domain breaker decides | generate-answer, grounding-agent, evaluate-decision | Ungrounded claims blocked; R-11 and R-12 applied |
| 5 | The answer is recorded with its trace and measures | record-answer | Traceability 100% (12.4) |

The facade contract fixes the request and response, the trace format, the error and escalation codes, and the HR360 test environment.

### 6.3 A plan or rule change reaches every answer

A benefits SME raises the change (raise-change-request); a knowledge engineer models it with test vectors and an effective date; the steward and architect review it; validate-graph and the SSOT test vectors run; it is approved and released. Because answers read the released version, the change reaches every answer as soon as the release is promoted. The target is one business day from approval.

## 7. Core ontology (NSP-01)

NSP-01 delivers four MVP1 deliverables: a benefits competency question catalog and an ORSD by week 2, the core, unifying and legal-norm ontologies at v0.5 in week 6, and the core ontology at v1.0 in stage in week 11. Title, gate, target week, discipline, owner and dependencies come from the HSGA PLM tracker; purpose, contents, acceptance and evidence are a proposed elaboration, to be adjusted before baselining.

| ID | Deliverable | Gate | Week | Discipline | Owner | Depends on |
|------|------------------------------------------|---------|------|--------------------|----------------------|-------------|
| 01.1 | Competency question catalog for benefits | M-G1 | 2 | Define · policy | KE lead | D7, A6 |
| 01.2 | Ontology requirements specification (ORSD) | M-G1 | 2 | Define · service and trust | KE lead | D7 |
| 01.3 | Core, unifying and legal-norm ontologies v0.5 released | M-G2 | 6 | Develop · knowledge | Knowledge engineers | D1, D2 |
| 01.4 | Core ontology v1.0 in stage | M-G4 | 11 | Develop · knowledge | Knowledge engineers | D1 |

### 7.1 Competency question catalog for benefits (01.1)

The catalog lists the questions the core ontology must answer for the in-scope plans. It sets the ontology's scope and is the basis for testing it.

| Aspect | Proposed |
|----------------|------------------------------------------------------------------|
| Contents | Each question in plain business language, tagged with the persona who asks it, the plan type and the concepts and data it needs; an expected answer shape and a priority per question; a flag on questions that touch advice or escalation (R-11, R-12); a trace to the gold set (07.1) so the two do not diverge |
| Acceptance | Benefits SMEs have approved the catalog; every question maps to at least one concept the ontology will define; out-of-scope questions go to the MVP2 backlog rather than being dropped |
| Evidence | Approved catalog, SME sign-off record, question-to-concept trace |
| Why it matters | The M-G2 criterion "competency questions at least 80%" is measured against this catalog |
| Main risks | R7 (SMEs busy with open enrollment and holidays), R11 (scope pull from other domains) |

### 7.2 Ontology requirements specification (01.2)

The ORSD states what the three ontologies are for, what is in and out of scope, and how success is judged. It is the first benefits ORSD and the pattern for later templates.

| Aspect | Proposed |
|----------------|------------------------------------------------------------------|
| Contents | Purpose and scope; intended users and uses (the HR360 agent and its 12 personas); the data and sources behind the ontology; the competency questions by reference to 01.1; non-functional requirements (naming and URI conventions, SHACL conformance, provenance, versioning, release through the pipeline); scope boundaries (2 to 3 plans, synthetic or de-identified data, no transactions: A1 to A3); reuse and alignment decisions for external vocabularies, including the legal norms NSP-13 will model |
| Acceptance | Reviewed by the executive sponsor, the KE lead and a benefits SME, and baselined at M-G1; later changes go through the change process (NSP-05) |
| Evidence | The ORSD with a version and an approval record |
| Main risks | A9 (open decisions closed in week 1), R11 (scope creep) |

### 7.3 Core, unifying and legal-norm ontologies v0.5 (01.3)

The first usable version of the shared foundation that the benefits ontology (07.3), the SSOT rules (NSP-02), the personas (NSP-04) and the legal norms (NSP-13) build on.

| Aspect | Proposed |
|----------------|------------------------------------------------------------------|
| Contents | The three ontologies of section 4.3, each authored in the KE Workbench, loaded to the governed RDF store and released through the pipeline with a change record |
| Acceptance | Competency question coverage at least 80%; definitions complete and SHACL conformance at 100%; release traceable, with approval recorded |
| Evidence | Release tag, pipeline run, SHACL conformance report, competency question coverage report |
| Main risks | R2 (RDF store approval slow), R3 (KE Workbench not migrated in time), R8 (same team serves the services baseline). Mitigations: a DEV-only store with synthetic data, the three KE seats prioritized, and baseline work before B-G0 limited to architecture decisions |

### 7.4 Core ontology v1.0 in stage (01.4)

The hardened core ontology HR360 runs against in the live demonstration, finished one week before M-G4 as a buffer.

| Aspect | Proposed |
|----------------|------------------------------------------------------------------|
| Contents | Revisions from the M-G2 review, M-G3 test findings and run-time queue issues; competency question gaps and SHACL issues resolved; naming and versioning stabilized and promoted into stage through the pipeline; alignment with the benefits ontology v1.0 (07.5) and SKL v1.0 (12.5) |
| Acceptance | Deployed in stage with a change record; the five M-G4 scenarios pass live against it; remaining gaps explained in the after report |
| Evidence | Stage release record, regression run against the gold set, M-G4 scenario results |
| Main risks | Late M-G3 findings compress the remaining time; R2 and D1 apply here too |

### 7.5 The pattern for the other MVP1 deliverables

The other 44 deliverables in the tracker have a title, gate, week, owner and dependencies, but no contents, acceptance or evidence. Before baselining, each should get the same five rows NSP-01 uses (contents, acceptance, evidence, why it matters, main risks). Until then, the gate criteria of section 11.2 are the acceptance test.

## 8. SSOT, validation and trust

### 8.1 The 40 SSOT items

| Kind | Items | Deliverable | Approved by |
|----------------------|----------------------|----------------|----------------------------|
| SHACL constraints | C-01 to C-12 | 02.1, enforced by validate-graph (08.1) | Knowledge engineers |
| DMN rules | R-01 to R-14, including the advice and escalation rules R-11 and R-12 and the entitlement rule R-13 | 02.2, executed by the decision-api (08.2) | Benefits and retirement SMEs |
| Calculations with test vectors | K-01 to K-08 | 02.3 | Knowledge engineers with benefits SMEs |
| Logic flows | 6 | 02.5 | Knowledge engineers |

Parameters are versioned by plan and plan year (02.4), so a rule applies the provisions of the right plan (R9). The advice and escalation policy is approved by Legal (02.6). Each item carries test vectors and an effective date, and the 40 items become the template for the full rule register.

### 8.2 Grounding and the circuit breaker

| Control | Deliverable | Gate |
|------------------------------------------------|-----------|------|
| Thresholds agreed for grounding, hallucination and MTBH | 10.1 | M-G2 |
| grounding-agent checks every claim | 10.2 | M-G3 |
| Circuit breaker configured per domain; MTBH trended | 10.3 | M-G4 |
| A forced breaker trip and reset demonstrated | 10.4 | M-G4 |

Every breaker trip is root-caused within two days. The tuned thresholds feed the breaker hierarchy for the agent fabric after MVP1.

### 8.3 Access and personas

The persona vocabulary holds the 12 HR360 personas (04.2): four worksite-employee personas, two for client HR and owners, and six for internal specialists. Naming and URI rules (04.1) apply to every IRI. The entitlement filter R-13 runs before search (04.3) through decide-access, so search never sees content the persona may not see.

## 9. Governance and operating model

### 9.1 Five governance domains

| Domain | Owner | Control | Measure |
|-------------|----------------------------|--------------------------------------------------------|---------------------------|
| Data | Data steward, Benefits | Every asset has owner, classification, source and URL; no personal data loaded | Source freshness at most 1 business day |
| Semantic | Semantic architect and council | Ontologies released at v0.5 and v1.0 with a change record for every release | Approval traceability 100% |
| Analytic | Enterprise Analytics analyst | 32 measures, gold set and rubric frozen at M-G1, Strategic Outcome scorecard | Measures live by week 9 |
| AI and trust | KE lead with Compliance | Grounding check on every claim; circuit breaker; MTBH trended; ISO 42001 and NIST AI RMF alignment | Hallucination below 2% |
| Decision | Benefits and Compliance SMEs | 40 SSOT items with test vectors and effective dates; advice and escalation policy | Policy followed 100% |

The change record template and lifecycle are in use from M-G2 (05.1). The governance council charter is drafted by week 6 and the council seated by week 8, both at B-G0 (05.2, 05.3).

### 9.2 Team

| Role | Commitment |
|----------------------------------------|------------------------------------|
| Executive sponsor | Gates, biweekly steering |
| Client lead (Enterprise Analytics) | Weekly; accepts deliverables |
| Senior semantic architect (KE lead) | Full time |
| Knowledge engineers (2) | Full time |
| Semantic services engineer | Full time |
| Data steward, Benefits | 50% |
| Benefits and retirement SMEs | 4 to 6 hours a week each |
| Compliance and Legal reviewer | 2 to 4 hours a week |
| HR360 product owner and engineer | 25% |
| Enterprise Analytics analyst | 50% |

## 10. Measurement

### 10.1 Measures

The measure model defines 32 measures, 14 at design time and 18 at run time (21.1, M-G2). They run in the Operations Workbench (21.3) and are reviewed weekly from week 6 (21.2); the full set is reported at M-G3 and M-G4. The run-time issue queue is live from week 9 (21.4). The headline targets of section 2.3 are a subset.

### 10.2 Baseline and gold set

The gold set holds 150 SME-approved questions, with the rubric frozen at M-G1 (07.1). The baseline "before" report (07.2) measures today's HR360 against it, so the M-G4 targets are set against measured values. The competency question catalog (01.1) traces to the gold set, so ontology coverage and answer accuracy are measured on the same questions.

## 11. Roadmap

### 11.1 Twelve weeks, five gates

![](media/c3.png){width="6in" height="2.87in"}

*Figure 3. The 14 contributing projects against the five gates.*

### 11.2 Gates

| Gate | Week | Name | Passed when | Deliverables |
|---------|------|--------------------|------------------------------------------------------------|--------------|
| M-G1 | 2 | Baseline | Source access in place; gold set and rubric frozen; baseline report; competency questions and ORSD approved; HR360 path confirmed | 7 |
| M-G2 | 6 | Keel released | Core, unifying, legal-norm and benefits ontologies v0.5 released; SSOT items authored and approved; measure model and thresholds agreed | 15 |
| B-G0 | 8 | Architecture | Governance council chartered and seated (shared with the SKL Semantic Services Baseline, G0) | 2 |
| M-G3 | 9 | Live in test | HR360 answers the gold set end to end in TEST with traces, grounding and the entitlement filter; measures and issue queue live | 17 |
| M-G4 | 12 | Proof of capability | SKL v1.0 in stage; five scenarios pass live; breaker trip demonstrated; after report and MVP2 recommendation | 7 |

The full register of 48 deliverables is in Addendum A.

### 11.3 Gate dates under each candidate start

Each date is the last working day of the gate's week, the convention the MVP1 tracker and the KE Roadmap app use.

| Gate | Week | Start 2 Nov 2026 (NSP-01) | Start 1 Dec 2026 (briefing, tracker) | Start 1 Feb 2027 (offline tracker, KE Roadmap app) |
|---------|------|------------------|------------------|------------------|
| M-G1 | 2 | 13 Nov 2026 | 14 Dec 2026 | 12 Feb 2027 |
| M-G2 | 6 | 11 Dec 2026 | 11 Jan 2027 | 12 Mar 2027 |
| B-G0 | 8 | 25 Dec 2026 | 25 Jan 2027 | 26 Mar 2027 |
| M-G3 | 9 | 1 Jan 2027 | 1 Feb 2027 | 2 Apr 2027 |
| M-G4 | 12 | 22 Jan 2027 | 22 Feb 2027 | 23 Apr 2027 |

Two interactions follow from the start chosen. B-G0 stands for the Baseline's G0, which the Baseline plan dates 21 December 2026; under a February start, MVP1's week 8 falls three months later, so the council must be seated for the Baseline before MVP1 asks for it. And the registry plans holon-runtime for "M3 2 Apr 2027", which matches M-G3 only under the February start.

### 11.4 Dependencies

| ID | Dependency | Owner | Needed by | If late |
|------|------------------------------------------|----------------------------|------------------|------------------------------------------|
| D1 | Approval for the RDF store | Enterprise Architecture, Security | Before week 1 | No governed graph: the keel cannot be released at M-G2 |
| D2 | KE Workbench migrated to the Insperity desktop | End-user computing, KE lead | Week 1 | Knowledge engineers cannot author inside Insperity |
| D3 | DEV instance established | Platform and cloud operations | Week 2 | Services cannot be built or tested; weeks 3 to 7 compress |
| D4 | Service layer on the agentic fabric | Semantic services engineer, Platform | Weeks 3 to 5 | Agents have nowhere to run; M-G3 at risk |
| D5 | Initial ingestion pipeline | KE lead, data engineering | Week 3; mappings by week 7 | No benefits content in the SKL |
| D6 | Outbound coupling with the HR360 agent | HR360 product owner and engineer | Path week 1; live by week 9 | No end-to-end answers: M-G3 and M-G4 fail |
| D7 | Access to business SMEs | Executive sponsor | Weeks 1 to 2, then weekly | Gold set, competency questions and rule approval slip |

The start holds only if D1 to D3 are in place by week 1.

### 11.5 Links to the other programs

MVP1 runs as its own graph in the KE Roadmap. The links to the SKL Semantic Services Baseline are recorded in the cross-program graph, not here: the shared council at B-G0, the dependencies D1 to D7 that the Baseline's tasks satisfy, and the eight pieces of work that both programs plan. The roadmap harmonization report (step 0) lists them; which program owns each shared piece is decision M1-D4.

## 12. Risks, decisions and next steps

### 12.1 Risks

| ID | Risk | L | I | Mitigation | Owner |
|------|------------------------------------------|---|---|------------------------------------------------------------|----------------------|
| R1 | Start date slips | H | H | Plan held in weeks; re-set dates in week 1; gates keep their week numbers | Executive sponsor |
| R2 | RDF store approval is slow | M | H | Submit the architecture and security review now; DEV-only store with synthetic data meanwhile | Enterprise Architecture |
| R3 | KE Workbench not migrated in time | M | M | Prioritize the three KE seats; approved virtual desktop as interim | KE lead |
| R4 | DEV instance late | M | H | Week-1 access checklist owned by the sponsor; containerized build for the first sprint | Executive sponsor |
| R5 | Agentic fabric not ready for the service layer | M | H | Ship deterministic microservices first behind the same interfaces; add agents when the fabric is ready | Platform |
| R6 | HR360 coupling path unclear | M | H | Confirm the MCP path and a test environment in week 1; facade contract by week 4 | HR360 product owner |
| R7 | Benefits SMEs busy with open enrollment and holidays | H | H | Gold set fixed by week 2; book SME hours now; use holiday weeks for build work | Executive sponsor |
| R8 | Same team serves MVP1 and the services baseline | M | M | Baseline work before B-G0 limited to architecture decisions and the benchmark | KE lead |
| R9 | Plan provisions vary by worksite client | M | M | Parameters keyed by plan and plan year; 2 to 3 plans | Benefits SME |
| R10 | Answers read as advice | L | H | Rules R-11 and R-12; Legal review of the answer policy; policy compliance 100% | Compliance |
| R11 | Scope pull from other domains | M | M | Depth fixed by scope; additions go to the MVP2 backlog | Client lead |

L is likelihood and I impact: H high, M medium, L low.

### 12.2 Decisions this document depends on

| ID | Decision | Owner | Status |
|------|------------------------------------------------------------------|----------------------|-------------|
| M1-D1 | Approve MVP1 scope, the 14-project carve-out and the five gates | Executive sponsor | Asked in the briefing |
| M1-D2 | Unblock D1 to D7, starting with the RDF store, the DEV instance and the KE Workbench | Executive sponsor, IT | Asked in the briefing |
| M1-D3 | Name the team and confirm the start date (2 Nov 2026, 1 Dec 2026 and 1 Feb 2027 all appear in the sources) | Executive sponsor | Open |
| M1-D4 | Owner of each piece of work MVP1 shares with the SKL Semantic Services Baseline, and whether B-G0 is the Baseline's G0 | KE lead, governance council | Open (harmonization step 0) |
| M1-D5 | Move the six outbound components needed at M-G3 into an MVP1 phase in the registry, or move MVP1's need | Semantic architect | Proposed here |
| M1-D6 | Add decision-api and the search facade to the registry; record assemble-answer as an alias of generate-answer | Semantic architect | Proposed here |
| M1-D7 | Commit benefits SME time for weeks 1 and 2, then 4 to 6 hours a week; name owners for the five governance domains by M-G2 | Executive sponsor | Asked in the briefing |

### 12.3 Open questions

| Question | Owner | Needed by |
|------------------------------------------------------------------|----------------------|----------------|
| Which RDF store, and where it is hosted | Enterprise Architecture | Before week 1 |
| Which agentic fabric hosts the service layer | Architecture, Platform | Week 1 |
| The 2 to 3 in-scope plans and their source systems | Benefits SME, KE lead | Week 1 |
| HR360 integration through the MCP layer, with a test environment | HR360 product owner | Week 1 |
| Baseline source for handle time and escalations | Enterprise Analytics | Week 2 |
| Circuit breaker thresholds: grounding, hallucination, MTBH | KE lead, Compliance | M-G2 |
| Owners for the five governance domains | Executive sponsor | M-G2 |
| Approver for the Baseline gates B-G1 to B-G3 | Governance council | B-G0 |
| MVP2's next domain and the agent fabric start date | Executive sponsor | M-G4 |

### 12.4 Next steps

1. Confirm the start date and the team (M1-D3); re-date the tracker and the KE Roadmap once it is set.
2. Close the week-1 questions of section 12.3 and the dependencies D1 to D3.
3. Settle M1-D5 and M1-D6 in the registry so the component plan and the program plan agree.
4. Specify the remaining 44 deliverables in the NSP-01 pattern (section 7.5) and baseline them at M-G1.
5. Agree shared-work owners with the Baseline (M1-D4) and approve the links in the cross-program graph.

## Addendum A. Deliverable register

All 48 MVP1 deliverables from the tracker, by project. Week is the baseline target week.

| ID | Project | Deliverable | Gate | Week | Owner | Depends on |
|------|--------|------------------------------------------|------|----|----------------------|-----------|
| 01.1 | NSP-01 | Competency question catalog for benefits | M-G1 | 2 | KE lead | D7, A6 |
| 01.2 | NSP-01 | Ontology requirements specification (ORSD) | M-G1 | 2 | KE lead | D7 |
| 01.3 | NSP-01 | Core, unifying and legal-norm ontologies v0.5 released | M-G2 | 6 | Knowledge engineers | D1, D2 |
| 01.4 | NSP-01 | Core ontology v1.0 in stage | M-G4 | 11 | Knowledge engineers | D1 |
| 02.1 | NSP-02 | 12 SHACL constraints authored | M-G2 | 5 | Knowledge engineers | D2, D7 |
| 02.2 | NSP-02 | 14 DMN rules approved by benefits SMEs | M-G2 | 6 | Benefits and retirement SMEs | D7, R9 |
| 02.3 | NSP-02 | 8 calculations with test vectors | M-G2 | 6 | Knowledge engineers with benefits SMEs | D7 |
| 02.4 | NSP-02 | Versioned parameters by plan and plan year | M-G2 | 6 | Knowledge engineers | A1 |
| 02.5 | NSP-02 | 6 logic flows | M-G3 | 8 | Knowledge engineers | – |
| 02.6 | NSP-02 | Advice and escalation policy (R-11, R-12) approved by Legal | M-G3 | 8 | Compliance and Legal reviewer | R10 |
| 03.1 | NSP-03 | Week-1 source access checklist complete | M-G1 | 1 | Executive sponsor | D3, A9 |
| 03.2 | NSP-03 | Source inventory and data permission for in-scope plans | M-G1 | 2 | Data steward, Benefits | A1, A2 |
| 03.3 | NSP-03 | Inbound flow configured (receive-request to register-asset) | M-G3 | 5 | Semantic services engineer | D3, D4, D5 |
| 03.4 | NSP-03 | Benefits sources ingested with provenance | M-G3 | 7 | Semantic services engineer | D5, A2 |
| 03.5 | NSP-03 | Inbound mappings complete and reviewed | M-G3 | 7 | Knowledge engineers, data steward | D5, D7 |
| 04.1 | NSP-04 | Naming and URI rules | M-G2 | 3 | Senior semantic architect | – |
| 04.2 | NSP-04 | Persona vocabulary with the 12 HR360 personas | M-G2 | 6 | Knowledge engineers | – |
| 04.3 | NSP-04 | Entitlement filter (R-13) applied before search | M-G3 | 8 | Semantic services engineer | D4 |
| 05.1 | NSP-05 | Change record template and change lifecycle in use | M-G2 | 4 | KE lead | – |
| 05.2 | NSP-05 | Governance council charter drafted | B-G0 | 6 | Executive sponsor | A7 |
| 05.3 | NSP-05 | Governance council seated | B-G0 | 8 | Executive sponsor | A7 |
| 06.1 | NSP-06 | Payroll deduction and compensation concepts (reference slice) | M-G3 | 7 | Knowledge engineers | D7 |
| 07.1 | NSP-07 | Gold set: 150 SME-approved questions, rubric frozen | M-G1 | 2 | Benefits SMEs, Enterprise Analytics analyst | D7, A6, R7 |
| 07.2 | NSP-07 | Baseline "before" report | M-G1 | 2 | Enterprise Analytics analyst | A9 |
| 07.3 | NSP-07 | Benefits domain ontology v0.5 for 2 to 3 plans | M-G2 | 6 | Knowledge engineers | D1, D2, A1 |
| 07.4 | NSP-07 | Benefits vector partition | M-G3 | 8 | Semantic services engineer | D3, D5 |
| 07.5 | NSP-07 | Benefits ontology v1.0 in stage | M-G4 | 11 | Knowledge engineers | D1 |
| 08.1 | NSP-08 | validate-graph with shapes C-01 to C-12 | M-G2 | 6 | Semantic services engineer | D1, D3 |
| 08.2 | NSP-08 | decision-api for rules R-01 to R-14 and calculations K-01 to K-08 | M-G3 | 9 | Semantic services engineer | D3, D4 |
| 10.1 | NSP-10 | Circuit breaker thresholds agreed (grounding, hallucination, MTBH) | M-G2 | 6 | KE lead, Compliance | – |
| 10.2 | NSP-10 | Grounding-agent checks every claim | M-G3 | 9 | Semantic services engineer | D4 |
| 10.3 | NSP-10 | Per-domain circuit breaker configured; MTBH trended | M-G4 | 10 | KE lead | D4 |
| 10.4 | NSP-10 | Forced breaker trip and reset demonstrated | M-G4 | 12 | KE lead | – |
| 12.1 | NSP-12 | Search facade contract agreed with HR360 | M-G3 | 4 | HR360 product owner | D6, R6 |
| 12.2 | NSP-12 | resolve-persona and classify-intent services | M-G3 | 8 | Semantic services engineer | D4 |
| 12.3 | NSP-12 | HR360 answers the gold set end to end in test | M-G3 | 9 | Semantic services engineer, HR360 engineer | D4, D6 |
| 12.4 | NSP-12 | Answer trace as PROV-O; traceability 100% in test | M-G3 | 9 | Semantic services engineer | – |
| 12.5 | NSP-12 | SKL v1.0 with HR360 in stage | M-G4 | 11 | Platform operator | D6 |
| 12.6 | NSP-12 | Five demonstration scenarios pass live | M-G4 | 12 | KE lead, HR360 product owner | D6 |
| 12.7 | NSP-12 | After report and MVP2 recommendation | M-G4 | 12 | KE lead, client lead | – |
| 13.1 | NSP-13 | Benefits legal norms (ERISA, ACA, COBRA, Section 125) modeled | M-G2 | 6 | Compliance and Legal reviewer | D7 |
| 15.1 | NSP-15 | HR360 integration path through the MCP layer confirmed, with test environment | M-G1 | 1 | HR360 product owner | D6, A4 |
| 15.2 | NSP-15 | Workday / HRScale benefits feed specified | M-G2 | 3 | Data steward, Benefits | D5 |
| 16.1 | NSP-16 | Client and plan-sponsorship concepts | M-G2 | 6 | Knowledge engineers | – |
| 21.1 | NSP-21 | Measure model: 32 measures defined (14 design-time, 18 run-time) | M-G2 | 5 | Enterprise Analytics analyst | – |
| 21.2 | NSP-21 | Weekly measure review running | M-G3 | 6 | Client lead | – |
| 21.3 | NSP-21 | Operations Workbench measures live | M-G3 | 9 | Enterprise Analytics analyst | D3 |
| 21.4 | NSP-21 | Run-time issue queue live | M-G3 | 9 | Platform operator | – |
