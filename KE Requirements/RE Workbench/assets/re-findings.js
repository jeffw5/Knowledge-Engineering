/* RE Workbench — check runs and findings in the REG (RE Workbench 1.10.0).
   Every run of the consistency checks (RECHK) and the lineage rules (RLIN) is recorded as a
   gov:CheckRun, and the findings of the latest run per source as req:RequirementsFinding
   (gov:LineageFinding or req:ConsistencyFinding), so lineage modelling can query them in GraphDB.

   A run is recorded when its result differs from the last recorded run of that source, or when
   a person asks for it (force). Re-rendering a page with the same result adds nothing.
   Run records are kept (the newest 200); findings are kept for the latest run of each source.
   Requires re-model.js; uses re-checks.js and re-lineage.js when the page loads them. */
(function () {
  'use strict';
  var MAX_RUNS = 200;
  function norm(source, list) {
    return (list || []).map(function (f) {
      if (source === 'lineage') return { rule: f.rule, severity: f.effect, subject: f.node, rel: f.rel || '', msg: f.msg, disposition: f.disp ? String(f.disp) : '' };
      return { rule: f.check, severity: f.sev === 'block' ? 'blocking' : f.sev, subject: (f.elems || [])[0] || '', rel: (f.elems || []).slice(1).join(' '), msg: f.msg,
        disposition: f.disp ? String(f.disp) : '' };
    }).sort(function (a, b) { return (a.rule + a.subject + a.rel + a.msg).localeCompare(b.rule + b.subject + b.rel + b.msg); });
  }
  function signature(F) { return JSON.stringify(F); }
  function lastRun(m, source) { return (m.checkRuns || []).filter(function (r) { return r.source === source; }).sort(function (a, b) { return String(b.at).localeCompare(String(a.at)); })[0] || null; }
  function findingsOf(m, source) { return (m.checkFindings || []).filter(function (f) { return f.source === source; }); }
  function stored(m, source) {
    return findingsOf(m, source).map(function (f) { return { rule: f.rule, severity: f.severity, subject: f.subjectId || '', rel: f.rel || '', msg: f.msg, disposition: f.disposition || '' }; })
      .sort(function (a, b) { return (a.rule + a.subject + a.rel + a.msg).localeCompare(b.rule + b.subject + b.rel + b.msg); });
  }

  // Records one run. Returns the run record, or null when nothing changed.
  function record(m, source, list, opts) {
    opts = opts || {};
    var F = norm(source, list), last = lastRun(m, source);
    if (!opts.force && last && signature(stored(m, source)) === signature(F)) return null;
    var at = new Date().toISOString(), stamp = at.replace(/[-:TZ.]/g, '').slice(0, 14);
    var id = 'RUN-' + stamp + '-' + (source === 'lineage' ? 'LIN' : 'CON');
    if ((m.checkRuns || []).some(function (r) { return r.id === id; })) id += '-' + ((m.checkRuns || []).length + 1);
    var blocking = F.filter(function (f) { return f.severity !== 'advisory'; }).length;
    var run = { id: id, source: source, at: at, ruleSet: source === 'lineage' ? (window.RLIN ? window.RLIN.ruleSet : '') : 'RE consistency checks (REA §13.1)',
      total: F.length, blocking: blocking, advisory: F.length - blocking, by: opts.by || 'RE Workbench' };
    m.checkRuns = [run].concat(m.checkRuns || []).slice(0, MAX_RUNS);
    var known = function (id) { return window.REM && window.REM.find(m, id); };
    m.checkFindings = (m.checkFindings || []).filter(function (f) { return f.source !== source; }).concat(F.map(function (f, i) {
      return { id: id + '-' + String(i + 1).padStart(3, '0'), run: id, source: source, rule: f.rule, severity: f.severity, subject: known(f.subject) ? f.subject : '', subjectId: f.subject, rel: f.rel, msg: f.msg, disposition: f.disposition };
    }));
    return run;
  }
  // Runs whatever checks the page has loaded and records each. Saves when anything was recorded.
  function recordAll(m, opts) {
    var runs = [];
    if (window.RECHK) { var r1 = record(m, 'consistency', window.RECHK.run(m), opts); if (r1) runs.push(r1); }
    if (window.RLIN) { var r2 = record(m, 'lineage', window.RLIN.check(m), opts); if (r2) runs.push(r2); }
    if (runs.length && (!opts || opts.save !== false) && window.REM) window.REM.save(m);
    return runs;
  }
  window.REF = { record: record, recordAll: recordAll, lastRun: lastRun, findingsOf: findingsOf };
})();
