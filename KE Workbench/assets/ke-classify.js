/* ==========================================================================
   KE Workbench — governed-artifact classification in the SKL.

   Design rule: a policy, standard, guideline, rule, constraint, logic, calculation
   or measure is identified by its relations to governed SKL concepts, never by an
   attribute value or an rdf:type:
     ccl:hasArtifactKind     what it is (core policy, rules, requirements, logic, measure taxonomies)
     ccl:hasDeonticModality  obligation / prohibition / permission (core policy taxonomy)
     ccl:hasRuleForm         threshold, timing, derivation, guardrail, kind of calculation …
     ccl:aboutSubject        rule domain taxonomy
     ccl:appliesInJurisdiction / ccl:appliesAtJurisdictionLevel / ccl:appliesAtLocationType
                             jurisdiction taxonomy; core location taxonomy (levels, site types)
     ccl:derivesFrom         the regulation, statute, standard, policy or rule it derives from
                             (policy registry, peo-es laws, ke-scheme standards)
     ccl:calculatedBy / ccl:calculates / ccl:definedBy / ccl:relatedArtifact
   The relations live in the graph https://www.insperity.com/resource/governance-artifact/,
   built from the SSOT store by assets/ke-classify.ru (the same update
   ingest/classify_governance.py runs).

   KeClassify.refresh()   rebuild the graph (the SSOT store calls it after an Editor save)
   KeClassify.load()      { byId: { notation: { iri, rels:[{p,c,label,notation}], anc:Set, kindAnc:Set } }, labels: {iri: label} }
   KeClassify.kindOf(id)  'measure' | 'calc' | 'con' | 'logic' | 'rule' | 'policy' | 'standard' | 'guideline' | 'law' (from hasArtifactKind + skos:broader*)
   KeClassify.isA(id, c)  related to concept c or to a narrower concept, through any classification
   KeClassify.chips(id)   HTML for an artifact's relations (after load())
   ========================================================================== */
(function () {
  var SCRIPT = document.currentScript && document.currentScript.src;
  var RU_URL = SCRIPT ? SCRIPT.replace(/ke-classify\.js(\?.*)?$/, 'ke-classify.ru') : '../assets/ke-classify.ru';
  var INST = 'https://www.insperity.com/resource/governance-artifact/';
  var CCL = 'https://www.insperity.com/ontology/core-classification/';
  var SKOS = 'http://www.w3.org/2004/02/skos/core#';
  var CLASSIFY = ['hasArtifactKind', 'hasDeonticModality', 'hasRuleForm', 'aboutSubject',
                  'appliesInJurisdiction', 'appliesAtJurisdictionLevel', 'appliesAtLocationType', 'measureDefinedBy'];
  var LINKS = ['derivesFrom', 'calculatedBy', 'calculates', 'definedBy'];
  var NAME = { hasArtifactKind: 'Kind', hasDeonticModality: 'Norm', hasRuleForm: 'Form', aboutSubject: 'Subject',
               appliesInJurisdiction: 'Jurisdiction', appliesAtJurisdictionLevel: 'Level', appliesAtLocationType: 'Location', measureDefinedBy: 'Measure',
               derivesFrom: 'Derives from', calculatedBy: 'Calculated by', calculates: 'Calculates', definedBy: 'Defined by' };

  function repo() {
    var q = null; try { q = new URLSearchParams(location.search).get('repo'); } catch (e) {}
    var ls = null; try { ls = localStorage.getItem('ke-repo'); } catch (e) {}
    return q || ls || 'value-kb';
  }
  function ep() { return '/graphdb/repositories/' + encodeURIComponent(repo()); }
  async function post(url, body, ctype, accept, ms) {
    var ac = new AbortController(), t = setTimeout(function () { ac.abort(); }, ms || 60000);
    try {
      var h = { 'Content-Type': ctype }; if (accept) h.Accept = accept;
      var r = await fetch(url, { method: 'POST', headers: h, body: body, signal: ac.signal });
      if (!r.ok) { var tx = ''; try { tx = (await r.text()).slice(0, 200); } catch (e) {} throw new Error('GraphDB answered HTTP ' + r.status + (tx ? ': ' + tx : '')); }
      return r;
    } catch (e) { if (e.name === 'AbortError') throw new Error('GraphDB did not answer in time'); throw e; }
    finally { clearTimeout(t); }
  }
  async function select(q) {
    var r = await post(ep() + '?infer=false', q, 'application/sparql-query', 'application/sparql-results+json');
    return (await r.json()).results.bindings;
  }
  var P = 'PREFIX ccl: <' + CCL + '>\nPREFIX skos: <' + SKOS + '>\n';
  var LABEL = 'OPTIONAL { GRAPH ?lg { ?c skos:prefLabel|<http://www.w3.org/2000/01/rdf-schema#label> ?label FILTER(LANG(?label) = "en" || LANG(?label) = "") } }';

  function status(text, err) {
    var b = document.getElementById('ke-ssot-banner'); if (!b) return;
    var s = document.getElementById('ke-skl-status');
    if (!s) { s = document.createElement('span'); s.id = 'ke-skl-status'; b.appendChild(s); }
    s.textContent = ' · ' + text; s.style.color = err ? '#B03A2E' : '';
  }

  var cache = null, refreshing = null;
  async function refresh() {
    if (refreshing) return refreshing;
    refreshing = (async function () {
      try {
        var r = await fetch(RU_URL, { cache: 'no-store' });
        if (!r.ok) throw new Error('could not read ke-classify.ru (HTTP ' + r.status + ')');
        await post(ep() + '/statements', await r.text(), 'application/sparql-update', null, 120000);
        cache = null;
        status('SKL classification rebuilt ' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
        try { window.dispatchEvent(new CustomEvent('ke-classified')); } catch (e) {}
        return true;
      } catch (e) { status('SKL classification not rebuilt: ' + e.message, true); throw e; }
      finally { refreshing = null; }
    })();
    return refreshing;
  }

  async function load() {
    if (cache) return cache;
    var vals = CLASSIFY.concat(LINKS).map(function (p) { return 'ccl:' + p; }).join(' ');
    var rels = await select(P + 'SELECT ?n ?a ?p ?c ?label ?cn WHERE { GRAPH <' + INST + '> { ?a skos:notation ?n ; ?p ?c . VALUES ?p { ' + vals + ' } '
      + 'OPTIONAL { ?c skos:notation ?cn } } ' + LABEL + ' }');
    var anc = await select(P + 'SELECT DISTINCT ?n ?p ?c ?label WHERE { GRAPH <' + INST + '> { ?a skos:notation ?n ; ?p ?k . VALUES ?p { '
      + CLASSIFY.concat(['derivesFrom']).map(function (p) { return 'ccl:' + p; }).join(' ') + ' } } ?k skos:broader* ?c . ' + LABEL + ' }');
    var byId = {}, labels = {};
    function e(n) { return byId[n] || (byId[n] = { rels: [], anc: new Set(), kindAnc: new Set() }); }
    rels.forEach(function (b) {
      var x = e(b.n.value); x.iri = b.a.value;
      var p = b.p.value.slice(CCL.length), c = b.c.value;
      if (!x.rels.some(function (r) { return r.p === p && r.c === c; }))
        x.rels.push({ p: p, c: c, label: b.label ? b.label.value : null, notation: b.cn ? b.cn.value : null });
      if (b.label) labels[c] = b.label.value;
    });
    anc.forEach(function (b) { var x = e(b.n.value); x.anc.add(b.c.value); if (b.p.value === CCL + 'hasArtifactKind') x.kindAnc.add(b.c.value); if (b.label) labels[b.c.value] = b.label.value; });
    cache = { byId: byId, labels: labels };
    return cache;
  }

  /* Artifact kind key for a workbench view: 'calc', 'con', 'measure', 'rule', 'policy', 'standard' … or null */
  var KIND_ROOTS = [
    ['measure', 'https://www.insperity.com/taxonomy/core-measure/derived-measure'],
    ['calc', 'https://www.insperity.com/taxonomy/core-measure/calculation'],
    ['con', 'https://www.insperity.com/taxonomy/core-requirements/constraint'],
    ['logic', 'https://www.insperity.com/taxonomy/core-logic/reasoning-logic'],
    ['rule', 'https://www.insperity.com/taxonomy/core-rules/business-rule'],
    ['policy', 'https://www.insperity.com/taxonomy/core-policy/organizational-policy'],
    ['standard', 'https://www.insperity.com/taxonomy/core-policy/standard'],
    ['guideline', 'https://www.insperity.com/taxonomy/core-policy/guideline'],
    ['law', 'https://www.insperity.com/taxonomy/core-policy/legal-norm-source']
  ];
  function kindOf(id) {
    var x = cache && cache.byId[id]; if (!x) return null;
    for (var i = 0; i < KIND_ROOTS.length; i++) if (x.kindAnc.has(KIND_ROOTS[i][1])) return KIND_ROOTS[i][0];
    return null;
  }
  /* true when the artifact is related to concept c, or to a concept narrower than c */
  function isA(id, c) { return !!(cache && cache.byId[id] && cache.byId[id].anc.has(c)); }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function local(c) { return c.replace(/^.*\/taxonomy\//, '').replace(/\/$/, ''); }
  function chips(id) {
    if (!cache) return '<span class="ke-skl-none">loading…</span>';
    var x = cache.byId[id];
    if (!x) return '<span class="ke-skl-none">Not classified in the SKL yet — run <code>python3 ingest/classify_governance.py</code></span>';
    /* For a subject, show only the most specific concept (its domain is reachable through skos:broader) */
    var subj = x.rels.filter(function (r) { return r.p === 'aboutSubject'; }).map(function (r) { return r.c; });
    var out = [];
    CLASSIFY.forEach(function (p) {
      x.rels.filter(function (r) { return r.p === p; }).forEach(function (r) {
        if (p === 'aboutSubject' && subj.some(function (s) { return s !== r.c && r.c.length < s.length && s.indexOf(r.c.replace(/\/$/, '') + '--') === 0; })) return;
        out.push('<span class="ke-skl" title="' + esc(NAME[p] + ': ' + r.c) + '"><i>' + NAME[p] + '</i> ' + esc(r.label || local(r.c)) + '</span>');
      });
    });
    LINKS.forEach(function (p) {
      var ts = x.rels.filter(function (r) { return r.p === p; });
      if (ts.length) out.push('<span class="ke-skl link"><i>' + NAME[p] + '</i> ' + ts.map(function (r) {
        return r.notation ? '<span class="rid" data-r="' + esc(r.notation) + '" role="button" tabindex="0" title="' + esc(r.label || '') + '">' + esc(r.notation) + '</span>'
          : '<span title="' + esc(r.c) + '">' + esc(r.label || local(r.c)) + '</span>'; }).join(p === 'derivesFrom' ? ' · ' : ' ') + '</span>');
    });
    return out.join('');
  }
  var CSS = '.ke-skl{display:inline-flex;gap:4px;align-items:baseline;margin:0 6px 4px 0;padding:1px 8px;border:1px solid #B9C9DD;border-radius:10px;background:#EEF3F9;font-size:12px;color:#1F2933}'
    + '.ke-skl i{font-style:normal;font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;color:#5B6B7B}'
    + '.ke-skl.link .rid{margin-left:2px}.ke-skl-none{font-size:12px;color:#5B6B7B}'
    + ':root[data-theme="dark"] .ke-skl{background:#1C2632;border-color:#2B3642;color:#E4EAF0}:root[data-theme="dark"] .ke-skl i{color:#9AA8B6}';
  try { var st = document.createElement('style'); st.textContent = CSS; (document.head || document.documentElement).appendChild(st); } catch (e) {}

  window.KeClassify = { INST: INST, CCL: CCL, NAME: NAME, refresh: refresh, load: load, chips: chips, kindOf: kindOf, isA: isA,
    cached: function () { return cache; } };
})();
