'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
const enc = encodeURIComponent;
const ui = { open: VT.params.get('release'), sig: null, gitSig: null, data: null, git: null };
const GROUP = { 'prompt.version': 'Virtual Team', 'prompt.activate': 'Virtual Team', 'prompt.adopt': 'Virtual Team', 'agent.model': 'Virtual Team',
  'entry.create': 'Semantic Services', 'entry.update': 'Semantic Services', 'entry.status': 'Semantic Services', 'entry.version': 'Semantic Services', 'entry.current': 'Semantic Services',
  'doc.create': 'Documents', 'doc.version': 'Documents', 'doc.update': 'Documents', 'settings.update': 'Settings' };

async function refresh() {
  const [data, git] = await Promise.all([VT.get('releases'), VT.get('git')]);
  const sig = JSON.stringify([data.current && data.current.version, data.unreleased.length, data.unreleased[0] && data.unreleased[0].seq, ui.open]);
  const gsig = JSON.stringify(git);
  ui.data = data; ui.git = git;
  if (sig !== ui.sig) { ui.sig = sig; renderBand(); renderUnreleased(); renderHistory(); renderContents(); }
  if (gsig !== ui.gitSig) { ui.gitSig = gsig; renderGit(); renderBand(); }
}

function renderBand() {
  const d = ui.data, g = ui.git || {};
  const cell = (k, v, s, cls) => h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v }), h('div', { class: 's', text: s }));
  const snap = d.snapshot;
  $('#band').replaceChildren(
    cell('Current release', d.current ? d.current.version : '—', d.current ? d.current.title : 'none yet', 'acc'),
    cell('Unreleased changes', d.unreleased.length, 'since the last release', d.unreleased.length ? 'warn' : ''),
    cell('Pinned per release', Object.keys(snap.virtual_team).length + Object.keys(snap.semantic_services).length + Object.keys(snap.documents).length,
      `${Object.keys(snap.virtual_team).length} prompts · ${Object.keys(snap.semantic_services).length} entries · ${Object.keys(snap.documents).length} docs`),
    cell('Releases', d.releases.length, d.releases.length ? `first ${d.releases[d.releases.length - 1].version}` : ''),
    cell('Git', g.available ? (g.changes.length ? `${g.changes.length} changed` : 'clean') : 'not a repo',
      g.available ? `${g.branch} · ${g.head || 'no commits'}` : 'Releases still work without Git', g.available && g.changes.length ? 'warn' : g.available ? 'ok' : ''));
}

function grouped(changes, key = 'kind') {
  const out = {};
  changes.forEach(c => { const g = GROUP[c[key]] || 'Other'; (out[g] = out[g] || []).push(c); });
  return out;
}

function renderUnreleased() {
  const d = ui.data;
  const groups = grouped([...d.unreleased].reverse());
  $('#unreleased').replaceChildren(
    h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Unreleased changes' }), h('span', { class: 'chip', text: d.unreleased.length }),
      h('span', { class: 'r' }, h('button', { class: 'btn sm pri', text: 'Cut a release…', onclick: cut }))),
    h('div', { class: 'card-body' }, d.unreleased.length
      ? Object.entries(groups).map(([g, items]) => h('div', {}, h('h3', { text: g }),
        h('ul', { class: 'plain chlog' }, items.map(c => h('li', {}, h('span', { class: 'faint nowrap', text: VT.clock(c.at) }), ' ', c.summary)))))
      : h('p', { class: 'muted', text: 'Nothing has changed since the last release.' })));
}

function renderHistory() {
  const d = ui.data;
  $('#history').replaceChildren(
    h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Release history' }),
      h('span', { class: 'r' }, h('button', { class: 'lnk', text: 'Release notes document →', onclick: () => VT.open('document-library.html?doc=release-notes') }))),
    h('div', { class: 'card-body rel-list' }, d.releases.map((r, i) => {
      const open = ui.open ? ui.open === r.version : i === 0;
      return h('details', { class: 'rel', open: open || null, ontoggle: e => { if (e.target.open) ui.open = r.version; } },
        h('summary', {}, h('b', { class: 'rv', text: r.version }), h('span', { text: r.title }), h('span', { class: 'faint', text: r.date }),
          i === 0 ? h('span', { class: 'status approved', text: 'current' }) : null,
          r.git && r.git.tag ? h('span', { class: 'chip std', text: r.git.tag }) : null),
        r.notes ? VT.md(r.notes) : null,
        r.content_changes && r.content_changes.length ? h('div', {}, h('h4', { text: 'What changed in the release contents' }),
          h('ul', { class: 'plain bullets' }, r.content_changes.map(c => h('li', { text: c })))) : null,
        r.changes && r.changes.length ? h('details', { class: 'sub-d' }, h('summary', { text: `Change log (${r.changes.length})` }),
          h('ul', { class: 'plain bullets' }, r.changes.map(c => h('li', { text: c.summary })))) : null,
        r.manifest ? h('button', { class: 'btn sm', text: 'View manifest', onclick: () => showManifest(r.version) }) : h('p', { class: 'hint', text: 'Delivered before the workbench pinned versions; no manifest.' }));
    })));
}

function renderContents() {
  const s = ui.data.snapshot;
  const row = (a, b, c) => h('tr', {}, h('td', {}, a), h('td', {}, b), h('td', { class: 'n' }, c));
  $('#contents').replaceChildren(
    h('div', { class: 'card-h' }, h('span', { class: 't', text: 'What the next release will pin' })),
    h('div', { class: 'tw' }, h('table', {},
      h('thead', {}, h('tr', {}, h('th', { text: 'Item' }), h('th', { text: 'Kind' }), h('th', { class: 'n', text: 'Version' }))),
      h('tbody', {},
        Object.entries(s.virtual_team).map(([a, v]) => row(VT.agent(a), 'Virtual Team prompt', `v${v.prompt_version}`)),
        Object.values(s.semantic_services).map(e => row(e.name, `${e.type} · ${e.status}`, e.current_version ? `v${e.current_version} · r${e.spec_revision}` : `spec r${e.spec_revision}`)),
        Object.values(s.documents).map(x => row(x.title, `document · ${x.status}`, `v${x.current_version}`))))));
}

function renderGit() {
  const g = ui.git;
  if (!g.available) {
    $('#git').replaceChildren(h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Git' })),
      h('div', { class: 'card-body' }, h('p', { class: 'muted', text: 'This folder is not inside a Git repository, or git is not installed. Releases, manifests and the change log still work; commit them with your usual Git client.' })));
    return;
  }
  const msg = h('input', { class: 'in', placeholder: 'Commit message', maxlength: 200 });
  $('#git').replaceChildren(
    h('div', { class: 'card-h' }, h('span', { class: 't', text: 'Git' }), h('span', { class: 'chip std', text: g.branch }),
      h('span', { class: 'r faint mono small', text: g.head || '' })),
    h('div', { class: 'card-body' },
      h('dl', { class: 'kv' }, h('dt', { text: 'Repository' }), h('dd', { class: 'mono small', text: g.repo_root }),
        h('dt', { text: 'This folder' }), h('dd', { class: 'mono small', text: g.folder })),
      h('h3', { text: g.changes.length ? `Uncommitted in this folder (${g.changes.length})` : 'Nothing uncommitted in this folder' }),
      g.changes.length ? h('ul', { class: 'plain mono gitlist' }, g.changes.slice(0, 40).map(c => h('li', {}, h('span', { class: 'gc', text: c.code }), ' ', c.path)),
        g.changes.length > 40 ? h('li', { class: 'faint', text: `…and ${g.changes.length - 40} more` }) : null) : null,
      g.changes.length ? h('div', { class: 'row' }, msg, h('button', { class: 'btn pri', text: 'Commit this folder', onclick: async () => {
        try { const r = await VT.post('git/commit', { message: msg.value }); VT.toast(`Committed ${r.commit}`); ui.gitSig = null; refresh(); }
        catch (x) { VT.toast(x.message, true); }
      } })) : null,
      h('p', { class: 'hint', text: 'Commits include only this folder’s files (runs/ and .venv are ignored). Push to GitHub from your Git client.' }),
      g.log.length ? h('div', {}, h('h3', { text: 'Recent commits touching this folder' }),
        h('ul', { class: 'plain small' }, g.log.map(c => h('li', {}, h('span', { class: 'mono faint', text: c.hash }), ' ', c.subject, ' ', h('span', { class: 'faint', text: VT.ago(c.at) }))))) : null,
      g.tags.length ? h('div', { class: 'chips' }, g.tags.map(t => h('span', { class: 'chip std', text: t }))) : null));
}

async function showManifest(version) {
  const m = await VT.get(`releases/${enc(version)}/manifest`);
  await VT.modal(`Release ${version} manifest`, [h('pre', { class: 'pre', text: JSON.stringify(m, null, 2) })], 'Close', async () => true);
}

async function cut() {
  const d = ui.data, g = ui.git || {};
  const s = d.suggest;
  const ver = h('input', { name: 'version', required: true, pattern: '\\d+\\.\\d+\\.\\d+', value: d.unreleased.some(c => c.kind === 'entry.create' || c.kind === 'doc.create') ? s.minor : s.patch });
  const draft = Object.entries(grouped([...d.unreleased].reverse())).map(([grp, items]) => `- ${grp}: ${items.length} change${items.length > 1 ? 's' : ''}`).join('\n');
  const res = await VT.modal('Cut a release', [
    h('p', { class: 'muted', text: `Pins every prompt, registry entry and document at its current version, records the ${d.unreleased.length} unreleased changes, and adds a new version of the release notes.` }),
    h('div', { class: 'form2' },
      h('div', { class: 'fld' }, h('label', { text: `Version (now ${d.current ? d.current.version : 'none'})` }), ver,
        h('div', { class: 'row' }, ['patch', 'minor', 'major'].map(k => h('button', { class: 'btn sm', type: 'button', text: `${k} ${s[k]}`, onclick: () => { ver.value = s[k]; } })))),
      h('div', { class: 'fld' }, h('label', { text: 'Title' }), h('input', { name: 'title', required: true, maxlength: 120, placeholder: 'e.g. Inbound agents built' }))),
    h('div', { class: 'fld' }, h('label', { text: 'Release notes (Markdown)' }), h('textarea', { name: 'notes', rows: 7, value: draft })),
    g.available ? h('label', { class: 'check' }, h('input', { type: 'checkbox', name: 'git_commit', checked: true }), h('span', {}, h('b', { text: 'Commit this folder' }), ' with the release')) : null,
    g.available ? h('label', { class: 'check' }, h('input', { type: 'checkbox', name: 'git_tag', checked: true }), h('span', {}, h('b', { text: 'Tag it' }), ' as ', h('code', { text: 'vt-v<version>' }))) : null,
  ], 'Cut release', form => {
    const f = new FormData(form);
    return VT.post('releases', { version: f.get('version'), title: f.get('title'), notes: f.get('notes'),
      git_commit: f.get('git_commit') === 'on', git_tag: f.get('git_tag') === 'on' });
  });
  if (res) {
    const r = res.release;
    VT.toast(res.git_error ? `Released ${r.version}; Git: ${res.git_error}` : `Released ${r.version}${res.commit ? ` · commit ${res.commit}` : ''}${res.tag ? ` · ${res.tag}` : ''}`, !!res.git_error);
    ui.open = r.version; ui.sig = null; ui.gitSig = null;
    VT.changed('releases'); refresh();
  }
}

VT.poll(refresh, 5000);
