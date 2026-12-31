# Semantic Architecture Ecosystem (SAE): documents

*As of 2026-12-14. The acronym is SAE; it was SEA until 12 Dec 2026 (versions 1.0 and 1.1 keep SEA as issued). SAE 2.0 (14 Dec 2026) adds the Business Architecture as the sixth member; adding a member is a major change under the SAE's versioning rules, so it is 2.0, not 1.3.*

| Document | Version | Link |
|---|---|---|
| Semantic Architecture Ecosystem (SAE) | 2.0, Draft, issued 2026-12-14 (supersedes 1.2) | https://claude.ai/artifact/L1mp4Fcc41LNTmgnTtvbmj |
| SAE 1.2 (superseded; its Status row now says so) | 1.2, issued 2026-12-12 | https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2 |
| SAE Dashboard (status and interactive explorer, generated from the SAE document and the change list; folds in the former SAE Explorer) | Built from SAE 2.0; six members incl. a Business Architecture page | https://claude.ai/artifact/2YkytWQznzakLdsVE38rxk and Knowledge-Engineering/Semantic Ecosystem/SAE Dashboard.html |
| SAE architecture change list (changes per member architecture) | Built from SAE 2.0; waves 1 to 6 recorded; Business Architecture section added | https://claude.ai/artifact/Cuud47LWzT9zESieZauqWW |
| Semantic architecture ecosystem deck | Built from SAE 2.1 (SSA naming, E20 on the decisions slide; updated 2026-12-16) with Business Architecture 2.0; 22 slides (four Business Architecture slides: scope, BIZBOK domain wheel, strategy-and-change metamodel, thread to a running service) | https://claude.ai/artifact/X2aBrtBZdvziAo2U9fumtP |
| Requirements Engineering Architecture | 1.2, Draft, issued 2026-12-28 (supersedes 1.1): adds section 12, Requirements lineage; sections 12 to 17 of 1.1 are now 13 to 18; decisions RE-D10 to RE-D13. Repo files only: KE Requirements/Requirements Engineering Architecture v1.2.docx and .pdf (edited from the 1.1 Word file) | — (the claude.ai REA doc artifact is still 1.1: https://claude.ai/artifact/9289TPApW8QLaeD4egCkmV) |
| Semantic Services Architecture (SSA), formerly the Engineering Realization Architecture (ERA) | 2.1, Draft, issued 2026-12-15 (rename only; supersedes ERA 2.0). Repo files only: KE Semantic Services/Semantic Services Architecture v2.1.docx and .pdf | KE Semantic Services/ (folder renamed from KE Realization on 2026-12-15) |
| Engineering Realization Architecture (ERA) 2.0 (superseded by SSA 2.1) | 2.0, issued 2026-12-12 | https://claude.ai/artifact/2U94BRE5bxyivecKwk32E6 and KE Semantic Services/Engineering Realization Architecture v2.0.* |
| SAE 2.1 (renames ERA to SSA, decision E20) | 2.1, Draft, issued 2026-12-15. Repo files only: Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.1.md/.docx/.pdf (Figure 1 redrawn as media/sae_v2.1_fig01.png); SAE 2.0's .md Status row says superseded | — (the claude.ai SAE document artifact is still 2.0) |
| SSOT Catalog | 1.1, issued 2026-12-12 | https://claude.ai/artifact/HP2g5g5GxwngLUoHQ5R944 |
| TOM Architecture | 1.6, Draft, 2026-12-12 (Word file; adds Section 1.8 on the SAE) | Knowledge-Engineering/Semantic TOM/TOM_Architecture_v1.6_DRAFT.docx |
| Business Architecture (sixth SAE member from SAE 2.0; membership is decision E17/B1, still Proposed) | 2.0, Draft, 2026-12-14: strategy and the execution of change only (B9); Figures 1 to 4 (BIZBOK wheel, metamodel, portfolio, touchpoints) | https://claude.ai/artifact/J1AXBHbh4JoL3Xz54YZXpS and Knowledge-Engineering/Business Architecture/Business_Architecture_v2.0.* |
| Business Architecture 1.1 (superseded; its Status row now says so) | 1.1, 2026-12-14 | https://claude.ai/artifact/2bJ93w73Ro7vvXEKfeKfQY |
| Business Architecture metamodel: strategy and change, aligned with the BIZBOK Guide 15.0 and Gartner (15 owned classes; metrics, processes, policy, persona, party, products, requirements and value referenced from their owners; proposal for Business Architecture 2.0; decisions B9 to B13, incl. SAE 3.0 or an amendment to draft 2.0) | Draft, 2026-12-14; folded into Business Architecture 2.0 section 4 | https://claude.ai/artifact/GVawALdTuF8ghmbv9uSkcR and Knowledge-Engineering/Business Architecture/Business_Architecture_metamodel.pdf |
| Business Architecture page (companion; section navigator + the ten Atlas views, built from the document) | Built from Business Architecture 2.0 | https://claude.ai/artifact/KTiRm1apro7gT58ufYG5cv and Knowledge-Engineering/Business Architecture/Business Architecture.html |

Exports of each SAE version (.md, .docx, .pdf) are kept in the GitHub repo folder Knowledge-Engineering/Semantic Ecosystem, named Semantic_Architecture_Ecosystem_v<version>.<ext>, with figures in its media folder. The same folder holds "SAE Dashboard.html" and SAE_architecture_change_list.md (a Markdown export of the change list). "SAE Explorer.html" is now a redirect to the dashboard; build/retired/build_explorer.py is no longer used.

**SAE Dashboard.** One page in the KE Workbench look (its ke-theme.css tokens, grouped sidebar with code chips, tab strip, light/dark, business/technical lens). Navigator sections: Overview (ecosystem status, ecosystem at a glance, member architectures); Architectures (one page per member: Semantic, Requirements Engineering, Governance (SSOT), TOM, ERA); SAE rules; Adoption; Versioning (rules, SAE version history, member versions); Reference docs (document library, sources, glossary, maintenance guide); Release notes (SAE releases, update waves). Every link is relative to the page inside the repository (public repo jeffw5/Knowledge-Engineering, published as https://ke.enablingvalue.com/ with the same layout), so the same links work from the local clone and online; links in the SAE text to claude.ai copies are mapped to the same repository files (TO_GITHUB in build_dashboard.py). A linked file appears online only after it is pushed. The Governance page links to KE Governance (Semantic Governance/KE Governance.html) and the Requirements page to the RE Workbench.

**Running locally (from 15 Dec 2026).** `start.command` / `serve.py` at the root of Knowledge-Engineering serve the whole repository at http://localhost:3000/ with the website's layout and add /graphdb/*, /api/ingest/* and /architecture/*; KE_ROOT, GRAPHDB_URL and PORT set the folder, GraphDB and port. Static pages also open from disk. The older KE Workbench and RE Workbench proxy.py files still work on their own until retired; KE Realization keeps its own app server. See the repository README.

**Rebuild.** Export the SAE document and the change list as Markdown, then from Semantic Ecosystem/build run `python3 build_dashboard.py ../Semantic_Architecture_Ecosystem_v2.0.md ../SAE_architecture_change_list.md "../SAE Dashboard.html" --governance "../../Semantic Governance"` (the last option also writes KE Governance's Overview, Reference and Architecture releases pages into Semantic Governance/KE Governance/). The claude.ai dashboard artifact is not republished from relative-link builds, since relative links don't resolve there. As of SAE 2.0, build_dashboard.py registers the Business Architecture (key bus, code BA, slot 6, rose colour) and dashboard_template.html draws six members; the updated build files have not yet been pushed to the repo. Inputs in build/: build_dashboard.py, dashboard_template.html, parse_sae.py, sa_style.css, ke-theme.css (copy of KE Workbench/assets/ke-theme.css). The VERSIONS, REFS and HTML_PAGES lists in build_dashboard.py record each member's current documents, repo paths and own HTML pages (the first HTML page per member opens from the navigator's link icon): update them when a member issues a new version.

The meta-model's planned repository is sae-governance (Semantic Architecture 7.2, section 18). REA exports are in Knowledge-Engineering/KE Requirements (renamed from KE MBSE Workbench on 2026-12-12); the REG ontology is in KE Requirements/RE Workbench/ontology. ERA exports are in Knowledge-Engineering/KE Realization (renamed from KE Virtual Team on 2026-12-12); that folder also holds the Virtual Team workbench (ke_fabric), and the ERA is version 2 of the agentic-fabric-specification entry in its Document Library. The TOM is maintained as a Word file in Knowledge-Engineering/Semantic TOM.

## Communication and adoption materials (added 2026-12-18)

For audiences new to semantic governance at Insperity (executives, business leaders and SMEs, IT and architecture, Enterprise Analytics and AI Strategy, ePMO, Legal/Risk/Compliance/Security). Layered: Why (trust, consistent answers) → What (triple, graph, SSOT) → How (the SAE materials above, for deep dives only).

| Document | Link |
|---|---|
| Communication plan: bringing people along (audiences, message house, three-layer story, 90-day roadmap 5 Jan to 9 Apr 2027 with four gates, measures, risks) | https://claude.ai/artifact/4MGqAvdHwjcJPzZZnhTwuZ |
| Primer deck: Why AI needs meaning (12 slides, speaker notes) | https://claude.ai/artifact/EaG94HC44iZm3XQ6eSZr1g |
| Field kit (tabs: how to use, glossary, six audience one-pagers, side-by-side demo script, talk tracks and FAQ) | https://claude.ai/artifact/7T5EnhGD5CsE73oHt5DXA5 |
| Semantics 101: vocabularies, taxonomies and ontologies (16-slide mini-course, step 2 of the learning path; follows the stage order of Jessica Talisman's Ontology Pipeline as taught by the Knowledge Graph Guys Academy, with Insperity examples and two exercises; Part 2 (slides 14 to 19) bridges to the SAE: why an architecture, where each step lives, what it does for EA, AI strategy and Insperity, then the guided tour as the next step; credits last; the 60-minute workshop is a skipped appendix slide) | https://claude.ai/artifact/Sd3jDeEy2SNFiFsuZNBTny |
| The SAE in plain terms: a guided tour (12 slides; bridge from the primer to the SAE deck and dashboard for the EA and AI Strategy team; city analogy, six members, authority map, five rules, one change end to end, how to read the deck and dashboard) | https://claude.ai/artifact/EBMCGqaSJf6dY4drD9QDv5 |
| SAE onboarding guide (tabs: six-step learning path with deck reading order by role and a three-session plan, Semantics 101 workbook, dashboard walk-through, SAE glossary, check-yourself questions) | https://claude.ai/artifact/KVBkkZMjchdWzY6hjfh75f |
| From need to proof: video talk track and storyboard (draft, 30 Dec 2026; one video of about 6 minutes, eight scenes, following a state payroll rule change through Demand Management, Governance and SSOT, Business Architecture and Requirements Engineering; warm, crisp female voice; five claims to confirm before recording); single-narrator version, replaced by the panel discussion below | https://claude.ai/artifact/FdJHwcw1het4geZRsM6vFB |
| From need to proof: panel discussion script (draft, 30 Dec 2026; five fictional panelists: host, business strategist, corporate attorney, technology VP, portfolio manager; the 5:39 video and captions were delivered in chat as files, not stored here) | https://claude.ai/artifact/Ci3RYGgWMTgQEM8t2joeHZ |

## Business Architecture (added 2026-12-14)

Built from the PEO Business Architecture Atlas (now in Knowledge-Engineering/Business Architecture with the agility paper). Owns strategy (mission, goals, objectives, capabilities, KPI and SLE targets, line of sight), change (the portfolio of portfolios: HSGA build-out releases as gated portfolios, architecture change, and the run portfolio of 9 service lines) and the business model (service lines and the operating service model). Touchpoints with each member are in its section 11; its place in the SAE (authority row, lifecycle mapping, MC-13 to MC-15, changes for each member) in section 12. Decisions B1 to B8, none decided; B1 (join the SAE) and B2 (instance namespace) first. The document follows Semantic Architecture 7.2's format and versioning (control fields, versioning rules, Class column, section 14 roadmap/decisions/risks, 15 maintenance guide, 16 sources table, Addendum A glossary). From 2.0 (14 Dec 2026) the scope is narrowed to strategy and the execution of change; everything else is referenced (B9 to B13; B12 moves measure targets to the SSOT, revising SAE E19; B13: SAE 3.0 or amendment to draft 2.0). 2.0 figures in media/: ba_fig04_bizbok_domains, ba_fig05_metamodel, ba_fig07_portfolio_v2, ba_fig06_touchpoints_v2 (1.1's fig01 to fig03 kept). Rebuild the page from Business Architecture/build: `python3 build_ba.py ../Business_Architecture_v2.0.md "../PEO Business Architecture Atlas.html" "../Business Architecture.html"`, then republish the artifact with its media/ images. Done 14 Dec 2026: SAE 2.0 adds it as a member (5.6, 6.1 row, 8.2 business realizes edges, 8.5 touchpoints, 9.2 row, MC-13 to MC-15, 13.1 changes for each member, E17 to E19); the change list has its section and wave 6; the dashboard has its page; the deck has two slides. Business Architecture 1.1 still says "SAE 1.3" in places.

## Change control (added 2026-12-21)

Jeffrey's order for any change that touches policy: review the Governance Architecture and version it first, then update governance artifacts (policies and SSOT), then review and version the affected SAE architectures, then write requirements that drive the SKL, Semantic Services and TOM. The registry is not changed before that. Proposed as a seven-stage change control under one change record (CHG-nnn).

| Document | Link |
|---|---|
| CHG-001 change package: architecture principles (0.1, Draft, stage 1 of 7) | https://claude.ai/artifact/XXki6Q8SfddnvMwmm9Nbjo and Semantic Governance/Change Packages/CHG-001_Architecture_Principles_v0.1.docx |

Findings to settle first: the Governance Architecture documents do not cover policy authoring (the PAP is only in the tools); no SAE decision is ratified (19 Proposed, 1 Open); CR-01 to CR-10 were not applied in Semantic Architecture 7.2; principle model 0.1.0 passes 4 of 12 governance checks and is on hold. Proposed versions: SAE 3.0, Governance Architecture 5.0, SSOT Catalog 1.2, Semantic Architecture 7.3, REA 2.0, SSA 3.0, TOM 1.7. New proposed decisions E24 (policy ownership), E25 (one change control), E26 (ratify E1, E2, E4, E8, E13, E16) come before E21 to E23.

## Architecture principles (added 2026-12-21; on hold under CHG-001)

Proposed addition to the Governance Architecture: principles governed as policy. 19 principles (AP-01 to AP-13 architecture, DT-01 to DT-06 design thinking) consolidated from 112 statements in seven documents, 19 checks (PC-), 10 quality scenarios (QS-), a waiver record, six standards added to the ke-scheme (42010, 42020, 42030, 15288, 25010, 9241-210). Draft 0.1.0; decisions E21 (principles as policy), E22 (vendor independence as SAE invariant 9, with MC-16) and E23 (registry separates decision contract from runtime: code, skill or agent) are proposed and not yet in the SAE document.

| Document | Link |
|---|---|
| Architecture principle model 0.1.0 | https://claude.ai/artifact/RqwKdWvY78RX2uPGKmM621 and Semantic Governance/Architecture Principles/Architecture_Principle_Model_v0.1.0.docx and .pdf |

The same folder holds the ontology, registry and shapes (Turtle), a README with load steps, and "Amended assets" (new versions of the core policy taxonomy, ke-governance-scheme, policy registry and authority registry). Nothing is loaded in GraphDB and no existing repo file was changed. The Semantic Services registry (93 entries, all planned on 21 Dec 2026) is not changed; the proposed runtime for each of its 19 agent entries is in the document.

## Requirements lineage (added 2026-12-28)

Brings the RDSG Requirements Lineage Graph into the RE Workbench with instructions. Following the change order, lineage rules are Governance SSOT items and the agent skills that support the REG are Semantic Services registry entries; both are proposed only, nothing loaded or added to a registry.

| Item | Where |
|---|---|
| REA 1.2, section 12: lineage chain in 13 stages (strategy, persona instance, job and step, functional or emotional outcome, outcome review, feature, sub-feature, feature review, need and requirement, specification (SysML v2), consistency and conflicts, baseline, trace and validation); people approve, agents recommend; suspect links; Figure 4 | KE Requirements/Requirements Engineering Architecture v1.2.* |
| CHG-002 change package 0.1.0: lineage rule set LIN 0.1.0 (LIN-001 to LIN-016, measures LIN-M01 to LIN-M04) as SSOT items with Rules Map fields and 21 SHACL shapes; seven registry entries in new group ss-reg (check-lineage, compute-lineage-measures, trace-lineage, flag-suspect-links, lineage-agent, decomposition-agent, review-preparation-agent) and three skills (reg-lineage, reg-decomposition, reg-review-packet). Single source lineage_spec.py; gen_ssot.py, gen_registry.py, gen_js.py regenerate everything; shacl_check.py validates a REG export | Semantic Governance/Change Packages/CHG-002_REG_Lineage |
| RE Workbench 1.6.0: Lineage Graph tool (Lineage group; tools/lineage.html, assets/re-lineage.js, generated assets/re-lineage-rules.js) with how-to guide; REG ontology 1.6.0 lineage terms; sample model has five seeded lineage defects; Baseline & Generation refuses a freeze with blocking lineage violations and pins the rule set | KE Requirements/RE Workbench |

RE Workbench 1.7.0 (28 Dec 2026): the sidebar follows the REA 1.2 lineage flow (Personas & outcomes, Outcome review, Features & sub-features, Feature review, Requirements, Specification (SysML v2), Consistency & conflicts, Baseline & generation, Trace & validation, Lineage, Govern & operate, Reference). KE Workbench tools (Appreciative Inquiry, Persona Models, PEO Job Study, PEO Outcome Review, Demand Gateway) open as RE Workbench tabs by relative path; Outcome Approval and Feature Approval are review views of the Lineage Graph (tools/lineage.html?view=oreview|freview). Reference: REA (1.2 current) and Release Notes.

RE Workbench 1.8.0 (28 Dec 2026): the Lineage group holds two links. RDSG Lineage Graph (tools/rdsg-lineage-graph.html) is Jeffrey's original RDSG Requirements Lineage Graph, restored byte for byte and to be preserved (force, radial, cluster, hierarchical layouts; its own demo set; D3 from cdnjs). Lineage Lanes (tools/lineage.html, formerly called Lineage Graph) is the REG view. REA 1.2 section 12.5 names both.

RE Workbench 1.9.0 (28 Dec 2026): the Overview leads with the value-driven approach (Providers and Partners deliver the outcomes Customers, internal and external, desire; the value gap between desired and delivered outcomes is the opportunity), with the Measuring the Value Gap diagram, the three Right Value anchors, an end-to-end flow numbered by sidebar group (each step opens its tool) and a reference library: The Right Value, Measuring Value and Measuring the Value Gap (The Value Enablement Group; PDFs and page images in RE Workbench/docs/value) and REA 1.2.

RE Workbench 1.10.0 (28 Dec 2026): every artifact of the end-to-end flow is held as triples in GraphDB, as needed before features, specifications and a Requirements Registry for the SAE portfolio and roadmap are generated. The REG base IRI is now https://www.insperity.com/ (terms ontology/reg/{req,job,dp,spec,pm,gov}#, records resource/reg/<kind>/<id>, graphs graph/reg/<name>[/<semver>]); the placeholder http://example.org/reg/ is retired, and a REG under it must be initialized again from REG Explorer. New tool Customer 360 Pin (tools/c360-pin.html, assets/re-pin.js) copies personas, jobs, job map steps, outcomes, interviews, Outcome Review verdicts and decisions, Job Study scores (job:OpportunityScore, job:ValueGap) and demand requests (pm:DemandRequest) from value-kb into the REG with skos:exactMatch to the source, records each pin (gov:SourcePin) and flags suspect links when a pinned outcome changes. Check runs and findings are stored (gov:CheckRun, req:RequirementsFinding; assets/re-findings.js). A baseline freeze stores its four generated outputs (spec:GeneratedArtifact, graph generated), writes graph lineage/<version> and names its pin (spec:sourcePin). REG ontology 1.7.0; CHG-002 shapes moved to the new namespaces; audit_graphdb.py checks all of it (on the bundled data, 0 of 49 artifact types are outside the graph). Not yet recorded in REA (proposed for REA 1.3): the base IRI, the pin and the new graphs.

REA 2.0 and CHG-003 (28 Dec 2026, Draft and Proposed). Jeffrey's model: desired outcomes > requirements (features and sub-features) > specifications (SysML v2), with mappings within each level and between levels, lineage back to strategy and policy (regulations, standards, guidelines) and forward to execution roadmaps (SSOT, SKL updates, Semantic Services registry of agents and microservices), and checks at each level. His decisions: shall-statements sit at the specification level as SysML v2 requirement definitions (RE-D16, decided); documents before the workbench; strategy pinned from Business Architecture objectives and capabilities under a proposed namespace pending BA decision B2 (RE-D15). REA 2.0 is Major (principle 4 changed, principle 9 added, checks regrouped): section 12 replaced (three levels, mapping vocabulary `map:`, strategy and policy lineage, execution roadmaps, checks by level, approval, registry, workbench plan; new Figure 4), 6.7 terms, 8.1 owner rows (Customer 360, Business Architecture, registry), federation rule 9 (roadmap items are requests, not edits), 5.1 graph IRIs, decisions RE-D14 to RE-D18 (RE-D13 superseded). Files: KE Requirements/Requirements Engineering Architecture v2.0.docx and .pdf (42 pages). CHG-003 (Semantic Governance/Change Packages/CHG-003_REG_Levels): rule set LIN 0.2.0, 33 rules by level (LO outcome, LR requirement, LS specification, LX across levels, RM roadmap) and 7 measures (LM-01 to LM-07), SHACL shapes tested with test_shapes.py (clean chain raises nothing; each of 33 seeded defects raises its rule), Rules Map rows, supersession map from LIN 0.1.0, registry delta (7 changed, 3 new: mapping-agent, build-execution-roadmap, pin-sources). CHG-002 README now says superseded before adoption. The SAE still lists REA 1.1.

RE Workbench 2.0.0 (28 Dec 2026, Major, built to REA 2.0). Sidebar by level: 01 Outcomes (KE Inquiry, Personas, Job Study, Customer 360 Pin, Strategy & Policy, Outcome Review, Outcome Approval, Outcome Mappings, Outcome Checks), 02 Requirements (Demand Gateway, Feature Authoring, Feature Approval, Requirement Mappings, Requirement Checks), 03 Specifications (RE Authoring, Specification Layer, Specification Mappings, Consistency, Specification Checks), 04 Baseline & execution (Baseline & Generation, Trace, Execution Roadmap, Release Checks), 05 Lineage (RDSG Lineage Graph, Lineage Lanes), 06 Govern & operate (REG Explorer, Governance), 07 Reference (REA 2.0 current, Release Notes). New files: tools/feature-authoring.html, strategy-policy.html, mappings.html?level=, level-checks.html?level=outcome|requirement|specification|release, roadmap.html; assets/re-levels.js; data/business-architecture/strategy-2.0.json (BA 2.0 objectives BA-O1..O6 and capabilities BA-C1..C9). assets/re-lineage-rules.js is generated by CHG-003 gen_js.py (LIN 0.2.0). REG ontology 2.0.0 (map: vocabulary, objectives, capabilities, policy kinds, roadmaps, registry entry, strategy pin); a baseline needs both a Customer 360 pin and a Business Architecture pin (LX-04). RE Authoring starts a shall-statement from an approved feature (?feature=). Checked: all pages load without errors; feature, sub-feature, carry-policy, conflict resolution, registry proposal and pin gate flows; pySHACL and the workbench agree on the sample; audit_graphdb.py: 0 of 62 artifact types outside the graph. A REG initialized before 2.0 must be initialized again.

RE Workbench 2.1.0 (28 Dec 2026, Minor). The 2.0 overview had lost the 1.9 value story and reference library. 2.1 restores them and adds an interactive end-to-end flow (six stages, four design reviews, strategy and policy above, feedback loop, live counts, walk-through) and a Design reviews section (one question per review, live status bars, golden thread for any shall-statement). New Persona Registry (tools/persona-registry.html) replaces the Persona Models link in 01 Outcomes: add and edit persona instances and models in the REG (job:customerKind, job:organization, job:role; ontology 2.1.0). REG-owned fields survive a Customer 360 re-pin. Every tool now has a data-source control in place of "Reset sample model": GraphDB repository, triple count and Reload from GraphDB when connected; a banner when the REG is empty or the page is offline on the sample. REG Explorer adds Initialize empty REG (no sample data). Tested against a mock GraphDB: pages show the REG data, and persona edits are written as triples.

RE Workbench 2.2.0 (28 Dec 2026): no sample data anywhere. Without GraphDB, pages start from an empty REG; an old browser copy of the sample is set aside; Reset sample is removed. The header control says why GraphDB is unreachable (opened from disk or not via start.command at http://localhost:3000/KE%20Requirements/RE%20Workbench/, GraphDB down, or no reg repository) and offers Create the reg repository and Initialize empty REG in place (also in REG Explorer, 06 Govern & operate).

RE Workbench 2.3.0 (28 Dec 2026): Jeffrey's decision is that persona instances, jobs, job steps and outcomes (functional and emotional) live in their own GraphDB repository, `persona-instances`. They are instances of the Persona Model, Job Model, Job Steps and Outcomes, typed by jobs-to-be-done + Baseline Core, and the REG pins copies of them. Data: Persona Instances/persona-instances-0.4.0.trig, built from the folder's peo-outcome-benchmark zip with persona-jobs 0.4.0. It holds 7 persona instances (P1 to P7), 42 jobs, 189 job steps, 224 outcomes, 9,666 triples, with README and manifest. Persona Registry creates the repository, loads the data, edits persona instances and their jobs (both directions), and pins into the REG. Customer 360 Pin reads instances from persona-instances. Superseded by 2.4.0.

RE Workbench 2.4.0 (29 Dec 2026), Jeffrey's model: the core Persona ontology lives in the SKL (Core Domain). Each VOC interview is one unique persona instance. An instance has a Profile (Identification, Demographics, Party = internal or external customer, Preferences, Type, History, Event), emotional and functional jobs, job steps for functional jobs, and its own desired outcomes per job step. Persona instances are stored in the Persona Registry as a separate graph in GraphDB, to keep the SKL lightweight. Built:
- one named graph per instance (…/graph/persona-registry/<PI-nnn>) in repository persona-instances, typed core:persona/core:job/core:job-step/core:desired-outcome, with profile values as pr:ProfileAttribute classified by SKL persona and party taxonomy concepts;
- Persona Instances/persona-registry-ontology-0.1.0.ttl, a thin proposed layer that is not in the SKL;
- the benchmark re-cast as persona types (P1 to P7) and job, step and outcome templates (persona-types-and-templates-0.4.0.trig);
- Import VOC interviews;
- Pin into the REG: instances pin as REG persona instances of their type, and template-derived outcomes add evidence rather than duplicates.

Open: whether the pr: terms should become SKL Core terms (an SKL change under change control).

**VOC Interview ingestion (direction, 29 Dec 2026; design and build later).** Jeffrey's direction:
- A VOC interview is stored as a document and loaded into a separate graph in GraphDB.
- A new Inbound Semantic Service ingests it and maps it to:
  - the Appreciative Inquiry ontology (VOC instance graph; interview content is always mapped into the AI template);
  - the Persona ontology (persona instance graph);
  - the Party ontology, as Person, Organization, Title and Role instance graphs;
  - the Job, Job Step Instance and Outcome Instance graphs.
- Goal: model personas so value is measured from the customer's point of view, through outcome-driven analysis with the JTBD methodology.

Existing pieces that fit:
- The AI ontology already has the persona interview, notes per phase (Discover, Dream, Design, Destiny) and excerpts coded as evidence for JTBD elements.
- SKL Core has core:party, person, organization and role (roleOf, memberOf).
- The Semantic Services registry already plans the generic inbound pipeline: receive-request through load-graph and register-asset, the inbound-orchestration-agent and the mapping-agent.

Gaps:
- no Title class in SKL Core;
- the AI interviewsPersona property points to a persona type, not an instance;
- no VOC document class or graph;
- the Persona Registry (2.4.0) holds party details as text attributes in one graph per instance, and must later reference the separate Party, Job, Job Step and Outcome instance graphs.

Order: Governance and SKL changes first, then the SSA entry, then requirements, then the registry.

**CHG-004 · VOC, persona and party (29 Dec 2026, Draft; designs and builds done, services not built).** Jeffrey asked for: a Title class mapped to Person and Organization the same way Role is; a VOC interview instance graph that maps to the VOC document repository, with an IRI that the appreciative inquiry, persona and other instance graphs link to; and the Persona Registry designed as an assembly of parts from those instance graphs, with persona categories deferred. His choices: governance first; SG 2.5, SA 7.3, REA 2.1; a Word/PDF requirements document plus a JSON package and an Import button; SKL Core plus module ontologies.
- **Semantic Governance 2.5** (Semantic Governance/Semantic_Governance_v2.5_DRAFT.docx and .pdf):
  - 1.4 VOC Interview Ingestion (planned);
  - 3.2 Instance Graphs, rules IG-01 to IG-08, plus open decision GN-D8;
  - 3.13 Voice of the Customer and Persona Instances, The Persona Registry as an Assembly, Title and Role;
  - Appendix E: KE Workbench Impact of v2.5;
  - Appendix F: six new terms.
- **Semantic Architecture 7.3** (.docx, .pdf and .md; figures 29 to 32 in build/figures):
  - 6.6 Title and role in the SKL Core;
  - 8.6 Customer 360 instance graphs and the Persona Registry;
  - 9.5 VOC Interview Ingestion;
  - decisions D55 to D60.
- **REA 2.1** (KE Requirements):
  - 12.9 Persona instances from the voice of the customer;
  - 12.10 Requirements packages;
  - decisions RE-D19 to RE-D21.
- **Change package** (Semantic Governance/Change Packages/CHG-004_VOC_Persona_Party): the ttl/ load set, trig/, gen/ and figures/, plus a README. Contents:
  - Ontology Core 0.2.0: core:title (BFO_0000031), with hasTitle/titleOf (domain core:party) and signifiesRole;
  - title vocabulary and taxonomy 0.1.0;
  - role vocabulary and taxonomy 0.2.0, adding customer, internal customer and external customer;
  - Appreciative Inquiry ontology 0.4.0, adding ai:voice-of-the-customer-interview and its links;
  - ontology-domain-persona-registry 0.2.0, which replaces the proposed pr: 0.1.0;
  - shapes-domain-customer-360 0.1.0;
  - a synthetic example for VOC-0001 across the ten graphs.
  - The same core, title and role files are also in Baseline Core v1.0. ke-ingest.config adds the VOC expansion and points to SG 2.5.
- **Instance layer:** repository `instances-customer-360`, a graph prefix per class at /graph/customer-360/{class}/ with record graphs under it (one record, or the records of a class written together from one source, e.g. job/VOC-0001), and instance IRIs at /resource/customer-360/{class}/{id} keyed on VOC-nnnn. SG 2.5 IG-02 and SA 7.3 8.6 were amended to say so on 29 Dec.
- **Requirements**: REQ-VOC 0.1.0 (KE Requirements/Requirements Packages), as a JSON package plus Word, PDF and Markdown. It holds 3 internal personas, 4 jobs, 8 steps, 10 outcomes, 15 features, 18 shall-statements, 11 agents and services, and the SKL, SSOT and registry roadmap items.
- **RE Workbench 2.5.0**: REG Explorer adds Import requirements package (assets/re-import.js).
  - Records import as Draft or Proposed. Conflicts are skipped unless you choose to replace them, and identical records count as already present.
  - Tested against the mock GraphDB.
- **Solution Architecture**: KE Semantic Services/VOC and Persona Solution Architecture/v0.1 (.md, .docx and .pdf), written for Design Intake. It defines:
  - 4 microservices: segment-inquiry-phases, code-jtbd-elements, resolve-parties, assemble-persona-instance;
  - 2 agents: voc-coding-agent, persona-assembly-agent;
  - 4 rules, 2 constraints and 3 calculations.
- **Still open:**
  - GN-D8;
  - the retention period (SCR-VOC-2);
  - persona categories;
  - renaming the Appreciative Inquiry ontology under the Graph Naming Standard;
  - the SAE still lists REA 1.1 and SA 7.2.

**RE Workbench 2.6.0 and KE Workbench 4.21.0 (29 Dec 2026).** Jeffrey asked to retire the KE Workbench Customer 360 group (its pages were already in the RE Workbench), rename the Customer 360 Pin, and make every RE Workbench page read and write the relevant GraphDB graphs; he said the new REA should set out the set of graphs covering all the instance graphs, which is what gets built in GraphDB and where data is loaded.
- **REA 2.1 section 12.11 GraphDB repositories and graphs**: reg, value-kb (Customer 360 model and reference data), instances-customer-360 (14 class graphs: voice-of-the-customer-interview, persona-interview, person, organization, title, role, job, job-step, desired-outcome, persona, outcome-review, job-study, demand-request, evidence-decision), skl-* read only; load order; migration from earlier releases; validation. Decision RE-D22.
- **RE Workbench 2.6.0**: Appreciative Inquiry, Personas, Job Study (+ benchmark pages), Outcome Review, Outcome Playbook and Demand Gateway are local pages; new Graph Catalog page (06 Govern & operate) creates repositories, loads the model, migrates persona-instances and copies old value-kb instance graphs. Customer 360 Pin renamed **Customer Evidence Pin** (name chosen by Claude; Jeffrey did not pick one). No page uses bundled or example data as real; Job Study results are stored in GraphDB. Persona Registry saves assemblies over the instance graphs.
- **KE Workbench 4.21.0**: Customer 360 group removed; its pages moved to KE Workbench/_to_delete/customer-360/; c360 assets and data/c360 kept for the Service Map, ops snapshot and ingestion.
- shapes-domain-customer-360 relaxed so a Draft persona instance may have no jobs yet and a job may come from a template.

**RE Workbench 2.7.0 (29 Dec 2026, afternoon).** Jeffrey's rule: instance data (persona, profile, jobs, steps, outcomes, features, sub-features, specifications, and later events and scenarios) goes in separate instance graphs/repositories so the Core ontologies, Core Domain and domain-specific ontologies stay small. Done:
- **One repository per instance scope:** instances-customer-360 and the new **instances-requirements**. The REG level records (strategy, portfolio, pinned persona types and instances, jobs, steps, outcomes, scores, value gaps, demand; features, sub-features, needs, shall-statements, design records) sit one record graph each under https://www.insperity.com/graph/requirements/{class}/{id} and keep their REG IRIs. reg keeps only the REG ontology and governance records (pins, policies, reviews, roadmaps, baselines, check runs, changes).
- **Persona profile** is its own class graph (profile/{id}): Persona registry ontology 0.3.0 (pr:persona-profile, hasProfile/isProfileOf) and Customer 360 instance shapes 0.2.0; the 0.2.0/0.1.0 files moved to the package's _to_delete/. Persona Registry jobs now sit in job/{id}-persona (ids {id}-pj1…) so they don't overwrite jobs AI coded from the same interview.
- **Docs amended:** SG 2.5 IG-01 to IG-03, IG-05, IG-06 and GN-D8; SA 7.3 §8.6 plus D61; REA 2.1 §12.11 (five repositories, a requirements class table, a note on moving records, showcase data) and the 12.8 note on 2.7.0.
- **Showcase data** (RE Workbench data/showcase, synthetic): 3 VOC interviews → AI coding → persona instances and profiles → SME review, Job Study, 3 demand requests → REG pins → 4 features with sub-features, 8 shall-statements, design records, mappings, stored check runs. Deliberate defects: LO-07 (O006↔O003), LR-01 (FT-04), LR-03 (FT-02.1), LS-06 (FR-PAY-004, FR-TAX-002, IF-03), RM-01 (DE-03). It is loaded and removed from the Graph Catalog, and loads only into empty repositories. It is rebuilt with gen/build_showcase.py.

Checked: pySHACL with the SSOT shapes and the workbench's own check report the same violations on the sample model and after a change scenario. Open: RE-D10 (persona instances pinned from Customer 360), RE-D11 (new job: terms to RDSG first), RE-D12 (approval decision rights), RE-D13 (adopt CHG-002 after Governance Architecture and SSOT Catalog versioning). The SAE still names REA 1.1 as the member version.

## Member architectures

Business Architecture (v2.0 draft, from SAE 2.0), Semantic Architecture (host, v7.2), Requirements Engineering Architecture (v2.0 draft from 28 Dec 2026, implemented by RE Workbench 2.0.0; SAE 2.2 still lists v1.1), Governance Architecture (SSOT Logic Architecture v4, SSOT Catalog v1.1), Target Operating Model (TOM Architecture v1.6), Semantic Services Architecture (SSA v2.1; called the Engineering Realization Architecture, ERA, in SAE 1.1 to 2.0 and the Virtual Team Architecture in SAE 1.0). The Virtual Team is the agent team that carries out the SSA's work (E15, E20). The dashboard builds from SAE 2.1 (`build_dashboard.py ../Semantic_Architecture_Ecosystem_v2.1.md ...`); its SSA page links one HTML page (KE Semantic Services/index.html). The repo deck .pptx (18 slides, older than the 22-slide claude.ai deck) is renamed too; the claude.ai deck now uses SSA as well (16 Dec 2026); the SAE and change list artifacts do not.

## Update waves (all issued 2026-12-12)

1. Semantic Architecture 7.2, SSOT Logic Architecture v4, SSOT Catalog v1.1.
2. Requirements Engineering Architecture 1.1.
3. Engineering Realization Architecture 2.0.
4. TOM Architecture 1.6.
5. SAE 1.2, the SAE Explorer and the SAE Dashboard. (Revision note, 12 Dec 2026: the Explorer is folded into the Dashboard.)

Open after the waves: name people for owner roles (TOM OD-29); council to confirm E1 to E16 (E13 timings, E16 owner roles); define the change-flow measure (E14, Open); tag pillar measures with lifecycle phases; register the Virtual Team model in the AI registry; build the new rules into the RE Workbench and the Virtual Team workbench.

## Decisions to settle first

- E1: for policies and measures, the SKL owns meaning and identity; the SSOT owns the items that decide or compute.
- E2: the SAE is hosted by the Semantic Architecture; Semantic Architecture 7.2 points to the SAE document.

The SAE document follows the Semantic Architecture's versioning (MAJOR.MINOR; Draft, In review, Approved, Superseded; council approves), version history and decision register conventions. Its decisions are numbered E1 onward.
