# RE Workbench

Requirements engineering workbench built to *Requirements Engineering Architecture v2.0* (workbench 2.4.0). Every tool reads and writes the Requirements Engineering Graph (REG) in GraphDB.

## Run it on GraphDB

1. Start GraphDB and create a repository named `reg` (any ruleset; RDFS-Plus is enough).
2. Start the repository server: double-click `start.command` in the Knowledge-Engineering folder (or `python3 serve.py` there; GraphDB elsewhere: `GRAPHDB_URL=http://host:7200`). It serves the whole repository at http://localhost:3000/, forwards `/graphdb/*` to GraphDB and lists the architecture editions at `/architecture/`. See the repository's README.
3. Open http://localhost:3000/KE%20Requirements/RE%20Workbench/ (or the RE Workbench link in the SAE Dashboard) and go to **REG Explorer**.
4. In **Settings**, check the REG base IRI (`https://www.insperity.com/` from workbench 1.10.0) and set the SKL namespace (its default under `example.org` is a placeholder), then **Save and reconnect**.
5. Click **Initialize REG** once (and again after upgrading from 1.x, so the 2.0 ontology and the new records are loaded). This loads `ontology/reg-ontology.ttl` and the current model into the repository.

From then on, every edit in any tool is written to GraphDB as it happens. Only the triples that change are sent, so content you add to the REG from other tools is never overwritten. **Reset sample model** is disabled while connected.

`proxy.py` in this folder still runs the RE Workbench on its own (http://localhost:8765/); it will be retired once the repository server has been checked.

## Architecture documents

The *Requirements Engineering Architecture* is kept in the folder above this one (KE Requirements), as `Requirements Engineering Architecture v<N>.pdf` with its `.docx`. The repository server lists every edition it finds there at `/architecture/`, and **Requirements Engineering Architecture** in the Reference group shows them, newest first, drawing the pages itself. Opened from disk, with no server, the viewer draws the pages too: `build_architecture_js.py` copies each edition from KE Requirements into `docs/architecture-v<N>.js` (and lists them in `docs/architecture-index.js`), because a page opened from disk may load scripts but not read files. Run it after saving a new edition; the repository server runs it each time it starts.

## VOC interviews and persona profiles (workbench 2.8.0, REA 2.2 §12.9)

- **VOC (Persona Interviews)** (01 Outcomes, formerly Appreciative Inquiry) lists every persona with its interview count; choose one to see its interviews, or + to start one.
- Each interview has a **Persona profile** section: the Persona Registry profile fields an interview can tell (party, demographics, values and motivations, preferences, history, channel), never names or contact details. Publishing writes them as `pr:profile-attribute` records of the interview (`<interview>/attribute/<key>`, `prov:wasDerivedFrom` the interview) in its persona-interview record graph.
- **Synthesis → Persona profiles from interviews** shows, for each persona, what its interviews say field by field and the gaps.
- **Persona Registry → Import VOC interviews** copies the profile attributes into the new persona instance's profile. The Persona Registry also shows jobs, steps and outcomes as a job map and the instance's record graphs as a diagram (2.7.1).

## Repositories and showcase data (workbench 2.7.0, REA 2.1 §12.11)

Model repositories hold kinds of thing; instance repositories, one per instance scope, hold the things themselves, so the
core and domain ontologies stay small as instance data for events and scenarios is added.

| Repository | Holds |
|---|---|
| `reg` | REG ontology and governance records: pins, policies, reviews, suspect links, roadmaps, baselines and their snapshots, check runs, generated outputs, change records |
| `instances-requirements` | REG level records, one record graph each under `…/graph/requirements/{class}/{id}`: strategy, portfolio, pinned persona types and instances, jobs, steps, outcomes, scores, demand; features, sub-features, needs, shall-statements, design records |
| `value-kb` | Customer 360 model and reference data |
| `instances-customer-360` | Customer 360 instance data under `…/graph/customer-360/{class}/{id}`, including persona profiles (`profile/{id}`) |

The **Graph Catalog** (06 Govern & operate) creates what is missing, moves records that 2.0 to 2.6 wrote into `reg`, and
loads or removes the **showcase data** in `data/showcase` (synthetic; see its README).

## Getting connected (workbench 2.2.0)

The workbench loads no sample data. To work on the REG:

1. Start GraphDB (default http://127.0.0.1:7200).
2. Double-click `start.command` in the Knowledge-Engineering folder.
3. Open http://localhost:3000/KE%20Requirements/RE%20Workbench/ (not the file on disk, and not ke.enablingvalue.com, which has no GraphDB).
4. If GraphDB has no `reg` repository, click **Create the reg repository** (in any tool's header, or REG Explorer).
5. Click **Initialize empty REG** (same places), then pin Customer 360 (Customer Evidence Pin) and the Business Architecture (Strategy & Policy).

**Persona Registry (workbench 2.4.0).** One persona instance per VOC interview, each its own named graph in the GraphDB repository `persona-instances`: profile (identification, demographics, party, preferences, type, history, event), functional and emotional jobs, job steps of functional jobs, and the instance's own desired outcomes per step. The persona model is the SKL Core Domain; profile values are classified by the SKL persona and party taxonomies. In **Persona Registry**: **Create the persona-instances repository**, **Load persona types and job templates** (from `Persona Instances/`), then **New persona instance** or **Import VOC interviews**, and **Pin into the REG**. `assets/re-persona.js` is the client.

## Data source, Persona Registry and overview (workbench 2.1.0)

- **Where the figures come from.** Each tool shows a data-source control in its header. Connected to GraphDB (through `start.command` / `serve.py`), the REG is the store of record: the control shows the repository, triple count and last pull, and **Reload from GraphDB** pulls it again. If the REG is empty, the control points to REG Explorer. Offline, a banner says the page is showing the sample model in this browser; **Reset sample** is only offered then.
- **Initialize empty REG** (REG Explorer) starts the REG with no sample data. Then pin Customer 360 (Customer Evidence Pin) and the Business Architecture (Strategy & Policy).
- **Persona Registry** (`tools/persona-registry.html`, `?pi=PI-01` opens one instance) holds persona models and persona instances. Instances pinned from Customer 360 keep `skos:exactMatch` to their source; name, persona model, segment and evidence are Customer 360's and are replaced on the next pin, while customer kind, organization, role, status, steward and notes belong to the REG and are kept.
- **Overview** (`tools/workbench-overview.html`): the value story and reference library, the interactive end-to-end flow (stages, the four design reviews, live figures, walk-through), the design reviews with their live status, and the golden thread for any shall-statement.

## Three levels (workbench 2.0.0, REA 2.0 §12)

Requirements are engineered at three levels, and the sidebar has one group per level:

| Group | Level | Tools |
|---|---|---|
| 01 Outcomes | Desired outcomes | KE Inquiry, Personas, Job Study, Customer Evidence Pin, Strategy & Policy, Outcome Review, Outcome Approval, Outcome Mappings, Outcome Checks |
| 02 Requirements | Features and sub-features | Demand Gateway, Feature Authoring, Feature Approval, Requirement Mappings, Requirement Checks |
| 03 Specifications | SysML v2 shall-statements, design parameters, elements, interfaces | RE Authoring, Specification Layer, Specification Mappings, Consistency, Specification Checks |
| 04 Baseline & execution | Across levels | Baseline & Generation, Trace, Execution Roadmap, Release Checks |

Then 05 Lineage (RDSG Lineage Graph, Lineage Lanes), 06 Govern & operate (REG Explorer, Governance) and 07 Reference.

- **Mappings** (`tools/mappings.html?level=…`): refines, depends on, conflicts with and contributes to, within a level and between levels, with a resolution for each conflict. Stored with the `map:` vocabulary.
- **Strategy & Policy** pins the Business Architecture 2.0 objectives and capabilities (`data/business-architecture/strategy-2.0.json`) as `BA-O*` and `BA-C*`, under the proposed namespace `https://www.insperity.com/resource/business-architecture/` (pending Business Architecture decision B2). Policies have a kind: regulation, standard, guideline or internal policy. A feature carries the policies of its outcomes; a shall-statement carries those of its feature.
- **Feature Authoring** works from approved outcomes ranked by value gap. RE Authoring then starts a shall-statement from an approved feature (`tools/re-authoring.html?feature=FT-…`).
- **Execution Roadmap** holds SSOT change requests, SKL update requests and registry entry proposals for agents and services, by wave, each tracing to what it fulfils.
- **Checks** (`tools/level-checks.html?level=outcome|requirement|specification|release`) run rule set LIN 0.2.0 from change package CHG-003: LO-01..09, LR-01..09, LS-01..06, LX-01..05, RM-01..04 and measures LM-01..07. `assets/re-lineage-rules.js` is generated by `gen_js.py` in CHG-003 from the same source as the SSOT shapes; do not edit it by hand.
- A baseline needs both a Customer 360 pin and a Business Architecture pin (LX-04).

The sample model seeds one defect for most rules so each check has something to show (for example OUT-04 and OUT-05 conflict unresolved, FT-04 missing POL-03, DE-03 with no registry entry).

## Lineage (workbench 1.6.0, REA 1.2 §12)

**Lineage Lanes** (Lineage group) shows the REG lineage from persona instance, outcome and approval through feature, requirement and specification to baseline and verification, checks it against the lineage rule set LIN 0.1.0, records outcome and feature reviews and suspect-link decisions, and carries a how-to guide. The rules are SSOT items and the agent skills are Semantic Services registry entries, both proposed in `Semantic Governance/Change Packages/CHG-002_REG_Lineage`. `assets/re-lineage-rules.js` is generated there by `gen_js.py` from `lineage_spec.py`: change the spec and regenerate, never edit the file by hand. Baseline & Generation will not freeze while a blocking lineage violation is open.

A REG initialized before 1.6.0 has no lineage records: initialize it again from REG Explorer. A browser copy of the sample model gets them on first load.

## Every artifact of the flow as triples (workbench 1.10.0)

Lineage mapping and modelling run on GraphDB, so from 1.10.0 every artifact of the end-to-end flow is held as triples:

- **Customer Evidence Pin** (formerly Customer 360 Pin; Personas & outcomes) copies personas, jobs, job map steps, desired outcomes, interviews (as persona instances and outcome evidence), Outcome Review verdicts and decisions, Job Study value-gap scores and Demand Gateway requests from `value-kb` into the REG. Each copy keeps `skos:exactMatch` to its Customer 360 IRI; each pin is a `gov:SourcePin`. Customer 360 stays the store of record: change things there and pin again. Offline it reads the bundled Turtle in `KE Workbench/data/c360` with persona-jobs 0.4.0.
- **Value-gap scores**: `job:OpportunityScore` (importance, satisfaction, opportunity, sample size per outcome and segment) and `job:ValueGap` (gap, confidence interval, significance, playbook action). Example data is marked `job:exampleData true`.
- **Findings**: every consistency and lineage run whose result changed is a `gov:CheckRun`, with the findings of the latest run per source as `req:RequirementsFinding`.
- **Generated specifications**: freezing a baseline stores its readable specification, SysML v2 text, OSLC Turtle and JSON-LD build packet as `spec:GeneratedArtifact` in graph `generated`, and writes `lineage/<version>` with what it was traced to.

`audit_graphdb.py` counts each artifact type in both repositories and checks the links between them:

```
python3 audit_graphdb.py                                  # GraphDB at http://localhost:7200, repositories value-kb and reg
GRAPHDB_URL=http://host:7200 python3 audit_graphdb.py --md audit.md
```

## IRIs and named graphs

The REG base IRI is `https://www.insperity.com/` (until 1.10.0 the placeholder `http://example.org/reg/`). Terms are `<base>ontology/reg/req#`, `job#`, `dp#`, `spec#`, `pm#` and `gov#`; records are `<base>resource/reg/<kind>/<id>`, for example `https://www.insperity.com/resource/reg/outcome/O001`. A REG written under the old placeholder is not read: REG Explorer says so, and **Initialize REG** writes the browser model under the new base. Drop the old `http://example.org/reg/reg/…` graphs in GraphDB afterwards.

| Graph | Holds |
|---|---|
| `<base>graph/reg/lifecycle` | Portfolios, initiatives, projects, features. Personas, persona instances, jobs, job steps, outcomes, value-gap scores and demand requests pinned from Customer 360, and the pins. Domains, vocabularies, policies and SSOT designations pinned from the SKL. |
| `<base>graph/reg/requirements` | Stakeholder needs, requirements, UCA constraints, acceptance criteria |
| `<base>graph/reg/specification` | Design parameters, process variables, design elements (agents, services), interfaces |
| `<base>graph/reg/governance` | SKL update requests, finding dispositions, gates, decisions, baseline records, reviews of outcomes and features, suspect links |
| `<base>graph/reg/verification` | Build cycles, verification results, runtime findings, check runs and their findings |
| `<base>graph/reg/generated` | Outputs generated from each baseline (permanent) |
| `<base>graph/reg/changes` | Change records (append-only) |
| `<base>graph/reg/skl-snapshot/<version>` | Pinned SKL concepts (read-only) |
| `<base>graph/reg/ssot-snapshot/<version>` | Pinned SSOT items and their compiled SHACL bundle (read-only; REA v1.1, not yet written by the tools) |
| `<base>graph/reg/requirements/<semver>`, `…/specification/<semver>`, `…/lineage/<semver>` | Baseline version graphs (permanent) |

Graph families follow the Semantic Governance graph naming practice (`…/graph/<family>/…`, version graphs as graph + `/semver`). The ontology includes the REA v1.1 terms (SSOT snapshot, SSOT change requests, content digest, sunset date); the tools still implement REA v1.0.

## Offline

When no GraphDB is reachable (for example, when the workbench is opened as a Claude artifact), it works on a copy kept in the browser and says so in REG Explorer. **Download TriG** exports that copy so you can load it into GraphDB by hand.
