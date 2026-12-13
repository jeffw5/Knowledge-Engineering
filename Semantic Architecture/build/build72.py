"""Build Semantic Architecture v7.2 (markdown) from the v7.1 master.

7.2 adds section 18, the meta-model and governance graph that host the Semantic Architecture Ecosystem (SAE 1.1),
and applies the SAE split of meaning (SKL) and logic (SSOT) to sections 10.5 and 17. Run from the build folder:
    python3 build72.py            (reads W/v71.md, writes W/v72.md; copies media/fig28.png first)
"""
import os
from PIL import Image

W = os.environ.get("SA_WORK", "/home/claude/hsga/work/")
SAE = "https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2"
WB = "https://claude.ai/artifact/RxDFsfMMn32wG3J5spC3bu"

s = open(W + "v71.md", encoding="utf8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:90]!r}, found {n}")
    s = s.replace(old, new)


def img(name, caption):
    w, h = Image.open(W + "media/" + name).size
    return f'![](media/{name}){{width="5.833333333333333in" height="{5.833333333333333 * h / w:.4f}in"}}\n\n*{caption}*'


# ---------------------------------------------------------------- title and document control
rep("# Semantic Architecture: Version 7.1", "# Semantic Architecture: Version 7.2")
rep("Dec 6, 2026 · \\@jeffrey", "Dec 12, 2026 · \\@jeffrey")
rep("This is version 7.1, issued 2026-12-06, of the Semantic Architecture,",
    "This is version 7.2, issued 2026-12-12, of the Semantic Architecture,")
rep("and a gate per question type at which IT decides (section 16.25).",
    "and a gate per question type at which IT decides (section 16.25). Version 7.2 adds section 18: this document "
    "hosts the Semantic Architecture Ecosystem (SAE), the meta-architecture that keeps it consistent with the "
    "Requirements Engineering, Governance, Target Operating Model and Engineering Realization architectures. Section "
    "18 holds the meta-model, the governance graph, policy lineage, the impact walk and the meta-checks; the SAE "
    "document states the rules they implement. It also applies the SAE split of meaning and logic: the SKL owns what "
    "a policy or measure means, and the SSOT owns the items that decide or compute it.")
rep("| Current version | 7.1, issued 2026-12-06. A minor change on 7.0:",
    "| Current version | 7.2, issued 2026-12-12. A minor change on 7.1: adds section 18, the meta-model and "
    "governance graph that host the Semantic Architecture Ecosystem (SAE 1.1), and applies the SAE split of meaning "
    "and logic to sections 10.5 and 17 (D50 to D54). No invariant, asset type, naming rule or service contract "
    "changes. Version 7.1 was a minor change on 7.0:")
rep("| Supersedes | v7.0 (2026-12-06), which superseded",
    "| Supersedes | v7.1 (2026-12-06), which superseded v7.0 (2026-12-06), which superseded")
rep(f"in the Reference group of the [KE Workbench]({WB}). |",
    f"in the Reference group of the [KE Workbench]({WB}). The [Semantic Architecture Ecosystem]({SAE}) (SAE 1.1) "
    "is a separate document that this one hosts: the SAE states the cross-architecture rules, and section 18 states "
    "how the semantic layer implements them. |")
rep("Subsystems 1 to 7; SUDO Agility Blueprint |",
    "Subsystems 1 to 7; SUDO Agility Blueprint; Semantic Architecture Ecosystem (SAE) v1.1 (12 Dec 2026); "
    "Requirements Engineering Architecture v1.0 (draft, 11 Dec 2026); SSOT Logic Architecture v3; SSOT Catalog: "
    "Rules, Constraints, Logic and Calculations (3 Dec 2026) |")

# ---------------------------------------------------------------- version history
rep("Version 7.1 is the newest row; add each later version above it.",
    "Version 7.2 is the newest row; add each later version above it.")
row72 = ("| 7.2 | 2026-12-12 | Minor | Adds section 18: this document hosts the Semantic Architecture Ecosystem (SAE "
         "1.1), the meta-architecture over five architectures (this one, Requirements Engineering, Governance, Target "
         "Operating Model and Engineering Realization). Section 18 holds the boundary between this document and the "
         "SAE, the meta-model ontology, the governance graph in its own repository, the authority map and pillar "
         "schemes as core taxonomies, policy lineage at clause level and crosswalks, measure identity, the mapping of "
         "SKL states to the SAE meta-lifecycle, the impact walk and the meta-checks, with Figure 28. Applies the SAE "
         "split of meaning and logic to sections 10.5 and 17: the SKL owns what a policy or measure means, the SSOT "
         "owns the items that decide or compute it. Adds the impact walk to the simulation impact view (9.4), the SAE "
         "to scope (3), keep-in-step (14.3) and sources (15), decisions D50 to D54, two risks, one open question and "
         "four glossary terms. No invariant, asset type, naming rule or service contract changes: the meta-model and "
         "schemes are core ontology and taxonomy assets, and the governance graph uses the graph classes of 6.4. | "
         "Semantic Architecture Ecosystem v1.1 (12 Dec 2026); Requirements Engineering Architecture v1.0; SSOT "
         "Catalog (3 Dec 2026); SKL Semantic Services Design Frameworks and Agent Catalog; owner statements of 12 Dec "
         "2026 |\n")
rep("| 7.1 | 2026-12-06 | Minor |", row72 + "| 7.1 | 2026-12-06 | Minor |")
rep("### Changes in 7.1 that alter earlier statements",
    "### Changes in 7.2 that alter earlier statements\n\n"
    "-   **Meaning and logic.** Earlier versions say the SKL provides meaning, rules, metrics and personas (17) and "
    "leave open where a measure's template lives. From 7.2 the SKL owns what a policy or measure means (its concept, "
    "definition, classification and labels) and the SSOT owns the rules, constraints, logic and calculations that "
    "decide or compute it. The SKL still serves those items to consumers through the facade (10.5, 17, D51).\n"
    "-   **The SSOT is a member architecture.** Section 10 summarizes the logic single source of truth. From 7.2 the "
    "SSOT is maintained as the Governance Architecture, a member of the SAE with its own documents (the SSOT Logic "
    "Architecture and the SSOT Catalog); where section 10 and those documents differ, they govern the logic and this "
    "document governs meaning.\n"
    "-   **Impact.** The simulation impact view of 9.4 covers SKL changes. From 7.2 the same view is the basis of the "
    "impact walk across all five SAE members (18.7).\n\n"
    "### Changes in 7.1 that alter earlier statements")

# ---------------------------------------------------------------- scope and readers
rep("and checking, tracing and learning from every outcome (section 16).",
    "and checking, tracing and learning from every outcome (section 16).\n"
    "-   The meta-model and governance graph that host the Semantic Architecture Ecosystem: the authority map, the "
    "common artifact header, cross-architecture edges, policy lineage, the impact walk and the meta-checks "
    "(section 18).")
rep("-   The persona and job catalog, which Personas & Jobs owns.",
    "-   The persona and job catalog, which Personas & Jobs owns.\n"
    "-   The cross-architecture rules of the Semantic Architecture Ecosystem, which the SAE document states; approval "
    "of a change, which Governance's authority matrix decides; and assigning people to roles, which the Target "
    "Operating Model owns (section 18.1).")
rep("Conversational and decision intelligence teams read section 16 and its addenda.",
    "Conversational and decision intelligence teams read section 16 and its addenda. Owners of the SAE member "
    "architectures and knowledge engineers read section 18.")

# ---------------------------------------------------------------- 9.4, 10.5, 17
rep("and a Visier projection as a dry run.",
    "and a Visier projection as a dry run. From 7.2 the same impact view is the basis of the impact walk across the "
    "Semantic Architecture Ecosystem (18.7).")
rep("compiled to data checks, access policy, search filters, agent guardrails and rules-engine artifacts.",
    "compiled to data checks, access policy, search filters, agent guardrails and rules-engine artifacts.\n\n"
    "**Meaning and logic (7.2).** Under the Semantic Architecture Ecosystem (SAE 1.1, decision E1), the SKL owns what "
    "a policy or measure means: its concept, definition, classification and labels. The SSOT owns the rules, "
    "constraints, logic and calculations that decide or compute it, maintained under the Governance Architecture "
    "documents (the SSOT Logic Architecture and the SSOT Catalog). Each policy concept links to the SSOT items that "
    "implement it (18.5). This section summarizes the SSOT; it does not replace those documents (D51).")
rep("The SKL is the provider of meaning, rules, metrics and personas.",
    "The SKL is the provider of meaning, metrics and personas, and serves the rules and calculations that the SSOT "
    "authors (D51).")

# ---------------------------------------------------------------- decisions, risks, open questions
d49 = [l for l in s.split("\n") if l.startswith("| D49 |")][0]
rep(d49, d49 + "\n\n**Added in version 7.2.** Decisions D50 to D54 come from section 18 and the Semantic Architecture "
    "Ecosystem.\n\n"
    "| **ID** | **Decision** | **Status** | **Note** |\n"
    "|--------|----------------------------------------------------------------|---------------|---------------------------------|\n"
    "| D50 | This document hosts the SAE meta-model and governance graph (section 18); the SAE document states the "
    "cross-architecture rules; changes to section 18 and the meta-model go through Governance's authority matrix | "
    "Proposed | SAE E2; council to confirm |\n"
    "| D51 | Meaning in the SKL, logic in the SSOT: for policies and measures the SKL owns concept, definition and "
    "labels, and the SSOT owns the items that decide or compute (10.5, 17) | Proposed | SAE E1; resolves the SSOT "
    "Catalog section 1a statement that measure templates are held in the SKL |\n"
    "| D52 | The governance graph lives in its own repository, sae-governance, with the graph classes of 6.4; the "
    "meta-model is a core ontology and the authority map and pillar schemes are core taxonomies | Proposed | Section "
    "18.3; keeps invariant 7 and naming rule 2 |\n"
    "| D53 | The impact walk extends the Release service's impact analysis and the 9.4 simulation impact view to all "
    "five SAE members | Proposed | SAE E12; section 18.7 |\n"
    "| D54 | Policy lineage is traced at clause level; crosswalks default to skos:closeMatch, and skos:exactMatch needs "
    "domain SME and semantic architect sign-off | Proposed | SAE E10 and E11; section 18.5 |")
rep("### 13.5 Open questions",
    "**Added in version 7.2**\n\n"
    "| **Risk** | **Mitigation** |\n"
    "|-------------------------------------------------|-----------------------------------------------------------------------|\n"
    "| The semantic team is seen as grading its own rules | Changes to section 18 and the meta-model go through "
    "Governance's authority matrix (D50); the meta-checks run against this document too |\n"
    "| The governance graph becomes a second store of member content | It holds headers, edges, impact sets and check "
    "results only; member content stays in each member's store (18.3) |\n\n"
    "### 13.5 Open questions")
oq = [l for l in s.split("\n") if l.startswith("-   What is the aggregation function for R")][0]
rep(oq, oq + "\n-   Who holds the owner role for the SAE meta-model and governance graph, and who disposes impact "
    "sets (SAE E13)?")

# ---------------------------------------------------------------- 14.3 keep in step, 15 sources
rep("-   The graph naming standard and the Semantic Asset Metadata Standard, when a naming rule or asset type changes.",
    "-   **Semantic Architecture Ecosystem.** The SAE document states the cross-architecture rules (authority map, "
    "header, edges, meta-lifecycle, change flow, meta-checks); section 18 states how this document implements them. A "
    "change to one of those rules reaches the SAE first and section 18 follows in the next version; a change to "
    "section 18 that would alter an SAE rule is proposed in the SAE.\n"
    "-   The graph naming standard and the Semantic Asset Metadata Standard, when a naming rule or asset type changes.")
rep("Version 7.1 adds no source documents;",
    "Version 7.2 adds three source documents, used for section 18: the Semantic Architecture Ecosystem v1.1, the "
    "Requirements Engineering Architecture v1.0 and the SSOT Catalog. Version 7.1 adds no source documents;")
src = [l for l in s.split("\n") if l.startswith("| Conversational AI Roadmap and Storyboard |")][0]
rep(src, src + "\n"
    f"| [Semantic Architecture Ecosystem (SAE), v1.1]({SAE}) | 12 Dec 2026 (draft) | Section 18: authority map, "
    "header, edges, meta-lifecycle, change flow, meta-checks; decisions E1, E2 and E10 to E13 |\n"
    "| Requirements Engineering Architecture, v1.0 | 11 Dec 2026 (draft) | Section 18: realizes edges and the REG as "
    "an SAE member |\n"
    "| SSOT Catalog: Rules, Constraints, Logic and Calculations | 3 Dec 2026 | Sections 10.5 and 18.5: item types, "
    "pillars, measures and templates |")

# ---------------------------------------------------------------- glossary
gl = "| Probe potency, detection rate, escape rate | The three red-team measures that replace Rs. Added in 7.0. | Owner |"
rep(gl, gl + "\n"
    "| Semantic Architecture Ecosystem (SAE) | The meta-architecture over five architectures, hosted by this document "
    "(section 18). Added in 7.2. | SAE |\n"
    "| Governance graph | The graphs in the sae-governance repository that hold artifact headers, cross-architecture "
    "edges, impact sets and meta-check results. Added in 7.2. | SAE |\n"
    "| Impact walk | The service that follows typed edges from a proposed change to every artifact, owner and running "
    "component it reaches. Added in 7.2. | SAE |\n"
    "| Realizes edge | An edge from a running component to the design element, baseline, rule versions, concepts, owner "
    "and build run it was built from. Added in 7.2. | SAE |")

# ---------------------------------------------------------------- section 18
SEC18 = f"""## 18. Semantic Architecture Ecosystem: meta-model and governance graph

Added in version 7.2. This document hosts the [Semantic Architecture Ecosystem]({SAE}) (SAE), the meta-architecture that keeps five architectures consistent: this one, the Requirements Engineering Architecture, the Governance Architecture (the logic SSOT), the Target Operating Model and the Engineering Realization Architecture. The SAE document (version 1.1, 12 December 2026) states the rules; this section states how the semantic layer implements them. It owns the model of how the architectures relate, not the decisions made with it.

{img("fig28.png", "Figure 28. The ecosystem: 4 publishing architectures, 1 meta-architecture hosted here, 1 realization layer")}

Read the figure top to bottom. The four architectures release artifacts in their own stores; the meta-architecture, built in the semantic layer, pins their versions and walks impact across them; the Engineering Realization Architecture builds from pinned versions; findings and measures from production return to the governance graph.

### 18.1 Boundary

| **Held in this document and the semantic layer** | **Held elsewhere** |
|--------------------------------------------------|--------------------------------------------------|
| The meta-model ontology, the authority map and the pillar scheme | The cross-architecture rules: the SAE document |
| The governance graph: artifact headers, edges, impact sets and meta-check results | Each member's own content: its own store |
| The impact walk and the meta-checks, as services | Approval of a change: Governance's authority matrix (DEC-01) |
| Policy concepts and their lineage to source clauses | Policy logic: SSOT rule, constraint, logic and calculation items |
| Measure identity: what each measure means | Measure templates and formulas: SSOT calculation items |
| Owner roles, as IRIs | People assigned to roles: the Target Operating Model |

### 18.2 Meta-model

The meta-model is a core ontology (illustrative name `ontology-core-sea`, under 6.3) with BFO lineage, like every core primitive. The prefix `sea:` below is illustrative.

| **Class or property** | **Meaning** |
|-----------------------|--------------------------------------------------|
| `sea:MemberArchitecture` | One of the five member architectures |
| `sea:ArtifactType` | A type of governed artifact; `sea:ownedBy` exactly one member |
| `sea:Artifact` | Any governed artifact; carries the common header of SAE section 7 |
| `sea:Edge` | A typed, versioned link from one artifact to a released version of another; subtypes `sea:Breaks`, `sea:RequiresReview`, `sea:Informs` and `sea:Realizes` |
| `sea:LifecycleState` | The five meta-lifecycle states; each member state links to one with `sea:mapsToMetaState` |
| `sea:ImpactSet` | The result of one impact walk: artifacts, owner roles, edges and required actions |
| `sea:MetaCheckResult` | The outcome of one meta-check on one release |

The common header is a SHACL shape on `sea:Artifact`; a released artifact that fails it fails its release (SAE MC-02).

### 18.3 Governance graph and repository

The governance graph lives in its own repository, `sae-governance`, environment-neutral like the repositories of 6.4, and uses the same graph classes: a current release, a version graph per SAE release, a draft graph per change, a simulation graph per impact run, append-only change records and the catalog (D52).

-   It holds headers, edges, impact sets and check results only. Member artifacts are referenced by IRI and version; their content stays in each member's store.
-   A pinned snapshot (the REG's SKL and SSOT snapshots per baseline) stays in the member that pins it; the governance graph records the pin as an edge.
-   The authority map and the governance pillars are SKOS concept schemes held as core taxonomies (illustrative names `taxonomy-core-sea-authority` and `taxonomy-core-governance-pillars`). No asset type is added (invariant 7, naming rule 2).

### 18.4 Authority map

Each member architecture and each artifact type is a concept in the authority scheme. A SHACL shape requires exactly one `sea:ownedBy` per artifact type, and meta-check MC-01 fails any artifact asserted by a member that does not own its type. Owner roles are IRIs; the Target Operating Model assigns the people who hold them.

### 18.5 Policy lineage, crosswalks and measure identity

-   **Policy concepts.** A policy is a concept in a core or domain vocabulary. Its instances link to each other with typed relations (derives from, implements, refines, supersedes, conflicts with, preempts, displaces) and record jurisdiction and level.
-   **Clause-level sources.** Each source (a regulation, standard, discipline body of knowledge or internal policy) and each cited clause is a concept with its citation. A policy instance links to the clause it rests on, not to the whole source, so an amendment reaches only what depends on that clause (D54).
-   **Policy to logic.** A policy concept links to the SSOT items that implement it, by item IRI and version (for example `gov:implementedBy`). One query then answers what implements a policy, where it is enforced and whether it passes (D51).
-   **Crosswalks.** Mappings between overlapping sources are mapping assets with the match relations of 7.4 and the allowed edges of invariant 4. They default to `skos:closeMatch`; `skos:exactMatch` needs sign-off from the domain SME and the semantic architect, and every mapping records its reviewer (D54).
-   **Measure identity.** Each measure (for example G-D1, critical data elements with a named owner) is a concept in a core vocabulary. Its template and binding are SSOT calculation items, referenced by IRI and version.
-   **Pillars.** Every SSOT item and measure carries one of the five governance pillars (data, analytics, semantics, AI, decisions) from the pillar scheme. The TOM measures are a separate family, not a sixth pillar.

### 18.6 SKL states in the meta-lifecycle

| **SAE meta-lifecycle** | **SKL asset state** |
|------------------------|--------------------------------------------------|
| Draft | Authored in a draft graph (6.4) |
| Candidate | In review (9.1, Review service) |
| Released | Published in the current release, with a permanent version graph |
| Deprecated | Superseded: `supersededBy` names the replacement (invariant 1) |
| Retired | Retired under naming rule 5 after its sunset date; its version graphs stay |

### 18.7 Impact walk

The impact walk extends the Release service's impact analysis (the impact-agent of the agent catalog) and the simulation impact view of 9.4 from SKL changes to changes in all five SAE members (D53).

1.  **Input.** A change record (KGCL) naming the changed artifact and its declared severity.
2.  **Severity.** The diff confirms major, minor or patch; a mismatch with the declared severity fails the run.
3.  **Walk.** The service follows typed edges in the governance graph, across members and through realizes edges to running components, in a simulation graph that writes nothing to a current or version graph.
4.  **Result.** An impact set: each reached artifact, its owner role, the edge type and the required action from SAE section 10.2.
5.  **Observe.** After release, telemetry compares the predicted impact set with observed effects; an effect on something not in the set becomes a change request to add the missing edge.

The impact walk follows the five service rules of 9.1. Like the conversation services, it is not counted among the twelve baseline services.

### 18.8 Meta-checks

The SAE meta-checks MC-01 to MC-12 run on every member release, this document's included. Header, single authority, crosswalk review and namespace purity are SHACL shapes; closure to a source, orphans, retired and deprecated references, pinned versions and the realization chain are SPARQL queries over the governance graph; the verdict source (MC-09) and self-governance (MC-12) read build and approval records. The Release service runs them beside the orphan checks of invariant 6, which stay in force.

### 18.9 Self-governance

This document is both the host of the meta-model and one of the five members it governs. Changes to section 18, the meta-model or the governance graph's shapes therefore go through Governance's authority matrix, not semantic review alone, and meta-check MC-12 fails a release that skipped it (D50).
"""
rep("## Addendum A. Service contract", SEC18 + "\n## Addendum A. Service contract")

leftover = [m for m in ("Version 7.1 is the newest", "Semantic Architecture: Version 7.1") if m in s]
assert not leftover, leftover
open(W + "v72.md", "w", encoding="utf8").write(s)
print("v72.md", len(s))
