# MVP2 Solution Architecture

Dec 17, 2026 · \@jeffrey

## 1. Document control

### 1.1 Status and authority

| Item | Value |
|-----------------------|-----------------------------------------------------------------|
| Title | MVP2 Solution Architecture: the SKL as single source of truth, publishing into Visier |
| Program | MVP2, the second program of the KE Roadmap (MVP1, then MVP2, then Conversational and Decision Intelligence) |
| Version | 1.0 Draft, 17 December 2026 |
| Source | DRAFT Proposal: SKL as Single Source of Truth, Publishing into Visier (29 Oct 2026), from the AI Strategy & EA Team. Its recommendation, design, operating model, risks and open questions are carried here without change of substance |
| Related | Alternate Labels Proposal (MVP2 folder), for customer terminology; PLM Lifecycle Dashboard of the SKL Semantic Services Baseline, for the phases the publishing components are built in |
| Master | Semantic Architecture v7.1. Where this document and the master differ, the master governs and this document is corrected |
| Component registry | KE Semantic Services agent registry (`KE Semantic Services/registry/catalog.json`), for the components named in section 11 |
| Owner | Jeffrey Wallk, Sr. Semantic Architect |
| Decisions | Architecture decisions remain with IT. The three decisions of section 2.3 are asked of the enterprise architecture forum |
| Status of figures | Figures 1 to 5 are the source proposal's diagrams. Assumptions about Visier are from its public documentation and are not yet validated with Visier |

### 1.2 Version history

| Version | Date | Change |
|----------|-------------|----------------------------------------------------------------------|
| 1.0 | 17 Dec 2026 | First solution architecture for MVP2, written in the layout of the C&DI Solution Architecture v3.0 from the SKL-as-SSOT proposal, with the registry components and a proposed pilot plan added |

### 1.3 What this document adds to the proposal

The proposal argues for a decision. This document turns it into a solution architecture: it keeps the proposal's design, adds the agents and microservices from the registry that carry it (section 11), names the components that are missing, sets out a pilot plan with proposed gates (section 12), and gathers the decisions and open questions in one place (section 13). Nothing in the proposal's design is changed.

### 1.4 What "MVP2" means here

The MVP1 briefing uses "MVP2" for the next step after MVP1: a recommendation of the next domain and the production path, with harmonization (NSP-09) and employer agents (NSP-17) as MVP2 projects. This document treats MVP2 as the SKL-as-SSOT publishing program, as its source does. Whether these are one program or two is open item M2-Q1 (section 13.2); until it is settled, the KE Roadmap carries MVP2 as defined here.

## 2. Executive summary

### 2.1 The problem

Teams tend to curate meaning inside Visier, which is an analytics semantic layer, not a knowledge-management system. Visier models subjects, properties, dimensions, concepts and metrics; its Dimensions API is in Alpha and handles only leveled and parent-child dimensions; and its query language works inside one tenant, joining analytic objects only on the attributes they share. The proposal found no public documentation of RDF or OWL import, SPARQL, reasoning or federated query. Visier's skills ontology (more than 14,000 skills and 3,300 occupations, built on ESCO) is a product feature, and customizing it is listed as a future capability.

If Visier becomes the master, poly-hierarchy, typed relationships, mappings and rules have nowhere to live, and the other consumers (Copilot, Compass, HRScale, partner APIs) cannot reuse what is curated there. Two masters drift.

### 2.2 The answer: author once in the SKL, publish to every target

The SKL becomes the single source of truth for vocabularies, taxonomies, ontologies, rules, constraints, logic and calculations. Governed outbound services publish the parts each target needs. Visier becomes a consumption-only execution point: nothing is authored or edited there, and it reports back only whether what it holds matches the release.

![](media/v1.png){width="5.6in" height="5.21in"}

*Figure 1. End to end: ESCO and customer terms come in through review, stewards author directly, and only approved releases go out (source proposal).*

### 2.3 Decisions asked

| ID | Decision |
|------|------------------------------------------------------------------|
| M2-D1 | Establish the SKL as the SSOT, in line with the architecture principles agreed at the onsite EA meeting |
| M2-D2 | Set API-first publishing as the standard pattern for downstream execution points |
| M2-D3 | Define a pilot scoped to the downturn workforce advisory vocabularies, with Visier as the first target |

### 2.4 Benefits

| Benefit | How it arises |
|------------------------------|------------------------------------------------------------------|
| One meaning everywhere | A term, hierarchy or calculation means the same in Visier, Copilot, Compass and partner APIs |
| Richer semantics kept | Poly-hierarchy, typed relationships, mappings and deontic norms stay intact in the SKL |
| Lower cost to serve | One governed change replaces parallel edits in each tool, with fewer reconciliation tickets |
| Audit trail | Every recommendation and metric traces to a versioned SKL definition, supporting MTBH in AI and defensibility in BI and AI |
| Lower risk through aligned change | Releases are versioned, reviewed and tested at the source; drift is detected and prevented rather than discovered |
| Customer terminology | Customer vocabularies (alternate labels tied to personas and domains) map once to a canonical set and publish per tenant |
| Less lock-in | Visier can be replaced or supplemented without redoing the semantics |

## 3. Conceptual architecture

### 3.1 Three layers, one direction

| Layer | Role | Rule |
|----------------------|------------------------------------------------------------|----------------------------------|
| SKL (authority) | Authoring, governance, versioning and the canonical store for vocabularies, taxonomies, ontologies, mappings, rules, constraints, logic and calculations | The only place meaning is authored and contextual relevance is mapped |
| Outbound publishing services (API layer) | Project SKL content into the shape a target needs, validate it, deliver it and reconcile what the target holds | One service contract, one adapter per execution point |
| Execution points | Visier first, others later on the same contract | Consume, never edit; report reconciliation status only, never definitions |

Content enters the SKL only through governed inbound services or direct authoring by stewards, and leaves only through outbound services.

![](media/v3.png){width="6in" height="3.21in"}

*Figure 2. The SKL authors once; execution points consume what is published (source proposal).*

### 3.2 Fit with the architecture principles

The list is to be confirmed against enterprise standards before it circulates.

| Principle | How the design meets it |
|------------------------------|------------------------------------------------------------------|
| Single source of truth for rules, vocabularies, taxonomies and ontologies | Meaning is authored only in the SKL; Visier holds projections. A change starts in the SKL and is published; any difference in Visier is drift, an error to fix |
| Extend platforms, don't replace them | Visier stays the analytics engine; the SKL adds the definitions Visier cannot hold |
| Deterministic core | Eligibility, compliance and calculations run as governed logic in services; Visier receives results and dimensions and does not modify, extend or reimplement the rules |
| Reusable services assembled per tier | One publishing contract with an adapter per target; Visier's API carries the translation from SKL taxa to dimension types |
| Define once, publish many | One definition feeds Visier, Copilot, Compass, HRScale and partner APIs |
| Separate meaning from execution | Definitions live in the SKL; execution points apply them |
| Consumption only downstream | Published objects are locked in Visier; changes start in the SKL. This needs design-time and release management coordinated between the SKL and Visier |
| Traceable and auditable | Every published object carries its SKL ID and version; every publish is recorded |
| Vendor-neutral and reversible | Another analytics tool means a new adapter and a republish, not a re-curation |

### 3.3 First principles of the operating model

1. Meaning has one owner: every term, rule and calculation has one accountable steward and one home, the SKL.
2. Define once, publish many: targets are projections, never sources.
3. Separate definition from execution: the SKL defines; services and platforms execute.
4. Downstream consumes and never edits: anything changed downstream is drift, and drift is a defect.
5. Every published fact is traceable through its SKL ID, version and publish record.
6. Automate the mechanical, govern the judgemental: projection, validation and reconciliation are automated; naming, scoping and approving meaning are decisions for people.
7. Measure the system: without measures of drift, lead time and cost to serve, the model will not hold.

## 4. What is authored and what is published

### 4.1 Element by element

The SKL authors everything. Only the parts that fit a Visier object type are published; the rest stays in the SKL.

| Element | Authored in the SKL as | Published into Visier as | Notes |
|------------------|------------------------------|------------------------------|------------------------------|
| Vocabularies (terms, definitions, synonyms) | Concepts with ID, labels, definition, status | Dimension members or property values, each with its SKL ID | Synonyms and definitions stay in the SKL |
| Taxonomies (hierarchies) | Concept schemes with broader and narrower relations | Leveled or parent-child dimensions, one parent path per member | Multiple parents handled by the rule in 5.4 |
| Ontology (classes, relations, axioms) | Classes, typed relations, constraints | Not published; flattened projections only | Stays in the SKL |
| Mappings and crosswalks | Match relations between vocabularies (exact, close, broad, narrow) | Mapping tables used at data load | Authoritative copy stays in the SKL |
| Selection criteria | Declarative rule definitions | Selection concepts and calculated properties, where expressible | What Visier cannot express stays in services (4.2) |
| Rules, constraints, deontic norms | Governed logic with test cases | Not published; executed in deterministic services, with results loadable | Stays in the SKL |
| Calculations and metrics | Definition with test cases | Metric formula, as an implementation of the SKL definition (4.3) | Parity-tested; the SKL definition wins |
| Skills | ESCO-aligned reference set plus customer terms | To be decided (section 6) | See section 6 |
| Provenance | SKL ID, version, publish record | A property on every published object | Enables drift detection |

### 4.2 Rules Visier cannot express

Rules stay authored in the SKL and are executed by the deterministic services. Visier does not receive a weakened copy of a rule; it can receive the result (for example a flag or a classification loaded as a property) and analyze it like any other data. Three reasons: an approximated rule rebuilt in Visier could answer differently from the real one; a rule that runs in one place has one thing to test and audit; and Visier stays a consumer while the SKL stays the authority. When a rule cannot be published, the validation step says so explicitly, so nobody assumes Visier enforces something it does not.

### 4.3 Metric definitions: symbolic in the SKL, executable in the target

| Layer | What it holds | Owner |
|----------------------|------------------------------------------------------------|----------------------|
| Definition (SKL) | A symbolic, tool-neutral expression over concept IDs, with period handling, aggregation, filters, units, test cases and version | Domain steward, with the semantic architect |
| Implementation (target) | An executable formula in the target's own syntax and objects, generated or written from the definition | The target's adapter |
| Evidence | Parity-test results for each release | Publishing service |

If the definition and an implementation disagree, the definition is correct and the implementation is the defect.

Illustrative example: the voluntary turnover rate for a period p is the number of separations in p whose reason is in Voluntary, divided by the average headcount over p.

```
VoluntaryTurnoverRate(p) =
    count { s in Separation(p) : reason(s) in Voluntary }
    / average Headcount(p)
```

Separation, Voluntary and Headcount are SKL concepts with governed definitions. The Visier adapter turns the expression into a Visier metric formula over Visier's subjects, dimensions and selection concepts; another target may get a different translation of the same definition.

## 5. Modeling standards

### 5.1 Properties of every term with a calculation

Output name and SKL ID; inputs, as SKL concept IDs; period and time handling; aggregation function; filters, expressed as concept membership; edge cases (nulls, zero denominators, partial periods); units; test cases (given these inputs, the result must be this number); version.

### 5.2 Authoring options

| | Machine-readable expression | Prose plus test cases |
|----------------------|------------------------------------------|------------------------------------------|
| What it is | A structured formula over concept IDs | A written definition with sample inputs and outputs |
| Adapter work | Generates or compiles the target formula | A person writes the target formula by hand |
| Drift risk | Lower; parity tests confirm the translation | Higher; tests are the only proof of a match |
| Recommendation | Use for pilot metrics | Acceptable only as a stopgap |

### 5.3 Modeling rules

1. The SKL definition wins, and changes are made only in the SKL.
2. The adapter translates the definition. Where the target cannot express part of it, the adapter reports it as untranslatable and does not approximate it.
3. Parity tests run on every release and block the publish on failure.
4. A metric the target cannot express is computed in the outbound services, and the result is loaded into the target as data.

### 5.4 Concepts with more than one parent

The canonical concept stays single in the SKL. For each additional parent context, the SKL mints a fully qualified term (for example "Parent A > Term") with its own ID, a reference to that parent and a link to the canonical concept ID. Visier receives one parent path per term, with the canonical ID as a property so analysis can still roll up by the single concept. The trade-off: summing across contexts double-counts, so metrics count by canonical ID or use one chosen view.

## 6. Skills

### 6.1 Two layers held side by side

| Layer | What it is |
|----------------------|------------------------------------------------------------------|
| ESCO-aligned reference set | ESCO is the European Commission's multilingual classification of skills, competences and occupations. The SKL carries a canonical skill set built on it, with stable IDs, labels, definitions and hierarchy, tracking ESCO's structure and identifiers rather than inventing its own. It gives a stable foundation under Visier's own skills ontology and a common starting point for mapping |
| Customer terms | Each customer describes skills in its own words and often has its own list of labels ("payroll processing", "payroll admin" and "running payroll" may be one skill), and may have skills ESCO does not list. The SKL keeps these as the customer's local terms, scoped to that customer |

### 6.2 Mapping customer terms

Each customer term is linked to a canonical skill by a match relation: exact or close match when it is the same or nearly the same; broader or narrower when it is a more general or more specific version; and, when nothing matches, a governed request creates a new local or canonical skill, which a steward approves. Every customer term then points to a shared canonical skill, so customers can be benchmarked and aggregated without erasing how each one talks, customers still see their own terms, and results publish per tenant with both the canonical ID and the customer's label.

### 6.3 Options

| Option | What it means | Trade-off |
|------------------------------|------------------------------------------|------------------------------------------|
| A. Map ESCO in the SKL, expose downstream (proposed) | The SKL holds the canonical skills and customer terms, linked by match relations; publishing writes the mapped result into Visier | Control and reuse; needs IDs reconciled with Visier's own skills ontology |
| B. Adopt Visier's skills ontology as is | Use the shipped skills and their hierarchy | Speed; customer terms and customization are limited (customization is a future option) |
| C. Per-customer skill sets only | Each customer's skills load as their own dimension | Fits each customer; no shared canonical set, so benchmarking and reuse suffer |

The recommendation is option A, held as TBD until the questions in section 13.2 (M2-Q3 to M2-Q8) are answered. Skills are not in the pilot.

## 7. Inbound semantic services: ESCO into the SKL

ESCO is published as downloads (SKOS-RDF, CSV and other formats) and through services and local APIs, with delta files between versions. The inbound service loads one release at a time.

![](media/v2.png){width="6in" height="3.4in"}

*Figure 3. Nothing from ESCO reaches the SKL without validation and steward approval (source proposal).*

| Step | What happens | Registry components |
|----------------------|------------------------------------------------------------|----------------------------------|
| Select release | Choose the ESCO version and languages | receive-request |
| Stage as received | Keep an immutable raw copy | extract-asset, screen-asset |
| Diff and validate | Compare with the previous release using the delta file; check IDs and structure | validate-graph; ESCO diff proposed (section 11.2) |
| Align to the SKL | Keep the ESCO URI as the ID | mapping-agent, map-schema |
| Customer mapping | Link customer terms by match relations | extract-candidates, match-candidates, vocabulary-agent, write-labels |
| Steward approves | A rejected release goes back to customer mapping with the steward's requested changes | release-agent (proposes); steward decides |
| Load new version | Provenance recorded | load-graph, register-asset |
| Release candidate | Signals the outbound services | validate-release, publish-release |

Only an approved release becomes a new SKL version and a candidate for publishing.

## 8. Outbound semantic services: publishing into Visier

### 8.1 One contract, one adapter per target

The publishing service has one contract and one adapter per execution point, so adding a target does not change the SKL. The flow is one-way, publish and subscribe. It takes only an approved release and runs the same steps for every target, with the Visier adapter doing the translation.

![](media/v4.png){width="6in" height="3.96in"}

*Figure 4. A release reaches Visier only after its checks pass, and is reconciled afterwards (source proposal).*

### 8.2 Publishing steps

| Step | What it does | Registry components |
|----------------------|------------------------------------------------------------|----------------------------------|
| Publish | Projects a versioned SKL release into the target's shape and delivers it | project-release, publish-release |
| Validate | Checks structure (for example the dimension types the target supports), unique IDs and parity tests before anything is delivered | validate-release; parity tests proposed (11.2) |
| Reconcile | Reads back what the target holds and compares it with the release | reconcile-target |
| Status and rollback | Reports release state and reverts to the previous version | reconcile-target, notify-consumers |
| Visier adapter | Maps concept schemes to Visier dimension types and selection concepts, writes through Visier's APIs inside a project, and stamps the SKL ID and version on every published object | vizier-target-adapter |

Failed checks send the work back to SKL authoring and never reach Visier. After a publish, the service reads Visier back; a mismatch triggers rollback and a drift flag for the steward. Anything the target cannot express is reported as untranslatable, not approximated.

### 8.3 Delivery through Visier's APIs

The publishing service batches changes into one Visier project (using the ProjectID header), so a publish lands as one production version instead of hundreds. The fallback is file-based or Direct Data Intake loading. Before committing to the API path, the status of the Dimensions API (currently Alpha) and its dimension-type limits must be confirmed with Visier.

### 8.4 Operational rules

1. Consumption only downstream: published dimensions, concepts and metrics in Visier are locked; any change starts in the SKL and flows through a publish; a reconciliation job flags any object in Visier that differs from its SKL source.
2. What stays in the SKL: ontology axioms and relations, mappings, rules, constraints, deontic norms, MTBH logic, and eligibility and compliance calculations. Services execute the logic; Visier receives results and dimensions.
3. Concepts with multiple parents follow the rule of section 5.4.
4. Publishing goes through the API layer, inside a Visier project, with the fallback of 8.3.
5. Every publish has a version, release notes, an approval and a rollback path. Nothing reaches production Visier without passing validation and the parity checks.

## 9. Operating model

### 9.1 Five layers, one owner of meaning

![](media/v5.png){width="5.6in" height="4.03in"}

*Figure 5. Stewards own meaning; engineering and Visier only apply it (source proposal).*

| Role | Accountable for |
|------------------------------|------------------------------------------------------------------|
| Semantic architect | SKL structure, modeling standards, the publishing contract and the multi-parent rule |
| Domain stewards (HR, benefits, compliance) | Meaning and correctness of terms, rules and calculations in their domain |
| Semantic engineers | The SKL platform, publishing services and per-target adapters |
| Visier model developer | Applying published releases in Visier, and blocking local edits to published objects |
| Governance council | Approving releases; resolving cross-domain conflicts and customer-term requests |

### 9.2 Element types

Rows marked proposed are design choices not yet agreed.

| Element | Modeled in the SKL as | Source | Steward | Published to Visier as | Quality check |
|-------------|------------------------|------------------|--------------|----------------------|----------------------|
| Terms | Concept with ID, label, definition, synonyms and status | Authored by stewards | Domain steward | Dimension members or property values | Definition review; duplicate and synonym check |
| Roles (proposed) | Concept linked to occupations by match relations | Customer and authored | HR steward | Role dimension members | Every role mapped or flagged |
| Skills | ESCO-aligned concept scheme plus customer terms linked by match relations | ESCO inbound; customer terms | Skills steward | Skills dimension (to be decided) | ID alignment to ESCO; queue of unmapped terms |
| Occupations | ESCO-aligned concept scheme with occupation-to-skill relations | ESCO inbound | Skills steward | Occupation dimension, relations flattened | Release diff against the ESCO delta file |
| Rules | Governed logic with test cases | Authored by stewards | Compliance or benefits steward | Selection concepts where expressible; otherwise run in services | Test cases pass; untranslatable report |
| Measures | Symbolic definition over concept IDs with test cases | Authored by stewards | Analytics steward, with the semantic architect | Metric formula as an implementation | Parity test on every release |

### 9.3 Lifecycle

1. Propose: a steward raises a change with its business reason.
2. Author: the change is modeled in the SKL with definitions and test cases.
3. Review: the steward and the architect check meaning and fit.
4. Validate: automated checks run on structure, IDs and parity tests.
5. Approve and release: the council approves a versioned release.
6. Publish: the service delivers it to Visier through the API layer, inside a project.
7. Reconcile: the service reads Visier back and flags any difference from the release.
8. Learn: drift and incidents feed back into standards and tests.

These are the same eight steps MVP1 uses for every asset, so MVP1's change lifecycle carries over unchanged.

## 10. Measurement

| Measure | What it shows |
|------------------------------------------------|------------------------------------------------------------|
| Share of Visier semantic objects sourced from the SKL | How far the SSOT has reached |
| Drift incidents per release, and time to resolve | Whether consumption-only holds |
| Parity-test failures caught before publish | Whether the checks catch errors upstream |
| Lead time from approved change to live in Visier | Speed of governed change |
| Cost to serve for the downturn advisory pilot, against the baseline the advisory deck proposes | Whether one governed change is cheaper than parallel edits |

The baseline cost to serve is measured before the pilot publishes anything.

## 11. Components

### 11.1 From the agent registry

| Component | Tier | Type | Role in MVP2 | Registry phase |
|------------------------|-----------|-------------|------------------------------------------|-----------------------------|
| receive-request, extract-asset, screen-asset, load-graph, register-asset | Inbound | Microservices | ESCO release intake (section 7) | Phase 1, G1 8 Mar 2027 |
| validate-graph | Inbound | Microservice | Structure and ID checks on an ESCO release | Phase 1, G1 8 Mar 2027 |
| mapping-agent, map-schema | Inbound, processing | Agent, microservice | Align ESCO to the SKL | Phase 1, G1 8 Mar 2027 |
| extract-candidates, match-candidates, vocabulary-agent, write-labels | Processing | Microservices, agent | Customer terms and alternate labels mapped by match relations | Phase 1, G1 8 Mar 2027 |
| validate-release, release-agent | Processing | Microservice, agent | Release candidate checks; readiness and breaking-change judgement | Phase 1, G1 8 Mar 2027 |
| publish-release | Outbound | Microservice | Promote an approved release with a permanent version graph | Phase 1, G1 8 Mar 2027 |
| record-usage | Common | Microservice | Which consumers use each released term | Phase 1, G1 8 Mar 2027 |
| project-release | Outbound | Microservice | Project a release into a target's model through its adapter | Phase 2, G2 3 May 2027 |
| vizier-target-adapter | Outbound | Microservice | The Visier adapter (registry ID spelled "vizier") | Phase 2, G2 3 May 2027 |
| reconcile-target | Outbound | Microservice | Read back, report drift, roll back by version | Phase 2, G2 3 May 2027 |
| export-release, notify-consumers | Outbound | Microservices | Release files; change summaries to subscribers | Phase 2, G2 3 May 2027 |
| subscription-agent, impact-agent | Outbound, processing | Agents | Who a release concerns; what a change affects | Phase 2, G2 3 May 2027 |
| submit-change-request | Common | Microservice | Consumer-facing change requests (term, label, metric, rule) | Phase 3, G3 24 May 2027 |
| record-evidence | Common | Microservice | System of record for publish records and drift reports | Phase 3, G3 24 May 2027 |
| evaluate-decision | Common | Microservice | Breaker gateway for the publish verdict | Phase 0, G0 21 Dec 2026 |

### 11.2 Not yet in the registry

| Proposed component | Tier | Why it is needed |
|------------------------|-----------|------------------------------------------------------------|
| run-parity-tests | Outbound | Runs each metric's test cases against the target implementation on every release and blocks the publish on failure (rule 3 of 5.3); today no registry component owns parity |
| diff-source-release | Inbound | Compares an ESCO release with the last loaded one using ESCO's delta file, so the steward reviews only what changed |
| decision-api (shared with MVP1) | Processing | Computes the metrics and rules a target cannot express, so the result loads as data (rule 4 of 5.3); also proposed for MVP1 (08.2) |
| Untranslatable report | Outbound | Could be an output of project-release rather than a new component; to settle when project-release is specified |

## 12. Roadmap

### 12.1 Pilot scope

The pilot covers the downturn workforce advisory vocabularies: employment actions such as furlough, reduced hours and reduction in force, with their reasons and benefit classes. They are authored in the SKL; a small set of dimensions and selection concepts is published into Visier; and reconciliation and parity checks run end to end, after the baseline cost to serve is measured. Skills (section 6) are outside the pilot.

### 12.2 Proposed gates

The source proposal has no schedule. These gates are proposed here, in the gate style of MVP1, and are not dated.

| Gate | Name | Passed when |
|---------|--------------------|------------------------------------------------------------|
| V-G0 | Decided | M2-D1 to M2-D3 approved; Visier has confirmed the Dimensions API status and limits, and the delivery path (API or fallback) is chosen |
| V-G1 | Authored | Pilot vocabularies authored in the SKL with definitions, test cases and SKL IDs; steward review done; baseline cost to serve measured |
| V-G2 | First publish | A versioned release projected by the Visier adapter, validated, and published inside one Visier project; published objects locked in Visier |
| V-G3 | Reconciled | Reconciliation and parity checks run on a second release; a forced edit in Visier is detected as drift and rolled back; the five measures of section 10 reported |

### 12.3 When the pilot can run

V-G2 needs project-release, vizier-target-adapter and reconcile-target, which the registry plans for the SKL Semantic Services Baseline's Phase 2 (G2, 3 May 2027). Unless those components move earlier, V-G2 falls after 3 May 2027. V-G0 and V-G1 need no new components beyond Phase 1 and can run earlier. MVP2 also follows MVP1 in the KE Roadmap queue, so the KE Roadmap app will place it after MVP1's gates and these prerequisites once a requested start is set.

### 12.4 Dependencies

| Dependency | Owner (proposed) | Needed by |
|------------------------------------------------|----------------------|-----------|
| Visier confirms the Dimensions API status, roadmap and dimension-type limits | Semantic architect with Visier | V-G0 |
| Visier tenant access for the pilot, with permission to lock published objects | Visier model developer | V-G2 |
| Steward named for the downturn advisory vocabularies | Governance council | V-G1 |
| Baseline cost to serve, as the advisory deck proposes | Enterprise Analytics | V-G1 |
| project-release, vizier-target-adapter and reconcile-target built (Baseline Phase 2) | Semantic engineers | V-G2 |
| Governance council seated to approve releases (Baseline G0) | Executive sponsor | V-G2 |

## 13. Risks, decisions and next steps

### 13.1 Risks

| Risk | Mitigation |
|------------------------------------------------|------------------------------------------------------------|
| The Dimensions API is Alpha and limited to leveled and parent-child types | Confirm status and roadmap with Visier; keep file-based or Direct Data Intake loading as the fallback |
| Visier admins edit published objects | Lock them, and reconcile on every release |
| Flattening loses semantics (multiple parents, relations) | Fully qualified terms with canonical IDs; ontology kept in the SKL |
| Summing across qualified terms double-counts | Metrics count by canonical ID, or use one chosen view |
| Calculations drift between the SKL and Visier metrics | Test cases in the SKL, with parity tests on every release |
| Skill IDs do not line up with ESCO or Visier's ontology | Resolve in the skills decision before any skills publish |

### 13.2 Open questions

| ID | Question | Owner (proposed) |
|------|------------------------------------------------------------------|----------------------|
| M2-Q1 | Is MVP2 this publishing program, the "next domain and production path" of the MVP1 briefing, or both? | Executive sponsor |
| M2-Q2 | Confirm the architecture principles of 3.2 against enterprise standards | Enterprise Architecture |
| M2-Q3 | How are versions controlled in the SKL, and how is publishing to each endpoint versioned? | Semantic architect |
| M2-Q4 | How do Visier's skill IDs relate to ESCO identifiers, and how much has Visier changed from ESCO? | Skills steward with Visier |
| M2-Q5 | Load alongside Visier's skills dimension or replace it, and what does that do to its prebuilt metrics? | Skills steward |
| M2-Q6 | Which ESCO version and licence terms apply, and who owns updates? | Skills steward |
| M2-Q7 | Who approves changes to customer labels (terms and mappings)? | Governance council |
| M2-Q8 | How are customer terms that do not map to a canonical term handled and approved? | Governance council |
| M2-Q9 | Is Roles (proposed in 9.2) in scope, and who stewards it? | HR steward |

### 13.3 Next steps

1. Take the three decisions of section 2.3 to the enterprise architecture forum.
2. Confirm the Dimensions API status with Visier and choose the delivery path (V-G0).
3. Settle M2-Q1, so the KE Roadmap carries one definition of MVP2.
4. Add run-parity-tests and diff-source-release to the registry, and decide whether the untranslatable report belongs to project-release.
5. Name the steward for the downturn advisory vocabularies and measure the baseline cost to serve (V-G1).
6. Set MVP2's requested start in the KE Roadmap so the queue can schedule it after MVP1 and the Baseline's Phase 2.
