# RE Workbench

Requirements engineering workbench built to *Requirements Engineering Architecture v1.0*. Every tool reads and writes the Requirements Engineering Graph (REG) in GraphDB.

## Run it on GraphDB

1. Start GraphDB and create a repository named `reg` (any ruleset; RDFS-Plus is enough).
2. From this folder: `python3 proxy.py` (GraphDB elsewhere: `python3 proxy.py --graphdb http://host:7200`).
3. Open http://localhost:8765/ and go to **REG Explorer**.
4. In **Settings**, set the REG base IRI and the SKL namespace (the defaults under `example.org` are placeholders), then **Save and reconnect**.
5. Click **Initialize REG** once. This loads `ontology/reg-ontology.ttl` and the current model into the repository.

From then on, every edit in any tool is written to GraphDB as it happens. Only the triples that change are sent, so content you add to the REG from other tools is never overwritten. **Reset sample model** is disabled while connected.

## Architecture documents

The *Requirements Engineering Architecture* is kept in the folder above this one (KE Requirements), as `Requirements Engineering Architecture v<N>.pdf` with its `.docx`. `proxy.py` serves that folder at `/architecture/`, and **Requirements Engineering Architecture** in the Reference group lists every edition it finds there, newest first. To read them from somewhere else: `python3 proxy.py --architecture "/path/to/folder"`. The copies in `docs/` are used only when the workbench runs without `proxy.py`.

## Named graphs

| Graph | Holds |
|---|---|
| `<base>reg/lifecycle` | Portfolios, initiatives, projects, features. Personas, jobs, job steps and outcomes pinned from Personas & Jobs. Domains, vocabularies, policies and SSOT designations pinned from the SKL. |
| `<base>reg/requirements` | Stakeholder needs, requirements, UCA constraints, acceptance criteria |
| `<base>reg/specification` | Design parameters, process variables, design elements (agents, services), interfaces |
| `<base>reg/governance` | SKL update requests, finding dispositions, gates, decisions, baseline records |
| `<base>reg/verification` | Build cycles, verification results, runtime findings |
| `<base>reg/changes` | Change records (append-only) |
| `<base>reg/skl-snapshot/<version>` | Pinned SKL concepts (read-only) |
| `<base>reg/ssot-snapshot/<version>` | Pinned SSOT items and their compiled SHACL bundle (read-only; REA v1.1, not yet written by the tools) |
| `<base>reg/requirements/<semver>`, `<base>reg/specification/<semver>` | Baseline version graphs (permanent) |

Graph naming follows *Semantic Architecture v7.2* §6.4. The ontology includes the REA v1.1 terms (SSOT snapshot, SSOT change requests, content digest, sunset date); the tools still implement REA v1.0.

## Offline

When no GraphDB is reachable (for example, when the workbench is opened as a Claude artifact), it works on a copy kept in the browser and says so in REG Explorer. **Download TriG** exports that copy so you can load it into GraphDB by hand.
