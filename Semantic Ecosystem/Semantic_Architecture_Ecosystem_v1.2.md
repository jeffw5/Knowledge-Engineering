# Semantic Architecture Ecosystem (SAE): Version 1.2

Dec 12, 2026 · @jeffrey

## 1. Document control

This is version 1.2, issued 2026-12-12, of the Semantic Architecture Ecosystem (SAE): the meta-architecture that keeps five separate architectures consistent with each other. Those five are the Semantic Architecture, the Requirements Engineering Architecture, the Governance Architecture (the logic SSOT), the Target Operating Model (TOM) and the Engineering Realization Architecture (ERA), whose build, test and deployment work is carried out by the Virtual Team of agents. The SAE does not replace any of them. It defines who owns which artifact type, the header every artifact carries, the typed edges between architectures, one shared lifecycle, the change flow and the checks that hold it together. The Semantic Architecture hosts the SAE as its meta-model and governance graph; the SAE states the rules, and each member architecture applies them inside its own boundary.

| **Field** | **Value** |
| --- | --- |
| Document | Semantic Architecture Ecosystem (SAE) |
| Current version | 1.2, issued 2026-12-12. A minor change on 1.1: all five member architectures now apply the SAE in issued versions, and this version records them, settles the TOM's place in the authority map and lifecycle, moves E13 from Open to Proposed, adds E16 and adds the SAE Explorer as a companion. Version 1.1 was a minor change on 1.0: the member called the Virtual Team Architecture is renamed the Engineering Realization Architecture (ERA), named for what it owns (the realization of released artifacts as running, verified systems) rather than for who does the work; the Virtual Team remains the name of its agent team (E15). Version 1.0 was the first version: the authority map, common artifact header, dependency graph, meta-lifecycle, change flow and meta-checks for five member architectures, and the changes each member must make to adopt them (section 13). |
| Supersedes | v1.1 (2026-12-12) |
| Owner | Jeffrey Wallk |
| Status | Draft. Issued for review, not yet reviewed by the governance council |
| Host | Semantic Architecture v7.2 (12 Dec 2026). The SAE is the meta-architecture the Semantic Architecture hosts; its section 18 holds the meta-model and governance graph that implement the rules in this document (E2). |
| Companion | The [Semantic architecture ecosystem deck](https://claude.ai/artifact/X2aBrtBZdvziAo2U9fumtP), a presentation for business and technical readers, and the [SAE architecture change list](https://claude.ai/artifact/Cuud47LWzT9zESieZauqWW), the checklist of changes per member architecture, and the [SAE Dashboard](https://claude.ai/artifact/2YkytWQznzakLdsVE38rxk), the status dashboard and interactive explorer generated from this document and the change list (from 1.2; it folds in the former SAE Explorer), are built from this document; each states nothing this document does not. |
| Member architectures | Semantic Architecture v7.2 (12 Dec 2026); Requirements Engineering Architecture v1.1 (12 Dec 2026); SSOT Logic Architecture v4 and SSOT Catalog v1.1 (12 Dec 2026); TOM Architecture v1.6 (draft, 12 Dec 2026); Engineering Realization Architecture v2.0 (12 Dec 2026), which supersedes the Virtual Engineering Team and Agentic Fabric Specification (version 1, 23 Nov 2026) |
| Review cadence | Proposed: at each Semantic Architecture delivery gate (G0 21 Dec 2026, G1 8 Mar 2027, G2 3 May 2027, G3 24 May 2027), whenever a member architecture issues a major version, and on any change class in section 15.1 |

### Versioning rules

- **Number.** MAJOR.MINOR. A major change alters an ecosystem invariant (4.2), adds or removes a member architecture, moves ownership of an artifact type between members, changes a meta-lifecycle state, changes the propagation rule of an edge type, or changes a required field of the common header. A minor change adds or extends a capability without breaking an invariant: a new edge subtype, a meta-check, a tool, a section. Wording and correction fixes do not take a new number; record them in the version history as a revision note.
- **Status.** Draft, In review, Approved, Superseded. Only the council moves a version to Approved.
- **History.** Never edit a past row of the version history. Add a new row at the top.
- **Decisions.** Every open or proposed decision lives in the decision register (section 14). A version is not Approved while a decision it depends on is open.
- **Members.** A member architecture's own version moves on its own rules. When a member's change touches an SAE rule, the SAE takes the change first and the member follows (section 15.3).

## 2. Version history

Version 1.2 is the newest row; add each later version above it.

| **Version** | **Date** | **Class** | **What changed** | **Sources** |
| --- | --- | --- | --- | --- |
| 1.2 | 2026-12-12 | Minor | Records the adoption of the SAE by all five members in issued versions: Semantic Architecture 7.2, Requirements Engineering Architecture 1.1, SSOT Logic Architecture v4 and SSOT Catalog v1.1, TOM Architecture 1.6 and Engineering Realization Architecture 2.0 (sections 1, 13, 14.1, 16). Fills the TOM's row in the authority map and its meta-lifecycle mapping from TOM 1.6, and names the ERA's proposed owner role (6.1, 9.2). Rewrites 5.4 from the TOM document. Moves E13 from Open to Proposed on the proposal now in TOM 1.6; E14 stays Open, since no member yet defines the measure; records where each other decision is applied; adds E16 on the proposed owner roles (14.2). Answers or narrows four open questions (14.4). Adds the TOM to Keep in step and the SAE Explorer as a companion built from this document (1, 15.3). No invariant, owner, edge type, lifecycle state or header field changes. | The member documents named; TOM Architecture v1.6, section 1.8; SAE architecture change list, waves 1 to 4 |
| 1.1 | 2026-12-12 | Minor | Renames the member Virtual Team Architecture to Engineering Realization Architecture (ERA), named for what it owns: the build, test and deployment that turn released artifacts into running, verified systems, in both lanes (semantic services and governance engineering). The name follows systems engineering usage, where implementation, integration, verification and transition are the realization processes (ISO/IEC/IEEE 15288), and matches the SAE's realizes edges and meta-check MC-08. The Virtual Team stays the name of the agent team (Router, Builder, Tester, Maintenance) that carries out the ERA's work. Updates sections 1, 3, 4, 5.5, 6, 8.2, 9, 10, 13, 14, 15.3 and Addendum A, and Figure 1. Adds decision E15. No invariant, owner, edge type, lifecycle state or header field changes. Earlier version rows and the changes listed for 1.0 keep the old name. | Owner statement of 12 Dec 2026 |
| 1.0 | 2026-12-12 | Major (first issue) | First version. Defines the five member architectures and what each owns (section 5); the authority map (6); the common artifact header (7); the dependency graph with propagation rules, realizes edges, policy lineage and crosswalks (8); the meta-lifecycle and each member's state mapping (9); the change flow and the prediction-against-observation loop (10); the meta-checks (11); the place of external tools, including Kotar and Flexo (12); the changes each member must make (13); and decisions E1 to E14. Places the SAE in the Semantic Architecture as its meta-model and governance graph. | Semantic Architecture v7.1; Requirements Engineering Architecture v1.0; REG lifecycle model and GraphDB layout; SSOT Logic Architecture v3; SSOT Catalog; Virtual Engineering Team and Agentic Fabric Specification; SKL Semantic Services Design Frameworks and Agent Catalog; Kotar features and user manual; owner statements of 12 Dec 2026 |

**Revision note, 12 Dec 2026 (no new number).** Records waves 1 to 4: Semantic Architecture 7.2, SSOT Logic Architecture v4, SSOT Catalog v1.1, Requirements Engineering Architecture v1.1, Engineering Realization Architecture v2.0 and TOM Architecture v1.6 are issued. The TOM's owners, change cycle and lifecycle mapping replace the placeholders in 6.1 and 9.2. The SKL Retired state in 9.2 comes from Semantic Architecture 7.2 (18.6), and section 13 shows the versions issued.

**Revision note, 12 Dec 2026 (no new number).** The acronym is now SAE (Semantic Architecture Ecosystem) in this document, its companions and the member documents, replacing SEA; nothing else changed. Exports of versions 1.0 and 1.1 keep SEA as issued.

**Revision note, 12 Dec 2026 (no new number).** The SAE Explorer is folded into the SAE Dashboard, one companion with a navigator in the KE Workbench style: ecosystem status, a page per member architecture, the rules, adoption, versioning, a reference document library and release notes. Sections 1 and 15.3 name the dashboard; nothing else changed.

### Changes in 1.2 that alter earlier statements

- **The TOM in the authority map.** Version 1.1 left the TOM's store, change cycle, owner role and lifecycle mapping to confirm. They come from TOM Architecture 1.6: roles and assignments are kept in the TOM document and applied through the Personas and Jobs access layer, change by effective-dated Council approval, and map onto the five meta-lifecycle states (6.1, 9.2).
- **Owner roles.** The SAE meta-model is approved by the Council and maintained by Knowledge Engineering, with the Sr. Semantic Architect as design authority; the ERA is owned by AI Agent Engineering. Both are proposed in TOM 1.6 and recorded as E16; 6.1 still names the semantic architect for the meta-model until E16 is decided.
- **Disposal of impact sets (E13).** Version 1.1 held this open. TOM 1.6 proposes who disposes each edge type and how quickly; E13 is now Proposed.

### Changes in 1.1 that alter earlier statements

- **Name.** The member architecture is the Engineering Realization Architecture (ERA). Version 1.0 calls it the Virtual Team Architecture; the version history and the changes listed for 1.0 keep that name.
- **Architecture and team.** The ERA is the architecture: it owns build runs, handoff payloads and its agents' prompts. The Virtual Team is the team of agents that carries out its work. Where 1.0 says the Virtual Team owns something, read the ERA; where it says the Virtual Team builds or tests, the wording stands.

### Changes in 1.0 that alter statements in member architectures

- **Policy and measure ownership.** The REG lifecycle layout lists policies and SSOT designations as SKL-owned, and the SSOT Catalog (section 1a) places measure templates in the SKL. From SAE 1.0 the SKL owns what a policy or measure means, and the SSOT owns how it decides or computes (E1).
- **A fourth owner in the REG.** The REG ownership table names the REG, Personas and Jobs and the SKL. From SAE 1.0 the SSOT is a fourth owner, held as a pinned, read-only snapshot per baseline (E3).
- **One way into the Virtual Team.** The SSOT compile pipeline runs on its own CI today. From SAE 1.0 each SSOT compile target is a REG design element, so both Virtual Team lanes receive build packets (E5).
- **Approval by a model.** The Virtual Team specification lets an LLM Tester set APPROVED. From SAE 1.0 a verdict comes from executed tests, and the owning architecture decides acceptance (E6).
- **SysML v2 tooling.** REA v1.0 leaves open whether to generate SysML v2 text only or also synchronize with an API endpoint. From SAE 1.0 the REG generates it and publishes each baseline to Flexo, with Kotar as a review client (E9).

## 3. Purpose and scope

The SAE keeps meaning, logic, engineering intent, roles and builds consistent across five architectures that each change on their own cycle, so that a proposed change shows its impact before it ships and every running behavior traces back to the regulation, requirement and rule version behind it.

**In scope**

- The five member architectures and the artifact types each one owns.
- The authority map: exactly one owner for each artifact type.
- The common artifact header every governed artifact carries.
- The dependency graph: typed, versioned edges between architectures, down to the systems running in production.
- Policy lineage from regulations, standards, disciplines and internal policies, and the crosswalks between overlapping sources.
- One meta-lifecycle and each member's mapping onto it.
- The change flow, impact analysis and the comparison of predicted with observed impact.
- The meta-checks run against every member, the Semantic Architecture included.
- How external tools, such as Kotar and Flexo, connect as clients.

**Out of scope**

- The content of each member architecture. Each keeps its own document, store, lifecycle and owners.
- Approval decisions. Governance's authority matrix decides who signs off a change; the SAE supplies the impact set.
- Assigning people to roles, which the TOM owns.
- Running change management day to day, which its process owner runs.
- How builds execute, which the Engineering Realization Architecture specifies.
- Choice of tools outside the semantic layer. The design is stack-independent; GraphDB is assumed for the governance graph because it already holds the SKL and the REG.

**Readers.** Council members and architecture owners read sections 3 to 6, 13 and 14. Engineers and knowledge engineers read sections 6 to 12. Owners of a member architecture read section 5 for their own breakout and section 13 for the changes it must make.

## 4. Ecosystem at a glance

Four architectures publish released artifacts, the meta-architecture pins their versions and walks impact across them, and the Engineering Realization Architecture (ERA) is the only path from released artifacts to running systems.

![](media/sea_v1.1_fig01.png)

*Figure 1. The ecosystem: 4 publishing architectures, 1 meta-architecture, 1 realization layer*

Read the diagram top to bottom. The four architectures release artifacts in their own stores; the meta-architecture holds the rules that tie them together; the ERA builds from pinned versions; findings and measures from production come back to the meta-architecture.

### 4.1 Flow

1. **Own.** Each artifact type has one owning architecture, which authors, reviews and releases it in its own store on its own cycle.
2. **Describe.** Every released artifact carries the common header, so any architecture can read its identity, version, state and provenance the same way.
3. **Reference.** An architecture uses another's artifact only through a typed, versioned edge to a released version, never by copying it.
4. **Change.** A proposed change is classified, its impact is walked across the edges, and every impacted owner responds before it is released.
5. **Realize.** The ERA's Virtual Team builds from released, pinned versions and posts executed results; the owning architecture accepts or rejects.
6. **Observe and learn.** Run-time measures show what really moved; an effect no edge predicted becomes a new edge.

### 4.2 Ecosystem invariants

1. **One authority.** Each artifact type has exactly one owning architecture.
2. **Reference, never copy.** A link between architectures is a versioned reference to a released artifact.
3. **Released means immutable.** A released artifact is never edited, only superseded.
4. **Generated views are never sources.** A specification, SysML model, dashboard or compiled rule is rebuilt from its source, never edited.
5. **The generator never grades itself.** Checks that rely on a language model advise; executed tests and deterministic rules decide.
6. **Every running component has a full chain.** It traces to its design element, baseline, rule versions, concepts, owner and build run.
7. **Machines propose, people decide.** Agents and tools file findings and proposals; the owning architecture accepts.
8. **Impact is measured, not assumed.** Predicted impact is compared with observed impact on every release.

## 5. Member architectures

Each member keeps its own document, store, lifecycle and owners; this section states only what each contributes to the ecosystem and what it depends on from the others.

### 5.1 Semantic Architecture

The Semantic Architecture owns meaning: concepts, vocabularies, taxonomies, ontologies, lexicons, mappings and glossaries in four tiers (core, domain, enterprise, customer), held in the SKL, and the twelve baseline semantic services in four groups that ingest, process and publish them. Its graph classes and IRI rules (its section 6.4) apply to every member's graphs. It hosts the SAE: the meta-model ontology, the governance graph, policy lineage, the impact walk and the meta-checks. It depends on the SSOT for the rules its services enforce and on the ERA for building its services.

### 5.2 Requirements Engineering Architecture

The Requirements Engineering Architecture owns engineering intent in the Requirements Engineering Graph (REG): stakeholder needs, requirements, unsafe control action constraints, acceptance criteria, design parameters, process variables, design elements, interfaces, baselines, verification results and change records. Specifications, SysML v2 text, OSLC resources and build packets are generated from a released baseline and never edited as sources. Deterministic checks block a baseline; checks that rely on a language model advise. It depends on the SKL for meaning, the SSOT for logic, and the ERA for builds and verification results.

### 5.3 Governance Architecture (SSOT)

The Governance Architecture owns logic in the single source of truth: rules, constraints, logic and calculations, each with an ID, pillar, statement or formula, parameters, effective dates, version, owner, enforcement point and the measure that tests it. Items are indexed by five pillars (data, analytics, semantics, AI, decisions); the catalog's working set is 73 measures built from nine calculation templates. Each item is written once and compiled to every runtime that needs it. It depends on the SKL for the meaning of the terms its items use.

### 5.4 Target Operating Model

The TOM owns who does the work: the people assigned to every role the other members name, and 18 operating measures across value, risk, privacy, security and service levels. It depends on Governance for which approvals need which role. TOM Architecture 1.6 (section 1.8) applies the SAE: it places every owner role the other members name in one of its three rings (lead, validate, support), proposes who disposes an impact set and how quickly, maps its roles onto the Personas and Jobs access layer, maps its own artifacts onto the meta-lifecycle and tags its 18 measures with a lifecycle phase. The people for each role are still to be named.

### 5.5 Engineering Realization Architecture (ERA)

The Engineering Realization Architecture owns the realization of released artifacts as running, verified systems: their build, test and deployment. It owns build runs, handoff payloads and its own agents' prompts. Its work is carried out by the Virtual Team, a hub-and-spoke team of agents (a Router that routes and builds nothing, a Builder, an isolated Tester and a Maintenance agent). The ERA turns released baselines into running systems through two lanes: semantic services (inbound, processing and outbound microservices and runtime agents) and governance engineering (SHACL bundles, DMN, decision-api rules, measure jobs and breaker settings). It owns no knowledge, logic or requirements, and depends on every other member for what it builds. Its name follows systems engineering usage, where implementation, integration, verification and transition are the realization processes (ISO/IEC/IEEE 15288), and matches the SAE's realizes edges (8.2).

## 6. Authority map

Every artifact type has exactly one owning architecture; every other member that needs it holds a pinned, read-only reference.

### 6.1 Owners

| **Architecture** | **Authoritative for** | **Store** | **Change cycle** | **Owner role** |
| --- | --- | --- | --- | --- |
| Semantic | Meaning: concepts, vocabularies, taxonomies, ontologies, lexicons, mappings, glossaries; policy concepts; measure identity; the SAE meta-model | SKL in GraphDB | SKL releases | Domain stewards; semantic architect for the meta-model |
| Requirements | Intent: needs, requirements, UCA constraints, acceptance criteria, design parameters, design elements, interfaces, baselines, verification results | REG in GraphDB | Immutable baselines | RE Gateway Team |
| Governance | Logic: rules, constraints, logic, calculations, measure templates, trigger rules, tolerances | SSOT repository and artifact registry | SemVer per item | Pillar owners |
| Operating model | People assigned to roles; operating measures | TOM document; assignments applied through the Personas and Jobs access layer | Council approval, effective-dated | Semantic Governance Council |
| Engineering realization (ERA) | Build runs, handoff payloads, build-agent prompts | REG verification graph | Build cycles within a baseline | AI Agent Engineering (proposed in TOM 1.6) |
| Personas and Jobs | Personas, jobs, job steps, desired outcomes | Personas and Jobs catalog | Its own releases | Personas and Jobs (outside the five; referenced by the SKL and the REG) |

### 6.2 Rules

- **One owner.** An artifact type appears in exactly one row. A meta-check fails any artifact asserted by an architecture that does not own its type.
- **Pin, don't copy.** A member that needs another's artifact holds a pinned snapshot per release (the REG holds an SKL snapshot and an SSOT snapshot per baseline) or a versioned reference. It never re-authors the content.
- **Gaps become requests.** A member that needs something the owner lacks files a change request with that owner (an SKL update request, an SSOT change request), never a local stand-in.
- **Meaning in the SKL, logic in the SSOT.** For policies and measures, the SKL holds identity and definition; the SSOT holds the items that decide or compute (E1).
- **Runtime agents belong to their service.** A semantic service owns its runtime agents' prompts; the Virtual Team's Maintenance agent may only propose changes to them (E7).

## 7. Common artifact header

Every governed artifact in every member carries the same header, published as a SHACL shape in the governance graph; members keep their own stores and add their own fields below it.

### 7.1 Fields

| **Field** | **Required** | **Meaning** |
| --- | --- | --- |
| IRI | Yes | Stable identifier under the owning architecture's namespace, following Semantic Architecture section 6.4 |
| Artifact type | Yes | A type from the authority map; decides the owning architecture |
| Owning architecture | Yes | One of the five members, or Personas and Jobs |
| Owner role | Yes | The role accountable for it; the TOM assigns the person |
| Version | Yes | The owner's version scheme: SemVer for SSOT items, baseline version for REG artifacts, release for SKL assets |
| Lifecycle state | Yes | The owner's state and its meta-lifecycle state (section 9) |
| Effective from, effective to | Yes for rules and policies | The dates an item is in force |
| Provenance | Yes | PROV-O: who, what, when, from which service, and the change record (KGCL) that produced it |
| Pillar | Yes for SSOT items and measures | One of the five governance pillars |
| Built against | Yes for built artifacts | The baseline IRI the artifact was built from (`spec:builtAgainst`) |
| Content digest | Yes for baselines and releases | A hash of the released content, so a reference can be checked |

### 7.2 Rules

- A required field missing on a released artifact fails the release.
- The header is metadata, not a second copy: an owner's own fields stay in its own store.
- Generated artifacts (a specification, a SysML model, a compiled rule bundle) carry the header of their source plus their own build provenance.

## 8. Dependency graph

Every link between architectures is a typed edge to a released version, and each edge type says how a change travels along it; that is what makes impact analysis a deterministic walk instead of a guess.

### 8.1 Edge types and propagation

| **Propagation** | **Meaning** | **Example** |
| --- | --- | --- |
| Breaks | A change to the target can make the source wrong or unbuildable | A requirement's measurable bound points at an SSOT calculation |
| Requires review | A change to the target needs the source's owner to check it | A requirement maps to an SKL concept whose definition changes |
| Informs | A change to the target is reported to the source's owner, with no action required | A dashboard reads a measure whose description is reworded |

The change flow (section 10) combines an edge's propagation with the change's severity: a major change on a *breaks* edge blocks release until the source's owner disposes it; a minor change on an *informs* edge only notifies.

### 8.2 Realizes edges

Each running component links to everything it was built from: its REG design element and baseline, the SSOT item versions it compiles, the SKL snapshot it uses, its owner role in the TOM, and the ERA build run that produced it. With these edges, the impact walk reaches production: a change to an SSOT item shows which builds compiled it and which running services carry it.

### 8.3 Policy lineage

A policy is an SKL concept with instances that map to each other and trace back to their sources. Sources are of four kinds: regulations (domestic and international, at many levels, often overlapping), standards (ISO, IEEE), disciplines (systems engineering, data engineering, prompt engineering, supply chain management) and internal, company-specific policies.

- **Typed links between instances.** Derives from, implements, refines, supersedes, conflicts with, preempts, displaces; each instance records its jurisdiction and level.
- **Clause-level sources.** A policy instance links to an article or clause (Article 6(1)(f), clause 6.1.2), not a whole regulation or standard, so an amendment touches only what depends on that clause (E10).
- **Policy to logic.** A typed relation from the policy concept to the SSOT items that implement it, such as `gov:implementedBy`, answers in one query what implements a policy, where it is enforced and whether it passes.
- **Policy to intent.** `req:governedBy` links a requirement to the SSOT item version it must follow.

### 8.4 Crosswalks

Overlapping regulations, standards and disciplines are reconciled by mapping their instances to each other, never by merging them.

- Use `skos:closeMatch` by default; `skos:exactMatch` only when two concepts are truly interchangeable, with sign-off from the domain SME and the semantic architect (E11).
- Record a named reviewer, the mapping type and the source domain on every mapping.
- Map in a star, not a mesh: domains map to the core, never directly to each other.
- A closure check fails any domain term with no path to a core root; the same check surfaces close matches before a duplicate is created.

## 9. Meta-lifecycle

One shared lifecycle of five states lets "released" mean the same thing in every member; each member keeps its own states and maps them onto it (E4).

### 9.1 States

| **State** | **Meaning** | **May another member reference it?** |
| --- | --- | --- |
| Draft | Being authored; may change without notice | No |
| Candidate | Submitted for checks and review; may still be rejected | Only for impact analysis |
| Released | Approved and immutable | Yes, by pinned version |
| Deprecated | Superseded by a named successor and given a sunset date | Yes, until the sunset date; a meta-check warns |
| Retired | Past its sunset date and removed from service | No; a reference fails its build |

### 9.2 Mapping by member

| **Member** | **Draft** | **Candidate** | **Released** | **Deprecated** | **Retired** |
| --- | --- | --- | --- | --- | --- |
| Governance (SSOT items) | Draft | Candidate | Released | Deprecated | Retired |
| Requirements (REG elements) | Draft | Validated | Active, frozen in a baseline | Deprecated | Retired on its sunset date (REA 1.1) |
| Semantic (SKL assets) | Authoring in a draft graph | In review | Published in a release | Superseded (`supersededBy`) | Retired under naming rule 5 after its sunset date (Semantic Architecture 7.2, 18.6) |
| Engineering realization (build runs) | ROUTED, IN\_BUILD | IN\_TEST, NEEDS\_REVISION, MAINTENANCE\_TUNING; APPROVED means results posted | Accepted by the owning architecture | Built against a superseded baseline | Rejected |
| Operating model | Proposed | In Council review | Approved and in force | Being handed over | Ended (TOM 1.6, section 1.8) |
| Architecture documents (SAE and members) | Draft | In review | Approved | Superseded | Not used |

The ERA's build-run states are a sub-lifecycle inside one build cycle against a released baseline. Only the owning architecture's acceptance makes a build Released.

## 10. Change flow and causal impact

A proposed change shows everything it will affect before it is released, and every impacted owner responds; after release, observed effects are compared with predicted ones, so the dependency graph itself is corrected over time.

![](media/sea_fig02.png)

*Figure 2. Change flow: 5 steps, 2 run by the meta-architecture, 1 learning loop*

The meta-architecture classifies and walks; the owning and impacted architectures decide and act. The return path is how an effect nobody predicted becomes a new edge for the next walk.

### 10.1 Steps

1. **Propose.** A change record (KGCL) lands as a draft in its owning architecture. Nothing else is touched.
2. **Classify.** A diff classifier sets the severity, major, minor or patch, and the build fails if the declared severity does not match the diff (SSOT Logic Architecture v3, section 6.1).
3. **Walk the graph.** Starting from the changed artifact, the impact walk follows typed edges across all five members, through realizes edges to production, and returns the impact set with each impacted owner.
4. **Dispose.** Every owner in the impact set accepts, adapts or objects. Governance's authority matrix decides who must sign off; nothing on a blocking edge is released until its owner disposes it.
5. **Release and observe.** The owner releases; the ERA rebuilds what the realizes edges name; run-time measures (pillar, chain-trust and TOM measures) show what really moved.

### 10.2 Severity by edge

| **Change severity** | **On a breaks edge** | **On a requires-review edge** | **On an informs edge** |
| --- | --- | --- | --- |
| Major | Blocks release until the owner disposes it | Blocks release until the owner disposes it | Notifies the owner |
| Minor | Blocks release until the owner disposes it | Owner reviews within the change window | Notifies the owner |
| Patch | Owner reviews within the change window | Notifies the owner | No action |

The change window and the default timings for dispositions are set with the TOM (E13).

### 10.3 Prediction against observation

The impact walk predicts which artifacts and running components a change affects. After release, measures show what actually changed. An effect on something the walk did not predict is a missing dependency: it becomes a finding against the dependency graph, and the missing edge is added. Tracked over releases, this turns stated dependencies into tested ones, and gives a measure of the graph's completeness (E14).

### 10.4 Where the impact walk runs

The impact walk is a semantic service in the Semantic Architecture. It extends the processing services' existing impact analysis and its `impact-agent`, which today walks SKL changes, to changes in all five members (E12).

## 11. Meta-checks

The meta-checks are SHACL shapes and SPARQL queries over the governance graph, run on every release of every member, the Semantic Architecture included; a failing blocking check stops the release.

| **ID** | **Check** | **Fails when** | **Effect** |
| --- | --- | --- | --- |
| MC-01 | Single authority | An artifact is asserted by a member that does not own its type | Blocks |
| MC-02 | Header complete | A released artifact lacks a required header field (7.1) | Blocks |
| MC-03 | Closure to a source | A domain term has no path to a core root, or a policy instance has no source clause and is not marked internal | Blocks |
| MC-04 | No orphans | An artifact has no owner role, or a requirement has no stakeholder need | Blocks |
| MC-05 | No retired references | A reference points at a Retired version | Blocks |
| MC-06 | Deprecated references | A reference points at a Deprecated version past half its sunset window | Warns |
| MC-07 | Pinned versions | A build, baseline or reference names no version | Blocks |
| MC-08 | Realization chain | A running component lacks any realizes edge in 8.2 | Blocks |
| MC-09 | Verdict source | A build is accepted on a model's verdict without executed test results | Blocks |
| MC-10 | Crosswalk review | A mapping has no named reviewer, or an exactMatch lacks dual sign-off | Blocks |
| MC-11 | Namespace purity | A member asserts triples about another member's resources | Blocks |
| MC-12 | Self-governance | A change to the SAE meta-model was approved without Governance's sign-off | Blocks |

The Semantic Architecture's existing structural checks (orphan rate, conflicting definitions, SHACL conformance) and the REG's lineage shapes stay in force; the meta-checks add only what crosses member boundaries.

## 12. Tools and external systems

External tools connect as clients of released artifacts and never become sources: an edit made inside a tool comes back as a finding, and is never written into the REG, the SKL or the SSOT.

| **Tool** | **Role in the SAE** | **Connects through** | **Rule** |
| --- | --- | --- | --- |
| Kotar (Planetary Utilities) | Browser SysML v2 IDE for reviewing the generated model and analysing constraints across a design's structure | Flexo, from the REG Generation service | Its verify results map onto `spec:VerificationResult`: satisfied passes, violated and undecided fail, inferred becomes a finding |
| Flexo (OpenMBEE) | SysML v2 publishing endpoint | REG Generation service | One baseline is one commit, stamped with the baseline IRI |
| Snowflake, Cortex, dbt, LangSmith | Downstream consumers of released knowledge and metrics | SKL outbound services (Semantic Architecture section 17) | Every generated object can be rebuilt from a release; change requests return upstream |
| Visier | Publishing target for released vocabularies and governed metrics | SKL publishing services | Labels stay in the SKL; parity checks on every release |

### 12.1 What Kotar adds, and what it does not

Kotar evaluates constraints across a design's structure, for example whether budgets allocated to components still satisfy a system limit; neither the REG nor the SSOT does that today. Its constraint propagation and requirement verification are the reason to keep it, and its marking of generated elements apart from hand-written ones supports invariant 4. To make it useful:

- The REG maps the structured requirement form's measurable bounds to SysML v2 constraint expressions.
- The SSOT compiles calculations and constraints into SysML constraint definitions tagged with item ID and version, so a violation lands on both the requirement and the SSOT item.
- Kotar's solver is listed as unavailable in its running build, so the pilot does not depend on SMT checks.

Kotar's documentation says nothing on ontology, SHACL, OSLC, STPA, governance or agents; those stay in the members.

### 12.2 Tool guards

- Quick fixes and refactoring apply only to hand-written models, never to generated elements.
- Transform scripts that render REG content are versioned as REG artifacts, so each baseline records which transform rendered it; the generator stays in the REG Generation service.
- A tool's local RDF store is not a substitute for GraphDB.

## 13. Required changes to member architectures

Each member adopts the SAE through a set of changes in its own document; the full checklist is the [SAE architecture change list](https://claude.ai/artifact/Cuud47LWzT9zESieZauqWW), and this section states the main change per member.

| **Member** | **Main changes** | **Version issued** |
| --- | --- | --- |
| Semantic Architecture | Add a section on the meta-model and governance graph that points to this document; define the authority map, header shape, edge types and meta-checks in the semantic layer; model policy lineage at clause level; publish the impact walk as a service; route its own meta-model changes through Governance | 7.2, issued 12 Dec 2026 |
| Requirements Engineering Architecture | Add the SSOT as a fourth owner with a pinned snapshot per baseline; point `req:governedBy` at SSOT item versions; treat SSOT compile targets as design elements; generate SysML v2, publish to Flexo and map Kotar results; add a content digest to baselines; add Retired; document the lifecycle model and named graphs | 1.1, issued 12 Dec 2026 |
| Governance Architecture (SSOT) | Add SysML v2 and RDF compile targets; add the policy-to-items relation; encode pillars in the directory layout; tag every measure with a lifecycle phase; move measure templates out of the SKL; extend the authority matrix to impact dispositions | SSOT Logic Architecture v4 and SSOT Catalog v1.1, issued 12 Dec 2026; measure phase tags still open |
| Target Operating Model | Assign people to every owner role; name owners for the meta-model and the ERA; define who disposes impact sets and how quickly; map the TOM's cycle to the meta-lifecycle | 1.6, issued 12 Dec 2026; people still to be named |
| Engineering Realization Architecture (ERA) | Start each build from a build packet at a baseline; send criteria as IRIs; take verdicts from executed tests; make Maintenance propose, not apply; stamp provenance; read the model from the AI registry; add Kotar's validate and verify to test runs | 2.0, issued 12 Dec 2026 |

All five members issued their adopting versions on 12 December 2026. What remains is outside the documents: building the new rules into the RE Workbench and the Virtual Team workbench, naming the people for each owner role, tagging the pillar measures with a lifecycle phase, registering the Virtual Team's model in the AI registry, and defining the change-flow measure (E14).

## 14. Roadmap, decisions and risks

Ownership is settled first, because two member documents claim the same artifacts today; every later change references the authority map.

### 14.1 Sequence

| **Order** | **Change** | **Members** | **Why at this point** |
| --- | --- | --- | --- |
| 1 | Split policy and measure ownership: meaning in the SKL, logic in the SSOT | Semantic, Governance, Requirements | Two documents claim the same artifacts |
| 2 | Add the meta-model section to the Semantic Architecture | Semantic | Every other change points at it |
| 3 | Add the SSOT row and pinned SSOT snapshot to the REG | Requirements, Governance | Federates logic without copying it |
| 4 | Adopt the meta-lifecycle and each member's mapping | All five | Makes released mean the same thing everywhere |
| 5 | Treat SSOT compile targets as design elements; update the ERA handoff | Requirements, Governance, ERA | Gives the ERA one way in |
| 6 | Generate SysML v2, publish to Flexo, map Kotar results | Requirements, Governance, ERA | Closes the Kotar gaps once identity and baselines are fixed |
| 7 | Assign people to every owner role and to impact dispositions | Operating model | Needed before the change flow runs live |

Steps 1 to 6 are written into the member documents (December 2026). Step 7 is written as roles in TOM 1.6; the people are still to be named, so the change flow runs in shadow mode until they are (14.3).

### 14.2 Decision register

Change the status with the dropdown and record the version in which it changed.

| **ID** | **Decision** | **Status** | **Note** |
| --- | --- | --- | --- |
| E1 | For policies and measures, the SKL owns meaning and identity; the SSOT owns the items that decide or compute | Proposed | Resolves the REG layout and SSOT Catalog section 1a; settle first |
| E2 | The SAE is hosted by the Semantic Architecture as its meta-model and governance graph; Semantic Architecture 7.2 points to this document | Proposed | Owner statement of 12 Dec 2026; council to confirm |
| E3 | The SSOT is a fourth owner in the REG, held as a pinned snapshot per baseline (`reg/ssot-snapshot/<version>`) | Proposed | Applied in REA 1.1 (named graphs, federation rules) |
| E4 | One meta-lifecycle of five states, based on the SSOT's states, with each member's mapping | Proposed | Section 9 |
| E5 | Each SSOT compile target is a REG design element, so both ERA lanes receive build packets | Proposed | Applied in REA 1.1 (federation rule 4) and ERA 2.0 (two lanes) |
| E6 | An ERA build verdict comes from executed tests; the owning architecture decides acceptance | Proposed | Invariant 5; applied in ERA 2.0 |
| E7 | The Maintenance agent proposes prompt changes; runtime agents' prompts are versioned knowledge artifacts of their service | Proposed | Ties to AI-01 and AI-02; applied in ERA 2.0 and TOM 1.6 decision rights |
| E8 | Three edge propagation types (breaks, requires review, informs) and the severity table in 10.2 | Proposed | Section 8.1 |
| E9 | The REG generates SysML v2 and publishes each baseline to Flexo; Kotar is a review and analysis client | Proposed | Settles the REA open decision on SysML v2 tooling; applied in REA 1.1 and ERA 2.0 |
| E10 | Policy lineage is traced at clause level | Proposed | Section 8.3 |
| E11 | Crosswalks default to `skos:closeMatch`; `skos:exactMatch` needs domain SME and semantic architect sign-off | Proposed | SSOT Logic Architecture v3, section 6.2 |
| E12 | The impact walk extends the processing `impact-agent` to all five members | Proposed | Section 10.4 |
| E13 | Who disposes an impact set, and the default change window and timings | Proposed | Proposed in TOM 1.6, section 1.8 (1.2): each impacted owner disposes; breaks edges block release; the Council takes sets that cross domains; council to confirm the timings |
| E14 | A measure of graph completeness, such as unpredicted effects per release | Open | Owner: AI or decisions pillar; not yet defined in any member (1.2) |

**Added in version 1.1.**

| **ID** | **Decision** | **Status** | **Note** |
| --- | --- | --- | --- |
| E15 | Rename the member Virtual Team Architecture to Engineering Realization Architecture (ERA); the Virtual Team remains the name of its agent team | Proposed | Owner statement of 12 Dec 2026 (1.1); the specification was renamed in ERA 2.0 |

**Added in version 1.2.**

| ID | Decision | Status | Note |
| --- | --- | --- | --- |
| E16 | The SAE meta-model is approved by the Council and maintained by Knowledge Engineering, with the Sr. Semantic Architect as design authority only; the ERA is owned by AI Agent Engineering, with Quality Engineering validating | Proposed | Proposed in TOM 1.6 (OD-31, OD-32); keeps the meta-model in the Semantic Architecture without widening the architect's role (E2) |

### 14.3 Risks and mitigations

| **Risk** | **Mitigation** |
| --- | --- |
| Members read the SAE as taking over their architectures | The SAE owns no member content; each member keeps its store, lifecycle and owners; section 3 states the boundary |
| The semantic team is seen as grading its own rules | Meta-model changes go through Governance's approval (MC-12); the meta-checks run against the Semantic Architecture too |
| Impact sets grow too large to review | Clause-level lineage; edge propagation types; patches on informs edges need no action |
| Missing edges let changes ship with unseen effects | Prediction against observation (10.3); each unpredicted effect adds an edge |
| Three lifecycles stay out of step during adoption | One meta-lifecycle with explicit mappings (9.2); a meta-check on references to Retired versions |
| A tool becomes a second source of truth | Tool guards (12.2); edits come back as findings |
| An LLM approves its own team's build | Verdicts from executed tests (E6, MC-09) |
| The TOM is not ready to name owners before the change flow goes live | Run the change flow in shadow mode until E13 is decided |

### 14.4 Open questions

- Answered in TOM 1.6 (1.8): the TOM keeps roles and assignments in its own document, applies them through the Personas and Jobs access layer, and changes them by effective-dated Council approval.
- Proposed in TOM 1.6 (1.8) and recorded as E16: who owns the ERA and the SAE meta-model as roles. The people are still to be named.
- Answered in Semantic Architecture 7.2 (18.6): an SKL asset reaches Retired under naming rule 5 after its sunset date.
- Do the Virtual Team's build agents need AI certificates as runtime agents do? Still open; carried as an open decision in ERA 2.0.
- Proposed in TOM 1.6 (1.8): the disposition timings for each edge type (E13). The council still has to confirm them.
- Which member is piloted first through the change flow end to end?

## 15. Maintenance guide

Every change follows the same five steps, and its size decides the version number. This process is proposed; adjust it when the council sets its own.

### 15.1 Change classes

| **Class** | **Examples** | **Version effect** |
| --- | --- | --- |
| Major | Change an ecosystem invariant; add or remove a member; move an artifact type between owners; change a meta-lifecycle state, an edge type's propagation or a required header field | New MAJOR, status resets to Draft |
| Minor | Add a meta-check, an edge subtype, a tool or a section; settle an open decision without breaking an invariant | New MINOR |
| Revision | Wording, corrections, new examples | Note in the version history, no new number |

### 15.2 Amendment steps

1. Describe the change and its class in a comment on the section it touches.
2. Edit the section. Keep numbering stable; add new subsections at the end of a section.
3. Add a row at the top of the version history: version, date, class, what changed, sources. Do not alter older rows.
4. Update the decision register: new decisions as Proposed or Open, settled ones as Decided with the version in the Note column.
5. Move the status in Document control to In review. Only the council sets Approved.

### 15.3 Keep in step

- **SAE first.** A change that touches an SAE rule (an owner, a header field, an edge type, a lifecycle state, a meta-check) reaches this document first; members follow in their next version.
- **Members own their content.** A change inside one member that touches no SAE rule needs no SAE change, but its impact walk still runs.
- **Companions are rebuilt, not edited.** The deck and the change list are built from this document; each shows the version it was built from.
- **The Semantic Architecture.** When its graph classes, IRI rules or naming standard change, sections 6 and 7 here are checked.
- **The Requirements Engineering Architecture.** When its ownership table, named graphs or lifecycle change, sections 6, 8 and 9 here are checked.
- **The SSOT.** When its item types, pillars, lifecycle or authority matrix change, sections 6, 9 and 10 here are checked.
- **The Engineering Realization Architecture.** When its handoff schema, states or agent roles change, sections 8.2, 9 and 11 here are checked.

* **The Target Operating Model.** When its rings, owner roles, decision rights or change cycle change, sections 6, 9 and 10 here are checked.
* **The SAE Dashboard.** The dashboard, which folds in the former SAE Explorer, is generated from this document and the change list, like the deck, and states the version it was built from; it is rebuilt, never edited.

### 15.4 Conventions

- Bracketed values such as \[to confirm\] are placeholders for facts not yet supplied; replace them from the member's own document.
- A published artifact name never changes; document a rename as a new artifact and a retirement.
- Record facts from source documents with the source in the version history. Mark anything inferred as proposed.
- Use the document history to compare or restore earlier text instead of retyping it.

## 16. Sources and related documents

Version 1.0 draws on these documents. The Inbound Semantic Services Architecture, its roadmap, the Outbound design and the downstream integration plan were reviewed for their structure only. Version 1.2 also draws on the members' adopting versions, listed after the table.

| **Document** | **Date** | **Used for** |
| --- | --- | --- |
| Semantic Architecture v7.1 | 6 Dec 2026 | Host architecture; graph classes and IRIs; semantic services; versioning, release management and format of this document |
| [Requirements Engineering Architecture v1.0](https://claude.ai/artifact/9289TPApW8QLaeD4egCkmV) | 11 Dec 2026 (draft) | REG principles, ontology, consistency checks, generation pipeline, services, governance, open decisions |
| REG lifecycle model and GraphDB layout (RE Workbench 1.3.0) | 11 Dec 2026 | REG ownership table, named graphs, lineage shapes |
| Untangling Scattered Business Logic: an SSOT Architecture, v3 | not recorded | Right-home classification, compile pipeline, Decision API, core and domain ownership, lifecycle, diff classifier, mapping layer |
| SSOT Catalog: Rules, Constraints, Logic and Calculations | 3 Dec 2026 | Item types, five pillars, measures and templates, TOM measures, decision items |
| Virtual Engineering Team and Agentic Fabric Specification | not recorded | Hub-and-spoke agents, handoff payload, lifecycle states, change control |
| SKL Semantic Services Design Frameworks and Agent Catalog | not recorded | Twelve baseline services, microservice, agent and person roles, impact-agent |
| Processing Semantic Services Design | not recorded | Impact analysis on change records, mapping and measurement flows |
| Inbound Semantic Services Architecture v1.0, Implementation Roadmap v1.0, Outbound Semantic Services Design, SKL Downstream Integration | various (drafts) | Structure only in 1.0 |
| [Kotar features](https://github.com/planetaryutilities/kotar-support/wiki/Features) and [Kotar user manual](https://github.com/planetaryutilities/kotar-support/wiki/User-Manual) | checked 12 Dec 2026 | Kotar capabilities and limits (section 12) |
| Target Operating Model | not recorded | Not yet reviewed; section 5.4 and placeholders |

**Added in version 1.2.**

| Document | Date | Used for |
| --- | --- | --- |
| Semantic Architecture v7.2 | 12 Dec 2026 | Section 18, meta-model and governance graph; SKL states (18.6) |
| [Requirements Engineering Architecture v1.1](https://claude.ai/artifact/9289TPApW8QLaeD4egCkmV) | 12 Dec 2026 | Named graphs, federation with the SSOT, SysML v2 and Kotar, lifecycle and header |
| SSOT Logic Architecture v4 and [SSOT Catalog v1.1](https://claude.ai/artifact/HP2g5g5GxwngLUoHQ5R944) | 12 Dec 2026 | Compile targets, pillars, lifecycle base, authority matrix |
| TOM Architecture v1.6 (draft) | 12 Dec 2026 | Section 1.8: owner roles, impact-set disposal, access roles, lifecycle mapping, TOM measures |
| [Engineering Realization Architecture v2.0](https://claude.ai/artifact/2U94BRE5bxyivecKwk32E6) | 12 Dec 2026 | Two lanes, handoff schema 2.0, verification and acceptance, prompt and model governance |

Standards named: SKOS, SHACL, PROV-O (W3C), SysML v2 (OMG), OSLC RM and QM 2.1 (OASIS), KGCL.

## Addendum A. Glossary

| **Term** | **Meaning in this document** |
| --- | --- |
| SAE | Semantic Architecture Ecosystem: the meta-architecture over the five member architectures |
| Member architecture | One of the five: Semantic, Requirements Engineering, Governance (SSOT), Target Operating Model, Engineering Realization (ERA) |
| Meta-architecture | The rules that govern how members relate: authority map, header, dependency graph, meta-lifecycle, change flow, meta-checks |
| Authority map | The table of which member owns each artifact type |
| Governance graph | The named graphs in the semantic layer that hold the SAE meta-model and the cross-member edges |
| Edge | A typed, versioned link from an artifact in one member to a released artifact in another |
| Realizes edge | An edge from a running component to what it was built from |
| Impact set | The artifacts, components and owners a proposed change reaches through the dependency graph |
| Impact walk | The service that computes an impact set |
| Disposition | An owner's response to an impact set: accept, adapt or object |
| Pinned snapshot | A read-only copy of another member's released content at one version, held per baseline or release |
| SKL | Semantic knowledge layer, the store of meaning |
| REG | Requirements Engineering Graph, the store of engineering intent |
| SSOT | The single source of truth for rules, constraints, logic and calculations |
| TOM | Target Operating Model |
| Build packet | The generated input for one design element at one baseline, consumed by the ERA's Virtual Team |
| Kotar | A browser SysML v2 IDE from Planetary Utilities, used as a review and analysis client |
| Flexo | The OpenMBEE model repository used as the SysML v2 publishing endpoint |
| ERA | Engineering Realization Architecture: the member that owns the build, test and deployment of released artifacts as running, verified systems; called the Virtual Team Architecture in 1.0 |
| Virtual Team | The hub-and-spoke team of agents (Router, Builder, Tester, Maintenance) that carries out the ERA's work |
