/* RE Workbench — consistency, overlap and conflict checks (REA v1.0 §8).
   Each finding is a req:RequirementsFinding: { key, check, sev, elems, msg, mech, fix? }.
   sev: 'block' (deterministic, blocks the baseline) | 'advisory' (model-assisted or advisory) | 'flag'. */
(function () {
  var CHECKS = [
    { id: 'completeness', name: 'Requirement completeness', mech: 'sh:RequirementCompleteness, sh:JobRequirementLinkage', ext: 'None', effect: 'Blocks' },
    { id: 'stpa', name: 'STPA completeness', mech: 'sh:UCACompleteness, sh:UCAConstraintShape, sh:TemporalRequirementShape, sh:IrreversibilityGate', ext: 'Every UCAConstraint is allocated to a design element that enforces it', effect: 'Blocks' },
    { id: 'unbound', name: 'Unbound term', mech: 'Stage 1 ontology resolution, REQ-005, UCA-002', ext: 'Every req:mapsToConcept and interface concept resolves in the pinned SKL snapshot', effect: 'Blocks' },
    { id: 'conflict', name: 'Direct conflict', mech: 'req:conflictsWith, REQ-008 halts compilation at runtime', ext: 'Asserts req:conflictsWith before release, so the conflict never reaches runtime', effect: 'Blocks' },
    { id: 'coupling', name: 'Design coupling', mech: 'AD-001 Independence Axiom (sh:IndependenceAxiomShape) on the [A] matrix', ext: 'The same check on the [B] matrix', effect: 'Coupled blocks; decoupled is flagged' },
    { id: 'trace', name: 'Missing trace', mech: 'req:hasCriterion min 1, req:enforcedBy on controls', ext: 'Every design parameter is realized by a design element', effect: 'Blocks' },
    { id: 'interface', name: 'Interface mismatch', mech: 'None', ext: 'Producer and consumer shapes on each spec:Interface are compared', effect: 'Blocks' },
    { id: 'rightvalue', name: 'Right Value', mech: 'sh:RightValueAlignmentShape', ext: 'Design elements inherit the alignment of the requirements they satisfy', effect: 'Blocks for Must' },
    { id: 'quality', name: 'Statement quality', mech: 'NLP Quality Gate: INCOSE Guide v4, 8 anti-pattern detectors, SSE Socio-Technical Alignment', ext: 'Applied to interface and design element descriptions', effect: 'Violations block; warnings advisory' },
    { id: 'overlap', name: 'Overlap', mech: 'Sibling deduplication at cosine similarity above 0.92 (Step 7)', ext: 'Run across the whole baseline, not only siblings', effect: 'Advisory' },
    { id: 'impact', name: 'Change impact', mech: 'DSM-003 change propagation, KGCL change records', ext: 'Extended to design elements and interfaces', effect: 'Advisory' }
  ];
  var VAGUE = ['approved', 'appropriate', 'user-friendly', 'fast', 'adequate', 'as needed', 'tbd', 'etc.', 'sufficient'];

  function nextId(arr, pre, w) { var n = 0; arr.forEach(function (x) { var k = parseInt(String(x.id).replace(pre, ''), 10); if (!isNaN(k) && String(x.id).indexOf(pre) === 0 && String(x.id).replace(pre, '').indexOf('.') < 0) n = Math.max(n, k); }); return pre + String(n + 1).padStart(w, '0'); }
  function words(s) { return s.toLowerCase().replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(function (w) { return w.length > 3; }); }
  function jaccard(a, b) { var A = new Set(words(a)), B = new Set(words(b)), i = 0; A.forEach(function (w) { if (B.has(w)) i++; }); return i / (A.size + B.size - i || 1); }
  function boundsConflict(a, b) {
    if (!a || !b || a.unit !== b.unit) return false;
    function range(x) { return x.op === '<=' ? [-Infinity, x.val] : x.op === '>=' ? [x.val, Infinity] : [x.val, x.val]; }
    var ra = range(a), rb = range(b);
    return Math.max(ra[0], rb[0]) > Math.min(ra[1], rb[1]);
  }

  function run(m) {
    var R = window.REM, F = [], live = R.live(m), top = live.filter(function (r) { return !r.parent; });
    var bound = new Set(m.skl.concepts.map(function (c) { return c[0]; }));
    function add(f) { f.disp = m.dispositions[f.key] || null; F.push(f); }

    // 1 completeness
    live.forEach(function (r) {
      var miss = [];
      if (!r.statement) miss.push('statement'); if (!r.priority) miss.push('priority');
      if (!r.rationale || r.rationale.length < 20) miss.push('rationale (over 20 characters)');
      if (!r.need) miss.push('req:derivesFrom stakeholder need');
      if (miss.length) add({ key: 'completeness:' + r.id, check: 'completeness', sev: 'block', elems: [r.id], msg: r.id + ' is missing ' + miss.join(', ') + '.' });
    });
    // 2 STPA
    m.ucas.forEach(function (u) {
      if (!u.allocatedTo) add({ key: 'stpa:' + u.id, check: 'stpa', sev: 'block', elems: [u.id], msg: u.id + ' (' + u.type + ') has no design element that enforces it: an unmitigated hazard.', fix: { id: 'allocate-uc04', label: 'Allocate ' + u.id + ' to DE-03 Report Composer Agent' } });
    });
    // 3 unbound
    live.forEach(function (r) {
      ['s', 'o'].forEach(function (k) {
        var t = r.form && r.form[k]; if (!t) return;
        if (!bound.has(t)) add({ key: 'unbound:' + r.id + ':' + t, check: 'unbound', sev: 'block', elems: [r.id], msg: r.id + ' uses ' + t + ', which does not resolve in ' + m.skl.snapshot + '.', fix: t === 'skl:ApprovedRiskTaxonomy' ? { id: 'bind-taxonomy', label: 'Bind to skl:RiskScoringTaxonomy and file extension request ER-001' } : null });
      });
    });
    m.ifs.forEach(function (i) {
      i.concepts.forEach(function (c) { if (!bound.has(c)) add({ key: 'unbound:' + i.id + ':' + c, check: 'unbound', sev: 'block', elems: [i.id], msg: i.id + ' carries ' + c + ', which does not resolve in the SKL.' }); });
    });
    // 4 conflict
    for (var a = 0; a < live.length; a++) for (var b = a + 1; b < live.length; b++) {
      var x = live[a], y = live[b];
      if (!x.form || !y.form || x.form.s !== y.form.s || x.form.p !== y.form.p) continue;
      var modal = (x.form.m === 'shall' && y.form.m === 'shall not') || (x.form.m === 'shall not' && y.form.m === 'shall');
      if (modal || boundsConflict(x.form.bound, y.form.bound)) {
        add({ key: 'conflict:' + x.id + ':' + y.id, check: 'conflict', sev: 'block', elems: [x.id, y.id],
          msg: x.id + ' and ' + y.id + ' constrain ' + x.form.s + ' ' + x.form.p + ' incompatibly (' + fmtBound(x.form.bound) + ' vs. ' + fmtBound(y.form.bound) + '). Asserting req:conflictsWith.',
          fix: (y.id === 'FR-RISK-007') ? { id: 'withdraw-007', label: 'Withdraw FR-RISK-007 and record the decision for SN-002' } : null });
      }
    }
    // 5 coupling
    m.dps.forEach(function (d) {
      var by = top.filter(function (r) { return r.dps.indexOf(d.id) >= 0; });
      if (by.length > 1) add({ key: 'couplingA:' + d.id, check: 'coupling', sev: 'block', elems: [d.id].concat(by.map(function (r) { return r.id; })), msg: '[A] matrix: ' + d.id + ' satisfies ' + by.map(function (r) { return r.id; }).join(' and ') + ', so the design is coupled (AD-001).', fix: by.some(function (r) { return r.id === 'FR-RISK-007'; }) ? { id: 'withdraw-007', label: 'Withdraw FR-RISK-007 (also clears the conflict)' } : null });
    });
    m.pvs.forEach(function (p) {
      if (p.dps.length > 1) add({ key: 'couplingB:' + p.id, check: 'coupling', sev: 'block', elems: [p.id].concat(p.dps), msg: '[B] matrix: ' + p.id + ' implements ' + p.dps.join(' and ') + ', so the design is coupled.', fix: p.id === 'PV-04' ? { id: 'split-pv04', label: 'Split PV-04 into PV-04 page counter and PV-05 entity resolver' } : null });
    });
    // 6 trace
    live.forEach(function (r) {
      if (!r.criteria.length) add({ key: 'trace:ac:' + r.id, check: 'trace', sev: 'block', elems: [r.id], msg: r.id + ' has no acceptance criterion (req:hasCriterion min 1).', fix: r.id === 'FR-RISK-001.2' ? { id: 'add-ac012', label: 'Add an Inspection criterion: clause title present and non-empty per finding' } : null });
      if (!r.dps.length) add({ key: 'trace:dp:' + r.id, check: 'trace', sev: 'block', elems: [r.id], msg: r.id + ' is not satisfied by any design parameter.' });
    });
    m.dps.forEach(function (d) {
      if (!m.des.some(function (e) { return e.dps.indexOf(d.id) >= 0; })) add({ key: 'trace:de:' + d.id, check: 'trace', sev: 'block', elems: [d.id], msg: d.id + ' is not realized by any design element.' });
    });
    // 7 interface
    m.ifs.forEach(function (i) {
      if (i.producer !== i.consumer) add({ key: 'interface:' + i.id, check: 'interface', sev: 'block', elems: [i.id, i.from, i.to], msg: i.id + ' ' + i.name + ': ' + i.from + ' produces ' + i.producer + ' but ' + i.to + ' expects ' + i.consumer + '.', fix: i.id === 'IF-02' ? { id: 'align-if02', label: 'Raise DE-01 to produce shp:ScoredFindingShape@2' } : null });
    });
    // 8 right value
    live.forEach(function (r) { if (r.priority === 'Must' && !r.rv) add({ key: 'rv:' + r.id, check: 'rightvalue', sev: 'block', elems: [r.id], msg: r.id + ' is Must priority with no req:rightValueAlignment.' }); });
    // 9 quality
    live.forEach(function (r) {
      var s = r.statement.toLowerCase();
      if ((s.match(/\bshall\b/g) || []).length > 1) add({ key: 'quality:singular:' + r.id, check: 'quality', sev: 'block', elems: [r.id], msg: r.id + ' states more than one condition (Singularity violation).', fix: r.id === 'FR-RISK-004' ? { id: 'split-004', label: 'Split into FR-RISK-004 (page limit) and a new CRO-notification requirement' } : null });
      VAGUE.forEach(function (v) { if (s.indexOf(v) >= 0) add({ key: 'quality:vague:' + r.id + ':' + v, check: 'quality', sev: 'advisory', elems: [r.id], msg: r.id + ' uses the vague term "' + v + '" (Unambiguousness warning).' }); });
    });
    // 10 overlap
    for (var c = 0; c < live.length; c++) for (var d2 = c + 1; d2 < live.length; d2++) {
      var p1 = live[c], p2 = live[d2], same = p1.form && p2.form && p1.form.s === p2.form.s && p1.form.p === p2.form.p && p1.form.o && p1.form.o === p2.form.o;
      var sim = jaccard(p1.statement, p2.statement);
      if (same || sim > 0.6) add({ key: 'overlap:' + p1.id + ':' + p2.id, check: 'overlap', sev: 'advisory', elems: [p1.id, p2.id], msg: p1.id + ' and ' + p2.id + (same ? ' constrain the same subject, predicate and object' : ' are worded alike') + ' (text similarity ' + sim.toFixed(2) + '). Merge or justify.' });
    }
    // 11 change impact
    var dep = m.skl.deprecated || {};
    m.ifs.forEach(function (i) { i.concepts.forEach(function (c2) { if (dep[c2]) add({ key: 'impact:' + i.id + ':' + c2, check: 'impact', sev: 'advisory', elems: [i.id], msg: i.id + ' is bound to ' + c2 + ', deprecated in ' + m.skl.snapshot + ' (replaced by ' + dep[c2] + ').', fix: { id: 'rebind-if01', label: 'Rebind ' + i.id + ' to ' + dep[c2] } }); }); });
    live.forEach(function (r) { ['s', 'o'].forEach(function (k) { var t = r.form && r.form[k]; if (t && dep[t]) add({ key: 'impact:' + r.id + ':' + t, check: 'impact', sev: 'advisory', elems: [r.id], msg: r.id + ' is bound to deprecated ' + t + '.' }); }); });
    return F;
  }
  function fmtBound(b) { return b ? (b.op === '<=' ? 'at most ' : b.op === '>=' ? 'at least ' : '') + b.val + ' ' + b.unit : 'no bound'; }

  var FIXES = {
    'allocate-uc04': function (m) { m.ucas.find(function (u) { return u.id === 'UC-04'; }).allocatedTo = 'DE-03'; return ['allocate', 'UC-04', 'UC-04 WrongDuration allocated to DE-03 Report Composer Agent (scope boundary and PARTIAL_RESPONSE marker).']; },
    'bind-taxonomy': function (m) {
      var r = m.reqs.find(function (x) { return x.id === 'FR-RISK-002'; }); r.form.o = 'skl:RiskScoringTaxonomy';
      r.statement = 'The risk assessment system shall score each identified enterprise risk on a 5x5 likelihood-impact matrix using the Risk Scoring Taxonomy (RST-v3).';
      m.extensionRequests.push({ id: 'ER-001', term: 'Approved risk taxonomy', proposed: 'Alternate label of skl:RiskScoringTaxonomy', status: 'Filed with SKL vocabulary review' });
      return ['bind', 'FR-RISK-002', 'Object rebound to skl:RiskScoringTaxonomy; statement names RST-v3; ER-001 filed for the label.'];
    },
    'withdraw-007': function (m) { m.reqs.find(function (x) { return x.id === 'FR-RISK-007'; }).status = 'Withdrawn'; return ['withdraw', 'FR-RISK-007', 'Withdrawn: conflicts with FR-RISK-004 (2-page board charter limit). SN-002 to be met by a heat-map appendix.']; },
    'split-pv04': function (m) { var p = m.pvs.find(function (x) { return x.id === 'PV-04'; }); p.name = 'Page counter for the executive summary'; p.dps = ['DP-04']; m.pvs.push({ id: 'PV-05', name: 'Entity resolver over the corporate risk ontology', dps: ['DP-05'] }); return ['split', 'PV-04', 'PV-04 split: PV-04 implements DP-04, new PV-05 implements DP-05; [B] matrix decoupled.']; },
    'add-ac012': function (m) { var id = nextId(m.acs, 'AC-', 3); m.acs.push({ id: id, method: 'Inspection', text: 'Each cited clause carries its ISO 31000 principle or guideline title, non-empty.' }); m.reqs.find(function (x) { return x.id === 'FR-RISK-001.2'; }).criteria.push(id); return ['add', 'FR-RISK-001.2', 'FR-RISK-001.2 now has acceptance criterion ' + id + ' (Inspection).']; },
    'align-if02': function (m) { m.ifs.find(function (x) { return x.id === 'IF-02'; }).producer = 'shp:ScoredFindingShape@2'; return ['align', 'IF-02', 'DE-01 now produces shp:ScoredFindingShape@2, matching DE-03.']; },
    'split-004': function (m) {
      var r = m.reqs.find(function (x) { return x.id === 'FR-RISK-004'; });
      r.statement = 'The executive summary shall not exceed 2 pages.'; r.version = '1.1.0';
      var rid = nextId(m.reqs, 'FR-RISK-', 3), ac = nextId(m.acs, 'AC-', 3), dp = nextId(m.dps, 'DP-', 2), pv = nextId(m.pvs, 'PV-', 2);
      m.reqs.push({ id: rid, cls: 'ComplianceRequirement', priority: 'Must', status: 'Validated', version: '1.0.0', rv: 'People', need: 'SN-001',
        statement: 'The risk assessment system shall notify the Chief Risk Officer of every HIGH-rated unmitigated risk before board submission.',
        rationale: 'Unmitigated HIGH risks must reach the CRO before the board pack is submitted.',
        form: { s: 'skl:MitigationAction', m: 'shall', p: 'notifies', o: 'skl:ChiefRiskOfficer', cond: 'HIGH-rated and unmitigated' }, criteria: [ac], dps: [dp] });
      m.acs.push({ id: ac, method: 'Test', text: 'Every HIGH-rated unmitigated finding produces a CRO notification before the submission timestamp.' });
      m.dps.push({ id: dp, name: 'CRO notification rule' });
      m.pvs.push({ id: pv, name: 'SWRL notification rule on HIGH unmitigated findings', dps: [dp] });
      m.des.find(function (e) { return e.id === 'DE-04'; }).dps.push(dp);
      return ['split', 'FR-RISK-004', 'Split: FR-RISK-004 keeps the page limit (v1.1.0); new ' + rid + ' carries the CRO notification with ' + ac + ', ' + dp + ' and ' + pv + ', realized by DE-04.'];
    },
    'rebind-if01': function (m) { var i = m.ifs.find(function (x) { return x.id === 'IF-01'; }); i.concepts = i.concepts.filter(function (c) { return c !== 'skl:RiskRegisterEntry'; }); return ['rebind', 'IF-01', 'IF-01 no longer carries deprecated skl:RiskRegisterEntry; skl:RiskFinding covers it.']; }
  };
  function applyFix(m, id) { var f = FIXES[id]; if (!f) return false; var r = f(m); window.REM.log(m, r[0], r[1], r[2]); return true; }
  function blockers(F) { return F.filter(function (f) { return f.sev === 'block'; }); }
  window.RECHK = { CHECKS: CHECKS, run: run, applyFix: applyFix, blockers: blockers, fmtBound: fmtBound };
})();
