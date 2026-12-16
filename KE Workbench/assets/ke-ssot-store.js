/* ==========================================================================
   KE Workbench — SSOT store: GraphDB is the only source and the only store
   for the Rules & logic tools.

   Every data constant a tool uses is one named graph:
     https://www.insperity.com/ssot/<tool>/<CONSTANT>
   Saved documents (the SSOT Editor's change log and reviews) are one named
   graph each:
     https://www.insperity.com/ssot/<tool>/<collection>/<id>

   Encoding (lossless; the same in ingest/ssot_tools_load.py's seed files):
     <graph> ssot:value X
     object  → a ssot:Record ; ssot:keys "[key order as JSON]" ; ssot:<key> value … ;
               an IRI <graph>/<id> when it has a unique string id (id or Rule_ID),
               otherwise a blank node; rdfs:label from name / term / title
     array   → a rdf:Seq ; ssot:length n ; rdf:_1 … rdf:_n
     string  → plain literal · integer → xsd:integer · other number → xsd:double
     boolean → xsd:boolean · null → ssot:null · RegExp → "/source/flags"^^ssot:RegExp
   Each field is its own triple, so records can be queried with SPARQL
   (e.g. ?r ssot:Rule_ID "PAY-001" ; ssot:Logic ?logic).

   Pages load their data with KeSsot.boot(); there is no embedded fallback.
   ========================================================================== */
(function () {
  var V = 'https://www.insperity.com/ssot/vocab#', BASE = 'https://www.insperity.com/ssot/';
  var RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#', RDFS = 'http://www.w3.org/2000/01/rdf-schema#', XSD = 'http://www.w3.org/2001/XMLSchema#';

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function repo() {
    var q = null; try { q = new URLSearchParams(location.search).get('repo'); } catch (e) {}
    return q || lsGet('ke-repo') || 'value-kb';
  }
  function ep() { return '/graphdb/repositories/' + encodeURIComponent(repo()); }
  async function http(method, url, body, ctype, accept, ms) {
    var ac = new AbortController(), t = setTimeout(function () { ac.abort(); }, ms || 30000);
    try {
      var h = {}; if (ctype) h['Content-Type'] = ctype; if (accept) h['Accept'] = accept;
      var r = await fetch(url, { method: method, headers: h, body: body, signal: ac.signal });
      if (!r.ok) { var tx = ''; try { tx = (await r.text()).slice(0, 200); } catch (e) {} throw new Error('GraphDB answered HTTP ' + r.status + (tx ? ': ' + tx : '')); }
      return r;
    } catch (e) { if (e.name === 'AbortError') throw new Error('GraphDB did not answer in time'); throw e; }
    finally { clearTimeout(t); }
  }
  async function select(q) {
    var r = await http('POST', ep() + '?infer=false', q, 'application/sparql-query', 'application/sparql-results+json');
    var j = await r.json(); return j.results.bindings;
  }
  function graphUrl(g) { return ep() + '/rdf-graphs/service?graph=' + encodeURIComponent(g); }
  async function putGraph(g, nt) { await http('PUT', graphUrl(g), nt, 'application/n-triples'); }
  async function dropGraph(g) { try { await http('DELETE', graphUrl(g)); } catch (e) { if (!/HTTP 404/.test(e.message)) throw e; } }

  /* ---------- encode: JS value → N-Triples for graph g ---------- */
  function esc(s) { return String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n').replace(/\r/g, '\\r').replace(/\t/g, '\\t'); }
  function encode(g, value) {
    var out = [], n = 0, used = {};
    function idOf(o) { var k = typeof o.id === 'string' ? o.id : typeof o.Rule_ID === 'string' ? o.Rule_ID : null; return k; }
    function node(v) {
      if (v === null || v === undefined) return '<' + V + 'null>';
      if (v instanceof RegExp) return '"' + esc('/' + v.source + '/' + v.flags) + '"^^<' + V + 'RegExp>';
      switch (typeof v) {
        case 'string': return '"' + esc(v) + '"';
        case 'boolean': return '"' + v + '"^^<' + XSD + 'boolean>';
        case 'number': return Number.isInteger(v) ? '"' + v + '"^^<' + XSD + 'integer>' : '"' + (isFinite(v) ? String(v) : (isNaN(v) ? 'NaN' : (v > 0 ? 'INF' : '-INF'))) + '"^^<' + XSD + 'double>';
      }
      var s;
      if (Array.isArray(v)) {
        s = '_:b' + (++n); out.push(s + ' <' + RDF + 'type> <' + RDF + 'Seq> .', s + ' <' + V + 'length> "' + v.length + '"^^<' + XSD + 'integer> .');
        v.forEach(function (x, i) { out.push(s + ' <' + RDF + '_' + (i + 1) + '> ' + node(x) + ' .'); });
        return s;
      }
      var id = idOf(v);
      if (id && !used[id]) { used[id] = 1; s = '<' + g + '/' + encodeURIComponent(id) + '>'; } else s = '_:b' + (++n);
      var keys = Object.keys(v).filter(function (k) { return v[k] !== undefined && typeof v[k] !== 'function'; });
      out.push(s + ' <' + RDF + 'type> <' + V + 'Record> .', s + ' <' + V + 'keys> "' + esc(JSON.stringify(keys)) + '" .');
      var lab = v.name || v.term || v.title || v.Rule_Name; if (typeof lab === 'string') out.push(s + ' <' + RDFS + 'label> "' + esc(lab) + '" .');
      keys.forEach(function (k) { out.push(s + ' <' + V + encodeURIComponent(k) + '> ' + node(v[k]) + ' .'); });
      return s;
    }
    var root = node(value);
    out.unshift('<' + g + '> <' + V + 'value> ' + root + ' .');
    return out.join('\n') + '\n';
  }

  /* ---------- decode: SPARQL JSON rows of one graph → JS value ---------- */
  function decode(g, rows) {
    var idx = {};
    function key(t) { return t.type === 'bnode' ? '_:' + t.value : t.value; }
    rows.forEach(function (b) { var k = key(b.s); (idx[k] = idx[k] || []).push([b.p.value, b.o]); });
    function one(k, p) { var a = idx[k] || []; for (var i = 0; i < a.length; i++) if (a[i][0] === p) return a[i][1]; return null; }
    function val(t, depth) {
      if (depth > 200) throw new Error('Nesting too deep in ' + g);
      if (t.type === 'literal' || t.type === 'typed-literal') {
        var dt = t.datatype || '';
        if (dt === XSD + 'integer' || dt === XSD + 'int' || dt === XSD + 'long') return parseInt(t.value, 10);
        if (dt === XSD + 'double' || dt === XSD + 'decimal' || dt === XSD + 'float') return t.value === 'INF' ? Infinity : t.value === '-INF' ? -Infinity : parseFloat(t.value);
        if (dt === XSD + 'boolean') return t.value === 'true' || t.value === '1';
        if (dt === V + 'RegExp') { var m = /^\/([\s\S]*)\/([a-z]*)$/.exec(t.value); return m ? new RegExp(m[1], m[2]) : new RegExp(t.value); }
        return t.value;
      }
      if (t.type === 'uri' && t.value === V + 'null') return null;
      var k = key(t), ty = one(k, RDF + 'type');
      if (ty && ty.value === RDF + 'Seq') {
        var len = parseInt((one(k, V + 'length') || { value: '0' }).value, 10), arr = new Array(len);
        for (var i = 0; i < len; i++) { var it = one(k, RDF + '_' + (i + 1)); arr[i] = it ? val(it, depth + 1) : undefined; }
        return arr;
      }
      var ks = one(k, V + 'keys');
      if (ks) {
        var o = {}; JSON.parse(ks.value).forEach(function (kk) { var x = one(k, V + encodeURIComponent(kk)); o[kk] = x ? val(x, depth + 1) : undefined; });
        return o;
      }
      return t.type === 'uri' ? t.value : null;
    }
    var root = one(g, V + 'value');
    if (!root) throw new Error('Graph <' + g + '> has no ssot:value');
    return val(root, 0);
  }
  function groupByGraph(rows) { var by = {}; rows.forEach(function (b) { (by[b.g.value] = by[b.g.value] || []).push(b); }); return by; }

  /* ---------- tool data ---------- */
  var DATA = {}, TOOL = null;
  async function loadConsts(tool, names) {
    var gs = names.map(function (n) { return BASE + tool + '/' + n; });
    var rows = await select('SELECT ?g ?s ?p ?o WHERE { VALUES ?g { ' + gs.map(function (g) { return '<' + g + '>'; }).join(' ') + ' } GRAPH ?g { ?s ?p ?o } }');
    var by = groupByGraph(rows), missing = [], out = {}, triples = 0;
    names.forEach(function (n, i) { var g = gs[i]; if (!by[g]) { missing.push(n); return; } triples += by[g].length; out[n] = decode(g, by[g]); });
    return { data: out, missing: missing, triples: triples };
  }
  async function loadCollection(tool, coll) {
    var pre = BASE + tool + '/' + coll + '/';
    var rows = await select('SELECT ?g ?s ?p ?o WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + pre + '")) }');
    var by = groupByGraph(rows), docs = [];
    Object.keys(by).sort().forEach(function (g) { docs.push({ id: decodeURIComponent(g.slice(pre.length)), value: decode(g, by[g]) }); });
    return docs;
  }
  /* After the SSOT register changes, rebuild the governed-artifact classification in the SKL
     (assets/ke-classify.ru), so every rule, constraint, calculation and measure stays related to
     its governed concepts. A failed rebuild is reported in the banner and never blocks the save. */
  function reclassify() { if (TOOL === 'editor' && window.KeClassify) window.KeClassify.refresh().catch(function (e) { try { console.warn('SKL classification not rebuilt: ' + e.message); } catch (x) {} }); }
  async function saveConst(name, value) { await putGraph(BASE + TOOL + '/' + name, encode(BASE + TOOL + '/' + name, value)); DATA[name] = value; reclassify(); }
  async function dropConst(name) { await dropGraph(BASE + TOOL + '/' + name); delete DATA[name]; reclassify(); }

  /* ---------- document store with the API the SSOT Editor uses ---------- */
  function db(tool) {
    var listeners = {};
    async function notify(coll) {
      var ls = listeners[coll] || []; if (!ls.length) return;
      var docs; try { docs = await loadCollection(tool, coll); } catch (e) { ls.forEach(function (l) { if (l.err) l.err(e); }); return; }
      var snap = { docs: docs.map(function (d) { return { id: d.id, data: function () { return JSON.parse(JSON.stringify(d.value)); } }; }) };
      ls.forEach(function (l) { l.cb(snap); });
    }
    function docRef(coll, id) {
      var g = BASE + tool + '/' + coll + '/' + encodeURIComponent(id);
      return {
        id: id,
        set: async function (body) { await putGraph(g, encode(g, body)); notify(coll); },
        update: async function (patch) {
          var rows = await select('SELECT ?g ?s ?p ?o WHERE { VALUES ?g { <' + g + '> } GRAPH ?g { ?s ?p ?o } }');
          var cur = rows.length ? decode(g, rows) : {}; Object.keys(patch).forEach(function (k) { cur[k] = patch[k]; });
          await putGraph(g, encode(g, cur)); notify(coll);
        },
        delete: async function () { await dropGraph(g); notify(coll); }
      };
    }
    function newId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
    setInterval(function () { Object.keys(listeners).forEach(notify); }, 20000);
    return {
      collection: function (coll) {
        return {
          doc: function (id) { return docRef(coll, id || newId()); },
          onSnapshot: function (cb, err) { (listeners[coll] = listeners[coll] || []).push({ cb: cb, err: err }); notify(coll); return function () {}; }
        };
      },
      doc: function (path) { var i = path.indexOf('/'); return docRef(path.slice(0, i), path.slice(i + 1)); }
    };
  }
  function user() {
    return {
      /* The name comes from the workbench settings (Your name) or the field in the banner; it is never asked in a pop-up. */
      id: async function () { return (lsGet('ke-user') || '').trim() || null; },
      canEdit: async function () { return true; },
      can: async function () { return true; },
      profiles: async function (ids) { var o = {}; ids.forEach(function (i) { o[i] = { name: i }; }); return o; }
    };
  }
  function downloads() {
    return { save: async function (f) { var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([f.data], { type: 'text/plain' })); a.download = f.filename; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000); } };
  }

  /* ---------- boot: load, then run the page's deferred scripts ---------- */
  function banner(html, cls) {
    var d = document.getElementById('ke-ssot-banner');
    if (!d) { d = document.createElement('div'); d.id = 'ke-ssot-banner'; document.body.insertBefore(d, document.body.firstChild); }
    d.className = cls || ''; d.innerHTML = html;
  }
  var CSS = '#ke-ssot-banner{font:13px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;padding:10px 16px;border-bottom:1px solid #D5DBE1;background:#EEF3F9;color:#1F2933}' +
    '#ke-ssot-banner.err{background:#FBEAE8;color:#7A1F16;border-color:#E8B4AE}#ke-ssot-banner.ok{background:#E5F3EA;color:#1D5233;border-color:#B9DCC5;padding:4px 16px;font-size:12px}' +
    '#ke-ssot-banner code{font:12px ui-monospace,Menlo,monospace;background:rgba(0,0,0,.06);padding:1px 4px;border-radius:3px}' +
    ':root[data-theme="dark"] #ke-ssot-banner{background:#1C2632;color:#E4EAF0;border-color:#2B3642}:root[data-theme="dark"] #ke-ssot-banner.err{background:#3A1C1A;color:#F2B8B1}:root[data-theme="dark"] #ke-ssot-banner.ok{background:#14301F;color:#9EE0B8}';
  async function boot(opt) {
    TOOL = opt.tool;
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    var deferred = [].slice.call(document.querySelectorAll('script[data-ke-deferred]'));
    function fail(msg) {
      banner('<b>Can’t load from GraphDB.</b> ' + msg + '<br>This tool reads and stores its data only in GraphDB (repository <code>' + repo() + '</code>). Open it through the repository server (<code>start.command</code> in the Knowledge-Engineering folder) with GraphDB running, and load the data with <code>python3 ingest/ssot_tools_load.py</code>.', 'err');
    }
    if (!/^https?:$/.test(location.protocol)) return fail('The page was opened as a file, so it can’t reach the workbench proxy.');
    banner('Loading ' + (opt.title || 'data') + ' from GraphDB repository <code>' + repo() + '</code>…');
    var res;
    var opts = opt.optional || [];
    try { res = await loadConsts(opt.tool, opt.consts.concat(opts)); res.missing = res.missing.filter(function (m) { return opts.indexOf(m) < 0; }); }
    catch (e) { return fail(e.message + '.'); }
    if (res.missing.length) return fail('These graphs are missing: ' + res.missing.map(function (m) { return '<code>ssot/' + opt.tool + '/' + m + '</code>'; }).join(', ') + '.');
    DATA = res.data;
    banner('<span title="' + opt.consts.length + ' named graphs under ' + BASE + opt.tool + '/">● Data from GraphDB repository <b>' + repo() + '</b> · ' + Object.keys(res.data).length + ' graphs · ' + res.triples.toLocaleString() + ' triples</span>', 'ok');
    if (opt.user) {
      var ok = document.getElementById('ke-ssot-banner'), nm = (lsGet('ke-user') || '').trim();
      ok.insertAdjacentHTML('beforeend', ' · <label style="white-space:nowrap">Your name for the change log <input id="ke-user-in" value="' + nm.replace(/"/g, '&quot;') + '" placeholder="set in workbench settings or here" style="font:inherit;padding:1px 6px;border:1px solid #B9DCC5;border-radius:4px;width:190px"></label>' + (nm ? '' : ' <b>Set your name before saving changes.</b>'));
      var inp = document.getElementById('ke-user-in');
      inp.addEventListener('change', function () { var v = inp.value.trim(); if (v) lsSet('ke-user', v); setUser(v || null); });
    }
    deferred.forEach(function (s) { var x = document.createElement('script'); x.textContent = s.textContent; s.parentNode.insertBefore(x, s.nextSibling); });
  }

  /* Keep the name in step when it is changed in the workbench settings or another tab */
  var userListeners = [];
  function setUser(v) { var inp = document.getElementById('ke-user-in'); if (inp && inp.value !== (v || '')) inp.value = v || ''; userListeners.forEach(function (f) { try { f(v); } catch (e) {} }); }
  window.addEventListener('storage', function (e) { if (e.key === 'ke-user') setUser((e.newValue || '').trim() || null); });
  window.addEventListener('message', function (e) { var d = e.data; if (d && d.type === 'ke-settings' && typeof d.user === 'string') setUser(d.user.trim() || null); });

  window.KeSsot = {
    BASE: BASE, VOCAB: V, repo: repo, boot: boot, encode: encode, decode: decode,
    value: function (name) { if (!(name in DATA)) throw new Error('KeSsot: ' + name + ' was not loaded from GraphDB'); return DATA[name]; },
    has: function (name) { return name in DATA; },
    saveConst: saveConst, dropConst: dropConst,
    loadOptional: async function (name) { var r = await loadConsts(TOOL, [name]); if (r.missing.length) return undefined; DATA[name] = r.data[name]; return DATA[name]; },
    db: db, user: user, downloads: downloads,
    onUser: function (f) { userListeners.push(f); }
  };
})();
