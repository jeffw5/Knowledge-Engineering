# MVP1 Solution Architecture build

Built on 17 Dec 2026 from `NSP-01 Core Ontology MVP1 Deliverables.pdf`, `HSGA_MVP1_Briefing.pptx` and `data.json`, in the layout of the C&DI Solution Architecture v3.0.

- Master: `../MVP1_Solution_Architecture_v1.0.md`. Addendum A is generated from `../data.json` (all 48 deliverables).
- Figures: `python3 figs_mvp1.py "../../../Semantic Architecture/build/figures" media`, then `rsvg-convert -z 2.4 -b white media/cN.svg -o media/cN.png`.
- Word: copy `"../../../Semantic Architecture/build/sg_format.py"`, point `W` at this folder (it needs `media/` and `ref/ref_sg.docx` = `"../../../Semantic Architecture/build/reference-semantic-governance.docx"`), then `SG_CONF=sg_conf_mvp1.py python3 sg_format.py ../MVP1_Solution_Architecture_v1.0.md out.docx`.
- PDF: `libreoffice-python "../../../Semantic Architecture/build/topdf.py" out.docx out.pdf`.
- Note: the shared `sg_format.py` title-cases part labels in footers ("Part Ii", "Part Iv"); this build used a copy that keeps roman numerals upper case.
