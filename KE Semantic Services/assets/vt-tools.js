/* Semantic Services Workbench — tool registry (shared by the shell and the overview page).
   Same shape as the KE Workbench's ke-registry.js. The KE Workbench no longer has an
   "Agents & operations" group (KE Workbench 4.22.0): its agent pages live here, and its
   operations pages live in the Semantic TOM folder. */
window.VT_REGISTRY = {
  version: '2.2.0',   // replaced at runtime by the latest release from the Releases tool
  groups: [
    {
      id: 'operate', label: 'Operate', eyebrow: 'Run the fabric',
      blurb: 'Hand requests to the team, watch every handoff live, and stop or re-run work.',
      tools: [
        { id: 'run-console', code: 'RC', file: 'tools/run-console.html', title: 'Run Console', live: true,
          desc: 'Write a request, attach files or built registry entries, and start a run. Follow it handoff by handoff and stop it if needed.',
          functions: ['Launch', 'Live progress'] },
        { id: 'ops-dashboard', code: 'OD', file: 'tools/ops-dashboard.html', title: 'Operations Dashboard', live: true,
          desc: 'Every run with status, revision cycles and hub rejections; per-agent load; the full handoff timeline, artifacts and logs; re-run and register results.',
          functions: ['Change monitoring', 'Governance workflow'] }
      ]
    },
    {
      id: 'registry', label: 'Registry', eyebrow: 'Agents & services',
      blurb: 'The Virtual Team and the Semantic Services agents and microservices it builds.',
      tools: [
        { id: 'agent-registry', code: 'AR', file: 'tools/agent-registry.html', title: 'Agent Registry', live: true,
          desc: 'Virtual Team agents with versioned prompts, and the Semantic Services catalog — inbound, processing and outbound agents and microservices — with specs, contracts, guardrails, dependencies and every approved build. Build, re-test or extend any entry.',
          functions: ['Artifact versioning', 'Governance workflow', 'Impact visualization'] },
        { id: 'agent-service-map', code: 'AS', file: 'tools/agent-service-map.html', title: 'Agent & Service Map',
          desc: 'The runtime agents of the PEO Sales Advisor (Keel and North Star) as they run in Copilot: agent families, Copilot packages and deployment, each agent\u2019s triggers, tools, guardrails and the SSOT rules, constraints and calcs it applies. Moved from the KE Workbench.',
          functions: ['Impact visualization', 'Artifact versioning'] },
        { id: 'design-intake', code: 'DI', file: 'tools/design-intake.html', title: 'Design Intake', live: true,
          desc: 'Extract the agents, microservices, calculations, rules and constraints a design document specifies; review and approve each one; load components into the Agent Registry and publish the SSOT items and their links as a pre-load for the KE Workbench’s SSOT Rules & Standards Map.',
          functions: ['Governance workflow', 'Artifact versioning', 'Impact visualization'] },
        { id: 'crosswalk', code: 'XW', file: 'tools/crosswalk.html', title: 'SSOT Crosswalk', live: true,
          desc: 'Link every SSOT rule, constraint and calc to the federal, state, county and municipal laws and the ISO, IEEE, W3C and other standards it answers to; each authority held once; publish to the Rules Map and as Turtle.',
          functions: ['Governance workflow', 'Impact visualization', 'Artifact versioning'] }
      ]
    },
    {
      id: 'service-builder', label: 'Service Builder', eyebrow: 'Design-time services',
      blurb: 'Assemble and run the semantic services that change the SKL at design time: proposals, human review, the validation gate and the governed commit.',
      tools: [
        { id: 'mapping-agent-dashboard', code: 'MA', file: 'tools/mapping-agent-dashboard.html', title: 'Mapping Agent Dashboard',
          desc: 'Build a mapping workflow from pipeline stages and domain agents, run it over the demand queue, review every proposal in the human-in-the-loop queue, and watch the validation gate (SHACL, SWRL, PEP), the KGCL commit log and each agent\u2019s circuit breaker and drift. In-browser simulation: not yet connected to the registry or the graph.',
          functions: ['Governance workflow', 'Change monitoring'] }
      ]
    },
    {
      id: 'knowledge', label: 'Knowledge & versions', eyebrow: 'Documents, change log, releases',
      blurb: 'Reference documents under version control, and the release history of the workbench.',
      tools: [
        { id: 'document-library', code: 'DL', file: 'tools/document-library.html', title: 'Document Library', live: true,
          desc: 'Reference documents — the fabric specification, the KE Virtual Team design, standards, release notes — with every version kept. Upload new documents or new versions and read them here.',
          functions: ['Artifact versioning'] },
        { id: 'releases', code: 'RL', file: 'tools/releases.html', title: 'Releases & Versions', live: true,
          desc: 'Unreleased changes from the change log, release history with notes and manifests, cutting a release, and Git status, commit and tag for this folder.',
          functions: ['Artifact versioning', 'Change monitoring'] }
      ]
    },
    {
      id: 'reference', label: 'Reference', eyebrow: 'How the fabric works',
      blurb: 'The contract every handoff follows.',
      tools: [
        { id: 'fabric-reference', code: 'FR', file: 'tools/fabric-reference.html', title: 'Fabric Reference',
          desc: 'Lifecycle state machine, routing matrix, hub guardrails and the handoff JSON schema.',
          functions: [] }
      ]
    }
  ]
};
window.VT_TOOLS = {};
window.VT_REGISTRY.groups.forEach(function (g) { g.tools.forEach(function (t) { t.group = g.id; window.VT_TOOLS[t.id] = t; }); });
