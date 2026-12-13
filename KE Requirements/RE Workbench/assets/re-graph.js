/* RE Workbench — REG data layer (REA v1.0 §5, Semantic Architecture v7.1 §6.4).
   GraphDB is the store of record. Every collection the tools use maps to typed nodes in a
   named graph of the REG repository; reads are SPARQL SELECT, writes are SPARQL UPDATE
   (DELETE DATA / INSERT DATA of only the triples that changed). The browser copy is a
   cache, and the whole store when no GraphDB is reachable (offline). */
(function () {
  var RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#', XSD = 'http://www.w3.org/2001/XMLSchema#';
  var DEFAULT_BASE = 'http://example.org/reg/', DEFAULT_SKL = 'http://example.org/skl/';
  function ls(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function base() { return ls('re-base-iri', DEFAULT_BASE); }
  function repo() { return ls('re-repo', 'reg') || 'reg'; }
  function NS() {
    var B = base(), S = ls('re-skl-ns', DEFAULT_SKL);
    return { req: B + 'ont/req#', job: B + 'ont/job#', dp: B + 'ont/dp#', spec: B + 'ont/spec#', pm: B + 'ont/pm#', gov: B + 'ont/gov#',
      shp: B + 'shapes/', skl: S, core: S + 'core#', rdf: RDF, rdfs: 'http://www.w3.org/2000/01/rdf-schema#', xsd: XSD,
      skos: 'http://www.w3.org/2004/02/skos/core#', owl: 'http://www.w3.org/2002/07/owl#', dcterms: 'http://purl.org/dc/terms/', prov: 'http://www.w3.org/ns/prov#' };
  }
  function expand(c) { var i = c.indexOf(':'), n = NS(); if (i > 0 && n[c.slice(0, i)]) return n[c.slice(0, i)] + c.slice(i + 1); return c; }
  function compact(iri) { var n = NS(), best = null; Object.keys(n).forEach(function (p) { if (iri.indexOf(n[p]) === 0 && (!best || n[p].length > n[best].length)) best = p; }); return best ? best + ':' + iri.slice(n[best].length) : iri; }
  var isCurie = function (v) { return typeof v === 'string' && /^[a-z]+:[^\s]+$/.test(v) && !!NS()[v.split(':')[0]]; };

  // ── Schema: collection → class, named graph and properties ─────────────────────
  // kinds: s string · n number · b boolean · dt dateTime · ref / refs (ids in another collection)
  //        curie / curies (SKL or other IRIs) · any (IRI when a known CURIE, else string) · subtype (rdf:type from value)
  var C = [
    // lifecycle — portfolio and product structure (REG-owned)
    { key: 'portfolios', path: 'portfolio', graph: 'lifecycle', type: 'pm:Portfolio', f: [['name', 'rdfs:label'], ['owner', 'pm:owner']] },
    { key: 'initiatives', path: 'initiative', graph: 'lifecycle', type: 'pm:Initiative', f: [['name', 'rdfs:label'], ['portfolio', 'pm:inPortfolio', 'ref', 'portfolios'], ['outcomes', 'pm:targetsOutcome', 'refs', 'outcomes'], ['owner', 'pm:owner'], ['status', 'pm:status']] },
    { key: 'projects', path: 'project', graph: 'lifecycle', type: 'pm:Project', f: [['name', 'rdfs:label'], ['initiative', 'pm:inInitiative', 'ref', 'initiatives'], ['owner', 'pm:owner'], ['status', 'pm:status']] },
    { key: 'features', path: 'feature', graph: 'lifecycle', type: 'pm:Feature', extra: function (o) { return o.parent ? ['pm:SubFeature'] : []; }, f: [['name', 'rdfs:label'], ['project', 'pm:inProject', 'ref', 'projects'], ['parent', 'pm:subFeatureOf', 'ref', 'features'], ['description', 'dcterms:description']] },
    // lifecycle — pinned from Personas & Jobs and the SKL
    { key: 'personas', path: 'persona', graph: 'lifecycle', type: 'job:Persona', f: [['name', 'rdfs:label'], ['sklRef', 'skos:exactMatch', 'curie'], ['description', 'dcterms:description']] },
    { key: 'jobs', path: 'job', graph: 'lifecycle', type: 'job:Job', f: [['name', 'rdfs:label'], ['persona', 'job:performedBy', 'ref', 'personas'], ['sklRef', 'skos:exactMatch', 'curie']] },
    { key: 'jobSteps', path: 'jobstep', graph: 'lifecycle', type: 'job:JobStep', f: [['name', 'rdfs:label'], ['job', 'job:stepOf', 'ref', 'jobs'], ['order', 'job:order', 'n']] },
    { key: 'outcomes', path: 'outcome', graph: 'lifecycle', type: 'job:Outcome', f: [['text', 'rdfs:label'], ['step', 'job:outcomeOf', 'ref', 'jobSteps'], ['direction', 'job:direction'], ['metric', 'job:metric']] },
    { key: 'domains', path: 'domain', graph: 'lifecycle', type: 'gov:Domain', f: [['name', 'rdfs:label'], ['sklRef', 'skos:exactMatch', 'curie']] },
    { key: 'vocabularies', path: 'vocabulary', graph: 'lifecycle', type: 'gov:Vocabulary', f: [['name', 'rdfs:label'], ['domain', 'gov:inDomain', 'ref', 'domains'], ['sklRef', 'skos:exactMatch', 'curie'], ['version', 'owl:versionInfo'], ['repository', 'gov:sourceRepository']] },
    { key: 'policies', path: 'policy', graph: 'lifecycle', type: 'gov:Policy', f: [['name', 'rdfs:label'], ['text', 'dcterms:description'], ['source', 'dcterms:source'], ['sklRef', 'skos:exactMatch', 'curie']] },
    { key: 'ssot', path: 'ssot', graph: 'lifecycle', type: 'gov:SSOTDesignation', f: [['subject', 'rdfs:label'], ['authority', 'gov:authority', 'curie'], ['repository', 'gov:sourceRepository'], ['steward', 'gov:steward']] },
    // requirements
    { key: 'needs', path: 'need', graph: 'requirements', type: 'req:StakeholderNeed', f: [['text', 'req:text'], ['persona', 'req:forPersona', 'ref', 'personas'], ['job', 'req:describesJob', 'ref', 'jobs'], ['step', 'req:atJobStep', 'ref', 'jobSteps']] },
    { key: 'reqs', path: 'req', graph: 'requirements', type: 'req:Requirement', f: [
      ['cls', 'rdf:type', 'subtype', 'req:'], ['statement', 'req:statement'], ['rationale', 'req:rationale'], ['priority', 'req:priority'], ['status', 'req:status'], ['version', 'req:version'], ['rv', 'req:rightValueAlignment'],
      ['need', 'req:derivesFrom', 'ref', 'needs'], ['parent', 'req:refines', 'ref', 'reqs'], ['feature', 'req:allocatedTo', 'ref', 'features'], ['outcome', 'req:addressesOutcome', 'ref', 'outcomes'], ['policies', 'req:governedBy', 'refs', 'policies'],
      ['form.s', 'req:subject', 'any'], ['form.m', 'req:modality'], ['form.p', 'req:predicate'], ['form.o', 'req:object', 'any'], ['form.cond', 'req:condition'],
      ['form.bound.op', 'req:boundOp'], ['form.bound.val', 'req:boundValue', 'n'], ['form.bound.unit', 'req:boundUnit'],
      ['criteria', 'req:hasCriterion', 'refs', 'acs'], ['dps', 'req:satisfiedBy', 'refs', 'dps'], ['ucas', 'req:constrains', 'refs', 'ucas'], ['dependsOn', 'req:dependsOn', 'refs', 'reqs']], derive: function (o) { return ['s', 'o'].map(function (k) { return o.form && o.form[k]; }).filter(isCurie).map(function (v) { return ['req:mapsToConcept', v]; }); } },
    { key: 'ucas', path: 'uca', graph: 'requirements', type: 'req:UCAConstraint', f: [['type', 'req:ucaType'], ['text', 'req:text'], ['timeout', 'req:timeout'], ['rule', 'req:rule'], ['allocatedTo', 'req:enforcedBy', 'ref', 'des']] },
    { key: 'acs', path: 'ac', graph: 'requirements', type: 'req:AcceptanceCriterion', f: [['method', 'req:method'], ['text', 'req:text']] },
    // specification
    { key: 'dps', path: 'dp', graph: 'specification', type: 'dp:DesignParameter', f: [['name', 'rdfs:label']] },
    { key: 'pvs', path: 'pv', graph: 'specification', type: 'spec:ProcessVariable', f: [['name', 'rdfs:label'], ['dps', 'spec:implements', 'refs', 'dps']] },
    { key: 'des', path: 'de', graph: 'specification', type: 'spec:DesignElement', f: [['name', 'rdfs:label'], ['kind', 'rdf:type', 'enumtype', { agent: 'spec:Agent', service: 'spec:Service' }], ['dps', 'spec:realizes', 'refs', 'dps'], ['feature', 'spec:inFeature', 'ref', 'features']] },
    { key: 'ifs', path: 'interface', graph: 'specification', type: 'spec:Interface', f: [['name', 'rdfs:label'], ['from', 'spec:from', 'ref', 'des'], ['to', 'spec:to', 'ref', 'des'], ['concepts', 'spec:carries', 'curies'], ['producer', 'spec:producerShape'], ['consumer', 'spec:consumerShape']] },
    // governance
    { key: 'extensionRequests', path: 'skl-update', graph: 'governance', type: 'gov:SKLUpdateRequest', f: [['term', 'gov:term'], ['proposed', 'gov:proposal'], ['status', 'gov:requestStatus'], ['kind', 'gov:requestKind'], ['req', 'gov:raisedBy', 'ref', 'reqs']] },
    { key: 'baselines', path: 'baseline', graph: 'governance', type: 'spec:Baseline', order: 'at', f: [['version', 'owl:versionInfo'], ['at', 'dcterms:created', 'dt'], ['approver', 'spec:approver'], ['safety', 'spec:stpaSignOff', 'b'], ['kind', 'spec:releaseKind'], ['hash', 'spec:hash'], ['snap.skl', 'spec:sklSnapshot']] },
    // verification
    { key: 'results', path: 'result', graph: 'verification', type: 'spec:VerificationResult', order: 'id', f: [['ac', 'spec:verifies', 'ref', 'acs'], ['de', 'spec:onElement', 'ref', 'des'], ['baseline', 'spec:builtAgainst', 'ref', 'baselines'], ['outcome', 'spec:outcome'], ['at', 'dcterms:created', 'dt']] },
    { key: 'runtimeFindings', path: 'finding', graph: 'verification', type: 'req:RequirementsFinding', order: 'id', f: [['req', 'req:aboutRequirement', 'ref', 'reqs'], ['ac', 'spec:verifies', 'ref', 'acs'], ['de', 'spec:onElement', 'ref', 'des'], ['msg', 'rdfs:comment'], ['status', 'req:status']] },
    // change records — append-only
    { key: 'changes', path: 'change', graph: 'changes', type: 'gov:ChangeRecord', order: 'id', f: [['at', 'prov:endedAtTime', 'dt'], ['op', 'gov:operation'], ['target', 'gov:target'], ['note', 'rdfs:comment'], ['by', 'dcterms:creator']] }
  ];
  // Collections stored as objects keyed by id rather than arrays
  var M = [
    { key: 'dispositions', path: 'disposition', graph: 'governance', type: 'gov:Disposition', val: 'gov:disposition' },
    { key: 'gates', path: 'gate', graph: 'governance', type: 'gov:Gate', val: 'gov:gateStatus' },
    { key: 'builds', path: 'build', graph: 'verification', type: 'spec:BuildCycle', val: 'spec:step', num: true },
    { key: 'decisions', path: 'decision', graph: 'governance', type: 'gov:Decision', fields: [['status', 'gov:decisionStatus'], ['note', 'rdfs:comment']] }
  ];
  var VERSIONED = { requirements: ['reqs', 'ucas', 'acs', 'needs'], specification: ['dps', 'pvs', 'des', 'ifs'] };
  var GRAPHS = ['lifecycle', 'requirements', 'specification', 'governance', 'verification', 'changes'];
  var byKey = {}; C.forEach(function (c) { byKey[c.key] = c; });

  function G(name) { return base() + 'reg/' + name; }
  function node(path, id) { return base() + path + '/' + encodeURIComponent(id); }
  function get(o, p) { return p.split('.').reduce(function (a, k) { return a == null ? undefined : a[k]; }, o); }
  function put(o, p, v) { var ks = p.split('.'), x = o; for (var i = 0; i < ks.length - 1; i++) { x[ks[i]] = x[ks[i]] || {}; x = x[ks[i]]; } x[ks[ks.length - 1]] = v; }

  // ── Terms ──────────────────────────────────────────────────────────────────────
  function esc(s) { return String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n').replace(/\r/g, '\\r'); }
  var I = function (iri) { return '<' + iri + '>'; };
  function lit(v, kind) {
    if (kind === 'n' || typeof v === 'number') return '"' + v + '"^^<' + XSD + (Number.isInteger(Number(v)) ? 'integer' : 'decimal') + '>';
    if (kind === 'b' || typeof v === 'boolean') return '"' + (v ? 'true' : 'false') + '"^^<' + XSD + 'boolean>';
    if (kind === 'dt') return '"' + v + '"^^<' + XSD + 'dateTime>';
    return '"' + esc(v) + '"';
  }

  // ── Model → quads ──────────────────────────────────────────────────────────────
  function quads(m) {
    var Q = [], T = I(RDF + 'type');
    function q(s, p, o, g) { Q.push([s, p, o, g]); }
    function emit(c, o, g) {
      var s = I(node(c.path, o.id)); q(s, T, I(expand(c.type)), g); q(s, I(expand('dcterms:identifier')), lit(o.id), g);
      (c.extra ? c.extra(o) : []).forEach(function (t) { q(s, T, I(expand(t)), g); });
      (c.derive ? c.derive(o) : []).forEach(function (d) { q(s, I(expand(d[0])), I(expand(d[1])), g); });
      c.f.forEach(function (f) {
        var v = get(o, f[0]), kind = f[2] || 's'; if (v == null || v === '') return;
        var p = I(expand(f[1]));
        if (kind === 'ref') q(s, p, I(node(byKey[f[3]].path, v)), g);
        else if (kind === 'refs') v.forEach(function (x) { q(s, p, I(node(byKey[f[3]].path, x)), g); });
        else if (kind === 'curie') q(s, p, I(expand(v)), g);
        else if (kind === 'curies') v.forEach(function (x) { q(s, p, isCurie(x) ? I(expand(x)) : lit(x), g); });
        else if (kind === 'any') q(s, p, isCurie(v) ? I(expand(v)) : lit(v), g);
        else if (kind === 'subtype') q(s, T, I(expand(f[3] + v)), g);
        else if (kind === 'enumtype') { if (f[3][v]) q(s, T, I(expand(f[3][v])), g); q(s, I(expand('spec:kind')), lit(v), g); }
        else q(s, p, lit(v, kind), g);
      });
    }
    C.forEach(function (c) { if (c.key === 'baselines') return; (m[c.key] || []).forEach(function (o) { emit(c, o, I(G(c.graph))); }); });
    M.forEach(function (c) {
      var g = I(G(c.graph)), obj = m[c.key] || {};
      Object.keys(obj).forEach(function (k) {
        var s = I(node(c.path, k)), v = obj[k]; q(s, T, I(expand(c.type)), g); q(s, I(expand('dcterms:identifier')), lit(k), g);
        if (c.fields) c.fields.forEach(function (f) { if (v && v[f[0]] != null && v[f[0]] !== '') q(s, I(expand(f[1])), lit(v[f[0]]), g); });
        else if (v != null && v !== '') q(s, I(expand(c.val)), lit(v, c.num ? 'n' : 's'), g);
      });
    });
    // baselines: record in governance, contents in permanent version graphs
    (m.baselines || []).forEach(function (b) {
      emit(byKey.baselines, b, I(G('governance')));
      var s = I(node('baseline', b.id));
      Object.keys(VERSIONED).forEach(function (gn) {
        var vg = I(G(gn) + '/' + b.version); q(s, I(expand('spec:versionGraph')), vg, I(G('governance')));
        VERSIONED[gn].forEach(function (k) { ((b.snap || {})[k] || []).forEach(function (o) { emit(byKey[k], o, vg); }); });
      });
    });
    // model record and the pinned SKL snapshot
    var gm = I(G('lifecycle')), sm = I(node('model', 'reg'));
    q(sm, T, I(expand('gov:Model')), gm);
    Object.keys(m.meta || {}).forEach(function (k) { q(sm, I(expand('gov:' + k)), lit(m.meta[k]), gm); });
    if (m.skl) {
      var sg = I(G('skl-snapshot/' + m.skl.snapshot.replace(/^SKL\s*/, '')));
      q(sm, I(expand('gov:sklSnapshot')), lit(m.skl.snapshot), gm); q(sm, I(expand('gov:sklSnapshotGraph')), sg, gm);
      (m.skl.concepts || []).forEach(function (c) {
        var s = I(expand(c[0])); q(s, T, I(expand('skos:Concept')), sg); q(s, I(expand('skos:prefLabel')), lit(c[1]), sg);
        var dep = (m.skl.deprecated || {})[c[0]]; if (dep) { q(s, I(expand('owl:deprecated')), lit(true, 'b'), sg); q(s, I(expand('dcterms:isReplacedBy')), I(expand(dep)), sg); }
      });
    }
    return Q;
  }
  function key(q) { return q.join(' '); }

  // ── Quads (from SPARQL JSON) → model ───────────────────────────────────────────
  function term(b) {
    if (b.type === 'uri') return { iri: b.value };
    var dt = b.datatype || '', v = b.value;
    if (/#(integer|decimal|double|float|int|long)$/.test(dt)) v = Number(v); else if (/#boolean$/.test(dt)) v = v === 'true';
    return { v: v };
  }
  function idOf(iri) { var B = base(); if (iri.indexOf(B) !== 0) return null; return decodeURIComponent(iri.slice(iri.lastIndexOf('/') + 1)); }
  function fromRows(rows, seed) {
    var B = base(), byG = {}, typeIdx = {}, m = { meta: {}, skl: { snapshot: '', concepts: [], deprecated: {} } };
    C.forEach(function (c) { typeIdx[expand(c.type)] = c; m[c.key] = []; });
    M.forEach(function (c) { typeIdx[expand(c.type)] = c; m[c.key] = {}; });
    rows.forEach(function (r) { var g = r.g.value; (byG[g] = byG[g] || []).push(r); });
    function subjects(rs) { var S = {}; rs.forEach(function (r) { var s = r.s.value; (S[s] = S[s] || []).push({ p: r.p.value, o: term(r.o) }); }); return S; }
    function build(c, props) {
      var o = {}; c.f.forEach(function (f) { if (f[2] === 'refs' || f[2] === 'curies') put(o, f[0], []); });
      props.forEach(function (x) {
        if (x.p === expand('dcterms:identifier')) { o.id = x.o.v; return; }
        c.f.forEach(function (f) {
          var kind = f[2] || 's', p = expand(f[1]);
          if (kind === 'subtype' && x.p === RDF + 'type' && x.o.iri && x.o.iri.indexOf(expand(f[3])) === 0 && x.o.iri !== expand(c.type)) put(o, f[0], x.o.iri.slice(expand(f[3]).length));
          else if (kind === 'enumtype' && x.p === expand('spec:kind')) put(o, f[0], x.o.v);
          else if (x.p !== p || kind === 'subtype' || kind === 'enumtype') return;
          else if (kind === 'ref') put(o, f[0], idOf(x.o.iri));
          else if (kind === 'refs') get(o, f[0]).push(idOf(x.o.iri));
          else if (kind === 'curie') put(o, f[0], compact(x.o.iri));
          else if (kind === 'curies') get(o, f[0]).push(x.o.iri ? compact(x.o.iri) : x.o.v);
          else if (kind === 'any') put(o, f[0], x.o.iri ? compact(x.o.iri) : x.o.v);
          else put(o, f[0], x.o.v);
        });
      });
      return o;
    }
    function collect(rs, into) {
      var S = subjects(rs);
      Object.keys(S).forEach(function (s) {
        var types = S[s].filter(function (x) { return x.p === RDF + 'type'; }).map(function (x) { return x.o.iri; });
        var c = null; types.forEach(function (t) { if (typeIdx[t] && !c) c = typeIdx[t]; });
        if (!c) return;
        if (c.f) { var o = build(c, S[s]); if (!o.id) o.id = idOf(s); into[c.key] = into[c.key] || []; into[c.key].push(o); }
        else if (into === m) {
          var k = (S[s].find(function (x) { return x.p === expand('dcterms:identifier'); }) || {}).o; k = k ? k.v : idOf(s);
          if (c.fields) { var v = {}; c.fields.forEach(function (f) { var y = S[s].find(function (x) { return x.p === expand(f[1]); }); if (y) v[f[0]] = y.o.v; }); m[c.key][k] = v; }
          else { var y = S[s].find(function (x) { return x.p === expand(c.val); }); if (y) m[c.key][k] = y.o.v; }
        }
      });
    }
    var snaps = {};
    Object.keys(byG).forEach(function (g) {
      var name = g.slice((B + 'reg/').length), rs = byG[g], mv = name.match(/^(requirements|specification)\/(\d[^/]*)$/);
      if (GRAPHS.indexOf(name) >= 0) collect(rs, m);
      else if (mv) { snaps[mv[2]] = snaps[mv[2]] || {}; collect(rs, snaps[mv[2]]); }
      else if (/^skl-snapshot\//.test(name)) {
        var S = subjects(rs);
        Object.keys(S).forEach(function (s) {
          var lab = S[s].find(function (x) { return x.p === expand('skos:prefLabel'); }), rep = S[s].find(function (x) { return x.p === expand('dcterms:isReplacedBy'); });
          if (lab) m.skl.concepts.push([compact(s), lab.o.v]); if (rep) m.skl.deprecated[compact(s)] = compact(rep.o.iri);
        });
      }
      if (name === 'lifecycle') rs.forEach(function (r) { if (r.s.value === node('model', 'reg') && r.p.value.indexOf(expand('gov:')) === 0) { var k = r.p.value.slice(expand('gov:').length); if (k === 'sklSnapshot') m.skl.snapshot = r.o.value; else if (k !== 'sklSnapshotGraph') m.meta[k] = r.o.value; } });
    });
    m.baselines.forEach(function (b) { var s = snaps[b.version] || {}; b.snap = b.snap || {}; Object.keys(VERSIONED).forEach(function (gn) { VERSIONED[gn].forEach(function (k) { b.snap[k] = sortArr(s[k] || []); }); }); });
    var nat = function (a, b) { return String(a.id).localeCompare(String(b.id), undefined, { numeric: true }); };
    function sortArr(a) { return a.sort(nat); }
    C.forEach(function (c) {
      var a = m[c.key];
      if (c.order === 'at') a.sort(function (x, y) { return String(y.at).localeCompare(String(x.at)); });
      else if (c.order === 'id') a.sort(function (x, y) { return -nat(x, y); });
      else a.sort(nat);
      a.forEach(function (o) { c.f.forEach(function (f) { if ((f[2] === 'refs' || f[2] === 'curies') && get(o, f[0])) get(o, f[0]).sort(); }); });
    });
    return m;
  }

  // ── Serializers ───────────────────────────────────────────────────────────────
  function nquads(m) { return quads(m).map(function (q) { return q.join(' ') + ' .'; }).join('\n') + '\n'; }
  function trig(m) {
    var B = base(), P = Object.assign({ regi: B, regg: B + 'reg/' }, NS());
    function c(t) {
      if (t[0] === '"') return t.replace(/\^\^<([^>]+)>$/, function (_, d) { return '^^' + c('<' + d + '>'); });
      var iri = t.slice(1, -1), best = null;
      Object.keys(P).forEach(function (p) { if (iri.indexOf(P[p]) === 0 && /^[A-Za-z0-9_\-]*$/.test(iri.slice(P[p].length)) && (!best || P[p].length > P[best].length)) best = p; });
      return best ? best + ':' + iri.slice(P[best].length) : t;
    }
    var by = {}, order = []; quads(m).forEach(function (q) { if (!by[q[3]]) { by[q[3]] = {}; order.push(q[3]); } (by[q[3]][q[0]] = by[q[3]][q[0]] || []).push(q); });
    var out = Object.keys(P).map(function (p) { return '@prefix ' + p + ': <' + P[p] + '> .'; });
    out.push('', '# Requirements Engineering Graph (REG) export · ' + new Date().toISOString(), '');
    order.forEach(function (g) {
      out.push(c(g) + ' {');
      Object.keys(by[g]).forEach(function (s) {
        var ps = by[g][s].map(function (q) { return (q[1] === '<' + RDF + 'type>' ? 'a' : c(q[1])) + ' ' + c(q[2]); });
        out.push('  ' + c(s) + '\n    ' + ps.join(' ;\n    ') + ' .');
      });
      out.push('}', '');
    });
    return out.join('\n');
  }

  // ── GraphDB over SPARQL ───────────────────────────────────────────────────────
  var status = { mode: 'offline', repo: repo(), base: base(), msg: 'Not connected', lastPull: null, lastPush: null, pending: 0, triples: 0 };
  var listeners = [];
  function setStatus(p) {
    Object.assign(status, p, { repo: repo(), base: base() });
    lsSet('re-graph-status', JSON.stringify(status));
    listeners.forEach(function (fn) { try { fn(status); } catch (e) {} });
  }
  var EP = function () { return '/graphdb/repositories/' + encodeURIComponent(repo()); };
  function select(q) {
    return fetch(EP(), { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/sparql-results+json' }, body: 'query=' + encodeURIComponent(q) })
      .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error('SPARQL ' + r.status + ': ' + t.slice(0, 200)); }); return r.json(); });
  }
  function update(u) {
    return fetch(EP() + '/statements', { method: 'POST', headers: { 'Content-Type': 'application/sparql-update' }, body: u })
      .then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error('UPDATE ' + r.status + ': ' + t.slice(0, 200)); }); });
  }
  function syncedKey() { return 're-graph-synced|' + repo() + '|' + base(); }
  function getSynced() { try { return new Set(JSON.parse(ls(syncedKey(), '[]'))); } catch (e) { return new Set(); } }
  function setSynced(keys) { lsSet(syncedKey(), JSON.stringify(Array.from(keys))); }
  function dataBlock(qs) {
    var by = {}; qs.forEach(function (q) { (by[q[3]] = by[q[3]] || []).push(q[0] + ' ' + q[1] + ' ' + q[2] + ' .'); });
    return Object.keys(by).map(function (g) { return 'GRAPH ' + g + ' {\n' + by[g].join('\n') + '\n}'; }).join('\n');
  }
  function probe() {
    if (ls('re-graph-mode', 'auto') === 'offline') { setStatus({ mode: 'offline', msg: 'Offline by choice: the browser copy is the store' }); return Promise.resolve(false); }
    setStatus({ mode: 'connecting', msg: 'Looking for GraphDB at /graphdb/' });
    return fetch('/graphdb/rest/repositories', { headers: { Accept: 'application/json' }, cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (list) {
        var ids = (list || []).map(function (x) { return x.id; });
        if (ids.indexOf(repo()) < 0) { setStatus({ mode: 'error', msg: 'GraphDB is reachable but has no repository "' + repo() + '"', repos: ids }); return false; }
        setStatus({ mode: 'graphdb', msg: 'Connected to ' + repo(), repos: ids }); return true;
      })
      .catch(function () { setStatus({ mode: 'offline', msg: 'GraphDB not reachable: working on the browser copy' }); return false; });
  }
  function pull() {
    var B = base();
    return select('SELECT ?g ?s ?p ?o WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + B + 'reg/") && ?g != <' + B + 'reg/ontology>) }')
      .then(function (j) {
        var rows = j.results.bindings;
        if (!rows.length) { setStatus({ mode: 'graphdb', empty: true, triples: 0, msg: 'Connected to ' + repo() + ': the REG is empty. Initialize it from REG Explorer.' }); return null; }
        var m = fromRows(rows); setSynced(new Set(quads(m).map(key)));
        setStatus({ mode: 'graphdb', empty: false, triples: rows.length, lastPull: new Date().toISOString(), msg: 'Connected to ' + repo() + ' · ' + rows.length + ' triples' });
        return m;
      });
  }
  function push(m) {
    var now = quads(m), keys = new Set(now.map(key)), was = getSynced();
    var ins = now.filter(function (q) { return !was.has(key(q)); });
    var del = Array.from(was).filter(function (k) { return !keys.has(k); }).map(function (k) { var a = k.split(' '); return [a[0], a[1], a.slice(2, -1).join(' '), a[a.length - 1]]; });
    if (!ins.length && !del.length) return Promise.resolve({ ins: 0, del: 0 });
    var u = (del.length ? 'DELETE DATA {\n' + dataBlock(del) + '\n}' : '') + (del.length && ins.length ? ' ;\n' : '') + (ins.length ? 'INSERT DATA {\n' + dataBlock(ins) + '\n}' : '');
    setStatus({ pending: ins.length + del.length });
    return update(u).then(function () { setSynced(keys); setStatus({ pending: 0, lastPush: new Date().toISOString(), triples: keys.size, msg: 'Saved to ' + repo() + ': +' + ins.length + ' / −' + del.length + ' triples' }); return { ins: ins.length, del: del.length }; },
      function (e) { setStatus({ mode: 'error', msg: e.message }); throw e; });
  }
  function initialize(m, ontologyTtl) {
    var B = base(), drop = ['ontology'].concat(GRAPHS);
    return select('SELECT DISTINCT ?g WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + B + 'reg/")) }')
      .then(function (j) { j.results.bindings.forEach(function (b) { var n = b.g.value.slice((B + 'reg/').length); if (drop.indexOf(n) < 0) drop.push(n); }); })
      .then(function () { return update(drop.map(function (n) { return 'DROP SILENT GRAPH <' + B + 'reg/' + n + '>'; }).join(' ;\n')); })
      .then(function () { return ontologyTtl ? fetch(EP() + '/statements?context=' + encodeURIComponent('<' + B + 'reg/ontology>'), { method: 'POST', headers: { 'Content-Type': 'text/turtle' }, body: ontologyTtl.split(DEFAULT_BASE).join(B) }).then(function (r) { if (!r.ok) throw new Error('Ontology upload ' + r.status); }) : null; })
      .then(function () { setSynced(new Set()); return push(m); })
      .then(function (r) { setStatus({ empty: false, msg: 'REG initialized in ' + repo() + ' (' + r.ins + ' triples)' }); return r; });
  }

  window.REG = {
    NS: NS, expand: expand, compact: compact, base: base, repo: repo, G: G, node: node, schema: C, maps: M, GRAPHS: GRAPHS, DEFAULT_BASE: DEFAULT_BASE,
    quads: quads, nquads: nquads, trig: trig, fromRows: fromRows,
    status: function () { return status; }, onStatus: function (fn) { listeners.push(fn); },
    probe: probe, pull: pull, push: push, initialize: initialize, select: select, update: update,
    setBase: function (b) { lsSet('re-base-iri', b); setStatus({}); }, setRepo: function (r) { lsSet('re-repo', r); setStatus({}); },
    setOffline: function (off) { lsSet('re-graph-mode', off ? 'offline' : 'auto'); }
  };
})();
