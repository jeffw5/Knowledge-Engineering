/* RE Workbench — Customer 360 pin (RE Workbench 1.10.0, REA 1.2 §12; to be recorded in REA 1.3).
   Copies what the requirements flow traces to from the Customer 360 repository (value-kb) into the REG
   as job:, gov: and pm: records. Each copy keeps skos:exactMatch to its value-kb IRI, and every pin is
   recorded (gov:SourcePin) so a baseline can name the pin it was traced to.

   Customer 360 stays the store of record: the REG copy is read-only and is replaced by the next pin.
   Fields the REG adds (a demand request's feature, evidence from REG persona instances, REG reviews)
   are kept across pins.

   Input: a Customer 360 model from C360.buildModel (KE Workbench assets/c360-data.js), the study
   results from C360.studyResults(), and the C360 namespaces. No other dependencies. */
(function (root) {
  'use strict';
  var ACT = { fix: 'Fix', innovate: 'Innovate', protect: 'Protect', simplify: 'Simplify', keep: 'Maintain' };
  var KIND = { core: 'Functional', chain: 'Consumption chain', emotional: 'Emotional', social: 'Social', job: 'Functional' };
  var SEG = { PEO: 'PEO clients', NONPEO: 'Non-PEO employers', TOTAL: 'All employers' };
  var PINNED = ['personas', 'personaInstances', 'jobs', 'jobSteps', 'outcomes', 'demand', 'scores', 'valueGaps'];
  var REVIEW_PREFIX = 'RV-C360-';
  var DIRECTIONS = ['Minimize', 'Maximize', 'Increase', 'Decrease', 'Reduce', 'Eliminate', 'Avoid', 'Improve', 'Ensure', 'Shorten', 'Prevent', 'Lower', 'Raise'];

  function local(iri) { var s = String(iri || '').replace(/[\/#]+$/, ''); return s.slice(Math.max(s.lastIndexOf('/'), s.lastIndexOf('#')) + 1); }
  function words(s) { return String(s || '').replace(/[-_]+/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2').replace(/^./, function (c) { return c.toUpperCase(); }); }
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ('0000000' + (h >>> 0).toString(16)).slice(-8); }
  function clean(o) { Object.keys(o).forEach(function (k) { if (o[k] === undefined || o[k] === null || o[k] === '' || (Array.isArray(o[k]) && !o[k].length && k !== 'evidence' && k !== 'outcomes')) delete o[k]; }); return o; }
  function sortById(a) { return a.sort(function (x, y) { return String(x.id).localeCompare(String(y.id), undefined, { numeric: true }); }); }

  // ── plan: what the REG should hold after the pin ────────────────────────────────
  // opts: { personas: [ids] (default all), includeExample: bool, results: C360.studyResults(), score: C360.score, opp: C360.opp, NS: C360.NS, now: ISO }
  function plan(M, opts) {
    opts = opts || {};
    var NS = opts.NS, J = NS.jtbd, O = NS.orv, now = opts.now || new Date().toISOString(), notes = [];
    function idOf(iri) { var e = M.S[iri]; return (e && M.v1(e, J + 'hasIdentifier')) || local(iri); }
    var P = { personas: [], personaInstances: [], jobs: [], jobSteps: [], outcomes: [], reviews: [], scores: [], valueGaps: [], demand: [], notes: notes };

    // personas
    var want = opts.personas && opts.personas.length ? new Set(opts.personas) : null, pid = {};
    M.personas.forEach(function (p) {
      if (want && !want.has(p.id)) return;
      pid[p.iri] = p.id;
      P.personas.push(clean({ id: p.id, name: p.label, description: p.def, src: p.iri }));
    });

    // jobs: performed by their first executor among the pinned personas
    var jid = {}, emotional = {};
    Object.keys(M.jobs).forEach(function (k) {
      var j = M.jobs[k], ex = j.executors.filter(function (x) { return pid[x]; });
      if (!ex.length) return;
      jid[k] = j.id; if (j.kind === 'emotional') emotional[k] = true;
      P.jobs.push(clean({ id: j.id, name: j.stmt, persona: pid[ex[0]], participants: j.participants.filter(function (x) { return pid[x]; }).map(function (x) { return pid[x]; }), kind: KIND[j.kind] || 'Functional', src: k }));
    });

    // job steps: the job map steps (persona-jobs 0.4.0); a stage-level step stands in where a job has none
    var sid = {}, synth = {};
    Object.keys(M.mapSteps).forEach(function (k) {
      var s = M.mapSteps[k]; if (!jid[s.job]) return;
      var st = M.stepByIri[s.step], id = idOf(k).replace(/^JobStep-/, '');
      sid[k] = id;
      P.jobSteps.push(clean({ id: id, name: s.stmt, job: jid[s.job], order: s.order || (st ? st.order : 0), stage: st ? st.label : '', src: k }));
    });
    function stageStep(jobIri, stageIri) {
      var st = M.stepByIri[stageIri], key = jobIri + '|' + stageIri;
      if (synth[key]) return synth[key];
      var id = jid[jobIri] + '-' + (st ? (st.id || local(stageIri)) : 'stage').replace(/Step$/, '').toLowerCase();
      synth[key] = id;
      P.jobSteps.push(clean({ id: id, name: (st ? st.label : 'Unplaced') + ' (stage of ' + jid[jobIri] + ')', job: jid[jobIri], order: st ? st.order : 99, stage: st ? st.label : '' }));
      return id;
    }

    // persona instances: Appreciative Inquiry interviews with a pinned persona
    var iid = {};
    Object.keys(M.interviews).forEach(function (k) {
      var iv = M.interviews[k]; if (!pid[iv.persona]) return;
      iid[k] = iv.id;
      P.personaInstances.push(clean({ id: iv.id, name: iv.label, persona: pid[iv.persona], segment: [iv.profile, iv.size, iv.industry].filter(Boolean).join(' · '),
        source: 'Appreciative Inquiry interview' + (iv.date ? ' ' + iv.date : '') + (iv.interviewer ? ' by ' + iv.interviewer : ''), src: k }));
    });

    // outcomes
    var oid = {}, synthCount = 0;
    Object.keys(M.outcomes).forEach(function (k) {
      var o = M.outcomes[k]; if (!jid[o.job]) return;
      var step = sid[o.mapStep]; if (!step) { step = stageStep(o.job, o.step); synthCount++; }
      var first = String(o.stmt).trim().split(/\s+/)[0] || '', dir = DIRECTIONS.find(function (d) { return d.toLowerCase() === first.toLowerCase(); }) || first;
      var ev = (M.evidence[k] || []).map(function (x) { return iid[x.interview]; }).filter(Boolean).filter(function (x, i, a) { return a.indexOf(x) === i; });
      oid[k] = o.id;
      P.outcomes.push(clean({ id: o.id, text: o.stmt, step: step, direction: dir, metric: o.metric ? words(local(o.metric)) : '', kind: emotional[o.job] ? 'Emotional' : 'Functional',
        evidence: ev, theme: o.theme ? words(local(o.theme)) : '', src: k }));
    });
    if (synthCount) notes.push(synthCount + ' outcomes have no job map step in the source; they hang on a stage-level step per job. Load persona-jobs 0.4.0 into value-kb to pin the real steps.');
    var byOutId = {}; P.outcomes.forEach(function (o) { byOutId[o.id] = o; });

    // reviews recorded by Customer 360 Outcome Review: SME verdicts recommend, the decision maker decides
    var VERD = { 'approve': 'Approved', 'approve-with-edits': 'Revise', 'needs-discussion': 'Revise', 'reject': 'Rejected' };
    var DEC = { 'accepted': 'Approved', 'dropped': 'Rejected' };
    function who(e, prop) { var r = M.vs(e, O + prop)[0], re = r && M.S[r]; return (re && (M.v1(re, O + 'hasReviewerName') || M.v1(re, O + 'hasReviewerIdentifier'))) || (r ? local(r) : ''); }
    function item(e) { var id = M.v1(e, O + 'hasItemIdentifier'); if (id && byOutId[id]) return id; var c = M.vs(e, O + 'concernsItem')[0]; return c && oid[c] ? oid[c] : null; }
    Object.keys(M.S).forEach(function (k) {
      var e = M.S[k], dec = e.types.has(O + 'review-decision'), ir = e.types.has(O + 'item-review');
      if (!dec && !ir) return;
      var of = item(e); if (!of) return;
      var at = M.v1(e, O + 'hasRecordedTime') || M.v1(e, NS.dcterms + 'created') || M.v1(e, NS.dcterms + 'modified');
      if (dec) {
        var st = local(M.vs(e, O + 'hasDecisionStatus')[0] || '');
        P.reviews.push(clean({ id: REVIEW_PREFIX + local(k), of: of, decision: DEC[st] || 'Revise', reviewer: who(e, 'isDecidedBy'), kind: 'Human',
          rights: 'Outcome decision maker (Customer 360 Outcome Review)', at: at, note: M.v1(e, O + 'hasDecisionNote') || (st ? 'Customer 360 decision: ' + st : '') }));
      } else {
        var v = local(M.vs(e, O + 'hasVerdict')[0] || ''), role = local(M.vs(e, O + 'hasReviewRole')[0] || '');
        if (!VERD[v]) return;
        P.reviews.push(clean({ id: REVIEW_PREFIX + local(k), of: of, decision: VERD[v], reviewer: who(e, 'isReviewedBy'), kind: 'Human',
          rights: role === 'compliance-reviewer' ? 'Recommends (Compliance SME)' : 'Recommends (Business SME)', at: at, note: M.v1(e, O + 'hasReviewComment') || ('Customer 360 verdict: ' + v) }));
      }
    });
    if (M.review && M.review.source === 'browser') notes.push('Outcome Review decisions saved only in a browser are not pinned. Publish them to value-kb from Outcome Review first.');

    // value-gap scores from the Job Study
    var R = opts.results;
    if (R && R.R && (R.kind !== 'example' || opts.includeExample)) {
      var ex = R.kind === 'example', at = R.at ? new Date(R.at).toISOString() : undefined, study = R.name || (ex ? 'Job Study example data' : 'Job Study results');
      P.outcomes.forEach(function (o) {
        Object.keys(SEG).forEach(function (sg) {
          var v = R.R[sg] && R.R[sg][o.id]; if (!v) return;
          P.scores.push(clean({ id: 'VS-' + o.id + '-' + sg, outcome: o.id, segment: SEG[sg], importance: +v[0], satisfaction: +v[1], opportunity: opts.opp(v), n: +(v[2] || 0), study: study, example: ex, at: at }));
        });
        var s = opts.score(R, o.id);
        if (s) P.valueGaps.push(clean({ id: 'VG-' + o.id, outcome: o.id, gap: s.gap, ci: s.ci, significant: s.sig, action: ACT[s.act] || s.act, study: study, example: ex, at: at }));
      });
      if (ex) notes.push('The scores are the Job Study example data, marked job:exampleData true. Load real results in the Job Study before using them for a portfolio.');
    } else if (R && R.kind === 'example') notes.push('Only the Job Study example data is loaded, so no scores were pinned. Load real results in the Job Study, or include the example data.');
    else notes.push('No Job Study results are loaded, so no value-gap scores were pinned.');

    // demand requests from the Demand Gateway: candidate features, kept apart until a person promotes one
    Object.keys(M.demand).forEach(function (k) {
      var r = M.demand[k], outs = r.targets.map(function (t) { return oid[t.outcome]; }).filter(Boolean);
      var per = r.personas.map(function (x) { return pid[x]; }).filter(Boolean);
      if (!outs.length && !per.length && want) return;
      P.demand.push(clean({ id: r.id, name: r.label, statement: r.statement, type: words(local(r.type)), status: words(local(r.status)), value: r.value || undefined, priority: r.priority || undefined,
        effort: r.effort, wave: r.wave, outcomes: outs, personas: per, src: k }));
    });

    PINNED.concat(['reviews']).forEach(function (k) { sortById(P[k]); });
    return P;
  }

  // ── diff and apply ──────────────────────────────────────────────────────────────
  function sig(o) { var c = Object.assign({}, o); delete c.status; return JSON.stringify(Object.keys(c).sort().map(function (k) { return [k, c[k]]; })); }
  function isPinned(k, x) { return k === 'scores' || k === 'valueGaps' ? true : !!x.src; }
  function diff(m, P) {
    var D = {}, inst = new Set(P.personaInstances.map(function (x) { return x.id; }));
    PINNED.concat(['reviews']).forEach(function (k) {
      var cur = (m[k] || []).filter(function (x) { return k === 'reviews' ? String(x.id).indexOf(REVIEW_PREFIX) === 0 : isPinned(k, x); });
      var byId = {}; cur.forEach(function (x) { byId[x.id] = x; });
      var d = { add: [], change: [], remove: [], same: 0 }, seen = {};
      P[k].forEach(function (x) { seen[x.id] = 1; var y = byId[x.id]; if (!y) d.add.push(x.id); else if (sig(strip(k, y, inst)) !== sig(x)) d.change.push(x.id); else d.same++; });
      cur.forEach(function (x) { if (!seen[x.id]) d.remove.push(x.id); });
      D[k] = d;
    });
    return D;
  }
  // REG-side additions that the source does not carry
  function strip(k, y, inst) {
    var c = JSON.parse(JSON.stringify(y));
    if (k === 'outcomes') { delete c.status; c.evidence = (c.evidence || []).filter(function (e) { return inst.has(e); }); }
    if (k === 'demand') delete c.feature;
    return clean(c);
  }

  // meta: { repo, origin, study, by }. Returns { pin, diff, flagged }.
  function apply(m, P, meta) {
    var R = root.RLIN, D = diff(m, P), flagged = [], now = new Date().toISOString(), pinnedIds = {};
    var c360Inst = new Set(P.personaInstances.map(function (x) { return x.id; }));
    var before = {}; PINNED.forEach(function (k) { (m[k] || []).forEach(function (x) { before[k + '|' + x.id] = x; }); });

    PINNED.forEach(function (k) {
      var keep = (m[k] || []).filter(function (x) { return !isPinned(k, x) && !P[k].some(function (y) { return y.id === x.id; }); });
      var next = P[k].map(function (x) {
        var y = JSON.parse(JSON.stringify(x)), old = before[k + '|' + x.id];
        if (old && k === 'outcomes') y.evidence = (y.evidence || []).concat((old.evidence || []).filter(function (e) { return !c360Inst.has(e) && y.evidence.indexOf(e) < 0; }));
        if (old && k === 'demand' && old.feature) y.feature = old.feature;
        // Persona Registry fields the REG owns survive a re-pin; Customer 360 fields (name, persona model, segment, evidence) are replaced.
        if (old && k === 'personaInstances') ['kind', 'organization', 'role', 'description', 'status', 'steward', 'edited', 'editedBy'].forEach(function (f) { if (old[f] != null && old[f] !== '') y[f] = old[f]; });
        if (k === 'outcomes') y.status = old ? old.status || 'Proposed' : 'Proposed';
        pinnedIds[k + '|' + y.id] = 1;
        return y;
      });
      m[k] = keep.concat(next);
    });
    m.reviews = (m.reviews || []).filter(function (r) { return String(r.id).indexOf(REVIEW_PREFIX) !== 0; }).concat(JSON.parse(JSON.stringify(P.reviews)));

    // the pin record and its change record
    var n = (m.pins || []).filter(function (p) { return /^PIN-\d+$/.test(p.id); }).length + 1, counts = ['personas', 'jobs', 'jobSteps', 'outcomes', 'personaInstances', 'reviews', 'scores', 'valueGaps', 'demand'].map(function (k) { return P[k].length + ' ' + LABEL[k]; }).join(' · ');
    var pin = { id: 'PIN-' + String(n).padStart(3, '0'), source: 'Customer 360', repo: meta.repo || 'value-kb', origin: meta.origin || '', at: now, contents: counts, hash: hash(JSON.stringify(P, function (k, v) { return k === 'notes' ? undefined : v; })), study: meta.study || '', by: meta.by || 'Jeffrey Wallk' };
    m.pins = [pin].concat(m.pins || []);
    m.meta = m.meta || {}; m.meta.c360Pin = pin.id + ' · ' + pin.at.slice(0, 10) + ' · ' + pin.hash;
    var changed = Object.keys(D).map(function (k) { var d = D[k]; return d.add.length + d.change.length + d.remove.length ? LABEL[k] + ' +' + d.add.length + ' ~' + d.change.length + ' −' + d.remove.length : null; }).filter(Boolean);
    root.REM.log(m, 'pin-customer-360', pin.id, 'Pinned Customer 360 from ' + pin.origin + ' (' + counts + '). ' + (changed.length ? 'Changes: ' + changed.join('; ') + '.' : 'No changes since the last pin.'));
    var cause = m.changes[0].id;

    // outcome status follows the latest review by a person; a changed or no-longer-approved outcome makes its downstream links suspect (LX-02)
    m.outcomes.forEach(function (o) {
      if (!pinnedIds['outcomes|' + o.id]) return;
      var h = R ? R.latestHuman(m, o.id) : null, old = before['outcomes|' + o.id], was = old ? old.status : null;
      o.status = h ? h.decision : 'Proposed';
      var reworded = old && (old.text !== o.text || old.step !== o.step), lost = was === 'Approved' && o.status !== 'Approved';
      if ((reworded || lost) && R && R.downstreamOf) {
        R.downstreamOf(m, o.id).forEach(function (d) {
          if (m.suspects.some(function (s) { return s.up === o.id && s.down === d && s.status === 'Suspect'; })) return;
          var sl = { id: nextId(m.suspects, 'SL-'), up: o.id, down: d, cause: cause, status: 'Suspect', clearedBy: '', note: o.id + (reworded ? ' changed in Customer 360' : ' is now ' + o.status) + ' while ' + d + ' depended on it (' + pin.id + ').' };
          m.suspects.push(sl); flagged.push(sl.id);
        });
      }
    });
    if (flagged.length) root.REM.log(m, 'flag-suspect-links', pin.id, 'Flagged ' + flagged.join(', ') + ' after ' + pin.id + ' (LX-02).');
    return { pin: pin, diff: D, flagged: flagged };
  }
  function nextId(a, pre) { var mx = 0; (a || []).forEach(function (x) { var k = String(x.id).match(new RegExp('^' + pre + '(\\d+)$')); if (k) mx = Math.max(mx, +k[1]); }); return pre + String(mx + 1).padStart(2, '0'); }
  var LABEL = { personas: 'personas', personaInstances: 'persona instances', jobs: 'jobs', jobSteps: 'job steps', outcomes: 'outcomes', reviews: 'reviews', scores: 'scores', valueGaps: 'value gaps', demand: 'demand requests' };

  root.REPIN = { plan: plan, diff: diff, apply: apply, PINNED: PINNED, LABEL: LABEL, REVIEW_PREFIX: REVIEW_PREFIX, hash: hash };
})(typeof window !== 'undefined' ? window : globalThis);
