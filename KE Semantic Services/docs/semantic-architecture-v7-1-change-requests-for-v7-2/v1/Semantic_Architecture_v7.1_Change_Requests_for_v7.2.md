# Semantic Architecture v7.1 — Change Requests for v7.2

**Status:** draft, for the council · **Owner:** Jeffrey Wallk · **Date:** 10 December 2026

These change requests follow v7.1 §14.2: each names the section it touches, its change class (§14.1), what v7.1 says today, the change proposed, the requirements that need it, and any decision for the register in §13.3. None is applied yet; v7.2 is the next step.

| CR | Section | Class | Change | Requirements | Decision |
|---|---|---|---|---|---|
| CR-01 | §13.2, §16.24 | Minor (settles D21, D22) | Move the HR 360 MVP1 calendar to a 1 February 2027 start | REQ-PLM-02 | D21, D22 → Decided |
| CR-02 | §13 (new 13.6); §6.4 | Minor | Delivery portfolio held in the SKL | REQ-PLM-04, REQ-PLM-05, REQ-REG-02, REQ-SYNC-01 | D59 (new, Proposed): one writer per graph |
| CR-03 | §6.3, §6.4, §8.1 | Revision, or Minor if the standard changes | Reconcile the naming standard with what is deployed | REQ-PLM-04 | D61 (new, Open): naming form and repository topology in use |
| CR-04 | §16.12, §16.13, §11.3 | Minor | Name the reference engine as the holon-runtime foundation | REQ-REG-04, REQ-REG-05 | — |
| CR-05 | §9.4; §17.6 | Minor | Add portfolio sync and impact to the operations extensions | REQ-SYNC-02, REQ-SSOT-03 | — |
| CR-06 | §10.1, §10.2 | Minor | Binding time of SSOT items | REQ-SSOT-01, REQ-SSOT-02 | — |
| CR-07 | §11.3, §9.1, Addendum A.1 | Minor | One component list, with a governed crosswalk | REQ-REG-06, REQ-SSOT-04 | — |
| CR-08 | §14.2, §14.3 | Minor | Requirements lineage and keeping the tools in step | REQ-LIN-01, REQ-LIN-02, REQ-LIN-03, REQ-LIN-04 | D60 (new, Proposed): requirements lineage for registry changes |
| CR-09 | §13.2 | Revision | Record the programme start used for week numbering | REQ-PLM-02 | — |
| CR-10 | §5, §5.2 | Minor | Holons and enterprise service domains | REQ-SSOT-05 | — |

## CR-01 Move the HR 360 MVP1 calendar to a 1 February 2027 start

**Section.** §13.2, §16.24 · **Class.** Minor (settles D21, D22)

**v7.1 today.** MVP1 runs 2 Nov 2026 to 22 Jan 2027 with M1 13 Nov, M2 11 Dec, M3 1 Jan, M4 22 Jan; D21 and D22 open.

**Proposed for v7.2.** MVP1 starts 1 Feb 2027 and is the baseline for the larger roadmap; M1 12 Feb, M2 12 Mar, M3 2 Apr, M4 23 Apr 2027; G0 to G3 unchanged; F1 to F4 and decision holons follow M4. Record D21 and D22 as decided.

**Needed by.** REQ-PLM-02 · **Decision.** D21, D22 → Decided

## CR-02 Delivery portfolio held in the SKL

**Section.** §13 (new 13.6); §6.4 · **Class.** Minor

**v7.1 today.** §13 lists phases, gates, decisions and risks as text; no graph holds the delivery plan or its links to components.

**Proposed for v7.2.** Add 13.6: the roadmap, the Agent Registry, the SSOT couplings and the impact flags are graphs in the SKL; the delivery roadmap ontology (rm:) names deliverables, packages, tracks, gates, components, SSOT items and impact; one system writes each graph (D59).

**Needed by.** REQ-PLM-04, REQ-PLM-05, REQ-REG-02, REQ-SYNC-01 · **Decision.** D59 (new, Proposed): one writer per graph

## CR-03 Reconcile the naming standard with what is deployed

**Section.** §6.3, §6.4, §8.1 · **Class.** Revision, or Minor if the standard changes

**v7.1 today.** Asset URIs end in <type>-<tier>-<name>; repositories are skl-core-domain, skl-lexicons, skl-extensions, skl-tenant-….

**Proposed for v7.2.** The deployed SKL uses https://www.insperity.com/ontology/<name>/ and /resource/<name>/ and one repository, value-kb. Either record these as the standard's form for the current stage, or plan the move; decide in D61.

**Needed by.** REQ-PLM-04 · **Decision.** D61 (new, Open): naming form and repository topology in use

## CR-04 Name the reference engine as the holon-runtime foundation

**Section.** §16.12, §16.13, §11.3 · **Class.** Minor

**v7.1 today.** 16.12 describes the reference engine as one loop with handlers; it is not named as a component, and its boundary with the orchestration agent and routing is implicit.

**Proposed for v7.2.** Name it holon-runtime, a platform foundation; list the components that do each phase's work; state the boundary: the runtime owns order, budgets and verdicts; outbound-orchestration-agent decides inside Decide; route-query returns the plan.

**Needed by.** REQ-REG-04, REQ-REG-05

## CR-05 Add portfolio sync and impact to the operations extensions

**Section.** §9.4; §17.6 · **Class.** Minor

**v7.1 today.** 9.4 lists review screens, provisioning, dashboards, triage and simulation; nothing carries a slip or an SSOT change across portfolios.

**Proposed for v7.2.** Add 'Portfolio sync and impact': flags slips, SSOT changes and unreleased design-time inputs on registry components, SSOT items, roadmap packages and tracks, and enterprise services; flags only, recorded in the change log; candidates for skl.* events in 17.6.

**Needed by.** REQ-SYNC-02, REQ-SSOT-03

## CR-06 Binding time of SSOT items

**Section.** §10.1, §10.2 · **Class.** Minor

**v7.1 today.** 10.1 places constraints, rules and computation by layer; binding time is not a governed attribute and the Rules Map's lifecycle values are mixed.

**Proposed for v7.2.** Make binding time (design-time, run-time, both) a governed attribute of every SSOT item, derived from a normalised lifecycle; design-time items must be released before the build that uses them; run-time items are enforceable only once their component is live.

**Needed by.** REQ-SSOT-01, REQ-SSOT-02

## CR-07 One component list, with a governed crosswalk

**Section.** §11.3, §9.1, Addendum A.1 · **Class.** Minor

**v7.1 today.** 11.3 names eight agents; the Agent Registry holds 93 components; the SSOT Rules Map names 63 consumers of its own.

**Proposed for v7.2.** The Agent Registry is canonical; the Rules Map's consumers are matched to it through an approved crosswalk; 11.3 and A.1 list the registry's components or point to it; add the components the roadmap builds and the registry lacks (REQ-REG-06).

**Needed by.** REQ-REG-06, REQ-SSOT-04

## CR-08 Requirements lineage and keeping the tools in step

**Section.** §14.2, §14.3 · **Class.** Minor

**v7.1 today.** 14.2 covers amending this document; 14.3 keeps the Walkthrough, Explorer and companion standards in step. Neither covers the registry, the SSOT pre-load or the KE Virtual Team Workbench.

**Proposed for v7.2.** Every change to the registry, the SSOT pre-load or the roadmap traces to an approved requirement in Design Intake that names its section of this document; a gap raises a change request; the KE Virtual Team Workbench and its design document are released and kept in step like the KE Workbench (D60).

**Needed by.** REQ-LIN-01, REQ-LIN-02, REQ-LIN-03, REQ-LIN-04 · **Decision.** D60 (new, Proposed): requirements lineage for registry changes

## CR-09 Record the programme start used for week numbering

**Section.** §13.2 · **Class.** Revision

**v7.1 today.** 13.2 assumes a 9 November 2026 start for the pilot.

**Proposed for v7.2.** State the start used by the roadmap (programme week 1 = 23 Nov 2026) and that it is unconfirmed until the council confirms it.

**Needed by.** REQ-PLM-02

## CR-10 Holons and enterprise service domains

**Section.** §5, §5.2 · **Class.** Minor

**v7.1 today.** Holons and governance domains are defined; enterprise services in GraphDB carry no link to holons, rules or components.

**Proposed for v7.2.** Define how an SSOT holon maps to enterprise service domains, and who approves the link, so run-time impact can reach enterprise services.

**Needed by.** REQ-SSOT-05

