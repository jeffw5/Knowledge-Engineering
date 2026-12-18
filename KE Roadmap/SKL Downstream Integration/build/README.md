# SKL Downstream Integration: Solution Architecture build

Built on 17 Dec 2026 from the documents in `Semantic Services/`, in the layout of the C&DI Solution Architecture v3.0.
The Markdown copy beside the PDF is what KE Roadmap's project intake and Reload from source read: section 8 holds the
program plan tables (see `KE Roadmap/app/README.md`, "A plan carried in the Solution Architecture").

To change the plan, edit `KE Roadmap/build/semantic-services/gen.py` (plan data) or `md/downstream.src.md` (text), then:

1. `python3 gen.py "../../../KE Semantic Services/registry/catalog.json" md` writes `md/downstream.md`.
2. Figures: `python3 figs_ss.py "../../../Semantic Architecture/build/figures" media`, then `rsvg-convert -z 2.4 -b white media/ds.svg -o media/ds.png`.
3. Word: in a folder holding `media/` and `ref/ref_sg.docx` (= `Semantic Architecture/build/reference-semantic-governance.docx`), run `SG_CONF=sg_conf_downstream.py python3 sg_format_local.py downstream.md out.docx` with `W` pointed at that folder.
4. PDF: `libreoffice-python "Semantic Architecture/build/topdf.py" out.docx out.pdf`.
5. Copy the PDF, `.docx` and `.md` here as `Solution Architecture (SKL Downstream Integration).*`, then Reload from source in KE Roadmap › Programs.
