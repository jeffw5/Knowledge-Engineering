/* KE Governance — the sidebar of KE Governance.html.
   Loaded after ../KE Workbench/assets/ke-guide.js and ke-registry.js. Every path here is relative to
   KE Governance.html (this folder's parent, Semantic Governance/).
   - Policy Authoring Point and Rules, Logic & Calcs: the workbench tools, by id; they are defined (title,
     description, file) in ../KE Workbench/assets/ke-registry.js, where the tools live.
   - Reference Docs and Release Notes: files in this folder, defined here. */
(function () {
  var W = window.KE_REGISTRY, T = window.KE_TOOLS, G = window.KE_GUIDE || {};
  var WB = '../KE Workbench/';

  // Workbench registry paths are relative to the workbench folder; make them relative to this page.
  var rel = function (p) { return (!p || /^(\.\.\/|\/|[a-z]+:)/i.test(p)) ? p : WB + p; };
  Object.keys(T).forEach(function (id) { var t = T[id]; t.file = rel(t.file); t.url = rel(t.url); });

  // A workbench group, by id, shown here
  function workbench(id) {
    var g = W.groups.filter(function (x) { return x.id === id; })[0];
    return g ? { id: g.id, label: g.label, eyebrow: g.eyebrow, blurb: g.blurb, tools: g.tools } : null;
  }

  // The newest Semantic Governance guide (named by ke-guide.js), from this folder
  var guide = (G.file || 'docs/Semantic_Governance_v2.4_DRAFT.pdf').split('/').pop();
  var edition = G.edition || '2.4';

  var groups = [
    workbench('pap'),
    workbench('rules'),
    {
      id: 'gov-reference', label: 'Reference Docs', eyebrow: 'Governance Architecture documents',
      blurb: 'The documents that define the Governance Architecture and the standards guide in force.',
      tools: [
        { id: 'governance-reference', code: 'GR', file: 'KE Governance/governance-reference.html', title: 'Governance reference documents',
          desc: 'Every Governance Architecture document with its kind, version and repository path, generated from the SAE (Semantic Ecosystem/build/build_dashboard.py).' },
        // guide.html draws the PDF itself, so it shows in any browser (an embedded PDF stays blank in one with no PDF viewer)
        { id: 'governance-guide', code: 'SG', file: 'KE Governance/guide.html?file=' + encodeURIComponent(guide), title: 'Semantic Governance v' + edition,
          desc: 'The standards guide in force, from this folder: services, architecture and integration, with Part III and §3.5 on policies, rules and the SSOT.' }
      ]
    },
    {
      id: 'gov-releases', label: 'Release Notes', eyebrow: 'Governance Architecture and its tools',
      blurb: 'Versions of the Governance Architecture documents and the changes the SAE requires of it; workbench releases of its tools.',
      tools: [
        { id: 'governance-releases', code: 'GA', file: 'KE Governance/governance-releases.html', title: 'Architecture releases',
          desc: 'Versions of the SSOT Logic Architecture and SSOT Catalog, the update waves that touch them and the required changes from the SAE architecture change list.' },
        { id: 'governance-tool-releases', code: 'GT', file: WB + 'tools/release-notes.html?scope=governance', title: 'Tool releases',
          desc: 'Workbench release notes filtered to the Policy Authoring Point and the Rules, Logic & Calcs tools.' }
      ]
    }
  ].filter(Boolean);

  groups.forEach(function (g) { g.tools.forEach(function (t) { if (!T[t.id]) { t.group = g.id; T[t.id] = t; } }); });
  window.KE_GOV_REGISTRY = { groups: groups };
})();
