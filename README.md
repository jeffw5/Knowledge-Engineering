# Knowledge-Engineering

The architectures of the Semantic Architecture Ecosystem (SAE), their documents, dashboards and workbenches. The repository is laid out exactly like the website, **ke.enablingvalue.com**, and every page links to the others by **relative paths**, so the same links work in your local copy and online.

| Start here | |
|---|---|
| `Semantic Ecosystem/SAE Dashboard.html` | The SAE Dashboard: status, every member architecture, rules, versions, documents and release notes |
| `Semantic Governance/KE Governance.html` | KE Governance: the Governance Architecture (Policy & SSOT) and its tools |
| `KE Workbench/` | The KE Workbench: models and standards, agents and operations, Customer 360, products and services |
| `KE Requirements/RE Workbench/` | The RE Workbench: the Requirements Engineering Graph and its tools |
| `KE Semantic Services/` | The Virtual Team workbench (Semantic Services Architecture, SSA; formerly KE Realization and the Engineering Realization Architecture) |

## Running locally

**Pages that only show content** (the SAE Dashboard, the architecture pages, documents) open straight from disk: double-click them in Finder. They work the same on the website.

**Tools that read or write GraphDB, ingestion and the RE Workbench's PDF viewer** need the repository server:

- **Mac:** double-click `start.command` in this folder for a clean (re)start of everything, in the background: it stops any old server on ports 3000, 3001, 3002 and 8765, checks GraphDB (starting GraphDB Desktop if it is down; GraphDB itself is never stopped), makes sure the RE Workbench data is loaded, starts `serve.py`, the KE Semantic Services workbench (port 3001) and the KE Roadmap (port 3002), waits until all three answer and opens the SAE Dashboard and the RE Workbench. It is the only start command: `start-workbench.command` and `start-roadmap.command` hand over to it. No terminal windows stay open; logs are in `~/Library/Logs/Knowledge-Engineering/`. `stop.command` stops them.
- **Terminal:** `cd ~/Documents/GitHub/Knowledge-Engineering && python3 serve.py`, then open http://localhost:3000/.

`serve.py` serves this whole folder at http://localhost:3000/ with the website's layout, and adds:

| Path | What |
|---|---|
| `/graphdb/*` | forwarded to GraphDB (no CORS problems) |
| `/api/ingest/*` | the KE Workbench ingestion endpoints (`KE Workbench/ingest/ingest_api.py`) |
| `/architecture/*` | the Requirements Engineering Architecture editions in `KE Requirements` |

Settings, all optional, as environment variables:

| Variable | Default | |
|---|---|---|
| `KE_ROOT` | this folder | serve another copy of the repository, for example one on the Desktop |
| `GRAPHDB_URL` | `http://127.0.0.1:7200` | another GraphDB |
| `PORT` | `3000` | another port |
| `HOST` | `localhost` | `0.0.0.0` shares it on your network |

Example: `KE_ROOT=~/Desktop/Knowledge-Engineering python3 serve.py`.

On the website, the GraphDB tools show *GraphDB offline*; everything else works.

**KE Semantic Services** (formerly KE Realization) runs on its own app server (`KE Semantic Services/proxy.py`, port 3001, in its `.venv`); `start.command` starts it with the repository server. **KE Roadmap** also has its own app server (`KE Roadmap/app/roadmap_server.py`, port 3002), started the same way. The older per-folder servers, `KE Workbench/proxy.py` and `KE Requirements/RE Workbench/proxy.py`, still work on their own and will be retired once the repository server has been checked.

## Links

Link to other files by their path relative to the page, inside this repository (for example `../KE Requirements/RE Workbench/index.html`), never by a `localhost` address or a GitHub address. Generated pages follow the same rule: the SAE Dashboard build (`Semantic Ecosystem/build/build_dashboard.py`) writes every link relative to the page it builds.
