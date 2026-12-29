---
title: "VOC and Persona Solution Architecture"
subtitle: "VOC interview ingestion, the Customer 360 instance graphs and the Persona Registry assembly · Version 0.1 · Draft · December 29, 2026"
author: "Jeffrey Wallk, Sr. Semantic Architect"
---

# Document control

| Field | Value |
|---|----------|
| Document | VOC and Persona Solution Architecture, version 0.1, Draft, 2026-12-29 |
| Change package | CHG-004 (voice of the customer, persona and party) |
| Governed by | Semantic Governance 2.5 (sections 1.4, 3.2, 3.13); Semantic Architecture 7.3 (sections 6.6, 8.6, 9.5); Requirements Engineering Architecture 2.1 (sections 12.9, 12.10); Semantic Services Architecture 2.2 |
| Requirements | REQ-VOC 0.1.0 (FR-VOC-001 to FR-VOC-018) |
| For | Semantic Services Workbench › Design Intake. Each component below is written as one proposal: a heading that names its kind (Microservice, Agent, Rule, Constraint, Calculation) and its registry name, then its fields. |
| Status of the build | Designed, not built. The SKL assets it depends on are in the CHG-004 load set. |

# Purpose and scope

This solution architecture specifies the semantic services that turn a voice-of-the-customer (VOC) interview into evidence of customer value. A VOC interview is a document like any other content: it stays in its document repository and is described, not copied, in the Customer 360 instance graphs. Its content is always mapped to the appreciative inquiry template (Discover, Dream, Design, Destiny) and from there to the Party model (person, organization, title, role), the Persona model and the Jobs model (job, job step, desired outcome). The Persona Registry then assembles one persona instance per interview from those parts. The purpose is to measure value from the customer's point of view by outcome-driven analysis with the Jobs To Be Done method.

In scope: the VOC Interview Ingestion inbound service; the Persona Registry assembly service; the SSOT rules, constraints and calculations they apply. Out of scope: interview scheduling and recording tools; the outcome-driven survey (PEO Job Study); the RE Workbench pin, which is specified in REA 2.1.

# Solution context

![VOC interview ingestion into the Customer 360 instance graphs](figures/fig-a-voc-ingestion.png){width=6.5in}

The service runs on the inbound pipeline of Semantic Governance section 1.4 and the microservice catalog of section 2.6: an inbound orchestration agent sequences atomic microservices over the event backbone, and agents propose while people approve. Four new microservices and two new agents are added; everything else is reused from the Agent Registry.

| Stage | Reused from the registry | New in this design |
|-----|-----------|-----------|
| Receive and locate | receive-request, locate-asset; inbound-orchestration-agent (VOC route) | — |
| Access and extract | access-asset, extract-asset | — |
| Screen | screen-asset (personal data and consent) | rule voc-consent-before-mapping; constraint voc-personal-data-placement |
| Map to the inquiry template | transform-asset | segment-inquiry-phases; voc-coding-agent |
| Code jobs and resolve parties | mapping-agent (as reviewer of mappings) | code-jtbd-elements; resolve-parties; rule title-normalization |
| Validate, package and load | validate-graph, package-graph, load-graph, register-asset, send-notification; validation-agent | — |
| Assemble the persona | — | assemble-persona-instance; persona-assembly-agent |

# Data architecture

All instance data goes to the GraphDB repository **instances-customer-360**, one named graph per class (Semantic Governance 2.5, IG-01 to IG-08). The SKL model repositories are only read.

![The Customer 360 instance graph model, keyed on the VOC interview IRI](figures/fig-b-instance-graph-model.png){width=6.2in}

| Named graph (…/graph/customer-360/) | Class | Identifier |
|------|-------|-----|
| voice-of-the-customer-interview | ai:voice-of-the-customer-interview | VOC-nnnn, the stable key |
| persona-interview | ai:persona-interview (+ notes, excerpts) | VOC-nnnn; notes VOC-nnnn-n1, excerpts VOC-nnnn-x1 |
| person | core:person | opaque p-xxxxxx; no name |
| organization | core:organization | opaque o-xxxxxx |
| title | core:title | normalized designation, shared (payroll-manager) |
| role | core:role | {party-id}-{role concept}, owned by one bearer |
| job | core:job (functional, emotional) | VOC-nnnn-j1 |
| job-step | core:job-step | VOC-nnnn-j1-s1 |
| desired-outcome | core:desired-outcome | VOC-nnnn-j1-s1-o1 |
| persona | pr:persona-instance, pr:profile-attribute, pr:persona-assembly | VOC-nnnn; attributes VOC-nnnn-a1; runs VOC-nnnn-assembly-1 |

Instance IRIs are https://www.insperity.com/resource/customer-360/{class}/{id}. The model is Ontology Core 0.2.0 (with core:title), the Appreciative Inquiry ontology 0.4.0, the Persona registry ontology 0.2.0 and the core persona, party, role (0.2.0) and title (0.1.0) taxonomies. Every load is validated by shapes-domain-customer-360 0.1.0; the synthetic example instances-customer-360-example-0.1.0.trig shows one interview across all ten graphs.

# Processing flow

1. **Receive.** A researcher, or a drop in the VOC document repository, raises an ingestion request with the document location. The orchestration agent assigns the next VOC identifier.
2. **Locate, access, extract.** The document is read, its text extracted (a recording through its transcript) and a SHA-256 checksum recorded. A changed checksum starts a new load; earlier instances are kept (FR-VOC-002).
3. **Screen.** Consent must be recorded or the run stops (FR-VOC-003). Personal data is located and passed on only as identification-facet profile attributes (FR-VOC-004).
4. **Map to the inquiry template.** segment-inquiry-phases splits the text into notes, each in one phase (FR-VOC-005).
5. **Code and resolve.** The VOC coding agent, using code-jtbd-elements, proposes jobs, job steps and desired outcomes, each with its evidencing excerpts; resolve-parties matches or mints the person, organization, title and role (FR-VOC-006 to FR-VOC-010).
6. **Review.** A researcher accepts or corrects every proposal in the review queue. Nothing is loaded before this checkpoint.
7. **Validate and load.** The ten graphs are validated together; all load or none do (FR-VOC-015). register-asset writes the catalog records.
8. **Assemble.** The persona assembly agent calls assemble-persona-instance, which writes one Draft persona instance linked to its parts and records the run (FR-VOC-011 to FR-VOC-013). Review makes it Active; supersession makes the older one Retired (FR-VOC-014).
9. **Use.** Active persona instances feed outcome-driven analysis and the value gap, and are pinned into the REG at the outcome level (FR-VOC-016, FR-VOC-017).

![The Persona Registry as an assembly of parts from the instance graphs](figures/fig-c-persona-registry-assembly.png){width=6.2in}

# Components for Design Intake

## Microservice: segment-inquiry-phases

- **Document ID:** SSA-VOC-MS-01
- **Stage:** Inbound
- **Description:** Splits the extracted text of a VOC interview into interview notes and places each note in exactly one appreciative inquiry phase: discover, dream, design or destiny. Uses the interviewer's questions as phase markers when present; otherwise proposes a phase for each note with a confidence score.
- **Inputs:** Extracted interview text with speaker turns; VOC identifier; the inquiry phase vocabulary.
- **Outputs:** ai:interview-note triples (ai:hasNoteText, ai:hasInquiryPhase) in a staging graph, with a confidence per note; a list of notes below the confidence threshold for review.
- **Guardrails:** Never drops text: every passage lands in a note. Never writes to instances-customer-360; staging only. No phase outside the four.
- **Acceptance tests:** On the reference interview set, every passage is in a note and every note has one phase (shape interview-note-shape); phase agreement with the researcher is at least 85 percent.
- **Depends on:** extract-asset, screen-asset
- **SSOT items:** voc-consent-before-mapping
- **Requirements:** FR-VOC-005

## Microservice: code-jtbd-elements

- **Document ID:** SSA-VOC-MS-02
- **Stage:** Processing
- **Description:** Proposes the functional and emotional jobs, the job steps of each functional job and the desired outcomes at each step that the interview evidences, each written in the Jobs To Be Done form (an outcome as direction, metric, object and clarifier) and each linked to at least one excerpt by ai:isEvidenceFor. Matches proposals to existing persona types and job templates where they fit.
- **Inputs:** Phased interview notes; the core jobs model; PEO Outcome Benchmark job and outcome templates; the core persona taxonomy.
- **Outputs:** Proposed core:job, core:job-step and core:desired-outcome instances with ids VOC-nnnn-j1, -s1, -o1; ai:interview-excerpt instances; match suggestions to templates.
- **Guardrails:** No proposal without an excerpt. No protected characteristic in any statement (rule voc-no-protected-attributes). Proposals stay in staging until a researcher accepts them.
- **Acceptance tests:** Every proposed outcome has an excerpt; a seeded protected characteristic is rejected; researcher acceptance rate is measured per release.
- **Depends on:** segment-inquiry-phases
- **SSOT items:** voc-no-protected-attributes
- **Requirements:** FR-VOC-006, FR-VOC-007

## Microservice: resolve-parties

- **Document ID:** SSA-VOC-MS-03
- **Stage:** Processing
- **Description:** Resolves the interviewee and the organization they spoke for to existing person and organization instances, or mints new ones with opaque identifiers; normalizes the title heard to a shared core:title instance classified by the core title taxonomy; gives the person a role owned by that person and classified as an internal or external customer.
- **Inputs:** Screened identification attributes; the person, organization, title and role graphs; the core title and role taxonomies.
- **Outputs:** core:person (with core:hasTitle, core:hasRole, core:memberOf), core:organization, core:title and core:role instances or links to existing ones; a match report.
- **Guardrails:** No name or contact detail on a person instance or in an IRI (constraint voc-personal-data-placement). Uncertain matches go to review, never merged silently.
- **Acceptance tests:** Two interviews with the same person yield one person instance; two persons titled payroll manager share one title instance; shapes person-shape, title-shape and role-shape pass.
- **Depends on:** screen-asset
- **SSOT items:** title-normalization, voc-personal-data-placement
- **Requirements:** FR-VOC-008, FR-VOC-009, FR-VOC-010

## Microservice: assemble-persona-instance

- **Document ID:** SSA-VOC-MS-04
- **Stage:** Processing
- **Description:** Assembles one persona instance for a loaded VOC interview by linking, by IRI, the interview, the person and organization, the title and roles held at the interview, the profile attributes in seven facets, and the jobs, steps and outcomes. Records the run as a pr:persona-assembly with every part used. Copies no part.
- **Inputs:** The VOC identifier; the ten instance graphs; the core persona taxonomy (facet classification).
- **Outputs:** The persona graph: pr:persona-instance (status Draft), pr:profile-attribute, pr:persona-assembly.
- **Guardrails:** One persona instance per interview. Personal values only in the identification facet, marked pr:isPersonalData. Writes only to the persona graph.
- **Acceptance tests:** persona-instance-shape and profile-attribute-shape pass; a second run for the same interview replaces the Draft rather than adding another.
- **Depends on:** load-graph
- **SSOT items:** one-persona-per-interview, voc-personal-data-placement
- **Requirements:** FR-VOC-011, FR-VOC-012, FR-VOC-013

## Agent: voc-coding-agent

- **Document ID:** SSA-VOC-AG-01
- **Stage:** Processing
- **Description:** Drives the mapping of one interview to the appreciative inquiry template and the Jobs To Be Done model, and presents the proposals to a researcher for review.
- **Decides:** Which notes, excerpts, jobs, steps and outcomes to propose, and which existing templates they match.
- **Allowed actions:** propose-note, propose-excerpt, propose-job, propose-step, propose-outcome, request-review
- **Escalates to:** Customer insights researcher
- **Inputs:** Phased notes; template matches; researcher corrections from earlier interviews.
- **Outputs:** A review set for the researcher; accepted proposals passed to validate-graph.
- **Guardrails:** Cannot write to instances-customer-360. Cannot accept its own proposals. Stops when consent is not recorded.
- **Acceptance tests:** No item reaches the load without a recorded acceptance by a named researcher.
- **Depends on:** segment-inquiry-phases, code-jtbd-elements
- **SSOT items:** voc-consent-before-mapping, voc-no-protected-attributes
- **Requirements:** FR-VOC-005, FR-VOC-006, FR-VOC-007

## Agent: persona-assembly-agent

- **Document ID:** SSA-VOC-AG-02
- **Stage:** Processing
- **Description:** Orchestrates the assembly, review, activation and supersession of persona instances in the Persona Registry.
- **Decides:** When to assemble (after a successful load), when an instance supersedes another for the same person, and which instances to offer for review.
- **Allowed actions:** assemble, request-review, activate, retire
- **Escalates to:** Persona Registry steward
- **Inputs:** Load events from load-graph; review decisions.
- **Outputs:** Persona instance status changes; notifications through send-notification.
- **Guardrails:** Never deletes an instance; activation needs a named reviewer; retired instances stay readable.
- **Acceptance tests:** A reviewed instance becomes Active; a superseded one becomes Retired and keeps its links.
- **Depends on:** assemble-persona-instance, send-notification
- **SSOT items:** one-persona-per-interview, voc-retention
- **Requirements:** FR-VOC-014

## Rule: voc-consent-before-mapping

- **Document ID:** SSA-VOC-RU-01
- **Statement / logic:** A VOC interview is mapped to the instance graphs only if its persona interview records consent (ai:isConsentRecorded true); otherwise the run stops and the researcher is notified.
- **Rule type:** Validation
- **Domain:** Customer 360
- **Trigger / enforced at:** screen-asset; shape persona-interview-shape at validate-graph
- **Source authority:** Semantic Governance 2.5 §3.13
- **Requirements:** FR-VOC-003

## Rule: voc-no-protected-attributes

- **Document ID:** SSA-VOC-RU-02
- **Statement / logic:** No job, job step, desired outcome or profile attribute records age, gender, ethnicity, health or any other protected characteristic.
- **Rule type:** Policy
- **Domain:** Customer 360
- **Trigger / enforced at:** code-jtbd-elements; researcher review
- **Source authority:** Semantic Governance 2.5 §3.13, Rules
- **Requirements:** FR-VOC-007

## Rule: title-normalization

- **Document ID:** SSA-VOC-RU-03
- **Statement / logic:** A title heard in an interview is normalized to lower-case words joined by hyphens after removing seniority qualifiers that the title taxonomy does not distinguish; the result names the shared title instance, and the title is classified by the nearest concept of the core title taxonomy.
- **Rule type:** Derivation
- **Domain:** Party
- **Trigger / enforced at:** resolve-parties
- **Source authority:** Ontology Core 0.2.0; core title taxonomy 0.1.0
- **Requirements:** FR-VOC-009

## Rule: one-persona-per-interview

- **Document ID:** SSA-VOC-RU-04
- **Statement / logic:** Each VOC interview yields exactly one persona instance (pr:isAssembledFrom exactly one interview), and each interview is assembled into at most one instance.
- **Rule type:** Validation
- **Domain:** Customer 360
- **Trigger / enforced at:** assemble-persona-instance; persona-instance-shape
- **Source authority:** Semantic Architecture 7.3 D58
- **Requirements:** FR-VOC-011

## Constraint: voc-personal-data-placement

- **Document ID:** SSA-VOC-CO-01
- **Statement / logic:** No name, email, telephone or other personal value appears in an IRI or on a person instance; personal values exist only as identification-facet profile attributes marked pr:isPersonalData, readable by Persona Registry stewards.
- **Domain:** Customer 360
- **Trigger / enforced at:** screen-asset, resolve-parties, assemble-persona-instance; person-shape
- **Source authority:** Semantic Governance 2.5 §3.2 IG-04
- **Requirements:** FR-VOC-004

## Constraint: voc-retention

- **Document ID:** SSA-VOC-CO-02
- **Statement / logic:** VOC interview documents and attributes marked personal data are kept no longer than the retention period in their catalog record; at expiry personal attributes are removed and the persona instance is kept without them.
- **Domain:** Customer 360
- **Trigger / enforced at:** a scheduled sweep over the catalog records
- **Source authority:** Semantic Governance 2.5 §3.2 IG-08 (period to be set: SCR-VOC-2)
- **Requirements:** FR-VOC-004

## Calculation: inquiry-phase-coverage

- **Document ID:** SSA-VOC-CA-01
- **Formula:** notes with exactly one inquiry phase ÷ notes in the interview
- **Inputs:** persona-interview graph
- **Unit:** percent
- **Target:** 100 percent before load
- **Grain:** per interview
- **Owner:** Customer insights researcher
- **Requirements:** FR-VOC-005; outcome OUT-VOC-02

## Calculation: outcome-evidence-coverage

- **Document ID:** SSA-VOC-CA-02
- **Formula:** desired outcomes with at least one ai:isEvidenceFor excerpt ÷ desired outcomes coded from the interview
- **Inputs:** persona-interview and desired-outcome graphs
- **Unit:** percent
- **Target:** 100 percent
- **Grain:** per interview, rolled up per month
- **Owner:** Customer insights researcher
- **Requirements:** FR-VOC-006; outcome OUT-VOC-03

## Calculation: time-to-reviewed-persona

- **Document ID:** SSA-VOC-CA-03
- **Formula:** time a persona instance becomes Active − time its VOC interview was registered
- **Inputs:** voice-of-the-customer-interview graph (registration change record); persona graph (activation)
- **Unit:** working days
- **Target:** 5 working days or fewer
- **Grain:** per persona instance; median per month
- **Owner:** Persona Registry steward
- **Requirements:** FR-VOC-001, FR-VOC-014; outcome OUT-VOC-01

# Security, privacy and quality

- The instance repository is separate from the SKL. Read access to the identification facet is limited to Persona Registry stewards; every other consumer, the REG included, reads persona instances without personal attributes (FR-VOC-016).
- All writes go through validate-graph with shapes-domain-customer-360; a load is all or nothing.
- Every load and assembly writes a change record; every persona instance can be traced to the document, the excerpts and the researcher decisions behind it.
- Instance data is not promoted between environments; the synthetic example is for development only.

# Delivery waves

| Wave | Delivers | Requirements |
|---|-----------|-------|
| 0 | Load the CHG-004 SKL assets; create instances-customer-360; manual mapping of the first interviews with the shapes | SKL updates ER-VOC-1 to ER-VOC-6 |
| 1 | segment-inquiry-phases, code-jtbd-elements, resolve-parties, voc-coding-agent; rules and constraints; review queue | FR-VOC-001 to FR-VOC-010, FR-VOC-015 |
| 2 | assemble-persona-instance, persona-assembly-agent; Persona Registry page on the assembly; REG pin from the persona graph | FR-VOC-011 to FR-VOC-014, FR-VOC-016, FR-VOC-017 |

# Open items

- Retention period for VOC documents and personal attributes (SSOT change request SCR-VOC-2).
- GN-D8: whether the instance scope carries a tier word.
- Persona categories: deferred until enough persona instances exist to show commonalities.
- Whether recordings are kept, or only their transcripts.
