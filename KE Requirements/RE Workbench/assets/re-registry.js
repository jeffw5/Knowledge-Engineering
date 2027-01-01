/* RE Workbench — tool registry (shared by the shell and the overview page).
   Workbench release follows MAJOR.MINOR.PATCH. MAJOR tracks the major version of the
   Requirements Engineering Architecture it implements (REA v1.x → workbench 1.x.x; REA 2.0 → workbench 2.x.x). */
window.KE_REGISTRY = {
  version: '2.8.1',
  released: '2026-12-29',
  architecture: { title: 'Requirements Engineering Architecture', version: '2.2', status: 'Draft', date: 'December 29, 2026' },
  /* Architecture editions. The documents themselves live in the KE Requirements folder (one level up,
     "Requirements Engineering Architecture v<N>.pdf"); proxy.py serves them at /architecture/ and the viewer
     (tools/architecture.html) lists every edition it finds there, newest first. The entries below add status,
     page count and notes, and their docs/ copies are used only when proxy.py is not serving the folder. */
  documents: [
    { version: '2.2', file: 'docs/Requirements_Engineering_Architecture_v2.2.pdf', status: 'Draft', date: '2026-12-29', pages: 50, current: true, implemented: true,
      role: 'Current edition. Each VOC interview records the persona profile it reveals, and the Persona Registry assembly copies it into the persona instance (12.9); the workbench sections follow RE Workbench 2.7.1 and 2.8.0 (12.8, 12.11). RE Workbench 2.8.0 implements it.',
      note: 'Version 2.2 supersedes 2.1. A minor version: section 12.9 extended, sections 12.8 and 12.11 updated, decision RE-D23.' },
    { version: '2.1', file: 'docs/Requirements_Engineering_Architecture_v2.1.pdf', status: 'Draft', date: '2026-12-29', pages: 47,
      role: 'Superseded by 2.2. Persona instances come from voice-of-the-customer interviews through the Persona Registry assembly (12.9); requirements packages are imported as Draft (12.10); the GraphDB repositories and graphs are catalogued (12.11).',
      note: 'Version 2.1 supersedes 2.0. A minor version: sections 12.9 and 12.10, decisions RE-D19 to RE-D21.' },
    { version: '2.0', file: 'docs/Requirements_Engineering_Architecture_v2.0.pdf', status: 'Draft', date: '2026-12-28', pages: 42,
      role: 'Superseded by 2.1. Three levels, mappings within and between them, strategy and policy, execution roadmaps, checks by level.',
      note: 'Version 2.0 supersedes 1.2. A major version: section 12 is replaced by the three-level requirements model; principle 4 changes and principle 9 is added.' },
    { version: '1.2', file: 'docs/Requirements_Engineering_Architecture_v1.2.pdf', status: 'Draft', date: '2026-12-28', pages: 37,
      role: 'Superseded by 2.0. Added requirements lineage (section 12).',
      note: 'Version 1.2 supersedes 1.1. It adds section 12, Requirements lineage, which the Lineage Graph implements; sections 12 to 17 of 1.1 are now 13 to 18.' },
    { version: '1.1', file: 'docs/Requirements_Engineering_Architecture_v1.1.pdf', status: 'Draft', date: '2026-12-12', pages: 28,
      role: 'Superseded by 1.2.',
      note: 'Version 1.1 supersedes 1.0 and is superseded by 1.2. The workbench tools are still built to 1.0.' },
    { version: '1.0', file: 'docs/Requirements_Engineering_Architecture_v1.0.pdf', status: 'Draft', date: '2026-12-11', pages: 19,
      role: 'First issue. Workbench 1.x implemented it.',
      note: 'Version 1.0 is the edition the workbench tools implement. It has been superseded by 1.1.' }
  ],
  releases: [
    { version: '2.8.1', date: '2026-12-30', cls: 'Patch (click to highlight relationships in the lineage graph)', rea: '2.2',
      changes: [
        'Outcome Approval, Feature Approval and Lineage Lanes: clicking an element in the graph selects it again (the click was lost while the canvas held the pointer) and highlights everything directly related to it, with the name of each relationship. The rest of the graph is dimmed; clicking the background clears it.',
        'The panel lists the upstream and downstream relationships of the selected element, including those in hidden lanes. Full lineage, Upstream and Downstream widen the highlight and stay on for the next click; Zoom to highlighted brings it all on screen.'
      ] },
    { version: '2.8.0', date: '2026-12-29', cls: 'Minor (persona profile from the VOC interview; implements REA 2.2)', rea: '2.2',
      changes: [
        'VOC (Persona Interviews): each interview has a Persona profile section with the Persona Registry profile fields an interview can tell you (party, demographics, values and motivations, preferences, history, channel; no names or contact details). They are published as profile attributes of the interview (Persona registry ontology 0.3.0 terms, prov:wasDerivedFrom the interview). Synthesis adds Persona profiles from interviews: for each persona, what its interviews say field by field, how many said it, and the gaps. Persona Registry, Import VOC interviews, copies them into the new persona instance\'s profile.',
        'Architecture: the workbench implements Requirements Engineering Architecture 2.2 (Draft, 29 December 2026), which records the persona profile with the interview (section 12.9, decision RE-D23) and brings sections 12.8 and 12.11 in line with this release and 2.7.1. The Architecture page opens 2.2.'
      ] },
    { version: '2.7.1', date: '2026-12-29', cls: 'Patch (VOC interviews, Persona Registry job maps and graph diagram)', rea: '2.1',
      changes: [
        'Appreciative Inquiry is renamed VOC (Persona Interviews) in 01 Outcomes, its sidebar code becomes VI, and the pages that point to it use the new name. Its left panel lists every persona with its number of interviews, in a list that scrolls on its own; choosing a persona shows only its interviews, and the + beside a persona starts a new interview for it.',
        'Persona Registry: Jobs, steps and outcomes is laid out as a job map. Jobs sit in a strip at the top; the selected job shows its steps in order as cards, coloured by universal job step, with a bar of the steps it covers. Click a step to edit its stage, its wording and its desired outcomes below the map, and move it earlier or later. Removing a job, or a step that has outcomes, asks first.',
        'Persona Registry: the Graph tab draws the persona instance as a diagram instead of showing only its Turtle. Sources, parties and roles on the left, then the instance with its profile and assembly run, its jobs, job steps and desired outcomes. Click a node for its triples, record graph and links; Expand shows the diagram across the whole window; Turtle shows the text as before. The diagram is drawn from the same Turtle that is saved, with no outside libraries.'
      ] },
    { version: '2.7.0', date: '2026-12-29', cls: 'Minor (REG level records in their own instance repository; persona profiles; showcase data)', rea: '2.1',
      changes: [
        'The REG uses two repositories (REA 2.1 \u00a712.11, Semantic Governance 2.5 IG-01 to IG-03). Its level records, the features, sub-features, stakeholder needs, shall-statements, acceptance criteria, design records and the outcome-level records it pins (persona types and instances, jobs, steps, outcomes, scores, value gaps, demand), live in instances-requirements, one record graph each under https://www.insperity.com/graph/requirements/{class}/{id}. Their IRIs do not change. The reg repository keeps the REG ontology and the records that govern the REG: pins, policies, reviews, suspect links, roadmaps, baselines and their snapshots, check runs, generated outputs and change records.',
        'Every REG page reads and writes both repositories; the header shows them. Records written by 2.0 to 2.6 into the reg graphs move to their record graphs on the next save, or at once from the Graph Catalog (Move level records). Create the instances-requirements repository from any page, REG Explorer or the Graph Catalog.',
        'Persona profiles are their own records in instances-customer-360 (profile/{id}, pr:persona-profile, Persona registry ontology 0.3.0, Customer 360 instance shapes 0.2.0); the persona instance links to its profile. Jobs, steps and outcomes the Persona Registry adds sit in job/{id}-persona and its siblings, so they never overwrite the jobs Appreciative Inquiry coded from the same interview.',
        'Showcase data (Graph Catalog): one synthetic worked example of the whole flow, from three VOC interviews through Appreciative Inquiry, persona instances and profiles, SME review, Job Study and demand requests, to the REG pins, features and sub-features, shall-statements, design records, mappings and stored check runs, with deliberate defects for the checks to find. It loads only into empty instance repositories and an empty REG and is removed graph by graph. See data/showcase/README.md.',
        'The triple audit (audit_graphdb.py) counts across value-kb, instances-customer-360, instances-requirements and reg.'
      ] },
    { version: '2.6.0', date: '2026-12-29', cls: 'Minor (Customer 360 pages move in; every page on its GraphDB graphs)', rea: '2.1',
      changes: [
        'The Customer 360 pages now live in the workbench instead of the KE Workbench: Appreciative Inquiry, Personas, Job Study (with Benchmark Themes, Jobs and Personas), Outcome Review, Outcome Playbook and Demand Gateway. Their sidebar entries open the local pages; tabs saved by earlier releases reopen at the new pages. The KE Workbench retires its Customer 360 group (KE Workbench 4.21.0).',
        'Graph Catalog (06 Govern & operate): every GraphDB repository and named graph the workbench reads and writes, as set out in REA 2.1 \u00a712.11, with triple counts. It creates instances-customer-360, loads the Customer 360 model into value-kb, migrates persona-instances, and copies interviews, demand requests, reviews and decisions written by earlier releases into their instance graphs.',
        'Customer 360 Pin is now Customer Evidence Pin (same id, same code path): it pins the customer evidence, not the whole Customer 360 model.',
        'Instance data goes to the instances-customer-360 repository, one record graph per record under its class graph (https://www.insperity.com/graph/customer-360/{class}/{id}): VOC interviews and their documents, persona interviews, persons, organizations, titles, roles, jobs, job steps, desired outcomes, persona instances (assemblies of those parts), outcome reviews, Job Study results, demand requests and evidence decisions. The model and reference data stay in value-kb.',
        'No page reads bundled or example data as if it were real. Without GraphDB the Customer 360 pages say so and save nothing; Job Study and Outcome Playbook offer a clearly marked preview with example data that is never saved.',
        'Job Study results are saved to GraphDB (job-study graph) instead of the browser, so every page and every user sees the same scores.',
        'Appreciative Inquiry records the VOC interview document (location, media type, checksum, personal-data screening) and publishes each interview as its parts. New interview ids are VOC-nnnn.',
        'Persona Registry saves each persona instance as an assembly over the person, organization, title, role, job, job step and outcome graphs (Semantic Governance 2.5 IG-01 to IG-08, Semantic Architecture 7.3 \u00a78.6).'
      ] },
    { version: '2.5.0', date: '2026-12-29', cls: 'Minor (Import requirements package; REA 2.1)', rea: '2.1',
      changes: [
        'REG Explorer: Import requirements package loads a REG requirements package (JSON, format ke-reg-requirements-package 1.0) into the REG. It previews what will be added, what conflicts with records already in the REG and what is already present, lists references the package and the REG cannot resolve, and imports only when the package is valid.',
        'Every imported record lands as Draft (requirements) or Proposed (everything else), whatever the package says: nothing is approved by an import (REA 2.1 RE-D21). An id already in the REG is skipped unless you choose to replace it; identical records are left alone. The import is written to the change log and to the model metadata with the package id and version.',
        'The first package is REQ-VOC 0.1.0 (KE Requirements/Requirements Packages): VOC interview ingestion, the Customer 360 instance graphs and the Persona Registry assembly: 3 internal personas, 4 jobs, 8 steps, 10 desired outcomes, 15 features and sub-features, 18 shall-statements with acceptance criteria, 11 agents and services, and the SKL, SSOT and registry roadmap items.',
        'Architecture: REA 2.1 (Draft) is the current edition. The Persona Registry page still writes the 2.4.0 persona-instances graphs; it moves to the assembly over instances-customer-360 (Semantic Governance 2.5, Semantic Architecture 7.3) with requirements FR-VOC-011 to FR-VOC-016.'
      ] },
    { version: '2.4.0', date: '2026-12-29', cls: 'Minor (Persona Registry: one persona instance per VOC interview)', rea: '2.0',
      changes: [
        'A persona instance is one voice-of-the-customer (VOC) interview: one real internal or external Customer. Each is its own named graph in the GraphDB repository persona-instances (…/graph/persona-registry/<id>), so instance data stays out of the SKL.',
        'The persona model is the SKL Core Domain: instances are core:persona (pr:PersonaInstance), jobs core:job (functional or emotional), job steps core:job-step (functional jobs only, core:isStepOf), desired outcomes core:desired-outcome (core:outcomeOf a step). Jobs-to-be-done types are kept too, so Customer 360 tools read them.',
        'The profile has seven facets, each value classified by an SKL persona or party taxonomy concept: Identification, Demographics, Party (internal or external customer, the party represented, role), Preferences, Type (persona type and segment), History and Event (the VOC interview: date, interviewer, channel).',
        'Jobs can start from a PEO Outcome Benchmark template (with its steps and, optionally, its desired outcomes) and be reworded in the Customer\'s language, or be written from scratch. The benchmark client personas are now persona types, and its jobs, steps and outcomes templates.',
        'Import VOC interviews creates one persona instance for each Appreciative Inquiry interview in Customer 360 that is not yet in the registry.',
        'Pin into the REG: instances pin as REG persona instances of their type; template-derived jobs, steps and outcomes add the instance as evidence to the template\'s REG record, and the instance\'s own become REG records of their own, so nothing is pinned twice. Customer 360 Pin does the same.',
        'Persona Instances folder: persona-registry-ontology-0.1.0.ttl (a thin, proposed registry layer: PersonaInstance, ProfileAttribute, the seven facets) and persona-types-and-templates-0.4.0.trig (replaces persona-instances-0.4.0.trig, moved to _to_delete).'
      ] },
    { version: '2.3.0', date: '2026-12-28', cls: 'Minor (persona-instances repository)', rea: '2.0',
      changes: [
        'Persona instances, jobs, job steps and desired outcomes (functional and emotional) live in a GraphDB repository of their own, persona-instances, beside value-kb (Customer 360) and reg (the REG). They are instances of the Persona Model, Job Model, Job Steps and Outcomes, typed by the jobs-to-be-done ontology and Baseline Core v1.0.',
        'Persona Instances/persona-instances-0.4.0.trig: the Persona Instances folder\'s PEO Outcome Benchmark set with the persona-jobs 0.4.0 files in place of the ones they supersede: 7 persona instances, 42 jobs (22 core functional, 4 consumption chain, 16 emotional), 189 job steps on 8 universal stages, 224 desired outcomes, with the model and vocabularies (9,666 triples in 10 named graphs).',
        'Persona Registry works on that repository: create it, load the data, add and edit persona instances (name, definition, titles, buying role, context, goal, emotional jobs) and the jobs they execute or take part in (written both ways), and see each persona\'s job steps and outcomes. Pin into the REG copies everything into the REG with skos:exactMatch to the source.',
        'Customer 360 Pin reads persona, job, job step and outcome instances from persona-instances when it is there, and interviews, reviews and demand from value-kb.'
      ] },
    { version: '2.2.0', date: '2026-12-28', cls: 'Minor (no sample data)', rea: '2.0',
      changes: [
        'The workbench no longer loads the sample model. With nothing pulled from GraphDB, every page starts from an empty REG; a browser copy of the sample left by an earlier release is set aside. The Reset sample button is gone.',
        'The data-source control says exactly why GraphDB cannot be reached and what to do: opened from disk or not through the repository server (with the localhost:3000 address to open), server running but GraphDB not answering, or GraphDB running without a reg repository.',
        'Initialize empty REG is offered wherever it applies: the control on every page and REG Explorer (06 Govern & operate). When GraphDB has no reg repository, Create the reg repository makes it first. The confirm step says when initializing would replace a REG that already has content.',
        'REG Explorer: Initialize empty REG is the main action; Write browser copy to the REG is removed (Push browser copy remains).'
      ] },
    { version: '2.1.0', date: '2026-12-28', cls: 'Minor (overview, Persona Registry, GraphDB data)', rea: '2.0',
      changes: [
        'Overview: the value story, the Right Value anchors and the reference library are back (2.0 had dropped them by mistake), with an introduction written for business readers and three promises (start from a real Customer, spend where the gap is biggest, review at every level).',
        'Overview: a new interactive end-to-end flow, from what Customers want to what they get, in six stages and four design reviews, with strategy and policy above and the feedback loop below. Click a stage or review, or walk through it, to see what happens there, who decides, what it is checked by and its live figures from the REG.',
        'Overview: a new Design reviews section. Each of the four reviews (outcome, feature, design review and baseline, verification) asks one plain question about value, shows who decides and what stops work, with a bar of where it stands now; the golden thread follows one shall-statement back to its Customer and strategy and forward to verification.',
        'New Persona Registry (01 Outcomes, in place of the Persona Models link): persona models and persona instances, internal or external, with organization, role, segment, evidence, status and steward. Add and edit instances and models in the REG; each change is logged. Instances pinned from Customer 360 keep their source link, and the REG-owned fields survive a re-pin. Persona Models in Customer 360 opens from the registry.',
        'Every tool now says where its figures come from. The Reset sample model button is replaced by a data-source control: connected to GraphDB, it shows the repository, triple count and pull time and offers Reload from GraphDB; with an empty REG it points to REG Explorer; offline, a banner says the page shows the sample model, with Connect to GraphDB (Reset sample stays available offline only). Baseline & Generation and Trace & Verification work on the REG pulled from GraphDB.',
        'REG Explorer adds Initialize empty REG: starts the REG with no sample data, ready for Customer 360 and the Business Architecture to be pinned in.',
        'REG ontology 2.1.0: job:customerKind, job:organization and job:role; persona instances store segment as job:segment and evidence as dcterms:source. A browser copy of the sample is upgraded in place. CHG-003: the persona stage now opens the Persona Registry (rule file regenerated; shapes unchanged).'
      ] },
    { version: '2.0.0', date: '2026-12-28', cls: 'Major (REA 2.0: three levels)', rea: '2.0',
      changes: [
        'Built to Requirements Engineering Architecture 2.0: requirements are engineered at three levels, desired outcomes, requirements (features and sub-features) and specifications (SysML v2), each with its own mappings and checks, traced back to strategy and policy and forward to the execution roadmaps for the SSOT, SKL updates and the Semantic Services registry.',
        'The sidebar is grouped by level: Outcomes, Requirements, Specifications, Baseline & execution, then Lineage, Govern & operate and Reference. Each level has a Mappings page and a Checks page. REG Explorer moves to Govern & operate.',
        'New tools: Feature Authoring (features and sub-features from approved outcomes ranked by value gap, demand requests promoted, outcome policies carried, sub-features proposed by the decomposition agent for review); Strategy & Policy (pins Business Architecture 2.0 objectives and capabilities, links outcomes and features to them, policy kinds and policy carried down); Mappings at each level (refines, depends on, conflicts with, contributes to, conflict resolutions); Execution Roadmap (SSOT change requests, SKL update requests and registry entry proposals by wave, with a CSV download); Checks at each level.',
        'RE Authoring starts a shall-statement from an approved feature or sub-feature and inherits its outcomes and policies; a shall-statement is now part of the specification level.',
        'Lineage rule set LIN 0.2.0 (change package CHG-003) replaces LIN 0.1.0: 33 rules by level (LO, LR, LS, LX, RM) and measures LM-01 to LM-07, generated from the same source as the SSOT shapes. On the sample the workbench and pySHACL report the same violations. Lineage Lanes adds strategy, policy and roadmap lanes, mapping and conflict links, and the guide for 2.0.',
        'Baselines record the Business Architecture pin beside the Customer 360 pin (LX-04), and Baseline & Generation refuses a freeze until both exist. The lineage version graph now carries objectives, capabilities and policies.',
        'REG ontology 2.0.0 adds the REA 2.0 section 6.7 terms: the map: mapping vocabulary, strategic objectives and capabilities, policy kinds, execution roadmaps and roadmap items, registry entry and status on design elements, and the strategy pin. A REG initialized before 2.0 should be initialized again from REG Explorer; a browser copy of the sample gets the new records on first load.',
        'The sample model adds pinned strategy, policy kinds, value gaps, mappings, roadmaps and registry entries, with new seeded defects: OUT-04 and OUT-05 conflict unresolved (LO-07), FT-04 does not carry POL-03 (LR-07), OUT-08 has no value gap (LO-09) and DE-03 has no registry entry (RM-01).'
      ] },
    { version: '1.10.0', date: '2026-12-28', cls: 'Minor (REG base IRI, tool added, new REG records)', rea: '1.0; 1.2 §12',
      changes: [
        'The REG base IRI is https://www.insperity.com/, laid out like the other Insperity graphs: terms under ontology/reg/ (req#, job#, dp#, spec#, pm#, gov#), records under resource/reg/<kind>/<id>, named graphs under graph/reg/ with version graphs as graph/reg/<name>/<semver>. The placeholder http://example.org/reg/ is retired; a REG written under it is detected and REG Explorer says to initialize the REG again, which writes the browser model under the new base.',
        'Adds Customer 360 Pin to Personas & outcomes. It reads Customer 360 from GraphDB value-kb (offline, from the bundled Turtle with persona-jobs 0.4.0) and copies personas, jobs, job map steps, desired outcomes, interviews as persona instances with their outcome evidence, Outcome Review verdicts and decisions as reviews, Job Study value-gap scores and Demand Gateway requests into the REG lifecycle graph. Every copy keeps skos:exactMatch to its Customer 360 IRI; every pin is a gov:SourcePin. An outcome that changed in Customer 360, or is no longer approved, flags its downstream links as suspect (LIN-015).',
        'Value-gap scores are triples: job:OpportunityScore per outcome and segment (importance, satisfaction, opportunity, sample size) and job:ValueGap per outcome (gap between segments, confidence interval, significance, playbook action). Example data is marked job:exampleData true.',
        'Every consistency and lineage check run is a gov:CheckRun in the verification graph, and the findings of the latest run of each source are req:RequirementsFinding records (gov:LineageFinding or req:ConsistencyFinding) with rule, severity, subject and disposition. Runs are recorded by the Consistency & Conflict Analyzer, Lineage Lanes, the baseline gate and Customer 360 Pin whenever the result changes.',
        'Freezing a baseline stores its readable specification, SysML v2 text, OSLC RM/QM Turtle and JSON-LD build packet as spec:GeneratedArtifact records in a new generated graph, with format, file name, hash and the baseline they came from. Baselines frozen before 1.10.0 get theirs the first time Baseline & Generation opens. The outputs now name the REG nodes they describe.',
        'A baseline also writes a lineage/<version> graph with the personas, persona instances, jobs, steps, outcomes, features, reviews and scores it was traced to, and names the Customer 360 pin (spec:sourcePin).',
        'REG ontology 1.7.0 adds the terms for these records. REG Explorer gains three queries: value gaps by outcome, latest check findings and outputs generated with each baseline. audit_graphdb.py checks all of it.'
      ] },
    { version: '1.9.0', date: '2026-12-28', cls: 'Minor (overview)', rea: '1.0; 1.2 §12',
      changes: [
        'The Overview leads with the value-driven approach: Providers and Partners create products and services that deliver the outcomes Customers, internal and external, desire; the value gap between desired and delivered outcomes is the opportunity requirements turn into specifications. Includes the Measuring the Value Gap diagram and the three Right Value anchors (Planet, People, Profit).',
        'Adds an end-to-end flow from persona instance, job and desired outcomes through the value gap, outcome review, features, feature review, requirements, SysML v2 specification, consistency, baseline and trace to delivered outcomes and Customer feedback. Each step is numbered as its sidebar group and opens its tool.',
        'Adds a reference library: The Right Value, Measuring Value and Measuring the Value Gap (The Value Enablement Group), with a picture viewer and the PDFs in docs/value, and Requirements Engineering Architecture 1.2.'
      ] },
    { version: '1.8.0', date: '2026-12-28', cls: 'Minor (tool restored, tool renamed)', rea: '1.0; 1.2 §12',
      changes: [
        'Restores the RDSG Lineage Graph to the Lineage group, unchanged from the page built for RDSG: the Step 1 to Step 9 context bundle with its force, radial, cluster and hierarchical layouts, Right Value anchors, filters, Trace Full Lineage and triple inspector. It had been set aside in release 1.3.0.',
        'The REG lineage view added in 1.6.0 is now called Lineage Lanes, a second link in the same group. Outcome Approval and Feature Approval remain its review views.',
        'Requirements Engineering Architecture 1.2 section 12.5 and the CHG-002 rule texts now name both views.'
      ] },
    { version: '1.7.0', date: '2026-12-28', cls: 'Minor (navigation)', rea: '1.0; 1.2 §12',
      changes: [
        'The sidebar follows the lineage flow of Requirements Engineering Architecture 1.2 §12: Personas & outcomes, Outcome review, Features & sub-features, Feature review, Requirements, Specification (SysML v2), Consistency & conflicts, Baseline & generation, Trace & validation, then Lineage, Govern & operate and Reference.',
        'The KE Workbench tools for the first stages open here as tabs, by relative path: Appreciative Inquiry, Persona Models and PEO Job Study (Personas & outcomes), PEO Outcome Review (Outcome review) and Demand Gateway (Features & sub-features). They read the KE graph as they do in the KE Workbench; the repository server serves both workbenches.',
        'Adds Outcome Approval and Feature Approval: review views of the Lineage Graph that list the outcomes, or the features and sub-features, awaiting approval in the REG, with their lineage and rule results, and record the decision as a gov:Review.',
        'REG Explorer moves to Features & sub-features, where the lifecycle catalog is edited; it still holds the GraphDB connection and the SPARQL console.',
        'Reference holds the Requirements Engineering Architecture (1.2 current) and these release notes.'
      ] },
    { version: '1.6.0', date: '2026-12-28', cls: 'Minor (tool added)', rea: '1.0; 1.2 §12',
      changes: [
        'Adds the Lineage Graph (new Lineage group), built to Requirements Engineering Architecture 1.2 section 12. It replaces the static RDSG Requirements Lineage Graph, which never read the REG.',
        'The graph draws the full chain in stage lanes from strategy and persona instance through outcome, outcome review, feature, sub-feature, feature review, need and requirement, specification, findings and baseline to verification, with the Planet, People and Profit anchors and suspect links. Any element traces upstream and downstream; Lanes and Force layouts; filters by stage, anchor and rule.',
        'Runs the lineage rule set LIN 0.1.0 (LIN-001 to LIN-016) and measures LIN-M01 to LIN-M04. The rules are SSOT items proposed in change package CHG-002; assets/re-lineage-rules.js is generated from the same source and mirrors them so the workbench can check lineage offline. Each violation shows on its element with the fix and the tool where it is made.',
        'Records reviews of outcomes and features as gov:Review (only a person with decision rights approves; an agent recommends), flags suspect links when an approved item is sent back, clears suspect links and accepts advisory findings, each with a change record.',
        'Shows the seven proposed Semantic Services registry entries (group ss-reg) and three agent skills that support the REG, and a how-to guide.',
        'The REG ontology (1.6.0) adds persona instances, functional and emotional outcomes, outcome and feature reviews, features that address outcomes, generated sub-features, suspect links and the lineage rule set a baseline pins. The sample model adds four persona instances, three emotional outcomes, 17 reviews, a suspect link and five deliberate lineage defects.',
        'Baseline & Generation refuses a freeze while a blocking lineage violation or an unaccepted lineage advisory is open, and records the SSOT snapshot and the lineage rule set on each baseline (LIN-013).',
        'Adds Requirements Engineering Architecture 1.2 to the architecture viewer as the current edition.'
      ] },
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
  /* Groups follow the lineage flow of REA v1.2 §12: persona and outcome, outcome review, features, feature review,
     requirements, specification, consistency, baseline, trace, then lineage, governance and reference.
     From 2.6 the Customer 360 pages (Appreciative Inquiry, Persona Models, PEO Job Study, PEO Outcome Review, PEO Outcome Playbook,
     Demand Gateway) are part of this workbench; the KE Workbench's Customer 360 group is retired. Tool ids that began with ke- are kept so
     saved tabs and links still resolve. */
  groups: [
    {
      id: 'outcomes', label: 'Outcomes', eyebrow: 'Level 1 · desired outcomes · REA 2.0 §12.1–12.3',
      blurb: 'Desired outcomes of persona jobs, captured and scored in Customer 360, pinned into the REG with the strategy and policy they serve, mapped within the level and approved by the outcome owner.',
      tools: [
        { id: 'ke-inquiry', code: 'VI', file: 'tools/appreciative-inquiry.html', title: 'VOC (Persona Interviews)', live: true,
          desc: 'Capture VOC interviews through the appreciative inquiry 4-D cycle and code them into functional, emotional and social jobs, job steps and desired outcomes. Publishing writes the VOC interview, persona interview, job, job step and desired outcome graphs of instances-customer-360.',
          functions: ['Authoring service'], std: ['12.1'] },
        { id: 'persona-registry', code: 'PR', file: 'tools/persona-registry.html', title: 'Persona Registry', live: true, isNew: true,
          desc: 'One persona instance per VOC interview, assembled in instances-customer-360 from its parts: the interview, the person, organization, title and customer role it represents, its profile (seven facets), and its functional and emotional jobs, steps and desired outcomes. Benchmark jobs from value-kb as templates; pin into the REG.',
          functions: ['Authoring service', 'Trace service'], std: ['12.1'] },
        { id: 'ke-job-study', code: 'JS', file: 'tools/peo-benchmark/study.html', title: 'PEO Job Study', live: true,
          desc: 'The outcome-driven benchmark: opportunity landscape, job map and scores for every outcome. Loading a results CSV writes the scores to the job-study graph of instances-customer-360; every tool uses the newest set.',
          functions: ['Analysis service'], std: ['12.1'] },
        { id: 'c360-pin', code: 'EP', file: 'tools/c360-pin.html', title: 'Customer Evidence Pin', live: true,
          desc: 'Formerly Customer 360 Pin. Pins the customer evidence (persona types and instances, jobs, job steps, outcomes, interview evidence, Outcome Review decisions, Job Study scores and demand requests from value-kb and instances-customer-360) into the REG as a recorded snapshot, each record with skos:exactMatch to its source.',
          functions: ['Authoring service', 'Trace service'], std: ['12.1'] },
        { id: 'strategy-policy', code: 'SP', file: 'tools/strategy-policy.html', title: 'Strategy & Policy', live: true, isNew: true,
          desc: 'Pins Business Architecture objectives and capabilities; links outcomes and features to them; policy kinds (regulation, standard, guideline, internal policy) and policy carried from outcomes to features to shall-statements.',
          functions: ['Authoring service', 'Trace service'], std: ['12.3'] },
        { id: 'ke-outcome-review', code: 'OR', file: 'tools/peo-outcome-review.html', title: 'PEO Outcome Review', live: true,
          desc: 'Business and compliance SMEs review every persona, job and outcome: verdict, suggested wording, risk flags and a final decision, one record graph per reviewer and per decision in the outcome-review graph of instances-customer-360.',
          functions: ['Analysis service'], std: ['12.3'] },
        { id: 'ke-outcome-playbook', code: 'PB', file: 'tools/peo-outcome-playbook.html', title: 'PEO Outcome Playbook', live: true, isNew: true,
          desc: 'Battle cards, the Fix / Innovate / Protect / Simplify action matrix, the concept scorer and the sales advisor agent, built on the reviewed outcomes and the newest Job Study results in GraphDB.',
          functions: ['Analysis service'], std: ['12.1'] },
        { id: 'outcome-approval', code: 'OA', file: 'tools/lineage.html?view=oreview', title: 'Outcome Approval', live: true,
          desc: 'The outcomes awaiting approval in the REG, with their strategy, policy, evidence and rule results. The outcome owner records the decision as a gov:Review; an agent may only recommend (LO-05).',
          functions: ['Validation service'], std: ['12.6'] },
        { id: 'map-outcome', code: 'OM', file: 'tools/mappings.html?level=outcome', title: 'Outcome Mappings', live: true, isNew: true,
          desc: 'Refines, depends on, conflicts with and contributes to between outcomes, with conflict resolutions (LO-06, LO-07).',
          functions: ['Authoring service'], std: ['12.2'] },
        { id: 'checks-outcome', code: 'OC', file: 'tools/level-checks.html?level=outcome', title: 'Outcome Checks', live: true, isNew: true,
          desc: 'The outcome-level rules LO-01 to LO-09 and outcome readiness (LM-01), with each violation and where to fix it.',
          functions: ['Validation service'], std: ['12.5'] }
      ]
    },
    {
      id: 'requirements', label: 'Requirements', eyebrow: 'Level 2 · features and sub-features · REA 2.0 §12.1–12.2',
      blurb: 'The features and sub-features that move approved outcomes: authored from the value gap or promoted from demand requests, decomposed, mapped within the level and approved by the product owner with the architect.',
      tools: [
        { id: 'ke-demand-gateway', code: 'DG', file: 'tools/demand-gateway.html', title: 'Demand Gateway', live: true,
          desc: 'Bundle under-served outcomes into demand requests, check them (traced, reviewed, evidenced, measurable, owned) and admit them to demand planning; each request is a record graph in the demand-request graph of instances-customer-360.',
          functions: ['Authoring service'], std: ['12.1'] },
        { id: 'feature-authoring', code: 'FW', file: 'tools/feature-authoring.html', title: 'Feature Authoring', live: true, isNew: true,
          desc: 'Features and sub-features from approved outcomes ranked by value gap; promotes demand requests; carries outcome policies; the decomposition agent proposes sub-features for review.',
          functions: ['Authoring service'], std: ['12.1'] },
        { id: 'feature-approval', code: 'FA', file: 'tools/lineage.html?view=freview', title: 'Feature Approval', live: true,
          desc: 'The features and sub-features awaiting approval, with the outcomes they address, who proposed them, their reviews and rule results. Sending an approved item back flags its downstream links suspect (LX-02).',
          functions: ['Validation service'], std: ['12.6'] },
        { id: 'map-requirement', code: 'RM', file: 'tools/mappings.html?level=requirement', title: 'Requirement Mappings', live: true, isNew: true,
          desc: 'Depends on, conflicts with and contributes to between features, with conflict resolutions (LR-05, LR-06).',
          functions: ['Authoring service'], std: ['12.2'] },
        { id: 'checks-requirement', code: 'RC', file: 'tools/level-checks.html?level=requirement', title: 'Requirement Checks', live: true, isNew: true,
          desc: 'The requirement-level rules LR-01 to LR-09, coverage (LM-02) and requirement readiness (LM-03).',
          functions: ['Validation service'], std: ['12.5'] }
      ]
    },
    {
      id: 'specifications', label: 'Specifications', eyebrow: 'Level 3 · SysML v2 · REA 2.0 §12.1; §6–9',
      blurb: 'The SysML v2 model of each approved requirement: shall-statements written from an approved feature, design parameters, design elements and interfaces, the consistency checks and the specification-level rules.',
      tools: [
        { id: 'authoring', code: 'AU', file: 'tools/re-authoring.html', title: 'RE Authoring',
          desc: 'Shall-statements, started from an approved feature or sub-feature (inheriting its outcomes and policies): stakeholder need, STPA, the structured statement, SKL binding, attributes, decomposition, acceptance criteria, design parameters and a pre-flight of the checks.',
          functions: ['Authoring service'], std: ['6.1', '6.4', '7', '8', '12.1'] },
        { id: 'spec-layer', code: 'SL', file: 'tools/spec-layer.html', title: 'Specification Layer',
          desc: 'Requirements in structured form bound to SKL concepts, design elements and SKL-typed interfaces, the [A] FR→DP and [B] DP→PV matrices with coupling highlighted, and a live SysML v2 preview with measurable bounds as constraints (REA v1.1 §6.5).',
          functions: ['Authoring service'], std: ['6.2', '6.3', '6.4', '7'] },
        { id: 'map-specification', code: 'SM', file: 'tools/mappings.html?level=specification', title: 'Specification Mappings', live: true, isNew: true,
          desc: 'Depends on and conflicts with between shall-statements; refines is set where a statement is decomposed (LX-01).',
          functions: ['Authoring service'], std: ['12.2'] },
        { id: 'consistency', code: 'CC', file: 'tools/consistency.html', title: 'Consistency & Conflict Analyzer',
          desc: 'Runs the eleven checks of REA §8 over the REG model. Deterministic checks block the baseline; model-assisted checks advise. Each finding is a req:RequirementsFinding with its RDSG mechanism and a fix you can apply.',
          functions: ['Validation service', 'Analysis service'], std: ['9', '11'] },
        { id: 'checks-specification', code: 'SC', file: 'tools/level-checks.html?level=specification', title: 'Specification Checks', live: true, isNew: true,
          desc: 'The specification-level rules LS-01 to LS-06, including the section 9 consistency checks, and specification completeness (LM-04).',
          functions: ['Validation service'], std: ['12.5', '9'] }
      ]
    },
    {
      id: 'release', label: 'Baseline & execution', eyebrow: 'Across levels · REA 2.0 §12.4–12.5; §10',
      blurb: 'Baselines that pin what they were traced to and store their generated specifications, verification against them, and the execution roadmaps for the SSOT, SKL updates and the Semantic Services registry.',
      tools: [
        { id: 'baseline', code: 'BG', file: 'tools/baseline.html', title: 'Baseline & Generation',
          desc: 'Freeze an immutable, versioned baseline once no blocking finding or lineage violation is open, pinning the SKL, SSOT and lineage rule set. Generate SysML v2 text, OSLC RM/QM Turtle, a JSON-LD build packet and a readable specification per design element, and compare baselines.',
          functions: ['Baseline service', 'Generation service'], std: ['10', '12.4', '12.5'] },
        { id: 'trace', code: 'TV', file: 'tools/trace.html', title: 'Trace & Verification',
          desc: 'The KE Virtual Team cycle for each design element: request, receive, build, verify, close the trace. Record VerificationResults and see L1–L4 trace closure from need to result.',
          functions: ['Trace service'], std: ['11', '14'] },
        { id: 'roadmap', code: 'ER', file: 'tools/roadmap.html', title: 'Execution Roadmap', live: true, isNew: true,
          desc: 'SSOT change requests, SKL update requests and registry entry proposals in waves with owners, each tracing back to what it fulfils; proposes registry entries for agents and services; downloads the roadmap (RM-01 to RM-04).',
          functions: ['Generation service'], std: ['12.4'] },
        { id: 'checks-release', code: 'XC', file: 'tools/level-checks.html?level=release', title: 'Release Checks', live: true, isNew: true,
          desc: 'The rules across levels and at release (LX-01 to LX-05) and for the execution roadmaps (RM-01 to RM-04), with verification closure, roadmap coverage and open violations by level.',
          functions: ['Validation service'], std: ['12.5'] }
      ]
    },
    {
      id: 'lineage', label: 'Lineage', eyebrow: 'The three levels in one picture · REA 2.0 §12',
      blurb: 'The RDSG Lineage Graph, kept as built for RDSG, and Lineage Lanes, which draws the three levels from the REG with strategy and policy before them and the roadmaps after.',
      tools: [
        { id: 'rdsg-lineage', code: 'RL', file: 'tools/rdsg-lineage-graph.html', title: 'RDSG Lineage Graph',
          desc: 'The original RDSG Requirements Lineage Graph, kept as built: the Enterprise Risk Assessment requirement context bundle from Step 1 to Step 9 as a triplestore explorer, with force, radial, cluster and hierarchical layouts, filters by lifecycle stage, Right Value anchor, type and status, Trace Full Lineage and a triple inspector. Every requirement links to its Planet, People or Profit anchor. It shows its own RDSG demonstration set, not the REG.',
          functions: ['Trace service'], std: ['12'] },
        { id: 'lineage', code: 'LL', file: 'tools/lineage.html', title: 'Lineage Lanes', live: true,
          desc: 'The three levels from the REG in lanes, with strategy, policy and the execution roadmaps; trace upstream and downstream; rule violations by level; record reviews, clear suspect links and accept advisories; agent skills and a how-to guide.',
          functions: ['Trace service', 'Validation service'], std: ['12'] }
      ]
    },
    {
      id: 'govern', label: 'Govern & operate', eyebrow: 'Services and the REG · §5–7, §13–17',
      blurb: 'The REG itself, who does what, where the pilot stands and which decisions are open.',
      tools: [
        { id: 'graph-catalog', code: 'GC', file: 'tools/graph-catalog.html', title: 'Graph Catalog', live: true, isNew: true,
          desc: 'Every GraphDB repository and named graph the workbench reads and writes (REA 2.1 §12.11): reg, value-kb and instances-customer-360, with triple counts. Creates missing repositories, loads the Customer 360 model, and copies data written by earlier releases into the instance graphs.',
          functions: ['Baseline service', 'Trace service'], std: ['12.11'] },
        { id: 'explorer', code: 'RX', file: 'tools/reg-explorer.html', title: 'REG Explorer',
          desc: 'The lifecycle catalog in GraphDB: portfolios, initiatives, projects, features and sub-features, personas, jobs, outcomes, policies, vocabularies, SSOT and agents and services; the connection, named graphs and a SPARQL console.',
          functions: ['Trace service', 'Analysis service'], std: ['5', '6', '7'] },
        { id: 'governance', code: 'GV', file: 'tools/governance.html', title: 'Governance & Roadmap',
          desc: 'Six semantic services and their callers, persona roles, the five phases and four pass-or-fail gates, the RE-D1 to RE-D9 decision register, and every change record.',
          functions: ['Baseline service'], std: ['13', '15', '17'] }
      ]
    },
    {
      id: 'reference', label: 'Reference', eyebrow: 'Architecture',
      blurb: 'The architecture this workbench implements, and what changed in each release.',
      tools: [
        { id: 'rea-pdf', code: 'RA', file: 'tools/architecture.html', title: 'Requirements Engineering Architecture',
          desc: 'The architecture in a viewer that works in any browser: v2.0 (current, 42 pages: three levels, mappings, strategy and policy, execution roadmaps, checks by level), v1.2 (37 pages), v1.1 (28 pages) and v1.0 (19 pages).',
          functions: [], std: [] },
        { id: 'release-notes', code: 'RN', file: 'tools/release-notes.html', title: 'Release Notes',
          desc: 'Every workbench release, newest first, with its class and the architecture version it implements; the architecture editions; and the versioning rules.',
          functions: [], std: [] }
      ]
    }
  ]
};
// Tools opened from other tools rather than the sidebar
window.KE_REGISTRY.linked = [
{ id: 'ke-personas', code: 'BP', file: 'tools/peo-buyer-personas.html', title: 'Persona Models', live: true,
          desc: 'Opened from the Persona Registry. The persona types from value-kb with their jobs, steps and desired outcomes, Job Study scores, review status and interview evidence from instances-customer-360.',
          functions: ['Trace service'], std: ['12.1'] }
];
window.KE_TOOLS = {};
window.KE_REGISTRY.linked.forEach(function (t) { t.group = 'outcomes'; window.KE_TOOLS[t.id] = t; });
window.KE_REGISTRY.groups.forEach(function (g) { g.tools.forEach(function (t) { t.group = g.id; window.KE_TOOLS[t.id] = t; }); });
// The Customer 360 pages ask the shell for tools by their KE Workbench ids: map those ids to the tools here.
(function (A) { Object.keys(A).forEach(function (k) { if (!window.KE_TOOLS[k] && window.KE_TOOLS[A[k]]) window.KE_TOOLS[k] = window.KE_TOOLS[A[k]]; }); })({ 'appreciative-inquiry': 'ke-inquiry', 'peo-buyer-personas': 'ke-personas', 'job-study': 'ke-job-study', 'outcome-review': 'ke-outcome-review', 'outcome-playbook': 'ke-outcome-playbook', 'demand-gateway': 'ke-demand-gateway' });
