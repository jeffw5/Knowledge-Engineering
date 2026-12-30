---
title: "Requirements: VOC interview ingestion, Customer 360 instance graphs and the Persona Registry"
subtitle: "Requirements package REQ-VOC 0.1.0 · Draft · December 29, 2026"
author: "Jeffrey Wallk, Sr. Semantic Architect"
---

# Document control

| Field | Value |
|---|----------|
| Package | REQ-VOC 0.1.0 |
| Status | Draft: every record imports as Draft or Proposed |
| Change package | CHG-004 (voice of the customer, persona and party) |
| Machine-readable form | `REQ-VOC-0.1.0.json` (format ke-reg-requirements-package 1.0), beside this document |
| How to load | RE Workbench 2.5.0 › REG Explorer › Import requirements package |
| Sources | Semantic Governance 2.5 (Draft) sections 1.4, 3.2, 3.13; Semantic Architecture 7.3 sections 6.6, 8.6, 9.5; Requirements Engineering Architecture 2.1 sections 12.9, 12.10 |

# Purpose and scope

These requirements cover the work that turns a voice-of-the-customer (VOC) interview into evidence of customer value: storing the interview as a document, mapping it through the appreciative inquiry template to the Customer 360 instance graphs, resolving the people, organizations, titles and roles heard in it, assembling one persona instance per interview in the Persona Registry, and tracing the outcomes it evidences into the Requirements Engineering Graph (REG). The design is in Semantic Governance 2.5 (sections 1.4, 3.2, 3.13), Semantic Architecture 7.3 (sections 6.6, 8.6, 9.5) and REA 2.1 (sections 12.9, 12.10); the services are specified in the VOC and Persona Solution Architecture 0.1.

The requirements follow the three levels of REA 2.1: desired outcomes of the people who will use the capability, the features and sub-features that move them, and the shall-statements, with acceptance criteria and design parameters, that specify them. Persona instances are not part of the package: they come from VOC interviews once the services exist.

![The Persona Registry as an assembly of parts from the instance graphs](/home/claude/voc/fig/fig-c-persona-registry-assembly-nt.png){width=6.2in}

# Strategy context

Enterprise Analytics › Customer value from the voice of the customer › VOC interview ingestion and the Persona Registry (owner Jeffrey Wallk, Sr. Semantic Architect).

# Outcome level
## Personas and jobs

| Persona | Job | Kind | Job steps |
|------|--------|----|------------|
| Customer insights researcher (P-VOC-1) | JOB-VOC-1 Turn a VOC interview into evidence of customer value | Functional | JS-VOC-1 Capture and store the interview; JS-VOC-2 Place what was said in the inquiry phases; JS-VOC-3 Code jobs, steps, outcomes and the parties heard; JS-VOC-4 Review and publish the persona instance |
| Product owner (P-VOC-2) | JOB-VOC-2 Decide which features move customer value | Functional | JS-VOC-5 Find the persona instances and outcomes for a segment; JS-VOC-6 Trace a requirement back to the customer's words |
| Persona Registry steward (P-VOC-3) | JOB-VOC-3 Keep persona data trustworthy and lawful | Functional | JS-VOC-7 Control personal data and consent; JS-VOC-8 Supersede and retire persona instances |
| Product owner (P-VOC-2) | JOB-VOC-4 Feel confident that a persona reflects what the customer actually said | Emotional | — |

All three personas are internal customers of this capability.

## Desired outcomes

| ID | Desired outcome | Step | Direction | Metric |
|-----|------------|----|----|----|
| OUT-VOC-01 | Minimize the time from a finished interview to a reviewed persona instance (functional) | JS-VOC-4 | Minimize | working days |
| OUT-VOC-02 | Minimize the number of interview passages not placed in an inquiry phase (functional) | JS-VOC-2 | Minimize | passages per interview |
| OUT-VOC-03 | Minimize the number of jobs and outcomes recorded without a supporting excerpt (functional) | JS-VOC-3 | Minimize | unsupported items per interview |
| OUT-VOC-04 | Minimize the re-entry of people, organizations, titles and roles already held (functional) | JS-VOC-3 | Minimize | duplicate party records per month |
| OUT-VOC-05 | Minimize the time to find the persona instances for a role, title or segment (functional) | JS-VOC-5 | Minimize | minutes per search |
| OUT-VOC-06 | Minimize the number of steps to trace a requirement to the customer's words (functional) | JS-VOC-6 | Minimize | navigation steps |
| OUT-VOC-07 | Minimize the personal data held outside the identification facet (functional) | JS-VOC-7 | Minimize | personal values outside the facet |
| OUT-VOC-08 | Minimize the persona instances loaded without recorded consent (functional) | JS-VOC-7 | Minimize | instances without consent |
| OUT-VOC-09 | Minimize the persona instances left Active after they are superseded (functional) | JS-VOC-8 | Minimize | stale Active instances |
| OUT-VOC-10 | Feel confident that each persona instance says what the customer said (emotional) | JS-VOC-4 | Maximize | — |

## Policies that govern them

| ID | Policy | Kind | Source |
|-----|-----------|---|-----|
| POL-VOC-1 | **No protected attributes.** Personas, jobs and outcomes describe work, never age, gender, ethnicity, health or other protected characteristics. | Standard | Semantic Governance 2.5 §3.13, Rules |
| POL-VOC-2 | **Consent before mapping.** A VOC interview without recorded consent is not mapped to the instance graphs. | Standard | Semantic Governance 2.5 §3.13, Rules added in v2.5 |
| POL-VOC-3 | **Personal data out of IRIs and person instances.** No name or contact detail appears in an IRI or on a person instance; personal values are profile attributes marked as personal data. | Standard | Semantic Governance 2.5 §3.2 IG-04 |
| POL-VOC-4 | **Instance graphs validated before load.** Every load of a Customer 360 instance graph passes shapes-domain-customer-360; a violation blocks the load. | Standard | Semantic Governance 2.5 §3.2 IG-06 |
| POL-VOC-5 | **Instance data is not promoted.** Instance data is loaded per environment and never promoted; synthetic examples never reach production. | Standard | Semantic Governance 2.5 §3.2 IG-07 |

# Requirement level: features and sub-features

| ID | Feature | Addresses outcomes | Policies |
|-----|----------|-----|----|
| FT-VOC-1 | VOC interview capture and its instance graph. Register a VOC interview document, keep it in its repository and describe it in the voice-of-the-customer-interview graph. | OUT-VOC-01, OUT-VOC-08 | POL-VOC-2, POL-VOC-4 |
| FT-VOC-1.1 |   ↳ Document registration and checksum | OUT-VOC-01 | — |
| FT-VOC-1.2 |   ↳ Consent and personal-data screening | OUT-VOC-08, OUT-VOC-07 | POL-VOC-2, POL-VOC-3 |
| FT-VOC-2 | Appreciative inquiry mapping. Place every passage in the discover, dream, design or destiny phase and code excerpts as evidence for jobs, steps and outcomes. | OUT-VOC-02, OUT-VOC-03 | POL-VOC-1 |
| FT-VOC-2.1 |   ↳ Inquiry phase segmentation | OUT-VOC-02 | — |
| FT-VOC-2.2 |   ↳ Excerpt coding with researcher review | OUT-VOC-03, OUT-VOC-10 | — |
| FT-VOC-3 | Party resolution: person, organization, title and role. Resolve the parties heard to existing instances or mint new ones; titles shared, roles owned by one bearer. | OUT-VOC-04 | POL-VOC-3 |
| FT-VOC-3.1 |   ↳ Title normalization against the core title taxonomy | OUT-VOC-04, OUT-VOC-05 | — |
| FT-VOC-3.2 |   ↳ Customer role assignment, internal or external | OUT-VOC-05 | — |
| FT-VOC-4 | Persona Registry assembly. Assemble one persona instance per interview by linking its parts by IRI, with profile facets, provenance and status. | OUT-VOC-01, OUT-VOC-05, OUT-VOC-09, OUT-VOC-10 | POL-VOC-3, POL-VOC-4 |
| FT-VOC-4.1 |   ↳ Profile attributes in seven facets | OUT-VOC-05, OUT-VOC-07 | POL-VOC-3 |
| FT-VOC-4.2 |   ↳ Assembly provenance | OUT-VOC-10 | — |
| FT-VOC-4.3 |   ↳ Persona instance status lifecycle | OUT-VOC-09 | — |
| FT-VOC-5 | REG pin of persona instances and evidence lineage. Pin Active persona instances by IRI at the outcome level and trace outcome evidence to interview excerpts. | OUT-VOC-06, OUT-VOC-10 | — |
| FT-VOC-6 | Requirements package import. Import a REG requirements package (JSON) into the REG as Draft, with a preview of counts and conflicts. | OUT-VOC-06 | — |

# Specification level: shall-statements

Each shall-statement is allocated to one feature or sub-feature and addresses one outcome; its acceptance criteria are how it is verified.

## FR-VOC-001 · Document registration and checksum

**The ingestion service shall register each VOC interview document with a unique identifier VOC-nnnn, its repository location, media type and SHA-256 checksum in the voice-of-the-customer-interview graph.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-01 | — |

*Rationale.* The document stays in its repository; its IRI is the key every other instance links to.

- *AC-VOC-01 (Test).* SPARQL ASK: every ai:voice-of-the-customer-interview has exactly one identifier matching ^VOC-[0-9]{4,}$, one location, one media type and one checksum.
- *Design parameters.* DP-VOC-1: Instance IRI pattern https://www.insperity.com/resource/customer-360/{class}/{stable-id}; DP-VOC-3: VOC identifier VOC-nnnn as the stable key; derived ids -j, -s, -o
- *Structured form.* ai:voice-of-the-customer-interview shall has ai:hasDocumentChecksum (per document)

## FR-VOC-002 · Document registration and checksum

**The ingestion service shall detect a changed document by its checksum and create a new load rather than overwrite the earlier instances.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Should | People | OUT-VOC-01 | — |

*Rationale.* Instances keep the evidence they were coded from.

- *AC-VOC-02 (Test).* Loading a document whose checksum differs from the registered one produces a change record and leaves the earlier load intact.
- *Design parameters.* DP-VOC-3: VOC identifier VOC-nnnn as the stable key; derived ids -j, -s, -o

## FR-VOC-003 · Consent and personal-data screening

**The ingestion service shall not map an interview to any instance graph until consent is recorded on its persona interview.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| ComplianceRequirement | Must | People | OUT-VOC-08 | POL-VOC-2 |

*Rationale.* Policy POL-VOC-2.

- *AC-VOC-03 (Test).* SHACL: persona-interview-shape requires ai:isConsentRecorded true; a load without it is blocked.
- *Design parameters.* DP-VOC-4: SHACL shapes shapes-domain-customer-360 0.2.0

## FR-VOC-004 · Consent and personal-data screening

**The screening step shall locate personal data in the document and pass it on only as profile attributes marked pr:isPersonalData in the identification facet.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| ComplianceRequirement | Must | People | OUT-VOC-07 | POL-VOC-3 |

*Rationale.* Policy POL-VOC-3; personal data stays out of IRIs and person instances.

- *AC-VOC-04 (Test).* SHACL: person-shape forbids rdfs:label and skos:prefLabel on core:person; SPARQL ASK finds no IRI containing a name or email.
- *Design parameters.* DP-VOC-1: Instance IRI pattern https://www.insperity.com/resource/customer-360/{class}/{stable-id}; DP-VOC-6: Profile facets and taxonomy concepts of the core persona taxonomy

## FR-VOC-005 · Inquiry phase segmentation

**The mapping step shall place every note taken from the interview in exactly one inquiry phase: discover, dream, design or destiny.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-02 | — |

*Rationale.* Every interview is warehoused through the appreciative inquiry template.

- *AC-VOC-05 (Test).* SHACL: interview-note-shape requires exactly one ai:hasInquiryPhase.
- *Design parameters.* DP-VOC-4: SHACL shapes shapes-domain-customer-360 0.2.0

## FR-VOC-006 · Excerpt coding with researcher review

**The coding agent shall propose each job, job step and desired outcome together with at least one excerpt linked to it by ai:isEvidenceFor, and a researcher shall accept or correct the proposal before the load.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-03 | POL-VOC-1 |

*Rationale.* Evidence before authority; agents propose, people approve.

- *AC-VOC-06 (Demonstration).* A coded interview is reviewed in the workbench; no job, step or outcome reaches the load without an excerpt and a recorded acceptance.

## FR-VOC-007 · Excerpt coding with researcher review

**The coding agent shall not record age, gender, ethnicity, health or any other protected characteristic in a job, step, outcome or profile attribute.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| ControlRequirement | Must | People | OUT-VOC-03 | POL-VOC-1 |

*Rationale.* Policy POL-VOC-1.

- *AC-VOC-07 (Inspection).* A sample of coded interviews is inspected each release; any protected characteristic is a defect.

## FR-VOC-008 · Party resolution: person, organization, title and role

**The party resolution step shall link the interviewee to an existing person instance when one is matched, and mint an opaque identifier only for a new person.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-04 | — |

*Rationale.* Avoids duplicate parties across interviews.

- *AC-VOC-08 (Test).* Two interviews with the same matched person produce one core:person with two persona instances.
- *Design parameters.* DP-VOC-1: Instance IRI pattern https://www.insperity.com/resource/customer-360/{class}/{stable-id}

## FR-VOC-009 · Title normalization against the core title taxonomy

**The party resolution step shall link each person to a shared core:title instance named from the normalized title, classified by one concept of the core title taxonomy, through core:hasTitle.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-04 | — |

*Rationale.* Title is mapped to person and organization the way role is (Ontology Core 0.2.0).

- *AC-VOC-09 (Test).* SHACL: title-shape requires one skos:prefLabel and one dcterms:subject in the core title taxonomy; two persons with the title payroll manager share one instance.
- *Design parameters.* DP-VOC-5: Title normalization rule (lower-case hyphenated designation)
- *Structured form.* core:person shall core:hasTitle core:title (when a title is heard)

## FR-VOC-010 · Customer role assignment, internal or external

**The party resolution step shall give each interviewed person a role owned by that person and classified as an internal or an external customer in the core role taxonomy 0.2.0.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-05 | — |

*Rationale.* Whether a persona is internal or external is a role, not a literal (D59).

- *AC-VOC-10 (Test).* SHACL: role-shape requires exactly one core:roleOf and a dcterms:subject in the core role taxonomy; every persona instance includes a customer role.

## FR-VOC-011 · Persona Registry assembly

**The Persona Registry assembly service shall assemble exactly one persona instance per VOC interview, linked by IRI to its interview, person, organization, title, roles, profile attributes, jobs, job steps and desired outcomes, and copy none of them.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-01 | POL-VOC-4 |

*Rationale.* The registry is an assembly of parts from the instance graphs.

- *AC-VOC-11 (Test).* SHACL: persona-instance-shape (at most one pr:isAssembledFrom, one pr:representsPerson, at least one pr:includesRole); an Active instance has at least one core:performsJob; SPARQL ASK finds no persona graph triple about a part other than the links.
- *Design parameters.* DP-VOC-2: One named graph per class in instances-customer-360; DP-VOC-7: Persona assembly record (pr:persona-assembly, pr:usedPart)

## FR-VOC-012 · Profile attributes in seven facets

**The assembly service shall place each profile attribute in one of the seven profile facets and classify it with one concept of the core persona or party taxonomy.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-05 | POL-VOC-3 |

*Rationale.* Identification, demographics, party, preferences, type, history and event.

- *AC-VOC-12 (Test).* SHACL: profile-attribute-shape requires one key, value, facet, dcterms:subject and isPersonalData.
- *Design parameters.* DP-VOC-6: Profile facets and taxonomy concepts of the core persona taxonomy

## FR-VOC-013 · Assembly provenance

**The assembly service shall record each run as a pr:persona-assembly with its finish time and every part it used.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-10 | — |

*Rationale.* Provenance lets a product owner see what a persona rests on.

- *AC-VOC-13 (Test).* Every persona instance has pr:wasAssembledBy a run whose pr:usedPart includes its interview.
- *Design parameters.* DP-VOC-7: Persona assembly record (pr:persona-assembly, pr:usedPart)

## FR-VOC-014 · Persona instance status lifecycle

**The Persona Registry shall hold a persona instance as Draft until a researcher reviews it, as Active once reviewed, and as Retired, never deleted, when it is superseded.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-09 | — |

*Rationale.* Persona instances are evidence; history must survive.

- *AC-VOC-14 (Demonstration).* A persona instance is reviewed, activated and superseded in the workbench; the retired instance remains readable.

## FR-VOC-015 · Persona Registry assembly

**The ingestion and assembly services shall load the instance graphs of one interview only when all of them pass shapes-domain-customer-360, and shall load nothing otherwise.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| NonFunctionalRequirement | Must | People | OUT-VOC-01 | POL-VOC-4 |

*Rationale.* Policy POL-VOC-4; a partial load would break the lineage.

- *AC-VOC-15 (Test).* A load with one violating graph leaves instances-customer-360 unchanged and reports the violation.
- *Design parameters.* DP-VOC-4: SHACL shapes shapes-domain-customer-360 0.2.0

## FR-VOC-016 · REG pin of persona instances and evidence lineage

**The RE Workbench shall pin Active persona instances into the REG by IRI with their jobs, job steps and outcomes, without any profile attribute or personal data.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-06 | POL-VOC-3 |

*Rationale.* RE-D19.

- *AC-VOC-16 (Test).* After a pin, SPARQL on the REG finds the persona instance IRI and no pr:hasAttributeValue.

## FR-VOC-017 · REG pin of persona instances and evidence lineage

**The REG lineage view shall trace a shall-statement through its feature and outcome to the interview excerpts that evidence the outcome.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Should | People | OUT-VOC-06 | — |

*Rationale.* RE-D20; the customer's words at the end of the thread.

- *AC-VOC-17 (Demonstration).* Selecting a shall-statement in the Lineage Graph shows the excerpt text of its outcome's evidence.

## FR-VOC-018 · Requirements package import

**The RE Workbench shall import a requirements package into the REG as Draft or Proposed records, preview counts and ID conflicts first, and never overwrite an existing record unless the user chooses to.**

| Class | Priority | Right Value | Outcome | Policies |
|----------|---|---|----|---|
| FunctionalRequirement | Must | People | OUT-VOC-06 | — |

*Rationale.* RE-D21.

- *AC-VOC-18 (Test).* Importing REQ-VOC 0.1.0 into an empty REG adds every record with Draft or Proposed status; importing it again reports every ID as a conflict and changes nothing.
- *Design parameters.* DP-VOC-8: REG requirements package format ke-reg-requirements-package 1.0

# Design elements: agents and services

| ID | Name | Kind | Feature | Registry entry | Status |
|----|------|---|----|------|----|
| DE-VOC-1 | Inbound orchestration agent | agent | FT-VOC-1 | inbound-orchestration-agent | Planned |
| DE-VOC-2 | Locate, access and extract asset | service | FT-VOC-1.1 | extract-asset | Planned |
| DE-VOC-3 | Screen asset (personal data and consent) | service | FT-VOC-1.2 | screen-asset | Planned |
| DE-VOC-4 | Segment inquiry phases | service | FT-VOC-2.1 | segment-inquiry-phases | Proposed |
| DE-VOC-5 | VOC coding agent | agent | FT-VOC-2.2 | voc-coding-agent | Proposed |
| DE-VOC-6 | Code JTBD elements | service | FT-VOC-2.2 | code-jtbd-elements | Proposed |
| DE-VOC-7 | Resolve parties | service | FT-VOC-3 | resolve-parties | Proposed |
| DE-VOC-8 | Assemble persona instance | service | FT-VOC-4 | assemble-persona-instance | Proposed |
| DE-VOC-9 | Persona assembly agent | agent | FT-VOC-4 | persona-assembly-agent | Proposed |
| DE-VOC-10 | Validate, package and load graph | service | FT-VOC-1 | load-graph | Planned |
| DE-VOC-11 | RE Workbench requirements import | service | FT-VOC-6 | — | Built (RE Workbench 2.5.0) |

# Execution roadmaps
## Semantic Services registry

| ID | Entry | Type | Contract | Wave |
|----|-----|---|-----------|--|
| RP-VOC-1 | segment-inquiry-phases | microservice | Splits extracted interview text into notes and assigns each to discover, dream, design or destiny; emits ai:interview-note triples. | 1 |
| RP-VOC-2 | code-jtbd-elements | microservice | Proposes jobs, job steps and desired outcomes with the excerpts that evidence them; never writes without review. | 1 |
| RP-VOC-3 | resolve-parties | microservice | Matches or mints person, organization, title and role instances; normalizes titles; assigns customer roles. | 1 |
| RP-VOC-4 | assemble-persona-instance | microservice | Assembles one persona instance per interview by IRI links and records the assembly run. | 2 |
| RP-VOC-5 | voc-coding-agent | agent | Drives phase segmentation and JTBD coding, presents proposals for researcher review; allowed actions: propose-note, propose-excerpt, propose-job, propose-outcome. | 1 |
| RP-VOC-6 | persona-assembly-agent | agent | Orchestrates the assembly, status changes and supersession of persona instances; allowed actions: assemble, activate, retire. | 2 |

## SKL updates

| ID | Term | Proposed change | Fulfils |
|----|-----|----------|----|
| ER-VOC-1 | core:title | Ontology Core 0.2.0: core:title, core:hasTitle, core:titleOf, core:signifiesRole (CHG-004) | FR-VOC-009 |
| ER-VOC-2 | Core title vocabulary and taxonomy | vocabulary-core-title and taxonomy-core-title 0.1.0 | FR-VOC-009 |
| ER-VOC-3 | Customer role | vocabulary-core-role and taxonomy-core-role 0.2.0: customer, internal customer, external customer | FR-VOC-010 |
| ER-VOC-4 | ai:voice-of-the-customer-interview | Appreciative Inquiry ontology 0.4.0: the VOC interview document and its links | FR-VOC-001, FR-VOC-005 |
| ER-VOC-5 | Persona registry ontology | ontology-domain-persona-registry 0.3.0: persona instance assembly and persona profile terms | FR-VOC-011, FR-VOC-012, FR-VOC-013 |
| ER-VOC-6 | Customer 360 instance shapes | shapes-domain-customer-360 0.2.0 | FR-VOC-015 |

The SKL updates are delivered by the CHG-004 load set (Semantic Governance/Change Packages/CHG-004_VOC_Persona_Party/ttl).

## SSOT change requests

| ID | Item | Proposed | For |
|-----|-----|----------|----|
| SCR-VOC-1 | Consent rule for VOC interviews | Rule: an interview is mapped only when consent is recorded; the evidence of consent is kept with the document. | FR-VOC-003 |
| SCR-VOC-2 | Retention of VOC documents and personal profile attributes | Constraint: retention period per document class and for attributes marked personal data; deletion or anonymization on expiry. | FR-VOC-004 |
| SCR-VOC-3 | Title normalization | Rule: how a spoken title is normalized to a shared title instance and its taxonomy concept. | FR-VOC-009 |

# Traceability

| Outcome | Features | Shall-statements |
|---|-------|-------|
| OUT-VOC-01 | FT-VOC-1, FT-VOC-1.1, FT-VOC-4 | FR-VOC-001, FR-VOC-002, FR-VOC-011, FR-VOC-015 |
| OUT-VOC-02 | FT-VOC-2, FT-VOC-2.1 | FR-VOC-005 |
| OUT-VOC-03 | FT-VOC-2, FT-VOC-2.2 | FR-VOC-006, FR-VOC-007 |
| OUT-VOC-04 | FT-VOC-3, FT-VOC-3.1 | FR-VOC-008, FR-VOC-009 |
| OUT-VOC-05 | FT-VOC-3.1, FT-VOC-3.2, FT-VOC-4, FT-VOC-4.1 | FR-VOC-010, FR-VOC-012 |
| OUT-VOC-06 | FT-VOC-5, FT-VOC-6 | FR-VOC-016, FR-VOC-017, FR-VOC-018 |
| OUT-VOC-07 | FT-VOC-1.2, FT-VOC-4.1 | FR-VOC-004 |
| OUT-VOC-08 | FT-VOC-1, FT-VOC-1.2 | FR-VOC-003 |
| OUT-VOC-09 | FT-VOC-4, FT-VOC-4.3 | FR-VOC-014 |
| OUT-VOC-10 | FT-VOC-2.2, FT-VOC-4, FT-VOC-4.2, FT-VOC-5 | FR-VOC-013 |

# Loading this package

1. Open the RE Workbench through `start.command` with GraphDB running, and open **REG Explorer**.
2. Choose **Import requirements package** and pick `REQ-VOC-0.1.0.json`.
3. Read the preview: new records, conflicts with records already in the REG, and references that cannot be resolved. Choose **Import into the REG**.
4. Approve outcomes, features and shall-statements through the usual reviews (REA 2.1 section 12.6); the import approves nothing.
