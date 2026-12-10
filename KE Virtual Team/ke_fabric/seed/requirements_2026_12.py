"""Requirements of December 2026 for the delivery portfolio, the Agent Registry, the SSOT couplings and lineage.

They were written after the fact, from the conversation in Claude in which the changes were made (9 and 10 Dec 2026),
so that every change to the registry, the SSOT and the roadmap has a source of record. Each requirement is anchored in
a section of Semantic Architecture v7.1. Where v7.1 does not yet cover it, the requirement names a change request
for v7.2 (CR-01 to CR-10), held in the second document.

This module is the single source: it renders both Markdown documents and their Design Intake extractions.

    python3 -m ke_fabric.importer --home . requirements [--architecture <Semantic_Architecture_v7.1.pdf>]
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent / "requirements"
REQ_DOC = "SKL Delivery Portfolio, Registry and SSOT Lineage — Requirements v1.0"
CR_DOC = "Semantic Architecture v7.1 — Change Requests for v7.2"
ANCHOR_DOC = "Semantic Architecture v7.1"

# The prompts that led to the changes, in order. Quoted from the person's own messages.
PROMPTS = {
    "P-01": ("9 Dec 2026", "rebuild this so it reflects the updates for the semantic architecture and more recent CDI that needs to get built atop the semantic architect. Also, call this the semantic architecture roadmap", "Answers: rebuild the tracker; shift everything after MVP1."),
    "P-02": ("9 Dec 2026", "rebuild this using a start date of 2/1/2027", ""),
    "P-03": ("9 Dec 2026", "We also need to show slippage and reasons (leveraging the risks and assumptions in the briefing deck)", ""),
    "P-04": ("9 Dec 2026", "This needs to be built using a set of triples that can be warehoused in the graphdb in the SKl. in lieu of being connected, we need the data to be exported as a ttl that feeds the roadmap", ""),
    "P-05": ("9 Dec 2026 21:13", "i am working from my desktop which has the graphdb loaded so we can build the portfolio using the graphdb", ""),
    "P-06": ("9 Dec 2026 22:04", "how does the list of deliverables map to the skl updates, agents and microservices I need to build for the semantic services", ""),
    "P-07": ("9 Dec 2026 22:21", "how does this list of agents & services map to the list in the Agent registry", ""),
    "P-08": ("9 Dec 2026 22:34", "Create a spreadsheet from your last answer.", ""),
    "P-09": ("10 Dec 2026 06:15", "is the suda engine an orchestration service? I thought it was comprised of existing agents and services", ""),
    "P-10": ("10 Dec 2026 07:50", "yes, make these changes and update the Virtual Team registry to reflect those changes.", ""),
    "P-11": ("10 Dec 2026 08:29", "this way the triples for the registry can be mapped to the triples in the roadmap?", ""),
    "P-12": ("10 Dec 2026 08:42", "yes", "Approval to link registry triples to roadmap triples in GraphDB."),
    "P-13": ("10 Dec 2026 08:55", "The roadmap needs to sync with the registry going forward so any slippage that is recorded in the PLM needs to be reflected across the portfolios. Also, the roadmap needs to keep the SSOT in sync since there are dependencies and couplings between Rules, Constraints, Logic, and Calcs and the agents and services since these guide behavior during design-time (build) and/or run-time (emergent & dynamic)",
             "Answers: sync logic in the KE Virtual Team server; registry canonical with a reviewed crosswalk; flag the impact only; show it on registry components, SSOT items, roadmap tracks and packages, and enterprise service portfolios."),
    "P-14": ("10 Dec 2026 09:14", "All of these need to be tied to defined requirements and anchored by the Semantic Architecture v7.1 … all of the prompts that led to the changes in the registry should be tied back to requirements documents that need to be generated and loaded into the Design Intake for the KE Virtual Team so that we maintain the lineage and source of record to justify change to the registry.", ""),
}

LINKED = sorted("""access-asset agent-base assemble-context audit-answer capture-session check-inferred-types classify-intent
collect-feedback cortex-agent-adapter decide-access evaluate-decision event-backbone exception-agent extract-asset
extract-candidates generate-answer governance-agent grounding-agent holon-runtime impact-agent inbound-orchestration-agent
langsmith-evaluation-adapter learning-agent llm-gateway load-graph locate-asset map-schema map-to-holons map-to-jobs
mapping-agent match-candidates materialize-inferences microservice-base notify-consumers outbound-orchestration-agent
package-graph profile-asset project-release promote-feedback propose-mapping publish-release raise-change-request
rank-context receive-request reconcile-target record-answer record-evidence register-asset register-binding
register-mapping release-agent resilience-agent resolve-label resolve-persona retrieve-context reverse-engineer-prompt
route-plan-registry route-query schema-registry score-relevancy screen-asset search-gateway search-vector
send-notification serve-tools snowflake-target-adapter stage-feedback submit-change-request trace-feedback
track-request transform-asset validate-graph validate-mapping validate-release validation-agent vizier-target-adapter
vocabulary-agent write-labels""".split())

# id, area, name, statement, rationale, anchor, acceptance, prompts, affects, artifacts, status, CR, related
REQS = [
    ("REQ-PLM-01", "Delivery portfolio", "One roadmap for the whole semantic architecture",
     "The delivery portfolio shall hold every track of Semantic Architecture v7.1 and the C&DI solution architecture v3.0 in one roadmap, the Semantic Architecture Roadmap: HR 360 MVP1, governance and decisions, inbound, processing and outbound services, the C&DI SUDA holon and breaker, SKL releases, publishing lanes, downstream integration and the IT adoption gates.",
     "Separate trackers drifted from the architecture; the C&DI work builds on the semantic services and has to be planned against them.",
     "§13.2 (pilot gates, HR 360 MVP1 track); §16.24 (rollout and calendars); §16.25 (phased adoption, F1 to F4); §17.9 (increments)",
     "10 tracks, 70 packages, 14 gates and 152 deliverables, each deliverable in one package and one track and due at one gate; every package traces to a section of v7.1 or C&DI v3.0.",
     ["P-01"], [], ["Semantic Architecture Roadmap (claude.ai artifact and ~/Claude/semantic-architecture-roadmap/index.html)"], "Implemented", "", []),
    ("REQ-PLM-02", "Delivery portfolio", "MVP1 carve-out is the baseline, starting 1 February 2027",
     "The HR 360 MVP1 track shall start on Monday 1 February 2027 and serve as the baseline for the rest of the roadmap: pilot gates G0 to G3 keep the dates of v7.1, MVP1 gates M1 to M4 follow the new start, and the F1 to F4 adoption gates and decision holons follow M4.",
     "The statement-of-work start moved; planning against the v7.1 dates of 2 November 2026 would show every MVP1 deliverable late from day one.",
     "§13.2 (HR 360 MVP1 track; D21, D22); §16.24",
     "Programme week 1 is 23 Nov 2026 (unconfirmed, flagged as such); MVP1 starts in week 11; M1 12 Feb, M3 2 Apr, M4 23 Apr 2027; G0 to G3 unchanged.",
     ["P-01", "P-02"], [], ["Semantic Architecture Roadmap: gates and plan"], "Implemented", "CR-01; CR-09", ["REQ-PLM-01"]),
    ("REQ-PLM-03", "Delivery portfolio", "Deliverables carry status, forecast and the reasons for any slip",
     "Each deliverable shall record status, percent complete, owner, evidence, baseline week and forecast week; moving a forecast past its baseline shall require a reason from the register of dependencies, risks, assumptions and other causes, and every move shall be kept in a change log.",
     "Slippage without reasons cannot be managed; the briefing deck's risks and assumptions are the register.",
     "§13.3 (decision register); §13.4 (risks and mitigations)",
     "54 register items (15 dependencies, 25 risks, 11 assumptions, 3 other causes); a forecast later than baseline cannot be saved without a reason; the Slippage view ranks reasons by slip-weeks.",
     ["P-03"], [], ["Semantic Architecture Roadmap: Deliverables, Slippage and Register views"], "Implemented", "", []),
    ("REQ-PLM-04", "Delivery portfolio", "The roadmap is held as triples in the SKL",
     "The roadmap shall be held as RDF triples under the SKL's IRIs: the delivery roadmap ontology in its own graph and the roadmap in a separate data graph, with a Turtle export and import that round-trip without loss.",
     "The SKL is the source of record; a roadmap outside it cannot be queried with, or linked to, the registry and the SSOT.",
     "§6.3 (asset names); §6.4 (graph classes and IRIs); §14.3 (keep in step)",
     "Ontology <https://www.insperity.com/ontology/delivery-roadmap/>; data <https://www.insperity.com/resource/delivery-roadmap/semantic-architecture-roadmap/>; export then import gives the same store (152 deliverables, 54 register items, 3,276 data triples).",
     ["P-04"], [], ["roadmap.ttl, roadmap-ontology.ttl, roadmap-data.ttl", "ttl.js in the roadmap page"], "Implemented", "CR-02; CR-03", []),
    ("REQ-PLM-05", "Delivery portfolio", "The roadmap page reads and writes GraphDB",
     "When GraphDB is available, the roadmap page shall load the roadmap graph from it and write each change back within seconds, without changing GraphDB's own settings; without GraphDB it shall keep working from the Turtle file.",
     "The desktop holds the SKL in GraphDB; the roadmap must be maintained there, not in a copy.",
     "§6.4; §8.1 (repositories and topology)",
     "serve.py serves the page and passes /graphdb/ to GraphDB; the page shows 'Saved to GraphDB' after each change; reload from GraphDB returns the same deliverables.",
     ["P-05"], [], ["~/Claude/semantic-architecture-roadmap/serve.py and index.html"], "Implemented", "CR-02", ["REQ-PLM-04"]),
    ("REQ-PLM-06", "Delivery portfolio", "Every load is recorded in the change log",
     "Every load or regeneration of the roadmap, registry, coupling or impact graphs shall add a PROV-O change record to <https://www.insperity.com/graph/change-log>, in the shape of the existing ingestion records.",
     "Lineage of the graphs themselves, alongside the lineage of decisions.",
     "§6.4 (change records); §14.2 (amendment steps)",
     "A ChangeRecord with prov:Activity, dcterms:ProvenanceStatement, label, description, creator, start and end time, used and generated graphs.",
     ["P-05", "P-12", "P-13"], [], ["graph/change-log in value-kb"], "Implemented", "", []),
    ("REQ-REG-01", "Registry and roadmap", "Deliverables are classified by what they build",
     "Each build deliverable shall be classified by what it builds: SKL content (ontologies, vocabularies, lexicons, shapes, rules, calculations, mappings), microservices and platform, agents, or governance and operations (nothing to build).",
     "A delivery plan is only useful to builders when it says which components and SKL releases each deliverable produces.",
     "§9.1 (the services); §10.1 (right home by layer); §11.3 (agents); §17.3 (ten services)",
     "About 31 SKL, 44 microservice and platform, 21 agent and 56 governance or operations deliverables; the classification is recorded in the registry-to-roadmap spreadsheet.",
     ["P-06", "P-08"], [], ["Agent registry to roadmap mapping (Claude Sheet)"], "Implemented", "", []),
    ("REQ-REG-02", "Registry and roadmap", "Registry entries name the deliverables that build them",
     "Each Agent Registry entry shall name the roadmap deliverables that build it, and the registry graph in GraphDB shall link each entry to those deliverables (rm:builtBy) and to the gate its build phase stands for (rm:plannedAtGate). The registry owns these links.",
     "Without the links, a slip in the roadmap cannot be seen on the components, and a component's phase cannot be checked against the roadmap.",
     "§9.1; §13.2; §16.24",
     "78 entries carry a 'Built by roadmap deliverables' field; the registry graph has 104 builtBy links; an entry with a 'Later' phase has no planned gate.",
     ["P-07", "P-11", "P-12"], LINKED, ["registry/catalog.json (deliverables field)", "agent-registry graph in value-kb"], "Implemented", "CR-02", ["REQ-SYNC-01"]),
    ("REQ-REG-03", "Registry and roadmap", "Components planned later than the roadmap needs them are flagged",
     "The portfolio shall show every registry component whose planned gate falls after the earliest gate of a deliverable that builds it, and every component no deliverable builds.",
     "The registry's phases came from the inbound roadmap and never included the MVP1 carve-out.",
     "§13.2; §16.24 (MVP1 calendar)",
     "Saved GraphDB query 'Roadmap: components planned later than needed' returns 20 components (18 marked Later but needed by M3 or M1; 2 needed at G1 but planned for G2); 'registry components no deliverable builds' returns 15.",
     ["P-07", "P-11"], [], ["Saved queries in the GraphDB Workbench"], "Implemented", "", ["REQ-REG-02"]),
    ("REQ-REG-04", "Registry and roadmap", "The SUDA engine is a platform foundation: holon-runtime",
     "The SUDA engine shall be registered as one platform foundation, holon-runtime: a deterministic loop that runs any holon through Sense, Understand, Decide and Act from a step table, calls evaluate-decision at every gate, applies budgets and LOOP re-entry, combines verdicts so the most severe wins, and keeps the state envelope and the session. The work of each phase is done by existing registry components, on which it depends.",
     "The reference engine was being read as a new orchestration service; v7.1 describes it as one loop whose gates are judged outside it and whose phases are staffed by existing agents and services.",
     "§16.3 (SUDA holon contract); §16.4 (levels); §16.9 (agents and services); §16.12 (reference engine); §16.13 (hosting and invocation)",
     "holon-runtime exists (type foundation, group Common, code HR) with 23 dependencies and guardrails for determinism, outside gate evaluation, budgets, verdict order, narrowing and one-stimulus-one-verdict-one-trace; it is built by CD-ENG.1, CD-ENG.2 and H-1.1.",
     ["P-09", "P-10"], ["holon-runtime"], ["registry entry holon-runtime", "SUDA phases sheet"], "Implemented", "CR-04", ["REQ-REG-05"]),
    ("REQ-REG-05", "Registry and roadmap", "Orchestration has one boundary",
     "holon-runtime shall own phase order, budgets and verdicts and never decide content; outbound-orchestration-agent shall decide only inside the Decide phase (answer, ask one clarifying question, or call a decision); route-query shall return the domain holons as the plan and never run them.",
     "Three components could otherwise each be built as an orchestrator.",
     "§16.7 (two-axis routing); §16.12; §11.3",
     "The boundary is a guardrail on all three entries and a rule in outbound-orchestration-agent's system prompt (spec revision 2).",
     ["P-09", "P-10"], ["holon-runtime", "outbound-orchestration-agent", "route-query"], ["registry entries holon-runtime, outbound-orchestration-agent (r2), route-query (r2)"], "Implemented", "CR-04", ["REQ-REG-04"]),
    ("REQ-REG-06", "Registry and roadmap", "Components the roadmap builds are added to the registry",
     "The registry shall gain the components that roadmap deliverables build but the registry lacks: the eight invocation services, decision-api, the Persona service, dialogue state, the measure harness, the run-time issue queue, the release-train broker, Teams and Copilot session surfaces, the decision-holon micro-agents, and the DMN rules and calculations as SSOT calculation entries; and the agents v7.1 §11.3 names but neither list holds (compliance monitoring, ontology alignment, rule projection).",
     "18 build deliverables build no registry component, so their work cannot be built, tested or traced by the Virtual Team.",
     "§16.13 (invocation services); §10.3 (Decision API); §17.3 (ten services); §11.3 (eight agents)",
     "The query 'build deliverables that build no registry component' returns none, or only deliverables a person has marked as not building a component.",
     ["P-07"], [], [], "Proposed", "CR-07", ["REQ-REG-02"]),
    ("REQ-SYNC-01", "Portfolio sync", "Each system writes only its own graph",
     "The roadmap page shall write only the roadmap graph, the KE Workbench only the SSOT Rules Map graph, and the KE Virtual Team only the registry graph, which it shall rewrite on every registry change; the coupling and impact graphs are derived and written only by the KE Virtual Team.",
     "One owner per graph keeps every fact traceable to the system that asserted it and prevents two writers overwriting each other.",
     "§9.1 (the five service rules); §6.4",
     "A registry edit appears in the registry graph within seconds of saving; no system writes another's graph.",
     ["P-13"], [], ["ke_fabric/graphsync.py", "registry/graphdb.json"], "Implemented", "CR-02", []),
    ("REQ-SYNC-02", "Portfolio sync", "A slip is flagged everywhere it reaches",
     "A deliverable whose forecast is later than its baseline shall be flagged on the registry components it builds, on the run-time SSOT items those components apply or enforce, on its roadmap package and track, and on enterprise services reached through approved holon links. Flags shall never change another system's dates or phases.",
     "Slippage recorded in the PLM must be visible across the portfolios without one system overriding another.",
     "§9.4 (operations extensions: triage, simulation); §17.6 (notify, then pull)",
     "The impact graph holds one rm:impact per cause and target; the registry shows ⚑ on affected entries and the roadmap page lists the impact per deliverable; each new slip adds a change-log record.",
     ["P-13"], [], ["impact graph in value-kb", "Agent Registry: Roadmap & SSOT tab", "roadmap page: Impact across portfolios"], "Implemented", "CR-05", ["REQ-SYNC-01"]),
    ("REQ-SSOT-01", "SSOT couplings", "SSOT items carry their binding time and their couplings",
     "Every rule, constraint and calculation in the SSOT Rules Map shall be typed in GraphDB with its binding time (design-time, run-time or both, from its lifecycle stage) and linked to the Rules Map consumers that apply, enforce, read, compute or publish it.",
     "Rules, constraints, logic and calculations guide behaviour at build time, at run time, or both; the coupling decides what a change or a slip affects.",
     "§10.1 (right home by layer; C, R, K, L item types); §10.2 (governance pipeline); §16.14 (trigger rules)",
     "351 items typed (250 rules, 51 constraints, 50 calculations); 856 consumer-item links in five modes; lifecycle stages Run and Run-Time map to run-time, Discover to Deliver and Design-Time to design-time, mixed stages to both.",
     ["P-13"], [], ["ssot-couplings graph in value-kb", "graphsync.couplings_ttl"], "Implemented", "CR-06", []),
    ("REQ-SSOT-02", "SSOT couplings", "Design-time inputs are released before the build that uses them",
     "A design-time SSOT item coupled to a component shall be released (status Register or Released) before a deliverable that builds that component is due; an unreleased one shall be flagged once the build is within the readiness horizon (default four weeks).",
     "Design-time rules guide how a component is built; building on an unreleased rule bakes in a draft.",
     "§10.2 (version declaration, CI); §14.4",
     "The impact graph carries 'design input not released' flags; each new one adds a change-log line.",
     ["P-13"], [], ["graphsync.compute_impact"], "Implemented", "CR-06", ["REQ-SSOT-01"]),
    ("REQ-SSOT-03", "SSOT couplings", "A changed SSOT item flags what must be re-tested",
     "When an SSOT item's content changes, the components coupled to it and the deliverables that build them shall be flagged for re-test for 30 days.",
     "A rule changed in one place and not re-tested where it is enforced is the silent drift v7.1 sets out to prevent.",
     "§10.2; §10.3 (drift becomes a build failure); §17.6 (skl.rule.changed)",
     "A content hash per item is compared between runs; a change produces 'SSOT change' flags on components and deliverables and a change-log line.",
     ["P-13"], [], ["graphsync.compute_impact"], "Implemented", "CR-05", ["REQ-SSOT-01"]),
    ("REQ-SSOT-04", "SSOT couplings", "Rules Map consumers match registry components only when a person approves",
     "The Rules Map's own consumers (MS-01 to MS-25, AG-01 to AG-38) shall be matched to Agent Registry components through a reviewed crosswalk; only approved matches couple SSOT items to registry components.",
     "The Rules Map and the registry name components differently; machines propose and people decide.",
     "§11.3 (no agent approves an action); §9.4 (review screens)",
     "63 rows proposed (41 with a match, 22 with none, which are registry gaps); approve, edit and reject in the Agent Registry's Portfolio sync section.",
     ["P-13"], [], ["registry/ssot_consumers.json", "Agent Registry: 05 · Portfolio sync"], "Implemented", "CR-07", ["REQ-REG-06"]),
    ("REQ-SSOT-05", "SSOT couplings", "SSOT holons reach enterprise services only through approved links",
     "SSOT holons shall be linked to enterprise service domains only by approved links; only approved links carry run-time impact to the enterprise services in those domains.",
     "Enterprise services carry no structural link to rules or components today.",
     "§5 (holonic structure); §5.2 (four governance domains)",
     "Client Relationship holon proposed for the customer care, pricing, partner and channel, and marketing domains; the other holons wait for services to exist in GraphDB.",
     ["P-13"], [], ["registry/service_domains.json"], "Implemented", "CR-10", []),
    ("REQ-LIN-01", "Lineage", "Every registry change traces to an approved requirement",
     "Design Intake shall take requirement documents as well as design documents; approving a requirement shall stamp its ID, document version and anchor on each registry entry it names, and every spec edit shall record the requirement it carries out (or be logged as having none).",
     "The registry is a source of record; a change without a requirement has no justification and no lineage.",
     "§14.2 (amendment steps); §14.4 (record facts with their source; mark inferred as proposed)",
     "Design Intake has a 'requirement' kind; approved requirements appear on each entry's Requirements & roadmap tab; spec history shows 'under REQ-…' or 'no requirement named'; the registry graph links entries to requirements (rm:justifiedBy).",
     ["P-14"], [], ["ke_fabric/intake.py (requirement kind)", "ke_fabric/registry.py (requirements, change_requirement)", "tools/design-intake.js", "tools/agent-registry.js"], "Implemented", "CR-08", []),
    ("REQ-LIN-02", "Lineage", "Requirements rest on the Semantic Architecture; gaps become change requests",
     "Every requirement shall name the section(s) of the Semantic Architecture it rests on; where the architecture does not cover it, a change request for the next version shall be raised and named on the requirement.",
     "The Semantic Architecture is the master (v7.1 §14.3): the ecosystem's tools follow it, not the other way round.",
     "§1 (versioning rules); §14.1 (change classes); §14.2; §14.3",
     "This document anchors every requirement; CR-01 to CR-10 are held in 'Semantic Architecture v7.1 — Change Requests for v7.2' and loaded into Design Intake.",
     ["P-14"], [], [CR_DOC], "Implemented", "CR-08", ["REQ-LIN-01"]),
    ("REQ-LIN-03", "Lineage", "The KE Virtual Team Workbench is versioned like the KE Workbench",
     "Each change to the KE Virtual Team Workbench shall be released with a version, release notes and a manifest that pins every prompt, entry, document and Design Intake decision; the superseded copies of changed files shall be kept in legacy/<previous version>/; the release shall be committed and tagged vt-v<version> in the Knowledge-Engineering repository.",
     "The ecosystem evolves together; a tool change that is not released cannot be traced or rolled back.",
     "§1 (versioning rules); §14.3 (keep in step)",
     "Release 2.3.0 records the GraphDB sync and requirements lineage; legacy/2.2.0/ holds the four files it replaced; the commit and tag are made from the Releases tool.",
     ["P-14"], [], ["releases/2.3.0/manifest.json", "legacy/2.2.0/", "RELEASE_NOTES.md"], "In progress", "CR-08", []),
    ("REQ-LIN-04", "Lineage", "The KE Virtual Team design is kept in step",
     "The KE Virtual Team — Design document shall describe the portfolio sync, the requirements lineage and the versioning rule, as a new version in the Document Library.",
     "The architecture of the Virtual Team Workbench is part of the ecosystem's record.",
     "§14.3",
     "KE Virtual Team — Design version 3 in the Document Library, with sections on portfolio sync and requirements lineage.",
     ["P-14"], [], ["docs/ke-virtual-team-design v3"], "Implemented", "CR-08", ["REQ-LIN-03"]),
]

# id, section, class, title, today, change, requirements, decision
CRS = [
    ("CR-01", "§13.2, §16.24", "Minor (settles D21, D22)", "Move the HR 360 MVP1 calendar to a 1 February 2027 start",
     "MVP1 runs 2 Nov 2026 to 22 Jan 2027 with M1 13 Nov, M2 11 Dec, M3 1 Jan, M4 22 Jan; D21 and D22 open.",
     "MVP1 starts 1 Feb 2027 and is the baseline for the larger roadmap; M1 12 Feb, M2 12 Mar, M3 2 Apr, M4 23 Apr 2027; G0 to G3 unchanged; F1 to F4 and decision holons follow M4. Record D21 and D22 as decided.",
     ["REQ-PLM-02"], "D21, D22 → Decided"),
    ("CR-02", "§13 (new 13.6); §6.4", "Minor", "Delivery portfolio held in the SKL",
     "§13 lists phases, gates, decisions and risks as text; no graph holds the delivery plan or its links to components.",
     "Add 13.6: the roadmap, the Agent Registry, the SSOT couplings and the impact flags are graphs in the SKL; the delivery roadmap ontology (rm:) names deliverables, packages, tracks, gates, components, SSOT items and impact; one system writes each graph (D59).",
     ["REQ-PLM-04", "REQ-PLM-05", "REQ-REG-02", "REQ-SYNC-01"], "D59 (new, Proposed): one writer per graph"),
    ("CR-03", "§6.3, §6.4, §8.1", "Revision, or Minor if the standard changes", "Reconcile the naming standard with what is deployed",
     "Asset URIs end in <type>-<tier>-<name>; repositories are skl-core-domain, skl-lexicons, skl-extensions, skl-tenant-….",
     "The deployed SKL uses https://www.insperity.com/ontology/<name>/ and /resource/<name>/ and one repository, value-kb. Either record these as the standard's form for the current stage, or plan the move; decide in D61.",
     ["REQ-PLM-04"], "D61 (new, Open): naming form and repository topology in use"),
    ("CR-04", "§16.12, §16.13, §11.3", "Minor", "Name the reference engine as the holon-runtime foundation",
     "16.12 describes the reference engine as one loop with handlers; it is not named as a component, and its boundary with the orchestration agent and routing is implicit.",
     "Name it holon-runtime, a platform foundation; list the components that do each phase's work; state the boundary: the runtime owns order, budgets and verdicts; outbound-orchestration-agent decides inside Decide; route-query returns the plan.",
     ["REQ-REG-04", "REQ-REG-05"], ""),
    ("CR-05", "§9.4; §17.6", "Minor", "Add portfolio sync and impact to the operations extensions",
     "9.4 lists review screens, provisioning, dashboards, triage and simulation; nothing carries a slip or an SSOT change across portfolios.",
     "Add 'Portfolio sync and impact': flags slips, SSOT changes and unreleased design-time inputs on registry components, SSOT items, roadmap packages and tracks, and enterprise services; flags only, recorded in the change log; candidates for skl.* events in 17.6.",
     ["REQ-SYNC-02", "REQ-SSOT-03"], ""),
    ("CR-06", "§10.1, §10.2", "Minor", "Binding time of SSOT items",
     "10.1 places constraints, rules and computation by layer; binding time is not a governed attribute and the Rules Map's lifecycle values are mixed.",
     "Make binding time (design-time, run-time, both) a governed attribute of every SSOT item, derived from a normalised lifecycle; design-time items must be released before the build that uses them; run-time items are enforceable only once their component is live.",
     ["REQ-SSOT-01", "REQ-SSOT-02"], ""),
    ("CR-07", "§11.3, §9.1, Addendum A.1", "Minor", "One component list, with a governed crosswalk",
     "11.3 names eight agents; the Agent Registry holds 93 components; the SSOT Rules Map names 63 consumers of its own.",
     "The Agent Registry is canonical; the Rules Map's consumers are matched to it through an approved crosswalk; 11.3 and A.1 list the registry's components or point to it; add the components the roadmap builds and the registry lacks (REQ-REG-06).",
     ["REQ-REG-06", "REQ-SSOT-04"], ""),
    ("CR-08", "§14.2, §14.3", "Minor", "Requirements lineage and keeping the tools in step",
     "14.2 covers amending this document; 14.3 keeps the Walkthrough, Explorer and companion standards in step. Neither covers the registry, the SSOT pre-load or the KE Virtual Team Workbench.",
     "Every change to the registry, the SSOT pre-load or the roadmap traces to an approved requirement in Design Intake that names its section of this document; a gap raises a change request; the KE Virtual Team Workbench and its design document are released and kept in step like the KE Workbench (D60).",
     ["REQ-LIN-01", "REQ-LIN-02", "REQ-LIN-03", "REQ-LIN-04"], "D60 (new, Proposed): requirements lineage for registry changes"),
    ("CR-09", "§13.2", "Revision", "Record the programme start used for week numbering",
     "13.2 assumes a 9 November 2026 start for the pilot.",
     "State the start used by the roadmap (programme week 1 = 23 Nov 2026) and that it is unconfirmed until the council confirms it.",
     ["REQ-PLM-02"], ""),
    ("CR-10", "§5, §5.2", "Minor", "Holons and enterprise service domains",
     "Holons and governance domains are defined; enterprise services in GraphDB carry no link to holons, rules or components.",
     "Define how an SSOT holon maps to enterprise service domains, and who approves the link, so run-time impact can reach enterprise services.",
     ["REQ-SSOT-05"], ""),
]


def _md_requirements() -> str:
    out = [f"# {REQ_DOC}", "",
           "**Status:** draft · **Owner:** Jeffrey Wallk · **Date:** 10 December 2026 · **Anchored in:** Semantic Architecture v7.1 (6 Dec 2026)", "",
           "## 1. Purpose", "",
           "These requirements are the source of record for the changes made on 9 and 10 December 2026 to the Semantic Architecture Roadmap, the KE Virtual Team Agent Registry, the SSOT couplings in GraphDB and the KE Virtual Team Workbench. They were written after the changes, from the conversation in which they were asked for, so that each change can be traced to a requirement, each requirement to the person's request, and each requirement to the section of Semantic Architecture v7.1 it rests on.",
           "", "Where v7.1 does not yet cover a requirement, the requirement names a change request (CR) for v7.2, held in *" + CR_DOC + "*. Updating the architecture is the next step; v7.1 remains the anchor until then.", "",
           "Loaded into Design Intake, each requirement is a proposal until a person approves it. Approving one stamps it on the registry entries it names, which become traceable to it.", "",
           "## 2. Requirements", ""]
    area = None
    for (rid, ar, name, st, why, anchor, acc, prompts, affects, arts, status, cr, rel) in REQS:
        if ar != area:
            area = ar
            out += [f"### {ar}", ""]
        out += [f"#### {rid} {name}", "", f"**Requirement.** {st}", "", f"**Rationale.** {why}", "",
                f"**Anchored in v7.1.** {anchor}", "", f"**Acceptance.** {acc}", "",
                f"**Origin.** {', '.join(prompts)} (see section 3).", ""]
        if affects:
            out += [f"**Registry entries it justifies ({len(affects)}).** {', '.join(affects)}", ""]
        if arts:
            out += [f"**Implemented in.** {'; '.join(arts)}", ""]
        out += [f"**Status.** {status}" + (f" · **Change request.** {cr}" if cr else "") + (f" · **Related.** {', '.join(rel)}" if rel else ""), ""]
    out += ["## 3. Origin: the requests that led to the changes", "",
            "| Ref | When | The request, in the person's words | Notes | Requirements |", "|---|---|---|---|---|"]
    for pid, (when, words, note) in PROMPTS.items():
        reqs = [r[0] for r in REQS if pid in r[7]]
        out.append(f"| {pid} | {when} | “{words}” | {note} | {', '.join(reqs) or '—'} |")
    out += ["", "## 4. Registry changes and their requirements", "",
            "| Change to the Agent Registry | Date | Requirement |", "|---|---|---|",
            "| holon-runtime added (platform foundation, 23 dependencies, guardrails) | 10 Dec 2026 07:50 | REQ-REG-04, REQ-REG-05 |",
            "| outbound-orchestration-agent: boundary guardrail and system-prompt rule (spec r2) | 10 Dec 2026 07:50 | REQ-REG-05 |",
            "| route-query: boundary guardrail (spec r2) | 10 Dec 2026 07:50 | REQ-REG-05 |",
            "| 78 entries: 'Built by roadmap deliverables' filled from the mapping | when the 2.3.0 server first starts | REQ-REG-02 |",
            "| Registry graph written to GraphDB on every change | from 2.3.0 | REQ-SYNC-01 |",
            "| Requirements stamped on entries; spec edits name their requirement | from 2.3.0 | REQ-LIN-01 |", "",
            "## 5. Traceability to Semantic Architecture v7.1", "",
            "| Requirement | v7.1 sections | Change request |", "|---|---|---|"]
    out += [f"| {r[0]} | {r[5]} | {r[11] or '—'} |" for r in REQS]
    return "\n".join(out) + "\n"


def _md_change_requests() -> str:
    out = [f"# {CR_DOC}", "",
           "**Status:** draft, for the council · **Owner:** Jeffrey Wallk · **Date:** 10 December 2026", "",
           "These change requests follow v7.1 §14.2: each names the section it touches, its change class (§14.1), what v7.1 says today, the change proposed, the requirements that need it, and any decision for the register in §13.3. None is applied yet; v7.2 is the next step.", "",
           "| CR | Section | Class | Change | Requirements | Decision |", "|---|---|---|---|---|---|"]
    out += [f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {', '.join(c[6])} | {c[7] or '—'} |" for c in CRS]
    out.append("")
    for c in CRS:
        out += [f"## {c[0]} {c[3]}", "", f"**Section.** {c[1]} · **Class.** {c[2]}", "", f"**v7.1 today.** {c[4]}", "",
                f"**Proposed for v7.2.** {c[5]}", "", f"**Needed by.** {', '.join(c[6])}" + (f" · **Decision.** {c[7]}" if c[7] else ""), ""]
    return "\n".join(out) + "\n"


def requirement_items() -> list[dict]:
    items = []
    for (rid, ar, name, st, why, anchor, acc, prompts, affects, arts, status, cr, rel) in REQS:
        origin = " | ".join(f"{p} {PROMPTS[p][0]}: “{PROMPTS[p][1]}”" + (f" {PROMPTS[p][2]}" if PROMPTS[p][2] else "") for p in prompts)
        items.append({"key": rid.lower(), "kind": "requirement", "ref": rid, "name": name, "stage": "common",
                      "description": st, "statement": st, "rationale": why, "anchor": f"{ANCHOR_DOC} {anchor}",
                      "acceptance": acc, "affects": affects, "origin": origin, "priority": "Must",
                      "req_status": status, "artifacts": arts, "change_request": cr, "related": rel,
                      "source_ref": f"§2 {ar}", "confidence": 1.0})
    return items


def change_request_items() -> list[dict]:
    return [{"key": c[0].lower(), "kind": "requirement", "ref": c[0], "name": c[3], "stage": "common",
             "description": c[5], "statement": c[5], "rationale": c[4], "anchor": f"{ANCHOR_DOC} {c[1]}",
             "acceptance": "Applied in Semantic Architecture v7.2 and approved by the council.",
             "affects": [], "origin": "Raised from " + ", ".join(c[6]), "priority": c[2], "req_status": "Proposed",
             "artifacts": [], "change_request": c[0], "related": c[6], "source_ref": c[0], "confidence": 1.0}
            for c in CRS]


def write_docs(folder: Path = HERE) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    a = folder / "SKL_Delivery_Portfolio_Registry_SSOT_Lineage_Requirements_v1.0.md"
    b = folder / "Semantic_Architecture_v7.1_Change_Requests_for_v7.2.md"
    a.write_text(_md_requirements(), encoding="utf-8")
    b.write_text(_md_change_requests(), encoding="utf-8")
    return {"requirements": a, "change_requests": b}


# (file, title, category, summary, extraction)
def docs() -> list[tuple]:
    paths = write_docs()
    return [
        (paths["requirements"], REQ_DOC, "Requirements",
         "Requirements of 9 and 10 Dec 2026 for the Semantic Architecture Roadmap, registry-to-roadmap links, holon-runtime, the GraphDB portfolio sync, SSOT couplings and requirements lineage; each anchored in Semantic Architecture v7.1, with the requests they came from.",
         lambda: {"summary": f"{len(REQS)} requirements anchored in Semantic Architecture v7.1, with their origin, acceptance criteria and the registry entries they justify.",
                  "items": requirement_items()}),
        (paths["change_requests"], CR_DOC, "Architecture",
         "Ten change requests for Semantic Architecture v7.2 raised by the December 2026 requirements: MVP1 calendar, delivery portfolio in the SKL, naming, holon-runtime, portfolio sync, SSOT binding time, one component list, requirements lineage, programme start, holons and services.",
         lambda: {"summary": f"{len(CRS)} change requests for v7.2, each with its section, class, proposed change and the requirements that need it.",
                  "items": change_request_items()}),
    ]
