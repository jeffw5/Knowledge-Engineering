# Semantic Services Workbench (KE Semantic Services)

The workbench of the Semantic Services Architecture (SSA, formerly the Engineering Realization Architecture), run by the Virtual Team. Formerly the KE Virtual Team workbench, in the KE Realization folder.


An implementation of *Virtual Engineering Team & Agentic Fabric Specification* (the PDF in this folder). The team has four isolated Claude agents in a hub-and-spoke layout:

| Agent | Role | Receives | Hands off |
|---|---|---|---|
| **ROUTER_AGENT** (hub) | Intake, intent classification, DAG decomposition, dispatch | user request, approved nodes | one spoke per cycle |
| **BUILDER_AGENT** | Architecture and implementation | `ROUTED`, `NEEDS_REVISION` | `IN_TEST` → Tester |
| **TESTER_AGENT** | Adversarial verification | `IN_TEST` | `APPROVED` → Router · `NEEDS_REVISION` → Builder · `MAINTENANCE_TUNING` → Maintenance |
| **MAINTENANCE_AGENT** | Prompt and config tuning | `MAINTENANCE_TUNING` | `IN_TEST` → Tester · code bugs via Router |

Agents exchange only `AgenticFabricHandoffPayload` JSON (spec 2.1). Each call is stateless, so the Tester never sees the Builder's reasoning.

You can run the team three ways: from the web interface, from Terminal, or inside Claude Code.

## 1. Semantic Services Workbench (index.html)

Easiest: double-click `start.command` in the Knowledge-Engineering folder. It starts this workbench in the background on http://localhost:3001/ (also reachable at http://localhost:3000/KE%20Semantic%20Services/ through the repository server) with the rest of the repository. By hand, from this folder:

```bash
cd "KE Semantic Services"
source .venv/bin/activate
pip install -e ".[dev]"          # once, after each update
export ANTHROPIC_API_KEY=...     # needed for real runs
python3 proxy.py                 # opens http://localhost:3001/  (index.html)
```

Options:
- `python3 proxy.py --demo` uses sample data and scripted agents, with no API calls.
- `--port 3005` picks another port. The default, 3001, keeps it clear of the KE Workbench on :3000.
- `--no-open` stops it opening the browser.

If you double-click `index.html` without the launcher, the page shows these steps instead.

The layout matches the KE Workbench: `index.html`, `assets/` (including the Workbench's own `ke-theme.css` and `ke-bridge.js`) and `tools/`. You get the same grouped sidebar, tabs, status pill and light/dark setting.

| Group | Tool | What it does |
|---|---|---|
| | **Overview** | Readiness, counts, the lifecycle, the working loop |
| Operate | **Run Console** | Write a request, attach files or built registry entries, start a run, follow it live, stop it |
| | **Operations Dashboard** | KPIs, team load, run history; each run's timeline, artifacts, criteria, logs and record; Run again; Save to registry |
| Registry | **Agent Registry** | **Virtual Team:** versioned prompts with the protected lines enforced. **Semantic Services:** Inbound, Processing, Outbound and Common (shared) agents and microservices, each with spec, contract, guardrails, dependencies, system prompt, status, spec history, versions and runs; Build, Re-test, Extend |
| Registry | **Agent & Service Map** | The runtime agents of the PEO Sales Advisor (Keel and North Star) as they run in Copilot: agent families, Copilot packages and deployment, and for each agent its triggers, tools, guardrails and the SSOT rules, constraints and calcs it applies. Moved from the KE Workbench's retired *Agents & operations* group (KE Workbench 4.22.0) |
| Service Builder | **Mapping Agent Dashboard** | Design-time mapping runs: build a workflow from pipeline stages and domain agents, run it over the demand queue, review proposals in the human-in-the-loop queue, and follow the validation gate, KGCL commit log, circuit breakers and drift. An in-browser simulation for now; not yet connected to the registry or the graph |
| Knowledge & versions | **Document Library** | Versioned reference documents (PDF, Markdown, Office, images, RDF and more), read in place. Seeded with the Agentic Fabric Specification, the **Semantic Services Workbench Design** and the release notes |
| | **Releases & Versions** | Unreleased changes, cutting a release, release history with notes and manifests; Git status, commit and tag for this folder |
| Reference | **Fabric Reference** | Routing matrix, allowed handoffs, guardrails, handoff schema |

### Semantic Services portfolio

`python3 -m ke_fabric.importer semantic-services` loads the SKL Semantic Services portfolio. It's authored from the architecture documents in `ke_fabric/seed/semantic_services.py` and contains 92 entries:

- 19 agents with system prompts
- 67 microservices, including capture-session, the target adapters and the proposed downstream services
- 6 platform foundations: event-backbone, schema-registry, microservice-base, agent-base, llm-gateway and route-plan-registry

Every entry has its contract, guardrails, dependencies, source section and build phase (Phase 0 to 4, or Later). It also writes `registry/build_conventions.md`, which is appended to every build request so all components follow the Roadmap's reference implementation. Edit that file to change the conventions.

The Agent Registry's **Build plan** lists each phase in dependency order, so you build left to right. The import is additive and idempotent.

`python3 -m ke_fabric.importer doc FILE --title "…" --category Architecture` adds a reference document. A file already in the library is skipped. A file with an existing title becomes a new version of that document.

### Design Intake and the SSOT Rules Map

**Design Intake** (Registry group) turns design documents into registry entries and SSOT items:

1. **Extract.** Pick a document in the library, or upload a PDF or Markdown file, and press **Extract**. Claude reads it and proposes the agents, microservices, calculations, rules and constraints it specifies, with links between them: which rules a component applies, which constraints it enforces, which calcs it computes or reads. Extraction needs the API key, like runs.
2. **Review.** Every proposal waits until you approve, edit or reject it. A proposal that matches an existing registry entry or SSOT item is shown as "same as …" and approving links to it instead of duplicating it (**Approve as new** overrides that). **Approve all** does SSOT items first, then components, so links resolve.
3. **What approval does.** Agents and microservices become Agent Registry entries (or fill gaps in the existing entry). Calculations become **SSOT calculation** entries, shown in the Agent Registry's own section. Rules, constraints and calcs join the SSOT pre-load. A build request for an entry now lists the SSOT items linked to it, so the team implements and tests each one.
4. **Publish.** Set the KE Workbench folder (the one with `tools/ssot-rules-map.html`) and press **Publish to Rules Map**. That writes `tools/ssot-preload.js` and `tools/ssot-preload.json` there, and on first publish inserts a small loader into `ssot-rules-map.html` right after its embedded data. The original page is kept as `ssot-rules-map.html.pre-ke-vt`. The loader merges the pre-load into the page's data when it opens; the embedded data is not changed, IDs already in the page are skipped, and **Remove loader** takes it out again. Reload the Rules Map after publishing.

Pre-loaded items carry the status **Pre-loaded (Semantic Services)**. Rule IDs keep the document's own ID where it is free (DAT-01, SOP-07); constraints and calcs get `CON-6nn` and `CALC-6nn`, because the Rules Map sorts them into its tabs by those prefixes, and keep the document's ID in their name. Consumers get `AG-Snn` and `MS-Snn`.

`python3 -m ke_fabric.importer designs FOLDER` adds the four design documents of 3 Dec 2026 (SSOT Catalog, Outbound, Processing, AI Circuit Breaker) from a folder holding their PDFs, and queues their extractions — made by Claude in chat, no API call — for your review.

### SSOT Crosswalk

**SSOT Crosswalk** (Registry group) links every SSOT rule, constraint and calc to the laws and standards it answers to:

- **Laws:** federal, state, county and municipal statutes, regulations and ordinances, from the PEO Standards & Compliance Map in the Document Library.
- **Standards:** ISO/IEC and W3C standards from the KE governance scheme embedded in that map, plus IEEE standards and the Rules Map's own standards list.

Each authority is held once. One the Rules Map already lists keeps its row; a law inside a bundled row gets its own row marked as a detail of it.

The Rules Map's existing links are kept. New links are proposed from what each rule names in its source and from a curated reading against the PEO map's requirements, and each waits for your approval.

Approved links publish with the SSOT pre-load. In the Rules Map, the authorities appear on each rule's **Implements** line and on the Standards tab. The crosswalk can also be downloaded as Turtle, using the PEO graph's own IRIs.

**Rebuild proposals** keeps your decisions. See *SSOT Crosswalk — Design* in the library.

### Requirements lineage

Every change to the registry, the SSOT pre-load or the roadmap links is justified by a requirement anchored in *Semantic Architecture v7.1*.

- Design Intake has a sixth kind, **requirement**, and the Document Library a **Requirements** category.
- Approving a requirement stamps it on the registry entries it names (Agent Registry → entry → *Requirements & roadmap*); reopening it removes the stamps.
- A spec edit can name the requirement it carries out (*Justified by requirement*); the spec history records it, or that none was named.
- Where v7.1 does not cover a requirement, the requirement names a change request for v7.2. Change requests are loaded as requirement items of their own document.

`python3 -m ke_fabric.importer requirements --architecture "../KE Workbench/docs/Semantic_Architecture_v7.1.pdf"` loads *SKL Delivery Portfolio, Registry and SSOT Lineage — Requirements v1.0* (23 requirements, written from the requests of 9 and 10 Dec 2026), *Semantic Architecture v7.1 — Change Requests for v7.2* (CR-01 to CR-10), *KE Virtual Team — Design* v3 and v7.1 itself. The requirements arrive pending; approve them in Design Intake. Source: `ke_fabric/seed/requirements_2026_12.py`.

### Portfolio sync (GraphDB)

Agent Registry → *05 · Portfolio sync* keeps the registry, the SSOT couplings, the roadmap and the enterprise services in step through GraphDB (`value-kb`). Off until switched on; settings in `registry/graphdb.json`. Each system writes only its own graph; slips, SSOT changes and unreleased design-time inputs are flagged, never applied. See *KE Virtual Team — Design* §11.

### Version control

- **Virtual Team prompts.** Every edit or adopted patch is a new version. Runs record the versions they used.
- **Semantic Services entries.** Spec edits create spec revisions, with the previous spec kept. Approved builds become numbered versions with their files.
- **Documents.** Every upload is a new version. All versions stay readable.
- **Change log.** Every change is appended to `registry/changelog.jsonl`.
- **Releases.** A release pins the exact version of every prompt, entry and document in `releases/<version>/manifest.json`. It also lists the changes and regenerates the **Semantic Services Workbench release notes**: a new version in the library, plus `RELEASE_NOTES.md` here.
- **Git.** Releases can commit this folder and tag it as `vt-v<version>`. It never commits files outside this folder. Push with your usual Git client. *As of 10 Dec 2026 the folder is not a Git working copy, so this step is unavailable until it is.*
- **Superseded files.** As in the KE Workbench, a release that changes code or interface keeps the replaced copies in `legacy/<previous version>/` (2.2.0 → 2.3.0 is the first).

The first start seeds the library and cuts release **1.0.0**. The history before that (0.1.0, 0.2.0) is recorded too.

### Storage

Everything lives in this folder as plain files. Commit everything except `runs/`:

| Path | Holds |
|---|---|
| `registry/` | Prompt versions, Semantic Services catalog and builds, settings, change log |
| `docs/` | Document library and every document version |
| `releases/` | Release history and manifests |
| `intake/` | Design Intake extractions and every review decision |
| `crosswalk/` | SSOT crosswalk authorities, links and decisions |
| `RELEASE_NOTES.md` | The generated release notes |
| `runs/` | One folder per run (git-ignored) |

The server listens on `127.0.0.1` only. Write requests must carry an `X-KE-VT` header and come from the same origin. HTML documents in the library are served sandboxed. Runs started from Terminal also use the registry's active prompts and appear on the dashboard.

## 2. Terminal (Anthropic API)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export ANTHROPIC_API_KEY=...

# The spec's first virtual training loop (section 7.2: token-bucket rate limiter)
python -m ke_fabric --verify --execute-tests

# Your own request, starting from existing KE files
python -m ke_fabric "Build a SHACL validation service for the HR Advisory ontology" \
    --context-dir ../ontology --execute-tests
```

Each run writes to `runs/<timestamp>-<task>/`:
- `workspace/`: the approved artifacts
- `transcript.jsonl`: every handoff payload, for audit and replay
- `final_payload.json` (or `last_payload_unapproved.json` if the run stopped)
- `prompt_patches/`: Maintenance Agent prompt changes that the Tester approved. **These are not applied automatically.** Review them, copy the ones you accept into a directory, and pass that with `--prompt-dir`.

Useful options: `--model` (default `claude-sonnet-5-5`, or set `KE_FABRIC_MODEL`), `--router-model claude-haiku-5-5`, `--max-steps`, `--max-tokens`, `--no-runtime-contract`, `--print-schema`.

## 3. Inside Claude Code

The `.claude/` folder gives Claude Code the same team:
- `.claude/agents/builder-agent.md`, `tester-agent.md` and `maintenance-agent.md` are subagents with the spec prompts. The Tester has no edit tools, so it cannot fix the code it is judging.
- `.claude/commands/fabric.md` makes the main session act as the Router hub: `/fabric <request>`.

## Where this goes beyond the spec's reference loop

The reference loop in spec 7.1 trusts each model's JSON. The runtime here enforces the rules in code:

- **State machine (`fsm.py`)**: every handoff is checked against the allowed `(state, target)` pairs for the agent that produced it, and against the routing matrix (3.3) for the Router. Only the Tester can set `APPROVED`. The Builder must always hand to the Tester. Maintenance and Tester may not change code artifacts (6.3).
- **Rejected handoffs** go back to the same agent with an `ERROR` entry explaining why (`--max-retries`, default 2). After that the run stops.
- **Immutable fields**: `task_id`, `parent_task_id` and `original_user_prompt` cannot be changed. `source_agent` is stamped by the runtime. `feedback_logs` is append-only.
- **Prompt-patch invariant (6.3)**: a patch must keep the role declaration and every `NEVER` / `ALWAYS` / `must` guardrail line word for word.
- **Bounded loops**: `--max-steps` (default 40) stops a Builder/Tester loop that never converges.
- **DAG execution**: after a node is `APPROVED`, control returns to the Router if `state_variables.pending_nodes` is not empty.
- **Real test evidence** (`--execute-tests`, opt-in): before the Tester rules, the runtime runs the Builder's pytest files and adds the real output to `feedback_logs`. This runs model-written code on your machine.
- **Path safety**: artifact paths that escape the workspace are rejected.
- **Model and token settings**: the spec's `claude-3-7-sonnet` and `max_tokens=4096` are out of date and too small for complete files. This runtime streams responses, defaults to 32k tokens and reports truncation as an error.

### Runtime contract

The four system prompts in `ke_fabric/prompts/` are the spec's text, unchanged. `runtime_contract.md` is added after each one. It states the conventions the runtime relies on: JSON-only replies, and the `pending_nodes`, `current_node`, `completed_nodes` and `prompt_patches` keys in `state_variables`. Pass `--no-runtime-contract` to run the prompts exactly as the spec gives them.

## Tests

```bash
pytest -q
```

The 32 tests use scripted agents, so they make no API calls. They cover spec paths A and B, maintenance escalation, every hub guardrail, decomposition, real test execution, the API runner and the web API. The web API tests cover CSRF protection, runs from the browser, stop and re-run, prompt versioning with the protected lines, building Semantic Services entries with their dependencies, document versions, releases and change log, and Git commits scoped to this folder.

## Layout

```
ke_fabric/
  prompts/          router.md builder.md tester.md maintenance.md runtime_contract.md
  schema.py         handoff JSON schema + validation
  fsm.py            lifecycle state machine and routing rules
  agents.py         isolated per-agent Claude execution
  runtime.py        hub loop, guards, DAG walk, run records
  executor.py       optional pytest execution
  workspace.py      safe artifact read/write
  registry.py       Virtual Team prompt versions + Semantic Services catalog
  library.py        versioned document library
  releases.py       releases, manifests, release notes
  history.py        change log and folder-scoped Git
  seed/             Semantic Services Workbench Design (seeded into the library)
  cli.py
  web/              server, run launcher, read model, demo
index.html          the workbench shell
assets/             ke-theme.css and ke-bridge.js (from the KE Workbench), vt-* shell and tool styles/scripts
tools/              one page per tool
proxy.py            starts the workbench on :3001
.claude/agents/     Claude Code subagents
.claude/commands/   /fabric hub command
tests/
```
