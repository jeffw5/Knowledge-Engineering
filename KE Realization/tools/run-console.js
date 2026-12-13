'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
let following = VT.params.get('run');
let attached = [];          // [{file_path, content, language}]
let selectedComps = new Set(VT.params.get('entry') ? [VT.params.get('entry')] : []);
let lastSig = null;

const STARTERS = [
  ['SKL inbound service', 'Build the SKL inbound service that ingests HR source records, maps them to the semantic knowledge layer ontology, and rejects records that fail SHACL validation. Include unit tests and a sample input.'],
  ['SHACL shapes', 'Write SHACL shapes for the attached ontology so every class has its required properties and datatypes checked. Include a valid and an invalid example for each shape.'],
  ['Alternate-label lookup', 'Implement an alternate-label lookup service over a SKOS vocabulary: exact, case-insensitive and prefLabel/altLabel/hiddenLabel matches, returning the concept URI and the matched label type. Include tests.'],
];
$('#starters').append(h('span', { class: 'hint', text: 'Start from:' }),
  ...STARTERS.map(([label, text]) => h('button', { class: 'btn sm', type: 'button', text: label,
    onclick: () => { $('#req').value = text; $('#req').focus(); } })));

// ── context: registry entries ────────────────────────────
async function loadComponents() {
  const [entries, cat] = await Promise.all([VT.get('components'), VT.get('catalog')]);
  const built = entries.filter(e => e.current_version && e.status !== 'retired');
  const box = $('#compPick');
  if (!built.length) {
    box.replaceChildren(h('div', { class: 'hint', text: 'Nothing built yet. Approved runs saved to the Agent Registry appear here.' }));
    return;
  }
  box.replaceChildren(...Object.entries(cat.groups).flatMap(([g, label]) => {
    const list = built.filter(e => e.group === g);
    return list.length ? [h('div', { class: 'lbl pick-g', text: label.replace('Semantic Services · ', '') }), ...list.map(e => h('label', { class: 'check' },
      h('input', { type: 'checkbox', checked: selectedComps.has(e.id) || null,
        onchange: ev => { ev.target.checked ? selectedComps.add(e.id) : selectedComps.delete(e.id); } }),
      h('span', {}, h('b', { text: e.name }), ' ', h('span', { class: 'kind', text: cat.types[e.type] }), ' ',
        h('span', { class: 'faint', text: (n => `v${e.current_version} · ${n} file${n === 1 ? '' : 's'}`)(e.versions.find(v => v.version === e.current_version).files.length) }))))] : [];
  }));
}

// ── context: files ───────────────────────────────────────
const LANG = { py: 'python', ttl: 'turtle', owl: 'owl', rdf: 'rdf-xml', jsonld: 'json-ld', json: 'json', yaml: 'yaml',
  yml: 'yaml', md: 'markdown', sparql: 'sparql', rq: 'sparql', sql: 'sql', js: 'javascript', ts: 'typescript',
  csv: 'csv', txt: 'text', xml: 'xml', html: 'html' };
$('#fileIn').addEventListener('change', async e => {
  for (const f of e.target.files) {
    if (f.size > 2 * 1024 * 1024) { VT.toast(`${f.name} is over 2 MB`, true); continue; }
    const text = await f.text();
    if (text.includes('\u0000')) { VT.toast(`${f.name} is not a text file`, true); continue; }
    attached = attached.filter(a => a.file_path !== f.name);
    attached.push({ file_path: f.name, content: text, language: LANG[f.name.split('.').pop().toLowerCase()] || 'text' });
  }
  e.target.value = '';
  renderFiles();
});
function renderFiles() {
  $('#fileList').replaceChildren(...attached.map(a => h('li', {},
    h('code', { text: a.file_path }), h('span', { class: 'faint', text: ` ${VT.kb(new Blob([a.content]).size)} ` }),
    h('button', { class: 'lnk', type: 'button', text: 'remove', onclick: () => { attached = attached.filter(x => x !== a); renderFiles(); } }))));
}

// ── settings and readiness ───────────────────────────────
function renderStatus(st) {
  if (!st) return;
  const s = st.settings, env = st.environment;
  $('#settingsLine').replaceChildren(
    h('b', { text: s.model }), ` · up to ${s.max_steps} steps · ${s.max_retries} retries per rejected handoff · `,
    s.execute_tests ? h('b', { text: 'real test runs on' }) : 'real test runs off', ' · ',
    h('button', { class: 'lnk', type: 'button', text: 'change', onclick: VT.openSettings }));
  $('#envWarn').replaceChildren(env.ready ? '' : h('section', {}, h('div', { class: 'callout warn' },
    h('b', { text: 'Runs can’t start yet. ' }), env.problems.join(' '), ' ',
    h('button', { class: 'lnk', text: 'Open fabric settings', onclick: VT.openSettings }))));
  $('#startBtn').disabled = !env.ready;
}
window.addEventListener('message', e => {
  if (e.origin === location.origin && e.data && e.data.type === 'vt-status') renderStatus(e.data.status);
});

// ── start ────────────────────────────────────────────────
$('#runForm').addEventListener('submit', async e => {
  e.preventDefault();
  $('#formErr').textContent = '';
  const request = $('#req').value.trim();
  if (!request) { $('#formErr').textContent = 'Write a request first.'; return; }
  $('#startBtn').disabled = true;
  try {
    const r = await VT.post('runs', { request, files: attached, component_ids: [...selectedComps] });
    following = r.run_id;
    lastSig = null;
    history.replaceState(null, '', `?run=${encodeURIComponent(following)}`);
    VT.toast('Run started');
    VT.changed('runs');
    refresh();
  } catch (x) {
    $('#formErr').textContent = x.message;
  } finally {
    $('#startBtn').disabled = false;
  }
});

// ── live panel & recent list ─────────────────────────────
async function refresh() {
  const [ov, st] = await Promise.all([VT.get('overview'), VT.get('status')]);
  renderStatus(st);
  const runs = ov.runs;
  if (!following && runs.length && runs[0].status === 'running') following = runs[0].run_id;
  $('#recent').replaceChildren(...(runs.length ? runs.slice(0, 8).map(r => h('tr', {
    class: 'click' + (r.run_id === following ? ' sel' : ''), onclick: () => { following = r.run_id; lastSig = null; refresh(); },
  }, h('td', {}, VT.status(r.status)), h('td', {}, h('div', { class: 'clamp', text: r.request }), h('div', { class: 'sub', text: `${VT.ago(r.last_activity)} · ${r.steps} step${r.steps === 1 ? '' : 's'}` }))))
    : [h('tr', {}, h('td', { class: 'muted', text: 'No runs yet.' }))]));

  const s = runs.find(r => r.run_id === following);
  if (!s) {
    $('#live').replaceChildren(h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Live run' })),
      h('div', { class: 'empty' }, h('b', { text: 'Nothing running' }), 'Start a run and follow it here, handoff by handoff.'));
    return;
  }
  const sig = `${s.run_id}|${s.last_activity}|${s.status}`;
  if (sig === lastSig) return;
  lastSig = sig;
  const d = await VT.get(`runs/${encodeURIComponent(s.run_id)}`);
  const running = s.status === 'running';
  $('#live').replaceChildren(
    h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Live run' }), VT.status(s.status),
      s.current_agent ? h('span', { class: 'muted' }, 'with ', VT.agent(s.current_agent)) : null,
      h('span', { class: 'r' },
        running ? h('button', { class: 'btn sm danger', text: 'Stop', onclick: () => stop(s.run_id) }) : null,
        h('button', { class: 'btn sm', text: 'Details', onclick: () => VT.open(`ops-dashboard.html?run=${encodeURIComponent(s.run_id)}`) }))),
    h('div', { class: 'card-body' },
      h('div', { class: 'clamp', text: s.request }),
      h('div', { class: 'sub', text: `${s.steps} handoffs · ${s.revisions} revision cycles · ${s.rejections} rejected · ${s.artifact_count} artifacts` }),
      s.error && s.status !== 'approved' ? h('div', { class: 'callout bad', text: s.error }) : null,
      VT.seqbar(d.timeline, running),
      h('div', { class: 'tl-wrap' }, VT.timeline(d.timeline, true))));
}
async function stop(id) {
  try {
    await VT.post(`runs/${encodeURIComponent(id)}/stop`);
    VT.toast('Stopping after the current agent finishes');
  } catch (x) { VT.toast(x.message, true); }
}
$('#openDash').addEventListener('click', () => VT.open('ops-dashboard.html'));

loadComponents();
VT.poll(refresh, 1500);
window.addEventListener('message', e => { if (e.origin === location.origin && e.data && e.data.type === 'vt-refresh') loadComponents(); });
