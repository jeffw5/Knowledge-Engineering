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
    resetButton: function (onReset) {
      var b = document.getElementById('resetBtn'); if (!b) return;
      function guard() { var off = !window.REM.canReset(); b.disabled = off; b.title = off ? 'Connected to GraphDB: the REG is the store of record. Re-initialize it from REG Explorer.' : ''; }
      guard(); if (window.REG) window.REG.onStatus(guard);
      b.addEventListener('click', function () {
        if (!window.REM.canReset()) return;
        if (!b.dataset.armed) { b.dataset.armed = '1'; b.textContent = 'Click again to reset'; setTimeout(function () { delete b.dataset.armed; b.textContent = 'Reset sample model'; }, 3000); return; }
        delete b.dataset.armed; b.textContent = 'Reset sample model';
        var m = window.REM.reset(); window.REM.save(m); onReset(m); UI.toast('Sample model reset');
      });
    }
  };
  window.UI = UI;
})();
