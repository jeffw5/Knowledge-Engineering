/* Showcase REG content (synthetic). Run in a workbench page after the Customer Evidence Pin and the Business Architecture pin:
   it adds the requirement and specification levels on top of the pinned outcomes, with mappings at each level, reviews,
   execution roadmaps and a few deliberate defects so the level checks have something to find.
   Pinned ids it relies on: persona types P2 (Finance Leader) and P3 (HR Leader); persona instances VOC-0001 to VOC-0003;
   jobs J01, J02, J06; outcomes O003, O004, O006, O012, O013, O047, O048; objectives BA-O*; capabilities BA-C*.

   SHOWCASE_REG builds a clean model, so baseline 1.0.0 can be frozen on it. SHOWCASE_DEFECTS then adds the work done
   since that baseline, which carries the deliberate defects (each one is listed in data/showcase/README.md):
     LO-07  O006 conflicts with O003 and no resolution is recorded
     LR-01  FT-04 addresses no outcome
     LR-03  FT-02.1 was approved by an agent, not a person with decision rights
     LS-06  FR-TAX-002 and FR-PAY-004 have no acceptance criterion (FR-PAY-004, a Draft, also conflicts with FR-PAY-002)
     RM-01  DE-03 has neither a registry entry nor a registry proposal
     LS-06  interface IF-03: producer and consumer shapes differ */
window.SHOWCASE_REG = function (m) {
  var at = function (d, t) { return '2026-12-' + d + 'T' + (t || '15:00') + ':00Z'; };
  m.meta = Object.assign(m.meta || {}, { model: 'PEO payroll and benefits showcase (synthetic)', persona: 'Finance Leader and HR Leader', domain: 'Payroll and benefits',
    scenario: 'Payroll change cutoff, multi-state tax set-up, benefits deductions', seededFrom: 'data/showcase (RE Workbench 2.7.0)', showcase: 'true' });
  var C = [['skl:PayChange', 'Pay change'], ['skl:PayrollCutoff', 'Payroll cutoff'], ['skl:FundingDeadline', 'Funding deadline'], ['skl:PayrollFundingAlert', 'Payroll funding alert'],
    ['skl:TaxJurisdiction', 'Tax jurisdiction'], ['skl:TaxRegistration', 'Tax registration'], ['skl:TaxDeposit', 'Payroll tax deposit'], ['skl:AgencyDueDate', 'Agency due date'],
    ['skl:BenefitElection', 'Benefit election'], ['skl:PayrollDeduction', 'Payroll deduction'], ['skl:EnrollmentWindow', 'Enrollment window'], ['skl:EnrollmentReminder', 'Enrollment reminder']];
  m.skl = m.skl || { concepts: [], deprecated: {} };
  C.forEach(function (c) { if (!m.skl.concepts.some(function (x) { return x[0] === c[0]; })) m.skl.concepts.push(c); });
  m.skl.snapshot = '2026.12.2-showcase';
  function put(k, list) { m[k] = (m[k] || []).filter(function (x) { return !list.some(function (y) { return y.id === x.id; }); }).concat(list); }
  function set(k, id, add) { var x = (m[k] || []).find(function (e) { return e.id === id; }); if (x) Object.assign(x, add); return x; }

  put('domains', [{ id: 'DOM-01', name: 'Payroll and tax', sklRef: 'skl:PayrollDomain' }, { id: 'DOM-02', name: 'Benefits administration', sklRef: 'skl:BenefitsDomain' }]);
  put('vocabularies', [{ id: 'VOC-01', name: 'Payroll vocabulary', domain: 'DOM-01', sklRef: 'skl:PayrollVocabulary', version: '2026.12.2', repository: 'skl-core-domain' },
    { id: 'VOC-02', name: 'Benefits vocabulary', domain: 'DOM-02', sklRef: 'skl:BenefitsVocabulary', version: '2026.12.2', repository: 'skl-core-domain' }]);
  put('policies', [
    { id: 'POL-01', name: 'Payroll change cutoff', kind: 'Internal policy', text: 'Pay changes are accepted until 2 business days before the pay date; later changes need an approved override.', source: 'Payroll operations policy PO-7', sklRef: 'skl:PayrollCutoffPolicy' },
    { id: 'POL-02', name: 'State tax registration before first payroll', kind: 'Regulation', text: 'An employer registers for withholding and unemployment tax in a state before paying wages there.', source: 'State withholding statutes (summary)', sklRef: 'skl:StateTaxRegistrationRule' },
    { id: 'POL-03', name: 'Deductions match elected coverage', kind: 'Standard', text: 'Pre-tax payroll deductions equal the employee contribution for the coverage elected.', source: 'Benefits administration standard BA-2', sklRef: 'skl:DeductionMatchStandard' }]);
  put('ssot', [{ id: 'SSOT-01', subject: 'Payroll cutoff (2 business days before pay date)', authority: 'skl:PayrollCutoffPolicy', repository: 'skl-core-domain', steward: 'Payroll operations' },
    { id: 'SSOT-02', subject: 'Funding alert lead time (PT24H)', authority: 'skl:PayrollFundingAlert', repository: 'skl-core-domain', steward: 'Treasury' }]);

  // outcome level: mappings to strategy and policy, and between outcomes (O006 ↔ O003 left unresolved: LO-07; an earlier
  // cutoff that stops late changes squeezes the time left to fund payroll)
  [['O003', { objectives: ['BA-O4'], policies: ['POL-01'], status: 'Approved' }], ['O004', { objectives: ['BA-O4'], dependsOn: ['O003'] }],
   ['O006', { objectives: ['BA-O4'], status: 'Approved' }], ['O012', { objectives: ['BA-O3'], policies: ['POL-02'], status: 'Approved' }],
   ['O013', { objectives: ['BA-O3'], contributesTo: ['O012'], status: 'Approved' }], ['O047', { objectives: ['BA-O6'], policies: ['POL-03'], status: 'Approved' }],
   ['O048', { objectives: ['BA-O4'], refines: [], status: 'Approved' }]].forEach(function (x) { set('outcomes', x[0], x[1]); });

  put('portfolios', [{ id: 'PF-01', name: 'Client service operations', owner: 'Service operations leadership' }]);
  put('initiatives', [{ id: 'IN-01', name: 'Payroll and benefits right the first time', portfolio: 'PF-01', outcomes: ['O003', 'O006', 'O012', 'O013', 'O047', 'O048'], owner: 'VP Payroll Services', status: 'Active' }]);
  put('projects', [{ id: 'PRJ-01', name: 'Cutoff, tax set-up and deduction matching (2027 Q1)', initiative: 'IN-01', owner: 'Payroll product owner', status: 'Active' }]);

  // requirement level: features and sub-features, mapped to outcomes, capabilities, policies and each other
  put('features', [
    { id: 'FT-01', name: 'Payroll change cutoff guard', project: 'PRJ-01', outcomes: ['O003', 'O006'], status: 'Approved', capabilities: ['BA-C5'], objectives: ['BA-O4'], policies: ['POL-01'] },
    { id: 'FT-01.1', name: 'Self-service pay change intake', parent: 'FT-01', outcomes: ['O003'], status: 'Approved', policies: ['POL-01'] },
    { id: 'FT-01.2', name: 'Funding deadline alerting', parent: 'FT-01', outcomes: ['O006'], status: 'Approved' },
    { id: 'FT-02', name: 'Multi-state tax account assistant', project: 'PRJ-01', outcomes: ['O012', 'O013'], status: 'Approved', capabilities: ['BA-C1'], objectives: ['BA-O3'], policies: ['POL-02'] },
    { id: 'FT-02.1', name: 'Registration checklist by jurisdiction', parent: 'FT-02', outcomes: ['O012'], status: 'Approved', policies: ['POL-02'], generatedBy: 'decomposition-agent@0.1.0' },
    { id: 'FT-03', name: 'Benefit deduction reconciliation', project: 'PRJ-01', outcomes: ['O047', 'O048'], status: 'Approved', capabilities: ['BA-C6'], objectives: ['BA-O6'], policies: ['POL-03'], dependsOn: ['FT-01'] },
    { id: 'FT-03.1', name: 'Enrollment window reminders', parent: 'FT-03', outcomes: ['O048'], status: 'Approved', contributesTo: ['FT-03'] }]);
  put('needs', [
    { id: 'SN-001', persona: 'P2', instance: 'VOC-0001', job: 'J01', step: 'J01-S03', text: 'When raises and terminations arrive the day before payroll, lock in every pay change on time, so no one is paid wrong or late.' },
    { id: 'SN-002', persona: 'P2', instance: 'VOC-0003', job: 'J02', step: 'J02-S02', text: 'When we hire in a new state, know every registration we need before the first payroll, so no notice or penalty arrives later.' },
    { id: 'SN-003', persona: 'P3', instance: 'VOC-0002', job: 'J06', step: 'J06-S04', text: 'When enrollment opens, make sure each employee enrolls in time and the deduction matches what they chose.' }]);

  // specification level: shall-statements (SysML v2 requirement definitions) and the design that satisfies them
  put('acs', [
    { id: 'AC-001', method: 'Test', text: 'A pay change submitted after the cutoff without an override is rejected; with an approved override it is accepted and logged.' },
    { id: 'AC-002', method: 'Demonstration', text: 'In 20 consecutive pay periods an unfunded payroll raises an alert at least 24 hours before the bank funding deadline.' },
    { id: 'AC-003', method: 'Inspection', text: 'Every stored pay change carries its effective date and submitter.' },
    { id: 'AC-004', method: 'Test', text: 'For each of 10 sample jurisdictions the checklist lists every registration the jurisdiction requires.' },
    { id: 'AC-005', method: 'Test', text: 'SPARQL ASK: no employee has a deduction that differs from elected coverage after one payroll cycle.' },
    { id: 'AC-006', method: 'Test', text: 'Each eligible employee receives a reminder 7 or more days before the enrollment window closes.' },
    { id: 'AC-007', method: 'Test', text: 'For a year of agency due dates, every scheduled deposit date is 2 or more business days before its due date.' }]);
  put('dps', [{ id: 'DP-01', name: 'Pay change cutoff rule' }, { id: 'DP-02', name: 'Funding deadline alert window' }, { id: 'DP-03', name: 'Jurisdiction registration matrix' },
    { id: 'DP-04', name: 'Deduction-to-election match rule' }, { id: 'DP-05', name: 'Enrollment reminder schedule' }, { id: 'DP-06', name: 'Pay change audit record' },
    { id: 'DP-07', name: 'Alert quiet hours' }, { id: 'DP-08', name: 'Deposit scheduling rule' }]);
  put('pvs', [{ id: 'PV-01', name: 'SHACL shape PayChangeShape with cutoff and override checks', dps: ['DP-01'] }, { id: 'PV-02', name: 'Scheduler rule with req:timeout PT24H before the funding deadline', dps: ['DP-02'] },
    { id: 'PV-03', name: 'Jurisdiction lookup over the tax registration taxonomy', dps: ['DP-03'] }, { id: 'PV-04', name: 'Nightly match of deductions to elections', dps: ['DP-04'] },
    { id: 'PV-05', name: 'Reminder calendar per enrollment window', dps: ['DP-05'] }, { id: 'PV-06', name: 'Append-only pay change log', dps: ['DP-06'] },
    { id: 'PV-07', name: 'Business-hours calendar on alerts', dps: ['DP-07'] }, { id: 'PV-08', name: 'Agency due-date calendar with a 2-day lead', dps: ['DP-08'] }]);
  put('des', [
    { id: 'DE-01', feature: 'FT-01.1', name: 'Pay Change Intake Service', kind: 'service', dps: ['DP-01', 'DP-06'], registryEntry: 'pay-change-intake-service', registryStatus: 'Released' },
    { id: 'DE-02', feature: 'FT-01.2', name: 'Funding Monitor', kind: 'service', dps: ['DP-02', 'DP-07'], registryEntry: 'funding-monitor', registryStatus: 'Planned' },
    { id: 'DE-03', feature: 'FT-02.1', name: 'Tax Registration Assistant', kind: 'agent', dps: ['DP-03', 'DP-08'], registryEntry: 'tax-registration-assistant', registryStatus: 'Released' },
    { id: 'DE-04', feature: 'FT-03', name: 'Deduction Reconciliation Service', kind: 'service', dps: ['DP-04'], registryEntry: 'deduction-reconciliation-service', registryStatus: 'Planned' },
    { id: 'DE-05', feature: 'FT-03.1', name: 'Enrollment Reminder Agent', kind: 'agent', dps: ['DP-05'], registryEntry: 'enrollment-reminder-agent', registryStatus: 'Planned' }]);
  put('ifs', [
    { id: 'IF-01', name: 'Accepted pay changes', from: 'DE-01', to: 'DE-02', concepts: ['skl:PayChange', 'skl:PayrollCutoff'], producer: 'shp:PayChangeShape@1', consumer: 'shp:PayChangeShape@1' },
    { id: 'IF-02', name: 'Elected coverage and deductions', from: 'DE-04', to: 'DE-05', concepts: ['skl:BenefitElection', 'skl:PayrollDeduction'], producer: 'shp:ElectionShape@1', consumer: 'shp:ElectionShape@1' },
    { id: 'IF-03', name: 'Registration status', from: 'DE-03', to: 'DE-02', concepts: ['skl:TaxRegistration'], producer: 'shp:RegistrationShape@1', consumer: 'shp:RegistrationShape@1' }]);
  put('ucas', [
    { id: 'UC-01', type: 'Missing', text: 'No funding alert before the deadline: escalate to payroll operations and hold release.', timeout: 'PT24H', rule: 'TMP-101', allocatedTo: 'DE-02' },
    { id: 'UC-02', type: 'Hazardous', text: 'A late override applied without an approver identity: block the change and log it.', rule: 'UCA-102', allocatedTo: 'DE-01' }]);
  put('reqs', [
    { id: 'FR-PAY-001', feature: 'FT-01.1', outcome: 'O003', policies: ['POL-01'], cls: 'FunctionalRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
      statement: 'The pay change intake service shall reject a pay change submitted after the payroll cutoff unless an approver overrides it.',
      rationale: 'Late changes are the main cause of wrong pay in VOC-0001; the cutoff is set by policy POL-01.',
      form: { s: 'skl:PayChange', m: 'shall', p: 'rejectedAfter', o: 'skl:PayrollCutoff', cond: 'unless an approved override exists' }, criteria: ['AC-001'], dps: ['DP-01'], ucas: ['UC-02'] },
    { id: 'FR-PAY-002', feature: 'FT-01.2', outcome: 'O006', policies: [], cls: 'NonFunctionalRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'Profit', need: 'SN-001',
      statement: 'The funding monitor shall alert the finance leader at least 24 hours before the bank funding deadline when a payroll is not funded.',
      rationale: 'Employees are paid late when funding misses the bank cutoff (O006).',
      form: { s: 'skl:PayrollFundingAlert', m: 'shall', p: 'sentBefore', o: 'skl:FundingDeadline', bound: { op: '>=', val: 24, unit: 'h' } }, criteria: ['AC-002'], dps: ['DP-02'], ucas: ['UC-01'] },
    { id: 'FR-PAY-003', feature: 'FT-01.1', outcome: 'O003', policies: [], cls: 'FunctionalRequirement', priority: 'Should', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-001',
      statement: 'The pay change intake service shall record every pay change with its effective date and submitter.',
      rationale: 'Who changed what, effective when, is the evidence asked for when pay is disputed.',
      form: { s: 'skl:PayChange', m: 'shall', p: 'recordedWith', o: '', cond: 'effective date and submitter' }, criteria: ['AC-003'], dps: ['DP-06'], dependsOn: ['FR-PAY-001'] },
    { id: 'FR-TAX-001', feature: 'FT-02.1', outcome: 'O012', policies: ['POL-02'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'Planet', need: 'SN-002',
      statement: 'The tax registration assistant shall list every state and local registration a jurisdiction requires before the first payroll there.',
      rationale: 'A missed registration surfaces months later as an agency notice (VOC-0003).',
      form: { s: 'skl:TaxJurisdiction', m: 'shall', p: 'listsRegistration', o: 'skl:TaxRegistration', cond: 'before the first payroll' }, criteria: ['AC-004'], dps: ['DP-03'] },
    { id: 'FR-TAX-002', feature: 'FT-02', outcome: 'O013', policies: ['POL-02'], cls: 'ComplianceRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'Planet', need: 'SN-002',
      statement: 'The tax account assistant shall schedule each payroll tax deposit no later than 2 business days before the agency due date.',
      rationale: 'Late or underpaid deposits carry penalties (O013).',
      form: { s: 'skl:TaxDeposit', m: 'shall', p: 'scheduledBefore', o: 'skl:AgencyDueDate', bound: { op: '>=', val: 2, unit: 'business days' } }, criteria: ['AC-007'], dps: ['DP-08'] },
    { id: 'FR-BEN-001', feature: 'FT-03', outcome: 'O047', policies: ['POL-03'], cls: 'ControlRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-003',
      statement: 'The deduction reconciliation service shall flag every employee whose payroll deduction differs from elected coverage within one payroll cycle.',
      rationale: 'Mismatched deductions are found today only when the carrier invoice is reconciled (VOC-0002).',
      form: { s: 'skl:PayrollDeduction', m: 'shall', p: 'matches', o: 'skl:BenefitElection', cond: 'within one payroll cycle' }, criteria: ['AC-005'], dps: ['DP-04'] },
    { id: 'FR-BEN-002', feature: 'FT-03.1', outcome: 'O048', policies: [], cls: 'FunctionalRequirement', priority: 'Must', status: 'Active', version: '1.0.0', rv: 'People', need: 'SN-003',
      statement: 'The enrollment reminder agent shall notify each eligible employee at least 7 days before their enrollment window closes.',
      rationale: 'Missed enrollment windows leave employees without coverage for a year (O048).',
      form: { s: 'skl:EnrollmentReminder', m: 'shall', p: 'sentBefore', o: 'skl:EnrollmentWindow', bound: { op: '>=', val: 7, unit: 'days' } }, criteria: ['AC-006'], dps: ['DP-05'], dependsOn: ['FR-BEN-001'] }]);

  // reviews: outcomes and features approved by people with decision rights; FT-02.1 approved by an agent (LR-03)
  var rv = [], n = 900;
  ['O003', 'O006', 'O012', 'O013', 'O047', 'O048'].forEach(function (o, i) { rv.push({ id: 'RV-' + (n + i), of: o, decision: 'Approved', reviewer: o < 'O040' ? 'Payroll product owner' : 'Benefits product owner', kind: 'Human', rights: 'Outcome owner', at: at('20', '10:' + (10 + i)), note: '' }); });
  ['FT-01', 'FT-01.1', 'FT-01.2', 'FT-02', 'FT-02.1', 'FT-03', 'FT-03.1'].forEach(function (f, i) { rv.push({ id: 'RV-' + (n + 20 + i), of: f, decision: 'Approved', reviewer: 'Payroll product owner', kind: 'Human', rights: 'Product owner', at: at('21', '09:' + (10 + i)), note: '' }); });
  put('reviews', rv);

  // execution roadmaps (REA 2.0 §12.4)
  put('roadmaps', [{ id: 'RM-SSOT', name: 'SSOT roadmap', kind: 'SSOT', owner: 'SSOT pillar owners' }, { id: 'RM-SKL', name: 'SKL update roadmap', kind: 'SKL', owner: 'SKL domain stewards' },
    { id: 'RM-REG', name: 'Registry roadmap', kind: 'Registry', owner: 'Semantic Services registry owner' }]);
  put('ssotRequests', [{ id: 'SCR-01', name: 'Late pay change override rule', proposed: 'Add the rule that a pay change after the cutoff needs an approver with payroll decision rights.', status: 'Proposed', req: 'FR-PAY-001', roadmap: 'RM-SSOT', wave: 1, owner: 'Payroll pillar owner', fulfils: ['FR-PAY-001'], dependsOn: [] }]);
  put('registryProposals', [{ id: 'RP-01', name: 'Funding Monitor', entry: 'funding-monitor', entryType: 'microservice', contract: 'Watches payroll funding against the bank deadline and alerts 24 hours before; allowed actions: raise-alert, hold-release.', status: 'Proposed', roadmap: 'RM-REG', wave: 1, owner: 'Semantic Services registry owner', fulfils: ['DE-02'], dependsOn: [] },
    { id: 'RP-03', name: 'Deduction Reconciliation Service', entry: 'deduction-reconciliation-service', entryType: 'microservice', contract: 'Matches payroll deductions to benefit elections each cycle; allowed actions: raise-finding.', status: 'Proposed', roadmap: 'RM-REG', wave: 2, owner: 'Semantic Services registry owner', fulfils: ['DE-04'], dependsOn: [] },
    { id: 'RP-02', name: 'Enrollment Reminder Agent', entry: 'enrollment-reminder-agent', entryType: 'agent', contract: 'Notifies eligible employees before their enrollment window closes; allowed actions: send-reminder.', status: 'Proposed', roadmap: 'RM-REG', wave: 2, owner: 'Semantic Services registry owner', fulfils: ['DE-05'], dependsOn: ['RP-01'] }]);
  put('extensionRequests', [{ id: 'SKL-UPD-01', term: 'skl:PayrollFundingAlert', proposed: 'Add Payroll funding alert to the payroll vocabulary', status: 'Proposed', roadmap: 'RM-SKL', wave: 1, owner: 'Payroll domain steward', fulfils: ['FR-PAY-002'] }]);
  m.gates = Object.assign(m.gates || {}, { G1: 'Passed', G2: 'In progress', G3: 'Not started', G4: 'Not started' });
  if (window.REM) window.REM.log(m, 'showcase', 'REG', 'Loaded the payroll and benefits showcase (synthetic): features, shall-statements, design records and mappings on top of the pinned outcomes.');
  return m;
};

// FR-PAY-004 arrives with the release 1.1 work (no acceptance criterion; a Draft that conflicts with FR-PAY-002)
window.SHOWCASE_FR_PAY_004 = { id: 'FR-PAY-004', feature: 'FT-01.2', outcome: 'O006', policies: [], cls: 'NonFunctionalRequirement', priority: 'Could', status: 'Draft', version: '0.1.0', rv: 'People', need: 'SN-001',
      statement: 'The funding monitor shall send no alert outside business hours.',
      rationale: 'Finance leaders asked for quiet evenings; this conflicts with the 24-hour alert when the deadline falls on a Monday.',
      form: { s: 'skl:PayrollFundingAlert', m: 'shall not', p: 'sentOutside', o: '', cond: 'business hours' }, criteria: [], dps: ['DP-07'], conflictsWith: ['FR-PAY-002'] };

// Work done since baseline 1.0.0 (release 1.1 in progress). Each change carries one deliberate defect for the checks to find.
window.SHOWCASE_DEFECTS = function (m) {
  function find(k, id) { return (m[k] || []).find(function (x) { return x.id === id; }); }
  var at = '2026-12-28T10:00:00Z';
  find('outcomes', 'O006').conflictsWith = ['O003'];                                                   // LO-07
  m.features.push({ id: 'FT-04', name: 'Payroll analytics dashboard', project: 'PRJ-01', outcomes: [], status: 'Proposed', capabilities: ['BA-C6'] });   // LR-01
  m.reviews = m.reviews.filter(function (r) { return r.of !== 'FT-02.1'; });                           // LR-03: only an agent's approval
  m.reviews.push({ id: 'RV-930', of: 'FT-02.1', decision: 'Approved', reviewer: 'review-preparation-agent', kind: 'Agent', rights: '', at: at, note: 'Recommended approve; recorded as an approval in error.' });
  m.reqs.push(JSON.parse(JSON.stringify(window.SHOWCASE_FR_PAY_004)));                                // no acceptance criterion
  find('reqs', 'FR-TAX-002').criteria = [];                                                            // acceptance criterion dropped
  find('ifs', 'IF-03').consumer = 'shp:RegistrationShape@2';                                           // interface mismatch
  var de = find('des', 'DE-03'); delete de.registryEntry; delete de.registryStatus;                    // RM-01
  if (window.REM) window.REM.log(m, 'showcase', 'REG', 'Release 1.1 work since baseline 1.0.0: FT-04, FR-PAY-004 and changes to O006, FT-02.1, FR-TAX-002, IF-03 and DE-03 (each carries a deliberate defect).');
  return m;
};
