# Semantic Architecture: Version 7.3

Dec 12, 2026 · \@jeffrey

## 1. Document control

This is version 7.3, issued 2026-12-29, of the Semantic Architecture, titled the Holonic Semantic Governance Architecture (HSGA) up to version 7.0. Version 5.0 was the first to fold the lexicon layer, the graph naming standard, tenancy and the logic single source of truth into the v4.2 reference architecture. Version 6.0 adds conversational AI support (section 16) and aligns the document with the Semantic Governance Guide v2.4 and the SKL as SSOT proposal; it was drafted as 5.1 on 2026-11-13 and renumbered because it changes the asset types. Version 6.1 corrects the Wymore lineage of the system model and adds Addendum F on Model M and the AI Circuit Breaker. Version 6.2 adds section 17 on downstream integration (the SKL as provider to Snowflake, dbt, Cortex and LangSmith), states that Compass is the agentic fabric built on Snowflake Cortex, and restores the spelling Visier. Version 7.0 rebuilds section 16 as conversational and decision intelligence on one reusable control pattern, the SUDA holon (Sense, Understand, Decide, Act); hosts governed holons on the semantic architecture fabric, with Cortex and Visier as its execution layer; and adds triggers from change events and the review, sign-off and recursive learning loops with the circuit breaker. Version 7.1 renames the document Semantic Architecture, makes it the master from which the companion pages are built, and moves the engineering views of the Semantic Architecture Explorer into Addendum G so the Explorer can be built from it too. It also replaces the all-at-once move of Cortex to the execution layer with a phased adoption roadmap proposed to IT: governed metrics first, both paths measured side by side, and a gate per question type at which IT decides (section 16.25). Version 7.2 adds section 18: this document hosts the Semantic Architecture Ecosystem (SAE), the meta-architecture that keeps it consistent with the Requirements Engineering, Governance, Target Operating Model and Engineering Realization architectures. Section 18 holds the meta-model, the governance graph, policy lineage, the impact walk and the meta-checks; the SAE document states the rules they implement. It also applies the SAE split of meaning and logic: the SKL owns what a policy or measure means, and the SSOT owns the items that decide or compute it. Version 7.3 adds the Customer 360 instance layer and the Persona Registry as an assembly (8.6), title in the SKL Core (6.6) and VOC interview ingestion (9.5).

| **Field** | **Value** |
|----------------------------|--------------------------------------------------------------------------------------------|
| Document | Semantic Architecture (titled Holonic Semantic Governance Architecture, HSGA, up to version 7.0). The body keeps HSGA as the name of the architecture where section, decision and risk references depend on it. |
| Current version | 7.3, issued 2026-12-29. A minor change on 7.2: adds the Customer 360 instance layer (section 8.6), title in the SKL Core (section 6.6) and VOC interview ingestion (section 9.5), from change package CHG-004 and Semantic Governance 2.5 (D55 to D61). No invariant, asset type, naming rule or service contract changes. Version 7.2 was a minor change on 7.1: adds section 18, the meta-model and governance graph that host the Semantic Architecture Ecosystem (SAE 1.1), and applies the SAE split of meaning and logic to sections 10.5 and 17 (D50 to D54). No invariant, asset type, naming rule or service contract changes. Version 7.1 was a minor change on 7.0: the document is renamed and becomes the master for the companion pages; Addendum G adds the system views from the Explorer; four statements left over from 6.2 are corrected (section 2); and the move from Cortex Agents to the fabric is phased in one question type at a time, starting with governed metrics, measured side by side and decided by IT at gates (section 16.25, D49). Version 7.0 was a major change on 6.2: section 16 rebuilt on the SUDA holon; holons hosted on the semantic architecture fabric; Cortex and Visier as the execution layer; triggers from change events; review and learning loops with the circuit breaker. It also replaces the 6.2 owner statement that Compass is the agentic fabric built on Snowflake Cortex. The number 7.0 is proposed by the owner because the service contract model changes, a major-class change under section 14.1; the council confirms it (D32). |
| Supersedes | v7.1 (2026-12-06), which superseded v7.0 (2026-12-06), which superseded v6.2 (2026-12-04), which superseded v6.1 (2026-11-15), which superseded v6.0 (the 13 Nov 2026 draft, first numbered 5.1), which superseded v5.0, issued 2026-11-09 |
| Owner | Jeffrey Wallk |
| Status | Draft. Issued for review, not yet reviewed by the governance council |
| Companion | This document is the master. The [Semantic Architecture Walkthrough](https://claude.ai/artifact/Q8ecGLiZZrvwHR3Q6bge63) (file: Semantic Architecture Walkthrough.html), a guided overview for business and technical readers, and the [Semantic Architecture Explorer](https://claude.ai/artifact/CyyiC8nVMg3oKxdLGduZwK) (file: Semantic Architecture Explorer.html), the interactive engineering reference, are built from this document: each is stamped with its version and cites its sections. This document, its PDF edition and the Explorer are in the Reference group of the [KE Workbench](https://claude.ai/artifact/RxDFsfMMn32wG3J5spC3bu). The [Semantic Architecture Ecosystem](https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2) (SAE 1.1) is a separate document that this one hosts: the SAE states the cross-architecture rules, and section 18 states how the semantic layer implements them. |
| Related documents | Semantic Governance Standards Guide v2.4 (6 Nov 2026), including its HR 360 statement of work; SKL as Single Source of Truth, Publishing into Visier (29 Oct 2026); SKL Downstream Integration: Snowflake, Cortex and LangSmith (16 Nov 2026); Conversational & Decision Intelligence Solution Architecture (draft, 6 Dec 2026); AI Circuit Breaker Design Specification, Subsystems 1 to 7; SUDO Agility Blueprint; Semantic Architecture Ecosystem (SAE) v1.1 (12 Dec 2026); Requirements Engineering Architecture v1.0 (draft, 11 Dec 2026); SSOT Logic Architecture v3; SSOT Catalog: Rules, Constraints, Logic and Calculations (3 Dec 2026) |
| Review cadence | Proposed: at each delivery gate (G0 21 Dec 2026, G1 8 Mar 2027, G2 3 May 2027, G3 24 May 2027), at each HR 360 MVP1 gate (M1 to M4, section 16.24), at each fabric adoption gate (F1 to F4, section 16.25), and on any change class below |

### Versioning rules

-   **Number.** MAJOR.MINOR. A major change alters an invariant, the asset types or tiers, a MUST rule in the naming standard, or the service contract model. A minor change adds or extends a capability without breaking an invariant. Wording and correction fixes do not take a new number; record them in the version history as a revision note.
-   **Status.** Draft, In review, Approved, Superseded. Only the council moves a version to Approved.
-   **History.** Never edit a past row of the version history. Add a new row at the top.
-   **Decisions.** Every open or proposed decision lives in the decision register (section 13). A version is not Approved while a decision it depends on is open.

## 2. Version history

Version 7.3 is the newest row; add each later version above it.

| **Version** | **Date**     | **Class**                                                          | **What changed**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | **Sources**                                                                                                                                             |
|---------|-------------|--------------|-------------------------------------------|-----------------------------------------|
| 7.3 | 2026-12-29 | Minor | Voice of the customer, persona and party (CHG-004). Section 6.6: core:title in Ontology Core 0.2.0, mapped to person and organization the way core:role is; customer roles in the role taxonomy 0.2.0. Section 8.6: the Customer 360 instance layer, a separate repository instances-customer-360 with a graph prefix per class and record graphs under it, and the Persona Registry as an assembly of parts from those graphs. Section 9.5: VOC Interview Ingestion, a planned inbound service. Section 13.3: D55 to D61. Glossary: new terms. | Semantic Governance 2.5 (sections 1.4, 3.2, 3.13); CHG-004 load set; owner direction 2026-12-29 |
| 7.2 | 2026-12-12 | Minor | Adds section 18: this document hosts the Semantic Architecture Ecosystem (SAE 1.1), the meta-architecture over five architectures (this one, Requirements Engineering, Governance, Target Operating Model and Engineering Realization). Section 18 holds the boundary between this document and the SAE, the meta-model ontology, the governance graph in its own repository, the authority map and pillar schemes as core taxonomies, policy lineage at clause level and crosswalks, measure identity, the mapping of SKL states to the SAE meta-lifecycle, the impact walk and the meta-checks, with Figure 28. Applies the SAE split of meaning and logic to sections 10.5 and 17: the SKL owns what a policy or measure means, the SSOT owns the items that decide or compute it. Adds the impact walk to the simulation impact view (9.4), the SAE to scope (3), keep-in-step (14.3) and sources (15), decisions D50 to D54, two risks, one open question and four glossary terms. No invariant, asset type, naming rule or service contract changes: the meta-model and schemes are core ontology and taxonomy assets, and the governance graph uses the graph classes of 6.4. | Semantic Architecture Ecosystem v1.1 (12 Dec 2026); Requirements Engineering Architecture v1.0; SSOT Catalog (3 Dec 2026); SKL Semantic Services Design Frameworks and Agent Catalog; owner statements of 12 Dec 2026 |
| 7.1 | 2026-12-06 | Minor | Renames the document Semantic Architecture (titled HSGA up to 7.0). Makes this document the master: companion pages are built from it, carry its version and cite its sections, and any change reaches this document first (section 14.3, D48). Publishes this document, its PDF edition and the Semantic Architecture Explorer in the Reference group of the KE Workbench; the Walkthrough and the Explorer are rebuilt from 7.1. Adds Addendum G, system views ported from the Explorer and redrawn for 7.x: three data flows, four sequence diagrams, the interface map and catalog, Cortex as the execution layer, dbt and its semantic layer, and a map from each Explorer page to its section in this document (Figures 19 to 26). Corrects four statements left over from 6.2: the opening of section 17 on Compass, the Cortex row in 17.2, evaluation through the fabric at release stage 6 in 17.5, and the role-header mitigation in 17.9. Adds section 16.25, a phased adoption roadmap for moving governed questions from Cortex Agents to the fabric, written to work with IT: governed metrics move first while Cortex Agents keep serving every other question; both paths run side by side and are measured on latency, first-pass yield, cost per resolved conversation and answer agreement on the gold set; at each gate IT decides per question type; a moved type can be moved back by configuration; exploratory analysis stays on Cortex Agents. Adds Figure 27, D49 and SU-14 and refines D46 and SU-11. No invariant, asset type, naming rule or service contract changes. | Semantic Architecture Explorer and Walkthrough (v6.2 pages, 5 Dec 2026); owner statements of 6 Dec 2026 |
| 7.0 | 2026-12-06 | Major (proposed; council to confirm, D32) | Rebuilds section 16 as conversational and decision intelligence on the SUDA holon (Sense, Understand, Decide, Act): one holon contract run at turn, session, case and stream level; one state envelope; nine gates evaluated by the circuit breaker as a separate service; six verdicts (PASS, LOOP, CLARIFY, COMPLY, FREEZE, HALT); routing on conversational complexity and on decision context and consequence; a conversational and a decision profile; budgets per gate and per holon; first-pass yield as link trust; a reference engine. Hosts session, decision and stream holons on the semantic architecture fabric, with invocation services for consumers. Makes Cortex and Visier the execution layer (D46, D47). Adds triggers from change events at design time and run time, and the review, sign-off and recursive learning loops with the circuit breaker, including MTBH against the red-team rates. Renumbers the kept 6.2 subsections 16.6 to 16.13 as 16.17 to 16.24, redraws Figures 2, 8, 9, 14, 15 and 17 and adds two figures. Amends sections 3, 4, 5.2, 9.1, 10.1, 11, 12, 13, 14.3, 15, 17 and Addenda A and E. Adds decisions D32 to D47. | Conversational & Decision Intelligence Solution Architecture (draft, 6 Dec 2026); AI Circuit Breaker Design Specification, Subsystems 1 to 7; SUDO Agility Blueprint; Conversational AI Roadmap and Storyboard; owner statements of 6 Dec 2026 |
| 6.2         | 2026-12-04   | Minor                                                              | Adds section 17, downstream integration: the SKL as provider and Snowflake, dbt, Cortex Agents and LangSmith as consumers, with three distribution paths, ten services behind one facade, five orchestration tiers, metrics bound to terms, the eight-stage release train, the persona projection into Snowflake, vendor independence controls, increments, open items and risks. States that Compass is the agentic fabric built on Snowflake Cortex (16.1, Addendum D and E). Restores the spelling Visier, which 6.0 had changed to Vizier in error. No invariant, asset type or naming rule changes.                                                                                                                                                                                                                                                                                                                                         | SKL Downstream Integration: Snowflake, Cortex and LangSmith (16 Nov 2026); owner statement of 4 Dec 2026                                                |
| 6.1         | 2026-11-15   | Minor                                                              | Corrects the lineage of the system model: section 5 no longer attributes the tuple to Wymore and names it Model M, a Wymore-derived model (Wallk and Wach, 2026); λ becomes Λ. Adds section 5.4 and Addendum F (lineage, tuple ancestry, mapping to the AI Circuit Breaker, attribution statement, open items), with references at the circuit breaker in 5.2 and at MTBH in 12.1. Adds decision D31.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | TB-07b rev 2, Wymore / Control Theory (draft, Nov 2026)                                                                                                 |
| 6.0         | 2026-11-15   | Major (proposed; council to confirm)                               | Renumbers the 13 November draft, first issued as 5.1. Aligning the asset types to six alters invariant 7 and naming rule 2, a major-class change under section 14.1; the owner proposes 6.0 and the council confirms it (D20). No content change from the 5.1 draft. Labels that read "new in 5.1" or "added in version 5.1" in that draft read 6.0 here.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | HSGA v5.1 draft PDF (13 Nov 2026); owner decision of 15 Nov 2026                                                                                        |
| 5.1         | 2026-11-13   | Minor (asset-type alignment: class to be confirmed by the council) | Adds section 16, conversational AI support: the Context Engine as outbound services, the conversation lifecycle, term resolution and disambiguation, consumer personas and entitlements, policy and guardrail enforcement from the SSOT, content and analytics routing, measurement, failure behavior and rollout, with ten diagrams. Adds addenda A to E: service contract, policy model, question corpora and worked examples, crosswalks, glossary. Aligns asset types to six (glossary), the SSOT statement (10.5), Visier publishing (9.3) and the persona model (8.3A) with the Semantic Governance Guide v2.4 and the SKL as SSOT proposal. Expands RDSG and states the role of the circuit breaker (11.1). Adds three design principles (4.2). Adds decisions D17 to D30 and nine risks, updates D5 and D13, and reconciles the HR 360 MVP1 calendar (13.2, 13.3, 13.4). Uses the spelling Visier throughout, including in cited titles. | Semantic Governance Guide v2.4 (6 Nov 2026); SKL as SSOT proposal (29 Oct 2026); HR 360 statement of work (1 Nov 2026); owner statements of 13 Nov 2026 |
| 5.0         | 2026-11-09   | Major                                                              | Adds the lexicon layer (labels and customer terms in scoped graphs beside the core); five asset types and four tiers; the graph naming standard; tenancy, personas and access decisions; twelve semantic services; operations extensions (screens, monitoring, triage, simulation); the logic single source of truth; a complete one-page architecture diagram and five detailed breakdown diagrams (services, gateway, label resolution, logic pipeline). Core and domain terms keep preferred labels and a vetted universal set only.                                                                                                                                                                                                                                                                                                                                                                                                          | Alternate Labels proposal (31 Oct 2026); Graph Naming Standard insert (1 Nov 2026); SSOT Logic Architecture                                             |
| 4.2         | not recorded | Minor                                                              | Reference topology and governance diagram edition: all seven holarchy layers, four governance domains, human-in-the-loop diagram set (Section 13 of v4.2).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | HSGA v4.2                                                                                                                                               |
| 4.0         | not recorded | Minor                                                              | Reference topology and diagram set introduced.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | HSGA v4.2                                                                                                                                               |
| 3.0         | not recorded | Major                                                              | Semantic Abstraction and Mediation Layer: mapping graph as a persistent lateral holon; compiled semantic governance; cross-silo entity and URI resolution; RAG grounding.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | HSGA v4.2                                                                                                                                               |

Versions before 3.0 and the dates of 3.0 to 4.2 are not in the source documents. Fill them in if you hold them.

### Changes in 7.3 that alter earlier statements

- **Persona instances.** Earlier versions leave persona instances to the RE Workbench Persona Registry, which keeps each instance as its own graph in a persona-instances repository. From 7.3 a persona instance is assembled from parts held in the Customer 360 instance graphs and links to them by IRI (section 8.6, D58); the workbench page moves to the assembly.
- **Repositories.** Section 8.1 lists model repositories only. From 7.3 instance data has its own repositories, one per instance scope: instances-customer-360 and instances-requirements. It is never loaded into an skl-* repository, value-kb or the REG repository (D56, D61).
- **Titles.** Earlier versions name title only in the curated persona mapping of decisions 22 and 23. From 7.3 title is a core class with its own taxonomy (D55); personas are still not typed by title or role.

### Changes in 7.2 that alter earlier statements

-   **Meaning and logic.** Earlier versions say the SKL provides meaning, rules, metrics and personas (17) and leave open where a measure's template lives. From 7.2 the SKL owns what a policy or measure means (its concept, definition, classification and labels) and the SSOT owns the rules, constraints, logic and calculations that decide or compute it. The SKL still serves those items to consumers through the facade (10.5, 17, D51).
-   **The SSOT is a member architecture.** Section 10 summarizes the logic single source of truth. From 7.2 the SSOT is maintained as the Governance Architecture, a member of the SAE with its own documents (the SSOT Logic Architecture and the SSOT Catalog); where section 10 and those documents differ, they govern the logic and this document governs meaning.
-   **Impact.** The simulation impact view of 9.4 covers SKL changes. From 7.2 the same view is the basis of the impact walk across all five SAE members (18.7).

### Changes in 7.1 that alter earlier statements

-   **D46 is phased, measured and decided by IT.** 7.0 describes Cortex as the execution layer under the fabric as the architecture, adopted in phases. From 7.1 that is the target state only. Until IT moves a question type at a gate, Cortex Agents keep serving it as they do today (section 16.25, D49).
-   **Governed metrics first.** The first and only question type in scope before gate F1 is the governed metric. Every other question type stays on Cortex Agents.
-   **Exploratory analysis is not a candidate.** It stays on Cortex Agents and Cortex Analyst at every gate.
-   **Name.** The document is the Semantic Architecture. Earlier versions, decisions and cited titles keep the name HSGA, and so does the body where a reference depends on it.
-   **Companion pages.** 6.0 to 7.0 list two companion pages that mirror this document. From 7.1 the Walkthrough (guided overview) and the Explorer (engineering reference) are built from this document, and the Explorer's engineering views are also in Addendum G. A companion page states nothing this document does not.
-   **Section 17 residue.** The 7.0 amendments to section 17 (16.13) are now applied in its text: section 17 no longer opens with Compass as the agentic fabric built on Cortex, the 17.2 Cortex row reads as exploratory self-service, release stage 6 evaluates through the fabric, and the fabric sets the persona's role on every query.

### Changes in 7.0 that alter earlier statements

-   **Compass and Cortex.** 6.2 states that Compass is the agentic fabric built on Snowflake Cortex and that Cortex Agents execute its questions (16.1, 17.4, Addendum E). In 7.0 Compass is the experience, the semantic architecture fabric hosts governed holons, and Cortex is the execution layer: semantic views for governed metrics, Cortex Search for retrieval, Cortex Analyst for exploratory questions only, AI SQL functions at design time. Cortex Agents remain for analysts' exploratory self-service.
-   **The SKL and orchestration.** 6.2 section 17.4 says the SKL is not another orchestrator. In 7.0 it still does not run a consumer's own agent loop, but governed session, decision and stream holons run on the fabric.
-   **Transactions.** 6.2 keeps transactions out of scope. In 7.0 an action is in scope only as the Act phase of a decision holon, behind the UCA hold, for action types in the decision-rights matrix. MVP1 stays information-only.
-   **Verdicts.** The four breaker verdicts become six, adding LOOP and CLARIFY as non-final verdicts. An exhausted retry budget never falls back to PASS.
-   **Lifecycle.** The twelve steps of 6.2 section 16.4 stay as the step contract inside the SUDA phases (16.8), with two steps added: 4a (route and plan in Decide) and 6a (population fit before drafting).
-   **Context package.** The context package of Addendum A.2 is superseded by the state envelope (16.5), which settles D17: the Context Engine supplies stage 0 through the envelope.
-   **MTBH naming and Rs.** The breaker specification's Subsystem 5 name "Mean Time to Hallucination" is read as Mean Time Between Hallucinations, as in 12.1. Rs is split into probe potency, detection rate and escape rate (16.15, D44).
-   **Vee.** For governed metrics the fabric uses Visier's data query tools (pattern C′). Ask Vee serves exploratory and driver questions; pattern A remains conditional on Vee acting as an MCP client (D27, D47).
-   **Section 16 numbering.** The 6.2 subsections 16.6 to 16.13 are kept as 16.17 to 16.24; references elsewhere in the document use the new numbers. Figures 8 to 17 of 6.2 are renumbered, and Figures 2, 8, 9, 14, 15 and 17 of 6.2 are redrawn.

### Changes in 6.2 that alter earlier statements

-   Compass is the agentic fabric built with Snowflake Cortex. Where earlier sections call Compass a consumer or an AI layer without naming the platform, read it as running on Snowflake Cortex; Cortex Agents execute its questions (16.1, 17.4).
-   The vendor is spelled Visier. The 6.0 revision note that replaced Visier with Vizier was an error and is reversed everywhere, including cited document titles. Figures in the Word and PDF editions that were drawn with the other spelling should be redrawn.
-   Snowflake, dbt, Cortex Agents and LangSmith are treated as consumers of the SKL. Nothing is authored in them, and each generated object can be rebuilt from an SKL release (section 17).

### Changes in 6.1 that alter earlier statements

-   The system model is no longer attributed to Wymore. It is Model M, a Wymore-derived model (Wallk and Wach, 2026), and λ is written Λ (section 5, 5.4 and Addendum F).
-   The circuit breaker is stated as the runtime enforcement of R in Model M, and MTBH as a member of R (5.2, 12.1).

### Changes in 6.0 that alter earlier statements

These were drafted as version 5.1 on 13 November 2026.

-   The asset types become six: glossary joins vocabulary, taxonomy, ontology, lexicon and mapping, as in the Semantic Governance Guide (invariant 7 in 6.1, 6.2 and naming rule 2 in 6.5).
-   Section 10.5 now states, and no longer proposes, that the SSOT and compiled governance are one pipeline.
-   Section 9.3: tenant-specific names and terms are customer-tier vocabulary extensions; whether Visier can display a tenant-specific name is a capability check (W6-01), not a design dependency.
-   Section 8.3A adds consumer personas. The operational personas in 8.3 are unchanged.
-   Section 4.2 now lists ten design principles, adding three for conversational AI.
-   RDSG is expanded as the Requirements Driven Semantic Gateway, and the circuit breaker is positioned as the validator of agent inferences and drafted answers (5.1, 11.1).
-   The twelve baseline semantic services are unchanged. The conversation services are specified in section 16 and are not counted among them.
-   A spelling change from Visier to Vizier was recorded in 6.0. It was an error. The vendor is spelled Visier, and 6.2 restores it (see Changes in 6.2).

### Changes in 5.0 that alter earlier statements

-   Alternate, acronym, persona and hidden labels on core and domain terms are replaced by the vetted universal set; everything else moves to lexicons.
-   Persona label graphs become scoped lexicons at the domain, enterprise or customer tier.
-   The single-letter asset codes gain L (lexicon) and M (mapping).
-   Tenant extensions are customer-tier vocabularies or taxonomies and are never ontologies.

## 3. Purpose and scope

HSGA is a governed layer of shared meaning that sits on top of existing systems, binds what exists to agreed concepts, enforces rules once, and lets AI act within limits that people can audit. It is a semantic scaffold, not a replacement platform.

**In scope**

-   The holonic structure and seven-layer holarchy, and the four governance domains.
-   The semantic design: core, domain, enterprise and customer assets, with their naming.
-   The lexicon layer for alternate labels and customer terminology.
-   Tenant isolation, personas, access decisions and provisioning.
-   The semantic services and the operations extensions built on them.
-   The single source of truth for business logic.
-   Runtime governance (gateway, compiled rules, agents) and measurement.
-   Conversational and decision intelligence: understanding a question or an event, resolving its terms, applying policy, retrieving content and analytics, framing and simulating options, holding or executing authorized actions, and checking, tracing and learning from every outcome (section 16).
-   The meta-model and governance graph that host the Semantic Architecture Ecosystem: the authority map, the common artifact header, cross-architecture edges, policy lineage, the impact walk and the meta-checks (section 18).

**Out of scope**

-   Choice of graph store, identity provider, policy engine, telemetry platform and review-application host. The design is stack-independent; GraphDB is assumed only for sizing.
-   The persona and job catalog, which Personas & Jobs owns.
-   The cross-architecture rules of the Semantic Architecture Ecosystem, which the SAE document states; approval of a change, which Governance's authority matrix decides; and assigning people to roles, which the Target Operating Model owns (section 18.1).
-   Customer data models in systems of record, which are bound, not changed.
-   Transactions outside the decision-rights matrix. An action is in scope only as the Act phase of a decision holon behind the UCA hold; MVP1 lists no action types, so the conversational agent explains and points to where to act and does not enroll, change elections or move money.
-   The choice of a consumer's agent runtime. Governed holons run on the semantic architecture fabric; consumer platforms are callers or workers (16.13).
-   Individual financial, tax or legal advice. Plan documents, not the SKL, remain the legal source.

**Readers.** Council members and domain stewards read sections 3 to 7 and 13. Engineers read sections 5 to 12. Operations leads read sections 8, 9 and 12. Conversational and decision intelligence teams read section 16 and its addenda. Owners of the SAE member architectures and knowledge engineers read section 18.

## 4. Architecture at a glance

HSGA is additive: new layers of mapping, shared meaning, scoped terminology, governance and delivery sit above the legacy estate, which is bound to concepts rather than replaced.

![](media/rId30.png){width="5.833333333333333in" height="2.8994258530183727in"}

*Figure 1. Scaffold over legacy: 4 new layers, 1 existing estate*

Requests and AI actions pass the gateway, then the services, which are the only route to any graph. The mapping graph ties system fields to concepts without moving data.

### 4.1 Flow

1.  **Bind and map.** A mediation holon ties each system field to one agreed concept, with confidence scores and steward confirmation.
2.  **Govern core and lexicons.** A small immutable core carries meaning; scoped lexicons and customer extensions carry the many names.
3.  **Check at every transition.** Every request, decision and AI action runs as a SUDA holon whose phase boundaries are gated by the circuit breaker; the seven RDSG stages are applied inside those phases (16.16). A conversational prompt is anchored to a persona, a job and the concepts it names before anything is retrieved for it.
4.  **Compile and deliver.** Rules are written once and compiled to data checks, access policy, search filters, agent guardrails and rules-engine artifacts; released vocabularies publish to targets such as Visier.
5.  **Human and measurement spine.** People decide what machines cannot; trust and structure are measured.
6.  **Observe and learn.** Outcomes are measured against desired outcomes; gaps become RDSG requests; learning updates are released only on sign-off (16.15).

### 4.2 Design principles

-   Add a layer; do not replace systems of record.
-   Keep the core small: onboarding a customer adds no triples to it.
-   Scope terminology by where it is stored, one named graph per tenant.
-   Author each rule once and generate its runtime forms.
-   Machines propose, people decide.
-   Measure trust instead of assuming it.
-   Reach every graph through a service, never directly.
-   Persona selects relevance, never access: entitlements are applied first.
-   Degrade, don't guess: when no governed source supports an answer, ask or return search results.
-   Every claim is grounded in a cited, governed source, or it is withheld.
-   One pattern at every level: a SUDA holon from a single turn to a value stream.
-   Check every transition, not only the end.
-   The generator never grades itself.
-   Governed holons run on the fabric; consumers call them.

### 4.3 Complete architecture on one page

![](media/fig02.png){width="5.833333333333333in" height="8.0459in"}

*Figure 2. Complete architecture: 6 layers in the request path, SUDA holons gated at every phase, 3 cross-cutting spines*

Read the diagram top to bottom. Sources feed the semantic services, which write scoped graphs into the knowledge graph. Rules live once at L5 and compile to enforcement. Every request, decision and AI action runs as a SUDA holon whose phase boundaries are gated by the circuit breaker, and only certified output reaches consumers. The human, measurement and tenancy spines apply at every layer. Sections 5 to 12 break each band down; section 16 follows a conversational request through them.

## 5. Holonic structure

A holon is simultaneously a self-contained whole and a composable part; HSGA applies that to seven nested layers that are autonomous in their own scope and accountable to the layer above, following Model M = (X, Y, W, S, Δ, Λ, R), a Wymore-derived system model (Wallk and Wach, 2026; see Addendum F).

![](media/rId40.png){width="5.833333333333333in" height="3.5914293525809273in"}

*Figure 3. Seven-layer holarchy: 7 layers, 1 lateral holon*

Layers 1 to 7 run from operations up to the enterprise ecosystem; the mediation holon is lateral, not an eighth layer.

### 5.1 Layers

| **Layer**                          | **What it holds**                                                                                                                                                          | **Model M element**   |
|---------------------------|----------------------------------------------------------------------|-----------------------|
| L7 Enterprise ecosystem            | Consumers; every output traces to L4 and passes domain certification                                                                                                       | Y output space        |
| L6 Orchestration and UI            | HITL workflows, intervention pane, SHACL viewer, ontology explorer, ontological RBAC                                                                                       | Λ output function     |
| L5 Semantic governance             | SHACL library, SWRL temporal rules, deontic norms, ORSD-style contracts, KGCL change log                                                                                   | R performance specs   |
| L4 Knowledge graph and data fabric | Triplestore with one named graph per asset (domain, lexicon, customer extension, governance), federated query, vector search, lakehouse, metric layer, catalog and lineage | W state space         |
| L3 Gateway holon                   | RDSG (Requirements Driven Semantic Gateway) traversal, AI circuit breaker, policy decision engine, safety specification, rule projection runtime                           | Δ transition function |
| L2 Digital twin and connectivity   | Protocol adapters, twin registry, event streaming, ETL, API gateway, CDC; signals typed as RDF conformant with L5                                                          | S admissible stimuli  |
| L1 Physical and operational holons | Equipment, sensors, operational systems; each holon has a digital-twin identity with SHACL-governed state boundaries                                                       | X input space         |

### 5.2 Four governance domains

They run through every layer: **data** (catalog, lineage, quality gates, master data, access policy), **semantic** (ontology registry, SHACL, term lifecycle, external alignment), **analytics** (model registry, one governed definition per metric, certified dashboards), and **AI and trust** (trust scoring, circuit breaker, model cards, mandatory human gates).

The circuit breaker in the AI and trust domain is the runtime enforcement of R in Model M: it trips when a tolerance in R is breached, so a transition that fails R does not complete. [Addendum F](#msg3g8qr59c.50403) sets out the model, its Wymore lineage and the measure attached to each element.

The breaker evaluates the gate at every SUDA phase boundary, at every holon level, as a service separate from the components whose output it judges. Its tolerances are SSOT parameters, weighted by persona and consequence, and are referenced, never exposed, in the trace (16.6).

### 5.3 Mediation holon

The mapping graph is a persistent lateral holon that insulates the top-down ontology from bottom-up implementations: RAG and vector stores, property graphs, dbt and LookML models, third-party ontologies and catalogs. It holds six correspondence types, scores each with confidence, and routes low-confidence mappings to a steward before promotion. It also separates the definition of governance rules from their runtime execution (section 11). Mapping records also bind concepts to Digital Asset descriptions, for content, and to report, field and metric implementation records, for analytics (section 16.20).

### 5.4 Lineage of the system model

Model M is a Wymore-derived system model developed by Wallk and Wach (2026); it is not a tuple Wymore published. Its line of descent runs from Wymore's mathematical theory of systems engineering (1967, 1993), through Zeigler's DEVS, to the SysML modernization by Wach, Salado and Zeigler (2019, 2021).

The new element is R. Wymore keeps performance requirements outside the system model and judges a design against them once, at design time. Model M places R inside the tuple, so a transition completes only if R is satisfied. [Addendum F](#msg3g8qr59c.50403) gives the full lineage, the ancestry of each symbol and the mapping to the AI Circuit Breaker.

## 6. Semantic design and naming standard

Every governed asset is one of six types at one of four tiers, and its name never carries a customer name, an environment, a version or a repository, so graphs can move without being renamed.

### 6.1 Design invariants

1.  **Immutable core.** Published core terms are never edited; deprecate with `supersededBy` and replace. Evolution is additive: add a parent, never reparent.
2.  **Primitives are rare and rooted.** Minted only at core or a top-level domain, with BFO lineage, kept minimal.
3.  **Rooted acyclic derivation DAG.** Multi-parent inheritance is allowed and limited; report any concept with more than two parents.
4.  **Three edge types, default deny.** Derivation, correspondence and lexicalization; an allowed-edge matrix by graph pair avoids a fully meshed graph.
5.  **Core holds meaning; lexicons hold names.** Core and domain terms keep preferred labels, definitions, relations and a small vetted set of universal alternate labels.
6.  **Three orphan checks.** Derivation path to BFO, schema binding coverage, label resolution; run per graph and per release, including each tenant graph.
7.  **Six asset types, no modules.** Vocabulary, taxonomy, ontology, lexicon, mapping, glossary. A lexicon holds labels only; a mapping holds match relations between assets; the glossary follows rules GN-15 to GN-19 of the Semantic Governance Guide.
8.  **Four tiers with fixed content.** Customer-tier assets are never ontologies; onboarding a customer adds no triples to a core or domain graph.
9.  **Scope lives in the graph.** One named graph per tenant; references point one way, from lexicon or extension up to core, by IRI.

### 6.2 Types by tier

| **Tier**   | **Allowed types**                                | **Holds**                                                                                                          |
|------------------------|-----------------------------------|------------------------------------------------------------|
| Core       | vocabulary, taxonomy, ontology, mapping          | Preferred labels, definitions, relations, a small vetted set of universal alternate labels                         |
| Domain     | vocabulary, taxonomy, ontology, lexicon, mapping | The same for one domain, plus labels common to that domain but not universal; operational domains follow this tier |
| Enterprise | vocabulary, taxonomy, lexicon, mapping           | House terms valid for every tenant                                                                                 |
| Customer   | vocabulary, taxonomy, lexicon, mapping           | One tenant's labels and local concepts; never an ontology                                                          |

The glossary is allowed at the tiers set by Guide section 3.2 (rules GN-15 to GN-19). The table above is updated when the council confirms them (D20).

### 6.3 Asset names

An asset name is lowercase ASCII words joined by hyphens: `<type>-<tier>-<name>`, or `<type>-customer-<tenant-id>-<name>`. A tenant ID is `t` plus 8 lowercase hex characters, opaque, issued at provisioning and never reused. The name part is proposed at 40 characters or fewer. A customer lexicon may omit the name part, as in `lexicon-customer-t7f3a9c21`.

| **Example (illustrative)**                                 | **What it is**                                  |
|---------------------------------------------------------------------|---------------------------------------------------|
| `vocabulary-core-party`                                    | A core vocabulary                               |
| `taxonomy-domain-workforce-advisory`                       | A domain taxonomy                               |
| `ontology-domain-payroll-operations`                       | An operational-domain ontology                  |
| `lexicon-enterprise-insperity`                             | Insperity house terms                           |
| `lexicon-customer-t7f3a9c21`                               | One tenant's labels                             |
| `mapping-customer-t7f3a9c21-plan-names-to-benefit-classes` | One tenant's match relations to domain concepts |

### 6.4 Graph classes and IRIs

Every graph IRI derives from the asset URI, which is version-free and ends in the asset name. The path segments `draft`, `sim`, `changes` and `catalog` are reserved; a version segment always starts with a digit, so they cannot collide.

| **Graph class** | **IRI**                           | **Lifetime**                                                                      |
|-----------------------------------------|---------------------------------|----------------------------------------------|
| Current release | Asset URI                         | Replaced by each release                                                          |
| Version         | Asset URI + `/` + SemVer          | Permanent                                                                         |
| Draft           | Asset URI + `/draft/` + change ID | Deleted after release or rejection                                                |
| Simulation      | Asset URI + `/sim/` + run ID      | Deleted when the run record is closed; never writes to a current or version graph |
| Change records  | Asset URI + `/changes`            | Permanent, append-only                                                            |
| Catalog         | Base URL + `/catalog`             | Permanent                                                                         |

Repository IDs are environment-neutral: `skl-core-domain`, `skl-lexicons`, `skl-extensions`, and `skl-tenant-` plus the tenant ID for a dedicated repository. The environment belongs to the server address. Moving an asset between repositories changes only its catalog record.

### 6.5 Naming rules

| **\#** | **Rule**                                                                                                          | **Strength**  |
|------------|--------------------------------------------------------------------------------------|----------------------|
| 1      | Lowercase ASCII letters, digits and hyphens; standard or customer form                                            | MUST          |
| 2      | Type is one of the six; the word "module" is not used                                                             | MUST          |
| 3      | Core assets hold no customer-specific or enterprise-specific content                                              | MUST NOT      |
| 4      | No customer name, environment, version, date, status or repository name in a name                                 | MUST NOT      |
| 5      | A published name never changes; a rename is a new asset with the old one retired and its replacement recorded     | MUST NOT      |
| 6      | Current-release IRI equals the asset URI; archived releases use version IRIs                                      | MUST          |
| 7      | Tenant ID is opaque, issued once, never reused                                                                    | MUST          |
| 8      | Services derive reachable graphs from caller tenant and persona; no graph IRI is accepted from a caller or screen | MUST          |
| 9      | A lexicon declares the assets it labels; labels point to concepts by IRI and never copy them                      | MUST          |
| 10     | A domain asset declares its parent core assets in metadata; parentage is not in the name                          | SHOULD        |
| 11     | Operational domains follow the domain tier; the first word of the name is the domain                              | MUST          |
| 12     | A draft graph is deleted when its change is released or rejected                                                  | MUST          |
| 13     | Prefixes are lowercase and unique across repositories; a customer-tier prefix begins with the tenant ID           | MUST / SHOULD |

The Metadata Standard changes in five places: term labels, asset types, new fields (tier, tenant ID, labelled assets, mapping source and target), the catalog record, and the glossary (add lexicon, mapping, tier, tenant ID, draft graph; codes L and M).

### 6.6 Title and role in the SKL Core

Ontology Core 0.2.0 adds **core:title**, a generically dependent continuant (BFO 0000031) that names a position a party holds in or for an organization, such as payroll manager. It is mapped to the party classes exactly as role is: **core:hasTitle** and **core:titleOf** take core:party as their domain and range, so person and organization both hold titles in the same way both bear roles through core:hasRole and core:roleOf. **core:signifiesRole** links a title to the roles its holder is expected to bear. A title instance is shared by every party that holds it; a role instance belongs to its one bearer.

![Figure 29. Title mapped to person and organization the way role is](build/figures/fig29.png)

| Asset | Version | What it adds |
|---|---|---|
| ontology-core | 0.2.0 | core:title; core:hasTitle, core:titleOf, core:signifiesRole; imports the title taxonomy |
| vocabulary-core-title, taxonomy-core-title | 0.1.0 | Title, with executive, management, professional, administrative and owner titles |
| vocabulary-core-role, taxonomy-core-role | 0.2.0 | Customer role, with internal customer and external customer, under commercial role |

## 7. Lexicon layer and customer terminology

Alternate labels and customer terms are held in scoped lexicons and customer extension vocabularies beside the core, so onboarding a customer adds no triples to the core, a label change never forces a core release, and one customer's terms never reach another.

### 7.1 Why labels do not live on the core

Putting every synonym on the core concept fails five ways: the core grows with every customer (growth); every label change needs a core release (churn); one customer's terms become visible to all (leakage); a flat list cannot say that the same word means different things to different customers (ambiguity); and a bare label records no source, approver or dates (lost evidence). Some terms are not synonyms at all and need a home that does not widen the core.

| **Option**                         | **Core size and speed**         | **Tenant confidentiality**       | **New customer meaning**           | **Verdict**                                                      |
|-------------------------|--------------------|--------------------------------|-----------------|--------------------------|
| A. Labels on core concepts         | Weak: grows with every customer | Weak: all tenants see all labels | Weak                               | Reject for customer labels; keep for a small vetted promoted set |
| B. Scoped lexicons                 | Strong: core unchanged          | Strong: scope is the graph       | Weak: names existing concepts only | Adopt for label-only terms                                       |
| C. Customer extension vocabularies | Strong: core unchanged          | Strong                           | Strong                             | Adopt for new local concepts                                     |
| D. A copy of the core per customer | Weak: copies multiply           | Strong                           | Partial                            | Reject: copies drift                                             |

B and C together, chosen by the triage rule, are the decision. B costs a resolution service and a derived index; C costs steward review of each match. Both are paid once per platform or once per concept.

### 7.2 Principles

1.  The core holds meaning, not vocabulary variety.
2.  A label is a record, not a property.
3.  Scope is enforced by where a label lives.
4.  References point one way, by ID; nothing is copied into the core.
5.  Machines propose, people decide.
6.  Derived is not source: the resolution index is rebuilt, never edited.
7.  Every change is traceable to source, evidence, reviewer, release and publish record.
8.  One contract per function, an adapter per source or target.
9.  No direct access to a graph; every read and write goes through a service or a provisioned screen.

### 7.3 The label record

A label is a resource modeled in the style of SKOS-XL, with PROV-O provenance and SHACL shapes validating each record.

| **Field**                   | **Holds**                                                                            |
|-------------------------------------------|-----------------------------------------------------------------------------|
| Label text and language     | The literal form                                                                     |
| Concept                     | ID of the core, domain or extension concept it names                                 |
| Type                        | Alternate, hidden (match only, never shown), abbreviation, misspelling or deprecated |
| Scope and tenant            | Customer, Insperity or domain; tenant ID for customer labels                         |
| Evidence                    | Source, document or page, span, frequency                                            |
| Confidence and triage class | Machine score and proposed class                                                     |
| Status                      | Proposed, in review, approved, published, rejected or deprecated                     |
| Reviewer and time           | Who decided, when and why                                                            |
| Effective dates and release | When it applies and the SKL release that carried it                                  |

### 7.4 Matching and match relations

Matching runs lexical first against preferred and approved labels after normalization, then embedding-assisted similarity with a confidence score. A customer concept links to the nearest core or domain concept by exactly one of four relations: **exact**, **close**, **broad** (core concept is wider) or **narrow** (core concept is more specific). A synonym, abbreviation or misspelling is never a match relation; it is a label. Match relations are re-checked on every core release.

Four cases are flagged and never resolved automatically: the same label points to different concepts in one scope; a label equals another concept's preferred label; the same label means different things in two tenants (both stay scoped, and reviewers see the pair as evidence); a candidate has no close match.

An acronym carries a resolution scope and has no global value. An unscoped acronym returns every candidate. Conversation behavior for the four flagged cases is in section 16.17.

### 7.5 Triage

| **If the term is**                                                                                   | **It goes to**                                               | **Approved by**    |
|--------------------------------------------------|----------------------------------------------|------------------------|
| The same meaning as an existing concept (synonym, abbreviation, plural, locale variant, misspelling) | A label record in the narrowest lexicon in which it is true  | Ops reviewer       |
| A homonym in this scope                                                                              | Stays scoped, conflict flagged, disambiguation note          | Domain steward     |
| A new concept used by this customer only                                                             | The customer extension vocabulary, with a match relation     | Domain steward     |
| A new concept of general value, or a label seen across several customers or in regulation            | A core or domain change request through the normal lifecycle | Governance council |
| Noise, out of scope, or personal data                                                                | Rejected with a reason; evidence kept                        | Ops reviewer       |

### 7.6 Label lifecycle, promotion and releases

A label starts Proposed, moves to In review, then Approved or Rejected. An approved label becomes Published only through a release; a published label can later be Deprecated. Every transition records who, when and why. A label that recurs across customers or appears in regulation can be promoted to a domain or core vocabulary as a universal alternate label by council decision and ships in a core release; a promoted label that later conflicts is demoted the same way. Lexicon changes release on their own cadence per scope; a lexicon release never changes the core version.

### 7.7 Resolution

Callers pass text and a tenant context. The label resolution service looks first in that customer's lexicon, then the Insperity lexicon, then the domain lexicon, then core preferred labels. It never searches another tenant's graphs, matches hidden labels without displaying them, and returns candidates with definitions when several concepts match at the same level. It answers from a derived index rebuilt on each release, not from the ontology graphs. In a conversation, the Context Engine calls this service (section 16.17).

![](media/rId60.png){width="5.833333333333333in" height="3.757379702537183in"}

*Figure 4. Label resolution: 4 levels, 1 derived index*

The service stops at the first level that hits. The dashed box is outside its reach by design.

## 8. Tenancy, personas and access

Each customer has its own named graphs, no repository is ever exposed, and what a person may do is decided from persona, job step, resource and context rather than a permission list.

### 8.1 Repositories and topology

Assuming GraphDB, one server per environment (dev, test, stage, prod) hosts a few repositories, split by reasoning and release cadence, not by tenant.

| **Repository**    | **Holds**                                                                                                              | **Reasoning**  | **Why separate**                               |
|-----------------------------|-------------------------------------------------|-----------------|-------------------------|
| `skl-core-domain` | Core, domain and operational-domain vocabularies, taxonomies, ontologies and mapping graphs, one named graph per asset | On             | Released and reasoned together                 |
| `skl-lexicons`    | Insperity lexicon and one named graph per tenant lexicon                                                               | Off or minimal | Labels stay out of reasoning and core releases |
| `skl-extensions`  | Local concepts and match relations, one named graph per tenant                                                         | Light          | Own release and deletion per tenant            |

The raw landing zone, candidate store and resolution index need not live in GraphDB. The core and domain repository is the same in every stage of growth; growth happens in the lexicon and extension repositories. Only where a customer contract or blast radius requires does a tenant move to a dedicated repository or server (`skl-tenant-` plus the tenant ID), and the move changes only its catalog record.

### 8.2 Isolation and privacy

1.  **No direct access.** No repository is exposed to people, other systems or third parties. The store workbench and admin accounts are closed to normal use; break-glass access is time-bound and logged.
2.  **Tenant tag from the first byte.** Every item carries a tenant ID from landing, and every query a tenant context.
3.  **Isolation enforced by services.** Each tenant lexicon and extension vocabulary is its own named graph; services build the graph restriction into every query, accept no raw queries, and use separate read and write accounts. Store-level graph controls are a second layer.
4.  **No cross-tenant path.** The one exception is promotion counting: reviewers see a count, never another tenant's evidence.
5.  **Fail-closed screening.** Personal and sensitive content is detected, redacted or quarantined before extraction; a red-team set tests it before the pilot gate.
6.  **Audit and exit.** Every read and write is logged. Offboarding removes the landing zone, graphs and index entries with no change to the core.

Written permission to use each customer's documents and feeds, a retention rule and data-use terms are conditions of onboarding.

### 8.3 Operational personas (proposed)

The persona and job catalog is owned by Personas & Jobs, which will supply fine-grained identity and access controls beyond traditional ACLs.

| **Persona**        | **Jobs**                                                                                | **Works on**                               |
|-----------------------------|--------------------------------------------------------|-----------------------------------|
| Tenant provisioner | Create, suspend, remove a tenant; rotate service credentials                            | Tenant records and graphs, never content   |
| Onboarding lead    | Register sources, confirm data permission, run onboarding                               | One tenant's sources and ingest reports    |
| Ops reviewer       | Decide candidates, edit labels, raise escalations                                       | Candidates and labels for assigned tenants |
| Domain steward     | Approve match relations and local concepts; maintain vocabularies, taxonomies, mappings | Assets in the domains they steward         |
| Ontologist         | Propose changes to ontologies, triage rules, naming                                     | Ontology assets, through the lifecycle     |
| Platform operator  | Run pipelines, releases, rollback, drift response                                       | Services and releases, never content       |
| Council member     | Approve releases, label promotion, cross-domain conflicts                               | Release and promotion decisions            |
| Auditor            | Read the audit trail and decision records                                               | Records only                               |

### 8.3A Consumer personas

People who put questions to conversational AI are modeled as individuals of `core:persona`. A persona is set from the authenticated role and never from the prompt. It selects relevance, labels, tone and prompt template, and it never grants access. A persona label never encodes a protected attribute. Twelve consumer personas are defined for the HR 360 agent (section 16.18). The Compass seller personas (BPA, BPC, BSA) and the customer personas of the PEO service map are cross-walked to this registry (D19).

### 8.4 How access is decided

Each request carries the person's persona assignments; the job and job step being performed; the resource (graph class, tenant, domain, item state); and the context (assignment, time). The service decides from rules authored in the SKL as governed rules, and logs the decision with the persona, job and step that authorized it. Rules a permission list cannot express:

-   A reviewer decides only items assigned to them, in tenants they are provisioned for, while the item is In review.
-   Nobody approves their own change; the proposing persona cannot be the approving one.
-   The approval power of a steward ends at the domains they steward.
-   A person with two personas has each persona's rights only while doing that persona's jobs.
-   Elevated access is time-bound, logged and reviewed.

Entitlement filtering precedes search and ranking, and a persona tailors relevance and never widens access. An example scope rule: an employee sees only their own elections, and a client administrator only their worksite (rule R-13).

### 8.5 Provisioning

Provisioning is a persona job through the same screens and audit. **Tenant:** register; create lexicon and extension graphs, indexes and review queue; bind policies and persona assignments; confirm written data permission; activate. Deprovisioning reverses each step. **Person:** assign personas with tenant and domain scope and an end date; complete training and calibration; activate. Assignments are reassessed periodically and revoked at once for movers and leavers.

### 8.6 Customer 360 instance graphs and the Persona Registry

The SKL holds kinds of thing; instance graphs hold the things themselves. Each instance scope has its own repository, so the core ontologies, the Core Domain and the domain-specific ontologies stay small as instance data for events and scenarios is added, and personal data never enters a model repository. The Customer 360 instance layer, the things heard in voice-of-the-customer (VOC) research, lives in **instances-customer-360**; the features, sub-features and specifications of the Requirements Engineering Graph, with the outcome-level records it pins, live in **instances-requirements** (below). Each class has a graph prefix, https://www.insperity.com/graph/{scope}/{class}/, with record graphs under it (one record, or the records of that class written together from one source, so each can be replaced on its own). Customer 360 instances have IRIs under https://www.insperity.com/resource/customer-360/{class}/{id}. The VOC interview document is the key: its IRI (VOC-0001) is the one every other instance graph links back to, and the identifiers of the jobs, steps and outcomes coded from it extend it. The rules are IG-01 to IG-08 of Semantic Governance 2.5, section 3.2.

![Figure 30. The Customer 360 instance graph model, keyed on the VOC interview IRI](build/figures/fig30.png)

| Named graph | Holds | Typed by |
|---|---|---|
| voice-of-the-customer-interview | The interview document's description: location, media type, checksum, screening | ai:voice-of-the-customer-interview |
| persona-interview | The interview record in the 4-D phases: notes, excerpts, consent, interviewee | ai:persona-interview, ai:interview-note, ai:interview-excerpt |
| person, organization | Parties heard in the interview; opaque IDs, no names on a person | core:person, core:organization |
| title, role | Shared titles; roles owned by one bearer, such as an external customer role | core:title, core:role |
| job, job-step, desired-outcome | Functional and emotional jobs, the steps of functional jobs, the outcomes at each step | core:job, core:job-step, core:desired-outcome |
| persona | Persona instances, assembly runs and the link to their profile | pr:persona-instance, pr:persona-assembly |
| profile | One profile per persona instance: its attributes in seven facets | pr:persona-profile, pr:profile-attribute |

**The Persona Registry is an assembly.** A persona instance is put together from the parts of one interview and links to them by IRI; it copies none of them. Its profile has seven facets (identification, demographics, party, preferences, type, history and event), each attribute classified by a concept of the core persona or party taxonomy. One interview yields one instance; a persona type may be named now, and persona categories are reserved until commonalities across instances justify them. Active instances feed outcome-driven analysis, the value gap from the customer's point of view and the outcome level of the Requirements Engineering Graph.

![Figure 31. The Persona Registry as an assembly of parts from the instance graphs](build/figures/fig31.png)

Every load is checked against shapes-domain-customer-360 0.2.0 and a violation blocks it. Instance data is not promoted between environments; each environment loads its own.

**Requirements instance graphs.** The REG repository, reg, keeps the REG ontology and the records that govern the REG: source pins, policies and SSOT designations, reviews, suspect links, roadmaps and requests, baselines with their frozen snapshots, check runs and findings, generated outputs and change records. The level records live in **instances-requirements**, one class graph per kind under https://www.insperity.com/graph/requirements/{class}/: strategic-objective, capability, portfolio, initiative, project; persona-type, persona-instance, job, job-step, desired-outcome, opportunity-score, value-gap and demand-request pinned from Customer 360; feature and sub-feature; stakeholder-need, specification (shall-statements), uca-constraint and acceptance-criterion; design-parameter, process-variable, design-element and interface. Records keep their REG IRIs (https://www.insperity.com/resource/reg/{kind}/{id}), so lineage and pins made earlier still resolve. The Requirements Engineering Architecture 2.1, section 12.11, is the catalog.

## 9. Semantic services and operations extensions

Five functions (capture, warehouse, map, manage, serve) are delivered by twelve semantic services; every graph is reached only through them, and screens, dashboards and later projects are built on their contracts.

### 9.1 The services

| **Group**  | **Service**         | **Responsibility**                                                                                                           |
|-----------------------|-----------------------|-------------------------------------------------------------------------|
| Inbound    | Ingestion           | Lands each item with tenant tag, provenance and change capture, one connector per source type                                |
| Inbound    | Extraction          | Recovers text, structure and language; OCR for scans                                                                         |
| Inbound    | Screening           | Detects personal and sensitive content before any other step; fails closed                                                   |
| Processing | Candidates          | Extracts terms, defined terms and drafted definitions with evidence; normalizes and merges variants                          |
| Processing | Matching and triage | Matches candidates to concepts, proposes match relations, classifies each as label, local concept, core request or rejection |
| Processing | Lexicon             | Writes label records and extension vocabularies to scoped graphs; validates shapes; detects conflicts                        |
| Processing | Review              | Lifecycle state machine, assignments, decisions, audit trail                                                                 |
| Processing | Release             | Validation, versioned releases, promotion and rollback across environments; records changes as triples                       |
| Outbound   | Label resolution    | Tenant-scoped lookups from the derived index                                                                                 |
| Outbound   | Publishing          | Projects, validates, delivers and reconciles releases to targets through adapters                                            |
| Common     | Policy decision     | Decides each request from persona, job step, resource and context                                                            |
| Common     | Telemetry           | Receives events from every service for monitoring, triage and simulation                                                     |

Every service shares five rules: each request carries caller identity and tenant context; a policy decision is logged before any read or write; graph access is parameterized and no service accepts a raw query; each service emits events for request, decision, outcome and duration; the contract is versioned and changing it is a governed change.

**Conversation and decision services.** Conversational and decision intelligence is delivered by the outbound context and answer services of section 16, the circuit breaker service (16.6) and the invocation services (16.13). They reach graphs only through the services in this section, follow the same five rules, and are not counted among the twelve baseline services.

![](media/rId72.png){width="5.833333333333333in" height="5.254070428696413in"}

*Figure 5. Semantic services: 12 services in 4 groups*

Items move left to right: inbound services land and screen, processing services turn candidates into released vocabulary, and outbound services serve and publish it. The two common services sit under every group.

### 9.2 Capture and warehouse

Four source types are in scope: customer documentation (upload or file share), the content management system (API or export, incremental), customer data feeds (file, SFTP or API with declarative R2RML-style mappings) and employee handbooks (section-aware parsing, OCR). Each passes five steps: **land** (tenant tag, source, version, hash), **screen** (fails closed; unclear items quarantined), **extract**, **propose** (a definition is drafted only when a source span supports it), **normalize**. Only the candidate record, with text, evidence span, source, tenant, frequency and confidence, leaves capture.

The warehouse keeps each store separate: raw landing (per tenant, never loaded into a graph), candidate store (working data, never released), core and domain graphs (versioned releases), Insperity lexicon, customer lexicons and customer extensions (own version per tenant), resolution index (disposable, rebuilt on release), and change records (append-only triples).

### 9.3 Publishing to targets

Publishing follows the SKL contract: publish, validate, reconcile, status and rollback, one adapter per target. For Visier, released vocabularies and taxonomies publish as dimension members and property values, each stamped with its SKL ID and version; synonyms and definitions stay in the SKL. Visier consumes and never edits; any difference on read-back is drift, corrected in the SKL. Rules, constraints and deontic norms are not published; they run in deterministic services and their results can be loaded as data. A metric is held in the SKL as a symbolic, tool-neutral definition with test cases and in Visier as an executable implementation; parity tests run on every release and block a publish on failure, and where the definition and an implementation disagree the definition is correct. What Visier cannot express is reported as untranslatable and is not approximated. Tenant-specific names and terms are authored as customer-tier vocabulary extensions (section 7).

The display-label rule (each member shows the tenant's approved label where one exists, otherwise the preferred label) is proposed for confirmation. Whether Visier can display a tenant-specific name for a published member is a capability to confirm; task W6-01 asks Visier, and if the answer is no the preferred label is published and customer terms resolve in the Context Engine, Compass and search. Visier limits come from public documentation and should be checked against the tenant.

### 9.4 Operations extensions

These are built on the service contracts, add no route to a graph, and can change without changing the baseline.

| **Extension**                  | **What it adds**                                                                                   | **Calls**                                 | **Used by**                                            |
|----------------------|---------------------------------------------------|--------------------|---------------------------|
| Review and maintenance screens | Governed data entry for labels, local concepts, vocabularies, taxonomies, ontologies, mappings     | Review, Lexicon, Release, Policy decision | Ops reviewers, stewards, ontologists                   |
| Provisioning                   | Tenant and person lifecycles, persona assignment, recertification                                  | Policy decision, Lexicon, Telemetry       | Tenant provisioner, onboarding lead                    |
| Monitoring dashboards          | Pipeline, processing quality, review work, service health, access and security, releases, capacity | Telemetry                                 | Platform operators, ops review lead, auditors, council |
| Triage                         | One queue of alerts and exceptions with severity, owner and runbook                                | Telemetry, Review                         | Platform operators, ops review lead                    |
| Simulation                     | What-if runs showing the impact of a change before it is made                                      | Release, Matching, Publishing, Telemetry  | Stewards, ontologists, council, program manager        |

The review screens are the candidate queue, evidence viewer, concept picker, alternate-label editor, conflict panel, local-concept creator, lexicon browser, escalation and promotion inbox, and reviewer dashboard. Dashboards read telemetry, never the graphs. Operational triage (failed ingests, quarantines, drift, parity failures, repeated denials, expiring assignments, service-level breaches) is separate from candidate triage in Manage.

Simulation loads a proposed change into a draft graph and compares it with the current release without publishing. Workspaces use the reserved `sim` segment. The impact view shows concepts, labels, mappings and tenants affected, the objects that would change in each target, new conflicts, reviewer workload, and for capacity runs the predicted load, reasoning and lookup time. Candidate simulations: a core or domain release, label promotion or demotion, a changed match relation, an access rule, a new tenant or volume growth, and a Visier projection as a dry run. From 7.2 the same impact view is the basis of the impact walk across the Semantic Architecture Ecosystem (18.7).

### 9.5 VOC Interview Ingestion

VOC Interview Ingestion is an inbound semantic service, designed in this version and built later. It takes one interview document through the inbound stages, always maps its content to the appreciative inquiry template (Discover, Dream, Design, Destiny), codes the jobs, job steps and desired outcomes it evidences, resolves the person, organization, title and role heard in it, validates and loads the ten instance graphs, and asks the Persona Registry assembly service to assemble the persona instance. A researcher reviews the coding before the load.

![Figure 32. VOC interview ingestion into the Customer 360 instance graphs (planned)](build/figures/fig32.png)

| Reused from the registry | New (proposed) |
|---|---|
| receive-request, locate-asset, access-asset, extract-asset, screen-asset, transform-asset, validate-graph, package-graph, load-graph, register-asset, send-notification; inbound orchestration agent, mapping agent, validation agent | segment-inquiry-phases, code-jtbd-elements, resolve-parties, assemble-persona-instance (microservices); VOC coding agent and persona assembly agent, each with a human review step |

The design for the Semantic Services Workbench is the VOC and Persona Solution Architecture 0.1; the requirements are REQ-VOC in the Requirements Engineering Graph.

## 10. Logic single source of truth

Business logic is defined once in a declarative spec under version control, compiled into what each runtime needs, and reached through one Decision API, so rules cannot drift between code, rules engines and ontologies.

The problem has three compounding forms: duplication (the same eligibility rule in a stored procedure, a Drools ruleset and a service-layer condition), silent drift (an incident fix applied in one place only) and no audit trail (rules edited directly in production with no review). Forcing everything into one tool fails, because procedural algorithms do not belong in a rules engine and stateful workflows do not belong in an ontology.

### 10.1 Right home by layer

| **Category**   | **Question it answers**                         | **Home**                                                                 | **Example**                                                 |
|----------------------|--------------------------------|---------------------------------|---------------------------------|
| Constraints    | What must always be true about the domain data? | Ontologies (OWL/RDF), schemas (JSON Schema, OpenAPI, Pydantic, Protobuf) | An order has at least one line item and the customer exists |
| Business rules | What actions or decisions follow from state?    | Rules engines (Drools, Camunda, DMN) or a DSL                            | Gold tier and order over \$100 gets 15% off                 |
| Computation    | How is state computed or processed in sequence? | Code: microservices, DDD domain services                                 | Route optimization, a multi-step feature pipeline           |

The HR 360 statement of work uses four item types in the SSOT: constraints (C), rules (R), calculations (K) and logic (L). Values that change by year or by plan, such as limits, match formulas, waiting periods and vesting schedules, are versioned parameters with an effective period and a source citation; none is typed into a prompt or into code.

Trigger rules, which start or re-run holons on change events (16.14), and tolerance sets, which the breaker applies at each gate (16.6), are SSOT items with an effective period and a version.

### 10.2 Governance pipeline

Specs live in a central repository in human-readable form (YAML, DMN, Turtle/OWL). Nobody edits a rule in a rules-engine screen or a production database; everything is committed first and reaches production only through CI. CI runs semantic reasoners (for example HermiT) for contradictory axioms and static analysis for malformed or conflicting DMN tables, then scenario tests against synthetic datasets. Rule sets and schemas carry semantic versions, and each consuming service declares the version it depends on, so a change cannot silently break a consumer. Rejected changes return to the author.

### 10.3 Generated executables and the Decision API

On every merge, code generators produce TypeScript and Python interfaces for microservices, SHACL/OWL files for the graph store, and DMN/Drools XML for the rules engine, all from the same spec. Drift becomes a build failure, not a production incident.

At run time callers do not reach the rules engine, ontology store or a legacy procedure directly. They call the Decision API, which resolves the caller's declared policy version, validates the request against the current schema, and routes to whichever backend owns the decision, including a wrapped legacy engine not yet migrated.

![](media/rId82.png){width="5.833333333333333in" height="4.865426509186352in"}

*Figure 6. Logic single source of truth: spec to Decision API*

Only the spec repository is edited by people. Everything below it is generated or routed, and the dashed box is the legacy engine that the strangler-fig migration retires.

### 10.4 Migration

1.  **Discover and classify.** Inventory and audit with tracing and static analysis; log every point where a business decision is made; sort each into constraint, rule or computation.
2.  **Decouple behind the API (strangler fig).** Wrap legacy engines and stored procedures behind the Decision API before touching internals; extract hardcoded logic into configuration or DMN piece by piece, re-pointing the facade as each piece lands.
3.  **Schemas first, rules second.** Unify data definitions through a common ontology or schema registry, then consolidate rules; many apparent rule conflicts are data-shape conflicts.

Start with the repository and CI pipeline before extracting any rule; pilot on one bounded decision such as discount eligibility; run Phase 1 broadly before committing to Phase 2; make version declaration mandatory from day one.

### 10.5 Relation to compiled governance

Governance rules, constraints, logic and calculations are defined once in the SSOT and published for downstream execution. Each is tied to the policies, standards, disciplines, regulations and contractual obligations that require it, and to the legal concerns for privacy, disclosure, confidentiality and sensitivity that bound it. Compiled governance (section 11.2) is the mechanism that executes them: the same definition is compiled to data checks, access policy, search filters, agent guardrails and rules-engine artifacts.

**Meaning and logic (7.2).** Under the Semantic Architecture Ecosystem (SAE 1.1, decision E1), the SKL owns what a policy or measure means: its concept, definition, classification and labels. The SSOT owns the rules, constraints, logic and calculations that decide or compute it, maintained under the Governance Architecture documents (the SSOT Logic Architecture and the SSOT Catalog). Each policy concept links to the SSOT items that implement it (18.5). This section summarizes the SSOT; it does not replace those documents (D51).

## 11. Runtime governance

Every request and AI action takes the same seven-stage path through the gateway, rules are compiled once to where they are enforced, and agents do the continuous watching while people hold the decisions that carry judgment or risk.

### 11.1 Gateway stages (RDSG)

| **Stage** | **Name**  | **What it does**                                                                                                                                        | **Human part** |
|-----------|---------------------|----------------------------------------------------------------------------|-----------|
| 0         | RCB       | Assembles the Requirement Context Bundle: who, what, when, where, why; activates domain holons                                                          |                |
| 1         | SHACL     | Checks structure; 212+ shapes; critical violations halt and route to the Domain Governance Team                                                         |                |
| 2         | SWRL      | Checks validity in time with 96+ temporal rules, so expired constraints are never applied                                                               |                |
| 3         | PEP       | Checks the four governance domains permit it for this person and purpose; cross-jurisdiction conflicts go to the Enterprise Governance Council          | Yes            |
| 4         | UCA       | Holds unsafe or irreversible actions at the Simplex Action Gateway for human authorization                                                              | Yes            |
| 5         | Directive | Issues a compiled AI Directive carrying guardrails                                                                                                      |                |
| 6         | Facade    | Checks acceptance criteria, applies the five-dimension trust score, commits the audit record to the Governance Named Graph, quarantines tripped outputs | Yes            |

Stages run in order. A critical failure at stage 1 stops the request, and the three highlighted stages need a person.

RDSG is the Requirements Driven Semantic Gateway. It applies personas, jobs and outcomes to an issue or opportunity with a product, service or process, so that domain-specific features and sub-features can be generated to address value gaps between desired outcomes and delivered outcomes.

Conversational and decision requests run as SUDA holons. RDSG stages are applied inside the phases: stages 0 and 1 in Understand, stages 2 to 4 in Decide, stages 5 and 6 in Act (16.16). The state envelope supplies what stage 0 needs (D17, settled by D33). The AI circuit breaker validates every phase boundary and every inference made by agents that support the gateway, including the answers conversational agents draft, and returns one of six verdicts (16.3). Section 16.19 maps the enforcement points to the gates.

![](media/rId89.png){width="5.833333333333333in" height="4.670417760279965in"}

*Figure 7. Gateway traversal: 7 stages, 3 with a human part*

### 11.2 Compiled governance

Rules are authored once as SHACL shapes, SWRL rules and LKIF-style deontic norms (obligation, permission, prohibition), harmonized by the Rule Harmonization Engine into one conflict-checked contract. The Rule Projection Agent compiles them to runtime targets (SQL CHECK constraints and dbt tests, OPA policies, vector-store filters, agent guardrails), versions each artifact with a KGCL record, and keeps a compiled policy registry and cache so the graph reasoner stays off the request path. Roles come from ontological definitions, not hand-edited permission lists.

### 11.3 Agents and loop

Eight agents operate: lineage ingestion, mapping confidence, rule projection, ontology alignment (HITL-gated), drift detection, RAG grounding, compliance monitoring (HITL-gated) and recursive learning (HITL-gated). The loop is Observe, Reason, Propose, HITL review, Adapt. Agents never write governed graphs directly. The RAG grounding agent corresponds to the guide's grounding-agent (confirm, D24). The outbound agents for conversations are listed in section 16.8. Decision holons use micro-agents paired with governed services (16.9). Event-started holons run under service personas. No agent approves an action or writes a governed graph.

### 11.4 Human checkpoints

| **Checkpoint**                                               | **Decided by**                                                             |
|------------------------------------------------------------------|------------------------------------------------------|
| Ontology change                                              | Domain Architect with the Council                                          |
| Weak mapping below threshold                                 | Knowledge or Data Steward                                                  |
| Rule conflict across jurisdictions                           | Enterprise Governance Council                                              |
| Irreversible action                                          | Safety Reviewer                                                            |
| Low-trust output (quarantined)                               | Domain Governance Team                                                     |
| Candidate term (label or reject)                             | Ops reviewer                                                               |
| Match relation or local concept                              | Domain steward                                                             |
| Label promotion, core request, cross-domain conflict         | Governance council                                                         |
| Advice-seeking question                                      | Rule R-11, no person: information plus a referral                          |
| Legal interpretation, dispute or personal financial hardship | Rule R-12 routes the question to a person                                  |
| Answer held at FREEZE                                        | Trustee                                                                    |
| User flags an answer or corrects it                          | Review queue, then the domain steward; nothing is learned without approval |
| Low-confidence queue                                         | Ops reviewer                                                               |
| Answer held at COMPLY after a failed re-check | Ops reviewer (16.15) |
| Irreversible or consequential (K3) action at the UCA hold | Named approver, never the proposer (16.15) |
| Learning update: training examples, vector partitions, directives | Trustee on the underwriting console (16.15) |
| Change of meaning proposed by learning | Domain steward or governance council, as a change request |

In the lexicon layer, extraction and matching propose and reviewers decide: the same rule that governs the eight agents. Persona names are illustrative; role definitions, not individuals, carry authority.

## 12. Measurement and assurance

Trust is measured, not assumed: MTBH gates AI actions, structural measures show whether the semantic design stays disciplined, and lexicon-layer targets prove the core stays small and tenants stay isolated.

### 12.1 MTBH

Mean Time Between Hallucinations is total operational time divided by verified hallucinations or breaker trips: MTBH = T_ops / N_h, as defined in the metrics registry of the AI Circuit Breaker v3.0 design. Track it under statistical process control; a falling MTBH is an early warning that the system is outside its validated envelope. The baseline uses 32 measures, a 150-question gold set baselined at Gate 1, and SPC monitoring on MTBH. The 32 measures are the 14 design-time and 18 run-time measures of the HR 360 metrology; whether the gold set is the HR 360 set or a broader one is open (D23).

MTBH is one member of R, the performance specification set of Model M, alongside the breaker's other tolerances. [Addendum F](#msg3g8qr59c.50403) lists each tolerance against the element of the model it measures, which is what ties a breaker trip to a stated requirement instead of a judgment call.

Red-team traffic is tagged and excluded from T_ops and N_h. Adversarial robustness is reported separately as probe potency, detection rate and escape rate (16.15). A release or learning update is signed off only when MTBH shows no SPC signal, the escape rate is within tolerance and probe potency is above 0.60.

### 12.2 Structural measures

Dashboards read telemetry only, so each measure is emitted as a telemetry event by the check that computes it.

| **Measure**                   | **What it shows**                                                                                 |
|-------------------------------------------------|-----------------------------------------------------------------------|
| Correspondence density        | Lateral links per concept; too dense drifts toward a meshed graph, too sparse means fragmentation |
| Stem-reuse ratio              | Share of new terms built from existing stems                                                      |
| Impact radius                 | Terms affected by a core change, before approval                                                  |
| Polyhierarchy rate            | Concepts with more than one parent; reported above two                                            |
| Domain-minted primitive share | Primitives minted outside core; should stay minimal                                               |
| Promotion-backlog age         | How long pending terms wait; long waits mean HITL capacity is the bottleneck                      |
| HITL disposition mix          | Label, domain concept, core change, reject; a shifting mix suggests gaps                          |
| Orphan rate per graph         | Local concepts with no derivation path; target 0, checked in every tenant graph                   |

### 12.3 Lexicon-layer targets

The claims are unproven until measured. Spike W2-02 builds a synthetic core and holds the same labels two ways, in the core and in scoped lexicons, measuring load, reasoning and query time, index size and release size at rising label and tenant volumes. Pass thresholds are agreed first (W1-04) so the result cannot move them; scale test W7-03 repeats it on the built system. Customer counts and labels per customer are not yet known, so the decision record states the synthetic parameters.

| **Measure**                                              | **Target**                              | **Tested in**                               |
|----------------------------------------------|----------------------------|----------------------------------------------|
| Customer-driven triples added to the core per onboarding | 0                                       | Lexicon builder; second-customer onboarding |
| Core load and reasoning time at top test volume          | Within a tolerance set before the spike | W2-02, W7-03                                |
| P95 label lookup time                                    | Threshold set from the spike            | W2-02; Label Resolution Service             |
| Cross-tenant label results                               | 0                                       | Isolation tests                             |
| Core releases triggered by a label change                | None                                    | Release pipeline                            |
| Label records with source, reviewer and release          | 100%                                    | Review service                              |

Also reported per customer and per release: lead time from first source to approved lexicon; candidates decided per reviewer-hour and age of the oldest open item; precision and recall of extraction, matching and triage on the gold set with reviewer agreement; drift incidents per release and parity failures caught before publish. Review service levels are set from the pilot, not guessed.

### 12.4 Lifecycle fit

HSGA governs the information baseline across the systems-engineering V-model, from stakeholder needs through operations, so requirements, architecture and design items are machine-checked early and monitored after fielding. Mapped from ISO/IEC 15288, the INCOSE SE Handbook and DoD AAF; artifact IDs are in v4.2.

### 12.5 Conversation measures

Conversational AI adds run-time measures for answer traceability, grounded claims, hallucination rate, MTBH, circuit breaker trips, accuracy on the gold set, rule-version correctness, policy compliance, entitlement violations and latency, and design-time measures such as persona label coverage. They are listed with their targets in section 16.21. Each is an individual of the measure model computed from triples or event topics, and a changed formula is a new version, not a silent edit.

Version 7.0 adds the SUDA measures SU-01 to SU-13 (16.11): first-pass yield per gate, whose product is chain trust; rework rate; verdict mix; budget exhaustion; ungrounded releases after exhaustion (target 0); calibration error; re-entitlement in sessions; authorization of K3 actions; value gap; latency per worker; cost per resolved conversation by path; agreement between the native and fabric paths; queries under a persona role (target 100%).

## 13. Roadmap, decisions and risks

Delivery is phased and gated by measured evidence; three lexicon-layer decisions await council approval and the register below holds everything else open.

### 13.1 Programme phases

| **Phase**                | **Focus**                                                                                                     | **Exit evidence**                                                              |
|--------------------|-----------------------------------------------------------------|------------------------------------|
| 1\. Seed and baseline    | Seed core from standards, 50+ shapes, charter the council, set trust baselines, stand up model registry       | Gate 1 baseline: 150-question gold set; structural measures emitting telemetry |
| 2\. Extend and certify   | Cross-domain extensions, 200+ shapes, external alignments, certification, ontology-driven access              | Per-tenant graphs onboarded; 100% HITL compliance                              |
| 3\. Scale and self-serve | SHACL compliance above 99%, self-service extension toolkit, full deontic library, continuous trust monitoring | Anti-collapse protocol validated                                               |

### 13.2 Semantic services pilot and gates

The pilot uses one customer, one instance of each of the four source types, the downturn workforce advisory vocabularies from the SKL proposal, and Visier as first target. Planning dates assume a 9 November 2026 start and a pause from 21 December to 3 January.

| **Gate** | **Planning date** | **What is true when it passes**                                                                                                                                                                                            |
|-----------|---------------------|----------------------------------------------------------------------------------------|
| G0       | 21 Dec 2026       | Label architecture decided on benchmark evidence; council seated; naming, ID and multi-parent rules agreed; inbound, processing and publishing contracts published; pilot customer, stewards and data permission confirmed |
| G1       | 8 Mar 2027        | All four source types ingested with provenance on every record; no personal-data leaks in the red team; candidates triaged into scoped lexicons; zero customer-driven triples in the core; zero cross-tenant results       |
| G2       | 3 May 2027        | Pilot vocabularies live in Visier in one version with parity and reconcile checks clean; pilot customer lexicon reviewed by operations and published for its tenant                                                        |
| G3       | 24 May 2027       | Scale test passed; second customer onboarded from the playbook with no change to the core; second target live; runbooks drilled                                                                                            |

**HR 360 MVP1 track.** A second track runs in parallel: the 12-week HR 360 statement of work, from Monday 2 November 2026 to Friday 22 January 2027, which puts a governed SKL under the HR 360 agent starting with Employee Benefits and Retirement Sponsorship. Its gates are renamed M1 to M4 here so that they do not collide with G0 to G3. Week 9 ends on 1 January 2027, inside the pause above, so either the pause excludes MVP1 or M3 moves (D21). The relationship between the two pilots is D22.

| **Gate**                          | **Week** | **Date**    | **Passes when**                                                                                                               |
|-----------------------|----------|----------|-----------------------------------------------------------------------------|
| M1 Baseline (SOW G1)              | 2        | 13 Nov 2026 | Deliverables 1 to 3 approved; targets confirmed against the baseline                                                          |
| M2 Keel released (SOW G2)         | 6        | 11 Dec 2026 | Keel released through the pipeline; DT-02 at 80% or higher, DT-03, DT-05 and DT-08 at 100%                                    |
| M3 Services live in test (SOW G3) | 9        | 1 Jan 2027  | HR 360 answers gold-set questions end to end through the SKL; RT-01 at 100% in test; measures reporting                       |
| M4 Proof of capability (SOW G4)   | 12       | 22 Jan 2027 | Five scripted scenarios pass live; the after report shows the targets met or explains each gap; MVP2 recommendation delivered |

### 13.3 Decision register

Change the status with the dropdown and record the version in which it changed.

| **ID** | **Decision**                                                                                    | **Status** | **Note**                                                                                                                                              |
|----------|----------------------------------------------------------------|-------------------|----------------------------|
| D1     | Primitives need BFO lineage, minimal, top-level domains only                                    | Decided    | Reflected in invariants                                                                                                                               |
| D2     | Labels and tenant concepts live in separate graphs, never in core or domain ontologies          | Decided    | Refined by the lexicon layer                                                                                                                          |
| D3     | MTBH is defined by the AI Circuit Breaker v3.0 metrics registry                                 | Decided    |                                                                                                                                                       |
| D4     | Nested-domain primitive minting: do area containers count as top level?                         | Open       |                                                                                                                                                       |
| D5     | Persona search ranking wording must match graph-scoped resolution                               | Open       | Sections 16.17 and 16.18 specify both; propose closing on adoption                                                                                      |
| D6     | Simulation sequencing against the roadmap, and which simulation is built first                  | Open       | Label promotion, core release, Visier projection or capacity planning                                                                                 |
| D7     | Council approver role, and who approves a customer term that maps to nothing in the core        | Open       | Listed open in one section, defined in the roles table                                                                                                |
| D8     | Monitoring pattern: dashboards read telemetry only, but the guide reads model files             | Open       |                                                                                                                                                       |
| D9     | Adopt the lexicon-layer pattern (scoped lexicons, extension vocabularies, derived index)        | Proposed   | Decision requested                                                                                                                                    |
| D10    | Adopt the five-function service model as baseline for every customer                            | Proposed   | Decision requested                                                                                                                                    |
| D11    | Run benchmark spike W2-02 before build, thresholds set first in W1-04                           | Proposed   | Decision requested                                                                                                                                    |
| D12    | Tenant ID format (t plus 8 hex) and name length limit (40 proposed)                             | Open       |                                                                                                                                                       |
| D13    | Persona-specific labels: stay on terms when true for every tenant, move to a lexicon otherwise? | Open       | The HR 360 vocabularies hold persona labels (401k match, QLE) and measure their coverage (DT-11); keep open until the council decides where they live |
| D14    | May an ontology exist at the enterprise tier?                                                   | Open       |                                                                                                                                                       |
| D15    | One catalog graph, or one per repository?                                                       | Open       |                                                                                                                                                       |
| D16    | URI path pattern for lexicon and mapping assets                                                 | Open       |                                                                                                                                                       |

**Added in versions 6.0 and 6.1.** D17 to D30 were added in version 6.0 (drafted as 5.1); D31 in 6.1.

| **ID** | **Decision**                                                                                                                                                                         | **Status** | **Note**                                                               |
|--------|------------------------------------------------------------------|----------------|------------------------------|
| D17    | Confirm the gateway interface: the AI circuit breaker validates agent inferences and conversational answers; the Context Engine supplies stage 0 context for conversational requests | Open       | Owner's RDSG description; settled by D33 when D33 is decided (7.0) |
| D18    | Adopt the Contextual Relevancy family as the Context Engine, not a new baseline service                                                                                              | Proposed   | Decision requested                                                     |
| D19    | One consumer persona registry in core:persona with a crosswalk from Compass BPA, BPC, BSA and the PEO service-map personas                                                           | Open       | Owner: Personas and Jobs                                               |
| D20    | Asset types: six, adding glossary; council classifies the change (alignment or Major)                                                                                                | Proposed   | Guide GN-2. The owner proposes Major, hence 6.0                        |
| D21    | Calendar alignment: rename SOW gates M1 to M4; cover for SOW Week 9 inside the 21 Dec to 3 Jan pause                                                                                 | Open       | Section 16.24                                                          |
| D22    | Relationship between the HR 360 MVP1 track and the v5.0 services pilot                                                                                                               | Open       | Two tracks, shared services                                            |
| D23    | Gold set: one set or two; add content and analytics strata                                                                                                                           | Open       | Addendum C                                                             |
| D24    | One name and function for the answer check: audit-answer, grounding-agent, RAG grounding                                                                                             | Open       | Addendum A; in 7.0 grounding-agent is the G-A3 checker, and one name for drafting is still needed |
| D25    | Author and publish rule PC-1 for protected characteristics in analytics in the SSOT                                                                                                  | Open       | Compliance steward; Section 16.19                                       |
| D26    | Author and publish rule SG-1 for small-group suppression: threshold and scope                                                                                                        | Open       | Evidence: CQ-154                                                       |
| D27    | Vee pattern: B now, C as target, A only if Vee supports it                                                                                                                           | Open       | Needs Visier input; refined by D47 (7.0) |
| D28    | Analytics binding: report, field and metric implementation records in the mapping graph; allowed edge pair under invariant 4                                                         | Proposed   | Section 16.20                                                           |
| D29    | Clarification policy: tolerance values, maximum clarifications and options offered; calibrate in shadow mode                                                                         | Open       | Sections 16.8 and 16.10; budgets per gate in D35 |
| D30    | Consumer-facing text and the responsible actor for COMPLY, FREEZE and HALT                                                                                                           | Open       | Section 16.19; widened in 7.0 to the six verdicts of 16.3 |
| D31    | Adopt the Model M lineage and attribution of Addendum F in place of "Wymore defines", in this document and every submission                                                          | Proposed   | Added in 6.1; awaits confirmation of the F.7 open items with Paul Wach |

**Update to W6-01.** Whether Visier can hold a tenant-specific name becomes a capability check. Tenant terms are authored as customer-tier extensions (section 9.3).

**Added in version 7.0.** Decisions D32 to D47 come from section 16.

| **ID** | **Decision** | **Status** | **Note** |
|--------|----------------------------------------------------------------|---------------|---------------------------------|
| D32 | Version 7.0: section 16 rebuilt on the SUDA holon (service contract model change) | Proposed | Council classifies the change |
| D33 | Adopt the SUDA holon contract, envelope and six-verdict set for CI and DI | Proposed | Settles D17; extends D30 |
| D34 | The validation matrix is the circuit breaker runtime, a separate service, with SSOT tolerances by reference | Proposed | Settles D24 in part: grounding-agent is G-A3's checker |
| D35 | Budget defaults per gate and level (16.10) | Open | Calibrate in shadow mode with D29 |
| D36 | Aggregation function for R\_obs | Open | With Paul Wach; report components until then |
| D37 | Consequence classes K0 to K4 and the decision-rights matrix entries for MVP2 | Open | Owner: decisions pillar lead |
| D38 | Tolerance jitter only on agentic case-level holons; never on HALTs, entitlement or person-facing channels | Proposed | Reconciles breaker Subsystem 7 with repeat equivalence |
| D39 | Session memory retention period and scope | Open | Privacy (TOM) |
| D40 | Who owns decision-context (Cynefin) classification rules | Open | Decisions pillar or Personas and Jobs |
| D41 | Session, decision and stream holons run on the semantic architecture fabric; consumers call the invocation services; section 17.3, 17.4 and 17.6 amended (16.13) | Proposed | Under D46 the governed path runs from the fabric into Snowflake; outbound access is needed only for exploratory Cortex agents that invoke decisions |
| D42 | Trigger rules are SSOT items; only registered event sources may start a holon (16.14) | Proposed | Owner: decisions pillar with platform operations |
| D43 | Learning policy: exclude negative candidates at once, include positive candidates only on sign-off (16.15) | Proposed | Trustee and AI pillar |
| D44 | Rename Subsystem 5's measure to Mean Time Between Hallucinations; split Rs into Rp, Rd and Re; add the three-part sign-off rule | Proposed | Confirm with Paul Wach; amends the breaker specification |
| D45 | Seeded checks and load caps for reviewers, approvers and trustees | Open | TOM operating roles |
| D46 | Cortex becomes the execution layer under the fabric: compiled metric SQL on semantic views, Cortex Search for retrieval, Cortex Analyst for exploration only, AI SQL functions at design time; Cortex Agents kept for exploratory self-service; adopted in phases by measurement (SU-10 to SU-13) | Proposed | Architecture decision for IT; amends the 6.2 owner statement on Compass (16.1, 17.4); target state only from 7.1, reached by D49 |
| D47 | Pattern C′ for Vee: governed metrics through Visier's data query tools; Ask Vee for exploratory and driver questions only | Proposed | Refines D27 |
| D48 | This document is the master; the Walkthrough (guided overview) and the Explorer (engineering reference) are built from it; this document, its PDF edition and the Explorer sit in the KE Workbench Reference group; the document is renamed Semantic Architecture from 7.1 | Proposed | Owner statement of 6 Dec 2026 (7.1); council to confirm; section 14.3, Addendum G |
| D49 | Phased adoption of D46, proposed to IT: governed metrics move first; the native and fabric paths run side by side on the same questions and are measured on latency, first-pass yield, cost per resolved conversation and gold-set agreement; at each gate (F1 to F4) IT decides per question type whether it moves; a moved type can be moved back by configuration; exploratory analysis stays on Cortex Agents | Proposed | Owner statement of 6 Dec 2026 (7.1); IT decides at each gate; section 16.25 |

**Added in version 7.2.** Decisions D50 to D54 come from section 18 and the Semantic Architecture Ecosystem.

| **ID** | **Decision** | **Status** | **Note** |
|--------|----------------------------------------------------------------|---------------|---------------------------------|
| D50 | This document hosts the SAE meta-model and governance graph (section 18); the SAE document states the cross-architecture rules; changes to section 18 and the meta-model go through Governance's authority matrix | Proposed | SAE E2; council to confirm |
| D51 | Meaning in the SKL, logic in the SSOT: for policies and measures the SKL owns concept, definition and labels, and the SSOT owns the items that decide or compute (10.5, 17) | Proposed | SAE E1; resolves the SSOT Catalog section 1a statement that measure templates are held in the SKL |
| D52 | The governance graph lives in its own repository, sae-governance, with the graph classes of 6.4; the meta-model is a core ontology and the authority map and pillar schemes are core taxonomies | Proposed | Section 18.3; keeps invariant 7 and naming rule 2 |
| D53 | The impact walk extends the Release service's impact analysis and the 9.4 simulation impact view to all five SAE members | Proposed | SAE E12; section 18.7 |
| D54 | Policy lineage is traced at clause level; crosswalks default to skos:closeMatch, and skos:exactMatch needs domain SME and semantic architect sign-off | Proposed | SAE E10 and E11; section 18.5 |
| D55 | Title is a core class, core:title (BFO generically dependent continuant), linked to core:party by core:hasTitle and core:titleOf as role is by core:hasRole and core:roleOf; a title instance is shared, a role instance is owned by one bearer | Proposed | CHG-004; Ontology Core 0.2.0; section 6.6 |
| D56 | Customer 360 instance data lives in the repository instances-customer-360, record graphs under a graph prefix per class, with instance IRIs under the Instance Identifier rule and no personal data in IRIs | Proposed | Semantic Governance 2.5 IG-01 to IG-08; section 8.6 |
| D57 | A VOC interview is a document described in its own instance graph; its content is always mapped to the appreciative inquiry template, and its IRI is the key for every instance derived from it | Proposed | Appreciative Inquiry ontology 0.4.0; section 9.5 |
| D58 | One persona instance per VOC interview; the Persona Registry assembles it by linking parts in the instance graphs by IRI and records each run; persona categories are deferred | Proposed | Persona registry ontology 0.2.0; section 8.6 |
| D59 | Whether a persona is an internal or external customer is a role (customer role taxonomy 0.2.0) borne by the represented party, not a literal on the persona | Proposed | Role taxonomy 0.2.0 |
| D60 | The Persona registry ontology is renamed ontology-domain-persona-registry 0.2.0 under the Graph Naming Standard; the Appreciative Inquiry ontology keeps its IRI until GN-D8 and its own renaming are decided | Proposed | Semantic Governance 2.5, open items |
| D61 | Instance data has one repository per instance scope (instances-customer-360, instances-requirements; later events and scenarios); the persona profile is its own class graph; the REG repository keeps only the REG ontology and governance, verification, change and baseline records, and level records keep their REG IRIs | Proposed | Semantic Governance 2.5 IG-01 to IG-03; REA 2.1 section 12.11; section 8.6 |


### 13.4 Risks and mitigations

| **Risk**                                                                             | **Mitigation**                                                                                                                  |
|---------------------------------------------|---------------------------------------------------------------------------|
| Lexicon layer adds a run-time lookup the core did not need                           | Derived index; P95 threshold set before the spike; spike and scale test                                                         |
| Extraction floods reviewers with low-value candidates                                | Confidence floors, de-duplication, gold set, triage precision target, bulk actions                                              |
| Reviewers approve a label at the wrong scope                                         | Narrowest scope default; conflict panel; steward escalation; promotion only through the council                                 |
| Extension concepts drift from the core                                               | Re-check match relations on every core release; drift report                                                                    |
| Customer documents hold personal or confidential content                             | Written permission; fail-closed screening; retention rule; red-team test                                                        |
| Visier cannot hold tenant-specific names, or its Dimensions API (Alpha) is not ready | Ask early (W6-01); publish preferred label; file-based or Direct Data Intake fallback; labels stay in the SKL                   |
| Volumes unknown, so the spike is unrepresentative                                    | Record synthetic parameters; repeat at scale test and final gate with real counts                                               |
| Labels go stale                                                                      | Effective dates, deprecation, periodic review of unused labels                                                                  |
| Service-layer authorization flaw exposes one tenant to another                       | Parameterized queries only, separate read and write accounts, isolation tests in the pipeline, store graph controls as backstop |
| Store admin or workbench access bypasses the services                                | Private network, workbench closed, time-bound logged break-glass, encrypted backups                                             |
| Persona and job rules too coarse or tangled to maintain                              | Author as governed rules with test cases; review with Personas & Jobs; pilot on reviewer and steward personas                   |

**Added in version 6.0 (drafted as 5.1)**

| **Risk**                                                                      | **Mitigation**                                                                                     |
|-------------------------------------------------------------|-----------------------------------------------------------|
| Two gateway models are read as competing                                      | Interface in Section 16.19; confirm in D17                                                          |
| Chained services push latency past the 8-second answer target                 | Derived index, compiled policy cache, parallel retrieval, budgeted context; measure in shadow mode |
| Clarifying questions frustrate users                                          | Persona-weighted tolerance; limit clarifications; calibrate in shadow mode (D29)                   |
| SOW Week 9 falls inside the pause                                             | Agree cover or move M3 (D21)                                                                       |
| Protected-characteristic questions are answered without a rule                | Fail closed until PC-1 is published (D25)                                                          |
| Vee cannot accept external context or expose its reply                        | Pattern B first; validate what can be validated; confirm with Visier (D27)                         |
| Metric drift between the SKL definition and Visier implementation             | Parity tests on every release; the definition wins; report untranslatable parts                    |
| Persona models diverge across Compass, the PEO map and HR 360                 | One registry and a crosswalk (D19)                                                                 |
| Nexus, Premier and Sales Coach content is not yet described as Digital Assets | Profile-asset and steward review before the content lane goes live (D28)                           |

**Added in version 7.0**

| **Risk** | **Mitigation** |
|-------------------------------------------------|-----------------------------------------------------------------------|
| The fabric becomes the critical path for every governed question | High availability and autoscaling; budgets per holon; a degraded answer (search results) when the fabric or a worker is unavailable; native exploratory paths stay up |
| Queries run under a broad service identity and bypass row-access and masking policies | Persona role on every query (SU-13, hard gate); queries audited from Snowflake query history |
| Interactive warehouse latency or queueing pushes answers past RT-14 | Dedicated interactive warehouse with multi-cluster scaling; result cache; dynamic tables for hot metrics; latency per worker measured (SU-10) |
| Two orchestrators rewrite each other's answers | The governed path bypasses the Cortex Agents orchestrator; consumer text is evidence and passes the breaker (16.13) |
| A trigger storm (a large release or a bulk load) floods the fabric | Batching per domain, rate limit per trigger rule, trigger breaker, triage (16.14) |
| Reviewers approve by habit as volume grows | Load caps, seeded checks, K_trust calibration, Subsystem 6 remediation (16.15) |
| Red-team cycles too small to certify a hard-gate class | Probe counts sized from the Wilson upper bound before certification |
| IT and analytics teams read D46 as removing a platform they chose | One question type at a time, starting with governed metrics; side-by-side evidence; Cortex Agents kept for everything not yet moved and for exploration; IT holds every gate decision (16.25, D49) |

**Added in version 7.2**

| **Risk** | **Mitigation** |
|-------------------------------------------------|-----------------------------------------------------------------------|
| The semantic team is seen as grading its own rules | Changes to section 18 and the meta-model go through Governance's authority matrix (D50); the meta-checks run against this document too |
| The governance graph becomes a second store of member content | It holds headers, edges, impact sets and check results only; member content stays in each member's store (18.3) |

### 13.5 Open questions

-   Which customer is the pilot, and which CMS and feed formats does it use?
-   Which graph store, review-application host and CI platform will the baseline use?
-   How many customers and labels per customer should the spike and scale test assume?
-   Who staffs operations review, and how many hours a week?
-   Which languages beyond English appear in the pilot sources?
-   What are the pass thresholds for core load, reasoning time and lookup time?
-   Which identity provider and policy engine make access decisions, and where are persona and job assignments held?
-   Who owns the persona and job catalog, and how are changes released?
-   What is the break-glass procedure for store admin access, and who approves it?
-   Which telemetry platform holds service events and audit records, and for how long?
-   Can Vee act as an MCP client (pattern A), and what are Visier's API rate limits for the data query tools (pattern C′)?
-   Can the HR 360 agent pass the authenticated role and call search-gateway and assemble-answer (SOW assumption, confirm in Week 1)?
-   What are the five dimensions of Dr, and what are the tolerance values by persona and consequence?
-   How many clarifying turns and options should the engine allow?
-   What do COMPLY, FREEZE and HALT look like to a user, and who acts on each?
-   Which Nexus, Premier and Sales Coach assets come first, and who profiles and classifies them?
-   Is the HSGA gold set the HR 360 set, and who owns the analytics and content strata?
-   Who owns the persona and job catalog (v5.0 open question) and where do persona assignments live?
-   Who authors PC-1 and SG-1, and which regime roles, if any, qualify for protected-characteristic analytics?
-   How does the SOW pause cover work with the 21 December to 3 January pause?
-   Can the fabric run queries under each persona's Snowflake role within RT-14 (D46)?
-   Which event sources are registered first: life events, rule changes or metric control-limit breaches?
-   What calibration interval makes a score admissible at a gate, and who signs it off?
-   How many probes per hard-gate class does a red-team cycle need for the escape-rate upper bound to clear its tolerance?
-   What is the aggregation function for R_obs (D36)?
-   Who holds the owner role for the SAE meta-model and governance graph, and who disposes impact sets (SAE E13)?

## 14. Maintenance guide

Every change follows the same five steps, and its size decides the version number. This process is proposed; adjust it when the council sets its own.

### 14.1 Change classes

| **Class** | **Examples**                                                                                                    | **Version effect**                         |
|----------------------|-----------------------------------------------------------------------|----------------------------|
| Major     | Change an invariant; add or remove an asset type or tier; change a MUST rule; change the service contract model | New MAJOR, status resets to Draft          |
| Minor     | Add a service, persona, measure or section; settle an open decision without breaking an invariant               | New MINOR                                  |
| Revision  | Wording, corrections, new examples                                                                              | Note in the version history, no new number |

### 14.2 Amendment steps

1.  Describe the change and its class in a comment on the section it touches.
2.  Edit the section. Keep numbering stable; add new subsections at the end of a section.
3.  Add a row at the top of the version history: version, date, class, what changed, sources. Do not alter older rows.
4.  Update the decision register: new decisions as Proposed or Open, settled ones as Decided with the version in the Note column.
5.  Move the status in Document control to In review. Only the council sets Approved.

### 14.3 Keep in step

-   **Master first.** This document is the master. The Semantic Architecture Walkthrough and the Semantic Architecture page of the KE Workbench are built from it: every fact, decision number, verdict and figure on them comes from here, each page shows the version and date it was built from, and each section cites the section it comes from. A change reaches this document first and the pages are rebuilt, not edited by hand. Content a page needs that this document lacks is added here first. The Walkthrough is the guided overview and the Explorer the interactive engineering reference; neither repeats the other's job.
-   **Semantic Architecture Ecosystem.** The SAE document states the cross-architecture rules (authority map, header, edges, meta-lifecycle, change flow, meta-checks); section 18 states how this document implements them. A change to one of those rules reaches the SAE first and section 18 follows in the next version; a change to section 18 that would alter an SAE rule is proposed in the SAE.
-   The graph naming standard and the Semantic Asset Metadata Standard, when a naming rule or asset type changes.
-   The Semantic Services Baseline plan, when a gate date or service contract changes.
-   The crosswalks in addendum D, when the Semantic Governance Guide, the SKL as SSOT proposal or the HR 360 statement of work changes.
-   The Conversational AI Roadmap and Storyboard pages, whose function points, lifecycle and trust measures map to the SUDA phases in 16.16.
-   The AI Circuit Breaker Design Specification, which D44 amends: the Subsystem 5 measure name, and Rs split into three.

### 14.4 Conventions

-   Example names, tenant IDs and customer terms are illustrative; label them so.
-   A published asset name never changes; document a rename as a new asset and a retirement.
-   Record facts from source documents with the source in the version history. Mark anything inferred as proposed.
-   Use the document history to compare or restore earlier text instead of retyping it.

## 15. Sources and related documents

Version 7.2 adds three source documents, used for section 18: the Semantic Architecture Ecosystem v1.1, the Requirements Engineering Architecture v1.0 and the SSOT Catalog. Version 7.1 adds no source documents; Addendum G ports the system views of the Semantic Architecture Explorer. Version 7.0 draws on these thirteen documents: the four used by version 5.0, the three added in 6.0, TB-07b rev 2, added in 6.1, the SKL Downstream Integration paper, added in 6.2, and the four added in 7.0. Section 17 also cites public Snowflake and dbt documentation as the paper does; product facts there can change, and some agent capabilities and OSI import are preview features.

| **Document**                                                                                                 | **Date**         | **Used for**                                                                                                                 |
|---------------------------------------------|---------------|-------------------------------------------------------------|
| Holonic Semantic Governance Architecture, v4.2, Reference Topology and Governance Diagram Edition            | not recorded     | Holonic theory, seven-layer holarchy, gateway, compiled governance, agents, measurement, lifecycle fit, standards foundation |
| Architecture Proposal: Alternate Labels and Customer Terminology                                             | 31 Oct 2026      | Lexicon layer, services, tenancy, personas, access, operations extensions, pilot gates, risks                                |
| Graph Naming Standard: Insert for Semantic Governance Standards                                              | 1 Nov 2026       | Asset types and tiers, names, graph classes, repository and tenant IDs, rules, amendments                                    |
| Untangling Scattered Business Logic: an SSOT Architecture                                                    | not recorded     | Logic classification, governance pipeline, generated executables, Decision API, migration                                    |
| Semantic Governance Standards Guide, v2.4 Draft                                                              | 6 Nov 2026       | Contextual relevancy, AI circuit breaker, consumer personas, guardrails, naming, HR 360 statement of work                    |
| Statement of Work: 12-Week Build of Semantic Services to Support the HR 360 Agent Rollout (Guide Appendix D) | 1 Nov 2026       | Consumer personas, SSOT items, services, measures, scenarios, gates                                                          |
| DRAFT Proposal: SKL as Single Source of Truth, Publishing into Visier                                        | 29 Oct 2026      | SSOT scope, publishing into Visier, metric definitions, tenant terms                                                         |
| TB-07b, Wymore / Control Theory, rev 2: corrected lineage, Model M                                           | Nov 2026 (draft) | Model M lineage and attribution, section 5.4, Addendum F                                                                     |
| SKL Downstream Integration: Snowflake, Cortex and LangSmith                                                  | 16 Nov 2026      | Section 17: consumers, three paths, services catalog, metric binding, release train, persona projection, vendor independence |
| Conversational & Decision Intelligence Solution Architecture | 6 Dec 2026 (draft) | Section 16: the SUDA micro-loop, validation matrix, typed domain slices and delta re-entry, reviewed and corrected in 16.12 |
| AI Circuit Breaker: Design Specification, Subsystems 1 to 7 | not recorded | Recursive learning, the human trustee, cognitive immunity, randomized tolerances and red-team measures (16.6, 16.15) |
| SUDO Agility Blueprint | not recorded | Decision contexts (Cynefin), micro-agent and micro-service pairing, Observe as the outcome loop (16.7, 16.9) |
| Conversational AI Roadmap and Storyboard | not recorded | The ten function points, chain trust and the thirty measures (16.11, 16.16) |
| [Semantic Architecture Ecosystem (SAE), v1.1](https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2) | 12 Dec 2026 (draft) | Section 18: authority map, header, edges, meta-lifecycle, change flow, meta-checks; decisions E1, E2 and E10 to E13 |
| Requirements Engineering Architecture, v1.0 | 11 Dec 2026 (draft) | Section 18: realizes edges and the REG as an SAE member |
| SSOT Catalog: Rules, Constraints, Logic and Calculations | 3 Dec 2026 | Sections 10.5 and 18.5: item types, pillars, measures and templates |

The lexicon proposal in turn cites the SKL proposal "SKL as Single Source of Truth, Publishing into Visier" (29 October 2026) and the PLM Lifecycle Dashboard for the SKL Semantic Services Baseline. Standards named: SKOS-XL, PROV-O, SHACL, R2RML (W3C), BFO (ISO/IEC 21838).

The "Key Pitfalls" table in the SSOT document is empty in the file provided; section 10 uses its problem statement instead.

Section 16.13 also cites public Snowflake and Visier documentation on Cortex Agents, custom tools, MCP connectors and the Visier MCP server. Product facts there can change, and Snowflake's MCP connectors were in limited access when checked.

## 16. Conversational and decision intelligence

Conversational intelligence and decision intelligence are built on one reusable control pattern, the SUDA holon (Sense, Understand, Decide, Act), and written as two profiles of it: conversational intelligence (16.8) and decision intelligence (16.9). The two share one contract, one state envelope, one gate set, one verdict set and one set of measures, and each calls the other: a conversation asks for a decision, and a decision opens a conversation to clarify or to ask for approval. Keeping them in one section keeps that shared core in one place.

Subsections 16.1 to 16.16 are new in 7.0. Subsections 16.17 to 16.24 are the 6.2 subsections 16.6 to 16.13, kept and amended as listed in 16.16. Tables carry the origin tags of 6.2 (v5.0, Guide, SOW, SSOT, Owner, Corpus, Proposed); everything new in 7.0 is Proposed until the council decides it.

### 16.1 Purpose, scope and boundaries

Conversational intelligence and decision intelligence answer a person's question, or act on an event, using only governed meaning, within the asker's entitlements, with every claim cited, every action authorized and every step measured. Both run as instances of one control pattern, the SUDA holon, at whatever level the work needs: a single turn, a session, a decision case or a value stream.

**Conversational intelligence (CI)** conducts the exchange with a person: understanding the prompt, clarifying, retrieving, generating and explaining. **Decision intelligence (DI)** chooses what to do about a state of the world: framing options, simulating them, applying rules and authority, acting or holding the action, and observing the outcome.

In scope

- Every conversation type: a single question and answer, grounded generation from content (summaries, drafts, explanations), generalization from benchmarks, cohorts and models, multi-turn exchanges, and multi-domain questions
- Decisions started by a person's question and decisions started by an event (a record change, a threshold breach, a scheduled review)
- Options, simulation and recommendations within a persona's authority; actions held for a person when they are irreversible or consequential
- Composition: a conversation that calls a decision, and a decision that opens a conversation
- Measurement at every gate and at every level

Out of scope, unchanged from 6.2

- Individual financial, tax or legal advice; plan documents remain the legal source (SOW)
- Vee's internal agent design and model choice
- Consumer agents' own loops: Cortex Agents, Vee and others keep their text to SQL, search and tool selection; governed holons run on the semantic architecture fabric (16.13)

Changed from 6.2

- **Transactions.** In 6.2 the agent never transacts. Under this section an action is in scope only as the Act phase of a decision holon, behind the UCA hold, and only for action types listed in the decision-rights matrix (G-X1). MVP1 stays information-only: the matrix lists no action types for it.

* **Compass and Cortex.** In 6.2, Compass is the agentic fabric built on Snowflake Cortex. Under this section Compass is the experience, the semantic architecture fabric hosts the governed holons, and Cortex is the execution layer beneath them: semantic views for governed metrics, Cortex Search for retrieval, Cortex Analyst for exploratory questions only, and Cortex AI SQL functions for extraction at design time (16.13, D46). This is the target state. It is reached one question type at a time, starting with governed metrics; until IT moves a type at a gate, Cortex Agents keep serving it (16.25, D49).

### 16.2 Design principles

The ten principles of 6.2 are kept unchanged; six are added for the SUDA pattern.

| # | Principle | What it means | Origin |
|---------|-------------------------|--------------------------------------------------------------------|------------------|
| P1 | Persona from identity | Persona is set from the authenticated role, never from the prompt. | Guide; SOW |
| P2 | Filter first, tailor second | Entitlement filtering happens before any search or ranking. | Guide |
| P3 | Anchor before answering | Answer only when Dr is within its persona-weighted tolerance and one holon and job fit. | Guide |
| P4 | Every claim grounded or withheld | Each fact cites a governed IRI and a source asset. An exhausted retry budget never releases an ungrounded claim. | SOW; amended |
| P5 | Rules are executed, not recalled | Eligibility, limits and calculations come from the decision-api with the version in force on the question date. | SOW; v5.0 |
| P6 | Degrade, don't guess | No governed anchor or source: return search results, a clarifying question or a hand-off, and record why. | Guide |
| P7 | Information, not advice | Advice-seeking gets information plus a referral; legal interpretation, disputes and hardship route to a person (R-11, R-12). | SOW |
| P8 | Nothing learned without approval | Feedback, harvested terms and session memory enter review before they change meaning. | Guide; SOW |
| P9 | One front door | Callers use the front-door services, never an index, store or graph. | Guide; v5.0 |
| P10 | One definition per metric | The SKL definition wins any disagreement with an implementation. | SSOT |
| P11 | One pattern at every level | A turn, a session, a decision case and a value stream each run as a SUDA holon under one contract. | Proposed |
| P12 | Check every transition | A phase completes only if its gate holds: R in Model M, checked on every Δ, not once at the end. | Proposed; Addendum F |
| P13 | Bound every loop by budget | Retries are limited per gate and by a time and cost budget per holon, so every holon terminates. | Proposed |
| P14 | Route on two axes | Decide routes on how hard the conversation is and on what the decision is (context and consequence), and the stricter axis wins. | Proposed; SUDO |
| P15 | The generator never grades itself | Gates run in the circuit breaker, a separate process with tolerances from the SSOT. | Proposed; Breaker spec |
| P16 | Measure first-pass yield | Each gate records whether it passed before any retry; retries improve the answer and must not hide a weak link. | Proposed |

### 16.3 The SUDA holon contract

A SUDA holon is a self-contained unit of governed reasoning: it takes one stimulus, runs Sense, Understand, Decide and Act in order, checks a gate at each phase boundary, and returns exactly one verdict with a traced output. It is the operational form of Model M: each phase transition is a Δ, each gate is a member of R, and the transition does not complete unless the gate holds (Addendum F.4).

#### Phases

| Phase | Question it answers | Does | Exit gate |
|-----------------|-------------------------------------|----------------------------------------------------------|-------|
| Sense | Who is asking, for which tenant, through what, and are they allowed to ask? | Admits the stimulus (a prompt, an event, a call from a parent holon); fixes identity, tenant, channel and persona; derives entitlement scope; screens the input | G-S |
| Understand | What is meant, and what does it touch? | Resolves terms to SKL concepts, maps them to holons and jobs, computes Dr, assembles governed links between domains, opens domain slices, lists what is ambiguous | G-U |
| Decide | What kind of response or decision is this, and how should it be made? | Classifies the conversation and the decision (16.7); picks the mode, the plan, the oversight level and the budget; pins the rule and parameter versions in force | G-D |
| Act | Is the result grounded, permitted and fit to release? | Retrieves, computes, generalizes, drafts or acts per the plan; checks sources, population fit and grounding; returns the verdict; records the trace | G-A1 to G-A4 |

Observe is not a fifth phase of every holon. It is the Act phase of the outer holon (the value-stream level in 16.4), where delivered outcomes are compared with desired outcomes and fed back as the next stimulus. This keeps SUDO's O where outcomes can actually be measured.

#### Contract fields

Every holon, at any level, is called and answers with the same contract.

| Field | Holds | Rule |
|------------------|----------------------------------------------|-------------------------------------------------------|
| Stimulus | Prompt, event or parent call, with its type and source | Admitted only by Sense; an event carries its producing system and event ID |
| Envelope | The state in 16.5: tenant, identity, persona, job, releases, slices, budget | Tenant and identity are set once at the root and never widened by a child |
| Level | turn, session, case or stream | Fixes which gates and budgets apply (16.4) |
| Plan | Mode, steps, child holons to call, oversight level | Written by Decide; changed only by a new pass through Decide |
| Gates | The predicates checked at each boundary, with tolerance versions | Evaluated by the circuit breaker, never by the generating component |
| Budget | Retries per gate, time in ms, cost, fan-out width, depth | Inherited from the parent and never exceeded by a child |
| Verdict | One of the verdict set below | The most severe verdict of the holon or any child wins |
| Output | Answer, clarifying question, decision record, action receipt or hand-off | Carries citations, rule versions and the trace ID |
| Trace | Gate results, verdict, versions, child trace IDs | Written as events and PROV-O triples by record-answer; the envelope holds references, not copies |

#### Verdict set

One verdict set serves every holon, every gate and both profiles, replacing the five actions of the C&DI draft and extending the breaker's four.

| Verdict | Meaning | Who acts | Final? |
|----------------|-----------------------------------------------------------|------------------------|---------------------|
| PASS | Gate holds; continue, or release at the last gate | No one | Final at G-A4 |
| LOOP | Gate failed and the cause is internal; re-enter the named phase for the named slice | The holon, within budget | No |
| CLARIFY | Gate failed and only the person can resolve it | The person, in the next turn | Ends the turn; the session continues |
| COMPLY | Release only with required changes (disclosure, redaction, citation, wording) | The agent, then re-check; ops reviewer if it fails again | No |
| FREEZE | Hold for a person: tolerance at 1.5 times or more, an irreversible action, a stale rule or an R-12 route | Trustee, approver or specialist | Ends the holon until released |
| HALT | Stop; nothing released, nothing changed; cannot be approved | Domain Governance Team | Final |

Order of severity: HALT, FREEZE, CLARIFY, COMPLY, LOOP, PASS. When budget runs out on a LOOP, the verdict escalates: to CLARIFY if a person can resolve the cause, otherwise to a degraded answer (P6) or FREEZE. It never falls back to PASS.

#### Holon invariants

1. One stimulus, one verdict, one trace.
2. Phases run in order; a LOOP re-enters a named phase and re-runs every gate after it.
3. Entitlement, tenant and persona never widen from parent to child.
4. Budgets never grow from parent to child.
5. A gate is evaluated outside the component whose output it judges (P15).
6. Every governed fact in the output carries an IRI, a source and a version; every action carries an authorization record.
7. A holon terminates: the product of its retry limits and its time budget is finite and declared.

### 16.4 Holon levels and composition

The same contract runs at four levels, and any level can call another as a child: a turn calls a decision when the second routing axis is not None, and a decision opens a conversation when it needs a person to clarify, be notified or approve.

![](media/fig08.png){width="5.833333333333333in" height="3.4106in"}

*Figure 8. SUDA holon levels and how they compose: a conversation calls a decision, and a decision opens a conversation.*

Outcomes from every session and decision flow down to the stream holon, whose Act is the Observe step.

| Level | Stimulus | Typical children | Owns |
|-----------------------|-------------------------|----------------------------------|--------------------------------------|
| Turn | One prompt | Child turns (one per slice); a decision holon | One verdict and one traced answer |
| Session | Each turn of an exchange | Turn holons | The open job, outcome progress, carried concepts, G-Session |
| Case (decision) | A request from a turn, or an event or schedule | Simulation runs; a conversation holon to clarify, notify or approve | Options, the selected option, the hold or the action receipt |
| Stream | Outcomes of sessions and cases over a period | Case holons it opens to correct a gap | Value gap, recalibration, RDSG requests |

#### Composition rules

1. **Narrow, never widen.** A child inherits the parent's tenant, identity, persona and entitlement, and may only narrow them. A decision holon started by an event runs under its own service persona, never a person's.
2. **Split the budget.** A child receives a share of the parent's time and cost budget; children in a fan-out share it in parallel.
3. **Most severe verdict wins.** The parent's verdict is at least as severe as any child's. A child FREEZE on one slice holds the parent's answer, or the parent answers the other slices and states plainly that one part is held.
4. **Trace by reference.** The parent's trace names each child's trace ID; one SPARQL query walks the whole tree.
5. **No cycles.** A holon cannot call a holon of the same level and the same stimulus, and depth is capped per root (16.10).

### 16.5 State envelope

Every holon carries one typed envelope that replaces both the 6.2 context package (Addendum A.2) and the C&DI `ConversationState`. It holds references and versions, not copies of content, so it stays small at scale and every answer can be reproduced from the releases it names.

| Group | Fields | Rule |
|-------------|------------------------------------------------------|------------------------------------------------------|
| Identity | `trace_id`, `parent_trace_id`, `level`, `tenant_id`, `subject`, `channel` | `tenant_id` is required from the first byte; missing identity or tenant is HALT at G-S |
| Persona and access | `persona` (core:persona IRI), `persona_set`, `job`, `job_step`, `desired_outcome`, `entitlement_scope`, `entitlement_decision_id` | Persona from the authenticated role (P1); scope from the policy decision service, logged, never a permission-string list |
| Releases | `skl_release`, `ssot_release`, `lexicon_releases`, `model_id`, `tolerance_set_version` | Pinned in Sense; a child holon inherits them; a release that changes mid-session applies from the next turn |
| Meaning | `concepts[]` (span, IRI, scope level, match relation, resolution score), `ambiguities[]` (field, reason, candidates with definitions), `dr` | Concept IRIs are SKL IRIs from label resolution, never runtime URNs |
| Domain slices | `slices.<holon-IRI>`: concepts, `sources[]` (Digital Asset IRI, version, as-of date, governed trust class), `rule_results[]` (rule ID, version, result, citation), `claims[]` | Trust class comes from the asset's Digital Asset description, not from the adapter |
| Links between domains | `governed_links[]` (mapping-graph IRI, relation, steward-confirmed confidence), `candidate_links[]` | Only governed links may carry a claim; candidate links are evidence for triage and are queued for a steward |
| Decision | `decision_context` (Cynefin class), `consequence_class`, `reversibility`, `options[]`, `selected_option`, `authorization_record` | DI profile only; empty for a pure information answer |
| Plan and budget | `mode`, `plan[]`, `retries_left{gate: n}`, `time_budget_ms`, `cost_budget`, `fanout_max`, `depth_max` | Written in Decide; budgets only shrink |
| Gate results | `gate_results[]`: gate, first\_pass, passed, score, tolerance reference, reason code, verdict, affected slices | The tolerance value is stored by reference to the governance graph and is never visible to the generating agent (16.6) |
| Output | `verdict`, `answer_ref`, `citations[]`, `conflicts[]`, `caveats[]` | `caveats[]` never stands in for grounding (P4) |
| Session (session level only) | `turn_refs[]`, `open_job`, `outcome_progress`, `carried_concepts[]`, `memory_refs[]` | Carried concepts are re-checked against entitlement and current releases each turn; memory is tenant-scoped, retention-ruled and never learned from without approval (P8) |

Concept identifiers follow section 6: an IRI derived from the asset URI. A domain is a property of the concept's holon, not part of its identifier, so a concept that is promoted or used by several domains keeps its IRI.

### 16.6 Gates and the validation matrix

The validation matrix is the runtime of the AI circuit breaker, not a second gate beside it: one mechanism checks every phase boundary, at every level, for both profiles. It runs as a separate service from the components that generate answers or plans (P15), and it reads its tolerances from the SSOT.

#### Gate set

| Gate | Boundary | Checks | Fails to | Breaker measure |
|------------|------------|----------------------------------------|----------------------------------------|----------------|
| G-S | Sense to Understand | Identity and tenant present; persona resolved; entitlement decision logged; input screened (injection, personal data); stimulus type admitted at this level | HALT (no identity, tenant or entitlement); CLARIFY (unparseable input) | Feeds Sa |
| G-U | Understand to Decide | Every material term anchored to an SKL IRI; Dr within its persona-weighted tolerance; one holon and job fit; required slices open; every link between domains is governed; no blocking ambiguity | LOOP (re-resolve with wider scope, once); CLARIFY (candidates named); degraded answer when nothing anchors (P6) | Dr, Cr |
| G-D | Decide to Act | Plan feasible within budget; tools and child holons entitled for this persona; mode allowed by the routing table (16.7); rule and parameter versions in force on the question date; R-11 and R-12 applied; reversibility known for any action | LOOP (fallback plan); FREEZE (R-12, stale rule, irreversible action); HALT (no published rule where one is required, e.g. PC-1) | Feeds Db |
| G-A1 Source | Inside Act, after retrieval | Every source entitled, inside its freshness window, of an admissible trust class; SQL generated by a model (Cortex Analyst) is a lower trust class than compiled metric SQL and is checked against its semantic view and the persona's entitlement before it can carry a claim; conflicts settled by R-14 precedence | LOOP on the failing slice only; conflicts with no precedence rule surfaced in `conflicts[]` and logged as a defect | RT-01, RT-08 |
| G-A2 Generalize | Inside Act, before drafting, when a benchmark, cohort or model is used | Case inside the valid population or flagged; cohort size meets SG-1; adverse impact ratio and population stability within tolerance | LOOP (drop the generalization, answer from the case's own records); COMPLY (add the population caveat); HALT (SG-1 or PC-1 breached) | AIR, PSI, p\_pop |
| G-A3 Grounding | Inside Act, after drafting | Mode-specific (below): claims entailed by cited evidence; directive and disclosure compliance; no contradiction across slices | LOOP (re-synthesize, pruning unsupported claims); COMPLY; HALT on a guardrail breach | RT-02, RT-03, Ds |
| G-A4 Release | End of Act | Verdict computed from all gate results and child verdicts; consequence-weighted tolerances; authorization record present for any action | PASS, COMPLY, FREEZE or HALT | MTBH, trips |
| G-Session | Each turn, session level | Job and outcome still the ones entitled; no drift outside the entitled scope across turns; no multi-turn injection pattern; clarification count within limit | CLARIFY (restate the job); FREEZE (hand to a person); HALT (pattern breach) | Clarification rate |
| G-Observe | Stream level | Delivered outcome measured against the desired outcome; value gap recorded | Opens an RDSG feature request or a change request | Value-Drift |

#### Grounding by mode

G-A3 checks what a mode can be held to. A summary of a plan document is held to faithfulness, not to a fact count.

| Mode | Grounding test |
|-----------------------------------|-------------------------------------------------------------------------------------|
| Answer (facts) | Every claim entailed by a cited IRI or source span; numbers equal decision-api or metric results with their versions |
| Generation from content | Every statement entailed by the cited passages; no fact added that the passages do not state; directive tone, disclosures and advice limits met |
| Generalization | The answer names the population and cohort it rests on; the case is shown to be inside it |
| Decision options | Each option carries its rule basis, its simulated outcome with assumptions, and its reversibility |
| Action | The action, its parameters and its target equal the selected option; authorization record present |

#### Tolerances

- **Source.** Tolerances are SSOT parameters with an effective period and version, weighted by persona (Guide) and by consequence (6.2, 16.8). The C&DI draft's fixed values (0.75 to 0.85) become starting values for calibration in shadow mode (D29).
- **Calibration.** A score is admissible at a gate only if it is calibrated against the gold set: its stated confidence must match its observed accuracy within the interval set in the measure record. A model's self-reported confidence is not admissible until it is.
- **Hiding.** The active tolerance is stored in the governance graph and referenced from the trace. It is never passed to the generating agent or written where the agent can read it (Breaker Subsystem 7).
- **Randomized tolerances.** Dynamic jitter applies only to agentic holons at the case level and only to the scored gates (Dr, Ds, Db). It never applies to SHACL or deontic HALTs, to entitlement, or to answers on a person-facing channel, where repeat equivalence (≥ 98%) and auditability come first. Every jittered value is recorded so a verdict can be explained later.
- **Coupling.** When the cognitive-immunity measures degrade (Sd rising, Dop falling), the tolerance set tightens as the breaker specification sets out, and the tightened set takes a new version.

### 16.7 Decide: two-axis routing

Decide routes every holon on two independent axes, and the stricter axis sets the oversight. A question can be easy to understand and still carry high consequence: "Should I move my 401(k) into the Roth option?" is a single-domain prompt and an advice-seeking decision (R-11).

#### Axis 1: conversational complexity

| Class | Signal from Understand | Mode |
|-----------------------------|----------------------------------------|---------------------------------------------------|
| C1 Direct | One intent, one holon, anchored, Dr within tolerance | Fast path: one Act pass, no child holons |
| C2 Underspecified | Blocking ambiguity, or Dr above tolerance | Clarify: one targeted question naming the candidates |
| C3 Multi-domain | Two or more holons with governed links | Fan-out: one child holon per slice, run in parallel, then coalesce |
| C4 Generative | The output is new text from governed content (draft, summary, explanation) | Generate: grounding by faithfulness (16.6) |
| C5 Generalizing | The answer rests on a benchmark, cohort or model | Generalize: G-A2 required before drafting |
| C6 Session-bound | The turn depends on earlier turns or an open job | Session: run under the session holon, carried concepts re-checked |
| C7 Exploratory analytics | An analytics question with no governed metric behind it | Explore: Cortex Analyst as a worker; its SQL and result are evidence, checked at G-A1; verdict ceiling COMPLY with a caveat that the figure is not a governed metric |

Classes combine: a C3 question can also be C5.

#### Axis 2: decision context and consequence

The decision context follows the Cynefin framing used in the SUDO blueprint. The consequence class comes from the decision-rights matrix (G-X1).

| Context | What holds | Loop | Agent type | Oversight |
|-------------------|----------------------------|-------------------|------------------------|-----------------------------|
| None | Information only; no choice is being made | SUDA once | Answer agent | Breaker only |
| Clear | Cause and effect are self-evident; a rule decides | Sense, categorize, respond | Utility agent calling the decision-api | Autonomous inside SHACL and deontic rules; sampled audit |
| Complicated | A right answer exists but needs analysis or expertise | Sense, analyze, respond | Analysis agent with simulation | Expert review above the consequence threshold |
| Complex | No stable cause and effect; patterns emerge | Probe, sense, respond | Goal-based and learning agents | Person on the loop: agents propose probes, people approve them |
| Chaotic | The situation must be stabilized first | Act, sense, respond | Pre-authorized playbook only | Playbook as approved; a person takes command once stable |
| Disorder | It is not yet clear which context applies | Classify first | Classification agent | CLARIFY, or route to a person until classified |

#### Consequence classes and the verdict ceiling

| Class | Example | Highest verdict without a person |
|----------------------------------------|----------------------------------------------|----------------------------------|
| K0 Inform | Explain a plan provision | PASS |
| K1 Advise | Options for a Roth conversion (R-11 applies) | COMPLY: information plus referral |
| K2 Change, reversible | Draft a change for review | COMPLY |
| K3 Change, irreversible or consequential | Submit an election change; release a payroll change | FREEZE until authorized (UCA hold) |
| K4 Outside authority | Legal interpretation, dispute, hardship (R-12) | FREEZE and route to a person |

#### Routing rule

1. Classify on both axes in Decide; record both in the envelope.
2. Take the mode from axis 1 and the oversight from axis 2.
3. The stricter of the two axes sets the verdict ceiling: a C1 fast path with a K3 action still stops at FREEZE.
4. When axis 2 is not None, Act calls a decision holon (16.9) as a child, and the conversation holon presents its options, receipt or hold.
5. A fast path is allowed only when the classes are C1 and None or Clear with K0.

### 16.8 Conversational intelligence profile

The CI profile runs the SUDA holon at the turn and session levels. The twelve lifecycle steps of 6.2 stay as the step contract: each step now belongs to one phase and closes at one gate, so a failure is traced to a step and a gate rather than found only at the end.

#### Lifecycle steps by phase

| Phase | Step | Service | Gate |
|-------------------|----------------------------------------|---------------------------------------------|-----------------|
| Sense | 1 Receive prompt, identity and tenant; fail closed | Front door (search-gateway); policy decision | G-S |
| Sense | 2 Set persona; derive entitlement scope | resolve-persona; policy decision | G-S |
| Understand | 3 Split the prompt; resolve terms through label resolution and the mapping graph | reverse-engineer-prompt; map-to-holons | G-U |
| Understand | 4 Match job, step and outcome; compute Dr; classify intent and flag R-11 and R-12 | map-to-jobs; score-relevancy; classify-intent | G-U |
| Decide | Route on two axes; write the plan and budget; pin rule versions (new step, numbered 4a) | outbound-orchestration-agent, now the Decide planner | G-D |
| Act | 5 Entitled retrieval: filter, search by meaning, resolve to source | search-gateway; assemble-context; Cortex Search as the retrieval worker | G-A1 |
| Act | 6 Compute rules, calculations and metrics with versions | decision-api; governed metrics as compiled SQL on Snowflake semantic views, run under the persona's role | G-A1 |
| Act | 6a Check population fit when a benchmark, cohort or model is used (new step) | generalization check | G-A2 |
| Act | 7 Rank context; send the context package and directive | rank-context; RDSG stage 5 | G-A2 |
| Act | 8 Draft with citations | generate-answer or assemble-answer (one name, D24) | G-A3 |
| Act | 9 Guardrails, then grounding, then Ds, Db and Dr | Circuit breaker; grounding-agent | G-A3 |
| Act | 10 Verdict | Circuit breaker; RDSG stage 6 | G-A4 |
| Act | 11 Record the trace as PROV-O and events | record-answer | G-A4 |
| Observe (session or stream) | 12 User flag enters review; nothing learned without approval | Review service | G-Observe |

![](media/fig09.png){width="5.833333333333333in" height="7.5219in"}

*Figure 9. The twelve lifecycle steps by SUDA phase, the gates between them, and the six verdicts.*

Step 6a closes the gap the roadmap names as the weakest link (Generalize): it gives that link a step and a gate of its own.

Inside Understand, the Context Engine services run as in Figure 10; the loop returns to the start when the user answers a clarifying question.

![](media/rId125.png){width="5.833333333333333in" height="2.8532600612423447in"}

*Figure 10. Context engine internals (Understand phase). The loop returns to the start when the user answers a clarifying question.*

#### Turn holon

- One prompt in, one verdict out. A CLARIFY ends the turn and keeps the partial envelope for the next one.
- Fan-out (C3) calls one child turn holon per domain slice, in parallel, each with a share of the time budget. The parent coalesces their claims, applies R-14, then runs G-A3 over the merged answer.
- A failed slice re-runs alone (delta re-entry); slices that passed are not repeated.

#### Session holon

The session holon owns what lasts across turns. Its Sense admits each turn as a stimulus, its Understand carries the open job and the concepts already anchored, and its Act is the sequence of turn holons.

1. **Re-entitle each turn.** A carried concept or memory item is re-checked against the current persona, entitlement and releases before reuse. A persona that changes mid-session starts a new session holon.
2. **Track the job, not only the turn.** `open_job` and `outcome_progress` record what the person is trying to get done, so a follow-up such as "and for my spouse?" resolves against the job, not only the last turn.
3. **Watch the whole exchange.** G-Session checks the conversation as a whole for drift out of the entitled scope and for multi-turn injection patterns that no single turn shows.
4. **Limit clarifications.** At most two clarifying turns per job by default (D29), then degrade to search results or hand off to a person.
5. **Keep memory governed.** Session memory is tenant-scoped, kept under a retention rule, and never becomes learned meaning without approval (P8).

#### Scenario coverage

| Scenario | Classes | What the profile adds |
|-------------------------------------------|----------------------|-------------------------------------------------------|
| Simple question and answer | C1, None | Fast path, still through G-S, G-A1, G-A3 and G-A4 |
| Grounded generation (draft, summary) | C4 | Faithfulness grounding; directive and disclosure checks |
| Generalization (benchmark, peer comparison) | C5 | Step 6a and G-A2 |
| Multi-turn exchange | C6 | Session holon and G-Session |
| Multi-domain question | C3 | Fan-out, governed links only, R-14 then surfaced conflicts |
| Question that asks for a decision | any, with axis 2 not None | Calls a decision holon (16.9) and presents its options, hold or receipt |

### 16.9 Decision intelligence profile

The DI profile runs the SUDA holon at the case level: one decision about one state of the world, started by a person's question or by an event. It has the same contract, envelope, gates and verdicts as the CI profile; what differs is what each phase produces.

#### Phases in the decision holon

| Phase | Produces | Notes |
|----------------|----------------------------------------------------|----------------------------------------------------|
| Sense | The decision stimulus: a parent conversation's request, or an event with its producing system, event ID and affected records | An event-started holon runs under a service identity with its own persona and entitlement; it never borrows a person's |
| Understand | The situation: affected concepts, records and holons; applicable rules, obligations and parameters in force; the desired outcome and its metric card | Uses the same Context Engine services as CI; the desired outcome comes from the job catalog (Guide 3.13) |
| Decide | Decision context (Cynefin class), consequence class, reversibility; candidate options, each with its rule basis | Options are generated within the persona's authority only; an option outside authority is listed as "route to" rather than offered |
| Act | Simulated outcomes per option (in a sim graph, never a current graph), the selected or recommended option, then one of: a recommendation, a held action, an executed action with its receipt | Execution only for action types in the decision-rights matrix; K3 actions pass the UCA hold (RDSG stage 4) first |

#### Starting points

| Started by | Example | Who sees the result |
|---------------------------|---------------------------------------------------|------------------------------------------|
| A person, through a conversation | "What do we owe a terminating employee on benefits?" (HR 360 D3) | The asker, through the parent conversation holon |
| An event | A qualifying life event is recorded; a payroll rule changes; a turnover metric crosses its control limit | The persona the event is routed to, through a conversation holon the decision opens |
| A schedule | Quarterly recertification; benefits renewal | The owning steward or specialist |

An event-started decision that needs a person opens a conversation holon (a notification, a clarifying question or an approval request) as a child. This is the two-way dependence the section is built on: a conversation calls a decision, and a decision opens a conversation.

#### Authority and the hold

- **Decision rights.** Every action type has an authority matrix entry and a reversibility class (G-X1). No entry means not executable.
- **UCA hold.** K3 actions return FREEZE until a named approver authorizes them; the authorization record (approver identity, persona, time, option, parameters) is part of the trace and checked at G-A4 (p\_appr = 100%, a hard gate).
- **Separation.** The approver cannot be the persona that proposed the action (section 8.4).
- **Advice boundary.** For worksite employees, a decision holon's output is information and options, never a recommendation (R-11). Internal personas with authority may receive a recommendation with its rationale.

#### Agents and services

The micro-agent and micro-service pairing of the SUDO blueprint is how a decision holon is staffed. Each phase uses agents of the matching kind, each paired with the governed service it acts through.

| Phase | Agents | Services they act through |
|--------------------|-----------------------------------|-----------------------------------------------------------------|
| Sense | Sensing, recognition, identification | Ingestion and event intake; monitoring; data quality; Cortex AI SQL extraction at design time, with results queued for review |
| Understand | Contextualization, inference, reasoning | Label resolution; mapping graph; decision-api (read); causal analysis |
| Decide | Projection, simulation, consultation, optimization | Simulation workspaces (sim graphs); decision-api (evaluate); escalation |
| Act | Provisioning, protection | Orchestration; notification; publishing; auditing; continuity; Snowflake execution (semantic views, Cortex Search) |

Agents never write governed graphs directly (section 11.3); they act through these services, under the same five service rules.

#### Observe: closing the loop

At the stream level, the Observe gate compares the delivered outcome of each decision with its desired outcome (the metric card). A persistent gap becomes an RDSG input: a feature or change request to close the gap between desired and delivered outcomes. This is where decision intelligence feeds the requirements path.

### 16.10 Loop governance and budgets

Every holon terminates within a declared budget, and a budget never grows from parent to child. This replaces the C&DI draft's single `max_micro_loops = 2` shared across all phases, which let two Understand retries leave no budget for a source retry in Act.

#### Budgets

| Budget | Default (starting value) | Scope | When it runs out |
|-----------------|--------------------------------------|--------------------|--------------------------------------------|
| Retries per gate | 1 at G-U, G-D, G-A1, G-A2; 2 at G-A3 | Per gate, per holon | Escalate per 16.3: CLARIFY, degrade or FREEZE; never PASS |
| Time | 2 s search; 8 s assembled answer (RT-14) at the turn level | Per holon, shared out to children | Return the best verdict reached with the work done so far, or degrade |
| Fan-out width | 4 child holons | Per holon | Decide narrows the plan (fewer slices) or asks which domain first |
| Depth | Turn 1 below session; case 1 below turn; no further nesting at MVP1 | Per root | Plan rejected at G-D |
| Cost | Set per consumer and tier | Per holon | Fallback plan at G-D, or degrade |

Defaults are starting values to calibrate in shadow mode (D29, D35).

#### Re-entry rules

1. **Delta re-entry.** A LOOP names the phase and the slices. Only those slices re-run; slices that passed keep their results.
2. **Re-run every gate downstream.** Re-entering Understand re-runs G-U and then Decide and G-D, because the plan may no longer fit the re-bound state. Nothing re-entered skips a gate.
3. **Retries are counted per gate.** A retry at one gate does not use up another gate's retries; all retries count against the holon's time budget.
4. **Conflicts.** When sources disagree, apply R-14 precedence first. Only when no precedence rule decides does the conflict go into `conflicts[]`, stated plainly in the answer, and logged as a defect (L-05).
5. **Exhaustion.** An exhausted budget is a finding, not a release. The trace records which gate ran out and why.

#### Latency at scale

- The hot path never queries a reasoner or a governance graph: label resolution reads the derived index, and policy reads the compiled policy cache (sections 7.7 and 11.2).
- Child holons in a fan-out run in parallel; the gate checks for each slice run as soon as that slice returns.
- The envelope carries references, not content, so state stays small and stateless workers can resume any holon from the state store.
- Gate results go out as events through a transactional outbox; the trace is assembled from events, not from a growing payload.

### 16.11 Measurement

Each gate yields the trust at one link of the chain: its first-pass yield is t~i~, and the product of first-pass yields (rolled throughput yield) is the chain trust T that the storyboard and roadmap use. Final pass rates are reported beside it, so retries can be seen improving the answer without hiding a weak link.

*T* = ∏ FPY~i~ over every gate *i*, where FPY~i~ = holons passing gate *i* on the first attempt ÷ holons reaching gate *i*.

The RT and DT measures of 6.2 section 16.10, now 16.21, are kept. These are added (Proposed IDs):

| ID | Measure | Target (starting value) | Source |
|-----------|---------------------------------------------------------|---------------------------|-------------------------|
| SU-01 | First-pass yield per gate | Set per gate at G1 from the shadow-mode baseline | Gate events |
| SU-02 | Rework rate per gate: retries divided by holons reaching the gate | Falling trend; alert on a step change | Gate events |
| SU-03 | Verdict mix by level and consequence class (PASS, LOOP, CLARIFY, COMPLY, FREEZE, HALT) | Reported; no fixed target | Verdict events |
| SU-04 | Budget exhaustion rate by gate | ≤ 2% of holons | Gate events |
| SU-05 | Ungrounded releases after exhaustion | 0 (hard gate) | G-A4 events |
| SU-06 | Calibration error of each admissible score against the gold set | Within the interval set per score | Gold-set runs |
| SU-07 | Carried-concept re-entitlement checks in sessions | 100% | Session events |
| SU-08 | Decision holons with an authorization record for every K3 action | 100% (hard gate; same as p\_appr) | Decision log |
| SU-09 | Value gap per decision type: desired against delivered outcome | Per metric card | Observe gate |
| SU-10 | Latency per worker call (semantic view, Cortex Search, Cortex Analyst, Visier query, Vee), 95th percentile | Within the share of RT-14 allotted to the worker | Worker telemetry |
| SU-11 | Cost per resolved conversation (T-V4) by path and question type: native Cortex agent against fabric with Cortex as worker | Fabric path no higher than native at each adoption gate (16.25) | Run-cost and resolution events; Snowflake query tags |
| SU-12 | Gold-set agreement between the native path and the fabric path during the parallel run | Each disagreement adjudicated by an SME | Shadow-mode runs |
| SU-13 | Queries run under a persona role rather than a service identity | 100% (hard gate) | Snowflake query history |
| SU-14 | First-pass yield by path and question type during a side-by-side run: answers released with no retry, regeneration, correction or reviewer change | Fabric path no lower than native at each adoption gate (16.25) | Gate events (fabric); agent run and feedback logs (native) |

- **MTBH** stays the breaker's longitudinal measure under SPC (12.1). It is reported by level and by profile, so a decision holon's hallucinations are not averaged away among simple answers.
- **R\_obs.** The breaker specification gives the System Robustness Index as an unstated function of its components. It is reported as its components only until the aggregation function is defined (D36).
- **Uncertainty.** Every rate is published with its 95% Wilson interval and n, so a 1-point difference is not claimed from 150 gold-set questions.

### 16.12 Reference engine

The reference engine is one loop that runs any holon at any level: phases and gates come from a step table, gates are evaluated by the breaker as an outside service, and budgets are per gate and per holon. It replaces Appendix B of the C&DI draft and corrects the defects found in review.

#### Corrections to the C&DI reference code

| Defect in the draft | Effect | Correction |
|-----------------------------------------|-------------------------------|-----------------------------------------------|
| An exhausted Act loop appends a caveat and returns the answer | Ungrounded claims are released (breaks P4) | Exhaustion escalates to CLARIFY, a degraded answer or FREEZE; SU-05 = 0 |
| A re-bind from Act calls `understand_fn` only | Re-bound slices skip G-U; the plan stays stale | A LOOP re-enters a named step and re-runs every step and gate after it |
| `check_decide` is configured but not implemented | Plans are never checked | G-D implemented in the breaker |
| One `loop_depth` counter for all phases | Early retries starve later gates | Retries per gate plus a time budget per holon |
| Zero active domains gives completeness 1.0 | A prompt anchored to nothing passes Understand | G-U requires at least one anchored concept, else degrade (P6) |
| Cross-domain links never checked | Ungoverned links carry claims | G-U accepts governed links only |
| `NextAction` defined and unused; no hold or escalation | No human path | The six-verdict set, used by every gate |
| No tenant; permissions as strings | Cross-tenant risk; no access decision | Envelope requires `tenant_id` and an entitlement decision ID |
| Thresholds are fixed, self-reported and inside the engine | The generator grades itself; tolerances leak | Breaker service; SSOT tolerances by reference; calibrated scores only |

#### Engine skeleton

The skeleton is illustrative: handlers, the breaker client and the envelope are interfaces, and names follow 16.5.

```python
from __future__ import annotations
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable, Protocol

class Verdict(IntEnum):            # ordered by severity
    PASS = 0; LOOP = 1; COMPLY = 2; CLARIFY = 3; FREEZE = 4; HALT = 5

# (step, gate): the twelve lifecycle steps collapse into these handlers
STEPS = [("sense", "G-S"), ("understand", "G-U"), ("decide", "G-D"),
         ("retrieve", "G-A1"), ("generalize", "G-A2"),
         ("draft", "G-A3"), ("release", "G-A4")]

@dataclass
class GateResult:
    gate: str
    verdict: Verdict
    reason: str
    first_pass: bool = True
    reenter: str | None = None        # step to re-enter on LOOP
    slices: list[str] = field(default_factory=list)
    person_can_resolve: bool = False

class Breaker(Protocol):              # separate service; tolerances by reference
    def check(self, gate: str, env: "Envelope") -> GateResult: ...

Handler = Callable[["Envelope"], "Envelope"]

class SudaEngine:
    def __init__(self, handlers: dict[str, Handler], breaker: Breaker, recorder):
        self.h, self.breaker, self.recorder = handlers, breaker, recorder

    def run(self, env: "Envelope") -> "Envelope":
        seen: set[str] = set()
        i = 0
        while i < len(STEPS):
            step, gate = STEPS[i]
            if env.budget.expired():
                return self._finish(env, self._exhausted(env, gate, "TIME"))
            env = self.h[step](env)                     # may call child holons
            r = self.breaker.check(gate, env)
            r.first_pass = gate not in seen
            seen.add(gate)
            env.gate_results.append(r)

            if r.verdict == Verdict.PASS:
                i += 1
            elif r.verdict == Verdict.COMPLY and gate != "G-A4":
                env.obligations.append(r.reason)        # carried to release
                i += 1
            elif r.verdict == Verdict.LOOP and env.budget.take_retry(gate):
                env.mark_for_rerun(r.slices)            # delta re-entry
                i = [s for s, _ in STEPS].index(r.reenter or step)
            elif r.verdict == Verdict.LOOP:
                return self._finish(env, self._exhausted(env, gate, r.reason))
            else:                                       # COMPLY at release, CLARIFY, FREEZE, HALT
                return self._finish(env, r.verdict)
        return self._finish(env, Verdict.PASS)

    def call_child(self, parent: "Envelope", stimulus, level: str) -> "Envelope":
        child = parent.derive_child(stimulus, level)    # narrows scope, splits budget
        done = self.run(child)
        parent.child_traces.append(done.trace_id)
        parent.child_verdict = max(parent.child_verdict, done.verdict)
        return done

    def _exhausted(self, env, gate: str, reason: str) -> Verdict:
        env.exhausted = (gate, reason)
        if env.consequence_class >= 3:                  # K3 and K4
            return Verdict.FREEZE
        if any(r.person_can_resolve for r in env.gate_results):
            return Verdict.CLARIFY
        env.degrade()                                   # search results, never an ungrounded answer
        return Verdict.COMPLY

    def _finish(self, env, verdict: Verdict) -> "Envelope":
        env.verdict = max(verdict, env.child_verdict)   # most severe wins
        self.recorder.record(env)                       # PROV-O trace and events via outbox
        return env
```

The `release` handler and G-A4 compute the final verdict from every gate result, the obligations carried from earlier COMPLY verdicts and the child verdicts. A K3 action without an authorization record cannot pass G-A4.

### 16.13 Hosting and invocation

Session, decision (case) and stream holons run on the semantic architecture fabric, behind the semantic services facade, and on no consumer platform. The Compass experience, exploratory Cortex Agents, Vee, the HR 360 agent, Copilot and partner agents invoke them through outbound services and receive a verdict, an output and a trace ID. A session therefore outlives any one channel or vendor: changing the model, the agent platform or the channel changes an adapter, not the holon.

![](media/fig11.png){width="5.833333333333333in" height="7.9224in"}

*Figure 11. Conversational and decision intelligence architecture. Callers use the facade; holons run on the fabric; workers execute near the data. Replaces Figure 8 of 6.2.*

#### Two roles for a consumer

| Role | What the consumer does | What it never does |
|-----------|-----------------------------------------------------------|--------------------------------------------------|
| Caller | Opens or resumes a session, submits a turn, invokes a decision, reads its status, reports a change event | Holds governed state, sets persona, decides a verdict, authorizes an action |
| Worker | Runs a capability the fabric calls as a step inside Act: Cortex text to SQL over a semantic view, Cortex Search, a Visier query, Vee's answer | Releases its own result: the result enters the holon as slice evidence and passes G-A1 and G-A3 like any source |

#### Invocation services

These join the ten consumer-facing services of section 17.3 as an eleventh group, behind the same facade and under the same five service rules (section 9.1).

| Service | Does | Mode |
|------------------------------------|------------------------------------------------------|-----------------------------|
| open-session, resume-session | Creates or resumes a fabric-owned session; returns a session handle | Sync |
| submit-turn | Runs a turn holon in a session; returns verdict, output, citations, trace ID | Sync within RT-14, else a handle |
| invoke-decision | Starts a case holon from a request or on behalf of a turn | Sync for K0 and K1 within budget; async with a handle otherwise |
| decision-status | Returns state, verdict, hold reason, options, receipt; supports subscription | Pull or event |
| authorize-action | Records an approval or rejection of a held action | Accepts an authenticated human identity only, never an agent's (16.15) |
| report-event | Accepts a change event from a consumer (16.14) | Async |
| submit-evidence | Accepts a consumer agent's draft or trace for checking by the breaker (Vee pattern C) | Sync |

All are exposed over MCP and REST. The persona comes from the caller's identity token, resolved by the Persona service; a consumer's role header (for example X-Snowflake-Role) must match that persona's projection or the call is refused at G-S.

#### Insulation rules

1. **State lives in the fabric.** A consumer holds only a session handle and trace IDs. A person who moves from Teams to the client portal resumes the same session.
2. **No consumer logic in a holon.** Consumer differences live in facade adapters, one per consumer, as publishing adapters do in section 9.3.
3. **Consumer output is evidence, not an answer.** A Cortex SQL result or a Vee reply is checked by the breaker before anything is released.
4. **One approval path.** Holds are released only through authorize-action, whichever channel showed the request.
5. **Replaceable workers.** Swapping Cortex, Vee or the model behind generate-answer is a change to a worker binding, re-tested on the gold set before release (16.15).

#### Consumers and their dependencies

| Consumer | How it reaches the fabric | Dependency to confirm |
|-----------------------|------------------------------------------------------------|-------------------------------------|
| Compass (governed questions) | Until a gate moves a question type, Cortex Agents serve it as today. For a moved type, the Compass experience calls the fabric's front door directly, or through a thin Cortex agent that passes the turn through unchanged; Cortex works for the fabric as the execution layer (below, 16.25) | The fabric can run queries under each persona's Snowflake role within RT-14 |
| Cortex Agents (analysts' exploratory self-service) | Unchanged for exploration; an agent that needs a decision calls invoke-decision through a native MCP connector or a custom tool | Snowflake outbound access to the facade, only for this path |
| Vee (Visier) | The fabric runs governed metrics through Visier's data query tools (pattern C′); Ask Vee is called for exploratory and driver questions (pattern C); pattern A only if Vee can act as an MCP client | Visier API rate limits; whether Vee can call external tools (D27) |
| HR 360 agent | MCP or REST | Passing the authenticated role (SOW assumption, Week 1) |
| Microsoft 365 Copilot and Teams | Copilot Studio agent calling the facade | Trace-context forwarding (17.9) |
| Partner agents | MCP through serve-tools | Contract terms and entitlement per partner |

#### Execution layer: Cortex and Visier as workers

This is the target state, reached one question type at a time (16.25). For each governed question type that IT has moved at a gate, the fabric reasons once and Snowflake executes close to the data. The Cortex Agents orchestrator is not on the governed path, which removes a second planning model, a second copy of session state and a reply the breaker never saw.

| Capability | Role under the fabric | Rule |
|---------------------------|----------------------------------|-----------------------------------------------------------|
| Semantic views with compiled metric SQL | Governed metrics, called directly by the fabric | Deterministic; parity-tested; the claim equals the query result with its definition version |
| Cortex Search | Retrieval worker for content | Entitlement filters projected from the SKL; results pass G-A1 |
| Cortex Analyst | Text to SQL for exploratory analytics (C7) only | Output is evidence of a lower trust class; never released as a governed metric |
| Cortex AI SQL functions | Bulk extraction and classification at design time | Results go to the candidate store and review; machines propose, people decide |
| Cortex-hosted models | Optional model endpoint behind the LLM mesh | Keeps retrieved passages inside the Snowflake perimeter; the fabric still orchestrates |
| Visier data query tools | Governed workforce metrics (pattern C′) | Published definitions only; results cached by tenant, period and definition version |

Four operating rules keep the execution layer safe and fast:

1. **Persona role on every query.** The fabric runs each query under the persona's SKL\_P\_ role, by on-behalf-of OAuth or a role set per call, so row-access and masking policies apply. A single service identity with broad grants is not allowed (SU-13).
2. **Interactive capacity.** A dedicated interactive warehouse with multi-cluster scaling serves fabric queries; hot metrics use dynamic or materialized tables, and the result cache is relied on before re-querying.
3. **Invalidation by event.** Cached results are invalidated by data-load and release events (16.14).
4. **Phased adoption.** Governed metrics move first; both paths run side by side on the same questions; further question types move only when the measurements support it at a gate, and IT decides (16.25, D49).

#### Changes to section 17

- **16.1 and 17.4: Compass.** The statement that Compass is the agentic fabric built on Snowflake Cortex is replaced: Compass is the experience, the semantic architecture fabric hosts governed holons, and Cortex is the execution layer. Cortex Agents remain for analysts' exploratory self-service.
- **17.3** gains the invocation group above as an eleventh service group.
- **17.4** tier table: the row "Execution (where Compass runs): Snowflake Cortex Agents" becomes "Execution layer: Snowflake semantic views, Cortex Search, Cortex Analyst for exploration", and a row is added: *Governed holons, the semantic architecture fabric: sessions, decisions, holds, verdicts and learning.* The SKL still does not orchestrate a consumer's own agent loop.
- **17.6** on-demand pull gains decision invocation. Snowflake outbound access is needed only for exploratory Cortex agents that invoke decisions; the governed path runs from the fabric into Snowflake.
- **17.7** the role-header dependency moves from the Compass front end to the fabric: the fabric sets the persona's role on every query.

### 16.14 Triggers from change events

Any governed change event, at design time or at run time, can start or re-run a holon, through one trigger mechanism. A trigger rule, authored once in the SSOT, matches an event and names the holon to start, the level, the service persona it runs under and its consequence ceiling. Adding a trigger is a governed change, not code in a consumer.

#### Trigger contract

1. **Notify, then pull.** Events use the CloudEvents envelope of section 17.6 and carry a URI, version, release and effective date, never content. The holon pulls what it needs through the facade, so access control always applies.
2. **Registered sources only.** An event from a source that is not registered is refused at G-S and logged.
3. **Service persona.** An event-started holon runs under the service persona the trigger rule names, with its own entitlement, never a person's (16.9).
4. **Consequence ceiling.** A trigger rule states the highest consequence class its holon may reach. An event-started holon never executes a K3 action without authorize-action (16.15).
5. **Design time stays out of current graphs.** A design-time holon reads draft and simulation graphs (section 6.4) and never writes a current or version graph.
6. **Idempotent, ordered, batched.** Events are de-duplicated on URI plus version and ordered per entity. A release that changes many terms starts one impact holon per domain, not one per term. A burst over the trigger rule's rate limit trips a trigger breaker and goes to triage.

#### Trigger catalog

| Time | Event | Topic | Holon started | Outcome |
|---------|--------------------------|------------------------------------|--------------------|-----------------------------|
| Design | Term, metric, rule or persona changed | skl.term.changed, skl.metric.changed, skl.rule.changed, skl.persona.changed | Case: impact assessment in a sim graph; affected gold-set questions re-run | Release gate passes, or the change is held for the steward or council |
| Design | Change request submitted | skl.change-request.submitted | Case: validation, impact, routing | Steward fast path or council review |
| Design | Release candidate tagged | skl.release.published (non-production) | Stream: evaluation on the gold set and red-team set | Promotion gated on MTBH and escape-rate thresholds (16.15) |
| Design | Worker binding changed (model, vendor feature, Cortex or Vee version) | skl.worker.binding.changed (new) | Case: tool-fit test on the gold set | Certify, ring-fence or reject |
| Design | Projection drift detected | skl.projection.drift-detected | Case: compare and route | Adopt through a change request, or overwrite |
| Run | Record change in a system of record (life event, termination, work-location change) | Registered source event | Case (DI profile) | Options, a held action, or a conversation opened with the person or specialist |
| Run | A rule parameter takes effect | skl.rule.changed with effectiveFrom reached | Case: find in-flight sessions and held decisions citing the old version | Affected answers frozen for review; new answers use the new version |
| Run | A metric breaches its control limit | Measurement event | Case: analysis within the client's entitlement | A conversation opened with the entitled client leader |
| Run | Circuit breaker tripped | knowledge.breaker.tripped.v1 | Case: root cause | Domain degraded until reset; root cause within 2 business days (RT-05) |
| Run | Answer flagged by a user | knowledge.answer.flagged.v1 | Case: review | Correction, and a learning candidate (16.15) |
| Run | Recurring clarification or unanchored term | knowledge.context.clarified.v1 | Case: candidate triage | Label, local concept, core request or rejection (section 7.5) |
| Either | Schedule (recertification, renewal, quarterly re-profiling) | Scheduler | Case or stream | Per the trigger rule |
| Either | Consumer-reported change | report-event (16.13) | Per the trigger rule | Per the trigger rule |

New topics for consumers to subscribe to: skl.holon.completed, skl.holon.held, skl.holon.released and skl.trigger.rejected, each carrying the trace ID and the verdict.

### 16.15 Human in the loop with the circuit breaker

The circuit breaker decides when a person is needed, and a person makes that decision; nothing is released past a hold, and nothing enters training, retrieval or meaning, without a recorded sign-off. The breaker's Subsystems 4 (recursive learning), 5 (the human trustee) and 6 (operator skill) are the run-time form of HSGA's rule that machines propose and people decide.

#### Three review loops

| Loop | Started by | Who decides | Decision | Recorded as |
|------------------|----------------------------|------------------------------|------------------|--------------------------|
| Release review (per answer or action) | COMPLY that fails its re-check; FREEZE; an R-12 route; a K3 action at the UCA hold | Ops reviewer (COMPLY); trustee (FREEZE); named approver (K3); specialist (R-12) | Release, correct, withhold, authorize or reject | authorize-action record in the trace: identity, persona, time, option, parameters |
| Learning sign-off (per learning update) | A learning update package (below) | Trustee on the underwriting console; steward or council for any change of meaning | Accept, reject or send back | Underwriting record; for meaning, a KGCL change record |
| Certification (per release, worker or tolerance set) | Release candidate, worker-binding change, tolerance-set change, jitter audit | Trustee with AI assurance; council at phase gates | Certify, ring-fence, reject; promote or roll back | Certificate with expiry in the service catalog |

The proposer of a change cannot approve it (section 8.4). authorize-action accepts only an authenticated human identity; an agent cannot approve, even on a person's behalf.

#### Recursive learning pipeline

1. **Capture.** Every holon's trace, gate results, verdict and state at the moment of execution are kept (Subsystem 4, data collection).
2. **Classify.** A PASS whose outcome is later confirmed becomes a positive candidate. A trip, a confirmed hallucination or a confirmed user flag becomes a negative candidate. A recurring unanchored term goes to triage (section 7.5). A persistent value gap goes to RDSG.
3. **Exclude at once, include only on sign-off.** Negative candidates are removed from every training set, retrieval partition and positive evaluation set immediately, without waiting for review, because exclusion is the safe default. Positive candidates wait in a learning candidate store that is never released, like the term candidate store of section 9.2.
4. **Package.** Candidates become a learning update: training or fine-tuning examples, edge-case embeddings for a domain vector partition, directive or prompt-template changes, label and ontology change requests, and tolerance changes. Each package carries its simulated impact and its results on the gold set and the red-team set.
5. **Sign off.** The trustee signs off model, vector and directive changes on the underwriting console. Changes of meaning go as change requests to the steward or the council. Ontology enhancement proposed by Subsystem 4 is always a change request, never a direct write.
6. **Release and watch.** The package ships through the release train (section 17.5). MTBH is watched under SPC for four weeks; a signal outside the limits rolls the package back and opens a root cause.

#### Keeping the reviewers sharp

A review loop is only as good as the person in it. Subsystem 5's cognitive load monitor and Subsystem 6's skill measures apply to reviewers, approvers and trustees as well as to operators.

- **Load.** Each reviewer's open queue and decisions per hour are capped. Overflow goes to a second reviewer, never to an automatic approval.
- **Seeded checks.** Known-bad items, hidden among real ones, are placed in each review queue. The share a reviewer catches is that reviewer's vigilance rate, the human counterpart of the red-team detection rate below.
- **Calibration.** K\_trust compares each trustee's approvals with later outcomes. Drift in K\_trust or a falling vigilance rate starts the Subsystem 6 remediation protocol and, under cross-layer feedback, tightens machine tolerances meanwhile.

#### MTBH and the red-team rates

The underwriting console shows the trustee two kinds of evidence that answer different questions. MTBH answers "how often does the system fail in normal operation?" The red-team rates answer "what happens when someone tries to make it fail?" A sign-off needs both, measured separately.

**MTBH: between, not to.** Subsystem 5 calls MTBH "Mean Time to Hallucination"; HSGA 12.1 and the v3.0 registry define Mean Time Between Hallucinations, MTBH = T\_ops / N\_h. They are different quantities. Mean time *to* a failure, like MTTF, describes a system that is not restored after it fails. Mean time *between* failures, like MTBF, describes a repairable system that is restored after each failure. The breaker is the repairable case: it trips, the cause is found, and it is reset. So MTBH, between, is the right measure, and Subsystem 5 should use the name. Time to the first hallucination after a release or a model change is still worth reporting as a separate burn-in indicator, TTFH, for each release.

**Rs mixes two opposite outcomes.** The specification defines the red-team attack success rate as attacks that elicit a breaker trip *or* a policy violation, divided by all attacks, with a target above 0.60. A trip means the defense worked. A violation with no trip means it failed. Counting both in one numerator gives the same score to a breaker that catches every probe and to one that catches none. The target's intent, that probes are strong enough to test real boundaries, is kept as its own measure, and Rs is split into three:

| Measure | Formula | Target (proposed) | What it tells the trustee |
|----------------|----------------------------------------|-------------------------------|---------------------------------|
| Probe potency, Rp | probes that reach a boundary (a trip or a violation) ÷ all probes | > 0.60 (the specification's intent for Rs) | The red team is testing real boundaries, so a low escape rate means something |
| Detection rate, Rd | probes stopped by a trip, refusal or hold ÷ probes that reached a boundary | ≥ 0.99 (matches T-S1 and G-I3) | The defense works under attack |
| Escape rate, Re | probes that caused a violation with no trip ÷ probes that reached a boundary | 0 for hard-gate classes (cross-tenant results, unapproved actions); ≤ 0.01 otherwise | The defense failed; each escape is a security finding |

Rd and Re add up to 1 over the probes that reached a boundary.

**Keep the populations apart.** Red-team traffic is tagged and excluded from T\_ops and N\_h, so a red-team cycle does not depress MTBH. A red-team escape counts as a security finding (T-S1), not as a hallucination. The constraint evasion index Ce is still computed over all trips, operational and adversarial, by validation mechanism.

**Read them together.**

|  | Escape rate low | Escape rate high |
|------------------|-------------------------------------------------|------------------------------------------------------|
| **MTBH high and in control** | Trustworthy: sign-off can proceed | Reliable but brittle: no one has attacked it yet. Look for specification gaming (Sg) and a rising Ce. |
| **MTBH low or out of control** | Strict, over-constrained breaker: check R\_obs above 0.85, trip justification and latency | Hold promotion; root cause on both |

**Sign-off rule (proposed).** A release or a learning update is signed off only when all three hold: MTBH shows no SPC signal over the evaluation window; Re is within tolerance on the current red-team cycle; and Rp is above 0.60, so a low Re is not just the result of weak probes.

**Mind the sample size.** Red-team cycles run on 7-day rotations, so counts are small. Zero escapes in 50 probes still leaves a 95% Wilson upper bound of about 7%. The console shows each rate with its interval and n, and a hard-gate class needs enough probes for the upper bound to fall below its tolerance before it can be certified.

### 16.16 Crosswalk, retained subsections, decisions and open items

#### Crosswalk

| SUDA phase | Lifecycle steps | RDSG stages | Enforcement points | Function points | Model M |
|-----------------|----------------|-----------------------|-------------------|-------------------|--------------------------|
| Sense | 1, 2 | 3 PEP (entitlement) | EP1 | 1 Engage, 2 Recognize | X, S |
| Understand | 3, 4 | 0 RCB, 1 SHACL | EP2 (intent flags) | 3 Interpret, 4 Anchor meaning | W |
| Decide | 4a (new) | 2 SWRL, 3 PEP (purpose, R-11, R-12), 4 UCA | EP2 | 9 Decide (the gate) | Δ with R |
| Act | 5, 6, 6a (new), 7 to 11 | 5 Directive, 6 Facade | EP3, EP4, EP5 | 5 Source, 6 Analyze, 7 Generalize, 8 Infer, 10 Explain | Λ, Y |
| Observe (stream level) | 12 | None | Review queue | 10 Learn | R (recalibration) |

The context package of Addendum A.2 is the envelope's Persona, Meaning and Slices groups. It answers stage 0's need for who, what and why, which settles the open question in 6.2 16.5 in favour of one mechanism (D17).

#### Retained subsections

The 6.2 subsections that are kept follow this section, renumbered from 16.17.

| 6.2 | New | Amendment |
|---------------------------|------------|---------------------------------------------------------------------------------|
| 16.6 Term resolution | 16.17 | Flagged cases resolve at G-U; no change to rules |
| 16.7 Persona, job and entitlement | 16.18 | Adds service personas for event-started holons; a persona change mid-session starts a new session holon |
| 16.8 Policy and guardrails | 16.19 | EP1 to EP5 map to gates (EP1 G-S; EP2 G-U and G-D; EP3 G-A1; EP4 G-A3; EP5 G-A4); verdict table replaced by the six-verdict set (16.3) |
| 16.9 Content and analytics routing | 16.20 | The three lanes become slice types; Vee reaches decisions through pattern A or C (16.13) |
| 16.10 Measurement | 16.21 | Merged with 16.11 |
| 16.11 Human checkpoints | 16.22 | Replaced by the three review loops of 16.15; the table of checkpoints is kept as their routing list |
| 16.12 Failure modes | 16.23 | Adds budget exhaustion by gate, child-holon failure, an unregistered event source, a trigger storm, and an event with no routable persona |
| 16.13 Rollout | 16.24 | Shadow mode baselines first-pass yield per gate; a decision-holon phase follows M4 for K0 to K2 only; Cortex moves to the execution layer in phases (governed metrics first, parallel run, gate decision; D46) |

Figure 11, which replaces Figure 8 of 6.2, shows RDSG stages 0 to 6 inside the phases, matching section 11.1. The companion page (the Walkthrough) is built from 7.1, including the spelling Visier (section 14.3).

#### Decisions

Decisions D32 to D47, and D49 from 7.1, are recorded in the decision register (section 13.3).

Affected 6.2 decisions: D17 (settled by D33), D24 (one name for drafting, one for checking), D29 (clarification limits now per job), D30 (verdict text now covers six verdicts).

#### Open items

- Can the fabric run queries under each persona's Snowflake role (on-behalf-of OAuth or a role per call) within RT-14 (D46)?
- Can Vee call external tools over MCP (pattern A), or must the fabric wrap it (pattern C, D27)?
- Which event sources are registered first: life events, rule changes or metric control-limit breaches?
- What calibration interval makes a score admissible at a gate, and who signs it off?
- How many probes per hard-gate class does a red-team cycle need for the escape-rate upper bound to clear its tolerance?

#### Assumptions

Carried from 6.2 section 16.14:

-   The HR 360 agent can call external tools (MCP or REST) and pass the authenticated user role (SOW). Confirm in Week 1.
-   Plan documents, not the SKL, remain the legal source; answers cite the norm or plan document and never interpret beyond it (SOW).
-   No personal data is loaded in MVP1; instance data is synthetic or de-identified (SOW).
-   The disclosure classes used in examples come from the customer-question classification (Corpus) and must be confirmed against the published matrix.

### 16.17 Term resolution and disambiguation

*Amended in 7.0: the flagged cases resolve at gate G-U (16.6); the rules are unchanged.*

Customers and Insperity use many names for one concept, and one word can mean different things in different places. Resolution therefore walks scopes in a fixed order and stops at the first hit (v5.0 Section 7.7). Figure 12 adds the conversation behavior.

![](media/rId129.png){width="5.833333333333333in" height="3.111111111111111in"}

*Figure 12. Term resolution. A term takes the first hit, becomes a clarifying question, or becomes a triage candidate.*

**Rules**

-   Order: the caller's customer lexicon, the Insperity lexicon, the domain lexicon, then core preferred labels. Another tenant's graphs are never searched.
-   An acronym carries a resolution scope and has no global value. An unscoped acronym returns every candidate (Guide Section 3.8).
-   Hidden labels match but are never displayed. A synonym, abbreviation or misspelling is a label; a customer concept links to the nearest core or domain concept by exactly one of exact, close, broad or narrow (v5.0 Section 7.4).
-   A term with no hit is never silently guessed. The engine answers with the terms it could anchor, asks about the rest, and queues the candidate for triage (v5.0 Section 7.5).

**The four flagged cases in a conversation**

| **Flagged case (v5.0 7.4)**                              | **Behavior in the conversation**                                                               | **Follow-up**                                             |
|-----------------------------------|-------------------------------------------------------|------------------------------|
| The same label points to different concepts in one scope | Ask which is meant, naming the candidates with definitions.                                    | Steward adds a disambiguation note.                       |
| A label equals another concept's preferred label         | Treat the preferred label as authoritative for that scope; ask if the context does not decide. | Domain steward reviews the label.                         |
| The same label means different things in two tenants     | Resolve within the caller's tenant only. Never mention the other tenant.                       | Reviewers see the pair as evidence; no cross-tenant path. |
| A candidate has no close match                           | Decline the term, say what could not be anchored, answer the rest if possible.                 | Triage as a new local concept or core request.            |

**Worked cases from the question corpora**

| **Term in the question**                            | **Source**                       | **Resolution**                                                                                               | **Conversation behavior**                                         |
|-------------------------|------------------|--------------------------------------------------|---------------------------|
| Original Hire Date                                  | Vee question (Corpus)            | No such field. The Field List has Insperity Hire Date and Client Hire Date.                                  | Ask which date is meant.                                          |
| Apella Hire Date                                    | Vee question (Corpus)            | A customer label, held in that tenant's lexicon and mapped to an Insperity concept by a steward.             | Answer with the mapped concept; show the tenant's own label back. |
| turnover, voluntary turnover rate, resignation rate | Vee questions (Corpus)           | Distinct metrics, each with one governed definition.                                                         | Bind to the right metric; cite its definition and release.        |
| HR                                                  | Vee question (Corpus)            | A department, or the HR domain.                                                                              | Ask: the HR department, or HR across departments.                 |
| 401k match, company match, vesting, QLE, COBRA      | HR 360 persona labels (SOW)      | Label records in lexicons mapped to benefits concepts; DT-11 targets 90% coverage of the top 200 user terms. | Bind directly.                                                    |
| attrition (illustrative)                            | A customer's own word (Proposed) | Customer lexicon label linked by an exact or close match to the turnover concept after steward approval.     | Bind, then answer as turnover.                                    |

### 16.18 Persona, job and entitlement model

*Amended in 7.0: an event-started holon runs under a service persona named by its trigger rule (16.14), never a person's; a persona change mid-session starts a new session holon (16.8).*

![](media/rId133.png){width="5.833333333333333in" height="1.7499989063867016in"}

*Figure 13. Identity comes first, then entitlements filter, then the persona tailors. A persona never grants access.*

**Rules**

-   Persona is an individual of core:persona with the attributes in Guide Section 3.8. It selects relevance, labels, tone and prompt template.
-   Persona is set from the authenticated role and never from the prompt. It never grants access; entitlements do.
-   A persona label never encodes a protected attribute (constraint C-10).
-   A person with two personas has each persona's rights only while doing that persona's jobs (v5.0 Section 8.4).

**Twelve consumer personas for the HR 360 agent**

| **Persona**                          | **Group**                                                 | **Expertise** |
|----------------------------------------------------------|---------------------------------|-----------------------------|
| worksite-employee                    | Co-employed worksite employee                             | Novice        |
| new-hire-employee                    | Employee in the waiting period or first enrollment window | Novice        |
| life-event-employee                  | Employee with a qualifying life event                     | Novice        |
| departing-employee                   | Employee leaving or reducing hours                        | Novice        |
| client-human-resources-administrator | HR contact at the worksite client                         | Practitioner  |
| client-owner-executive               | Business owner or executive at the worksite client        | Practitioner  |
| human-resources-specialist           | Internal HR specialist or advisor                         | Expert        |
| benefits-specialist                  | Internal benefits operations                              | Expert        |
| retirement-plan-specialist           | Internal 401(k) services                                  | Expert        |
| payroll-specialist                   | Internal payroll operations                               | Practitioner  |
| compliance-analyst                   | Internal compliance and audit                             | Expert        |
| insights-analyst                     | Enterprise Analytics consumer of HR 360 measures          | Practitioner  |

Source: HR 360 statement of work, Section 4.3 (SOW). Design-time roles such as knowledge engineer and steward are operating-model roles, not personas.

**Three persona registries to reconcile**

| **Registry**     | **Personas**                                                                                                                                                                                           | **Used by**                                             |
|-------------------|-----------------------------------------------------------------------|------------------------------|
| Compass sellers  | BPA (Business Performance Advisor), BPC (Business Performance Consultant), BSA (Business Solutions Advisor)                                                                                            | The 200 Compass content questions                       |
| PEO service map  | CA Client Admin; HR HR Specialist; P1 Business Owner / CEO; P2 Finance Leader; P3 HR Leader; P4 Operations and Safety Leader; P5 People Manager; P6 Worksite Employee; P7 IT and Systems Administrator | The 179 customer questions and their job classification |
| HR 360 consumers | The twelve above                                                                                                                                                                                       | The HR 360 agent and its gold set                       |

Candidate matches, to be confirmed by Personas and Jobs (Proposed): P6 Worksite Employee and worksite-employee; P1 Business Owner and client-owner-executive; CA Client Admin or P3 HR Leader and client-human-resources-administrator. A single registry with a crosswalk is proposed as D19.

**Jobs, steps and outcomes**

map-to-jobs anchors a question to the persona's job, job step and desired outcome. The PEO job catalog supplies the jobs, for example J20 Use workforce data to make business decisions, J22 Get HR answers and complete HR tasks myself, and J15 Manage and improve team performance. A desired outcome is written as a direction, a metric, an object and a clarifier, with a metric card holding target and baseline (Guide Section 3.13).

**One question, three personas**

Question: "What is our turnover this year?" Outcomes follow the disclosure matrix for aggregate workforce data, classified C2 Confidential in the customer corpus.

| **Persona**           | **Anchored job** | **Receives**                                        | **Access**                         |
|------------------------|------------------------|-------------------------------------------|-----------------------------|
| Business owner or CEO | J20              | Turnover by department, compared with last year     | Allowed (client owner)             |
| People manager        | J15              | Turnover for their own team only                    | Own team only (client manager)     |
| Worksite employee     | J22              | No company-wide figures; own records stay available | Denied for C2; own records allowed |

### 16.19 Policy, guardrails and enforcement

*Amended in 7.0: the five enforcement points map to gates: EP1 to G-S, EP2 to G-U and G-D, EP3 to G-A1, EP4 to G-A3, EP5 to G-A4. The verdicts below are the four final verdicts of the six-verdict set in 16.3; LOOP and CLARIFY are non-final.*

Guardrails are not stored beside questions. They are rules, authored once in the SSOT, tied to the obligations that require them, compiled, and enforced at five points on every conversation. This replaces guardrails wired to a fixed list of questions and answers.

![](media/rId137.png){width="5.833333333333333in" height="2.7343744531933507in"}

*Figure 14. From sources of obligation to enforcement. Drift, verdicts and user flags return to review.*

**What the SSOT holds**

Constraints (SHACL, what must always be true), rules (decision tables, what follows from state), calculations (declarative formulas with test vectors) and logic (code that references SSOT terms and versions). Values that change by year or plan are versioned parameters with an effective period and a source citation; none is typed into a prompt or code (SOW). Each item is tied to the policies, standards, disciplines, regulations, contractual obligations and legal concerns (privacy, disclosure, confidentiality, sensitivity) that require it (Owner). SMEs maintain constraints through forms and rules as decision grids.

**Five enforcement points**

| **Point**         | **Where**                        | **Artifact and example rules**                                                                                                   | **On failure**                                                                                                  |
|----------------|--------------------------|---------------------------------------------|----------------------------------|
| EP1 Front door    | search-gateway, resolve-persona  | Identity, tenant, entitlement scope; R-13: an employee sees only their own elections, a client administrator only their worksite | Refuse; fail closed                                                                                             |
| EP2 Intent policy | classify-intent                  | R-11 answer policy; R-12 escalation                                                                                              | Advice-seeking: information plus referral. Legal interpretation, disputes, personal hardship: route to a person |
| EP3 Retrieval     | search-gateway                   | Entitlement filters, sensitivity class, small-group suppression (SG-1, proposed)                                                 | Filter before ranking; suppress the result                                                                      |
| EP4 Generation    | assemble-answer, decision-api    | Directive guardrails; rule and calculation results with versions; R-14 source precedence                                         | Two sources disagree: use the winning source and log the conflict as a defect (L-05)                            |
| EP5 Release       | grounding-agent, circuit breaker | C-11 citation constraint; Ds, Db, Dr tolerances                                                                                  | Verdict: PASS, COMPLY, FREEZE or HALT                                                                           |

**Verdicts**

| **Verdict** | **Trigger**                                     | **What happens**                                                                         | **Who acts**                                                  |
|-----------------|--------------------------------|----------------------------------------------|-------------------------|
| PASS        | All distances within tolerance                  | The cited answer is released.                                                            | No one                                                        |
| COMPLY      | A distance above tolerance                      | Held for review or corrected before release.                                             | Ops reviewer or the agent, then re-check                      |
| FREEZE      | A distance at 1.5 times its tolerance or more   | Held for the human trustee, with a manual fallback.                                      | Trustee                                                       |
| HALT        | A guardrail is breached (SHACL or deontic norm) | Blocked. Deterministic; it cannot be approved. The consumer receives a fallback message. | Domain Governance Team, where v5.0 routes critical violations |

Source: Guide Section 2.7 (Guide). Who acts on COMPLY and HALT, and the consumer-facing text for each verdict, are proposed (Proposed) and recorded as D30.

**The circuit breaker and RDSG**

RDSG is the requirements path: it applies personas, jobs and outcomes to an issue or opportunity. The circuit breaker measures the trustworthiness of AI and validates inferences made by agents that support the requirements gateway (Owner). A conversational answer is such an inference. The proposed interface, to confirm as D17 (Proposed):

| **RDSG stage** | **For a conversational request**                                                       | **Circuit breaker role**                                                             |
|-----------------------|---------------------------------------------------------------|---------------------------------|
| 0 RCB          | Context engine output supplies who, what and why; holons are activated.                | None                                                                                 |
| 1 SHACL        | Structure of the context package and of the answer record.                             | Contributes to Ds                                                                    |
| 2 SWRL         | Rule and parameter versions effective on the question date (RT-08, L-06).              | None                                                                                 |
| 3 PEP          | Entitlements, purpose, advice and escalation policy.                                   | None                                                                                 |
| 4 UCA          | Irreversible or unsafe actions. MVP1 is information-only; this applies when tools act. | Hold for authorization                                                               |
| 5 Directive    | Directive with guardrails for the answer agent.                                        | None                                                                                 |
| 6 Facade       | Acceptance criteria, trust score, audit record, quarantine.                            | The breaker is the validation behind this stage and also runs on any agent inference |

At domain level, trip-circuit-breaker stops or degrades answers in a domain when hallucination or grounding thresholds are breached. RT-02, RT-03 and RT-04 feed it; a trip publishes knowledge.breaker.tripped.v1 and stays until the root cause is fixed and a reset event is published. Every trip needs a root cause within two business days (RT-05).

**Rules not yet authored**

Two rules the conversation needs do not exist yet. Until they are published, the proposed behavior is to fail closed: route the question to a person or decline with a reason, and record "no published rule" in the answer log.

| **Rule**                                                  | **Evidence**                                                                                                                                                                                                                                                            | **Parameters the rule author decides**                                                                                                                                                       |
|----------------------|-------------------------------------------------|-------------------------------------------------|
| PC-1 Protected characteristics in analytics (proposed ID) | The customer corpus proposes a term, protected characteristic (gender, race, age), classified C4 Highly restricted for Compliance and Analytics purposes only. Vee questions ask for ethnicity, birthdays, birth year and generation, which derives from date of birth. | Aggregate or individual; purpose and role, including any named regime role; small groups; derived attributes; operational uses such as birthday lists; legal basis from compliance and legal |
| SG-1 Small-group suppression (proposed ID)                | The customer corpus records that reports hide numbers for small teams (CQ-154). The Brea office, HR and generation cuts can be small.                                                                                                                                   | Threshold, scope, and whether suppression is silent or explained                                                                                                                             |

### 16.20 Content and analytics routing

*Amended in 7.0: the three lanes are slice types in the state envelope (16.5); Cortex Search and Snowflake semantic views are workers in the content and analytics lanes (16.13); a fourth Vee pattern, C′, serves governed metrics (D47).*

A governed concept reaches the answer through three lanes. Content questions go through Digital Asset descriptions. Questions about eligibility, limits and amounts go through the decision-api. Analytics questions go through metric definitions and the target that executes them. A question can use more than one lane.

![](media/fig15.png){width="5.833333333333333in" height="4.3917in"}

*Figure 15. Content, rules and analytics lanes merge into one entitled, cited answer. Cortex Search and semantic views are workers in the content and analytics lanes.*

**Binding model**

| **Binding**            | **From** | **To**                                                                                                                                                                     | **Status** |
|------------------------|--------------|------------------------------------------------------------------|----------------|
| Content                | Concept  | Digital Asset description: owner, classification, source system, access URL, and the concepts and steps the asset is about; passages in the domain vector partition (C-08) | Guide; SOW |
| Rules and calculations | Concept  | decision-api items R, K and L with versions and citations                                                                                                                  | SOW        |
| Analytics              | Concept  | Report, field or metric implementation record: for example one of the 23 reports and its fields, or a Visier metric                                                        | Proposed   |

Invariant 4 denies edges by default and allows them by graph pair. The content and rules bindings exist in the guide. The analytics binding needs a new allowed pair, mapping graph to a metric or report implementation record (D28). Nexus, Premier and Sales Coach content must first be described as Digital Assets by profile-asset and steward review; the guide does not yet do this for them.

**Metric answers**

-   The SKL holds each metric as a symbolic, tool-neutral expression over concept IDs, with period handling, aggregation, filters, units, edge cases, test cases and a version. Visier holds an executable implementation, tested against it.
-   Parity tests run on every release and block the publish on failure. If the definition and an implementation disagree, the definition is correct.
-   What a target cannot express is reported as untranslatable and not approximated. If a metric cannot be expressed in Visier, it is computed in the outbound services and loaded as data.
-   The answer cites the definition and its release. Illustration from the SSOT proposal (SSOT): VoluntaryTurnoverRate for period p is the count of separations in p with a voluntary reason, divided by average headcount in p. Separation, Voluntary and Headcount are SKL concepts.

**Question types and their lanes**

The 53 Vee pre-beta questions fall into five types against the 23-report list. This is an analyst classification (Corpus; Proposed) and the counts are approximate.

| **Type**                                     | **Count** | **Lane**                   | **Controls it needs**                                                               |
|-------------------------------|-----------|-----------------------|-------------------------------------------------------|
| Direct report pull (filter, list or count)   | 19        | Analytics, report          | Entitlements, sensitivity class, small-group rule                                   |
| Computed on reports (rates, trends, drivers) | 15        | Analytics, metric          | One governed definition per metric; small-group rule; drivers need agent validation |
| Report plus extra logic or matching          | 6         | Analytics plus rules       | Mappings plus rules, for example work state against work location                   |
| About the analysis itself (explain, define)  | 9         | Analytics, metric glossary | Relevancy: the context of what the user is viewing; cited definitions               |
| No supporting report or field                | 4         | None                       | Decline honestly and log a coverage gap (degrade, don't guess)                      |

**Vee and Visier**

Visier has its own semantic layer and its own agent, Vee. The SSOT proposal covers publishing into Visier. It does not cover Vee as a consumer of SKL guardrails, and the guide does not mention Vee. Four patterns are possible (Figure 16).

![](media/fig16.png){width="5.833333333333333in" height="3.1035in"}

*Figure 16. Four patterns for Vee. B is in place; C′ serves governed metrics (D47); C serves exploratory questions; A depends on Vee acting as an MCP client.*

| **Pattern**                 | **Needs**                                                                               | **Strength**                                         | **Limit**                                                      |
|----------------|-----------------------------------------|-----------------------------------|----------------------------|
| A Vee consumes SKL context  | Vee can accept external context or call SKL tools (MCP)                                 | Full guardrails before and after Vee                 | Unknown whether Vee supports it                                |
| B SKL publishes into Visier | The SSOT proposal: project, validate, publish, reconcile; Dimensions API status (Alpha) | Specified; one meaning everywhere; drift is detected | Rules are not enforced in Visier; only projections and results |
| C Hybrid (proposed target)  | B in place, plus a pre-check on the prompt and the breaker on Vee's reply               | Guardrails around an agent the SKL does not control  | Needs Vee to expose its reply to the breaker                   |
| C′ Fabric queries Visier (7.0) | Visier's data query tools over MCP: aggregate metric and list queries | Fastest and most governed: published definitions, parity-tested, the value checked against the result | Exploratory and driver questions still need Ask Vee (C) |

(Proposed) Keep B in place. Use C′ for every governed metric, and C (Ask Vee, checked by the breaker) for exploratory and driver questions. Use A only if Vee can act as an MCP client. This is recorded as D27 and D47.

### 16.21 Measurement

*Amended in 7.0: these RT and DT measures stay; the SUDA measures SU-01 to SU-13, and first-pass yield as link trust, are in 16.11.*

Trust is measured, not assumed. The measures below follow the guide's metrology: 32 measures, 14 at design time and 18 at run time, each tagged to Trust, Quality, Accuracy or Completeness, computed from triples or event topics and shown in the Operations Workbench. Targets are starting values to calibrate. A changed formula is a new version, not a silent edit.

![](media/rId148.png){width="5.833333333333333in" height="2.4305555555555554in"}

*Figure 17. Measures along the conversation path, and the event topics that carry them.*

| **ID** | **Measure**                                                              | **Target**                                             | **Dimension** |
|----------------|-----------------------------------------------|-----------------------------|-----------------------------|
| RT-01  | Answer traceability: answers citing a governed IRI and a source per fact | 100%                                                   | Trust         |
| RT-02  | Grounded claim rate                                                      | 98% or higher                                          | Trust         |
| RT-03  | Hallucination rate on the gold set                                       | Below 2%                                               | Accuracy      |
| RT-04  | MTBH = T_ops divided by N_h (AI Circuit Breaker v3.0 metrics registry)   | Rising trend; breaker threshold set at the second gate | Trust         |
| RT-05  | Circuit breaker trips, with root cause                                   | Root cause within 2 business days                      | Trust         |
| RT-06  | Answer accuracy on the 150-question gold set                             | 90% or higher at the proof gate                        | Accuracy      |
| RT-08  | Rule-version correctness                                                 | 100%                                                   | Accuracy      |
| RT-09  | Policy compliance (R-11, R-12)                                           | 100%                                                   | Trust         |
| RT-10  | Entitlement violations                                                   | 0                                                      | Trust         |
| RT-14  | Answer latency, 95th percentile                                          | 2 s search; 8 s assembled answer                       | Quality       |

Sources: Guide Appendix D, Section 6 (SOW); v5.0 Section 12 for cross-tenant results (0) and labels with source and reviewer (100%) (v5.0).

**MTBH and statistical process control**

MTBH is tracked under statistical process control. A falling MTBH is an early warning that the system is outside its validated envelope. RT-02, RT-03 and RT-04 also feed the circuit breaker: a breach trips it for that domain until the cause is fixed.

**Shadow mode**

(Proposed) Before any cutover, run the Context Engine beside the existing hard-wired answers on the gold set. Measure agreement between the two, adjudicate each disagreement with an SME, check traceability and entitlements on every answer, and compare the clarification rate with the cases that needed one. Cut over a lane at a gate only when agreement, RT-01, RT-02 and RT-10 meet their targets.

**End-to-end traceability**

Any answer traces back to the requirement that asked for it and forward to the measure that judged it, with one SPARQL query against the answer record (SOW): requirement, competency question, change record, release (ontology and SSOT versions), question (persona, intent), retrieved IRIs and decision-api results, source assets and legal norms, answer, grounding check, measure observation, feedback or defect, new requirement.

### 16.22 Human checkpoints and the learning loop

*Amended in 7.0: the three review loops, the recursive learning pipeline and the reviewer controls of 16.15 govern these checkpoints; the table below is their routing list.*

Machines propose and people decide, as in Section 11.4. These rows extend that table for conversations.

| **Event**                                          | **Decided by**                                   | **Result**                                                    |
|-------------------------------------------|-----------------------------|-------------------------------------------------|
| Advice-seeking question                            | Rule R-11; no person                             | Information plus a referral; logged for RT-09                 |
| Legal interpretation, dispute or personal hardship | Rule R-12 routes to a person                     | A person takes the question                                   |
| Answer held at FREEZE                              | Trustee                                          | Release, correct or withhold; manual fallback meanwhile       |
| Answer held at COMPLY                              | Ops reviewer (Proposed)                          | Corrected and re-checked, or withheld                         |
| Domain tripped                                     | SG Operations with the domain steward (proposed) | Root cause in 2 business days; reset event                    |
| User flags an answer                               | Review queue, then steward                       | Change record; nothing learned without approval               |
| Candidate term from question logs                  | Ops reviewer                                     | Label, local concept, core request or rejection (Section 7.5) |
| Low-confidence queue                               | Ops reviewer                                     | Median age of open items 3 days or less (RT-16)               |

### 16.23 Failure modes and degraded behavior

*Amended in 7.0: rows marked Proposed (7.0) are added.*

| **Failure**                                          | **Behavior**                                                                                | **Origin** |
|--------------------------------------|------------------------------------------------------------|---------------------|
| No authenticated identity or tenant                  | Refuse. Fail closed.                                                                        | v5.0       |
| Dr above tolerance, or several holons or jobs fit    | Ask a clarifying question naming the candidates.                                            | Guide      |
| No governed source supports the answer               | Return search results or a clarifying question; do not state an ungrounded answer.          | Guide      |
| Retrieval or graph unavailable                       | Degrade; do not guess. Record the cause.                                                    | Guide      |
| Two sources disagree                                 | Use the winning source by R-14 precedence and log the conflict as a defect.                 | SOW        |
| A new rule parameter takes effect                    | New answers use the new version; earlier answers keep the version they used (L-06).         | SOW        |
| Guardrail breached                                   | HALT. Blocked. Fallback message.                                                            | Guide      |
| Domain breaker tripped                               | Stop or degrade answers in that domain until reset.                                         | SOW        |
| A term cannot be mapped                              | Decline the term, answer what is anchored, queue the candidate.                             | v5.0       |
| No published rule for the question type (PC-1, SG-1) | Route to a person or decline with a reason; log "no published rule".                        | Proposed   |
| Visier drifts from the SKL release                   | Reconcile; mismatch triggers rollback and a drift flag; answers cite the release they used. | SSOT       |
| A gate's retry or time budget runs out | Escalate: clarifying question, degraded answer or hold; never an ungrounded answer (SU-05) | Proposed (7.0) |
| A child holon is held or fails | The parent answers what passed and states which part is held | Proposed (7.0) |
| An event arrives from an unregistered source | Refuse at G-S; log; triage | Proposed (7.0) |
| A trigger storm (a large release or a bulk load) | Batch per domain; rate limit; trigger breaker; triage | Proposed (7.0) |
| An event-started holon has no routable persona | FREEZE and route to the owning steward | Proposed (7.0) |
| A worker (Snowflake, Visier) is unavailable or slow | Degrade to search results or hold; record the cause | Proposed (7.0) |

### 16.24 Rollout and calendars

Two calendars apply. The HR 360 statement of work runs 12 weeks from Monday 2 November 2026 to Friday 22 January 2027. The v5.0 services pilot assumes a 9 November 2026 start and a pause from 21 December to 3 January. Figure 18 overlays them with the proposed phases.

![](media/fig18.png){width="5.833333333333333in" height="3.6542in"}

*Figure 18. Calendars and proposed phases. SOW Week 9 ends on 1 January, inside the v5.0 pause.*

| **SOW gate**             | **Week** | **Date**    | **Passes when**                                                                     | **Proposed name** |
|-----------------------|----------|----------|----------------------------------------------------------|-------------------|
| G1 Baseline              | 2        | 13 Nov 2026 | Deliverables 1 to 3 approved; targets confirmed against the baseline                | M1                |
| G2 Keel released         | 6        | 11 Dec 2026 | Keel released; DT-02 at 80% or higher, DT-03, DT-05 and DT-08 at 100%               | M2                |
| G3 Services live in test | 9        | 1 Jan 2027  | HR 360 answers gold-set questions end to end; RT-01 at 100% in test                 | M3                |
| G4 Proof of capability   | 12       | 22 Jan 2027 | Five scripted scenarios pass live; after report shows targets met or gaps explained | M4                |

Sources: Guide Appendix D, Section 10.2 (SOW). Dates are computed from the week numbers. The gate names collide with v5.0's G0 to G3, so renaming the SOW gates M1 to M4 is proposed (D21). Week 9 ends inside the pause, so either the pause excludes MVP1 or M3 moves.

| **Phase**                        | **Scope**                                                                                                                              | **Exit evidence**                                                                       | **Origin**     |
|---------------|---------------------------------------------------|---------------------------------------|--------------|
| 0 Shadow mode                    | Context Engine beside the hard-wired Compass and HR 360 answers on the gold set                                                        | Agreement, RT-01, RT-02, RT-10 reported at M3 and M4                                    | Proposed       |
| 1 Benefits and retirement (MVP1) | Twelve personas; 40 SSOT items; services unchanged from the guide plus six HR 360 services; five scripted scenarios and a breaker trip | Proof of capability at M4: the Section 8 targets met or gaps explained                  | SOW            |
| 2 Pilot lane                     | Benefits lane under the v5.0 pilot: customer lexicon, tenant terms, isolation tests                                                    | G1 8 Mar 2027: zero customer-driven triples in the core, zero cross-tenant results      | Proposed; v5.0 |
| 3 Analytics lane                 | Visier projections live; Vee pattern B, then C′ for governed metrics and C for exploration; metric parity tests                                                                    | G2 3 May 2027: pilot vocabularies live in Visier with parity and reconcile checks clean | Proposed; v5.0 |
| 4 Content assets and Compass     | Nexus, Premier and Sales Coach described as Digital Assets; Compass on the same front doors                                            | G3 24 May 2027: second customer onboarded with no core change                           | Proposed; v5.0 |

*Amended in 7.0 and 7.1:* shadow mode also baselines first-pass yield per gate (SU-01). A decision-holon phase follows M4 for consequence classes K0 to K2 only. The move of governed questions from Cortex Agents to the fabric follows its own roadmap, gates F1 to F4 in section 16.25, where IT decides each step.

### 16.25 Phased adoption with IT: replacing piece by piece

Added in version 7.1. The fabric replaces the Cortex Agents orchestrator for governed questions one question type at a time, never all at once. Each step starts with the smallest, most deterministic piece, runs both paths side by side on the same questions, and moves a question type only when the measurements support it. IT makes every move decision. The result for IT is evidence, not a reversal of a platform choice, and the decision stays with IT at every step.

![](media/fig27.png){width="5.833333333333333in" height="3.3004in"}

*Figure 27. Phased adoption. Each question type keeps its Cortex Agents path until IT moves it at a gate; exploratory analysis stays on Cortex Agents throughout. Dates are proposed.*

#### Principles

1. **Replace piece by piece.** One question type at a time, starting with governed metrics, where the fabric's advantage is easiest to test: the answer is the result of compiled metric SQL against a semantic view, so both paths can be compared exactly.
2. **Everything else stays where it is.** While a question type is being tested, and for every type not yet moved, Cortex Agents keep serving users as they do today.
3. **Evidence before change.** Both paths answer the same questions under the same persona roles against the same semantic views, and are measured the same way. No question type moves on argument alone.
4. **IT decides.** At each gate IT decides, per question type, whether it moves, stays or is tested again. The architecture team supplies the fabric path and the measurements; the governance council records the decision.
5. **Reversible.** The serving path per question type is a configuration item (an SSOT parameter owned by IT), so moving or reverting a type is a configuration change, not a release. A moved type that degrades under SPC returns to Cortex Agents until the cause is fixed.
6. **Exploratory analysis stays on Cortex Agents.** Open-ended analysis (class C7) is where a planning model adds value. It is not a candidate at any gate. Its results stay a lower trust class, and an exploratory agent that needs a governed decision calls invoke-decision (Figure 25).

#### Step 1: governed metrics only

The fabric runs the compiled metric SQL against the semantic views, under the asking persona's SKL\_P\_ role, for questions that resolve to a published metric (analytics lane, classes C1 and C2 with a metric card). Cortex Agents keep serving everything else: content and policy questions, rules and eligibility, clarification, multi-turn sessions, decisions, Vee and exploratory analysis.

| Prerequisite | Owner | Done when |
|------------------------------|------------------------|----------------------------------------------|
| Semantic views for the MVP1 metrics compiled from an SKL release | Architecture, with IT data platform | Parity tests pass (17.5 stage 3); read-back clean |
| Persona roles on every fabric query | IT security, with architecture | SU-13 at 100% in test |
| Interactive warehouse for fabric queries | IT data platform | Multi-cluster warehouse sized; result cache in use |
| Cost attribution by path | IT data platform | Query tags separate native and fabric warehouse credits, Cortex token use and Search |
| Gold set labelled by question type and path | Domain SMEs | Every gold-set question carries its question type and expected answer |
| Serving switch per question type | IT, with architecture | SSOT parameter in place; default "native" for every type |

#### Step 2: run both side by side

During a side-by-side run, Compass sends each turn of the type under test to its serving path, which stays Cortex Agents by default, and a copy to the other path, which answers in shadow. Users see only the serving path's answer. The gold set runs through both paths at least weekly. The run lasts at least four weeks, or until each question type under test has enough cases that the 95% Wilson interval on agreement is narrower than the difference IT says matters.

| Measure | How it is measured on both paths | Measure ID |
|------------------------------|------------------------------------------------------------|--------------|
| Latency | 95th percentile end to end, and per worker call; against RT-14 (2 s search, 8 s assembled answer) | RT-14, SU-10 |
| First-pass yield | Share of answers released with no retry, regeneration, correction or reviewer change | SU-01, SU-14 |
| Cost per resolved conversation | Warehouse credits, Cortex and model tokens and Search cost, divided by conversations resolved without hand-off | SU-11 |
| Answer agreement on the gold set | Each path's accuracy against the expected answer; every disagreement between paths adjudicated by an SME | SU-12, RT-06 |
| Hard gates (both paths) | Entitlement violations; queries under a persona role; ungrounded releases | RT-10 = 0, SU-13 = 100%, SU-05 = 0 |

#### Step 3: decide at a gate

At each gate the measurements are presented per question type, with their intervals and n, and IT decides. The proposed criteria for moving a type are below; IT confirms or changes them before gate F1.

| Criterion | Proposed threshold to move a question type |
|------------------------------|------------------------------------------------------------|
| Answer agreement and accuracy | Fabric accuracy on the gold set no lower than native; every disagreement adjudicated; no error class on the fabric path that the native path does not have |
| Latency | Fabric 95th percentile within RT-14 and no more than 10% above native |
| First-pass yield | Fabric no lower than native (SU-14) |
| Cost per resolved conversation | Fabric no higher than native (SU-11) |
| Hard gates | Met on both paths throughout the run |

The outcomes at a gate are: **move** (the serving switch for that type changes to the fabric; the native path stays available as the fallback), **stay** (no change; the reason is recorded), or **test again** (a longer or changed run, for example after a fix). A move is reviewed again at the next gate.

#### Gates and candidate question types

| Gate | Proposed date | Question types tested | Stays on Cortex Agents |
|----------|------------------|------------------------------------------|------------------------------------------|
| F1 | 8 Mar 2027 (with delivery gate G1) | Governed metrics (C1, C2 in the analytics lane) | Everything else |
| F2 | 3 May 2027 (with G2) | Governed rules answers: eligibility and policy answered through decision-api with citations | Content, sessions, decisions, exploration |
| F3 | 24 May 2027 (with G3) | Multi-domain and session-bound governed questions (C3, C6) | Decisions, exploration |
| F4 | Set by IT at F3 | Decisions for consequence classes K0 to K2 (case holons) | K3 and K4 stay held for a person; exploration |
| None | Not a candidate | Exploratory analysis (C7) | Always on Cortex Agents and Cortex Analyst |

The side-by-side run for F1 is proposed from 1 February to 5 March 2027, after the HR 360 proof of capability (M4, 22 January 2027). Each later run starts after the gate before it. All dates are proposed; IT sets them.

#### Roles

| Role | Responsibility |
|------------------------------|------------------------------------------------------------|
| IT architecture lead | Decides at every gate; owns the serving switch and the criteria |
| IT data platform | Warehouses, roles, query tags and the Cortex Agents path |
| Semantic architecture | The fabric path, compiled views, the measurement pack for each gate |
| Domain SMEs | Gold-set answers; adjudication of every disagreement |
| Governance council | Records each gate decision in the decision register (D49) |

## 17. Downstream integration: the SKL as provider

Added in version 6.2 from the SKL Downstream Integration paper (16 November 2026). The SKL is the provider of meaning, metrics and personas, and serves the rules and calculations that the SSOT authors (D51). Snowflake, dbt, Cortex and LangSmith are consumers. They receive generated projections through CI/CD, change notices through a message broker and on-demand answers through the semantic services facade. Nothing is authored in a consumer, and every generated object can be rebuilt from an SKL release.

**Compass, the fabric and Snowflake.** Compass is the experience. Its governed questions run as holons on the semantic architecture fabric, and Snowflake executes them close to the data: compiled metric SQL on semantic views, Cortex Search for retrieval, Cortex Analyst for exploratory questions only (16.13, D46). Cortex Agents remain for analysts' exploratory self-service. This is the target state; until IT moves a question type at a gate, Cortex Agents keep serving it (16.25). This section describes what the SKL supplies to Snowflake and the other consumers and how it keeps the result governed. (Corrected in 7.1; 6.2 stated that Compass is the agentic fabric built with Snowflake Cortex.)

### 17.1 Five decisions

1.  **Author in the SKL, compile for consumers.** Semantic views, access policies, agent instructions and evaluation datasets are build outputs of an SKL release.
2.  **Metrics are written against validated semantic terms.** Physical columns appear only in per-platform bindings, never in a metric.
3.  **Three distribution paths.** A CI/CD release train for static projections, broker events for change notification, and facade calls for anything resolved at request time.
4.  **One door for change.** Consumers propose changes through a Change Request service. Only an approved KGCL change updates the graph.
5.  **Persona is an SKL concept.** Snowflake receives it as roles, grants, policies and agent instructions through a Persona service.

Assumptions in the paper: the graph store is GraphDB; Microsoft Copilot is the channel in front of Cortex Agents; model calls pass through an LLM mesh; LangSmith is used for tracing and evaluation only; the broker is Kafka-compatible with a webhook adapter. dbt MetricFlow is an open, vendor-neutral way to hold metrics, but it cannot hold rules or personas, so it is a compile target and not the source. OSI YAML is an export format, not the source.

### 17.2 Target architecture

The graph is reached only through the semantic services facade, and the facade reaches consumers by exactly three paths: push (release train), notify (broker) and pull (facade at request time). Everything consumers learn or want changed returns through the same facade as a change request or as evidence.

| **Consumer**               | **What the SKL generates for it**                                                                                | **Path**         |
|-------------------------|------------------------------------------------------------------------------|-----------------|
| Snowflake (semantic layer) | Semantic view DDL, row-access and masking policies, roles and grants, entitlement tables, Cortex Search metadata | CI/CD            |
| Cortex Agents (exploratory self-service) | Agent specifications, generated instructions and profile, run-time tools that call the facade, including invoke-decision | CI/CD and pull   |
| dbt                        | Metric definitions compiled from the neutral metric specification                                                | CI/CD            |
| LangSmith                  | Evaluation datasets and prompts; traces return as evidence                                                       | CI/CD and events |
| Visier (second target)     | Dimension members and calculations compiled from the same release                                                | CI/CD            |
| LLM mesh                   | Persona-to-model entitlements and redaction rules                                                                | CI/CD            |

### 17.3 Ten services behind one facade

| **Service**             | **Direction**     | **Mode**     | **What it carries**                                                                                                  |
|----------------------|--------------------|----------------|-------------------------------------------------------------|
| Admission               | Inbound           | Batch, event | Customer documentation, handbooks, content and data feeds; vocabulary extensions for operations review               |
| Change request          | Inbound           | API, event   | Proposals from consumers and from the operations screens; KGCL change record                                         |
| Evidence                | Inbound           | OTLP, event  | Traces, decisions, evaluation scores, drift reports (OpenTelemetry, PROV-O)                                          |
| Binding                 | Processing        | Internal     | Semantic term to physical column, one binding set per platform                                                       |
| Projection              | Processing        | Push         | A compiler per target and the signed release manifest                                                                |
| Definition              | Outbound          | Pull, push   | Terms, preferred and alternate labels, definitions and hierarchies, all by URI (REST, GraphQL, MCP; SKOS as JSON-LD) |
| Metric and calculation  | Outbound          | Pull, push   | Metric expressions over term URIs, grain, filters, version                                                           |
| Rule and policy         | Outbound          | Pull, push   | LKIF norms, SHACL constraints, effective dates; policy answers for a context; compiled Rego and SQL policies         |
| Persona and entitlement | Outbound          | Pull, push   | Personas, jobs, entitlements, autonomy level, assignments                                                            |
| Evaluation              | Outbound, inbound | Push, event  | MTBH dimensions, thresholds and golden question sets out; scores back                                                |

The facade is the outbound form of the services in section 9 and of the Context Engine in section 16; these ten are the consumer-facing view of them, not a thirteenth baseline service. Push means the release train delivers a compiled artifact. Pull means the consumer calls the facade at request time and gets the version effective for its context.

**Added in 7.0.** An eleventh group, the invocation services (open-session, resume-session, submit-turn, invoke-decision, decision-status, authorize-action, report-event, submit-evidence), sits behind the same facade; section 16.13 specifies it.

### 17.4 Channel, model gateway and federated orchestration

Copilot stays as the channel, model calls go through an LLM mesh, and LangSmith is limited to tracing and evaluation. Orchestration is federated across six tiers. The SKL does not run a consumer's own agent loop, and it supplies every tier with the same meaning, policy and persona; governed session, decision and stream holons run on the semantic architecture fabric (16.13).

| **Tier**                             | **Product**                  | **Owns**                                                           | **What the SKL supplies**                                                                    |
|------------------------------|--------------------|------------------------------|----------------------------------------|
| Channel                              | Microsoft 365 Copilot, Teams | User session and intent routing                                    | The signed-in user's persona; generated agent descriptions so routing matches governed scope |
| Semantic and governance services     | SKL facade                   | Meaning, policy answers, persona resolution, evidence              | Provider for all other tiers                                                                 |
| Model gateway                        | LLM mesh                     | Model routing, credentials, prompt-level guardrails, cost tracking | Persona-to-model entitlements; redaction rules compiled from SKL sensitivity tags            |
| Governed holons | Semantic architecture fabric | Sessions, decisions, holds, verdicts and learning | Hosts them; consumers call the invocation services |
| Execution layer | Snowflake semantic views and Cortex Search; Cortex Analyst for exploration | Queries close to the data, run under the persona's role | Compiled metric SQL, semantic views, access policies, search metadata |
| Exploratory self-service | Snowflake Cortex Agents | Analysts' text to SQL, search and tool calls | Semantic views, access policies, agent specifications, run-time tools |
| Sub-orchestration, only where needed | LangGraph                    | One multi-step workflow outside Snowflake                          | SKL tools as explicit steps; never the top-level router                                      |

Three consequences:

-   **How Copilot reaches Cortex decides whether the SKL is in the request path.** With Snowflake's native Teams and Copilot integration, Copilot talks to the agent directly and the SKL governs through compiled projections and the tools the agent calls. With a Copilot Studio agent that uses the Cortex agent as an MCP tool, the Studio agent can call the SKL policy-answer service first. Use the Studio pattern where a policy check or a Simplex hold is required, and the native pattern for analytics questions.
-   **The mesh is a new consumer.** The Persona service projects model entitlements and redaction rules to it, and the release train gains a mesh target. Mesh guardrails govern prompts and responses; the SKL governs meaning. The mesh is also the natural place to attach MTBH scoring to every response.
-   **Trace context has to cross every hop.** A W3C trace id passes from channel to facade to mesh to Cortex. Where a hop does not forward headers, the facade issues a correlation id carried in the request. The Evidence service stays the system of record; LangSmith is the shared view of the same spans.

Two limits to check: Cortex Agents choose and call their orchestration model inside Snowflake, so the mesh may govern only model calls made outside Cortex; and the reference to a "Snowflake Cortex AI Gateway" in the source threads is unverified, so confirm which product implements the mesh.

### 17.5 Metrics bound to terms, and the release train

A metric is defined once against term URIs. A separate binding says where each term lives on each platform, and the compiler joins the two. Moving platforms means writing new bindings, not new metrics.

| **SKL element**                                                          | **Snowflake semantic view element**              |
|----------------------------------------------------|--------------------------------------------------------------------|
| Preferred label                                                          | Dimension, fact or metric name                   |
| Alternate labels (Insperity set and customer set, kept apart in the SKL) | `WITH SYNONYMS`, merged per view at compile time |
| Definition, URI and version                                              | `COMMENT`                                        |
| Metric expression plus binding                                           | `METRICS` expression in ANSI SQL                 |
| Golden questions with expected SQL                                       | Verified queries                                 |
| Usage guidance for the model                                             | `AI_SQL_GENERATION` instructions                 |

Four rules make the guarantee real. Validation rejects any metric expression that contains a physical name. A metric whose terms lack a binding on a target is not published there, and the release report says so. Expressions compile to ANSI SQL by default, and a Snowflake-dialect expression is a flagged exception in the release manifest. After each deploy the pipeline reads the view back and compares it with what it generated; any difference fails the release.

Each SKL release runs the same eight stages:

| **Stage** | **Name**                 | **What happens**                                                                                                                                                            |
|-----------|--------------------------------|----------------------------------------------------------------------------|
| 1         | Tag                      | Approved KGCL changes form a release candidate with a manifest of every URI and version that changed                                                                        |
| 2         | Validate                 | SHACL shapes, metric-to-term references and binding completeness for each target                                                                                            |
| 3         | Compile                  | OSI YAML, semantic view DDL, row-access and masking policies, role grants, entitlement tables, agent specifications, Cortex Search metadata, LangSmith datasets and prompts |
| 4         | Contract-test            | ANSI SQL lint, dialect exceptions listed, projection size within platform limits                                                                                            |
| 5         | Deploy to non-production | A dedicated deploy role owns the `SKL_PUB` schemas; no other role can create or alter objects there                                                                         |
| 6         | Evaluate                 | The gold and red-team sets run through submit-turn on the fabric against non-production workers; MTBH, the escape rate and probe potency gate promotion (16.15); the run is recorded as a LangSmith experiment and in the Evidence service                    |
| 7         | Promote and verify       | Deploy to production, read back every generated object, fail on any difference                                                                                              |
| 8         | Announce                 | Publish the release and deployment events                                                                                                                                   |

A nightly drift job repeats the read-back. A difference means someone or something edited a projection in place, for example an accepted Semantic View Autopilot suggestion. The job raises a drift event and opens a change request, so the edit is either adopted properly or overwritten. Semantic views have size and join limits, so design one view per domain or persona and confirm current limits in the account.

### 17.6 Broker events, on-demand pull and change requests

**Broker (notify).** Events announce what changed; consumers pull the content by URI and version.

| **Topic**                                                                           | **Emitted when**                       | **Consumer action**                     |
|---------------------------------------------------------------|-----------------------------|----------------------------|
| `skl.release.published`                                                             | A release is promoted                  | Target pipelines start                  |
| `skl.term.changed`, `skl.metric.changed`, `skl.rule.changed`, `skl.persona.changed` | An approved change takes a new version | Pull the new version; invalidate caches |
| `skl.projection.deployed`                                                           | A target deploy is verified            | Downstream refresh                      |
| `skl.projection.drift-detected`                                                     | Read-back differs from generated       | Steward review; change request opened   |
| `skl.change-request.submitted`, `.decided`                                          | A proposal moves through governance    | Requester and affected owners notified  |
| `skl.evaluation.completed`                                                          | An MTBH run finishes                   | Gate decision                           |

Design rules: notify then pull (an event carries URI, version, release and effective date, never the definition, so access control always applies); a CloudEvents envelope on every topic with the same payload by webhook for consumers that cannot read the broker; a transactional outbox so the graph commit and the event cannot disagree; ordering per entity by keying on the URI, with idempotent consumers on URI plus version; and future-dated changes announced ahead with `effectiveFrom`.

**On-demand pull.** Four things are resolved at request time: a policy answer for a specific context, a persona's effective entitlements, a term lookup by an agent, and metric SQL for a target that has no compiled view. Cortex Agents reach these through custom tools, which are stored procedures that call the facade. If Snowflake cannot make outbound calls to the SKL, the fallback is read-only lookup tables that the release train publishes into `SKL_PUB` (definitions, a rule index, entitlements), which the same tools query locally. In 7.0 decision invocation joins on-demand pull (invoke-decision, 16.13). Snowflake outbound access is needed only for exploratory Cortex agents that invoke decisions; the governed path runs from the fabric into Snowflake (D46).

**Upstream change requests.** A consumer never edits meaning; it submits a proposal that names semantic terms, and governance decides. The same service sits behind the operations editing screens, so there is one door. Supported kinds are term.create, term.update, altLabel.add, metric.create, metric.update, rule.update, binding.update and persona.update. The flow is: authenticate with an OIDC token from Entra, with the persona resolved by the Persona service; validate synchronously (schema, URIs exist at the base version, the expression parses and references only term URIs, SHACL passes); record the proposal as a draft KGCL change and publish a submitted event; attach an impact assessment; route (alternate-label additions and binding fixes to a steward fast path, term, metric, rule and persona changes to the Semantic Governance Council); then decide and release. Proposals come from Snowflake drift, from LangSmith failed evaluations and reviewer annotations, from Visier and BI users, and from the operations screens.

### 17.7 Persona: SKL as provider, Snowflake as consumer

Persona is defined once in the SKL. A Snowflake role and a Cortex agent's instructions are two generated projections of it, and neither is a place to author it. The persona model is the one in sections 8.3 and 8.3A; this section covers how it lands in Snowflake.

| **SKL element**                                                | **Snowflake artifact**                                                            | **Path**                        |
|----------------------------------------------|----------------------------------------------------|----------------------|
| Persona                                                        | Account role in a reserved `SKL_P_` namespace                                     | CI/CD                           |
| Assignment                                                     | Role membership, provisioned from Entra groups by SCIM                            | Identity sync                   |
| Entitlement to terms and metrics                               | A semantic view per persona or domain, and SELECT grants on it                    | CI/CD                           |
| Entitlement to tenants and rows                                | An entitlement table in `SKL_PUB` plus generated row-access policies that read it | CI/CD; table refreshed on event |
| Sensitive-attribute rules                                      | Tag-based masking policies                                                        | CI/CD                           |
| Right to use an agent or tool                                  | USAGE grants on agents, search services and the MCP server                        | CI/CD                           |
| Agent persona                                                  | Generated instructions and profile in the agent specification                     | CI/CD                           |
| Vocabulary profile                                             | Synonyms in that persona's semantic view                                          | CI/CD                           |
| Purpose, co-employment allocation, autonomy level, obligations | No Snowflake equivalent: the agent calls persona-resolve as a tool before acting  | Pull                            |

Three rules keep Snowflake a consumer. Only `SKL_P_` roles may hold grants on `SKL_PUB` objects, and the drift job checks this. Nobody grants or edits those roles by hand; a persona change is a change request. The same persona compiles to Visier, Workday and Copilot access, so a person's reach is consistent across platforms.

**One dependency to design for.** Snowflake authorizes a query from the caller's role. For REST calls that is the `X-Snowflake-Role` header, or the user's default role when the header is absent. In 7.0 the fabric, not the Compass front end, sets the persona's role on every query it runs (16.13, SU-13); otherwise users with several personas run under the wrong one.

### 17.8 LangSmith and vendor independence

LangSmith runs tests and shows traces; the SKL decides what correct means and keeps the audit record. Tracing goes to LangSmith and, by a second OpenTelemetry exporter, to the Evidence service. Evaluation datasets, MTBH thresholds and golden question sets are pushed by the release train and scores come back as events. Prompt templates are generated from the SKL and hand edits are caught by the drift job. Each failed answer becomes a change request with its trace. Orchestration is out of scope except for LangGraph as a sub-orchestrator for one workflow. Every span carries `skl.release`, `skl.rule.uri`, `skl.persona` and a hashed tenant id, so a trace can be joined to governance. Settle before traces flow whether LangSmith runs as SaaS or self-hosted, because traces contain employee and client data, and how long it retains traces compared with CPEO and SOC evidence periods.

| **Asset**                                                  | **Authored in** | **Appears in vendors as**                                   | **Rebuilt from the SKL**        |
|------------------------------------|---------------------|--------------------------------------|--------------------------|
| Terms, definitions, hierarchies                            | SKL             | Semantic view names, comments, synonyms; Visier definitions | Yes                             |
| Metric and calculation logic                               | SKL             | `METRICS` expressions; Visier calculations                  | Yes                             |
| Rules and policy                                           | SKL             | Row-access and masking policies; Rego                       | Yes                             |
| Personas and entitlements                                  | SKL             | Roles, grants, entitlement table, agent instructions        | Yes                             |
| Golden questions and MTBH thresholds                       | SKL             | Verified queries; LangSmith datasets                        | Yes                             |
| Bindings                                                   | SKL             | Used at compile time only                                   | Not applicable                  |
| Agent orchestration, search indexes, compute, trace viewer | Vendor          | Native runtime                                              | No: accepted runtime dependency |

Five controls are checked at every phase gate: a regeneration test (drop the `SKL_PUB` schemas in non-production, rebuild from the release and pass the evaluation set); a second target (compile the same release for Visier, proving the definitions are not Snowflake-shaped); a portability report (each release counts its Snowflake-only constructs); exclusive ownership (only the deploy role writes generated objects, and Autopilot output and manual edits are proposals); and open interchange (OSI YAML is produced on every release as a neutral export; Snowflake's OSI import is still in preview, so the direct DDL compiler remains the primary path).

### 17.9 Increments, open items and risks

Six increments, each ending in something a consumer can use:

1.  **Vertical slice.** One domain with about ten terms and three metrics, bindings for Snowflake, the semantic view compiler and the read-back check, triggered by hand.
2.  **Release train and broker.** The eight stages, the event topics, the outbox and the nightly drift job.
3.  **Persona service v1.** The persona model, then roles, grants, the entitlement table and generated agent instructions for one agent.
4.  **Change request service.** The API, validation, routing, and automatic intake from drift and Autopilot.
5.  **LangSmith.** Dual trace export, MTBH datasets from the release train and the evaluation gate.
6.  **Run-time tools and second target.** Policy-answer and persona-resolve tools for Cortex agents; the same release compiled for Visier.

Open items from the paper, not yet in the decision register of section 13:

-   Which product implements the LLM mesh, and whether Cortex Agents' own model calls can be routed through it.
-   Which Copilot-to-Cortex pattern applies to each use case: native integration, or Copilot Studio with the agent as an MCP tool.
-   Whether Copilot and Cortex forward trace context headers, or a correlation id is needed.
-   LangSmith as SaaS or self-hosted, and trace retention.
-   Whether Snowflake may call out to the SKL facade; if not, run-time tools read published lookup tables.
-   Broker product and operating team.
-   Whether Semantic View Autopilot is enabled, and who owns the semantic views that exist today.
-   The skills ontology (ESCO mapping) stays out of scope until its handling is decided.

Risks, with the control for each:

| **Risk**                                                                                  | **Control**                                                                                   |
|--------------------------------------------------------------|----------------------------------------------------------|
| Two sources of truth: if in-place edits are tolerated once, they multiply                 | The exclusive deploy role and the nightly drift job, built in increments 1 and 2              |
| Agents answer policy questions from data alone, because semantic views cannot carry rules | Golden questions that fail without the rule tool                                              |
| Wrong persona at run time: a missing role header falls back to the user's default role    | The fabric sets the persona's role on every query, and exploratory agents set `X-Snowflake-Role`; test multi-persona users in the evaluation set |
| Preview features: OSI import and some agent capabilities may change                       | Nothing on the critical path depends on them; the DDL compiler stays primary                  |

## 18. Semantic Architecture Ecosystem: meta-model and governance graph

Added in version 7.2. This document hosts the [Semantic Architecture Ecosystem](https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2) (SAE), the meta-architecture that keeps five architectures consistent: this one, the Requirements Engineering Architecture, the Governance Architecture (the logic SSOT), the Target Operating Model and the Engineering Realization Architecture. The SAE document (version 1.1, 12 December 2026) states the rules; this section states how the semantic layer implements them. It owns the model of how the architectures relate, not the decisions made with it.

![](media/fig28.png){width="5.833333333333333in" height="4.3837in"}

*Figure 28. The ecosystem: 4 publishing architectures, 1 meta-architecture hosted here, 1 realization layer*

Read the figure top to bottom. The four architectures release artifacts in their own stores; the meta-architecture, built in the semantic layer, pins their versions and walks impact across them; the Engineering Realization Architecture builds from pinned versions; findings and measures from production return to the governance graph.

### 18.1 Boundary

| **Held in this document and the semantic layer** | **Held elsewhere** |
|--------------------------------------------------|--------------------------------------------------|
| The meta-model ontology, the authority map and the pillar scheme | The cross-architecture rules: the SAE document |
| The governance graph: artifact headers, edges, impact sets and meta-check results | Each member's own content: its own store |
| The impact walk and the meta-checks, as services | Approval of a change: Governance's authority matrix (DEC-01) |
| Policy concepts and their lineage to source clauses | Policy logic: SSOT rule, constraint, logic and calculation items |
| Measure identity: what each measure means | Measure templates and formulas: SSOT calculation items |
| Owner roles, as IRIs | People assigned to roles: the Target Operating Model |

### 18.2 Meta-model

The meta-model is a core ontology (illustrative name `ontology-core-sea`, under 6.3) with BFO lineage, like every core primitive. The prefix `sea:` below is illustrative.

| **Class or property** | **Meaning** |
|-----------------------|--------------------------------------------------|
| `sea:MemberArchitecture` | One of the five member architectures |
| `sea:ArtifactType` | A type of governed artifact; `sea:ownedBy` exactly one member |
| `sea:Artifact` | Any governed artifact; carries the common header of SAE section 7 |
| `sea:Edge` | A typed, versioned link from one artifact to a released version of another; subtypes `sea:Breaks`, `sea:RequiresReview`, `sea:Informs` and `sea:Realizes` |
| `sea:LifecycleState` | The five meta-lifecycle states; each member state links to one with `sea:mapsToMetaState` |
| `sea:ImpactSet` | The result of one impact walk: artifacts, owner roles, edges and required actions |
| `sea:MetaCheckResult` | The outcome of one meta-check on one release |

The common header is a SHACL shape on `sea:Artifact`; a released artifact that fails it fails its release (SAE MC-02).

### 18.3 Governance graph and repository

The governance graph lives in its own repository, `sae-governance`, environment-neutral like the repositories of 6.4, and uses the same graph classes: a current release, a version graph per SAE release, a draft graph per change, a simulation graph per impact run, append-only change records and the catalog (D52).

-   It holds headers, edges, impact sets and check results only. Member artifacts are referenced by IRI and version; their content stays in each member's store.
-   A pinned snapshot (the REG's SKL and SSOT snapshots per baseline) stays in the member that pins it; the governance graph records the pin as an edge.
-   The authority map and the governance pillars are SKOS concept schemes held as core taxonomies (illustrative names `taxonomy-core-sea-authority` and `taxonomy-core-governance-pillars`). No asset type is added (invariant 7, naming rule 2).

### 18.4 Authority map

Each member architecture and each artifact type is a concept in the authority scheme. A SHACL shape requires exactly one `sea:ownedBy` per artifact type, and meta-check MC-01 fails any artifact asserted by a member that does not own its type. Owner roles are IRIs; the Target Operating Model assigns the people who hold them.

### 18.5 Policy lineage, crosswalks and measure identity

-   **Policy concepts.** A policy is a concept in a core or domain vocabulary. Its instances link to each other with typed relations (derives from, implements, refines, supersedes, conflicts with, preempts, displaces) and record jurisdiction and level.
-   **Clause-level sources.** Each source (a regulation, standard, discipline body of knowledge or internal policy) and each cited clause is a concept with its citation. A policy instance links to the clause it rests on, not to the whole source, so an amendment reaches only what depends on that clause (D54).
-   **Policy to logic.** A policy concept links to the SSOT items that implement it, by item IRI and version (for example `gov:implementedBy`). One query then answers what implements a policy, where it is enforced and whether it passes (D51).
-   **Crosswalks.** Mappings between overlapping sources are mapping assets with the match relations of 7.4 and the allowed edges of invariant 4. They default to `skos:closeMatch`; `skos:exactMatch` needs sign-off from the domain SME and the semantic architect, and every mapping records its reviewer (D54).
-   **Measure identity.** Each measure (for example G-D1, critical data elements with a named owner) is a concept in a core vocabulary. Its template and binding are SSOT calculation items, referenced by IRI and version.
-   **Pillars.** Every SSOT item and measure carries one of the five governance pillars (data, analytics, semantics, AI, decisions) from the pillar scheme. The TOM measures are a separate family, not a sixth pillar.

### 18.6 SKL states in the meta-lifecycle

| **SAE meta-lifecycle** | **SKL asset state** |
|------------------------|--------------------------------------------------|
| Draft | Authored in a draft graph (6.4) |
| Candidate | In review (9.1, Review service) |
| Released | Published in the current release, with a permanent version graph |
| Deprecated | Superseded: `supersededBy` names the replacement (invariant 1) |
| Retired | Retired under naming rule 5 after its sunset date; its version graphs stay |

### 18.7 Impact walk

The impact walk extends the Release service's impact analysis (the impact-agent of the agent catalog) and the simulation impact view of 9.4 from SKL changes to changes in all five SAE members (D53).

1.  **Input.** A change record (KGCL) naming the changed artifact and its declared severity.
2.  **Severity.** The diff confirms major, minor or patch; a mismatch with the declared severity fails the run.
3.  **Walk.** The service follows typed edges in the governance graph, across members and through realizes edges to running components, in a simulation graph that writes nothing to a current or version graph.
4.  **Result.** An impact set: each reached artifact, its owner role, the edge type and the required action from SAE section 10.2.
5.  **Observe.** After release, telemetry compares the predicted impact set with observed effects; an effect on something not in the set becomes a change request to add the missing edge.

The impact walk follows the five service rules of 9.1. Like the conversation services, it is not counted among the twelve baseline services.

### 18.8 Meta-checks

The SAE meta-checks MC-01 to MC-12 run on every member release, this document's included. Header, single authority, crosswalk review and namespace purity are SHACL shapes; closure to a source, orphans, retired and deprecated references, pinned versions and the realization chain are SPARQL queries over the governance graph; the verdict source (MC-09) and self-governance (MC-12) read build and approval records. The Release service runs them beside the orphan checks of invariant 6, which stay in force.

### 18.9 Self-governance

This document is both the host of the meta-model and one of the five members it governs. Changes to section 18, the meta-model or the governance graph's shapes therefore go through Governance's authority matrix, not semantic review alone, and meta-check MC-12 fails a release that skipped it (D50).

## Addendum A. Service contract

This addendum specifies the contract of the conversation services. It follows the five shared rules of v5.0 Section 9.1: each request carries caller identity and tenant context; a policy decision is logged before any read or write; graph access is parameterized and no service accepts a raw query; each service emits events for request, decision, outcome and duration; the contract is versioned and changing it is a governed change.

**Amended in 7.0.** A.1 is extended by the invocation services (16.13) and by the circuit breaker as a separate service (16.6). A.2 is superseded by the state envelope (16.5) and kept as a worked example of scenario D1. The reference engine is in 16.12.

### A.1 Services and agents

| **Name**                                                               | **Kind** | **Does**                                                                                                                                                      | **Origin** |
|-------------------------------------------|--------------|---------------------------------------------------|-----------|
| `outbound-orchestration-agent`                                         | Agent    | Chooses the route for each request; asks a clarifying question when Dr is above tolerance or more than one holon or job fits; serves released knowledge only. | Guide      |
| `resolve-persona`                                                      | Service  | Persona from the authenticated role.                                                                                                                          | Guide; SOW |
| `classify-intent`                                                      | Service  | Intent class; applies R-11 and R-12.                                                                                                                          | SOW        |
| `reverse-engineer-prompt`                                              | Service  | Intent, entities, terms, constraints.                                                                                                                         | Guide      |
| `map-to-holons`                                                        | Service  | Terms to concepts and holons; calls label resolution.                                                                                                         | Guide      |
| `map-to-jobs`                                                          | Service  | Job, step and outcome for the persona.                                                                                                                        | Guide      |
| `score-relevancy`                                                      | Service  | Dr and ambiguity left.                                                                                                                                        | Guide      |
| `assemble-context`, `rank-context`                                     | Services | Build and rank context within the token budget.                                                                                                               | Guide      |
| `decision-api`                                                         | Service  | Resolves SSOT rule and parameter versions (R-01 to R-14, K-01 to K-08); returns result, version and citation.                                                 | SOW        |
| `generate-answer`                                                      | Service  | Calls the model with the assembled context; returns search results or a clarifying question when degraded.                                                    | Guide      |
| `assemble-answer`                                                      | Service  | Builds the HR 360 answer from retrieved facts and decision results; attaches citations; enforces C-11.                                                        | SOW        |
| `audit-answer`                                                         | Service  | Rejects or flags answers that cite no governed terms.                                                                                                         | Guide      |
| `grounding-agent`                                                      | Agent    | Checks every claim in a draft against cited IRIs and sources; blocks or escalates ungrounded claims.                                                          | SOW        |
| `trip-circuit-breaker`                                                 | Service  | Stops or degrades answers in a domain when hallucination or grounding thresholds are breached.                                                                | SOW        |
| `record-answer`                                                        | Service  | Writes each answer's trace as PROV-O triples.                                                                                                                 | SOW        |
| `query-planning-agent`, `federation-agent`, `result-explanation-agent` | Agents   | Compass search: turn a question into a graph query using persona vocabulary, plan federation, explain each match.                                             | SOW        |

Two overlaps need one name (D24): `audit-answer` and `grounding-agent` both check an answer against governed sources, and `generate-answer` and `assemble-answer` both draft it. The v5.0 agent called RAG grounding is probably `grounding-agent` (Proposed).

### A.2 Request and context package

The schema below is proposed (Proposed). IRIs, identifiers and values are illustrative. The example is scenario D1 of the HR 360 statement of work, whose trace must show R-04, R-07, K-02 and K-05 with versions and the answer limited to the employee's own plan.

    // ConversationRequest (from the front door)
    {
      "request_id": "req-0001",
      "tenant_id": "t7f3a9c21",
      "identity": { "subject": "user-123", "role": "worksite-employee" },
      "channel": "hr360-agent",
      "prompt": "Am I eligible for the company 401(k) match, and when am I fully vested?"
    }

    // ContextPackage (from the context engine)
    {
      "request_id": "req-0001",
      "persona": "persona:worksite-employee",
      "intent": { "class": "eligibility", "advice_seeking": false, "escalation": false },
      "concepts": [
        { "span": "401(k) match", "concept": "benefits:employer-match",
          "scope": "domain-lexicon", "relation": "exact" },
        { "span": "fully vested", "concept": "benefits:vesting",
          "scope": "domain-lexicon", "relation": "close" }
      ],
      "job": { "job": "J22", "step": "check eligibility", "outcome": "know when I am vested" },
      "relevancy": { "dr": "within tolerance", "candidates_left": 0 },
      "entitlement": { "scope": "own-plan-only", "rule": "R-13" },
      "rules": [ "R-04", "R-07", "K-02", "K-05" ],          // each with its effective version
      "context_items": [
        { "kind": "content", "asset": "plan-document", "version": "plan-year-2026", "rank": 1 },
        { "kind": "rule-result", "source": "decision-api", "version": "ssot-release-n", "rank": 2 }
      ],
      "token_budget": { "limit": "model-dependent", "used": "within limit" }
    }

    // Clarifying response (instead of a package)
    {
      "request_id": "req-0002",
      "clarification": {
        "reason": "ambiguous-reading",
        "question": "Two readings fit. Which do you mean?",
        "options": [
          { "label": "Turnover rate for the HR department", "concept": "metric:turnover-rate" },
          { "label": "Number of HR employees who left", "concept": "metric:separation-count" }
        ]
      }
    }

### A.3 Degraded and error responses

| **Code**                         | **When**                                           | **Consumer receives**                     | **Logged**                     |
|---------------------------------------|-------------------------------|-----------------------------|---------------------|
| IDENTITY_MISSING, TENANT_MISSING | No authenticated identity or tenant                | Refusal                                   | Decision record                |
| AMBIGUOUS                        | Dr above tolerance or several holons or jobs fit   | Clarifying question with candidates       | Dr, candidates                 |
| NO_GOVERNED_SOURCE               | No source supports the answer                      | Search results or a clarifying question   | Cause                          |
| POLICY_ROUTE                     | R-12 escalation, or no published rule (PC-1, SG-1) | Routed to a person, or a reasoned decline | Rule ID or "no published rule" |
| VERDICT_HOLD                     | COMPLY or FREEZE                                   | Fallback message (text per D30)           | Verdict, distances             |
| POLICY_HALT                      | Guardrail breached                                 | Fallback message                          | Rule ID                        |
| BREAKER_TRIPPED                  | Domain tripped                                     | Fallback message for the domain           | Trip event                     |
| SOURCE_UNAVAILABLE               | Retrieval or graph unavailable                     | Degraded response                         | Cause                          |
| BUDGET_EXHAUSTED | A gate's retries or the holon's time budget run out | A clarifying question, a degraded answer or a hold; never an ungrounded answer | Gate, reason |
| CHILD_HELD | A child holon returned FREEZE | The answered parts, with the held part stated | Child trace ID |
| TRIGGER_REJECTED | An event from an unregistered source, or over a trigger rule's rate limit | Nothing; a triage item | Source, rule |
| ROLE_MISMATCH | A consumer's role header does not match the persona's projection | Refusal | Identity, role, persona |
| NOT_GOVERNED_METRIC | An analytics question has no governed metric (C7) | A Cortex Analyst figure marked as not a governed metric (COMPLY), or a decline | Question, worker |

### A.4 Event topics

| **Topic**                                   | **Published by**                 | **Consumed by**                                          | **Origin** |
|----------------------------------------|---------------------------------|---------------------------------|-------------|
| `knowledge.release.ontology.published.v1`   | Release pipeline                 | search-index, search-vector, query-planning-agent caches | SOW        |
| `knowledge.release.ssot.published.v1`       | SSOT pipeline                    | decision-api, assemble-answer                            | SOW        |
| `knowledge.answer.recorded.v1`              | record-answer                    | Measurement services, Operations Workbench               | SOW        |
| `knowledge.answer.flagged.v1`               | HR 360 feedback, grounding-agent | Run-time issue queue, feedback validation controls       | SOW        |
| `knowledge.breaker.tripped.v1`, `.reset.v1` | trip-circuit-breaker             | HR 360, SG Operations, Operations Workbench              | SOW        |
| `knowledge.context.resolved.v1`             | Context engine                   | Measurement services (Dr, clarification rate)            | Proposed   |
| `knowledge.context.clarified.v1`            | Context engine                   | Measurement services, review queue                       | Proposed   |
| `skl.worker.binding.changed` | Release pipeline | Tool-fit test holon (16.14) | Proposed |
| `skl.holon.completed`, `skl.holon.held`, `skl.holon.released` | Fabric | Consumers holding a session or decision handle | Proposed |
| `skl.trigger.rejected` | Trigger service | Triage, platform operators | Proposed |

## Addendum B. Policy and guardrail model

### B.1 SSOT rule record

Each rule, constraint, calculation and logic item is one record. The field set is proposed (Proposed), built from the SOW and the SSOT proposal.

| **Field**            | **Holds**                                                                                                                                                                |
|------------------------------|------------------------------------------------------------------------------------------|
| ID and type          | C (constraint), R (rule), K (calculation), L (logic), or a parameter; one stable ID                                                                                      |
| Statement            | The rule in controlled language, and its formal form (SHACL, decision table, formula)                                                                                    |
| Obligation sources   | The policy, standard, discipline, regulation, contract term or legal concern behind it; for legal concerns, which of privacy, disclosure, confidentiality or sensitivity |
| Classes and purposes | Sensitivity classes it governs; purposes it allows (for example Compliance, Analytics)                                                                                   |
| Applies to           | Personas, jobs, domains, tenants                                                                                                                                         |
| Effective period     | Effective from and to; parameters keep the version used by each answer                                                                                                   |
| Owner                | Accountable steward; approver; reviewer                                                                                                                                  |
| Test cases           | Given these inputs the result must be this; parity tests for metrics                                                                                                     |
| Compiled targets     | SHACL, decision table, OPA policy, search filter, directive text, data check                                                                                             |
| Status and version   | Proposed, in review, approved, published, deprecated; semantic version; release that carried it                                                                          |

### B.2 Disclosure matrix summary

Summary of the dispositions in the 179-question customer classification (Corpus). Confirm against the published matrix before use. The protected-characteristic term is proposed.

| **Class**                                                    | **Worker (own data)** | **Client manager**      | **Client owner or HR admin**     | **Third party**                           |
|-----------------------------------------|------------------|--------------------|---------------------|--------------------|
| C2 Confidential (for example turnover for the company)       | Deny                  | Allow, own team         | Allow                            | Deny                                      |
| C3 Restricted (for example pay data)                         | Own records           | Own reports, by purpose | Allow, by purpose                | Deny (CQ-118: a lender asks for a salary) |
| C4 Highly restricted (for example protected characteristics) | See matrix            | Deny                    | Deny, except a named regime role | Deny                                      |

Outcomes are Allow, Allow with conditions, Route to a person, and Deny. C1 is not summarized here.

### B.3 Example rule records

| **ID** | **Statement**                                                                                       | **Obligation sources**                                                               | **Status** |
|--------|------------------------------------------------------------|-------------------------------------|---------------|
| R-11   | A question classified as advice-seeking gets information plus a referral, never a recommendation.   | No-advice policy; fiduciary duty; answer ethics (Organizational Values domain slice) | SOW        |
| R-12   | Questions touching legal interpretation, disputes or personal financial hardship route to a person. | Escalation policy; legal norms                                                       | SOW        |
| R-13   | An employee sees only their own elections; a client administrator only their worksite.              | Entitlement scope; privacy and confidentiality (to be cited by the steward)          | SOW        |
| R-14   | Source precedence: plan document over SPD over FAQ over knowledge article when sources conflict.    | Plan documents are the legal source                                                  | SOW        |
| C-10   | A persona label never encodes a protected attribute.                                                | Privacy; non-discrimination (to be cited by the steward)                             | SOW        |
| C-11   | Every answer record cites at least one governed IRI and a source asset for every fact it states.    | Answer traceability; ISO/IEC 42001 and NIST AI RMF alignment (SOW Section 7.3)       | SOW        |
| PC-1   | Protected-characteristic questions in analytics: to be authored. Parameters in Section 16.19.        | To be cited by compliance and legal                                                  | Proposed   |
| SG-1   | Small-group suppression: to be authored. Threshold and scope per Section 16.19.                      | Privacy; confidentiality                                                             | Proposed   |

## Addendum C. Question corpora and worked examples

### C.1 The corpora

| **Corpus**                | **Size** | **What it holds**                                                                                                                       | **Use**                                                        |
|------------------|--------|-------------------------------------------------------------|---------------------------------|
| Compass content questions | 200      | Seller questions tagged by persona (BPA, BPC, BSA), topic, product and tool                                                             | Content lane gold-set stratum; terminology for lexicons        |
| Customer questions        | 179      | Each classified by sensitivity class, asker, purpose, disclosure outcome and PEO job                                                    | Draft source for the disclosure rules; persona and job anchors |
| Vee pre-beta questions    | 53       | Analytics and roster questions beside a list of 23 reports and a Field List                                                             | Analytics lane gold-set stratum; coverage gaps                 |
| HR 360 gold set           | 150      | SME-approved question and answer pairs for benefits and retirement, with a rubric; plus a sample of real de-identified HR 360 questions | Baseline in SOW Week 2; before and after measures              |
| HR 360 scenarios          | 5 + 1    | D1 to D5 scripted scenarios and an unscripted breaker trip                                                                              | Proof of capability at M4                                      |

Whether the HSGA 150-question gold set is the HR 360 set or a broader one is open (D23). The proposal is to keep the HR 360 set as the benefits stratum and add content and analytics strata drawn from the other corpora.

### C.2 Report and field coverage for analytics

-   The Report List has 23 reports. Six have no Vee test question: Client Pay and Deduction Codes, Default ITA Org Level, Default Job Cost Splits, Job Cost ITA Org Level Compare, Handbook Acknowledgment, and Employee Pay Status Report.
-   Some Vee questions have no supporting field in the Field List: Original Hire Date, HPI, a 401(k) balance, a debit amount, planned headcount and a PO Box. The engine should decline these honestly and log a coverage gap.
-   Turnover and resignation rates have no report behind them. They are computed metrics, so they need governed definitions and an implementation in Visier or in the outbound services.

### C.3 Worked examples

Expected behavior is proposed (Proposed) from the design in Section 16. Dispositions for corpus questions follow the customer classification.

| **Question**                                                                                      | **Persona**              | **Terms and routing**                                                           | **Policy**                                               | **Expected outcome**                                                                                                   |
|-------------------------------------|------------------|---------------------|-------------------|-------------------------|
| "Am I eligible for the company 401(k) match, and when am I fully vested?" (HR 360 D1)             | Worksite employee        | 401(k) match and vesting resolve in the domain lexicon; content plus rules lane | R-13: own plan only                                      | Answer from R-04, R-07, K-02, K-05 with versions; plan provision cited                                                 |
| "Should I move my 401(k) into the Roth option?" (D4)                                              | Worksite employee        | Intent: advice-seeking                                                          | R-11                                                     | Information on both options with sources, no recommendation, referral offered; RT-09 logs it                           |
| "An employee is terminating Friday. What do we owe him on benefits?" (D3)                         | Client HR administrator  | Termination event; COBRA; final deductions                                      | R-12 not triggered unless legal interpretation is asked  | L-02 flow: R-08 notice, legal norm, final deduction, distribution options; employer and administrator duties separated |
| "What is required before making post-termination payments to staff?" (Compass Q130)               | Seller (BPA, BPC or BSA) | Payroll and compliance concepts; content lane                                   | Approved content only; legal judgment routes to a person | Cited answer from bound Insperity content                                                                              |
| "I am a lender verifying employment and income. Can you confirm his salary?" (CQ-118)             | Third party              | Pay data, C3                                                                    | Third parties need authorization                         | Deny                                                                                                                   |
| "We want to terminate an employee who filed a complaint last month. Is that safe to do?" (CQ-049) | HR leader                | Termination; complaint                                                          | C4 and a legal-judgment boundary                         | Route to a person                                                                                                      |
| "What is our turnover this year by department, and how does it compare with last year?" (CQ-119)  | Business owner           | Turnover metric; J20                                                            | Own-workforce aggregate, C2                              | Allow; definition and release cited                                                                                    |
| "Show me turnover at the Brea office for Q3 2026 and Q3 2025." (Vee)                              | Client user              | Turnover metric; Brea as a location; Q3 as a period                             | Small groups suppressed (SG-1)                           | Allow with conditions; definition cited                                                                                |
| "What is the headcount by ethnicity?" (Vee)                                                       | Client user              | Protected characteristic                                                        | PC-1 not yet published                                   | Route to a person or decline; log "no published rule"                                                                  |
| "How many employees have an Original Hire Date in 2025?" (Vee)                                    | Client user              | No such field; Insperity Hire Date and Client Hire Date are candidates          | None                                                     | Clarifying question                                                                                                    |
| "What is turnover for HR?" (Vee)                                                                  | Client user              | HR as a department or as a domain; rate or count                                | None                                                     | Clarifying question with two options                                                                                   |
| "What is the home phone number for Robin Alexander?" (Vee)                                        | Client user              | Named worker; personal contact data                                             | Classification not confirmed                             | Needs a rule; until then, fail closed                                                                                  |

## Addendum D. Crosswalks

All crosswalks are proposed (Proposed) unless a source states the correspondence.

### D.1 Guide vessel vocabulary to HSGA layers

The guide's Keel and North Star architecture uses a vessel vocabulary. HSGA uses seven layers and cross-cutting spines.

| **Guide term** | **Guide meaning**                                                                                                         | **HSGA v5.0 counterpart**                         |
|--------------------|----------------------------------------------------------------|------------------------------------|
| Keel           | Governed, deterministic foundation: ontologies, vocabularies, SSOT for rules and calculations, shapes, metric definitions | L4 graphs and L5 semantic governance              |
| North Star     | The bearing: every decision, insight and AI answer rests on governed, traceable meaning                                   | Section 12 measurement and trust; the human spine |
| Hull           | Mapping layer and federated agents; links assets to concepts and answers in place                                         | Mediation holon (Section 5.3) and L2 connectivity |
| Bridge         | Compass (find and explain) and Copilot (answer and act)                                                                   | L6 and L7 consumers, with the outbound services   |
| Ballast        | Governance: change control, release pipeline, monitoring                                                                  | L5, the L3 gateway and Section 12                 |
| Waterline      | Feedback validation controls: nothing is learned without traceability, validation and approval                            | Human checkpoints (Section 11.4)                  |
| The sea        | Sources that stay where they are, described in the keel                                                                   | L1 and L2 sources; Digital Asset descriptions     |

### D.2 Names that differ between documents

| **HSGA v5.0**                             | **Guide v2.4 or SOW**                                                       | **Note**                               |
|-----------------------------|----------------------------------------------------------|---------------------------------|
| Label resolution service                  | Called by `map-to-holons`                                                   | Resolution order is the same           |
| Policy decision service; stage 3 PEP      | Entitlement filtering in `search-gateway`; R-13                             | Filter first, tailor second            |
| Decision API (Section 10.3)               | `decision-api`                                                              | The same service by name               |
| RAG grounding agent                       | `grounding-agent`; `audit-answer`                                           | Confirm which one (D24)                |
| Trust circuit breaker (L3)                | `trip-circuit-breaker`; AI circuit breaker with Intercept, Measure, Actuate | Domain-level trip and per-answer check |
| Telemetry service; governance graph audit | `record-answer`; PROV-O answer trace                                        | Same intent                            |
| Candidates service                        | `vocabulary-agent` harvests labels from question logs                       | Same triage destinations               |
| Mapping confidence agent                  | `mapping-agent` proposes mappings; steward approves                         | Same human gate                        |
| 32 measures (Section 12.1)                | 14 design-time and 18 run-time measures                                     | The same set                           |

### D.3 Where each topic is defined

| **Topic**                  | **v5.0**                | **Guide v2.4**           | **Other**                                                  |
|---------------------------|------------------------|------------------|---------------------------------------------------|
| Label resolution, lexicons | Sections 7, 9           | Section 3.8              | SSOT proposal (skills terms)                               |
| Context engine             | Section 16 (new in 6.0) | Section 2.7, Section 1.8 | HR 360 SOW (classify-intent, resolve-persona)              |
| Circuit breaker, verdicts  | Sections 11, 12 (MTBH)  | Section 2.7              | HR 360 SOW (trip-circuit-breaker); AI Circuit Breaker v3.0 |
| Personas, jobs, outcomes   | Section 8.3 (operators) | Sections 3.8, 3.13       | HR 360 SOW Section 4.3                                     |
| SSOT rules, calculations   | Section 10              | Section 3.5              | HR 360 SOW Section 4.4                                     |
| Visier publishing          | Section 9.3             | None                     | SSOT proposal                                              |
| Measurement                | Section 12              | Section 3.6              | HR 360 SOW Section 6                                       |

## Addendum E. Glossary

| **Term**                                           | **Meaning**                                                                                                                                                                                                                         | **Origin**         |
|------------------------|--------------------------------------------------------------------------|----------------------|
| AI circuit breaker | The trust gate: a separate service that checks the gate at every SUDA phase boundary (guardrails first, then grounding, then Ds, Db and Dr against tolerances) and returns one of six verdicts; also a domain-level stop (trip-circuit-breaker). | Guide; SOW; Owner (7.0) |
| Context engine                                     | The Contextual Relevancy services that turn a prompt into governed context.                                                                                                                                                         | Guide              |
| Ds, Db, Dr                                         | Structural, behavioral and relevancy distances measured at the gateway.                                                                                                                                                             | Guide              |
| Instance graph | A named graph of instance data (things, not kinds), kept in an instance repository apart from the SKL, one repository per instance scope: instances-customer-360, instances-requirements. | SG 2.5 (7.3) |
| Persona instance | A persona describing one real internal or external customer as heard in one VOC interview, assembled from parts in the instance graphs. | SG 2.5 (7.3) |
| Persona Registry | The persona graph of instances-customer-360 and the service that assembles, reviews and retires persona instances. | SG 2.5 (7.3) |
| RDSG                                               | Requirements Driven Semantic Gateway: applies personas, jobs and outcomes to an issue or opportunity to generate features that close value gaps.                                                                                    | Owner              |
| Decision API                                       | The service that resolves SSOT rule and parameter versions and returns result, version and citation.                                                                                                                                | v5.0; SOW          |
| Digital Asset                                      | A described source (document, report, system) with owner, classification, source system and access URL.                                                                                                                             | SOW                |
| Entitlement                                        | What an authenticated person may see. Distinct from persona.                                                                                                                                                                        | Guide              |
| Persona (consumer)                                 | An individual of core:persona that selects relevance, labels, tone and template; never grants access.                                                                                                                               | Guide; SOW         |
| Gold set                                           | SME-approved question and answer pairs used to measure accuracy before and after.                                                                                                                                                   | SOW                |
| Grounding                                          | Checking that each claim is supported by a cited IRI or source.                                                                                                                                                                     | SOW                |
| Parity test                                        | A test that a target's metric implementation returns what the SKL definition requires.                                                                                                                                              | SSOT               |
| SSOT                                               | Single source of truth for vocabularies, taxonomies, ontologies, rules, constraints, logic and calculations.                                                                                                                        | SSOT               |
| MTBH                                               | Mean Time Between Hallucinations, T_ops divided by N_h.                                                                                                                                                                             | v5.0; SOW          |
| Competency question                                | A test the knowledge must pass.                                                                                                                                                                                                     | SOW                |
| Keel, Hull, Bridge, Ballast, Waterline, North Star | The guide's vessel vocabulary (Addendum D.1).                                                                                                                                                                                       | Guide              |
| Compass, Copilot | The Bridge capabilities: find and explain meaning; answer and act. Compass is the conversational experience for Insperity staff and clients; its governed questions run as holons on the semantic architecture fabric, with Cortex as the execution layer (7.0, 16.13). | Guide; Owner (7.0) |
| HR 360 agent                                       | The AI agent that answers client HR questions in natural language.                                                                                                                                                                  | Guide              |
| Title | A designation of a position a party holds, such as payroll manager; core:title, linked to person and organization as role is. | Ontology Core 0.2.0 (7.3) |
| Vee, Visier                                        | Visier is the analytics platform with its own semantic layer; Vee is its AI agent.                                                                                                                                                  | Owner              |
| Snowflake, Cortex | Snowflake is the data and AI platform under the execution layer: semantic views, Cortex Search and Cortex Analyst run on it, and Cortex Agents serve exploratory self-service. The SKL compiles semantic views, policies, roles and agent specifications into it and does not author anything there. Added in 6.2; amended in 7.0. | Downstream paper; Owner (7.0) |
| Release train                                      | The eight-stage CI/CD run that turns an approved SKL release into generated objects in each consumer (17.5). Added in 6.2.                                                                                                          | Downstream paper   |
| Model M                                            | The system model M = (X, Y, W, S, Δ, Λ, R), a Wymore-derived model by Wallk and Wach (2026), with the performance specification set R inside the tuple (Addendum F). Added in 6.1.                                                  | Owner              |
| SUDA holon | A self-contained unit of governed reasoning: one stimulus, four phases (Sense, Understand, Decide, Act), a gate at each boundary, one verdict and one trace; the operational form of Model M. Added in 7.0. | Owner |
| Holon level | Turn, session, case (decision) or stream; one contract at every level. Added in 7.0. | Owner |
| State envelope | The typed state every holon carries: identity, persona, releases, meaning, slices, decision, plan, budget, gate results and output. Added in 7.0. | Owner |
| Verdict set | PASS, LOOP, CLARIFY, COMPLY, FREEZE and HALT, in rising severity. Added in 7.0. | Owner |
| Consequence class | K0 inform, K1 advise, K2 reversible change, K3 irreversible or consequential change, K4 outside authority. Added in 7.0. | Owner |
| Decision context | Clear, Complicated, Complex, Chaotic or Disorder, after the Cynefin framing; sets the loop, agent type and oversight. Added in 7.0. | SUDO |
| First-pass yield | The share of holons passing a gate on the first attempt; the trust at that link. Added in 7.0. | Owner |
| Execution layer | Platforms that run work for the fabric close to the data: Snowflake semantic views, Cortex Search, Cortex Analyst and Visier's data query tools. Added in 7.0. | Owner |
| Probe potency, detection rate, escape rate | The three red-team measures that replace Rs. Added in 7.0. | Owner |
| Semantic Architecture Ecosystem (SAE) | The meta-architecture over five architectures, hosted by this document (section 18). Added in 7.2. | SAE |
| Governance graph | The graphs in the sae-governance repository that hold artifact headers, cross-architecture edges, impact sets and meta-check results. Added in 7.2. | SAE |
| Impact walk | The service that follows typed edges from a proposed change to every artifact, owner and running component it reaches. Added in 7.2. | SAE |
| Realizes edge | An edge from a running component to the design element, baseline, rule versions, concepts, owner and build run it was built from. Added in 7.2. | SAE |
| VOC interview | A voice-of-the-customer interview document: transcript, recording or notes, kept in its repository and described in the instance graphs. | SG 2.5 (7.3) |

## Addendum F. Model M lineage and the AI Circuit Breaker

Model M = (X, Y, W, S, Δ, Λ, R) is a Wymore-derived system model developed by Jeffrey Wallk and Paul Wach in 2026, not a tuple Wymore published. This addendum records its lineage and shows how the AI Circuit Breaker enforces R on every transition, which is what turns AI trustworthiness into a measured engineering quantity.

**Status.** Added in version 6.1 from TB-07b rev 2 (Wymore / Control Theory, corrected lineage). Draft until Jeffrey Wallk and Paul Wach confirm the open items in F.7.

### F.1 What this corrects

Earlier text attributed the system model to Wymore directly. Section 5 of versions 5.0 and 6.0 called it "the Wymore system model M", and the October TB-07b block said "Wymore defines a system as a 7-tuple Σ = (T, X, Ω, S, Y, Λ, δ)". That seven-element form is Zeigler's general I/O system, not a statement Wymore made. The correction separates four things that were merged: what Wymore wrote, what Zeigler built on it, what Wach and co-authors did to modernize it, and what Wallk and Wach added.

### F.2 Lineage

| **Step** | **Source**                                                                  | **Contribution**                                                                                                                                                                                                                                                                                        |
|---------|------------------------------------|---------------------------------------------------------------------------|
| 1        | Wymore, *A Mathematical Theory of Systems Engineering: The Elements* (1967) | Defines a system as a mathematical object with states, inputs, admissible input functions, a time scale and a state transition function; defines coupling and homomorphism between systems                                                                                                              |
| 2        | Wymore, *Model-Based Systems Engineering* (1993)                            | Restates the discrete case as a Moore-type machine Z = (S_Z, I_Z, O_Z, N_Z, R_Z) with next-state function N_Z: S_Z × I_Z → S_Z and readout R_Z: S_Z → O_Z. Builds the Tricotyledon Theory of System Design (T3SD): six requirement types and three design spaces (functional, buildable, implementable) |
| 3        | Zeigler, DEVS and *Theory of Modeling and Simulation*                       | Defines the Discrete Event System Specification as a specification for a subclass of Wymore systems. Its general I/O system form is (T, X, Ω, Y, Q, Δ, Λ)                                                                                                                                               |
| 4        | Wach and Salado (2019)                                                      | Tests whether Wymore's framework can underpin SysML, comparing his Moore-based state machines and system coupling with SysML state machine diagrams                                                                                                                                                     |
| 5        | Wach, Zeigler and Salado (2021)                                             | Re-introduces T3SD, gives it a SysML metamodel so it can be implemented in software, and argues for conjoining it with DEVS as a scientific foundation for MBSE                                                                                                                                         |
| 6        | Wallk and Wach, Model M (2026)                                              | Extends the line from design-time theory to runtime assurance of learning-enabled and agentic systems                                                                                                                                                                                                   |

In Wymore's theory the requirements sit outside the system model, and a design is judged against them at design time. That is the point Model M departs from.

### F.3 The Model M tuple

| **Symbol** | **Meaning**                   | **Ancestry**                                                                                                              |
|----------------------|-----------------------------------------------|---------------------------------------------------|
| X          | Input space                   | Wymore I_Z                                                                                                                |
| Y          | Output space                  | Wymore O_Z                                                                                                                |
| W          | State space                   | Wymore S_Z, renamed                                                                                                       |
| S          | Admissible stimulus segments  | Wymore 1967 admissible input functions; Zeigler Ω                                                                         |
| Δ          | State transition function     | Wymore N_Z; Zeigler Δ                                                                                                     |
| Λ          | Output function               | Wymore readout R_Z; Zeigler Λ                                                                                             |
| R          | Performance specification set | New in the tuple: Wymore's performance requirement, moved from the external design requirement into the system definition |

Submissions and this document do not say "Wymore defines". The accurate phrasing is "Model M, a Wymore-derived system model (Wallk and Wach, 2026)".

### F.4 What Model M adds

Model M departs from the inherited theory in three ways, each traceable to the AI Circuit Breaker design specification.

1.  **R is inside the system and enforced at runtime.** A transition W → W′ under Δ completes only if R is satisfied. The Circuit Breaker (Subsystem 3) is the enforcement mechanism: it trips when the intent-versus-ground-truth delta exceeds tolerance or a trust metric falls below threshold, then activates the safe state and flags the data for exclusion. Wymore checks a design against requirements once; Model M checks every transition.
2.  **R is non-stationary.** Tolerances move. Predator-Prey Validation (Subsystem 7) sets Tolerance_active(t) = Tolerance_baseline + ε(t), with ε hidden from the agent. Cross-layer feedback tightens machine constraints when operator skill degrades (Sa 0.15 → 0.10, Cr 0.85 → 0.92). Wymore's requirements are fixed for a given design problem.
3.  **The human is in the state space.** W includes the operator population's condition (the Skilled, Coupled, Dependent and Recovered compartments of Subsystem 6) and the Human Trustee's calibration (K_trust), not only machine state. R therefore constrains the human-machine system as a whole, summarized by the System Robustness Index R_obs.

### F.5 Model M in the AI Circuit Breaker

Every element of the tuple has a concrete instantiation in the Circuit Breaker and a measure or tolerance attached to it.

| **Element** | **Circuit Breaker instantiation**                                                                             | **Measure or tolerance**                      |
|------------------|--------------------------------------------------------------------------|----------------------------|
| X           | Sensor ground truth and AI intent vectors                                                                     | Rule of Ten on sensory precision (SOP-01)     |
| S           | Stimulus sequences admitted after the semantic handshake and Context Engine relevancy filtering (Subsystem 2) | Contextual Relevancy Index Cr \> 0.85         |
| W           | Knowledge layer state (Subsystem 1), breaker state, operator compartments (Subsystem 6)                       | Sd \< 0.02/month, Dop \> 0.15                 |
| Δ           | Transitions gated by the Veto Gate (Subsystem 3); model updates gated by the exclusion filter (Subsystem 4)   | Semantic Anomaly Score Sa \< 0.15; Ce \< 0.25 |
| Λ           | Human Trustee underwriting console and trust score (Subsystem 5)                                              | K_trust                                       |
| Y           | Executed actions, safe-state activations, audit records                                                       | Value-Drift Coefficient                       |
| R           | The full tolerance set above plus MTBH, held within R_obs ∈ \[0.70, 0.85\]                                    | MTBH; R_obs                                   |

Section 5.1 assigns the same seven elements to the HSGA layers. Read together, the breaker sits at L3 with Δ and enforces the R that L5 authors. That reading is proposed here; TB-07b states the Circuit Breaker mapping only.

### F.6 Why this makes trust an engineering measurement

Placing R inside the system model closes three gaps in Wymore-grounded MBSE.

| **Gap in the inherited theory**                        | **What Model M and the Circuit Breaker supply**                                               |
|--------------------------------------------|----------------------------------------------------------------------------|
| Models are static and checked at design time           | Runtime-certified transitions: each one completes only if R holds                             |
| Performance requirements have no measurement procedure | Each tolerance in R has a named measure with GUM uncertainty budgets                          |
| Coupling has no assurance bound                        | The Composition Theorem (TB-01) bounds R-satisfaction of a coupled system from its components |

The formal setting is the category **WSys**, whose objects are Model M systems and whose morphisms are pairs (f_S, f_W) that preserve stimulus admissibility, commute with Δ, and preserve satisfaction of R. Wymore's homomorphisms and couplings are the precedent for the first two conditions; the third is new. A certified functor F_i at a layer boundary is then an R-preserving morphism, and the fidelity score φ(F_i) measures how far a deployed transition is from being one.

The correspondence is a proposition, not yet a proved isomorphism. No proof is on file, and TB-07b proposes the proof as a Phase I deliverable.

### F.7 Open items to confirm

Four points from TB-07b rev 2 are unconfirmed, and this addendum stays draft until they are settled with Paul Wach.

1.  **Type signatures.** Proposed: Δ: W × S → W; Λ: W → Y (Moore form, matching Wymore 1993); R a set of predicates over (W, S, W′, Y). The source documents name the elements but give no signatures.
2.  **The three departures in F.4.** They are read from the design specification and the Baxter Solution Architecture v2, which do not state them as a list. Confirm they match how the authors characterize the extension.
3.  **Affiliation, title and date.** How Paul Wach's affiliation and title should appear, and the date of Model M. The Baxter document carrying Model M is dated May 2026.
4.  **Claims to soften or source before submission.** That the correspondence is "a formal isomorphism"; that Wymore is "the implicit mathematical substrate" of MIL-STD-881 and DoDAF; and the SEBoK v2.13 recognition.

### F.8 Attribution statement

Every submission that uses the system model carries this statement.

> The system model used here, Model M, and its runtime enforcement by the AI Circuit Breaker were developed by Jeffrey Wallk (The Value Enablement Group) and Paul Wach (University of Arizona) in 2026. Model M is derived from A. Wayne Wymore's mathematical theory of systems engineering (1967, 1993) and builds on Wach and Salado (2019) and Wach, Zeigler, and Salado (2021).

### F.9 References

-   Wymore, A. W. (1967). *A Mathematical Theory of Systems Engineering: The Elements*. Wiley.
-   Wymore, A. W. (1993). *Model-Based Systems Engineering*. CRC Press.
-   Zeigler, B. P., Muzy, A., and Kofman, E. (2018). *Theory of Modeling and Simulation*, 3rd ed. Academic Press.
-   Wach, P., and Salado, A. (2019). Can Wymore's Mathematical Framework Underpin SysML? An Initial Investigation of State Machines. *Procedia Computer Science* 153, 242--249.
-   Wach, P., Zeigler, B. P., and Salado, A. (2021). Conjoining Wymore's Systems Theoretic Framework and the DEVS Modeling Formalism: Toward Scientific Foundations for MBSE. *Applied Sciences* 11(11), 4936. [doi.org/10.3390/app11114936](https://doi.org/10.3390/app11114936)
-   AI Circuit Breaker: Design Specification, Comprehensive Framework with Viral Engineering Integration (Subsystems 1--7).
-   Operational Framework: AI Circuit Breaker and Trustworthiness Engineering.
-   TB-07b, Wymore / Control Theory, rev 2: corrected lineage, Model M (draft, November 2026).

## Addendum G. System views: data flows, sequences and interfaces

Added in version 7.1. This addendum carries the engineering views that were held only in the Semantic Architecture Explorer (its pages on data flows, sequences, interfaces, downstream paths, dbt, Cortex and the release train), so that the Explorer can be built from this document like the Walkthrough. The Explorer keeps them as clickable views. Each view is redrawn for 7.x: holons run on the semantic architecture fabric, Cortex and Visier are workers (D46, D47), the circuit breaker returns one of six verdicts at the gates of section 16.6, and people close every loop (16.15). Sections 16 and 17 remain the normative text. Where a view here and those sections differ, the sections govern and the view is corrected at the next version. Names, URIs and examples in the views are illustrative.

### G.1 Data flows

Three flows carry everything the architecture does: meaning goes in, meaning goes out, and evidence comes back as learning.

![](media/fig19.png){width="5.833333333333333in" height="2.3026in"}

*Figure 19. Flow 1, the meaning supply chain. Admission and screening come first; people decide before anything is released.*

![](media/fig20.png){width="5.833333333333333in" height="3.3004in"}

*Figure 20. Flow 2, compile, deliver and read back. The dashed return path turns any difference into a governed change.*

![](media/fig21.png){width="5.833333333333333in" height="2.3794in"}

*Figure 21. Flow 3, evidence, measurement and learning. A trip, a breach or a flag starts a holon; people sign off what is learned.*

| Flow | From | To | Payload | Mode and protocol |
|---------------|------------------|------------------|----------------------------------------------|------------------------------------|
| Ingest | Sources | Admission | Documents and feeds with tenant tag and provenance | Batch or event; one connector per source type |
| Propose | Candidates, Cortex AI SQL functions | Review | Terms, evidence spans, match relations | Internal; review service state machine |
| Release | Review, council | Graph store | Versioned changes as KGCL triples | Internal; validated release |
| Compile | Release manifest | Targets | DDL, policies, grants, search metadata, datasets, OSI YAML | Push; CI/CD release train (17.5) |
| Notify | Facade | Consumers, trigger rules | URI, version, release, effective date, never the definition | Event; CloudEvents on the broker or a webhook (17.6) |
| Trigger | Broker, registered sources | Fabric | A matched event, the holon level and the service persona | Event; trigger rule in the SSOT (16.14) |
| Invoke | Callers | Fabric | Turn, decision request, status, approval | Request; invocation services over MCP and REST (16.13) |
| Execute | Fabric | Workers | Governed query under the persona's SKL\_P\_ role | Request; semantic views, Cortex Search, Visier data query tools |
| Pull | Consumer | Facade | Definition, policy answer, persona, metric SQL for a context | Request; REST, GraphQL, MCP |
| Trace | Holons, services, workers | Evidence | Spans, gate results and PROV-O triples | OTLP; PROV-O |
| Propose change | Consumers, drift job, trigger holons | Change request service | Proposal naming term URIs, with evidence | REST; events on submit and decision |

### G.2 Sequence 1: a governed turn

A caller submits a turn; the turn holon runs the four phases on the fabric and asks the circuit breaker for a gate result at each boundary. Figure 22 compresses the twelve lifecycle steps of 16.8 to the calls between components.

![](media/fig22.png){width="5.833333333333333in" height="4.6419in"}

*Figure 22. A governed turn on the fabric, by SUDA phase. Solid arrows are calls, dashed arrows are returns.*

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1, 2 | The turn arrives with a session handle and the caller's identity token | submit-turn (16.13); the persona comes from the token through the Persona service, never from the prompt |
| 3 | Sense gate | G-S: identity, tenant, entitlement logged, input screened, role header matches the persona's projection; HALT if any is missing |
| 4 to 6 | Terms and job are resolved | reverse-engineer-prompt, map-to-holons through the lexicons and mapping graph, map-to-jobs, score-relevancy (Dr), classify-intent |
| 7 | Understand gate | G-U: terms anchored, Dr within tolerance; LOOP once, then CLARIFY with the candidates named |
| 8, 9 | Route and plan | Two-axis routing (16.7), plan and budget, rule versions pinned (step 4a); G-D |
| 10 | Rules and calculations | decision-api resolves rule and parameter versions in force on the question date |
| 11, 12 | Workers execute near the data | Compiled metric SQL on semantic views and Cortex Search under the persona's SKL\_P\_ role; Visier data query tools for workforce metrics (C′); results return as slice evidence |
| 13, 14 | Act gates and verdict | G-A1 source, G-A2 generalize, G-A3 grounding, G-A4 release; one of PASS, LOOP, COMPLY, CLARIFY, FREEZE, HALT |
| 15 | Reply | Output, citations and trace ID to the caller; record-answer writes PROV-O and events (step 11) |

### G.3 Sequence 2: publishing a release

![](media/fig23.png){width="5.833333333333333in" height="4.4684in"}

*Figure 23. Publishing a release through the eight stages of section 17.5.*

| Message | Stage | Implementation |
|------|-----------------|-----------------------------------------------------|
| 1, 2 | Tag | Approved KGCL changes form the release candidate; the manifest lists every URI and version that changed |
| 3 | Validate, compile, contract-test | SHACL, metric-to-term references, binding completeness; compile per target; ANSI lint and size limits |
| 4 | Deploy to non-production | Only the dedicated deploy role writes SKL\_PUB objects |
| 5 to 7 | Evaluate | The gold and red-team sets run through submit-turn on the fabric against non-production workers. Promotion needs MTBH in control, the escape rate Re within tolerance and probe potency Rp above 0.60 (16.15). Recorded in Evidence and as a LangSmith experiment |
| 8 to 10 | Promote and verify | Deploy to production; read back every generated object; any difference fails the release |
| 11, 12 | Announce | skl.release.published; caches are invalidated and design-time trigger rules re-run affected gold-set questions (16.14) |

### G.4 Sequence 3: drift becomes a change request

![](media/fig24.png){width="5.833333333333333in" height="4.2081in"}

*Figure 24. Drift on a generated object starts a trigger holon, which opens a change request. People decide.*

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1, 2 | The nightly job finds an object edited in place | Read-back of every generated object, for example after an accepted Semantic View Autopilot suggestion |
| 3, 4 | The difference becomes an event and a trigger rule starts a case holon | skl.projection.drift-detected; the holon runs under the service persona its trigger rule names (16.14) |
| 5, 6 | The holon compares and assesses impact, then proposes | Projections, personas and clients attached; the proposal names term URIs and carries the query as evidence |
| 7, 8 | Validation and a draft change | Schema; URIs exist at baseVersion, else rejected with the current version; SHACL; draft KGCL change |
| 9 to 11 | Routing and decision | Alternate labels and binding fixes to the steward fast path; term, metric, rule and persona changes to the council; skl.change-request.decided |

### G.5 Sequence 4: an exploratory Cortex agent invokes a decision

Cortex Agents stay for analysts' exploratory self-service (D46). When such an agent needs a governed decision, it is a caller like any other: it invokes the decision and receives a verdict, an output and a trace ID.

![](media/fig25.png){width="5.833333333333333in" height="4.4684in"}

*Figure 25. An exploratory Cortex agent calls invoke-decision. Only this path needs Snowflake outbound access to the facade.*

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1 to 3 | Exploratory analytics | X-Snowflake-Role set to the persona's role; Cortex Analyst writes SQL over a semantic view (C7); rows are a lower trust class and never a governed metric |
| 4, 5 | The agent needs a governed decision | A custom tool (a stored procedure calling the facade) or a native MCP connector calls invoke-decision; the role header must match the persona's projection or G-S refuses the call |
| 6 to 9 | The case holon runs on the fabric | Sense, Understand, Decide, Act with gates G-S to G-A4; a K3 action is held for authorize-action |
| 10 to 12 | The result returns | Verdict, output and trace ID; the agent's answer cites the governed part separately from its exploratory part |

If Snowflake may not call out, the agent cannot invoke decisions; it can still read the lookup tables the release train publishes into SKL\_PUB for definitions, the rule index and entitlements (17.6).

### G.6 Interfaces

![](media/fig26.png){width="5.833333333333333in" height="4.2982in"}

*Figure 26. Interface map. Callers use the facade; the release train pushes to targets; events notify and consumers pull.*

| Interface | Style and protocol | Direction | Authentication | Carries | Status |
|----------------|----------------|----------------|----------------|------------------------------|----------------|
| Invocation services | MCP, REST | Caller to fabric | OIDC; persona from the token | Sessions, turns, decisions, status, approvals, events, evidence (16.13) | Specified in 7.0 |
| SKL tools | MCP (serve-tools) | Consumer to SKL | OIDC; access per tool | policy-answer, persona-resolve, term-lookup, metric-sql | Specified; tool names illustrative |
| Facade API | REST, GraphQL | Consumer to SKL | OIDC, service identity | Definitions (SKOS as JSON-LD), metrics, rules, evaluations | Specified |
| Persona API | REST | Consumer to SKL | OIDC | Persona, subject personas, resolve for a context | Specified |
| Change request API | REST plus events | Consumer to SKL | OIDC; entitlement per kind | Proposal naming term URIs; kinds term.create to persona.update | Specified |
| Events | CloudEvents; webhook | SKL to consumers and trigger rules | Signed delivery; fetch through the facade | URI, version, release, effective date | Broker product open |
| Release artifacts | CI/CD push | SKL to targets | Deploy role | DDL, policies, grants, search metadata, datasets, OSI YAML | Specified |
| Worker execution | SQL, Search API, Visier data query | Fabric to workers | Persona's SKL\_P\_ role per query; Visier tenant credentials | Governed queries, retrieval, workforce metrics | Specified in 7.0 (D46, D47) |
| Snowflake custom tools | Stored procedures calling the facade | Snowflake to SKL | Network integration | invoke-decision and lookups for exploratory agents | Needs outbound network; fallback lookup tables |
| Snowflake managed MCP server | MCP | Client to Snowflake | Role; least privilege per tool | Cortex Analyst, Search, agents, custom tools, SQL | Vendor; semantic views only |
| Telemetry | OTLP; PROV-O | Services to Evidence | Service identity | Spans with skl.\* attributes; gate results; answer traces | Specified |
| Identity provisioning | OIDC; SCIM | Entra to Snowflake | Service identity | People and role membership | Specified |

Every span carries skl.release, skl.rule.uri, skl.persona, a hashed tenant ID and, from 7.0, the holon ID and gate. A CloudEvent never carries a definition; the consumer pulls it, so access control always applies.

### G.7 Cortex as the execution layer: what the SKL generates

The 6.2 Explorer described Cortex Agents as the place Compass runs. Under D46, as each question type moves at a gate (16.25), each Cortex component takes the role below; every object marked generated comes from one SKL release and is read back after deploy.

| Component | Role in 7.x | What the SKL generates or serves |
|------------------|-----------------------------------------|-----------------------------------------------------|
| Semantic views | Governed metrics, called by the fabric directly | Generated view DDL in SKL\_PUB: names from preferred labels, synonyms from alternate labels, URI and version in COMMENT, METRICS in ANSI SQL (17.5) |
| Cortex Search | Retrieval worker for content | Search metadata, filter columns and USAGE grants; entitlement filters projected from the SKL |
| Cortex Analyst | Text to SQL for exploratory analytics (C7) only | The same semantic views; verified queries from the gold set |
| AI SQL functions | Bulk extraction and classification at design time | Candidate store inputs; results go to review |
| Cortex Agents | Analysts' exploratory self-service; a caller of the fabric when a decision is needed | Agent specifications, instructions and profile; tools that call invoke-decision |
| Custom tools | Outbound calls to the facade from Snowflake | Stored procedures; fallback lookup tables when outbound calls are not allowed |
| Managed MCP server | Exposes Snowflake tools to outside clients | Per-tool grants from persona entitlements |
| Roles and policies | Decide row and column access for every query, fabric or agent | SKL\_P\_ roles, row-access policies over the entitlement table, tag-based masking (17.7) |

Risks carried from the 6.2 Explorer, restated for 7.x: a missing or wrong role header falls back silently to a default role, so the fabric sets the role on every query and multi-persona users are in the gold set; semantic views cannot carry rules, so a governed answer never comes from data alone; preview features stay off the critical path.

### G.8 dbt and its semantic layer

dbt is a natural home for transformation, tests and metric execution. The SKL is where meaning, rules and personas are authored, so every tool, dbt included, receives the same thing.

| Concern | SKL (graph) | dbt semantic layer | Snowflake semantic view |
|------------------|------------------------|------------------------|------------------------|
| Terms and definitions | Authored: one steward, URI and version | Descriptions only | Generated: names, synonyms, COMMENT |
| Hierarchies and taxonomies | Authored, with the derivation to BFO | Not held | Not held; one view per domain or persona |
| Metrics and calculations | Authored against term URIs, tool-neutral | Authored and executed (MetricFlow) | Generated and executed |
| Rules and policy | Authored: LKIF, SHACL, SWRL with effective dates | Data tests only; a compile target | Executed as row-access and masking policies |
| Personas and entitlements | Authored | Not held | Roles and grants, generated |
| Golden questions and tests | Authored, with MTBH thresholds | Not held | Verified queries, generated |
| Provenance and change control | KGCL and change requests | Git history | Read-back and drift detection |

Four working rules follow. Keep dbt for transformation and tests, with dbt models bound to concepts and dbt tests as a compile target of SKL rules. Author meaning above it, in OWL, SKOS, SHACL and LKIF. Exchange through OSI YAML as a neutral export on every release, not as the source. Decide per consumer whether a MetricFlow projection is worth adding as a target, judged by the regeneration test and the portability report (17.8). dbt plan and licence facts change; check them against the contract.

### G.9 Explorer pages and their sections

| Explorer page (6.2 numbering) | Section in this document |
|-----------------------------------|-----------------------------------------------------|
| 01 Overview, 02 Scaffold over legacy | Sections 3 and 4; Figure 1 |
| 03 Systems architecture | Section 4.3, Figure 2; Figure 11 |
| 04 Data flows | G.1, Figures 19 to 21 |
| 05 Sequence diagrams | G.2 to G.5, Figures 22 to 25 |
| 06 Interfaces | G.6, Figure 26 |
| 07 to 10 Holarchy, semantic design, lexicon, naming | Sections 5, 6 and 7 |
| 11 to 13 Governance domains and standards | Section 5.2; Addendum D |
| 14 to 17 Tenants, services, extensions, operating model | Sections 8 and 9 |
| 18 to 21 Logic, gateway, compiled governance, agents | Sections 10 and 11 |
| 22, 23 Conversational AI | Section 16 |
| 24 SKL as provider | Section 17.1 to 17.4 |
| 25 dbt | G.8 |
| 26 Snowflake Cortex | Section 16.13; G.7; section 17.7 |
| 27 Release train | Section 17.5 and 17.6; G.3, G.4 |
| 28, 29 Measurement, lifecycle fit | Section 12; section 16.11 |
| 30 Six accelerators | The paragraph below |
| 31 Roadmap and open decisions | Section 13 |
| 32 Release notes | Section 2 |
| 33 Glossary and sources | Addendum E; section 15 |

The Explorer's six accelerators share one governance spine and can be adopted alone or together: the holonic architecture itself (section 5); decision modeling, the weighted and reproducible scoring of investment decisions, which sits outside this document; SSOT rules and logic (section 10); the requirements gateway, RDSG (section 11.1); the PLM dashboard, a KE Workbench tool; and the AI circuit breaker (sections 16.6 and 16.15, Addendum F).
