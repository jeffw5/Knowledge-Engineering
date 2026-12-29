/* RE Workbench 2.5.0 · Requirements package import (REA 2.1 §12.10, RE-D21).
   A package is JSON: { format:'ke-reg-requirements-package', formatVersion, id, version, title, records:{ <REG collection>: [ {id, …} ] } }.
   Records land as Draft or Proposed whatever the package says; an id already in the REG is a conflict and is skipped unless replace is chosen. */
(function (root) {
  var FORMAT = 'ke-reg-requirements-package';
  var APPROVED = ['Approved', 'Active', 'Validated', 'Released', 'Baselined'];
  // Two records are the same when they say the same thing: key order, empty values and the order of id lists are ignored,
  // because a record read back from GraphDB comes back in that form.
  function canon(v) {
    if (Array.isArray(v)) { var a = v.map(canon).filter(function (x) { return x !== undefined; }); if (!a.length) return undefined; return a.every(function (x) { return typeof x === 'string'; }) ? a.slice().sort() : a; }
    if (v && typeof v === 'object') { var o = {}, n = 0; Object.keys(v).sort().forEach(function (k) { var c = canon(v[k]); if (c !== undefined) { o[k] = c; n++; } }); return n ? o : undefined; }
    if (v === '' || v == null) return undefined;
    return String(v);
  }
  function same(a, b) { return JSON.stringify(canon(a)) === JSON.stringify(canon(b)); }
  function schema() { var s = {}; (root.REG && root.REG.schema || []).forEach(function (c) { s[c.key] = c; }); return s; }
  function draftStatus(k, v) {
    if (v == null) return v;
    if (APPROVED.indexOf(v) < 0) return v;
    return k === 'reqs' ? 'Draft' : 'Proposed';
  }
  // Checks the package against the REG schema and the current model; returns what an import would do.
  function inspect(pkg, m) {
    var S = schema(), out = { errors: [], warnings: [], counts: {}, total: 0, conflicts: 0, demoted: 0 };
    if (!pkg || typeof pkg !== 'object') { out.errors.push('Not a JSON object.'); return out; }
    if (pkg.format !== FORMAT) out.errors.push('format is "' + pkg.format + '", expected "' + FORMAT + '".');
    if (!pkg.id || !pkg.version) out.errors.push('The package needs an id and a version.');
    var R = pkg.records || {};
    if (typeof R !== 'object' || Array.isArray(R)) { out.errors.push('records must be an object of REG collections.'); return out; }
    var ids = {};  // every id in the package or the model, for reference checks
    Object.keys(S).forEach(function (k) { (m[k] || []).forEach(function (o) { ids[k + ':' + o.id] = 1; }); });
    Object.keys(R).forEach(function (k) { if (Array.isArray(R[k])) R[k].forEach(function (o) { if (o && o.id) ids[k + ':' + o.id] = 1; }); });
    Object.keys(R).forEach(function (k) {
      if (!S[k]) { out.errors.push('Unknown collection "' + k + '".'); return; }
      if (!Array.isArray(R[k])) { out.errors.push(k + ' must be a list.'); return; }
      var c = { add: 0, conflict: 0, same: 0 }, seen = {};
      R[k].forEach(function (o, i) {
        if (!o || !o.id) { out.errors.push(k + '[' + i + '] has no id.'); return; }
        if (seen[o.id]) out.errors.push(k + ' ' + o.id + ' appears twice.'); seen[o.id] = 1;
        var ex = (m[k] || []).find(function (x) { return x.id === o.id; });
        if (!ex) c.add++; else if (same(ex, o)) c.same++; else c.conflict++;
        if (APPROVED.indexOf(o.status) >= 0) out.demoted++;
        S[k].f.forEach(function (f) {
          if (f[2] !== 'ref' && f[2] !== 'refs') return;
          var v = f[0].split('.').reduce(function (x, y) { return x == null ? x : x[y]; }, o); if (v == null || v === '') return;
          (Array.isArray(v) ? v : [v]).forEach(function (t) { if (!ids[f[3] + ':' + t]) out.warnings.push(k + ' ' + o.id + ': ' + f[0] + ' points to ' + t + ', which is not in the package or the REG.'); });
        });
      });
      out.counts[k] = c; out.total += c.add + c.conflict; out.conflicts += c.conflict;
    });
    return out;
  }
  // Merges the package into the model. replace=true overwrites conflicting ids; otherwise they are skipped.
  function merge(m, pkg, replace) {
    var S = schema(), R = pkg.records || {}, res = { added: 0, replaced: 0, skipped: 0, unchanged: 0 };
    Object.keys(R).forEach(function (k) {
      if (!S[k] || !Array.isArray(R[k])) return;
      if (!Array.isArray(m[k])) m[k] = [];
      R[k].forEach(function (src) {
        var o = JSON.parse(JSON.stringify(src));
        if ('status' in o) o.status = draftStatus(k, o.status);
        S[k].f.forEach(function (f) { if (f[2] === 'refs' && !Array.isArray(o[f[0]]) && f[0].indexOf('.') < 0) o[f[0]] = o[f[0]] == null ? [] : [o[f[0]]]; });
        var i = m[k].findIndex(function (x) { return x.id === o.id; });
        if (i < 0) { m[k].push(o); res.added++; }
        else if (same(m[k][i], o)) res.unchanged++;
        else if (replace) { m[k][i] = o; res.replaced++; }
        else res.skipped++;
      });
    });
    m.meta = m.meta || {};
    m.meta.imports = (m.meta.imports || []).concat([{ id: pkg.id, version: pkg.version, title: pkg.title || '', at: new Date().toISOString(), added: res.added, replaced: res.replaced, skipped: res.skipped }]);
    if (root.REM) root.REM.log(m, 'import', pkg.id + ' ' + pkg.version, 'Imported requirements package ' + pkg.id + ' ' + pkg.version + (pkg.title ? ' (' + pkg.title + ')' : '') + ': ' + res.added + ' added, ' + res.replaced + ' replaced, ' + res.skipped + ' skipped as conflicts, ' + res.unchanged + ' already present. Records land as Draft or Proposed (RE-D21).');
    return res;
  }
  root.REIMP = { FORMAT: FORMAT, inspect: inspect, merge: merge };
  if (typeof module !== 'undefined') module.exports = root.REIMP;
})(typeof window !== 'undefined' ? window : this);
