# KE Virtual Team — Design

**Status:** approved · **Owner:** KE Architecture · **Implements:** *Virtual Engineering Team & Agentic Fabric Specification*

## 1. Purpose

The KE Virtual Team is a team of four Claude agents. It builds, verifies and maintains the **KE Semantic Services**: the agents and microservices that take knowledge in (inbound), transform it (processing), publish it (outbound), and provide the shared capabilities every stage relies on (common).

The team follows the specification's hub-and-spoke design. Each agent has one job and its own context, and every handoff goes through a hub that enforces the rules in code rather than trusting the agents to follow them.

## 2. The Virtual Team

| Agent | Role | Receives | May hand off |
|---|---|---|---|
| Router (hub) | Intake, intent classification, task decomposition, dispatch | New requests, approved sub-tasks, code bugs referred by Maintenance | Exactly one spoke per cycle; never approves |
| Builder | Architecture and implementation | `ROUTED` work, `NEEDS_REVISION` diagnostics | `IN_TEST` → Tester, always |
| Tester | Adversarial verification; the only agent that can approve | `IN_TEST` artifacts or prompt patches | `APPROVED` → Router · `NEEDS_REVISION` → Builder · `MAINTENANCE_TUNING` → Maintenance |
| Maintenance | Repairs prompt drift and instruction failures | `MAINTENANCE_TUNING` diagnostics | `IN_TEST` → Tester; code bugs → Router |

Each agent call is stateless. An agent sees only its system prompt and the handoff payload it receives, so the Tester never sees the Builder's reasoning.

## 3. Handoff contract

All agents exchange one JSON object, the *AgenticFabricHandoffPayload* (specification §2.1). Its main fields are:

- the task id
- the original request, which cannot be changed
- the lifecycle state and the target agent
- the artifacts (files)
- the acceptance criteria
- an append-only feedback log

### Lifecycle

```
ROUTED → IN_TEST → (NEEDS_REVISION ↺ Builder | MAINTENANCE_TUNING → Maintenance → IN_TEST) → APPROVED
```

### Rules the hub enforces on every handoff

- **Schema.** The payload must match the schema.
- **Allowed handoffs.** Only the state and target pairs allowed for the agent that just ran.
- **Routing.** The Router follows the routing matrix (specification §3.3) and dispatches exactly one spoke.
- **Approval.** Only the Tester may set `APPROVED`.
- **No edits outside the Builder.** The Tester and Maintenance may not change artifacts.
- **Fixed fields.** The task id, parent id and original request cannot change. The hub stamps `source_agent` itself.
- **Append-only log.** The feedback log only grows.
- **Safe paths.** Artifact paths must stay inside the workspace.
- **Protected prompt lines.** A prompt patch must keep the specification's role line and every NEVER / ALWAYS / must guardrail word for word.
- **Retries.** A rejected handoff goes back to the same agent with the reason, up to the retry limit. After that the run fails.
- **Step limit.** The step limit stops a Builder–Tester loop that never converges.

When real test runs are enabled, the hub runs the Builder's tests and puts the actual output in front of the Tester before it decides.

## 4. Semantic Services catalog

The Agent Registry holds the Virtual Team and the Semantic Services the team builds. The Semantic Services are organised in four groups:

| Group | Holds |
|---|---|
| Inbound | Agents and microservices that acquire, validate and classify incoming knowledge |
| Processing | Agents and microservices that map, enrich, reconcile and reason over it |
| Outbound | Agents and microservices that publish governed knowledge to consumers |
| Common (shared) | Agents and microservices used by all three stages: for example policy enforcement, lineage and provenance, audit |

Each group lists its **agents** and the **microservices** that support them.

### Each entry is a specification

| Field | Meaning |
|---|---|
| Purpose | What the entry is for |
| Inputs / Outputs | Its contract |
| Guardrails | One rule per line. The Tester must check each one |
| Depends on | Other entries this one uses. When the entry is built, re-tested or extended, the current files of each built dependency go to the team as context |
| System prompt | Agents only |
| Status | `planned` → `approved` → `deployed` → `retired` |

### How an entry is built

1. **Build.** The team receives the specification and the files of the entry's dependencies.
2. **Approve and save.** When the Tester approves, the run is saved to the entry as a new **version**. The version records:
   - the files
   - the request
   - the acceptance criteria that were proven
   - the run that produced it
   - the Virtual Team prompt versions and the spec revision it was built from
3. **Re-test** has the Tester verify the current version against the spec and its acceptance criteria.
4. **Extend** has the Builder change the current version while keeping those criteria passing.

## 5. Version control

Everything the workbench manages is versioned, and nothing is overwritten.

| What | How it is versioned |
|---|---|
| Virtual Team prompts | Every edit or adopted Maintenance patch is a new prompt version. Runs record which versions they used. You can activate any version again |
| Semantic Services entries | Spec edits create spec revisions, with the previous spec kept. Approved builds create numbered versions with their files |
| Reference documents | Each upload of a new file is a new document version. All versions stay downloadable |
| Change log | Every change above, plus settings, is appended to `registry/changelog.jsonl` |
| Releases | A release pins the exact version of every prompt, entry and document in `releases/<version>/manifest.json`. It lists the change log since the previous release, says what changed in the contents, and regenerates the release notes. The notes are a versioned library document and are also written to `RELEASE_NOTES.md` |
| Git | The folder lives in the Knowledge-Engineering repository. The Releases tool shows uncommitted changes in this folder, commits them (this folder only) and can tag a release as `vt-v<version>`. Pushing to GitHub stays with the operator |

## 6. Interface

The interface follows the KE Workbench: a grouped sidebar, tools opening in tabs, and the shared `ke-theme.css` and `ke-bridge.js`, so the theme matches the Workbench in light and dark. Start it with `python3 proxy.py` and open `http://localhost:3001/` (`index.html`).

| Tool | Use |
|---|---|
| Overview | Readiness, counts, the lifecycle, the working loop |
| Run Console | Start a request, follow it handoff by handoff, stop it |
| Operations Dashboard | Run history, team load, timelines, artifacts, run records; run again; save to the registry |
| Agent Registry | Virtual Team prompts; the Semantic Services catalog with build, re-test and extend; SSOT calculations |
| Design Intake | Extract components and SSOT items from design documents, review them, publish the SSOT pre-load to the KE Workbench Rules Map |
| Document Library | Reference documents and their versions |
| Releases | Unreleased changes, release history and manifests, Git |
| Fabric Reference | Routing matrix, allowed handoffs, guardrails, schema |

### Design intake and the SSOT pre-load

Design documents are read by Claude through one forced tool call that returns typed proposals (agent, microservice, calculation, rule, constraint) and the links between them. Proposals are never applied without a person's approval. Approved components join the catalog, or link to an existing entry and fill only what it lacks; calculations become `calculation` entries. Approved SSOT items, the consumers that use them and the links form an overlay in the SSOT Rules & Standards Map's own data shape. The Virtual Team writes it next to the Rules Map as `tools/ssot-preload.js`; a loader inserted once after the page's embedded data merges it at load time, skipping any ID the page already holds. The embedded data stays the system of record for everything that was there before.

## 7. Storage

```
KE Virtual Team/
  index.html, assets/, tools/     the interface
  proxy.py                        starts the local server on :3001
  ke_fabric/                      runtime, registries, server
  registry/                       agents.json, prompts/, catalog.json, catalog/, settings.json, changelog.jsonl
  docs/                           library.json and every document version
  releases/                       releases.json and one manifest per release
  intake/intake.json              design intake extractions and review decisions
  RELEASE_NOTES.md                generated at each release
  runs/                           one folder per run (not committed)
```

## 8. Security

- The server listens on `127.0.0.1` only.
- Write requests must carry the `X-KE-VT` header and come from the same origin, so other sites open in the browser cannot drive it.
- HTML documents in the library are served sandboxed.
- Only the interface folders are served as static files.
- Real runs need `ANTHROPIC_API_KEY` in the shell that starts the server. The key is never sent to the browser.

## 9. Operating procedure

1. **Specify** the entry in the Agent Registry.
2. **Build** it. Watch the run in the Run Console and stop it if it drifts.
3. **Save** the approved run to the entry from the Operations Dashboard.
4. **Tune** the team. When the Tester escalates prompt drift, review the Maintenance patch in the Agent Registry and adopt it, or edit the prompt yourself.
5. **Re-test** dependents after a dependency changes.
6. **Release.** Cut a release in Releases, commit and tag it, then push from your Git client.
