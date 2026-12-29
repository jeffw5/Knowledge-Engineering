/* RE Workbench — requirements lineage across three levels (REA 2.0 §12; LIN 0.2.0, CHG-003).
   Builds the lineage graph from the REG model, runs the lineage rules by level (from the SSOT; see
   re-lineage-rules.js), computes the lineage measures, traces an element upstream and downstream,
   and records reviews and suspect-link decisions. Needs re-model.js and re-lineage-rules.js. */
(function () {
  var D = window.RLIN_DATA;
  var RULE = {}; D.rules.forEach(function (r) { RULE[r.id] = r; });
  var LIVE_REQ = function (r) { return r.status !== 'Withdrawn' && r.status !== 'Deprecated'; };
  var ANCHORS = ['Planet', 'People', 'Profit'];

  function by(arr) { var o = {}; (arr || []).forEach(function (x) { o[x.id] = x; }); return o; }
  function reviewsOf(m, id) { return (m.reviews || []).filter(function (r) { return r.of === id; }).sort(function (a, b) { return String(b.at).localeCompare(String(a.at)); }); }
  function latestHuman(m, id) { return reviewsOf(m, id).filter(function (r) { return r.kind === 'Human'; })[0] || null; }
  function isSub(f) { return !!(f && f.parent); }
  function approved(x) { return !!x && x.status === 'Approved'; }

  // ── Rules by level (LIN 0.2.0, REA 2.0 §12.5) ────────────────────────────────
  // Each violation: { rule, level, node, rel, msg, effect, fix, key, disp }. The same rules as the SSOT shapes.
  function check(m) {
    var V = [], P = by(m.personas), PI = by(m.personaInstances), J = by(m.jobs), JS = by(m.jobSteps), O = by(m.outcomes), F = by(m.features),
        PRJ = by(m.projects), INI = by(m.initiatives), PF = by(m.portfolios), N = by(m.needs), DPS = by(m.dps), OBJ = by(m.objectives), CAP = by(m.capabilities),
        POL = by(m.policies), RQ = by(m.reqs), RM = by(m.roadmaps);
    function v(rule, node, msg, rel) {
      var r = RULE[rule], key = rule + '|' + node + (rel ? '|' + rel : '');
      V.push({ rule: rule, level: r.level, node: node, rel: rel || null, msg: msg, effect: r.effect, fix: r.fix, key: key, disp: r.effect === 'advisory' ? ((m.dispositions || {})['lin|' + key] || null) : null });
    }
    var LEVEL_OF = {}; [['outcome', m.outcomes], ['requirement', m.features], ['specification', m.reqs]].forEach(function (p) { (p[1] || []).forEach(function (x) { LEVEL_OF[x.id] = p[0]; }); });
    (m.dps || []).concat(m.des || [], m.ifs || []).forEach(function (x) { LEVEL_OF[x.id] = 'specification'; });
    function hasCycle(start, nexts) { var seen = {}, stack = (nexts(start) || []).slice(); while (stack.length) { var x = stack.pop(); if (x === start) return true; if (seen[x]) continue; seen[x] = 1; (nexts(x) || []).forEach(function (y) { stack.push(y); }); } return false; }
    function within(rule, x, level, idx, props, label) {
      props.forEach(function (p) { (x[p] || []).forEach(function (t) {
        if (idx[t]) return;
        if (LEVEL_OF[t] && LEVEL_OF[t] !== level) v('LX-01', x.id, p + ' joins ' + x.id + ' to ' + t + ', which is at the ' + LEVEL_OF[t] + ' level.', t);
        else v(rule, x.id, p + ' points to ' + t + ', which is not ' + label + ' in the REG.', t);
      }); });
    }
    function conflictRule(rule, arr, idx, label) {
      var done = {};
      arr.forEach(function (x) { (x.conflictsWith || []).forEach(function (t) { var y = idx[t]; if (!y || !approved(x) || !approved(y)) return;
        var k = [x.id, t].sort().join('|'); if (done[k]) return; done[k] = 1;
        if (!x.conflictResolution && !y.conflictResolution) v(rule, x.id, x.id + ' and ' + t + ' are approved ' + label + ' that conflict, with no recorded resolution.', t); }); });
    }

    // ── Outcome level
    (m.personaInstances || []).forEach(function (i) { if (!i.persona || !P[i.persona]) v('LO-01', i.id, i.persona ? 'Instance of ' + i.persona + ', which is not a pinned persona model.' : 'No persona model: link this instance to the persona it instantiates.'); });
    m.jobs.forEach(function (j) { if (!j.persona || !P[j.persona]) v('LO-02', j.id, 'The job is performed by no pinned persona model.'); });
    m.jobSteps.forEach(function (s) { if (!s.job || !J[s.job]) v('LO-02', s.id, 'The job step belongs to no job.'); });
    var GAP = {}; (m.valueGaps || []).forEach(function (g) { if (!g.example) GAP[g.outcome] = g; });
    m.outcomes.forEach(function (o) {
      if (!o.step || !JS[o.step]) v('LO-03', o.id, 'The outcome belongs to no job step.');
      if (o.kind !== 'Functional' && o.kind !== 'Emotional') v('LO-03', o.id, 'Say whether the outcome is functional or emotional.');
      if (!o.direction) v('LO-03', o.id, 'The outcome states no direction.');
      if (o.kind === 'Functional' && !o.metric) v('LO-03', o.id, 'A functional outcome states a metric.');
      if (!(o.evidence || []).some(function (x) { return PI[x]; })) v('LO-04', o.id, 'No persona instance evidences this outcome.');
      if (approved(o)) {
        var h = latestHuman(m, o.id), any = reviewsOf(m, o.id)[0];
        if (!h) v('LO-05', o.id, any && any.kind === 'Agent' ? 'Marked Approved, but the only approval is an agent\'s recommendation (' + any.id + '). The outcome owner must review it.' : 'Marked Approved with no review by a person.');
        else if (h.decision !== 'Approved') v('LO-05', o.id, 'Marked Approved, but the latest review by a person (' + h.id + ') decided ' + h.decision + '.');
        else if (!h.reviewer || !h.rights || !h.at) v('LO-05', o.id, 'The approving review ' + h.id + ' names no reviewer, decision rights or date.');
        if (!(o.objectives || []).some(function (x) { return OBJ[x]; })) v('LO-08', o.id, 'Approved, but it serves no strategic objective pinned from the Business Architecture.');
        if (!GAP[o.id]) v('LO-09', o.id, (m.valueGaps || []).some(function (g) { return g.outcome === o.id; }) ? 'Its value gap is Job Study example data, not fielded results.' : 'Approved, but it has no measured value gap.');
      }
      within('LO-06', o, 'outcome', O, ['refines', 'dependsOn', 'conflictsWith', 'contributesTo'], 'an outcome');
      if (hasCycle(o.id, function (x) { var y = O[x]; return y ? (y.refines || []).concat(y.dependsOn || []) : []; })) v('LO-06', o.id, 'Refines or depends on leads back to ' + o.id + ': a cycle.');
    });
    conflictRule('LO-07', m.outcomes, O, 'outcomes');

    // ── Requirement level (features and sub-features)
    m.features.forEach(function (f) {
      var outs = f.outcomes || [];
      if (!isSub(f)) {
        if (!outs.length) v('LR-01', f.id, 'The requirement addresses no outcome.');
        outs.forEach(function (o) { if (!approved(O[o])) v('LR-01', f.id, 'Addresses ' + o + ', which is ' + (O[o] ? O[o].status || 'Proposed' : 'not in the REG') + ', not Approved.', o); });
        var pr = PRJ[f.project], ini = pr && INI[pr.initiative], pf = ini && PF[ini.portfolio];
        if (!pf) v('LR-04', f.id, !pr ? 'The feature is in no project.' : !ini ? 'Project ' + pr.id + ' is in no initiative.' : 'Initiative ' + ini.id + ' is in no portfolio.');
        if (approved(f) && !(f.capabilities || []).some(function (x) { return CAP[x]; }) && !(f.objectives || []).some(function (x) { return OBJ[x]; })) v('LR-08', f.id, 'Approved, but it realizes no capability and serves no objective.');
      } else {
        var p = F[f.parent];
        if (!p) v('LR-02', f.id, 'The sub-feature\'s parent ' + f.parent + ' is not in the REG.');
        else outs.forEach(function (o) { if ((p.outcomes || []).indexOf(o) < 0) v('LR-02', f.id, 'Addresses ' + o + ', which its parent ' + p.id + ' does not address.', o); });
        if (f.generatedBy && !/^[a-z0-9-]+@\d+\.\d+\.\d+$/.test(f.generatedBy)) v('LR-02', f.id, 'generatedBy "' + f.generatedBy + '" does not name a registry entry and version.');
      }
      if (approved(f)) {
        var h = latestHuman(m, f.id), any = reviewsOf(m, f.id)[0];
        if (!h) v('LR-03', f.id, any && any.kind === 'Agent' ? 'Marked Approved, but the only approval is an agent\'s recommendation (' + any.id + ' by ' + any.reviewer + '). The product owner must review it.' : 'Marked Approved with no review by a person.');
        else if (h.decision !== 'Approved') v('LR-03', f.id, 'Marked Approved, but the latest review by a person (' + h.id + ') decided ' + h.decision + '.');
        else if (!h.reviewer || !h.rights || !h.at) v('LR-03', f.id, 'The approving review ' + h.id + ' names no reviewer, decision rights or date.');
      }
      within('LR-05', f, 'requirement', F, ['dependsOn', 'conflictsWith', 'contributesTo'], 'a feature');
      if (hasCycle(f.id, function (x) { return F[x] ? F[x].dependsOn || [] : []; })) v('LR-05', f.id, 'Depends on leads back to ' + f.id + ': a cycle.');
      if (approved(f)) (f.dependsOn || []).forEach(function (t) { if (F[t] && F[t].status === 'Rejected') v('LR-05', f.id, 'Depends on ' + t + ', which was rejected.', t); });
      var carried = (f.policies || []).concat(isSub(f) && F[f.parent] ? F[f.parent].policies || [] : []);
      outs.forEach(function (o) { ((O[o] || {}).policies || []).forEach(function (pl) { if (carried.indexOf(pl) < 0) v('LR-07', f.id, 'Addresses ' + o + ', which ' + pl + ' governs, but the feature does not carry ' + pl + '.', pl); }); });
      if (approved(f)) (f.policies || []).forEach(function (pl) {
        var ok = m.reqs.filter(LIVE_REQ).some(function (r) { return (r.feature === f.id || (F[r.feature] && F[r.feature].parent === f.id)) && (r.policies || []).indexOf(pl) >= 0; });
        if (!ok) v('LS-05', f.id, (POL[pl] ? POL[pl].name : pl) + ' governs this feature, but no shall-statement allocated to it carries ' + pl + '.', pl);
      });
    });
    conflictRule('LR-06', m.features, F, 'requirements');
    m.outcomes.forEach(function (o) { if (approved(o) && !m.features.some(function (f) { return approved(f) && (f.outcomes || []).indexOf(o.id) >= 0; })) v('LR-09', o.id, 'Approved, but no approved feature addresses it and it is not deferred.'); });

    // ── Specification level
    var realized = new Set(); m.des.forEach(function (e) { (e.dps || []).forEach(function (d) { realized.add(d); }); });
    var satisfied = new Set(); m.reqs.filter(LIVE_REQ).forEach(function (r) { (r.dps || []).forEach(function (d) { satisfied.add(d); }); });
    m.reqs.filter(LIVE_REQ).forEach(function (r) {
      var f = F[r.feature], late = r.status === 'Validated' || r.status === 'Active';
      if (late && !approved(f)) v('LS-01', r.id, r.status + ', but ' + (f ? 'feature ' + f.id + ' is ' + (f.status || 'Proposed') : 'it is allocated to no feature') + '.', f ? f.id : null);
      if (!r.need || !N[r.need]) v('LS-02', r.id, 'Derives from no stakeholder need.');
      if (!r.outcome || !O[r.outcome]) v('LS-02', r.id, 'Addresses no outcome.');
      if (!f) v('LS-02', r.id, 'Allocated to no feature.');
      if (ANCHORS.indexOf(r.rv) < 0) v('LS-02', r.id, 'Carries no Right Value anchor (Planet, People or Profit).');
      if (f && r.outcome && (f.outcomes || []).indexOf(r.outcome) < 0) v('LS-02', r.id, 'Addresses ' + r.outcome + ', which its feature ' + f.id + ' does not address.', r.outcome);
      if (late) {
        if (!(r.dps || []).length) v('LS-03', r.id, 'Satisfied by no design parameter.');
        (r.dps || []).forEach(function (d) { if (!realized.has(d)) v('LS-03', r.id, (DPS[d] ? d : d + ' (not in the REG)') + ' is realized by no design element.', d); });
      }
      within('LX-01', r, 'specification', RQ, ['dependsOn', 'conflictsWith'], 'a shall-statement');
    });
    m.needs.forEach(function (n) { if (!n.instance || !PI[n.instance]) v('LS-02', n.id, 'The need names no persona instance.'); });
    m.des.forEach(function (e) {
      if (!e.feature || !approved(F[e.feature])) v('LS-04', e.id, e.feature ? 'Sits in ' + e.feature + ', which is not an approved feature.' : 'Sits in no feature.');
      if (!(e.dps || []).some(function (d) { return satisfied.has(d); })) v('LS-04', e.id, 'The design element traces back to no shall-statement.');
    });
    if (window.RECHK) window.RECHK.run(m).forEach(function (f) { if (f.sev === 'block' && !f.disp) v('LS-06', (f.elems || [])[0] || f.key, f.msg, f.key); });

    // ── Across levels and at release
    (m.suspects || []).forEach(function (s) { if (s.status === 'Suspect') v('LX-02', s.down, 'Suspect since ' + s.up + ' changed' + (s.cause ? ' (' + s.cause + ')' : '') + '. Clear the link or re-review ' + s.down + '.', s.id); });
    (m.runtimeFindings || []).forEach(function (f) { if (f.status === 'Open') v('LX-03', f.req || f.id, 'Open finding ' + f.id + ' from verification: ' + (f.msg || ''), f.id); });
    (m.baselines || []).forEach(function (b) {
      var S = b.snap || {}, miss = [];
      if (!S.skl) miss.push('SKL snapshot'); if (!S.ssot) miss.push('SSOT snapshot'); if (!b.lineage) miss.push('lineage rule set');
      if (!S.pin) miss.push('Customer 360 pin'); if (!S.strategyPin) miss.push('Business Architecture pin');
      if (miss.length) v('LX-04', b.id, 'The baseline records no ' + miss.join(', ') + '.');
      var acs = []; (S.reqs || []).filter(function (r) { return r.priority === 'Must'; }).forEach(function (r) { (r.criteria || []).forEach(function (a) { if (acs.indexOf(a) < 0) acs.push(a); }); });
      acs.forEach(function (a) { var ok = (m.results || []).some(function (x) { return x.baseline === b.id && x.ac === a && x.outcome === 'Passed'; }); if (!ok) v('LX-05', b.id, a + ' has no Passed result built against ' + b.id + '.', a); });
    });

    // ── Execution roadmaps
    var items = roadmapItems(m), kindOf = function (it) { var r = RM[it.roadmap]; return r ? r.kind : ''; };
    m.des.forEach(function (e) {
      if (e.kind !== 'agent' && e.kind !== 'service') return;
      if (e.registryEntry && e.registryStatus === 'Released') return;
      if (!items.some(function (it) { return it.coll === 'registryProposals' && kindOf(it) === 'Registry' && (it.fulfils || []).indexOf(e.id) >= 0; }))
        v('RM-01', e.id, 'The ' + e.kind + ' has no released registry entry and no item on the Registry roadmap.');
    });
    items.forEach(function (it) {
      var want = it.coll === 'ssotRequests' ? 'SSOT' : it.coll === 'extensionRequests' ? 'SKL' : 'Registry';
      if (it.coll !== 'registryProposals' && (kindOf(it) !== want || !it.wave || !it.owner)) v('RM-02', it.id, 'Not on the ' + want + ' roadmap with a wave and an owner.');
      if (!(it.fulfils || []).length) v('RM-03', it.id, 'The roadmap item fulfils no specification element.');
      (it.dependsOn || []).forEach(function (d) { var y = items.find(function (z) { return z.id === d; }); if (y && it.wave && y.wave && it.wave < y.wave) v('RM-04', it.id, 'Wave ' + it.wave + ', before ' + d + ' in wave ' + y.wave + ', which it depends on.', d); });
      if (it.coll === 'registryProposals' && it.wave) (it.fulfils || []).forEach(function (x) { items.forEach(function (y) { if (y.coll !== 'registryProposals' && (y.fulfils || []).indexOf(x) >= 0 && y.wave && it.wave < y.wave) v('RM-04', it.id, 'Wave ' + it.wave + ', before ' + y.id + ' (wave ' + y.wave + '), which ' + x + ' also needs.', y.id); }); });
    });
    return V;
  }
  function roadmapItems(m) {
    var out = [];
    ['ssotRequests', 'extensionRequests', 'registryProposals'].forEach(function (k) { (m[k] || []).forEach(function (x) { out.push(Object.assign({ coll: k }, x)); }); });
    return out;
  }
  function blocking(V) { return V.filter(function (x) { return x.effect !== 'advisory'; }); }
  // What stops a freeze: every blocking violation except those about existing baselines (LX-04, LX-05) and the consistency
  // findings the baseline gate already counts (LS-06), and every advisory not yet accepted.
  function gate(m) {
    var V = check(m);
    return { B: V.filter(function (x) { return x.effect !== 'advisory' && ['LX-04', 'LX-05', 'LS-06'].indexOf(x.rule) < 0; }), open: V.filter(function (x) { return x.effect === 'advisory' && !x.disp; }), all: V };
  }
  function byLevel(V) { var o = { outcome: [], requirement: [], specification: [], cross: [], roadmap: [] }; V.forEach(function (x) { (o[x.level] = o[x.level] || []).push(x); }); return o; }

  // ── Measures (LM-01 to LM-07) ──────────────────────────────────────────────────
  function measures(m, V) {
    V = V || check(m);
    var P = by(m.personas), PI = by(m.personaInstances), O = by(m.outcomes), F = by(m.features), N = by(m.needs), PRJ = by(m.projects), INI = by(m.initiatives), PF = by(m.portfolios), OBJ = by(m.objectives), CAP = by(m.capabilities);
    var realized = new Set(); m.des.forEach(function (e) { (e.dps || []).forEach(function (d) { realized.add(d); }); });
    function ok(x) { if (!approved(x)) return false; var h = latestHuman(m, x.id); return !!(h && h.decision === 'Approved'); }
    function featureOk(f) { var seen = 0; while (f && isSub(f) && seen++ < 8) { if (!ok(f)) return false; f = F[f.parent]; } if (!ok(f)) return false; var pr = PRJ[f.project], ini = pr && INI[pr.initiative]; return !!(ini && PF[ini.portfolio]); }
    var GAP = {}; (m.valueGaps || []).forEach(function (g) { if (!g.example) GAP[g.outcome] = 1; });
    var ao = m.outcomes.filter(ok);
    var ready = ao.filter(function (o) { return (o.evidence || []).some(function (x) { return PI[x]; }) && (o.objectives || []).some(function (x) { return OBJ[x]; }) && GAP[o.id]; });
    var cov = ao.filter(function (o) { return m.features.some(function (f) { return ok(f) && (f.outcomes || []).indexOf(o.id) >= 0; }); });
    var af = m.features.filter(ok);
    var rready = af.filter(function (f) {
      var top = f; while (top && isSub(top)) top = F[top.parent];
      var chain = top && featureOk(top), strat = top && ((top.capabilities || []).some(function (x) { return CAP[x]; }) || (top.objectives || []).some(function (x) { return OBJ[x]; }));
      var carried = (f.policies || []).concat(isSub(f) && F[f.parent] ? F[f.parent].policies || [] : []);
      var pol = (f.outcomes || []).every(function (o) { return ((O[o] || {}).policies || []).every(function (p) { return carried.indexOf(p) >= 0; }); });
      return chain && strat && pol;
    });
    var live = m.reqs.filter(LIVE_REQ), full = live.filter(function (r) {
      var n = N[r.need], pi = n && PI[n.instance];
      return !!(pi && P[pi.persona] && ok(O[r.outcome]) && featureOk(F[r.feature]) && (r.dps || []).length && r.dps.every(function (d) { return realized.has(d); }) && ANCHORS.indexOf(r.rv) >= 0);
    });
    var b = (m.baselines || [])[0], m5 = null;
    if (b) { var S = b.snap || {}, acs = []; (S.reqs || []).filter(function (r) { return r.priority === 'Must'; }).forEach(function (r) { (r.criteria || []).forEach(function (a) { if (acs.indexOf(a) < 0) acs.push(a); }); });
      var pass = acs.filter(function (a) { return (m.results || []).some(function (x) { return x.baseline === b.id && x.ac === a && x.outcome === 'Passed'; }); }); m5 = { n: pass.length, d: acs.length, baseline: b.id }; }
    var need = m.des.filter(function (e) { return (e.kind === 'agent' || e.kind === 'service') && !(e.registryEntry && e.registryStatus === 'Released'); }).map(function (e) { return e.id; })
      .concat((m.extensionRequests || []).map(function (x) { return x.id; }), (m.ssotRequests || []).map(function (x) { return x.id; }));
    var flagged = new Set(V.filter(function (x) { return x.rule === 'RM-01' || x.rule === 'RM-02'; }).map(function (x) { return x.node; }));
    var blk = blocking(V), per = byLevel(blk);
    return {
      'LM-01': { n: ready.length, d: ao.length },
      'LM-02': { n: cov.length, d: ao.length },
      'LM-03': { n: rready.length, d: af.length },
      'LM-04': { n: full.length, d: live.length, pass: full.map(function (r) { return r.id; }) },
      'LM-05': m5,
      'LM-06': { n: need.filter(function (x) { return !flagged.has(x); }).length, d: need.length },
      'LM-07': { n: blk.length, per: { outcome: per.outcome.length, requirement: per.requirement.length, specification: per.specification.length, cross: per.cross.length, roadmap: per.roadmap.length } }
    };
  }

  // ── Graph ────────────────────────────────────────────────────────────────────
  function build(m, opts) {
    opts = opts || {};
    var nodes = [], edges = [], has = {};
    function N(id, stage, label, extra) { if (has[id]) return; var n = Object.assign({ id: id, stage: stage, label: label }, extra || {}); has[id] = n; nodes.push(n); }
    function E(a, b, rel, cls) { if (has[a] && has[b]) edges.push({ from: a, to: b, rel: rel, cls: cls || '' }); }
    // strategy, policy and the Right Value anchors
    (m.objectives || []).forEach(function (x) { N(x.id, 'strategy', x.name, { type: 'Strategic objective' }); });
    (m.capabilities || []).forEach(function (x) { N(x.id, 'strategy', x.name, { type: 'Capability' }); });
    m.portfolios.forEach(function (x) { N(x.id, 'strategy', x.name, { type: 'Portfolio' }); });
    m.initiatives.forEach(function (x) { N(x.id, 'strategy', x.name, { type: 'Initiative' }); });
    m.projects.forEach(function (x) { N(x.id, 'strategy', x.name, { type: 'Project' }); });
    ANCHORS.forEach(function (a) { N('RV:' + a, 'strategy', a, { type: 'Right Value anchor', anchor: a }); });
    (m.policies || []).forEach(function (x) { N(x.id, 'policy', x.name, { type: x.kind || 'Policy' }); });
    // outcome level and its context
    m.personas.forEach(function (x) { N(x.id, 'persona', x.name, { type: 'Persona model' }); });
    (m.personaInstances || []).forEach(function (x) { N(x.id, 'persona', x.name, { type: 'Persona instance', sub: x.segment }); });
    m.jobs.forEach(function (x) { N(x.id, 'job', x.name, { type: 'Job' }); });
    m.jobSteps.forEach(function (x) { N(x.id, 'job', x.name, { type: 'Job step' }); });
    m.outcomes.forEach(function (x) { N(x.id, 'outcome', x.text, { type: (x.kind || 'Untyped') + ' outcome', kind: x.kind, status: x.status || 'Proposed' }); });
    // requirement level
    m.features.forEach(function (x) { N(x.id, isSub(x) ? 'subfeature' : 'feature', x.name, { type: isSub(x) ? 'Sub-feature' : 'Feature', status: x.status || 'Proposed', generated: x.generatedBy || '' }); });
    (m.reviews || []).forEach(function (x) { var t = has[x.of]; if (!t) return; N(x.id, t.stage === 'outcome' ? 'oreview' : 'freview', x.decision + ' · ' + x.reviewer, { type: (x.kind === 'Agent' ? 'Agent recommendation' : 'Review'), status: x.decision, agent: x.kind === 'Agent' }); });
    // specification level
    m.needs.forEach(function (x) { N(x.id, 'requirement', x.text, { type: 'Stakeholder need' }); });
    m.reqs.filter(LIVE_REQ).forEach(function (x) { N(x.id, 'requirement', x.statement, { type: 'Shall-statement', status: x.status, rv: x.rv, priority: x.priority }); });
    m.dps.forEach(function (x) { N(x.id, 'spec', x.name, { type: 'Design parameter' }); });
    m.des.forEach(function (x) { N(x.id, 'spec', x.name, { type: x.kind === 'agent' ? 'Agent' : 'Service' }); });
    // checks, baselines, verification
    (opts.findings || []).forEach(function (f, i) { var id = 'F:' + (f.key || i); N(id, 'finding', f.msg, { type: 'Finding · ' + (f.checkName || f.check || ''), sev: f.sev, elems: f.elems || [] }); });
    (m.runtimeFindings || []).filter(function (f) { return f.status === 'Open'; }).forEach(function (f) { N(f.id, 'finding', f.msg, { type: 'Verification finding', sev: 'block', elems: [f.req] }); });
    (m.baselines || []).forEach(function (b) { N(b.id, 'baseline', 'Baseline ' + b.version, { type: 'Baseline', status: 'Released' }); });
    m.acs.forEach(function (a) { N(a.id, 'verify', a.text, { type: 'Acceptance criterion · ' + a.method }); });
    var lastRes = {}; (m.results || []).forEach(function (r) { var k = r.baseline + '|' + r.ac; if (!lastRes[k] || String(r.at) > String(lastRes[k].at)) lastRes[k] = r; });
    Object.keys(lastRes).forEach(function (k) { var r = lastRes[k]; N(r.id, 'verify', r.outcome + ' · ' + r.ac, { type: 'Verification result', status: r.outcome }); });
    // execution roadmaps
    var RMK = by(m.roadmaps);
    roadmapItems(m).forEach(function (it) { N(it.id, 'roadmap', it.name || it.term || it.id, { type: (it.coll === 'ssotRequests' ? 'SSOT change request' : it.coll === 'extensionRequests' ? 'SKL update request' : 'Registry entry proposal') + (it.wave ? ' · wave ' + it.wave : ''), status: it.status || 'Proposed' }); });

    // edges, upstream → downstream
    (m.capabilities || []).forEach(function (x) { (x.objectives || []).forEach(function (o) { E(o, x.id, 'pm:enables', 'faint'); }); });
    m.initiatives.forEach(function (x) { E(x.portfolio, x.id, 'pm:inPortfolio'); (x.outcomes || []).forEach(function (o) { E(x.id, o, 'pm:targetsOutcome', 'faint'); }); });
    m.projects.forEach(function (x) { E(x.initiative, x.id, 'pm:inInitiative'); });
    (m.personaInstances || []).forEach(function (x) { E(x.persona, x.id, 'job:instanceOf'); });
    m.jobs.forEach(function (x) { E(x.persona, x.id, 'job:performedBy'); });
    m.jobSteps.forEach(function (x) { E(x.job, x.id, 'job:stepOf'); });
    m.outcomes.forEach(function (x) {
      E(x.step, x.id, 'job:outcomeOf'); (x.evidence || []).forEach(function (p) { E(p, x.id, 'job:evidencedBy', 'faint'); });
      (x.objectives || []).forEach(function (o) { E(o, x.id, 'map:servesObjective', 'strategy'); }); (x.policies || []).forEach(function (p) { E(p, x.id, 'map:governedBy', 'policy'); });
      ['refines', 'dependsOn', 'contributesTo'].forEach(function (k) { (x[k] || []).forEach(function (t) { E(t, x.id, 'map:' + k, 'map'); }); });
      (x.conflictsWith || []).forEach(function (t) { if (x.id < t || !(has[t] && (by(m.outcomes)[t] || {}).conflictsWith || []).length) E(x.id, t, 'map:conflictsWith', 'conflict'); });
    });
    m.features.forEach(function (x) {
      if (isSub(x)) E(x.parent, x.id, 'pm:subFeatureOf'); else E(x.project, x.id, 'pm:inProject'); (x.outcomes || []).forEach(function (o) { E(o, x.id, 'pm:addressesOutcome'); });
      (x.capabilities || []).forEach(function (c) { E(c, x.id, 'map:realizesCapability', 'strategy'); }); (x.objectives || []).forEach(function (o) { E(o, x.id, 'map:servesObjective', 'strategy'); });
      (x.policies || []).forEach(function (p) { E(p, x.id, 'map:governedBy', 'policy'); });
      ['dependsOn', 'contributesTo'].forEach(function (k) { (x[k] || []).forEach(function (t) { E(t, x.id, 'map:' + k, 'map'); }); });
      (x.conflictsWith || []).forEach(function (t) { if (x.id < t) E(x.id, t, 'map:conflictsWith', 'conflict'); });
    });
    (m.reviews || []).forEach(function (x) { E(x.of, x.id, 'gov:reviewOf', 'attach'); });
    m.needs.forEach(function (x) { E(x.instance, x.id, 'req:forPersonaInstance'); E(x.step, x.id, 'req:atJobStep', 'faint'); });
    m.reqs.filter(LIVE_REQ).forEach(function (x) {
      E(x.need, x.id, 'req:derivesFrom'); E(x.feature, x.id, 'req:allocatedTo'); E(x.outcome, x.id, 'req:addressesOutcome', 'faint'); E(x.parent, x.id, 'req:refines');
      (x.policies || []).forEach(function (p) { E(p, x.id, 'req:governedBy', 'policy'); });
      if (ANCHORS.indexOf(x.rv) >= 0) E('RV:' + x.rv, x.id, 'req:rightValueAlignment', 'anchor');
      (x.dps || []).forEach(function (d) { E(x.id, d, 'req:satisfiedBy'); }); (x.criteria || []).forEach(function (a) { E(x.id, a, 'req:hasCriterion'); });
    });
    m.des.forEach(function (x) { (x.dps || []).forEach(function (d) { E(d, x.id, 'spec:realizes'); }); });
    nodes.filter(function (n) { return n.stage === 'finding'; }).forEach(function (n) { (n.elems || []).forEach(function (e) { E(e, n.id, 'req:aboutRequirement', 'attach'); }); });
    (m.baselines || []).forEach(function (b) { ((b.snap || {}).reqs || []).forEach(function (r) { E(r.id, b.id, 'spec:inBaseline', 'faint'); }); });
    Object.keys(lastRes).forEach(function (k) { var r = lastRes[k]; E(r.ac, r.id, 'spec:verifies'); E(r.baseline, r.id, 'spec:builtAgainst', 'faint'); });
    roadmapItems(m).forEach(function (it) { (it.fulfils || []).forEach(function (x) { E(x, it.id, 'pm:fulfils'); }); (it.dependsOn || []).forEach(function (d) { E(d, it.id, 'pm:dependsOn', 'faint'); }); });
    (m.suspects || []).forEach(function (s) { if (s.status === 'Suspect') E(s.up, s.down, 'gov:SuspectLink ' + s.id, 'suspect'); });
    return { nodes: nodes, edges: edges, byId: has };
  }

  // Upstream and downstream of one node. Attached records (reviews, findings) of every node reached come with it.
  function trace(G, id, dir) {
    var out = {}, inn = {};
    G.edges.forEach(function (e) { if (e.cls === 'suspect') return; (out[e.from] = out[e.from] || []).push(e); (inn[e.to] = inn[e.to] || []).push(e); });
    function walk(start, idx, key, skipAttach) {
      var seen = new Set([start]), q = [start];
      while (q.length) { var n = q.shift(); (idx[n] || []).forEach(function (e) { if (skipAttach && e.cls === 'attach') return; if (key === 'from' && e.cls === 'faint' && e.rel === 'pm:targetsOutcome') return; var x = e[key]; if (!seen.has(x)) { seen.add(x); q.push(x); } }); }
      return seen;
    }
    var up = dir === 'down' ? new Set([id]) : walk(id, inn, 'from', true), down = dir === 'up' ? new Set([id]) : walk(id, out, 'to', false);
    var all = new Set(); up.forEach(function (x) { all.add(x); }); down.forEach(function (x) { all.add(x); });
    Array.from(all).forEach(function (n) { (out[n] || []).forEach(function (e) { if (e.cls === 'attach') all.add(e.to); }); });
    return { up: up, down: down, all: all };
  }

  // ── Recording decisions (governance records, logged as change records) ─────────────
  function nextId(arr, pre) { var n = 0; (arr || []).forEach(function (x) { var k = parseInt(String(x.id).replace(pre, ''), 10); if (!isNaN(k)) n = Math.max(n, k); }); return pre + String(n + 1).padStart(2, '0'); }
  // Downstream approved links an upstream change makes doubtful: outcome → features that address it; feature → sub-features and requirements on it.
  function downstreamOf(m, id) {
    var res = [];
    m.features.forEach(function (f) { if (approved(f) && ((f.outcomes || []).indexOf(id) >= 0 || f.parent === id)) res.push(f.id); });
    m.reqs.filter(LIVE_REQ).forEach(function (r) { if (r.feature === id && (r.status === 'Validated' || r.status === 'Active')) res.push(r.id); });
    return res;
  }
  function recordReview(m, of, decision, reviewer, rights, note, kind) {
    kind = kind || 'Human';
    var x = m.outcomes.find(function (o) { return o.id === of; }) || m.features.find(function (f) { return f.id === of; });
    if (!x) throw new Error(of + ' is not an outcome or feature');
    var was = x.status, rv = { id: nextId(m.reviews, 'RV-'), of: of, decision: decision, reviewer: reviewer, kind: kind, rights: rights, at: new Date().toISOString(), note: note || '' };
    m.reviews.push(rv);
    if (kind === 'Human') x.status = decision;
    window.REM.log(m, 'review', of, (kind === 'Human' ? 'Review ' : 'Agent recommendation ') + rv.id + ': ' + decision + ' by ' + reviewer + (rights ? ' (' + rights + ')' : '') + (note ? '. ' + note : '.'));
    var flagged = [];
    if (kind === 'Human' && was === 'Approved' && decision !== 'Approved') {
      var cause = m.changes[0].id;
      downstreamOf(m, of).forEach(function (d) {
        if (m.suspects.some(function (s) { return s.up === of && s.down === d && s.status === 'Suspect'; })) return;
        var sl = { id: nextId(m.suspects, 'SL-'), up: of, down: d, cause: cause, status: 'Suspect', clearedBy: '', note: of + ' was set to ' + decision + ' while ' + d + ' depended on it.' };
        m.suspects.push(sl); flagged.push(sl.id);
      });
      if (flagged.length) window.REM.log(m, 'flag-suspect-links', of, 'Flagged ' + flagged.join(', ') + ' (LX-02).');
    }
    if (kind === 'Human' && decision === 'Approved') m.suspects.forEach(function (s) { if (s.down === of && s.status === 'Suspect') { s.status = 'Cleared'; s.clearedBy = reviewer; s.note += ' Cleared by re-review ' + rv.id + '.'; } });
    return { review: rv, flagged: flagged };
  }
  function clearSuspect(m, id, reviewer, note) {
    var s = m.suspects.find(function (x) { return x.id === id; }); if (!s) return null;
    s.status = 'Cleared'; s.clearedBy = reviewer; if (note) s.note += ' ' + note;
    window.REM.log(m, 'clear-suspect', id, 'Suspect link ' + id + ' (' + s.up + ' → ' + s.down + ') cleared by ' + reviewer + (note ? ': ' + note : '.'));
    return s;
  }
  function accept(m, key, by, note) {
    m.dispositions = m.dispositions || {}; m.dispositions['lin|' + key] = 'Accepted by ' + by + (note ? ': ' + note : '');
    window.REM.log(m, 'disposition', key, 'Advisory lineage finding ' + key + ' accepted by ' + by + (note ? ': ' + note : '.'));
  }

  window.RLIN = { data: D, rule: RULE, check: check, blocking: blocking, gate: gate, byLevel: byLevel, measures: measures, build: build, trace: trace, roadmapItems: roadmapItems,
    reviewsOf: reviewsOf, latestHuman: latestHuman, downstreamOf: downstreamOf, recordReview: recordReview, clearSuspect: clearSuspect, accept: accept, anchors: ANCHORS, ruleSet: D.ruleSet };
})();
