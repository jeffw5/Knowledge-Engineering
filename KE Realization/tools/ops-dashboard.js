'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
const ui = { selected: VT.params.get('run'), tab: 'timeline', artifact: null, sig: null, cache: new Map(), ov: null };

$('#newRun').addEventListener('click', () => VT.open('run-console.html'));
$('#toRegistry').addEventListener('click', () => VT.open('agent-registry.html'));
$('#q').addEventListener('input', () => renderRuns());
$('#statusF').addEventListener('change', () => renderRuns());

async function refresh() {
  ui.ov = await VT.get('overview');
  renderBand(ui.ov);
  renderAgents(ui.ov);
  if (!ui.ov.runs.some(r => r.run_id === ui.selected)) ui.selected = ui.ov.runs.length ? ui.ov.runs[0].run_id : null;
  renderRuns();
  $('#foot').textContent = `Reading ${ui.ov.runs_dir}`;
  await renderDetail();
}

function cell(k, v, s, cls) {
  return h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v ?? '—' }), h('div', { class: 's', text: s }));
}
function renderBand(ov) {
  const t = ov.totals;
  const trouble = t.failed + t.stalled + t.stopped;
  $('#band').replaceChildren(
    cell('Runs', t.runs, 'all time'),
    cell('Running', t.running, 'right now', t.running ? 'acc' : ''),
    cell('Approved', t.approved, 'passed the Tester', 'ok'),
    cell('Failed · stalled · stopped', trouble, `${t.failed} · ${t.stalled} · ${t.stopped}`, trouble ? 'bad' : ''),
    cell('Revision cycles', t.revisions, 'Tester sent work back'),
    cell('Hub rejections', t.rejections, 'handoffs that broke the rules', t.rejections ? 'warn' : ''),
    cell('Steps to approve', t.avg_steps_to_approve, 'average handoffs'),
    cell('Registry entries', t.components, `${t.components_planned} planned · ${t.components_deployed} deployed`));
}

const ROLE = { ROUTER_AGENT: 'Hub · intake & dispatch', BUILDER_AGENT: 'Architecture & build', TESTER_AGENT: 'Adversarial verification', MAINTENANCE_AGENT: 'Prompt & config tuning' };
function renderAgents(ov) {
  $('#agents').replaceChildren(...VT.AGENTS.map(a => {
    const s = ov.agents[a.id];
    const working = s.active_runs.length;
    return h('button', { class: `agent-card card${working ? ' working' : ''}`, dataset: { agent: a.id },
      onclick: () => VT.open(`agent-registry.html?agent=${a.slug}`) },
      h('div', { class: 'ac-h' }, h('span', { class: 'code', text: a.code }), h('b', { text: a.name }),
        h('span', { class: 'ver', text: `prompt v${s.prompt_version}` })),
      h('div', { class: 'sub', text: ROLE[a.id] }),
      h('div', { class: 'ac-n' },
        h('div', {}, h('b', { text: s.handoffs }), h('span', { text: 'handoffs' })),
        h('div', {}, h('b', { class: s.rejections ? 'bad' : '', text: s.rejections }), h('span', { text: 'rejected' }))),
      h('div', { class: 'ac-f' }, working ? h('span', { class: 'busy', text: `working on ${working} run${working > 1 ? 's' : ''}` })
        : h('span', { class: 'faint', text: `last active ${VT.ago(s.last_active)}` })));
  }));
}

function renderRuns() {
  const ov = ui.ov; if (!ov) return;
  const q = $('#q').value.trim().toLowerCase(), sf = $('#statusF').value;
  const rows = ov.runs.filter(r => (!sf || r.status === sf) && (!q || r.request.toLowerCase().includes(q)));
  if (!ov.runs.length) {
    $('#runs').replaceChildren(h('tr', {}, h('td', { colspan: 5 }, h('div', { class: 'empty' },
      h('b', { text: 'No runs yet' }), 'Start one in the Run Console. It appears here as soon as the Router picks it up.'))));
    return;
  }
  $('#runs').replaceChildren(...rows.map(r => h('tr', { class: 'click' + (r.run_id === ui.selected ? ' sel' : ''), onclick: () => select(r.run_id) },
    h('td', {}, VT.status(r.status), h('div', { class: 'sub' }, r.current_agent ? ['with ', VT.agent(r.current_agent)] : VT.ago(r.last_activity))),
    h('td', {}, h('div', { class: 'clamp', text: r.request }),
      h('div', { class: 'sub' }, purposeLabel(r), r.component_id ? [' · ', h('span', { class: 'kind', text: r.component_id })] : null)),
    h('td', { class: 'n', text: r.steps }),
    h('td', { class: 'n' + (r.revisions ? ' flag' : ''), text: r.revisions }),
    h('td', { class: 'n' + (r.rejections ? ' flag' : ''), text: r.rejections }))));
}
const purposeLabel = r => `${r.purpose}${r.launched_from === 'cli' ? ' · from Terminal' : ''}`;

function select(id) {
  ui.selected = id; ui.artifact = null; ui.sig = null;
  history.replaceState(null, '', `?run=${encodeURIComponent(id)}`);
  renderRuns(); renderDetail();
}

async function renderDetail() {
  const box = $('#detail');
  const s = ui.ov && ui.ov.runs.find(r => r.run_id === ui.selected);
  if (!s) {
    box.replaceChildren(h('div', { class: 'empty' }, h('b', { text: 'Nothing selected' }), 'Pick a run to see its handoff timeline.'));
    ui.sig = null; return;
  }
  const sig = `${s.run_id}|${s.last_activity}|${s.status}|${ui.tab}|${ui.artifact}`;
  if (sig === ui.sig) return;
  const d = await VT.get(`runs/${encodeURIComponent(s.run_id)}`);
  ui.sig = sig;
  const running = s.status === 'running';

  const actions = h('div', { class: 'row' },
    running ? h('button', { class: 'btn sm danger', text: 'Stop', onclick: () => act(`runs/${enc(s.run_id)}/stop`, 'Stopping after the current agent finishes') }) : null,
    !running ? h('button', { class: 'btn sm', text: 'Run again', title: 'Same request and context files, current prompts and settings',
      onclick: () => act(`runs/${enc(s.run_id)}/rerun`, 'Run started', true) }) : null,
    s.status === 'approved' ? h('button', { class: 'btn sm pri', text: 'Save to registry…', onclick: () => registerFlow(s, d) }) : null,
    d.components.map(cid => h('button', { class: 'btn sm', text: `Open ${cid}`, onclick: () => VT.open(`agent-registry.html?entry=${enc(cid)}`) })));

  const head = h('div', { class: 'dh' },
    h('div', { class: 'row' }, VT.status(s.status), VT.state(s.lifecycle_state),
      s.current_agent ? h('span', { class: 'muted' }, 'waiting on ', VT.agent(s.current_agent)) : null,
      h('span', { class: 'faint mono', text: s.run_id })),
    h('div', { class: 'dreq', text: s.request }),
    s.error && s.status !== 'approved' ? h('div', { class: 'callout bad', text: s.error }) : null,
    h('div', { class: 'chips' },
      chip(`${s.steps} handoffs`), chip(`${s.revisions} revisions`), chip(`${s.escalations} escalations`),
      chip(`${s.rejections} rejected`), chip(`${s.artifact_count} artifacts`),
      s.test_runs.passed + s.test_runs.failed ? chip(`real tests ${s.test_runs.passed}/${s.test_runs.passed + s.test_runs.failed} passed`, 'live') : null,
      s.completed_nodes.length || s.pending_nodes ? chip(`sub-tasks ${s.completed_nodes.length}/${s.completed_nodes.length + s.pending_nodes}`) : null,
      s.model ? chip(s.model, 'std') : null),
    VT.seqbar(d.timeline, running),
    actions);

  const tabs = [['timeline', 'Timeline', d.timeline.length], ['artifacts', 'Artifacts', d.artifacts.length],
    ['criteria', 'Criteria & logs', d.acceptance_criteria.length], ['info', 'Run record', '']];
  const bar = h('div', { class: 'tabsx', role: 'tablist' }, tabs.map(([id, label, n]) =>
    h('button', { class: ui.tab === id ? 'on' : null, role: 'tab', onclick: () => { ui.tab = id; ui.sig = null; renderDetail(); } },
      label, n !== '' ? h('span', { class: 'cnt', text: n }) : null)));

  let body;
  if (ui.tab === 'timeline') body = VT.timeline(d.timeline, true);
  else if (ui.tab === 'artifacts') body = await artifacts(d, s);
  else if (ui.tab === 'criteria') body = criteria(d);
  else body = record(d);
  box.replaceChildren(head, bar, h('div', { class: 'card-body' }, body));
}
const enc = encodeURIComponent;
const chip = (t, cls) => h('span', { class: `chip ${cls || ''}`, text: t });

async function act(path, msg, follow) {
  try {
    const r = await VT.post(path);
    VT.toast(msg);
    VT.changed('runs');
    if (follow && r.run_id) select(r.run_id);
    refresh();
  } catch (x) { VT.toast(x.message, true); }
}

async function artifacts(d, s) {
  if (!d.artifacts.length) return h('div', { class: 'empty', text: 'No artifacts yet. The Builder adds them.' });
  if (!d.artifacts.some(a => a.file_path === ui.artifact)) ui.artifact = d.artifacts[0].file_path;
  const key = `${s.run_id}|${s.last_activity}|${ui.artifact}`;
  if (!ui.cache.has(key)) ui.cache.set(key, await VT.get(`runs/${enc(s.run_id)}/artifact?path=${enc(ui.artifact)}`));
  return h('div', { class: 'files' },
    h('ul', {}, d.artifacts.map(a => h('li', {}, h('button', { class: a.file_path === ui.artifact ? 'on' : null, title: a.file_path,
      onclick: () => { ui.artifact = a.file_path; ui.sig = null; renderDetail(); } }, h('span', { class: 'sz', text: VT.kb(a.bytes) }), a.file_path)))),
    h('pre', { class: 'pre', text: ui.cache.get(key).content }));
}
function criteria(d) {
  return h('div', {},
    h('h3', { text: 'Acceptance criteria' }),
    d.acceptance_criteria.length ? h('ol', { class: 'crit' }, d.acceptance_criteria.map(c => h('li', { text: c })))
      : h('p', { class: 'muted', text: 'None yet. The Builder states them with its first artifacts.' }),
    h('h3', { text: `Feedback log (${d.feedback_logs.length})` }),
    d.feedback_logs.length ? [...d.feedback_logs].reverse().map(VT.logEntry) : h('p', { class: 'muted', text: 'Empty.' }));
}
function record(d) {
  const m = d.meta || {}, s = d.summary;
  const pv = m.prompt_versions || {};
  return h('dl', { class: 'kv' },
    h('dt', { text: 'Run' }), h('dd', { class: 'mono', text: s.run_id }),
    h('dt', { text: 'Started' }), h('dd', { text: VT.clock(s.started) }),
    h('dt', { text: 'Launched from' }), h('dd', { text: m.launched_from === 'web' ? 'this interface' : 'Terminal (python -m ke_fabric)' }),
    h('dt', { text: 'Purpose' }), h('dd', { text: m.purpose || 'build' }),
    m.rerun_of ? [h('dt', { text: 'Re-run of' }), h('dd', {}, h('button', { class: 'lnk mono', text: m.rerun_of, onclick: () => select(m.rerun_of) }))] : null,
    m.component_id ? [h('dt', { text: 'Registry entry' }), h('dd', {}, h('button', { class: 'lnk', text: `${m.component_id}${m.component_version ? ' v' + m.component_version : ''}`, onclick: () => VT.open(`agent-registry.html?entry=${enc(m.component_id)}`) }))] : null,
    h('dt', { text: 'Prompt versions' }), h('dd', {}, Object.keys(pv).length ? VT.AGENTS.map(a => h('span', { class: 'pv' }, VT.agent(a.id), ` v${pv[a.id] ?? '?'}`)) : h('span', { class: 'muted', text: 'not recorded (run predates the registry)' })),
    h('dt', { text: 'Models' }), h('dd', { text: m.models ? [...new Set(Object.values(m.models))].join(', ') : (s.model || '—') }),
    h('dt', { text: 'Settings' }), h('dd', { text: m.settings ? `max ${m.settings.max_steps} steps · ${m.settings.max_retries} retries · real tests ${m.settings.execute_tests ? 'on' : 'off'} · runtime contract ${m.settings.runtime_contract ? 'on' : 'off'}` : '—' }),
    h('dt', { text: 'Context files' }), h('dd', { text: (m.context_files || []).join(', ') || 'none' }),
    h('dt', { text: 'Run folder' }), h('dd', { class: 'mono', text: `${ui.ov.runs_dir}/${s.run_id}` }));
}

// ── save an approved run to the registry ────────────────
async function registerFlow(s, d) {
  const [entries, cat] = await Promise.all([VT.get('components'), VT.get('catalog')]);
  const linked = (d.meta && d.meta.component_id) || d.components[0];
  const target = h('select', { name: 'target' },
    h('option', { value: '', text: 'A new registry entry' }),
    Object.entries(cat.groups).map(([g, label]) => h('optgroup', { label },
      entries.filter(e => e.group === g).map(e => h('option', { value: e.id, selected: e.id === linked || null,
        text: `${e.code} · ${e.name} — ${e.current_version ? 'new version v' + (Math.max(...e.versions.map(v => v.version)) + 1) : 'first build'}` })))));
  const fresh = h('div', { class: 'form' },
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Name' }), h('input', { name: 'name', maxlength: 120, placeholder: 'e.g. SKL Inbound Mapping Agent' })),
      h('div', { class: 'fld' }, h('label', { text: 'Type' }), h('select', { name: 'type' }, Object.entries(cat.types).map(([k, v]) => h('option', { value: k, text: v }))))),
    h('div', { class: 'fld' }, h('label', { text: 'Group' }), h('select', { name: 'group' }, Object.entries(cat.groups).map(([k, v]) => h('option', { value: k, text: v })))),
    h('div', { class: 'fld' }, h('label', { text: 'Purpose' }), h('textarea', { name: 'description', rows: 3, maxlength: 4000 })));
  const note = h('div', { class: 'fld' }, h('label', { text: 'Version note' }), h('input', { name: 'note', maxlength: 300, placeholder: 'What changed' }));
  const sync = () => { fresh.hidden = !!target.value; note.hidden = !target.value; fresh.querySelector('[name=name]').required = !target.value; };
  target.addEventListener('change', sync); sync();
  const res = await VT.modal('Save this run to the registry', [
    h('p', { class: 'muted', text: `Saves the ${d.artifacts.length} approved artifacts, the request, the acceptance criteria and the Virtual Team prompt versions used, as a version of the entry.` }),
    h('div', { class: 'fld' }, h('label', { text: 'Save to' }), target), fresh, note,
  ], 'Save', async form => {
    const f = Object.fromEntries(new FormData(form));
    if (f.target) return VT.post(`components/${enc(f.target)}/versions`, { run_id: s.run_id, note: f.note });
    return VT.post('components', { run_id: s.run_id, name: f.name, type: f.type, group: f.group, description: f.description });
  });
  if (res) {
    VT.toast(`Saved to ${res.name} v${res.current_version}`);
    VT.changed('registry');
    ui.sig = null; refresh();
  }
}

VT.poll(refresh, 3000);
