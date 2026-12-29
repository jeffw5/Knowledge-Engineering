"""Single source for REG lineage (CHG-002, 0.1.0, proposed 28 Dec 2026).

Everything that names a lineage stage, rule, measure, registry entry or skill is generated
from this file: the SSOT items (Turtle and Rules Map rows), the registry proposal, the
skill files, the REA 1.2 tables and the RE Workbench lineage module.
"""

VERSION = '0.1.0'
DATE = '2026-12-28'
STATUS = 'Proposed (CHG-002)'
RULESET = 'LIN ' + VERSION

# ---------------------------------------------------------------------------------------
# Stages, in lineage order. key, label, REG classes, upstream link, approved by, tool id
# (RE Workbench tool id, or 'ke:<id>' for a KE Workbench tool).
STAGES = [
    ('strategy', 'Strategy context', 'pm:Portfolio, pm:Initiative, pm:Project', 'pm:inPortfolio, pm:inInitiative; pm:targetsOutcome', 'Portfolio owner', 'explorer'),
    ('persona', 'Persona instance', 'job:PersonaInstance', 'job:instanceOf a pinned job:Persona', 'Personas and Jobs (Customer 360)', 'ke:peo-buyer-personas'),
    ('job', 'Job and job step', 'job:Job, job:JobStep', 'job:performedBy, job:stepOf', 'Personas and Jobs', 'explorer'),
    ('outcome', 'Outcome', 'job:FunctionalOutcome, job:EmotionalOutcome', 'job:outcomeOf a job step; job:evidencedBy persona instances', 'Personas and Jobs', 'ke:outcome-review'),
    ('oreview', 'Outcome review', 'gov:Review', 'gov:reviewOf an outcome', 'Outcome owner (a person)', 'lineage'),
    ('feature', 'Feature', 'pm:Feature', 'pm:addressesOutcome approved outcomes; pm:inProject', 'Product owner', 'explorer'),
    ('subfeature', 'Sub-feature', 'pm:SubFeature', 'pm:subFeatureOf; pm:generatedBy when an agent proposed it', 'Product owner', 'explorer'),
    ('freview', 'Feature review', 'gov:Review', 'gov:reviewOf a feature or sub-feature', 'Product owner with the architect', 'lineage'),
    ('requirement', 'Need and requirement', 'req:StakeholderNeed, req:Requirement', 'req:derivesFrom a need; req:allocatedTo an approved feature; req:addressesOutcome; req:rightValueAlignment', 'Author', 'authoring'),
    ('spec', 'Specification (SysML v2)', 'dp:DesignParameter, spec:DesignElement, spec:Interface', 'req:satisfiedBy; spec:realizes; spec:inFeature', 'Architect', 'spec-layer'),
    ('finding', 'Consistency and conflicts', 'req:RequirementsFinding', 'the element it is about', 'Reviewer', 'consistency'),
    ('baseline', 'Baseline and generation', 'spec:Baseline', 'its version graphs; SKL, SSOT and lineage rule-set pins', 'Approver', 'baseline'),
    ('verify', 'Trace and validation', 'spec:VerificationResult', 'spec:verifies a criterion; spec:builtAgainst a baseline', 'Trace service', 'trace'),
]

# ---------------------------------------------------------------------------------------
# Rules. id, name, Rules Map type, effect, stage, rule text, logic (how it is checked),
# shape kind ('shacl' | 'sparql'), fix (what a person does), components that use it.
#   effect: 'block'     blocks the write or the next baseline
#           'baseline'  blocks the next baseline only
#           'advisory'  reported; dispositioned before approval
RULES = [
    ('LIN-001', 'Persona instance conforms to a persona model', 'Structural constraint (SHACL)', 'block', 'persona',
     'Every persona instance instantiates exactly one pinned persona model.',
     'job:PersonaInstance has exactly one job:instanceOf whose value is a job:Persona.', 'shacl',
     'Link the instance to its persona model in Persona Models (Customer 360), then re-pin.', ['check-lineage']),
    ('LIN-002', 'Job chain', 'Structural constraint (SHACL)', 'block', 'job',
     'Every job is performed by a persona model, and every job step belongs to exactly one job.',
     'job:Job has at least one job:performedBy; job:JobStep has exactly one job:stepOf.', 'shacl',
     'Add the missing job or persona link in Personas and Jobs.', ['check-lineage']),
    ('LIN-003', 'Outcome is typed and anchored', 'Structural constraint (SHACL)', 'block', 'outcome',
     'Every outcome belongs to exactly one job step and is either functional or emotional. A functional outcome states a direction and a metric; an emotional outcome states a direction.',
     'job:Outcome has exactly one job:outcomeOf and exactly one of job:FunctionalOutcome or job:EmotionalOutcome; functional outcomes have job:direction and job:metric; emotional outcomes have job:direction.', 'shacl',
     'Complete the outcome statement in Outcome Review.', ['check-lineage']),
    ('LIN-004', 'Outcome evidence', 'Structural constraint (SHACL)', 'advisory', 'outcome',
     'Every outcome is evidenced by at least one persona instance.',
     'job:Outcome has at least one job:evidencedBy whose value is a job:PersonaInstance (warning).', 'shacl',
     'Link the interviews or data that support the outcome, or record why none exists.', ['check-lineage', 'review-preparation-agent']),
    ('LIN-005', 'People approve, machines propose', 'Policy constraint', 'block', 'oreview',
     'An outcome, feature or sub-feature is Approved only when its latest review is an Approved decision by a named person with decision rights, on a recorded date. An agent may recommend; it never approves.',
     'Every node with gov:approvalStatus "Approved" has a latest gov:Review with gov:reviewDecision "Approved", gov:reviewerKind "Human", a gov:reviewer, gov:decisionRights and dcterms:created.', 'sparql',
     'Have the outcome owner or product owner record the review in the Lineage Lanes.', ['check-lineage', 'review-preparation-agent']),
    ('LIN-006', 'Features come from approved outcomes', 'Structural constraint (SHACL)', 'block', 'feature',
     'Every top-level feature addresses at least one outcome, and every outcome it addresses is Approved.',
     'pm:Feature that is not a pm:SubFeature has at least one pm:addressesOutcome; each addressed outcome has gov:approvalStatus "Approved".', 'sparql',
     'Approve the outcome, or remove it from the feature and re-review the feature.', ['check-lineage', 'lineage-agent']),
    ('LIN-007', 'Sub-feature parentage and provenance', 'Structural constraint (SHACL)', 'block', 'subfeature',
     'Every sub-feature has exactly one parent feature and addresses only outcomes of its parent. A sub-feature an agent proposed records the registry entry and version that proposed it.',
     'pm:SubFeature has exactly one pm:subFeatureOf; its pm:addressesOutcome values are a subset of its parent\'s; pm:generatedBy matches <entry>@<semver> when present.', 'sparql',
     'Fix the parent link or the outcomes in REG Explorer; regenerate with the decomposition agent if needed.', ['check-lineage', 'decomposition-agent']),
    ('LIN-008', 'Requirements sit on approved features', 'Business Logic', 'block', 'requirement',
     'A requirement is Validated or later only when the feature or sub-feature it is allocated to is Approved.',
     'req:Requirement with req:status in (Validated, Active) has req:allocatedTo a pm:Feature with gov:approvalStatus "Approved".', 'sparql',
     'Approve the feature, or return the requirement to Draft.', ['check-lineage', 'lineage-agent']),
    ('LIN-009', 'Requirement upstream chain', 'Structural constraint (SHACL)', 'block', 'requirement',
     'Every requirement derives from a stakeholder need, addresses an outcome that its feature also addresses, and carries a Right Value anchor (Planet, People or Profit). Every need names a persona instance.',
     'req:Requirement has req:derivesFrom, req:addressesOutcome, req:allocatedTo and req:rightValueAlignment in (Planet, People, Profit); the outcome is among the feature\'s pm:addressesOutcome; req:StakeholderNeed has req:forPersonaInstance.', 'sparql',
     'Complete the requirement in RE Authoring.', ['check-lineage', 'lineage-agent']),
    ('LIN-010', 'Strategy chain', 'Structural constraint (SHACL)', 'block', 'strategy',
     'Every top-level feature reaches a portfolio through its project and initiative.',
     'pm:Feature (not pm:SubFeature) has pm:inProject; the project has pm:inInitiative; the initiative has pm:inPortfolio.', 'shacl',
     'Place the feature in a project in REG Explorer.', ['check-lineage']),
    ('LIN-011', 'Specification chain', 'Structural constraint (SHACL)', 'baseline', 'spec',
     'Every Validated or Active requirement is satisfied by at least one design parameter, and every such design parameter is realized by at least one design element.',
     'req:Requirement (Validated, Active) has req:satisfiedBy; each dp:DesignParameter it names is the object of some spec:realizes.', 'sparql',
     'Add the design parameter or design element in the Specification Layer.', ['check-lineage', 'lineage-agent']),
    ('LIN-012', 'No open blocking finding in the lineage', 'Business Logic', 'baseline', 'finding',
     'A baseline is frozen only when no blocking finding is open on any element in its lineage.',
     'No req:RequirementsFinding with severity Blocking and status Open is about an element in the baseline.', 'sparql',
     'Resolve the finding in the Consistency & Conflict Analyzer.', ['check-lineage']),
    ('LIN-013', 'Baselines pin what they were checked against', 'Structural constraint (SHACL)', 'block', 'baseline',
     'Every baseline records the SKL snapshot, the SSOT snapshot and the lineage rule-set version it was validated against.',
     'spec:Baseline has spec:sklSnapshot, spec:ssotSnapshot and spec:lineageRuleSet.', 'shacl',
     'Re-freeze the baseline from Baseline & Generation in workbench 1.6.0 or later.', ['check-lineage']),
    ('LIN-014', 'Verification closes the lineage', 'Business Logic', 'baseline', 'verify',
     'A baseline is released as verified only when every Must acceptance criterion in it has a Passed verification result built against it.',
     'For each req:AcceptanceCriterion of a Must requirement in the baseline there is a spec:VerificationResult with spec:outcome "Passed" and spec:builtAgainst the baseline.', 'sparql',
     'Run the build-packet cycle in Trace & Verification.', ['check-lineage', 'compute-lineage-measures']),
    ('LIN-015', 'Suspect links after upstream change', 'Business Logic', 'baseline', 'freview',
     'When an outcome or feature is revised, rejected or re-versioned after something downstream was approved, each downstream link becomes suspect. A suspect link blocks the next baseline until a person clears it or the downstream element is re-reviewed.',
     'A change record on an upstream node creates gov:SuspectLink records (gov:upstream, gov:downstream, gov:causedBy); none with gov:linkStatus "Suspect" may remain at freeze.', 'sparql',
     'Clear the suspect link or re-review the downstream element in the Lineage Lanes.', ['flag-suspect-links', 'check-lineage', 'lineage-agent']),
    ('LIN-016', 'No orphans downstream', 'Business Logic', 'advisory', 'outcome',
     'Every approved outcome is addressed by an approved feature or carries a Deferred review, and every design element traces back to a requirement.',
     'Each job:Outcome with gov:approvalStatus "Approved" is the object of pm:addressesOutcome from an approved pm:Feature, or has a gov:Review with decision "Deferred"; each spec:DesignElement realizes a dp:DesignParameter named by some req:satisfiedBy.', 'sparql',
     'Author a feature for the outcome, or record a deferral with a reason.', ['check-lineage', 'lineage-agent']),
]

MEASURES = [
    ('LIN-M01', 'Lineage completeness', 'Ratio',
     'live requirements whose chain resolves from persona instance to design element, divided by live requirements', '%', 'target 100% at each baseline'),
    ('LIN-M02', 'Approved-outcome coverage', 'Ratio',
     'approved outcomes addressed by an approved feature, divided by approved outcomes (a deferred outcome is no longer counted)', '%', 'target 100% before a release'),
    ('LIN-M03', 'Verification closure', 'Ratio',
     'Must criteria in the latest baseline with a Passed result built against it, divided by Must criteria in that baseline', '%', 'target 100% for a verified release'),
    ('LIN-M04', 'Open lineage violations', 'Count',
     'blocking lineage rule violations open in the working graphs', 'count', 'target 0 at freeze'),
]

# ---------------------------------------------------------------------------------------
# Semantic Services registry entries (group ss-reg), in the registry's own entry schema.
# runtime follows proposed SAE decision E23 (code, skill or agent behind one decision contract).
COMPONENTS = [
    dict(id='check-lineage', code='CL', type='microservice', runtime='code', service='Validation',
         description='Runs the pinned lineage rule set (LIN shapes and SPARQL constraints from the SSOT snapshot) over a REG draft or baseline graph and returns one finding per violation.',
         inputs='knowledge.reg.lineage-check.requested.v1 (graph IRI, ruleset version)',
         outputs='knowledge.reg.lineage-check.completed.v1 (findings as req:RequirementsFinding references)',
         rules=['LIN-001', 'LIN-002', 'LIN-003', 'LIN-004', 'LIN-005', 'LIN-006', 'LIN-007', 'LIN-008', 'LIN-009', 'LIN-010', 'LIN-011', 'LIN-012', 'LIN-013', 'LIN-014', 'LIN-015', 'LIN-016'],
         guardrails=['Deterministic: never calls a model (R2)', 'Reads only the pinned rule-set version named in the request', 'Writes findings only; never edits an element', 'A rule it cannot evaluate is reported as a finding, never skipped']),
    dict(id='compute-lineage-measures', code='LM', type='microservice', runtime='code', service='Analysis',
         description='Computes the lineage measures LIN-M01 to LIN-M04 for a graph and records them with the graph and rule-set version.',
         inputs='knowledge.reg.lineage-measures.requested.v1', outputs='knowledge.reg.lineage-measures.completed.v1',
         rules=['LIN-M01', 'LIN-M02', 'LIN-M03', 'LIN-M04'],
         guardrails=['Deterministic: never calls a model (R2)', 'Formulas come from the SSOT items, never restated in code comments or prompts']),
    dict(id='trace-lineage', code='TL', type='microservice', runtime='code', service='Trace',
         description='Walks the lineage of one element upstream to the persona instance and the strategy, and downstream to verification, at a named baseline or in the working graphs.',
         inputs='knowledge.reg.trace.requested.v1 (element IRI, baseline IRI or draft)', outputs='knowledge.reg.trace.completed.v1 (ordered node and edge references)',
         rules=['LIN-009', 'LIN-011', 'LIN-016'],
         guardrails=['Deterministic: never calls a model (R2)', 'No caller-supplied query or graph IRI outside the REG (R1)']),
    dict(id='flag-suspect-links', code='SF', type='microservice', runtime='code', service='Trace',
         description='On a change record that revises, rejects or re-versions an outcome or feature, marks every downstream link created before the change as a gov:SuspectLink.',
         inputs='knowledge.reg.change.completed.v1', outputs='knowledge.reg.suspect-links.flagged.v1',
         rules=['LIN-015'],
         guardrails=['Deterministic: never calls a model (R2)', 'Flags only; clearing a suspect link is a person\'s decision']),
    dict(id='lineage-agent', code='LA', type='agent', runtime='agent', service='Analysis', skill='reg-lineage',
         decides='How to repair each lineage violation: which link to propose, whether to propose a deferral, or whether to raise a finding for the owner.',
         description='Decides how to repair each lineage violation: which link to propose, whether to propose a deferral, or whether to raise a finding for the owner.',
         inputs='knowledge.reg.lineage-check.completed.v1; knowledge.reg.suspect-links.flagged.v1',
         outputs='knowledge.reg.lineage-repair.proposed.v1 commands',
         allowed=['propose-link', 'propose-deferral', 'raise-finding', 'request-review'],
         escalate='the RE Gateway Team lead',
         rules=['LIN-006', 'LIN-008', 'LIN-009', 'LIN-011', 'LIN-015', 'LIN-016'],
         guardrails=['Allowed actions only: propose-link, propose-deferral, raise-finding, request-review', 'Never approves, never clears a suspect link, never edits a requirement or a baseline', 'Every decision passes evaluate-decision; only PASS takes effect (R3)', 'Reaches a model only through llm-gateway, with references only', 'Machines propose and people decide (R10)']),
    dict(id='decomposition-agent', code='DA', type='agent', runtime='agent', service='Authoring', skill='reg-decomposition',
         decides='Which sub-features to propose for an approved feature, from the approved outcomes it addresses.',
         description='Proposes sub-features for an approved feature from the outcomes it addresses, each stamped with pm:generatedBy and left Proposed for the feature review.',
         inputs='knowledge.reg.feature.approved.v1', outputs='knowledge.reg.subfeatures.proposed.v1',
         allowed=['propose-sub-features', 'request-feature-review'],
         escalate='the product owner',
         rules=['LIN-006', 'LIN-007'],
         guardrails=['Allowed actions only: propose-sub-features, request-feature-review', 'Works only from an Approved feature and its Approved outcomes', 'Every proposal carries pm:generatedBy decomposition-agent@<version> and stays Proposed', 'Every decision passes evaluate-decision (R3)', 'Machines propose and people decide (R10)']),
    dict(id='review-preparation-agent', code='RP', type='agent', runtime='agent', service='Analysis', skill='reg-review-packet',
         decides='What goes into an outcome or feature review packet, and whether to recommend approve or revise.',
         description='Assembles the review packet for an outcome or feature: its lineage, evidence, rule results and open suspect links, with a recommendation the reviewer can accept or reject.',
         inputs='knowledge.reg.review.requested.v1', outputs='knowledge.reg.review-packet.prepared.v1',
         allowed=['prepare-review-packet', 'recommend-approve', 'recommend-revise'],
         escalate='the outcome owner or product owner',
         rules=['LIN-004', 'LIN-005'],
         guardrails=['Allowed actions only: prepare-review-packet, recommend-approve, recommend-revise', 'A recommendation is recorded with gov:reviewerKind "Agent" and never sets an approval status (LIN-005)', 'Every decision passes evaluate-decision (R3)', 'Machines propose and people decide (R10)']),
]

SKILLS = [
    dict(id='reg-lineage', version=VERSION, used_by=['lineage-agent'],
         purpose='Read, walk and repair REG lineage using the pinned lineage rules.',
         steps=[
             'Read the violation: the rule ID, the element and the rule-set version. Load that rule from the SSOT snapshot; never work from memory of the rule.',
             'Walk the element\'s lineage with trace-lineage, upstream to the persona instance and the strategy and downstream to verification, at the same graph and version.',
             'Find the smallest repair that satisfies the rule: one missing link (propose-link), an outcome with no feature (propose-deferral), or a gap only a person can close (raise-finding or request-review).',
             'Never repair by approving, by clearing a suspect link or by editing a requirement, design element or baseline. Those are people\'s decisions or other services\' jobs.',
             'State the rule ID, the elements and the evidence in every proposal. Below your confidence threshold, escalate instead of acting.',
         ]),
    dict(id='reg-decomposition', version=VERSION, used_by=['decomposition-agent'],
         purpose='Propose sub-features for an approved feature from its approved outcomes.',
         steps=[
             'Start only from a feature whose approval status is Approved; stop if any outcome it addresses is not Approved.',
             'Propose one sub-feature per distinct capability the feature needs to move its outcomes; each addresses only outcomes of its parent (LIN-007).',
             'Name each sub-feature in the SKL\'s terms and give a one-sentence description; flag any term that does not resolve in the pinned SKL snapshot.',
             'Stamp each proposal with pm:generatedBy decomposition-agent@<version>, leave it Proposed and request the feature review.',
         ]),
    dict(id='reg-review-packet', version=VERSION, used_by=['review-preparation-agent'],
         purpose='Prepare an outcome or feature review packet with a recommendation.',
         steps=[
             'Collect the element\'s lineage, its evidence (persona instances), the lineage rule results that concern it and any open suspect links.',
             'Summarise what the reviewer is approving in plain words and list what would make it fail a rule.',
             'Recommend approve or revise with the reason. Record the recommendation as a review with reviewerKind Agent; it never sets an approval status.',
             'Route the packet to the person with decision rights for that element (RE-D12).',
         ]),
]

EFFECT_LABEL = {'block': 'Blocks', 'baseline': 'Blocks the baseline', 'advisory': 'Advisory'}


def stage_label(key):
    return next(s[1] for s in STAGES if s[0] == key)
