/* RE Workbench — REG data layer (REA v1.0 §5, Semantic Architecture v7.1 §6.4).
   GraphDB is the store of record. Every collection the tools use maps to typed nodes in a
   named graph of the REG repository; reads are SPARQL SELECT, writes are SPARQL UPDATE
   (DELETE DATA / INSERT DATA of only the triples that changed). The browser copy is a
   cache, and the whole store when no GraphDB is reachable (offline). */
(function () {
  var RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#', XSD = 'http://www.w3.org/2001/XMLSchema#';
  // REG IRIs (RE Workbench 1.10.0): base https://www.insperity.com/, laid out like the other Insperity graphs —
  //   ontology  <B>ontology/reg/{req,job,dp,spec,pm,gov}#     resources  <B>resource/reg/<kind>/<id>
  //   graphs    <B>graph/reg/<name>[/<semver>]
  // http://example.org/reg/ was the placeholder before 1.10.0; a stored copy of it is ignored.
  var DEFAULT_BASE = 'https://www.insperity.com/', LEGACY_BASE = 'http://example.org/reg/', DEFAULT_SKL = 'http://example.org/skl/';
  function ls(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function base() { var b = ls('re-base-iri', ''); return !b || b === LEGACY_BASE ? DEFAULT_BASE : b; }
  function OB() { return base() + 'ontology/reg/'; }
  function RB() { return base() + 'resource/reg/'; }
  function GB() { return base() + 'graph/reg/'; }
  // Rewrites a file written with the default base (ontology, shapes) to the base in use.
  function rebase(ttl) { var B = base(); if (B === DEFAULT_BASE) return ttl; return ['ontology/reg/', 'resource/reg/', 'graph/reg/'].reduce(function (t, k) { return t.split(DEFAULT_BASE + k).join(B + k); }, ttl); }
  // Source records pinned from Customer 360 keep skos:exactMatch to their value-kb IRI (REA 1.2 §12).
  var SRC_ROOT = 'https://www.insperity.com/resource/';
  function isSrc(iri) { return !!iri && iri.indexOf(SRC_ROOT) === 0 && iri.indexOf(RB()) !== 0; }
  function repo() { return ls('re-repo', 'reg') || 'reg'; }
  function NS() {
    var O = OB(), S = ls('re-skl-ns', DEFAULT_SKL);
    return { req: O + 'req#', job: O + 'job#', dp: O + 'dp#', spec: O + 'spec#', pm: O + 'pm#', gov: O + 'gov#', map: O + 'map#',
      shp: O + 'shapes#', skl: S, core: S + 'core#', rdf: RDF, rdfs: 'http://www.w3.org/2000/01/rdf-schema#', xsd: XSD,
      skos: 'http://www.w3.org/2004/02/skos/core#', owl: 'http://www.w3.org/2002/07/owl#', dcterms: 'http://purl.org/dc/terms/', prov: 'http://www.w3.org/ns/prov#' };
  }
  function expand(c) { var i = c.indexOf(':'), n = NS(); if (i > 0 && n[c.slice(0, i)]) return n[c.slice(0, i)] + c.slice(i + 1); return c; }
  function compact(iri) { var n = NS(), best = null; Object.keys(n).forEach(function (p) { if (iri.indexOf(n[p]) === 0 && (!best || n[p].length > n[best].length)) best = p; }); return best ? best + ':' + iri.slice(n[best].length) : iri; }
  var isCurie = function (v) { return typeof v === 'string' && /^[a-z]+:[^\s]+$/.test(v) && !!NS()[v.split(':')[0]]; };

  // ── Schema: collection → class, named graph and properties ─────────────────────
  // kinds: s string · n number · b boolean · dt dateTime · ref / refs (ids in another collection)
  //        curie / curies (SKL or other IRIs) · any (IRI when a known CURIE, else string) · subtype (rdf:type from value)
  //        classof (rdf:type from a value → class map, no extra literal) · xref (id in one of several collections)
  var C = [
    // lifecycle — portfolio and product structure (REG-owned)
    { key: 'portfolios', path: 'portfolio', graph: 'lifecycle', type: 'pm:Portfolio', f: [['name', 'rdfs:label'], ['owner', 'pm:owner']] },
    { key: 'initiatives', path: 'initiative', graph: 'lifecycle', type: 'pm:Initiative', f: [['name', 'rdfs:label'], ['portfolio', 'pm:inPortfolio', 'ref', 'portfolios'], ['outcomes', 'pm:targetsOutcome', 'refs', 'outcomes'], ['owner', 'pm:owner'], ['status', 'pm:status']] },
    { key: 'projects', path: 'project', graph: 'lifecycle', type: 'pm:Project', f: [['name', 'rdfs:label'], ['initiative', 'pm:inInitiative', 'ref', 'initiatives'], ['owner', 'pm:owner'], ['status', 'pm:status']] },
    { key: 'features', path: 'feature', graph: 'lifecycle', type: 'pm:Feature', extra: function (o) { return o.parent ? ['pm:SubFeature'] : []; }, f: [['name', 'rdfs:label'], ['project', 'pm:inProject', 'ref', 'projects'], ['parent', 'pm:subFeatureOf', 'ref', 'features'], ['description', 'dcterms:description'],
      ['outcomes', 'pm:addressesOutcome', 'refs', 'outcomes'], ['status', 'gov:approvalStatus'], ['generatedBy', 'pm:generatedBy'],
      // REA 2.0 §12.2–12.3: mappings within the requirement level, strategy and policy
      ['dependsOn', 'map:dependsOn', 'refs', 'features'], ['conflictsWith', 'map:conflictsWith', 'refs', 'features'], ['contributesTo', 'map:contributesTo', 'refs', 'features'],
      ['conflictResolution', 'map:conflictResolution'], ['objectives', 'map:servesObjective', 'refs', 'objectives'], ['capabilities', 'map:realizesCapability', 'refs', 'capabilities'],
      ['policies', 'map:governedBy', 'refs', 'policies']] },
    // strategy pinned from the Business Architecture (REA 2.0 §12.3)
    { key: 'objectives', path: 'objective', graph: 'lifecycle', type: 'pm:StrategicObjective', f: [['name', 'rdfs:label'], ['goal', 'pm:advancesGoal'], ['description', 'dcterms:description'], ['src', 'skos:exactMatch', 'src']] },
    { key: 'capabilities', path: 'capability', graph: 'lifecycle', type: 'pm:Capability', f: [['name', 'rdfs:label'], ['objectives', 'pm:enables', 'refs', 'objectives'], ['src', 'skos:exactMatch', 'src']] },
    // lifecycle — pinned from Personas & Jobs and the SKL
    { key: 'personas', path: 'persona', graph: 'lifecycle', type: 'job:Persona', f: [['name', 'rdfs:label'], ['sklRef', 'skos:exactMatch', 'curie'], ['src', 'skos:exactMatch', 'src'], ['description', 'dcterms:description'], ['kind', 'job:customerKind']] },
    { key: 'personaInstances', path: 'persona-instance', graph: 'lifecycle', type: 'job:PersonaInstance', f: [['name', 'rdfs:label'], ['persona', 'job:instanceOf', 'ref', 'personas'], ['kind', 'job:customerKind'], ['organization', 'job:organization'], ['role', 'job:role'], ['segment', 'job:segment'], ['description', 'dcterms:description'], ['source', 'dcterms:source'], ['status', 'pm:status'], ['steward', 'gov:steward'], ['edited', 'dcterms:modified', 'dt'], ['editedBy', 'dcterms:contributor'], ['src', 'skos:exactMatch', 'src']] },
    { key: 'jobs', path: 'job', graph: 'lifecycle', type: 'job:Job', f: [['name', 'rdfs:label'], ['persona', 'job:performedBy', 'ref', 'personas'], ['participants', 'job:participant', 'refs', 'personas'], ['kind', 'job:jobKind'], ['sklRef', 'skos:exactMatch', 'curie'], ['src', 'skos:exactMatch', 'src']] },
    { key: 'jobSteps', path: 'jobstep', graph: 'lifecycle', type: 'job:JobStep', f: [['name', 'rdfs:label'], ['job', 'job:stepOf', 'ref', 'jobs'], ['order', 'job:order', 'n'], ['stage', 'job:stage'], ['src', 'skos:exactMatch', 'src']] },
    { key: 'outcomes', path: 'outcome', graph: 'lifecycle', type: 'job:Outcome', f: [['text', 'rdfs:label'], ['step', 'job:outcomeOf', 'ref', 'jobSteps'], ['direction', 'job:direction'], ['metric', 'job:metric'],
      ['kind', 'rdf:type', 'classof', { Functional: 'job:FunctionalOutcome', Emotional: 'job:EmotionalOutcome' }], ['status', 'gov:approvalStatus'], ['evidence', 'job:evidencedBy', 'refs', 'personaInstances'], ['theme', 'job:theme'], ['src', 'skos:exactMatch', 'src'],
      ['refines', 'map:refines', 'refs', 'outcomes'], ['dependsOn', 'map:dependsOn', 'refs', 'outcomes'], ['conflictsWith', 'map:conflictsWith', 'refs', 'outcomes'], ['contributesTo', 'map:contributesTo', 'refs', 'outcomes'],
      ['conflictResolution', 'map:conflictResolution'], ['objectives', 'map:servesObjective', 'refs', 'objectives'], ['policies', 'map:governedBy', 'refs', 'policies']] },
    // value-gap scores from the Job Study, pinned with Customer 360 (RE Workbench 1.10.0)
    { key: 'scores', path: 'opportunity-score', graph: 'lifecycle', type: 'job:OpportunityScore', f: [['outcome', 'job:scoreOf', 'ref', 'outcomes'], ['segment', 'job:segment'],
      ['importance', 'job:importance', 'n'], ['satisfaction', 'job:satisfaction', 'n'], ['opportunity', 'job:opportunity', 'n'], ['n', 'job:sampleSize', 'n'], ['study', 'job:study'], ['example', 'job:exampleData', 'b'], ['at', 'dcterms:created', 'dt']] },
    { key: 'valueGaps', path: 'value-gap', graph: 'lifecycle', type: 'job:ValueGap', f: [['outcome', 'job:gapOf', 'ref', 'outcomes'], ['gap', 'job:opportunityGap', 'n'], ['ci', 'job:confidenceInterval', 'n'],
      ['significant', 'job:significant', 'b'], ['action', 'job:playbookAction'], ['study', 'job:study'], ['example', 'job:exampleData', 'b'], ['at', 'dcterms:created', 'dt']] },
    { key: 'demand', path: 'demand-request', graph: 'lifecycle', type: 'pm:DemandRequest', f: [['name', 'rdfs:label'], ['statement', 'pm:requestStatement'], ['type', 'pm:demandType'], ['status', 'pm:gatewayStatus'],
      ['value', 'pm:valueScore', 'n'], ['priority', 'pm:priorityScore', 'n'], ['effort', 'pm:effortEstimate'], ['wave', 'pm:remeasureWave'], ['outcomes', 'pm:addressesOutcome', 'refs', 'outcomes'],
      ['personas', 'pm:servesPersona', 'refs', 'personas'], ['feature', 'pm:realizedBy', 'ref', 'features'], ['src', 'skos:exactMatch', 'src']] },
    { key: 'pins', path: 'source-pin', graph: 'lifecycle', type: 'gov:SourcePin', order: 'at', f: [['source', 'dcterms:source'], ['repo', 'gov:sourceRepository'], ['origin', 'gov:origin'], ['at', 'dcterms:created', 'dt'], ['contents', 'gov:contents'],
      ['hash', 'spec:hash'], ['study', 'job:study'], ['by', 'dcterms:creator']] },
    { key: 'domains', path: 'domain', graph: 'lifecycle', type: 'gov:Domain', f: [['name', 'rdfs:label'], ['sklRef', 'skos:exactMatch', 'curie']] },
    { key: 'vocabularies', path: 'vocabulary', graph: 'lifecycle', type: 'gov:Vocabulary', f: [['name', 'rdfs:label'], ['domain', 'gov:inDomain', 'ref', 'domains'], ['sklRef', 'skos:exactMatch', 'curie'], ['version', 'owl:versionInfo'], ['repository', 'gov:sourceRepository']] },
    { key: 'policies', path: 'policy', graph: 'lifecycle', type: 'gov:Policy', f: [['name', 'rdfs:label'], ['kind', 'gov:policyKind'], ['text', 'dcterms:description'], ['source', 'dcterms:source'], ['sklRef', 'skos:exactMatch', 'curie']] },
    { key: 'ssot', path: 'ssot', graph: 'lifecycle', type: 'gov:SSOTDesignation', f: [['subject', 'rdfs:label'], ['authority', 'gov:authority', 'curie'], ['repository', 'gov:sourceRepository'], ['steward', 'gov:steward']] },
    // requirements
    { key: 'needs', path: 'need', graph: 'requirements', type: 'req:StakeholderNeed', f: [['text', 'req:text'], ['persona', 'req:forPersona', 'ref', 'personas'], ['job', 'req:describesJob', 'ref', 'jobs'], ['step', 'req:atJobStep', 'ref', 'jobSteps'], ['instance', 'req:forPersonaInstance', 'ref', 'personaInstances']] },
    { key: 'reqs', path: 'req', graph: 'requirements', type: 'req:Requirement', f: [
      ['cls', 'rdf:type', 'subtype', 'req:'], ['statement', 'req:statement'], ['rationale', 'req:rationale'], ['priority', 'req:priority'], ['status', 'req:status'], ['version', 'req:version'], ['rv', 'req:rightValueAlignment'],
      ['need', 'req:derivesFrom', 'ref', 'needs'], ['parent', 'req:refines', 'ref', 'reqs'], ['feature', 'req:allocatedTo', 'ref', 'features'], ['outcome', 'req:addressesOutcome', 'ref', 'outcomes'], ['policies', 'req:governedBy', 'refs', 'policies'],
      ['form.s', 'req:subject', 'any'], ['form.m', 'req:modality'], ['form.p', 'req:predicate'], ['form.o', 'req:object', 'any'], ['form.cond', 'req:condition'],
      ['form.bound.op', 'req:boundOp'], ['form.bound.val', 'req:boundValue', 'n'], ['form.bound.unit', 'req:boundUnit'],
      ['criteria', 'req:hasCriterion', 'refs', 'acs'], ['dps', 'req:satisfiedBy', 'refs', 'dps'], ['ucas', 'req:constrains', 'refs', 'ucas'], ['dependsOn', 'req:dependsOn', 'refs', 'reqs'], ['conflictsWith', 'req:conflictsWith', 'refs', 'reqs']], derive: function (o) { return ['s', 'o'].map(function (k) { return o.form && o.form[k]; }).filter(isCurie).map(function (v) { return ['req:mapsToConcept', v]; }); } },
    { key: 'ucas', path: 'uca', graph: 'requirements', type: 'req:UCAConstraint', f: [['type', 'req:ucaType'], ['text', 'req:text'], ['timeout', 'req:timeout'], ['rule', 'req:rule'], ['allocatedTo', 'req:enforcedBy', 'ref', 'des']] },
    { key: 'acs', path: 'ac', graph: 'requirements', type: 'req:AcceptanceCriterion', f: [['method', 'req:method'], ['text', 'req:text']] },
    // specification
    { key: 'dps', path: 'dp', graph: 'specification', type: 'dp:DesignParameter', f: [['name', 'rdfs:label']] },
    { key: 'pvs', path: 'pv', graph: 'specification', type: 'spec:ProcessVariable', f: [['name', 'rdfs:label'], ['dps', 'spec:implements', 'refs', 'dps']] },
    { key: 'des', path: 'de', graph: 'specification', type: 'spec:DesignElement', f: [['name', 'rdfs:label'], ['kind', 'rdf:type', 'enumtype', { agent: 'spec:Agent', service: 'spec:Service' }], ['dps', 'spec:realizes', 'refs', 'dps'], ['feature', 'spec:inFeature', 'ref', 'features'], ['registryEntry', 'spec:registryEntry'], ['registryStatus', 'spec:registryStatus']] },
    { key: 'ifs', path: 'interface', graph: 'specification', type: 'spec:Interface', f: [['name', 'rdfs:label'], ['from', 'spec:from', 'ref', 'des'], ['to', 'spec:to', 'ref', 'des'], ['concepts', 'spec:carries', 'curies'], ['producer', 'spec:producerShape'], ['consumer', 'spec:consumerShape']] },
    // governance
    { key: 'extensionRequests', path: 'skl-update', graph: 'governance', type: 'gov:SKLUpdateRequest', extra: function () { return ['pm:RoadmapItem']; }, f: [['term', 'gov:term'], ['proposed', 'gov:proposal'], ['status', 'gov:requestStatus'], ['kind', 'gov:requestKind'], ['req', 'gov:raisedBy', 'ref', 'reqs'], ['roadmap', 'pm:inRoadmap', 'ref', 'roadmaps'], ['wave', 'pm:wave', 'n'], ['owner', 'pm:owner'], ['fulfils', 'pm:fulfils', 'xrefs', ['reqs', 'dps', 'des', 'ifs']], ['dependsOn', 'pm:dependsOn', 'xrefs', ['ssotRequests', 'extensionRequests', 'registryProposals']]] },
    // execution roadmaps (REA 2.0 §12.4): SSOT change requests, registry entry proposals and the roadmaps that hold them
    { key: 'ssotRequests', path: 'ssot-change', graph: 'governance', type: 'gov:SSOTChangeRequest', extra: function () { return ['pm:RoadmapItem']; }, f: [['name', 'rdfs:label'], ['proposed', 'gov:proposal'],
      ['status', 'gov:requestStatus'], ['req', 'gov:raisedBy', 'ref', 'reqs'], ['roadmap', 'pm:inRoadmap', 'ref', 'roadmaps'], ['wave', 'pm:wave', 'n'], ['owner', 'pm:owner'], ['fulfils', 'pm:fulfils', 'xrefs', ['reqs', 'dps', 'des', 'ifs']], ['dependsOn', 'pm:dependsOn', 'xrefs', ['ssotRequests', 'extensionRequests', 'registryProposals']]] },
    { key: 'registryProposals', path: 'registry-proposal', graph: 'governance', type: 'pm:RegistryEntryProposal', extra: function () { return ['pm:RoadmapItem']; }, f: [['name', 'rdfs:label'], ['entry', 'pm:proposedEntry'],
      ['entryType', 'pm:entryType'], ['contract', 'dcterms:description'], ['status', 'pm:status'], ['roadmap', 'pm:inRoadmap', 'ref', 'roadmaps'], ['wave', 'pm:wave', 'n'], ['owner', 'pm:owner'], ['fulfils', 'pm:fulfils', 'xrefs', ['reqs', 'dps', 'des', 'ifs']], ['dependsOn', 'pm:dependsOn', 'xrefs', ['ssotRequests', 'extensionRequests', 'registryProposals']]] },
    { key: 'roadmaps', path: 'roadmap', graph: 'governance', type: 'pm:ExecutionRoadmap', f: [['name', 'rdfs:label'], ['kind', 'pm:roadmapKind'], ['owner', 'pm:owner']] },
    { key: 'baselines', path: 'baseline', graph: 'governance', type: 'spec:Baseline', order: 'at', f: [['version', 'owl:versionInfo'], ['at', 'dcterms:created', 'dt'], ['approver', 'spec:approver'], ['safety', 'spec:stpaSignOff', 'b'], ['kind', 'spec:releaseKind'], ['hash', 'spec:hash'], ['snap.skl', 'spec:sklSnapshot'], ['snap.ssot', 'spec:ssotSnapshot'], ['snap.pin', 'spec:sourcePin'], ['snap.strategyPin', 'spec:strategyPin'], ['lineage', 'spec:lineageRuleSet']] },
    // lineage records (REA v1.2 §12): reviews of outcomes and features, suspect links
    { key: 'reviews', path: 'review', graph: 'governance', type: 'gov:Review', order: 'id', f: [['of', 'gov:reviewOf', 'xref', ['outcomes', 'features']], ['decision', 'gov:reviewDecision'], ['reviewer', 'gov:reviewer'], ['kind', 'gov:reviewerKind'], ['rights', 'gov:decisionRights'], ['at', 'dcterms:created', 'dt'], ['note', 'rdfs:comment']] },
    { key: 'suspects', path: 'suspect-link', graph: 'governance', type: 'gov:SuspectLink', order: 'id', f: [['up', 'gov:upstream', 'xref', ['outcomes', 'features']], ['down', 'gov:downstream', 'xref', ['features', 'reqs']], ['cause', 'gov:causedBy', 'ref', 'changes'], ['status', 'gov:linkStatus'], ['clearedBy', 'gov:reviewer'], ['note', 'rdfs:comment']] },
    // verification
    { key: 'results', path: 'result', graph: 'verification', type: 'spec:VerificationResult', order: 'id', f: [['ac', 'spec:verifies', 'ref', 'acs'], ['de', 'spec:onElement', 'ref', 'des'], ['baseline', 'spec:builtAgainst', 'ref', 'baselines'], ['outcome', 'spec:outcome'], ['at', 'dcterms:created', 'dt']] },
    { key: 'runtimeFindings', path: 'finding', graph: 'verification', type: 'req:RequirementsFinding', order: 'id', f: [['req', 'req:aboutRequirement', 'ref', 'reqs'], ['ac', 'spec:verifies', 'ref', 'acs'], ['de', 'spec:onElement', 'ref', 'des'], ['msg', 'rdfs:comment'], ['status', 'req:status']] },
    // every consistency and lineage check run, and the findings of the latest run per source (RE Workbench 1.10.0)
    { key: 'checkRuns', path: 'check-run', graph: 'verification', type: 'gov:CheckRun', order: 'at', f: [['source', 'gov:checkSource'], ['at', 'prov:endedAtTime', 'dt'], ['ruleSet', 'gov:ruleSet'],
      ['total', 'gov:findingCount', 'n'], ['blocking', 'gov:blockingCount', 'n'], ['advisory', 'gov:advisoryCount', 'n'], ['by', 'prov:wasAssociatedWith']] },
    { key: 'checkFindings', path: 'check-finding', graph: 'verification', type: 'req:RequirementsFinding', order: 'id',
      extra: function (o) { return [o.source === 'lineage' ? 'gov:LineageFinding' : 'req:ConsistencyFinding']; },
      f: [['run', 'gov:foundIn', 'ref', 'checkRuns'], ['source', 'gov:checkSource'], ['rule', 'gov:violatesRule'], ['severity', 'gov:severity'], ['subject', 'gov:findingSubject', 'xref', '*'], ['subjectId', 'gov:subjectIdentifier'],
        ['rel', 'gov:relatedTo'], ['msg', 'rdfs:comment'], ['disposition', 'gov:disposition']] },
    // outputs generated from a baseline, stored when it is frozen (RE Workbench 1.10.0)
    { key: 'generated', path: 'generated', graph: 'generated', type: 'spec:GeneratedArtifact', order: 'id', f: [['baseline', 'spec:generatedFrom', 'ref', 'baselines'], ['format', 'spec:format'], ['media', 'dcterms:format'],
      ['scope', 'spec:scope'], ['file', 'spec:fileName'], ['hash', 'spec:hash'], ['generator', 'spec:generator'], ['at', 'dcterms:created', 'dt'], ['content', 'spec:content']] },
    // change records — append-only
    { key: 'changes', path: 'change', graph: 'changes', type: 'gov:ChangeRecord', order: 'id', f: [['at', 'prov:endedAtTime', 'dt'], ['op', 'gov:operation'], ['target', 'gov:target'], ['note', 'rdfs:comment'], ['by', 'dcterms:creator']] }
  ];
  // Collections stored as objects keyed by id rather than arrays
  var M = [
    { key: 'dispositions', path: 'disposition', graph: 'governance', type: 'gov:Disposition', val: 'gov:disposition' },
    { key: 'gates', path: 'gate', graph: 'governance', type: 'gov:Gate', val: 'gov:gateStatus' },
    { key: 'builds', path: 'build', graph: 'verification', type: 'spec:BuildCycle', val: 'spec:step', num: true },
    { key: 'decisions', path: 'decision', graph: 'governance', type: 'gov:Decision', fields: [['status', 'gov:decisionStatus'], ['note', 'rdfs:comment']] }
  ];
  // lineage/<semver> pins what a baseline was traced to: Customer 360 copies, features, approvals and scores (RE Workbench 1.10.0)
  var VERSIONED = { requirements: ['reqs', 'ucas', 'acs', 'needs'], specification: ['dps', 'pvs', 'des', 'ifs'],
    lineage: ['objectives', 'capabilities', 'policies', 'personas', 'personaInstances', 'jobs', 'jobSteps', 'outcomes', 'features', 'reviews', 'scores', 'valueGaps'] };
  var GRAPHS = ['lifecycle', 'requirements', 'specification', 'governance', 'verification', 'changes', 'generated'];
  var byKey = {}; C.forEach(function (c) { byKey[c.key] = c; });
  // Instance graphs (REA 2.1 §12.11, Semantic Governance 2.5 IG-01 to IG-03, RE Workbench 2.7.0): the level records live in
  // their own repository, instances-requirements, one record graph per record under a class graph
  //   <B>graph/requirements/{class}/{id}
  // and keep their REG IRIs. The reg repository keeps the REG ontology and the records that govern the REG
  // (pins, policies, reviews, roadmaps, baselines and their snapshots, checks, generated outputs, changes).
  var INST = { portfolios: 'portfolio', initiatives: 'initiative', projects: 'project', objectives: 'strategic-objective', capabilities: 'capability',
    personas: 'persona-type', personaInstances: 'persona-instance', jobs: 'job', jobSteps: 'job-step', outcomes: 'desired-outcome',
    scores: 'opportunity-score', valueGaps: 'value-gap', demand: 'demand-request',
    features: function (o) { return o.parent ? 'sub-feature' : 'feature'; },
    needs: 'stakeholder-need', reqs: 'specification', ucas: 'uca-constraint', acs: 'acceptance-criterion',
    dps: 'design-parameter', pvs: 'process-variable', des: 'design-element', ifs: 'interface' };
  var INST_CLASSES = ['strategic-objective', 'capability', 'portfolio', 'initiative', 'project', 'persona-type', 'persona-instance', 'job', 'job-step', 'desired-outcome',
    'opportunity-score', 'value-gap', 'demand-request', 'feature', 'sub-feature', 'stakeholder-need', 'specification', 'uca-constraint', 'acceptance-criterion',
    'design-parameter', 'process-variable', 'design-element', 'interface'];
  function IGB() { return base() + 'graph/requirements/'; }
  function instRepo() { return ls('re-inst-repo', 'instances-requirements') || 'instances-requirements'; }
  function instClass(c, o) { var k = INST[c.key]; return typeof k === 'function' ? k(o) : k; }
  function recordGraph(cls, id) { return IGB() + cls + '/' + encodeURIComponent(id); }
  function graphFor(c, o) { var k = INST[c.key]; return k ? recordGraph(instClass(c, o), o.id) : G(c.graph); }
  function isInstGraph(g) { return String(g).replace(/^</, '').indexOf(IGB()) === 0; }

  function G(name) { return GB() + name; }
  function node(path, id) { return RB() + path + '/' + encodeURIComponent(id); }
  function get(o, p) { return p.split('.').reduce(function (a, k) { return a == null ? undefined : a[k]; }, o); }
  function put(o, p, v) { var ks = p.split('.'), x = o; for (var i = 0; i < ks.length - 1; i++) { x[ks[i]] = x[ks[i]] || {}; x = x[ks[i]]; } x[ks[ks.length - 1]] = v; }

  // ── Terms ──────────────────────────────────────────────────────────────────────
  function esc(s) { return String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n').replace(/\r/g, '\\r'); }
  var I = function (iri) { return '<' + iri + '>'; };
  function lit(v, kind) {
    if (kind === 'n' || typeof v === 'number') return '"' + v + '"^^<' + XSD + (Number.isInteger(Number(v)) ? 'integer' : 'decimal') + '>';
    if (kind === 'b' || typeof v === 'boolean') return '"' + (v ? 'true' : 'false') + '"^^<' + XSD + 'boolean>';
    if (kind === 'dt') return '"' + v + '"^^<' + XSD + 'dateTime>';
    return '"' + esc(v) + '"';
  }

  // ── Model → quads ──────────────────────────────────────────────────────────────
  // legacy: place the level records in the reg graphs they had before RE Workbench 2.7.0 (used to move them)
  function quads(m, legacy) {
    var Q = [], T = I(RDF + 'type');
    function q(s, p, o, g) { Q.push([s, p, o, g]); }
    function emit(c, o, g) {
      var s = I(node(c.path, o.id)); q(s, T, I(expand(c.type)), g); q(s, I(expand('dcterms:identifier')), lit(o.id), g);
      (c.extra ? c.extra(o) : []).forEach(function (t) { q(s, T, I(expand(t)), g); });
      (c.derive ? c.derive(o) : []).forEach(function (d) { q(s, I(expand(d[0])), I(expand(d[1])), g); });
      c.f.forEach(function (f) {
        var v = get(o, f[0]), kind = f[2] || 's'; if (v == null || v === '') return;
        var p = I(expand(f[1]));
        if (kind === 'ref') q(s, p, I(node(byKey[f[3]].path, v)), g);
        else if (kind === 'refs') v.forEach(function (x) { q(s, p, I(node(byKey[f[3]].path, x)), g); });
        else if (kind === 'curie') q(s, p, I(expand(v)), g);
        else if (kind === 'src') q(s, p, I(v), g);
        else if (kind === 'curies') v.forEach(function (x) { q(s, p, isCurie(x) ? I(expand(x)) : lit(x), g); });
        else if (kind === 'any') q(s, p, isCurie(v) ? I(expand(v)) : lit(v), g);
        else if (kind === 'subtype') q(s, T, I(expand(f[3] + v)), g);
        else if (kind === 'enumtype') { if (f[3][v]) q(s, T, I(expand(f[3][v])), g); q(s, I(expand('spec:kind')), lit(v), g); }
        else if (kind === 'classof') { if (f[3][v]) q(s, T, I(expand(f[3][v])), g); }
        else if (kind === 'xrefs') v.forEach(function (x) { var ck = f[3].find(function (k) { return (m[k] || []).some(function (y) { return y.id === x; }); }); if (ck) q(s, p, I(node(byKey[ck].path, x)), g); });
        else if (kind === 'xref') { var ck = (f[3] === '*' ? C.map(function (c) { return c.key; }) : f[3]).find(function (k) { return (m[k] || []).some(function (x) { return x.id === v; }); }); if (ck) q(s, p, I(node(byKey[ck].path, v)), g); }
        else q(s, p, lit(v, kind), g);
      });
    }
    C.forEach(function (c) { if (c.key === 'baselines') return; (m[c.key] || []).forEach(function (o) { emit(c, o, I(legacy ? G(c.graph) : graphFor(c, o))); }); });
    M.forEach(function (c) {
      var g = I(G(c.graph)), obj = m[c.key] || {};
      Object.keys(obj).forEach(function (k) {
        var s = I(node(c.path, k)), v = obj[k]; q(s, T, I(expand(c.type)), g); q(s, I(expand('dcterms:identifier')), lit(k), g);
        if (c.fields) c.fields.forEach(function (f) { if (v && v[f[0]] != null && v[f[0]] !== '') q(s, I(expand(f[1])), lit(v[f[0]]), g); });
        else if (v != null && v !== '') q(s, I(expand(c.val)), lit(v, c.num ? 'n' : 's'), g);
      });
    });
    // baselines: record in governance, contents in permanent version graphs
    (m.baselines || []).forEach(function (b) {
      emit(byKey.baselines, b, I(G('governance')));
      var s = I(node('baseline', b.id));
      Object.keys(VERSIONED).forEach(function (gn) {
        var vg = I(G(gn) + '/' + b.version); q(s, I(expand('spec:versionGraph')), vg, I(G('governance')));
        VERSIONED[gn].forEach(function (k) { ((b.snap || {})[k] || []).forEach(function (o) { emit(byKey[k], o, vg); }); });
      });
    });
    // model record and the pinned SKL snapshot
    var gm = I(G('lifecycle')), sm = I(node('model', 'reg'));
    q(sm, T, I(expand('gov:Model')), gm);
    Object.keys(m.meta || {}).forEach(function (k) { q(sm, I(expand('gov:' + k)), lit(m.meta[k]), gm); });
    if (m.skl && m.skl.snapshot) {
      var sg = I(G('skl-snapshot/' + m.skl.snapshot.replace(/^SKL\s*/, '')));
      q(sm, I(expand('gov:sklSnapshot')), lit(m.skl.snapshot), gm); q(sm, I(expand('gov:sklSnapshotGraph')), sg, gm);
      (m.skl.concepts || []).forEach(function (c) {
        var s = I(expand(c[0])); q(s, T, I(expand('skos:Concept')), sg); q(s, I(expand('skos:prefLabel')), lit(c[1]), sg);
        var dep = (m.skl.deprecated || {})[c[0]]; if (dep) { q(s, I(expand('owl:deprecated')), lit(true, 'b'), sg); q(s, I(expand('dcterms:isReplacedBy')), I(expand(dep)), sg); }
      });
    }
    return Q;
  }
  function key(q) { return q.join(' '); }

  // ── Quads (from SPARQL JSON) → model ───────────────────────────────────────────
  function term(b) {
    if (b.type === 'uri') return { iri: b.value };
    var dt = b.datatype || '', v = b.value;
    if (/#(integer|decimal|double|float|int|long)$/.test(dt)) v = Number(v); else if (/#boolean$/.test(dt)) v = v === 'true';
    return { v: v };
  }
  function idOf(iri) { var B = RB(); if (!iri || iri.indexOf(B) !== 0) return null; return decodeURIComponent(iri.slice(iri.lastIndexOf('/') + 1)); }
  function fromRows(rows, seed) {
    var B = base(), byG = {}, typeIdx = {}, m = { meta: {}, skl: { snapshot: '', concepts: [], deprecated: {} } };
    C.forEach(function (c) { typeIdx[expand(c.type)] = c; m[c.key] = []; });
    M.forEach(function (c) { typeIdx[expand(c.type)] = c; m[c.key] = {}; });
    rows.forEach(function (r) { var g = r.g.value; (byG[g] = byG[g] || []).push(r); });
    function subjects(rs) { var S = {}; rs.forEach(function (r) { var s = r.s.value; (S[s] = S[s] || []).push({ p: r.p.value, o: term(r.o) }); }); return S; }
    function build(c, props) {
      var o = {}; c.f.forEach(function (f) { if (f[2] === 'refs' || f[2] === 'curies' || f[2] === 'xrefs') put(o, f[0], []); });
      props.forEach(function (x) {
        if (x.p === expand('dcterms:identifier')) { o.id = x.o.v; return; }
        c.f.forEach(function (f) {
          var kind = f[2] || 's', p = expand(f[1]);
          if (kind === 'subtype' && x.p === RDF + 'type' && x.o.iri && x.o.iri.indexOf(expand(f[3])) === 0 && x.o.iri !== expand(c.type)) put(o, f[0], x.o.iri.slice(expand(f[3]).length));
          else if (kind === 'enumtype' && x.p === expand('spec:kind')) put(o, f[0], x.o.v);
          else if (kind === 'classof' && x.p === RDF + 'type') { Object.keys(f[3]).forEach(function (k) { if (expand(f[3][k]) === x.o.iri) put(o, f[0], k); }); }
          else if (x.p !== p || kind === 'subtype' || kind === 'enumtype' || kind === 'classof') return;
          else if (kind === 'xref') put(o, f[0], idOf(x.o.iri));
          else if (kind === 'xrefs') get(o, f[0]).push(idOf(x.o.iri));
          else if (kind === 'ref') put(o, f[0], idOf(x.o.iri));
          else if (kind === 'refs') get(o, f[0]).push(idOf(x.o.iri));
          else if (kind === 'src') { if (isSrc(x.o.iri)) put(o, f[0], x.o.iri); }
          else if (kind === 'curie') { if (!isSrc(x.o.iri)) put(o, f[0], compact(x.o.iri)); }
          else if (kind === 'curies') get(o, f[0]).push(x.o.iri ? compact(x.o.iri) : x.o.v);
          else if (kind === 'any') put(o, f[0], x.o.iri ? compact(x.o.iri) : x.o.v);
          else put(o, f[0], x.o.v);
        });
      });
      return o;
    }
    function collect(rs, into) {
      var S = subjects(rs);
      Object.keys(S).forEach(function (s) {
        var types = S[s].filter(function (x) { return x.p === RDF + 'type'; }).map(function (x) { return x.o.iri; });
        var c = null; types.forEach(function (t) { if (typeIdx[t] && !c) c = typeIdx[t]; });
        if (!c) return;
        if (c.f) { var o = build(c, S[s]); if (!o.id) o.id = idOf(s); into[c.key] = into[c.key] || []; into[c.key].push(o); }
        else if (into === m) {
          var k = (S[s].find(function (x) { return x.p === expand('dcterms:identifier'); }) || {}).o; k = k ? k.v : idOf(s);
          if (c.fields) { var v = {}; c.fields.forEach(function (f) { var y = S[s].find(function (x) { return x.p === expand(f[1]); }); if (y) v[f[0]] = y.o.v; }); m[c.key][k] = v; }
          else { var y = S[s].find(function (x) { return x.p === expand(c.val); }); if (y) m[c.key][k] = y.o.v; }
        }
      });
    }
    var snaps = {};
    Object.keys(byG).forEach(function (g) {
      var name = g.slice(GB().length), rs = byG[g], mv = name.match(/^(requirements|specification|lineage)\/(\d[^/]*)$/);
      if (isInstGraph(g)) { collect(rs, m); return; }
      if (GRAPHS.indexOf(name) >= 0) collect(rs, m);
      else if (mv) { snaps[mv[2]] = snaps[mv[2]] || {}; collect(rs, snaps[mv[2]]); }
      else if (/^skl-snapshot\//.test(name)) {
        var S = subjects(rs);
        Object.keys(S).forEach(function (s) {
          var lab = S[s].find(function (x) { return x.p === expand('skos:prefLabel'); }), rep = S[s].find(function (x) { return x.p === expand('dcterms:isReplacedBy'); });
          if (lab) m.skl.concepts.push([compact(s), lab.o.v]); if (rep) m.skl.deprecated[compact(s)] = compact(rep.o.iri);
        });
      }
      if (name === 'lifecycle') rs.forEach(function (r) { if (r.s.value === node('model', 'reg') && r.p.value.indexOf(expand('gov:')) === 0) { var k = r.p.value.slice(expand('gov:').length); if (k === 'sklSnapshot') m.skl.snapshot = r.o.value; else if (k !== 'sklSnapshotGraph') m.meta[k] = r.o.value; } });
    });
    m.baselines.forEach(function (b) { var s = snaps[b.version] || {}; b.snap = b.snap || {}; Object.keys(VERSIONED).forEach(function (gn) { VERSIONED[gn].forEach(function (k) { b.snap[k] = sortArr(s[k] || []); }); }); });
    var nat = function (a, b) { return String(a.id).localeCompare(String(b.id), undefined, { numeric: true }); };
    function sortArr(a) { return a.sort(nat); }
    C.forEach(function (c) {
      var a = m[c.key];
      if (c.order === 'at') a.sort(function (x, y) { return String(y.at).localeCompare(String(x.at)); });
      else if (c.order === 'id') a.sort(function (x, y) { return -nat(x, y); });
      else a.sort(nat);
      a.forEach(function (o) { c.f.forEach(function (f) { if ((f[2] === 'refs' || f[2] === 'curies' || f[2] === 'xrefs') && get(o, f[0])) get(o, f[0]).sort(); }); });
    });
    return m;
  }

  // ── Serializers ───────────────────────────────────────────────────────────────
  function nquads(m) { return quads(m).map(function (q) { return q.join(' ') + ' .'; }).join('\n') + '\n'; }
  function trig(m) {
    var P = Object.assign({ regi: RB(), regg: GB() }, NS());
    function c(t) {
      if (t[0] === '"') return t.replace(/\^\^<([^>]+)>$/, function (_, d) { return '^^' + c('<' + d + '>'); });
      var iri = t.slice(1, -1), best = null;
      Object.keys(P).forEach(function (p) { if (iri.indexOf(P[p]) === 0 && /^[A-Za-z0-9_\-]*$/.test(iri.slice(P[p].length)) && (!best || P[p].length > P[best].length)) best = p; });
      return best ? best + ':' + iri.slice(P[best].length) : t;
    }
    var by = {}, order = []; quads(m).forEach(function (q) { if (!by[q[3]]) { by[q[3]] = {}; order.push(q[3]); } (by[q[3]][q[0]] = by[q[3]][q[0]] || []).push(q); });
    var out = Object.keys(P).map(function (p) { return '@prefix ' + p + ': <' + P[p] + '> .'; });
    out.push('', '# Requirements Engineering Graph (REG) export · ' + new Date().toISOString(), '');
    order.forEach(function (g) {
      out.push(c(g) + ' {');
      Object.keys(by[g]).forEach(function (s) {
        var ps = by[g][s].map(function (q) { return (q[1] === '<' + RDF + 'type>' ? 'a' : c(q[1])) + ' ' + c(q[2]); });
        out.push('  ' + c(s) + '\n    ' + ps.join(' ;\n    ') + ' .');
      });
      out.push('}', '');
    });
    return out.join('\n');
  }

  // ── GraphDB over SPARQL ───────────────────────────────────────────────────────
  var status = { mode: 'offline', repo: repo(), base: base(), msg: 'Not connected', lastPull: null, lastPush: null, pending: 0, triples: 0 };
  var listeners = [];
  function setStatus(p) {
    Object.assign(status, p, { repo: p.repo || repo(), instRepo: instRepo(), base: base() });
    lsSet('re-graph-status', JSON.stringify(status));
    listeners.forEach(function (fn) { try { fn(status); } catch (e) {} });
  }
  var EP = function (r) { return '/graphdb/repositories/' + encodeURIComponent(r || repo()); };
  function select(q, r) {
    return fetch(EP(r), { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/sparql-results+json' }, body: 'query=' + encodeURIComponent(q) })
      .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error('SPARQL ' + r.status + ': ' + t.slice(0, 200)); }); return r.json(); });
  }
  function update(u, r) {
    return fetch(EP(r) + '/statements', { method: 'POST', headers: { 'Content-Type': 'application/sparql-update' }, body: u })
      .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error('UPDATE ' + r.status + ': ' + t.slice(0, 200)); }); });
  }
  function syncedKey() { return 're-graph-synced|' + repo() + '|' + base(); }
  function getSynced() { try { return new Set(JSON.parse(ls(syncedKey(), '[]'))); } catch (e) { return new Set(); } }
  function setSynced(keys) { lsSet(syncedKey(), JSON.stringify(Array.from(keys))); }
  function dataBlock(qs) {
    var by = {}; qs.forEach(function (q) { (by[q[3]] = by[q[3]] || []).push(q[0] + ' ' + q[1] + ' ' + q[2] + ' .'); });
    return Object.keys(by).map(function (g) { return 'GRAPH ' + g + ' {\n' + by[g].join('\n') + '\n}'; }).join('\n');
  }
  function probe() {
    if (ls('re-graph-mode', 'auto') === 'offline') { setStatus({ mode: 'offline', msg: 'Offline by choice: the browser copy is the store' }); return Promise.resolve(false); }
    setStatus({ mode: 'connecting', msg: 'Looking for GraphDB at /graphdb/' });
    // reason: 'file' (opened from disk), 'noserver' (no repository server in front), 'nographdb' (server up, GraphDB down), 'norepo' (no REG repository)
    if (location.protocol === 'file:') { setStatus({ mode: 'offline', reason: 'file', msg: 'Opened from disk: there is no repository server, so GraphDB cannot be reached' }); return Promise.resolve(false); }
    return fetch('/graphdb/rest/repositories', { headers: { Accept: 'application/json' }, cache: 'no-store' })
      .then(function (r) {
        if (r.status === 502 || r.status === 503 || r.status === 504) { var e = new Error('nographdb'); e.reason = 'nographdb'; throw e; }
        if (!r.ok) { var e2 = new Error('noserver'); e2.reason = 'noserver'; throw e2; }
        return r.json().catch(function () { var e3 = new Error('noserver'); e3.reason = 'noserver'; throw e3; });
      })
      .then(function (list) {
        var ids = (list || []).map(function (x) { return x.id; });
        var missing = [repo(), instRepo()].filter(function (r) { return ids.indexOf(r) < 0; });
        if (missing.length) { setStatus({ mode: 'error', reason: 'norepo', missing: missing, msg: 'GraphDB is running but has no repository ' + missing.map(function (r) { return '"' + r + '"'; }).join(' or '), repos: ids, repo: missing.join(' and ') }); return false; }
        setStatus({ mode: 'graphdb', reason: '', missing: [], msg: 'Connected to ' + repo() + ' and ' + instRepo(), repos: ids }); return true;
      })
      .catch(function (e) {
        var why = e && e.reason || 'noserver';
        setStatus({ mode: 'offline', reason: why, msg: why === 'nographdb' ? 'The repository server is running, but GraphDB is not answering' : 'This page was not opened through the repository server, so GraphDB cannot be reached' });
        return false;
      });
  }
  function pull() {
    var GG = GB();
    return Promise.all([
      select('SELECT ?g ?s ?p ?o WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + GG + '") && ?g != <' + GG + 'ontology>) }'),
      select('SELECT ?g ?s ?p ?o WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + IGB() + '")) }', instRepo())
    ]).then(function (both) {
        var regRows = both[0].results.bindings, instRows = both[1].results.bindings, rows = regRows.concat(instRows), j = { regRows: regRows, instRows: instRows };
        if (!rows.length) {
          // A REG written before 1.10.0 sits under the old placeholder base: say so, since initializing copies the browser model to the new base.
          return select('SELECT ?g WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + LEGACY_BASE + 'reg/")) } LIMIT 1').catch(function () { return { results: { bindings: [] } }; }).then(function (k) {
            var legacy = k.results.bindings.length > 0;
            setStatus({ mode: 'graphdb', empty: true, legacy: legacy, triples: 0, msg: 'Connected to ' + repo() + ': ' + (legacy ? 'no REG under ' + base() + ', but one under the old placeholder base ' + LEGACY_BASE + '. Initialize the REG from REG Explorer to write the browser model under the new base.' : 'the REG is empty. Initialize it from REG Explorer.') });
            return null;
          });
        }
        var m = fromRows(rows); setSynced(new Set(quads(m).map(key)));
        // level records still in the reg graphs of RE Workbench 2.0 to 2.6 (moved by moveToInstances, from the Graph Catalog or REG Explorer)
        var lvlTypes = {}; Object.keys(INST).forEach(function (k) { lvlTypes[expand(byKey[k].type)] = 1; });
        var oldG = ['lifecycle', 'requirements', 'specification'].map(G), legacySubj = {};
        regRows.forEach(function (r) { if (oldG.indexOf(r.g.value) >= 0 && r.p.value === RDF + 'type' && lvlTypes[r.o.value]) legacySubj[r.s.value] = 1; });
        j.legacyLevel = Object.keys(legacySubj).length;
        // while records are in both layouts the next save must move them, so the synced set describes where they are now
        if (j.legacyLevel) setSynced(new Set(quads(m, true).map(key)));
        setStatus({ mode: 'graphdb', empty: false, triples: rows.length, regTriples: j.regRows.length, instTriples: j.instRows.length, legacyLevel: j.legacyLevel, lastPull: new Date().toISOString(), msg: 'Connected to ' + repo() + ' (' + j.regRows.length + ' triples) and ' + instRepo() + ' (' + j.instRows.length + ' instance triples)' });
        return m;
      });
  }
  function push(m) {
    var now = quads(m), keys = new Set(now.map(key)), was = getSynced();
    var ins = now.filter(function (q) { return !was.has(key(q)); });
    var del = Array.from(was).filter(function (k) { return !keys.has(k); }).map(function (k) { var a = k.split(' '); return [a[0], a[1], a.slice(2, -1).join(' '), a[a.length - 1]]; });
    if (!ins.length && !del.length) return Promise.resolve({ ins: 0, del: 0 });
    function upd(d, i) { return (d.length ? 'DELETE DATA {\n' + dataBlock(d) + '\n}' : '') + (d.length && i.length ? ' ;\n' : '') + (i.length ? 'INSERT DATA {\n' + dataBlock(i) + '\n}' : ''); }
    function inst(q) { return isInstGraph(q[3]); } function notInst(q) { return !isInstGraph(q[3]); }
    var dI = del.filter(inst), iI = ins.filter(inst), dR = del.filter(notInst), iR = ins.filter(notInst);
    setStatus({ pending: ins.length + del.length });
    // instance records first, then the REG records that govern them
    // deletes and inserts go as separate requests: some SPARQL stores reject two operations in one request
    function run(d, i, r) { return (d.length ? update(upd(d, []), r) : Promise.resolve()).then(function () { return i.length ? update(upd([], i), r) : null; }); }
    return run(dI, iI, instRepo())
      .then(function () { return run(dR, iR); })
      .then(function () { setSynced(keys); setStatus({ pending: 0, lastPush: new Date().toISOString(), triples: keys.size, msg: 'Saved: ' + repo() + ' +' + iR.length + ' / −' + dR.length + ', ' + instRepo() + ' +' + iI.length + ' / −' + dI.length + ' triples' }); return { ins: ins.length, del: del.length }; },
      function (e) { setStatus({ mode: 'error', msg: e.message }); throw e; });
  }
  // Creates the REG repository in GraphDB (GraphDB 10 repository config, no inference).
  function createRepo(id, label, baseIri) {
    if (!id) {
      // no id: create whichever of the two REG repositories is missing
      return fetch('/graphdb/rest/repositories', { headers: { Accept: 'application/json' }, cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (list) {
        var ids = (list || []).map(function (x) { return x.id; }), p = Promise.resolve();
        if (ids.indexOf(repo()) < 0) p = p.then(function () { return createRepo(repo(), 'Requirements Engineering Graph (REG): ontology and governance records'); });
        if (ids.indexOf(instRepo()) < 0) p = p.then(function () { return createRepo(instRepo(), 'Requirements instances (features, sub-features, specifications, pinned outcome-level records)'); });
        return p.then(probe);
      });
    }
    label = label || 'Requirements Engineering Graph (REG)'; baseIri = baseIri || base();
    var ttl = ['@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .', '@prefix rep: <http://www.openrdf.org/config/repository#> .',
      '@prefix sr: <http://www.openrdf.org/config/repository/sail#> .', '@prefix sail: <http://www.openrdf.org/config/sail#> .', '@prefix graphdb: <http://www.ontotext.com/config/graphdb#> .', '',
      '[] a rep:Repository ; rep:repositoryID "' + id + '" ; rdfs:label "' + label + '" ;',
      '  rep:repositoryImpl [ rep:repositoryType "graphdb:SailRepository" ;',
      '    sr:sailImpl [ sail:sailType "graphdb:Sail" ; graphdb:ruleset "empty" ; graphdb:base-URL "' + baseIri + '" ; graphdb:enable-context-index "true" ] ] .'].join('\n');
    var fd = new FormData(); fd.append('config', new Blob([ttl], { type: 'text/turtle' }), 'reg-config.ttl');
    return fetch('/graphdb/rest/repositories', { method: 'POST', body: fd })
      .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error('GraphDB refused to create the repository (' + r.status + '): ' + t.slice(0, 160)); }); })
      .then(function () { return true; });
  }
  // Moves the level records that RE Workbench 2.0 to 2.6 wrote to the reg graphs lifecycle, requirements and specification
  // into their record graphs in instances-requirements (REA 2.1 §12.11). IRIs do not change; the REG records stay where they are.
  function moveToInstances() {
    return pull().then(function (m) {
      if (!m) return { ins: 0, del: 0, moved: 0 };
      var n = status.legacyLevel || 0;
      setSynced(new Set(quads(m, true).map(key)));
      return push(m).then(function (r) { r.moved = n; setStatus({ legacyLevel: 0, msg: 'Moved ' + n + ' level records from ' + repo() + ' to ' + instRepo() }); return r; });
    });
  }
  function initialize(m, ontologyTtl) {
    var GG = GB(), drop = ['ontology'].concat(GRAPHS);
    return select('SELECT DISTINCT ?g WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + GG + '")) }')
      .then(function (j) { j.results.bindings.forEach(function (b) { var n = b.g.value.slice(GG.length); if (drop.indexOf(n) < 0) drop.push(n); }); })
      .then(function () { return update(drop.map(function (n) { return 'DROP SILENT GRAPH <' + GG + n + '>'; }).join(' ;\n')); })
      .then(function () { return select('SELECT DISTINCT ?g WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + IGB() + '")) }', instRepo()); })
      .then(function (k) { var gs = k.results.bindings.map(function (b) { return b.g.value; }); return gs.length ? update(gs.map(function (g) { return 'DROP SILENT GRAPH <' + g + '>'; }).join(' ;\n'), instRepo()) : null; })
      .then(function () { return ontologyTtl ? fetch(EP() + '/statements?context=' + encodeURIComponent('<' + GG + 'ontology>'), { method: 'POST', headers: { 'Content-Type': 'text/turtle' }, body: rebase(ontologyTtl) }).then(function (r) { if (!r.ok) throw new Error('Ontology upload ' + r.status); }) : null; })
      .then(function () { setSynced(new Set()); return push(m); })
      .then(function (r) { setStatus({ empty: false, msg: 'REG initialized in ' + repo() + ' (' + r.ins + ' triples)' }); return r; });
  }

  window.REG = {
    createRepo: createRepo,
    NS: NS, expand: expand, compact: compact, base: base, repo: repo, G: G, node: node, schema: C, maps: M, GRAPHS: GRAPHS, DEFAULT_BASE: DEFAULT_BASE, LEGACY_BASE: LEGACY_BASE,
    graphBase: GB, resourceBase: RB, instRepo: instRepo, instGraphBase: IGB, INST: INST, INST_CLASSES: INST_CLASSES, recordGraph: recordGraph, graphFor: graphFor, isInstGraph: isInstGraph,
    setInstRepo: function (r) { lsSet('re-inst-repo', r); setStatus({}); }, moveToInstances: moveToInstances, ontologyBase: OB, rebase: rebase, isSrc: isSrc, VERSIONED: VERSIONED, idOf: idOf,
    quads: quads, nquads: nquads, trig: trig, fromRows: fromRows,
    status: function () { return status; }, onStatus: function (fn) { listeners.push(fn); },
    probe: probe, pull: pull, push: push, initialize: initialize, select: select, update: update,
    setBase: function (b) { lsSet('re-base-iri', b); setStatus({}); }, setRepo: function (r) { lsSet('re-repo', r); setStatus({}); },
    setOffline: function (off) { lsSet('re-graph-mode', off ? 'offline' : 'auto'); }
  };
})();
