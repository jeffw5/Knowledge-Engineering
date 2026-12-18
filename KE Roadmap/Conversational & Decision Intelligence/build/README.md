# C&DI build (SUDA holon edition)

Built from Semantic Architecture v7.1 (the master). Tables marked as copied come from section 16 of the master.

- `build_cdi.py` → `CDI_Solution_Architecture_v2.0.md`, then the Semantic Governance layout:
  `SG_CONF=sg_conf_cdi.py python3 "../../../Semantic Architecture/build/sg_format.py" CDI_Solution_Architecture_v2.0.md out.docx`
- `figs_cdi.py` draws Figures 1, 3 and 5 (c1 to c3); Figures 2, 4 and 6 are the master's fig08, fig11, fig27.
- `suda_reference.py` is Addendum B; `python3 suda_reference.py` checks five scenarios.
- `rebuild_sb.py <old storyboard dir> <new dir>` rebuilds the storyboard on the SUDA holon (adds holon.html).
- `build_roadmap.py <old roadmap> <new roadmap>` rebuilds the Conversational AI Roadmap (SUDA lifecycle, six verdicts, F1 to F4).

## Version 3.0 (SUDA across the semantic services)

- `build_cdi3.py ../CDI_Solution_Architecture_v2.0.md v3_sections.md v3_tail.md v3_addD.md ../CDI_Solution_Architecture_v3.0.md`
  builds v3.0 from v2.0 plus sections 12 to 18 and Addendum D.
- `figs_cdi3.py media` draws Figures 7 and 8 (c4, c5) as SVG; convert with `convert -density 220 -background white cN.svg cN.png`.
- Word: copy `"../../../Semantic Architecture/build/sg_format.py"`, point `W` at a work folder holding `media/` and `ref/ref_sg.docx`
  (= `"../../../Semantic Architecture/build/reference-semantic-governance.docx"`), then `SG_CONF=sg_conf_cdi3.py python3 sg_format.py <md> <docx>`.
- PDF: `libreoffice-python "../../../Semantic Architecture/build/topdf.py" <docx> <pdf>`.

## Location

Moved on 17 Dec 2026 from `Semantic Architecture/Conversational & Decision Intelligence/` to `KE Roadmap/Conversational & Decision Intelligence/`, so each program's documents sit together under the KE Roadmap. The shared Semantic Governance layout tools stay in `Semantic Architecture/build/`.
