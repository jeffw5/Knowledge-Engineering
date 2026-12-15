/* RE Workbench — tool registry (shared by the shell and the overview page).
   Workbench release follows MAJOR.MINOR.PATCH. MAJOR tracks the major version of the
   Requirements Engineering Architecture it implements (REA v1.x → workbench 1.x.x). */
window.KE_REGISTRY = {
  version: '1.5.0',
  released: '2026-12-15',
  architecture: { title: 'Requirements Engineering Architecture', version: '1.0', status: 'Draft', date: 'December 11, 2026' },
  /* Architecture editions. The documents themselves live in the KE Requirements folder (one level up,
     "Requirements Engineering Architecture v<N>.pdf"); proxy.py serves them at /architecture/ and the viewer
     (tools/architecture.html) lists every edition it finds there, newest first. The entries below add status,
     page count and notes, and their docs/ copies are used only when proxy.py is not serving the folder. */
  documents: [
    { version: '1.1', file: 'docs/Requirements_Engineering_Architecture_v1.1.pdf', status: 'Draft', date: '2026-12-12', pages: 28, current: true,
      role: 'Current edition. Supersedes 1.0; the tools do not implement its changes yet.',
      note: 'Version 1.1 supersedes 1.0. The workbench tools are still built to 1.0; switch the edition to read the one they implement.' },
    { version: '1.0', file: 'docs/Requirements_Engineering_Architecture_v1.0.pdf', status: 'Draft', date: '2026-12-11', pages: 19, implemented: true,
      role: 'The edition this workbench release implements.',
      note: 'Version 1.0 is the edition the workbench tools implement. It has been superseded by 1.1.' }
  ],
  releases: [
    { version: '1.5.0', date: '2026-12-15', cls: 'Minor (new capability)', rea: '1.0',
      changes: [
        'The Specification Layer (03 Specify & bind) adds a SysML v2 tab: a live preview of the working model in SysML v2 text, for the whole model or one design element, with copy and download. It is labelled as a preview; publishing still comes only from a frozen baseline.',
        'Measurable bounds render as SysML v2 constraints, as REA v1.1 §6.5 sets out: the subject attribute is typed by its SKL concept on the part that realizes the requirement, the bound is a require constraint with ISQ/SI units, and the requirement IRI is carried as metadata. A bound that cannot be written exactly (an unknown unit, or a prose condition) stays in prose and is flagged, never approximated.',
        'Baseline & Generation uses the same generator (assets/re-sysml.js), so the preview in 03 and the released SysML v2 in 05 cannot drift apart. Released bounds were previously written only as comments inside an empty constraint.'
      ] },
    { version: '1.4.1', date: '2026-12-15', cls: 'Patch (document source)', rea: '1.0',
      changes: [
        'The architecture viewer reads the Requirements Engineering Architecture from the KE Requirements folder, where the documents are kept, not from copies inside the workbench. proxy.py serves that folder at /architecture/ (only files named "Requirements Engineering Architecture v<N>.pdf" or .docx) and lists the editions at /architecture/index.json.',
        'A new edition saved in KE Requirements appears in the viewer, and opens first, without changing the workbench. Each edition also offers its Word source for download.',
        'The copies in docs/ are now only a fallback for when the workbench runs without proxy.py.'
      ] },
    { version: '1.4.0', date: '2026-12-15', cls: 'Minor (tools added)', rea: '1.0',
      changes: [
        'Adds an architecture viewer in the Reference group. It draws the PDF pages itself with a bundled PDF.js (assets/pdfjs), so the architecture shows in every browser, including ones with no built-in PDF viewer, where the tab used to stay blank.',
        'The viewer offers both editions of the architecture: v1.1 (issued 2026-12-12, current) and v1.0 (the edition the tools implement). It adds contents from the PDF outline, page navigation, zoom and download.',
        'Adds a Release notes page in the Reference group, and a sidebar footer with the workbench release, a link to the release notes and a link to the architecture.',
        'Links to a PDF inside the workbench now open in the viewer. Tabs saved by earlier releases for the raw PDF reopen in the viewer.'
      ] },
    { version: '1.3.0', date: '2026-12-11', cls: 'Minor (GraphDB foundation; tool replaced)', rea: '1.0',
      changes: [
        'GraphDB becomes the store of record (§5). Every tool reads and writes the REG repository through one data layer: SPARQL SELECT to read, SPARQL UPDATE of only the changed triples to write, so content added outside the workbench is never overwritten.',
        'Named graphs follow Semantic Architecture v7.1 §6.4: reg/lifecycle, reg/requirements, reg/specification, reg/governance, reg/verification, append-only reg/changes, a pinned reg/skl-snapshot, and a permanent version graph per baseline (for example reg/requirements/1.0.0).',
        'Adds the REG lifecycle ontology (ontology/reg-ontology.ttl): portfolios, initiatives, projects, features and sub-features (pm:); personas, jobs, job steps and desired outcomes (job:); domains, vocabularies, policies, SSOT designations and SKL update requests (gov:); agents and services as design elements (spec:); with SHACL lineage shapes.',
        'SKL-owned concepts (personas and jobs from Personas & Jobs; vocabularies, domains, policies and SSOT from the SKL) are pinned read-only and linked to their source with skos:exactMatch: the REG maps them and never becomes a second SSOT.',
        'Adds REG Explorer, which replaces the static Requirements Lineage Graph: connection and settings, a lineage graph drawn from the REG from strategy to verification, editors for the lifecycle catalog, a SPARQL console with preset lineage queries, and named-graph counts.',
        'Adds proxy.py: serves the workbench and forwards /graphdb/ to GraphDB on the same origin. Without it (for example, opened as an artifact) the workbench runs offline on a browser copy and says so; Reset is disabled while connected.'
      ] },
    { version: '1.2.0', date: '2026-12-11', cls: 'Minor (tool replaced)', rea: '1.0',
      changes: [
        'Replaces the RDSG Authoring Suite with RE Authoring (§6.1, §6.4, §7, §8, §11). The suite had been brought in unchanged, kept its own demo data and never wrote to the REG.',
        'RE Authoring keeps the nine-step flow and writes each requirement into the shared REG model, so the Specification Layer, the Analyzer, Baseline and Trace see it at once.',
        'Step 3 captures the structured requirement form (subject, modality, predicate, object, condition, bound) and generates the statement from it.',
        'Step 4 resolves every term against the pinned SKL snapshot: deprecated terms can be rebound, and missing ones filed as extension requests.',
        'Step 9 runs the eleven checks on the requirement before it is saved. A blocking finding allows Save as draft only; Active is reached only through a baseline.',
        'Revising a Validated or Active requirement raises its minor version and logs a change record.',
        'The Stage 1A model-generation and Stage 1B NLP scoring calls are not carried over: they cannot run inside an artifact. The deterministic quality checks still run in pre-flight.'
      ] },
    { version: '1.1.0', date: '2026-12-11', cls: 'Minor (tool retired)', rea: '1.0',
      changes: [
        'Retires the RE Gateway Console. It was built for an earlier gateway design that came before Requirements Engineering Architecture v1.0.',
        'Its jobs are covered by tools built to REA v1.0: the Consistency & Conflict Analyzer (checks), Baseline & Generation (released baselines) and Trace & Verification (verified release).',
        'Removes the console link card from the RDSG Authoring Suite overview; no other change to that suite.',
        'Tabs saved in the browser for a retired tool are no longer reopened.'
      ] },
    { version: '1.0.0', date: '2026-12-11', cls: 'Major (first release)', rea: '1.0',
      changes: [
        'First release of the RE Workbench, built to Requirements Engineering Architecture v1.0 (Draft, 2026-12-11).',
        'Brings in the RDSG Authoring Suite (nine-step elicitation), the Requirements Lineage Graph and the RE Gateway Console unchanged, opened as workbench tabs.',
        'Adds the Specification Layer (§6, §7): requirements in structured form, SKL binding, design elements, interfaces, and the [A] FR→DP and [B] DP→PV matrices.',
        'Adds the Consistency & Conflict Analyzer (§8): the eleven checks of REA Table 8, mapped to the RDSG shape or rule that performs each, with blocking and advisory findings and recorded fixes.',
        'Adds Baseline & Generation (§9): immutable, versioned baselines gated on zero blocking findings, and generated SysML v2 text, OSLC RM/QM Turtle, JSON-LD build packets and readable specifications.',
        'Adds Trace & Verification (§10, §12): the KE Virtual Team build-packet cycle, VerificationResults as oslc_qm:TestResult, and L1–L4 trace closure.',
        'Adds Governance & Roadmap (§11, §13, §14): services and roles, the five phases and four gates, the RE-D1 to RE-D9 decision register, and the change log.',
        'Shared sample model (Enterprise Risk Assessment, FR-RISK-001 to FR-RISK-007) seeded with nine deliberate defects so every check can be exercised.'
      ] }
  ],
  groups: [
    {
      id: 'reg', label: 'REG & lifecycle', eyebrow: 'GraphDB · §5, §6, §7',
      blurb: 'The graph every tool works on: connection, the lifecycle catalog from portfolio to service, lineage and SPARQL.',
      tools: [
        { id: 'explorer', code: 'RX', file: 'tools/reg-explorer.html', title: 'REG Explorer', isNew: true,
          desc: 'GraphDB connection and named graphs; portfolios, initiatives, projects, features, personas, jobs, steps, outcomes, policies, vocabularies, SSOT and agents and services; lineage from strategy to verification; and a SPARQL console.',
          functions: ['Trace service', 'Analysis service'], std: ['5', '6', '7'] }
      ]
    },
    {
      id: 'author', label: 'Elicit & author', eyebrow: 'Authoring service · §6.1, §6.4, §7',
      blurb: 'Author requirements from need and outcome to design parameter, bound to the SKL and checked before submit.',
      tools: [
        { id: 'authoring', code: 'AU', file: 'tools/re-authoring.html', title: 'RE Authoring', isNew: true,
          desc: 'The nine RDSG steps rebuilt on the REG: stakeholder need, STPA pre-analysis, the structured statement, SKL binding with extension requests, attributes, decomposition, acceptance criteria, design parameters, and a pre-flight run of the baseline checks before submit.',
          functions: ['Authoring service'], std: ['6.1', '6.4', '7', '8', '11'] }
      ]
    },
    {
      id: 'specify', label: 'Specify & bind', eyebrow: 'REG ontology · §6–7',
      blurb: 'Extend requirements into design: structured form, SKL binding, design elements, interfaces and the design matrices.',
      tools: [
        { id: 'spec-layer', code: 'SL', file: 'tools/spec-layer.html', title: 'Specification Layer', isNew: true,
          desc: 'Requirements in structured form bound to SKL concepts, design elements and SKL-typed interfaces, the [A] FR→DP and [B] DP→PV matrices with coupling highlighted, and a live SysML v2 preview with measurable bounds as constraints (REA v1.1 §6.5). Edit matrix cells and bindings in place.',
          functions: ['Authoring service'], std: ['6.2', '6.3', '6.4', '7'] }
      ]
    },
    {
      id: 'assure', label: 'Assure', eyebrow: 'Consistency & containment · §8, §10',
      blurb: 'Find conflicts, overlaps and gaps before a baseline exists, and fix them with a recorded change.',
      tools: [
        { id: 'consistency', code: 'CC', file: 'tools/consistency.html', title: 'Consistency & Conflict Analyzer', isNew: true,
          desc: 'Runs the eleven checks of REA §8 over the REG model. Deterministic checks block the baseline; model-assisted checks advise. Each finding is a req:RequirementsFinding with its RDSG mechanism and a fix you can apply.',
          functions: ['Validation service', 'Analysis service'], std: ['8', '10'] }
      ]
    },
    {
      id: 'generate', label: 'Baseline & generate', eyebrow: 'Specification pipeline · §9, §12',
      blurb: 'Freeze an approved baseline, generate the specifications and build packets, and close the trace.',
      tools: [
        { id: 'baseline', code: 'BG', file: 'tools/baseline.html', title: 'Baseline & Generation', isNew: true,
          desc: 'Freeze an immutable, versioned baseline once no blocking finding is open. Generate SysML v2 text, OSLC RM/QM Turtle, a JSON-LD build packet and a readable specification per design element, and compare baselines.',
          functions: ['Baseline service', 'Generation service'], std: ['9', '11'] },
        { id: 'trace', code: 'TV', file: 'tools/trace.html', title: 'Trace & Verification', isNew: true,
          desc: 'The KE Virtual Team cycle for each design element: request, receive, build, verify, close the trace. Record VerificationResults and see L1–L4 trace closure from need to result.',
          functions: ['Trace service'], std: ['10', '12'] }
      ]
    },
    {
      id: 'govern', label: 'Govern & operate', eyebrow: 'Services & roadmap · §11–14',
      blurb: 'Who does what, where the pilot stands, and which decisions are still open.',
      tools: [
        { id: 'governance', code: 'GV', file: 'tools/governance.html', title: 'Governance & Roadmap', isNew: true,
          desc: 'Six semantic services and their callers, persona roles, the five phases and four pass-or-fail gates, the RE-D1 to RE-D9 decision register, and every change record.',
          functions: ['Baseline service'], std: ['11', '13', '14'] }
      ]
    },
    {
      id: 'reference', label: 'Reference', eyebrow: 'Architecture',
      blurb: 'The architecture this workbench implements, and what changed in each release.',
      tools: [
        { id: 'rea-pdf', code: 'RA', file: 'tools/architecture.html', title: 'Requirements Engineering Architecture', isNew: true,
          desc: 'The architecture in a viewer that works in any browser: v1.1 (current, 28 pages) and v1.0 (the edition the tools implement, 19 pages), with contents, page navigation, zoom and download.',
          functions: [], std: [] },
        { id: 'release-notes', code: 'RN', file: 'tools/release-notes.html', title: 'Release Notes', isNew: true,
          desc: 'Every workbench release, newest first, with its class and the architecture version it implements; the architecture editions; and the versioning rules.',
          functions: [], std: [] }
      ]
    }
  ]
};
window.KE_TOOLS = {};
window.KE_REGISTRY.groups.forEach(function (g) { g.tools.forEach(function (t) { t.group = g.id; window.KE_TOOLS[t.id] = t; }); });
