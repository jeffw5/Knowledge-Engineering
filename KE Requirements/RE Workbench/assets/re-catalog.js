/* RE Workbench 2.6, 2.7 — the GraphDB catalog (REA 2.1 §12.11): every repository and named graph the workbench reads and
   writes, who writes each, and the actions that build them: create a repository, load the Customer 360 model, and copy
   data written by earlier releases into the instance graphs. Requires re-graph.js (REG) and c360-data.js (C360). */
(function () {
  var B = 'https://www.insperity.com/', G360 = B + 'graph/customer-360/';
  function catalog() {
    var R = window.REG, C = window.C360, regG = R.base() + 'graph/reg/';
    return [
      { id: R.repo(), key: 'reg', title: 'Requirements Engineering Graph (REG): ontology and governance records', kind: 'Requirements',
        about: 'The REG ontology and the records that govern the REG: source pins, policies and SSOT designations, reviews, suspect links, roadmaps and requests, baselines and their frozen snapshots, check runs and findings, generated outputs and change records. No level records: they are in instances-requirements (REA 2.1 §12.11).',
        graphs: [['ontology', 'REG ontology', 'REG Explorer (Initialize empty REG)'], ['lifecycle', 'Source pins, policies, SSOT designations, model settings', 'Pins, Strategy & Policy, REG Explorer'],
                 ['governance', 'Reviews, suspect links, roadmaps and requests, baselines, decisions, gates', 'Approvals, Lineage, Roadmap, Baseline & Generation'],
                 ['verification', 'Check runs and findings, verification results, build cycles', 'Checks, Trace'], ['changes', 'Change records (append only)', 'Every REG tool'],
                 ['generated', 'Outputs generated from a baseline', 'Baseline & Generation']]
          .map(function (x) { return { iri: regG + x[0], label: x[1], writer: x[2] }; })
          .concat([{ iri: regG + 'requirements/', prefix: true, label: 'Frozen baselines (requirements/{semver}, specification/{semver})', writer: 'Baseline & Generation' },
                   { iri: regG + 'lineage/', prefix: true, label: 'Lineage at each baseline (lineage/{semver})', writer: 'Baseline & Generation' }]) },
      { id: R.instRepo(), key: 'reqinst', title: 'Requirements instance data', kind: 'Instances',
        about: 'The level records of the REG, one record graph per record under a class graph (…/graph/requirements/{class}/{id}); records keep their REG IRIs (…/resource/reg/{kind}/{id}). Written by every REG tool through REM.',
        graphs: [
          ['strategic-objective', 'Strategic objectives pinned from the Business Architecture', 'Strategy & Policy'], ['capability', 'Capabilities pinned from the Business Architecture', 'Strategy & Policy'],
          ['portfolio', 'Portfolios', 'REG tools'], ['initiative', 'Initiatives', 'REG tools'], ['project', 'Projects', 'REG tools'],
          ['persona-type', 'Persona types pinned from Customer 360', 'Customer Evidence Pin, Persona Registry'], ['persona-instance', 'Persona instances pinned from Customer 360', 'Customer Evidence Pin, Persona Registry'],
          ['job', 'Jobs pinned from Customer 360', 'Customer Evidence Pin'], ['job-step', 'Job steps pinned from Customer 360', 'Customer Evidence Pin'], ['desired-outcome', 'Desired outcomes pinned from Customer 360, with their mappings', 'Customer Evidence Pin, Outcome Mappings'],
          ['opportunity-score', 'Job Study opportunity scores', 'Customer Evidence Pin'], ['value-gap', 'Value gaps and playbook actions', 'Customer Evidence Pin'], ['demand-request', 'Demand requests pinned from the Demand Gateway', 'Customer Evidence Pin'],
          ['feature', 'Features', 'Feature Authoring, Requirement Mappings'], ['sub-feature', 'Sub-features (features with a parent)', 'Feature Authoring'],
          ['stakeholder-need', 'Stakeholder needs', 'RE Authoring'], ['specification', 'Shall-statements (SysML v2 requirement definitions)', 'RE Authoring, Specification Mappings'],
          ['uca-constraint', 'Unsafe-control-action constraints', 'RE Authoring'], ['acceptance-criterion', 'Acceptance criteria', 'RE Authoring'],
          ['design-parameter', 'Design parameters', 'Specification Layer'], ['process-variable', 'Process variables', 'Specification Layer'], ['design-element', 'Design elements (agents and services)', 'Specification Layer'], ['interface', 'Interfaces', 'Specification Layer']
        ].map(function (x) { return { iri: R.instGraphBase() + x[0] + '/', prefix: true, cls: x[0], label: x[1], writer: x[2] }; }) },
      { id: C.repo(), key: 'model', title: 'Customer 360 model and reference data', kind: 'Model',
        about: 'The jobs-to-be-done, appreciative inquiry (0.4.0), demand planning and outcome review ontologies and vocabularies, the persona registry ontology and Customer 360 instance shapes (CHG-004), and the PEO Outcome Benchmark: persona types and the job, job map step and desired outcome templates (persona-jobs 0.4.0). Loaded from data/c360 by Load Customer 360 model; nothing captured from people is kept here.',
        graphs: null },
      { id: C.instRepo(), key: 'inst', title: 'Customer 360 instance data', kind: 'Instances',
        about: 'Everything captured from people, one graph prefix per class (Semantic Governance 2.5 IG-01 to IG-08) and one record graph per record under it (…/{class}/{id}). Instance IRIs are …/resource/customer-360/{class}/{id}, keyed on the VOC interview identifier.',
        graphs: [
          ['voice-of-the-customer-interview', 'VOC interview document records', 'VOC (Persona Interviews)'],
          ['persona-interview', 'Persona interviews, notes by 4-D phase, excerpts', 'VOC (Persona Interviews)'],
          ['person', 'People interviewed (opaque ids, no names) and their interview links', 'Persona Registry'],
          ['organization', 'Organizations spoken for', 'Persona Registry'],
          ['title', 'Titles (shared designations)', 'Persona Registry'],
          ['role', 'Customer roles (internal, external), one bearer each', 'Persona Registry'],
          ['job', 'Functional and emotional jobs', 'VOC (Persona Interviews), Persona Registry'],
          ['job-step', 'Job steps of functional jobs', 'VOC (Persona Interviews), Persona Registry'],
          ['desired-outcome', 'Desired outcomes at each step', 'VOC (Persona Interviews), Persona Registry'],
          ['persona', 'Persona instances and assembly runs', 'Persona Registry'],
          ['profile', 'Persona profiles and their attributes in seven facets', 'Persona Registry'],
          ['outcome-review', 'Item reviews per reviewer, final decisions', 'PEO Outcome Review'],
          ['job-study', 'Job Study result sets (importance, satisfaction, n)', 'PEO Job Study'],
          ['demand-request', 'Demand requests, outcome targets, gateway checks', 'Demand Gateway'],
          ['evidence-decision', 'Evidence status decisions on jobs and outcomes', 'VOC (Persona Interviews)']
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
  // ── Showcase data (synthetic, data/showcase): loaded only into empty instance repositories and an empty REG, removed by graph ──
  function showcaseRoot() { return window.C360 ? window.C360.dataRoot().replace(/c360\/$/, 'showcase/') : '../data/showcase/'; }
  function showcaseManifest() { return fetch(showcaseRoot() + 'manifest.json', { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('No showcase data in this workbench (' + r.status + ')'); return r.json(); }); }
  // { loaded, partial, present: {repo: n graphs present}, blockers: [why it cannot load] }
  function showcaseState(man, cnt, ids) {
    var R = window.REG, out = { present: {}, blockers: [], loaded: false, partial: false }, total = 0, have = 0;
    Object.keys(man.repositories).forEach(function (repo) {
      var gs = man.repositories[repo].graphs, c = (cnt || {})[repo] || {}, n = gs.filter(function (g) { return c[g]; }).length;
      out.present[repo] = n;
      if (repo !== R.repo()) { total += gs.length; have += n; }   // reg's graph names exist in every REG: judge on the instance graphs
      if (ids.indexOf(repo) < 0) out.blockers.push('Create the repository ' + repo + ' first.');
    });
    out.loaded = have > 0 && have >= total * 0.9; out.partial = have > 0 && !out.loaded;
    if (!out.loaded) {
      var showGraphs = {}; Object.keys(man.repositories).forEach(function (repo) { man.repositories[repo].graphs.forEach(function (g) { showGraphs[g] = 1; }); });
      ['instances-customer-360', 'instances-requirements'].forEach(function (repo) {
        var other = Object.keys((cnt || {})[repo] || {}).filter(function (g) { return !showGraphs[g]; });
        if (other.length) out.blockers.push(repo + ' already holds ' + other.length + ' graphs of other data: the showcase loads only into empty instance repositories.');
      });
      // an empty REG still holds its settings, gates, the default roadmaps, change records and empty-page check runs; any other record is real REG work
      var m = window.REM ? window.REM.load() : {}, work = ['features', 'reqs', 'needs', 'outcomes', 'jobs', 'personas', 'personaInstances', 'reviews', 'pins', 'policies', 'baselines',
        'objectives', 'capabilities', 'des', 'dps', 'ifs', 'demand', 'ssotRequests', 'registryProposals', 'extensionRequests', 'suspects'].filter(function (k) { return (m[k] || []).length; });
      if (work.length) out.blockers.push('The REG in ' + R.repo() + ' already holds work (' + work.map(function (k) { return m[k].length + ' ' + k; }).join(', ') + '): the showcase loads only into an empty REG.');
      if (!(window.C360 && cnt && cnt[window.C360.repo()] && cnt[window.C360.repo()]['https://www.insperity.com/graph/outcome-benchmark/client-personas'])) out.blockers.push('Load the Customer 360 model into ' + (window.C360 ? window.C360.repo() : 'value-kb') + ' first.');
    }
    return out;
  }
  function post(repo, ct, body) { return fetch('/graphdb/repositories/' + encodeURIComponent(repo) + '/statements', { method: 'POST', headers: { 'Content-Type': ct }, body: body })
    .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error(repo + ': ' + r.status + ' ' + t.slice(0, 200)); }); }); }
  function dropGraphs(repo, gs) {
    // one DROP per request: some stores reject several operations in one update
    return gs.reduce(function (p, g) { return p.then(function () { return post(repo, 'application/sparql-update', 'DROP SILENT GRAPH <' + g + '>'); }); }, Promise.resolve());
  }
  function loadShowcase(man, progress) {
    var R = window.REG, gb = R.graphBase(), repos = Object.keys(man.repositories), i = 0;
    // the REG keeps its ontology; the empty-REG settings in lifecycle are replaced by the showcase's
    return dropGraphs(R.repo(), [gb + 'lifecycle', gb + 'governance', gb + 'verification'])
      .then(function () { return fetch(new URL('../ontology/reg-ontology.ttl', document.querySelector('script[src*="re-catalog.js"]').src).href).then(function (r) { return r.text(); }); })
      .then(function (ttl) { return fetch('/graphdb/repositories/' + encodeURIComponent(R.repo()) + '/statements?context=' + encodeURIComponent('<' + gb + 'ontology>'), { method: 'PUT', headers: { 'Content-Type': 'text/turtle' }, body: R.rebase(ttl) }); })
      .then(function () { return repos.reduce(function (p, repo) { return p.then(function () {
        if (progress) progress(++i, repos.length, repo);
        return fetch(showcaseRoot() + man.repositories[repo].file, { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('Missing ' + man.repositories[repo].file); return r.text(); })
          .then(function (t) { return post(repo, 'application/x-trig', t); }); }); }, Promise.resolve()); })
      .then(function () { return window.REM ? window.REM.pull() : null; });
  }
  function removeShowcase(man, progress) {
    var repos = Object.keys(man.repositories), i = 0;
    return repos.reduce(function (p, repo) { return p.then(function () { if (progress) progress(++i, repos.length, repo); return dropGraphs(repo, man.repositories[repo].graphs); }); }, Promise.resolve())
      .then(function () { return window.REM ? window.REM.pull().catch(function () {}) : null; });
  }
  window.RECAT = { catalog: catalog, modelGraphs: modelGraphs, repoList: repoList, counts: counts, legacyGraphs: legacyGraphs, moveLegacy: moveLegacy, G360: G360,
    showcaseManifest: showcaseManifest, showcaseState: showcaseState, loadShowcase: loadShowcase, removeShowcase: removeShowcase };
})();
