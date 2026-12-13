'use strict';
const { h } = VT;
const $ = s => document.querySelector(s);
$('#ver').textContent = window.VT_REGISTRY.version;

// Lifecycle strip
const FLOW = [['ROUTED', 'ROUTER_AGENT', 'Router dispatches'], ['IN_TEST', 'BUILDER_AGENT', 'Builder hands to Tester'],
  ['NEEDS_REVISION', 'TESTER_AGENT', 'or back to Builder'], ['MAINTENANCE_TUNING', 'TESTER_AGENT', 'or prompt drift'],
  ['APPROVED', 'TESTER_AGENT', 'only the Tester approves']];
$('#flow').replaceChildren(...FLOW.flatMap(([s, a, t], i) => [
  i ? h('span', { class: 'arrow', text: i === 3 ? '·' : '→' }) : null,
  h('div', { class: 'fstep', dataset: { agent: a } }, VT.state(s), h('span', { class: 'sub', text: t }))]).filter(Boolean));

// Tool groups (same structure as the KE Workbench overview)
$('#groups').replaceChildren(...window.VT_REGISTRY.groups.map(g => h('div', { class: 'group card' },
  h('div', { class: 'group-h' }, h('span', { class: 't', text: g.label }), h('span', { class: 'b', text: g.blurb })),
  h('div', { class: 'tools' }, g.tools.map(t => h('button', { class: 'tool', onclick: () => openTool(t) },
    h('span', { class: 'code', text: t.code }),
    h('span', { class: 'tn' }, t.title, t.live ? h('span', { class: 'chip live', text: 'live' }) : null),
    h('span', { class: 'td', text: t.desc }),
    t.functions.length ? h('span', { class: 'chips' }, t.functions.map(f => h('span', { class: 'chip', text: f }))) : null))))));
function openTool(t) {
  try { if (window.top !== window && window.top.KE_SHELL) { window.top.postMessage({ type: 'ke-open', tool: t.id }, location.origin); return; } } catch (e) {}
  location.href = '../' + t.file;
}

function cell(k, v, s, cls) {
  return h('div', { class: 'cellx' }, h('div', { class: 'k', text: k }), h('div', { class: `v ${cls || ''}`, text: v ?? '—' }), h('div', { class: 's', text: s }));
}
async function refresh() {
  const [st, ov, agents, rel, lib] = await Promise.all([VT.get('status'), VT.get('overview'), VT.get('agents'), VT.get('releases'), VT.get('library')]);
  $('#ver').textContent = st.release || window.VT_REGISTRY.version;
  const t = ov.totals;
  const patches = agents.reduce((n, a) => n + a.pending_patches, 0);
  const ready = st.environment.ready;
  $('#band').replaceChildren(
    h('div', { class: 'cellx wide' }, h('div', { class: 'k', text: 'Fabric' }),
      h('div', { class: `conn ${ready ? 'ok' : ''}` }, h('span', { class: 'cdot' }), h('span', { text: ready ? 'Ready to run' : 'Needs setup' })),
      h('div', { class: 's', text: ready ? `${st.settings.model} · max ${st.settings.max_steps} steps` : st.environment.problems[0] })),
    cell('Active runs', st.active_runs.length, 'right now', st.active_runs.length ? 'acc' : ''),
    cell('Approved runs', t.approved, `of ${t.runs}`, 'ok'),
    cell('Semantic Services', t.components, `${t.components_planned} planned · ${t.components_deployed} deployed`),
    cell('Prompt patches', patches, 'waiting for review', patches ? 'warn' : ''),
    cell('Documents', lib.docs.length, `${lib.docs.reduce((n, d) => n + d.versions.length, 0)} versions kept`),
    cell('Unreleased', rel.unreleased.length, `changes since ${rel.current ? rel.current.version : 'start'}`, rel.unreleased.length ? 'warn' : ''));
  $('#setup').replaceChildren(ready ? '' : h('section', {}, h('div', { class: 'callout warn' },
    h('b', { text: 'Before the first real run: ' }), st.environment.problems.join(' '),
    ' Everything else (browsing runs, editing prompts, the registry) works now.')));
  $('#foot').textContent = `Home folder ${st.home}`;
}
VT.poll(refresh, 5000);
