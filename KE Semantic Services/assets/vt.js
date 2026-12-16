/* Semantic Services Workbench — helpers for tool pages. Run data is only ever inserted as text. */
'use strict';

const VT = (() => {
  const AGENTS = [
    { id: 'ROUTER_AGENT', slug: 'router', name: 'Router', code: 'RA' },
    { id: 'BUILDER_AGENT', slug: 'builder', name: 'Builder', code: 'BA' },
    { id: 'TESTER_AGENT', slug: 'tester', name: 'Tester', code: 'TA' },
    { id: 'MAINTENANCE_AGENT', slug: 'maintenance', name: 'Maintenance', code: 'MA' },
  ];
  const NAME = Object.fromEntries(AGENTS.map(a => [a.id, a.name]));
  NAME.FABRIC_RUNTIME = 'Runtime';
  NAME.USER = 'Request';
  const API = new URL('../api/', location.href);

  function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k === 'value') el.value = v;
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else if (k === 'dataset') Object.assign(el.dataset, v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat(Infinity)) {
      if (kid == null || kid === false) continue;
      el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
    }
    return el;
  }

  async function call(method, path, body) {
    const opts = { method, cache: 'no-store', headers: {} };
    if (method !== 'GET') {
      opts.headers = { 'Content-Type': 'application/json', 'X-KE-VT': '1' };
      opts.body = JSON.stringify(body || {});
    }
    const r = await fetch(new URL(path, API), opts);
    let data = null;
    try { data = await r.json(); } catch (e) {}
    if (!r.ok) throw new Error((data && data.error) || `HTTP ${r.status}`);
    return data;
  }
  const get = p => call('GET', p);
  const post = (p, b) => call('POST', p, b);
  const put = (p, b) => call('PUT', p, b);

  function ago(iso) {
    if (!iso) return 'never';
    const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
    if (s < 10) return 'just now';
    if (s < 60) return `${Math.round(s)}s ago`;
    if (s < 3600) return `${Math.round(s / 60)}m ago`;
    if (s < 86400) return `${Math.round(s / 3600)}h ago`;
    return `${Math.round(s / 86400)}d ago`;
  }
  function clock(iso) {
    if (!iso) return '';
    return new Date(iso).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', second: '2-digit' });
  }
  const kb = n => (n < 1024 ? `${n} B` : `${(n / 1024).toFixed(1)} KB`);
  const shortRun = id => String(id || '').replace(/^(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})-/, '$2/$3 $4:$5 · ');

  const agent = (id, extra) => h('span', { class: 'ag', dataset: { agent: id } }, NAME[id] || id, extra || '');
  const dot = id => h('span', { class: 'dot', dataset: { agent: id } });
  const state = s => h('span', { class: `state ${s || ''}`, text: s || '—' });
  const status = s => h('span', { class: `status ${s}`, text: s });

  function toast(msg, bad) {
    const t = h('div', { class: `toast${bad ? ' bad' : ''}`, role: 'status', text: msg });
    document.body.append(t);
    setTimeout(() => t.remove(), bad ? 6000 : 2600);
  }

  // Open another tool or a deep link. Inside the shell, ke-bridge.js turns this into a tab.
  function open(file) { window.open(new URL(file, location.href).href, '_blank'); }
  // Tell the shell (and so every other open tool) that shared state changed.
  function changed(what) {
    try { if (window.top !== window) window.top.postMessage({ type: 'vt-changed', what }, location.origin); } catch (e) {}
  }
  function openSettings() {
    try { if (window.top !== window) { window.top.postMessage({ type: 'vt-open-settings' }, location.origin); return; } } catch (e) {}
    toast('Open the Semantic Services Workbench shell to change fabric settings.');
  }

  // Poll while visible; refresh at once when another tool reports a change.
  function poll(fn, ms) {
    let timer = null, busy = false;
    const tick = async () => {
      if (busy) return;
      busy = true;
      try { await fn(); } catch (e) { console.error(e); } finally { busy = false; }
    };
    const schedule = () => { clearInterval(timer); if (!document.hidden) timer = setInterval(tick, ms); };
    document.addEventListener('visibilitychange', () => { if (!document.hidden) tick(); schedule(); });
    window.addEventListener('message', e => {
      if (e.origin === location.origin && e.data && e.data.type === 'vt-refresh') tick();
    });
    tick(); schedule();
    return tick;
  }

  // Simple modal: returns a promise resolved with the submit handler's result, or null on cancel.
  function modal(title, bodyNodes, okLabel, onSubmit) {
    return new Promise(resolve => {
      const err = h('div', { class: 'err' });
      const ok = h('button', { class: 'btn pri', type: 'submit', text: okLabel });
      const close = v => { scrim.remove(); document.removeEventListener('keydown', esc); resolve(v); };
      const esc = e => { if (e.key === 'Escape') close(null); };
      const form = h('form', { class: 'mb' }, bodyNodes, err,
        h('div', { class: 'row end' }, h('button', { class: 'btn', type: 'button', onclick: () => close(null), text: 'Cancel' }), ok));
      form.addEventListener('submit', async e => {
        e.preventDefault();
        ok.disabled = true; err.textContent = '';
        try { close(await onSubmit(form)); } catch (x) { err.textContent = x.message; ok.disabled = false; }
      });
      const scrim = h('div', { class: 'modal-scrim', onclick: e => { if (e.target === scrim) close(null); } },
        h('div', { class: 'modal', role: 'dialog', 'aria-label': title }, h('h3', { text: title }), form));
      document.body.append(scrim);
      document.addEventListener('keydown', esc);
      const first = form.querySelector('input,textarea,select'); if (first) first.focus();
    });
  }

  function timeline(events, newestFirst) {
    const list = newestFirst ? [...events].reverse() : events;
    return h('ol', { class: 'tl-list' }, list.map(e => {
      if (e.kind === 'rejection') {
        return h('li', { class: 'tl rej', dataset: { agent: e.agent } }, h('span', { class: 'node' }),
          h('div', { class: 'l1' }, agent(e.agent), h('span', { class: 'muted', text: 'handoff rejected by the hub' }),
            h('span', { class: 'when', text: clock(e.at) })),
          h('div', { class: 'reason', text: `Attempt ${e.attempt}: ${e.reason}` }));
      }
      const meta = [];
      if (e.intent_category) meta.push(e.intent_category);
      meta.push(`${e.artifact_count} artifact${e.artifact_count === 1 ? '' : 's'}`);
      if (e.criteria_count) meta.push(`${e.criteria_count} criteria`);
      if (e.current_node && e.current_node.node_id) meta.push(`sub-task ${e.current_node.node_id}`);
      return h('li', { class: 'tl', dataset: { agent: e.agent } }, h('span', { class: 'node' }),
        h('div', { class: 'l1' }, e.agent === 'USER' ? h('b', { text: 'Request received' }) : agent(e.agent),
          h('span', { class: 'arrow', text: '→' }), agent(e.target_agent), state(e.lifecycle_state),
          h('span', { class: 'when', text: clock(e.at) })),
        h('div', { class: 'meta', text: meta.join(' · ') }),
        (e.new_logs || []).map(logEntry));
    }));
  }
  function logEntry(l) {
    return h('div', { class: `log ${l.log_level}` },
      h('span', { class: 'lv', text: l.log_level }),
      h('span', { class: 'ag', dataset: { agent: l.reporter_agent }, text: NAME[l.reporter_agent] || l.reporter_agent }),
      ' ', l.message, l.stack_trace ? h('pre', { text: l.stack_trace }) : null);
  }
  function seqbar(events, running) {
    const hs = events.filter(e => e.kind === 'handoff' && e.agent !== 'USER');
    return h('div', { class: 'seqbar', 'aria-label': 'handoff sequence' },
      hs.map(e => h('span', { dataset: { agent: e.agent }, title: `${NAME[e.agent]} → ${e.lifecycle_state}` })),
      running ? h('span', { class: 'pend' }) : null);
  }
  function diff(lines) {
    return h('div', { class: 'diff' }, lines.map(l => h('div', {
      class: l.startsWith('@@') ? 'hunk' : (l.startsWith('+') && !l.startsWith('+++')) ? 'add'
        : (l.startsWith('-') && !l.startsWith('---')) ? 'del' : null,
      text: l || ' ',
    })));
  }

  // Small, safe Markdown renderer (DOM nodes only; never innerHTML).
  function inline(text) {
    const out = [];
    const re = /(`[^`]+`)|(\*\*[^*]+\*\*)|(\*[^*\s][^*]*\*)|(\[[^\]]+\]\([^)\s]+\))/g;
    let last = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > last) out.push(text.slice(last, m.index));
      const t = m[0];
      if (m[1]) out.push(h('code', { text: t.slice(1, -1) }));
      else if (m[2]) out.push(h('strong', {}, inline(t.slice(2, -2))));
      else if (m[3]) out.push(h('em', {}, inline(t.slice(1, -1))));
      else {
        const [, label, href] = t.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
        const safe = /^(https?:|mailto:|#|\.{0,2}\/|[\w-]+\.)/i.test(href) && !/^javascript:/i.test(href);
        out.push(safe ? h('a', { href, target: '_blank', rel: 'noopener' }, label) : label);
      }
      last = m.index + t.length;
    }
    if (last < text.length) out.push(text.slice(last));
    return out;
  }
  function md(src) {
    const root = h('div', { class: 'md' });
    const lines = String(src || '').replace(/\r\n/g, '\n').split('\n');
    let i = 0;
    const isTableRow = l => /^\s*\|.*\|\s*$/.test(l);
    const cells = l => l.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
    while (i < lines.length) {
      const l = lines[i];
      if (/^```/.test(l)) {
        const buf = []; i++;
        while (i < lines.length && !/^```/.test(lines[i])) buf.push(lines[i++]);
        i++; root.append(h('pre', { class: 'pre', text: buf.join('\n') })); continue;
      }
      const hd = l.match(/^(#{1,4})\s+(.*)$/);
      if (hd) { root.append(h('h' + Math.min(4, hd[1].length + 1), {}, inline(hd[2]))); i++; continue; }
      if (/^\s*(---|\*\*\*)\s*$/.test(l)) { root.append(h('hr')); i++; continue; }
      if (isTableRow(l) && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
        const head = cells(l); i += 2; const rows = [];
        while (i < lines.length && isTableRow(lines[i])) rows.push(cells(lines[i++]));
        root.append(h('div', { class: 'tw' }, h('table', {}, h('thead', {}, h('tr', {}, head.map(c => h('th', {}, inline(c))))),
          h('tbody', {}, rows.map(r => h('tr', {}, r.map(c => h('td', {}, inline(c)))))))));
        continue;
      }
      if (/^\s*[-*]\s+/.test(l) || /^\s*\d+\.\s+/.test(l)) {
        const ordered = /^\s*\d+\./.test(l);
        const list = h(ordered ? 'ol' : 'ul');
        while (i < lines.length && (ordered ? /^\s*\d+\.\s+/ : /^\s*[-*]\s+/).test(lines[i])) {
          list.append(h('li', {}, inline(lines[i].replace(/^\s*([-*]|\d+\.)\s+/, '')))); i++;
        }
        root.append(list); continue;
      }
      if (/^>\s?/.test(l)) {
        const buf = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ''));
        root.append(h('blockquote', {}, inline(buf.join(' ')))); continue;
      }
      if (!l.trim()) { i++; continue; }
      const buf = [];
      while (i < lines.length && lines[i].trim() && !/^(#{1,4}\s|```|\s*[-*]\s|\s*\d+\.\s|>|\s*\|)/.test(lines[i])) buf.push(lines[i++]);
      if (!buf.length) buf.push(lines[i++]);
      root.append(h('p', {}, inline(buf.join(' '))));
    }
    return root;
  }
  function fileToBase64(file) {
    return new Promise((resolve, reject) => {
      const r = new FileReader();
      r.onload = () => resolve(String(r.result).split(',')[1] || '');
      r.onerror = () => reject(new Error('could not read ' + file.name));
      r.readAsDataURL(file);
    });
  }
  const params = new URLSearchParams(location.search);

  return { AGENTS, NAME, h, get, post, put, ago, clock, kb, shortRun, agent, dot, state, status, toast, open,
    changed, openSettings, poll, modal, timeline, logEntry, seqbar, diff, params, md, fileToBase64 };
})();
