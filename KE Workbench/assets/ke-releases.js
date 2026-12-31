/* KE Workbench — release history (newest first). Shown on the Release Notes page.
   Add a new entry at the top for every release and bump `version` in ke-registry.js to match. */
window.KE_RELEASES = [
  {
    version: '4.22.0', date: '2026-12-30', title: 'Agents & operations group retired',
    groups: [
      { kind: 'changed', items: [
        'The Agents & operations group leaves the workbench. Its agent pages belong to the Semantic Services Workbench and its operations pages to the Target Operating Model (Semantic TOM folder), so each page now lives with the architecture that owns it.',
        'Mapping Agent Dashboard: use the Semantic Services Workbench copy (Service Builder). The two copies differed only in this workbench\'s theme adapter.',
        'Agent & Service Map: moved to the Semantic Services Workbench, Registry group.',
        'Operations Dashboard: moved to Semantic TOM/tools/operations-dashboard.html as Knowledge Model Operations, opened from the TOM Working Demo 1.6. With GraphDB on it reads the KE Workbench writer stream in audit-sae (SAE Metrology Architecture, section 8) when that repository exists, and the change-log graph until then. The snapshot is still built here (ingest/build_ops_snapshot.py, data/ops/).',
        'PLM Lifecycle Dashboard: moved to Semantic TOM/tools/plm-lifecycle-dashboard.html, opened from the TOM Working Demo 1.6 as Product PLM.',
        'Overview: the section 1.3 functions and the E.3 checklist no longer link to the moved pages; the R2RML check names the Mapping Agent Dashboard in the Semantic Services Workbench.'
      ]}
    ]
  },
  {
    version: '4.21.1', date: '2026-12-29', title: 'Policy Authoring Point: every standard by category, with controls',
    groups: [
      { kind: 'added', items: [
        'The policy list is now exhaustive: the policy registry, every standard in the Semantic Governance scheme (ISO and IEEE, including the parts of each series), and every standard and policy the SSOT Rules, Logic & Calcs registry implements (its Policies implemented tab). Registry match patterns join them, so each policy appears once; entries not yet in the policy registry are marked SG (Semantic Governance standard) or RS (rules registry) and can be given a lifecycle and lines of authority like any other.',
        'Categories lead the page: three panels (standards and frameworks, laws and regulations, internal policies and agreements) with a chip for each category and its count. ISO/IEC 27000 family comes first. Categories follow the rules registry families, then the Semantic Governance groups, then the policy kind. A Source filter shows the policy registry, Semantic Governance standards, the rules registry, or only policies with controls.',
        'Controls tab: ISO/IEC 27001 Annex A, ISO/IEC 42001 Annex A and clauses 4–10 (ISO 9001, 27001, 42001), each control with how the SSOT supports it and the SSOT items that enforce it, read from the rules registry and from citations in the items\' own text. A filter shows only the controls nothing enforces.',
        'A policy\'s record shows its Semantic Governance details (designation, publication status, scope, why it matters), what it requires and the SSOT items that implement it, and, for ISO/IEC 27001, 27002, 42001 and ISO 9001, its control set with the enforcing items. The table adds a Controls column.'
      ]},
      { kind: 'changed', items: [
        'Policies and Authorities are laid out as registers. The filters sit in one row above a full-width table, grouped by kind. Policies show jurisdiction, status, effective dates, who issued, enforces and owns each one, and how many SSOT items derive from it; authorities show jurisdiction, membership and how many policies each issues, enforces and owns. Missing lines of authority are flagged in the table.',
        'Choosing a row opens the record beside the table, which drops its authority columns to make room; on a narrow window it opens over the table. Close it with the × button, by choosing the row again, or with Esc. Rows can be moved through with the arrow keys and opened with Enter.'
      ]}
    ]
  },
  {
    version: '4.21.0', date: '2026-12-29', title: 'Customer 360 moves to the RE Workbench',
    groups: [
      { kind: 'changed', items: [
        'The Customer 360 group leaves the workbench: Appreciative Inquiry, Persona Models, PEO Job Study (with the PEO Outcome Benchmark pages), PEO Outcome Review, PEO Outcome Playbook, Demand Gateway and the legacy Sales Advisor Personas. They are now pages of the RE Workbench (KE Requirements/RE Workbench, release 2.6.0), where they read and write the GraphDB repositories and graphs set out in the Requirements Engineering Architecture 2.1, section 12.11: the model in value-kb, instance data in instances-customer-360.',
        'The retired pages are in _to_delete/customer-360/ until they are deleted. The Customer 360 data layer (assets/c360-data.js, c360-review-store.js, c360.css) and data/c360/ stay here, because the PEO Service Map, the operations snapshot and the ingestion configuration read them.',
        'The overview no longer links Persona Models from the alternate and persona labels check.'
      ]}
    ]
  },
  {
    version: '4.20.0', date: '2026-12-15', title: 'One repository server',
    groups: [
      { kind: 'changed', items: [
        'The workbench runs from the repository server at the top of the Knowledge-Engineering folder: start.command (or python3 serve.py) serves the whole repository at http://localhost:3000/ with the same layout as the website, forwards /graphdb/* to GraphDB and answers /api/ingest/*. The workbench is at http://localhost:3000/KE%20Workbench/, KE Governance at /Semantic%20Governance/KE%20Governance.html, the RE Workbench at /KE%20Requirements/RE%20Workbench/. KE_ROOT, GRAPHDB_URL and PORT set the folder, GraphDB and port.',
        'Every link between pages is relative to the repository, so pages work the same from disk, through the server and on the website. Messages that said to run proxy.py and open localhost:3000 now point to the repository server.',
        'proxy.py and start-workbench.command in this folder still run the workbench on its own, as before; they will be retired once the repository server has been checked.'
      ]}
    ]
  },
  {
    version: '4.19.0', date: '2026-12-15', title: 'KE Governance',
    groups: [
      { kind: 'new', items: [
        'KE Governance (Semantic Governance/KE Governance.html; open http://localhost:3000/Semantic%20Governance/KE%20Governance.html through the repository server): the Governance Architecture (Policy & SSOT) in its own shell, in the workbench look, with the same GraphDB connection, settings and theme. Its navigator: Overview; 01 Policy Authoring Point; 02 Rules, Logic & Calcs; 03 Reference Docs; 04 Release Notes.',
        'Overview (Semantic Governance/KE Governance/governance-overview.html): the Governance page of the SAE Dashboard: what the architecture owns, its states on the meta-lifecycle, adopting the SAE, required changes, decisions, versions and reference documents. Its Policy Authoring Point and SSOT (Rules, Logic, & Calcs) buttons open those tools as tabs.',
        'Reference Docs: Governance reference documents (KE Governance/governance-reference.html) lists the SSOT Logic Architecture, SSOT Catalog, earlier issues and companion tools with their current versions; Semantic Governance opens the newest edition of the guide (v2.4 Draft today, named by assets/ke-guide.js) from the Semantic Governance folder.',
        'KE Governance\u2019s sidebar is its own file, Semantic Governance/KE Governance/governance-registry.js, with paths relative to KE Governance.html: the Reference Docs and Release Notes entries are defined there; the Policy Authoring Point and Rules, Logic & Calcs tools are listed by id and stay defined in assets/ke-registry.js, where the tools live.',
        'Release Notes: Architecture releases (KE Governance/governance-releases.html) gives the document versions, the SAE update waves that issued them and the required changes from the SAE architecture change list; Tool releases (tools/release-notes.html?scope=governance) shows only the workbench release items about the Policy Authoring Point and the Rules, Logic & Calcs tools.',
        'The Overview, Reference Docs and Architecture releases pages are generated with the SAE Dashboard: from Semantic Ecosystem/build run build_dashboard.py with --governance "../../Semantic Governance".',
        'KE Governance refers to the workbench by relative paths (../KE Workbench/). Run locally through the repository server (serve.py / start.command at the top of the Knowledge-Engineering folder), it shares the workbench origin: its tools, settings, theme and GraphDB connection.'
      ]},
      { kind: 'changed', items: [
        'KE Workbench: the Policy Authoring Point and Rules, Logic & Calcs sections move to KE Governance and leave the workbench navigator and overview; the tools themselves, their addresses, data and deep links are unchanged, and links from other tools still open them as workbench tabs. Reference gains a KE Governance link.',
        'KE Workbench/index.html and Semantic Governance/KE Governance.html are the same shell, set by the KE_APP block at the top of each (name, overview page, folders, and for KE Governance its own sidebar registry). A workbench registry group with shell: \'governance\' is left out of the workbench navigator. Each keeps its own open tabs.'
      ]}
    ]
  },
  {
    version: '4.18.0', date: '2026-12-15', title: 'A defined taxonomy of measures',
    groups: [
      { kind: 'new', items: [
        'Measure taxonomy 0.1.0 (data/governance-classification/taxonomy-measure-0.1.0.ttl, graph taxonomy/measure/): 35 measures in 7 families (advisor persona, advisor value, advisor integrity, KEEL quality, governance, program, enterprise). Each concept has its own label, the published metric name as its notation (for example advisor.persona.time_to_useful_answer), a definition, and its unit, grain and the calculation that computes it.',
        'Classification ontology 0.4.0 adds measure defined by (a sub-relation of classified by) and the measure definition mapping. Mapping 0.3.0 names, for each published calculation, the measure concept it computes.',
        'The classify step relates every measure (MSR-nnn) to its measure concept and labels it from the taxonomy, so measures no longer borrow the calculation\u2019s name. Rules Registry chips and the SKOS page show the Measure taxonomy.',
        'Shapes 0.4.0 and the classify checks warn when a measure has no measure definition.'
      ]},
      { kind: 'note', items: [
        'Measure type (KPI, KRI, SLI and so on, in the core measure taxonomy) is not yet assigned to the 35 measures; measure owners need to decide it.'
      ]}
    ]
  },
  {
    version: '4.17.1', date: '2026-12-15', title: 'SSOT Rules, Logic & Calcs Registry',
    groups: [ { kind: 'changed', items: [
      'The SSOT Rules & Standards Map is renamed SSOT Rules, Logic & Calcs Registry, so it no longer reads as a second compliance map. Its Standards & policies tab is now Policies implemented — the SSOT side of the mapping — and points to the Policy Authoring Point for managing policies. Page address, data graph (ssot/rules-map/) and deep links are unchanged.'
    ] } ]
  },
  {
    version: '4.17.0', date: '2026-12-15', title: 'Policy Authoring Point; Rules, Logic & Calcs',
    groups: [
      { kind: 'new', items: [
        'Policy Authoring Point (new section and tool, tools/policy-authoring.html): the 247 policies in the SKL grouped by SKL kind, with lifecycle status (core Draft … Retired), effective from and until, jurisdiction, edition, and lines of authority — issued by, enforced by, owned by — that can be added or removed; the 87 authorities with their kind, jurisdiction, committee membership and what they issue, enforce and own, and new authorities; gaps ranked by how many SSOT items derive from the policy (no owner 240, no issuer 44, law or regulation with no enforcer 89, no status 247, superseded but still derived from, nothing derives from it); the planned ingestion sources (federal and state registers, legislatures, local codes, standards catalogues, the internal policy repository), none built yet.',
        'Policy-to-policy mapping, separate from how SSOT artifacts map to policies: core relations ontology 0.2.0 adds implements policy, issued under, amends, supersedes, preempts, part of policy (each with its inverse), aligns with and conflicts with (symmetric), all under related policy, plus effective from and effective until. Seeded only from stated data: 22 implements (peo-es organizational policies → the laws they derive from), 6 supersedes and 14 part of (ke-scheme replaces / isPartOf), 5 issued under (regulations whose title names their statute).',
        'Policy governance graph (resource/policy-governance/): everything the Policy Authoring Point writes — status, dates, added authorities and lines of authority, mappings — kept apart from the registries and the SKL ontologies, each change with a change record; loaded once from data/policy-authoring/policy-governance-seed-0.1.0.ttl, then GraphDB is the store of record (Export downloads it as Turtle).'
      ] },
      { kind: 'changed', items: [
        'Workbench navigation: new Policy Authoring Point section holding the Policy Authoring Point and the Standards & Compliance Map and guide; Rules & logic is renamed Rules, Logic & Calcs.',
        'SSOT Editor › Lifecycle & Governance lists the register (and the sample artifacts); policies are managed in the Policy Authoring Point.',
        'Authority registry 0.1.1 labels the Insperity organization.',
        'Shared pickers (assets/ke-relations.js) accept items that bring their own groups and colours, so policies and authorities are grouped by kind.'
      ] }
    ]
  },
  {
    version: '4.16.0', date: '2026-12-15', title: 'SSOT Editor: Lifecycle & Governance lists the register and the policies, with SKL labels',
    groups: [ { kind: 'changed', items: [
      'Lifecycle & Governance now lists the 351 items of the SSOT register and the 247 policies in the SKL instead of the editor’s 41 sample artifacts (still available as “Sample artifacts”), grouped by their SKL kind (business rule, constraint, calculation; statute, regulation, international standard, internal standard, organizational policy …), with search and filters for kind and status.',
      'Status labels and definitions come from the SKL (core:Draft, Candidate, Released, Deprecated, Retired). A register record is Released when it is in the SSOT register and a Candidate when it is a proposal awaiting Semantic Governance Council review (142 Released, 209 Candidate); an open change request shows its own state (Draft, Candidate, Approved, Rejected) beside it.',
      'A register item shows its SKL classification, version, the stage-by-stage governance and its real audit trail from the change log (drafted, submitted, approved or rejected, released). A policy shows its SKL kind, jurisdiction, lines of authority (issued by, enforced by, owned by, with each authority’s kind), edition for published standards and the register items that derive from it; the SKL does not record a governance status for policies yet, and a missing owner is flagged.'
    ] } ]
  },
  {
    version: '4.15.0', date: '2026-12-15', title: 'Policies and their authorities; Relations Editor',
    groups: [
      { kind: 'new', items: [
        'Laws and regulations derive from the Policy concept: the core policy taxonomy (0.2.0) has Policy as the top concept over legal norm sources, standards, organizational policies, guidelines, procedures and contractual instruments, formalized by core:policy. Norm (obligation, permission, prohibition, right) stays a separate branch.',
        'Authorities derive from the Party concept: the core party taxonomy (0.2.0) adds Authority, with external authorities (legislature, government agency, court, standards body) and internal authorities (governance body, policy owner). Change record 2026-12-15T180000Z; the 0.1.0 files are in KE Baseline/Archive Baseline Core v0.1/pre-policy-party-2026-12-15/.',
        'Core relations ontology (ontology/core-relations/): issued by, enforced by and owned by, with inverses, between a policy and a party; pes:enforcedBy is a sub-property of enforced by.',
        'Authority registry (resource/authority/): 66 legislatures, agencies, standards bodies and committees, governance bodies and policy owners, plus the 20 peo-es agencies and Insperity, each classified by has party kind; committees are members of their parent body.',
        'Policy registry (resource/policy/, renamed from the governance authority registry): 145 of the 190 policies that artifacts derive from now name their issuer, all 7 peo-es organizational policies name their owner, and enforcement reuses the 43 peo-es enforced-by links.',
        'Checks: every issuer, enforcer and owner is an authority and every owner is internal (Violations, all pass); policies with no issuer (45), laws and regulations with no enforcing authority (87) and policies with no internal owner (183) are reported as Warnings — the lines of ownership still to assign.',
        'Relations Editor (tools/relations-editor.html): all 407 relations in GraphDB, colour-coded by source; filters for source, kind, OWL characteristics, domain and range (optionally with superclasses) and quality (no definition, unused, no parent, no domain or range, inverse, declared twice, deprecated, editable); table or sub-property hierarchy; detail with usage examples; edit label, definition, domain, range, super-properties, inverse, characteristics and deprecation of the organization’s own relations, saved to GraphDB with a change record; declare new relations; download an ontology graph as Turtle.',
        'Searchable pull-downs for building ontologies (assets/ke-relations.js): type-ahead over every relation or class, grouped and colour-coded by source with family chips, domain → range under each relation, and the candidates whose domain and range fit listed first.'
      ] },
      { kind: 'changed', items: [
        'Model Editor (Ontology): the relation picker now also offers every object property in the SKL (grouped by source), shows each relation’s colour, qualified name and domain → range, and searches definitions too.',
        'Core classification ontology 0.3.0 adds has party kind; governance artifact shapes 0.3.0 add the lines-of-authority shapes.'
      ] }
    ]
  },
  {
    version: '4.14.0', date: '2026-12-15', title: 'SSOT Editor: the SKOS Vocabulary page reads the SKL',
    groups: [
      { kind: 'changed', items: [
        'SKOS Vocabulary now reads every concept scheme in GraphDB (88 schemes, 3,215 concepts) instead of the editor’s 18-term sample vocabulary. Schemes the register uses come first, with how many of their concepts are used (for example Rule domain taxonomy, Jurisdiction taxonomy, the KE governance scheme); the rest follow. The tree shows broader/narrower with notations and, for each concept, how many register items are related to it or to a narrower concept.',
        'Concept details show every property from the SKL (prefLabel, altLabel, notation, definition, scheme, broader, narrower, related and cross-scheme matches, plus any other properties), the graph it comes from, and the register items that use it; click an item to open it.',
        'Search finds concepts by label or notation across all schemes.'
      ] },
      { kind: 'new', items: [
        'Only concepts used by my Rules, Constraints & Logic filter: a toggle, off by default, that narrows the schemes, tree, search and counts to the items your current filters on the Rules, Constraints & Logic page select (kind, domain, rule type, lifecycle, status and search). Usage follows the SKL classification, so it updates after every save.'
      ] }
    ]
  },
  {
    version: '4.13.1', date: '2026-12-15', title: 'SSOT Editor: readable fields in dark mode',
    groups: [ { kind: 'fixed', items: [
      'SSOT Editor in dark mode: inputs, selects, text areas, the search box and the panels that hold them (field groups, dialogs, the editor footer, chips) kept a white background, so their light text was close to invisible (contrast 1.2:1). They now use dark field colours with a visible border, focus ring and placeholder; read-only fields are marked with a dashed border. The lowest text contrast in the editor is now 6.1:1. Light mode is unchanged.'
    ] } ]
  },
  {
    version: '4.13.0', date: '2026-12-15', title: 'Clauses & controls view: ISO 9001, ISO/IEC 27001 and ISO/IEC 42001 in one place',
    groups: [
      { kind: 'new', items: [
        'SSOT Rules & Standards Map: the ISO/IEC 27001 Annex A tab becomes Clauses & controls, with three views. Clauses 4–10 shows the Harmonized Structure clauses shared by ISO 9001:2026, ISO/IEC 27001:2022 and ISO/IEC 42001:2023, a column for each standard noting the clauses it adds, and the artifacts citing each clause. ISO/IEC 27001 Annex A keeps the advisor control list and adds the artifacts and controls cited in rule text. ISO/IEC 42001 Annex A lists the 38 controls by objective with the artifacts that cite the control or its objective.',
        'Mappings come from citations in the artifacts’ own text (for example “ISO/IEC 42001 A.4, A.6”, “ISO/IEC 27001 §9.1”, ranges such as “A.5.19–A.5.23”), so a citation added in the SSOT Editor appears on the next load. A gaps filter shows clauses and controls nothing cites: today 14 ISO/IEC 42001 controls (A.2 AI policy, A.5 impact assessment, A.8 information for interested parties, A.10 third parties) and 18 of the 21 clauses.',
        'The clause and control lists are a new GraphDB graph, ssot/rules-map/MSS, seeded from data/ssot-tools/rules-map/MSS.nt (titles only; no ISO requirement text).'
      ] }
    ]
  },
  {
    version: '4.12.0', date: '2026-12-15', title: 'AI governance, AI security and quality management standards added to the governance scheme',
    groups: [
      { kind: 'new', items: [
        'Governance scheme 0.4.0 adds ISO 9001:2026 (new group: Quality management systems), ISO/IEC 23894:2023 (AI risk management) and ISO/IEC 27090:2026 (AI security), and a new top concept, IEEE standards for AI governance and ethics: IEEE 2863-2026, IEEE 7000-2021, IEEE 7001-2021 and IEEE 7007-2021. ISO/IEC 42001, ISO/IEC 42005 and the ISO/IEC 21838 series were already in the scheme and are unchanged.',
        'Each new standard is linked to the lifecycle stages it guides (ke:guidedBy): IEEE 2863 and 7000 to Scope; IEEE 7007 to Formalize; ISO/IEC 23894, ISO/IEC 27090 and IEEE 7001 to Operate; ISO 9001 to Change.',
        'All seven are classified in the SKL as international standards and appear in the Standards & Compliance Map (397 nodes, 1,092 links).'
      ] },
      { kind: 'changed', items: [
        'Governance authority registry 0.2.0: ISO/IEC 23894 now reuses the scheme standard instead of a separate authority, and match patterns were added for the new standards, so any SSOT rule, constraint, calc or measure that cites them derives from them on the next rebuild.'
      ] }
    ]
  },
  {
    version: '4.11.0', date: '2026-12-15', title: 'Rules, constraints, logic, calculations and measures mapped to their authorities and jurisdictions',
    groups: [
      { kind: 'new', items: [
        'Every rule, constraint, logic rule, calculation and measure is related to the regulations, statutes, standards, internal standards and policies it derives from (ccl:derivesFrom), and to where it applies: a jurisdiction (ccl:appliesInJurisdiction), a jurisdiction level where it varies by state or locality (ccl:appliesAtJurisdictionLevel) and, where the rule text says so, a location type such as worksite or remote work location (ccl:appliesAtLocationType).',
        'Governance authority registry (resource/governance-authority/): 163 authorities, each classified by kind and jurisdiction. Existing peo-es laws, ke-scheme standards and PEO standards are reused, not duplicated; each carries reviewable match patterns that identify it in SSOT source text.',
        'Jurisdiction taxonomy (taxonomy/jurisdiction/): Any jurisdiction (system-wide), the United States, 14 states and 7 local jurisdictions, each with its level from the core location taxonomy and matched to the peo-es jurisdiction where one exists.',
        'Derivation chains in the mapping: a peo-es policy derives from the laws behind its requirements; a business rule from its policy and laws; calculations and logic from the rules that use them; every artifact applies in the jurisdictions of what it derives from; a measure inherits everything from its calculation.',
        'Verification adds Violation checks (whatever an artifact derives from is itself classified; every jurisdiction and location is a concept) and Warnings (no authority, no jurisdiction). All pass on value-kb; the rebuild takes about 2 seconds in GraphDB.'
      ] },
      { kind: 'changed', items: [
        'SSOT Rules & Standards Map: the In the SKL row adds Jurisdiction, Level, Location and Derives from; the SKL concept filter adds the jurisdiction and location taxonomies and every authority, so a register can be filtered by, for example, California (including San Francisco and Los Angeles), State jurisdiction, Worksite, the FLSA, HIPAA or ISO/IEC 27001.',
        'Core classification ontology, SSOT classification mapping and governance artifact shapes move to 0.2.0; classify_governance.py reloads an asset whose file version is newer than the one in GraphDB.'
      ] }
    ]
  },
  {
    version: '4.10.0', date: '2026-12-15', title: 'Governed artifacts identified by relations to SKL concepts',
    groups: [
      { kind: 'new', items: [
        'Policies, standards, guidelines, rules, constraints, logic, calculations and measures are now identified in the SKL by their relations to governed concepts, never by an attribute value or an rdf:type: ccl:hasArtifactKind (what it is), ccl:hasDeonticModality (obligation, prohibition, permission), ccl:hasRuleForm (threshold, timing, derivation, guardrail, kind of calculation) and ccl:aboutSubject (rule domain). The relations live in the graph https://www.insperity.com/resource/governance-artifact/.',
        'Measures are built from calculations: every published calculation publishes a measure (MSR-nnn) related to it by ccl:calculatedBy, and to the metric rules that define how it counts by ccl:definedBy. 35 measures today.',
        'Four governed assets, loaded once by python3 ingest/classify_governance.py: the core classification ontology (ontology/core-classification/), the rule domain taxonomy (taxonomy/rule-domain/, 23 domains and 166 sub-categories), the SSOT classification mapping (mapping/ssot-classification/: which stored value stands for which concept) and SHACL shapes (shapes/governance-artifact/).',
        'assets/ke-classify.ru rebuilds the instance graph from the SSOT store and the mapping alone; the workbench runs it after every SSOT Editor save, and peo_ssot_load.py, ssot_tools_load.py and classify_governance.py run it after they load. A new stored value is classified by adding a mapping, never by changing code.'
      ] },
      { kind: 'changed', items: [
        'Standards & Compliance Map: policies, business rules, calculations, logic rules, laws and standards are selected through their SKL classification (hasArtifactKind closed over skos:broader) instead of their rdf:type. The map shows the same 388 nodes and 1,076 links; the source line reports how many were found through the SKL, and says how to fix it when the classification is missing.',
        'SSOT Rules & Standards Map: every rule, constraint and calculation shows an In the SKL row with its kind, norm, form, subject and measure links, and each register has an SKL concept filter (a concept or anything narrower, e.g. Obligation, Payroll & Tax, Threshold rule). Which view an ID opens in comes from its SKL kind, no longer from its ID prefix.',
        'SSOT Editor: saving the register rebuilds the SKL classification and reports it in the banner.'
      ] }
    ]
  },
  {
    version: '4.9.1', date: '2026-12-06', title: 'Semantic Architecture v7.1: phased adoption roadmap with IT',
    groups: [
      { kind: 'changed', items: [
        'Semantic Architecture v7.1 (master page, PDF, Walkthrough and Explorer) adds section 16.25, a phased adoption roadmap proposed to IT. Governed metrics move first: the fabric runs the compiled metric SQL against the semantic views while Cortex Agents keep serving everything else. Both paths run side by side and are measured on latency, first-pass yield, cost per resolved conversation and gold-set agreement. At each gate (F1 to F4) IT decides per question type whether it moves; exploratory analysis stays on Cortex Agents. Figure 27, decision D49 and measure SU-14 are new; D46 and SU-11 are refined. The version stays 7.1.',
        'The Explorer gains page 26, Phased adoption with IT; the Walkthrough shows the roadmap on its conversational and decision intelligence tab.'
      ] }
    ]
  },
  {
    version: '4.9.0', date: '2026-12-06', title: 'Semantic Architecture v7.1: master page, PDF, Walkthrough and Explorer rebuilt',
    groups: [
      { kind: 'new', items: [
        'Reference › Semantic Architecture v7.1: the master document as a page, with contents, search and all 26 figures (tools/semantic-architecture.html). Generated from the master by build/build_html.py in the Semantic Architecture folder.',
        'Reference › Semantic Architecture v7.1 (PDF): the master as a PDF (docs/Semantic_Architecture_v7.1.pdf).'
      ] },
      { kind: 'changed', items: [
        'The architecture document is renamed Semantic Architecture (titled HSGA up to 7.0) and is the master: the Walkthrough, the Explorer and the master page are built from it and never edited by hand (section 14.3, D48 proposed). Sources are Semantic_Architecture_v7.1 (.md, .docx, .pdf) and HSGA_v7.0_Architecture_Document in the Semantic Architecture folder.',
        'Version 7.0 rebuilds section 16 as conversational and decision intelligence on SUDA holons hosted on the fabric, with Snowflake and Visier as the execution layer (D46, D47), triggers from change events, and review and learning loops with the circuit breaker. Version 7.1 adds Addendum G, the system views, and corrects four statements left over from 6.2 in section 17.',
        'The Semantic Architecture Walkthrough and Explorer are rebuilt from the v7.1 master. The Explorer has 35 pages: the SUDA holon, gates and routing, hosting and triggers, people in the loop, and system views that match Addendum G. Compass is described as the experience on the fabric, not the agentic fabric built on Cortex.'
      ] }
    ]
  },
  {
    version: '4.8.7', date: '2026-12-04', title: 'Semantic Architecture v6.2',
    groups: [
      { kind: 'changed', items: [
        'The Semantic Architecture Explorer and Walkthrough now follow version 6.2 of the architecture document (HSGA_v6.2_Architecture_Document in the Semantic Architecture folder, as .md, .docx and .pdf). Version 6.2 adds section 17, downstream integration (the SKL as provider to Snowflake, dbt, Cortex Agents and LangSmith), states that Compass is the agentic fabric built on Snowflake Cortex, and restores the spelling Visier.'
      ] }
    ]
  },
  {
    version: '4.8.6', date: '2026-12-04', title: 'Semantic Architecture: Compass on Snowflake Cortex, Visier spelling',
    groups: [
      { kind: 'changed', items: [
        'The Semantic Architecture Walkthrough now says throughout that Compass is the agentic fabric built on Snowflake Cortex: a new Overview section, the architecture map, the walkthrough stages, Conversational AI, the glossary and the diagrams. The last tab is renamed Snowflake, dbt and downstream, and the glossary gains a Snowflake entry.',
        'The Semantic Architecture Explorer carries the same Compass and Snowflake Cortex wording.',
        'Corrected: the vendor is spelled Visier in both pages. An earlier edit had changed it to Vizier.'
      ] }
    ]
  },
  {
    version: '4.8.5', date: '2026-12-04', title: 'Rules & logic: GraphDB is the only source and store',
    groups: [
      { kind: 'new', items: [
        'The SSOT Rules & Standards Map, SSOT Editor, Rules, Constraints & Logic dashboard and Decision Question Baseline no longer carry data in the page: their 44 data sets (46,263 triples) are named graphs in GraphDB under https://www.insperity.com/ssot/<tool>/<data set>, read through the workbench proxy by assets/ke-ssot-store.js. Each record and field is its own triple (e.g. ?r ssot:Rule_ID "PAY-001" ; ssot:Business_Logic_Threshold ?logic), so the SSOT can be queried with SPARQL. Every page was checked to render the same as before.',
        'The SSOT Editor stores in GraphDB: drafts, submissions, approvals, rejections and releases (one named graph per change under ssot/editor/changes/ and per review under ssot/editor/reviews/), and a register loaded from a file (ssot/editor/REGISTER_LOADED; Reset removes it). Previously the change log was unavailable in the local workbench. The name recorded in the change log is set under workbench settings (GraphDB pill \u2192 Your name) or in the field at the top of the Editor; there is no pop-up, and the Editor will not save, approve or release until a name is set.',
        'ingest/ssot_tools_load.py loads the seed graphs from data/ssot-tools/ (only those GraphDB lacks, unless --replace) and verifies every graph against its seed, that each has its root value, and counts what the Editor has stored.',
        'Renamed: the PEO Standards & Compliance Map is now the Standards & Compliance Map (tools/compliance-map.html), and its guide is the Standards & Compliance Guide (tools/compliance-map-guide.html).',
        'The Standards & Compliance Map no longer embeds its Turtle: it reads only from GraphDB, and a missing graph is reported, not filled from a copy.',
        'The Standards & Compliance Guide reads every figure it quotes from the same seven graphs in GraphDB (counts of standards, requirements, policies, rules and calculations; the Chicago bakery and Brooklyn studio examples, worked out with the map\u2019s applicability gates; verification, wage-rate and ISO figures), so it cannot drift from the SSOT. Without GraphDB it shows a dash for each figure and says why.'
      ] },
      { kind: 'improved', items: [
        'If GraphDB is not reachable, each of these tools shows why and how to start it, and shows no data, instead of stale embedded data. The previous pages are kept in legacy/ssot-before-graphdb-2026-12-04/.'
      ] }
    ]
  },
  {
    version: '4.8.4', date: '2026-12-04', title: 'Standards & Compliance Map, read from the SKL in GraphDB',
    groups: [
      { kind: 'new', items: [
        'Rules & logic now lists the Standards & Compliance Map and its guide. The map reads seven Turtle files, adding peo-rules.ttl: 7 policies, 14 if\u2013then business rules, 11 executable calculations and 9 logic rules (5 ordered applicability gates, axioms and precedence principles).',
        'The SSOT lives in GraphDB: the seven files in data/peo-ssot/ are loaded as named graphs by ingest/peo_ssot_load.py, which then verifies the graphs, the counts of standards (47), requirements (26), wage rates (11), policies (7), business rules (14), calculations (11), logic rules (9) and SHACL shapes (9), and the SKL concepts against GraphDB; --sync-page refreshes the page\u2019s fallback copy. The map reads the graphs through the workbench proxy and falls back to its embedded copy only for graphs GraphDB does not hold; the line under its title says which.',
        'The SSOT classes are aligned to the SKL core (closeMatch or broadMatch to core-policy, core-rules, core-logic and core-compliance concepts). The map reads those concepts\u2019 labels and definitions from GraphDB, shows them in a new SKL layer in the Ontology (TBox) view, and flags any it cannot find.',
        'Interactive views: Normative stack (law \u2192 requirement \u2192 policy \u2192 rule \u2192 calculation, logic and check) and Rules, calcs & logic; a logic-gate funnel and per-standard gate trace after each applicability check; a calculator whose formulas and inputs come from the graph, with cross-checks against recorded rates and a lineage view; and an in-page SHACL run of all 9 shapes (0 violations, 38 warnings on the sample).'
      ] },
      { kind: 'improved', items: [
        'The map\u2019s left panel is now eight tabs (Views, Check, Calculate, Quality, Explore, Filter, Layers, Display) in place of ten stacked sections; the last tab used is remembered.',
        'The two maps sit at the bottom of Rules & logic.',
        'Both pages follow the workbench light/dark setting when embedded; their own theme buttons show only when opened on their own.'
      ] }
    ]
  },
  {
    version: '4.8.3', date: '2026-12-04', title: 'Semantic Architecture Walkthrough, brought to v6.1',
    groups: [
      { kind: 'new', items: [
        'Reference now lists the Semantic Architecture Walkthrough (renamed from HSGA Architecture Walkthrough) at version 6.1: a seven-stage gateway, four governance domains, six asset types, Model M with the layer mapping, and two new tabs, Conversational AI (the Context Engine, twelve-step lifecycle, five enforcement points, four verdicts) and Snowflake, dbt and downstream (the SKL as provider, the release train, the five orchestration tiers, dbt and Snowflake Cortex). The last tab lists what changed since the v4.2 edition.'
      ] },
      { kind: 'improved', items: [
        'The Semantic Architecture Explorer now describes the Walkthrough as aligned with v6.1 and uses its new name. ingest/hsga_sync.py reads Semantic Architecture Walkthrough.html and publishes it to tools/hsga-walkthrough.html (same address, so open tabs and links keep working).',
        'Open item: the earlier fifth governance domain (Decision governance) is not in v6.1; the Walkthrough notes it and the owner decides whether the decision tiers return.'
      ] }
    ]
  },
  {
    version: '4.8.2', date: '2026-12-04', title: 'Semantic Architecture Explorer and a resizable navigation',
    groups: [
      { kind: 'new', items: [
        'Reference now lists the Semantic Architecture Explorer (renamed from HSGA Explorer) and carries the current v6.1 build: business and technical views, system architecture, data flows, sequence and interface diagrams, conversational AI, the dbt semantic layer and Snowflake Cortex integration, the operating model and a glossary. It replaces the earlier HSGA Explorer page.',
        'The left-hand navigation can be resized: drag its right edge (200 to 640 px), use the arrow keys on the handle, or double-click to reset. The width is remembered.'
      ] },
      { kind: 'improved', items: [
        'ingest/hsga_sync.py now reads Semantic Architecture/Semantic Architecture Explorer.html and publishes it to tools/hsga-explorer.html (same address, so open tabs and links keep working).'
      ] }
    ]
  },
  {
    version: '4.8.1', date: '2026-11-07', title: 'HSGA Explorer and Architecture Walkthrough in Reference',
    groups: [
      { kind: 'new', items: [
        'Reference now holds the HSGA Architecture Walkthrough (the overview) and the HSGA Explorer (the current architecture), both authored in the Semantic Architecture folder beside the repository root. The earlier HSGA Governance Overview is hidden from the navigation and kept in tools/.',
        'ingest/hsga_sync.py publishes the two pages: it copies them from Semantic Architecture/ to tools/, adds the workbench bridge so they follow the light/dark toggle, and first keeps the copy being replaced in legacy/hsga/ with its date. Run it after every revision of either page.'
      ] }
    ]
  },
  {
    version: '4.8.0', date: '2026-11-06', title: 'Semantic Governance v2.3 and v2.4: full guides, glossaries and acronyms',
    groups: [
      { kind: 'new', items: [
        'Semantic Governance v2.4 (Draft) is in force as a full guide. docs/ now holds the complete set: Semantic_Governance_v2.3_DRAFT.pdf (v2.2 with the twelve v2.3 amendments merged, A1\u2013A12) and Semantic_Governance_v2.4_DRAFT.pdf (v2.3 with the twelve v2.4 amendments merged, A13\u2013A24). Word sources are in ../Semantic Governance/. ingest/guide_sync.py reads both as full editions (kind: guide, previous: 2.3); the v2.3 amendment set stays in docs/ as history and no longer decides the edition.',
        'v2.4 adds glossaries and acronyms: glossary as the sixth asset type (GN-15 to GN-19), glossary identifiers and the reserved segments label and index, the glossary entry model, acronyms as scoped SKOS-XL labels with a scoped acronym register, the weakest true predicate for matches, mapping records and sets with status, scope and provenance, the mapping lifecycle and steward, consumption rules, one onboarding procedure for any source (new Appendix E.5), twelve load gates with a dangling-reference report, and ten glossary and mapping measures.',
        'Operations Dashboard: retrofit items G34\u2013G45 record where v2.4 resolves each amendment, and the ten open items of v2.4 are Decision actions beside the five of v2.3 that remain open. The tool work for A13\u2013A24 is not done yet and is listed, not hidden: the ingester has no glossary source kind, the acronym configuration is still the flat list, and the new rules are not in the build.'
      ] },
      { kind: 'improved', items: [
        'Edition management: guide_sync now has both full guides to read, so the edition in force follows the newest full guide, and an amendment set counts only while no full guide for that edition exists. conformsTo and standardsRef moved to 2.4 in ingest/ke-ingest.config.json, and the Edition Conformance statement in \u00a73.11 of the guide names the same edition.',
        'Operations Dashboard (Guide tab): when the edition in force is a full guide, it says so and links the edition it supersedes, in place of the amendment-set note.',
        'Assets still declare earlier editions until the core and domains are rebuilt, so policy P07 reports them against 2.4.'
      ] }
    ]
  },
  {
    version: '4.7.0', date: '2026-11-05', title: 'Semantic Governance v2.3: lineage, edges, tenants and structural measures',
    groups: [
      { kind: 'new', items: [
        'Semantic Governance v2.3 (Draft) is in force. It is an amendment set of twelve changes (A1\u2013A12) to the v2.2 Draft, not a full guide: the PDF is in docs/ as Semantic_Governance_v2.3_Amendment_Set_DRAFT.pdf beside v2.2, and ingest/guide_sync.py now recognizes an amendment set for a later edition, records the guide it amends (baseEdition, baseFile) and moves conformsTo and standardsRef to 2.3.',
        'Structure and lineage rules (Standards Conformance and Conformance Review, assets/ke-structural.js; the build runs the same rules in ingest/structural_checks.py): derivation to BFO for every concept, class and primitive (A1, A6); primitives minted only at the core or a top-level domain (A2); more than two parents reported to the steward (A3); the three edge types and a default-deny allowed-edge matrix (A4); customer concepts derive from a core or domain class and a tenant mints nothing (A5); a label resolves to one concept in its scope (A6, A8); tenant graphs isolated and never referred to from core, domain or enterprise assets (A9); a deprecated core term names its replacement (A1).',
        'Pending terms (A8): a new page and API (/api/ingest/pending, /pending-dispose) store unresolved labels and concepts in DEV and STG only and route them to the steward with four dispositions: alternate label, domain concept, core change request, reject. Each decision passes the circuit breaker gateway; a core change is held for trustee sign-off, and a disposition missing what the standard requires is blocked.',
        'Telemetry (A12): every check that computes a measure emits an event to data/ops/telemetry.jsonl (ingest/telemetry.py). The Operations Dashboard has a Measures tab that reads those events and recomputes nothing: correspondence density, stem-reuse ratio, impact radius, polyhierarchy rate, domain-minted primitive share, promotion-backlog age, HITL disposition mix and orphan rate (A11). Schema binding coverage (A6.2) is listed as not yet measured.',
        'Operations Dashboard: policies P10\u2013P14 (derivation to BFO, label resolution, edges and tenant isolation, primitive minting, measures with an emitter); retrofit items G22\u2013G33 record where v2.3 resolves each amendment; the eight open items of the amendment set and three provisional choices made here (the matrix, the predicate for a primitive\u2019s BFO parent, the pending-state predicate) are Decision actions.'
      ] },
      { kind: 'improved', items: [
        'Conformance Review: a new category, Structure and lineage (v2.3). A disposition that waives a tenant isolation finding is blocked (HALT) like the load-blocking rules.',
        'MTBH (A10) is defined by the metrics registry of AI Circuit Breaker v3.0 (MTBH = T_ops / N_h); the workbench uses \u201cMean Time Between Hallucinations\u201d throughout and never used the retired wordings, so no tool text changed.',
        'The assets still declare earlier editions until the core and domains are rebuilt (policy P07), and the primitives declare no BFO parent yet (P10): the new rules report them rather than hide them.'
      ] }
    ]
  },
  {
    version: '4.6.0', date: '2026-10-26', title: 'Semantic Governance v2.1: processing, outbound and the AI circuit breaker',
    groups: [
      { kind: 'new', items: [
        'Semantic Governance v2.1 (Draft) is in force. New Section 2.7, Processing and Outbound Services, and Orchestration: processing microservices for mapping, inferencing and learning; outbound microservices for search, contextual relevancy, conversational AI, publishing and APIs; topic namespaces for processing, outbound, release, feedback, decision and subscription events; one orchestrating agent per tier (the Section 2.6 orchestration-agent is now inbound-orchestration-agent). Contextual relevancy reverse engineers each prompt and maps it to domain holons and to persona, job, job step and desired outcome instances. Modeling stays independent of any one AI tool.',
        'Section 2.7 places every decision, by an agent or a person, behind the AI circuit breaker gateway (intercept, measure Ds, Db and Dr against the pinned release, actuate PASS, COMPLY, FREEZE or HALT), following the Sales Advisor Circuit Breaker architecture. Ground truth is the released knowledge layer plus the measured data of the sources. v2.1 also sets answer traceability to 100% in §3.6, updates Appendix E.4 and adds nine Appendix F terms. The guide is in Semantic Governance/ (Word and PDF) and docs/.',
        'Conformance Review: every disposition is a human decision and passes the circuit breaker gateway (ingest_api.evaluate_decision). Waiving a finding on a guardrail rule (the load-blocking rules: base URL, other organization\u2019s content, valid dates) is blocked (HALT); accepting an error-severity finding is held for trustee sign-off (COMPLY) until Trustee sign-off releases it; everything else is released (PASS). Each record in ingest/feedback/dispositions.jsonl now carries its decision envelope and verdict (schema ke-disposition/2), and the queue tags blocked and held decisions.',
        'Standards Conformance: six §3.13 jobs-model rules, the core shapes that §2.7 contextual relevancy relies on — job broken into job steps, job step belongs to a job, job step has a desired outcome, desired outcome mapped to a job step (error), desired outcome measured, persona performs jobs. They read the rdfs:subClassOf statements in the data, so jtbd classes count as their core classes. Conformance Review groups them under Jobs model (§3.13).'
      ] },
      { kind: 'improved', items: [
        'Ingestion learns only from released decisions: fixes are replayed, findings exempted and definitions given to the definition writer only when the gateway verdict is PASS. Records from before the gate count as released.',
        'Operations Dashboard: retrofit item G20 (measured agent assurance) is resolved by v2.1 §2.7; open actions went from 56 to 55. Assets still declare earlier editions until they are rebuilt (policy P07).',
        'Customer 360: the 0.4.0 persona, job, job step and desired outcome instances (data/c360/persona-jobs-0.4.0/) pass every §3.13 error rule; the 0.3.0 files fail “desired outcome mapped to a job step” on all 224 outcomes.'
      ] }
    ]
  },
  {
    version: '4.5.0', date: '2026-10-24', title: 'Semantic Governance v2.0 in force',
    groups: [
      { kind: 'new', items: [
        'The workbench applies the latest edition of the standards guide it finds: ingest/guide_sync.py (run when the shell opens, through POST /api/ingest/guide-sync) picks the newest Semantic_Governance_v*.pdf in docs/ or ../Semantic Governance/, copies it into docs/ if needed, and writes assets/ke-guide.js. Semantic Governance v2.0 (Draft) is now in force.',
        'When the edition changes, the ingestion configuration moves to it (conformsTo …/standard/semantic-governance/2.0/ and standardsRef), so everything ingested or built from now on declares v2.0, and the Operations Dashboard reports are rebuilt.',
        'Operations Dashboard: if the guide in force differs from the edition its reports were built against, the page rebuilds them and reloads. The Standards guide tab shows the edition in force and where it resolves each of the 21 retrofit items (resolved, decision pending, or resolved in the guide with tool work open).'
      ] },
      { kind: 'improved', items: [
        'The sidebar, the Overview, the guide link (Reference) and Model Editor (Ontology) take the edition from assets/ke-guide.js instead of naming v1.9.',
        'Actions: the 15 retrofit items v2.0 resolves leave the list; the three it writes as proposals (G02 instance identifiers, G12 Candidate criteria, G20 measured agent assurance) become decisions; tool work is tracked by policies P03–P05 and P07. Open actions went from 74 to 56.',
        'Policy P07 now checks assets against the edition in force: all 107 model assets still declare v1.9 (or none) until they are rebuilt.'
      ] }
    ]
  },
  {
    version: '4.4.0', date: '2026-10-23', title: 'Operations Dashboard: the change log as evidence',
    groups: [
      { kind: 'new', items: [
        'Operations Dashboard (Agents & operations): every change record (PROV-O activities in the change-log graph and the change-record files) joined to the current inventory of core and domain models and their conformance.',
        'Causality & root cause: for a change set, its upstream causes and downstream effects through prov:used, prov:generated and prov:wasDerivedFrom; for an asset or term, its history, current findings and the change set that introduced them; and which tools the defects enter through.',
        'Domains: expansion over time by area, and continuous improvement by domain (change sets, edits, review cycles, findings and error density, with a trend across snapshots).',
        'Compliance: conformance by rule and domain, nine process policies on the change log (creator, approver, requirement, deployment records, one current copy, lifecycle), and the guide edition each asset declares.',
        'Standards guide: 21 places where Semantic Governance v1.9 no longer matches practice (identifiers, URIs, named graphs, change records, operational areas, primitives, service assembly), with the proposed v2.0 text; copy as Markdown.',
        'Actions: one list of what closes each gap (conformance, policy, guide, decisions, lifecycle, portfolio), with status kept in the browser and CSV export.'
      ] },
      { kind: 'improved', items: [
        'Rebuild snapshot: POST /api/ingest/ops-snapshot (or python3 ingest/build_ops_snapshot.py) rebuilds data/ops/ and adds a line to the history used for trends. With GraphDB on, change records in the graph are merged with those on disk and the gaps between them are listed.'
      ] }
    ]
  },
  {
    version: '4.3.0', date: '2026-10-23', title: 'PEO Service Map: market crosswalk and expansion',
    groups: [
      { kind: 'new', items: [
        'Market crosswalk tab: each of the 44 PEO Service Landscape rows is mapped to the L3 services that deliver it (21 direct, 10 partial, 13 with no service), with Insperity and the six competitors side by side and the proposals that fill each gap. Rows Insperity sells but the business model lacks: expense management, business insurance and outplacement. Offer and delivery models (co-employment, HRCore, HRScale, ASO, EOR, published pricing) are shown as a dimension of the offer, not as services. Copy as CSV.',
        'Expansion tab: 41 proposed L3 services, each with origin (4 from Insperity\u2019s catalog, 17 from competitors, 20 from the semantic knowledge layer), recommendation (pursue, partner, monitor, decline), the competitors that offer it, the knowledge-layer capabilities it builds on, evidence links and the customer questions it would strengthen. Two proposed L1 domains (Workforce Intelligence, Risk & Agentic Assurance; Global Employment & Contingent Workforce), eleven L2 bounded contexts and six service lines (Global Workforce, Business Insurance, Compliance Intelligence, Risk Intelligence, Decision Intelligence, Agentic Assurance). Copy as CSV.',
        'Service breakdown: Show proposed services adds the proposals to the tree as dashed entries; each L3 service shows how the market delivers it.',
        'Authored in KE Domains/_build/service_map_expansion.py; the builder reads the landscape matrix straight from tools/peo-service-landscape.html and writes KE Domains/HR Service Operations/peo-service-map/market-and-expansion-report.md.'
      ]}
    ]
  },
  {
    version: '4.2.0', date: '2026-10-23', title: 'Products & Services: the PEO Service Map and the PEO Service Landscape',
    groups: [
      { kind: 'new', items: [
        'Section 05 is Products & Services, after Customer 360. It holds two pages.',
        'PEO Service Map (tools/peo-service-map.html): the external services of HR Service Operations broken down as L1 domain \u203a L2 bounded context \u203a L3 domain service (8, 17, 74), also organized by the 11 service lines clients buy, and joined to the Customer 360 personas, jobs and desired outcomes. Every desired outcome becomes the question a persona asks (224, plus a headline question per job, 250 in all) and is traced to the services that answer it. Four views: Service breakdown, By persona (each job\u2019s questions by job map stage), Questions (search and filter by persona, domain, service line, stage; copy CSV) and Coverage (persona by domain and by service line, gaps, thinly covered services).',
        'The map is built by KE Domains/_build/build_service_map.py from the HR Service Operations taxonomy (L1), the business model extract in KE Domains/Reference/hr-services-business-model/ (L2, L3, service lines) and data/c360/. It writes KE Domains/HR Service Operations/peo-service-map/ (the map, a coverage report and a README) and data/peo-service-map/peo-service-map.js. L2 and L3 IRIs follow D26 and are marked planned until the business model is ingested (open question 27).',
        'PEO Service Landscape (tools/peo-service-landscape.html): the competitive capability matrix of Insperity and six U.S. PEOs (core, add-on, partner, none, verify), with evidence notes and sources. Formerly titled PEO Service Map.'
      ]}
    ]
  },
  {
    version: '4.1.0', date: '2026-10-23', title: 'Customer 360 runs entirely inside the workbench',
    groups: [
      { kind: 'new', items: [
        'PEO Outcome Review is a workbench page (tools/peo-outcome-review.html). Reviewers enter their name once (and whether they record final decisions); reviews are shared through GraphDB, one named graph per reviewer (\u2026/graph/customer-360/review/reviewer/{id}) and one per final decision (\u2026/review/decision/{item}), and the page re-reads them every 15 seconds. With GraphDB off, reviews are kept in the browser and published the next time GraphDB is reachable. Export CSV still works.',
        'Outcome review ontology and vocabulary (data/c360/15-, 16-): reviewer, item review and review decision, aligned to Baseline Core (core:person, core:information-asset, core:decision), with roles, verdicts, risk flags, approved uses, study dispositions and decision statuses as concepts. Load benchmark into GraphDB adds them.',
        'PEO Outcome Playbook is a workbench page (tools/peo-outcome-playbook.html). It uses the survey results loaded in the Job Study when there are any, instead of always showing the example scores.'
      ]},
      { kind: 'improved', items: [
        'The Demand Gateway and Buyer Personas & Jobs read review decisions and compliance flags straight from the graph; the review CSV import is now only for reviews recorded elsewhere, and decisions in the graph take precedence.',
        'The sales advisor in the Playbook has no live Claude connection in the workbench, so \u201cCopy prompt for Claude\u201d copies the rules, the prospect and the retrieved outcomes as one prompt to paste into Claude.'
      ]},
      { kind: 'removed', items: [
        'No Customer 360 tool links to claude.ai any more: the registry, the Gateway, the Playbook and the release history point at the pages in tools/.'
      ]}
    ]
  },
  {
    version: '4.0.0', date: '2026-10-22', title: 'Customer 360: from persona interviews to demand planning and back',
    links: [
      { label: 'PEO Outcome Review', href: 'peo-outcome-review.html', note: 'business and compliance sign-off (in the workbench since 4.1.0)' },
      { label: 'PEO Outcome Playbook', href: 'peo-outcome-playbook.html', note: 'battle cards, the Fix / Innovate / Protect / Simplify rule and the sales advisor agent (in the workbench since 4.1.0)' }
    ],
    groups: [
      { kind: 'new', items: [
        'Section 04 is now Customer 360 (it was Domain context): Appreciative Inquiry, Buyer Personas & Jobs, PEO Job Study, PEO Outcome Review \u2197, PEO Outcome Playbook \u2197 and Demand Gateway. In 4.0.0 the two tools marked \u2197 opened outside the workbench; 4.1.0 brings them in.',
        'Buyer Personas & Jobs reads persona instances from GraphDB in the same layout as before (Explore, Graph, Job Study). The Job Study tab has a pull-down of every job: pick one to see its desired outcomes on the eight job map stages, the steps people described in interviews, study scores and the Playbook action, review status, interview evidence and demand. Copy a job as CSV.',
        'Appreciative Inquiry: capture persona interviews through Discover, Dream, Design and Destiny with prompts tailored to a focus job; select a passage and code it as a functional, emotional or social job, a job step or a desired outcome (built from direction, metric, object and clarifier), either as a new candidate or as evidence for an existing item. Interviews save as drafts in the browser and publish to their own named graph.',
        'PEO Job Study is in the workbench (tools/peo-benchmark/): opportunity landscape, job map and PEO vs non-PEO comparison. Load survey results there; every Customer 360 tool uses the same scores.',
        'Demand Gateway, the requirements engineering semantic gateway: bundle under-served outcomes into demand requests, check them against six rules (traced, reviewed, evidenced, measurable, owned, unflagged), and admit them to demand planning. Requests are written back to the graph, so personas and jobs show what is in demand, and the portfolio exports to demand planning as CSV or Turtle.',
        'Bundled Customer 360 data (data/c360/, 15 Turtle files with a manifest): the jobs-to-be-done, appreciative inquiry and demand planning ontologies, their vocabularies and the PEO benchmark instances. With GraphDB connected but empty, Buyer Personas & Jobs offers to load them into their named graphs; with GraphDB off, every tool reads them directly.'
      ]},
      { kind: 'breaking', items: [
        'Customer 360 schema 0.3.0: classes and taxonomy concepts use lower-case hyphenated identifiers (jtbd:client-persona, theme:payroll) under Semantic Governance v1.9 \u00a73.2 as amended for Baseline Core v1.0. If you loaded the 0.1.0 or 0.2.0 Turtle into GraphDB, reload with Load benchmark into GraphDB (the same named graphs are replaced).',
        'The eight universal stages are jtbd:job-map-stage (they were jtbd:JobStep), so they no longer collide with core:job-step, a step that belongs to one job. Steps captured in interviews are jtbd:job-map-step, a core:job-step.'
      ]},
      { kind: 'improved', items: [
        'Aligned to Baseline Core v1.0: client persona \u2286 core:persona, job to be done \u2286 core:job, job map step \u2286 core:job-step, desired outcome \u2286 core:desired-outcome, demand request \u2286 core:requirement, outcome target \u2286 core:measure, interview notes and excerpts \u2286 core:information-asset; executesJob, hasJobMapStep and isStepOfJob specialize core:performsJob, core:hasStep and core:isStepOf. Sales selling steps reach these job steps through core:addresses.',
        'Every Customer 360 ontology and scheme carries the \u00a73.11 header fields; the bundled files and the graphs the tools write pass Standards Conformance with no findings.',
        'Triples loaded into the default graph instead of their named graphs are still read, with a note to move them.'
      ]},
      { kind: 'fixed', items: [
        'The shell and the Overview open external tools in a browser tab instead of an empty workbench tab.'
      ]}
    ]
  },
  {
    version: '3.9.0', date: '2026-10-21', title: 'Commercial Operations on APQC PCF 7.4: every domain, down to the activity',
    links: [
      { label: 'APQC PCF reference (in the workbench)', href: '../reference/apqc-pcf/index.html', note: 'version 7.4 in use, categories 3.0 and 6.0 browsable to L5, the 7.2.1 \u2192 7.4 crosswalk and the attribution' },
      { label: 'APQC Process Classification Framework, Cross-Industry, version 7.4 (PDF)', href: 'https://www.apqc.org/resource-library/resource-listing/apqc-process-classification-framework-pcf-cross-industry-pdf-12', note: 'published 21 August 2024 by APQC' },
      { label: 'APQC Process Classification Framework, Cross-Industry, version 7.4 (Excel)', href: 'https://www.apqc.org/resource-library/resource-listing/apqc-process-classification-framework-pcf-cross-industry-excel-11' },
      { label: 'About the APQC PCF', href: 'https://www.apqc.org/pcf', note: 'version 8.0 was released 27 February 2026 and is not adopted yet (open question 29)' }
    ],
    groups: [
      { kind: 'new', items: [
        'All five Commercial Operations domains have a service assembly, built on APQC PCF 7.4 (design decisions D28, D29): Sales 0.5.0 (16 services, 44 activities, 63 steps), Sales.Partner & Channel 0.1.0 (5, 26, 30), Marketing 0.1.0 (11, 54, 56), Pricing 0.1.0 (4, 15, 17) and Customer Care 0.1.0 (9, 39, 49), all on category 3.0 except Customer Care, which is on 6.0 Manage Customer Service. Load them with KE Domains/graphdb-load.command; \u201cAll service assemblies (5)\u201d is the default.',
        'The topology shows each domain\u2019s processes on APQC\u2019s levels: process group (L2) \u203a process (L3) \u203a activity (L4), with the activity\u2019s tasks (L5) as its steps. L2 and L3 come from the APQC reference registry, so a process whose activities are owned by several domains is shown under each, with \u201cowned by\u201d for the domain that owns it. L2 / L3 / L4 buttons set how deep the tree opens. PEO extensions (activities APQC does not list, such as underwriting and quoting) sit under the element they extend.',
        'Click an activity for its SIPOCM, one row per step, with the domain of each supplier and customer; click a process group or process for the SIPOCM of all its activities in the domain. Each domain also lists its services, and a service opens the SIPOCM of the activities that enable it.',
        '\u201cShow not applicable\u201d adds the APQC elements a PEO does not perform (warranty, recall, packaging and the like), as recorded in the registry. \u201cSet aside known core warnings\u201d (on by default) keeps the two warnings the core shapes raise on every assembly (open question 16) out of the counts; the Validation tab still lists them.',
        'APQC PCF reference page (Reference \u203a apqc-pcf in the workbench folder): the version in use and the official links, categories 3.0 and 6.0 as a searchable outline to L5, and the crosswalk from 7.2.1.',
        'Release Notes can list references with each release, as below.'
      ]}
    ]
  },
  {
    version: '3.8.0', date: '2026-10-21', title: 'Service topology across every domain, filtered by L1, L2 and L3',
    groups: [
      { kind: 'new', items: [
        'The topology shows every operational area and all of its domains, read from the area taxonomies (the domain concepts under each area\u2019s top concept, nested L1 \u203a L2 \u203a L3). A domain with no service assembly is drawn as a dashed box marked \u201cno service model yet\u201d, with \u201contology x.y.z\u201d when its ontology is loaded or \u201cnot started\u201d when it is only listed in the area taxonomy. Domain names follow the naming standard (Domain Sales, Domain Sales.Partner & Channel).',
        'Filter by operational area and by L1, L2 and L3 domain (each list offers the children of the level above), and tick \u201cOnly domains with services\u201d to hide the gaps. The filter also narrows the Services view, is remembered in the browser, and can be set in the address with ?domain=domain-sales.partner-and-channel.',
        'When more than one service assembly is loaded, \u201cAll service assemblies\u201d at the top of the assembly list reads them all into one topology.'
      ]}
    ]
  },
  {
    version: '3.7.0', date: '2026-10-21', title: 'Service Assembly: service topology with SIPOCM by process',
    groups: [
      { kind: 'new', items: [
        'Topology view on Service Assembly (now the default): the assembly drawn as a tree, Operational area \u203a Domain (and nested domains) \u203a Service \u203a Process. The area is read from the domain ontology\u2019s dcterms:isPartOf and the names from the asset titles (naming standard, D26). Each box shows its counts and validation status; a process also shows its steps, whether it delivers the service, the APQC element its kind is anchored to (exact or broad match) and, with a dashed edge, that several services share it.',
        'Click a process to see its SIPOCM below the tree, one row per step in order: supplier, input, process step (and who performs it), output, customer, measure, and a Check column with each step\u2019s validation status. Click a service for the SIPOCM of every process that enables it. Clicking a step opens its detail in the inspector; Validation and Used by work as on the Services view.',
        'Expand all, Collapse all and Print (prints the tree and the SIPOCM table for sign-off). Open the other views directly with ?view=catalog or ?view=coverage.'
      ]}
    ]
  },
  {
    version: '3.6.0', date: '2026-10-21', title: 'Operational areas and the naming standard',
    groups: [
      { kind: 'improved', items: [
        'Standards checks (ke_ingest.py, used by Ingestion, Conformance Review and the KE Domains builds) accept the naming standard for nested domains: an IRI segment of lower-case hyphenated words with levels joined by dots, such as …/taxonomy/domain-sales.partner-and-channel/ (§3.2 as amended, D26).',
        'Service Assembly reads the Commercial Operations ontology at its new IRI (…/ontology/commercial-operations/), and checks insulation by operational area: a domain may refer to the core, its own area (read from its ontology\u2019s dcterms:isPartOf), its parent domains and itself; vocabulary primitives may be cited from any domain (D27).'
      ]}
    ]
  },
  {
    version: '3.5.0', date: '2026-10-20', title: 'Service Assembly: Service › Process › Process step, with SIPOCM',
    groups: [
      { kind: 'new', items: [
        'Service Assembly shows each service as the processes that enable it (core:supports), each process as its steps in order (core:hasStep, core:precedes), and the step that hands the service over (core:deliveryOf). Click a process or a step to drill down; the breadcrumb goes Assembly › Service › Process › Step.',
        'SIPOCM table for every service, one row per step, grouped by process: supplier, input, process step (and who performs it), output, customer and measure. Suppliers and customers inside the assembly are derived from the data flow (the step that produces an input, or consumes an output); parties outside it are read from has supplier and has customer (Commercial Operations container 0.3.0). The step detail lists the same, with each measure\u2019s definition, unit and direction.',
        'Used by and copy number for processes as well as steps; a Process filter in the service list; Coverage shows processes by service and steps by service.'
      ]},
      { kind: 'improved', items: [
        'Buyer personas, job steps and desired outcomes are no longer shown on Service Assembly: they are a separate assembly, the value map (design decision D24), which gets its own Value Mapping page. The page lists only manifests that contain service graphs, and flags any reference from the service assembly to the persona graph or value map as an error.'
      ]}
    ]
  },
  {
    version: '3.4.0', date: '2026-10-20', title: 'Service Assembly: the services of a domain and the steps that deliver them',
    groups: [
      { kind: 'new', items: [
        'Service Assembly (Model & standards): pick a domain assembly by its release manifest (core concept “Release manifest”) and see its services, each with its delivery step (core:deliveryOf), the steps that support it (core:supports) and their order (core:precedes). The page reads only the graphs the manifest lists and the taxonomies, ontologies and shapes it requires, from GraphDB, and writes nothing.',
        'Drill down from a service to a step: what it uses and produces, its stage, kind and mode (manual, automated or hybrid, from core:performedBy), the role it fulfills, the job steps it addresses, and Used by: every service that contains the step (its copy number), so the reach of a change is visible before it is made.',
        'Job steps addressed: each desired outcome of the persona graph with its metric card and target, beside the baseline the service delivers today, marked value gap, met or not measured.',
        'Validation for each service and step: the core, container and domain SHACL shapes (targetClass, path and inverse path, class, or, min and max count) and the assembly checks (typed by a loaded class, classified by a loaded concept, no reference to a sibling domain), after the owl:inverseOf pairs are applied. Filter the catalog by stage, mode, or errors, warnings and value gaps.',
        'Coverage: steps by service (shared steps first, the platform candidates) and job steps by service, with the job steps no service addresses marked, filterable by buyer stage.'
      ]}
    ]
  },
  {
    version: '3.3.0', date: '2026-10-20', title: 'Conformance Review: dispositions that train the ingestion agents',
    groups: [
      { kind: 'new', items: [
        'Disposition for every finding in Conformance Review: Fixed by the staged changes, Accept as is (an exception), Not an issue (the rule fired wrongly), Defer, or Needs a modeling decision — with a rationale. Several selected findings can be dispositioned at once. The last decision on a term is shown with it.',
        'Each decision is recorded in ingest/feedback/dispositions.jsonl (append-only, schema in ingest/feedback/README.md): the term and the context the agent saw, the findings, what the tool suggested, what the reviewer decided and changed, the Claude draft a reviewer corrected, and why. Fixes are recorded when the change set is saved; the other dispositions when you click Record. Download the training set from the left panel.',
        'Ingestion learns from the decisions: fixes are replayed when the same term is ingested again with the value the reviewer replaced (label, definition, description, vocabulary link, formalized by); findings accepted or marked not an issue are reported as information with the rationale; and Claude is shown the definitions reviewers approved, corrected drafts first, when it writes new ones. The ingestion report lists what was applied under “Applied from review decisions”. Set "learnFromReview": false in the configuration to switch it off.',
        'New category “Not formalized by a class”: taxonomy concepts that neither carry core:formalizedBy nor sit under a concept that does, reported on the broadest such concept with the number of concepts that depend on it. Formalize by a likely class (same label, same primary term, head word, an earlier decision, or what the other top concepts use) or any class, one at a time or in bulk.'
      ]},
      { kind: 'improved', items: [
        'Findings accepted or marked not an issue leave the queue (Show staged, skipped and dispositioned brings them back); deferred and escalated ones stay, tagged.'
      ]}
    ]
  },
  {
    version: '3.2.0', date: '2026-10-20', title: 'Core domain ontology includes the core taxonomies; expandable tree with levels',
    groups: [
      { kind: 'new', items: [
        'The core domain ontology imports the 23 core taxonomies (owl:imports), so it includes every core taxonomy and its concepts. Concepts stay linked to their classes by core:formalizedBy, stated in the taxonomies; no class, relation or concept changed and the version stays 0.1.0 (Draft). Updated in ingest/core/ontology-core.source.ttl, in Baseline Core v1.0 (ttl and trig) and in GraphDB, with a change record (change-record-2026-10-20T121500Z) in the audit log.',
        'Model Editor (Ontology) Tree view is an expandable hierarchy: the edited ontology\u2019s classes, the subclasses other loaded ontologies add, the taxonomy concepts each class formalizes and their narrower concepts. Double-click a term, or click the chip at its lower right (+N = N hidden below it, − = open), to expand or collapse it.',
        'Levels control (− Levels n + All) on the canvas: how many levels of the hierarchy are open. Show ontology goes back to the default: every class open with the first level of concepts under it.',
        'Taxonomy concepts that no class formalizes yet hang under their taxonomy (shown as a root marked “concepts not yet formalized by a class”), so every concept of every shown taxonomy is in the tree.'
      ]},
      { kind: 'improved', items: [
        'A term goes under its most specific parent within the tree, so a class that also specializes a BFO class sits under its core parent (information asset under asset), and the BFO parents sit in a column on the right.',
        'The tree is rebuilt from the data each time; the editor remembers per ontology how far it was opened and the terms you placed by hand. Layouts saved before 3.2.0 are ignored.',
        'Turning a tier off removes what it contributes to the tree (for example the taxonomy concepts, which are secondary).',
        'Imports that name a version IRI (…/ontology/core/0.1.0/, as the Commercial Operations domain ontologies do) resolve to the ontology, so its relations show as secondary.'
      ]}
    ]
  },
  {
    version: '3.1.0', date: '2026-10-19', title: 'Model Editor (Ontology): imported relations, domain ontologies, Force and List views',
    groups: [
      { kind: 'new', items: [
        'Relations of every loaded model, in three tiers: primary (the ontology being edited — editable), secondary (its imports and any model you tick or drag in) and tertiary (the imports of those). Secondary and tertiary relations are read-only and drawn lighter (solid grey, then dotted); the toolbar toggles each tier. Hover a line, or select it, to see which model states it; the Inspector lists a term\u2019s own relations and those stated elsewhere, and offers to open the model that states one.',
        'New ontology…: creates a domain ontology (version 0.1.0, Draft, with the core domain ontology\u2019s header fields) that imports the core domain ontology and any taxonomies and vocabularies you pick, writes a change record to the audit log and opens it.',
        'New class…: adds a class to the ontology being edited, with a hyphen-joined IRI in its namespace, a definition, its parent class (is a), its primary term (core:hasPrimaryTerm and dcterms:subject) and other primitives. On a vocabulary term or taxonomy concept, New class from this term… builds the class from that primitive, or records that the concept is formalized by the new class.',
        '+ import / − import on each model in the Models list: owl:imports changes are pending until Save, and the imported model\u2019s relations appear as secondary straight away.',
        'Force view: a force-directed layout of the terms on the diagram, with springs along the shown relations. Dragged terms stay pinned; Re-run unpins them. Tree restores the tree layout.',
        'List view: every shown relation as a sortable table (subject, relation, object, stated in, tier), grouped by model, or every loaded class and term with its parents and number of relations. Click a row to inspect it; double-click to put it on the diagram.',
        'The relation picker offers each loaded ontology\u2019s own relations (core domain ontology first), the links to primitives and concepts (formalized by, has primary term, subject, related, exact and close match) and the BFO and RO relations, grouped.',
        'Every save writes a PROV-O change record to the audit log (…/graph/change-log) listing the classes, relations and imports added or removed, and updates dct:modified on the ontology.'
      ]},
      { kind: 'improved', items: [
        'Show ontology also places the classes outside the ontology that its classes specialize (for the core domain ontology, the BFO classes), so the lineage to the imported models is visible.',
        'Deleting a relation removes it only from the edited ontology\u2019s own graph; the same triple stated in a taxonomy or another ontology is left alone.'
      ]},
      { kind: 'fixed', items: [
        'Dragging an ontology onto the canvas of another (for example the core domain ontology onto core.owl) placed its classes but none of its relations.'
      ]}
    ]
  },
  {
    version: '3.0.0', date: '2026-10-19', title: 'Baseline Core v1.0: primitives, hyphen-joined identifiers and the Jobs model',
    groups: [
      { kind: 'breaking', items: [
        'Identifiers join words with hyphens: classes, taxonomy concepts and vocabulary terms are lower-case words joined by hyphens (…/taxonomy/core-process/approval-step, …/ontology/core/process-step), so a polymorphic term stays a phrase and never becomes a new word (§3.2 as amended). Ingestion mints identifiers this way, the Part III checks and the browser rules expect it, Conformance Review proposes it and Model Editor (Taxonomy) creates it. KE Baseline/Baseline Core v1.0/review/crosswalk-v1.csv maps every old IRI to its new one.',
        'KE Baseline is now Baseline Core v1.0 (the ingestable set) and Archive Baseline Core v0.1 (everything earlier). Ingestion, Reference ontologies and build_core.py point at Baseline Core v1.0.'
      ]},
      { kind: 'new', items: [
        'Primitives: 367 primitives added to the core vocabularies after a term-by-term review, and seven new core vocabularies (decision, governance, job, logic, measure, policy, value). Every one of the 922 taxonomy concepts is linked to the primitives it is built from (dcterms:subject) and to its head primitive (core:hasPrimaryTerm).',
        'Core job taxonomy and the Jobs model in the core domain ontology: job, job step, desired outcome and delivered outcome; personas perform jobs; process steps address job steps (intentionally not one-to-one), so value gaps can be measured.',
        'Core domain ontology rebuilt to the asset model: asset is the genus; product, service, offering and platform are assets assembled from other assets (has component); every asset has a lifecycle; delivery of, delivers, supports and addresses added. 36 classes, all under BFO 2020; every relation under BFO, RO or IAO, an inverse, or a property chain.',
        'Shapes for jobs, job steps, desired and delivered outcomes and assets (lifecycle); performed by accepts a party (manual) or a digital agent (automated).',
        'RO extract 0.2.0 adds causally upstream of, the parent of addresses and supports.',
        'graphdb-rebuild.command in Baseline Core v1.0: backs up, clears and reloads a repository in dependency order, then checks lineage. The audit log (…/graph/change-log) is append-only: it is saved before the clear, put back after it, and the change records in trig/ are added to it.',
        'Audit log: five PROV-O change records for the changes made outside the workbench on 2026-10-19, in Baseline Core v1.0/ttl and trig (change-record-*): core domain ontology rebuilt on BFO (2.2.0); other organization\'s content removed; KE Baseline split into Baseline Core v1.0 and Archive Baseline Core v0.1; primitives backfill, hyphen-joined identifiers and relinking; core domain ontology rebuilt to the asset and Jobs model. Each names the assets it used, generated or superseded and says it was recorded retrospectively. ingest/migrate_v1/change_records.py writes them.'
      ]},
      { kind: 'improved', items: [
        'Personas are no longer typed by role (the engineering persona types and persona role are removed); product terms no longer carry the marketing lifecycle stages; Verizon content removed from the core set.'
      ]},
      { kind: 'fixed', items: [
        'Model Editor (Vocabulary), Conformance Review and Ingestion failed with "…/KE Baseline/ttl is not a folder": the browser still remembered the folder from before the move to Baseline Core v1.0. A remembered folder that no longer exists now falls back to the current destination (Baseline Core v1.0).',
        'Model Editor (Ontology) showed no relations for the rebuilt core domain ontology: it restored the layout saved for the same ontology IRI before the identifiers changed, so it placed boxes for terms that no longer exist (ProcessStep) and none of the current ones (process-step). A saved layout is now dropped when most of its terms are gone, and the class hierarchy is laid out afresh.',
        'Model Editor (Ontology) labels relations from any ontology by their rdfs:label (has role, is step of), not only BFO and RO relations; core relations showed as camelCase local names.'
      ]}
    ]
  },
  {
    version: '2.2.0', date: '2026-10-19', title: 'Core domain ontology on BFO, anchored on the process step',
    groups: [
      { kind: 'breaking', items: [
        'The core domain ontology moves to https://www.insperity.com/ontology/core/ (prefix core:, file ontology-core-<version>), the namespace its governance properties (core:hasLifecycleStatus, core:hasPrimaryTerm, core:formalizedBy) already used. It replaces …/ontology/core-domain/ and the five core-* shapes graphs (compliance, domain, party, process, product), which targeted legacy IRIs; their files are in KE Baseline/superseded/2026-10-19-core-rebuild. Drop the old graphs in GraphDB with KE Baseline/graphdb-drop-superseded-core.rq.'
      ]},
      { kind: 'new', items: [
        'Core domain ontology 0.1.0: 35 classes, each a subclass of a BFO 2020 class (process, process boundary, material entity, object, object aggregate, site, temporal region, role, disposition, generically dependent continuant), and 28 relations, each a subproperty of a BFO, RO or IAO relation (or the inverse of one). Event is a process boundary; an asset is anything that bears an asset role.',
        'The process step is the anchor (§3.1): it carries class restrictions to party, role, capability, directive, measure, issue, event, location and time, so Model Editor (Ontology) › Show relations draws the unifying design.',
        'Core domain shapes (…/shapes/core/): a step must belong to a process (violation); events, directives, measures and issues not tied to a step, and steps with no performer, are warnings.',
        'core:formalizedBy on the top concepts of all 22 core taxonomies (96 links): the path from each taxonomy to BFO. Eight concepts are left for a modeling decision (financial and intangible assets, six value concepts).',
        'RO extract (reference/ro-extract.ttl): the BFO 2020 relations the OBO bfo.owl lacks, has input and has output from RO, and is about from IAO. Ingestion › Reference ontologies has a third row for it, and Load all three.',
        'KE Baseline is split in two: Baseline Core v1.0 holds only the ingestable set (vocabularies, taxonomies, core domain ontology, shapes, and BFO 2020, RO Core and the RO extract under reference/), with graphdb-rebuild.command to back up, clear and reload a repository in dependency order and check lineage; everything else is in Archive Baseline Core v0.1. Ingestion, its Reference ontologies defaults and build_core.py point at the new folder.',
        'Verizon content removed from the core set (foreign individuals in the compliance taxonomy, Verizon organization units, Hum); 0 blocking conformance errors.',
        'ingest/build_core.py builds the ontology and shapes from their authored sources in ingest/core/, adds labels and governance fields, runs the Part III checks and a lineage check (every class reaches BFO, every relation reaches BFO/RO), and writes core:formalizedBy into the taxonomies from ingest/core/formalized-by.csv.'
      ]}
    ]
  },
  {
    version: '2.1.0', date: '2026-10-17', title: 'BFO as the top-level ontology',
    groups: [
      { kind: 'new', items: [
        'Ingestion: Reference ontologies. Load BFO 2020 (ISO/IEC 21838-2) and the RO Core relations into GraphDB from a URL or from a downloaded file, each into its own named graph (…/obo/bfo.owl and …/obo/ro/core.owl, replaced on every load). The workbench downloads the file itself and reads its format, so GraphDB needs no internet access and never mistakes RDF/XML for Turtle.',
        'Reference ontologies keep their own IRIs and are never ingested: a BFO, RO or other OBO file given to Ingestion is skipped with a message that points to Reference ontologies on the same page, instead of "matches no sourceNamespaces pattern".',
        'New server endpoint POST /api/ingest/load-url {url | path, graph, repo} that the page uses.'
      ]},
      { kind: 'removed', items: [
        'Model Editor (Ontology): the Load BFO button and the BFO source setting. When no BFO or RO relations are found, the editor points to Ingestion › Reference ontologies.'
      ]},
      { kind: 'fixed', items: [
        'Load BFO failed: it pointed at an add-on file in the BFO repository (the temporalized relations profile), and GraphDB read the RDF/XML it received as Turtle ("Not a valid (absolute) IRI: ?xml"). The default source is now the OBO address of the current BFO release.'
      ]}
    ]
  },
  {
    version: '2.0.0', date: '2026-10-17', title: 'Semantic Governance v1.9: SKOS taxonomies and §3.11 metadata',
    groups: [
      { kind: 'breaking', items: [
        'Taxonomies are SKOS only (§3.11). Ingestion converts a taxonomy authored as OWL classes into a concept scheme: owl:Class becomes skos:Concept, rdfs:subClassOf becomes skos:broader, OWL restrictions on taxonomy terms are dropped (they belong in the ontology). Set "taxonomiesAsSkos": false in the configuration to keep the old behavior.',
        'Taxonomy concept IRIs are UpperCamelCase (…/taxonomy/core-process/ApprovalStep, was …/approval-step). Vocabulary term IRIs stay lower-case hyphenated. crosswalk.csv maps every old IRI to the new one; links into the old IRIs from outside the ingested files break.',
        'A taxonomy concept names its vocabulary term with core:hasPrimaryTerm and dcterms:subject instead of dc:subject (Dublin Core 1.1). dc:subject is still read everywhere, but no longer written.',
        'Asset headers use vaem:namespace instead of vann:preferredNamespaceUri.',
        'Loading into GraphDB stops while a file has a blocking conformance error: terms outside the base URL, another organization’s content, or an invalid date ("loadBlockingRules" in the configuration). Load into GraphDB… lists them and offers Load anyway.'
      ]},
      { kind: 'new', items: [
        'Every vocabulary, taxonomy, ontology and shapes header gets the §3.11 fields: vaem:namespace, vann:preferredNamespacePrefix (processtax, domainfinancevoc …), owl:versionIRI on every asset, dcterms:publisher, dcterms:conformsTo (the guide edition; BFO 2020 for ontologies) and dcterms:subject, from the new configuration settings publisher, conformsTo, ontologyConformsTo and defaultSubject (or "subject" per asset).',
        'Taxonomies get dcterms:source: the vocabularies their concepts draw on, worked out from the links.',
        'core:hasPrimaryTerm is the one vocabulary term whose label matches the concept; when no term matches and there are several, the report asks you to choose.',
        'Numbered labels ("01. Data governance") lose the number, which moves to skos:notation. If the label then repeats another term’s, the numbered one is kept apart (DataGovernance06) and flagged to merge or rename.',
        'Model Editor (Taxonomy): a vocabulary term dropped on a SKOS taxonomy becomes a taxonomy concept of its own (UpperCamelCase, label and definition copied, linked with core:hasPrimaryTerm and dcterms:subject), as it already did for OWL taxonomies. The vocabulary term is no longer put into the taxonomy’s scheme.',
        'New conformance rules, in Ingestion, Standards Conformance and Conformance Review: Primary vocabulary term, Taxonomies stay in SKOS, Asset header fields (§3.11), Valid dates (ISO 8601). Typed terms from another organization’s ontology (individuals, datatypes) now count under Company base URL.',
        'Optional "authorIri" in the configuration writes dcterms:creator as a person IRI instead of the author’s name.'
      ]},
      { kind: 'improved', items: [
        'Standards: Semantic Governance v1.9 (Draft); the guide in docs/ and every page reference it.',
        'Every term gets rdfs:label as well as skos:prefLabel (§3.11), from ingestion and from Conformance Review and the Vocabulary editor when they add terms.',
        '"&" in a preferred label is spelled out as "and"; the old label stays as an alternative label.',
        'Conformance Review suggests UpperCamelCase identifiers for taxonomy concepts, and warns when a staged definition starts in lower case, so a first word cut off when pasting is caught before saving.'
      ]},
      { kind: 'fixed', items: [
        'A date with no time ("2026-10-14") is written as xsd:date; it was written as an invalid xsd:dateTime.',
        'The check that every concept scheme flags its top concepts never ran; it does now.',
        'Ingestion wrote "A controlled vocabulary of …" as the generated description of a SKOS taxonomy.'
      ]}
    ]
  },
  {
    version: '1.9.0', date: '2026-10-16', title: 'Duplicates and generated definitions',
    groups: [
      { kind: 'new', items: [
        'Ingestion: when several files describe the same taxonomy, vocabulary or ontology, the largest is used — most terms (or most bytes, with "duplicates": "largest-file" in the configuration). The others are listed as skipped with the reason, in the scan and in the report.',
        'Ingestion: files whose header is a named resource in a shared namespace (…/taxonomy/core/IssueTaxonomy) each become their own asset (…/taxonomy/core-issue/); a singular name joins the plural domain already in use (core-rule → core-rules).',
        'Definitions written by Claude: tick Write missing definitions with Claude on the Ingestion page (or --define on the command line), use ✦ Write with Claude on a term in Conformance Review or the Model Editor (Vocabulary), or tick terms under Missing definitions and write them in one go. Each gets an editorial note to review it before Candidate.',
        'Claude is told the term, its broader term and that term\u2019s definition, its alternative labels, narrower and sibling terms, and the §3.7 rules: genus + differentia, not circular, no acronyms, no organization names.',
        'Needs an Anthropic API key: put ANTHROPIC_API_KEY=… in ~/.ke-workbench.env (read on every request, no restart). The model is set by "definitionModel" in the configuration (default claude-sonnet-5-5).'
      ]},
      { kind: 'fixed', items: [
        'A SKOS taxonomy is no longer treated as a vocabulary when linking taxonomy terms to vocabulary terms.',
        'Taxonomy terms take their definition from their vocabulary term even when that vocabulary was ingested in an earlier run.'
      ]}
    ]
  },
  {
    version: '1.8.0', date: '2026-10-16', title: 'Every taxonomy term in a vocabulary',
    groups: [
      { kind: 'new', items: [
        'New rule (§3.8), an error: every taxonomy term names its vocabulary term with dc:subject, and that term exists in one of the vocabularies. Ingestion, Standards Conformance and Conformance Review all check it.',
        'Ingestion links a taxonomy term to its vocabulary term automatically when the labels match (preferred or alternative label; the vocabulary of the same domain wins), using this run\u2019s vocabularies and those already in the destination folder. Only the rest are flagged.',
        'Conformance Review: Not in a vocabulary category. Each term shows vocabulary terms with a matching label (Link), a search across all vocabularies, and Add to vocabulary: pick the vocabulary (same domain by default) and the broader term (by default the vocabulary term of the taxonomy term\u2019s parent). The new vocabulary term takes the definition and alternative labels, and the taxonomy term is linked to it.',
        'Bulk: tick terms (or a whole taxonomy) and Add N to a vocabulary — parents go first, so the taxonomy\u2019s hierarchy is kept as broader terms in the vocabulary.',
        'Saving writes both the taxonomy and the vocabulary file (or both graphs in GraphDB); the vocabulary gets a MINOR version step for added terms.'
      ]}
    ]
  },
  {
    version: '1.7.0', date: '2026-10-16', title: 'Vocabulary editor; save closes the batch',
    groups: [
      { kind: 'new', items: [
        'Model Editor (Vocabulary): open any ingested vocabulary file and edit the vocabulary\u2019s metadata (title, alternative labels, description, version, lifecycle status, creator, contributor, language, editorial note) and every term (preferred, alternative and hidden labels, identifier, definition, scope note, example, editorial note, broader, top concept, related, status, version).',
        'Add a term under any broader term, or remove one (its narrower terms move up). Broader/narrower and related links are kept in step both ways.',
        'Conformance is re-checked as you type: the term tree marks errors, and Only terms with errors lists them.',
        'Save & load into GraphDB writes the .ttl and .trig (originals backed up), adds a change note and a change record, and loads the folder into GraphDB; Save files only is there too. Cmd/Ctrl+S saves and loads.'
      ]},
      { kind: 'improved', items: [
        'Conformance Review: Save & load into GraphDB saves the corrections and loads the folder in one step, closing out the batch.',
        'Conformance Review: Save is available as soon as you type in a field; Edit in Model Editor (Vocabulary) opens the selected term in the editor.'
      ]}
    ]
  },
  {
    version: '1.6.1', date: '2026-10-16', title: 'No edit left behind',
    groups: [
      { kind: 'fixed', items: [
        'Conformance Review: text typed into the label, definition or identifier field is staged when you move to another term, category or action, even if Stage was not clicked.',
        'Conformance Review: Find issues on other files keeps the files that have staged changes loaded, so those changes are saved with the rest instead of being dropped.'
      ]}
    ]
  },
  {
    version: '1.6.0', date: '2026-10-16', title: 'Review, then load',
    groups: [
      { kind: 'new', items: [
        'Conformance Review: Load into GraphDB… loads the folder you are reviewing — every current model replaces its named graph and the change records (with your corrections) go to the change log. It works at any time, without going back to the Ingestion page.',
        'The workbench decides which files are current: when a later run produced the same asset, or the same asset from the same source file, the older copy is set aside in superseded/ automatically and is never loaded or offered for review.'
      ]},
      { kind: 'improved', items: [
        'Ingestion: Load into GraphDB… uses the same folder load, so it also takes Conformance Review corrections and leaves older copies out.',
        'Ingestion warns before a run would replace files that were corrected in Conformance Review, and keeps a copy of them in superseded/ if you go ahead.',
        'Loading a change record twice adds nothing to the change log.'
      ]}
    ]
  },
  {
    version: '1.5.2', date: '2026-10-16', title: 'Review opens the file',
    groups: [
      { kind: 'fixed', items: [
        'Review › on the Ingestion page opens the file with its first finding selected, so the label, definition and identifier fields are there to edit straight away.',
        'The workbench server picks up updated ingestion code (ingest/ke_ingest.py, ingest/ingest_api.py) without a restart.',
        'Conformance Review says so plainly when the workbench server is too old for file review, instead of showing an empty page.'
      ]}
    ]
  },
  {
    version: '1.5.1', date: '2026-10-16', title: 'Review before loading',
    groups: [
      { kind: 'new', items: [
        'Ingestion results: each file with conformance errors has a Review › button, and Review files with errors… opens all of them in Conformance Review, before anything is loaded into GraphDB.',
        'Conformance Review has a Source switch: Ingested files (the .ttl files of an ingestion run, from any folder) or GraphDB. In file mode, Save to files rewrites each corrected .ttl and its .trig twin, copies the originals to a review-backup folder, and adds the corrections to the run\u2019s change record, so Load into GraphDB on the Ingestion page carries them.'
      ]}
    ]
  },
  {
    version: '1.5.0', date: '2026-10-16', title: 'Conformance Review',
    groups: [
      { kind: 'new', items: [
        'Conformance Review page (Model & standards › Conformance Review): the findings the ingester cannot decide, grouped as other organizations\u2019 content, acronyms, broken and foreign references, missing definitions and other, for vocabularies, SKOS and OWL taxonomies, and ontologies.',
        'Each term opens in context (parents, children, what references it) with its findings and a suggested fix: an organization-neutral definition or description, a label with the acronym spelled out, or removal.',
        'Fixes: edit the preferred label (the old one kept as an alternative label), edit the definition or the model description, remove alternative labels, remove broken links, change the identifier everywhere it is used, or remove the term.',
        'Removing a term moves its children up to its parent (or makes them top concepts), takes it out of lists and disjointness axioms, and removes the restrictions, shapes and links that use it; the plan is shown before you stage it.',
        'Bulk actions on a selection or a whole model or namespace: stage the suggestions, stage removals, or skip.',
        'Approve an acronym (Appendix F) or remember an expansion from the page; both go into the ingestion configuration, so the next ingestion, Standards Conformance and this page all use them.',
        'Changes are staged and applied as one change set: each model gets a new version (§3.3: patch for edits, minor or major for removals and new identifiers), a change note, and a PROV-O change record in the change-log graph.'
      ]},
      { kind: 'improved', items: [
        'Ingestion removes other organizations\u2019 terms (named in the configuration; Verizon to start), re-parents their children, and spells out acronyms in labels from the configuration, the term\u2019s alternative labels or its definition.',
        'Ingestion removes broken references: bare declarations of terms from other namespaces (left behind by ontology editors), orphaned blank nodes, links to removed terms, and shapes of removed classes. Terms from other namespaces that have content are kept and reported for review.',
        'Ingestion moves definitions that were stored as alternative labels to skos:definition, removes parentheses around labels, and maps properties from legacy namespaces to the standard.',
        'The configuration has an approved-acronym list, known expansions and an organizations list (patterns, replacement wording).',
        'Standards Conformance uses the same approved acronyms and adds two rules: no other organization\u2019s content, no broken references.'
      ]},
      { kind: 'fixed', items: [
        'The command-line ingester accepts a --timestamp ending in Z on older Python versions.'
      ]}
    ]
  },
  {
    version: '1.4.0', date: '2026-10-15', title: 'Ingestion',
    groups: [
      { kind: 'new', items: [
        'Ingestion page (Model & standards › Ingestion): choose a source folder and a destination folder, scan, and ingest vocabularies, taxonomies and ontologies into the Part III standard.',
        'Reads Turtle (.ttl), N-Triples (.nt) and RDF/XML (.rdf, .rdfs, .owl, .xml); files that are not a single vocabulary, taxonomy or ontology are listed with the reason and skipped.',
        'Turtle and TriG are written to separate sub-folders (ttl/ and trig/ by default); each TriG file holds its asset in a named graph, so a GraphDB import puts it where the workbench looks.',
        'Every run writes a PROV-O change record (Turtle and TriG, for the …/graph/change-log graph), a crosswalk of old to new IRIs, and an ingestion report with conformance results.',
        'Titles and descriptions are generated from the content when the configuration has none, and flagged for review.',
        'Load into GraphDB from the results: each asset replaces its named graph, the change record is appended to the change log.',
        'Edit the ingestion configuration (namespace rules, titles, descriptions, renames, definitions) on the page; the previous version is kept as a backup.',
        'ingest/ke_ingest.py runs the same code from the command line: python3 ingest/ke_ingest.py SOURCE -o DEST.'
      ]},
      { kind: 'improved', items: [
        'Model Editors read only stored statements (no inferred rdfs:subClassOf closure), so a class appears once, under its own parent.',
        'Model Editors leave shapes graphs out of their asset lists, and recognise /vocabulary/, /taxonomy/, /ontology/ and /shapes/ IRIs as well as legacy hyphenated names.'
      ]}
    ]
  },
  {
    version: '1.3.0', date: '2026-10-15', title: 'Ontology canvas and release notes',
    groups: [
      { kind: 'new', items: [
        'Release Notes page (Reference › Release Notes); the release number on the Overview links to it.',
        'Model Editor (Ontology): choosing an ontology draws its whole class hierarchy on the canvas as a left-to-right tree, each class under its most specific parent.',
        'Model Editor (Ontology): drag a whole model — ontology, taxonomy or vocabulary — from the Models list onto the canvas; its terms are placed as their own hierarchy where you drop it.',
        'Model Editor (Ontology): “Show ontology” button redraws the edited ontology’s hierarchy (Undo restores the previous canvas).'
      ]},
      { kind: 'improved', items: [
        '“is a” lines implied by another “is a” (A is a B, B is a C ⇒ A is a C) are no longer drawn, so broad ontologies stay readable; the triples are untouched and the Inspector still lists every relation.',
        'Large hierarchies open centred on the root at a readable zoom instead of shrinking to fit.',
        'Both Model Editors find the terms of models that only use a namespace (IRI#… or IRI/…) — e.g. Ontology | Domain | Governance — unless a term is defined by another model.'
      ]},
      { kind: 'fixed', items: [
        'An empty saved canvas no longer hides an ontology when it is opened again.'
      ]}
    ]
  },
  {
    version: '1.2.0', date: '2026-10-15', title: 'Model editors on real data',
    groups: [
      { kind: 'new', items: [
        'start-workbench.command: double-click launcher for the Mac that stops an older server on port 3000, starts this folder’s proxy and opens the workbench.',
        'Model Editor (Taxonomy) supports OWL taxonomies (owl:Class + rdfs:subClassOf, as in taxonomy-core-*) as well as SKOS concept schemes.',
        'Dropping a vocabulary term on an OWL taxonomy reuses the class already linked by dc:subject (or a class with the same label), otherwise creates a class named from the label with rdfs:label, rdfs:isDefinedBy and dc:subject.'
      ]},
      { kind: 'improved', items: [
        'Model Manager restyled to match the workbench, with counts per Voc / Tax / Ont / Other tab and a filter.',
        'Model Editor (Ontology) lists BFO and RO core relations (obo:BFO_ and obo:RO_), hides deprecated ones, and finds relations of ontologies stored in the default graph.',
        'Edits go to the model’s named graph, or to the default graph when it has none.',
        'proxy.py tells the browser not to cache pages, so an updated tool appears on the next reload; it listens on IPv4 and IPv6 localhost, handles requests in parallel, prints the folder it serves and explains when port 3000 is already in use.'
      ]},
      { kind: 'fixed', items: [
        'Drag and drop in both Model Editors now uses the pointer directly — browser drag-and-drop did not work inside workbench tabs and embedded browser panes.',
        'Model Manager listed some assets twice (several labels, or a match both inside and outside a named graph).',
        'Model Editor (Taxonomy) showed “No taxonomies found” because the taxonomies are OWL ontologies, not SKOS schemes.'
      ]}
    ]
  },
  {
    version: '1.1.0', date: '2026-10-14', title: 'Model Editors',
    groups: [
      { kind: 'new', items: [
        'Model Editor (Taxonomy): pick a taxonomy, drag vocabulary terms onto it — drop on a term to make them narrower, on its top edge to make one broader; Alt/⌥ adds a second broader term.',
        'Model Editor (Ontology): load ontologies and taxonomies on the left, drag terms onto a canvas and relate them with a relation chosen from BFO.',
        'assets/ke-sparql.js: shared SPARQL helpers; every query goes through the proxy.'
      ]},
      { kind: 'improved', items: [
        'The classic Model Editor is hidden from the navigation (still in tools/).',
        'Model Manager’s Taxonomy and Edit buttons open the new editors through the proxy instead of calling GraphDB on port 7200 directly.'
      ]}
    ]
  },
  {
    version: '1.0.0', date: '2026-10-14', title: 'KE Workbench',
    groups: [
      { kind: 'new', items: [
        'One workbench shell for the modeling tools, the SSOT for rules and logic, and the agent operations dashboards, with tabs that keep their state, a GraphDB status pill and a light/dark theme.',
        'Overview page with live asset counts, tool map, §1.3 function mapping, Part III quick reference and the E.3 checklist.',
        'Standards Conformance: checks GraphDB graphs or a Turtle file against the Part III / Appendix E standards.',
        'proxy.py serves the workbench and forwards /graphdb/* to GraphDB, so there are no CORS problems.'
      ]},
      { kind: 'improved', items: [
        'All tools follow the workbench theme and open their links as workbench tabs.',
        'Model Manager: compliant base URLs are a setting (default https://www.insperity.com/ plus the legacy https://www.enablingvalue.com/).',
        'OWL / SKOS / Taxonomy metadata editors use semantic versioning for owl:versionInfo.'
      ]}
    ]
  }
];
