# Design Intake and SSOT Pre-load — Design

*KE Virtual Team Workbench 2.0.0 · KE Architecture · 4 December 2026*

This document covers the changes in release 2.0.0. They complement the *KE Virtual Team — Design*, which describes the runtime, registries, interface and version control that 2.0.0 builds on.

## 1. Purpose

The Semantic Services are specified in design documents: architecture, component designs and the SSOT catalog. Those documents name the agents and microservices to build, the calculations and measures they compute, and the rules and constraints they enforce. Before 2.0.0 the KE Virtual Team only loaded components, through the portfolio import. The KE Workbench's SSOT Rules & Standards Map had no way to take new items: its data is embedded in the page.

Release 2.0.0 adds one route from a design document to both places:

- **Agent Registry.** Agents, microservices and calculations to build.
- **SSOT Rules & Standards Map.** Rules, constraints and calculations, plus the components that use them and the links between the two.

A person approves every item before it is loaded.

## 2. What changed in 2.0.0

| Area | Change |
|---|---|
| New tool | **Design Intake** (Registry group): extract, review, publish |
| Extraction | Claude reads a PDF or Markdown document and returns typed proposals through one forced tool call |
| Review | Approve, approve as new, edit, reject and reopen; approve-all in dependency order; matching against existing items |
| Agent Registry | New entry type **SSOT calculation**, with its own section; build requests list each entry's linked SSOT items; entries show those items on their Specification tab |
| KE Workbench | `tools/ssot-preload.js` and `.json` written next to the Rules Map; a loader inserted once into `ssot-rules-map.html` |
| Storage | `intake/intake.json` holds every extraction and every decision |
| Version control | Release manifests pin the intake decisions and a hash of the SSOT pre-load; new change-log group *Design intake & SSOT* |
| Importer | `designs FOLDER` loads the four design documents of 3 Dec 2026 with ready-made extractions |
| Settings | `ke_workbench_dir`: the KE Workbench folder |
| Tests | 42 automated tests (8 new) |

## 3. Flow

```
Design document ──▶ Extract ──▶ Proposals ──▶ Review ──┬──▶ Agent Registry entries
 (library, PDF/MD)   (Claude)    (pending)    (person)  │     (agent, microservice, calculation)
                                                        └──▶ SSOT pre-load ──▶ Publish ──▶ Rules Map
                                                              (rules, constraints, calcs,     (KE Workbench)
                                                               consumers, links)
```

1. **Extract.** Choose a document in the library, or upload one, and press **Extract**. Extraction runs in the background, and the page updates when it finishes.
2. **Review.** Each proposal is pending until you decide. The detail view shows every field Claude recorded and what the proposal matches.
3. **Apply.** Approval applies the item at once (section 5).
4. **Publish.** **Publish to Rules Map** writes the approved SSOT items to the KE Workbench folder. Reload the Rules Map to see them.

## 4. Item kinds

| Kind | Meaning | On approval |
|---|---|---|
| agent | A deciding component with a closed list of actions and an escalation path | Agent Registry entry with a generated system prompt, or a link to the existing entry; a consumer `AG-Snn` in the Rules Map |
| microservice | A deterministic component | Agent Registry entry, or a link to the existing entry; a consumer `MS-Snn` in the Rules Map |
| calculation | A formula with inputs, unit and window, including every measure | **SSOT calculation** entry in the Agent Registry and a calc `CALC-6nn` in the Rules Map |
| rule | A policy, governance statement or decision procedure | Rule in the Rules Map, using the document's ID when it is free |
| constraint | A condition a value or structure must satisfy | Constraint `CON-6nn` in the Rules Map |

Stage is inbound, processing, outbound or common. It maps to the Agent Registry groups `ss-inbound`, `ss-processing`, `ss-outbound` and `ss-common`.

Components carry their links:

- `ssot_refs` lists the rules they apply, the constraints they enforce and the calcs they read.
- `computes` lists the calcs they compute.
- `depends_on` lists other components.

A calculation can also name the component that computes it in `computed_by`. Links are written as the item's key, its document ID (ref), its name, or an ID that already exists in the Rules Map.

## 5. Review rules

- **Nothing loads without approval.** Extraction only creates proposals.
- **Matching.** At extraction and again at approval, each proposal is compared with:
  - Agent Registry entries, by name.
  - Items approved from other documents, by document ID or name.
  - The Rules Map's embedded items, by ID or name, when the KE Workbench folder is set.

  The interface shows a match as "same as …".
- **Linking, not duplicating.** Approving a matched proposal links to the existing item.
  - For a registry entry, it fills only the fields the entry lacks, adds the document to its source, and adds new dependencies. The entry's own specification stays authoritative.
  - For an SSOT item, the proposal takes the existing ID and is not added to the pre-load again.
  - **Approve as new** overrides the match.
- **Order.** Approve-all applies rules, then constraints, calculations, microservices and agents, so that links resolve. A link to an item that is not yet approved is skipped when the pre-load is built, and resolves once that item is approved.
- **Edit.** Only pending proposals can be edited. An edit re-runs matching.
- **Reject and reopen.**
  - Rejecting records the decision.
  - Reopening an approved SSOT item withdraws it from the pre-load.
  - A registry entry the item created is kept; retire it in the Agent Registry if needed.
- **Re-check links.** This re-runs matching for every pending proposal of an extraction.

## 6. Identifiers

| Item | ID | Why |
|---|---|---|
| Rule | The document's ID when it has the pattern `ABC-01` or `ABC-001` and is free, else `SSR-nnn` | Keeps the IDs readers know (DAT-01, SOP-07, CB-04) |
| Constraint | `CON-6nn` | The Rules Map sorts items into its tabs by the `CON-` prefix |
| Calculation | `CALC-6nn` | The Rules Map sorts items by the `CALC-` prefix |
| Consumer | `AG-Snn`, `MS-Snn` | Cannot collide with the embedded `AG-nn` and `MS-nn` |

Allocated IDs never reuse an ID that is embedded in the Rules Map or already allocated. A renumbered item keeps its document ID in its name ("DAT-03 · Freshness window") and in its notes.

## 7. Extraction contract

- **Call.** One Messages API request with the document as a document block (PDF as base64, or Markdown or text as plain text). It is forced to call the tool `record_design_items`. The model and output limit come from Settings.
- **Result.** A summary and a list of items. Each item has key, kind, name, stage and description, plus the fields for its kind:
  - Components: inputs, outputs, guardrails, decides, actions, escalate_to, acceptance, depends_on, ssot_refs, computes.
  - Calculations: formula, inputs, unit, target, window, grain, exclusions, domain, type, computed_by.
  - Rules and constraints: logic, type, trigger, precedence, source authority, jurisdiction, lifecycle, functions (GOD, CTL, DEC, EVT, KNW), applies_to, enforcement_point, compiled_form, on_violation, related.
- **Context given to Claude.**
  - The existing registry components, so reused components are named the same way.
  - The document IDs already approved.
  - The Rules Map's embedded IDs and names, when the KE Workbench folder is set.
- **Instructions.** Record everything the document specifies, use its own IDs and wording, link components to the items they use, and leave a field empty rather than guess.
- **Normalization.** Fields that do not belong to the item's kind are dropped. Strings and lists are trimmed and length-limited. Unknown functions are removed. An item without a name or kind is reported and skipped.
- **Failure.** A cut-off answer, a missing tool call or an API error marks the extraction failed and shows the reason. Nothing is loaded.

## 8. SSOT pre-load

The pre-load is built from the approved items whenever it is needed; it is not stored separately. It uses the Rules Map's own data shape:

| Key | Holds |
|---|---|
| `rules` | Rule objects: id, name, dom, sub, type, src, jur, trig, logic, prec, life, holon, doc, notes, fn, comps, rel, use, st |
| `econs` | Constraint objects with applies, ep, form, onv, srcRules |
| `ecalcs` | Calc objects with inputs, grain, excl, unit, srcRules, by, pub, down, refresh |
| `consumers` | Components that use items: id, name, kind, grp, purpose, rules, cons, calcs |
| `rows` | Links: consumer, consumer name, kind, item, item kind, Applies / Enforces / Reads / Computes |
| `owner` | Calc → the consumer that computes it |
| `sources` | The documents the items came from |

- **Status.** Every pre-loaded item has the status **Pre-loaded (Semantic Services)**.
- **Related items.** `rel` and `srcRules` list related items, resolved to their final IDs where they are approved.
- **Used by.** `use` names the components that use the item.
- **Published flag.** A calc is marked published only when its domain is one the Rules Map names metrics for and a consumer computes it.

## 9. Rules Map loader

**Files written to the KE Workbench folder:**
- `tools/ssot-preload.js`, which sets `window.SSOT_PRELOAD = {...}`.
- `tools/ssot-preload.json`, the same data as plain JSON for review and for other tools.

**The loader.** On first publish, two script elements are inserted into `tools/ssot-rules-map.html`, right after the script that holds `const DATA`, between the comments `ke-vt:ssot-preload start` and `end`. One loads `ssot-preload.js`; the other merges it into `DATA` before the page's own script renders.

**Merge rules:**
- The embedded data is never changed or removed. An item whose ID is already in the page is skipped.
- Constraints and calcs are added to both the object lists (`econs`, `ecalcs`) and the array lists (`cons`, `calcs`) that the page reads.
- A link is added only if its consumer and item both exist after the merge.
- An owner is set only for a consumer that exists.
- The merge result is left in `window.SSOT_PRELOAD_RESULT` and in the browser console.

**Safety and reversal:**
- The original page is kept once as `ssot-rules-map.html.pre-ke-vt`.
- Inserting again replaces the loader block rather than adding a second one.
- **Remove loader** strips the block.
- If `ssot-preload.js` is missing, the page loads as before.

The loader works when the page is served by the KE Workbench's `proxy.py` and when it is opened as a file.

**Checked.** The merge was tested in a browser against a copy of the current Rules Map: 250 embedded rules, 51 constraints, 50 calcs and 63 consumers. The page showed the pre-loaded items in its registers, consumers and links, with no script errors.

## 10. Agent Registry changes

- **New type.** `calculation` ("SSOT calculation"). Calculation entries are buildable like any entry. Their description carries the formula, target and window; inputs, outputs (unit and grain) and guardrails come from the design.
- **Own section.** The registry page lists calculations in a separate section, grouped as SSOT calculations, pillar measures, TOM measures, and chain-trust and other measures. The build plan excludes them, and the Common band's count excludes them.
- **SSOT items in build requests.** The build specification sent to the Virtual Team lists every SSOT item linked to the entry, with its ID, kind, mode, name, logic and target. The team implements and tests each one. The entry's Specification tab shows the same list.

## 11. Storage and version control

| Path | Holds |
|---|---|
| `intake/intake.json` | Every extraction (document, version, model, token use, summary), every proposal, and every decision with its time |
| `registry/changelog.jsonl` | New kinds: `intake.extract`, `intake.approve`, `intake.reject`, `intake.reopen`, `ssot.publish`, `ssot.uninstall`, `settings.update` |
| `releases/<v>/manifest.json` | From 2.0.0: `design_intake`, with each extraction's approved, rejected and pending counts and the SSOT pre-load's counts and SHA-256 |

Release notes list new extractions, changed decisions and a changed pre-load under *What changed in the release contents*. The change-log group is *Design intake & SSOT*.

## 12. Interface and API

**Design Intake page:**
- A band of counts: documents read, waiting for you, approved, pre-load, consumers and links, Rules Map status.
- 01 Extract.
- 02 Review: the extraction list, with the selected extraction's proposals filtered by kind, status and search.
- 03 Publish: KE Workbench folder (with folders found nearby), loader and publish state, download, view JSON, remove loader, publish.

**API.** Writes need the `X-KE-VT` header and the same origin, as before.

| Method and path | Use |
|---|---|
| `GET /api/intake` | Extractions, counts, vocabularies, pre-load counts, KE Workbench status |
| `GET /api/intake/<id>` | One extraction with its proposals |
| `POST /api/intake` | Start an extraction: `doc_id`, optional `version`, `instructions` |
| `PUT /api/intake/<id>/items/<item>` | Edit a pending proposal |
| `POST /api/intake/<id>/items/<item>/approve` | `mode`: `auto` (link when matched) or `new` |
| `POST …/reject`, `…/reopen` | Reject; put back to review |
| `POST /api/intake/<id>/approve-all` | Optional `kinds` |
| `POST /api/intake/<id>/rematch` | Match pending proposals again |
| `GET /api/ssot/overlay`, `…/overlay.js` | The pre-load as JSON, or as the script file |
| `GET`, `PUT /api/ssot/workbench` | KE Workbench folder: status, or set it (it must contain `tools/ssot-rules-map.html`) |
| `POST /api/ssot/publish`, `/api/ssot/uninstall` | Publish (installs the loader if needed); remove the loader |

## 13. Security

- **Local only.** The server still listens on `127.0.0.1` only.
- **What it writes.** It writes to the KE Workbench folder only on Publish or Remove loader, and only three files: `ssot-preload.js`, `ssot-preload.json`, and the loader block in `ssot-rules-map.html` (plus the one-time backup).
- **Writing the script file.** The pre-load script escapes `</` so its content cannot end the script element.
- **What leaves the machine.** Extraction sends the document to the Anthropic API under the account in the server's environment. Nothing else is sent.

## 14. Operating procedure

1. Start the server with `python3 proxy.py` and open **Design Intake**.
2. Set the KE Workbench folder under 03 Publish.
3. Extract a document, or load the ready-made extractions with `python3 -m ke_fabric.importer --home . designs FOLDER`.
4. Approve the SSOT catalog first, then the component designs. Edit or reject what is wrong.
5. Press **Publish to Rules Map**, then reload the Rules Map on `:3000`.
6. Build entries from the Agent Registry. Their build requests now carry their SSOT items.
7. Cut a release, which pins the decisions and the pre-load.

## 15. Initial load (3 December 2026)

The four design documents were read by Claude in chat and loaded as pending extractions, without an API call:

| Document | Proposals |
|---|---|
| SSOT Catalog — Rules, Constraints, Logic and Calculations | 133: 30 rules and logic items, 19 constraints, 11 calculations, 73 measures (25 pillar, 30 chain-trust, 18 TOM) |
| Outbound Semantic Services — Design | 22: 19 components with O-1 to O-12 acceptance tests, plus channel parity, reuse-before-build and the first reach gate |
| Processing Semantic Services — Design | 12: 9 components with P-1 to P-7 acceptance tests, plus the applicability order, the measurement stages and fail-closed tenancy |
| AI Circuit Breaker — Extension for Conversational Intelligence | 9: ai-circuit-breaker, trip predicate (CB-04), consequence-class tolerance (CB-02), ask on the weakest right (CB-01), SOP-07 to SOP-09, verdicts and holds, single-right floor |

Approving all of them, in a test copy, gives 41 rules, 22 constraints, 81 calcs, 27 consumers and 151 links. Three chain-trust measures link to the SSOT calculation they restate instead of duplicating it: PSI, citation accuracy, and T-S3 (= N_xt).

## 16. Limits and open points

- **SSOT Editor.** The editor (`tools/ssot-editor.html`) does not read the pre-load. Its "Edit" links do not find pre-loaded items. Edit those through Design Intake and publish again.
- **Similar IDs.** Rule IDs from the SSOT catalog (DEC-01) sit beside the embedded three-digit IDs (DEC-001). They are distinct items.
- **Placeholder actions.** `compliance-monitoring-agent` has placeholder actions until decision CD-35 states them.
- **Optional proposal.** `compute-measures` is proposed as the measure harness of work packages P-5 and O-12. The Processing design does not require a new component, so it can be rejected.
- **Document size.** Extraction is limited by the API's document limits (about 100 PDF pages per request). Split longer documents.
- **No hard delete.** Withdrawing an approved component does not delete the registry entry it created.
