/* RE Workbench 2.6 — the GraphDB catalog (REA 2.1 §12.11): every repository and named graph the workbench reads and
   writes, who writes each, and the actions that build them: create a repository, load the Customer 360 model, and copy
   data written by earlier releases into the instance graphs. Requires re-graph.js (REG) and c360-data.js (C360). */
(function () {
  var B = 'https://www.insperity.com/', G360 = B + 'graph/customer-360/';
  function catalog() {
    var R = window.REG, C = window.C360, regG = R.base() + 'graph/reg/';
    return [
      { id: R.repo(), key: 'reg', title: 'Requirements Engineering Graph (REG)', kind: 'Requirements',
        about: 'The three requirement levels and their lineage: pinned outcomes, strategy and policy, features, shall-statements, design, verification, baselines and change records. Written by every REG tool through REM; the ontology is loaded by Initialize empty REG.',
        graphs: [['ontology', 'REG ontology', 'REG Explorer (Initialize empty REG)']].concat(R.GRAPHS.map(function (g) { return [g, 'REG ' + g, 'REG tools (REM)']; }))
          .map(function (x) { return { iri: regG + x[0], label: x[1], writer: x[2] }; })
          .concat([{ iri: regG + 'requirements/', prefix: true, label: 'Frozen baselines (requirements/{semver})', writer: 'Baseline & Generation' },
                   { iri: regG + 'lineage/', prefix: true, label: 'Lineage at each baseline (lineage/{semver})', writer: 'Baseline & Generation' }]) },
      { id: C.repo(), key: 'model', title: 'Customer 360 model and reference data', kind: 'Model',
        about: 'The jobs-to-be-done, appreciative inquiry (0.4.0), demand planning and outcome review ontologies and vocabularies, the persona registry ontology and Customer 360 instance shapes (CHG-004), and the PEO Outcome Benchmark: persona types and the job, job map step and desired outcome templates (persona-jobs 0.4.0). Loaded from data/c360 by Load Customer 360 model; nothing captured from people is kept here.',
        graphs: null },
      { id: C.instRepo(), key: 'inst', title: 'Customer 360 instance data', kind: 'Instances',
        about: 'Everything captured from people, one graph prefix per class (Semantic Governance 2.5 IG-01 to IG-08) and one record graph per record under it (…/{class}/{id}). Instance IRIs are …/resource/customer-360/{class}/{id}, keyed on the VOC interview identifier.',
        graphs: [
          ['voice-of-the-customer-interview', 'VOC interview document records', 'Appreciative Inquiry'],
          ['persona-interview', 'Persona interviews, notes by 4-D phase, excerpts', 'Appreciative Inquiry'],
          ['person', 'People interviewed (opaque ids, no names) and their interview links', 'Persona Registry'],
          ['organization', 'Organizations spoken for', 'Persona Registry'],
          ['title', 'Titles (shared designations)', 'Persona Registry'],
          ['role', 'Customer roles (internal, external), one bearer each', 'Persona Registry'],
          ['job', 'Functional and emotional jobs', 'Appreciative Inquiry, Persona Registry'],
          ['job-step', 'Job steps of functional jobs', 'Appreciative Inquiry, Persona Registry'],
          ['desired-outcome', 'Desired outcomes at each step', 'Appreciative Inquiry, Persona Registry'],
          ['persona', 'Persona instances, profile attributes, assembly runs', 'Persona Registry'],
          ['outcome-review', 'Item reviews per reviewer, final decisions', 'PEO Outcome Review'],
          ['job-study', 'Job Study result sets (importance, satisfaction, n)', 'PEO Job Study'],
          ['demand-request', 'Demand requests, outcome targets, gateway checks', 'Demand Gateway'],
          ['evidence-decision', 'Evidence status decisions on jobs and outcomes', 'Appreciative Inquiry']
        ].map(function (x) { return { iri: G360 + x[0] + '/', prefix: true, cls: x[0], label: x[1], writer: x[2] }; }) },
      { id: window.PIR ? PIR.legacyRepo() : 'persona-instances', key: 'legacy', title: 'Persona Registry 2.4 (retired)', kind: 'Retired', optional: true,
        about: 'Written by RE Workbench 2.3 and 2.4: one graph per persona instance under …/graph/persona-registry/. Copy it into instances-customer-360 once, then the repository can be removed in GraphDB.',
        graphs: [{ iri: B + 'graph/persona-registry/', prefix: true, label: 'Persona instances (2.4 terms)', writer: 'none (read only)' }] }
    ];
  }
  function modelGraphs() {
    var C = window.C360;
    return C.manifest().then(function (m) {
      var out = m.files.map(function (f) { return { iri: f.graph, label: f.title || f.file, writer: 'Load Customer 360 model (data/c360/' + f.file + ')' }; });
      return Promise.all((m.extensions || []).map(function (x) { return fetch(C.dataRoot() + x, { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (em) {
        em.files.forEach(function (f) { var o = out.find(function (g) { return g.iri === f.graph; }); if (o) o.writer += ', replaced by persona-jobs ' + em.version; else out.push({ iri: f.graph, label: f.title || f.file, writer: 'Load Customer 360 model (persona-jobs ' + em.version + ')' }); }); }); }))
        .then(function () { return out; });
    });
  }
  function repoList() { return fetch('/graphdb/rest/repositories', { headers: { Accept: 'application/json' }, cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('The repository server did not answer (' + r.status + ')'); return r.json(); }).then(function (l) { return (l || []).map(function (x) { return x.id; }); }); }
  function counts(repo) {
    return fetch('/graphdb/repositories/' + encodeURIComponent(repo), { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/sparql-results+json' },
      body: 'query=' + encodeURIComponent('SELECT ?g (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } } GROUP BY ?g') })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) { var o = {}; j.results.bindings.forEach(function (b) { o[b.g.value] = +b.n.value; }); return o; });
  }
  // Graphs written by RE Workbench 2.5 and the KE Workbench Customer 360 tools into value-kb, and where they now belong
  var LEGACY = [
    [G360 + 'interviews/', 'persona-interview/'], [G360 + 'demand/', 'demand-request/'], [G360 + 'review/reviewer/', 'outcome-review/reviewer/'],
    [G360 + 'review/decision/', 'outcome-review/decision/'], [G360 + 'evidence-decisions', 'evidence-decision/appreciative-inquiry']
  ];
  function legacyGraphs(cnt) { var out = []; Object.keys(cnt || {}).forEach(function (g) { LEGACY.forEach(function (L) { if (g.indexOf(L[0]) === 0) out.push({ from: g, to: G360 + L[1] + g.slice(L[0].length), n: cnt[g] }); }); }); return out; }
  function getGraph(repo, g) { return fetch('/graphdb/repositories/' + encodeURIComponent(repo) + '/statements?context=' + encodeURIComponent('<' + g + '>'), { headers: { Accept: 'application/x-turtle' }, cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('Read ' + g + ': HTTP ' + r.status); return r.text(); }); }
  function putGraph(repo, g, ttl) { return fetch('/graphdb/repositories/' + encodeURIComponent(repo) + '/statements?context=' + encodeURIComponent('<' + g + '>'), { method: 'PUT', headers: { 'Content-Type': 'application/x-turtle' }, body: ttl }).then(function (r) { if (!r.ok) throw new Error('Write ' + g + ': HTTP ' + r.status); }); }
  function delGraph(repo, g) { return fetch('/graphdb/repositories/' + encodeURIComponent(repo) + '/statements?context=' + encodeURIComponent('<' + g + '>'), { method: 'DELETE' }); }
  // Copies the value-kb instance graphs of earlier releases into instances-customer-360 (IRIs inside are kept as they are)
  function moveLegacy(list, remove) {
    var C = window.C360;
    return list.reduce(function (p, x) { return p.then(function (n) { return getGraph(C.repo(), x.from).then(function (t) { return putGraph(C.instRepo(), x.to, t); })
      .then(function () { return remove ? delGraph(C.repo(), x.from) : null; }).then(function () { return n + 1; }); }); }, Promise.resolve(0));
  }
  window.RECAT = { catalog: catalog, modelGraphs: modelGraphs, repoList: repoList, counts: counts, legacyGraphs: legacyGraphs, moveLegacy: moveLegacy, G360: G360 };
})();
