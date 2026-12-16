# SAE architecture change list

Dec 15, 2026 · @jeffrey

Built from SAE version 2.1. The semantic architecture ecosystem (SAE) needs changes in all six architectures: the Semantic Architecture gains the meta-architecture, the other four adopt its authority map, common header, dependency edges and meta-lifecycle, and the Business Architecture joins as the sixth member in SAE 2.0, with changes each other member makes for it. Each change is tagged **Kotar** (closes a Kotar gap) or **Meta** (supports the meta-architecture).

## Sequence

Settle ownership first, because the REG ownership table and the SSOT Catalog disagree today, and every later change references the authority map.

**Wave 1 issued 12 December 2026:** Semantic Architecture 7.2 (with its Explorer and Walkthrough), SSOT Logic Architecture v4 and SSOT Catalog v1.1. Still open from wave 1: tagging every pillar and TOM measure with a lifecycle phase, and registering the Virtual Team's model in the AI registry.

**Wave 2 issued 12 December 2026:** Requirements Engineering Architecture v1.1, with the REG ontology updated for its new terms. All 18 REA items are written into the document. Still open from wave 2: building the SSOT snapshot, SysML v2 generation and Flexo publishing in the RE Workbench tools, and turning on SHACL validation in the GraphDB `reg` repository.

**Wave 3 issued 12 December 2026:** Engineering Realization Architecture 2.0, which supersedes the Virtual Engineering Team & Agentic Fabric Specification. All 12 ERA items are written into it, and it is version 2 of that entry in the Virtual Team's Document Library. Still open from wave 3: building schema 2.0, baseline builds, mandatory executed tests and posting to the REG in the `ke_fabric` workbench (release 2.2.0 implements version 1).

**Wave 4 issued 12 December 2026:** TOM Architecture v1.6 (draft), with a new Section 1.8 on its place in the SAE. Seven of the eight TOM items are written in, with the meta-model, ERA, Flexo and Kotar owners proposed as roles. Still open from wave 4: naming the people for every owner role (TOM OD-29), and confirming the proposed disposal timings (SAE E13, TOM OD-30). The TOM half of the wave 1 measure-phase item is done; the pillar measures still need their phase tags.

**Wave 5 issued 12 December 2026:** SAE 1.2 records all five members' adopting versions, and the SAE Explorer is built from it. Correction: the wave 1 item proposing a change-flow measure was ticked, but no member defines that measure yet; it is unticked here and SAE decision E14 stays Open.

**Wave 6 issued 14 December 2026:** Business Architecture 1.1 (draft), built from the PEO Business Architecture Atlas, and SAE 2.0, which adds it as the sixth member (a major version, since a member is added). Seven of the twelve Business Architecture items are written into its document; the other five need council decisions or governed values. The new items for each other member are open and go into its next version. The deck and the SAE Dashboard are rebuilt from SAE 2.0.

**Wave 7 issued 15 December 2026:** SAE 2.1 and Semantic Services Architecture 2.1. The Engineering Realization Architecture (ERA) is renamed the Semantic Services Architecture (SSA), after the semantic services it builds and runs, with no change in what it owns (E20); its folder KE Realization is now KE Semantic Services.

| Order | Change | Architectures | Why at this point |
| --- | --- | --- | --- |
| 1 | Split policy and measure ownership: meaning in the SKL, logic in the SSOT | Semantic, Governance, Requirements | Two documents currently claim the same artifacts |
| 2 | Add the meta-architecture section: authority map, common header, edge types, meta-checks | Semantic | Every other change points at it |
| 3 | Add the SSOT row and a pinned SSOT snapshot to the REG | Requirements, Governance | Federates logic without copying it |
| 4 | Adopt one meta-lifecycle and map each architecture's states onto it | All five | Makes "released" mean the same thing everywhere |
| 5 | Treat SSOT compile targets as REG design elements and update the SSA handoff | Requirements, Governance, SSA | Gives the SSA one way in |
| 6 | Compile SysML v2, publish to Flexo, map Kotar results | Requirements, Governance, SSA | Closes the Kotar gaps once identity and baselines are fixed |
| 7 | Assign people to every owner role and to impact dispositions | TOM | Needed before the change flow runs live |
| 8 | Decide the Business Architecture's membership and instance namespace | Business, Semantic | Every business touchpoint depends on them (SAE E17, E18) |
| 9 | Add the business realizes edges and MC-13 to MC-15 to the governance graph | Semantic, Business | Closes the thread from an objective to a running component |
| 10 | Make each member's changes for the Business Architecture | All six | Each member takes them in its next version |
| 11 | Replace illustrative business content with governed values; calibrate estimated causal weights in the SSOT | Business, Governance | Strategy and service levels must be real before simulations are trusted |

## Semantic Architecture

The Semantic Architecture gains a new section, "Meta-model and governance graph", and owns the model of how the architectures relate. It does not own approvals or owner assignments.

**Meta-architecture**

- [x] **Meta.** Add the section "Meta-model and governance graph", with its own named graphs under the §6.4 IRI rules.
- [x] **Meta.** Define the authority map as a SKOS concept scheme: the five architectures, the artifact types each owns, its store, owner roles and change cycle.
- [x] **Meta.** Publish the common artifact header as a SHACL shape: IRI, type, owning architecture, owner role, version, lifecycle state, effective dates, PROV-O provenance.
- [x] **Meta.** Define dependency edge types with propagation rules: *breaks*, *requires review*, *informs*.
- [x] **Meta.** Define "realizes" edges from each running component to its design element and baseline, SSOT item versions, SKL snapshot, TOM owner and build run.
- [x] **Meta.** Define the meta-lifecycle and the state mapping for the REG, SSOT, SKL releases, TOM and SSA.
- [x] **Meta.** Write the meta-checks: single authority, closure to a source or root, no orphans, no reference to a retired version, complete lineage, complete realization chain.
- [x] **Meta.** Publish the impact walk as a semantic service by extending the processing `impact-agent` from SKL changes to changes in all five architectures.
- [x] **Meta.** Route changes to the meta-model and to the Semantic Architecture's own artifacts through Governance's approval rules.

**Policy lineage and meaning**

- [x] **Meta.** Model policy instances as SKL concepts with typed links: derives from, implements, refines, supersedes, conflicts with, preempts, displaces, plus jurisdiction and level.
- [x] **Meta.** Reference sources at clause level (an article or clause, not a whole regulation or standard).
- [x] **Meta.** Set crosswalk rules: `skos:closeMatch` by default, a named reviewer on every mapping, and `skos:exactMatch` only with domain SME and architecture sign-off.
- [x] **Meta.** Add the five governance pillars as a concept scheme, and keep the TOM measures as a separate family.
- [x] **Meta.** Hold measure identity (what G-D1 means) as SKL concepts; the formula stays in the SSOT.

**Kotar**

- [ ] **Kotar.** Keep SKL IRIs on every generated SysML element as metadata, so a Kotar view links back to meaning.

**Business Architecture (SAE 2.0)**

- [ ] **Meta.** Hold the `ba:` module classes and relations in the SKL, importing the HR Services model and `hsga:core`.
- [ ] **Meta.** Extend the impact walk across business edges, up to service lines, KPIs and objectives.
- [ ] **Meta.** Add the two business realizes edges and meta-checks MC-13 to MC-15 to the governance graph.
- [ ] **Meta.** Settle where business instances live, so namespace purity (MC-11) holds (SAE E18).

## Requirements Engineering Architecture

These changes belong in REA v1.1. Most of them extend §5 and §6, which v1.0 leaves open for the lifecycle model and the named-graph layout.

**Kotar**

- [x] **Kotar.** Define a mapping from the structured requirement form's measurable bounds to SysML v2 constraint expressions in `spec:`.
- [x] **Kotar.** Add SysML v2 to the Generation service outputs, with stable element IDs derived from REG IRIs and `req:`, SKL and SSOT IRIs carried as metadata.
- [x] **Kotar.** Close the open decision on SysML v2 tooling: generate the SysML text and publish it to Flexo, with Kotar as the review client.
- [x] **Kotar.** Publish each baseline as exactly one Flexo commit, stamped with its baseline IRI.
- [x] **Kotar.** Map Kotar's verification results onto `spec:VerificationResult`: satisfied passes, violated and undecided fail, inferred becomes a finding.
- [x] **Kotar.** Return any edit made in Kotar as a `req:RequirementsFinding`, never as a write to the REG.
- [x] **Kotar.** Add a content digest to `spec:Baseline`, so a provenance link from Kotar can be checked.

**Meta**

- [x] **Meta.** Add a fourth owner to the ownership table: the SSOT, for rules, constraints, logic and calculations, held as a pinned, read-only copy.
- [x] **Meta.** Change the policy row so the SKL owns policy identity and the SSOT owns policy logic.
- [x] **Meta.** Add the named graph `<B>reg/ssot-snapshot/<version>` and pin one SSOT snapshot to each baseline.
- [x] **Meta.** Point `req:governedBy` and the structured form's bounds at SSOT item IRIs and versions, never at copies of logic.
- [x] **Meta.** Raise missing rules as change requests to the SSOT pillar owner, mirroring `gov:SKLUpdateRequest`.
- [x] **Meta.** Treat each SSOT compile target (a SHACL bundle, the decision-api rule set) as a `spec:DesignElement` governed by SSOT item versions.
- [x] **Meta.** Map the REG lifecycle onto the meta-lifecycle, and add Retired with a sunset date.
- [x] **Meta.** Apply the common header to REG artifacts.
- [x] **Meta.** Default links from domain terms to SKL concepts to `skos:closeMatch`, keeping `skos:exactMatch` for pinned copies.
- [x] **Meta.** Close the open decision on where shapes live: author them in the SSOT and compile them into the REG's named graphs.
- [x] **Meta.** Turn on GraphDB SHACL validation for the `reg` repository, so the lineage shapes are enforced.

**Business Architecture (SAE 2.0)**

- [ ] **Meta.** Add a trace from each stakeholder need to the objective or capability it serves.
- [ ] **Meta.** Take each portfolio gate's criteria as acceptance criteria, so a gate passes on REG verification results.

## Governance Architecture (SSOT)

The SSOT stays a separate store with its own owners. It adds two compile targets and an explicit policy model.

**Kotar**

- [x] **Kotar.** Add SysML v2 as a fourth compile target: calculations and constraints emitted as SysML constraint definitions, tagged with item ID and version.
- [x] **Kotar.** Make sure a Kotar violation can name the SSOT item it tested, so the finding reaches the pillar owner as well as the requirement author.

**Meta**

- [x] **Meta.** Add RDF as a compile target that feeds the REG's pinned SSOT snapshot graph.
- [x] **Meta.** Add a typed relation from each SKL policy IRI to the SSOT items that implement it (for example `gov:implementedBy`), so one query answers what implements a policy, where it is enforced and whether it passes.
- [x] **Meta.** Encode the pillar in the directory layout, `/core/<pillar>/` and `/domains/<name>/<pillar>/`, so CODEOWNERS routes each change to its pillar owner.
- [ ] **Meta.** Tag every pillar and TOM measure with a lifecycle phase; design-time measures are evaluated at REG baseline gates.
- [x] **Meta.** Resolve catalog §1a, which places measure templates in the SKL: keep the template as an SSOT Calculation item and the measure's identity as an SKL concept.
- [x] **Meta.** Use the SSOT's five states (Draft, Candidate, Released, Deprecated, Retired) as the base of the meta-lifecycle.
- [x] **Meta.** Extend the authority matrix (DEC-01) to approvals of impact sets, including changes to the meta-model.
- [ ] **Meta.** Register the SSA Virtual Team's model in the AI registry, and decide whether build agents need certificates as runtime agents do (AI-01, AI-02).
- [x] **Meta.** State in §5.3 why the REG uses GraphDB while the SSOT defaults to Postgres, so the two documents don't read as contradicting each other.
- [ ] **Meta.** Propose a measure for the change flow, such as unpredicted effects per release, to show whether the dependency graph is complete.

**Business Architecture (SAE 2.0)**

- [ ] **Meta.** Hold KPI and OKR calculations and the nine portfolio dimensions as SSOT items.
- [ ] **Meta.** Hold gate thresholds as SSOT items, and calibrate the Business Architecture's estimated causal weights as calculations.

## Target Operating Model

The TOM assigns the people behind every role the other architectures name. These items come from the SSOT Catalog and the other architectures; the TOM document itself has not been reviewed yet.

**Meta**

- [ ] **Meta.** Assign people to every owner role in the authority map: stewards, pillar owners, the RE Gateway Team, approvers, safety analysts.
- [x] **Meta.** Name an owner for the meta-model and the governance graph.
- [x] **Meta.** Name an owner for the SSA: build runs, handoff payloads and build-agent prompts.
- [x] **Meta.** Define who disposes an impact set: each impacted owner directly, or a change board, and how quickly.
- [x] **Meta.** Align TOM roles with the Personas and Jobs access layer that the REG and the semantic services already use.
- [x] **Meta.** Map the TOM's change cycle onto the meta-lifecycle, and apply the common header to roles and assignments.
- [x] **Meta.** Keep the 18 TOM measures as their own family, tagged with a lifecycle phase.

**Kotar**

- [x] **Kotar.** Name the owner roles for the Flexo publishing endpoint and for Kotar as a review client.

**Business Architecture (SAE 2.0)**

- [ ] **Meta.** Add the business architect, the portfolio office and the portfolio board as roles.
- [ ] **Meta.** Assign owners for goals, objectives, KPIs, portfolios and service lines.
- [ ] **Meta.** Say which of the 18 operating measures are the service-level expectations for the nine service lines.

## Semantic Services Architecture (SSA)

The Semantic Services Architecture, formerly the Semantic Services Architecture (SSA) and before that the Virtual Team Architecture, is the only path from released artifacts to running systems, through two lanes: semantic services and governance engineering. Its work is carried out by the Virtual Team of agents. Six changes connect it to the REG, the SSOT and the meta-architecture.

**Meta**

- [x] **Meta.** Rename the specification to the Engineering Realization Architecture in its next version, keeping the Virtual Team as the name of its agent team (SAE decision E15).
- [x] **Meta.** Rename the architecture the Semantic Services Architecture (SSA), after the semantic services it builds and runs, and its folder KE Realization to KE Semantic Services (SAE decision E20); issued as Semantic Services Architecture 2.1.
- [x] **Meta.** Add `baseline_iri` and `design_element_iri` to the handoff payload, and start each build from a build packet at a released baseline instead of a free-text prompt.
- [x] **Meta.** Send acceptance criteria as IRIs with an origin of BASELINE or DERIVED. The Builder may add derived tests but may not remove baseline criteria.
- [x] **Meta.** Take the Tester's verdict from executed tests and post the results to the Trace service as `oslc_qm:TestResult`. `APPROVED` means results were posted; the REG decides acceptance.
- [x] **Meta.** Have the Maintenance agent propose prompt changes rather than apply them. A change to a runtime agent's prompt goes through the change flow, recertification (AI-01) and a gold-set run (AI-02).
- [x] **Meta.** Stamp every artifact with `spec:builtAgainst` and PROV-O, and map each `task_id` to a build cycle in the REG's verification graph.
- [x] **Meta.** Read the model and its version from the AI registry instead of hard-coding them.
- [x] **Meta.** Route ERROR and CRITICAL feedback logs that reveal gaps in a spec to the REG as `req:RequirementsFinding`.
- [x] **Meta.** Run both lanes from the same build packet format, since SSOT compile targets become REG design elements.
- [x] **Meta.** Map the fabric's states (`ROUTED` to `APPROVED`) as a sub-state of one build cycle within the meta-lifecycle.

**Kotar**

- [x] **Kotar.** Add Kotar's CLI `validate` and `verify` to the Tester's runs on SysML outputs, posting results to the Trace service.
- [x] **Kotar.** If Kotar's TypeScript transforms are used for generation, version them as REG artifacts so each baseline records which transform rendered it; otherwise keep the generator in the REG Generation service.

**Business Architecture (SAE 2.0)**

- [ ] **Meta.** Stamp each build run with the work package that commissioned it.
- [ ] **Meta.** Stamp each running component with the business service it realizes.

## Business Architecture

The Business Architecture joins the SAE in version 2.0. It owns strategy, the change portfolio (the portfolio of portfolios) and the business model, and connects strategy to execution and operations. Its items come from Business Architecture 1.1, sections 12 and 14.

**Meta**

- [x] **Meta.** Propose its authority row: strategy, change and the business model, held as the `ba:` module in the SKL GraphDB, owned by a business architect with the portfolio office.
- [x] **Meta.** Map its states onto the meta-lifecycle; a project's PLM stages are delivery progress, not lifecycle states.
- [x] **Meta.** State its touchpoints with every member as typed edges with the SAE's three propagation kinds.
- [x] **Meta.** Propose two realizes edges per running component: the work package that commissioned it and the business service it realizes.
- [x] **Meta.** Propose meta-checks MC-13 (line of sight), MC-14 (change lands) and MC-15 (measured objective).
- [x] **Meta.** Bind it to the SKL: the `ba:` module over the HR Services ontology and HSGA core, reified causal links with weight and provenance, and `ba:ProjectShape` and `ba:CausalLinkShape`.
- [x] **Meta.** Adopt the format and versioning of Semantic Architecture 7.2 (version 1.1).
- [ ] **Meta.** Settle membership and the instance namespace with the council (B1, B2; SAE E17, E18).
- [ ] **Meta.** Reconcile the three views of the HSGA build-out into one change program (B3).
- [ ] **Meta.** Replace the Atlas's illustrative content with governed values (B6).
- [ ] **Meta.** Name the owner role, a business architect with the portfolio office, and have the TOM assign the person (B7).
- [ ] **Meta.** Calibrate estimated causal weights as SSOT calculations and report the determinism ratio with every simulation (B5).

## Sources

- [Requirements Engineering Architecture v1.0](https://claude.ai/artifact/9289TPApW8QLaeD4egCkmV)
- REG lifecycle model and GraphDB layout (RE Workbench 1.3.0)
- SSOT Logic Architecture v3 and SSOT Catalog: Rules, Constraints, Logic and Calculations
- Virtual Engineering Team and Agentic Fabric Specification
- SKL Semantic Services Design Frameworks and Agent Catalog; Processing Semantic Services Design
- [Kotar features](https://github.com/planetaryutilities/kotar-support/wiki/Features) and [Kotar user manual](https://github.com/planetaryutilities/kotar-support/wiki/User-Manual)
- [Semantic architecture ecosystem deck](https://claude.ai/artifact/X2aBrtBZdvziAo2U9fumtP)

* [Business Architecture v1.1](https://claude.ai/artifact/2bJ93w73Ro7vvXEKfeKfQY) and the [PEO Business Architecture Atlas](https://claude.ai/artifact/Q26okiq7GCoVQLV6neL3k6)
* [Semantic Architecture Ecosystem (SAE), version 2.0](https://claude.ai/artifact/L1mp4Fcc41LNTmgnTtvbmj)
