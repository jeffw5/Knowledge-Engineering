# CHG-003 · Three-level requirements model and lineage rules by level (LIN 0.2.0, proposed)

*Proposed (CHG-003) · 2026-12-28 · supersedes CHG-002 (LIN 0.1.0), which was never adopted.*

Defines the requirements model as three levels, **desired outcomes > requirements (features and sub-features) > specifications (SysML v2)**, with mappings within and between the levels, lineage back to strategy and policy (regulations, standards, guidelines) and forward to the execution roadmaps for the SSOT, SKL updates and the Semantic Services registry (agents and microservices). The checks are grouped by level. The architecture is Requirements Engineering Architecture 2.0, section 12.

## The levels

| Level | Holds | Mappings within | Link to the level above | Owner |
|---|---|---|---|---|
| Desired outcomes | job:Outcome (job:FunctionalOutcome, job:EmotionalOutcome), in the context of job:PersonaInstance, job:Job and job:JobStep pinned from Customer 360 | map:refines, map:dependsOn, map:conflictsWith, map:contributesTo | none: the top level. Back to strategy by map:servesObjective; to policy by map:governedBy | Outcome owner |
| Requirements (features and sub-features) | pm:Feature and pm:SubFeature, in a project, initiative and portfolio | pm:subFeatureOf (refines), map:dependsOn, map:conflictsWith, map:contributesTo | pm:addressesOutcome approved outcomes | Product owner with the architect |
| Specifications (SysML v2) | SysML v2 requirement definitions (req:Requirement, the RDSG shall-statements, with req:UCAConstraint and req:AcceptanceCriterion), dp:DesignParameter, spec:ProcessVariable, spec:DesignElement and spec:Interface | req:refines, req:dependsOn, req:conflictsWith; req:satisfiedBy, spec:realizes, spec:implementedBy; spec:Interface between design elements | req:allocatedTo an approved feature or sub-feature; spec:inFeature for design elements | Architect |

| Context | Holds | Links | Owner |
|---|---|---|---|
| Strategy | pm:StrategicObjective and pm:Capability pinned from the Business Architecture (proposed namespace https://www.insperity.com/resource/business-architecture/, pending Business Architecture decision B2), with pm:Portfolio, pm:Initiative and pm:Project in the REG | map:servesObjective (outcome, feature), map:realizesCapability (feature); pm:inPortfolio, pm:inInitiative, pm:inProject | Business Architecture (strategy owner); portfolio owner |
| Policy | gov:Policy pinned from the SKL (identity) with gov:policyKind Regulation, Standard, Guideline or Internal policy; its logic in SSOT items | map:governedBy at every level; req:governedBy on a shall-statement names the SSOT item version | SKL domain stewards (identity); SSOT pillar owners (logic) |
| Execution roadmaps | pm:ExecutionRoadmap of kind SSOT, SKL or Registry, holding pm:RoadmapItem records: gov:SSOTChangeRequest, gov:SKLUpdateRequest and pm:RegistryEntryProposal (agent, microservice or skill), each in a wave with an owner | pm:fulfils a specification element; pm:inRoadmap; pm:wave; pm:dependsOn | SSOT pillar owners, SKL domain stewards, Semantic Services registry owner |

## Rules by level

Rule IDs name the level: **LO** outcome, **LR** requirement, **LS** specification, **LX** across levels and at release, **RM** execution roadmap. **Blocks** stops the write or the next baseline; **Blocks the baseline** stops a freeze; **Advisory** must be accepted or acted on before a baseline.

### Outcome level

| ID | Rule | Effect | Replaces |
|---|---|---|---|
| LO-01 | **Persona instance conforms to a persona model.** Every persona instance instantiates exactly one pinned persona model. | Blocks | LIN-001 |
| LO-02 | **Job chain.** Every job is performed by a persona model, and every job step belongs to exactly one job. | Blocks | LIN-002 |
| LO-03 | **Outcome is typed and anchored.** Every outcome belongs to exactly one job step and is functional or emotional. A functional outcome states a direction and a metric; an emotional outcome states a direction. | Blocks | LIN-003 |
| LO-04 | **Outcome evidence.** Every outcome is evidenced by at least one persona instance. | Advisory | LIN-004 |
| LO-05 | **People approve outcomes.** An outcome is Approved only when its latest review is an Approved decision by a named person with decision rights, on a recorded date. | Blocks | LIN-005 |
| LO-06 | **Outcome mappings stay at the outcome level.** map:refines, map:dependsOn, map:conflictsWith and map:contributesTo from an outcome point to another outcome, and refines and dependsOn never form a cycle. | Blocks | new |
| LO-07 | **No unresolved conflict between approved outcomes.** Two approved outcomes linked by map:conflictsWith need a recorded resolution before the next baseline. | Blocks the baseline | new |
| LO-08 | **Approved outcomes serve the strategy.** Every approved outcome serves at least one strategic objective pinned from the Business Architecture. | Advisory | new |
| LO-09 | **Approved outcomes have a measured value gap.** Every approved outcome has a value gap from fielded Job Study results, not example data. | Advisory | new |

### Requirement level

| ID | Rule | Effect | Replaces |
|---|---|---|---|
| LR-01 | **Requirements come from approved outcomes.** Every top-level feature addresses at least one outcome, and every outcome it addresses is Approved. | Blocks | LIN-006 |
| LR-02 | **Sub-feature parentage and provenance.** Every sub-feature has exactly one parent, addresses only outcomes of its parent, and records the registry entry and version that proposed it when an agent did. | Blocks | LIN-007 |
| LR-03 | **People approve requirements.** A feature or sub-feature is Approved only when its latest review is an Approved decision by a named person with decision rights, on a recorded date. An agent recommends; it never approves. | Blocks | LIN-005 |
| LR-04 | **Requirements sit in the portfolio.** Every top-level feature reaches a portfolio through its project and initiative. | Blocks | LIN-010 |
| LR-05 | **Requirement mappings stay at the requirement level.** map:dependsOn, map:conflictsWith and map:contributesTo from a feature point to another feature or sub-feature; dependsOn never forms a cycle, and no approved feature depends on a rejected one. | Blocks | new |
| LR-06 | **No unresolved conflict between approved requirements.** Two approved features linked by map:conflictsWith need a recorded resolution before the next baseline. | Blocks the baseline | new |
| LR-07 | **Policy is carried from outcomes to requirements.** A feature is governed by every policy that governs an outcome it addresses. | Blocks the baseline | new |
| LR-08 | **Requirements serve the strategy.** Every approved top-level feature realizes a capability or serves a strategic objective. | Advisory | new |
| LR-09 | **Approved outcomes are covered.** Every approved outcome is addressed by an approved feature or carries a Deferred review. | Advisory | LIN-016 |

### Specification level

| ID | Rule | Effect | Replaces |
|---|---|---|---|
| LS-01 | **Specifications sit on approved requirements.** A shall-statement is Validated or later only when the feature or sub-feature it is allocated to is Approved. | Blocks | LIN-008 |
| LS-02 | **Shall-statement upstream chain.** Every shall-statement derives from a stakeholder need that names a persona instance, addresses an outcome its feature addresses, and carries a Right Value anchor. | Blocks | LIN-009 |
| LS-03 | **Specification chain is closed.** Every Validated or Active shall-statement is satisfied by a design parameter that a design element realizes. | Blocks the baseline | LIN-011 |
| LS-04 | **Design elements specify approved requirements.** Every design element sits in an approved feature or sub-feature and traces back to a shall-statement. | Blocks the baseline | LIN-016 |
| LS-05 | **Policy is carried from requirements to specifications.** Every policy that governs an approved feature is governed by at least one shall-statement allocated to that feature or its sub-features, naming the SSOT item version. | Blocks the baseline | new |
| LS-06 | **The specification checks pass.** The eleven consistency, overlap and conflict checks of section 9, and the three added in 1.1, run at this level. | Blocks | new |

### Across levels

| ID | Rule | Effect | Replaces |
|---|---|---|---|
| LX-01 | **Mappings cross levels only by the defined links.** A link between levels is one of pm:addressesOutcome (requirement to outcome), req:allocatedTo or spec:inFeature (specification to requirement); a within-level map: link never crosses a level. | Blocks | new |
| LX-02 | **Suspect links after a change upstream.** When an outcome, feature, objective or policy is revised, rejected, re-versioned or retired after something downstream was approved, each downstream link becomes suspect until a person clears it or re-reviews. | Blocks the baseline | LIN-015 |
| LX-03 | **No open blocking finding in the lineage.** A baseline is frozen only when no blocking finding is open on any element in its lineage. | Blocks the baseline | LIN-012 |
| LX-04 | **Baselines pin what they were traced to.** Every baseline records its SKL and SSOT snapshots, the lineage rule set, and the Customer 360 and Business Architecture pins it was traced to. | Blocks | LIN-013 |
| LX-05 | **Verification closes the lineage.** A baseline is released as verified only when every Must acceptance criterion in it has a Passed result built against it. | Blocks the baseline | LIN-014 |

### Execution roadmap

| ID | Rule | Effect | Replaces |
|---|---|---|---|
| RM-01 | **Agents and services are on the registry roadmap.** Every design element that is an agent or a service names a released registry entry, or is fulfilled by an item on the Registry roadmap. | Blocks the baseline | new |
| RM-02 | **SSOT and SKL work is on its roadmap.** Every SSOT change request and SKL update request raised by a shall-statement in the baseline is on the SSOT or SKL roadmap, in a wave, with an owner. | Blocks the baseline | new |
| RM-03 | **Roadmap items trace back.** Every roadmap item fulfils at least one specification element, so no roadmap work is orphaned from the requirements. | Advisory | new |
| RM-04 | **Roadmap order follows the change order.** A roadmap item is not scheduled before an item it depends on, and a registry entry that needs a new SSOT rule or SKL concept waits for it. | Advisory | new |

### Measures

| ID | Measure | Level | Formula | Target |
|---|---|---|---|---|
| LM-01 | Outcome readiness | Outcome level | Approved outcomes with evidence, a strategic objective and a fielded value gap, divided by approved outcomes | Target 100% before a release |
| LM-02 | Outcome coverage | Requirement level | Approved outcomes addressed by an approved feature, divided by approved outcomes (deferred outcomes are not counted) | Target 100% before a release |
| LM-03 | Requirement readiness | Requirement level | Approved features with a portfolio chain, a strategy link and every inherited policy carried, divided by approved features | Target 100% at each baseline |
| LM-04 | Specification completeness | Specification level | Live shall-statements whose chain resolves from persona instance through an approved feature to a design element, divided by live shall-statements | Target 100% at each baseline |
| LM-05 | Verification closure | Across levels | Must criteria in the latest baseline with a Passed result built against it, divided by Must criteria in that baseline | Target 100% for a verified release |
| LM-06 | Roadmap coverage | Execution roadmap | Specification elements that need SSOT, SKL or registry work with a roadmap item, divided by those that need it | Target 100% at each baseline |
| LM-07 | Open violations by level | Across levels | Blocking rule violations open in the working graphs, counted per level | Target 0 at freeze |

## REG terms the rules use

Proposed in REA 2.0 section 6.7; added to the REG ontology with RE Workbench 2.0.

| Term | Kind | Meaning |
|---|---|---|
| `map:refines, map:dependsOn, map:conflictsWith, map:contributesTo` | Properties | The mapping vocabulary inside a level. Both ends sit at the same level. pm:subFeatureOf is the refines link for features; req:refines, req:dependsOn and req:conflictsWith are sub-properties for shall-statements. |
| `map:conflictResolution` | Property | On a conflictsWith pair, the decision that resolves it (a gov:Decision or a Deferred review); an unresolved conflict between approved elements blocks a baseline. |
| `map:servesObjective, map:realizesCapability` | Properties | An outcome or feature to the strategic objective it serves; a feature to the capability it realizes or uplifts. |
| `pm:StrategicObjective, pm:Capability` | Classes | Pinned copies of Business Architecture objectives and capabilities, each with skos:exactMatch to its source. |
| `map:governedBy` | Property | An element at any level to the policy that governs it. A sub-property chain carries it down: a feature inherits the policies of the outcomes it addresses. |
| `gov:policyKind` | Property | Regulation, Standard, Guideline or Internal policy. |
| `gov:implementsPolicy` | Property | An SSOT item version to the policy whose logic it implements (SAE E1: the SKL owns policy identity, the SSOT its logic). |
| `pm:ExecutionRoadmap, pm:RoadmapItem, pm:RegistryEntryProposal` | Classes | A roadmap for one target (SSOT, SKL or Registry) and the items in it. gov:SSOTChangeRequest and gov:SKLUpdateRequest become kinds of pm:RoadmapItem. |
| `pm:roadmapKind, pm:inRoadmap, pm:wave, pm:fulfils, pm:owner` | Properties | The target of a roadmap; the roadmap an item is in; its wave (1, 2, 3 ...); the specification element it fulfils; who owns it. |
| `spec:registryEntry, spec:registryStatus` | Properties | A design element (agent or service) to its Semantic Services registry entry, and whether that entry is Released or Planned. |
| `spec:strategyPin, spec:sourcePin` | Properties | The Business Architecture and Customer 360 pins a baseline was traced to. |

## Registry changes (group ss-reg)

| Change | Entry | Runtime | REG service | What changes |
|---|---|---|---|---|
| change | `check-lineage` | Microservice, code | Validation | Runs LIN 0.2.0 by level (LO, LR, LS, LX, RM) and reports violations per level. |
| change | `compute-lineage-measures` | Microservice, code | Analysis | Computes LM-01 to LM-07. |
| change | `trace-lineage` | Microservice, code | Trace | Walks back to strategy and policy and forward to roadmap items as well as through the three levels. |
| change | `flag-suspect-links` | Microservice, code | Trace | Also fires on a change to a pinned objective, capability or policy (LX-02). |
| change | `lineage-agent` | Agent, skill reg-lineage | Analysis | Repairs LR-01, LR-07, LR-09 and LS-05 violations by proposing links or deferrals. |
| change | `decomposition-agent` | Agent, skill reg-decomposition | Authoring | Unchanged in scope: proposes sub-features (LR-02). |
| change | `review-preparation-agent` | Agent, skill reg-review-packet | Analysis | Adds strategy, policy and value-gap context to review packets. |
| add | `mapping-agent` | Agent, skill reg-mapping | Analysis | Proposes refines, dependsOn, conflictsWith and contributesTo links within a level from the statements and the structured form; never approves (LO-06, LO-07, LR-05, LR-06). Allowed actions: propose-mapping, propose-conflict, request-review. |
| add | `build-execution-roadmap` | Microservice, code | Generation | From a baseline, groups the SSOT change requests, SKL update requests and registry entry proposals into the three execution roadmaps by wave and checks RM-01 to RM-04. |
| add | `pin-sources` | Microservice, code | Authoring | Pins Customer 360 (personas to demand requests) and the Business Architecture (objectives and capabilities) into the REG with skos:exactMatch and records each pin. |

## Files

| File | What it is |
|---|---|
| `levels_spec.py` | The single source: levels, context, terms, rules, measures, registry changes. Edit this, then regenerate |
| `gen.py` | Writes every file below from the spec |
| `gen_js.py` | Writes `assets/re-lineage-rules.js` for RE Workbench 2.0 from the same spec, so the workbench checks and the shapes stay one rule set: `python3 gen_js.py "<RE Workbench>/assets/re-lineage-rules.js"` |
| `ssot-lineage-rules-0.2.0.ttl` | The rules and measures as SSOT items with Rules Map fields (`ssotv:`), `lin:replaces` for the LIN 0.1.0 IDs, and the SHACL shapes that check them |
| `rules-map-rows-LIN-0.2.0.json` | The same rows for the SSOT Rules, Logic & Calcs registry (KE Governance) |
| `supersession-LIN-0.1.0-to-0.2.0.json` | Which new rule takes over each LIN 0.1.0 rule and measure |
| `registry-delta-ss-reg-0.2.0.json` | Changes to the ss-reg registry entries proposed in CHG-002, and three new entries |
| `test_shapes.py` | A clean three-level chain raises nothing; each of the 33 seeded defects raises its own rule |

## Regenerate and test

```
python3 gen.py .
python3 test_shapes.py ssot-lineage-rules-0.2.0.ttl
```

The shapes use SPARQL constraints without VALUES, MINUS or SERVICE, as SHACL requires, and pass pySHACL 0.40.

## To adopt after approval

In the change order: Governance Architecture first, then the SSOT, then the architectures, then the registry and the workbench.

1. Version the Governance Architecture and the SSOT Catalog to carry lineage rules by level (REA 2.0 decision RE-D14).
2. Add the rows in `rules-map-rows-LIN-0.2.0.json` to the SSOT Rules, Logic & Calcs registry and load the Turtle into the SSOT graph. Do not load LIN 0.1.0.
3. Approve Requirements Engineering Architecture 2.0.
4. Apply the registry delta to the Semantic Services registry (group ss-reg).
5. Build RE Workbench 2.0 to REA 2.0: REG ontology 2.0 with the section 6.7 terms, the sidebar regrouped as Outcomes, Requirements, Specifications and Execution roadmap, Feature Authoring, mapping editors per level, strategy and policy pins, and the execution roadmap view.
6. Pin the rule set in the REG SSOT snapshot; baselines then record LIN 0.2.0.
