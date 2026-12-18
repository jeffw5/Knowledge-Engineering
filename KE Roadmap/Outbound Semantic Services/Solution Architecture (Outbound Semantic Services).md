# Outbound Semantic Services Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | Outbound Semantic Services: solution architecture and program plan |
| Program | Outbound Semantic Services, one of four Semantic Services programs under the SKL Semantic Services Baseline in the KE Roadmap |
| Version | 1.0 Draft, 17 December 2026 |
| Sources | Outbound Semantic Services: Design (3 Dec 2026); SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026), section 5. Both in the `Semantic Services` folder |
| Governed by | HSGA v6.1 and the Semantic Governance Guide v2.4, through the Design Frameworks document |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`) |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Program plan | Section 8 is the program's plan. KE Roadmap's project intake reads it, and Reload from source rebuilds the program from it |
| Status of estimates | The source design has work packages and dependencies but no durations or dates. The weeks in section 8 are planning estimates proposed here, to be replaced by the team's |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First issue: the outbound design and the Frameworks outbound tier brought into the layout of the C&DI Solution Architecture v3.0, with the registry components and a delivery plan the KE Roadmap loads |

### 1.3 How this program sits under the baseline

Outbound has two halves. Publishing (decide who is concerned, project, validate, publish, reconcile, roll back) is planned in the SKL Semantic Services Baseline as its outbound publishing workstream (W6), with Visier as the first target, and in the SKL Downstream Integration program for Snowflake, Cortex and LangSmith. This program carries the other half: serving answers through the twelve-step request path, delivered first as a prototype for an internal, advisory pilot. The registry plans these serving components for after the baseline's G3, while MVP1 needs several of them for HR360; the overlaps with MVP1 are recorded as proposed same-work links in section 8.

## 2. Executive summary

### 2.1 Purpose

Outbound semantic services turn a person's question into a governed, cited answer through four parts of HSGA that already exist: front doors, the context engine, the governance spine and the SKL. This design adds no service; it fixes each service's contract so a prototype can be built, tested against the measures in the SSOT catalog, and extended by SSOT items rather than code.

### 2.2 The answer: one path for every channel

Every channel runs the same twelve steps. Swapping a model, store, channel or approval tool changes one step's implementation and none of the contract. A conversation passes through the twelve steps once per turn, with the dialogue state carried between turns.

![](media/ou.png){width="6in" height="2.8in"}

*Figure 1. Outbound: the twelve-step request path.*

| Outbound part | Services it already holds | Measures that test it |
|--------------------|------------------------------------------------------------|----------------|
| Front doors | search-gateway, assemble-answer, generate-answer, serve-tools (MCP), serve-graph | Links 1, 8, 10 |
| Context engine | resolve-persona, reverse-engineer-prompt, map-to-holons, map-to-jobs, score-relevancy, assemble-context, rank-context | Links 2, 3, 4, 7 |
| Governance spine | decision-api, RDSG stages 0 to 6, AI circuit breaker, human hold | Links 5, 6, 8, 9 |
| SKL | Core, domains, lexicons, mapping graphs, governance graph | Links 4, 5, 6 |
| Telemetry | record-answer, event topics, PROV-O trace | Link 10; all measures |

## 3. Scope

In scope: receiving a prompt from any channel, resolving who is asking and what they mean, retrieving entitled evidence, computing governed figures, drafting, checking, releasing or holding the answer, recording the trace, and learning from a flag. Multi-turn dialogue and the policy-answer ceiling ride on the same path. Out of scope: inbound ingestion and processing, which have their own designs; the consumer applications (Compass, Copilot, vendor assistants), which sit above the front doors; and publishing to targets, which the baseline and the SKL Downstream Integration program plan.

Reuse rule: a capability is delivered, in order of preference, as an SSOT item, a contract field, a lexicon or taxonomy value, a governed query template, a parameter, or a screen. A new service, agent or store is the last resort and needs a recorded decision.

## 4. Conceptual architecture

### 4.1 The twelve-step contract

| Step | What happens | Service | What can change without touching the rest |
|-------------|------------------------------------------|------------------------|------------------------------|
| 1 Receive | Prompt, identity and tenant arrive; fail closed | search-gateway; tenancy and access | New channels plug into the same gateway |
| 2 Persona | Set persona; derive entitlement scope | resolve-persona | The identity provider |
| 3 Terms | Split the prompt; resolve terms through labels and the mapping graph | reverse-engineer-prompt, map-to-holons | Vocabulary, landed once in the SKL |
| 4 Job | Match job, step and outcome; clarify; flag advice and escalation | map-to-jobs | The job and outcome catalog |
| 5 Retrieve | Entitled retrieval: filter, search by meaning, resolve to source | Mapping graph; content and systems of record | Sources, rebound by the mapping graph |
| 6 Compute | Rules, calculations and metrics, with versions | decision-api | Calculation engines |
| 7 Rank | Rank context; send the context package and directive | score-relevancy, assemble-context, rank-context | Ranking method |
| 8 Draft | The answer agent drafts with citations | generate-answer | The model |
| 9 Check | Guardrails, then grounding, then scores | AI circuit breaker | Guardrail tooling |
| 10 Verdict | PASS, COMPLY, FREEZE or HALT | RDSG stages; human hold | Approval workflow |
| 11 Record | PROV-O trace and events | record-answer; governance graph | Storage |
| 12 Learn | A user flag enters review; nothing is learned without approval | Human spine | Review tooling |

### 4.2 Design rules from the Frameworks outbound tier

Released knowledge only: no outbound service reads a draft, a staging partition or an unreviewed mapping. The facade chooses graphs from the caller's tenant and persona and the catalog. Entitlements filter first and persona tailors second. Rules run where they are compiled. Degrade, do not guess: when no governed source supports an answer, return search results or a clarifying question. Gates OUT-G1 Released, OUT-G2 Entitled, OUT-G5 Traceable and OUT-G6 Verdict apply to every answer.

## 5. System architecture

### 5.1 Front doors

| Front door | Serves | Contract notes |
|----------------|----------------------------------------|------------------------------------------------|
| search-gateway | Every channel's entry; search by meaning | Fails closed on missing tenant; 2 s P95 for search (RT-14) |
| assemble-answer | Answers built from retrieved facts and decision results | Never computes a figure; calls decision-api |
| generate-answer | Generated prose from the same package | Model is replaceable; the breaker holds the bar |
| serve-tools (MCP) | SKL tools to agents and vendor assistants | Agent identity recorded; honours verdicts and human hold |
| serve-graph | Governed definitions to consuming tools | Read-only; vendor tools consume SKL definitions here |

Contract v2 adds the dialogue fields conversation_id, turn, prior_request_id, carried, refinements, assumptions, pinned and dialogue_act. They are optional on turn 1, so a single-shot caller works unchanged. Every channel must return the same facts, citations and verdict for the same question (P_par at least 99%).

### 5.2 Context engine

The context engine answers the five rights (persona, context, meaning, jobs and outcomes, content) before anything is retrieved. Each service emits the score r_k that the breaker's Dr consumes, so asking "do we know enough?" is one calculation. Three behaviours live in SSOT items rather than code: clarification asks one question naming candidates with definitions (SEM-11); carryover resolves references across turns to an antecedent that agrees in type, scope and tenant (SEM-10); and the answer ceiling is computed before drafting (DEC-09). Whether the context package equals the Requirement Context Bundle that RDSG stage 0 assembles is open in HSGA (D17); this design treats them as one bundle.

### 5.3 Governance spine

| Stage | Question | If it fails |
|----------------------|------------------------------------------------|------------------------|
| 0 Context (RCB) | Do we know enough to judge this? | HALT, or one clarifying question |
| 1 Structure (SHACL) | Is the request and data well formed? | HALT |
| 2 Time (SWRL) | Are rules and facts in force at the as-of date? | FREEZE while a rule is pending review or evidence is stale |
| 3 Policy (PEP) | Is this person allowed this, for this company? | HALT on deny |
| 4 Human hold (UCA) | Does this need a person first? | FREEZE until approved |
| 5 Directive | What may the agent say, and how? | COMPLY |
| 6 Facade | What does the person see? | COMPLY, or HALT if it cannot be shown safely |

### 5.4 Answer modes and the ceiling

| Mode | What the answer does | Agent may draft |
|----------------|------------------------------------------------|------------------------|
| M1 Cite | States what the law or policy says, with its citation | Yes |
| M2 Explain | General information on how it works | Yes |
| M3 Apply | Runs the governed rule on the asker's own facts | Yes, if the rule is determinate; never for a prospect |
| M4 Interpret | Gives a legal reading | Never; always a person |

The ceiling is the lowest cap set by relationship stage, the client service agreement's allocation of the duty, consequence, determinacy and source trust (DEC-09). This is a design for counsel to confirm, not legal advice. The prototype runs M1 and M2 answers only and stubs step 6.

### 5.5 Components

Components the delivery plan names, from the KE Semantic Services agent registry. The registry phase is the phase the registry plans the component in.

| Component | Tier | Type | Delivered in | Registry phase |
|------------------------|----------|-----------|--------------|--------------------------|
| search-gateway | Outbound | Microservice | OS-0.1, O-1 | Later, outbound serving (after G3) |
| decide-access | Common | Microservice | O-1 | Phase 0, Foundations, G0 21 Dec 2026 |
| resolve-persona | Outbound | Microservice | O-2 | Later, outbound serving (after G3) |
| write-labels | Processing | Microservice | O-3 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| resolve-label | Outbound | Microservice | O-3 | Phase 1, Pilot routes, G1 8 Mar 2027 |
| reverse-engineer-prompt | Outbound | Microservice | O-4 | Later, outbound serving (after G3) |
| map-to-holons | Outbound | Microservice | O-4 | Later, outbound serving (after G3) |
| map-to-jobs | Outbound | Microservice | O-5 | Later, outbound serving (after G3) |
| classify-intent | Outbound | Microservice | O-5 | Later, outbound serving (after G3) |
| search-vector | Outbound | Microservice | O-6 | Later, outbound serving (after G3) |
| query-graph | Outbound | Microservice | O-6 | Later, outbound serving (after G3) |
| retrieve-context | Outbound | Microservice | O-6 | Later, outbound serving (after G3) |
| score-relevancy | Outbound | Microservice | O-7 | Later, outbound serving (after G3) |
| assemble-context | Outbound | Microservice | O-7 | Later, outbound serving (after G3) |
| rank-context | Outbound | Microservice | O-7 | Later, outbound serving (after G3) |
| outbound-orchestration-agent | Outbound | Agent | O-7, O-11 | Later, outbound serving (after G3) |
| generate-answer | Outbound | Microservice | O-8 | Later, outbound serving (after G3) |
| evaluate-decision | Common | Microservice | O-9 | Phase 0, Foundations, G0 21 Dec 2026 |
| grounding-agent | Outbound | Agent | O-9 | Later, outbound serving (after G3) |
| audit-answer | Outbound | Microservice | O-9 | Later, outbound serving (after G3) |
| record-answer | Outbound | Microservice | O-10 | Later, outbound serving (after G3) |
| record-evidence | Common | Microservice | O-10 | Phase 3, Operational routes & scale, G3 24 May 2027 |

## 6. Channels, personas and service levels

The roadmap's three storyboard cases set the first personas and channels: a worksite employee on the mobile app, a client leader in the client portal, and an Insperity specialist in the service console. Reach widens in five phases, each gated by a chain-trust threshold; the first gate is chain trust of 90% or more with zero cross-tenant results. Search answers in 2 s and assembled answers in 8 s at the 95th percentile (RT-14, T-L4); availability is 99.9% or more (T-L1).

## 7. SSOT dependencies

Outbound reads items from all five pillars: DAT-03, DAT-04, DAT-06, DAT-08 and DAT-09 for evidence and tenancy; ANA-02 and ANA-05 to ANA-08 for computed figures and benchmark limits; SEM-01 to SEM-12 for meaning and dialogue; AI-03 to AI-15 for the breaker and chain trust; DEC-01 to DEC-12 for holds, policy and the answer ceiling. The prototype needs the subset each work package names.

## 8. Program plan

This section is the program's plan in the KE Roadmap. It has no requested start: the program is queued and starts the Monday after the baseline's G0 is forecast to pass, after the year-end pause. The weeks are proposed estimates; the work packages, dependencies and acceptance tests are the design's, with one addition: O-12 also waits for O-9, because chain trust needs links 8 and 9 measured.

#### Program record

| Field | Value |
|-------|-------|
| Program ID | outbound-semantic-services |
| Name | Outbound Semantic Services |
| Short name | Outbound |
| Folder | Outbound Semantic Services |
| Definition | Turns a person's question into a governed, cited answer through the front doors, the context engine, the governance spine and the SKL; prototype for an internal, advisory pilot. |
| Requested start | none (queued) |
| Queue priority | 25 |
| Planned pauses | 2026-12-21 to 2027-01-03 |
| Starts after | skl-services-baseline:gate:G0 |

#### Tracks

| Track ID | Track | Owner |
|----------|-------|-------|
| GV | Contracts and decisions | Semantic architect |
| FD | Front doors | Semantic engineers |
| CE | Context engine | Semantic engineers with knowledge engineers |
| GS | Governance spine | KE lead with Compliance |
| TL | Telemetry and dialogue | Enterprise Analytics analyst |

#### Phases

| Phase ID | Phase | Outcome |
|----------|-------|---------|
| PH0 | Contracts | Twelve-step contract and v2 fields published; first source and persona chosen |
| PH1 | Retrieval and context | Entitled retrieval over one source with the context engine scoring every turn |
| PH2 | Governed answer | Cited drafts through the breaker and RDSG stages, with the PROV-O trace |
| PH3 | Measured dialogue | Dialogue state across turns and the measure harness on the gold set |

#### Gates

| Gate ID | Gate | Passes when | Target date |
|--------|----------------|--------------------------------------------------|------------|
| G0 | Contracts agreed | The twelve-step contract, contract v2 fields and verdicts published; first source, persona and gold set chosen | – |
| G1 | Retrieval and context | O-1 to O-7 pass: N_xt = 0, p_res at least 99.9%, G-S1 at least 90%, p_term at least 98%, p_int at least 95%, p_prov = 100%, r_k on every turn | – |
| G2 | Governed answer | O-8 to O-10 pass: every fact cited; G at least 98% with hard gates tested; p_trace = 100% | – |
| G3 | Measured dialogue | O-11 and O-12 pass: carryover on a scripted set; chain trust T computed per persona on the gold set | – |

#### Delivery plan

Weeks are working weeks. Requires lists the deliverables that must finish first.

| ID | Deliverable | Phase | Track | Gate | Weeks | Requires | Owner | Components |
|-------|----------------------------------|------|------|------|------|----------|--------------|----------------------|
| OS-0.1 | Twelve-step contract, contract v2 dialogue fields and verdicts published | PH0 | GV | G0 | 1 | – | Semantic architect | search-gateway |
| OS-0.2 | First source and persona for the prototype, and which gold set (HSGA D23) | PH0 | GV | G0 | 1 | – | KE lead | – |
| O-1 | search-gateway with v2 contract fields; fails closed on missing tenant | PH1 | FD | G1 | 1 | OS-0.1 | Semantic engineers | search-gateway, decide-access |
| O-2 | resolve-persona and entitlement scope from a test identity record | PH1 | CE | G1 | 1 | O-1 | Semantic engineers | resolve-persona |
| O-3 | Seed an SKL slice: top-200 terms with preferred and alternate labels, one lexicon | PH1 | CE | G1 | 2 | OS-0.2 | Knowledge engineers | write-labels, resolve-label |
| O-4 | reverse-engineer-prompt and map-to-holons on the slice; slot filling and one clarifying question | PH1 | CE | G1 | 2 | O-3 | Semantic engineers | reverse-engineer-prompt, map-to-holons |
| O-5 | map-to-jobs with a small job and outcome catalog; advice flag | PH1 | CE | G1 | 2 | O-4 | Semantic engineers | map-to-jobs, classify-intent |
| O-6 | Entitled retrieval over one source through the mapping graph | PH1 | FD | G1 | 2 | O-2, O-3 | Semantic engineers | search-vector, query-graph, retrieve-context |
| O-7 | score-relevancy, assemble-context and rank-context producing r_k | PH1 | CE | G1 | 2 | O-5, O-6 | Semantic engineers | score-relevancy, assemble-context, rank-context, outbound-orchestration-agent |
| O-8 | assemble-answer with citations; generate-answer behind the same contract | PH2 | FD | G2 | 2 | O-7 | Semantic engineers | generate-answer |
| O-9 | RDSG stages 0 to 3, 5 and 6 and the breaker with Dr, grounding and verdicts | PH2 | GS | G2 | 3 | O-8 | KE lead with Compliance | evaluate-decision, grounding-agent, audit-answer |
| O-10 | record-answer writing the PROV-O trace and measure events | PH2 | TL | G2 | 1 | O-1 | Semantic engineers | record-answer, record-evidence |
| O-11 | Dialogue state and carryover across turns | PH3 | TL | G3 | 2 | O-4, O-10 | Semantic engineers | outbound-orchestration-agent |
| O-12 | 150-question gold set and a measure harness for links 1 to 10 | PH3 | TL | G3 | 2 | O-9, O-10 | Enterprise Analytics analyst | – |

#### Links to other programs

Proposed links, recorded in the cross-program graph when the program is loaded. A link to a program that is not loaded is left out until it is.

| Kind | This program | Other program | Note |
|------------|------------------|------------------------------|------------------------------|
| same-work | deliverable:O-2 | mvp1:deliverable:12.2 | MVP1 builds resolve-persona and classify-intent |
| same-work | deliverable:O-10 | mvp1:deliverable:12.4 | MVP1 builds the PROV-O answer trace |
| same-work | deliverable:O-9 | mvp1:deliverable:10.2 | MVP1's grounding-agent checks every claim |
| same-work | deliverable:O-6 | mvp1:deliverable:07.4 | MVP1's benefits vector partition |
| same-work | deliverable:O-12 | mvp1:deliverable:07.1 | Gold set: is it the HR 360 set or a broader one (HSGA D23)? |
| partly-satisfies | deliverable:O-1 | skl-services-baseline:deliverable:W8-05 | Policy decision service and enforcement points |

## 9. Decisions, risks and next steps

### 9.1 Open questions

| ID | Question | Owner (proposed) |
|------|------------------------------------------------------------------|----------------------|
| Q1 | Which one source and one persona does the prototype use first? The specialist case in the service console fits Phase 1 | KE lead |
| Q2 | Is the gold set the HR 360 set or a broader one (HSGA D23)? | KE lead, Enterprise Analytics |
| Q3 | Where does the prototype's RDF store run, given the purchase is the roadmap's critical path? | Enterprise Architecture |
| Q4 | Is the context package the same as RDSG stage 0's Requirement Context Bundle (HSGA D17)? | Semantic architect |
| Q5 | Move the serving components MVP1 needs out of the registry's "after G3" phase, or deliver them through this program first | Semantic architect |
| Q6 | Counsel confirms the answer modes and the ceiling | Compliance |

### 9.2 Risks

| Risk | Mitigation |
|--------------------------------------------------|------------------------------------------------------------|
| MVP1 and this program build the same serving components twice | Same-work links to MVP1 deliverables; one owner per component (Q5) |
| A prospect is drafted an Apply-mode answer | The ceiling is computed before drafting (DEC-09); RP-02 target 0 |
| Channels drift apart | One path for every channel; parity measure P_par at least 99% |
| The RDF store is not ready for the prototype | Q3; the processing program's P-1 has the same dependency |

### 9.3 Next steps

1. Load this program in KE Roadmap (Project intake) and approve or reject its proposed links to MVP1 and the baseline.
2. Answer Q1 and Q2 (OS-0.2) and agree who owns the components shared with MVP1 (Q5).
3. Replace the estimated weeks with the team's estimates in this document, then Reload from source.
