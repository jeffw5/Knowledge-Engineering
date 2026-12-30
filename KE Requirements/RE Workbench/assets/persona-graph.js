/* Persona instance graph diagram (RE Workbench 2.7.1)
   Draws the record graphs of one persona instance as a node-link diagram: where the instance came from (interview,
   persona type), who it represents (person, organization, title, roles), the instance with its profile and assembly
   run, then its jobs, job steps and desired outcomes. It reads the Turtle that PIR.toTurtle writes, so the picture
   shows exactly what is saved. Profile attributes are folded into the profile node. Click a node for its triples.
   No libraries: plain SVG. */
(function () {
  'use strict';
  var SVGNS = 'http://www.w3.org/2000/svg';

  // ── a reader for the Turtle PIR.toTurtle writes: '# graph <g>' headers, one statement per subject, ending ' .' ──
  function parse(text) {
    var out = [], g = '', buf = [];
    String(text || '').split('\n').forEach(function (line) {
      if (/^# graph /.test(line)) { g = line.slice(8).trim(); return; }
      if (!line.trim()) return;
      buf.push(line);
      if (/\s\.$/.test(line)) { var s = statement(buf.join('\n'), g); if (s) out.push(s); buf = []; }
    });
    return out;
  }
  function statement(txt, g) {
    var m = /^<([^>]+)>\s+/.exec(txt); if (!m) return null;
    var body = txt.slice(m[0].length).replace(/\s\.$/, ''), props = [];
    splitProps(body).forEach(function (p) {
      p = p.trim(); var pm = /^(a|<[^>]+>)\s+([\s\S]*)$/.exec(p); if (!pm) return;
      var pred = pm[1] === 'a' ? 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type' : pm[1].slice(1, -1), obj = pm[2].trim();
      if (obj.charAt(0) === '<') (obj.match(/<[^>]+>/g) || []).forEach(function (o) { props.push({ p: pred, o: o.slice(1, -1), iri: true }); });
      else { var lm = /^"((?:[^"\\]|\\.)*)"/.exec(obj); if (lm) props.push({ p: pred, o: lm[1].replace(/\\n/g, '\n').replace(/\\(["\\])/g, '$1'), iri: false }); }
    });
    return { s: m[1], g: g, props: props, ttl: txt };
  }
  // splits on ' ;' separators that sit outside string literals
  function splitProps(body) {
    var parts = [], cur = '', inStr = false;
    for (var i = 0; i < body.length; i++) {
      var c = body.charAt(i);
      if (inStr) { cur += c; if (c === '\\') { cur += body.charAt(++i); } else if (c === '"') inStr = false; continue; }
      if (c === '"') { inStr = true; cur += c; continue; }
      if (c === ';' && /\s$/.test(cur)) { parts.push(cur); cur = ''; continue; }
      cur += c;
    }
    if (cur.trim()) parts.push(cur);
    return parts;
  }
  var local = function (iri) { return String(iri).replace(/[#/]$/, '').split(/[#/]/).pop(); };

  // ── classes: column, colour, caption ──
  var KIND = {
    voc:       { col: 0, color: '#B8842B', cap: 'VOC interview' },
    interview: { col: 0, color: '#B8842B', cap: 'Persona interview' },
    type:      { col: 0, color: '#A0522D', cap: 'Persona type' },
    person:    { col: 0, color: '#2E7D5B', cap: 'Person' },
    organization: { col: 0, color: '#2E7D5B', cap: 'Organization' },
    title:     { col: 0, color: '#2E7D5B', cap: 'Title' },
    role:      { col: 0, color: '#2E7D5B', cap: 'Role' },
    persona:   { col: 1, color: '#2E6E8E', cap: 'Persona instance' },
    profile:   { col: 1, color: '#7A5AA6', cap: 'Persona profile' },
    assembly:  { col: 1, color: '#6B7280', cap: 'Assembly run' },
    job:       { col: 2, color: '#1C5FA8', cap: 'Job' },
    step:      { col: 3, color: '#3F8F6A', cap: 'Job step' },
    outcome:   { col: 4, color: '#C27C2C', cap: 'Desired outcome' }
  };
  var COLS = ['Sources, parties and roles', 'Persona instance', 'Jobs · performsJob', 'Job steps · hasStep', 'Desired outcomes · hasOutcome'];
  // the links drawn; inverse and bookkeeping links (isProfileOf, isStepOf, outcomeOf, roleOf, usedPart …) stay in the triples
  var DRAW = { hasProfile: 1, representsPerson: 1, representsOrganization: 1, includesTitle: 1, includesRole: 1, hasPersonaType: 1, isAssembledFrom: 1,
    wasAssembledBy: 1, performsJob: 1, hasStep: 1, hasOutcome: 1, hasRole: 1, memberOf: 1, wasDerivedFrom: 1 };

  function kindOf(types, iri) {
    var t = types.map(local);
    if (t.indexOf('persona-instance') >= 0) return 'persona';
    if (t.indexOf('persona-profile') >= 0) return 'profile';
    if (t.indexOf('persona-assembly') >= 0) return 'assembly';
    if (t.indexOf('profile-attribute') >= 0) return 'attribute';
    if (t.indexOf('desired-outcome') >= 0) return 'outcome';
    if (t.indexOf('job-step') >= 0 || t.indexOf('job-map-step') >= 0) return 'step';
    if (t.indexOf('job') >= 0 || t.indexOf('core-functional-job') >= 0 || t.indexOf('emotional-job') >= 0) return t.indexOf('emotional-job') >= 0 ? 'job' : 'job';
    if (t.indexOf('person') >= 0) return 'person';
    if (t.indexOf('organization') >= 0) return 'organization';
    if (t.indexOf('title') >= 0) return 'title';
    if (t.indexOf('role') >= 0) return 'role';
    if (/voice-of-the-customer-interview/.test(iri)) return 'voc';
    if (/interview/.test(iri)) return 'interview';
    return '';
  }

  function build(text) {
    var st = parse(text), nodes = {}, edges = [], bySubj = {};
    st.forEach(function (s) {
      var n = bySubj[s.s] = bySubj[s.s] || { iri: s.s, types: [], props: [], ttl: [], graphs: [] };
      s.props.forEach(function (p) { if (local(p.p) === 'type') n.types.push(p.o); else n.props.push(p); });
      n.ttl.push(s.ttl); if (s.g && n.graphs.indexOf(s.g) < 0) n.graphs.push(s.g);
    });
    function lit(n, name) { var p = n && n.props.filter(function (x) { return !x.iri && local(x.p) === name; })[0]; return p ? p.o : ''; }
    var persona = null;
    Object.keys(bySubj).forEach(function (k) {
      var n = bySubj[k], kind = kindOf(n.types, k); n.kind = kind;
      if (kind === 'persona') persona = n;
    });
    if (!persona) return null;
    function ensure(iri, kind) {
      var src = bySubj[iri] || { iri: iri, types: [], props: [], ttl: [], graphs: [] };
      if (!nodes[iri]) nodes[iri] = { iri: iri, kind: kind || src.kind, src: src };
      return nodes[iri];
    }
    function label(n) {
      var s = n.src, k = n.kind;
      if (k === 'persona') return lit(s, 'prefLabel') || local(n.iri);
      if (k === 'profile') { var a = s.props.filter(function (p) { return local(p.p) === 'hasProfileAttribute'; }).length; return a + ' attribute' + (a === 1 ? '' : 's'); }
      if (k === 'assembly') return 'used ' + s.props.filter(function (p) { return local(p.p) === 'usedPart'; }).length + ' parts';
      if (k === 'job') return lit(s, 'hasJobStatement') || lit(s, 'prefLabel');
      if (k === 'step') return lit(s, 'hasStepStatement') || lit(s, 'prefLabel');
      if (k === 'outcome') return lit(s, 'hasOutcomeStatement') || lit(s, 'prefLabel');
      return lit(s, 'prefLabel') || lit(s, 'label') || local(n.iri);
    }
    function id(n) {
      var s = n.src, k = n.kind;
      if (k === 'persona' || k === 'profile') return lit(s, 'identifier') || local(n.iri);
      if (k === 'job' || k === 'step' || k === 'outcome') return lit(s, 'hasIdentifier') || local(n.iri);
      if (k === 'type') return local(n.iri);
      return local(n.iri);
    }
    // walk from the persona instance along the drawn links
    ensure(persona.iri, 'persona');
    var seen = {}, q = [persona.iri];
    while (q.length) {
      var cur = q.shift(); if (seen[cur]) continue; seen[cur] = 1;
      var cn = nodes[cur], src = bySubj[cur]; if (!src) continue;
      src.props.forEach(function (p) {
        var pl = local(p.p); if (!p.iri || !DRAW[pl]) return;
        var tk = bySubj[p.o] ? bySubj[p.o].kind : '';
        if (pl === 'hasPersonaType') tk = 'type';
        if (pl === 'wasDerivedFrom' || pl === 'isAssembledFrom') { if (!/interview/.test(p.o) || !(cn.kind === 'persona' || cn.kind === 'person')) return; tk = /voice-of-the-customer-interview/.test(p.o) ? 'voc' : 'interview'; }
        if (!KIND[tk]) return;
        if (pl === 'hasRole' && cn.kind === 'person') return; // the same role the instance includes (includesRole)
        ensure(p.o, tk);
        if (!edges.some(function (e) { return e.f === cur && e.t === p.o; })) edges.push({ f: cur, t: p.o, p: pl });
        q.push(p.o);
      });
    }
    Object.keys(nodes).forEach(function (k) { var n = nodes[k]; n.label = label(n); n.id = id(n); });
    return { nodes: nodes, edges: edges, persona: persona.iri, bySubj: bySubj };
  }

  // ── layout: tree order on the right (outcomes set the rows), the rest centred in their column ──
  var W = 196, H = 50, GAPX = 54, ROW = 60, TOP = 40, PAD = 12;
  function layout(G) {
    var cols = [[], [], [], [], []], N = G.nodes, out = function (f, p) { return G.edges.filter(function (e) { return e.f === f && (!p || e.p === p); }).map(function (e) { return e.t; }); };
    var slot = 0;
    out(G.persona, 'performsJob').forEach(function (j) {
      var steps = out(j, 'hasStep'), ys = [];
      steps.forEach(function (s) {
        var os = out(s, 'hasOutcome'), oy = [];
        os.forEach(function (o) { N[o].y = slot++; oy.push(N[o].y); cols[4].push(o); });
        N[s].y = oy.length ? (oy[0] + oy[oy.length - 1]) / 2 : slot++; ys.push(N[s].y); cols[3].push(s);
      });
      N[j].y = ys.length ? (ys[0] + ys[ys.length - 1]) / 2 : slot++; cols[2].push(j);
    });
    var order = ['voc', 'interview', 'type', 'person', 'organization', 'title', 'role', 'persona', 'profile', 'assembly'];
    Object.keys(N).forEach(function (k) { var n = N[k], c = KIND[n.kind].col; if (c <= 1) cols[c].push(k); });
    [0, 1].forEach(function (c) { cols[c].sort(function (a, b) { return order.indexOf(N[a].kind) - order.indexOf(N[b].kind) || (N[a].iri < N[b].iri ? -1 : 1); }); });
    var rows = Math.max(slot, cols[0].length, cols[1].length, 3);
    [0, 1].forEach(function (c) {
      var list = cols[c], start = (rows - list.length) / 2;
      // the persona instance sits level with the middle of its jobs
      if (c === 1 && cols[2].length) { var jy = cols[2].map(function (k) { return N[k].y; }); start = Math.max(0, Math.min(rows - list.length, (jy[0] + jy[jy.length - 1]) / 2)); }
      list.forEach(function (k, i) { N[k].y = start + i; });
    });
    var used = cols.map(function (l) { return l.length > 0; });
    var xs = [], x = PAD + 26; used.forEach(function (u, i) { xs[i] = x; if (u) x += W + GAPX; });
    Object.keys(N).forEach(function (k) { var n = N[k]; n.x = xs[KIND[n.kind].col]; n.py = TOP + n.y * ROW; });
    return { width: x - GAPX + PAD, height: TOP + rows * ROW + PAD, xs: xs, used: used };
  }

  function el(name, attrs, parent) { var e = document.createElementNS(SVGNS, name); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
  function clip(s, n) { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function draw(host, text, opts) {
    opts = opts || {};
    host.innerHTML = '';
    var G = build(text);
    if (!G) { host.innerHTML = '<div class="empty">Nothing to draw yet.</div>'; return; }
    var L = layout(G), N = G.nodes;
    var wrap = document.createElement('div'); wrap.className = 'pg-wrap'; host.appendChild(wrap);
    var svg = el('svg', { viewBox: '0 0 ' + L.width + ' ' + L.height, width: L.width, height: L.height, role: 'img', 'aria-label': 'Record graphs of persona instance ' + N[G.persona].id }, wrap);
    var defs = el('defs', {}, svg);
    var mk = el('marker', { id: 'pg-arrow', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, defs);
    el('path', { d: 'M0,0 L10,5 L0,10 z', class: 'pg-arrowhead' }, mk);
    L.used.forEach(function (u, i) { if (!u) return; var t = el('text', { x: L.xs[i], y: 18, class: 'pg-col' }, svg); t.textContent = COLS[i].toUpperCase(); });
    var eg = el('g', {}, svg), ng = el('g', {}, svg), paths = [];
    G.edges.forEach(function (e) {
      var a = N[e.f], b = N[e.t], ay = a.py + H / 2, by = b.py + H / 2, ax, bx;
      if (b.x > a.x) { ax = a.x + W; bx = b.x; } else if (b.x < a.x) { ax = a.x; bx = b.x + W; } else { ax = a.x + W; bx = b.x + W; }
      if (b.x === a.x) { ax = bx = a.x; } // same column: a short arc on the left side
      var dx = b.x === a.x ? -26 : (bx - ax) / 2, d = 'M' + ax + ',' + ay + ' C' + (ax + dx) + ',' + ay + ' ' + (bx - dx) + ',' + by + ' ' + bx + ',' + by;
      if (b.x === a.x) d = 'M' + ax + ',' + ay + ' C' + (ax - 26) + ',' + ay + ' ' + (bx - 26) + ',' + by + ' ' + bx + ',' + by;
      var p = el('path', { d: d, class: 'pg-edge', 'marker-end': 'url(#pg-arrow)' }, eg); el('title', {}, p).textContent = e.p;
      p._e = e; paths.push(p);
    });
    var detail = document.createElement('div'); detail.className = 'pg-detail'; detail.innerHTML = '<span class="note">Click a node to see its triples and the record graph it is saved in.</span>';
    host.appendChild(detail);
    var sel = null;
    Object.keys(N).forEach(function (k) {
      var n = N[k], K = KIND[n.kind], g = el('g', { class: 'pg-node' + (k === G.persona ? ' main' : ''), transform: 'translate(' + n.x + ',' + n.py + ')', tabindex: 0, role: 'button', 'aria-label': K.cap + ' ' + n.id + ': ' + n.label }, ng);
      el('rect', { width: W, height: H, rx: 6, class: 'pg-box' }, g);
      el('rect', { width: 4, height: H, rx: 2, fill: K.color }, g);
      var c = el('text', { x: 12, y: 17, class: 'pg-cap', fill: K.color }, g); c.textContent = K.cap.toUpperCase() + (n.id && n.kind !== 'type' && n.kind !== 'interview' ? '  ' + clip(n.id, 22) : '');
      var t = el('text', { x: 12, y: 36, class: 'pg-lbl' }, g); t.textContent = clip(n.label, 31);
      el('title', {}, g).textContent = K.cap + ' — ' + n.label + '\n' + n.iri;
      function pick() {
        if (sel) sel.classList.remove('sel'); sel = g; g.classList.add('sel');
        paths.forEach(function (p) { p.classList.toggle('hot', p._e.f === k || p._e.t === k); });
        var src = n.src, attrs = n.kind === 'profile' ? src.props.filter(function (p) { return local(p.p) === 'hasProfileAttribute'; }).map(function (p) { return G.bySubj[p.o]; }).filter(Boolean) : [];
        var lit = function (s, nm) { var p = s.props.filter(function (x) { return !x.iri && local(x.p) === nm; })[0]; return p ? p.o : ''; };
        var rel = G.edges.filter(function (e) { return e.f === k || e.t === k; }).map(function (e) { var o = N[e.f === k ? e.t : e.f]; return '<li>' + (e.f === k ? '<span class="mono">' + esc(e.p) + '</span> → ' : '← <span class="mono">' + esc(e.p) + '</span> of ') + esc(KIND[o.kind].cap) + ' <span class="mono">' + esc(o.id) + '</span></li>'; });
        detail.innerHTML = '<div class="pg-dh"><b style="color:' + K.color + '">' + esc(K.cap) + '</b> <span class="mono">' + esc(n.id) + '</span></div>'
          + '<div class="note mono">' + esc(n.iri) + '</div>'
          + (src.graphs.length ? '<div class="note">Record graph: <span class="mono">' + src.graphs.map(esc).join(', ') + '</span></div>' : '<div class="note">Not a record of this instance: it is linked by IRI and kept in its own graph.</div>')
          + (rel.length ? '<ul class="pg-rel">' + rel.join('') + '</ul>' : '')
          + (attrs.length ? '<table class="pg-attrs"><tbody>' + attrs.map(function (a) { return '<tr><td>' + esc(lit(a, 'label') || lit(a, 'hasAttributeKey')) + '</td><td>' + esc(lit(a, 'hasAttributeValue')) + '</td></tr>'; }).join('') + '</tbody></table>' : '')
          + (src.ttl.length ? '<pre class="ttl">' + esc(src.ttl.join('\n')) + '</pre>' : '');
      }
      g.addEventListener('click', pick);
      g.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(); } });
    });
    var counts = {}; Object.keys(N).forEach(function (k) { counts[N[k].kind] = (counts[N[k].kind] || 0) + 1; });
    if (opts.onSummary) opts.onSummary(counts, G.edges.length);
  }

  window.PGRAPH = { parse: parse, build: build, draw: draw };
})();
