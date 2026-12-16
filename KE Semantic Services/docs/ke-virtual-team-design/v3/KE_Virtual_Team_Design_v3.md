# KE Virtual Team — Design

**Status:** draft · **Owner:** KE Architecture · **Version:** 3 (release 2.3.0, 10 Dec 2026) · **Implements:** *Virtual Engineering Team & Agentic Fabric Specification* · **Anchored in:** *Semantic Architecture v7.1* · **Requirements:** *SKL Delivery Portfolio, Registry and SSOT Lineage — Requirements v1.0*

**Changes from version 2.** Adds the requirement kind to Design Intake and requirements lineage on registry entries (§6, new §10), the GraphDB portfolio sync (new §11), the versioning rule shared with the KE Workbench (§5), and corrects the Git row of §5: the folder is not yet a Git working copy.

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
| Git | The folder is meant to live in the Knowledge-Engineering repository, but it is not yet a Git working copy (checked 10 Dec 2026). Until it is, the Releases tool cannot commit or tag, and superseded copies of changed files are kept as below. Once it is, the Releases tool commits this folder only and tags `vt-v<version>`; pushing stays with the operator |
| Superseded files | As in the KE Workbench: when a release changes the code or the interface, the copies it replaced are kept in `legacy/<previous version>/`, and the release notes say what changed and why, naming the requirements |
| Requirements | Every change to the registry, the SSOT pre-load or the roadmap links is justified by an approved requirement in Design Intake (§10). A release lists the requirements it carries out |

## 6. Interface

The interface follows the KE Workbench: a grouped sidebar, tools opening in tabs, and the shared `ke-theme.css` and `ke-bridge.js`, so the theme matches the Workbench in light and dark. Start it with `python3 proxy.py` and open `http://localhost:3001/` (`index.html`).

| Tool | Use |
|---|---|
| Overview | Readiness, counts, the lifecycle, the working loop |
| Run Console | Start a request, follow it handoff by handoff, stop it |
| Operations Dashboard | Run history, team load, timelines, artifacts, run records; run again; save to the registry |
| Agent Registry | Virtual Team prompts; the Semantic Services catalog with build, re-test and extend; SSOT calculations; per entry, the requirements that justify it and the roadmap deliverables that build it, with impact flags; 05 · Portfolio sync |
| Design Intake | Extract components, SSOT items and requirements from design and requirement documents, review them, publish the SSOT pre-load to the KE Workbench Rules Map |
| Document Library | Reference documents and their versions |
| Releases | Unreleased changes, release history and manifests, Git |
| Fabric Reference | Routing matrix, allowed handoffs, guardrails, schema |

### Design intake and the SSOT pre-load

Design documents are read by Claude through one forced tool call that returns typed proposals (agent, microservice, calculation, rule, constraint, requirement) and the links between them. Proposals are never applied without a person's approval. Approved components join the catalog, or link to an existing entry and fill only what it lacks; calculations become `calculation` entries. Approved SSOT items, the consumers that use them and the links form an overlay in the SSOT Rules & Standards Map's own data shape. The Virtual Team writes it next to the Rules Map as `tools/ssot-preload.js`; a loader inserted once after the page's embedded data merges it at load time, skipping any ID the page already holds. The embedded data stays the system of record for everything that was there before.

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
  registry/graphdb.json           GraphDB sync settings (off until switched on)
  registry/ssot_consumers.json    crosswalk: Rules Map consumers → registry entries, with review status
  registry/service_domains.json   holon → enterprise service domain links, with review status
  registry/sync_state.json        last sync, SSOT content hashes, flags already reported
  legacy/<version>/               superseded copies of changed files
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

1. **Require.** Before changing the registry, write the requirement, name its section of the Semantic Architecture (or raise a change request), load it in the Document Library under Requirements, and approve it in Design Intake.
2. **Specify** the entry in the Agent Registry, naming the requirement it carries out.
3. **Build** it. Watch the run in the Run Console and stop it if it drifts.
4. **Save** the approved run to the entry from the Operations Dashboard.
5. **Tune** the team. When the Tester escalates prompt drift, review the Maintenance patch in the Agent Registry and adopt it, or edit the prompt yourself.
6. **Re-test** dependents after a dependency changes.
7. **Release.** Cut a release in Releases, keep superseded files in `legacy/<previous version>/`, commit and tag it once the folder is under Git, then push from your Git client.

## 10. Requirements lineage

Design Intake has a sixth kind, **requirement**. A requirement document (library category *Requirements*) is extracted like a design document; each requirement carries its statement, rationale, anchor in the Semantic Architecture, acceptance criteria, origin (the request it came from, with its date), the registry entries it justifies, its status and any change request.

- **Approve.** Approving a requirement stamps it on every registry entry it names: id, title, document and version, extraction, anchor, time. Entries it names that do not exist are listed on the item, not created.
- **Reopen.** Reopening removes those stamps.
- **Spec edits.** Editing an entry's spec takes an optional *Justified by requirement*; the spec history records it, or records that none was named.
- **Graph.** The registry graph links each entry to its requirements (`rm:justifiedBy`); requirement resources carry their anchor (`rm:anchoredIn`).
- **Gaps.** Where the Semantic Architecture does not cover a requirement, the requirement names a change request for the next version. Change requests are loaded as requirement items of their own document, so the architecture's next version can be traced back to them.

The Semantic Architecture is the master. The Virtual Team, the KE Workbench and the roadmap follow it; updating it is a release of its own.

## 11. Portfolio sync (GraphDB)

When switched on (Agent Registry → 05 · Portfolio sync), the server keeps four portfolios in step through GraphDB repository `value-kb`. Each system writes only its own graph:

| Graph | Written by |
|---|---|
| Roadmap (`…/resource/delivery-roadmap/semantic-architecture-roadmap/`) | the roadmap page |
| SSOT Rules Map (`https://www.insperity.com/ssot/rules-map/DATA`) | the KE Workbench |
| Agent registry (`…/agent-registry/`) | this server, on every registry change |
| SSOT couplings and impact (`…/ssot-couplings/`, `…/impact/`) | this server, derived |

On each run (every 30 seconds by default, and after each registry change) it reads the roadmap and the Rules Map, rewrites its graphs and computes impact. Impact is **flagged only**, never applied: a deliverable forecast later than its baseline flags the components it builds, the run-time SSOT items they apply or enforce, its package and track, and enterprise services reached through approved holon links; a changed SSOT item flags its coupled components for re-test; an unreleased design-time item flags a build due within the readiness horizon. New flags are written to the change log and to `https://www.insperity.com/graph/change-log`.

The Rules Map names its consumers differently from the registry, so the coupling goes through a **crosswalk** a person reviews; only approved rows couple SSOT items to registry entries. Holon-to-domain links are reviewed the same way.
