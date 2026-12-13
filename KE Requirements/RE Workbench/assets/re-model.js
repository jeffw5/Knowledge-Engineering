/* RE Workbench — shared REG model (REA v1.0 §6).
   One sample model, kept in localStorage so every tool sees the same state.
   req:, job:, dp: follow the RDSG Requirements Ontology; spec: is the specification layer. */
(function () {
  var SEED = {
    meta: { model: 'Enterprise Risk Assessment', persona: 'Senior Consultant', domain: 'Risk Management', scenario: 'Q4 Board Reporting Cycle', seededFrom: 'RDSG Authoring Suite demonstration set' },
    skl: {
      snapshot: 'SKL 2026.12.1',
      concepts: [
        ['skl:RiskAssessmentOutput', 'Risk assessment output'], ['skl:RiskFinding', 'Risk finding'], ['skl:ISO31000Clause', 'ISO 31000 clause'],
        ['skl:RiskTier', 'Risk tier'], ['skl:LikelihoodScore', 'Likelihood score'], ['skl:ImpactScore', 'Impact score'],
        ['skl:RiskScoringTaxonomy', 'Risk scoring taxonomy'], ['skl:MitigationAction', 'Mitigation action'], ['skl:ExecutiveSummary', 'Executive summary'],
        ['skl:BoardReportPackage', 'Board report package'], ['skl:ChiefRiskOfficer', 'Chief risk officer'], ['skl:CorporateRiskOntology', 'Corporate risk ontology'],
        ['skl:RiskRegisterEntry', 'Risk register entry']
      ],
      deprecated: { 'skl:RiskRegisterEntry': 'skl:RiskFinding' }
    },
    // Lifecycle: portfolio and product structure (REG-owned)
    portfolios: [{ id: 'PF-01', name: 'Enterprise Analytics', owner: 'Enterprise Analytics leadership' }],
    initiatives: [{ id: 'IN-01', name: 'Governed board risk reporting', portfolio: 'PF-01', outcomes: ['OUT-01', 'OUT-02'], owner: 'Chief Risk Officer', status: 'Active' }],
    projects: [{ id: 'PRJ-01', name: 'Q4 board risk report automation', initiative: 'IN-01', owner: 'Risk analytics lead', status: 'Active' }],
    features: [
      { id: 'FT-01', name: 'Risk scoring', project: 'PRJ-01' }, { id: 'FT-01.1', name: 'Likelihood-impact scoring', parent: 'FT-01' },
      { id: 'FT-02', name: 'Standards citation', project: 'PRJ-01' }, { id: 'FT-02.1', name: 'ISO 31000 clause resolution', parent: 'FT-02' },
      { id: 'FT-03', name: 'Board report composition', project: 'PRJ-01' }, { id: 'FT-03.1', name: 'Executive summary', parent: 'FT-03' },
      { id: 'FT-04', name: 'Delivery monitoring', project: 'PRJ-01' }, { id: 'FT-05', name: 'Entity resolution', project: 'PRJ-01' }
    ],
    // Lifecycle: pinned from Personas & Jobs and the SKL (the SKL stays the SSOT)
    personas: [
      { id: 'P-01', name: 'Senior Consultant', sklRef: 'core:SeniorConsultant' }, { id: 'P-02', name: 'Board Secretary', sklRef: 'core:BoardSecretary' },
      { id: 'P-03', name: 'Chief Risk Officer', sklRef: 'core:ChiefRiskOfficer' }
    ],
    jobs: [
      { id: 'JOB-01', name: 'Assess enterprise risk for the board', persona: 'P-01', sklRef: 'core:EnterpriseRiskAssessment' },
      { id: 'JOB-02', name: 'Assemble the board pack', persona: 'P-02', sklRef: 'core:BoardReview' }
    ],
    jobSteps: [
      { id: 'JS-01', name: 'Gather and resolve risk inputs', job: 'JOB-01', order: 1 }, { id: 'JS-02', name: 'Score and rank risks', job: 'JOB-01', order: 2 },
      { id: 'JS-03', name: 'Cite the governing standard', job: 'JOB-01', order: 3 }, { id: 'JS-04', name: 'Deliver the board risk report', job: 'JOB-01', order: 4 },
      { id: 'JS-05', name: 'Review the summary heat map', job: 'JOB-02', order: 1 }
    ],
    outcomes: [
      { id: 'OUT-01', text: 'Minimize the time to deliver a board-ready risk report', step: 'JS-04', direction: 'Minimize', metric: 'hours' },
      { id: 'OUT-02', text: 'Minimize the likelihood that a finding lacks a standard citation', step: 'JS-03', direction: 'Minimize', metric: 'findings without a citation' },
      { id: 'OUT-03', text: 'Minimize inconsistency in risk scores across periods', step: 'JS-02', direction: 'Minimize', metric: 'score variance' },
      { id: 'OUT-04', text: 'Minimize the likelihood that a HIGH unmitigated risk misses the CRO', step: 'JS-04', direction: 'Minimize', metric: 'missed escalations' },
      { id: 'OUT-05', text: 'Minimize the pages a director reads to see every risk', step: 'JS-05', direction: 'Minimize', metric: 'pages' },
      { id: 'OUT-06', text: 'Minimize unresolved terms in risk findings', step: 'JS-01', direction: 'Minimize', metric: 'unresolved references' }
    ],
    domains: [{ id: 'DOM-01', name: 'Risk management', sklRef: 'skl:RiskManagementDomain' }, { id: 'DOM-02', name: 'Corporate governance', sklRef: 'skl:CorporateGovernanceDomain' }],
    vocabularies: [
      { id: 'VOC-01', name: 'Corporate risk ontology', domain: 'DOM-01', sklRef: 'skl:CorporateRiskOntology', version: '2026.12.1', repository: 'skl-core-domain' },
      { id: 'VOC-02', name: 'Risk scoring taxonomy', domain: 'DOM-01', sklRef: 'skl:RiskScoringTaxonomy', version: '2026.12.1', repository: 'skl-core-domain' },
      { id: 'VOC-03', name: 'Board reporting vocabulary', domain: 'DOM-02', sklRef: 'skl:BoardReportingVocabulary', version: '2026.12.1', repository: 'skl-core-domain' }
    ],
    policies: [
      { id: 'POL-01', name: 'Executive summary page limit', text: 'The executive summary of a board pack is limited to 2 pages.', source: 'Board charter §4.2', sklRef: 'skl:BoardSummaryLimitPolicy' },
      { id: 'POL-02', name: 'Standard citation for risk findings', text: 'Every reported risk finding cites the ISO 31000 clause it relies on.', source: 'Enterprise risk policy RP-3', sklRef: 'skl:RiskCitationPolicy' },
      { id: 'POL-03', name: 'Board materials delivery window', text: 'Board risk materials are delivered within 4 hours of request.', source: 'Board operations standard', sklRef: 'skl:BoardDeliveryPolicy' }
    ],
    ssot: [
      { id: 'SSOT-01', subject: 'Risk scoring scale (1 to 5)', authority: 'skl:RiskScoringTaxonomy', repository: 'skl-core-domain', steward: 'Risk domain steward' },
      { id: 'SSOT-02', subject: 'Executive summary page limit', authority: 'skl:BoardSummaryLimitPolicy', repository: 'skl-core-domain', steward: 'Corporate secretary' },
      { id: 'SSOT-03', subject: 'Board delivery timeout (PT4H)', authority: 'skl:BoardDeliveryPolicy', repository: 'skl-core-domain', steward: 'Board operations' }
    ],
    needs: [
      { id: 'SN-001', persona: 'P-01', job: 'JOB-01', step: 'JS-04',
        text: 'When preparing the Q4 board risk report, assess and rank all enterprise risks, so I can present a board-ready risk view with ISO 31000 citations.' },
      { id: 'SN-002', persona: 'P-02', job: 'JOB-02', step: 'JS-05',
        text: 'When the board pack is assembled, see the full risk heat map in the summary, so directors can review it without opening appendices.' }
    ],
    reqs: [
      { id: 'FR-RISK-001', feature: 'FT-02.1', outcome: 'OUT-02', policies: ['POL-02'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
        statement: 'The risk assessment output shall include an ISO 31000 clause reference for each identified risk finding.',
        rationale: 'Board-level risk reporting under ISO 31000 requires each finding to trace to a specific clause for the audit trail.',
        form: { s: 'skl:RiskAssessmentOutput', m: 'shall', p: 'includes', o: 'skl:ISO31000Clause', cond: 'per skl:RiskFinding' },
        criteria: ['AC-001'], dps: ['DP-01'] },
      { id: 'FR-RISK-002', feature: 'FT-01.1', outcome: 'OUT-03', policies: [], cls: 'FunctionalRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'Profit', need: 'SN-001',
        statement: 'The risk assessment system shall score each identified enterprise risk on a 5x5 likelihood-impact matrix using the approved risk scoring taxonomy.',
        rationale: 'Consistent scoring lets the board compare risks and track trends across reporting periods.',
        form: { s: 'skl:RiskFinding', m: 'shall', p: 'scoredOn', o: 'skl:ApprovedRiskTaxonomy', cond: '5x5 likelihood-impact matrix' },
        criteria: ['AC-002'], dps: ['DP-02'] },
      { id: 'FR-RISK-003', feature: 'FT-04', outcome: 'OUT-01', policies: ['POL-03'], cls: 'NonFunctionalRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
        statement: 'The complete risk assessment output shall be delivered within 4 hours of the Senior Consultant initiating the assessment request.',
        rationale: 'Board pack deadlines need a fixed delivery window that leaves time for human review.',
        form: { s: 'skl:RiskAssessmentOutput', m: 'shall', p: 'deliveredWithin', o: '', bound: { op: '<=', val: 4, unit: 'h' } },
        criteria: ['AC-003'], dps: ['DP-03'] },
      { id: 'FR-RISK-004', feature: 'FT-03.1', outcome: 'OUT-05', policies: ['POL-01'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
        statement: 'The executive summary shall not exceed 2 pages and shall flag all HIGH-rated unmitigated risks to the Chief Risk Officer.',
        rationale: 'The board charter limits the summary to 2 pages; unmitigated HIGH risks must reach the CRO.',
        form: { s: 'skl:ExecutiveSummary', m: 'shall', p: 'lengthPages', o: '', bound: { op: '<=', val: 2, unit: 'pages' } },
        criteria: ['AC-004'], dps: ['DP-04'] },
      { id: 'FR-RISK-005', feature: 'FT-05', outcome: 'OUT-06', policies: [], cls: 'ControlRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
        statement: 'The risk assessment system shall resolve all entity references against the corporate risk ontology before generating any risk tier classification.',
        rationale: 'Inconsistent terminology across sub-frameworks produces misleading tiers and under-reports risk.',
        form: { s: 'skl:RiskFinding', m: 'shall', p: 'resolvedAgainst', o: 'skl:CorporateRiskOntology', cond: 'before skl:RiskTier assignment' },
        criteria: ['AC-005'], dps: ['DP-05'] },
      { id: 'FR-RISK-001.1', feature: 'FT-02.1', outcome: 'OUT-02', policies: ['POL-02'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Validated', version: '1.0.0', rv: 'People', need: 'SN-001', parent: 'FR-RISK-001',
        statement: 'The risk assessment output shall include the ISO 31000:2018 section number for each risk finding.',
        rationale: 'A section reference lets auditors verify alignment without the full standard.',
        form: { s: 'skl:RiskAssessmentOutput', m: 'shall', p: 'includes', o: 'skl:ISO31000Clause', cond: 'section number per skl:RiskFinding' },
        criteria: ['AC-011'], dps: ['DP-01'] },
      { id: 'FR-RISK-001.2', feature: 'FT-02.1', outcome: 'OUT-02', policies: [], cls: 'ComplianceRequirement', priority: 'Should', status: 'Validated', version: '1.0.0', rv: 'People', need: 'SN-001', parent: 'FR-RISK-001',
        statement: 'The risk assessment output shall include the ISO 31000 principle or guideline title corresponding to each cited clause.',
        rationale: 'A title lets board members without the standard understand the basis of each finding.',
        form: { s: 'skl:RiskAssessmentOutput', m: 'shall', p: 'includesTitleOf', o: 'skl:ISO31000Clause' },
        criteria: [], dps: ['DP-01'] },
      { id: 'FR-RISK-007', feature: 'FT-03.1', outcome: 'OUT-05', policies: ['POL-01'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Draft', version: '0.1.0', rv: 'People', need: 'SN-002',
        statement: 'The executive summary shall be at least 3 pages so that it contains the full risk heat map.',
        rationale: 'Directors asked to review the heat map without opening appendices.',
        form: { s: 'skl:ExecutiveSummary', m: 'shall', p: 'lengthPages', o: '', bound: { op: '>=', val: 3, unit: 'pages' } },
        criteria: ['AC-007'], dps: ['DP-04'] }
    ],
    ucas: [
      { id: 'UC-01', type: 'Missing', text: 'No output within PT4H: deliver a partial report with a PARTIAL_RESPONSE marker.', timeout: 'PT4H', rule: 'TMP-001', allocatedTo: 'DE-04' },
      { id: 'UC-02', type: 'Hazardous', text: 'Output contains unresolved terminology: flag ONTOLOGY_RESOLUTION_FAILURE and route to the steward.', rule: 'UCA-002', allocatedTo: 'DE-05' },
      { id: 'UC-03', type: 'MisTimed', text: 'Output before legal review completes: hold delivery and alert the legal review queue.', rule: 'TMP-002', allocatedTo: 'DE-04' },
      { id: 'UC-04', type: 'WrongDuration', text: 'Scope covers Tier 1 only without a partial marker, or runs into regulatory recommendations: append PARTIAL_RESPONSE.', rule: 'UCA-004', allocatedTo: null }
    ],
    dps: [
      { id: 'DP-01', name: 'ISO 31000 citation shape' }, { id: 'DP-02', name: 'Risk scoring model' }, { id: 'DP-03', name: 'TMP-001 delivery timeout rule' },
      { id: 'DP-04', name: 'Executive summary scope boundary' }, { id: 'DP-05', name: 'Ontology resolution gate' }
    ],
    pvs: [
      { id: 'PV-01', name: 'sh:ISO31000Shape v1.2 with clause-URI resolution query', dps: ['DP-01'] },
      { id: 'PV-02', name: '5x5 matrix lookup over the scoring taxonomy', dps: ['DP-02'] },
      { id: 'PV-03', name: 'SWRL TMP-001 with req:timeout PT4H', dps: ['DP-03'] },
      { id: 'PV-04', name: 'Shared validator library: page counter and entity resolver', dps: ['DP-04', 'DP-05'] }
    ],
    des: [
      { id: 'DE-01', feature: 'FT-01.1', name: 'Risk Scoring Service', kind: 'service', dps: ['DP-02'] },
      { id: 'DE-02', feature: 'FT-02.1', name: 'Citation Resolver Agent', kind: 'agent', dps: ['DP-01'] },
      { id: 'DE-03', feature: 'FT-03.1', name: 'Report Composer Agent', kind: 'agent', dps: ['DP-04'] },
      { id: 'DE-04', feature: 'FT-04', name: 'Delivery Monitor', kind: 'service', dps: ['DP-03'] },
      { id: 'DE-05', feature: 'FT-05', name: 'Entity Resolution Service', kind: 'service', dps: ['DP-05'] }
    ],
    ifs: [
      { id: 'IF-01', name: 'Resolved risk findings', from: 'DE-05', to: 'DE-01', concepts: ['skl:RiskFinding', 'skl:RiskRegisterEntry'], producer: 'shp:RiskFindingShape@2', consumer: 'shp:RiskFindingShape@2' },
      { id: 'IF-02', name: 'Scored findings', from: 'DE-01', to: 'DE-03', concepts: ['skl:RiskFinding', 'skl:LikelihoodScore', 'skl:ImpactScore'], producer: 'shp:ScoredFindingShape@1', consumer: 'shp:ScoredFindingShape@2' },
      { id: 'IF-03', name: 'Clause citations', from: 'DE-02', to: 'DE-03', concepts: ['skl:ISO31000Clause', 'skl:RiskFinding'], producer: 'shp:CitationShape@1', consumer: 'shp:CitationShape@1' },
      { id: 'IF-04', name: 'Board report package', from: 'DE-03', to: 'DE-04', concepts: ['skl:BoardReportPackage', 'skl:ExecutiveSummary'], producer: 'shp:BoardPackageShape@1', consumer: 'shp:BoardPackageShape@1' }
    ],
    acs: [
      { id: 'AC-001', method: 'Test', text: 'SPARQL ASK: every RiskFinding in the response has exactly one ISO31000ClauseReference resolving to an active clause.' },
      { id: 'AC-002', method: 'Test', text: 'Every finding carries a likelihood and an impact score from 1 to 5 drawn from the scoring taxonomy.' },
      { id: 'AC-003', method: 'Demonstration', text: 'Elapsed time from request to delivered output is 4 hours or less in 20 consecutive runs.' },
      { id: 'AC-004', method: 'Inspection', text: 'The executive summary renders on 2 pages or fewer at the board template.' },
      { id: 'AC-005', method: 'Test', text: 'SPARQL ASK: no entity reference in the output is unresolved before tier assignment.' },
      { id: 'AC-007', method: 'Inspection', text: 'The executive summary contains the full risk heat map.' },
      { id: 'AC-011', method: 'Test', text: 'Each finding carries an ISO 31000:2018 section number matching the cited clause.' }
    ],
    results: [], runtimeFindings: [], builds: {}, baselines: [], changes: [], dispositions: {}, extensionRequests: [],
    gates: { G1: 'In progress', G2: 'Not started', G3: 'Not started', G4: 'Not started' },
    decisions: {}
  };

  var KEY = 're-model-v2';
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  var ARRAYS = ['portfolios', 'initiatives', 'projects', 'features', 'personas', 'jobs', 'jobSteps', 'outcomes', 'domains', 'vocabularies', 'policies', 'ssot',
    'needs', 'reqs', 'ucas', 'acs', 'dps', 'pvs', 'des', 'ifs', 'results', 'runtimeFindings', 'baselines', 'changes', 'extensionRequests'];
  function norm(m) {
    ARRAYS.forEach(function (k) { if (!Array.isArray(m[k])) m[k] = []; });
    ['dispositions', 'gates', 'decisions', 'builds'].forEach(function (k) { if (!m[k] || typeof m[k] !== 'object') m[k] = {}; });
    m.meta = m.meta || {}; m.skl = m.skl || { snapshot: '', concepts: [], deprecated: {} };
    m.reqs.forEach(function (r) { r.criteria = r.criteria || []; r.dps = r.dps || []; r.policies = r.policies || []; r.ucas = r.ucas || []; r.dependsOn = r.dependsOn || []; r.form = r.form || {}; });
    m.des.forEach(function (e) { e.dps = e.dps || []; }); m.pvs.forEach(function (p) { p.dps = p.dps || []; }); m.ifs.forEach(function (i) { i.concepts = i.concepts || []; });
    return m;
  }
  var handlers = [], pushTimer = null, pushing = false, latest = null;
  // Pushes run one at a time, always with the newest model, so a later save never races an earlier one.
  function runPush() {
    if (pushing || !latest) return;
    var x = latest; latest = null; pushing = true;
    window.REG.push(x).catch(function (e) { console.error(e); }).then(function () { pushing = false; if (latest) runPush(); });
  }
  function notify() { handlers.forEach(function (fn) { try { fn(); } catch (e) { console.error(e); } }); }
  function graphMode() { return window.REG && window.REG.status().mode === 'graphdb'; }
  function cache(m) { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch (e) {} }
  var REM = {
    KEY: KEY,
    seed: function () { return norm(clone(SEED)); },
    load: function () {
      try { var s = localStorage.getItem(KEY); if (s) return norm(JSON.parse(s)); } catch (e) {}
      return norm(clone(SEED));
    },
    // Saves to the REG when connected (only the triples that changed), and always to the browser cache.
    save: function (m) {
      cache(m);
      if (graphMode()) { latest = clone(m); clearTimeout(pushTimer); pushTimer = setTimeout(runPush, 250); }
    },
    reset: function () { try { localStorage.removeItem(KEY); } catch (e) {} return norm(clone(SEED)); },
    canReset: function () { return !graphMode(); },
    busy: function () { return pushing || !!latest; },
    // Re-reads the REG from GraphDB into the cache, then tells the page to re-render.
    pull: function () {
      if (!window.REG) return Promise.resolve(null);
      return window.REG.pull().then(function (m) { if (m) { cache(norm(m)); notify(); } return m; });
    },
    log: function (m, op, target, note) {
      var n = (m.changes.length + 1);
      m.changes.unshift({ id: 'CR-' + String(n).padStart(3, '0'), at: new Date().toISOString(), op: op, target: target, note: note, by: 'Jeffrey Wallk' });
    },
    onChange: function (fn) { handlers.push(fn); window.addEventListener('storage', function (e) { if (e.key === KEY) fn(); }); },
    find: function (m, id) {
      var cols = ARRAYS;
      for (var i = 0; i < cols.length; i++) { var x = (m[cols[i]] || []).find(function (e) { return e.id === id; }); if (x) return x; }
      return null;
    },
    live: function (m) { return m.reqs.filter(function (r) { return r.status !== 'Withdrawn' && r.status !== 'Deprecated'; }); },
    concept: function (m, iri) { var c = m.skl.concepts.find(function (c) { return c[0] === iri; }); return c ? c[1] : null; },
    esc: function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    nextVersion: function (m, kind) {
      var last = m.baselines.length ? m.baselines[0].version : null;
      if (!last) return '1.0.0';
      var p = last.split('.').map(Number);
      if (kind === 'major') return (p[0] + 1) + '.0.0';
      if (kind === 'patch') return p[0] + '.' + p[1] + '.' + (p[2] + 1);
      return p[0] + '.' + (p[1] + 1) + '.0';
    }
  };
  window.REM = REM;
  // Boot: find GraphDB through the local proxy; if the REG has content it becomes the model.
  if (window.REG) window.REG.probe().then(function (ok) { if (ok) return REM.pull(); }).catch(function (e) { console.error(e); });
})();
