'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
const enc = encodeURIComponent;
const ui = { view: null, lib: null, env: null, xid: VT.params.get('x'), x: null, xsig: null, open: null,
  kind: '', status: 'pending', q: '', extractSig: null, pubSig: null };

const KIND_LABEL = { agent: 'Agent', microservice: 'Microservice', calculation: 'Calculation', rule: 'Rule', constraint: 'Constraint', requirement: 'Requirement' };
const KIND_CLASS = { agent: 't-agent', microservice: 't-microservice', calculation: 't-calculation', rule: 't-rule', constraint: 't-constraint', requirement: 't-foundation' };
const KIND_CODE = { agent: 'AG', microservice: 'MS', calculation: 'CA', rule: 'RU', constraint: 'CO', requirement: 'RQ' };
// Editable fields per kind: [field, label, 'text' | 'area' | 'list' | 'bool' | 'select:<list>']
const COMMON_F = [['name', 'Name', 'text'], ['ref', 'Document ID', 'text'], ['stage', 'Stage', 'select:stages'],
  ['description', 'Description', 'area'], ['source_ref', 'Where in the document', 'text'], ['phase', 'Build phase', 'text']];
const FIELDS = {
  agent: [['decides', 'Decides', 'area'], ['actions', 'Allowed actions', 'list'], ['escalate_to', 'Escalates to', 'text'],
    ['inputs', 'Inputs', 'area'], ['outputs', 'Outputs', 'area'], ['guardrails', 'Guardrails', 'area'],
    ['acceptance', 'Acceptance tests', 'area'], ['depends_on', 'Depends on', 'list'],
    ['ssot_refs', 'SSOT items it applies, enforces or reads', 'list'], ['computes', 'Calculations it computes', 'list']],
  microservice: [['inputs', 'Inputs', 'area'], ['outputs', 'Outputs', 'area'], ['guardrails', 'Guardrails', 'area'],
    ['acceptance', 'Acceptance tests', 'area'], ['depends_on', 'Depends on', 'list'],
    ['ssot_refs', 'SSOT items it applies, enforces or reads', 'list'], ['computes', 'Calculations it computes', 'list']],
  calculation: [['formula', 'Formula', 'area'], ['calc_inputs', 'Inputs', 'area'], ['unit', 'Unit', 'text'],
    ['target', 'Target', 'text'], ['window', 'Window / refresh', 'text'], ['grain', 'Grain', 'text'],
    ['exclusions', 'Exclusions and treatment', 'area'], ['domain', 'Domain', 'text'], ['calc_type', 'Type / template', 'text'],
    ['computed_by', 'Computed by', 'text'], ['enforced_at', 'Enforced at', 'text'], ['owner', 'Owner', 'text'],
    ['published', 'Published metric', 'bool'], ['downstream', 'Downstream consumers', 'text'], ['related', 'Related items', 'list']],
  rule: [['logic', 'Statement / logic', 'area'], ['rule_type', 'Rule type', 'select:rule_types'], ['domain', 'Domain', 'text'],
    ['sub', 'Sub-category', 'text'], ['trigger', 'Trigger / enforced at', 'text'], ['precedence', 'Precedence', 'area'],
    ['source_authority', 'Source authority', 'text'], ['jurisdiction', 'Jurisdiction', 'text'],
    ['lifecycle', 'Lifecycle', 'select:lifecycles'], ['functions', 'SSOT functions (GOD, CTL, DEC, EVT, KNW)', 'list'],
    ['owner', 'Owner', 'text'], ['related', 'Related items / tested by', 'list'], ['notes', 'Notes', 'area']],
  constraint: [['logic', 'Constraint (predicate)', 'area'], ['applies_to', 'Applies to', 'text'],
    ['enforcement_point', 'Enforcement point', 'text'], ['compiled_form', 'Compiled form', 'text'],
    ['on_violation', 'On violation', 'text'], ['domain', 'Domain', 'text'], ['lifecycle', 'Lifecycle', 'select:lifecycles'],
    ['functions', 'SSOT functions', 'list'], ['owner', 'Owner', 'text'], ['related', 'Source rules / tested by', 'list'],
    ['notes', 'Notes', 'area']],
  requirement: [['statement', 'Requirement', 'area'], ['rationale', 'Rationale', 'area'],
    ['anchor', 'Anchored in (Semantic Architecture)', 'text'], ['acceptance', 'Acceptance criteria', 'area'],
    ['affects', 'Registry entries it justifies', 'list'], ['origin', 'Origin (who asked, when, in what words)', 'area'],
    ['priority', 'Priority', 'text'], ['req_status', 'Status', 'text'], ['artifacts', 'Implemented in', 'list'],
    ['change_request', 'Architecture change request', 'text'], ['related', 'Related requirements', 'list']],
};
const DOC_CATS = ['Design', 'Requirements', 'Architecture', 'Specification', 'Roadmap & plans', 'Standards & governance', 'Reference'];

$('#uploadBtn').addEventListener('click', uploadAndExtract);

async function refresh(force) {
  const [view, lib, env] = await Promise.all([VT.get('intake'), VT.get('library'), VT.get('status')]);
  ui.view = view; ui.lib = lib; ui.env = env;
  if (!ui.xid && view.extractions.length) ui.xid = (view.extractions.find(x => x.counts && Object.values(x.counts).some(c => c.pending)) || view.extractions[0]).id;
  renderBand(); renderExtract(); renderList(); renderPublish(force);
  await renderDetail(force);
}

// ── band ─────────────────────────────────────────────────
function totals() {
  const t = { pending: 0, approved: 0, rejected: 0 };
  ui.view.extractions.forEach(x => Object.values(x.counts).forEach(c => { t.pending += c.pending; t.approved += c.approved; t.rejected += c.rejected; }));
  return t;
}
function renderBand() {
  const t = totals(), ov = ui.view.overlay, wb = ui.view.workbench;
  const cell = (k, v, s, cls) => h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v }), h('div', { class: 's', text: s }));
  const pub = wb.status && wb.status.published;
  $('#band').replaceChildren(
    cell('Documents read', new Set(ui.view.extractions.map(x => x.doc_id)).size, `${ui.view.extractions.length} extractions`),
    cell('Waiting for you', t.pending, 'proposals to review', t.pending ? 'acc' : ''),
    cell('Approved', t.approved, `${t.rejected} rejected`, 'ok'),
    cell('Pre-load', ov.rules + ov.econs + ov.ecalcs, `${ov.rules} rules · ${ov.econs} constraints · ${ov.ecalcs} calcs`),
    cell('Consumers & links', ov.consumers, `${ov.rows} links`),
    cell('Rules Map', wb.status ? (wb.status.loader_installed ? 'connected' : 'loader not installed') : wb.configured ? 'not found' : 'not set',
      pub ? `published ${VT.ago(pub.at)}` : 'nothing published yet', wb.status && wb.status.loader_installed ? 'ok' : ''));
}

// ── extract ──────────────────────────────────────────────
function renderExtract() {
  const docs = ui.lib.docs.filter(d => d.id !== 'release-notes');
  const running = ui.view.extractions.filter(x => x.status === 'running');
  const sig = JSON.stringify([docs.map(d => [d.id, d.current_version]), running.map(x => x.id), ui.env.environment.ready]);
  if (sig === ui.extractSig) return;
  ui.extractSig = sig;
  const done = new Set(ui.view.extractions.filter(x => x.status === 'done').map(x => `${x.doc_id}@${x.doc_version}`));
  const sel = h('select', { class: 'in grow', 'aria-label': 'Document' },
    DOC_CATS.filter(c => docs.some(d => d.category === c)).concat([...new Set(docs.map(d => d.category))].filter(c => !DOC_CATS.includes(c)))
      .map(c => h('optgroup', { label: c }, docs.filter(d => d.category === c).map(d => h('option', { value: d.id,
        text: `${d.title} · v${d.current_version}${done.has(`${d.id}@${d.current_version}`) ? ' · extracted' : ''}` })))));
  const pick = docs.find(d => !done.has(`${d.id}@${d.current_version}`) && DOC_CATS.slice(0, 2).includes(d.category));
  if (pick) sel.value = pick.id;
  const instr = h('input', { class: 'in grow', placeholder: 'Optional: what to focus on, e.g. “only the outbound microservices”', maxlength: 600 });
  const env = ui.env.environment;
  const go = h('button', { class: 'btn pri', text: 'Extract', onclick: async () => {
    go.disabled = true;
    try {
      const r = await VT.post('intake', { doc_id: sel.value, instructions: instr.value });
      VT.toast('Extraction started — Claude is reading the document'); ui.xid = r.extraction_id; ui.xsig = null; refresh(true);
    } catch (x) { VT.toast(x.message, true); go.disabled = false; }
  } });
  $('#extract').replaceChildren(...[
    h('div', { class: 'row' }, sel, go),
    h('div', { class: 'row' }, instr),
    env.ready || ui.env.demo ? h('p', { class: 'hint', text: `Uses ${ui.env.settings.model} with up to ${ui.env.settings.max_tokens} output tokens (Settings). PDFs and Markdown or text files can be read.` })
      : h('div', { class: 'callout warn' }, 'Extraction calls Claude and needs the server started with an API key. ', env.problems.join(' ')),
    running.length ? h('div', { class: 'chips' }, running.map(x => h('span', { class: 'status running', text: `reading ${x.doc_title}` }))) : null].filter(Boolean));
}

async function uploadAndExtract() {
  const res = await VT.modal('Upload a design document and extract', [
    h('div', { class: 'fld' }, h('label', { text: 'File' }), h('input', { type: 'file', name: 'file', required: true, accept: '.pdf,.md,.txt' }),
      h('div', { class: 'hint', text: 'PDF, Markdown or text, up to 25 MB. It is added to the Document Library under Design.' })),
    h('div', { class: 'fld' }, h('label', { text: 'Title' }), h('input', { name: 'title', required: true, maxlength: 160 })),
    h('div', { class: 'fld' }, h('label', { text: 'Summary' }), h('textarea', { name: 'summary', rows: 2, maxlength: 2000 })),
    h('div', { class: 'fld' }, h('label', { text: 'Focus (optional)' }), h('input', { name: 'instructions', maxlength: 600 })),
  ], 'Upload and extract', async form => {
    const f = form.querySelector('[name=file]').files[0];
    if (!f) throw new Error('choose a file');
    if (f.size > 25 * 1024 * 1024) throw new Error('documents are limited to 25 MB');
    const fd = Object.fromEntries(new FormData(form));
    let doc;
    try {
      doc = await VT.post('library', { title: fd.title, summary: fd.summary, category: 'Design', status: 'draft',
        filename: f.name, data_base64: await VT.fileToBase64(f), note: 'Uploaded for design intake' });
    } catch (x) {
      if (!/identical|already/i.test(x.message)) throw x;
      doc = ui.lib.docs.find(d => d.title === fd.title);
      if (!doc) throw x;
    }
    return VT.post('intake', { doc_id: doc.id, instructions: fd.instructions });
  });
  if (res) { VT.toast('Uploaded; Claude is reading it'); VT.changed('library'); ui.xid = res.extraction_id; ui.xsig = null; refresh(true); }
}

// ── list of extractions ──────────────────────────────────
function renderList() {
  const xs = ui.view.extractions;
  if (!xs.length) { $('#xlist').replaceChildren(h('div', { class: 'empty' }, h('b', { text: 'Nothing extracted yet' }), 'Extract a document above.')); return; }
  $('#xlist').replaceChildren(h('div', { class: 'ssec' }, h('div', { class: 'ssec-h' }, h('span', { class: 'lbl', text: 'Extractions' }), h('span', { class: 'faint', text: xs.length })),
    xs.map(x => {
      const pend = Object.values(x.counts).reduce((n, c) => n + c.pending, 0);
      const appr = Object.values(x.counts).reduce((n, c) => n + c.approved, 0);
      return h('button', { class: `entry${x.id === ui.xid ? ' on' : ''}`, onclick: () => { ui.xid = x.id; ui.open = null; ui.xsig = null; history.replaceState(null, '', `?x=${enc(x.id)}`); renderList(); renderDetail(true); } },
        h('span', { class: 'code doc', text: x.status === 'running' ? '…' : x.status === 'failed' ? '!' : x.total }),
        h('span', { class: 'en' }, h('b', { text: x.doc_title }),
          h('span', { class: 'sub', text: x.status === 'done' ? `v${x.doc_version} · ${pend} pending · ${appr} approved · ${VT.ago(x.created_at)}` : `v${x.doc_version} · ${x.status}` })),
        x.status === 'done' ? h('span', { class: `sdot s-${pend ? 'planned' : 'approved'}`, text: pend ? 'review' : 'done' })
          : h('span', { class: `status ${x.status === 'failed' ? 'failed' : 'running'}`, text: x.status }));
    })));
}

// ── one extraction ───────────────────────────────────────
async function renderDetail(force) {
  if (!ui.xid) { $('#xdetail').replaceChildren(h('div', { class: 'empty' }, h('b', { text: 'Nothing selected' }))); return; }
  const meta = ui.view.extractions.find(x => x.id === ui.xid);
  if (!meta) { ui.xid = null; return renderDetail(); }
  const sig = JSON.stringify([meta.status, meta.counts]);
  if (!force && sig === ui.xsig) return;
  ui.xsig = sig;
  ui.x = await VT.get(`intake/${enc(ui.xid)}`);
  drawDetail();
}

function drawDetail() {
  const x = ui.x;
  if (x.status !== 'done') {
    $('#xdetail').replaceChildren(h('div', { class: 'dh' }, h('h2', { text: x.doc_title }),
      x.status === 'running' ? h('p', { class: 'lede' }, h('span', { class: 'status running', text: 'Claude is reading the document' }), ' This takes a minute or two for a long document; the page updates by itself.')
        : h('div', { class: 'callout bad' }, h('b', { text: 'Extraction failed. ' }), x.error || '')));
    return;
  }
  const items = x.items;
  const count = (k, s) => items.filter(i => (!k || i.data.kind === k) && (!s || i.status === s)).length;
  const head = h('div', { class: 'dh' },
    h('div', { class: 'row' }, h('span', { class: 'kind', text: `v${x.doc_version}` }), h('span', { class: 'faint mono', text: x.filename }),
      h('span', { class: 'spacer' }),
      h('a', { class: 'btn sm', href: `document-library.html?doc=${enc(x.doc_id)}`, text: 'Open document' }),
      h('button', { class: 'btn sm', text: 'Re-check links', title: 'Match pending proposals again against the registry and approved SSOT items', onclick: () => act(`intake/${enc(x.id)}/rematch`, {}, 'Matches refreshed') }),
      count('', 'pending') ? h('button', { class: 'btn sm', text: 'Approve SSOT items', onclick: () => approveAll(['rule', 'constraint', 'calculation']) }) : null,
      count('', 'pending') ? h('button', { class: 'btn sm pri', text: `Approve all ${count('', 'pending')} pending`, onclick: () => approveAll(null) }) : null),
    h('h2', { text: x.doc_title }),
    x.summary ? h('p', { class: 'lede', text: x.summary }) : null,
    h('div', { class: 'chips' },
      h('span', { class: 'chip', text: `${items.length} proposals` }),
      h('span', { class: 'chip', text: `read by ${x.model || x.by}` }),
      x.usage && x.usage.input_tokens ? h('span', { class: 'chip faintc', text: `${x.usage.input_tokens} in · ${x.usage.output_tokens} out tokens` }) : null,
      h('span', { class: 'chip faintc', text: VT.clock(x.created_at) }),
      x.error ? h('span', { class: 'chip warnc', text: x.error }) : null));
  const kinds = h('div', { class: 'chips filt' }, [['', 'All'], ...Object.entries(KIND_LABEL)].map(([k, l]) =>
    h('button', { class: `chip${ui.kind === k ? ' live' : ''}`, onclick: () => { ui.kind = k; drawDetail(); } }, `${l} ${count(k, ui.status)}`)));
  const st = h('select', { class: 'in narrow', 'aria-label': 'Status', onchange: e => { ui.status = e.target.value; drawDetail(); } },
    [['', 'Any status'], ['pending', 'Pending'], ['approved', 'Approved'], ['rejected', 'Rejected']].map(([v, l]) => h('option', { value: v, selected: v === ui.status || null, text: `${l} (${count(ui.kind, v)})` })));
  const q = h('input', { class: 'in', type: 'search', placeholder: 'Search…', value: ui.q, 'aria-label': 'Search proposals' });
  q.addEventListener('input', () => { ui.q = q.value.toLowerCase(); drawTable(); q.focus(); });
  ui.tableBox = h('div', {});
  $('#xdetail').replaceChildren(head, h('div', { class: 'row filters' }, kinds, h('span', { class: 'spacer' }), st, q), ui.tableBox);
  drawTable();
}

function visible() {
  return ui.x.items.filter(i => (!ui.kind || i.data.kind === ui.kind) && (!ui.status || i.status === ui.status) &&
    (!ui.q || JSON.stringify(i.data).toLowerCase().includes(ui.q)));
}

function linkCell(it) {
  if (it.status === 'approved' && it.data.kind === 'requirement') {
    const t = it.targets || [];
    return h('span', { class: 'small', title: t.join(', ') }, t.length ? `stamped on ${t.length} registry entr${t.length > 1 ? 'ies' : 'y'}` : 'recorded (no registry entry)');
  }
  if (it.status === 'pending' && it.data.kind === 'requirement' && !it.match) {
    const n = (it.data.affects || []).length;
    return h('span', { class: 'faint small', text: n ? `justifies ${n} registry entr${n > 1 ? 'ies' : 'y'}` : 'record only' });
  }
  if (it.status === 'approved') {
    return h('span', { class: 'small' },
      it.target ? h('a', { class: 'lnk', href: `agent-registry.html?entry=${enc(it.target)}`, target: '_top', text: it.target }) : null,
      it.target && it.ssot_id ? ' · ' : null, it.ssot_id ? h('span', { class: 'mono', text: it.ssot_id }) : null,
      it.linked ? h('span', { class: 'faint', text: ' (existing)' }) : null);
  }
  const m = it.match;
  if (!m) return h('span', { class: 'faint small', text: 'new' });
  const where = { registry: 'registry', ssot: 'Rules Map', intake: 'approved item' }[m.kind];
  return h('span', { class: 'chip warnc', title: `Approving links to the existing ${where} item instead of creating a new one`, text: `same as ${m.id || m.name}` });
}

function drawTable() {
  const rows = visible();
  if (!rows.length) { ui.tableBox.replaceChildren(h('p', { class: 'muted pad', text: 'No proposals match.' })); return; }
  ui.tableBox.replaceChildren(h('div', { class: 'tw tall' }, h('table', { class: 'intake-t' },
    h('thead', {}, h('tr', {}, ['', 'ID', 'Name', 'Stage', 'Loads as', 'Status', ''].map(t => h('th', { text: t })))),
    h('tbody', {}, rows.flatMap(it => {
      const d = it.data;
      const tr = h('tr', { class: `click${ui.open === it.iid ? ' sel' : ''}`, onclick: e => { if (e.target.closest('button,a')) return; ui.open = ui.open === it.iid ? null : it.iid; drawTable(); } },
        h('td', {}, h('span', { class: `code ${KIND_CLASS[d.kind]}`, title: KIND_LABEL[d.kind], text: KIND_CODE[d.kind] })),
        h('td', { class: 'mono nowrap small', text: d.ref || '' }),
        h('td', {}, h('b', { text: d.name }), d.confidence != null && d.confidence < 0.7 ? h('span', { class: 'chip warnc', text: 'check' }) : null),
        h('td', { class: 'small', text: d.stage }),
        h('td', {}, linkCell(it)),
        h('td', {}, h('span', { class: `status ${it.status === 'approved' ? 'approved' : it.status === 'rejected' ? 'retired' : 'draft'}`, text: it.status })),
        h('td', { class: 'nowrap' }, actions(it, true)));
      return ui.open === it.iid ? [tr, h('tr', { class: 'det' }, h('td', {}), h('td', { colspan: 6 }, itemDetail(it)))] : [tr];
    })))));
}

function actions(it, compact) {
  const base = `intake/${enc(ui.x.id)}/items/${enc(it.iid)}`;
  if (it.status === 'pending') {
    return [
      h('button', { class: 'btn sm pri', text: it.match ? 'Approve (link)' : 'Approve', onclick: () => act(`${base}/approve`, { mode: 'auto' }, `Approved ${it.data.name}`) }),
      !compact && it.match ? h('button', { class: 'btn sm', text: 'Approve as new', onclick: () => act(`${base}/approve`, { mode: 'new' }, `Approved ${it.data.name} as new`) }) : null,
      !compact ? h('button', { class: 'btn sm', text: 'Edit…', onclick: () => editItem(it) }) : null,
      h('button', { class: 'btn sm', text: 'Reject', onclick: () => act(`${base}/reject`, {}, `Rejected ${it.data.name}`) })];
  }
  return h('button', { class: 'btn sm', text: 'Reopen', title: it.status === 'approved' ? 'Withdraw from the pre-load and put back to review (a registry entry it created is kept)' : 'Put back to review',
    onclick: () => act(`${base}/reopen`, {}, `${it.data.name} is pending again`) });
}

function itemDetail(it) {
  const d = it.data;
  const fields = [...COMMON_F.slice(3), ...FIELDS[d.kind]].filter(([k]) => d[k] != null && d[k] !== '' && !(Array.isArray(d[k]) && !d[k].length));
  return h('div', { class: 'stack' },
    h('dl', { class: 'kv' }, fields.flatMap(([k, label]) => [h('dt', { text: label }),
      h('dd', { class: ['logic', 'formula'].includes(k) ? 'mono' : null, text: Array.isArray(d[k]) ? d[k].join(', ') : typeof d[k] === 'boolean' ? (d[k] ? 'yes' : 'no') : d[k] })])),
    it.match && it.status === 'pending' ? h('p', { class: 'hint' }, 'Matches ', h('b', { text: `${it.match.name}${it.match.id ? ` (${it.match.id})` : ''}` }),
      it.match.kind === 'registry' ? ' in the Agent Registry. Approving links to it and fills only fields it lacks; its own specification stays authoritative.'
        : ' already in the SSOT. Approving links to it instead of adding a duplicate.') : null,
    it.note ? h('p', { class: 'hint', text: `Note: ${it.note}` }) : null,
    h('div', { class: 'row' }, actions(it, false)));
}

async function editItem(it) {
  const d = it.data;
  const opts = { stages: ui.view.stages, rule_types: ui.view.rule_types, lifecycles: ['', ...ui.view.lifecycles] };
  const field = ([k, label, type]) => {
    const v = d[k];
    let input;
    if (type === 'area') input = h('textarea', { name: k, rows: 3, value: v || '' });
    else if (type === 'list') input = h('input', { name: k, value: (v || []).join(', ') });
    else if (type === 'bool') input = h('select', { name: k }, [['false', 'no'], ['true', 'yes']].map(([o, l]) => h('option', { value: o, selected: String(!!v) === o || null, text: l })));
    else if (type.startsWith('select:')) input = h('select', { name: k }, opts[type.slice(7)].map(o => h('option', { value: o, selected: o === v || null, text: o || '—' })));
    else input = h('input', { name: k, value: v || '' });
    return h('div', { class: 'fld' }, h('label', { text: label }), input);
  };
  const res = await VT.modal(`Edit ${KIND_LABEL[d.kind].toLowerCase()} proposal`, [...COMMON_F, ...FIELDS[d.kind]].map(field), 'Save',
    form => {
      const out = {};
      [...COMMON_F, ...FIELDS[d.kind]].forEach(([k, , type]) => {
        const v = form.elements[k].value;
        out[k] = type === 'list' ? v.split(',').map(s => s.trim()).filter(Boolean) : type === 'bool' ? v === 'true' : v;
      });
      return VT.put(`intake/${enc(ui.x.id)}/items/${enc(it.iid)}`, { fields: out });
    });
  if (res) { VT.toast('Saved'); refresh(true); }
}

async function act(path, body, msg) {
  try { await VT.post(path, body); VT.toast(msg); VT.changed('registry'); refresh(true); }
  catch (x) { VT.toast(x.message, true); }
}
async function approveAll(kinds) {
  const n = ui.x.items.filter(i => i.status === 'pending' && (!kinds || kinds.includes(i.data.kind))).length;
  if (!confirm(`Approve ${n} pending proposal${n === 1 ? '' : 's'} from “${ui.x.doc_title}”? Components become Agent Registry entries (or link to existing ones) and SSOT items join the Rules Map pre-load.`)) return;
  try {
    const r = await VT.post(`intake/${enc(ui.x.id)}/approve-all`, { kinds });
    VT.toast(`Approved ${r.approved}` + (r.failed.length ? `; ${r.failed.length} failed: ${r.failed.map(f => `${f.name} (${f.error})`).join('; ')}` : ''), !!r.failed.length);
    VT.changed('registry'); refresh(true);
  } catch (x) { VT.toast(x.message, true); }
}

// ── publish ──────────────────────────────────────────────
function renderPublish(force) {
  const wb = ui.view.workbench, ov = ui.view.overlay;
  const sig = JSON.stringify([wb, ov]);
  if (!force && sig === ui.pubSig) return;
  ui.pubSig = sig;
  const pathIn = h('input', { class: 'in grow', placeholder: '/Users/…/KE Workbench (the folder that holds tools/ssot-rules-map.html)', value: wb.configured || '' });
  const setFolder = async folder => {
    try { await VT.put('ssot/workbench', { folder }); VT.toast(folder ? 'KE Workbench folder saved' : 'Folder cleared'); refresh(true); }
    catch (x) { VT.toast(x.message, true); }
  };
  const folderRow = h('div', { class: 'row' }, h('span', { class: 'lbl', text: 'KE Workbench folder' }), pathIn,
    h('button', { class: 'btn sm', text: 'Save', onclick: () => setFolder(pathIn.value.trim()) }));
  const parts = [folderRow];
  if (!wb.configured) {
    parts.push(wb.candidates.length
      ? h('div', {}, h('p', { class: 'hint', text: 'Found near this folder:' }), h('div', { class: 'stack' }, wb.candidates.map(c =>
        h('div', { class: 'row' }, h('span', { class: 'mono small grow', text: c }), h('button', { class: 'btn sm pri', text: 'Use this folder', onclick: () => setFolder(c) })))))
      : h('p', { class: 'hint', text: 'Paste the path of your KE Workbench folder — the one you start with python3 proxy.py on port 3000.' }));
  } else if (wb.error) {
    parts.push(h('div', { class: 'callout bad', text: wb.error }));
  } else {
    const s = wb.status, p = s.published;
    parts.push(h('div', { class: 'chips' },
      h('span', { class: `chip ${s.loader_installed ? 'live' : 'warnc'}`, text: s.loader_installed ? 'loader installed in ssot-rules-map.html' : 'loader not installed yet (Publish installs it)' }),
      h('span', { class: 'chip', text: `embedded: ${s.embedded.rules} rules · ${s.embedded.cons} constraints · ${s.embedded.calcs} calcs · ${s.embedded.consumers} consumers` }),
      s.backup ? h('span', { class: 'chip faintc', text: 'original kept as ssot-rules-map.html.pre-ke-vt' }) : null,
      p ? h('span', { class: 'chip', text: `published ${VT.clock(p.at)}: ${p.rules} rules · ${p.constraints} constraints · ${p.calcs} calcs · ${p.consumers} consumers · ${p.links} links` })
        : h('span', { class: 'chip warnc', text: 'nothing published yet' })));
  }
  parts.push(h('div', { class: 'row' },
    h('span', { class: 'lbl', text: 'Pre-load now' }),
    h('span', { text: `${ov.rules} rules · ${ov.econs} constraints · ${ov.ecalcs} calcs · ${ov.consumers} consumers · ${ov.rows} links` }),
    h('span', { class: 'spacer' }),
    h('a', { class: 'btn sm', href: '../api/ssot/overlay.js', text: 'Download ssot-preload.js' }),
    h('a', { class: 'btn sm', href: '../api/ssot/overlay', target: '_blank', rel: 'noopener', text: 'View JSON' }),
    wb.status && wb.status.loader_installed ? h('button', { class: 'btn sm', text: 'Remove loader', onclick: async () => {
      if (!confirm('Remove the pre-load loader from the Rules Map page? The page goes back to its embedded data only.')) return;
      try { await VT.post('ssot/uninstall', {}); VT.toast('Loader removed'); refresh(true); } catch (x) { VT.toast(x.message, true); }
    } }) : null,
    h('button', { class: 'btn sm pri', text: 'Publish to Rules Map', disabled: !(wb.status) || null, onclick: async () => {
      try {
        const r = await VT.post('ssot/publish', {});
        VT.toast(`Published ${r.published.rules + r.published.constraints + r.published.calcs} items and ${r.published.links} links` + (r.loader_installed_now ? '; loader installed' : ''));
        refresh(true);
      } catch (x) { VT.toast(x.message, true); }
    } })));
  if (wb.status) parts.push(h('p', { class: 'hint' }, 'Open the Rules Map in the KE Workbench (', h('span', { class: 'mono', text: 'http://localhost:3000' }),
    ') and reload it; pre-loaded items carry the status “Pre-loaded (Semantic Services)”, which the Status filter on each register can select. Publish again after every round of approvals.'));
  $('#publish').replaceChildren(h('div', { class: 'stack' }, parts));
}

VT.poll(() => refresh(false), 5000);
