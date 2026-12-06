# C&DI build (SUDA holon edition)

Built from Semantic Architecture v7.1 (the master). Tables marked as copied come from section 16 of the master.

- `build_cdi.py` → `CDI_Solution_Architecture_v2.0.md`, then the Semantic Governance layout:
  `SG_CONF=sg_conf_cdi.py python3 ../../build/sg_format.py CDI_Solution_Architecture_v2.0.md out.docx`
- `figs_cdi.py` draws Figures 1, 3 and 5 (c1 to c3); Figures 2, 4 and 6 are the master's fig08, fig11, fig27.
- `suda_reference.py` is Addendum B; `python3 suda_reference.py` checks five scenarios.
- `rebuild_sb.py <old storyboard dir> <new dir>` rebuilds the storyboard on the SUDA holon (adds holon.html).
- `build_roadmap.py <old roadmap> <new roadmap>` rebuilds the Conversational AI Roadmap (SUDA lifecycle, six verdicts, F1 to F4).
