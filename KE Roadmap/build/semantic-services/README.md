# Semantic Services solution architectures: sources and build

Four programs under the SKL Semantic Services Baseline, built on 17 Dec 2026 from `Semantic Services/`:
Inbound Semantic Services, Processing Semantic Services, Outbound Semantic Services and SKL Downstream Integration.

- `md/*.src.md`: the document text, with `{{PLAN}}` and `{{COMPONENTS}}` filled by `gen.py`.
- `gen.py`: the program plans (record, tracks, phases, gates, deliverables, links) and the component tables from the registry.
- `figs_ss.py`: the four figures (figlib from `Semantic Architecture/build/figures`).
- `mkconf.py`: cover, parts and footers per document (`python3 mkconf.py inbound > sg_conf_inbound.py`).
- `sg_format_local.py`: a copy of `Semantic Architecture/build/sg_format.py` with three changes: `W` from `SG_W`,
  roman numerals kept upper case in footers ("Part II", not "Part Ii"), and long hyphenated names allowed to wrap
  when sizing table columns.

Each program folder's `build/README.md` lists the steps.
