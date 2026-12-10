'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
const enc = encodeURIComponent;
const STAGES = ['ss-inbound', 'ss-processing', 'ss-outbound'];
const COMMON = 'ss-common';
const ui = {
  slug: VT.params.get('agent') || (VT.params.get('entry') ? null : 'router'),
  entry: VT.params.get('entry'),
  tab: VT.params.get('entry') ? 'spec' : 'prompt',
  editing: false, sig: null, viewVersion: null, file: null, version: null,
  cat: null, entries: [], team: [], sync: null, syncSig: null,
};
['q', 'statusF', 'phaseF'].forEach(id => $('#' + id).addEventListener('input', renderCatalog));
const phaseShort = p => { const m = /^Phase (\d)/.exec(p || ''); return m ? `P${m[1]}` : (p ? p.split(' ')[0] : ''); };

async function refresh() {
  const [team, entries, cat] = await Promise.all([VT.get('agents'), VT.get('components'), ui.cat ? ui.cat : VT.get('catalog')]);
  ui.team = team; ui.entries = entries; ui.cat = cat;
  try { ui.sync = await VT.get('sync'); } catch (x) { ui.sync = null; }
  renderBand(); renderTeam(); renderCatalog(); renderSync();
  if (ui.editing) return;   // never clobber an open editor
  if (ui.entry) {
    if (!entries.some(e => e.id === ui.entry)) { ui.entry = null; ui.slug = 'router'; ui.tab = 'prompt'; }
    else return renderEntryDetail();
  }
  const d = await VT.get(`agents/${enc(ui.slug)}`);
  const sig = JSON.stringify([d.agent, d.active_version, d.versions.length, d.model, d.pending_patches.length, d.stats, ui.tab, ui.viewVersion]);
  if (sig === ui.sig) return;
  ui.sig = sig;
  renderAgentDetail(d);
}

function selectAgent(slug) {
  if (ui.editing && !confirm('Discard your unsaved edits?')) return;
  Object.assign(ui, { slug, entry: null, tab: 'prompt', editing: false, sig: null, viewVersion: null });
  history.replaceState(null, '', `?agent=${slug}`);
  refresh().then(() => $('#detailSec').scrollIntoView({ behavior: 'smooth', block: 'start' }));
}
function selectEntry(id, tab) {
  if (ui.editing && !confirm('Discard your unsaved edits?')) return;
  Object.assign(ui, { slug: null, entry: id, tab: tab || 'spec', editing: false, sig: null, file: null, version: null });
  history.replaceState(null, '', `?entry=${enc(id)}`);
  refresh().then(() => $('#detailSec').scrollIntoView({ behavior: 'smooth', block: 'start' }));
}

// ── summary band ─────────────────────────────────────────
function renderBand() {
  const by = st => ui.entries.filter(e => e.status === st).length;
  const patches = ui.team.reduce((n, a) => n + a.pending_patches, 0);
  const cell = (k, v, s, cls) => h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v }), h('div', { class: 's', text: s }));
  $('#band').replaceChildren(
    cell('Virtual Team', ui.team.length, patches ? `${patches} prompt patch${patches > 1 ? 'es' : ''} to review` : 'agents'),
    cell('Semantic Services', ui.entries.length, `${ui.entries.filter(e => e.type === 'agent').length} agents · ${ui.entries.filter(e => e.type === 'microservice').length} microservices · ${ui.entries.filter(e => e.type === 'foundation').length} foundations · ${ui.entries.filter(e => e.type === 'calculation').length} calcs`),
    cell('Planned', by('planned'), 'specified, not built yet', by('planned') ? 'acc' : ''),
    cell('Approved', by('approved'), 'built and verified', 'ok'),
    cell('Deployed', by('deployed'), 'in service', 'ok'),
    cell('Retired', by('retired'), 'kept for history'));
}

// ── Virtual Team ─────────────────────────────────────────
function renderTeam() {
  $('#team').replaceChildren(...ui.team.map(a => h('button', {
    class: `card agent-card${a.slug === ui.slug && !ui.entry ? ' on' : ''}`, dataset: { agent: a.agent }, onclick: () => selectAgent(a.slug),
  },
    h('div', { class: 'ac-h' }, h('span', { class: 'code', text: a.code }), h('b', { text: a.name }), h('span', { class: 'ver', text: `prompt v${a.active_version}` })),
    h('div', { class: 'sub', text: a.title }),
    h('div', { class: 'chips' },
      h('span', { class: 'chip', text: a.model || 'default model' }),
      a.pending_patches ? h('span', { class: 'chip warnc', text: `${a.pending_patches} patch${a.pending_patches > 1 ? 'es' : ''}` }) : null))));
}

// ── Semantic Services catalog ────────────────────────────
function filtered() {
  const q = $('#q').value.trim().toLowerCase(), sf = $('#statusF').value, pf = $('#phaseF').value;
  return ui.entries.filter(e => (!sf || e.status === sf) && (!pf || e.phase === pf) &&
    (!q || `${e.name} ${e.code} ${e.description} ${e.id}`.toLowerCase().includes(q)));
}
function entryRow(e) {
  return h('button', { class: `entry${e.id === ui.entry ? ' on' : ''}`, onclick: () => selectEntry(e.id), title: e.description || e.name },
    h('span', { class: `code t-${e.type}`, text: e.code }),
    h('span', { class: 'en' }, h('b', { text: e.name }), h('span', { class: 'sub', text: [phaseShort(e.phase), e.current_version ? `v${e.current_version}` : 'not built', e.depends_on.length ? `${e.depends_on.length} dep` : ''].filter(Boolean).join(' · ') })),
    impactCount(e.id) ? h('span', { class: 'sdot s-planned', title: 'Roadmap slips or SSOT changes touch this entry: open it and see Roadmap & SSOT', text: `⚑ ${impactCount(e.id)}` }) : null,
    h('span', { class: `sdot s-${e.status}`, title: e.status, text: e.status }));
}
const impactCount = id => (ui.sync && ui.sync.summary && ui.sync.summary.by_component[id]) || 0;
function section(group, type, list) {
  const items = list.filter(e => e.group === group && e.type === type);
  return h('div', { class: 'ssec' },
    h('div', { class: 'ssec-h' }, h('span', { class: 'lbl', text: { agent: 'Agents', microservice: 'Microservices', foundation: 'Platform foundations', calculation: 'Calculations' }[type] }),
      h('span', { class: 'faint', text: items.length }), h('span', { class: 'spacer' }),
      h('button', { class: 'lnk add', text: '+ Add', onclick: () => addEntry(group, type) })),
    items.length ? items.map(entryRow) : h('div', { class: 'none', text: 'None yet' }));
}
function renderCatalog() {
  if (!ui.cat) return;
  const list = filtered();
  $('#stages').replaceChildren(...STAGES.map(g => h('div', { class: 'card stage' },
    h('div', { class: 'stage-h' }, h('div', { class: 'eyebrow', text: `Stage ${STAGES.indexOf(g) + 1}` }), h('b', { text: ui.cat.groups[g].replace('Semantic Services · ', '') }),
      h('span', { class: 'sub', text: `${list.filter(e => e.group === g).length} entries` })),
    section(g, 'agent', list), section(g, 'microservice', list))));
  const hasFound = ui.entries.some(e => e.group === COMMON && e.type === 'foundation');
  $('#common').replaceChildren(h('div', { class: 'card stage common-band' },
    h('div', { class: 'stage-h' }, h('div', { class: 'eyebrow', text: 'shared by all three stages' }), h('b', { text: 'Common services' }),
      h('span', { class: 'sub', text: `${list.filter(e => e.group === COMMON && e.type !== 'calculation').length} entries` })),
    h('div', { class: 'common-grid' + (hasFound ? ' three' : '') }, hasFound ? section(COMMON, 'foundation', list) : null,
      section(COMMON, 'agent', list), section(COMMON, 'microservice', list))));
  renderCalcs(list);
  renderPlan(list.filter(e => e.type !== 'calculation'));
}

// ── SSOT calculations ────────────────────────────────────
const CALC_FAMILIES = [
  ['SSOT calculations', e => /^(DAT|ANA|SEM|AI|DEC)-\d/.test(e.name)],
  ['Pillar measures', e => /^G-[DASIX]\d/.test(e.name)],
  ['TOM measures', e => /^T-[VRPSL]\d/.test(e.name)],
  ['Chain-trust and other measures', () => true],
];
function renderCalcs(list) {
  const calcs = list.filter(e => e.type === 'calculation');
  const all = ui.entries.filter(e => e.type === 'calculation');
  if (!all.length) {
    $('#calcs').replaceChildren(h('div', { class: 'empty' }, h('b', { text: 'No calculations yet' }),
      'Approve calculations in Design Intake, or add one here.'));
    return;
  }
  const left = new Set(calcs.map(e => e.id));
  const fams = CALC_FAMILIES.map(([label, test]) => {
    const items = calcs.filter(e => left.has(e.id) && test(e));
    items.forEach(e => left.delete(e.id));
    return [label, items];
  }).filter(([, items]) => items.length);
  $('#calcs').replaceChildren(h('div', { class: 'calc-grid' }, fams.map(([label, items]) => h('div', { class: 'ssec' },
    h('div', { class: 'ssec-h' }, h('span', { class: 'lbl', text: label }), h('span', { class: 'faint', text: items.length })),
    items.map(entryRow)))));
}

// ── build plan by phase ──────────────────────────────────
// Dependency (topological) order, so reading a phase left to right is the order to build it in.
function buildOrder() {
  const byId = Object.fromEntries(ui.entries.map(e => [e.id, e]));
  const out = [], seen = new Set(), active = new Set();
  const visit = id => {
    if (seen.has(id) || active.has(id) || !byId[id]) return;
    active.add(id);
    [...byId[id].depends_on].sort().forEach(visit);
    active.delete(id); seen.add(id); out.push(id);
  };
  [...ui.entries].sort((a, b) => a.name.localeCompare(b.name)).forEach(e => visit(e.id));
  return Object.fromEntries(out.map((id, i) => [id, i]));
}
$('#addCalc').addEventListener('click', () => addEntry(COMMON, 'calculation'));
function renderPlan(list) {
  const rank = buildOrder();
  const phases = [...new Set(ui.entries.filter(e => e.type !== 'calculation').map(e => e.phase || 'Unphased'))].sort((a, b) => (a.startsWith('Phase') ? a : 'Z' + a).localeCompare(b.startsWith('Phase') ? b : 'Z' + b));
  const sel = $('#phaseF');
  if (sel.options.length - 1 !== phases.length) {
    const cur = sel.value;
    sel.replaceChildren(h('option', { value: '', text: 'All phases' }), ...phases.map(p => h('option', { value: p === 'Unphased' ? '' : p, text: p })));
    sel.value = cur;
  }
  $('#plan').replaceChildren(...(phases.length ? phases.map(p => {
    const items = list.filter(e => (e.phase || 'Unphased') === p).sort((a, b) => rank[a.id] - rank[b.id]);
    if (!items.length) return null;
    const built = items.filter(e => e.current_version).length;
    return h('div', { class: 'phase' },
      h('div', { class: 'phase-h' }, h('b', { text: p }), h('span', { class: 'sub', text: `${items.length} entries · ${built} built` }),
        h('div', { class: 'pbar' }, (() => { const f = h('span'); f.style.width = `${Math.round(100 * built / items.length)}%`; return f; })())),
      h('div', { class: 'pchips' }, items.map((e, i) => h('button', { class: `pchip s-${e.status}${e.id === ui.entry ? ' on' : ''}`, title: `${i + 1}. ${e.name} · ${ui.cat.groups[e.group]} · ${e.status}${e.depends_on.length ? ' · needs ' + e.depends_on.join(', ') : ''}`, onclick: () => selectEntry(e.id) },
        h('span', { class: 'pn', text: i + 1 }), h('span', { class: `code t-${e.type}`, text: e.code }), e.name))));
  }).filter(Boolean) : [h('div', { class: 'empty', text: 'No entries yet.' })]));
}

// ── add / edit an entry ──────────────────────────────────
function specFields(e, group, type) {
  const groups = Object.entries(ui.cat.groups), entries = ui.entries.filter(x => !e || x.id !== e.id);
  const depSel = h('select', { name: 'depends_on', multiple: true, size: Math.min(8, Math.max(3, entries.length)) },
    entries.map(x => h('option', { value: x.id, selected: (e && e.depends_on.includes(x.id)) || null, text: `${x.code} · ${x.name} (${ui.cat.groups[x.group].replace('Semantic Services · ', '')})` })));
  const typeSel = h('select', { name: 'type' }, Object.entries(ui.cat.types).map(([k, v]) => h('option', { value: k, selected: k === (e ? e.type : type) || null, text: v })));
  const promptFld = h('div', { class: 'fld' }, h('label', { text: 'System prompt (agents)' }),
    h('textarea', { name: 'system_prompt', class: 'mono', rows: 6, value: e ? e.system_prompt : '', placeholder: 'You are the … Agent. …' }));
  const sync = () => { promptFld.hidden = typeSel.value !== 'agent'; };
  typeSel.addEventListener('change', sync); sync();
  return [
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Name' }), h('input', { name: 'name', required: true, maxlength: 120, value: e ? e.name : '' })),
      h('div', { class: 'fld' }, h('label', { text: 'Code' }), h('input', { name: 'code', maxlength: 4, value: e ? e.code : '', placeholder: 'auto' }))),
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Group' }), h('select', { name: 'group' }, groups.map(([k, v]) => h('option', { value: k, selected: k === (e ? e.group : group) || null, text: v })))),
      h('div', { class: 'fld' }, h('label', { text: 'Type' }), typeSel)),
    h('div', { class: 'fld' }, h('label', { text: 'Purpose' }), h('textarea', { name: 'description', rows: 3, value: e ? e.description : '' })),
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Inputs' }), h('textarea', { name: 'inputs', rows: 3, value: e ? e.inputs : '' })),
      h('div', { class: 'fld' }, h('label', { text: 'Outputs' }), h('textarea', { name: 'outputs', rows: 3, value: e ? e.outputs : '' }))),
    h('div', { class: 'fld' }, h('label', { text: 'Guardrails' }), h('textarea', { name: 'guardrails', rows: 3, value: e ? e.guardrails : '', placeholder: '- One rule per line; the Tester checks each one' })),
    promptFld,
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Build phase' }), h('input', { name: 'phase', list: 'phaseList', maxlength: 80, value: e ? e.phase || '' : '' }),
        h('datalist', { id: 'phaseList' }, [...new Set(ui.entries.map(x => x.phase).filter(Boolean))].map(p => h('option', { value: p })))),
      h('div', { class: 'fld' }, h('label', { text: 'Specified in' }), h('input', { name: 'source', maxlength: 300, value: e ? e.source || '' : '', placeholder: 'document and section' }))),
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: 'Depends on' }), depSel, h('div', { class: 'hint', text: 'Cmd/Ctrl-click to pick several. Their built files are given to the team as context.' })),
      h('div', { class: 'fld' }, h('label', { text: 'Owner' }), h('input', { name: 'owner', maxlength: 120, value: e ? e.owner : '' }))),
    h('div', { class: 'fld' }, h('label', { text: 'Built by roadmap deliverables' }),
      h('input', { name: 'deliverables', maxlength: 400, value: e ? (e.deliverables || []).join(', ') : '', placeholder: 'e.g. IN-P1.1, 08.1' }),
      h('div', { class: 'hint', text: 'Deliverable IDs from the Semantic Architecture Roadmap. A slip on any of them is flagged on this entry and on the SSOT items it applies or enforces.' })),
    e ? h('div', { class: 'fld' }, h('label', { text: 'Justified by requirement' }),
      h('input', { name: 'change_requirement', list: 'reqList', maxlength: 40, placeholder: 'e.g. REQ-REG-05' }),
      h('datalist', { id: 'reqList' }, (e.requirements || []).map(r => h('option', { value: r.id, text: r.title }))),
      h('div', { class: 'hint', text: 'The approved requirement (Design Intake) this edit carries out. It is recorded with the spec revision; an edit without one is logged as having none.' })) : null,
  ];
}
function formBody(form) {
  const fd = new FormData(form);
  const out = Object.fromEntries(fd);
  out.depends_on = fd.getAll('depends_on');
  return out;
}
async function addEntry(group, type) {
  const res = await VT.modal(`New ${({ agent: 'agent', microservice: 'microservice', calculation: 'calculation', foundation: 'platform foundation' })[type] || type}`, specFields(null, group, type), 'Add to registry',
    form => VT.post('components', formBody(form)));
  if (res) { VT.toast(`${res.name} added as planned`); VT.changed('registry'); selectEntry(res.id); }
}
async function editEntry(e) {
  const res = await VT.modal(`Edit ${e.name}`, specFields(e), 'Save', form => VT.put(`components/${enc(e.id)}`, formBody(form)));
  if (res) { VT.toast('Saved'); VT.changed('registry'); ui.sig = null; refresh(); }
}

// ── entry detail ─────────────────────────────────────────
async function renderEntryDetail() {
  const e = await VT.get(`components/${enc(ui.entry)}`);
  const sig = JSON.stringify([e.updated_at, e.run_history.map(r => r.status), ui.tab, ui.file, ui.version, e.sync && e.sync.impact.length, ui.sync && ui.sync.last && ui.sync.last.at]);
  if (sig === ui.sig) return;
  ui.sig = sig;
  const ver = e.versions.find(x => x.version === (ui.version || e.current_version));
  const running = e.run_history.some(r => r.status === 'running');
  const head = h('div', { class: 'dh' },
    h('div', { class: 'row' }, h('span', { class: `code big t-${e.type}`, text: e.code }),
      h('div', {}, h('div', { class: 'eyebrow', text: `${e.group_label} · ${e.type_label}` }), h('h2', { class: 'ename', text: e.name })),
      h('span', { class: 'spacer' }),
      h('select', { class: 'in narrow', 'aria-label': 'Status', onchange: ev => update(e, { status: ev.target.value }, `Status set to ${ev.target.value}`) },
        ui.cat.statuses.map(s => h('option', { selected: s === e.status || null, text: s }))),
      h('button', { class: 'btn sm', text: 'Edit spec', onclick: () => editEntry(e) })),
    e.description ? h('p', { class: 'lede', text: e.description }) : h('p', { class: 'muted', text: 'No purpose written yet. Edit the spec before building.' }),
    h('div', { class: 'chips' },
      VT.status(e.status),
      h('span', { class: 'chip', text: e.current_version ? `current v${e.current_version} of ${e.versions.length}` : 'not built yet' }),
      h('span', { class: 'chip', text: `${e.run_history.length} runs` }),
      h('span', { class: 'chip', text: `spec r${e.spec_revision || 1}` }),
      e.phase ? h('span', { class: 'chip warnc', text: e.phase }) : null,
      e.owner ? h('span', { class: 'chip', text: `owner ${e.owner}` }) : null,
      (e.sync && e.sync.impact.length) ? h('button', { class: 'chip warnc', text: `⚑ ${e.sync.impact.length} impact flag${e.sync.impact.length > 1 ? 's' : ''}`, onclick: () => { ui.tab = 'portfolio'; ui.sig = null; refresh(); } }) : null,
      h('span', { class: 'chip faintc', text: e.id })),
    h('div', { class: 'row actions' },
      h('span', { class: 'lbl', text: 'Virtual Team' }),
      h('button', { class: `btn sm${e.current_version ? '' : ' pri'}`, text: e.current_version ? 'Rebuild from spec' : 'Build', onclick: () => runEntry(e, 'build') }),
      h('button', { class: 'btn sm', text: 'Re-test', disabled: !e.current_version || null, onclick: () => runEntry(e, 'retest') }),
      h('button', { class: `btn sm${e.current_version ? ' pri' : ''}`, text: 'Extend…', disabled: !e.current_version || null, onclick: () => runEntry(e, 'extend') }),
      running ? h('span', { class: 'status running', text: 'run in progress' }) : null));
  const tabs = [['spec', 'Specification', ''], ['files', 'Files', ver ? ver.files.length : 0], ['versions', 'Versions', e.versions.length],
    ['runs', 'Runs', e.run_history.length], ['deps', 'Dependencies', e.dependencies.length + e.dependents.length],
    ['spechist', 'Spec history', (e.spec_history || []).length],
    ['portfolio', 'Requirements & roadmap', (e.requirements || []).length + (e.sync ? e.sync.impact.length + e.sync.couplings.length : 0)]];
  const bar = h('div', { class: 'tabsx' }, tabs.map(([id, label, n]) => h('button', {
    class: ui.tab === id ? 'on' : null, onclick: () => { ui.tab = id; ui.sig = null; refresh(); },
  }, label, n !== '' ? h('span', { class: 'cnt', text: n }) : null)));
  let body;
  if (ui.tab === 'spec') body = specView(e, ver);
  else if (ui.tab === 'files') body = await filesView(e, ver);
  else if (ui.tab === 'versions') body = versionsView(e);
  else if (ui.tab === 'runs') body = runsView(e);
  else if (ui.tab === 'spechist') body = specHistoryView(e);
  else if (ui.tab === 'portfolio') body = portfolioView(e);
  else body = depsView(e);
  $('#detail').replaceChildren(head, bar, h('div', { class: 'card-body' }, body));
}
const block = (title, text, mono) => h('div', {}, h('h3', { text: title }),
  text ? h('div', { class: `pre wrapl${mono ? '' : ' prose'}`, text }) : h('p', { class: 'muted', text: 'Not specified.' }));
function specView(e, ver) {
  return h('div', { class: 'stack' },
    e.source ? h('p', { class: 'hint' }, 'Specified in ', h('b', { text: e.source })) : null,
    h('div', { class: 'form2' }, block('Inputs', e.inputs), block('Outputs', e.outputs)),
    block('Guardrails', e.guardrails),
    e.type === 'agent' ? block('System prompt', e.system_prompt, true) : null,
    (e.ssot || []).length ? h('div', {}, h('h3', { text: `SSOT items (${e.ssot.length})` }),
      h('p', { class: 'hint', text: 'Linked by Design Intake; included in the build request so the team implements and tests each one.' }),
      h('div', { class: 'tw' }, h('table', {}, h('tbody', {}, e.ssot.map(x => h('tr', {},
        h('td', { class: 'mono nowrap', text: x.id }), h('td', { class: 'nowrap', text: `${x.kind} · ${x.mode.toLowerCase()}` }),
        h('td', {}, h('b', { text: x.name }), x.logic ? h('div', { class: 'small muted', text: x.logic }) : null))))))) : null,
    ver ? h('div', {}, h('h3', { text: `Acceptance criteria proven in v${ver.version}` }),
      ver.acceptance_criteria.length ? h('ol', { class: 'crit' }, ver.acceptance_criteria.map(x => h('li', { text: x }))) : h('p', { class: 'muted', text: 'None recorded.' }))
      : h('div', { class: 'callout' }, 'Not built yet. ', h('b', { text: 'Build' }), ' sends this specification to the Virtual Team; when the Tester approves, save the run to this entry from the Operations Dashboard.'));
}
async function filesView(e, ver) {
  if (!ver) return h('p', { class: 'muted', text: 'No approved build yet.' });
  if (!ver.files.some(f => f.file_path === ui.file)) ui.file = ver.files[0] && ver.files[0].file_path;
  const f = await VT.get(`components/${enc(e.id)}/files?version=${ver.version}&path=${enc(ui.file)}`);
  return h('div', { class: 'stack' },
    e.versions.length > 1 ? h('div', { class: 'row' }, h('span', { class: 'lbl', text: 'Version' }),
      h('select', { class: 'in narrow', onchange: ev => { ui.version = +ev.target.value; ui.sig = null; refresh(); } },
        [...e.versions].reverse().map(x => h('option', { value: x.version, selected: x.version === ver.version || null, text: `v${x.version}${x.version === e.current_version ? ' (current)' : ''}` })))) : null,
    h('div', { class: 'files' },
      h('ul', {}, ver.files.map(x => h('li', {}, h('button', { class: x.file_path === ui.file ? 'on' : null, title: x.file_path,
        onclick: () => { ui.file = x.file_path; ui.sig = null; refresh(); } }, h('span', { class: 'sz', text: VT.kb(x.bytes) }), x.file_path)))),
      h('pre', { class: 'pre', text: f.content })));
}
function versionsView(e) {
  if (!e.versions.length) return h('p', { class: 'muted', text: 'No versions yet.' });
  return h('div', { class: 'tw' }, h('table', {},
    h('thead', {}, h('tr', {}, ['Version', 'Created', 'From run', 'Spec', 'Files', 'Team prompts', 'Note', ''].map(t => h('th', { text: t })))),
    h('tbody', {}, [...e.versions].reverse().map(v => h('tr', {},
      h('td', {}, h('b', { text: `v${v.version}` }), v.version === e.current_version ? [' ', h('span', { class: 'status approved', text: 'current' })] : null),
      h('td', { class: 'nowrap', text: VT.clock(v.created_at) }),
      h('td', {}, h('button', { class: 'lnk mono', text: VT.shortRun(v.run_id), onclick: () => VT.open(`ops-dashboard.html?run=${enc(v.run_id)}`) })),
      h('td', { class: 'mono small', text: v.spec_revision ? `r${v.spec_revision}` : '—' }),
      h('td', { class: 'n', text: v.files.length }),
      h('td', { class: 'mono small', text: Object.keys(v.prompt_versions || {}).length ? VT.AGENTS.map(a => `${a.code} v${v.prompt_versions[a.id] ?? '?'}`).join(' ') : '—' }),
      h('td', { text: v.note || '—' }),
      h('td', { class: 'nowrap' },
        h('button', { class: 'btn sm', text: 'Files', onclick: () => { ui.version = v.version; ui.tab = 'files'; ui.sig = null; refresh(); } }), ' ',
        v.version === e.current_version ? null : h('button', { class: 'btn sm', text: 'Make current', onclick: () => update(e, { current_version: v.version }, `v${v.version} is now current`) })))))));
}
function runsView(e) {
  if (!e.run_history.length) return h('p', { class: 'muted', text: 'No runs yet.' });
  return h('div', { class: 'tw' }, h('table', {},
    h('thead', {}, h('tr', {}, ['Status', 'Purpose', 'Started', 'Steps', 'Rev.'].map((t, i) => h('th', { class: i > 2 ? 'n' : null, text: t })))),
    h('tbody', {}, e.run_history.map(r => h('tr', { class: 'click', onclick: () => VT.open(`ops-dashboard.html?run=${enc(r.run_id)}`) },
      h('td', {}, VT.status(r.status)), h('td', { text: r.purpose }), h('td', { class: 'nowrap', text: VT.clock(r.started) }),
      h('td', { class: 'n', text: r.steps }), h('td', { class: 'n' + (r.revisions ? ' flag' : ''), text: r.revisions }))))));
}
const SPEC_LABEL = { name: 'Name', code: 'Code', group: 'Group', type: 'Type', description: 'Purpose', owner: 'Owner', inputs: 'Inputs',
  outputs: 'Outputs', guardrails: 'Guardrails', system_prompt: 'System prompt', depends_on: 'Depends on' };
function specHistoryView(e) {
  const hist = e.spec_history || [];
  if (!hist.length) return h('p', { class: 'muted', text: `Spec revision ${e.spec_revision || 1} is the first. Each edit to the spec creates a new revision and keeps the previous one here.` });
  const show = v => Array.isArray(v) ? v.join(', ') : String(v ?? '');
  // Pair each revision with the one after it (the last pairs with the current spec).
  const revs = [...hist, { revision: e.spec_revision, spec: Object.fromEntries(Object.keys(SPEC_LABEL).map(k => [k, e[k]])), current: true }];
  return h('div', { class: 'stack' }, revs.slice(1).reverse().map((after, idx) => {
    const before = revs[revs.length - 2 - idx];
    const changed = Object.keys(SPEC_LABEL).filter(k => show(before.spec[k]) !== show(after.spec[k]));
    return h('div', { class: 'patch' },
      h('div', { class: 'row' }, h('b', { text: `r${before.revision} → r${after.revision}` }), after.current ? h('span', { class: 'status approved', text: 'current' }) : null,
        h('span', { class: 'faint', text: `replaced ${VT.clock(before.replaced_at)}` }),
        before.replaced_under ? h('span', { class: 'chip', text: `under ${before.replaced_under}` }) : h('span', { class: 'chip warnc', title: 'No approved requirement was named for this edit', text: 'no requirement named' })),
      changed.map(k => h('div', {}, h('div', { class: 'lbl', text: SPEC_LABEL[k] }),
        VT.diff([...show(before.spec[k]).split('\n').map(l => '-' + l), ...show(after.spec[k]).split('\n').map(l => '+' + l)]))));
  }));
}

// ── roadmap, SSOT and impact (GraphDB sync) ─────────────
const KIND_LABEL = { slip: 'Roadmap slip', 'ssot-change': 'SSOT change', 'design-input': 'Design input not released' };
function portfolioView(e) {
  const sy = e.sync || { impact: [], couplings: [], consumers: [] };
  const on = ui.sync && ui.sync.settings && ui.sync.settings.enabled;
  const dl = (e.deliverables || []);
  const byBind = b => sy.couplings.filter(c => c.binding === b || (b === 'run-time' && c.binding === 'both'));
  const itemTable = list => h('div', { class: 'tw' }, h('table', {}, h('tbody', {}, list.map(c => h('tr', {},
    h('td', { class: 'mono nowrap', text: c.id }), h('td', { class: 'nowrap', text: `${c.kind} · ${c.modes.join(', ').toLowerCase()}` }),
    h('td', {}, h('b', { text: c.name })), h('td', { class: 'nowrap' }, h('span', { class: `sdot s-${c.released ? 'approved' : 'planned'}`, text: c.released ? 'released' : c.status || 'not released' })))))));
  const reqs = e.requirements || [];
  return h('div', { class: 'stack' },
    h('div', {}, h('h3', { text: `Requirements that justify this entry (${reqs.length})` }),
      h('p', { class: 'hint', text: 'Stamped when a requirement is approved in Design Intake: the source of record for changes to this entry, with its document and the Semantic Architecture section it rests on.' }),
      reqs.length ? h('div', { class: 'tw' }, h('table', {}, h('tbody', {}, reqs.map(r => h('tr', {},
        h('td', { class: 'mono nowrap', text: r.id }), h('td', {}, h('b', { text: r.title }), r.anchor ? h('div', { class: 'small muted', text: `Anchored in ${r.anchor}` }) : null),
        h('td', { class: 'small', text: `${r.doc_title} v${r.doc_version}` }),
        h('td', { class: 'nowrap' }, h('a', { class: 'lnk', href: `design-intake.html?x=${enc(r.extraction)}`, target: '_top', text: 'Design Intake' }))))))) :
        h('p', { class: 'muted', text: 'No approved requirement names this entry yet.' })),
    on ? null : h('div', { class: 'callout' }, 'GraphDB sync is off, so nothing below is current. Switch it on in ', h('b', { text: '05 · Portfolio sync' }), ' further down this page.'),
    h('div', {}, h('h3', { text: 'Built by roadmap deliverables' }),
      dl.length ? h('div', { class: 'chips' }, dl.map(d => h('span', { class: 'chip', text: d }))) : h('p', { class: 'muted', text: 'No deliverable named yet. Edit the spec to add the roadmap deliverables that build this entry.' })),
    h('div', {}, h('h3', { text: `Impact flags (${sy.impact.length})` }),
      h('p', { class: 'hint', text: 'Flags only: nothing in the roadmap, the registry or the SSOT is changed. Each new flag is also recorded in the GraphDB change log.' }),
      sy.impact.length ? h('div', { class: 'tw' }, h('table', {}, h('tbody', {}, sy.impact.map(r => h('tr', {},
        h('td', { class: 'nowrap' }, h('span', { class: `sdot s-${r.kind === 'slip' ? 'planned' : 'retired'}`, text: KIND_LABEL[r.kind] || r.kind })),
        h('td', { class: 'nowrap small', text: r.target_kind }), h('td', { text: r.label })))))) : h('p', { class: 'muted', text: 'Nothing flagged.' })),
    h('div', {}, h('h3', { text: `Run-time SSOT items it applies or enforces (${byBind('run-time').length})` }),
      h('p', { class: 'hint', text: 'Evaluated while the entry runs, so a slip in its build delays their enforcement.' }),
      byBind('run-time').length ? itemTable(byBind('run-time')) : h('p', { class: 'muted', text: 'None linked.' })),
    h('div', {}, h('h3', { text: `Design-time SSOT items that guide its build (${byBind('design-time').length})` }),
      h('p', { class: 'hint', text: 'These must be released before the build that uses them; an unreleased one is flagged once the build is due.' }),
      byBind('design-time').length ? itemTable(byBind('design-time')) : h('p', { class: 'muted', text: 'None linked.' })),
    h('p', { class: 'hint', text: sy.consumers.length ? `Linked through the Rules Map consumer${sy.consumers.length > 1 ? 's' : ''} ${sy.consumers.join(', ')} (approved crosswalk).` : 'No approved Rules Map consumer is matched to this entry yet, so no SSOT item is linked. Review the crosswalk in 05 · Portfolio sync.' }));
}
async function renderSync() {
  const box = $('#sync'); if (!box) return;
  const sy = ui.sync;
  if (!sy) { box.replaceChildren(h('p', { class: 'muted', text: 'The server has no sync module.' })); return; }
  const sig = JSON.stringify([sy.settings, sy.last, sy.crosswalk, sy.domains, ui.syncOpen]);
  if (sig === ui.syncSig) return;
  ui.syncSig = sig;
  const s = sy.settings, L = sy.last || {};
  const cell = (k, v, sub, cls) => h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v }), h('div', { class: 's', text: sub }));
  const c = L.counts || {};
  const act = async (fn, msg) => { try { await fn(); VT.toast(msg); ui.syncSig = null; refresh(); } catch (x) { VT.toast(x.message, true); } };
  const head = h('div', { class: 'stack' },
    h('div', { class: 'band' },
      cell('Sync', s.enabled ? 'on' : 'off', `${s.url} · ${s.repository}`, s.enabled ? 'ok' : 'acc'),
      cell('Last run', L.at ? VT.ago(L.at) : 'never', L.ok === false ? `failed: ${L.error}` : L.ok ? `${L.duration_ms} ms` : '', L.ok === false ? 'acc' : ''),
      cell('Slipped deliverables', c.slipped_deliverables ?? '—', `of ${c.deliverables ?? '—'} on the roadmap`, c.slipped_deliverables ? 'acc' : ''),
      cell('Impact flags', c.impact_records ?? '—', 'components, SSOT items, packages, tracks, services', c.impact_records ? 'acc' : ''),
      cell('SSOT items', c.ssot_items ?? '—', `${c.ssot_consumers ?? '—'} Rules Map consumers`),
      cell('Crosswalk', `${sy.crosswalk.approved} approved`, `${sy.crosswalk.proposed} proposed · ${sy.crosswalk.rejected} rejected`, sy.crosswalk.proposed ? 'acc' : '')),
    h('div', { class: 'row' },
      h('button', { class: `btn sm${s.enabled ? '' : ' pri'}`, text: s.enabled ? 'Switch sync off' : 'Switch sync on', onclick: () => act(() => VT.put('sync/settings', { enabled: !s.enabled }), s.enabled ? 'Sync off' : 'Sync on') }),
      h('button', { class: 'btn sm', text: 'Sync now', onclick: () => act(() => VT.post('sync/run', { force: true }), 'Synced') }),
      h('button', { class: 'btn sm', text: 'GraphDB…', onclick: async () => {
        const r = await VT.modal('GraphDB connection', [
          h('div', { class: 'form2' }, h('div', { class: 'fld' }, h('label', { text: 'GraphDB URL' }), h('input', { name: 'url', value: s.url })),
            h('div', { class: 'fld' }, h('label', { text: 'Repository' }), h('input', { name: 'repository', value: s.repository }))),
          h('div', { class: 'form2' }, h('div', { class: 'fld' }, h('label', { text: 'Check every (seconds)' }), h('input', { name: 'interval', type: 'number', min: 10, value: s.interval })),
            h('div', { class: 'fld' }, h('label', { text: 'Flag unreleased design inputs this many weeks ahead' }), h('input', { name: 'readiness_weeks', type: 'number', min: 0, max: 26, value: s.readiness_weeks })))],
          'Save', form => VT.put('sync/settings', Object.fromEntries(new FormData(form))));
        if (r) { VT.toast('Saved'); ui.syncSig = null; refresh(); } } }),
      h('button', { class: 'btn sm', text: 'Write ontology 0.3.0', title: 'Adds the SSOT item, coupling and impact terms to the delivery roadmap ontology in GraphDB', onclick: () => act(() => VT.post('sync/ontology', {}), 'Ontology 0.3.0 written') }),
      h('span', { class: 'spacer' }),
      h('button', { class: 'lnk', text: ui.syncOpen ? 'Hide crosswalk' : 'Review crosswalk', onclick: () => { ui.syncOpen = !ui.syncOpen; ui.syncSig = null; renderSync(); } })),
    h('p', { class: 'hint', text: 'Writes the registry graph on every edit and checks the roadmap and the SSOT Rules Map in GraphDB on the interval above. Slips, SSOT changes and unreleased design-time inputs are flagged in the impact graph and the change log; no other system\'s dates are changed.' }));
  if (!ui.syncOpen) { box.replaceChildren(head); return; }
  const [cw, dm] = await Promise.all([VT.get('sync/consumers'), VT.get('sync/domains')]);
  const names = Object.fromEntries(ui.entries.map(x => [x.id, x.name]));
  const pick = (cur) => h('select', { name: 'components', multiple: true, size: 10 }, ui.entries.map(x => h('option', { value: x.id, selected: cur.includes(x.id) || null, text: `${x.code} · ${x.name}` })));
  const rows = Object.entries(cw.consumers).sort((a, b) => a[0].localeCompare(b[0], undefined, { numeric: true }));
  const cwTable = h('div', { class: 'tw' }, h('table', {}, h('thead', {}, h('tr', {}, ['Rules Map consumer', 'Registry components', 'Match', 'Status', ''].map(t => h('th', { text: t })))),
    h('tbody', {}, rows.map(([id, c]) => h('tr', {},
      h('td', {}, h('b', { class: 'mono', text: id }), ' ', c.name || '', c.note ? h('div', { class: 'small muted', text: c.note }) : null),
      h('td', { text: (c.components || []).map(x => names[x] || x).join(', ') || '—' }),
      h('td', { class: 'nowrap', text: c.match || 'close' }),
      h('td', { class: 'nowrap' }, h('span', { class: `sdot s-${c.status === 'approved' ? 'approved' : c.status === 'rejected' ? 'retired' : 'planned'}`, text: c.status })),
      h('td', { class: 'nowrap' },
        h('button', { class: 'lnk', text: 'Edit', onclick: async () => { const r = await VT.modal(`${id} ${c.name || ''}`, [h('div', { class: 'fld' }, h('label', { text: 'Registry components' }), pick(c.components || []), h('div', { class: 'hint', text: 'Cmd/Ctrl-click to pick several. Saving approves the match.' }))], 'Approve', form => VT.post(`sync/consumers/${enc(id)}/approve`, { components: new FormData(form).getAll('components') })); if (r) { ui.syncSig = null; refresh(); } } }),
        ' ', c.status !== 'approved' && (c.components || []).length ? h('button', { class: 'lnk', text: 'Approve', onclick: () => act(() => VT.post(`sync/consumers/${enc(id)}/approve`, {}), `${id} approved`) }) : null,
        ' ', c.status !== 'rejected' ? h('button', { class: 'lnk', text: 'Reject', onclick: () => act(() => VT.post(`sync/consumers/${enc(id)}/reject`, {}), `${id} rejected`) }) : null))))));
  const hol = Object.entries(dm.holons);
  const domTable = h('div', { class: 'tw' }, h('table', {}, h('thead', {}, h('tr', {}, ['SSOT holon', 'Enterprise service domains', 'Status', ''].map(t => h('th', { text: t })))),
    h('tbody', {}, hol.map(([k, v]) => h('tr', {},
      h('td', {}, h('b', { text: k }), v.note ? h('div', { class: 'small muted', text: v.note }) : null),
      h('td', { class: 'mono', text: (v.domains || []).join(', ') || '—' }),
      h('td', {}, h('span', { class: `sdot s-${v.status === 'approved' ? 'approved' : v.status === 'rejected' ? 'retired' : 'planned'}`, text: v.status })),
      h('td', { class: 'nowrap' },
        h('button', { class: 'lnk', text: 'Edit', onclick: async () => { const r = await VT.modal(k, [h('div', { class: 'fld' }, h('label', { text: 'Service domains (comma-separated)' }), h('input', { name: 'domains', value: (v.domains || []).join(', ') }), h('div', { class: 'hint', text: 'The domain part of a service graph IRI, e.g. domain-pricing. Saving approves the link.' }))], 'Approve', form => VT.post(`sync/domains/${enc(k)}/approve`, { domains: String(new FormData(form).get('domains')).split(',').map(x => x.trim()).filter(Boolean) })); if (r) { ui.syncSig = null; refresh(); } } }),
        ' ', v.status !== 'approved' && (v.domains || []).length ? h('button', { class: 'lnk', text: 'Approve', onclick: () => act(() => VT.post(`sync/domains/${enc(k)}/approve`, {}), 'Approved') }) : null,
        ' ', v.status !== 'rejected' ? h('button', { class: 'lnk', text: 'Reject', onclick: () => act(() => VT.post(`sync/domains/${enc(k)}/reject`, {}), 'Rejected') }) : null))))));
  box.replaceChildren(head,
    h('h3', { text: 'Rules Map consumers → registry components' }),
    h('p', { class: 'hint', text: 'The SSOT Rules Map names its own microservices (MS) and agents (AG). Only approved rows link SSOT rules, constraints and calcs to registry entries; proposals were drafted from names and purposes.' }),
    cwTable,
    h('h3', { text: 'SSOT holons → enterprise service domains' }),
    h('p', { class: 'hint', text: 'Carries impact on run-time SSOT items to the enterprise services in those domains. A holon key matches any item whose holon names it.' }),
    domTable);
}
function depsView(e) {
  const item = x => h('button', { class: 'entry', onclick: () => selectEntry(x.id) },
    h('span', { class: `code t-${x.type}`, text: x.code }),
    h('span', { class: 'en' }, h('b', { text: x.name }), h('span', { class: 'sub', text: `${ui.cat.groups[x.group]} · ${x.current_version ? 'v' + x.current_version : 'not built'}` })),
    h('span', { class: `sdot s-${x.status}`, text: x.status }));
  return h('div', { class: 'form2' },
    h('div', {}, h('h3', { text: 'Depends on' }), e.dependencies.length ? e.dependencies.map(item) : h('p', { class: 'muted', text: 'Nothing.' }),
      h('p', { class: 'hint', text: 'Built dependencies are handed to the team as context whenever this entry is built, re-tested or extended.' })),
    h('div', {}, h('h3', { text: 'Used by' }), e.dependents.length ? e.dependents.map(item) : h('p', { class: 'muted', text: 'Nothing depends on this yet.' })));
}
async function update(e, fields, msg) {
  try { await VT.put(`components/${enc(e.id)}`, fields); VT.toast(msg); VT.changed('registry'); ui.sig = null; refresh(); }
  catch (x) { VT.toast(x.message, true); }
}
const MODE_TEXT = {
  build: ['Build', 'The Virtual Team builds this entry from its specification. Built dependencies are supplied as context.', 'Anything to add for this build? (optional)'],
  retest: ['Re-test', 'The Tester checks the current version against its specification and acceptance criteria. Nothing is rebuilt unless a defect is found.', 'Anything extra to check? (optional)'],
  extend: ['Extend', 'The Builder changes the current version as you describe, keeping its specification and acceptance criteria passing.', 'What should change? (required)'],
};
async function runEntry(e, mode) {
  const [title, explain, label] = MODE_TEXT[mode];
  const res = await VT.modal(`${title}: ${e.name}`, [
    h('p', { class: 'muted', text: explain }),
    h('div', { class: 'fld' }, h('label', { text: label }), h('textarea', { name: 'instruction', rows: 4, required: mode === 'extend' || null })),
    h('p', { class: 'hint', text: 'When the Tester approves, save the run to this entry from the Operations Dashboard to create a new version.' }),
  ], `Start ${title.toLowerCase()}`, form => VT.post(`components/${enc(e.id)}/run`, { mode, instruction: new FormData(form).get('instruction') }));
  if (res) { VT.toast('Run started'); VT.changed('runs'); VT.open(`run-console.html?run=${enc(res.run_id)}`); ui.sig = null; refresh(); }
}

// ── Virtual Team agent detail ────────────────────────────
function renderAgentDetail(d) {
  const tabs = [['prompt', 'Prompt', ''], ['versions', 'Versions', d.versions.length], ['patches', 'Pending patches', d.pending_patches.length],
    ['activity', 'Activity', d.stats.handoffs + d.stats.rejections], ['config', 'Configuration', '']];
  const head = h('div', { class: 'dh', dataset: { agent: d.agent } },
    h('div', { class: 'row' }, h('span', { class: 'code big', text: d.code }),
      h('div', {}, h('div', { class: 'eyebrow', text: d.agent === 'ROUTER_AGENT' ? 'Hub agent' : 'Spoke agent' }),
        h('h2', { class: 'agname', text: d.name }), h('div', { class: 'muted', text: d.title }))),
    h('p', { class: 'lede', text: d.summary }),
    h('div', { class: 'chips' },
      h('span', { class: 'chip live', text: `active prompt v${d.active_version}` }),
      h('span', { class: 'chip', text: d.model ? `model ${d.model}` : 'default model' }),
      h('span', { class: 'chip', text: `${d.stats.handoffs} handoffs` }),
      h('span', { class: 'chip', text: `${d.stats.rejections} rejected` }),
      h('span', { class: 'chip', text: `last active ${VT.ago(d.stats.last_active)}` })));
  const bar = h('div', { class: 'tabsx' }, tabs.map(([id, label, n]) => h('button', {
    class: ui.tab === id ? 'on' : null, onclick: () => { ui.tab = id; ui.viewVersion = null; ui.sig = null; refresh(); },
  }, label, n !== '' ? h('span', { class: 'cnt', text: n }) : null)));
  const body = { prompt: promptTab, versions: versionsTab, patches: patchesTab, activity: activityTab, config: configTab }[ui.tab](d);
  $('#detail').replaceChildren(head, bar, h('div', { class: 'card-body' }, body));
}

function promptView(text, protectedLines) {
  const guard = new Set(protectedLines);
  const lines = text.split('\n');
  return h('pre', { class: 'pre wrapl' }, lines.map((ln, i) =>
    guard.has(ln.trim()) ? h('span', { class: 'g', text: ln }) : ln + (i < lines.length - 1 ? '\n' : '')));
}

function promptTab(d) {
  const wrap = h('div', { class: 'form', dataset: { agent: d.agent } });
  const view = () => {
    ui.editing = false;
    wrap.replaceChildren(
      h('div', { class: 'row' }, h('span', { class: 'muted' }, `Active version ${d.active_version} · `,
        h('span', { class: 'gkey', text: 'highlighted' }), ' lines are protected'),
      h('span', { class: 'spacer' }),
      h('button', { class: 'btn sm', text: 'Copy', onclick: () => navigator.clipboard.writeText(d.prompt).then(() => VT.toast('Copied')) }),
      h('button', { class: 'btn sm pri', text: 'Edit as new version', onclick: edit })),
      promptView(d.prompt, d.protected_lines),
      h('details', {}, h('summary', { text: 'Runtime contract (appended to every agent prompt at run time)' }),
        h('pre', { class: 'pre wrapl', text: d.runtime_contract })));
  };
  const edit = () => {
    ui.editing = true;
    const ta = h('textarea', { class: 'mono', rows: 22, spellcheck: 'false', value: d.prompt });
    const note = h('input', { maxlength: 300, placeholder: 'Why this change? (shown in the version history)' });
    const check = h('div', { class: 'guard' });
    const err = h('div', { class: 'err' });
    const save = h('button', { class: 'btn pri', text: 'Save & activate' });
    const validate = () => {
      const missing = d.protected_lines.filter(l => !ta.value.includes(l));
      check.replaceChildren(missing.length
        ? h('div', { class: 'callout bad' }, h('b', { text: `${missing.length} protected line${missing.length > 1 ? 's are' : ' is'} missing. ` }),
          'Put back, word for word:', h('ul', {}, missing.map(m => h('li', { class: 'mono', text: m }))))
        : h('div', { class: 'okmsg', text: `All ${d.protected_lines.length} protected lines present.` }));
      save.disabled = !!missing.length || ta.value.trim() === d.prompt.trim();
    };
    ta.addEventListener('input', validate);
    save.addEventListener('click', async () => {
      save.disabled = true; err.textContent = '';
      try {
        const r = await VT.post(`agents/${enc(d.slug)}/versions`, { prompt: ta.value, note: note.value });
        ui.editing = false; ui.sig = null;
        VT.toast(`${d.name} prompt v${r.version} is now active`);
        VT.changed('agents');
        refresh();
      } catch (x) { err.textContent = x.message; save.disabled = false; }
    });
    wrap.replaceChildren(
      h('div', { class: 'callout' }, 'Saving creates version ', h('b', { text: String(Math.max(...d.versions.map(v => v.version)) + 1) }),
        ' and makes it active for new runs. Runs already in progress keep the prompt they started with.'),
      h('div', { class: 'fld' }, h('label', { text: `${d.name} system prompt` }), ta),
      check,
      h('div', { class: 'fld' }, h('label', { text: 'Version note' }), note),
      h('div', { class: 'row' }, err, h('span', { class: 'spacer' }),
        h('button', { class: 'btn', text: 'Cancel', onclick: () => { ui.sig = null; view(); } }), save));
    validate();
    ta.focus();
  };
  view();
  return wrap;
}

function versionsTab(d) {
  const wrap = h('div', { class: 'stack' });
  const table = h('div', { class: 'tw' }, h('table', {},
    h('thead', {}, h('tr', {}, ['Version', 'Source', 'Note', 'Created', 'Runs', ''].map((c, i) => h('th', { class: i === 4 ? 'n' : null, text: c })))),
    h('tbody', {}, d.versions.map(v => h('tr', { class: v.version === ui.viewVersion ? 'sel' : null },
      h('td', {}, h('b', { text: `v${v.version}` }), v.active ? [' ', h('span', { class: 'status approved', text: 'active' })] : null),
      h('td', { text: { spec: 'Specification', edit: 'Your edit', patch: 'Maintenance patch' }[v.source] || v.source }),
      h('td', {}, v.note || h('span', { class: 'faint', text: '—' }),
        v.run_id ? h('div', { class: 'sub' }, 'from run ', h('button', { class: 'lnk mono', text: VT.shortRun(v.run_id), onclick: () => VT.open(`ops-dashboard.html?run=${enc(v.run_id)}`) })) : null),
      h('td', { class: 'nowrap', text: VT.clock(v.created_at) }),
      h('td', { class: 'n', text: v.runs }),
      h('td', { class: 'nowrap' },
        h('button', { class: 'btn sm', text: 'View', onclick: () => { ui.viewVersion = v.version; ui.sig = null; refresh(); } }), ' ',
        v.active ? null : h('button', { class: 'btn sm', text: 'Activate', onclick: () => activate(d, v.version) })))))));
  wrap.append(table);
  if (ui.viewVersion) {
    const target = ui.viewVersion;
    const slot = h('div', { class: 'stack' }, h('p', { class: 'muted', text: 'Loading…' }));
    wrap.append(slot);
    VT.get(`agents/${enc(d.slug)}/versions/${target}`).then(v => {
      const diffLines = lineDiff(d.prompt, v.prompt, `active v${d.active_version}`, `v${target}`);
      slot.replaceChildren(
        h('h3', { text: target === d.active_version ? `Version ${target} (active)` : `Version ${target} compared with the active version` }),
        target === d.active_version ? promptView(v.prompt, d.protected_lines) : (diffLines.length ? VT.diff(diffLines) : h('p', { class: 'muted', text: 'Identical text.' })));
    });
  }
  return wrap;
}
async function activate(d, version) {
  try {
    await VT.post(`agents/${enc(d.slug)}/activate`, { version });
    VT.toast(`${d.name} now uses prompt v${version} for new runs`);
    VT.changed('agents'); ui.sig = null; refresh();
  } catch (x) { VT.toast(x.message, true); }
}

// Minimal line diff (LCS) for comparing two prompt versions in the browser.
function lineDiff(a, b, la, lb) {
  const A = a.split('\n'), B = b.split('\n');
  const m = A.length, n = B.length;
  const dp = Array.from({ length: m + 1 }, () => new Uint16Array(n + 1));
  for (let i = m - 1; i >= 0; i--) for (let j = n - 1; j >= 0; j--)
    dp[i][j] = A[i] === B[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const ops = [];
  let i = 0, j = 0;
  while (i < m || j < n) {
    if (i < m && j < n && A[i] === B[j]) { ops.push(' ' + A[i]); i++; j++; }
    else if (j < n && (i === m || dp[i][j + 1] >= dp[i + 1][j])) { ops.push('+' + B[j]); j++; }
    else { ops.push('-' + A[i]); i++; }
  }
  const changed = ops.map(o => o[0] !== ' ');
  if (!changed.some(Boolean)) return [];
  const out = [`--- ${la}`, `+++ ${lb}`];
  let skipped = false;
  ops.forEach((o, k) => {
    const keep = changed.slice(Math.max(0, k - 2), k + 3).some(Boolean);
    if (keep) { if (skipped) out.push('@@ …'); skipped = false; out.push(o); } else skipped = true;
  });
  return out;
}

function patchesTab(d) {
  if (!d.pending_patches.length) {
    return h('div', { class: 'empty' }, h('b', { text: 'No pending patches' }),
      'When the Maintenance Agent fixes prompt drift and the Tester approves the fix, the proposed prompt appears here as a diff. Nothing is applied until you adopt it.');
  }
  return h('div', { class: 'stack' }, d.pending_patches.map(p => h('div', { class: 'patch' },
    h('div', { class: 'row' },
      h('span', {}, 'Proposed by ', VT.agent('MAINTENANCE_AGENT'), ', approved by ', VT.agent('TESTER_AGENT'), ' in run ',
        h('button', { class: 'lnk mono', text: VT.shortRun(p.run_id), onclick: () => VT.open(`ops-dashboard.html?run=${enc(p.run_id)}`) })),
      h('span', { class: 'spacer' }),
      h('button', { class: 'btn sm pri', text: 'Adopt as new version', onclick: () => adopt(d, p.run_id) })),
    VT.diff(p.diff))));
}
async function adopt(d, runId) {
  try {
    const r = await VT.post(`agents/${enc(d.slug)}/adopt`, { run_id: runId });
    VT.toast(`Adopted as ${d.name} prompt v${r.version}`);
    VT.changed('agents'); ui.sig = null; refresh();
  } catch (x) { VT.toast(x.message, true); }
}

function activityTab(d) {
  const total = Object.values(d.stats.by_state).reduce((x, y) => x + y, 0);
  return h('div', { class: 'stack', dataset: { agent: d.agent } },
    h('h3', { text: 'Handoffs by outcome' }),
    total ? h('div', { class: 'bars' }, Object.entries(d.stats.by_state).map(([s, n]) => {
      const fill = h('div', { class: 'fill' });
      fill.style.width = `${Math.max(3, Math.round(100 * n / total))}%`;
      return h('div', { class: 'bar' }, VT.state(s), h('div', { class: 'track' }, fill), h('span', { class: 'n', text: n }));
    })) : h('p', { class: 'muted', text: 'No handoffs yet.' }),
    h('h3', { text: 'Recent activity' }),
    d.recent.length ? h('div', { class: 'tw' }, h('table', {}, h('tbody', {}, d.recent.map(r => h('tr', {},
      h('td', {}, r.kind === 'rejection' ? h('span', { class: 'status failed', title: r.reason, text: 'rejected' })
        : [VT.state(r.lifecycle_state), ' → ', VT.agent(r.target_agent)]),
      h('td', {}, h('button', { class: 'lnk mono', text: VT.shortRun(r.run_id), onclick: () => VT.open(`ops-dashboard.html?run=${enc(r.run_id)}`) })),
      h('td', { class: 'n faint', text: VT.ago(r.at) }))))))
      : h('p', { class: 'muted', text: 'This agent has not run yet.' }));
}

function configTab(d) {
  const model = h('input', { class: 'in', value: d.model || '', placeholder: 'default from fabric settings', spellcheck: 'false' });
  const msg = h('span', { class: 'hint' });
  return h('div', { class: 'stack' },
    h('div', { class: 'fld' }, h('label', { text: 'Model for this agent' }),
      h('div', { class: 'row' }, model, h('button', { class: 'btn', text: 'Save', onclick: async () => {
        try { await VT.put(`agents/${enc(d.slug)}`, { model: model.value }); msg.textContent = 'Saved'; VT.changed('agents'); ui.sig = null; refresh(); }
        catch (x) { msg.textContent = x.message; }
      } })), msg,
      h('div', { class: 'hint', text: 'Leave empty to use the fabric default. A cheaper, faster model often suits the Router.' })),
    h('h3', { text: 'Position in the fabric' }),
    h('dl', { class: 'kv' },
      h('dt', { text: 'Receives' }), h('dd', {}, h('ul', { class: 'plain' }, d.receives.map(r => h('li', { text: r })))),
      h('dt', { text: 'May hand off' }), h('dd', {}, h('ul', { class: 'plain' }, d.emits.map(e => h('li', {}, VT.state(e.lifecycle_state), ' → ', VT.agent(e.target_agent))))),
      h('dt', { text: 'In Claude Code' }), h('dd', { text: d.claude_code_tools })),
    h('h3', { text: 'Protected lines' }),
    h('p', { class: 'muted', text: 'From the specification. Every version of this prompt must contain them word for word; this is what keeps the state machine and verification loop intact.' }),
    h('ul', { class: 'plain mono' }, d.protected_lines.map(l => h('li', { text: l }))));
}

VT.poll(refresh, 4000);
