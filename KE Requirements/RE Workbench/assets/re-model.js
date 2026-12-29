/* RE Workbench — shared REG model (REA v1.0 §6; lineage records from REA 2.0 §12).
   One sample model, kept in localStorage so every tool sees the same state.
   req:, job:, dp: follow the RDSG Requirements Ontology; spec: is the specification layer. */
(function () {
  var SEED = {
    meta: { model: 'Enterprise Risk Assessment', persona: 'Senior Consultant', domain: 'Risk Management', scenario: 'Q4 Board Reporting Cycle', seededFrom: 'RDSG Authoring Suite demonstration set', ssotSnapshot: 'SSOT Catalog 1.1 (sample pin)' },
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
    initiatives: [{ id: 'IN-01', name: 'Governed board risk reporting', portfolio: 'PF-01', outcomes: ['OUT-01', 'OUT-02', 'OUT-03', 'OUT-04', 'OUT-05', 'OUT-07'], owner: 'Chief Risk Officer', status: 'Active' }],
    projects: [{ id: 'PRJ-01', name: 'Q4 board risk report automation', initiative: 'IN-01', owner: 'Risk analytics lead', status: 'Active' }],
    // Features address approved outcomes (REA 2.0 §12, LR-01); status follows the latest review by a person (LO-05/LR-03).
    features: [
      { id: 'FT-01', name: 'Risk scoring', project: 'PRJ-01', outcomes: ['OUT-03'], status: 'Approved' },
      { id: 'FT-01.1', name: 'Likelihood-impact scoring', parent: 'FT-01', outcomes: ['OUT-03'], status: 'Approved' },
      { id: 'FT-02', name: 'Standards citation', project: 'PRJ-01', outcomes: ['OUT-02', 'OUT-07'], status: 'Approved' },
      { id: 'FT-02.1', name: 'ISO 31000 clause resolution', parent: 'FT-02', outcomes: ['OUT-02'], status: 'Approved' },
      { id: 'FT-03', name: 'Board report composition', project: 'PRJ-01', outcomes: ['OUT-04', 'OUT-05'], status: 'Approved' },
      { id: 'FT-03.1', name: 'Executive summary', parent: 'FT-03', outcomes: ['OUT-05'], status: 'Approved', generatedBy: 'decomposition-agent@0.1.0' },
      { id: 'FT-04', name: 'Delivery monitoring', project: 'PRJ-01', outcomes: ['OUT-01'], status: 'Approved' },
      { id: 'FT-05', name: 'Entity resolution', project: 'PRJ-01', outcomes: ['OUT-06'], status: 'Approved' }
    ],
    // Lifecycle: pinned from Personas & Jobs and the SKL (the SKL stays the SSOT)
    personas: [
      { id: 'P-01', name: 'Senior Consultant', sklRef: 'core:SeniorConsultant' }, { id: 'P-02', name: 'Board Secretary', sklRef: 'core:BoardSecretary' },
      { id: 'P-03', name: 'Chief Risk Officer', sklRef: 'core:ChiefRiskOfficer' }
    ],
    // Persona instances: interviewees and account contacts pinned from Persona Instances (Customer 360), each an instance of a persona model (LO-01).
    personaInstances: [
      { id: 'PI-01', name: 'Senior Consultant, financial services client', persona: 'P-01', kind: 'External', organization: 'Financial services client', role: 'Senior Consultant', segment: 'Mid-market · financial services', source: 'Interview, 14 Nov 2026', status: 'Active', steward: 'Customer 360 steward' },
      { id: 'PI-02', name: 'Senior Consultant, healthcare client', persona: 'P-01', kind: 'External', organization: 'Healthcare client', role: 'Senior Consultant', segment: 'Mid-market · healthcare', source: 'Interview, 18 Nov 2026', status: 'Active', steward: 'Customer 360 steward' },
      { id: 'PI-03', name: 'Board Secretary, manufacturing client', persona: 'P-02', kind: 'External', organization: 'Manufacturing client', role: 'Board Secretary', segment: 'Enterprise · manufacturing', source: 'Interview, 20 Nov 2026', status: 'Active', steward: 'Customer 360 steward' },
      { id: 'PI-04', name: 'Chief Risk Officer, financial services client', persona: '', kind: 'External', organization: 'Financial services client', role: 'Chief Risk Officer', segment: 'Enterprise · financial services', source: 'Account review, 2 Dec 2026', status: 'Draft', steward: 'Customer 360 steward' }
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
    // Outcomes are functional or emotional (LO-03), evidenced by persona instances (LO-04).
    outcomes: [
      { id: 'OUT-01', kind: 'Functional', text: 'Minimize the time to deliver a board-ready risk report', step: 'JS-04', direction: 'Minimize', metric: 'hours', status: 'Approved', evidence: ['PI-01', 'PI-02'] },
      { id: 'OUT-02', kind: 'Functional', text: 'Minimize the likelihood that a finding lacks a standard citation', step: 'JS-03', direction: 'Minimize', metric: 'findings without a citation', status: 'Approved', evidence: ['PI-01'] },
      { id: 'OUT-03', kind: 'Functional', text: 'Minimize inconsistency in risk scores across periods', step: 'JS-02', direction: 'Minimize', metric: 'score variance', status: 'Approved', evidence: ['PI-02'] },
      { id: 'OUT-04', kind: 'Functional', text: 'Minimize the likelihood that a HIGH unmitigated risk misses the CRO', step: 'JS-04', direction: 'Minimize', metric: 'missed escalations', status: 'Approved', evidence: ['PI-01', 'PI-04'] },
      { id: 'OUT-05', kind: 'Functional', text: 'Minimize the pages a director reads to see every risk', step: 'JS-05', direction: 'Minimize', metric: 'pages', status: 'Approved', evidence: ['PI-03'] },
      { id: 'OUT-06', kind: 'Functional', text: 'Minimize unresolved terms in risk findings', step: 'JS-01', direction: 'Minimize', metric: 'unresolved references', status: 'Revise', evidence: ['PI-02'] },
      { id: 'OUT-07', kind: 'Emotional', text: 'Feel confident that no board finding will be challenged for a missing source', step: 'JS-03', direction: 'Increase', metric: '', status: 'Approved', evidence: ['PI-01'] },
      { id: 'OUT-08', kind: 'Emotional', text: 'Avoid feeling exposed when a director questions a risk score', step: 'JS-02', direction: 'Decrease', metric: '', status: 'Approved', evidence: ['PI-02', 'PI-04'] },
      { id: 'OUT-09', kind: 'Emotional', text: 'Feel in control of the board pack the night before the meeting', step: 'JS-05', direction: 'Increase', metric: '', status: 'Proposed', evidence: [] }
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
      { id: 'SN-001', persona: 'P-01', instance: 'PI-01', job: 'JOB-01', step: 'JS-04',
        text: 'When preparing the Q4 board risk report, assess and rank all enterprise risks, so I can present a board-ready risk view with ISO 31000 citations.' },
      { id: 'SN-002', persona: 'P-02', instance: 'PI-03', job: 'JOB-02', step: 'JS-05',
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

    // Strategy pinned from the Business Architecture 2.0 (Atlas demo content, B6); proposed namespace pending BA decision B2 (REA 2.0 §12.3, RE-D15).
    objectives: [
      { id: 'BA-O1', name: 'Launch governed Compass to pilot clients', goal: 'G1, G3', src: 'https://www.insperity.com/resource/business-architecture/objective-O1' },
      { id: 'BA-O2', name: 'Put HR360 on a governed SKL as single source of truth', goal: 'G3, G2', src: 'https://www.insperity.com/resource/business-architecture/objective-O2' },
      { id: 'BA-O3', name: 'Make compliance response faster and fully auditable', goal: 'G2', src: 'https://www.insperity.com/resource/business-architecture/objective-O3' },
      { id: 'BA-O4', name: 'Raise client health and retention', goal: 'G1, G4', src: 'https://www.insperity.com/resource/business-architecture/objective-O4' },
      { id: 'BA-O5', name: 'Measure values and culture without compromising privacy', goal: 'G3', src: 'https://www.insperity.com/resource/business-architecture/objective-O5' },
      { id: 'BA-O6', name: 'Lower cost-to-serve per worksite employee', goal: 'G4', src: 'https://www.insperity.com/resource/business-architecture/objective-O6' }
    ],
    capabilities: [
      { id: 'BA-C1', name: 'Single source of truth for policy', objectives: ['BA-O2', 'BA-O3'], src: 'https://www.insperity.com/resource/business-architecture/capability-C1' },
      { id: 'BA-C2', name: 'Personal-model-driven compliance', objectives: ['BA-O3'], src: 'https://www.insperity.com/resource/business-architecture/capability-C2' },
      { id: 'BA-C3', name: 'On-demand compliance training', objectives: ['BA-O3'], src: 'https://www.insperity.com/resource/business-architecture/capability-C3' },
      { id: 'BA-C4', name: 'Continuous values measurement', objectives: ['BA-O5'], src: 'https://www.insperity.com/resource/business-architecture/capability-C4' },
      { id: 'BA-C5', name: 'Faster, auditable compliance response', objectives: ['BA-O3'], src: 'https://www.insperity.com/resource/business-architecture/capability-C5' },
      { id: 'BA-C6', name: 'Analytics you can trust', objectives: ['BA-O2', 'BA-O4'], src: 'https://www.insperity.com/resource/business-architecture/capability-C6' },
      { id: 'BA-C7', name: 'Governance that scales', objectives: ['BA-O2'], src: 'https://www.insperity.com/resource/business-architecture/capability-C7' },
      { id: 'BA-C8', name: 'Trusted HR assistant (Compass, MTBH-governed)', objectives: ['BA-O1', 'BA-O6'], src: 'https://www.insperity.com/resource/business-architecture/capability-C8' },
      { id: 'BA-C9', name: 'Co-employment tenant isolation', objectives: ['BA-O1'], src: 'https://www.insperity.com/resource/business-architecture/capability-C9' }
    ],
    pins: [
      { id: 'PIN-S01', source: 'Customer 360', repo: 'value-kb', origin: 'Sample model: personas, jobs and outcomes of the Enterprise Risk Assessment sample', at: '2026-12-01T09:00:00Z', contents: '3 personas · 2 jobs · 5 job steps · 9 outcomes · 4 persona instances', hash: 'sample01', study: 'Sample Job Study (illustrative)', by: 'Jeffrey Wallk' },
      { id: 'PIN-BA-01', source: 'Business Architecture', repo: 'business-architecture (bundled)', origin: 'Business Architecture 2.0, section 5 (Atlas demo content, B6)', at: '2026-12-28T09:00:00Z', contents: '6 objectives · 9 capabilities', hash: 'ba20demo', study: '', by: 'Jeffrey Wallk' }
    ],
    // Value gaps of the sample outcomes (illustrative). OUT-08 has none (LO-09).
    valueGaps: [
      { id: 'VG-OUT-01', outcome: 'OUT-01', gap: 3.1, ci: 1.2, significant: true, action: 'Fix', study: 'Sample Job Study (illustrative)', example: false },
      { id: 'VG-OUT-02', outcome: 'OUT-02', gap: 2.4, ci: 1.1, significant: true, action: 'Fix', study: 'Sample Job Study (illustrative)', example: false },
      { id: 'VG-OUT-03', outcome: 'OUT-03', gap: 1.0, ci: 1.3, significant: false, action: 'Innovate', study: 'Sample Job Study (illustrative)', example: false },
      { id: 'VG-OUT-04', outcome: 'OUT-04', gap: 2.0, ci: 1.0, significant: true, action: 'Fix', study: 'Sample Job Study (illustrative)', example: false },
      { id: 'VG-OUT-05', outcome: 'OUT-05', gap: 0.6, ci: 1.2, significant: false, action: 'Innovate', study: 'Sample Job Study (illustrative)', example: false },
      { id: 'VG-OUT-07', outcome: 'OUT-07', gap: 1.8, ci: 1.4, significant: true, action: 'Fix', study: 'Sample Job Study (illustrative)', example: false }
    ],
    // Execution roadmaps (REA 2.0 §12.4). DE-03 has neither a released registry entry nor a proposal (RM-01).
    roadmaps: [
      { id: 'RM-SSOT', name: 'SSOT roadmap', kind: 'SSOT', owner: 'SSOT pillar owners' },
      { id: 'RM-SKL', name: 'SKL update roadmap', kind: 'SKL', owner: 'SKL domain stewards' },
      { id: 'RM-REG', name: 'Registry roadmap', kind: 'Registry', owner: 'Semantic Services registry owner' }
    ],
    ssotRequests: [
      { id: 'SCR-01', name: 'Risk escalation rule for HIGH unmitigated risks', proposed: 'Add the rule that routes a HIGH-rated unmitigated risk to the Chief Risk Officer within one business day.', status: 'Proposed', req: 'FR-RISK-004', roadmap: 'RM-SSOT', wave: 1, owner: 'Risk pillar owner', fulfils: ['FR-RISK-004'], dependsOn: [] }
    ],
    registryProposals: [
      { id: 'RP-01', name: 'Citation Resolver Agent', entry: 'citation-resolver-agent', entryType: 'agent', contract: 'Resolves each risk finding to its ISO 31000 clause; allowed actions: resolve-clause, raise-finding.', status: 'Proposed', roadmap: 'RM-REG', wave: 2, owner: 'Semantic Services registry owner', fulfils: ['DE-02'], dependsOn: [] },
      { id: 'RP-02', name: 'Entity Resolution Service', entry: 'entity-resolution-service', entryType: 'microservice', contract: 'Resolves entity references against the corporate risk ontology before tier assignment.', status: 'Proposed', roadmap: 'RM-REG', wave: 2, owner: 'Semantic Services registry owner', fulfils: ['DE-05'], dependsOn: [] }
    ],
    // Reviews of outcomes and features (REA 2.0 §12.6). Only a person with decision rights approves; an agent recommends (LO-05/LR-03).
    reviews: [
      { id: 'RV-01', of: 'OUT-01', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-02T15:00:00Z', note: 'Confirmed in the Q4 planning review.' },
      { id: 'RV-02', of: 'OUT-02', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-02T15:05:00Z', note: '' },
      { id: 'RV-03', of: 'OUT-03', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-02T15:10:00Z', note: '' },
      { id: 'RV-04', of: 'OUT-04', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-02T15:15:00Z', note: '' },
      { id: 'RV-05', of: 'OUT-05', decision: 'Approved', reviewer: 'Corporate Secretary', kind: 'Human', rights: 'Outcome owner', at: '2026-12-03T10:00:00Z', note: '' },
      { id: 'RV-06', of: 'OUT-06', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-02T15:20:00Z', note: '' },
      { id: 'RV-07', of: 'OUT-07', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-03T10:05:00Z', note: '' },
      { id: 'RV-08', of: 'OUT-08', decision: 'Approved', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-03T10:10:00Z', note: '' },
      { id: 'RV-09', of: 'FT-01', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:00:00Z', note: '' },
      { id: 'RV-10', of: 'FT-01.1', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:05:00Z', note: '' },
      { id: 'RV-11', of: 'FT-02', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:10:00Z', note: '' },
      { id: 'RV-12', of: 'FT-02.1', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:15:00Z', note: '' },
      { id: 'RV-13', of: 'FT-03', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:20:00Z', note: '' },
      { id: 'RV-14', of: 'FT-03.1', decision: 'Approved', reviewer: 'review-preparation-agent', kind: 'Agent', rights: '', at: '2026-12-05T08:00:00Z', note: 'Recommended approve; recorded as an approval in error.' },
      { id: 'RV-15', of: 'FT-04', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:25:00Z', note: '' },
      { id: 'RV-16', of: 'FT-05', decision: 'Approved', reviewer: 'Risk analytics lead', kind: 'Human', rights: 'Product owner', at: '2026-12-04T09:30:00Z', note: '' },
      { id: 'RV-17', of: 'OUT-06', decision: 'Revise', reviewer: 'Chief Risk Officer', kind: 'Human', rights: 'Outcome owner', at: '2026-12-09T14:00:00Z', note: 'Say which terms count: SKL concepts only, or source-system codes too?' }
    ],
    // Suspect links: OUT-06 went back for revision after FT-05 was approved (LX-02).
    suspects: [{ id: 'SL-01', up: 'OUT-06', down: 'FT-05', cause: 'CR-001', status: 'Suspect', clearedBy: '', note: 'OUT-06 sent back for revision on 9 Dec 2026, after FT-05 was approved on 4 Dec 2026.' }],
    results: [], runtimeFindings: [], builds: {}, baselines: [], dispositions: {}, extensionRequests: [],
    changes: [{ id: 'CR-001', at: '2026-12-09T14:00:00Z', op: 'review', target: 'OUT-06', note: 'Outcome OUT-06 sent back for revision (RV-17). Downstream link to FT-05 flagged suspect (SL-01).', by: 'Chief Risk Officer' }],
    gates: { G1: 'In progress', G2: 'Not started', G3: 'Not started', G4: 'Not started' },
    decisions: {}
  };

  // REA 2.0 links on the sample's existing elements: strategy, policy and mappings at each level, and registry
  // entries. Seeded defects for the level checks: OUT-04 and OUT-05 conflict with no resolution (LO-07), FT-04 does
  // not carry POL-03 from OUT-01 (LR-07), OUT-08 has no value gap (LO-09) and DE-03 has no registry entry (RM-01).
  var LEVELS2 = {
    outcomes: { 'OUT-01': { objectives: ['BA-O3'], policies: ['POL-03'] }, 'OUT-02': { objectives: ['BA-O3'], policies: ['POL-02'], contributesTo: ['OUT-07'] },
      'OUT-03': { objectives: ['BA-O2'] }, 'OUT-04': { objectives: ['BA-O3'], dependsOn: ['OUT-03'], conflictsWith: ['OUT-05'] },
      'OUT-05': { objectives: ['BA-O3'], policies: ['POL-01'], conflictsWith: ['OUT-04'] }, 'OUT-06': { objectives: ['BA-O2'] },
      'OUT-07': { objectives: ['BA-O3'] }, 'OUT-08': { objectives: ['BA-O4'] }, 'OUT-09': { refines: ['OUT-05'] } },
    features: { 'FT-01': { capabilities: ['BA-C6'] }, 'FT-02': { capabilities: ['BA-C1'], policies: ['POL-02'] }, 'FT-02.1': { policies: ['POL-02'] },
      'FT-03': { capabilities: ['BA-C5'], policies: ['POL-01'], dependsOn: ['FT-01'] }, 'FT-03.1': { policies: ['POL-01'] },
      'FT-04': { capabilities: ['BA-C5'] }, 'FT-05': { capabilities: ['BA-C1'] } },
    policies: { 'POL-01': { kind: 'Internal policy' }, 'POL-02': { kind: 'Standard' }, 'POL-03': { kind: 'Standard' } },
    des: { 'DE-01': { registryEntry: 'risk-scoring-service', registryStatus: 'Released' }, 'DE-04': { registryEntry: 'delivery-monitor', registryStatus: 'Released' },
      'DE-02': { registryEntry: 'citation-resolver-agent', registryStatus: 'Planned' }, 'DE-05': { registryEntry: 'entity-resolution-service', registryStatus: 'Planned' } }
  };
  function applyLevels(m, onlyEmpty) {
    Object.keys(LEVELS2).forEach(function (k) {
      (m[k] || []).forEach(function (x) { var add = LEVELS2[k][x.id]; if (!add) return;
        Object.keys(add).forEach(function (f) { var empty = x[f] == null || x[f] === '' || (Array.isArray(x[f]) && !x[f].length); if (!onlyEmpty || empty) x[f] = clone(add[f]); }); });
    });
    return m;
  }
  var KEY = 're-model-v2';
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  applyLevels(SEED, false);
  var ARRAYS = ['portfolios', 'initiatives', 'projects', 'features', 'personas', 'personaInstances', 'jobs', 'jobSteps', 'outcomes', 'domains', 'vocabularies', 'policies', 'ssot',
    'needs', 'reqs', 'ucas', 'acs', 'dps', 'pvs', 'des', 'ifs', 'results', 'runtimeFindings', 'baselines', 'changes', 'extensionRequests', 'reviews', 'suspects',
    'scores', 'valueGaps', 'demand', 'pins', 'checkRuns', 'checkFindings', 'generated',
    'objectives', 'capabilities', 'roadmaps', 'ssotRequests', 'registryProposals'];
  var LINKS = ['refines', 'dependsOn', 'conflictsWith', 'contributesTo', 'objectives', 'policies'];
  function norm(m) {
    ARRAYS.forEach(function (k) { if (!Array.isArray(m[k])) m[k] = []; });
    ['dispositions', 'gates', 'decisions', 'builds'].forEach(function (k) { if (!m[k] || typeof m[k] !== 'object') m[k] = {}; });
    m.meta = m.meta || {}; m.skl = m.skl || { snapshot: '', concepts: [], deprecated: {} };
    m.reqs.forEach(function (r) { r.criteria = r.criteria || []; r.dps = r.dps || []; r.policies = r.policies || []; r.ucas = r.ucas || []; r.dependsOn = r.dependsOn || []; r.form = r.form || {}; });
    m.des.forEach(function (e) { e.dps = e.dps || []; }); m.pvs.forEach(function (p) { p.dps = p.dps || []; }); m.ifs.forEach(function (i) { i.concepts = i.concepts || []; });
    m.features.forEach(function (f) { f.outcomes = f.outcomes || []; LINKS.concat(['capabilities']).forEach(function (k) { if (k !== 'refines') f[k] = f[k] || []; }); });
    m.outcomes.forEach(function (o) { o.evidence = o.evidence || []; LINKS.forEach(function (k) { o[k] = o[k] || []; }); });
    m.reqs.forEach(function (r) { r.conflictsWith = r.conflictsWith || []; });
    m.capabilities.forEach(function (c) { c.objectives = c.objectives || []; });
    ['extensionRequests', 'ssotRequests', 'registryProposals'].forEach(function (k) { m[k].forEach(function (x) { x.fulfils = x.fulfils || []; x.dependsOn = x.dependsOn || []; }); });
    return m;
  }
  // A browser copy saved before workbench 1.6.0 has no lineage records. When it is still the sample model,
  // add the sample's lineage records (REA v1.2) without touching anything the user changed.
  function upgrade(m) {
    if (m.meta && m.meta.lineageUpgraded) return m;
    if ((m.meta || {}).model !== SEED.meta.model) return m;
    var S = SEED;
    ['personaInstances', 'reviews', 'suspects'].forEach(function (k) { if (!m[k] || !m[k].length) m[k] = clone(S[k]); });
    m.outcomes.forEach(function (o) { var x = S.outcomes.find(function (y) { return y.id === o.id; }); if (x) ['kind', 'status', 'evidence'].forEach(function (k) { if (o[k] == null) o[k] = clone(x[k]); }); });
    S.outcomes.forEach(function (x) { if (!m.outcomes.some(function (o) { return o.id === x.id; })) m.outcomes.push(clone(x)); });
    m.features.forEach(function (f) { var x = S.features.find(function (y) { return y.id === f.id; }); if (x) ['outcomes', 'status', 'generatedBy'].forEach(function (k) { if (f[k] == null && x[k] != null) f[k] = clone(x[k]); }); });
    m.needs.forEach(function (n) { var x = S.needs.find(function (y) { return y.id === n.id; }); if (x && !n.instance) n.instance = x.instance; });
    m.initiatives.forEach(function (i) { var x = S.initiatives.find(function (y) { return y.id === i.id; }); if (x) i.outcomes = Array.from(new Set((i.outcomes || []).concat(x.outcomes))); });
    if (!m.changes.some(function (c) { return c.id === 'CR-001' && c.target === 'OUT-06'; })) m.suspects.forEach(function (sl) { if (sl.id === 'SL-01') sl.cause = ''; });
    if (!m.meta.ssotSnapshot) m.meta.ssotSnapshot = S.meta.ssotSnapshot;
    m.meta.lineageUpgraded = '1.6.0';
    return m;
  }
  // A browser copy of the sample saved before workbench 2.0 gets the REA 2.0 records: strategy, value gaps, pins,
  // roadmaps, and the level links on its elements, without touching anything the user changed.
  function upgrade2(m) {
    if (m.meta && m.meta.levelsUpgraded) return m;
    if ((m.meta || {}).model !== SEED.meta.model) return m;
    ['objectives', 'capabilities', 'roadmaps', 'ssotRequests', 'registryProposals', 'valueGaps'].forEach(function (k) { if (!m[k] || !m[k].length) m[k] = clone(SEED[k]); });
    m.pins = m.pins || []; SEED.pins.forEach(function (p) { if (!m.pins.some(function (x) { return x.id === p.id; })) m.pins.push(clone(p)); });
    applyLevels(m, true);
    m.meta.levelsUpgraded = '2.0.0';
    return m;
  }
  // 2.1: persona instances carry kind, organization, role, segment, evidence, status and steward (Persona Registry).
  // A sample copy saved earlier had the evidence in 'segment'; move it, without touching instances the user added.
  function upgrade3(m) {
    if (m.meta && m.meta.personasUpgraded) return m;
    if ((m.meta || {}).model === SEED.meta.model) {
      m.personaInstances.forEach(function (pi) {
        var x = SEED.personaInstances.find(function (y) { return y.id === pi.id; }); if (!x) return;
        if (pi.segment && /^(Interview|Account review)/.test(pi.segment) && (!pi.source || /Customer 360\)$/.test(pi.source))) { pi.source = pi.segment; pi.segment = ''; }
        ['kind', 'organization', 'role', 'segment', 'status', 'steward'].forEach(function (k) { if (!pi[k]) pi[k] = x[k]; });
      });
    }
    m.meta.personasUpgraded = '2.1.0';
    return m;
  }
  // An empty REG: no sample elements, only the structures every REG has (SKL snapshot reference, the three execution
  // roadmaps, governance gates and decisions). Strategy and Customer 360 are then pinned into it.
  var KEEP = ['roadmaps'];
  function blank() {
    var m = norm(clone(SEED));
    ARRAYS.forEach(function (k) { if (KEEP.indexOf(k) < 0) m[k] = []; });
    m.dispositions = {}; m.builds = {};
    m.skl = { snapshot: '', concepts: [], deprecated: {} };
    m.meta = { model: 'REG', domain: '', scenario: '', seededFrom: 'Empty REG (RE Workbench 2.1.0)', ssotSnapshot: SEED.meta.ssotSnapshot, lineageUpgraded: '1.6.0', levelsUpgraded: '2.0.0', personasUpgraded: '2.1.0', created: new Date().toISOString() };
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
    // 2.2: the workbench never loads the sample model by itself. With nothing pulled from GraphDB yet, the model is an
    // empty REG; a browser copy of the sample left by an earlier release is set aside unless it came from GraphDB.
    load: function () {
      try {
        var s = localStorage.getItem(KEY);
        if (s) {
          var m = JSON.parse(s), fromGraph = localStorage.getItem(KEY + '-source') === 'graphdb';
          if (((m || {}).meta || {}).model === SEED.meta.model && !fromGraph) { localStorage.setItem(KEY + '-sample-set-aside', s); localStorage.removeItem(KEY); return blank(); }
          return norm(upgrade3(norm(upgrade2(norm(upgrade(norm(m)))))));
        }
      } catch (e) {}
      return blank();
    },
    // Saves to the REG when connected (only the triples that changed), and always to the browser cache.
    save: function (m) {
      cache(m);
      if (graphMode()) { latest = clone(m); clearTimeout(pushTimer); pushTimer = setTimeout(runPush, 250); }
    },
    blank: blank,
    isSample: function (m) { return ((m || {}).meta || {}).model === SEED.meta.model; },
    reset: function () { try { localStorage.removeItem(KEY); localStorage.removeItem(KEY + '-source'); } catch (e) {} return blank(); },
    canReset: function () { return !graphMode(); },
    busy: function () { return pushing || !!latest; },
    // Re-reads the REG from GraphDB into the cache, then tells the page to re-render.
    pull: function () {
      if (!window.REG) return Promise.resolve(null);
      return window.REG.pull().then(function (m) {
        if (m) { cache(norm(m)); try { localStorage.setItem(KEY + '-source', 'graphdb'); } catch (e) {} notify(); }
        else if (window.REG.status().empty) { var b = blank(); cache(b); try { localStorage.setItem(KEY + '-source', 'graphdb'); } catch (e) {} notify(); }
        return m; });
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
