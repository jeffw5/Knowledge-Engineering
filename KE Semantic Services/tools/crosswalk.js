'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
const enc = encodeURIComponent;
const ui = { v: null, wb: null, sel: VT.params.get('a') || '', a: null, fam: '', q: '', lq: '', origin: '', open: false };
const LEVEL_ORDER = ['Law · Federal', 'Law · State', 'Law · County', 'Law · Municipal'];
const ORIGIN_LABEL = { 'rules-map': 'in the Rules Map', 'named-in-rule': 'named in the rule', curated: 'curated' };
const STATUS_CLASS = { existing: 'approved', approved: 'approved', pending: 'draft', rejected: 'retired' };

async function refresh() {
  const [v, wb] = await Promise.all([VT.get('crosswalk'), VT.get('ssot/workbench')]);
  ui.v = v; ui.wb = wb;
  renderBand(); renderSources(); renderList(); await renderDetail(); renderGaps(); renderPublish();
}

function renderBand() {
  const v = ui.v;
  if (!v.built_at) { $('#band').replaceChildren(); return; }
  const fam = v.families, laws = LEVEL_ORDER.reduce((n, f) => n + (fam[f] || 0), 0);
  const cell = (k, val, s, cls) => h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: val }), h('div', { class: 's', text: s }));
  $('#band').replaceChildren(
    cell('Authorities', v.authorities, `${v.new_rows} new rows for the Rules Map`),
    cell('Laws', laws, LEVEL_ORDER.map(f => `${fam[f] || 0} ${f.split(' · ')[1].toLowerCase()}`).join(' · ')),
    cell('Standards', v.authorities - laws, 'ISO, IEC, IEEE, W3C, NIST and others'),
    cell('Links in force', v.links.existing + v.links.approved, `${v.links.existing} existing · ${v.links.approved} approved`, 'ok'),
    cell('Proposed', v.links.pending, `${v.links.rejected} rejected`, v.links.pending ? 'acc' : ''),
    cell('SSOT items linked', `${v.rules_linked} of ${v.items_total}`, `${Math.round(100 * v.rules_linked / Math.max(1, v.items_total))}%`));
}

function renderSources() {
  const v = ui.v;
  const build = h('button', { class: 'btn pri', text: v.built_at ? 'Rebuild proposals' : 'Build the crosswalk', onclick: async () => {
    build.disabled = true;
    try { const r = await VT.post('crosswalk/build', {}); VT.toast(`Built: ${r.authorities} authorities, ${r.links.pending} proposed links`); refresh(); }
    catch (x) { VT.toast(x.message, true); build.disabled = false; }
  } });
  const s = v.sources || {};
  $('#sources').replaceChildren(h('div', { class: 'stack' },
    v.built_at ? h('dl', { class: 'kv' },
      h('dt', { text: 'Laws' }), h('dd', {}, s.peo_map ? [h('a', { class: 'lnk', href: `document-library.html?doc=${enc(s.peo_map.doc_id)}`, text: `${s.peo_map.title} v${s.peo_map.version}` }),
          ' (', h('a', { class: 'lnk', href: `../api/library/${enc(s.peo_map.doc_id)}/file?version=${s.peo_map.version}`, target: '_blank', rel: 'noopener', text: 'open the map' }), ')'] : '—',
        ' — statutes, regulations and ordinances, their requirements, thresholds, precedence and verification'),
      h('dt', { text: 'ISO and W3C' }), h('dd', { text: 'The KE governance scheme embedded in the same map, with each standard’s status and lifecycle stages' }),
      h('dt', { text: 'Rules and standards' }), h('dd', { text: s.rules_map || '' }),
      h('dt', { text: 'Added' }), h('dd', { text: 'IEEE 7000, 7001, 7002, 7003, 7005 and 3119, the EEOC Uniform Guidelines, and laws the SSOT rules cite that the PEO map does not hold' }),
      h('dt', { text: 'Built' }), h('dd', { text: VT.clock(v.built_at) }))
      : h('p', { class: 'lede', text: 'Not built yet. Add the PEO Standards & Compliance Map (.html) to the Document Library, then build.' }),
    h('div', { class: 'row' }, build, h('span', { class: 'hint', text: 'Uses the KE Workbench’s live Rules Map when its folder is set in Design Intake, otherwise the snapshot bundled with the Virtual Team.' }))));
}

// ── authority list ───────────────────────────────────────
function famOrder(f) { const i = LEVEL_ORDER.indexOf(f); return i >= 0 ? `0${i}` : f.startsWith('Law') ? `1${f}` : `2${f}`; }
function renderList() {
  const v = ui.v;
  if (!v.built_at) { $('#alist').replaceChildren(h('div', { class: 'empty' }, h('b', { text: 'Nothing yet' }))); return; }
  const fams = [...new Set(v.authority_list.map(a => a.family))].sort((a, b) => famOrder(a).localeCompare(famOrder(b)));
  const groups = [['', 'All'], ['laws', 'Laws'], ['standards', 'Standards']];
  const q = h('input', { class: 'in', type: 'search', placeholder: 'Search authorities…', value: ui.q, 'aria-label': 'Search authorities' });
  q.addEventListener('input', () => { ui.q = q.value.toLowerCase(); drawEntries(); q.focus(); });
  const box = h('div', {});
  function drawEntries() {
    const keep = a => (!ui.fam || (ui.fam === 'laws' ? a.family.startsWith('Law') : ui.fam === 'standards' ? !a.family.startsWith('Law') : a.family === ui.fam))
      && (!ui.q || [a.name, a.short, a.row_id, a.citation, a.designation, a.jurisdiction].join(' ').toLowerCase().includes(ui.q));
    const pend = v.link_list.filter(l => l.status === 'pending').length;
    box.replaceChildren(
      h('button', { class: `entry${ui.sel === '' ? ' on' : ''}`, onclick: () => select('') },
        h('span', { class: 'code doc', text: pend }), h('span', { class: 'en' }, h('b', { text: 'Proposed links' }), h('span', { class: 'sub', text: 'the review queue, by origin' }))),
      ...fams.map(f => {
        const list = v.authority_list.filter(a => a.family === f && keep(a));
        if (!list.length) return null;
        return h('div', { class: 'ssec' }, h('div', { class: 'ssec-h' }, h('span', { class: 'lbl', text: f }), h('span', { class: 'faint', text: list.length })),
          list.map(a => {
            const live = a.links.existing + a.links.approved;
            return h('button', { class: `entry${ui.sel === a.key ? ' on' : ''}`, onclick: () => select(a.key) },
              h('span', { class: `code ${a.new_row ? 't-rule' : 'doc'}`, text: live || '·' }),
              h('span', { class: 'en' }, h('b', { text: a.short || a.name }),
                h('span', { class: 'sub', text: [a.row_id, a.jurisdiction || a.designation || a.kind, a.status].filter(Boolean).join(' · ') })),
              a.links.pending ? h('span', { class: 'sdot s-planned', text: `${a.links.pending} new` }) : null);
          }));
      }).filter(Boolean));
  }
  $('#alist').replaceChildren(
    h('div', { class: 'chips filt' }, groups.map(([k, l]) => h('button', { class: `chip${ui.fam === k ? ' live' : ''}`, onclick: () => { ui.fam = k; renderList(); } }, l))),
    h('div', { class: 'row' }, q), box);
  drawEntries();
}

async function select(key) {
  ui.sel = key; history.replaceState(null, '', key ? `?a=${enc(key)}` : '?');
  renderList(); await renderDetail();
}

// ── detail ───────────────────────────────────────────────
async function renderDetail() {
  if (!ui.v.built_at) { $('#adetail').replaceChildren(); return; }
  if (!ui.sel) return drawQueue();
  ui.a = await VT.get(`crosswalk/authority/${enc(ui.sel)}`);
  const a = ui.a, rows = [];
  const kv = (k, val) => { if (val && (!Array.isArray(val) || val.length)) rows.push(h('dt', { text: k }), h('dd', { text: Array.isArray(val) ? val.join('; ') : val })); };
  kv('Rules Map row', `${a.row_id}${a.new_row ? ' (new, added by the pre-load)' : ' (already in the Rules Map)'}`);
  kv('Kind', [a.kind, a.level, a.jurisdiction || a.body].filter(Boolean).join(' · '));
  kv('Citation', a.citation); kv('Designation', a.designation); kv('Enforced by', a.agency);
  kv('Status', [a.status, a.status_note].filter(Boolean).join(' — '));
  kv('Effective', a.effective || a.issued);
  if (a.threshold && a.threshold !== '1') kv('Applies from', `${a.threshold} employees`);
  kv('Threshold', a.threshold_note); kv('Creates', a.requirements); kv('Topics', a.topics);
  Object.entries(a.precedence || {}).forEach(([k, keys]) => kv({ preemptedBy: 'Preempted by', displacedBy: 'Displaced by', supplementedBy: 'Supplemented by', amends: 'Amends', implements: 'Implements' }[k], keys));
  kv('Lifecycle stages', a.lifecycle_stages); kv('Part of', a.part_of && `${a.part_of} in the Rules Map (a bundled row)`);
  kv('Also held as', (a.same_as_records || []).map(r => r.designation || r.name));
  kv('Verified', a.verified && a.verified.date ? `${a.verified.date} — ${a.verified.source}` : 'Not yet verified');
  const pend = a.links.filter(l => l.status === 'pending').length;
  $('#adetail').replaceChildren(
    h('div', { class: 'dh' },
      h('div', { class: 'row' }, h('span', { class: 'kind', text: a.family }), h('span', { class: 'spacer' }),
        pend ? h('button', { class: 'btn sm pri', text: `Approve all ${pend} proposed`, onclick: () => bulk({ key: a.key }, pend) }) : null),
      h('h2', { text: a.name }), a.description ? h('p', { class: 'lede', text: a.description }) : null),
    h('dl', { class: 'kv' }, rows),
    h('h3', { text: `Linked SSOT items (${a.links.length})` }),
    linkTable(a.links, false));
}

function drawQueue() {
  const all = ui.v.link_list.filter(l => l.status === 'pending');
  const byOrigin = o => all.filter(l => l.origins.includes(o));
  const shown = all.filter(l => (!ui.origin || l.origins.includes(ui.origin)) &&
    (!ui.lq || [l.rule, l.rule_name, l.key, l.note, authName(l.key)].join(' ').toLowerCase().includes(ui.lq)));
  const q = h('input', { class: 'in', type: 'search', placeholder: 'Search proposals…', value: ui.lq, 'aria-label': 'Search proposals' });
  q.addEventListener('input', () => { ui.lq = q.value.toLowerCase(); drawQueue(); const n = $('#adetail input[type=search]'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); });
  $('#adetail').replaceChildren(
    h('div', { class: 'dh' }, h('h2', { text: `Proposed links (${all.length})` }),
      h('p', { class: 'lede', text: 'Curated links come from a reading of each rule against the PEO map’s requirements and the standards. Links named in the rule come from the rule’s own source text; check those for false matches.' })),
    h('div', { class: 'row filters' },
      h('div', { class: 'chips filt' }, [['', 'All', all.length], ['curated', 'Curated', byOrigin('curated').length], ['named-in-rule', 'Named in the rule', byOrigin('named-in-rule').length]]
        .map(([k, l, n]) => h('button', { class: `chip${ui.origin === k ? ' live' : ''}`, onclick: () => { ui.origin = k; drawQueue(); } }, `${l} ${n}`))),
      h('span', { class: 'spacer' }), q,
      ui.origin && byOrigin(ui.origin).length ? h('button', { class: 'btn sm pri', text: `Approve all ${byOrigin(ui.origin).length} ${ORIGIN_LABEL[ui.origin]}`, onclick: () => bulk({ origin: ui.origin }, byOrigin(ui.origin).length) }) : null),
    linkTable(shown, true));
}

function authName(key) { const a = ui.v.authority_list.find(x => x.key === key); return a ? (a.short || a.name) : key; }

function linkTable(links, showAuthority) {
  if (!links.length) return h('p', { class: 'muted pad', text: 'None.' });
  const order = { pending: 0, approved: 1, existing: 2, rejected: 3 };
  links = [...links].sort((x, y) => order[x.status] - order[y.status] || x.rule.localeCompare(y.rule));
  return h('div', { class: 'tw tall' }, h('table', { class: 'intake-t' },
    h('thead', {}, h('tr', {}, ['SSOT item', showAuthority ? 'Authority' : null, 'Relation', 'Basis', 'Status', ''].filter(t => t !== null).map(t => h('th', { text: t })))),
    h('tbody', {}, links.map(l => {
      const rel = h('select', { class: 'in narrow', 'aria-label': 'Relation', disabled: l.status === 'existing' || null },
        ui.v.relations.map(r => h('option', { value: r, selected: r === l.relation || null, text: r })));
      const act = (action) => async () => {
        try { await VT.post(`crosswalk/links/${enc(l.id)}/${action}`, { relation: rel.value }); VT.toast(`${action === 'approve' ? 'Approved' : action === 'reject' ? 'Rejected' : 'Reopened'} ${l.rule} → ${authName(l.key)}`); refresh(); }
        catch (x) { VT.toast(x.message, true); }
      };
      return h('tr', {},
        h('td', {}, h('span', { class: 'mono small', text: l.rule }), ' ', h('b', { text: l.rule_name }),
          h('div', { class: 'small muted', text: [l.rule_domain, l.rule_source === 'pre-load' ? 'pre-loaded' : null, l.orphaned ? 'basis no longer found' : null].filter(Boolean).join(' · ') })),
        showAuthority ? h('td', {}, h('button', { class: 'lnk', text: authName(l.key), onclick: () => select(l.key) }), l.via ? h('div', { class: 'small muted', text: `as ${l.via}` }) : null) : null,
        h('td', {}, rel),
        h('td', { class: 'small' }, l.origins.map(o => ORIGIN_LABEL[o] || o).join(', '), l.note ? h('div', { class: 'muted', text: l.note }) : null),
        h('td', {}, h('span', { class: `status ${STATUS_CLASS[l.status]}`, text: l.status })),
        h('td', { class: 'nowrap' }, l.status === 'pending' ? [h('button', { class: 'btn sm pri', text: 'Approve', onclick: act('approve') }), h('button', { class: 'btn sm', text: 'Reject', onclick: act('reject') })]
          : l.status === 'existing' ? h('span', { class: 'faint small', text: 'edit in SSOT Editor' })
          : h('button', { class: 'btn sm', text: 'Reopen', onclick: act('reopen') })));
    }))));
}

async function bulk(filter, n) {
  if (!confirm(`Approve ${n} proposed link${n === 1 ? '' : 's'}? Approved links are published with the SSOT pre-load.`)) return;
  try { const r = await VT.post('crosswalk/approve-all', filter); VT.toast(`Approved ${r.approved}`); refresh(); }
  catch (x) { VT.toast(x.message, true); }
}

// ── gaps ─────────────────────────────────────────────────
function renderGaps() {
  const v = ui.v;
  if (!v.built_at) { $('#gapRules').replaceChildren(); $('#gapLaws').replaceChildren(); return; }
  const doms = {};
  v.unlinked.forEach(i => { (doms[i.dom || 'Other'] = doms[i.dom || 'Other'] || []).push(i); });
  $('#gapRules').replaceChildren(h('div', { class: 'dh' }, h('h3', { text: `SSOT items with no authority (${v.unlinked.length})` }),
    h('p', { class: 'hint', text: 'Many are internal design rules that answer to no outside law; an item marked “proposed” has a link waiting in the queue.' })),
    h('div', { class: 'tw tall' }, h('table', { class: 'intake-t' }, h('tbody', {}, Object.entries(doms).sort((a, b) => b[1].length - a[1].length).flatMap(([d, list]) => [
      h('tr', {}, h('th', { colspan: 2, text: `${d} · ${list.length}` })),
      ...list.map(i => h('tr', {}, h('td', { class: 'mono small nowrap', text: i.id }), h('td', {}, i.name, i.proposed ? h('span', { class: 'chip warnc', text: 'proposed' }) : null)))])))));
  const laws = v.authority_list.filter(a => a.family.startsWith('Law · ') && LEVEL_ORDER.includes(a.family) && !(a.links.existing + a.links.approved));
  $('#gapLaws').replaceChildren(h('div', { class: 'dh' }, h('h3', { text: `Laws with no SSOT rule (${laws.length})` }),
    h('p', { class: 'hint', text: 'Held in the knowledge graph; add a rule only if a service acts on the law.' })),
    h('div', { class: 'stack' }, laws.map(a => h('button', { class: 'entry', onclick: () => { select(a.key); $('#adetail').scrollIntoView({ behavior: 'smooth' }); } },
      h('span', { class: 'code doc', text: a.links.pending || '·' }),
      h('span', { class: 'en' }, h('b', { text: a.name }), h('span', { class: 'sub', text: [a.jurisdiction, a.citation, a.status].filter(Boolean).join(' · ') }))))));
}

// ── publish ──────────────────────────────────────────────
function renderPublish() {
  const wb = ui.wb, s = wb.status;
  $('#publish').replaceChildren(h('div', { class: 'stack' },
    h('p', {}, 'Publishing writes the crosswalk with the SSOT pre-load. In the Rules Map, new authorities appear on the ', h('b', { text: 'Standards' }),
      ' tab under their own families (Law · Federal, Law · State, Law · County, Law · Municipal, IEEE standards, ISO standards), and every linked rule, constraint and calc lists them on its ',
      h('b', { text: 'Implements' }), ' line. Approved links to standards the Rules Map already lists are added to those rows.'),
    h('div', { class: 'row' },
      s ? h('span', { class: `chip ${s.loader_installed ? 'live' : 'warnc'}`, text: `KE Workbench: ${wb.configured}` }) : h('span', { class: 'chip warnc', text: 'KE Workbench folder not set — set it in Design Intake' }),
      h('span', { class: 'spacer' }),
      h('a', { class: 'btn sm', href: '../api/crosswalk.ttl', text: 'Download crosswalk as Turtle' }),
      h('a', { class: 'btn sm', href: 'design-intake.html', text: 'Design Intake' }),
      h('button', { class: 'btn sm pri', text: 'Publish to Rules Map', disabled: !s || null, onclick: async () => {
        try { const r = await VT.post('ssot/publish', {}); VT.toast(`Published: ${r.published.standards} authorities, ${r.published.standard_links} links to standards`); refresh(); }
        catch (x) { VT.toast(x.message, true); }
      } })),
    h('div', { class: 'row' },
      h('span', { class: 'lbl', text: 'PEO map in the KE Workbench' }),
      h('span', { text: s && s.tools && s.tools['peo-standards-compliance-map'] ? 'Listed under Rules & logic (and its guide under Reference).' : 'Not yet in the KE Workbench sidebar.' }),
      h('span', { class: 'spacer' }),
      h('button', { class: 'btn sm', text: s && s.tools && s.tools['peo-standards-compliance-map'] ? 'Update the map in the KE Workbench' : 'Add the map to the KE Workbench', disabled: !s || null, onclick: async () => {
        try { await VT.post('ssot/install-peo-map', {}); VT.toast('Added — reload the KE Workbench to see it under Rules & logic'); refresh(); }
        catch (x) { VT.toast(x.message, true); }
      } })),
    h('p', { class: 'hint', text: 'The Turtle file states each link as ssot:<rule> xw:implements | xw:conformsTo | xw:references <authority>, using the PEO graph’s and the governance scheme’s own IRIs, so the crosswalk can be loaded beside those graphs.' })));
}

refresh();
