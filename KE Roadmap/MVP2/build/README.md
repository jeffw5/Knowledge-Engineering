# MVP2 Solution Architecture build

Built on 17 Dec 2026 from `DRAFT Proposal_ SKL as Single Source of Truth, Publishing into Visier.pdf`, in the layout of the C&DI Solution Architecture v3.0.

- Figures: `media/v1.png` to `v5.png` are the proposal's own diagrams, extracted with `pdfimages -png`.
- Word: copy `"../../../Semantic Architecture/build/sg_format.py"`, point `W` at this folder (it needs `media/` and `ref/ref_sg.docx` = `"../../../Semantic Architecture/build/reference-semantic-governance.docx"`), then `SG_CONF=sg_conf_mvp2.py python3 sg_format.py ../MVP2_Solution_Architecture_v1.0.md out.docx`.
- PDF: `libreoffice-python "../../../Semantic Architecture/build/topdf.py" out.docx out.pdf`.
- Note: the shared `sg_format.py` title-cases part labels in footers ("Part Ii", "Part Iv"); this build used a copy that keeps roman numerals upper case.
