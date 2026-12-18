# Processing Semantic Services Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | Processing Semantic Services: solution architecture and program plan |
| Program | Processing Semantic Services, one of four Semantic Services programs under the SKL Semantic Services Baseline in the KE Roadmap |
| Version | 1.0 Draft, 17 December 2026 |
| Sources | Processing Semantic Services: Design (3 Dec 2026); SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026), section 4. Both in the `Semantic Services` folder |
| Governed by | HSGA v6.1 and the Semantic Governance Guide v2.4, through the Design Frameworks document |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`) |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Program plan | Section 8 is the program's plan. KE Roadmap's project intake reads it, and Reload from source rebuilds the program from it |
| Status of estimates | The source design has work packages and dependencies but no durations or dates. The weeks in section 8 are planning estimates proposed here, to be replaced by the team's |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First issue: the processing design and the Frameworks processing tier brought into the layout of the C&DI Solution Architecture v3.0, with the registry components and a delivery plan the KE Roadmap loads |

### 1.3 How this program sits under the baseline

The Frameworks document's processing tier (candidates, match and triage, lexicon, review and release) is planned in the SKL Semantic Services Baseline as its processing workstream (W4) and review workstream (W5); this program does not duplicate it. This program carries what the processing design adds on top: policy mapping and applicability, cross-reference, impact analysis, measurement, and tenancy and access, delivered first as the prototype slice the outbound prototype consumes. It waits for the baseline's G0 (contracts published) and depends on outbound and baseline items recorded as proposed links in section 8.

## 2. Executive summary

### 2.1 Purpose

Processing sits between inbound ingestion and outbound answering. It maps what was ingested to the SKL, works out what applies to whom, measures the result, and decides who may see it.

### 2.2 The answer: reuse first

Each processing function is assigned to an existing service or agent. A function is delivered as an SSOT item, a contract field, a taxonomy value, a governed query template, a parameter, a measure or a screen before any new service, agent or store is considered. Only one judgment call needs a new component: obligation classification and monitoring (decision CD-35).

| Processing function | Carried by | Style | New component? |
|------------------------------|------------------------------------------------|----------------------|----------------|
| Policy mapping | The mapping graph and map-to-holons, with mapping records scored by confidence and routed to a steward below threshold | Microservice, no model calls | No |
| Policy cross-reference | Governed query templates over the governance graph | Query templates, not code | No |
| Policy impact analysis | impact-agent over the governance and mapping graphs | Agent with closed allowed actions | No |
| Obligation classification and monitoring | compliance-monitoring-agent | Agent | Decision CD-35 |
| Measurement | Event topics, the measure model in the SKL, record-answer | Events and measures | No |
| Tenancy and access | Tenant tag on every record, entitlement scope from resolve-persona, the policy enforcement point | Parameters and SSOT items | No |
| Learning from flags | learning-agent with human approval before anything is learned | Agent | No |

![](media/pr.png){width="6in" height="3.13in"}

*Figure 1. Processing: six flows between inbound and outbound.*

## 3. Scope

In scope: policy mapping, policy cross-reference, policy impact analysis, measurement, and tenancy and access. Out of scope: ingestion pipelines for documents, policies, regulations and standards, which are inbound; answering, which is outbound; and the lexicon, review and release pipeline, which the baseline plans.

## 4. Conceptual architecture

### 4.1 Flows

Processing follows the inbound roadmap's pattern: services communicate through CloudEvents on the event bus with a claim check for large payloads and an idempotency key; microservices make no model calls; agents act only within a closed list of allowed actions, with a confidence threshold and an escalation path.

| Flow | Arrives from | Processing step | Writes to | Leaves to |
|------|----------------------|------------------------------------------|----------------------|----------------------|
| 1 | Inbound: a policy, regulation or standard record with provenance | Map to SKL concepts; score each mapping; route low confidence to a steward | Mapping graph | Steward queue, then published mapping |
| 2 | Published mapping | Cross-reference by clause, rule, jurisdiction, tenant, gaps and conflicts | Governance graph (query results, not new stores) | Outbound serve-graph; dashboards |
| 3 | A change to a source or rule | Impact analysis: which rules, answers, tenants and personas are affected | Change record | Reviewers; release pipeline |
| 4 | Client agreement and worksite facts | Applicability: what applies to this client, what the agreement allocates | decision-api inputs | Outbound decision-api |
| 5 | Every service's events | Measurement: compute each measure, version its formula | Measure observations | Dashboards; breaker; chain trust |
| 6 | An identity and a tenant | Tenancy and access: derive entitlement scope; log every allow or deny | Decision events | Every service |

The six flows use existing stores: the mapping graph, the governance graph and the event topics. Processing has no store of its own.

### 4.2 Fit with the Frameworks processing tier

The Frameworks tier runs eight stages (route, candidates, match and triage, map, write to draft, review, validate the release, release) under gates PR-G1 Triaged, PR-G2 Decided, PR-G3 Release valid, PR-G4 Core untouched and PR-G5 Verdict. Policy mapping uses the same map stage (propose-mapping, then register-mapping after a person approves), and a learned change leaves processing only as a change request.

## 5. System architecture

### 5.1 Mapping and applicability

Each ingested obligation is mapped to an SKL concept with a confidence score; mappings below threshold go to a steward before promotion. The reference model is the pes: ontology (BFO-aligned, jurisdictions as places, requirements with deontic modality, duties allocated per client agreement); the isp-* design supplies the domain split and the path from rules to SHACL and the decision-api.

For a client, the decision-api derives the standards that apply. Inference alone over-includes: for the 38-employee Chicago bakery in the test run it infers 29 standards, of which 22 apply. Five steps give the right set:

| Step | Rule | SSOT item |
|------|------------------------------------------------------------------|-----------|
| 1 | Infer candidate standards from the jurisdiction chain and client attributes | DEC-04 |
| 2 | Drop rescinded standards, and standards preempted or displaced by a higher or local rule | DEC-05 |
| 3 | Drop standards whose headcount floor the client is below | DEC-04 |
| 4 | Where several remain on one subject, apply the most protective | DEC-05 |
| 5 | Compare the remaining requirements with the client agreement's allocation; list the unallocated | DEC-04 |

Step 2 before step 4 corrects the earlier most-protective-wins rule (GOV-009), which was wrong for preemption and displacement.

### 5.2 Cross-reference and impact

The five cross-reference templates (by clause, by rule, by jurisdiction, by tenant, and gaps and conflicts) are governed queries, not services. Conflicts older than 30 days are counted by N_conf. Before a change ships, impact-agent reports the rules, answers, tenants and personas it touches; the agent reports and a person approves.

### 5.3 Measurement

Measurement turns the events every service already emits into the 73 measures in the SSOT catalog. Each measure is emitted as an event by the check that computes it and is an individual of the measure model in the SKL with a versioned formula. Proportions carry a Wilson 95% interval; a link passes for a conversation only when its three measures meet target; chain trust T is the product of the ten link scores per persona and channel; the hallucination rate runs on a u-chart, and a point outside the limits starts root cause within two days.

### 5.4 Tenancy and access

| Rule | Statement | SSOT item | Failure |
|--------------------|------------------------------------------------------------|-----------|-----------|
| Tenant tag | Every stored and returned result carries a tenant tag | DAT-08 | Hard gate |
| Fail closed | A request without a resolvable tenant and persona is refused | DAT-08, SEM-01 | HALT |
| Entitlement scope | Retrieval and computation see only resources the persona is entitled to for this tenant | DEC-01 | HALT on deny |
| Decision logging | Every call to entitled resources has an allow or deny event | DEC-14 | Measure p_dec |
| Label isolation | Cross-tenant label results 0; customer-driven triples in the core 0 | SEM-03, SEM-04 | Release blocked |
| Minimization | Personal-data fields retrieved are used or not retrieved (90% or more) | DAT-09 | T-P2 below target |

A cross-tenant result is the one failure that sets a chain link to zero, so tenancy tests run on every release and on a labelled sample weekly.

### 5.5 Contracts and SSOT dependencies

Each processing service publishes one input event and one output event as a CloudEvents envelope with an idempotency key and a claim check. Mapping records carry source, version, confidence and reviewer; measure observations carry the formula version. Mapping reads SEM-01, SEM-02, SEM-05 to SEM-08 and DAT-06, DAT-07, DAT-10; applicability and impact read DEC-02 to DEC-05 and ANA-01, ANA-04; measurement reads every item's measure tag plus AI-08, AI-09, AI-10, AI-14 and AI-15; tenancy reads DAT-08, DAT-09, DEC-01 and DEC-14.

### 5.6 Components

Components the delivery plan names, from the KE Semantic Services agent registry. The registry phase is the phase the registry plans the component in.

| Component | Tier | Type | Delivered in | Registry phase |
|------------------------|----------|-----------|--------------|--------------------------|
| schema-registry | Common | Foundation | PS-0.1 | Phase 0, Foundations, G0 21 Dec 2026 |
| validate-graph | Inbound | Microservice | P-1 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| map-to-holons | Outbound | Microservice | P-3 | Later, outbound serving (after G3) |
| propose-mapping | Processing | Microservice | P-3 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| register-mapping | Processing | Microservice | P-3 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| query-graph | Outbound | Microservice | P-4 | Later, outbound serving (after G3) |
| impact-agent | Processing | Agent | P-7 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |
| record-answer | Outbound | Microservice | P-5 | Later, outbound serving (after G3) |
| decide-access | Common | Microservice | P-6 | Phase 0, Foundations, G0 21 Dec 2026 |
| resolve-persona | Outbound | Microservice | P-6 | Later, outbound serving (after G3) |
| materialize-inferences | Processing | Microservice | PS-2.1 | Phase 2, Normative routes & Loop 1, G2 3 May 2027 |

Not in the registry under these names; loading the program records them as component requests for the Semantic Services workbench:

| Proposed component | Delivered in |
|--------------------|--------------|
| compliance-monitoring-agent | PS-0.2 |
| decision-api | P-2 |

The decision-api is also proposed for MVP1 (deliverable 08.2), and the SKL Downstream Integration program calls it as the policy-answer tool, so one registry entry should serve all three.

## 6. Measures

| Measure | What it shows |
|------------------------------------------------|------------------------------------------------------------|
| PM-01 to PM-05 | Mapping coverage, citation, backlog age, lead time and open conflicts |
| N_conf | Conflicts older than 30 days |
| PM-04, G-X3 | Regulatory lead time; policy change lead time |
| N_xt, p_dec | Cross-tenant results (target 0); decision logging (target 100%) |
| p_route | Low-confidence mappings routed to a steward within one business day (target 100% on test items) |
| T | Chain trust per persona and channel |

## 7. Prototype scope

The prototype needs only the slice of processing that outbound consumes: one tenant's applicability decision, a measure harness, and tenancy tests. Mapping and impact analysis run on a hand-loaded sample before inbound automation exists. The applicability counts in the source come from a regex-based parse of the Turtle files, since no OWL reasoner was available, so P-2's acceptance is re-run with a reasoner (PS-2.1).

## 8. Program plan

This section is the program's plan in the KE Roadmap. It has no requested start: the program is queued and starts the Monday after the baseline's G0 is forecast to pass, after the year-end pause. The weeks are proposed estimates.

#### Program record

| Field | Value |
|-------|-------|
| Program ID | processing-semantic-services |
| Name | Processing Semantic Services |
| Short name | Processing |
| Folder | Processing Semantic Services |
| Definition | Maps what inbound registers to the SKL, works out what applies to whom, measures the result and decides who may see it; prototype slice for the Virtual Team Workbench. |
| Requested start | none (queued) |
| Queue priority | 30 |
| Planned pauses | 2026-12-21 to 2027-01-03 |
| Starts after | skl-services-baseline:gate:G0 |

#### Tracks

| Track ID | Track | Owner |
|----------|-------|-------|
| GV | Contracts and decisions | Semantic architect |
| PM | Policy mapping and applicability | Knowledge engineers |
| XR | Cross-reference and impact | Knowledge engineers |
| MS | Measurement | Enterprise Analytics analyst |
| TA | Tenancy and access | Semantic engineers |

#### Phases

| Phase ID | Phase | Outcome |
|----------|-------|---------|
| PH0 | Contracts | Each processing service's input and output events, and decision CD-35, agreed |
| PH1 | Prototype slice | Policy model, applicability, mapping records, cross-reference and impact on a hand-loaded sample |
| PH2 | Measured slice | Measure harness and tenancy tests against the outbound prototype |

#### Gates

| Gate ID | Gate | Passes when | Target date |
|--------|----------------|--------------------------------------------------|------------|
| G0 | Contracts agreed | One input and one output event per processing service as a CloudEvents envelope with idempotency key and claim check; mapping records and measure observations specified; CD-35 decided | – |
| G1 | Prototype slice | P-1 to P-4 and P-7 pass their acceptance tests on the four example clients and the hand-loaded sample | – |
| G2 | Measured slice | P-5 computes chain trust T per persona on the gold set; P-6 shows N_xt = 0 and p_dec = 100%; P-2 re-run with an OWL reasoner | – |

#### Delivery plan

Weeks are working weeks. Requires lists the deliverables that must finish first.

| ID | Deliverable | Phase | Track | Gate | Weeks | Requires | Owner | Components |
|-------|----------------------------------|------|------|------|------|----------|--------------|----------------------|
| PS-0.1 | Processing service contracts: input and output events, mapping record and measure observation fields | PH0 | GV | G0 | 1 | – | Semantic architect | schema-registry |
| PS-0.2 | Decision CD-35: compliance-monitoring-agent for obligation classification and monitoring | PH0 | GV | G0 | 1 | – | Governance council | compliance-monitoring-agent |
| P-1 | Load the policy model: pes: standards and requirements for the four example clients; SHACL shapes for allocation completeness, addressee, status and effective dates | PH1 | PM | G1 | 2 | PS-0.1 | Knowledge engineers | validate-graph |
| P-2 | Applicability logic in the decision-api: infer, drop rescinded and displaced, drop below headcount, most protective, list unallocated | PH1 | PM | G1 | 2 | P-1 | Semantic engineers | decision-api |
| P-3 | Mapping records with confidence and a steward queue on a hand-loaded sample | PH1 | PM | G1 | 2 | P-1 | Semantic engineers | map-to-holons, propose-mapping, register-mapping |
| P-4 | Cross-reference templates as governed queries: by clause, rule, jurisdiction, tenant, gaps and conflicts | PH1 | XR | G1 | 1 | P-3 | Knowledge engineers | query-graph |
| P-7 | Impact report on one rule change over the sample | PH1 | XR | G1 | 1 | P-3 | Semantic engineers | impact-agent |
| P-5 | Measure harness: events in, formulas versioned, Wilson intervals, link scores, chain trust T | PH2 | MS | G2 | 2 | PS-0.1 | Enterprise Analytics analyst | record-answer |
| P-6 | Tenant tag and entitlement tests | PH2 | TA | G2 | 1 | PS-0.1 | Semantic engineers | decide-access, resolve-persona |
| PS-2.1 | P-2 acceptance re-run with an OWL reasoner | PH2 | PM | G2 | 1 | P-2 | Knowledge engineers | materialize-inferences |

#### Links to other programs

Proposed links, recorded in the cross-program graph when the program is loaded. A link to a program that is not loaded is left out until it is.

| Kind | This program | Other program | Note |
|------------|------------------|------------------------------|------------------------------|
| satisfies | deliverable:P-5 | outbound-semantic-services:deliverable:O-10 | The measure harness reads record-answer's trace and measure events |
| satisfies | deliverable:P-6 | outbound-semantic-services:deliverable:O-1 | Tenancy tests need the search-gateway that fails closed |
| satisfies | deliverable:P-6 | outbound-semantic-services:deliverable:O-2 | Tenancy tests need resolve-persona and the entitlement scope |
| partly-satisfies | deliverable:P-6 | skl-services-baseline:deliverable:W8-05 | Policy decision service and enforcement points |
| satisfies | deliverable:P-1 | skl-services-baseline:deliverable:W2-01 | A graph store to load the policy model into (sandbox) |

## 9. Decisions, risks and next steps

### 9.1 Decisions and open questions

| ID | Item | Owner (proposed) | Status |
|------|------------------------------------------------------------------|----------------------|-----------|
| CD-35 | Add compliance-monitoring-agent for obligation classification and monitoring, the one judgment call | Governance council | Open |
| Q1 | Counsel review of the answer ceilings before P-2 results reach a customer-facing answer | Compliance | Open |
| Q2 | Which jurisdictions and standards come first, and which standards are licensed | Compliance, KE lead | Open |
| Q3 | Whether municipal monitoring starts at launch | Compliance | Open |
| Q4 | Where client department structures come from and how often they change | Data steward | Open |
| Q5 | Persona and job ownership (who owns the catalog, who releases changes), carried from HSGA | Executive sponsor | Open |
| SS-2 | Register the decision-api once, for processing, outbound and MVP1 | Semantic architect | Proposed |

### 9.2 Risks

| Risk | Mitigation |
|--------------------------------------------------|------------------------------------------------------------|
| Inference over-includes standards (29 inferred, 22 apply) | The five-step applicability rule, with preemption and displacement before most-protective |
| Applicability counts were checked without a reasoner | PS-2.1 re-runs P-2's acceptance with an OWL reasoner |
| P-5 and P-6 wait on outbound O-1, O-2 and O-10 | Links in the cross-program graph show the slack; start P-1 to P-4 first |
| A cross-tenant result | Tenancy tests on every release and weekly on a labelled sample |

### 9.3 Next steps

1. Load this program in KE Roadmap (Project intake) and approve or reject its proposed links.
2. Replace the estimated weeks with the team's estimates in this document, then Reload from source.
3. Take CD-35 to the council and register the decision-api (SS-2).
