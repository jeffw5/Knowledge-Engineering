/* Semantic Services Workbench shell — tabs of tools in iframes, after the KE Workbench shell. */
(function () {
  'use strict';
  // Opened by double-click (file://): the workbench needs its local server, as the KE Workbench needs proxy.py.
  if (location.protocol === 'file:') {
    document.getElementById('app').hidden = true;
    const box = document.getElementById('fileMode');
    box.hidden = false;
    const here = decodeURIComponent(location.pathname.replace(/\/index\.html$/, ''));
    box.querySelector('#cdLine').textContent = `cd "${here}"`;
    return;
  }
  const R = window.VT_REGISTRY, T = window.VT_TOOLS;
  const OVERVIEW = { id: 'overview', code: 'OV', file: 'tools/overview.html', title: 'Overview', pinned: true };
  T.overview = OVERVIEW;
  const $ = s => document.querySelector(s);
  const ls = {
    get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const base = new URL('.', location.href);
  const WRITE = { 'Content-Type': 'application/json', 'X-KE-VT': '1' };

  // ── Theme (shared key with the KE Workbench) ─────────
  function theme() { return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'; }
  function broadcast(msg) {
    (function walk(w) { try { w.postMessage(msg, location.origin); } catch (e) {} for (let i = 0; i < w.frames.length; i++) walk(w.frames[i]); })(window);
  }
  function setTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    ls.set('ke-theme', t);
    $('#themeLbl').textContent = t === 'dark' ? 'Dark' : 'Light';
    document.querySelectorAll('.stage iframe').forEach(f => { f.style.colorScheme = t; });
    broadcast({ type: 'ke-theme', theme: t });
  }
  $('#themeBtn').addEventListener('click', () => setTheme(theme() === 'dark' ? 'light' : 'dark'));
  $('#themeLbl').textContent = theme() === 'dark' ? 'Dark' : 'Light';

  // ── Navigation ───────────────────────────────────────
  function renderNav() {
    let h = `<div class="grp"><button class="item" data-open="overview"><span class="code">OV</span><span class="nm">Overview</span></button></div>`;
    R.groups.forEach((g, i) => {
      h += `<div class="grp"><div class="eyebrow">${String(i + 1).padStart(2, '0')} · ${esc(g.label)}</div>`;
      g.tools.filter(t => !t.hidden).forEach(t => {
        h += `<button class="item" data-open="${t.id}" title="${esc(t.title)}"><span class="code">${t.code}</span><span class="nm">${esc(t.title)}</span><span class="badge" data-badge="${t.id}" hidden></span></button>`;
      });
      h += `</div>`;
    });
    $('#nav').innerHTML = h;
    markNav();
  }
  function markNav() {
    const a = tabs.find(t => t.key === active);
    document.querySelectorAll('.nav .item').forEach(b => b.classList.toggle('on', !!a && b.dataset.open === a.toolId && !a.extra));
  }
  function setBadge(id, n, warn) {
    const b = document.querySelector(`[data-badge="${id}"]`);
    if (!b) return;
    b.hidden = !n;
    b.textContent = n || '';
    b.classList.toggle('warn', !!warn);
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-open]');
    if (!b || b.closest('.stage')) return;
    openTool(b.dataset.open);
    $('#app').classList.remove('drawer');
  });

  // ── Tabs ─────────────────────────────────────────────
  let tabs = [], active = null;
  const frames = {};

  function toolForPath(path) {
    const file = path.replace(/^\//, '').split(/[?#]/)[0];
    return Object.values(T).find(t => file.endsWith(t.file));
  }
  function labelFor(tool, url) {
    let title = tool ? tool.title : 'Tool';
    try {
      const u = new URL(url, base);
      const p = u.searchParams;
      const x = p.get('run') || p.get('entry') || p.get('agent') || p.get('doc') || p.get('release');
      if (x) title += ' · ' + x.replace(/^\d{8}-\d{6}-/, '');
    } catch (e) {}
    return title;
  }
  function persist() {
    ls.set('vt-tabs', JSON.stringify(tabs.map(t => ({ key: t.key, url: t.url, toolId: t.toolId, title: t.title, extra: t.extra }))));
    ls.set('vt-active', active || '');
    const a = tabs.find(t => t.key === active);
    if (a && !a.extra) history.replaceState(null, '', '#/' + a.toolId); else if (a) history.replaceState(null, '', '#');
  }
  function openTool(id) { const t = T[id]; if (t) openUrl(t.file, t, false); }
  function openUrl(url, tool, extra) {
    if (!tabs.find(t => t.key === url)) {
      tool = tool || toolForPath(new URL(url, base).pathname.replace(base.pathname, ''));
      const tab = { key: url, url, toolId: tool ? tool.id : 'unknown', title: labelFor(tool, url), extra: !!extra, code: tool ? tool.code : '··' };
      if (tool && tool.pinned) tabs.unshift(tab); else tabs.push(tab);
    }
    activate(url);
  }
  function ensureFrame(tab) {
    if (frames[tab.key]) return frames[tab.key];
    const f = document.createElement('iframe');
    f.title = tab.title;
    f.style.colorScheme = theme();
    f.setAttribute('allow', 'clipboard-write');
    $('#loading').classList.add('on');
    f.addEventListener('load', () => { if (tab.key === active) $('#loading').classList.remove('on'); });
    $('#stage').appendChild(f);
    frames[tab.key] = f;
    const abs = new URL(tab.url, base);
    fetch(abs.href, { method: 'HEAD' }).then(r => {
      f.src = r.ok ? abs.href : new URL('tools/missing.html?file=' + encodeURIComponent(abs.pathname.split('/').pop()), base).href;
    }).catch(() => { f.src = abs.href; });
    return f;
  }
  function activate(key) {
    const tab = tabs.find(t => t.key === key); if (!tab) return;
    active = key;
    const f = ensureFrame(tab);
    Object.entries(frames).forEach(([k, fr]) => fr.classList.toggle('on', k === key));
    try { if (f.contentDocument && f.contentDocument.readyState === 'complete' && f.src) $('#loading').classList.remove('on'); } catch (e) {}
    renderTabs(); markNav(); persist();
    document.title = (tab.toolId === 'overview' ? '' : tab.title + ' — ') + 'Semantic Services Workbench';
  }
  function closeTab(key) {
    const i = tabs.findIndex(t => t.key === key);
    if (i < 0 || tabs[i].toolId === 'overview') return;
    tabs.splice(i, 1);
    if (frames[key]) { frames[key].remove(); delete frames[key]; }
    if (active === key) activate((tabs[i] || tabs[i - 1] || tabs[0]).key); else { renderTabs(); persist(); }
  }
  function renderTabs() {
    $('#tabs').innerHTML = tabs.map(t => {
      const pinned = t.toolId === 'overview';
      return `<div class="tab ${t.key === active ? 'on' : ''} ${pinned ? 'pinned' : ''}" role="tab" aria-selected="${t.key === active}" data-key="${esc(t.key)}" title="${esc(t.title)}">
        <span class="tc">${esc(t.code || '')}</span><span class="tt">${esc(t.title)}</span>
        ${pinned ? '' : `<span class="x" data-close="${esc(t.key)}" title="Close tab" aria-label="Close tab">×</span>`}</div>`;
    }).join('');
    const on = $('#tabs .tab.on'); if (on) on.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  $('#tabs').addEventListener('click', e => {
    const x = e.target.closest('[data-close]'); if (x) { closeTab(x.dataset.close); return; }
    const t = e.target.closest('.tab'); if (t) activate(t.dataset.key);
  });
  $('#tabs').addEventListener('auxclick', e => { const t = e.target.closest('.tab'); if (t && e.button === 1) closeTab(t.dataset.key); });
  $('#specLnk').addEventListener('click', () => openUrl('tools/document-library.html?doc=agentic-fabric-specification', T['document-library'], true));
  $('#reloadBtn').addEventListener('click', () => {
    const f = frames[active]; if (!f) return;
    try { f.contentWindow.location.reload(); } catch (e) { f.src = f.src; }
  });
  $('#popoutBtn').addEventListener('click', () => {
    const tab = tabs.find(t => t.key === active); if (tab) window.open(new URL(tab.url, base).href, '_blank');
  });

  function tabForSource(src) {
    const k = Object.keys(frames).find(k => frames[k].contentWindow === src);
    return tabs.find(t => t.key === k);
  }
  window.addEventListener('message', e => {
    if (e.origin !== location.origin) return;
    const d = e.data; if (!d || typeof d !== 'object') return;
    if (d.type === 'ke-open') {
      if (d.tool && T[d.tool]) { openTool(d.tool); return; }
      if (!d.url) return;
      const u = new URL(d.url, location.href);
      if (u.origin !== location.origin) return;
      const rel = u.pathname.startsWith(base.pathname) ? u.pathname.slice(base.pathname.length) : u.pathname;
      openUrl(rel + u.search + u.hash, toolForPath(rel), !!u.search);
    } else if (d.type === 'ke-close') {
      const t = tabForSource(e.source); if (t) closeTab(t.key);
    } else if (d.type === 'vt-changed') {
      broadcast({ type: 'vt-refresh', what: d.what });   // a tool changed shared state; others refresh
      ping();
    } else if (d.type === 'vt-open-settings') {
      openPop(true);
    }
  });

  // ── Sidebar ──────────────────────────────────────────
  $('#sbToggle').addEventListener('click', () => {
    const app = $('#app');
    if (matchMedia('(max-width:860px)').matches) app.classList.toggle('drawer');
    else { app.classList.toggle('collapsed'); ls.set('vt-sb-collapsed', app.classList.contains('collapsed') ? '1' : '0'); }
  });
  $('#drawerScrim').addEventListener('click', () => $('#app').classList.remove('drawer'));
  if (ls.get('vt-sb-collapsed', '0') === '1') $('#app').classList.add('collapsed');

  // ── Fabric status & settings ─────────────────────────
  let status = null;
  async function ping() {
    try {
      const r = await fetch('api/status', { cache: 'no-store' });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      status = await r.json();
    } catch (e) { status = null; }
    const pill = $('#fabPill'), run = $('#runPill');
    const ready = !!(status && status.environment.ready);
    pill.classList.toggle('ok', ready); pill.classList.toggle('off', !ready);
    $('#fabLbl').textContent = !status ? 'Server offline' : status.demo ? 'Demo · scripted agents' : ready ? 'Fabric · ' + status.settings.model : 'Fabric needs setup';
    pill.title = !status ? 'The Semantic Services Workbench server is not reachable. Start it with start.command in the Knowledge-Engineering folder'
      : ready ? 'Ready to run — click for fabric settings' : status.environment.problems.join(' ');
    const n = status ? status.active_runs.length : 0;
    run.classList.toggle('busy', n > 0);
    $('#runLbl').textContent = n ? `${n} run${n > 1 ? 's' : ''} active` : 'No active runs';
    setBadge('ops-dashboard', n);
    $('#homeLbl').textContent = status ? 'Home ' + status.home : 'Server offline';
    if (status && status.release) { $('#relLbl').textContent = 'Release ' + status.release; R.version = status.release; }
    $('#homeLbl').title = status ? status.home : '';
    broadcast({ type: 'vt-status', status });
    if ($('#pop').classList.contains('on')) renderEnv();
    return status;
  }
  function renderEnv() {
    const env = status && status.environment;
    const line = (ok, text) => `<div class="${ok ? 'yes' : 'no'}"><span class="k">${ok ? '✓' : '!'}</span><span>${text}</span></div>`;
    $('#envList').innerHTML = !env ? line(false, 'Server not reachable') : env.demo ? line(true, 'Demo mode: runs use scripted agents, no API calls') :
      line(env.anthropic_sdk, env.anthropic_sdk ? '<code>anthropic</code> package installed' : 'Install the <code>anthropic</code> package: <code>pip install -e .</code>') +
      line(env.api_key_set, env.api_key_set ? '<code>ANTHROPIC_API_KEY</code> is set' : 'Set <code>ANTHROPIC_API_KEY</code> in the Terminal, then restart the server') +
      line(env.pytest, env.pytest ? '<code>pytest</code> available for real test runs' : '<code>pytest</code> missing (only needed for real test runs)');
  }
  function openPop(on) {
    $('#pop').classList.toggle('on', on); $('#popScrim').classList.toggle('on', on);
    if (!on) return;
    $('#popMsg').textContent = ''; $('#popMsg').className = 'msg';
    renderEnv();
    const s = (status && status.settings) || {};
    $('#modelIn').value = s.model || '';
    $('#routerIn').value = s.router_model || '';
    $('#stepsIn').value = s.max_steps || 40;
    $('#retriesIn').value = s.max_retries ?? 2;
    $('#tokensIn').value = s.max_tokens || 32000;
    $('#execIn').checked = !!s.execute_tests;
    $('#contractIn').checked = s.runtime_contract !== false;
  }
  $('#fabPill').addEventListener('click', () => openPop(!$('#pop').classList.contains('on')));
  $('#runPill').addEventListener('click', () => openTool('ops-dashboard'));
  $('#popScrim').addEventListener('click', () => openPop(false));
  $('#cancelBtn').addEventListener('click', () => openPop(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { openPop(false); $('#app').classList.remove('drawer'); } });
  $('#saveBtn').addEventListener('click', async () => {
    const body = {
      model: $('#modelIn').value.trim(), router_model: $('#routerIn').value.trim(),
      max_steps: +$('#stepsIn').value, max_retries: +$('#retriesIn').value, max_tokens: +$('#tokensIn').value,
      execute_tests: $('#execIn').checked, runtime_contract: $('#contractIn').checked,
    };
    try {
      const r = await fetch('api/settings', { method: 'PUT', headers: WRITE, body: JSON.stringify(body) });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || 'HTTP ' + r.status);
      $('#popMsg').textContent = 'Saved'; $('#popMsg').className = 'msg ok';
      await ping();
      setTimeout(() => openPop(false), 500);
    } catch (e) { $('#popMsg').textContent = e.message; $('#popMsg').className = 'msg bad'; }
  });

  // ── Boot ─────────────────────────────────────────────
  renderNav();
  let saved = [];
  try { saved = JSON.parse(ls.get('vt-tabs', '[]')) || []; } catch (e) {}
  tabs = [{ key: OVERVIEW.file, url: OVERVIEW.file, toolId: 'overview', title: 'Overview', code: 'OV' }];
  saved.forEach(s => {
    if (s && s.key && s.toolId !== 'overview' && !tabs.find(t => t.key === s.key)) {
      const tool = T[s.toolId]; tabs.push({ ...s, code: tool ? tool.code : '··' });
    }
  });
  const hashId = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
  if (hashId && T[hashId]) openTool(hashId);
  else activate(tabs.find(t => t.key === ls.get('vt-active', '')) ? ls.get('vt-active', '') : OVERVIEW.file);
  window.addEventListener('hashchange', () => {
    const id = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
    if (id && T[id]) openTool(id);
  });
  ping();
  setInterval(() => { if (!document.hidden) ping(); }, 4000);
})();
