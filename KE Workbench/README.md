# KE Workbench

One workbench for knowledge engineering. It brings the modeling tools and the SSOT for rules and logic together under one overview, with a light/dark toggle. It applies the Part III standards of *Semantic Governance: Services, Architecture & Integration* in force — v2.4 (Draft; the full guides v2.3 and v2.4 are in `docs/`), set by `assets/ke-guide.js` — including the §3.11 metadata field set.

## Run it

The workbench runs from the repository server at the top of the Knowledge-Engineering folder, which serves the whole repository with the same layout as the website:

- **Easiest (Mac):** double-click `start.command` in the Knowledge-Engineering folder. It stops any older server on port 3000, starts `serve.py` and opens the SAE Dashboard. The workbench is at http://localhost:3000/KE%20Workbench/.
- **From a terminal:** `cd ~/Documents/GitHub/Knowledge-Engineering && python3 serve.py` (GraphDB on http://localhost:7200; set `GRAPHDB_URL`, `PORT` or `KE_ROOT` to change them).

The server forwards `/graphdb/*` to GraphDB and answers `/api/ingest/*` from `ingest/ingest_api.py`; it tells the browser not to cache pages, so an updated tool shows on the next reload. Pages that don't read GraphDB also open straight from disk and on the website. `proxy.py` and `start-workbench.command` in this folder still run the workbench on its own; they will be retired once the repository server has been checked.

The Overview shows the workbench release (currently **4.9.0**); click it, or open *Reference › Release Notes*, for the change log. To record a release, add an entry at the top of `assets/ke-releases.js` and bump `version` in `assets/ke-registry.js`.

Without GraphDB, the static tools still work: dashboards, personas, HSGA, and Standards Conformance in Turtle-file mode. The Rules, Logic & Calcs tools (SSOT Rules, Logic & Calcs Registry, SSOT Editor, Rules, Constraints & Logic, Decision Question Baseline, Standards & Compliance Map) read and store only in GraphDB; load them with `python3 ingest/ssot_tools_load.py` and `python3 ingest/peo_ssot_load.py`. Then run `python3 ingest/classify_governance.py` once, so every policy, standard, rule, constraint, calculation and measure is classified in the SKL (see *Governed artifacts in the SKL* below). The pill in the top bar shows the connection.

## Layout

| Path | What |
|---|---|
| `start-workbench.command` | Double-click launcher (Mac) |
| `tools/release-notes.html`, `assets/ke-releases.js` | Release Notes page and the release history it shows |
| `index.html` | Workbench shell: grouped navigation, tabs that keep their state, GraphDB status, settings, light/dark |
| `tools/workbench-overview.html` | Overview: live asset counts, tool map, §1.3 function mapping, Part III quick reference, E.3 checklist |
| `tools/standards-conformance.html` | **New.** Checks GraphDB graphs or a Turtle file against the Part III / Appendix E standards |
| `tools/*.html` | Your existing tools, renamed (see below) |
| `assets/ke-theme.css` | Design tokens taken from the guide (Liberation Sans, ink `#1F2933`, accent `#2F6DB5`, band `#EEF3F9`, rule `#D5DBE1`, draft red `#B03A2E`), plus a dark theme |
| `assets/ke-bridge.js` | Loaded by every tool: theme sync, `window.open`/`window.close`/`_blank` links become workbench tabs, shared repository ID |
| `assets/ke-registry.js` | The tool list used by the shell and the overview — add new tools here |
| `tools/model-editor-taxonomy.html`, `tools/model-editor-ontology.html` | **New.** The two simplified Model Editors (see below) |
| `assets/ke-sparql.js` | SPARQL helpers shared by the Model Editors (all calls go through the proxy) |
| `assets/ke-turtle.js`, `ke-rules.js`, `ke-sample.js` | Turtle parser, conformance rules, sample file |
| `docs/` | The standards guide (PDF) |
| `assets/ke-relations.js` | Relation index (every property in GraphDB with family, colour, domain, range, parents, inverse, characteristics and usage) and the searchable relation and class pickers used by the Relations Editor and the Model Editor (Ontology) |
| `assets/ke-classify.ru`, `assets/ke-classify.js` | Builds and reads the governed-artifact classification in the SKL (see *Governed artifacts in the SKL*) |
| `data/governance-classification/` | The governed classification assets: ontology, rule domain and jurisdiction taxonomies, authority registry, mapping, SHACL shapes |
| `ingest/classify_governance.py` | Loads those assets, rebuilds the classification and verifies it |
| `legacy/` | Superseded versions kept for reference (`operational_dashboard.html`, `model-metadata.html`) |

## What changed in your tools

- **All tools:** the bridge script and a small theme adapter were added. The adapters map each page's colors onto the shared tokens, so every tool follows the workbench light/dark toggle. Each page still works on its own, outside the workbench.
- **Model Manager:** restyled to match the workbench; each asset is listed once (it used to repeat when an asset had several labels or matched in more than one graph), with counts per tab and a filter. The compliant base URLs are now a setting (gear: GraphDB pill → *Compliant base URLs*). The default is `https://www.insperity.com/` (§3.2) plus the legacy `https://www.enablingvalue.com/`. The Create-new template follows the URI pattern. Slash-terminated IRIs now show their last segment.
- **OWL / SKOS / Taxonomy metadata editors:** `owl:versionInfo` uses semantic versioning (§3.3). A metadata save bumps PATCH, a new asset starts at `0.1.0`, and legacy `1.3` becomes `1.3.1`.
- **Visualizer:** labels follow the theme; `insperity.com` has its own color.
- **SSOT Rules Map / Agent & Service Map:** links to the hosted SSOT Editor open the local copy as a tab. URLs written into downloadable packages are unchanged.
- **Tailwind CDN** is pinned to 3.4.17.

## Model Editors

The classic `model-editor.html` is replaced in the navigation by two focused editors. It is still in `tools/` (hidden from the nav).

**Model Editor (Taxonomy)** — choose a taxonomy (any asset whose IRI contains "taxonomy"; tick *all* to see every scheme and ontology). It works with both kinds of taxonomy in the repository:
- **SKOS taxonomies** (`skos:ConceptScheme`, the only kind from 2.0.0 on): `skos:inScheme`, `skos:broader`/`skos:narrower`, `skos:topConceptOf`/`skos:hasTopConcept`. A vocabulary term dropped in reuses the concept already linked to it (`core:hasPrimaryTerm`, `dcterms:subject` or legacy `dc:subject`) or a concept with the same label; otherwise a new concept is created in the taxonomy's namespace, named from the label in UpperCamelCase, with the label, the vocabulary term's definition, `core:hasPrimaryTerm` and `dcterms:subject` pointing back to the vocabulary term. The vocabulary term itself never joins the taxonomy's scheme.
- **OWL taxonomies** (`owl:Ontology` with `owl:Class` terms, from before 2.0.0; re-ingest to convert them): members are classes with `rdfs:isDefinedBy` the taxonomy, in its named graph, or in its namespace; broader/narrower is `rdfs:subClassOf`. New classes are linked the same way, with `core:hasPrimaryTerm` and `dcterms:subject`.

Pick a vocabulary on the left and select terms (Ctrl/⌘-click, Shift-click, *All*). Dragging uses the mouse directly (press, move, release); a label follows the pointer and the drop target is highlighted.
- Drop **on** a term: the dragged terms become its narrower terms (moving them from their old place).
- Drop on the **top edge** of a term: the dragged term becomes its broader term and takes its place.
- Drop on the dashed zone: top level. Hold **Alt/⌥** to add a second broader term instead of moving. Delete removes a term from the taxonomy (its children move up; for an OWL taxonomy the class's statements are deleted after a confirmation).
- Changes are pending until **Save**. They are written to the taxonomy's named graph, or to the default graph when it has none. Undo with Ctrl/⌘-Z; moves that would create a cycle are refused.

**Model Editor (Ontology)** — choose the ontology to edit: its class hierarchy is drawn on the canvas as a left-to-right tree (each class under its most specific parent; *is a* lines implied by another *is a* are not drawn, but the triples are untouched and the Inspector lists them all). It and its `owl:imports` load on the left automatically, and you can tick any other ontology, taxonomy or vocabulary.
- Drag single terms from the Terms list, or drag a **whole model** from the Models list, onto the canvas — a model is placed as its own hierarchy where you drop it. *Show ontology* redraws the edited ontology (Undo restores the previous canvas).
- Drag from a node's **+** handle to another node and pick a relation.
- The relation list is every `owl:ObjectProperty` with an `obo:BFO_` or `obo:RO_` IRI in the repository (BFO plus the RO core relations; deprecated ones are hidden), or the properties of another ontology chosen in ⚙. It is ordered by `rdfs:subPropertyOf`, with definitions from `IAO:0000115`. *is a* (`rdfs:subClassOf`) is always available. If BFO isn't in the repository, *Load BFO 2020* asks GraphDB to load it.
- Classes are related with `rdfs:subClassOf [ owl:onProperty R ; owl:someValuesFrom B ]` by default; *only (∀)* and *direct triple* (for concepts) are also offered.
- Relations whose subject belongs to the ontology (`rdfs:isDefinedBy` or its named graph) are drawn when both ends are on the canvas (*Show relations* places them). On Save, terms from other models get an `owl:imports` for their model (switch off in ⚙). The canvas layout is remembered per ontology in the browser.

## Not included

Model Manager links to `voc-editor.html`, which wasn't among the source files (its Taxonomy button now opens the Taxonomy Model Editor). The workbench shows a placeholder tab for them. Drop the files into `tools/` and they'll open normally.

## Standards Conformance rules

Base URL · URI pattern · identifier case · no acronyms in identifiers · no acronyms in preferred labels · label present with `@en` · sentence-case labels · definition present · genus + differentia · named parent class · `rdfs:isDefinedBy` · property domain and range · restricted OWL constructs · concept in scheme with one prefLabel · no version in term IRIs · semantic version (and version IRI) on releases · one scheme per taxonomy with top concepts flagged · no other organization's content · no broken references · taxonomy term in a vocabulary · primary vocabulary term · taxonomies stay in SKOS · asset header fields (§3.11) · valid dates. Approved acronyms come from the ingestion configuration.

## Ingestion (1.4.0)

**Model & standards › Ingestion** brings vocabularies, taxonomies and ontologies into the Part III standard.

1. **Source folder**: Browse or type a folder, then Scan. Turtle (`.ttl`), N-Triples (`.nt`) and RDF/XML (`.rdf`, `.rdfs`, `.owl`, `.xml`) files are read; each must hold one `owl:Ontology` or `skos:ConceptScheme`. Files that can't be ingested are listed with the reason. Tick *Include subfolders* to go deeper.
2. **Destination folder**: Turtle goes to `ttl/` and TriG to `trig/` (rename either). The preview shows which files a run would replace.
3. **Metadata**: author and editor, starting version, lifecycle status and modified date-time for this run. *Edit configuration…* opens `ingest/ke-ingest.config.json` (namespace rules, titles, descriptions, renames, definitions); saving keeps the previous version as `.bak`.
4. **Ingest**: writes one `.ttl` and one `.trig` per asset (shapes get their own), a change record in both formats for `https://www.insperity.com/graph/change-log`, `crosswalk.csv` and `ingestion-report-{date-time}.md`. **Load into GraphDB…** replaces each asset's named graph and appends the change record.

The page talks to `proxy.py` at `/api/ingest/` (code in `ingest/ingest_api.py`), so restart the workbench server after updating. The same ingester runs from a terminal:

```bash
python3 ingest/ke_ingest.py ~/path/to/legacy -o ~/path/to/ingested            # ttl/ and trig/
python3 ingest/ke_ingest.py ~/path/to/legacy -r -o out --ttl-dir turtle --trig-dir graphs
```

## Conformance Review (1.5.0)

**Model & standards › Conformance Review** is the human-in-the-loop page for what the ingester leaves behind.

1. Choose the **Source**. *Ingested files* reads the `.ttl` files an ingestion run wrote, before they are loaded (on the Ingestion page, **Review ›** next to a file with errors, or **Review files with errors…**, opens them here). *GraphDB* reads models that are already loaded. Tick the files or models and click **Find issues**; the page runs the Standards Conformance rules.
2. Work through the categories: *Other organization's content*, *Acronyms*, *Broken and foreign references*, *Missing definitions*, *Other*. Terms are grouped by model, or by namespace for terms from other namespaces.
3. Select a term to see it in context and fix it: preferred label, definition (or the model's description), alternative labels, broken links, identifier, or removal (the removal plan shows what happens to children, links, restrictions and lists). Tick several terms, or a whole group, to stage suggestions or removals in bulk.
4. **Approve** an acronym or tick **Remember the expansion** to add it to `ingest/ke-ingest.config.json`, so later ingestions use it.
5. **Review changes**, then **Save to files** or **Apply to GraphDB**. With files, finish with **Load into GraphDB…**: every current model in the folder replaces its named graph and the change records go to the change log. Older copies from earlier runs are set aside in `superseded/` automatically, so there is nothing to move by hand. Saving to files rewrites each `.ttl` and its `.trig` twin (originals copied to `review-backup-<date-time>/`), and adds the corrections to the run's change record, so **Load into GraphDB** on the Ingestion page takes them along. Applying to GraphDB gives each model gets a new version (patch for edits; minor before 1.0.0, major after, for removals and new identifiers), `dct:modified`, a `skos:changeNote`, and records the change set in `https://www.insperity.com/graph/change-log`.

The ingester's automatic rules (1.5.0) come from the configuration: `acronyms.approved`, `acronyms.expansions` and `organizations` (name, regex patterns, `removeTerms`, `replacement`). Restart `proxy.py` after updating, since the page reads `/api/ingest/policy`.

## Model Editor (Vocabulary) (1.7.0)

**Model & standards › Model Editor (Vocabulary)** edits the ingested vocabulary files directly.

1. The folder defaults to the last ingestion destination (`…/ttl`); pick a vocabulary on the left.
2. **Vocabulary metadata**: click the vocabulary at the top of the term list — title (kept in `skos:prefLabel`, `rdfs:label` and `dct:title`), alternative labels, description, version, lifecycle status, creator, contributor, language, editorial note.
3. **Terms**: select one in the tree (or find it, or tick *Only terms with errors*) — labels, identifier, definition, scope note, example, editorial note, broader terms, top concept, related terms, status, version. **+ New term** adds one under the selected term; **Remove** moves its narrower terms up.
4. **Save & load into GraphDB** (or Cmd/Ctrl+S) rewrites the `.ttl` and `.trig`, backs up the originals, adds a change note and a change record, and loads the folder into GraphDB. **Save files only** skips the load.

Conformance Review's **Save & load into GraphDB** does the same for its corrections, and its **Edit in Model Editor (Vocabulary)** button opens the selected term here.

## Taxonomy terms in vocabularies (1.8.0)

Every taxonomy term must name its vocabulary term, and that term must exist in a vocabulary — reported as an error. From 2.0.0 the link is `core:hasPrimaryTerm` plus `dcterms:subject` (§3.11); `dc:subject` is still read.

- **Ingestion** links a term automatically when its preferred or alternative label matches a vocabulary term (this run's vocabularies, then the ones already in the destination; the same-domain vocabulary wins). Unmatched terms are reported.
- **Conformance Review › Not in a vocabulary**: *Link* a matching term, search for another, or *Add to vocabulary* (choose the vocabulary and the broader term). Tick several terms to add them in one go; parents are added first, so the hierarchy carries over. **Save & load into GraphDB** writes both files and loads them.

## Duplicates and generated definitions (1.9.0)

- **Duplicates**: when several source files describe the same asset, Ingestion uses the largest (most terms; set `"duplicates": "largest-file"` in the configuration to compare bytes instead) and lists the others as skipped.
- **Shared namespaces**: a header such as `…/taxonomy/core/IssueTaxonomy` becomes its own asset, `…/taxonomy/core-issue/`.
- **Definitions written by Claude**: create `~/.ke-workbench.env` with one line, `ANTHROPIC_API_KEY=sk-ant-…`. Then tick *Write missing definitions with Claude* on the Ingestion page, or use **✦ Write with Claude** in Conformance Review (one term, or several under *Missing definitions*) and in the Model Editor (Vocabulary). Every generated definition carries an editorial note asking for review before the term moves to Candidate. `"definitionModel"` in the configuration picks the model.

## Semantic Governance v1.9 (2.0.0)

A MAJOR release: what ingestion writes changes in ways that break consumers of 1.x output, so re-ingest your sources and load the new files.

- **Taxonomies are SKOS.** A taxonomy authored as OWL classes is converted (`owl:Class` → `skos:Concept`, `rdfs:subClassOf` → `skos:broader`). `"taxonomiesAsSkos": false` keeps the old behavior.
- **Taxonomy concept IRIs are UpperCamelCase** (`…/taxonomy/core-process/ApprovalStep`); vocabulary terms stay hyphenated. `crosswalk.csv` maps old IRIs to new ones.
- **Links to vocabulary terms** are `core:hasPrimaryTerm` and `dcterms:subject`. `dcterms:source` on each taxonomy lists the vocabularies it draws on.
- **§3.11 header fields** on every asset: `vaem:namespace` (replaces `vann:preferredNamespaceUri`), `vann:preferredNamespacePrefix`, `owl:versionIRI`, `dcterms:publisher`, `dcterms:conformsTo`, `dcterms:subject`. Set them in the configuration: `publisher`, `conformsTo`, `ontologyConformsTo`, `defaultSubject` (or `"subject"` per asset under `assets`), and optionally `authorIri`.
- **Dates** keep their type: a date alone is `xsd:date`.
- **Numbered labels** move the number to `skos:notation`; `&` in a preferred label becomes "and".
- **Loading into GraphDB is blocked** while a file has terms outside the base URL, another organization's content or an invalid date (`"loadBlockingRules"` lists the rule names; `[]` turns the gate off). *Load into GraphDB…* lists the errors and offers *Load anyway*.
- The 1.9.0 copies of every file this release changed are in `legacy/1.9.0/`.

## BFO as the top-level ontology (2.1.0)

BFO 2020 (ISO/IEC 21838-2) is the top-level ontology the core domain ontology is aligned to; the RO Core relations are anchored to it (§3.10). Neither is ingested: both keep their own IRIs.

- **Ingestion › Reference ontologies** loads them into GraphDB, each into its own named graph (`http://purl.obolibrary.org/obo/bfo.owl`, `http://purl.obolibrary.org/obo/ro/core.owl`). Give a URL (defaults: the OBO addresses) or the path of a downloaded file. The workbench fetches the file and reads its format, so GraphDB needs no internet access.
- Only the core domain ontology ties into BFO: its classes have BFO parents and its relations are subproperties of BFO or RO relations. Vocabularies and taxonomies reach BFO through `core:formalizedBy` to a core class; they carry no BFO links of their own.
- **Model Editor (Ontology)** no longer has a Load BFO button; with BFO loaded, tick it in the Models list and draw *is a* from a core class to a BFO class.

## Core domain ontology (2.2.0)

The core domain ontology is authored in `ingest/core/ontology-core.source.ttl` and its shapes in `ingest/core/shapes-core.source.ttl`. Build them into `KE Baseline/Baseline Core v1.0` with

    python3 ingest/build_core.py            # --out "../KE Baseline/Baseline Core v1.0" by default; --no-taxonomies to leave the taxonomies alone

The build adds labels, rdfs:isDefinedBy, governance and §3.11 header fields, runs the Part III checks and a lineage check, and writes `core:formalizedBy` into the core taxonomies from `ingest/core/formalized-by.csv` (rows without a core class are listed for review).

Stack: BFO 2020 ← RO Core + RO extract ← core domain ontology (`/ontology/core/`) ← domain ontologies. Taxonomy concepts point up with `core:formalizedBy`; ontology classes name their vocabulary term with `core:hasPrimaryTerm`.

Load order in GraphDB: Ingestion › Reference ontologies › Load all three (BFO, RO Core, `reference/ro-extract.ttl`), then the Baseline Core v1.0 files; or run `KE Baseline/Baseline Core v1.0/graphdb-rebuild.command`, which backs up, clears and reloads the repository in that order and checks lineage. Older runs and files are in `KE Baseline/Archive Baseline Core v0.1/`.

## Baseline Core v1.0 (3.0.0)

`KE Baseline/Baseline Core v1.0` is the clean, ingestable set; `KE Baseline/Archive Baseline Core v0.1` holds everything earlier. Its README lists the contents, the load order and the open items; `review/design-decisions.md` records the design decisions behind it.

- Identifiers join words with hyphens for classes, taxonomy concepts and vocabulary terms (§3.2 as amended); `review/crosswalk-v1.csv` maps old IRIs to new ones.
- Vocabularies hold primitives; taxonomy concepts link to every primitive they are built from (dcterms:subject) and to the head primitive (core:hasPrimaryTerm).
- `ingest/migrate_v1/` holds the one-time migration (primitives registry `primitives-v1.tsv`, `m1_vocab.py`, `m2_taxonomy.py`) for traceability.
- To reload GraphDB: double-click `Baseline Core v1.0/graphdb-rebuild.command`.


## Model Editor (Ontology): tiers, domain ontologies and views (3.1.0)

- **Tiers.** Relations are drawn for every loaded model: *primary* = the ontology being edited (editable); *secondary* = its imports and any model ticked or dragged in (read-only, solid grey); *tertiary* = the imports of those (read-only, dotted). The toolbar toggles each tier; the Inspector says which model states a relation. The number chip on each model (1, 2, 3) is its tier.
- **Building a domain ontology.** *New ontology…* creates one (0.1.0, Draft, core header fields) that imports the core domain ontology plus the taxonomies and vocabularies you pick, and logs a change record. Then: drag core classes in, *New class…* for each domain class (parent, primary term, other primitives), relate classes with the + handle (the picker lists core relations first), and *+ import* further taxonomies or vocabularies from the Models list. On a vocabulary term or taxonomy concept, *New class from this term…* builds a class from it (has primary term / formalized by).
- **Views.** *Tree* (class hierarchy), *Force* (force-directed; dragged terms stay pinned, *Re-run* unpins) and *List* (sortable table of relations, or of classes and terms, grouped by model and tier).
- **Audit.** Each save writes a PROV-O change record to `…/graph/change-log` and updates `dct:modified`. Deletes touch only the edited ontology's own graph.
- New domain ontologies live in GraphDB only (named graph = ontology IRI); they are not written to Baseline Core v1.0 files.

## Core taxonomies in the core domain ontology; expandable tree (3.2.0)

- The core domain ontology imports the 23 core taxonomies, so opening it loads every core taxonomy and its concepts (as secondary). Concepts link to classes with `core:formalizedBy`, stated in the taxonomies.
- **Tree view** is an expandable hierarchy: classes, subclasses from other loaded ontologies, the concepts each class formalizes and their narrower concepts. Double-click a term (or click its +N / − chip) to expand or collapse it. **Levels − n + All** sets how many levels are open; **Show ontology** returns to the default (all classes open, first level of concepts).
- Concepts no class formalizes yet sit under their taxonomy as a root.

## Dispositions and learning ingestion (3.3.0)

- **Conformance Review › Disposition** (on every finding): *Fixed by the staged changes*, *Accept as is*, *Not an issue*, *Defer* or *Needs a modeling decision*, with a rationale. Select several findings to record one disposition for all of them.
- Decisions go to `ingest/feedback/dispositions.jsonl` (append-only; the schema is in `ingest/feedback/README.md`). Each record holds the term with its context, the findings, the tool's suggestion, the decision, the changes and the rationale. A Claude draft that was corrected is kept next to the approved text. *Download the training set* is in the left panel.
- **Ingestion learns from them.** Fixes are replayed on re-ingestion, and accepted findings are reported as information. Claude's definition writer gets reviewers' approved and corrected definitions as examples. The ingestion report lists what was applied. `"learnFromReview": false` in the configuration switches this off.
- New category **Not formalized by a class**: taxonomy concepts that don't reach BFO through `core:formalizedBy`. Each comes with likely classes, and you can formalize one or several at once.

## Service Assembly (3.5.0)

`tools/service-assembly.html` shows a domain's service assembly (design decisions D17–D24 in `KE Domains/Commercial Operations/review/design-decisions.md`), read only, from GraphDB. It is Service › Process › Process step:

1. Load the assembly with `KE Domains/Commercial Operations/graphdb-load.command`. The page finds every release manifest that lists service graphs and offers it at the top.
2. **Services**: the catalog on the left (filter by process, stage, mode, or errors and warnings). In the middle, the selected service's enabling processes (`core:supports`), each with its steps in order (`core:hasStep`, `core:precedes`); the step outlined in purple hands the service over (`core:deliveryOf`). Below that is the **SIPOCM** table: supplier, input, process step, output, customer and measure for every step. Click a process or a step for its detail; **Used by** lists every service that contains it.
3. **Validation**: the shapes the manifest requires and the assembly checks, for the service, a process or a step.
4. **Coverage**: processes by service and steps by service.

Suppliers and customers inside the assembly are derived from the data flow; parties outside it come from `commercialops:hasSupplier` and `commercialops:hasCustomer`. Buyer personas, job steps and desired outcomes are not on this page: they are the value map, a separate assembly with its own manifest, for the Value Mapping page.

Open a service directly with `tools/service-assembly.html?manifest=<manifest IRI>&service=<service id>`. GraphDB is the source of truth for assembly edits (D23); editing controls will be added to this page, and `_build/build_assembly.py` stays the release check and computes the assembly measures.

## Operational areas and naming (3.6.0)

The KE Domains folder is organized by operational area: Commercial Operations, Business Operations, HR Service Operations and Technical Operations, plus the APQC PCF reference registry and the enterprise service catalog (see `KE Domains/README.md` and design decisions D25–D27).
- **Naming standard.** Asset names follow it ("Commercial Operations Ontology", "Domain Sales Taxonomy"). Nested domains join their levels with dots in one IRI segment (`…/domain-sales.partner-and-channel/`), and the §3.2 URI pattern check in `ingest/ke_ingest.py` accepts this.
- **Loading.** Load everything with `KE Domains/graphdb-load.command`. It replaces the previous `KE Domains/Commercial Operations/graphdb-load.command`, and it removes the graphs of retired names such as `…/domain-customer-success/` after backing them up.
- **Service Assembly** works as before, at the new IRIs.


## Service topology (3.7.0)

Service Assembly opens on **Topology**: the assembly as a tree, Operational area › Domain › Service › Process (nested domains such as `domain-sales.partner-and-channel` sit under their parent).

1. Run `KE Domains/graphdb-load.command`, open **Service Assembly** and pick the assembly (for example *Sales assembly 0.4.0*).
2. Each box shows its level, counts and validation status. A process box also shows its steps, *delivers* when one of its steps hands the service over, its **APQC** anchor (from its kind concept's `skos:exactMatch` or `skos:broadMatch`), and *shared · N* with a dashed edge when several services use it.
3. **Click a process**: its SIPOCM appears below the tree, one row per step in order, with a *Check* column for each step's validation status. **Click a service** for the SIPOCM of all its processes. Click a step row for its detail on the right; *Validation* and *Used by* work as on the Services view.
4. *Expand all*, *Collapse all* (the ▾ on a box collapses just that branch) and *Print* for sign-off.

Rolled-up status on areas and domains counts each finding once, even when a shared process is checked under several services. The other views open with `?view=catalog` or `?view=coverage`.

## Topology across every domain (3.8.0)

- The topology lists every operational area and all of its domains, from the area taxonomies (L1 › L2 › L3). Domains without a service assembly are dashed boxes: *ontology x.y.z* if the domain ontology is loaded, *not started* if the domain is only in the area taxonomy.
- **Filters:** Area, then L1, L2 and L3 (each shows the children of the level above), and *Only domains with services*. The filter also applies to the Services view and is remembered; `?domain=<domain slug>` sets it from a link.
- **All service assemblies** appears at the top of the assembly list once more than one is loaded, and reads them all into one topology.

## Customer 360 moved to the RE Workbench (4.21.0)

The Customer 360 pages (Appreciative Inquiry, Persona Models, PEO Job Study, PEO Outcome Review, PEO Outcome Playbook, Demand Gateway) are now in the RE Workbench (`../KE Requirements/RE Workbench`, release 2.6.0). They write instance data to the GraphDB repository `instances-customer-360` and read the model from `value-kb` (Requirements Engineering Architecture 2.1, section 12.11). The retired copies here are in `_to_delete/customer-360/`. `assets/c360-*.js` and `data/c360/` stay, for the PEO Service Map, the operations snapshot and ingestion. The sections below describe the pages as they were in this workbench.

## Customer 360 in the workbench (4.1.0)

- **PEO Outcome Review** and **PEO Outcome Playbook** are local pages in `tools/`; nothing in Customer 360 links to claude.ai.
- **Reviewers**: enter your name once in the Review's header (tick *I record final decisions* if you sign off). The name is kept in your browser; reviews carry it into the graph. It is an honour system: GraphDB security decides who can write to the repository.
- **Shared reviews**: everyone pointed at the same GraphDB repository sees the same reviews; the page refreshes every 15 seconds. `assets/c360-review-store.js` reads and writes them (schema: `data/c360/15-outcome-review-ontology.ttl`, `16-outcome-review-vocabulary.ttl`).
- **GraphDB off**: reviews are saved in the browser (the header shows *Saved in this browser only*) and published automatically when GraphDB is back.
- **Gateway**: reads the decisions directly; *Import review CSV* is only for reviews recorded elsewhere.
- **Playbook scores**: the Job Study's loaded survey results when present, otherwise the example data. Its sales advisor copies a grounded prompt for Claude instead of calling Claude itself.

## Customer 360 (4.0.0)

Section 04 of the sidebar. It realizes the persona model from qualitative research and closes the loop to demand planning:

| Step | Tool | Reads | Writes |
|---|---|---|---|
| Interview | Appreciative Inquiry (`tools/appreciative-inquiry.html`) | personas, jobs, stages, outcomes | one named graph per interview: `…/graph/customer-360/interviews/{id}` |
| Model | Persona Models (`tools/peo-buyer-personas.html`) | persona instances and everything linked to them | — |
| Measure | PEO Job Study (`tools/peo-benchmark/`) | bundled benchmark; survey CSV you upload | study scores in the browser, shared by the other tools |
| Review | PEO Outcome Review (`tools/peo-outcome-review.html`) | personas, jobs, outcomes | one named graph per reviewer `…/graph/customer-360/review/reviewer/{id}` and per final decision `…/review/decision/{item}`; Export CSV |
| Classify | PEO Outcome Playbook (`tools/peo-outcome-playbook.html`) | Job Study scores | battle cards, Fix / Innovate / Protect / Simplify, sales advisor prompt |
| Gateway | Demand Gateway (`tools/demand-gateway.html`) | outcomes, scores, review decisions, interviews | one named graph per request: `…/graph/customer-360/demand/{id}`; portfolio CSV / Turtle for demand planning |

- **Data**: `data/c360/` holds the schema and the PEO benchmark instances (`manifest.json` lists each file's named graph). `assets/c360-data.js` is the shared data layer: GraphDB first, the bundled Turtle when GraphDB is off, local drafts merged in.
- **Load**: with GraphDB on and empty, Persona Models › *Load benchmark into GraphDB* PUTs every file into its named graph. Reloading replaces the same graphs.
- **Schema 0.3.0**: lower-case hyphenated class and concept identifiers; classes specialize Baseline Core v1.0 (`core:persona`, `core:job`, `core:job-step`, `core:desired-outcome`, `core:requirement`, `core:measure`). The eight universal stages are `jtbd:job-map-stage`; steps in a person's own words are `jtbd:job-map-step`.
- **Previous personas page**: `tools/peo-buyer-personas-legacy.html` (hidden in the registry) and `legacy/3.9.0/`.

## Commercial Operations on APQC PCF 7.4 (3.9.0)

- **Every Commercial Operations domain is assembled**: Sales, Sales.Partner & Channel, Marketing and Pricing on APQC category 3.0, Customer Care on 6.0 (design decisions D28, D29 in `KE Domains/review/design-decisions.md`). Run `KE Domains/graphdb-load.command`, then Service Assembly › Reload.
- **Topology on APQC's levels**: Area › Domain › process group (L2) › process (L3) › activity (L4); the L2 / L3 / L4 buttons set the depth. Click an activity for its SIPOCM, one row per step (the L5 tasks). Each domain also lists its services.
- **Reference**: `reference/apqc-pcf/index.html` holds the version in use (7.4, August 2024), the links to APQC's PDF and Excel, categories 3.0 and 6.0 as an outline, and the 7.2.1 → 7.4 crosswalk. The master copy is `KE Domains/Reference/apqc-pcf/`. APQC may ask you to sign in to download, so to keep the PDF or Excel itself, save it in both folders.
- Release Notes entries can carry `links` (label, href, note), shown under *Reference*.

## Products & Services (4.2.0)

- **PEO Service Map** (`tools/peo-service-map.html`): the external services of HR Service Operations, broken down as L1 domain › L2 bounded context › L3 domain service and filed under the service line a client buys, joined to the Customer 360 personas, jobs and desired outcomes. Each desired outcome becomes the question a persona asks while doing a job, traced to the services that answer it. Views: Service breakdown, By persona, Questions (filter, copy CSV) and Coverage (gaps and thin spots).
- Rebuild the map after changing the business model extract, the HR Service Operations taxonomy or `data/c360/`: `python3 _build/build_service_map.py` from `KE Domains`. It writes `KE Domains/HR Service Operations/peo-service-map/` and `data/peo-service-map/peo-service-map.js`.
- **PEO Service Landscape** (`tools/peo-service-landscape.html`): competitive capability matrix of Insperity and six U.S. PEOs, with evidence notes and sources.

## PEO Service Map: market crosswalk and expansion (4.3.0)

- **Market crosswalk**: every PEO Service Landscape row mapped to the L3 services that deliver it (direct, partial, none), with the seven providers' ratings and the proposals that fill each gap; offer and delivery models listed separately.
- **Expansion**: proposed L1 domains, L2 contexts, service lines and L3 services from Insperity's catalog, competitors and the semantic knowledge layer, each with a recommendation, evidence and the customer questions it would strengthen. *Show proposed services* adds them to the Service breakdown tree.
- Edit proposals and the crosswalk in `KE Domains/_build/service_map_expansion.py`, then run `python3 _build/build_service_map.py`. The landscape ratings are read from `tools/peo-service-landscape.html`, so edits there flow into the map on the next build. The report is `KE Domains/HR Service Operations/peo-service-map/market-and-expansion-report.md`.

## Operations Dashboard (4.4.0; moved in 4.22.0)

- **Page**: moved to the Semantic TOM folder in 4.22.0 as `Semantic TOM/tools/operations-dashboard.html` (Knowledge Model Operations), opened from the TOM Working Demo 1.6. The *Agents & operations* group is retired: the Mapping Agent Dashboard and the Agent & Service Map are in the Semantic Services Workbench, and the PLM Lifecycle Dashboard is in `Semantic TOM/tools/`. Tabs: Overview, Change log, Causality & root cause, Domains, Compliance, Standards guide, Measures, Actions, Workbench.
- **Evidence**: with GraphDB on, the page reads the KE Workbench writer stream in `audit-sae` (graphs under `https://www.insperity.com/audit/ke-workbench/`, SAE Metrology Architecture §8) when that repository exists, and the change-log graph until then.
- **Data stays here**: the snapshot is still built by this workbench, and the page reads it from `KE Workbench/data/ops/`.
- **Data**: `python3 ingest/build_ops_snapshot.py` (or *Rebuild snapshot* on the page, which calls `POST /api/ingest/ops-snapshot`) reads every `change-record-*.ttl`, the model files under `KE Baseline/Baseline Core v1.0/ttl`, `KE Domains/**/ttl` and `data/c360/`, the decisions, open questions, release notes and git history, and writes `data/ops/ops-snapshot.js`. Each rebuild appends a line to `data/ops/history.jsonl`, which the trend columns use.
- **GraphDB**: when it is on, the page also reads `https://www.insperity.com/graph/change-log` and merges the records by IRI, so saves made in the editors (which go to GraphDB only) are included; the source bar shows how many records are only on disk or only in the graph.
- **Policies and the guide retrofit** are defined in `ingest/ops_spec.py` (P01–P09, G01–G21). Edit them there and rebuild.
- Action statuses are kept in the browser (localStorage, `ops-actions`); export them with *Copy CSV*.

## Semantic Governance v2.0 in force (4.5.0)

- **Which edition applies**: `assets/ke-guide.js`, written by `python3 ingest/guide_sync.py` (also run when the shell opens, through `POST /api/ingest/guide-sync`). It takes the newest `Semantic_Governance_v<major>.<minor>[_DRAFT].pdf` in `docs/` or `../Semantic Governance/` and copies it into `docs/` when needed. To move to a new edition, save its PDF in either folder and open the workbench.
- **On a new edition**: the ingestion configuration's `conformsTo` and `standardsRef` move to it, and the Operations Dashboard snapshot is rebuilt. The dashboard also checks on load and rebuilds its reports if they were built against another edition.
- **Retrofit status**: `RESOLUTION` in `ingest/ops_spec.py` records where each edition resolves the guide retrofit items (v2.0 Appendix E.4).
- **Still to do**: rebuild the core and domains (`build_core.py`, `KE Domains/_build/build_domains.py`, or re-ingest) so every asset declares v2.0 (policy P07). Restart `proxy.py` so the new route is served.


## Semantic Governance v2.1 and the AI circuit breaker (4.6.0)

- **Guide**: `Semantic_Governance_v2.1_DRAFT` (Word and PDF in `../Semantic Governance/`, PDF in `docs/`) is in force. New §2.7 *Processing and Outbound Services, and Orchestration*: processing (mapping, inferencing, learning) and outbound (search, contextual relevancy, conversational AI, publishing, APIs) microservices, topic namespaces, one orchestrating agent per tier, and decision evaluation by the AI circuit breaker gateway for every agent and human decision.
- **Conformance Review**: each disposition is evaluated by the gateway (`ingest_api.evaluate_decision`) and stored with its decision envelope (`ke-disposition/2`). HALT: waiving a finding on a load-blocking (guardrail) rule; COMPLY: accepting an error, held until **Trustee sign-off**; PASS: everything else. Ingestion learns only from PASS decisions (`ke_ingest.effective`).
- **Standards Conformance**: six §3.13 jobs-model rules (job steps, job step in a job, outcome per step, outcome mapped to a job step, outcome measured, persona performs jobs); Conformance Review lists them under *Jobs model (§3.13)*.
- **Retrofit**: `RESOLUTION['2.1']` in `ingest/ops_spec.py` resolves G20 (measured agent assurance).
- Restart `proxy.py` so the disposition gate is served.

## Semantic Governance v2.3 (4.7.0)

v2.3 (Draft, 2026-11-05) is an **amendment set**: twelve changes (A1–A12) to the v2.2 Draft. It is stored as `docs/Semantic_Governance_v2.3_Amendment_Set_DRAFT.pdf` (the original is `../Semantic Governance/Semantic Governance Guide v2.3 — Amendment Set (Draft).pdf`). `ingest/guide_sync.py` treats an amendment set for a later edition than the newest full guide as the edition in force and records the guide it amends (`baseEdition`, `baseFile` in `assets/ke-guide.js`). The full guide text stays v2.2 until the amendments are merged into a v2.3 PDF; saving that as `Semantic_Governance_v2.3_DRAFT.pdf` makes it take over.

| Amendment | In the workbench |
|---|---|
| A1 BFO lineage, immutable core | rules `derivation-bfo`, `core-immutable` |
| A2 minting only at core or a top-level domain | rule `primitive-site` |
| A3 limit and report parents | rule `polyhierarchy`; measure polyhierarchy rate |
| A4 edge types and allowed-edge matrix | rule `edge-matrix`; matrix in `ingest/structural_checks.py` (`allowedEdges` in `ke-ingest.config.json` overrides it) |
| A5 tenant concepts derive from core or domain | rule `tenant-derivation` |
| A6 three orphan checks | `derivation-bfo`, `label-resolution` run per graph; schema binding coverage is *not yet measured* |
| A7 persona labels, scope placement | guide rule; lexicon assets are not built yet |
| A8 pending state and disposition | **Pending terms** page, `ingest/pending.py`, `/api/ingest/pending`, `/pending-dispose` |
| A9 per-tenant graphs | rule `tenant-isolation` (a guardrail: waiving it in Conformance Review is HALT) |
| A10 MTBH = T_ops / N_h | defined by the AI Circuit Breaker v3.0 registry; no tool text used the retired wordings |
| A11 structural measures | eight measures emitted per graph |
| A12 dashboards read telemetry | `ingest/telemetry.py` → `data/ops/telemetry.jsonl` → Operations Dashboard **Measures** tab |

The browser rules are in `assets/ke-structural.js` (loaded by Standards Conformance and Conformance Review); the build runs the same rules in `ingest/structural_checks.py`, which `ingest/build_ops_snapshot.py` calls before it reads telemetry. Run `python3 ingest/structural_checks.py` to emit events alone.

Provisional choices, listed as Decision actions until the guide names them: the allowed-edge matrix, `core:formalizedBy` / `rdfs:subClassOf` as the declaration of a primitive’s BFO parent, and `core:hasResolutionState core:pending` for the pending state.

Still to do: rebuild the core and domains so assets declare v2.3 (policy P07) and give every primitive a BFO parent (P10). Restart `proxy.py` so the pending-term routes are served.

## Semantic Governance v2.3 and v2.4 as full guides (4.8.0)

The complete set is in `docs/`: `Semantic_Governance_v2.2_DRAFT.pdf`, `Semantic_Governance_v2.3_DRAFT.pdf` (v2.2 plus the twelve v2.3 amendments, A1–A12) and `Semantic_Governance_v2.4_DRAFT.pdf` (v2.3 plus A13–A24, glossaries and acronyms). The Word sources and PDFs are in `../Semantic Governance/`, named `Semantic_Governance_v<major>.<minor>_DRAFT`. `docs/Semantic_Governance_v2.3_Amendment_Set_DRAFT.pdf` stays as history; the v2.4 amendment set is not copied to `docs/`.

- **Version management**: `ingest/guide_sync.py` takes the newest *full* guide as the edition in force (`kind: guide` in `assets/ke-guide.js`). An amendment set decides the edition only while no full guide for that edition exists, so merging the amendments into a full guide, saving it as `Semantic_Governance_v<M>.<N>_DRAFT.pdf`, and opening the workbench is the whole procedure. `previous` is the edition before; `editions` lists every edition found.
- **Now in force**: 2.4. `conformsTo` is `…/standard/semantic-governance/2.4/` and `standardsRef` names v2.4 in `ingest/ke-ingest.config.json`. Assets keep declaring the edition they were built under until the core and domains are rebuilt, and policy P07 reports them.
- **Retrofit**: `RESOLUTION['2.4']` in `ingest/ops_spec.py` covers G34–G45 (one per amendment A13–A24); `OPEN_2_4` lists the ten open items as Decision actions. `GUIDE_EDITION` is `2.4` and `GUIDE_NEXT` is `2.5`.
- **Tool work still to do for v2.4**: glossary as a source kind in ingestion; the scoped acronym configuration (`acronyms.scopes`) and its first-run migration; the twelve rules in A23 added to the build and `loadBlockingRules`; the dangling-reference report on every load; the ten glossary and mapping measures emitted as telemetry; `core:mapping-record` and its properties in a core release.


## Semantic Architecture pages in Reference (4.9.0)

The architecture document is the master (Semantic Architecture v7.1, titled HSGA up to 7.0). Everything in Reference about the architecture is built from it:

- **Semantic Architecture v7.1** (`tools/semantic-architecture.html`, figures in `tools/semantic-architecture/`) and **Semantic Architecture v7.1 (PDF)** (`docs/Semantic_Architecture_v7.1.pdf`).
- **Semantic Architecture Walkthrough** (guided overview) and **Semantic Architecture Explorer** (engineering reference), authored in `../Semantic Architecture/` as `Semantic Architecture Walkthrough.html` and `Semantic Architecture Explorer.html`.

To change any of them, change the master first, then run the scripts in `../Semantic Architecture/build/` (see its CHANGELOG-v7.1.md): `build71.py` for the master, `build_html.py` for the master page, `build_walkthrough.py` and `build_explorer.py` for the two pages. Then run `python3 ingest/hsga_sync.py`: it publishes the Walkthrough and Explorer to `tools/hsga-walkthrough.html` and `tools/hsga-explorer.html` with the workbench bridge and keeps the copy it replaces in `legacy/hsga/<name>-<date>.html`. The earlier `tools/hsga-overview.html` is hidden but kept.

## KE Governance (4.19.0)

The Governance Architecture (Policy & SSOT) has its own shell, `KE Governance.html`, in `../Semantic Governance/`. Every path in it is relative to the repository layout (`../KE Workbench/`). Open it through the repository server: http://localhost:3000/Semantic%20Governance/KE%20Governance.html; it shares the workbench tools, settings, theme and GraphDB connection. Opened from disk or on the website, its pages load but the GraphDB tools show GraphDB offline. Its navigator: **Overview** (the Governance page of the SAE Dashboard), **01 Policy Authoring Point**, **02 Rules, Logic & Calcs**, **03 Reference Docs** and **04 Release Notes**. Those two tool sections left the workbench navigator; the tools stay in `tools/`, with the same addresses and deep links, and links from other tools still open them as workbench tabs.

`index.html` and `../Semantic Governance/KE Governance.html` are the same shell code; only the `KE_APP` block at the top differs (name, overview page, storage key, folders, and `registry`), plus the `../KE Workbench/assets/` paths in its head. If you change the shell code in one file, copy the change to the other.

KE Governance's sidebar is `../Semantic Governance/KE Governance/governance-registry.js`, and its paths are relative to `KE Governance.html`. It defines the Reference Docs and Release Notes entries (the reference and release pages, and the newest `Semantic_Governance_v*.pdf` in that folder, named by `assets/ke-guide.js`) and lists the Policy Authoring Point and Rules, Logic & Calcs groups by id. Those tools are still defined here in `assets/ke-registry.js`, where they live; `shell: 'governance'` keeps them out of the workbench navigator.

The Overview, Governance reference documents and Architecture releases pages (`../Semantic Governance/KE Governance/governance-overview.html`, `governance-reference.html`, `governance-releases.html`) are generated with the SAE Dashboard from the SAE document and the change list. Rebuild them with the dashboard:

```bash
cd ~/Documents/GitHub/Knowledge-Engineering/"Semantic Ecosystem"/build
python3 build_dashboard.py ../Semantic_Architecture_Ecosystem_v2.1.md ../SAE_architecture_change_list.md "../SAE Dashboard.html" --governance "../../Semantic Governance"
```

Tool releases is `tools/release-notes.html?scope=governance`: the workbench release notes, keeping only items about the Policy Authoring Point and the Rules, Logic & Calcs tools.

## Measure taxonomy (4.18.0)

Measures are metrics computed by calculations. The calculations are already the measures library; the measure taxonomy (`taxonomy-measure-0.1.0.ttl`, graph `https://www.insperity.com/taxonomy/measure/`, prefix `mt:`) gives each measure its own concept: label, published metric name as `skos:notation`, definition, and unit, grain and calculation in the scope note. Seven families: advisor persona, advisor value, advisor integrity, KEEL quality, governance, program, enterprise.

`ccl:MeasureDefinition` entries in the SSOT classification mapping name the concept each calculation computes. The classify step adds `ccl:measureDefinedBy` from each measure to its concept and takes the measure's label from the concept. A measure with no definition is a Warning in the classify checks. To add a measure: add the concept to the taxonomy, add a `ccl:MeasureDefinition` to the mapping, publish the calculation, and re-run the classify step.

## Governed artifacts in the SKL (4.10.0)

**Design rule.** A policy, standard, guideline, rule, constraint, logic, calculation or measure is identified by its **relations to governed SKL concepts**, never by an attribute value (such as `Rule_Type`) or an `rdf:type`. Re-labelling or re-structuring a concept never means editing instances, and one query works across the SSOT, `peo-es` and anything added later.

| Relation | Points at | Example |
|---|---|---|
| `ccl:hasArtifactKind` | core policy, rules, requirements, logic and measure taxonomies | `rul:business-rule`, `req:constraint`, `msr:calculation`, `msr:derived-measure`, `pol:organizational-policy`, `pol:international-standard`, `pol:guideline` |
| `ccl:hasDeonticModality` | core policy taxonomy, Norm branch | `pol:obligation`, `pol:prohibition`, `pol:permission` |
| `ccl:hasRuleForm` | core rules and core measure taxonomies | `rul:threshold-rule`, `rul:timing-rule`, `rul:guardrail-rule`, `msr:ratio-calculation` |
| `ccl:aboutSubject` | rule domain taxonomy (`taxonomy/rule-domain/`) | `rd:payroll-and-tax--wage-and-hour` (its domain is reachable by `skos:broader`) |
| `ccl:calculatedBy`, `ccl:calculates`, `ccl:definedBy` | other artifacts | MSR-048 *Client retention* is calculated by CALC-048 and defined by MET-001 to MET-005 |
| `ccl:relatedArtifact` | other artifacts | from the SSOT `Related_Rules` field |
| `ccl:derivesFrom` | the regulation, statute, standard, internal standard, policy, contractual instrument or rule it derives from | PAY-001 derives from the FLSA; BR_LEAVE_01 from the paid leave policy and the IL, Cook County and Chicago leave laws |
| `ccl:appliesInJurisdiction` | jurisdiction taxonomy | TAL-005 applies in CA, CO, IL, MA and NY; internal rules in *Any jurisdiction (system-wide)* |
| `ccl:appliesAtJurisdictionLevel` | core location taxonomy: national, state, local, tax jurisdiction | rules whose jurisdiction varies by state or locality |
| `ccl:appliesAtLocationType` | core location taxonomy: worksite, remote work location, cloud region, web address | worksite posting and pay transparency rules |
| `ccl:recordedIn` | the SSOT store record | the full text (logic, trigger, precedence, notes) stays in the store |

All concept relations are sub-properties of `ccl:classifiedBy`. Find everything that is a kind of standard with `?x ccl:hasArtifactKind/skos:broader* pol:standard`.

**Graphs** (all additive; no SSOT store graph, `peo-es` graph or core graph is changed):

| Graph | What | Built by |
|---|---|---|
| `https://www.insperity.com/ontology/core-classification/` | the relations above and the mapping vocabulary | `data/governance-classification/` |
| `https://www.insperity.com/taxonomy/rule-domain/` | 23 domains, 166 sub-categories (Draft 0.1.0) | `data/governance-classification/` |
| `https://www.insperity.com/taxonomy/jurisdiction/` | Any jurisdiction (system-wide), the United States, 14 states, 7 local jurisdictions; level via `dcterms:type`, matched to peo-es jurisdictions | `data/governance-classification/` |
| `https://www.insperity.com/ontology/core-relations/` | Core relations ontology: `rel:issuedBy`, `rel:enforcedBy`, `rel:ownedBy` (policy → party) and their inverses; `pes:enforcedBy` is a sub-property of `rel:enforcedBy` | `data/governance-classification/` |
| `https://www.insperity.com/resource/policy/` | Policy registry (was the governance authority registry, `resource/governance-authority/`, until 4.15.0): the regulations, statutes, standards, internal standards, organizational policies and contractual instruments artifacts derive from, each with kind, jurisdiction, `ccl:matchPattern` and its lines of authority (`rel:issuedBy`, `rel:ownedBy`) | `data/governance-classification/` |
| `https://www.insperity.com/resource/authority/` | Authority registry: the parties that issue, enforce or own policies, classified by `ccl:hasPartyKind` under Authority in the core party taxonomy (legislatures, government agencies, standards bodies and their committees, governance bodies, policy owners); reuses the peo-es agencies and the Insperity organization | `data/governance-classification/` |
| `https://www.insperity.com/mapping/ssot-classification/` | which store graph supplies artifacts; which stored value stands for which concept; which text fields name authorities; jurisdiction and location patterns; derivation chains | `data/governance-classification/` |
| `https://www.insperity.com/shapes/governance-artifact/` | SHACL: every artifact has a kind; every classification is a SKOS concept; every measure is built from a calculation; whatever an artifact derives from is classified (Violations); subject, form, authority and jurisdiction (Warnings) | `data/governance-classification/` |
| `https://www.insperity.com/resource/governance-artifact/` | the governed artifacts and their relations | `assets/ke-classify.ru` — never edit by hand |

**How it stays current.** `assets/ke-classify.ru` is one generic SPARQL Update that reads only the mapping and the policy registry. The workbench runs it after every SSOT Editor save (`assets/ke-ssot-store.js` → `KeClassify.refresh()`); `ingest/peo_ssot_load.py` and `ingest/ssot_tools_load.py` run it after they load; `python3 ingest/classify_governance.py` runs it and verifies the result. When a new value appears in the SSOT (a new domain, rule type or category), the verifier warns; add the concept and a `ccl:ValueMapping` to the mapping file and reload it with `--replace`.

**Policies and authorities (4.15.0).** Laws, regulations, standards and organizational policies derive from the Policy concept (core policy taxonomy 0.2.0, `policytax:policy`, formalized by `core:policy`); authorities derive from the Party concept (core party taxonomy 0.2.0, `partytax:authority`, with external: legislature, government agency, court, standards body; internal: governance body, policy owner). The core relations ontology relates a policy to who issued it, who enforces it and who owns it. Issuers are recorded only where the data states them (statutes and ordinances → the legislature of their jurisdiction; regulations and guidance → the agency named; standards → the committee in `ke:committee` or the publishing body; internal policies → Insperity). Enforcement reuses `pes:enforcedBy`. Owners come from `pes:ownerRole`. `classify_governance.py` checks that every issuer, enforcer and owner is classified as an authority (Violation) and reports the open lines of authority (Warnings): policies with no issuer, laws or regulations with no enforcing authority, and policies with no internal owner. To fill a gap, add the party to `registry-authority-*.ttl` and the relation to `registry-policy-*.ttl`, then reload with `--replace`; or edit relations in the Relations Editor.

**Policy Authoring Point (4.17.0).** `tools/policy-authoring.html` manages the authority layer: policy lifecycle status and effective dates, lines of authority (issued by, enforced by, owned by), authorities, and policy-to-policy mapping (core relations ontology 0.2.0: implements policy, issued under, amends, supersedes, preempts, part of policy, aligns with, conflicts with). It writes only to `https://www.insperity.com/resource/policy-governance/`, with a change record per change; that graph is loaded once from `data/policy-authoring/policy-governance-seed-0.1.0.ttl` and is then the store of record in GraphDB (use Export for a file copy). Policy-to-policy mapping is separate from the SSOT mapping of rules, constraints, logic, calculations and measures to policies (`ccl:derivesFrom`, built by `assets/ke-classify.ru`). Ingestion connectors are planned, not built: each will propose candidate changes with provenance that are reviewed and released in the Policy Authoring Point.

**What reads it.** The Standards & Compliance Map selects policies, rules, calculations, logic, laws and standards through `hasArtifactKind` + `skos:broader*`. The SSOT Rules, Logic & Calcs Registry shows each item's classification (*In the SKL*), filters each register by any SKL concept, and decides which view an ID opens in from its kind.

**Authorities, jurisdictions and locations (4.11.0).** `derivesFrom` comes from the SSOT source fields (`Regulatory_Standards_Source`, Editor descriptions, Calc Library names, PEO standard bodies) matched against the registry's `ccl:matchPattern`, plus artifact notations named there (e.g. "(GOV-014)"). Jurisdictions come from `Jurisdiction_Scope` patterns, the Editor's jurisdiction domains (`namespace`) and, through the derivation chains, from the authorities themselves. To cover a new source, add the policy (or a pattern) to `registry-policy-0.3.0.ttl`; for a new place, add it to `taxonomy-jurisdiction-0.1.0.ttl`; reload with `--replace`. Remaining gap: two peo-es logic rules that no business rule uses have no authority in the test snapshot (they do in value-kb). Guideline is a kind ready for use; no artifact is a guideline today. `rul:guideline` in the core rules vocabulary (a rule that only warns) is a different concept from `pol:guideline` (a non-mandatory governance document).

