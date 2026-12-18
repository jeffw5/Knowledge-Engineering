## 12. The SUDA pattern across the semantic services

### 12.1 One contract for every tier

Version 2.0 ran the SUDA holon on the serving side only: turns, sessions, decisions and streams. The inbound, processing and outbound semantic services still followed their own pattern from the Frameworks and Agent Catalog: a route plan run by microservices, agents that decide, and evaluate-decision returning four verdicts. Version 3.0 runs every tier on the same holon contract. An asset being ingested, a label being reviewed, a release being published, a question being answered and a decision being taken are each one holon with four phases, a gate at every boundary, one verdict and one trace (D50, Proposed).

Nothing in the tiers is thrown away. The same microservices do the same work, the same agents make the same decisions, and the tier gates (IN-G1 to IN-G4, PR-G1 to PR-G5, OUT-G1 to OUT-G6) keep their labels as checks inside the SUDA gates. What changes is that every tier now has a phase order, a planner, a budget, a verdict set and a trace that can be joined to every other tier's.

![](media/c4.png){width="6.2in" height="4.57in"}

*Figure 7. Five profiles, one SUDA contract: the microservices and agents of each tier placed in the four phases.*

| Profile | Tier | Unit of work (holon) | Levels used | Section |
|------------------|------------|------------------------------------------------------------|-----------------------|---------|
| Intake | Inbound | One asset from a source, one contribution in a capture session, one source run | Case (asset), session (capture session), turn (contribution), stream (connector run, bulk onboarding) | 13 |
| Curation | Processing | One candidate set, one mapping, one change request, one release, one learning update | Case (change), stream (release train, review queue) | 14 |
| Publish | Outbound | One release to one target | Case (target), stream (release across targets) | 15.4 |
| Conversation | Outbound | One prompt, one session, one search | Turn, session | 15.2, 15.3; sections 5 and 8 |
| Decision | Fabric | One decision about one state of the world | Case, stream | 8.2 |

No new holon level is introduced. Design-time work uses the case and stream levels that decisions already use, and the capture session of the inbound design is a session holon whose turns are contributions.

### 12.2 What each phase means in every tier

| Phase | Question it answers in every tier | Intake | Curation | Publish |
|------------|---------------------------------|--------------------------|----------------------------|----------------------------|
| Sense | Who or what started this, for which tenant, and is it admitted? | Request or contribution admitted; source registered; access granted; content landed with tenant tag and checksum; screened | Catalog, release or feedback event admitted from a registered producer; tenant and asset known | Release event admitted; target registered; adapter healthy |
| Understand | What is it, and what does it touch? | Profile of the asset; classification and retention; known terms previewed, unfamiliar schema mapped as a proposal | Candidates with evidence; match relations; triage class; impact on rules, mappings, metrics, services and agents | Consumers concerned; what the release breaks; what the target cannot express |
| Decide | What should be done, by whom, within what budget? | Route plan chosen or reused for the asset type | Approver set by triage class; release go or no-go proposed | Publish plan per adapter; breaking-change notice |
| Act | Is the result valid, permitted and fit to release? | Transform, validate, package, load, register, notify | Write to draft; review decision applied; validate, infer and publish the release | Project, parity test, publish, reconcile, roll back |

### 12.3 Tier gates inside the nine SUDA gates

The labels of the Frameworks document stay, as check identifiers inside the SUDA gates. A tier gate that fails now returns one of the six verdicts, which tells the holon what happens next.

| SUDA gate | Intake checks | Curation checks | Publish and serve checks |
|------------|-----------------------------|--------------------------------|--------------------------------|
| G-S | IN-G1 Source admitted (registered, tenant ID issued, written data permission); IN-G2 Screened (cleared, or quarantined) | Producer registered; tenant tag present; asset in the catalog; decide-access logged | OUT-G2 Entitled (policy decision logged, entitlement filter first); release event signed; target registered |
| G-U | Profile matches a registered asset type; classification set; terms previewed as released labels or named candidates | PR-G1 Triaged: every candidate has one triage class; no flagged conflict resolved automatically | Subscription set complete; untranslatable items listed (publish); Dr within tolerance (serve) |
| G-D | Route plan approved or reused (SEM-13, Proposed); mapping exists, or a mapping proposal is routed | PR-G2 Decided: the persona the triage class requires has decided, and it is not the proposer | Breaking change announced before publish; serve plan within budget and routing table |
| G-A1 | Landing reference and checksum resolve; extraction complete | A source span supports every drafted definition | OUT-G1 Released: only current-release or version graphs read |
| G-A2 | Not used | Matching model inside its valid population (language, domain, asset type) | Population fit for benchmarks (serve only) |
| G-A3 | IN-G3 Valid: SHACL shapes for the asset type pass | PR-G3 Release valid (shapes, competency questions at 100%, orphan checks); PR-G4 Core untouched | OUT-G3 Parity (publish); grounding by mode (serve) |
| G-A4 | IN-G4 Registered: catalog entry, PROV-O record and catalog event exist | PR-G5 Verdict: release go or no-go evaluated; publish-release only on PASS | OUT-G4 Reconciled (publish); OUT-G5 Traceable and OUT-G6 Verdict (serve) |
| G-Session | Capture session: contributions stay inside the persona's entitled scope; clarification limit | Not used | As in section 7.2 |
| G-Observe | Coverage gaps from outbound become intake requests (loop 3) | Learning updates signed off (16.15); backlog age watched | Drift becomes a change request; value gaps become RDSG requests |

### 12.4 One gate service, six verdicts

The Frameworks document gives evaluate-decision four verdicts (PASS, COMPLY, FREEZE, HALT). The serving side has six. Version 3.0 makes evaluate-decision the breaker's gate-evaluation endpoint for every tier and gives every tier the six verdicts (D51, Proposed). LOOP and CLARIFY were missing at design time: an extraction that can be re-run with a different connector is a LOOP, not a COMPLY; a capture session that cannot tell what an item is asks the person, which is a CLARIFY.

| Verdict | Intake | Curation | Publish |
|------------|----------------------------------|-------------------------------------------|------------------------------------|
| PASS | Asset registered | Release published | Target reconciled at one version |
| LOOP | Re-run from a named step (re-extract, re-transform) within budget | Re-match with a wider scope; re-validate after a correction | Re-project after an adapter fix |
| CLARIFY | Ask the contributor what an item is (session mode) | Ask the steward for the missing evidence | Not used |
| COMPLY | Register with a non-critical attribute skipped and recorded | Release with a required change (definition wording, missing note) | Publish with untranslatable items reported |
| FREEZE | Quarantine; hold for Privacy, Compliance or Legal | Every change of meaning until the required persona decides | Breaking change until the release approver confirms consumers were told |
| HALT | Screening breach that cannot be quarantined; no written permission | A customer-driven triple in the core; a proposer approving their own change | Rules or deontic norms in an analytics projection; parity failure on a governed metric |

trip-circuit-breaker stays the breaker's domain-level function: it degrades a domain or a source after repeated trips (RT-05), whichever tier tripped it.

### 12.5 Consequence classes at design time

At run time the consequence class decides whether a person must act (section 8.1). The same classes now apply to design-time work, so "machines propose and people decide" (R10) becomes a verdict ceiling rather than a convention.

| Design-time work | Consequence class | Highest verdict without a person | Who releases it |
|---------------------------------------------------------|--------|---------------|-------------------------------|
| Register an asset description (no change of meaning) | K1 | PASS | No one; sampled audit |
| Skip a non-critical attribute; report an untranslatable item | K2 | COMPLY | Ops reviewer on re-check failure |
| Quarantine a screened item | K3 | FREEZE | Privacy, Compliance or Legal |
| Label in the narrowest lexicon where it is true; rejection with a reason | K3 | FREEZE | Ops reviewer |
| Homonym; new local concept in a customer extension | K3 | FREEZE | Domain steward |
| Mapping for a new schema | K3 | FREEZE | Data steward |
| Core or domain change request; label seen across customers | K4 | FREEZE and route | Governance council |
| Release go or no-go; breaking change to consumers | K3 | FREEZE | Release approver |
| Learning update (model, vector, directive, tolerance) | K3 | FREEZE | Trustee (16.15) |
| Publish a non-breaking release to a target | K2 | PASS when parity and reconcile pass | No one; rollback by version |

An agent can therefore never take a change of meaning past G-D on its own: its ceiling is FREEZE, and only authorize-action, from an authenticated person who is not the proposer, releases it. Pilot mode, which sends every label to a steward, is the same rule with the K3 approver set to the steward.

### 12.6 Agents, planners and budgets

**Agents propose; the breaker evaluates.** Every agent is bound to one phase of one or more profiles, keeps its closed list of allowed actions, and maps each allowed action to the verdict it may request (D52, Proposed). The agent never returns the verdict itself: its decision leaves as a decision envelope and evaluate-decision returns the verdict at the gate. Section 16 lists every agent with its phase, actions and ceiling.

**One planner per tier.** The inbound-orchestration-agent, processing-orchestration-agent and outbound-orchestration-agent are the Decide planners of their profiles. An approved route plan is the `plan[]` of the envelope, held as an SSOT item (SEM-13, Proposed) and reused for a known asset type, change type or request type without reasoning again (D53, Proposed). This settles the route-plan format that the Frameworks document left open (common capability 12, Assembly).

**Two kinds of retry, kept apart.** The shared service contract gives each microservice three transport retries with back-off and jitter. Those stay below the holon and are not gate retries. When a microservice publishes a failed event after its retries, the exception-agent chooses from its allowed list, and each choice maps to a verdict: retry or reroute is a LOOP and spends the gate's retry budget; skipping a non-critical attribute is a COMPLY; quarantine or escalate is a FREEZE (D54, Proposed). Section 9's budgets apply unchanged: a LOOP that runs out escalates, and never falls back to PASS.

### 12.7 Profiles joined by events

The tiers still hand off only by event. Each hand-off is now a trigger rule (16.14): the completing holon's G-A4 publishes the event, and the receiving holon's Sense admits it.

![](media/c5.png){width="6.2in" height="4.45in"}

*Figure 8. Profiles joined by events. Each arrow is a trigger rule; nothing passes between tiers except events.*

| From (gate) | Event | To (holon started) | Notes |
|--------------------|------------------------------------------------|----------------------------------|------------------------------------|
| Intake (G-A4) | knowledge.catalog.asset.registered.v1, .updated.v1 | Curation case per asset | Claim check: content stays in staging |
| Curation (G-A4) | knowledge.release.{artifact}.published.v1 | Publish case per subscribed target; intake re-ingestion through impact-agent (loop 1); serving holons pin the new release from their next turn | A release mid-session applies from the next turn (section 6.1) |
| Curation (G-A4) | knowledge.release.ssot.published.v1 | decision-api reload; decision cases for in-flight holds that cite the old version (16.14) | Affected answers frozen for review |
| Publish (G-Observe) | skl.projection.drift-detected | Curation case: compare and route | Adopt through a change request, or overwrite |
| Conversation (G-Observe) | knowledge.answer.flagged.v1, knowledge.context.clarified.v1, knowledge.feedback.{signal}.recorded.v1 | Curation case: learning-agent or candidate triage; intake request where a source is missing (loop 3) | Nothing learned without sign-off |
| Conversation (Act) | invoke-decision | Decision case as a child | Narrow, never widen |
| Decision (Act) | Conversation opened (notification, question, approval) | Conversation holon as a child | Approval only through authorize-action |
| Any (G-A4) | knowledge.decision.freeze.v1, .halt.v1 | resilience-agent pauses the source or consumer | Item held; source resumes on release |
| Event sources | Registered system-of-record event, schedule, rule date, metric limit | Decision case under the trigger rule's service persona | Unregistered sources refused at G-S |

## 13. Inbound semantic services as the intake holon

### 13.1 Boundary

| Item | Value |
|------------------|-----------------------------------------------------------------------------------|
| Starts with | A request from an API, a schedule, a source change notice, a release (re-ingestion) or a contribution in a capture session, for one of four source types: customer documentation, the content management system, customer data feeds, employee handbooks |
| Ends with | Verdict at G-A4 and knowledge.catalog.asset.registered.v1 (or .updated.v1), with screened content in staging for curation |
| Writes to | Raw landing per tenant, the staging object store, the asset's named graph, the catalog, the provenance graph, the trace |
| Never does | Modify an ontology, taxonomy or shape; put asset content on the event backbone; pass an unscreened item forward; add a triple to a core or domain graph; publish knowledge from a session |

### 13.2 Phases, services and agents

| Phase | Step | Microservice | Deciding agent | Gate |
|------------|------------------------------------------|--------------------------|----------------------------|---------|
| Sense | Open a capture session; identity, tenant and session persona from the authenticated role | capture-session (Proposed, D34 of the inbound design) | None | G-S |
| Sense | Accept the request; assign the correlation identifier; pin releases | receive-request | None | G-S |
| Sense | Resolve identifier, location and access point; short-lived grant passed by reference | locate-asset, access-asset | None | G-S (IN-G1) |
| Sense | Land content with tenant tag, source, version and checksum | extract-asset | None | G-S |
| Sense | Detect personal and sensitive content; redact or quarantine; fail closed | screen-asset (Proposed) | governance-agent (classification, access labels, retention, licensing) | G-S (IN-G2) |
| Understand | Media type, schema, version, attribute list | profile-asset | None | G-U |
| Understand | Preview: which terms already resolve to released labels; unfamiliar schema mapped as a proposal | resolve-label (read only); propose-mapping | mapping-agent | G-U |
| Decide | Route plan for the asset type: steps, connector, mapping, shapes; reuse an approved plan; whether to ask the person | None | inbound-orchestration-agent (the planner) | G-D |
| Act | Apply the approved mapping and the metadata template (DCAT, Dublin Core, PROV-O) | transform-asset | None | G-A1 |
| Act | Run the shapes for the asset type | validate-graph | validation-agent (correctable data issue, or real defect) | G-A3 (IN-G3) |
| Act | Serialize as TriG with manifest; replace the named graph in one transaction | package-graph, load-graph | None | G-A3 |
| Act | Update the catalog; publish the catalog event; notify | register-asset, send-notification | None | G-A4 (IN-G4) |
| All | Status from the event stream; usage of sources by assets | track-request, record-usage (Proposed) | exception-agent, resilience-agent | Every gate |

The route plan is split in two. Sense always runs the same admission prefix (receive, locate, access, extract, screen) for every source type, so no plan is needed for it; the planner decides only the type-specific remainder once Understand has profiled the item. An item therefore cannot be routed on what it claims to be before it has been screened and profiled.

### 13.3 Operating modes as holon levels

| Mode (inbound design 9.1) | Holon | Time budget | Who resolves a hold |
|------------------------------|-------------------------------------------|------------------------|--------------------------------|
| Real-time capture session | Session holon; each contribution a turn holon | Preview within 8 s at the 95th percentile (Proposed) | The person confirms or corrects inline (CLARIFY); stewards still decide in curation |
| Event-driven | Case holon per item | Each step within its service level | exception-agent action, then the processing review queue |
| Scheduled | Stream holon per connector run; case per changed item | Within the batch window | As event-driven |
| Bulk onboarding | Stream holon per tenant; case per registered source | Planned per tenant | Onboarding lead (quarantine report) |
| Re-ingestion | Case per asset in the impact set (loop 1) | Nightly window unless urgent | Only what curation proposes anew |

A capture session never publishes knowledge: its G-A4 is the same catalog event a headless run produces, and the person's confirmations travel as evidence for curation, not as approval.

### 13.4 Changes to the inbound design

| Inbound Architecture v1.0 | Version 3.0 | Why |
|--------------------------------------------|----------------------------------------------|---------------------------------------------|
| Route plan chosen at stage 1, before screening | Fixed admission prefix in Sense; route chosen in Decide after profiling | Nothing is routed on an unscreened, unprofiled claim |
| evaluate-decision with four verdicts | Six verdicts; LOOP for re-extraction, CLARIFY for session questions | Re-runs and questions were forced into COMPLY |
| Exception-agent actions free of budget | Each action maps to a verdict and spends the gate's retry budget | Retries terminate; repeated failure escalates |
| Session mode separate from the headless route | Session holon over the same intake case contract | One contract, one trace, one measure set |
| Gates IN-G1 to IN-G4 | Kept as checks inside G-S, G-A3 and G-A4 | Labels unchanged for the pilot gates |

## 14. Processing semantic services as the curation holon

### 14.1 Boundary

| Item | Value |
|------------------|-----------------------------------------------------------------------------------|
| Starts with | A knowledge.catalog.asset event from intake, a knowledge.release event, a feedback event from serving, a drift event from publishing, a policy or rule change, or a schedule |
| Ends with | A verdict at G-A4; on PASS, knowledge.release.{artifact}.published.v1 and a permanent version graph; on FREEZE, an item in the review queue for the persona the triage class requires |
| Writes to | The candidate store and draft graphs; through a release only, skl-lexicons, skl-extensions, skl-core-domain, the mapping registry and the change records; the learning candidate store (never released) |
| Never does | Write a term, mapping, shape or rule outside a release; edit a published core term; add customer-driven triples to a core or domain graph; read another tenant's graphs |

### 14.2 Four paths, one holon

The Frameworks document has three paths into review and release (lexicon, mapping, learning). The Processing design adds policy processing. All four are curation holons that differ only in their route plan.

| Path | Sense (admitted event) | Understand | Decide | Act |
|------------|------------------------------|------------------------------------------|------------------------------------|-------------------------------------------|
| Lexicon | Catalog event for a registered asset | extract-candidates (definition only where a source span supports it); match-candidates (lexical, then embedding-assisted); triage class; vocabulary-agent proposes alternate and persona labels; quality-agent checks naming, definition, orphans, near-duplicates | Triage class sets the home and the approver; FREEZE until decided (PR-G2) | write-labels to draft graphs; on approval, validate-release, publish-release |
| Mapping | Catalog event with an unfamiliar schema | mapping-agent proposes classes and properties | Data steward approves; FREEZE until then | propose-mapping, register-mapping, map-schema, validate-mapping |
| Learning | Feedback, flag or clarification event | collect-feedback, trace-feedback (reject what cannot be traced); learning-agent classifies the signal | Correctable signal, review item or change request; learning update to the trustee | stage-feedback; promote-feedback after one release cycle, or raise-change-request |
| Policy | A policy, regulation or standard registered by intake; a client agreement; a rule change | Policy mapping to SKL concepts with confidence (mapping graph); cross-reference by governed query templates; impact-agent on the governance and mapping graphs; compliance-monitoring-agent classifies obligations (CD-35) | Steward for mappings below threshold; applicability through decision-api (DEC-04, DEC-05) | Mapping records; decision-api inputs; change record; impact report to reviewers |

Core and domain releases run as a stream holon over the release train: validate-release, materialize-inferences, check-inferred-types, publish-release and notify-consumers, with the release-agent proposing go or no-go and the impact-agent flagging breaking changes. The SSOT pipeline (rules, constraints, logic and calculations) is a curation path of the same shape and leaves as knowledge.release.ssot.published.v1.

### 14.3 Measurement and tenancy are not holons

The Processing design delivers measurement and tenancy without a store or service of their own, and version 3.0 keeps it that way. Measurement consumes the events every holon already emits: each gate result is a measure observation with its formula version, so first-pass yield per gate (SU-01) and the ten link scores (AI-09, AI-10) are computed from the same stream. Tenancy is a tag and a scope checked at G-S of every profile: tenant tag on every record (DAT-08), fail closed (HALT), entitlement scope from resolve-persona applied by decide-access and logged (DEC-14), and label isolation tested on every release (SEM-03, SEM-04).

### 14.4 Changes to the processing designs

| Frameworks and Processing design | Version 3.0 | Why |
|--------------------------------------------|----------------------------------------------|---------------------------------------------|
| "People decide" as a design rule | K3 or K4 ceiling for every change of meaning; agents cannot pass G-D | The rule is enforced by the verdict, not by convention |
| Approval by triage class | Triage class sets the approver of the FREEZE; authorize-action records it; the proposer is refused | One approval path for run time and design time |
| impact-agent reports before a change ships | Impact runs as a decision case in a sim graph (16.9), started by the change event | Same contract and trace as run-time decisions |
| compliance-monitoring-agent as the one judgment call (CD-35) | Bound to Understand in the policy path; any obligation it classifies with consequence K3 or above is held for a person | Judgment stays with a person; the agent proposes |
| Learning loop as its own pipeline | Curation holon with the learning route; G-Observe on serving starts it; sign-off rule of 16.15 | One recursive-learning path for answers and meaning |

## 15. Outbound semantic services: serve and publish

### 15.1 Families on the holon

| Family | Front door | Profile | Phase of the microservices | Agents (phase) |
|------------------|-------------------------------|--------------|-----------------------------------------|----------------------------------------|
| Invocation | open-session, resume-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event, submit-evidence | Conversation, Decision | Sense (admit), Act (authorize, evidence) | None |
| Search | search-gateway | Conversation (search mode) | Sense: search-gateway. Act: search-index, search-vector, query-graph, query-external, merge-results, resolve-asset | query-planning-agent, federation-agent (Decide); result-explanation-agent (Act) |
| Label resolution | The search facade | All profiles | resolve-label (Understand) | None; deterministic lookup |
| Contextual relevancy (Context Engine) | Through the outbound-orchestration-agent | Conversation, Decision | Sense: resolve-persona. Understand: classify-intent, reverse-engineer-prompt, map-to-holons, map-to-jobs, score-relevancy. Act: assemble-context, rank-context | outbound-orchestration-agent (Decide) |
| Conversational AI | generate-answer, assemble-answer | Conversation | Decide: route-query. Act: retrieve-context, generate-answer, audit-answer, record-answer | grounding-agent (G-A3, inside the breaker) |
| Rules and calculations | decision-api | Conversation, Decision, Curation | Act (compute); Understand (rules in force, read) | None |
| APIs and tools | serve-graph, serve-tools (MCP) | Conversation, Decision | Sense (agent identity), Act (tool result) | None |
| Publishing | Release events | Publish | Act: notify-consumers, export-release, project-release, reconcile-target | subscription-agent (Understand); release-agent (Decide) |

### 15.2 The twelve steps and the eight dialogue acts

The twelve-step contract of the Outbound design is unchanged and is the step contract inside the conversation profile (Figure 9 of the master): steps 1 and 2 in Sense, 3 and 4 in Understand, the new step 4a in Decide, 5 to 11 in Act, and 12 at G-Observe. The contract v2 dialogue fields (conversation_id, turn, prior_request_id, carried, refinements, assumptions, pinned, dialogue_act) map onto the session group of the envelope. The eight dialogue acts (filter, narrow, broaden, clarify, correct, compare, explain, escalate) change the session holon's state by the rules in SEM-09: compare and broaden can turn a C1 turn into C3; escalate raises the consequence class to K4.

The answer modes M1 Cite, M2 Explain, M3 Apply and M4 Interpret set the verdict ceiling with the consequence class: the ceiling of DEC-09 is computed in Understand, before drafting, and checked again at G-A4 (DEC-12). M4 is always K4 and is never drafted by an agent.

### 15.3 One name for drafting, one for checking

Decision D24 is still open. Version 3.0 proposes (D55, Proposed): generate-answer is the one drafting service, with an assemble mode that builds the HR 360 answer from retrieved facts and decision-api results and never computes a figure; audit-answer is the breaker's deterministic citation check and grounding-agent its entailment judge, both at G-A3 and both inside the breaker service, apart from generate-answer (P15). Until the council decides, the names in the Frameworks catalog stay and both pairs are shown.

### 15.4 The publish holon

| Phase | Step | Service or agent | Gate |
|------------|-----------------------------------------------------------|------------------------------------|---------------|
| Sense | Release event admitted; target and adapter registered | Publishing; decide-access | G-S |
| Understand | Which consumers the release concerns; what it breaks; what the target cannot express | subscription-agent; impact-agent (read) | G-U |
| Decide | Publish plan per adapter; breaking-change notice before publish | release-agent | G-D |
| Act | Project into the target's model, stamped with SKL ID and version | project-release (Proposed) | G-A1 (OUT-G1) |
| Act | Parity tests: each target metric implementation against the SKL definition | Adapter validate | G-A3 (OUT-G3) |
| Act | Deliver the event, write files, load the target | notify-consumers, export-release, adapter publish | G-A3 |
| Act | Read back; any difference is drift | reconcile-target (Proposed) | G-A4 (OUT-G4) |
| Observe | Drift becomes a curation case; a failed release rolls back by version | Publishing; trigger rule | G-Observe |

Visier, Snowflake (semantic views, roles, Cortex Search filters), Cortex and LangSmith differ only in the adapter. Rules, constraints and deontic norms are never projected; a projection that contains one is a HALT.

## 16. Catalog of agents and microservices

### 16.1 Agents

Every agent acts through events only, chooses from a closed list of allowed actions, escalates below its confidence threshold, logs inputs, rationale, model and prompt versions, and runs under its own service persona (section 17.4). The verdict column is what each allowed action asks the breaker for; the breaker decides.

| Agent | Profile and phase | Decides | Escalates to |
|---------------------------|----------------------|------------------------------------------|--------------------|
| inbound-orchestration-agent | Intake; Decide | Route plan for the asset type; whether to ask the person | Onboarding lead |
| governance-agent | All; Sense | Classification, access labels, retention, licensing | Privacy Office, Compliance |
| validation-agent | Intake, Curation; Act | Whether a shape violation is a correctable data issue or a real defect | Data steward |
| mapping-agent | Intake, Curation; Understand | How an unfamiliar schema maps to SKL classes | Data steward |
| processing-orchestration-agent | Curation; Decide | Which steps an asset, change or release needs | Ops review lead |
| vocabulary-agent | Curation; Understand | Which alternate and persona labels to propose | Ops reviewer |
| modeling-agent | Curation; Understand | Draft classes, definitions and properties from approved requirements | Ontologist |
| quality-agent | Curation; Understand | Whether a draft meets naming, definition, orphan and near-duplicate checks | Domain steward |
| impact-agent | Curation, Intake, Publish; Understand | What a change affects: rules, mappings, metrics, services, agents, tenants, personas | Release approver |
| compliance-monitoring-agent | Curation (policy); Understand | Obligation classification and monitoring (CD-35) | Compliance |
| learning-agent | Curation; Understand | Which feedback is a correctable signal, which needs review, which becomes a change request | Trustee |
| release-agent | Curation, Publish; Decide | Whether a release candidate is ready and whether it breaks consumers | Release approver |
| subscription-agent | Publish; Understand | Which consumers a release concerns and who must be told first | Release approver |
| outbound-orchestration-agent | Conversation, Decision; Decide | Route for each request; answer or ask | Specialist (R-12) |
| query-planning-agent | Conversation (search); Decide | How a question becomes a graph query in persona vocabulary | None |
| federation-agent | Conversation (search); Decide | Which graphs, endpoints and third-party sources to include | Platform operator |
| result-explanation-agent | Conversation (search); Act | Why each result matched, with path and provenance | None |
| grounding-agent | Breaker (G-A3); Gate | Whether every claim in a draft is supported by a cited IRI or source | Ops reviewer |
| exception-agent | All; Any | How to recover from a failed event | Platform operator |
| resilience-agent | All; Sense | When a source or consumer is unhealthy | Platform operator |

The allowed actions below are the closed list each agent chooses from (DEC-18, Proposed). The ceiling is the most an agent can obtain without a person: an action that asks for a higher verdict is held.

| Agent | Allowed actions and the verdict each requests | Ceiling |
|---------------------------|------------------------------------------------------------------|-----------|
| inbound-orchestration-agent | Publish or reuse an approved plan → PASS; plan a re-ingestion → PASS; ask the contributor → CLARIFY; request plan approval → FREEZE | COMPLY |
| governance-agent | Set labels → PASS; quarantine → FREEZE | FREEZE |
| validation-agent | Correct and revalidate → LOOP; reject → HALT for the item; raise a change request → FREEZE | FREEZE |
| mapping-agent | propose-mapping only → FREEZE until a person approves | FREEZE |
| processing-orchestration-agent | Publish or reuse an approved plan → PASS | COMPLY |
| vocabulary-agent | Propose a label record → FREEZE | FREEZE |
| modeling-agent | Draft in a draft graph → FREEZE | FREEZE |
| quality-agent | Pass → PASS; flag → LOOP; block → HALT | PASS |
| impact-agent | Report → PASS; flag breaking → FREEZE | FREEZE |
| compliance-monitoring-agent | Classify → PASS for K0 to K2; → FREEZE for K3 and above | FREEZE |
| learning-agent | Exclude a negative candidate → PASS (at once, 16.15); stage a positive candidate → FREEZE for sign-off; raise a change request → FREEZE | FREEZE |
| release-agent | Propose go → FREEZE (K3 approver); propose no-go → PASS (nothing released) | FREEZE |
| subscription-agent | Notify → PASS; hold for notice → FREEZE | FREEZE |
| outbound-orchestration-agent | Plan → PASS; clarify → CLARIFY; call a decision holon → per axis 2 | Set by axis 2 |
| query-planning-agent | Plan a query → PASS; fallback plan → LOOP | PASS |
| federation-agent | Include → PASS; exclude a source → COMPLY | COMPLY |
| result-explanation-agent | Explain → PASS | PASS |
| grounding-agent | Block → LOOP or HALT; escalate → FREEZE | Gate |
| exception-agent | Retry, reroute → LOOP; skip a non-critical attribute → COMPLY; quarantine, escalate → FREEZE | FREEZE |
| resilience-agent | Pause, throttle → FREEZE for that source; resume, replay → PASS | FREEZE |

The decision-profile agent kinds of the SUDO blueprint (sensing, recognition, contextualization, inference, projection, simulation, consultation, optimization, provisioning, protection; section 16.9 of the master) are kinds, not further named agents: each named agent above has one kind, and a new decision agent is added only as a named agent in this catalog under the same rules.

### 16.2 Microservices

| Microservice | Tier | Profile and phase | Gate it serves | Status |
|-----------------------------|------------|--------------------------|----------------|-----------------|
| capture-session | Inbound | Intake, Sense | G-S | Proposed (inbound D34) |
| receive-request | Inbound | Intake, Sense | G-S | Guide 2.6 |
| locate-asset, access-asset | Inbound | Intake, Sense | G-S (IN-G1) | Guide 2.6 |
| extract-asset | Inbound | Intake, Sense | G-S | Guide 2.6 |
| screen-asset | Inbound | Intake, Sense | G-S (IN-G2) | Proposed |
| profile-asset | Inbound | Intake, Understand | G-U | Guide 2.6 |
| transform-asset | Inbound | Intake, Act | G-A1 | Guide 2.6 |
| validate-graph | Inbound | Intake, Act | G-A3 (IN-G3) | Guide 2.6 |
| package-graph, load-graph | Inbound | Intake, Act | G-A3 | Guide 2.6 |
| register-asset, send-notification | Inbound | Intake, Act | G-A4 (IN-G4) | Guide 2.6 |
| extract-candidates | Processing | Curation, Understand | G-U, G-A1 | Proposed |
| match-candidates | Processing | Curation, Understand | G-U (PR-G1), G-A2 | Proposed |
| write-labels | Processing | Curation, Act | G-A3 | Proposed |
| propose-mapping | Processing | Intake and Curation, Understand | G-U | Guide 2.7 |
| register-mapping, map-schema, validate-mapping | Processing | Curation, Act | G-A3 | Guide 2.7 |
| validate-release, materialize-inferences, check-inferred-types | Processing | Curation, Act | G-A3 (PR-G3, PR-G4) | Guide 2.7 |
| publish-release | Processing | Curation, Act | G-A4 (PR-G5) | Guide 2.7 |
| collect-feedback, trace-feedback, stage-feedback, promote-feedback, raise-change-request | Processing | Curation (learning), Understand and Act | G-U, G-A4 | Guide 2.7 |
| Review service and screens | Processing | Curation, Decide (people) | G-D (PR-G2) | HSGA 9.1 |
| search-gateway | Outbound | Conversation, Sense | G-S | Guide 2.6 |
| search-index, search-vector, query-graph, query-external, merge-results, resolve-asset | Outbound | Conversation (search), Act | G-A1 | Guide 2.6 |
| resolve-label | Outbound | All, Understand | G-U | Proposed |
| resolve-persona | Outbound | Conversation and Decision, Sense | G-S | Guide 2.7 |
| classify-intent, reverse-engineer-prompt, map-to-holons, map-to-jobs, score-relevancy | Outbound | Conversation and Decision, Understand | G-U | Guide 2.7; HSGA 16.5 |
| route-query | Outbound | Conversation, Decide | G-D | Guide 2.7 |
| retrieve-context, assemble-context, rank-context | Outbound | Conversation, Act | G-A1, G-A2 | Guide 2.7 |
| decision-api | Outbound | Conversation, Decision, Curation; Act | G-A1, G-D (rules in force) | SOW |
| generate-answer (assemble mode, D55) | Outbound | Conversation, Act | G-A3 | Guide 2.7; SOW |
| audit-answer | Outbound | Breaker, G-A3 | G-A3 | Guide 2.7 |
| record-answer | Outbound | Conversation, Act | G-A4 | HSGA A.1 |
| serve-graph, serve-tools | Outbound | Conversation and Decision, Sense and Act | G-S, G-A4 | Guide 2.7 |
| notify-consumers, export-release | Outbound | Publish, Act | G-A3 | Guide 2.7 |
| project-release, reconcile-target | Outbound | Publish, Act | G-A1, G-A4 | Proposed |
| open-session, resume-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event, submit-evidence | Fabric | Conversation and Decision, Sense and Act | G-S, G-A4 | Master 16.13 |
| evaluate-decision | Common | Breaker, every gate | All | Guide 2.7; six verdicts (D51) |
| trip-circuit-breaker | Common | Breaker, domain level | All | SOW |
| decide-access | Common | Every profile, Sense | G-S | Proposed |
| track-request, record-usage | Common | Every profile, all phases | All | Guide 2.6; Proposed |
| Telemetry (shared logging, event topics) | Common | Every profile | All | HSGA 9.1 |

Counted together: 20 agents (19 from the Frameworks catalog and compliance-monitoring-agent from the Processing design), 50 standard microservices and 10 proposed ones (the nine of the Frameworks catalog and capture-session), 8 invocation services, and the breaker service. Version 3.0 adds no microservice and no agent.

### 16.3 Highest reuse

| Component | Profiles that use it |
|------------------------------------------|----------------------------------------------------------|
| evaluate-decision, decide-access, track-request | All five, at every gate |
| resolve-label | Intake (preview), Curation (matching), Conversation and Decision (Understand) |
| decision-api | Curation (applicability), Conversation (compute), Decision (rules in force, evaluate) |
| impact-agent | Intake (re-ingestion set), Curation (before review and release), Publish (breaking change), Decision (impact case) |
| exception-agent, resilience-agent, governance-agent | All five |

## 17. Updates to the SKL

### 17.1 What stays fixed

The SKL's invariants do not change. The core holds meaning and lexicons hold names; a published core term is never edited; onboarding adds no triple to a core or domain graph; alternate labels for Insperity and for each customer stay in their own lexicons, so the core and domain vocabularies are not overloaded; one named graph per tenant; and every graph is reached only through a service or a provisioned screen. Every update below is additive, so it is a minor release of the core (0.1.0 to 0.2.0) under the versioning rules, and it is raised as change requests through the curation holon it describes.

### 17.2 Ontology (ontology-core, additive)

The core ontology has classes for decision, event, process, process step, job, persona, desired outcome, service, platform and capability, but nothing for holons, gates or verdicts. These classes and properties are proposed, aligned to PROV-O so that a trace is a provenance record and not a second model (D56, Proposed).

| Class or property | Definition | Aligned to |
|---------------------------|-----------------------------------------------------------------|--------------------------------------|
| core:holon | One unit of governed work with four phases, one verdict and one trace | Subclass of core:process; prov:Activity |
| core:holon-level, core:holon-profile | Turn, session, case, stream; intake, curation, publish, conversation, decision | SKOS concepts in taxonomy-core-holon |
| core:holon-phase | Sense, Understand, Decide, Act (and Observe at stream level) | Subclass of core:process-step |
| core:gate, core:gate-result | A check at a phase boundary; one evaluation with first-pass flag, score, tolerance reference, reason code | core:gate-result is a prov:Activity informed by the holon |
| core:verdict | PASS, LOOP, CLARIFY, COMPLY, FREEZE, HALT, ordered by severity | SKOS concepts; skos:related to core decision types |
| core:consequence-class, core:decision-context | K0 to K4; Clear, Complicated, Complex, Chaotic, Disorder, None | SKOS concepts in taxonomy-core-decision |
| core:digital-agent, core:microservice | A performer that decides from a closed action list; a single-purpose service | core:digital-agent subclass of prov:SoftwareAgent; core:microservice subclass of core:service |
| core:service-persona | A persona held by an agent or by an event-started holon; never a person's | Subclass of core:persona |
| core:route-plan, core:trigger-rule, core:tolerance-set | Approved plan for a type; event-to-holon rule; versioned tolerances per gate | Each an SSOT item with an effective period (17.5) |
| core:authorization-record | Approver identity, persona, time, option, parameters | prov:Activity with prov:wasAssociatedWith a person |
| hasParentHolon, inPhase, evaluatedAtGate, hasVerdict, runsUnderPersona, pinsRelease, allowedAction, escalatesTo, boundToPhase | Join holons to their parents, gates, verdicts, personas, releases and agents | prov:wasInformedBy, prov:wasAssociatedWith, prov:used |

### 17.3 Taxonomies and vocabularies

| Asset | Change | Joins existing concepts |
|-----------------------------------|----------------------------------------------------------------|-----------------------------------|
| taxonomy-core-holon, vocabulary-core-holon (new) | Levels, profiles, phases, the nine gates with the tier check labels (IN-G1 to OUT-G6) as narrower concepts, the six verdicts, conversational classes C1 to C7, answer modes M1 to M4 | core:holon and its properties |
| taxonomy-core-decision | New facets: decision context (Cynefin) and consequence class (K0 to K4) | Existing types map to phases: Routing decision to Decide (plan); Classification decision to triage; Approval decision to authorize-action; Eligibility determination and Compliance determination to decision-api; Exception decision to exception-agent |
| taxonomy-core-services | New branch Semantic services: Inbound, Processing, Outbound, Common, Invocation, each microservice and agent as a concept with its tier, phase and gate | skos:related to Catalog, Classification, Profiling, Enrichment, Search and discovery, Data stewardship, Measurement, Access management, Approval management and Impact analysis services |
| taxonomy-core-persona, vocabulary-core-persona | One service persona per agent and per trigger rule; operational personas that approve (ops reviewer, domain steward, data steward, release approver, trustee, council) | Personas & Jobs owns the catalog; the SKL publishes it (17.7 of the master) |
| taxonomy-core-event | Event topic families: catalog, release, feedback, decision, holon, trigger, breaker | core:event |
| taxonomy-core-measure, vocabulary-core-measure | SU-01 to SU-14, tier measures (inbound, processing, outbound), Rp, Rd, Re, TTFH; each with its formula version | Measure model of the SSOT catalog |
| taxonomy-core-governance | Gate checks as governance controls: preventive (G-S, G-D), detective (G-A1 to G-A3), corrective (LOOP, G-Observe) | Existing Preventive controls, Detective controls |

Labels for these concepts follow the label rule: one preferred label in the core; alternate labels (for example "audit-answer" and "grounding check", or Insperity's own names for review roles) go to the Insperity lexicon, never to the core.

### 17.4 Shapes (shapes-core, additive)

| Shape | Constraint | Gate or measure |
|-------------------------------|----------------------------------------------------------------------|--------------------|
| Holon trace | Exactly one verdict; one tenant; pinned SKL, SSOT and tolerance-set versions; parent trace when level is not stream | Invariant 1; RT-01 |
| Gate result | Tolerance held as a reference, never a value | P15; 7.4 |
| Child holon | Entitlement, persona and budgets no wider than the parent's | Invariants 3 and 4 |
| Authorization record | Present for every K3 action and every change of meaning; approver is a person and not the proposer | SU-08; PR-G2 |
| Agent decision envelope | Inputs, rationale, model version, prompt version, service persona, allowed action from the agent's list | Guide 2.6 |
| Label record | Concept, type, scope, tenant, evidence, confidence, status, reviewer, effective dates, release | SEM-02 |

### 17.5 SSOT items (Proposed IDs)

These join the five pillars of the SSOT catalog (D57, Proposed). Each has an effective period and a version, and is changed only through a curation holon.

| ID | Pillar | Item | Read by |
|----------|-------------|----------------------------------------------------------------|-------------------------------|
| AI-16 | AI | Tolerance sets per gate, persona and consequence class, with calibration interval | Breaker at every gate |
| AI-17 | AI | Budgets per gate and level: retries, time, fan-out, depth, cost (D35) | Decide planners; breaker |
| AI-18 | AI | Worker bindings (model, Cortex, Vee, adapter versions) with their tool-fit certificate (AI-01) | Act; worker-binding trigger |
| DEC-15 | Decisions | Trigger rules: event, holon, level, service persona, consequence ceiling, rate limit (D42) | Trigger service; G-S |
| DEC-16 | Decisions | Consequence class per action type and per triage class (extends DEC-01, G-X1) | G-D of every profile |
| DEC-17 | Decisions | Serving switch per question type: native or fabric (D49) | Compass routing; G-D |
| DEC-18 | Decisions | Allowed actions, confidence threshold and escalation persona per agent | evaluate-decision |
| SEM-13 | Semantics | Approved route plans per asset type, change type, request type and target | Orchestration agents (Decide) |
| SEM-14 | Semantics | Decision-context (Cynefin) classification rules (D40) | Decide (axis 2) |
| DAT-11 | Data | Session memory and capture-session retention (D39) | Session holons |
| DAT-12 | Data | Trace retention and replay: how long envelopes, gate results and traces are kept per tenant | Recorder; audit |

### 17.6 Graphs and stores

| Store | Change | Rule |
|----------------------------------|---------------------------------------------------------------|----------------------------------------|
| Trace graph per tenant (new graph class) | Holon traces, gate results and authorization records as PROV-O | Append-only; read through services; never exposed to consumers or third parties |
| State store (fabric) | Envelopes by reference, for all five profiles | Not a graph and not a source of meaning; holds no content |
| Learning candidate store | Unchanged from 16.15 | Never released |
| Sim graphs | Used by impact and decision cases at design time and run time | Reserved sim segment; never promoted |
| Derived resolution index, compiled policy cache | Unchanged; also read by curation (matching) and intake (preview) | Rebuilt on release; never edited |
| Mapping graph | Unchanged; governed links only carry claims | Candidate links go to a steward |
| Governance graph | Gains tolerance sets, trigger rules, route plans and allowed-action lists as versioned SSOT items | The generating agent never reads a tolerance |

The graph repository stays unexposed: GraphDB is reached only through the semantic services, and operational staff maintain vocabularies, taxonomies, ontologies and mapping graphs only through the provisioned review screens, which now also show each item's holon trace.

### 17.7 Envelope groups for the design-time profiles

The envelope of section 6 is kept, with a `profile` field and three groups used only at design time.

| Group | Fields | Used by |
|------------|------------------------------------------------------------------------------|------------------|
| Asset | `asset_iri`, `asset_type`, `source_id`, `landing_ref` (claim check), `checksum`, `route_plan_id`, `classification` | Intake, Curation |
| Change | `change_request_iri`, `candidates[]` (span, evidence, match relation, triage class, confidence), `proposer`, `required_approver`, `authorization_record` | Curation |
| Release | `release_iri`, `artifact`, `semver`, `breaking`, `targets[]`, `parity_results[]`, `reconcile_state` | Curation, Publish |

### 17.8 Event topics

The master uses two naming patterns: knowledge.{area}.{step}.{state}.v{major} from the Guide, and skl.* for the topics added in 7.0 (skl.holon.completed, skl.trigger.rejected, skl.worker.binding.changed and others). Version 3.0 proposes one pattern (D58, Proposed): the skl.* topics are renamed into the Guide pattern (for example knowledge.holon.completed.v1, knowledge.trigger.rejected.v1, knowledge.worker.binding-changed.v1), with both names published for one release so subscribers can move.

### 17.9 Sequence of SKL releases

| Increment | Contents | Needed by |
|------------|------------------------------------------------------------------------|--------------------------------|
| S1 | taxonomy-core-holon and vocabulary-core-holon; verdicts, gates, levels; shapes for trace and gate result; AI-16, AI-17 | M3, 1 Jan 2027 (shadow mode baselines first-pass yield per gate) |
| S2 | taxonomy-core-services semantic services branch; service personas; DEC-18; SEM-13 | G0, 21 Dec 2026 for the names; G1, 8 Mar 2027 for the routes |
| S3 | DEC-15, DEC-16, SEM-14; consequence classes; authorization-record shape | Decision phase after M4 (K0 to K2) |
| S4 | DEC-17 serving switch; AI-18 worker bindings; measures SU-01 to SU-14 in the measure model | F1, 8 Mar 2027 |
| S5 | Trace graph class; DAT-11, DAT-12; event topic renaming (D58) | G2, 3 May 2027 |
