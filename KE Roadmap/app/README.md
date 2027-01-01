# KE Roadmap app

The Semantic Architecture Roadmap, rebuilt on GraphDB: one graph per program, a queue that decides when each
program can start, an inbound intake that turns a Solution Architecture into a queued program, and a generic Project
Tracker for every program's deliverables.

It is separate from the Semantic Services workbench (`KE Semantic Services`, which builds components). The two meet
only in GraphDB: this app reads the agent registry graph and the SKL, and writes its own program graphs.

## Start

Double-click `start.command` in the Knowledge-Engineering folder: it starts the roadmap with all the other workbenches (`start-roadmap.command` hands over to it). To run the roadmap on its own:

```bash
cd "KE Roadmap/app"
python3 roadmap_server.py          # http://127.0.0.1:3002/  (standard library only; Python 3.9+)
```

On first start it seeds MVP1 and the SKL services baseline from the same sources as step 0
(`KE Roadmap/build/build_program_graphs.py`), loads the delivery-roadmap vocabulary additions and shapes into
GraphDB, and publishes each program graph. GraphDB settings are in the Settings tab (`settings.json`, default
`http://localhost:7200`, repository `value-kb`).

## Pages

| Page | What it does |
|---|---|
| **Roadmap** (`web/roadmap.html`) | Every program on one timeline, with rollups you expand: program → track or package → deliverables. Each row shows its status mix, % complete, done count, slips and overdue items; Expand to sets every program to one level at once. Also gate forecasts, critical path, planned pauses and the cross-program links (green with slack, red when late). A stress slider lengthens every planned task. Conflicts and a portfolio gate list underneath. |
| **Queue** (Roadmap tab) | Requested start, priority, status and the gates each program must wait for. The harmonized start is the later of the requested start and the Monday after the last prerequisite gate's forecast. Confirming the start makes a program active. |
| **Links & conflicts** (Roadmap tab) | Cross-program links (satisfies, partly satisfies, same work, same gate, external), their slack, and approve, reject or add links. |
| **Programs** (Roadmap tab) | **Reload from source** rebuilds a program from where it came from: MVP1 from `MVP1/data.json` and the offline tracker, the SKL services baseline from its PLM dashboard, any other program from the Solution Architecture PDF it was created from. Queue settings, status and progress, component decisions and register status are kept by ID unless *keep progress* is unticked; entries whose ID the source no longer has are listed. **Remove** takes a program off the roadmap: it drops its graph in GraphDB (or as soon as GraphDB is back), removes the links that touch it from the cross-program graph, and deletes its exported `graphs/<id>.ttl` and `program.json`; the project folder and its documents stay. Every removed, reloaded or replaced version is kept in `state/removed/` and can be **restored**. |
| **Project intake** (`web/intake.html`) | Load a `Solution Architecture (Project Name).pdf`. Only PDFs are listed and accepted; when a Markdown copy sits beside the PDF, its text is used. It proposes components reused from the agent registry, SKL services and SKL assets the document names, and new components. Approving creates the project folder in `KE Roadmap`, the program graph, a first plan and the queue entry. When the ID is already loaded, tick **Replace** to load the new PDF in its place (the old version is kept and restorable; links that still fit are kept). |
| **Project Tracker** (`web/tracker.html?program=…`) | The MVP1 tracker made generic: status, forecasts, slip reasons from the register, the change log, gates, burn-up and slippage, for any program. Its **Components** tab lists what the program reuses (agent registry, SKL) and requests (new), at which gate and which deliverables build them. **Sync from registry** links registry components by the program's deliverable IDs and by the gate date a registry phase names (it also runs at every start); **Propose from a PDF** reads any PDF in KE Roadmap and proposes the components it names. For planned programs it also edits working weeks and dependencies. |

## A plan carried in the Solution Architecture

When a Solution Architecture carries its own delivery plan, intake builds the program from it instead of the G0 to G3
template, and **Reload from source** rebuilds it from the same tables. The tables are Markdown pipe tables in the
document's `.md` copy (the build writes it beside the PDF), recognised by their header row:

| Table | Header row |
|---|---|
| Program record (under a heading containing "Program record") | Field, Value: Program ID, Name, Short name, Folder, Definition, Requested start (YYYY-MM-DD or none), Queue priority, Planned pauses (YYYY-MM-DD to YYYY-MM-DD), Starts after (gate refs such as `skl-services-baseline:gate:G0`) |
| Tracks | Track ID, Track, Owner |
| Phases | Phase ID, Phase, Outcome |
| Gates | Gate ID, Gate, Passes when, Target date |
| Delivery plan | ID, Deliverable, Phase, Track, Gate, Weeks, Requires, Owner, Components |
| Links to other programs | Kind, This program (`gate:G1`, `deliverable:IN-1.2`, `programme`), Other program (`<program-id>:<kind>:<id>`), Note |

Weeks are working weeks; Requires lists deliverable IDs of the same plan; Components are registry IDs (anything the
registry does not hold becomes a component request). Links come in as *proposed*; a link to a program that is not
loaded is left out until it is, and Reload adds it then. The four Semantic Services programs (Inbound, Processing,
Outbound, SKL Downstream Integration) are built this way; their sources are in `KE Roadmap/build/semantic-services/`.

## Rules

- **GraphDB is the record.** Every change rewrites that program's own graph (`…/resource/delivery-roadmap/<id>/`) and
  nothing else. Cross-program links live only in `…/resource/delivery-roadmap/cross-program/`. Export refuses to write
  a program graph that points at another program.
- **The browser never touches GraphDB.** Pages call this app's API on 127.0.0.1; writes need the `X-KE-RM` header and
  the same origin.
- **Flag, never apply.** The roadmap shows held starts, late links and gate slips; it never changes a program's dates.
- **Queued programs follow their plan; active programs belong to their people.** While a program is intake, queued
  or scheduled, its baseline and forecast weeks are recomputed from working weeks and dependencies. Once its start
  is confirmed, forecasts are set in the tracker.
- **New components are requests.** Intake records them as `rm:component-request` in the program graph. The Semantic
  Services workbench builds them; this app never writes the registry.
- **A local cache keeps working when GraphDB is down** (`state/`, not committed). Changes made then are published
  with Settings → Publish pending.

## GitHub

Settings → **Export to GitHub folder** writes every program graph to `KE Roadmap/graphs/<id>.ttl`, the
cross-program graph, `graphs.json`, and each program's `program.json` into its folder. Commit those as usual.

## Files

```
roadmap_server.py        entry point
start-roadmap.command    hands over to start.command in the Knowledge-Engineering folder
ke_roadmap/model.py      program documents ↔ Turtle and N-Triples (delivery-roadmap vocabulary)
ke_roadmap/schedule.py   critical-path plan with pauses, queue rule, harmonized dates, conflicts
ke_roadmap/store.py      GraphDB record, local cache, vocabulary install, export
ke_roadmap/intake.py     document reading and component proposals, program creation
ke_roadmap/seed.py       first-run programs from the step 0 sources
ke_roadmap/server.py     HTTP API and static pages
web/                     roadmap, intake and tracker pages
tests/                   pytest suite against a mock GraphDB (pip3 install pytest rdflib)
```

The vocabulary additions are in `KE Roadmap/graphs/delivery-roadmap-*-additions.ttl` and the shapes in
`shapes-delivery-roadmap.ttl`. They add no `owl:versionInfo`, because `graphsync.py` in the workbench owns that line.

## Not yet connected

- `graphsync.py` in the workbench still reads only the old `semantic-architecture-roadmap` graph for slips and impact.
  Pointing it at the program graphs is a workbench change.
- The old `Semantic Architecture Roadmap.html` and its graph are untouched. Its other tracks (inbound roadmap phases,
  processing and outbound work packages, the C&DI build track, SKL increments, downstream increments and the IT
  adoption gates) are not yet programs here.
