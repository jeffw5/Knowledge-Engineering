# KE Roadmap harmonization: step 0 report

Generated 2026-12-17 by `KE Roadmap/build/build_program_graphs.py`. Inputs are read from the repository; nothing in it was changed.

## What step 0 built

| Graph | IRI | Owner | Contents |
|---|---|---|---|
| MVP1 program | `https://www.insperity.com/resource/delivery-roadmap/mvp1/` | MVP1 tracker | 1 programme, 48 deliverables, 14 packages, 5 gates, 30 register items |
| SKL baseline program | `https://www.insperity.com/resource/delivery-roadmap/skl-services-baseline/` | Baseline PLM dashboard | 1 programme, 69 tasks, 4 phases, 4 gates, 8 workstreams |
| Cross-program mapping | `https://www.insperity.com/resource/delivery-roadmap/cross-program/` | Portfolio office (proposed) | 18 cross-program links, gate and package matches, registry build links, BA class alignment |
| Ontology additions (program graphs) | `https://www.insperity.com/ontology/delivery-roadmap/` (appended) | Semantic architect | Programme membership, `rm:requires`, `rm:cross-program-link`, plan attributes |
| Shapes | `https://www.insperity.com/shapes/delivery-roadmap/` | Semantic architect | Programme, gate, deliverable and cross-program link shapes |

Checks: insulation passed (no program graph references another program's IRIs); SHACL passed.

## Finding 1: MVP1 has four start dates

Weeks are the same in every source; only week 1 moves. The graphs use the newest source and mark the start unconfirmed.

| Source | Week 1 | M-G4 (week 12) |
|---|---|---|
| HR360 statement of work; HSGA Build-Out PLM Roadmap (3 Nov); C&DI v3.0 section 11.2 | 2 Nov 2026 | 22 Jan 2027 |
| MVP1 briefing deck; KE Roadmap/MVP1/data.json | 1 Dec 2026 | 22 Feb 2027 |
| Semantic Architecture Roadmap (M1 at its week 12, start 23 Nov 2026) | 1 Feb 2027 | 23 Apr 2027 |
| MVP1_Tracker_offline.html (newest snapshot) | 1 Feb 2027 | 23 Apr 2027 |

Used: **1 Feb 2027** from `KE Roadmap/MVP1/MVP1_Tracker_offline.html`. Everything downstream that assumes 22 January 2027 for M-G4 is stale under this start, including the C&DI adoption track (side-by-side run for F1 proposed from 1 February, after M4) and the HR360 roadmap's MVP2 window (February to May).

## Finding 2: what MVP1 needs from the baseline

Each MVP1 dependency (D1 to D7) is linked to the baseline task that delivers it. Slack is the baseline task's planned finish against the MVP1 week that needs it, for each candidate MVP1 start.

| MVP1 item | Baseline task | Needed in MVP1 week | Baseline finish | Slack if week 1 = 2 Nov 2026 | Slack if week 1 = 1 Dec 2026 | Slack if week 1 = 1 Feb 2027 |
|---|---|---|---|---|---|---|
| D1 Approval for the RDF store | W2-01 Sandbox: graph store, landing zone and CI skeleton (partly) | 1 | 13 Nov 2026 | **7 days late** | 24 days | 84 days |
| D1 Approval for the RDF store | W2-04 Security and privacy review for documents, handbooks and feeds (partly) | 1 | 27 Nov 2026 | **21 days late** | 10 days | 70 days |
| D3 DEV instance established | W2-05 Environments and release pipeline: dev, test, stage, prod | 2 | 18 Dec 2026 | **35 days late** | **4 days late** | 56 days |
| D4 Service layer set up on the agentic fabric | W2-06 Tenant isolation built: scoped graphs, service identities, audit log (partly) | 3 | 18 Dec 2026 | **28 days late** | 3 days | 63 days |
| D4 Service layer set up on the agentic fabric | W8-05 Policy decision service and enforcement points in the semantic services (partly) | 3 | 22 Jan 2027 | **63 days late** | **32 days late** | 28 days |
| D5 Initial ingestion pipeline | W3-02 Ingestion framework: landing zone, tenant-tagged raw store, change capture, retries | 3 | 11 Dec 2026 | **21 days late** | 10 days | 70 days |
| D6 Outbound service coupling with the HR360 agent | W6-02 Publishing service contract and adapter interface (partly) | 9 | 11 Dec 2026 | 21 days | 52 days | 112 days |
| D6 Outbound service coupling with the HR360 agent | W6-07 Second target adapter on the same contract (partly) | 9 | 2 Apr 2027 | **91 days late** | **60 days late** | 0 days |

Delivered by neither plan:

- D2 KE Workbench migrated to the Insperity desktop: End-user computing migration; no task in either plan delivers it.
- D7 Access to business SMEs: Executive sponsor; no task in either plan delivers it.

Two links are only partial and need an owner decision:

- **D4, the service layer on the agentic fabric.** The baseline builds isolation and policy enforcement, but no task stands up the fabric. MVP1 risk R5 already proposes deterministic microservices behind the same interfaces as the fallback.
- **D6, the HR360 coupling.** The baseline's outbound work targets Visier first; the second target (W6-07) is not named. If HR360 through MCP is that second target, W6-07 has to finish by MVP1 week 9.

## Finding 3: the same work is planned twice

These MVP1 deliverables and baseline tasks describe the same piece of work. Each pair needs one owner; the other plan should reference it rather than deliver it again. With MVP1 starting 1 February, every baseline task here finishes before MVP1 begins, so MVP1 would consume them rather than build them.

| MVP1 | Baseline | Note |
|---|---|---|
| 04.1 Naming and URI rules (MVP1 week 3, M-G2) | W1-03 Naming, URI and ID conventions, including the multi-parent rule (finishes 27 Nov 2026) | Naming and URI rules in both plans |
| 05.1 Change record template and change lifecycle in use (MVP1 week 4, M-G2) | W1-02 Governance council, RACI and the change lifecycle (finishes 27 Nov 2026) | Change lifecycle in both plans |
| 05.2 Governance council charter drafted (MVP1 week 6, B-G0) | W1-02 Governance council, RACI and the change lifecycle (finishes 27 Nov 2026) | Council charter is part of W1-02 |
| 05.3 Governance council seated (MVP1 week 8, B-G0) | W1-02 Governance council, RACI and the change lifecycle (finishes 27 Nov 2026) | Seating the council is the B-G0 criterion of W1-02 |
| 21.1 Measure model: 32 measures defined (14 design-time, 18 run-time) (MVP1 week 5, M-G2) | W7-01 Measures and telemetry design (finishes 27 Nov 2026) | Measure model and measures design |
| 21.3 Operations Workbench measures live (MVP1 week 9, M-G3) | W7-02 Telemetry and dashboards for the five measures (finishes 22 Jan 2027) | Measure telemetry and dashboards |
| 03.3 Inbound flow configured (receive-request to register-asset) (MVP1 week 5, M-G3) | W3-02 Ingestion framework: landing zone, tenant-tagged raw store, change capture, retries (finishes 11 Dec 2026) | Inbound flow and the ingestion framework |
| 04.3 Entitlement filter (R-13) applied before search (MVP1 week 8, M-G3) | W8-05 Policy decision service and enforcement points in the semantic services (finishes 22 Jan 2027) | Entitlement filter and the policy decision service |

## Finding 4: B-G0 in the MVP1 tracker is the baseline's G0

The HR360 roadmap defines B-G0 as the baseline's G0 (council seated, label architecture decided), fixed on 21 Dec 2026. The MVP1 tracker places it at MVP1 week 8, which is 22 Mar 2027 under the start used. The mapping graph states `mvp1:gate-b-g0 skos:exactMatch base:gate-g0`, so the tracker's week-8 placement is a forecast slip of the baseline gate, or a separate MVP1 checkpoint that needs a new ID. MVP1 deliverables 05.2 and 05.3 (council charter, council seated) sit on it.

## Finding 5: the agent registry schedules MVP1 components after MVP1

These registry components build MVP1 deliverables but carry a registry phase after the baseline's G3 (24 May 2027).

| Component | Type | Builds MVP1 deliverable | MVP1 gate | Needed by | Registry phase |
|---|---|---|---|---|---|
| classify-intent | microservice | 12.2 | M-G3 | 2 Apr 2027 | Later · outbound serving (after G3) |
| grounding-agent | agent | 10.2 | M-G3 | 2 Apr 2027 | Later · outbound serving (after G3) |
| record-answer | microservice | 12.4 | M-G3 | 2 Apr 2027 | Later · outbound serving (after G3) |
| resolve-persona | microservice | 12.2 | M-G3 | 2 Apr 2027 | Later · outbound serving (after G3) |
| search-vector | microservice | 07.4 | M-G3 | 2 Apr 2027 | Later · outbound serving (after G3) |
| serve-tools | microservice | 15.1 | M-G1 | 12 Feb 2027 | Later · outbound serving (after G3) |

## Finding 6: what MVP2 is

The sources name two different things MVP2:

- The HSGA Build-Out PLM Roadmap (3 Nov 2026) and Business Architecture 2.0 section 6.2: MVP2 is HR360 in production for Benefits and Retirement plus the next domain module (proposed February to May 2027), separate from the semantic services baseline.
- The repository: `KE Roadmap/MVP2/` holds the baseline PLM dashboard, the alternate-label proposal and the SKL-as-SSOT proposal.

The graphs treat the baseline as its own program (`skl-services-baseline`) and leave MVP2 unbuilt until this is settled.

## How this maps to the Business Architecture

Business Architecture 2.0 holds the HSGA build-out as one change program with three views (phases, releases, tracks) until decision B3 reconciles them. Step 0 is the releases view made concrete: each release is a program graph, typed with the delivery-roadmap classes and aligned to the BA metamodel at class level in the mapping graph:

| delivery-roadmap | Business Architecture 2.0 |
|---|---|
| `rm:programme` | `ba:Portfolio` |
| `rm:track` | `ba:Program` |
| `rm:package` | `ba:Initiative` |
| `rm:deliverable` | `ba:WorkPackage` |
| `rm:gate` | `ba:Gate` |
| `rm:risk` | `ba:Risk` |

The alignment uses the Atlas namespace `https://enablingvalue.com/ont/ba#`, which is provisional until BA decision B2 (where business instances live) settles. Instance-level roll-up to the portfolio of portfolios is step 4.

## Decisions needed before step 1

1. Which MVP1 start date is current (Finding 1).
2. Who owns each pair of duplicated work (Finding 3).
3. Whether B-G0 at MVP1 week 8 is a slip of the baseline's G0 or a separate checkpoint (Finding 4).
4. Whether HR360 is the baseline's second target, and who builds the fabric for D4 (Finding 2).
5. Re-phase the registry components in Finding 5, or move the MVP1 deliverables they build.
6. What MVP2 is (Finding 6).
