/* ==========================================================================
   KE Workbench — relation index and searchable pickers.

   KeRelations.load()        every property in GraphDB (owl:ObjectProperty, owl:DatatypeProperty,
                             owl:AnnotationProperty, rdf:Property): label, definition, kind, the graph(s)
                             that declare it, family and colour, domain, range, super- and sub-properties,
                             inverse, OWL characteristics, deprecation and how often it is used.
   KeRelations.loadClasses() every owl:Class with its label, graph, family and colour.
   KeRelations.pick(opts)    a searchable pull-down (popover) over any list of items, grouped and colour
                             coded by family, with family chips and keyboard navigation:
                               { anchor, items, title, placeholder, current, kinds, prefer, onChoose }
   KeRelations.pickRelation(opts) / pickClass(opts)  the same picker over relations or classes.

   Families say where a term comes from; colours are the same in every tool that uses this file.
   Reads use infer=false (KE_SPARQL.select), so only stated triples are shown.
   ========================================================================== */
(function () {
  var S = window.KE_SPARQL;
  var NS = S.NS, OWL = NS.owl, RDF = NS.rdf, RDFS = NS.rdfs, SKOS = NS.skos;
  var ISP = 'https://www.insperity.com/', EV = 'https://enablingvalue.com/ontology/';

  /* [id, label, colour, test(iri, graph)] — first match wins */
  var FAMILIES = [
    ['bfo', 'BFO 2020', '#8E5BD6', function (u) { return u.indexOf('http://purl.obolibrary.org/obo/BFO_') === 0; }],
    ['ro', 'Relation Ontology (RO)', '#2F7FD1', function (u) { return u.indexOf('http://purl.obolibrary.org/obo/RO_') === 0; }],
    ['obo', 'Other OBO (IAO …)', '#5D8AA8', function (u) { return u.indexOf('http://purl.obolibrary.org/obo/') === 0; }],
    ['w3c', 'W3C and DCMI (RDF, RDFS, OWL, SKOS, PROV, SHACL, DC)', '#7A8794', function (u) { return /^(http:\/\/www\.w3\.org\/|http:\/\/purl\.org\/dc\/)/.test(u); }],
    ['rel', 'Core relations', '#0E9F8E', function (u, g) { return (g || '').indexOf(ISP + 'ontology/core-relations/') === 0 || u.indexOf(ISP + 'ontology/core-relations/') === 0; }],
    ['ccl', 'Core classification', '#1BA3C6', function (u, g) { return (g || '').indexOf(ISP + 'ontology/core-classification/') === 0 || u.indexOf(ISP + 'ontology/core-classification/') === 0; }],
    ['core', 'Core domain ontology', '#2B5797', function (u, g) { return (g || '') === ISP + 'ontology/core/' || u.indexOf(ISP + 'ontology/core/') === 0; }],
    ['domain', 'Domain ontologies', '#3E9C4B', function (u, g) { return /^https:\/\/www\.insperity\.com\/ontology\/(domain-|business-operations|commercial-operations|hr-service-operations|technical-operations)/.test(g || u); }],
    ['jtbd', 'Jobs, outcomes and gateway', '#C2417A', function (u, g) { return /outcome-benchmark|jobs-to-be-done|requirements-gateway/.test(g || u); }],
    ['roadmap', 'Delivery roadmap', '#8C6D46', function (u, g) { return /delivery-roadmap/.test(g || u); }],
    ['peo', 'PEO Employment Standards (peo-es)', '#D9822B', function (u, g) { return (g || u).indexOf(EV + 'peo-es') === 0; }],
    ['ke', 'KE governance scheme', '#B8960C', function (u, g) { return (g || u).indexOf(EV + 'ke-scheme') === 0; }],
    ['ssot', 'SSOT store vocabulary', '#6B7C93', function (u) { return u.indexOf(ISP + 'ssot/') === 0; }],
    ['other', 'Other', '#95A2AE', function () { return true; }]
  ];
  var FAM = {}; FAMILIES.forEach(function (f) { FAM[f[0]] = { id: f[0], label: f[1], color: f[2] }; });
  function familyOf(iri, graphs) {
    var gs = (graphs && graphs.length) ? graphs : [''];
    for (var i = 0; i < FAMILIES.length; i++) for (var j = 0; j < gs.length; j++) if (FAMILIES[i][3](iri, gs[j])) return FAM[FAMILIES[i][0]];
    return FAM.other;
  }
  var PFX = [['http://purl.obolibrary.org/obo/', 'obo:'], [RDF, 'rdf:'], [RDFS, 'rdfs:'], [OWL, 'owl:'], [SKOS, 'skos:'], ['http://purl.org/dc/terms/', 'dct:'],
    ['http://www.w3.org/ns/prov#', 'prov:'], ['http://www.w3.org/ns/shacl#', 'sh:'], [ISP + 'ontology/core-relations/', 'rel:'], [ISP + 'ontology/core-classification/', 'ccl:'],
    [ISP + 'ontology/core/', 'core:'], [EV + 'peo-es#', 'pes:'], [EV + 'ke-scheme#', 'ke:'], [ISP + 'ssot/vocab#', 'ssot:']];
  function qname(u) { for (var i = 0; i < PFX.length; i++) if (u.indexOf(PFX[i][0]) === 0) return PFX[i][1] + u.slice(PFX[i][0].length); return S.localName(u); }
  /* graphs the Relations Editor may write to: the organization's own ontologies, never reference ontologies */
  function editableGraph(g) { return !!g && (g.indexOf(ISP + 'ontology/') === 0 || g.indexOf(EV) === 0 || g.indexOf(ISP + 'graph/outcome-benchmark/') === 0) && g.indexOf('/reference/') < 0; }

  var CHARS = ['TransitiveProperty', 'SymmetricProperty', 'AsymmetricProperty', 'FunctionalProperty', 'InverseFunctionalProperty', 'ReflexiveProperty', 'IrreflexiveProperty'];
  var CHAR_LABEL = { TransitiveProperty: 'Transitive', SymmetricProperty: 'Symmetric', AsymmetricProperty: 'Asymmetric', FunctionalProperty: 'Functional',
    InverseFunctionalProperty: 'Inverse functional', ReflexiveProperty: 'Reflexive', IrreflexiveProperty: 'Irreflexive' };
  var KIND = {}; KIND[OWL + 'ObjectProperty'] = 'object'; KIND[OWL + 'DatatypeProperty'] = 'datatype'; KIND[OWL + 'AnnotationProperty'] = 'annotation'; KIND[RDF + 'Property'] = 'rdf';
  var KIND_LABEL = { object: 'Object', datatype: 'Datatype', annotation: 'Annotation', rdf: 'RDF property' };

  function pickLang(cur, v, lang) { return (!cur || (lang === 'en' && cur.lang !== 'en')) ? { v: v, lang: lang || '' } : cur; }

  var cache = null, loading = null;
  async function load(opt) {
    if (cache && !(opt && opt.force)) return cache;
    if (loading) return loading;
    loading = (async function () {
      var decl = await S.select('SELECT DISTINCT ?p ?g ?t WHERE { GRAPH ?g { ?p a ?t VALUES ?t { owl:ObjectProperty owl:DatatypeProperty owl:AnnotationProperty rdf:Property } } FILTER(isIRI(?p)) }');
      var by = {};
      decl.forEach(function (r) {
        var x = by[r.p] || (by[r.p] = { iri: r.p, graphs: [], kinds: {}, label: null, def: null, domain: [], range: [], sup: [], sub: [], inv: [], chars: {}, dep: false, usage: 0, definedBy: null });
        if (x.graphs.indexOf(r.g) < 0) x.graphs.push(r.g); x.kinds[KIND[r.t]] = 1;
      });
      var q = function (s) { return S.select(s).catch(function () { return []; }); };
      var res = await Promise.all([
        q('SELECT ?p ?l WHERE { ?p rdfs:label|skos:prefLabel ?l FILTER(isLiteral(?l)) ?p a ?t VALUES ?t { owl:ObjectProperty owl:DatatypeProperty owl:AnnotationProperty rdf:Property } }'),
        q('SELECT ?p ?d WHERE { ?p skos:definition|obo:IAO_0000115|rdfs:comment ?d FILTER(isLiteral(?d)) ?p a ?t VALUES ?t { owl:ObjectProperty owl:DatatypeProperty owl:AnnotationProperty rdf:Property } }'),
        q('SELECT DISTINCT ?p ?c WHERE { ?p rdfs:domain ?c FILTER(isIRI(?c)) }'),
        q('SELECT DISTINCT ?p ?c WHERE { ?p rdfs:range ?c FILTER(isIRI(?c)) }'),
        q('SELECT DISTINCT ?p ?s WHERE { ?p rdfs:subPropertyOf ?s FILTER(isIRI(?s) && ?s != ?p) }'),
        q('SELECT DISTINCT ?p ?i WHERE { ?p owl:inverseOf ?i FILTER(isIRI(?i)) }'),
        q('SELECT DISTINCT ?p ?c WHERE { ?p a ?c VALUES ?c { ' + CHARS.map(function (c) { return 'owl:' + c; }).join(' ') + ' } }'),
        q('SELECT DISTINCT ?p WHERE { ?p owl:deprecated true }'),
        q('SELECT ?p (COUNT(*) AS ?n) WHERE { ?s ?p ?o } GROUP BY ?p'),
        q('SELECT DISTINCT ?p ?o WHERE { ?p rdfs:isDefinedBy ?o FILTER(isIRI(?o)) ?p a ?t VALUES ?t { owl:ObjectProperty owl:DatatypeProperty owl:AnnotationProperty rdf:Property } }')
      ]);
      var lab = {}, def = {};
      res[0].forEach(function (r) { if (by[r.p]) lab[r.p] = pickLang(lab[r.p], r.l, r.l$ && r.l$['xml:lang']); });
      res[1].forEach(function (r) { if (by[r.p]) def[r.p] = pickLang(def[r.p], r.d, r.d$ && r.d$['xml:lang']); });
      var add = function (arr, v) { if (arr.indexOf(v) < 0) arr.push(v); };
      res[2].forEach(function (r) { if (by[r.p]) add(by[r.p].domain, r.c); });
      res[3].forEach(function (r) { if (by[r.p]) add(by[r.p].range, r.c); });
      res[4].forEach(function (r) { if (by[r.p]) add(by[r.p].sup, r.s); if (by[r.s]) add(by[r.s].sub, r.p); });
      res[5].forEach(function (r) { if (by[r.p]) add(by[r.p].inv, r.i); if (by[r.i]) add(by[r.i].inv, r.p); });
      res[6].forEach(function (r) { if (by[r.p]) by[r.p].chars[r.c.slice(OWL.length)] = 1; });
      res[7].forEach(function (r) { if (by[r.p]) by[r.p].dep = true; });
      res[8].forEach(function (r) { if (by[r.p]) by[r.p].usage = parseInt(r.n, 10) || 0; });
      res[9].forEach(function (r) { if (by[r.p] && !by[r.p].definedBy) by[r.p].definedBy = r.o; });
      var list = Object.keys(by).map(function (k) {
        var x = by[k];
        x.label = lab[k] ? lab[k].v : S.localName(k);
        x.def = def[k] ? def[k].v : '';
        x.kind = x.kinds.object ? 'object' : x.kinds.datatype ? 'datatype' : x.kinds.annotation ? 'annotation' : 'rdf';
        x.qname = qname(k);
        var f = familyOf(k, x.graphs); x.fam = f.id; x.color = f.color;
        x.home = x.graphs.filter(editableGraph)[0] || null;
        x.editable = !!x.home && x.fam !== 'bfo' && x.fam !== 'ro' && x.fam !== 'obo';
        return x;
      }).sort(function (a, b) { return a.label.localeCompare(b.label); });
      /* labels of the classes used as domain and range */
      var cls = {}; list.forEach(function (x) { x.domain.concat(x.range).forEach(function (c) { cls[c] = 1; }); });
      var classLabels = await labelsOf(Object.keys(cls));
      cache = { list: list, byIri: by, classLabels: classLabels, loadedAt: new Date() };
      return cache;
    })().finally(function () { loading = null; });
    return loading;
  }
  async function labelsOf(iris) {
    var out = {};
    for (var i = 0; i < iris.length; i += 150) {
      var chunk = iris.slice(i, i + 150); if (!chunk.length) continue;
      var rows = await S.select('SELECT ?c ?l WHERE { VALUES ?c { ' + chunk.map(S.iri).join(' ') + ' } ?c rdfs:label|skos:prefLabel ?l FILTER(isLiteral(?l)) }').catch(function () { return []; });
      var best = {}; rows.forEach(function (r) { best[r.c] = pickLang(best[r.c], r.l, r.l$ && r.l$['xml:lang']); });
      Object.keys(best).forEach(function (k) { out[k] = best[k].v; });
    }
    iris.forEach(function (c) { if (!out[c]) out[c] = qname(c); });
    return out;
  }
  var classCache = null;
  async function loadClasses() {
    if (classCache) return classCache;
    var rows = await S.select('SELECT ?c ?g WHERE { GRAPH ?g { ?c a owl:Class } FILTER(isIRI(?c)) }');
    var by = {}; rows.forEach(function (r) { var x = by[r.c] || (by[r.c] = { iri: r.c, graphs: [] }); x.graphs.push(r.g); });
    var labs = await labelsOf(Object.keys(by));
    classCache = Object.keys(by).map(function (k) { var x = by[k], f = familyOf(k, x.graphs); return { iri: k, label: labs[k], qname: qname(k), fam: f.id, color: f.color, graphs: x.graphs, kind: 'class' }; })
      .sort(function (a, b) { return a.label.localeCompare(b.label); });
    return classCache;
  }

  /* ---------------------------------------------------------------- picker */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var CSS = '.kerp{position:fixed;z-index:9999;width:440px;max-width:94vw;max-height:72vh;display:flex;flex-direction:column;background:var(--ke-surface,#fff);color:var(--ke-ink,#1F2933);'
    + 'border:1px solid var(--ke-line,#D5DBE1);border-radius:10px;box-shadow:0 8px 28px rgba(0,0,0,.22);font:13px var(--ke-sans,system-ui,sans-serif)}'
    + '.kerp .hd{padding:10px 10px 6px;border-bottom:1px solid var(--ke-line-soft,#E6EAEE)}.kerp .tt{font-weight:700;font-size:12px;margin-bottom:6px;color:var(--ke-muted,#5F6B76)}'
    + '.kerp input{width:100%;box-sizing:border-box;padding:7px 9px;border:1px solid var(--ke-line,#D5DBE1);border-radius:6px;background:var(--ke-sunk,#F7F9FB);color:inherit;font:inherit}'
    + '.kerp .fams{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}.kerp .fam{border:1px solid var(--ke-line,#D5DBE1);border-radius:99px;padding:1px 8px;font-size:11px;cursor:pointer;display:inline-flex;gap:5px;align-items:center;background:transparent;color:inherit}'
    + '.kerp .fam[aria-pressed=false]{opacity:.45}.kerp .dot{width:9px;height:9px;border-radius:50%;flex-shrink:0;display:inline-block}'
    + '.kerp .ls{overflow:auto;flex:1;padding:4px 0}.kerp .grp{font:700 10.5px var(--ke-mono,monospace);letter-spacing:.06em;text-transform:uppercase;color:var(--ke-muted,#5F6B76);padding:8px 12px 3px;display:flex;gap:6px;align-items:center}'
    + '.kerp .it{padding:5px 12px;cursor:pointer;display:grid;grid-template-columns:auto 1fr;gap:0 8px;align-items:baseline}.kerp .it.hi{background:var(--ke-accent-soft,#E3EDF8)}'
    + '.kerp .it .l{font-weight:600}.kerp .it .q{font:11px var(--ke-mono,monospace);color:var(--ke-muted,#5F6B76);margin-left:6px}.kerp .it .dr{grid-column:2;font-size:11px;color:var(--ke-muted,#5F6B76)}'
    + '.kerp .it .pref{font-size:10px;font-weight:700;color:var(--ke-ok,#2E7D4F);margin-left:6px}.kerp .ft{border-top:1px solid var(--ke-line-soft,#E6EAEE);padding:8px 12px;font-size:12px;color:var(--ke-muted,#5F6B76);min-height:34px;max-height:90px;overflow:auto}'
    + '.kerp .none{padding:14px;color:var(--ke-muted,#5F6B76)}';
  var openEl = null;
  function close() { if (openEl) { openEl.remove(); openEl = null; document.removeEventListener('mousedown', outside, true); } }
  function outside(e) { if (openEl && !openEl.contains(e.target)) close(); }
  function pick(o) {
    close();
    if (!document.getElementById('kerp-css')) { var st = document.createElement('style'); st.id = 'kerp-css'; st.textContent = CSS; document.head.appendChild(st); }
    var items = o.items || [], famsOn = {}, hi = 0, shown = [];
    var famIds = [], famInfo = {};
    items.forEach(function (x) { if (famIds.indexOf(x.fam) < 0) { famIds.push(x.fam); famInfo[x.fam] = FAM[x.fam] || { id: x.fam, label: x.famLabel || x.fam, color: x.color || '#95A2AE' }; } });
    /* items may bring their own groups (fam, famLabel, color), e.g. policies grouped by kind */
    var rank = function (f) { var i = FAMILIES.findIndex(function (g) { return g[0] === f; }); return FAM[f] ? i : 1000; };
    famIds.sort(function (a, b) { return (rank(a) - rank(b)) || famInfo[a].label.localeCompare(famInfo[b].label); });
    famIds.forEach(function (f) { famsOn[f] = true; });
    var el = document.createElement('div'); el.className = 'kerp'; el.setAttribute('role', 'dialog');
    el.innerHTML = '<div class="hd"><div class="tt">' + esc(o.title || 'Choose') + '</div><input type="search" placeholder="' + esc(o.placeholder || 'Search by label, name or definition…') + '" aria-label="Search">'
      + '<div class="fams">' + famIds.map(function (f) { return '<button type="button" class="fam" data-f="' + f + '" aria-pressed="true"><span class="dot" style="background:' + famInfo[f].color + '"></span>' + esc(famInfo[f].label) + ' <span>' + items.filter(function (x) { return x.fam === f; }).length + '</span></button>'; }).join('') + '</div></div>'
      + '<div class="ls" role="listbox"></div><div class="ft"></div>';
    document.body.appendChild(el); openEl = el;
    var inp = el.querySelector('input'), ls = el.querySelector('.ls'), ft = el.querySelector('.ft');
    var prefer = o.prefer || function () { return false; };
    function render() {
      var q = inp.value.trim().toLowerCase();
      shown = items.filter(function (x) { return famsOn[x.fam] && (!q || (x.label + ' ' + x.qname + ' ' + (x.def || '')).toLowerCase().indexOf(q) >= 0); });
      shown.sort(function (a, b) {
        var pa = prefer(a) ? 0 : 1, pb = prefer(b) ? 0 : 1; if (pa !== pb) return pa - pb;
        if (q) { var sa = a.label.toLowerCase().indexOf(q) === 0 ? 0 : 1, sb = b.label.toLowerCase().indexOf(q) === 0 ? 0 : 1; if (sa !== sb) return sa - sb; }
        var fa = famIds.indexOf(a.fam), fb = famIds.indexOf(b.fam); if (fa !== fb) return fa - fb;
        return a.label.localeCompare(b.label);
      });
      if (hi >= shown.length) hi = 0;
      var html = [], g = null, n = Math.min(shown.length, 400);
      for (var i = 0; i < n; i++) {
        var x = shown[i], grp = prefer(x) ? '★ ' + (o.preferLabel || 'Fits here') : famInfo[x.fam].label;
        if (grp !== g) { g = grp; html.push('<div class="grp"><span class="dot" style="background:' + (prefer(x) ? 'var(--ke-ok,#2E7D4F)' : x.color) + '"></span>' + esc(grp) + '</div>'); }
        html.push('<div class="it' + (i === hi ? ' hi' : '') + '" data-i="' + i + '" role="option" title="' + esc(x.iri) + '"><span class="dot" style="background:' + x.color + '"></span><span><span class="l">' + esc(x.label) + '</span><span class="q">' + esc(x.qname) + '</span>'
          + (x.iri === o.current ? '<span class="pref">current</span>' : '') + '</span>' + (o.detail ? '<span class="dr">' + o.detail(x) + '</span>' : '') + '</div>');
      }
      ls.innerHTML = html.join('') || '<div class="none">Nothing matches.</div>';
      if (shown.length > n) ls.insertAdjacentHTML('beforeend', '<div class="none">' + (shown.length - n) + ' more — refine the search.</div>');
      var cur = shown[hi]; ft.textContent = cur ? (cur.def || 'No definition recorded.') : '';
      var h = ls.querySelector('.it.hi'); if (h) h.scrollIntoView({ block: 'nearest' });
    }
    function choose(i) { var x = shown[i]; if (!x) return; close(); if (o.onChoose) o.onChoose(x); }
    inp.addEventListener('input', function () { hi = 0; render(); });
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { hi = Math.min(hi + 1, shown.length - 1); render(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { hi = Math.max(hi - 1, 0); render(); e.preventDefault(); }
      else if (e.key === 'Enter') { choose(hi); e.preventDefault(); }
      else if (e.key === 'Escape') { close(); e.preventDefault(); }
    });
    ls.addEventListener('mousemove', function (e) { var it = e.target.closest('.it'); if (it && +it.dataset.i !== hi) { hi = +it.dataset.i; ls.querySelectorAll('.it.hi').forEach(function (n) { n.classList.remove('hi'); }); it.classList.add('hi'); var c = shown[hi]; ft.textContent = c ? (c.def || 'No definition recorded.') : ''; } });
    ls.addEventListener('click', function (e) { var it = e.target.closest('.it'); if (it) choose(+it.dataset.i); });
    el.querySelectorAll('.fam').forEach(function (b) { b.addEventListener('click', function (e) {
      var f = b.dataset.f;
      if (e.altKey || e.metaKey) { famIds.forEach(function (k) { famsOn[k] = k === f; }); } else famsOn[f] = !famsOn[f];
      el.querySelectorAll('.fam').forEach(function (x) { x.setAttribute('aria-pressed', String(!!famsOn[x.dataset.f])); });
      hi = 0; render(); inp.focus(); }); });
    /* position next to the anchor */
    var r = o.anchor && o.anchor.getBoundingClientRect ? o.anchor.getBoundingClientRect() : { left: (o.x || 100), bottom: (o.y || 100), top: (o.y || 100) };
    var w = Math.min(440, innerWidth - 16), left = Math.max(8, Math.min(r.left, innerWidth - w - 8));
    el.style.left = left + 'px';
    var below = innerHeight - r.bottom, top = below > 320 ? r.bottom + 4 : Math.max(8, r.top - Math.min(innerHeight * 0.72, 520) - 4);
    el.style.top = top + 'px';
    setTimeout(function () { document.addEventListener('mousedown', outside, true); }, 0);
    render(); inp.focus();
    return { close: close };
  }
  function dr(x, labels) {
    var L = function (c) { return esc((labels && labels[c]) || qname(c)); };
    var d = x.domain && x.domain.length ? x.domain.map(L).join(' | ') : 'any', r = x.range && x.range.length ? x.range.map(L).join(' | ') : 'any';
    return (KIND_LABEL[x.kind] || '') + ' · ' + d + ' → ' + r;
  }
  async function pickRelation(o) {
    var c = await load();
    var kinds = o.kinds || ['object'];
    var items = c.list.filter(function (x) { return kinds.indexOf(x.kind) >= 0 && !x.dep && (!o.filter || o.filter(x)); });
    return pick(Object.assign({ title: 'Choose a relation', items: items, detail: function (x) { return dr(x, c.classLabels); } }, o, { items: items }));
  }
  async function pickClass(o) {
    var items = await loadClasses();
    if (o.filter) items = items.filter(o.filter);
    return pick(Object.assign({ title: 'Choose a class', placeholder: 'Search classes by label or name…', items: items, detail: function (x) { return esc(x.qname); } }, o, { items: items }));
  }

  window.KeRelations = {
    load: load, loadClasses: loadClasses, labelsOf: labelsOf, pick: pick, pickRelation: pickRelation, pickClass: pickClass, close: close,
    familyOf: familyOf, FAMILIES: FAMILIES.map(function (f) { return FAM[f[0]]; }), FAM: FAM, qname: qname, editableGraph: editableGraph,
    CHARS: CHARS, CHAR_LABEL: CHAR_LABEL, KIND_LABEL: KIND_LABEL, domainRange: dr,
    invalidate: function () { cache = null; classCache = null; }
  };
})();
