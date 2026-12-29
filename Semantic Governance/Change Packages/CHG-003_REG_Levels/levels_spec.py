"""Single source for the three-level requirements model (CHG-003, 0.1.0, proposed 28 Dec 2026).

Desired outcomes > requirements (features and sub-features) > specifications (SysML v2), with
mappings within and between the levels, lineage back to strategy and policy, and forward to the
execution roadmaps for the SSOT, SKL updates and the Semantic Services registry. Checks are grouped
by level. This rule set, LIN 0.2.0, supersedes LIN 0.1.0 (CHG-002) before that is adopted.

Everything that names a level, term, rule, measure or registry entry is generated from this file:
the SSOT items (Turtle with SHACL, Rules Map rows), the supersession map, the registry delta and the
REA 2.0 tables.
"""

VERSION = '0.2.0'
DATE = '2026-12-28'
STATUS = 'Proposed (CHG-003)'
RULESET = 'LIN ' + VERSION
SRC = 'Requirements Engineering Architecture 2.0, section 12; CHG-003'

# ---------------------------------------------------------------------------------------
# Levels. key, label, what it holds (REG classes), mappings within, link to the level above, owner, tool
LEVELS = [
    ('outcome', 'Desired outcomes',
     'job:Outcome (job:FunctionalOutcome, job:EmotionalOutcome), in the context of job:PersonaInstance, job:Job and job:JobStep pinned from Customer 360',
     'map:refines, map:dependsOn, map:conflictsWith, map:contributesTo',
     'none: the top level. Back to strategy by map:servesObjective; to policy by map:governedBy',
     'Outcome owner', 'Customer Evidence Pin; Outcome Approval'),
    ('requirement', 'Requirements (features and sub-features)',
     'pm:Feature and pm:SubFeature, in a project, initiative and portfolio',
     'pm:subFeatureOf (refines), map:dependsOn, map:conflictsWith, map:contributesTo',
     'pm:addressesOutcome approved outcomes',
     'Product owner with the architect', 'Feature Authoring (RE Workbench 2.0); Feature Approval'),
    ('specification', 'Specifications (SysML v2)',
     'SysML v2 requirement definitions (req:Requirement, the RDSG shall-statements, with req:UCAConstraint and req:AcceptanceCriterion), dp:DesignParameter, spec:ProcessVariable, spec:DesignElement and spec:Interface',
     'req:refines, req:dependsOn, req:conflictsWith; req:satisfiedBy, spec:realizes, spec:implementedBy; spec:Interface between design elements',
     'req:allocatedTo an approved feature or sub-feature; spec:inFeature for design elements',
     'Architect', 'RE Authoring; Specification Layer'),
]

# Context: what the levels trace back to, and forward to.
CONTEXT = [
    ('strategy', 'Strategy', 'pm:StrategicObjective and pm:Capability pinned from the Business Architecture (proposed namespace https://www.insperity.com/resource/business-architecture/, pending Business Architecture decision B2), with pm:Portfolio, pm:Initiative and pm:Project in the REG',
     'map:servesObjective (outcome, feature), map:realizesCapability (feature); pm:inPortfolio, pm:inInitiative, pm:inProject', 'Business Architecture (strategy owner); portfolio owner'),
    ('policy', 'Policy', 'gov:Policy pinned from the SKL (identity) with gov:policyKind Regulation, Standard, Guideline or Internal policy; its logic in SSOT items',
     'map:governedBy at every level; req:governedBy on a shall-statement names the SSOT item version', 'SKL domain stewards (identity); SSOT pillar owners (logic)'),
    ('roadmap', 'Execution roadmaps', 'pm:ExecutionRoadmap of kind SSOT, SKL or Registry, holding pm:RoadmapItem records: gov:SSOTChangeRequest, gov:SKLUpdateRequest and pm:RegistryEntryProposal (agent, microservice or skill), each in a wave with an owner',
     'pm:fulfils a specification element; pm:inRoadmap; pm:wave; pm:dependsOn', 'SSOT pillar owners, SKL domain stewards, Semantic Services registry owner'),
]

# ---------------------------------------------------------------------------------------
# REG terms proposed in REA 2.0 section 6.7 (implemented in REG ontology 2.0 with RE Workbench 2.0).
# term, kind, meaning
TERMS = [
    ('map:refines, map:dependsOn, map:conflictsWith, map:contributesTo', 'Properties',
     'The mapping vocabulary inside a level. Both ends sit at the same level. pm:subFeatureOf is the refines link for features; req:refines, req:dependsOn and req:conflictsWith are sub-properties for shall-statements.'),
    ('map:conflictResolution', 'Property', 'On a conflictsWith pair, the decision that resolves it (a gov:Decision or a Deferred review); an unresolved conflict between approved elements blocks a baseline.'),
    ('map:servesObjective, map:realizesCapability', 'Properties', 'An outcome or feature to the strategic objective it serves; a feature to the capability it realizes or uplifts.'),
    ('pm:StrategicObjective, pm:Capability', 'Classes', 'Pinned copies of Business Architecture objectives and capabilities, each with skos:exactMatch to its source.'),
    ('map:governedBy', 'Property', 'An element at any level to the policy that governs it. A sub-property chain carries it down: a feature inherits the policies of the outcomes it addresses.'),
    ('gov:policyKind', 'Property', 'Regulation, Standard, Guideline or Internal policy.'),
    ('gov:implementsPolicy', 'Property', 'An SSOT item version to the policy whose logic it implements (SAE E1: the SKL owns policy identity, the SSOT its logic).'),
    ('pm:ExecutionRoadmap, pm:RoadmapItem, pm:RegistryEntryProposal', 'Classes', 'A roadmap for one target (SSOT, SKL or Registry) and the items in it. gov:SSOTChangeRequest and gov:SKLUpdateRequest become kinds of pm:RoadmapItem.'),
    ('pm:roadmapKind, pm:inRoadmap, pm:wave, pm:fulfils, pm:owner', 'Properties', 'The target of a roadmap; the roadmap an item is in; its wave (1, 2, 3 ...); the specification element it fulfils; who owns it.'),
    ('spec:registryEntry, spec:registryStatus', 'Properties', 'A design element (agent or service) to its Semantic Services registry entry, and whether that entry is Released or Planned.'),
    ('spec:strategyPin, spec:sourcePin', 'Properties', 'The Business Architecture and Customer 360 pins a baseline was traced to.'),
]

# ---------------------------------------------------------------------------------------
# Rules. id, name, level, effect, text, logic, fix, replaces (LIN 0.1.0 ids), components
#   effect: 'block' (the write or the next baseline), 'baseline' (at freeze only), 'advisory'
#   level:  outcome | requirement | specification | cross | roadmap
RULES = [
    # --- outcome level
    ('LO-01', 'Persona instance conforms to a persona model', 'outcome', 'block',
     'Every persona instance instantiates exactly one pinned persona model.',
     'job:PersonaInstance has exactly one job:instanceOf whose value is a job:Persona.',
     'Link the instance to its persona model in Customer 360, then pin again.', ['LIN-001'], ['check-lineage']),
    ('LO-02', 'Job chain', 'outcome', 'block',
     'Every job is performed by a persona model, and every job step belongs to exactly one job.',
     'job:Job has at least one job:performedBy; job:JobStep has exactly one job:stepOf.',
     'Add the missing job or persona link in Customer 360, then pin again.', ['LIN-002'], ['check-lineage']),
    ('LO-03', 'Outcome is typed and anchored', 'outcome', 'block',
     'Every outcome belongs to exactly one job step and is functional or emotional. A functional outcome states a direction and a metric; an emotional outcome states a direction.',
     'job:Outcome has exactly one job:outcomeOf and exactly one of job:FunctionalOutcome or job:EmotionalOutcome, with job:direction, and job:metric when functional.',
     'Complete the outcome statement in Outcome Review.', ['LIN-003'], ['check-lineage']),
    ('LO-04', 'Outcome evidence', 'outcome', 'advisory',
     'Every outcome is evidenced by at least one persona instance.',
     'job:Outcome has at least one job:evidencedBy whose value is a job:PersonaInstance.',
     'Link the interviews that support the outcome, or record why none exists.', ['LIN-004'], ['check-lineage', 'review-preparation-agent']),
    ('LO-05', 'People approve outcomes', 'outcome', 'block',
     'An outcome is Approved only when its latest review is an Approved decision by a named person with decision rights, on a recorded date.',
     'Every job:Outcome with gov:approvalStatus "Approved" has a latest human gov:Review with decision Approved, a reviewer, decision rights and a date.',
     'Have the outcome owner record the review in Outcome Approval.', ['LIN-005'], ['check-lineage', 'review-preparation-agent']),
    ('LO-06', 'Outcome mappings stay at the outcome level', 'outcome', 'block',
     'map:refines, map:dependsOn, map:conflictsWith and map:contributesTo from an outcome point to another outcome, and refines and dependsOn never form a cycle.',
     'The object of each map: link from a job:Outcome is a job:Outcome; no outcome reaches itself by map:refines+ or map:dependsOn+.',
     'Point the link at an outcome, or move it to the level where it belongs.', [], ['check-lineage', 'mapping-agent']),
    ('LO-07', 'No unresolved conflict between approved outcomes', 'outcome', 'baseline',
     'Two approved outcomes linked by map:conflictsWith need a recorded resolution before the next baseline.',
     'For each map:conflictsWith pair of Approved job:Outcome, the link carries map:conflictResolution, or one of the two is Deferred.',
     'Record the trade-off decision, or defer one outcome, in Outcome Approval.', [], ['check-lineage', 'mapping-agent']),
    ('LO-08', 'Approved outcomes serve the strategy', 'outcome', 'advisory',
     'Every approved outcome serves at least one strategic objective pinned from the Business Architecture.',
     'Every job:Outcome with gov:approvalStatus "Approved" has map:servesObjective to a pm:StrategicObjective.',
     'Link the outcome to the objective it serves, or record why it stands alone.', [], ['check-lineage', 'trace-lineage']),
    ('LO-09', 'Approved outcomes have a measured value gap', 'outcome', 'advisory',
     'Every approved outcome has a value gap from fielded Job Study results, not example data.',
     'Every Approved job:Outcome is the job:gapOf a job:ValueGap whose job:exampleData is not true.',
     'Load real Job Study results and pin Customer 360 again.', [], ['check-lineage']),
    # --- requirement level
    ('LR-01', 'Requirements come from approved outcomes', 'requirement', 'block',
     'Every top-level feature addresses at least one outcome, and every outcome it addresses is Approved.',
     'pm:Feature that is not a pm:SubFeature has pm:addressesOutcome, and each value has gov:approvalStatus "Approved".',
     'Link the feature to approved outcomes, or get the outcome approved first.', ['LIN-006'], ['check-lineage', 'lineage-agent']),
    ('LR-02', 'Sub-feature parentage and provenance', 'requirement', 'block',
     'Every sub-feature has exactly one parent, addresses only outcomes of its parent, and records the registry entry and version that proposed it when an agent did.',
     'pm:SubFeature has exactly one pm:subFeatureOf; its pm:addressesOutcome values are its parent\'s; pm:generatedBy matches entry@major.minor.patch.',
     'Fix the parent or the outcomes in Feature Authoring.', ['LIN-007'], ['check-lineage', 'decomposition-agent']),
    ('LR-03', 'People approve requirements', 'requirement', 'block',
     'A feature or sub-feature is Approved only when its latest review is an Approved decision by a named person with decision rights, on a recorded date. An agent recommends; it never approves.',
     'Every pm:Feature with gov:approvalStatus "Approved" has a latest human gov:Review with decision Approved, a reviewer, decision rights and a date.',
     'Have the product owner and architect record the review in Feature Approval.', ['LIN-005'], ['check-lineage', 'review-preparation-agent']),
    ('LR-04', 'Requirements sit in the portfolio', 'requirement', 'block',
     'Every top-level feature reaches a portfolio through its project and initiative.',
     'pm:Feature that is not a pm:SubFeature has pm:inProject/pm:inInitiative/pm:inPortfolio.',
     'Place the feature in a project of an initiative of a portfolio.', ['LIN-010'], ['check-lineage']),
    ('LR-05', 'Requirement mappings stay at the requirement level', 'requirement', 'block',
     'map:dependsOn, map:conflictsWith and map:contributesTo from a feature point to another feature or sub-feature; dependsOn never forms a cycle, and no approved feature depends on a rejected one.',
     'The object of each map: link from a pm:Feature is a pm:Feature; no feature reaches itself by map:dependsOn+; no Approved feature map:dependsOn a Rejected feature.',
     'Point the link at a feature, break the cycle, or revise the dependent feature.', [], ['check-lineage', 'mapping-agent']),
    ('LR-06', 'No unresolved conflict between approved requirements', 'requirement', 'baseline',
     'Two approved features linked by map:conflictsWith need a recorded resolution before the next baseline.',
     'For each map:conflictsWith pair of Approved pm:Feature, the link carries map:conflictResolution, or one of the two is Deferred.',
     'Record the decision, or defer one feature, in Feature Approval.', [], ['check-lineage', 'mapping-agent']),
    ('LR-07', 'Policy is carried from outcomes to requirements', 'requirement', 'baseline',
     'A feature is governed by every policy that governs an outcome it addresses.',
     'If a pm:Feature pm:addressesOutcome ?o and ?o map:governedBy ?p, the feature or its parent map:governedBy ?p.',
     'Add the policy to the feature, or remove the outcome from it.', [], ['check-lineage', 'lineage-agent']),
    ('LR-08', 'Requirements serve the strategy', 'requirement', 'advisory',
     'Every approved top-level feature realizes a capability or serves a strategic objective.',
     'Approved pm:Feature that is not a pm:SubFeature has map:realizesCapability or map:servesObjective.',
     'Link the feature to the capability it realizes or the objective it serves.', [], ['check-lineage', 'trace-lineage']),
    ('LR-09', 'Approved outcomes are covered', 'requirement', 'advisory',
     'Every approved outcome is addressed by an approved feature or carries a Deferred review.',
     'Every Approved job:Outcome is the object of pm:addressesOutcome from an Approved pm:Feature.',
     'Author a feature for the outcome in Feature Authoring, or defer the outcome.', ['LIN-016'], ['check-lineage', 'lineage-agent']),
    # --- specification level
    ('LS-01', 'Specifications sit on approved requirements', 'specification', 'block',
     'A shall-statement is Validated or later only when the feature or sub-feature it is allocated to is Approved.',
     'req:Requirement with req:status Validated or Active has req:allocatedTo a pm:Feature with gov:approvalStatus "Approved".',
     'Get the feature approved, or allocate the statement to an approved one.', ['LIN-008'], ['check-lineage']),
    ('LS-02', 'Shall-statement upstream chain', 'specification', 'block',
     'Every shall-statement derives from a stakeholder need that names a persona instance, addresses an outcome its feature addresses, and carries a Right Value anchor.',
     'req:Requirement has req:derivesFrom, req:allocatedTo, req:addressesOutcome (one its feature addresses) and req:rightValueAlignment in Planet, People, Profit; req:StakeholderNeed has req:forPersonaInstance.',
     'Complete the statement in RE Authoring.', ['LIN-009'], ['check-lineage']),
    ('LS-03', 'Specification chain is closed', 'specification', 'baseline',
     'Every Validated or Active shall-statement is satisfied by a design parameter that a design element realizes.',
     'req:Requirement with req:status Validated or Active has req:satisfiedBy ?dp and some spec:DesignElement spec:realizes ?dp.',
     'Add the design parameter and design element in the Specification Layer.', ['LIN-011'], ['check-lineage']),
    ('LS-04', 'Design elements specify approved requirements', 'specification', 'baseline',
     'Every design element sits in an approved feature or sub-feature and traces back to a shall-statement.',
     'spec:DesignElement has spec:inFeature an Approved pm:Feature, and spec:realizes a dp:DesignParameter that some req:Requirement req:satisfiedBy.',
     'Place the element in its feature and link the parameter it realizes to a statement.', ['LIN-016'], ['check-lineage']),
    ('LS-05', 'Policy is carried from requirements to specifications', 'specification', 'baseline',
     'Every policy that governs an approved feature is governed by at least one shall-statement allocated to that feature or its sub-features, naming the SSOT item version.',
     'If an Approved pm:Feature map:governedBy ?p, some req:Requirement allocated to it or a sub-feature has req:governedBy an SSOT item of ?p.',
     'Write the statement that implements the policy, or remove the policy from the feature.', [], ['check-lineage', 'lineage-agent']),
    ('LS-06', 'The specification checks pass', 'specification', 'block',
     'The eleven consistency, overlap and conflict checks of section 9, and the three added in 1.1, run at this level.',
     'Run by the Validation service (RECHK); each failure is a req:ConsistencyFinding.',
     'Resolve the finding in the Consistency & Conflict Analyzer.', [], ['check-lineage']),
    # --- across levels and at release
    ('LX-01', 'Mappings cross levels only by the defined links', 'cross', 'block',
     'A link between levels is one of pm:addressesOutcome (requirement to outcome), req:allocatedTo or spec:inFeature (specification to requirement); a within-level map: link never crosses a level.',
     'map:refines, map:dependsOn, map:conflictsWith and map:contributesTo join two nodes of the same level class.',
     'Replace the link with the between-level link it stands for.', [], ['check-lineage']),
    ('LX-02', 'Suspect links after a change upstream', 'cross', 'baseline',
     'When an outcome, feature, objective or policy is revised, rejected, re-versioned or retired after something downstream was approved, each downstream link becomes suspect until a person clears it or re-reviews.',
     'gov:SuspectLink with gov:linkStatus "Suspect" blocks the next baseline.',
     'Clear the link with a reason, or re-review the downstream element, in Lineage Lanes.', ['LIN-015'], ['flag-suspect-links', 'check-lineage']),
    ('LX-03', 'No open blocking finding in the lineage', 'cross', 'baseline',
     'A baseline is frozen only when no blocking finding is open on any element in its lineage.',
     'No req:RequirementsFinding with req:status "Open" on an element in the baseline.',
     'Resolve or disposition the finding.', ['LIN-012'], ['check-lineage']),
    ('LX-04', 'Baselines pin what they were traced to', 'cross', 'block',
     'Every baseline records its SKL and SSOT snapshots, the lineage rule set, and the Customer 360 and Business Architecture pins it was traced to.',
     'spec:Baseline has spec:sklSnapshot, spec:ssotSnapshot, spec:lineageRuleSet, spec:sourcePin and spec:strategyPin.',
     'Pin Customer 360 and the Business Architecture, then freeze again.', ['LIN-013'], ['check-lineage']),
    ('LX-05', 'Verification closes the lineage', 'cross', 'baseline',
     'A baseline is released as verified only when every Must acceptance criterion in it has a Passed result built against it.',
     'Each req:AcceptanceCriterion of an Active Must req:Requirement has a spec:VerificationResult with spec:outcome "Passed" and spec:builtAgainst the baseline.',
     'Run the verification cases against the baseline.', ['LIN-014'], ['check-lineage']),
    # --- forward to the execution roadmaps
    ('RM-01', 'Agents and services are on the registry roadmap', 'roadmap', 'baseline',
     'Every design element that is an agent or a service names a released registry entry, or is fulfilled by an item on the Registry roadmap.',
     'spec:DesignElement of type spec:Agent or spec:Service has spec:registryEntry with spec:registryStatus "Released", or some pm:RoadmapItem in a Registry pm:ExecutionRoadmap pm:fulfils it.',
     'Propose the registry entry on the Registry roadmap, or link the released entry.', [], ['build-execution-roadmap']),
    ('RM-02', 'SSOT and SKL work is on its roadmap', 'roadmap', 'baseline',
     'Every SSOT change request and SKL update request raised by a shall-statement in the baseline is on the SSOT or SKL roadmap, in a wave, with an owner.',
     'gov:SSOTChangeRequest is in an SSOT pm:ExecutionRoadmap and gov:SKLUpdateRequest in an SKL one, each with pm:wave and pm:owner.',
     'Place the request on its roadmap with a wave and owner.', [], ['build-execution-roadmap']),
    ('RM-03', 'Roadmap items trace back', 'roadmap', 'advisory',
     'Every roadmap item fulfils at least one specification element, so no roadmap work is orphaned from the requirements.',
     'pm:RoadmapItem has pm:fulfils a req:Requirement, dp:DesignParameter, spec:DesignElement or spec:Interface.',
     'Link the item to what it fulfils, or remove it.', [], ['build-execution-roadmap', 'trace-lineage']),
    ('RM-04', 'Roadmap order follows the change order', 'roadmap', 'advisory',
     'A roadmap item is not scheduled before an item it depends on, and a registry entry that needs a new SSOT rule or SKL concept waits for it.',
     'If ?a pm:dependsOn ?b, pm:wave of ?a is not less than pm:wave of ?b; a Registry item that pm:fulfils an element also fulfilled by an SSOT or SKL item is in the same or a later wave.',
     'Move the item to a later wave, or remove the dependency.', [], ['build-execution-roadmap']),
]

# id, name, level, formula, target
MEASURES = [
    ('LM-01', 'Outcome readiness', 'outcome', 'Approved outcomes with evidence, a strategic objective and a fielded value gap, divided by approved outcomes', 'Target 100% before a release'),
    ('LM-02', 'Outcome coverage', 'requirement', 'Approved outcomes addressed by an approved feature, divided by approved outcomes (deferred outcomes are not counted)', 'Target 100% before a release'),
    ('LM-03', 'Requirement readiness', 'requirement', 'Approved features with a portfolio chain, a strategy link and every inherited policy carried, divided by approved features', 'Target 100% at each baseline'),
    ('LM-04', 'Specification completeness', 'specification', 'Live shall-statements whose chain resolves from persona instance through an approved feature to a design element, divided by live shall-statements', 'Target 100% at each baseline'),
    ('LM-05', 'Verification closure', 'cross', 'Must criteria in the latest baseline with a Passed result built against it, divided by Must criteria in that baseline', 'Target 100% for a verified release'),
    ('LM-06', 'Roadmap coverage', 'roadmap', 'Specification elements that need SSOT, SKL or registry work with a roadmap item, divided by those that need it', 'Target 100% at each baseline'),
    ('LM-07', 'Open violations by level', 'cross', 'Blocking rule violations open in the working graphs, counted per level', 'Target 0 at freeze'),
]
SUPERSEDED_MEASURES = {'LIN-M01': 'LM-04', 'LIN-M02': 'LM-02', 'LIN-M03': 'LM-05', 'LIN-M04': 'LM-07'}

# Registry delta: entries in group ss-reg (CHG-002 proposed seven). action, entry, type, REG service, what changes
REGISTRY = [
    ('change', 'check-lineage', 'Microservice, code', 'Validation', 'Runs LIN 0.2.0 by level (LO, LR, LS, LX, RM) and reports violations per level.'),
    ('change', 'compute-lineage-measures', 'Microservice, code', 'Analysis', 'Computes LM-01 to LM-07.'),
    ('change', 'trace-lineage', 'Microservice, code', 'Trace', 'Walks back to strategy and policy and forward to roadmap items as well as through the three levels.'),
    ('change', 'flag-suspect-links', 'Microservice, code', 'Trace', 'Also fires on a change to a pinned objective, capability or policy (LX-02).'),
    ('change', 'lineage-agent', 'Agent, skill reg-lineage', 'Analysis', 'Repairs LR-01, LR-07, LR-09 and LS-05 violations by proposing links or deferrals.'),
    ('change', 'decomposition-agent', 'Agent, skill reg-decomposition', 'Authoring', 'Unchanged in scope: proposes sub-features (LR-02).'),
    ('change', 'review-preparation-agent', 'Agent, skill reg-review-packet', 'Analysis', 'Adds strategy, policy and value-gap context to review packets.'),
    ('add', 'mapping-agent', 'Agent, skill reg-mapping', 'Analysis', 'Proposes refines, dependsOn, conflictsWith and contributesTo links within a level from the statements and the structured form; never approves (LO-06, LO-07, LR-05, LR-06). Allowed actions: propose-mapping, propose-conflict, request-review.'),
    ('add', 'build-execution-roadmap', 'Microservice, code', 'Generation', 'From a baseline, groups the SSOT change requests, SKL update requests and registry entry proposals into the three execution roadmaps by wave and checks RM-01 to RM-04.'),
    ('add', 'pin-sources', 'Microservice, code', 'Authoring', 'Pins Customer 360 (personas to demand requests) and the Business Architecture (objectives and capabilities) into the REG with skos:exactMatch and records each pin.'),
]

EFFECT_LABEL = {'block': 'Blocks', 'baseline': 'Blocks the baseline', 'advisory': 'Advisory'}
LEVEL_LABEL = {'outcome': 'Outcome level', 'requirement': 'Requirement level', 'specification': 'Specification level', 'cross': 'Across levels', 'roadmap': 'Execution roadmap'}

# ---------------------------------------------------------------------------------------
# RE Workbench lanes (Lineage Lanes), left to right: context, the three levels, checks and release, roadmaps.
# key, label, level, REG classes, links upstream, owner, tool id
LANES = [
    ('strategy', 'Strategy', 'context', 'pm:StrategicObjective, pm:Capability, pm:Portfolio, pm:Initiative, pm:Project', 'pinned from the Business Architecture; pm:inPortfolio, pm:inInitiative', 'Business Architecture; portfolio owner', 'strategy-policy'),
    ('policy', 'Policy', 'context', 'gov:Policy (regulation, standard, guideline, internal policy)', 'pinned from the SKL; logic in SSOT items', 'SKL stewards; SSOT pillar owners', 'strategy-policy'),
    ('persona', 'Persona instance', 'outcome', 'job:Persona, job:PersonaInstance', 'job:instanceOf a pinned persona', 'Customer 360, Persona Registry', 'persona-registry'),
    ('job', 'Job and job step', 'outcome', 'job:Job, job:JobStep', 'job:performedBy, job:stepOf', 'Customer 360', 'c360-pin'),
    ('outcome', 'Desired outcome', 'outcome', 'job:FunctionalOutcome, job:EmotionalOutcome', 'job:outcomeOf a step; map:servesObjective; map:governedBy', 'Outcome owner', 'map-outcome'),
    ('oreview', 'Outcome review', 'outcome', 'gov:Review', 'gov:reviewOf an outcome', 'Outcome owner (a person)', 'outcome-approval'),
    ('feature', 'Requirement: feature', 'requirement', 'pm:Feature', 'pm:addressesOutcome approved outcomes; pm:inProject', 'Product owner with the architect', 'feature-authoring'),
    ('subfeature', 'Requirement: sub-feature', 'requirement', 'pm:SubFeature', 'pm:subFeatureOf; pm:generatedBy when an agent proposed it', 'Product owner with the architect', 'feature-authoring'),
    ('freview', 'Requirement review', 'requirement', 'gov:Review', 'gov:reviewOf a feature or sub-feature', 'Product owner with the architect', 'feature-approval'),
    ('requirement', 'Specification: need and shall-statement', 'specification', 'req:StakeholderNeed, req:Requirement (SysML v2 requirement definitions)', 'req:allocatedTo an approved feature; req:derivesFrom a need; req:addressesOutcome', 'Author', 'authoring'),
    ('spec', 'Specification: design', 'specification', 'dp:DesignParameter, spec:DesignElement, spec:Interface', 'req:satisfiedBy; spec:realizes; spec:inFeature', 'Architect', 'spec-layer'),
    ('finding', 'Checks and findings', 'cross', 'req:RequirementsFinding', 'the element it is about', 'Reviewer', 'consistency'),
    ('baseline', 'Baseline', 'cross', 'spec:Baseline', 'version graphs; SKL, SSOT, Customer 360 and strategy pins; lineage rule set', 'Approver', 'baseline'),
    ('verify', 'Trace and validation', 'cross', 'spec:VerificationResult', 'spec:verifies a criterion; spec:builtAgainst a baseline', 'Trace service', 'trace'),
    ('roadmap', 'Execution roadmap', 'roadmap', 'gov:SSOTChangeRequest, gov:SKLUpdateRequest, pm:RegistryEntryProposal', 'pm:fulfils a specification element; pm:inRoadmap; pm:wave', 'SSOT, SKL and registry owners', 'roadmap'),
]
# The lane where each rule's fix is made (the "go to" in Lineage Lanes).
RULE_STAGE = {'LO-01': 'persona', 'LO-02': 'job', 'LO-03': 'outcome', 'LO-04': 'outcome', 'LO-05': 'oreview', 'LO-06': 'outcome', 'LO-07': 'outcome', 'LO-08': 'strategy', 'LO-09': 'outcome',
              'LR-01': 'feature', 'LR-02': 'subfeature', 'LR-03': 'freview', 'LR-04': 'feature', 'LR-05': 'feature', 'LR-06': 'feature', 'LR-07': 'policy', 'LR-08': 'strategy', 'LR-09': 'feature',
              'LS-01': 'requirement', 'LS-02': 'requirement', 'LS-03': 'spec', 'LS-04': 'spec', 'LS-05': 'requirement', 'LS-06': 'finding',
              'LX-01': 'feature', 'LX-02': 'finding', 'LX-03': 'finding', 'LX-04': 'baseline', 'LX-05': 'verify',
              'RM-01': 'roadmap', 'RM-02': 'roadmap', 'RM-03': 'roadmap', 'RM-04': 'roadmap'}

# Full entries for the three new registry entries (the seven changed ones keep CHG-002's contracts, with the rules below).
NEW_COMPONENTS = [
    dict(id='mapping-agent', code='MA', type='agent', runtime='agent', service='Analysis', skill='reg-mapping',
         decides='Which refines, depends-on, conflicts-with and contributes-to links to propose inside one level.',
         description='Proposes refines, dependsOn, conflictsWith and contributesTo links within a level from the statements and the structured form, each for a person to accept.',
         allowed=['propose-mapping', 'propose-conflict', 'request-review'], escalate='the level owner',
         guardrails=['Allowed actions only: propose-mapping, propose-conflict, request-review', 'Proposes only links between elements of the same level (LX-01)', 'Never resolves a conflict and never approves', 'Every decision passes evaluate-decision (R3)']),
    dict(id='build-execution-roadmap', code='ER', type='microservice', runtime='code', service='Generation',
         description='From a baseline, groups the SSOT change requests, SKL update requests and registry entry proposals into the three execution roadmaps by wave and checks RM-01 to RM-04.',
         guardrails=['Deterministic: never calls a model (R2)', 'Proposes roadmap items; never adds an SSOT item, SKL concept or registry entry', 'Orders waves by the change order: SSOT and SKL before the registry entries that need them']),
    dict(id='pin-sources', code='PS', type='microservice', runtime='code', service='Authoring',
         description='Pins Customer 360 (personas to demand requests) and the Business Architecture (objectives and capabilities) into the REG with skos:exactMatch and records each pin.',
         guardrails=['Deterministic: never calls a model (R2)', 'Copies only; Customer 360 and the Business Architecture stay the stores of record', 'A changed or retired upstream element flags its downstream links as suspect (LX-02)']),
]
COMPONENT_RULES = {
    'check-lineage': [r[0] for r in RULES if r[0] not in ('LX-02',)],
    'compute-lineage-measures': [m[0] for m in MEASURES],
    'trace-lineage': ['LO-08', 'LR-08', 'LS-02', 'LS-03', 'RM-03'],
    'flag-suspect-links': ['LX-02'],
    'lineage-agent': ['LR-01', 'LR-07', 'LR-09', 'LS-05'],
    'decomposition-agent': ['LR-01', 'LR-02'],
    'review-preparation-agent': ['LO-04', 'LO-05', 'LR-03'],
    'mapping-agent': ['LO-06', 'LO-07', 'LR-05', 'LR-06', 'LX-01'],
    'build-execution-roadmap': ['RM-01', 'RM-02', 'RM-03', 'RM-04'],
    'pin-sources': ['LO-01', 'LO-02', 'LO-08', 'LX-04'],
}
NEW_SKILLS = [
    dict(id='reg-mapping', used_by=['mapping-agent'], purpose='Propose links between elements of one level of the REG.',
         steps=['Work inside one level: outcomes, requirements or specifications. Never link across levels; that is what pm:addressesOutcome and req:allocatedTo are for.',
                'Compare statements and, for shall-statements, the structured form on SKL IRIs and bounds.',
                'Propose refines when one element narrows another, depends on when one needs another first, conflicts with when both cannot hold, contributes to when one helps another.',
                'State the evidence for each proposal and leave it for the level owner to accept. Never resolve a conflict yourself.']),
]
