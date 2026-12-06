# Semantic Architecture v7.1 (6 December 2026)

Minor release on v7.0. The document is renamed Semantic Architecture (titled HSGA up to 7.0) and becomes the master for the companion pages.

- Master first (section 14.3, D48 proposed): the Walkthrough, the Explorer and the KE Workbench page are built from this document by the scripts in build/ and are never edited by hand.
- Addendum G: system views from the Explorer, redrawn for 7.x (Figures 19 to 26): data flows, four sequences, interface map and catalog, Cortex as the execution layer, dbt, and a page map.
- Section 16.25: phased adoption roadmap proposed to IT. Governed metrics first, both paths measured side by side, a gate per question type (F1 to F4) where IT decides; exploratory analysis stays on Cortex Agents. Figure 27, D49, SU-14. The version stays 7.1.
- Corrects four statements left over from 6.2 in section 17 (Compass, the 17.2 Cortex row, release stage 6 through the fabric, role-header mitigation in 17.9).
- Companions rebuilt from 7.1: Walkthrough (guided overview) and Explorer (engineering reference, 35 pages).
- Word and PDF of v7.1 and of HSGA v7.0 use the Semantic Governance v2.4 layout (sg_format.py <md> <docx> 7.0 for the 7.0 edition): DRAFT cover with parts, contents, eyebrowed sections on new pages, per-section footers, light tables.
- KE Workbench 1.2.0: Reference group holds the master page, the Explorer, Semantic Governance v1.8 and the v7.1 PDF.

## Rebuild
1. python3 build/figures/figs.py; python3 build/figures/figs_g.py (figures)
2. python3 build/build71.py, then python3 build/build71_roadmap.py (master markdown, with section 16.25), then python3 build/sg_format.py Semantic_Architecture_v7.1.md Semantic_Architecture_v7.1.docx (Word, in the Semantic Governance layout, using build/reference-semantic-governance.docx), then build/topdf.py (PDF)
3. python3 build/build_html.py, build/build_walkthrough.py, build/build_explorer.py (pages)
Paths inside the scripts point at the working folders used to build this release; adjust them to the repository layout.
