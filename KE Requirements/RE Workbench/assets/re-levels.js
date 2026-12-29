/* RE Workbench 2.0 — shared helpers for the three levels (REA 2.0 §12): what each level holds, its mapping
   links, navigation between tools, and small renderers. Needs re-model.js, re-lineage.js and re-ui.js. */
(function () {
  var LEVELS = {
    outcome: { key: 'outcome', label: 'Desired outcomes', one: 'outcome', coll: 'outcomes', links: ['refines', 'dependsOn', 'conflictsWith', 'contributesTo'], readOnly: {},
      text: function (x) { return x.text; }, rules: ['LO-06', 'LO-07', 'LX-01'] },
    requirement: { key: 'requirement', label: 'Requirements (features and sub-features)', one: 'requirement', coll: 'features', links: ['dependsOn', 'conflictsWith', 'contributesTo'], readOnly: { refines: 'parent' },
      text: function (x) { return x.name; }, rules: ['LR-05', 'LR-06', 'LX-01'] },
    specification: { key: 'specification', label: 'Specifications (SysML v2 shall-statements)', one: 'shall-statement', coll: 'reqs', links: ['dependsOn', 'conflictsWith'], readOnly: { refines: 'parent' },
      text: function (x) { return x.statement; }, rules: ['LX-01'] }
  };
  var LINK_LABEL = { refines: 'Refines', dependsOn: 'Depends on', conflictsWith: 'Conflicts with', contributesTo: 'Contributes to' };
  var LINK_TERM = { outcome: { refines: 'map:refines', dependsOn: 'map:dependsOn', conflictsWith: 'map:conflictsWith', contributesTo: 'map:contributesTo' },
    requirement: { refines: 'pm:subFeatureOf', dependsOn: 'map:dependsOn', conflictsWith: 'map:conflictsWith', contributesTo: 'map:contributesTo' },
    specification: { refines: 'req:refines', dependsOn: 'req:dependsOn', conflictsWith: 'req:conflictsWith' } };
  var LIVE = function (r) { return r.status !== 'Withdrawn' && r.status !== 'Deprecated'; };
  function items(m, level) { var L = LEVELS[level], a = m[L.coll] || []; return level === 'specification' ? a.filter(LIVE) : a; }
  // Opens a tool (registry id) or a page with a query string, in the RE Workbench shell when there is one.
  function go(target) {
    var isUrl = /\.html/.test(target);
    if (window.top !== window) window.top.postMessage(isUrl ? { type: 'ke-open', url: new URL(target, location.href).href } : { type: 'ke-open', tool: target }, '*');
    else location.href = isUrl ? target : target + '.html';
  }
  // Tool ids that are views of another page
  var VIEW = { authoring: 're-authoring.html', explorer: 'reg-explorer.html', 'outcome-approval': 'lineage.html?view=oreview', 'feature-approval': 'lineage.html?view=freview', 'map-outcome': 'mappings.html?level=outcome', 'map-requirement': 'mappings.html?level=requirement',
    'map-specification': 'mappings.html?level=specification', 'checks-outcome': 'level-checks.html?level=outcome', 'checks-requirement': 'level-checks.html?level=requirement',
    'checks-specification': 'level-checks.html?level=specification', 'checks-release': 'level-checks.html?level=release' };
  function wire() {
    document.addEventListener('click', function (e) { var g = e.target.closest('[data-goto]'); if (!g) return; e.preventDefault(); var t = g.dataset.goto; go(window.top !== window ? t : (VIEW[t] || t)); });
  }
  function status(s) { s = s || 'Proposed'; var c = s === 'Approved' || s === 'Active' || s === 'Released' || s === 'Passed' ? 'ok' : s === 'Rejected' || s === 'Failed' ? 'bad' : 'warn'; return '<span class="chip ' + c + '">' + window.REM.esc(s) + '</span>'; }
  function chipList(ids, title) { return (ids || []).length ? ids.map(function (x) { return '<span class="chip" title="' + window.REM.esc(title ? title(x) : x) + '">' + window.REM.esc(x) + '</span>'; }).join(' ') : '<span class="faint">—</span>'; }
  function nextId(arr, pre, w) { var n = 0; (arr || []).forEach(function (x) { var k = parseInt(String(x.id).replace(pre, ''), 10); if (!isNaN(k)) n = Math.max(n, k); }); return pre + String(n + 1).padStart(w || 2, '0'); }
  function violationsFor(V, id) { return V.filter(function (v) { return v.node === id && !v.disp; }); }
  function dots(V, id) {
    var b = V.filter(function (v) { return v.node === id && v.effect !== 'advisory'; }).length, a = V.filter(function (v) { return v.node === id && v.effect === 'advisory' && !v.disp; }).length;
    return (b ? '<span class="chip bad" title="blocking rule violations">' + b + '</span> ' : '') + (a ? '<span class="chip warn" title="advisory rule violations">' + a + '</span>' : '') || '<span class="chip ok">Pass</span>';
  }
  window.RLEV = { LEVELS: LEVELS, LINK_LABEL: LINK_LABEL, LINK_TERM: LINK_TERM, items: items, go: go, wire: wire, status: status, chipList: chipList, nextId: nextId, violationsFor: violationsFor, dots: dots, VIEW: VIEW };
})();
