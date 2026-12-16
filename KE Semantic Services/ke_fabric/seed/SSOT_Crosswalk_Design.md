# SSOT Crosswalk — Design

*KE Virtual Team Workbench 2.1.0 · KE Architecture · 4 December 2026*

This document covers the change in release 2.1.0. It builds on *Design Intake and SSOT Pre-load — Design* (2.0.0), whose pre-load and Rules Map loader it extends.

## 1. Purpose

The SSOT Rules Map records the rules the services enforce. The PEO Standards & Compliance Map records the law itself: statutes, regulations and ordinances at every level of government, the requirements they create, their thresholds, how they yield to each other, and who carries each one. The two overlapped: about thirty SSOT rules restated statutes the PEO graph already models, and the KE knowledge-engineering ISO standards appeared in both the Rules Map's Standards list and the governance scheme.

The crosswalk joins them without copying. Each law and each standard is held once, in the source that models it best. Each SSOT rule, constraint and calc records which of them it implements, conforms to or references.

## 2. Principles

- **Link, don't copy.** What the law says stays in the PEO knowledge graph; what a service does with it stays in the SSOT. A crosswalk link connects the two.
- **One record per authority.** An authority the Rules Map already lists keeps its existing row. A law that sits inside a bundled row (for example "Federal and state wage, tax and leave laws (FLSA, SUTA, PFML, PSL)") gets its own row, marked as a detail of the bundle.
- **The Rules Map's data is never edited.** Existing standard-to-rule links are kept as they are and shown as *existing*. New rows and new links arrive through the pre-load.
- **A person approves every new link.** Proposals carry their basis; nothing is published until it is approved.
- **Unverified stays visible.** Every authority shows its verification date and source, or "Not yet verified", following the PEO graph's convention.

## 3. Authorities

| Source | What it contributes | Count (first build) |
|---|---|---|
| PEO Standards & Compliance Map, `peo-standards.ttl` | 47 statutes, regulations and ordinances. For each: level (federal, state, county, municipal, from the jurisdiction chain), jurisdiction, citation, enforcing agency, status, effective date, headcount threshold, topics, the requirements it creates, precedence (preempted by, displaced by, supplemented by, amends), verification | 47 |
| KE governance scheme, `ke-governance-scheme.ttl` (embedded in the same map) | ISO/IEC standards and W3C specifications, with status and the lifecycle stages they guide. Drafts and withdrawn editions are noted on the current edition. Standards the Rules Map already lists keep its row. | 11 new rows; 30 shown on existing rows |
| SSOT Rules Map, Standards list | The 64 existing rows and their links to rules | 64 |
| Added in the crosswalk | IEEE 7000-2021, 7001-2021, 7002-2022, 7003-2024, 7005-2021 and 3119-2025, and the EEOC Uniform Guidelines (29 C.F.R. Part 1607), all verified on 4 Dec 2026. Laws the SSOT rules cite that neither source holds: FCRA, MHPAEA, SECURE 2.0, CAA 2021, PUMP Act, IRC § 125/105(h), OSHA recordkeeping (Part 1904), EEO-1, California Labor Code § 510, SB 553 and SB 1343, New York Labor Law § 201-g. These are marked not yet verified. GINA, HIPAA, CCPA/CPRA and the Colorado AI Act map to the rows the Rules Map already has. | 19 new rows |

Total: 175 authorities, of which 77 are new rows for the Rules Map. By level, the laws are 29 federal, 26 state, 2 county and 7 municipal; 111 authorities are standards and frameworks.

## 4. Links

A link is *SSOT item → authority*, with a relation:

| Relation | Meaning |
|---|---|
| implements | The item puts the authority's requirement into effect |
| conforms-to | The item follows the standard's model or process |
| references | The item relies on or must respect the authority without implementing it |
| restates | The item repeats the authority's content; a candidate to retire into a link |

Proposals come from three bases, recorded on each link:

1. **In the Rules Map.** The Standards list's existing rule references. These are status *existing*; change them in the SSOT Editor.
2. **Named in the rule.** The authority's name, short name, citation or designation appears in the item's name or source (proposed as *implements*), or in its logic, jurisdiction, notes or trigger (proposed as *references*).
   - Short upper-case names match case-sensitively.
   - Standards match on their designation numbers.
   - A rule already linked to a law in detail is not also proposed for the bundled row the law sits in.
3. **Curated.** About 125 links from a reading of each statute-based SSOT rule against the requirements the PEO graph records, and of the AI-governance and SSOT-catalog items against the standards. Examples:
   - PAY-026 implements the seven minimum-wage laws ("pay at least the applicable minimum wage; the highest rate governs").
   - TAL-003 implements NYC Local Law 144 and references the Uniform Guidelines and IEEE 7003.
   - AI-12 implements the Uniform Guidelines' four-fifths rule.

A link to an authority that is "same as" an existing Rules Map row is a link to that row.

**Decisions.**
- Approve, reject or reopen each link, and change its relation before approving.
- Approve all proposals for one authority, or all proposals from one basis.
- Rebuilding keeps every decision.
- An approved link whose basis disappears on rebuild is kept and marked "basis no longer found".

**First build** (4 Dec 2026, before the 3 December design documents were approved): 351 SSOT items in scope, 208 existing links, and 275 proposed (105 curated, 170 named in the rule). 144 items have at least one existing link.

Once the SSOT catalog items from those documents are approved and pre-loaded, rebuild. The curated links for them (for example AI-12, AI-01, DAT-06 and DEC-02) are then proposed too. In a test build with every intake item approved, 290 links were proposed.

## 5. In the Rules Map

The crosswalk travels with the SSOT pre-load (`tools/ssot-preload.js`). Loader version 2 adds two keys:

- **`std`**: new rows in the Rules Map's own Standards format: ID, name, family, kind, "what it requires", implementing rules.
  - Laws use the families Law · Federal, Law · State, Law · County and Law · Municipal. Standards use IEEE standards and ISO standards (KE governance scheme).
  - The "what it requires" text carries the description, citation or designation, agency, threshold, the requirements the law creates, precedence, the bundled row it details, lifecycle stages, verification and source.
- **`stdLinks`**: approved links to rows the Rules Map already has. These are added to those rows' rule lists when the page loads.

**What you see.** Each linked rule, constraint and calc shows its authorities on its **Implements** line, and the Standards tab lists every authority by family. Rows whose ID is already in the page are skipped, and the page file itself is changed only by the loader block. Publishing from Design Intake or from the Crosswalk page installs the new loader version automatically.

**Checked.** The merge was tested in a browser against a copy of the current Rules Map. For example, PAY-026 shows the Federal and state wage bundle, FLSA, and the Illinois, Cook County, Chicago, California, New York and Texas minimum-wage laws.

## 6. As a graph

`GET /api/crosswalk.ttl` (the "Download crosswalk as Turtle" button) states each link as `ssot:<item> xw:implements | xw:conformsTo | xw:references <authority>`. It uses the PEO graph's and the governance scheme's own IRIs, so the file loads beside those graphs. Authorities without a source IRI get `https://enablingvalue.com/ssot/authority/<key>`.

## 7. Interface

**Crosswalk page** (Registry group):
- **Band:** authorities, laws by level, standards, links in force, proposed, and the share of SSOT items linked.
- **01 Sources:** the PEO map and its version, the Rules Map used (the live KE Workbench page when its folder is set, otherwise a snapshot bundled with the Virtual Team), the added authorities, and Rebuild.
- **02 Review:** an authority browser (laws, standards, search) and the selected authority's facts and linked items; or the queue of proposed links, filtered by basis, with bulk approval.
- **03 Gaps:** SSOT items with no authority, by domain (many are internal design rules), and laws with no SSOT rule (held in the graph; a rule is needed only where a service acts on the law).
- **04 Publish:** publish to the Rules Map, and download the Turtle file.

**API:**

| Method and path | Use |
|---|---|
| `GET /api/crosswalk` | Summary, authorities, links, gaps |
| `GET /api/crosswalk/authority/<key>` | One authority with its links |
| `POST /api/crosswalk/build` | Build or rebuild from the library's PEO map and the Rules Map |
| `POST /api/crosswalk/links/<rule>\|<key>/approve`, `…/reject`, `…/reopen` | Decide one link; optional `relation` |
| `POST /api/crosswalk/approve-all` | `origin`, `key` or `rule` |
| `GET /api/crosswalk.ttl` | The crosswalk as Turtle |

## 8. Storage and version control

| Path | Holds |
|---|---|
| `crosswalk/crosswalk.json` | Authorities, links and their decisions, the SSOT items in scope, sources and build time |
| `ke_fabric/seed/crosswalk_seed.py` | Added authorities, bundle membership, aliases and curated proposals |
| `ke_fabric/seed/rules_map_snapshot.json.gz` | The Rules Map's rules, constraints, calcs and standards, for building without the KE Workbench folder |
| `registry/changelog.jsonl` | New kinds `crosswalk.build`, `crosswalk.approve`, `crosswalk.reject`, `crosswalk.reopen` (group *SSOT crosswalk*) |
| `releases/<v>/manifest.json` | From 2.1.0: `crosswalk`, with counts and a SHA-256 of what the crosswalk publishes |

The PEO Standards & Compliance Map and its guide are in the Document Library as Reference documents. A new version of the map becomes the crosswalk's source at the next rebuild.

## 9. Limits and open points

- **Unverified records.** 32 of the PEO graph's 47 laws, and the laws added from the SSOT rules' citations, are not yet verified. Verify them before relying on their citations.
- **Name matching.** It can produce false matches (an acronym used in another sense). Review proposals from "named in the rule" before approving them in bulk.
- **Scope of the PEO graph.** The graph covers federal law plus Illinois, Texas, California and New York, and Chicago, Cook County, New York City and Austin. SSOT rules for other states (for example Alaska and Nevada overtime, Colorado and Massachusetts pay transparency) link to the bundled rows until those laws are modeled.
- **GOV-009.** The precedence principle should be restated to point at the graph's precedence relations, as DEC-05 (CD-44) already does. That is a change to the rule itself, made in the SSOT Editor.
- **Applicability counts.** The PEO map guide reports 21 applicable standards for the Chicago bakery; work package P-2 expects 22 of 29 after the corrected applicability order. Confirm which before P-2 becomes an acceptance test.
- **SSOT Editor.** The editor does not read the pre-load, as in 2.0.0.
