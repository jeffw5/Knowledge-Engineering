# Semantic Architecture v7.2 (12 December 2026)

Minor release on v7.1. The document hosts the Semantic Architecture Ecosystem (SAE 1.1), the meta-architecture over five architectures: Semantic, Requirements Engineering, Governance (SSOT), Target Operating Model and Engineering Realization.

- Section 18 (new): boundary with the SAE document; the meta-model (core ontology); the governance graph in its own repository, sae-governance, with the graph classes of 6.4; the authority map and pillar schemes as core taxonomies; policy lineage at clause level, crosswalks and measure identity; SKL states mapped to the SAE meta-lifecycle; the impact walk; the meta-checks; self-governance. Figure 28.
- Meaning and logic (D51, SAE E1): the SKL owns what a policy or measure means; the SSOT owns the items that decide or compute it. Applied in 10.5 and the opening of 17.
- 9.4: the simulation impact view is the basis of the impact walk (18.7).
- Scope (3), keep in step (14.3) and sources (15) name the SAE; decisions D50 to D54; two risks; one open question; four glossary terms.
- No invariant, asset type, naming rule or service contract changes.
- Companions rebuilt from 7.2: the Explorer (release notes, document versions, a new overview card, history and decisions read from the master) and the Walkthrough (stamps, history and decisions read from the master). A full Explorer page for section 18 is still to come.

## Rebuild
1. python3 build/build72.py (reads v71.md, writes v72.md; needs media/fig28.png, the SAE Figure 1 for version 1.1)
2. SG_DATE="December 12, 2026" python3 build/sg_format.py v72.md Semantic_Architecture_v7.2.docx 7.2 (Word; sg_format.py now takes SG_DATE and has Part VI for section 18), then python3 build/topdf.py Semantic_Architecture_v7.2.docx Semantic_Architecture_v7.2.pdf
3. python3 build/build72_pages.py "<7.1 Explorer>.html" "<7.1 Walkthrough>.html" <out dir> (pages)
Paths inside the scripts point at the working folder (SA_WORK, default /home/claude/hsga/work/); the 7.1 figure images are the media of Semantic_Architecture_v7.1.docx in document order.
