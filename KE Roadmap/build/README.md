# KE Roadmap build: one graph per program

Step 0 of the roadmap harmonization (Business Architecture 2.0, decision B3). Each program in the HSGA build-out
gets its own named graph in GraphDB (`value-kb`); everything that crosses programs lives in one mapping graph.

| Graph | IRI | Built from |
|---|---|---|
| MVP1: HR360 on the SKL | `https://www.insperity.com/resource/delivery-roadmap/mvp1/` | `MVP1/data.json` (start date from `MVP1_Tracker_offline.html`) |
| SKL semantic services baseline | `https://www.insperity.com/resource/delivery-roadmap/skl-services-baseline/` | `MVP2/PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html` |
| Cross-program mapping | `https://www.insperity.com/resource/delivery-roadmap/cross-program/` | Links proposed in `build_program_graphs.py` (`DEP_LINKS`, `SAME_WORK`, `SAME_GATES`, `BA_ALIGN`) and the agent registry |
| Ontology additions 0.2.0 | `https://www.insperity.com/ontology/delivery-roadmap/` (appended) | `build_program_graphs.py` |
| Shapes | `https://www.insperity.com/shapes/delivery-roadmap/` | `build_program_graphs.py` |

## Rules

- A program graph holds only its own IRIs, plus the shared vocabulary (`rm:`, `core:`, SKOS, Dublin Core, PROV).
  The build fails if a program graph references another program's IRIs.
- Cross-program links are reified (`rm:cross-program-link`) with a kind, the week the needing program needs it,
  and a mapping status. Every link starts as `rm:mapping-proposed`; approve by changing the status.
- Weeks are the source of truth. Dates (`rm:*Date`) are derived from each program's start and are informational.
- The Semantic Architecture Roadmap graph and the agent registry graph are referenced, never written.
  `graphsync.py` still reads the roadmap graph; extending it to read every program graph is a later step.

## Run

```
python3 "KE Roadmap/build/build_program_graphs.py" --check     # writes graphs/ and the step 0 report
"KE Roadmap/build/graphdb-load-program-graphs.command"         # rebuilds, then loads into GraphDB
```

`node` is used to read the two HTML pages; without it the snapshots in `graphs/src/` are used.
`--check` runs SHACL when `rdflib` and `pyshacl` are installed.

## Next steps

1. MVP1 program pack generated from the MVP1 graph.
2. MVP2 graph and pack, once MVP2's scope is settled.
3. C&DI graph and pack: reuse and gap analysis against the agent registry.
4. Roll-up to the portfolio of portfolios (`ba:` instances) and the KE Roadmap Dashboard.
