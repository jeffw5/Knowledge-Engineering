/* RE Workbench — small UI helpers shared by the tool pages. */
(function () {
  var UI = {
    $: function (s, r) { return (r || document).querySelector(s); },
    $$: function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); },
    esc: function (s) { return window.REM.esc(s); },
    toast: function (msg) {
      var t = document.getElementById('toast');
      if (!t) { t = document.createElement('div'); t.id = 'toast'; t.className = 'toast'; document.body.appendChild(t); }
      t.textContent = msg; t.classList.add('on'); clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('on'); }, 2200);
    },
    tabs: function (root) {
      UI.$$('.tabsx button', root).forEach(function (b) {
        b.addEventListener('click', function () {
          UI.$$('.tabsx button', root).forEach(function (x) { x.classList.toggle('on', x === b); });
          UI.$$('.pane', root).forEach(function (p) { p.classList.toggle('on', p.id === b.dataset.pane); });
        });
      });
    },
    sev: function (s) { return s === 'block' ? '<span class="chip bad">Blocks</span>' : s === 'advisory' ? '<span class="chip warn">Advisory</span>' : '<span class="chip">Flag</span>'; },
    status: function (s) { var c = s === 'Active' ? 'ok' : s === 'Validated' ? 'acc' : s === 'Withdrawn' || s === 'Deprecated' ? 'bad' : 'warn'; return '<span class="chip ' + c + '">' + UI.esc(s) + '</span>'; },
    term: function (m, iri) {
      if (!iri) return '<span class="faint">—</span>';
      var lbl = window.REM.concept(m, iri), dep = (m.skl.deprecated || {})[iri];
      var cls = !lbl ? 'bad' : dep ? 'warn' : 'ok';
      var tip = !lbl ? 'Does not resolve in ' + m.skl.snapshot : dep ? 'Deprecated; replaced by ' + dep : lbl;
      return '<span class="chip ' + cls + '" title="' + UI.esc(tip) + '">' + UI.esc(iri) + '</span>';
    },
    download: function (name, text, type) {
      var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: type || 'text/plain' }));
      a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    },
    copy: function (text) {
      try { navigator.clipboard.writeText(text).then(function () { UI.toast('Copied'); }, function () { UI.toast('Copy is blocked here: use Download'); }); }
      catch (e) { UI.toast('Copy is blocked here: use Download'); }
    },
    // Where the figures on this page come from. The workbench never loads sample data: connected to GraphDB it shows
    // the REG; otherwise it says why GraphDB cannot be reached and what to do, and shows only what is in this browser.
    resetButton: function (onReset) {
      var b = document.getElementById('resetBtn'); if (!b) return;
      var acts = b.parentElement, head = b.closest('.head') || acts;
      var pill = document.createElement('span'); pill.className = 'srcpill'; pill.setAttribute('aria-live', 'polite');
      acts.insertBefore(pill, b);
      var banner = document.createElement('div'); banner.className = 'srcbanner'; banner.hidden = true;
      head.parentNode.insertBefore(banner, head.nextSibling);
      function time(t) { try { return new Date(t).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } }
      function reload() { onReset(window.REM.load()); }
      function paint() { UI.paintSource(pill, b, banner); }
      UI._sourceViews = (UI._sourceViews || []).concat([paint]);
      b.addEventListener('click', function () {
        var k = UI.sourceState().k;
        if (k === 'live') { b.disabled = true; b.textContent = 'Reloading…'; window.REM.pull().then(function () { reload(); UI.toast('Reloaded from GraphDB'); }, function (e) { UI.toast(e.message); }).then(paint); return; }
        if (k === 'empty') { UI.initEmpty(b).then(reload); return; }
        if (k === 'norepo') { UI.createRepo(b).then(reload); return; }
        UI.connect(b).then(reload);
      });
      banner.addEventListener('click', function (e) {
        var a = e.target.closest('[data-srcact]'); if (!a) return; e.preventDefault();
        var act = a.dataset.srcact;
        if (act === 'explorer') UI.go('explorer');
        else if (act === 'init') UI.initEmpty(a).then(reload);
        else if (act === 'repo') UI.createRepo(a).then(reload);
        else if (act === 'connect') UI.connect(a).then(reload);
      });
      paint(); if (window.REG) window.REG.onStatus(paint);
    },
    sourceState: function () {
      var st = window.REG ? window.REG.status() : { mode: 'offline' };
      if (st.mode === 'graphdb' && !st.empty) return { k: 'live', st: st };
      if (st.mode === 'graphdb') return { k: 'empty', st: st };
      if (st.mode === 'connecting') return { k: 'connecting', st: st };
      if (st.mode === 'error' && st.reason === 'norepo') return { k: 'norepo', st: st };
      return { k: 'offline', st: st };
    },
    serverUrl: function () {
      var p = location.pathname, i = p.indexOf('/KE%20Requirements/'); if (i < 0) i = p.indexOf('/KE Requirements/');
      return 'http://localhost:3000' + (i >= 0 ? p.slice(i).replace(/tools\/[^/]*$/, '') : '/KE%20Requirements/RE%20Workbench/');
    },
    paintSource: function (pill, b, banner) {
      var s = UI.sourceState(), st = s.st, E = UI.esc;
      pill.className = 'srcpill ' + s.k; banner.className = 'srcbanner'; banner.hidden = true; b.disabled = false; b.className = 'btn';
      if (s.k === 'live') {
        pill.innerHTML = '<span class="dot"></span>GraphDB · ' + E(st.repo) + ' + ' + E(st.instRepo || 'instances-requirements') + (st.triples ? ' · ' + Number(st.triples).toLocaleString() + ' triples' : '') + (st.lastPull ? ' · pulled ' + new Date(st.lastPull).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '');
        try { var mm = window.REM && window.REM.load().meta; if (mm && mm.showcase === 'true') pill.innerHTML += ' · <b>showcase data</b>'; } catch (e) {}
        pill.title = st.msg || ''; b.textContent = 'Reload from GraphDB'; b.title = 'Pull the REG from GraphDB again and redraw this page';
        if (st.legacyLevel) { banner.hidden = false; banner.className = 'srcbanner warn';
          banner.innerHTML = '<b>' + Number(st.legacyLevel).toLocaleString() + ' level records are still in the ' + E(st.repo) + ' repository</b>, where RE Workbench 2.0 to 2.6 wrote them. They move to their record graphs in ' + E(st.instRepo || 'instances-requirements') + ' the next time this page saves, or now from the Graph Catalog (06 Govern &amp; operate). Their IRIs do not change.'; }
        return;
      }
      if (s.k === 'connecting') { pill.innerHTML = '<span class="dot"></span>Connecting to GraphDB…'; b.textContent = 'Reload from GraphDB'; b.disabled = true; return; }
      banner.hidden = false; banner.className = 'srcbanner warn';
      if (s.k === 'empty') {
        pill.innerHTML = '<span class="dot"></span>GraphDB · ' + E(st.repo) + ' · REG empty';
        b.textContent = 'Initialize empty REG'; b.className = 'btn pri'; b.title = 'Create the REG graphs and load the ontology in ' + st.repo + ', with no sample data';
        banner.innerHTML = '<b>GraphDB is connected, but the REG in ' + E(st.repo) + ' has not been initialized.</b> Click <b>Initialize empty REG</b> to create its graphs and load the ontology, with no sample data. Then pin Customer 360 (Customer Evidence Pin) and the Business Architecture (Strategy &amp; Policy).'
          + (st.legacy ? ' A REG under the old placeholder base was also found; it is left as it is.' : '');
        return;
      }
      if (s.k === 'norepo') {
        pill.innerHTML = '<span class="dot"></span>GraphDB · no ' + E(st.repo) + ' repository';
        b.textContent = 'Create the ' + st.repo + ' repositor' + (/ and /.test(st.repo) ? 'ies' : 'y'); b.className = 'btn pri';
        banner.innerHTML = '<b>GraphDB is running, but it has no ' + E(st.repo) + ' repository.</b> The REG uses two: reg (ontology and governance records) and instances-requirements (features, sub-features, specifications and pinned records, REA 2.1 §12.11). Repositories found: ' + E((st.repos || []).join(', ') || 'none') + '. Click <b>' + E(b.textContent) + '</b>, then <b>Initialize empty REG</b> if the REG is new. To use another repository, change it in <a href="#" data-srcact="explorer">REG Explorer</a> settings.';
        return;
      }
      pill.innerHTML = '<span class="dot"></span>Not connected to GraphDB'; pill.title = st.msg || '';
      b.textContent = 'Connect to GraphDB'; b.title = 'Look for GraphDB through the repository server and pull the REG';
      var url = UI.serverUrl(), why = st.reason === 'nographdb'
        ? 'The repository server is running, but GraphDB is not answering at its address (GRAPHDB_URL, by default http://127.0.0.1:7200). Start GraphDB, then click <b>Connect to GraphDB</b>.'
        : (st.reason === 'file' ? 'This page was opened from disk.' : 'This page was not opened through the repository server (it is at ' + E(location.host || 'a file') + ').')
          + ' Double-click <code>start.command</code> in the Knowledge-Engineering folder with GraphDB running, then open the workbench at <a href="' + url + '" target="_top">' + E(url) + '</a>.';
      banner.innerHTML = '<b>Not connected to GraphDB, so nothing is loaded.</b> ' + why + ' No sample data is used: until you connect, the page shows only what has been entered in this browser.';
    },
    connect: function (btn) {
      if (window.REG && window.REG.setOffline) window.REG.setOffline(false);
      var t = btn.textContent; btn.disabled = true; btn.textContent = 'Connecting…';
      return (window.REG ? window.REG.probe() : Promise.resolve(false))
        .then(function (ok) { return ok ? window.REM.pull().then(function () { UI.toast('Connected: showing the REG from GraphDB'); }) : UI.toast(window.REG.status().msg || 'GraphDB is not reachable from this page'); })
        .catch(function (e) { UI.toast(e.message); }).then(function () { btn.disabled = false; btn.textContent = t; UI.repaintSources(); });
    },
    initEmpty: function (btn) {
      if (!btn.dataset.armed) { var t0 = btn.textContent; btn.dataset.armed = '1'; btn.textContent = window.REG.status().empty ? 'Click again: create the empty REG' : 'Click again: replaces the whole REG'; setTimeout(function () { if (btn.dataset.armed) { delete btn.dataset.armed; btn.textContent = t0; } }, 4000); return Promise.resolve(); }
      delete btn.dataset.armed; btn.disabled = true; btn.textContent = 'Initializing…';
      var u = new URL('../ontology/reg-ontology.ttl', document.querySelector('script[src*="re-ui.js"]').src).href;
      return fetch(u).then(function (r) { return r.text(); }).then(function (ttl) {
        var m = window.REM.blank(); window.REM.log(m, 'initialize-empty', 'REG', 'Initialized an empty REG in ' + window.REG.repo() + ' (no sample data).');
        return window.REG.initialize(m, ttl);
      }).then(function (r) { return window.REM.pull().then(function () { UI.toast('Empty REG initialized (' + r.ins + ' triples). Next: pin Customer 360 and the Business Architecture.'); }); })
        .catch(function (e) { UI.toast(e.message); }).then(function () { btn.disabled = false; UI.repaintSources(); });
    },
    createRepo: function (btn) {
      btn.disabled = true; var t = btn.textContent; btn.textContent = 'Creating…';
      return window.REG.createRepo().then(function (ok) { UI.toast(ok ? 'Repositories ' + window.REG.repo() + ' and ' + window.REG.instRepo() + ' are in GraphDB. Initialize the empty REG if it is new.' : 'Created, but GraphDB does not list both repositories yet'); return ok ? window.REM.pull() : null; })
        .catch(function (e) { UI.toast(e.message); }).then(function () { btn.disabled = false; btn.textContent = t; UI.repaintSources(); });
    },
    repaintSources: function () { (UI._sourceViews || []).forEach(function (f) { try { f(); } catch (e) {} }); },
    go: function (tool) {
      if (window.top !== window) window.top.postMessage({ type: 'ke-open', tool: tool }, '*');
      else if (window.KE_TOOLS && window.KE_TOOLS[tool]) location.href = '../' + window.KE_TOOLS[tool].file;
    }
  };
  window.UI = UI;
})();
