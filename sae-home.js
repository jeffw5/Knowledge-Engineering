/* SAE home button
   One button, on every page of the Knowledge-Engineering repository, that goes back to the SAE Dashboard
   (Semantic Ecosystem/SAE Dashboard.html). Include it with a relative path to this file, which sits at the
   repository root:   <script src="../../sae-home.js" defer></script>
   The dashboard's address is worked out from where this file was loaded, so the same tag works under the
   local server (start.command, http://localhost:3000), on GitHub Pages (ke.enablingvalue.com) and from disk.
   The button shows only in the top window: a page opened inside a workbench shell or the dashboard itself
   leaves it to the shell, so there is only ever one. Keyboard: Alt+Shift+H. */
(function () {
  'use strict';
  var me = document.currentScript;
  if (!me || !me.src) return;
  try { if (window.top !== window) return; } catch (e) { return; }
  var dash = new URL('Semantic%20Ecosystem/SAE%20Dashboard.html', new URL('./', me.src));
  var here = decodeURIComponent(location.pathname), target = decodeURIComponent(dash.pathname);
  if (here === target && location.host === dash.host) return; // already home

  function mount() {
    if (document.getElementById('sae-home')) return;
    var st = document.createElement('style');
    st.textContent = '#sae-home{position:fixed;right:16px;bottom:16px;z-index:2147483000;display:inline-flex;align-items:center;gap:7px;'
      + 'height:34px;padding:0 14px 0 11px;border-radius:17px;background:#0B1F3A;color:#fff;border:1px solid rgba(255,255,255,.18);'
      + 'box-shadow:0 2px 10px rgba(11,31,58,.28);font:700 12.5px/1 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;letter-spacing:.04em;'
      + 'text-decoration:none;opacity:.92;transition:opacity .15s,transform .15s}'
      + '#sae-home:hover,#sae-home:focus-visible{opacity:1;transform:translateY(-1px)}'
      + '#sae-home:focus-visible{outline:2px solid #6CB4E8;outline-offset:2px}'
      + '#sae-home svg{width:15px;height:15px;flex:none}'
      + '@media print{#sae-home{display:none}}';
    document.head.appendChild(st);
    var a = document.createElement('a');
    a.id = 'sae-home'; a.href = dash.href; a.target = '_top';
    a.title = 'SAE Dashboard: the Semantic Architecture Ecosystem home (Alt+Shift+H)';
    a.setAttribute('aria-label', 'SAE Dashboard (home)');
    a.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true" fill="currentColor"><rect x="1" y="1" width="6" height="6" rx="1.5"/>'
      + '<rect x="9" y="1" width="6" height="6" rx="1.5" opacity=".7"/><rect x="1" y="9" width="6" height="6" rx="1.5" opacity=".7"/>'
      + '<rect x="9" y="9" width="6" height="6" rx="1.5"/></svg>SAE';
    document.body.appendChild(a);
  }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);
  document.addEventListener('keydown', function (e) {
    if (e.altKey && e.shiftKey && !e.ctrlKey && !e.metaKey && (e.code === 'KeyH')) { e.preventDefault(); location.href = dash.href; }
  });
})();
