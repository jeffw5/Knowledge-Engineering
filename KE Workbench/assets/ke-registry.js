/* KE Workbench — tool registry (shared by the shell and the overview page). */
window.KE_REGISTRY = {
  version: '4.20.0',
  groups: [
    {
      id: 'model', label: 'Model & standards', eyebrow: 'Knowledge fabric · GraphDB',
      blurb: 'Author, inspect and check vocabularies, taxonomies and ontologies in the graph store.',
      tools: [
        { id: 'model-manager', code: 'MM', file: 'tools/model-manager.html', title: 'Model Manager', live: true,
          desc: 'Browse every vocabulary, taxonomy and ontology graph by kind; edit asset metadata, rename URIs, move triples into named graphs, and open the editors and visualizer.',
          functions: ['Artifact versioning', 'Change monitoring'], std: ['3.2', '3.3'] },
        { id: 'ingestion', code: 'IN', file: 'tools/ingestion.html', title: 'Ingestion', live: true, isNew: true,
          desc: 'Bring vocabularies, taxonomies and ontologies (Turtle, N-Triples, RDF/XML) from a folder into the standard: new IRIs, rebuilt metadata, Turtle and TriG in separate folders, a change record, and an optional load into GraphDB.',
          functions: ['Artifact versioning', 'Governance workflow', 'Integration with graph databases'], std: ['3.2', '3.3', '3.7'] },
        { id: 'conformance-review', code: 'CR', file: 'tools/conformance-review.html', title: 'Conformance Review', live: true, isNew: true,
          desc: 'Human in the loop for conformance errors: other organizations\u2019 content, acronyms, broken and foreign references, missing definitions. Works on ingested files before loading (opened from Ingestion) or on GraphDB; stage fixes or removals across vocabularies, taxonomies and ontologies and save them with a change record. Every disposition passes the AI circuit breaker gateway (§2.7).',
          functions: ['Governance workflow', 'Artifact versioning', 'Change monitoring'], std: ['2.7', '3.2', '3.3', '3.4', '3.6', '3.7', '3.8', '3.13'] },
        { id: 'pending-terms', code: 'PT', file: 'tools/pending-terms.html', title: 'Pending terms', live: true, isNew: true,
          desc: 'Labels and concept proposals that could not be resolved to an existing concept wait here (DEV and STG only) until the data steward chooses one disposition: alternate label, domain concept, core change request or reject. Each decision passes the circuit breaker gateway.',
          functions: ['Governance workflow', 'Change monitoring'], std: ['2.7', '3.4', '3.8'] },
        { id: 'model-editor-vocabulary', code: 'EV', file: 'tools/model-editor-vocabulary.html', title: 'Model Editor (Vocabulary)', live: true, isNew: true,
          desc: 'Edit an ingested vocabulary file: the vocabulary\u2019s own metadata and every term (labels, definition, notes, broader and related terms, status), add or remove terms, with conformance checked as you type. Save writes the .ttl and .trig and loads them into GraphDB.',
          functions: ['Unified modeling', 'Artifact versioning'], std: ['3.2', '3.3', '3.7'] },
        { id: 'model-editor-taxonomy', code: 'ET', file: 'tools/model-editor-taxonomy.html', title: 'Model Editor (Taxonomy)', live: true, isNew: true,
          desc: 'Pick a taxonomy, then drag one or more vocabulary terms onto it: drop on a term to make them narrower, on its top edge to make one broader.',
          functions: ['Unified modeling'], std: ['3.7', '3.8'] },
        { id: 'model-editor-ontology', code: 'EO', file: 'tools/model-editor-ontology.html', title: 'Model Editor (Ontology)', live: true, isNew: true,
          desc: 'Load imported ontologies and taxonomies on the left, drag terms onto a canvas and connect them with relations from BFO.',
          functions: ['Unified modeling'], std: ['3.1', '3.7', '3.9'] },
        { id: 'service-assembly', code: 'SA', file: 'tools/service-assembly.html', title: 'Service Assembly', live: true, isNew: true,
          desc: 'Service topology (Operational area › Domain › Service › Process, with the SIPOCM of a process one row per step) and Service › Process › Process step: the services of a domain assembly, the processes that enable each one and their steps in order, with the SIPOCM (supplier, input, process step, output, customer, measure) of every step, where each process and step is reused, the SHACL shapes and assembly checks for each service, and coverage of processes and steps by service. Read only.',
          functions: ['Impact visualization', 'Governance workflow'], std: ['3.1', '3.7', '3.9'] },
        { id: 'model-editor', code: 'ME', file: 'tools/model-editor.html', title: 'Model Editor (classic)', live: true, hidden: true,
          desc: 'The original node-level ontology editor, kept for reference.',
          functions: ['Unified modeling'], std: ['3.1', '3.7', '3.9'] },
        { id: 'relations-editor', code: 'RE', file: 'tools/relations-editor.html', title: 'Relations Editor', live: true, isNew: true,
          desc: 'Every relation in GraphDB (object, datatype and annotation properties), colour-coded by where it comes from — BFO, RO, core, core relations, classification, domain ontologies, peo-es, KE scheme. Filter by source, kind, characteristics, domain and range (with superclasses) and quality (no definition, unused, unaligned); view as a table or a sub-property hierarchy; edit label, definition, domain, range, parents, inverse and characteristics of the organization’s own relations with a change record; declare new relations. Its searchable pickers are also used by the Model Editor (Ontology).',
          functions: ['Unified modeling', 'Governance workflow'], std: ['3.1', '3.7', '3.9'] },
        { id: 'relation-taxonomy', code: 'RT', file: 'tools/relation-taxonomy.html', title: 'Relation Taxonomy', live: false,
          desc: 'Families of relations — SKOS for vocabularies and taxonomies, OWL/RDFS for ontologies — that the Model Editor offers and checks against.',
          functions: ['Unified modeling'], std: ['3.9'] },
        { id: 'standards-conformance', code: 'SC', file: 'tools/standards-conformance.html', title: 'Standards Conformance', live: true, isNew: true,
          desc: 'Runs the standards checklist of the guide in force — base URL, naming, acronyms, term definition fields, taxonomy rules, versioning, and the §3.13 jobs model §2.7 contextual relevancy relies on — against GraphDB or a Turtle file.',
          functions: ['Governance workflow', 'Change monitoring'], std: ['2.7', '3.1', '3.2', '3.3', '3.4', '3.7', '3.8', '3.11', '3.13', 'E.3'] },
        { id: 'model-visualize', code: 'MV', file: 'tools/model-visualize.html', title: 'Model Visualizer', live: true, hidden: true,
          desc: 'Hierarchy, network and cloud views of one asset. Opened from Model Manager with an asset selected.',
          functions: ['Impact visualization'], std: ['1.3'] },
        { id: 'model-metadata-owl', code: 'MO', file: 'tools/model-metadata-owl.html', title: 'OWL Metadata', live: true, hidden: true },
        { id: 'model-metadata-skos', code: 'MS', file: 'tools/model-metadata-skos.html', title: 'SKOS Metadata', live: true, hidden: true },
        { id: 'model-metadata-tax', code: 'MT', file: 'tools/model-metadata-tax.html', title: 'Taxonomy Metadata', live: true, hidden: true }
      ]
    },
    {
      // shell: 'governance' = not in the workbench navigator; KE Governance lists these tools in its own sidebar
      // (../Semantic Governance/KE Governance/governance-registry.js). The tools live here, in tools/.
      id: 'pap', shell: 'governance', label: 'Policy Authoring Point', eyebrow: 'Policies, authorities and their mapping · §3.5',
      blurb: 'The authority layer: every policy (laws, regulations, standards, organizational policies, contracts), who issued, enforces and owns it, its lifecycle and effective dates, and how policies map to each other. Ingestion from external and internal authorities lands here as candidate changes.',
      tools: [
        { id: 'policy-authoring', code: 'PA', file: 'tools/policy-authoring.html', title: 'Policy Authoring Point', live: true, isNew: true,
          desc: 'Policy register with lifecycle status, effective dates and lines of authority (issued by, enforced by, owned by); authority register; policy-to-policy mapping (implements, issued under, amends, supersedes, preempts, part of, aligns with, conflicts with); gaps ranked by impact; planned ingestion sources. Writes to the policy governance graph with change records.',
          functions: ['Governance workflow', 'Impact visualization'], std: ['3.3', '3.5'] },
        { id: 'compliance-map', code: 'CM', file: 'tools/compliance-map.html', title: 'Standards & Compliance Map', live: true, isNew: true,
          desc: 'Policies, regulations, standards, rules, constraints, calculations and logic in one graph, each found through its relations to governed SKL concepts: applicability check with a logic-gate trace, live calculations read from the SSOT, and in-page SHACL validation.',
          functions: ['Impact visualization', 'Governance workflow'], std: ['3.5'] },
        { id: 'compliance-map-guide', code: 'CG', file: 'tools/compliance-map-guide.html', title: 'Standards & Compliance Guide', live: true, isNew: true,
          desc: 'Role-based guide to the compliance map for executives, legal, compliance, risk and technical leaders.',
          functions: [], std: ['3.5'] }
      ]
    },
    {
      id: 'rules', shell: 'governance', label: 'Rules, Logic & Calcs', eyebrow: 'Single source of truth in GraphDB · §3.5',
      blurb: 'The governed rules, constraints, logic, calculations and decision questions that implement policies, each mapped to the policies it derives from. Every tool here reads and stores its data only in GraphDB.',
      tools: [
        { id: 'ssot-rules-map', code: 'RS', file: 'tools/ssot-rules-map.html', title: 'SSOT Rules, Logic & Calcs Registry', live: true,
          desc: 'How rules, standards and logic connect across the SSOT — families, keel and north-star alignment, what is new, and how each is classified in the SKL.',
          functions: ['Impact visualization'], std: ['3.5'] },
        { id: 'ssot-editor', code: 'SE', file: 'tools/ssot-editor.html', title: 'SSOT Editor', live: true,
          desc: 'Edit rules, constraints and logic with change records, impact analysis and generated policy stubs.',
          functions: ['Governance workflow', 'Artifact versioning'], std: ['3.3', '3.5'] },
        { id: 'ssot-dashboard', code: 'SD', file: 'tools/ssot-dashboard.html', title: 'Rules, Constraints & Logic', live: true,
          desc: 'Dashboard prototype of rules, constraints and logic for processes and policies.',
          functions: ['Governance workflow'], std: ['3.5'] },
        { id: 'decision-question-baseline', code: 'DQ', file: 'tools/decision-question-baseline.html', title: 'Decision Question Baseline', live: true,
          desc: 'Baseline of the decision and competency questions the knowledge must answer, with obligations, permissions and prohibitions.',
          functions: ['Governance workflow'], std: ['A.4'] }
      ]
    },
    {
      id: 'ops', label: 'Agents & operations', eyebrow: 'Operations Workbench · §1.3',
      blurb: 'Run, monitor and review the agentic fabric and the lifecycle of governed artifacts.',
      tools: [
        { id: 'operations-dashboard', code: 'OD', file: 'tools/operations-dashboard.html', title: 'Operations Dashboard', isNew: true,
          desc: 'Change log as PROV-O triples joined to the model inventory: activity, causality and root cause, domain expansion and improvement, conformance and policy compliance against the guide edition in force, where each guide retrofit item stands, and the actions to close each gap.',
          functions: ['Change monitoring', 'Impact visualization', 'Governance workflow'], std: ['3.3', '3.4', '3.11'] },
        { id: 'mapping-agent-dashboard', code: 'MA', file: 'tools/mapping-agent-dashboard.html', title: 'Mapping Agent Dashboard',
          desc: 'Simulates the domain-sovereign mapping agents: routing, SHACL → SWRL → PEP validation gate, circuit breakers, human-in-the-loop review and KGCL commits.',
          functions: ['Change monitoring', 'Governance workflow'], std: ['1.5', '2.6', '2.7'] },
        { id: 'agent-service-map', code: 'AS', file: 'tools/agent-service-map.html', title: 'Agent & Service Map',
          desc: 'Catalog of agents and microservices, their contracts, guardrails and the SSOT rules each depends on.',
          functions: ['Impact visualization'], std: ['2.6'] },
        { id: 'plm-lifecycle-dashboard', code: 'PL', file: 'tools/plm-lifecycle-dashboard.html', title: 'PLM Lifecycle Dashboard',
          desc: 'Lifecycle view of knowledge artifacts from draft to retired, with phase, buffer and critical-path tracking.',
          functions: ['Governance workflow', 'Artifact versioning'], std: ['3.3', '3.4'] }
      ]
    },
    {
      id: 'c360', label: 'Customer 360', eyebrow: 'Personas · jobs · outcomes · demand · §3.8',
      blurb: 'From persona interviews to demand planning and back: the jobs-to-be-done model in the graph, the job study, SME review and playbook, and the requirements gateway.',
      tools: [
        { id: 'appreciative-inquiry', code: 'AI', file: 'tools/appreciative-inquiry.html', title: 'Appreciative Inquiry', live: true, isNew: true,
          desc: 'Qualitative persona research: capture interviews through the 4-D cycle, code what people say into functional, emotional and social jobs, job steps and desired outcomes, and publish them to the graph.',
          functions: ['Unified modeling', 'Governance workflow'], std: ['3.8'] },
        { id: 'peo-buyer-personas', code: 'BP', file: 'tools/peo-buyer-personas.html', title: 'Persona Models', live: true,
          desc: 'Persona instances read from GraphDB, with a job pull-down showing each job\u2019s steps and desired outcomes, study scores, review status, interview evidence and demand.',
          functions: ['Impact visualization'], std: ['3.8'] },
        { id: 'job-study', code: 'JS', file: 'tools/peo-benchmark/study.html', title: 'PEO Job Study',
          desc: 'The outcome-driven benchmark: opportunity landscape, job map and PEO vs non-PEO comparison. Load survey results here; the other Customer 360 tools use the same scores.',
          functions: ['Impact visualization'], std: ['3.8'] },
        { id: 'job-study-overview', code: 'JO', file: 'tools/peo-benchmark/index.html', title: 'PEO Outcome Benchmark', hidden: true },
        { id: 'outcome-review', code: 'OR', file: 'tools/peo-outcome-review.html', title: 'PEO Outcome Review', live: true, isNew: true,
          desc: 'Business and compliance SMEs review every persona, job and outcome: verdict, suggested wording, risk flags and approved uses, then a final decision. Reviews are shared through GraphDB (one named graph per reviewer and per decision) and the Demand Gateway reads the decisions directly.',
          functions: ['Governance workflow'], std: ['3.3'] },
        { id: 'outcome-playbook', code: 'OP', file: 'tools/peo-outcome-playbook.html', title: 'PEO Outcome Playbook', isNew: true,
          desc: 'Battle cards, the Fix / Innovate / Protect / Simplify action matrix, the concept scorer and the sales advisor agent, built on the same outcomes and the scores loaded in the Job Study.',
          functions: ['Impact visualization'], std: [] },
        { id: 'demand-gateway', code: 'DG', file: 'tools/demand-gateway.html', title: 'Demand Gateway', live: true, isNew: true,
          desc: 'Requirements engineering semantic gateway: bundle under-served outcomes into demand requests, check them (traced, reviewed, evidenced, measurable, owned, unflagged) and admit them to demand planning, written back to the graph.',
          functions: ['Governance workflow', 'Artifact versioning'], std: ['3.5'] },
        { id: 'peo-buyer-personas-legacy', code: 'BL', file: 'tools/peo-buyer-personas-legacy.html', title: 'Sales Advisor Personas (legacy)', hidden: true }
      ]
    },
    {
      id: 'products', label: 'Products & Services', eyebrow: 'PEO services · personas · competitors',
      blurb: 'What the PEO delivers and how it compares: the external services of HR Service Operations mapped to the questions each persona asks, and the competitive landscape.',
      tools: [
        { id: 'peo-service-map', code: 'SM', file: 'tools/peo-service-map.html', title: 'PEO Service Map', live: true, isNew: true,
          desc: 'The external services of HR Service Operations (service line \u203a L1 domain \u203a L2 bounded context \u203a L3 domain service) joined to the Customer 360 personas, jobs and desired outcomes: every question a persona asks while getting a job done, the service that answers it, and the gaps where no service does. The market crosswalk maps every PEO Service Landscape row to the services that deliver it; Expansion proposes the domains, service lines and services to add, from Insperity\u2019s catalog, from competitors and from the semantic knowledge layer.',
          functions: ['Impact visualization'], std: ['3.8'] },
        { id: 'peo-service-landscape', code: 'SL', file: 'tools/peo-service-landscape.html', title: 'PEO Service Landscape', isNew: true,
          desc: 'Competitive intelligence: which services the major U.S. PEOs deliver (core, add-on, partner), with Insperity as the baseline column, evidence notes and sources. Copy as CSV or SKOS.',
          functions: ['Impact visualization'], std: [] }
      ]
    },
    {
      id: 'reference', label: 'Reference', eyebrow: 'Architecture & standards',
      blurb: 'The architecture and the standards the workbench applies.',
      tools: [
        { id: 'release-notes', code: 'RN', file: 'tools/release-notes.html', title: 'Release Notes', isNew: true,
          desc: 'What changed in each workbench release: new tools and features, improvements and fixes.',
          functions: ['Artifact versioning'], std: [] },
        { id: 'semantic-architecture', code: 'SA', file: 'tools/semantic-architecture.html', title: 'Semantic Architecture v7.1', isNew: true,
          desc: 'The master architecture document (titled HSGA up to 7.0), generated from the master with contents and search: SKL, semantic services, conversational and decision intelligence on SUDA holons, downstream integration, and the system views of Addendum G. The Walkthrough and the Explorer are built from it.',
          functions: [], std: ['2.1', '2.7'] },
        { id: 'hsga-walkthrough', code: 'HW', file: 'tools/hsga-walkthrough.html', title: 'Semantic Architecture Walkthrough v7.1', isNew: true,
          desc: 'The guided overview of the semantic architecture (v7.1), built from the master, read as a business or a technical SME: the thin semantic layer over existing systems, the seven-stage gateway, four governance domains, Model M, conversational and decision intelligence on SUDA holons, and Snowflake and Visier as the execution layer under the fabric.',
          functions: [], std: ['2.1', '2.7'] },
        { id: 'hsga-explorer', code: 'HX', file: 'tools/hsga-explorer.html', title: 'Semantic Architecture Explorer v7.1', isNew: true,
          desc: 'The engineering reference (v7.1), built from the master, with a business view and a technical view: system architecture, data flows, sequences and interfaces you can click through, SUDA holons, hosting and triggers, people in the loop, dbt and Snowflake Cortex, and release notes.',
          functions: [], std: ['2.1', '2.7'] },
        { id: 'hsga-overview', code: 'HS', file: 'tools/hsga-overview.html', title: 'HSGA Governance Overview (earlier)', hidden: true,
          desc: 'The earlier overview, replaced by the Semantic Architecture Explorer and the Semantic Architecture Walkthrough and kept for reference.',
          functions: [], std: ['2.1'] },
        { id: 'apqc-pcf', code: 'PC', file: 'reference/apqc-pcf/index.html', title: 'APQC PCF 7.4', isNew: true,
          desc: 'The APQC Process Classification Framework the Commercial Operations domains are built on: the version in use and APQC\u2019s links, categories 3.0 and 6.0 as a searchable outline to L5, and the 7.2.1 \u2192 7.4 crosswalk.',
          functions: ['Impact visualization'], std: ['3.9'] },
        { id: 'guide', code: 'SG', file: 'docs/Semantic_Governance_v2.1_DRAFT.pdf', title: 'Semantic Governance v2.1',
          desc: 'The standards guide: services, architecture and integration, and Part III knowledge engineering standards. The edition shown is the latest one in docs/ (assets/ke-guide.js).',
          functions: [], std: [] },
        { id: 'semantic-architecture-pdf', code: 'SP', file: 'docs/Semantic_Architecture_v7.1.pdf', title: 'Semantic Architecture v7.1 (PDF)',
          desc: 'The master document as a PDF (135 pages, Semantic Governance layout), for reading offline, printing and review.',
          functions: [], std: [] }
      ]
    }
  ]
};
/* The guide edition comes from assets/ke-guide.js (written by ingest/guide_sync.py) when the page loads it first. */
(function () {
  var g = window.KE_GUIDE;
  if (!g || !g.edition) return;
  window.KE_REGISTRY.groups.forEach(function (gr) { gr.tools.forEach(function (t) {
    if (t.id === 'guide') { t.file = g.file; t.title = 'Semantic Governance v' + g.edition; }
  }); });
})();
window.KE_TOOLS = {};
window.KE_REGISTRY.groups.forEach(function (g) { g.tools.forEach(function (t) { t.group = g.id; window.KE_TOOLS[t.id] = t; }); });
