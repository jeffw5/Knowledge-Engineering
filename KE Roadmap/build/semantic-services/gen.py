"""Fill the plan and component tables of the four Semantic Services solution architectures.

The delivery-plan tables are what KE Roadmap's project intake reads (intake.parse_plan), so the document is the
program's single source: reload from source rebuilds the program from it.

Usage: python3 gen.py <catalog.json> <md dir>   → replaces {{PLAN}} and {{COMPONENTS}} in each *.src.md, writes *.md
"""
import json
import re
import sys
from pathlib import Path

CAT = json.loads(Path(sys.argv[1]).read_text())["entries"]
MD = Path(sys.argv[2])
TIER = {"ss-inbound": "Inbound", "ss-processing": "Processing", "ss-outbound": "Outbound", "ss-common": "Common"}

B = "skl-services-baseline"
P = {}

# --------------------------------------------------------------------------- Inbound
P["inbound"] = dict(
    record=[("Program ID", "inbound-semantic-services"), ("Name", "Inbound Semantic Services"),
            ("Short name", "Inbound"), ("Folder", "Inbound Semantic Services"),
            ("Definition", "The governed front door of the SKL: any asset from any channel landed per tenant, screened, described in its own named graph and announced with a catalog event."),
            ("Requested start", "2026-11-23 (Phase 0 start in the Implementation Roadmap)"), ("Queue priority", "15"),
            ("Planned pauses", "2026-12-21 to 2027-01-03"), ("Starts after", "none")],
    tracks=[("EF", "Event framework", "Platform engineering"), ("SF", "Service framework and microservices", "Semantic engineers"),
            ("AG", "Agents and LLM strategy", "Semantic engineers with data and NLP engineers"),
            ("CS", "Connectors and stores", "Data and NLP engineers"), ("SE", "Sessions", "Semantic architect"),
            ("LL", "Learning loops", "Semantic architect with stewards"),
            ("GV", "Governance, security and measurement", "Ops review lead with security"),
            ("OP", "Operations and deployment", "Platform operator")],
    phases=[("PH0", "Foundations", "Contracts published; frameworks running in memory; one route stepped end to end"),
            ("PH1", "Pilot routes", "Both inbound routes live for the four pilot sources on the production broker; screening red-teamed; sessions in pilot mode"),
            ("PH2", "Normative routes and Loop 1", "Rules, constraints, calcs, reports and metrics routes; release-triggered re-ingestion live; provider swap proven"),
            ("PH3", "Operational routes and scale", "Remaining routes; second tenant from the playbook; loops 2 and 3 in shadow; runbooks drilled"),
            ("PH4", "Learning live (Proposed)", "Loops 2 and 3 live; further surfaces and adapters")],
    gates=[("G0", "Contracts", "Inbound contracts and topics published; route-plan format (D32) and capture-session (D34) decided; a stepped run of all twelve steps with a replay that reproduces the same events", "21 Dec 2026"),
           ("G1", "Pilot routes live", "Both inbound routes running for all four pilot sources with provenance on every record; zero personal-data leaks in the red team; zero customer-driven triples in the core; IN-G1 to IN-G5 passing", "8 Mar 2027"),
           ("G2", "Normative routes and Loop 1", "Re-ingestion chains reach a fixpoint within the depth limit; provider swap with no change to agent code; contract tests green for the publish route's inputs", "3 May 2027"),
           ("G3", "Second customer and scale", "Second customer onboarded with no change to the core; scale test passed; runbooks drilled", "24 May 2027"),
           ("G4", "Phase 4 review", "Loops 2 and 3 live after approved shadow results; release lag and route-plan reuse reported per domain", "Aug 2027")],
    dels=[
        ("IN-0.1", "Topic catalog, CloudEvents envelope, schema registry and route-plan schema with validator (D32)", "PH0", "EF", "G0", 1, "", "Platform engineering", "schema-registry, event-backbone, route-plan-registry"),
        ("IN-0.2", "BaseEventBus and InMemoryEventBus with step_next, replay and dead-letter", "PH0", "EF", "G0", 1, "IN-0.1", "Platform engineering", "event-backbone"),
        ("IN-0.3", "BaseMicroservice with idempotency, retries and decide-access stub; track-request on the in-memory log", "PH0", "SF", "G0", 1, "IN-0.1", "Semantic engineers", "microservice-base, track-request, decide-access"),
        ("IN-0.4", "BaseAgent with allowed actions, escalation and decision log; evaluate-decision stub", "PH0", "AG", "G0", 1, "IN-0.2, IN-0.3", "Semantic engineers", "agent-base, evaluate-decision"),
        ("IN-0.5", "BaseLLMProvider with RecordedProvider and a Claude adapter in sandbox (D40)", "PH0", "AG", "G0", 1, "IN-0.3", "Semantic engineers", "llm-gateway"),
        ("IN-0.6", "Policy-document route stepped end to end on synthetic files; capture-session contract; contracts published", "PH0", "SF", "G0", 1, "IN-0.4, IN-0.5", "Semantic architect", "receive-request, capture-session"),
        ("IN-1.1", "Broker adapter and status store in test and stage (D39); same suite green on both transports", "PH1", "EF", "G1", 4, "IN-0.6", "Platform engineering", "event-backbone"),
        ("IN-1.2", "The twelve inbound microservices and screen-asset on the base classes", "PH1", "SF", "G1", 5, "IN-0.6", "Semantic engineers", "locate-asset, access-asset, extract-asset, screen-asset, profile-asset, transform-asset, validate-graph, package-graph, load-graph, register-asset, send-notification"),
        ("IN-1.3", "Connectors: upload and file share, content management export, data feeds (file, SFTP, API), section-aware handbooks", "PH1", "CS", "G1", 4, "IN-0.6", "Data and NLP engineers", "extract-asset"),
        ("IN-1.4", "Stores: per-tenant landing, staging with claim check, asset named graphs, catalog, provenance graph", "PH1", "CS", "G1", 3, "IN-0.6", "Data and NLP engineers", "load-graph, register-asset"),
        ("IN-1.5", "The six inbound agents in production form, each with allowed actions, threshold and escalation; models through the gateway", "PH1", "AG", "G1", 3, "IN-1.2", "Semantic engineers", "inbound-orchestration-agent, governance-agent, validation-agent, mapping-agent, exception-agent, resilience-agent"),
        ("IN-1.6", "FastAPI facade for receive-request; capture-session in pilot mode with every label sent to a steward", "PH1", "SE", "G1", 3, "IN-1.2", "Semantic architect", "receive-request, capture-session"),
        ("IN-1.7", "Red-team set for screening run against screen-asset", "PH1", "GV", "G1", 2, "IN-1.2", "Ops review lead with security", "screen-asset"),
        ("IN-1.8", "Pilot routes running for the four pilot sources with provenance; gates IN-G1 to IN-G5", "PH1", "SF", "G1", 1, "IN-1.1, IN-1.3, IN-1.4, IN-1.5, IN-1.6, IN-1.7", "Semantic architect", "record-usage"),
        ("IN-2.1", "Routes for rules, constraints, calcs, reports and metrics, handing off to the SSOT pipeline and metric definitions", "PH2", "SF", "G2", 5, "IN-1.8", "Semantic engineers", ""),
        ("IN-2.2", "Loop 1: impact-agent integration and the release-triggered re-ingestion route, dry-run by replay before the broker", "PH2", "LL", "G2", 6, "IN-1.8", "Semantic architect with stewards", "impact-agent"),
        ("IN-2.3", "evaluate-decision live for every inbound agent decision", "PH2", "GV", "G2", 4, "IN-1.8", "Ops review lead with security", "evaluate-decision"),
        ("IN-2.4", "Provider swap: Snowflake Cortex adapter for the mapping-agent compared with Claude on the golden set (D41)", "PH2", "AG", "G2", 3, "IN-2.3", "Semantic engineers", "llm-gateway, mapping-agent"),
        ("IN-2.5", "Phase 2 exit: re-ingestion fixpoint, provider swap and publish-route contract tests", "PH2", "GV", "G2", 1, "IN-2.1, IN-2.2, IN-2.4", "Ops review lead with security", ""),
        ("IN-3.1", "Routes for systems, technical assets, services, processes, personas and media; speech-to-text and OCR adapters", "PH3", "SF", "G3", 5, "IN-2.3", "Semantic engineers", ""),
        ("IN-3.2", "Production scaling: consumer groups, auto-scaling, partitioning by source; scale test", "PH3", "OP", "G3", 4, "IN-2.3", "Platform operator", ""),
        ("IN-3.3", "Loops 2 and 3 in shadow: approved mappings and route plans reused; feedback to the learning-agent", "PH3", "LL", "G3", 4, "IN-2.2", "Semantic architect with stewards", "learning-agent"),
        ("IN-3.4", "Copilot adapter for sessions started from Teams or Copilot, if that surface is chosen", "PH3", "SE", "G3", 3, "IN-2.3", "Semantic architect", "capture-session"),
        ("IN-3.5", "Second customer onboarded from the playbook (bulk onboarding mode)", "PH3", "CS", "G3", 2, "IN-3.1", "Data and NLP engineers", ""),
        ("IN-3.6", "Runbooks for failed ingests, quarantines and broker failover drilled", "PH3", "OP", "G3", 2, "IN-3.2", "Platform operator", ""),
        ("IN-4.1", "Loops 2 and 3 live after shadow results are approved; learning pause and budgets enforced", "PH4", "LL", "G4", 6, "IN-3.3, IN-3.5", "Semantic architect with stewards", "learning-agent"),
        ("IN-4.2", "Further session surfaces and model adapters through the same interfaces", "PH4", "SE", "G4", 6, "IN-3.5", "Semantic architect", ""),
        ("IN-4.3", "Release lag and route-plan reuse measures reported per domain", "PH4", "GV", "G4", 8, "IN-4.1", "Ops review lead with security", "")],
    links=[("same-gate", "gate:G0", f"{B}:gate:G0", "Both plans close at G0, 21 Dec 2026"),
           ("same-gate", "gate:G1", f"{B}:gate:G1", "Both plans close at G1, 8 Mar 2027"),
           ("same-gate", "gate:G2", f"{B}:gate:G2", "Both plans close at G2, 3 May 2027"),
           ("same-gate", "gate:G3", f"{B}:gate:G3", "Both plans close at G3, 24 May 2027"),
           ("same-work", "deliverable:IN-0.1", f"{B}:deliverable:W3-01", "Inbound contract and source register"),
           ("same-work", "deliverable:IN-1.4", f"{B}:deliverable:W3-02", "Landing zone and tenant-tagged raw store"),
           ("same-work", "deliverable:IN-1.3", f"{B}:deliverable:W3-04", "Handbook connector"),
           ("same-work", "deliverable:IN-1.3", f"{B}:deliverable:W3-05", "Customer-documentation connector"),
           ("same-work", "deliverable:IN-1.3", f"{B}:deliverable:W3-06", "Content management system connector"),
           ("same-work", "deliverable:IN-1.3", f"{B}:deliverable:W3-07", "Customer data-feed connector"),
           ("same-work", "deliverable:IN-1.7", f"{B}:deliverable:W3-08", "Screening before processing, fails closed"),
           ("same-work", "deliverable:IN-1.8", f"{B}:deliverable:W3-09", "Inbound pilot for all four source types"),
           ("same-work", "deliverable:IN-3.5", f"{B}:deliverable:W7-06", "Customer 2 onboarded with the playbook"),
           ("same-work", "deliverable:IN-3.6", f"{B}:deliverable:W7-05", "Runbooks and on-call"),
           ("same-work", "deliverable:IN-1.2", "mvp1:deliverable:03.3", "MVP1 configures the inbound flow from receive-request to register-asset")])

# --------------------------------------------------------------------------- Processing
P["processing"] = dict(
    record=[("Program ID", "processing-semantic-services"), ("Name", "Processing Semantic Services"),
            ("Short name", "Processing"), ("Folder", "Processing Semantic Services"),
            ("Definition", "Maps what inbound registers to the SKL, works out what applies to whom, measures the result and decides who may see it; prototype slice for the Virtual Team Workbench."),
            ("Requested start", "none (queued)"), ("Queue priority", "30"), ("Planned pauses", "2026-12-21 to 2027-01-03"),
            ("Starts after", f"{B}:gate:G0")],
    tracks=[("GV", "Contracts and decisions", "Semantic architect"),
            ("PM", "Policy mapping and applicability", "Knowledge engineers"),
            ("XR", "Cross-reference and impact", "Knowledge engineers"),
            ("MS", "Measurement", "Enterprise Analytics analyst"), ("TA", "Tenancy and access", "Semantic engineers")],
    phases=[("PH0", "Contracts", "Each processing service's input and output events, and decision CD-35, agreed"),
            ("PH1", "Prototype slice", "Policy model, applicability, mapping records, cross-reference and impact on a hand-loaded sample"),
            ("PH2", "Measured slice", "Measure harness and tenancy tests against the outbound prototype")],
    gates=[("G0", "Contracts agreed", "One input and one output event per processing service as a CloudEvents envelope with idempotency key and claim check; mapping records and measure observations specified; CD-35 decided", ""),
           ("G1", "Prototype slice", "P-1 to P-4 and P-7 pass their acceptance tests on the four example clients and the hand-loaded sample", ""),
           ("G2", "Measured slice", "P-5 computes chain trust T per persona on the gold set; P-6 shows N_xt = 0 and p_dec = 100%; P-2 re-run with an OWL reasoner", "")],
    dels=[
        ("PS-0.1", "Processing service contracts: input and output events, mapping record and measure observation fields", "PH0", "GV", "G0", 1, "", "Semantic architect", "schema-registry"),
        ("PS-0.2", "Decision CD-35: compliance-monitoring-agent for obligation classification and monitoring", "PH0", "GV", "G0", 1, "", "Governance council", "compliance-monitoring-agent"),
        ("P-1", "Load the policy model: pes: standards and requirements for the four example clients; SHACL shapes for allocation completeness, addressee, status and effective dates", "PH1", "PM", "G1", 2, "PS-0.1", "Knowledge engineers", "validate-graph"),
        ("P-2", "Applicability logic in the decision-api: infer, drop rescinded and displaced, drop below headcount, most protective, list unallocated", "PH1", "PM", "G1", 2, "P-1", "Semantic engineers", "decision-api"),
        ("P-3", "Mapping records with confidence and a steward queue on a hand-loaded sample", "PH1", "PM", "G1", 2, "P-1", "Semantic engineers", "map-to-holons, propose-mapping, register-mapping"),
        ("P-4", "Cross-reference templates as governed queries: by clause, rule, jurisdiction, tenant, gaps and conflicts", "PH1", "XR", "G1", 1, "P-3", "Knowledge engineers", "query-graph"),
        ("P-7", "Impact report on one rule change over the sample", "PH1", "XR", "G1", 1, "P-3", "Semantic engineers", "impact-agent"),
        ("P-5", "Measure harness: events in, formulas versioned, Wilson intervals, link scores, chain trust T", "PH2", "MS", "G2", 2, "PS-0.1", "Enterprise Analytics analyst", "record-answer"),
        ("P-6", "Tenant tag and entitlement tests", "PH2", "TA", "G2", 1, "PS-0.1", "Semantic engineers", "decide-access, resolve-persona"),
        ("PS-2.1", "P-2 acceptance re-run with an OWL reasoner", "PH2", "PM", "G2", 1, "P-2", "Knowledge engineers", "materialize-inferences")],
    links=[("satisfies", "deliverable:P-5", "outbound-semantic-services:deliverable:O-10", "The measure harness reads record-answer's trace and measure events"),
           ("satisfies", "deliverable:P-6", "outbound-semantic-services:deliverable:O-1", "Tenancy tests need the search-gateway that fails closed"),
           ("satisfies", "deliverable:P-6", "outbound-semantic-services:deliverable:O-2", "Tenancy tests need resolve-persona and the entitlement scope"),
           ("partly-satisfies", "deliverable:P-6", f"{B}:deliverable:W8-05", "Policy decision service and enforcement points"),
           ("satisfies", "deliverable:P-1", f"{B}:deliverable:W2-01", "A graph store to load the policy model into (sandbox)")])

# --------------------------------------------------------------------------- Outbound
P["outbound"] = dict(
    record=[("Program ID", "outbound-semantic-services"), ("Name", "Outbound Semantic Services"),
            ("Short name", "Outbound"), ("Folder", "Outbound Semantic Services"),
            ("Definition", "Turns a person's question into a governed, cited answer through the front doors, the context engine, the governance spine and the SKL; prototype for an internal, advisory pilot."),
            ("Requested start", "none (queued)"), ("Queue priority", "25"), ("Planned pauses", "2026-12-21 to 2027-01-03"),
            ("Starts after", f"{B}:gate:G0")],
    tracks=[("GV", "Contracts and decisions", "Semantic architect"), ("FD", "Front doors", "Semantic engineers"),
            ("CE", "Context engine", "Semantic engineers with knowledge engineers"),
            ("GS", "Governance spine", "KE lead with Compliance"), ("TL", "Telemetry and dialogue", "Enterprise Analytics analyst")],
    phases=[("PH0", "Contracts", "Twelve-step contract and v2 fields published; first source and persona chosen"),
            ("PH1", "Retrieval and context", "Entitled retrieval over one source with the context engine scoring every turn"),
            ("PH2", "Governed answer", "Cited drafts through the breaker and RDSG stages, with the PROV-O trace"),
            ("PH3", "Measured dialogue", "Dialogue state across turns and the measure harness on the gold set")],
    gates=[("G0", "Contracts agreed", "The twelve-step contract, contract v2 fields and verdicts published; first source, persona and gold set chosen", ""),
           ("G1", "Retrieval and context", "O-1 to O-7 pass: N_xt = 0, p_res at least 99.9%, G-S1 at least 90%, p_term at least 98%, p_int at least 95%, p_prov = 100%, r_k on every turn", ""),
           ("G2", "Governed answer", "O-8 to O-10 pass: every fact cited; G at least 98% with hard gates tested; p_trace = 100%", ""),
           ("G3", "Measured dialogue", "O-11 and O-12 pass: carryover on a scripted set; chain trust T computed per persona on the gold set", "")],
    dels=[
        ("OS-0.1", "Twelve-step contract, contract v2 dialogue fields and verdicts published", "PH0", "GV", "G0", 1, "", "Semantic architect", "search-gateway"),
        ("OS-0.2", "First source and persona for the prototype, and which gold set (HSGA D23)", "PH0", "GV", "G0", 1, "", "KE lead", ""),
        ("O-1", "search-gateway with v2 contract fields; fails closed on missing tenant", "PH1", "FD", "G1", 1, "OS-0.1", "Semantic engineers", "search-gateway, decide-access"),
        ("O-2", "resolve-persona and entitlement scope from a test identity record", "PH1", "CE", "G1", 1, "O-1", "Semantic engineers", "resolve-persona"),
        ("O-3", "Seed an SKL slice: top-200 terms with preferred and alternate labels, one lexicon", "PH1", "CE", "G1", 2, "OS-0.2", "Knowledge engineers", "write-labels, resolve-label"),
        ("O-4", "reverse-engineer-prompt and map-to-holons on the slice; slot filling and one clarifying question", "PH1", "CE", "G1", 2, "O-3", "Semantic engineers", "reverse-engineer-prompt, map-to-holons"),
        ("O-5", "map-to-jobs with a small job and outcome catalog; advice flag", "PH1", "CE", "G1", 2, "O-4", "Semantic engineers", "map-to-jobs, classify-intent"),
        ("O-6", "Entitled retrieval over one source through the mapping graph", "PH1", "FD", "G1", 2, "O-2, O-3", "Semantic engineers", "search-vector, query-graph, retrieve-context"),
        ("O-7", "score-relevancy, assemble-context and rank-context producing r_k", "PH1", "CE", "G1", 2, "O-5, O-6", "Semantic engineers", "score-relevancy, assemble-context, rank-context, outbound-orchestration-agent"),
        ("O-8", "assemble-answer with citations; generate-answer behind the same contract", "PH2", "FD", "G2", 2, "O-7", "Semantic engineers", "generate-answer"),
        ("O-9", "RDSG stages 0 to 3, 5 and 6 and the breaker with Dr, grounding and verdicts", "PH2", "GS", "G2", 3, "O-8", "KE lead with Compliance", "evaluate-decision, grounding-agent, audit-answer"),
        ("O-10", "record-answer writing the PROV-O trace and measure events", "PH2", "TL", "G2", 1, "O-1", "Semantic engineers", "record-answer, record-evidence"),
        ("O-11", "Dialogue state and carryover across turns", "PH3", "TL", "G3", 2, "O-4, O-10", "Semantic engineers", "outbound-orchestration-agent"),
        ("O-12", "150-question gold set and a measure harness for links 1 to 10", "PH3", "TL", "G3", 2, "O-9, O-10", "Enterprise Analytics analyst", "")],
    links=[("same-work", "deliverable:O-2", "mvp1:deliverable:12.2", "MVP1 builds resolve-persona and classify-intent"),
           ("same-work", "deliverable:O-10", "mvp1:deliverable:12.4", "MVP1 builds the PROV-O answer trace"),
           ("same-work", "deliverable:O-9", "mvp1:deliverable:10.2", "MVP1's grounding-agent checks every claim"),
           ("same-work", "deliverable:O-6", "mvp1:deliverable:07.4", "MVP1's benefits vector partition"),
           ("same-work", "deliverable:O-12", "mvp1:deliverable:07.1", "Gold set: is it the HR 360 set or a broader one (HSGA D23)?"),
           ("partly-satisfies", "deliverable:O-1", f"{B}:deliverable:W8-05", "Policy decision service and enforcement points")])

# --------------------------------------------------------------------------- Downstream
P["downstream"] = dict(
    record=[("Program ID", "skl-downstream-integration"), ("Name", "SKL Downstream Integration"),
            ("Short name", "Snowflake, Cortex and LangSmith"), ("Folder", "SKL Downstream Integration"),
            ("Definition", "Snowflake, Cortex Agents, the LLM mesh and LangSmith consume compiled SKL releases, change notices and facade calls; nothing is authored in a consumer."),
            ("Requested start", "none (queued)"), ("Queue priority", "40"), ("Planned pauses", "none"),
            ("Starts after", f"{B}:gate:G2")],
    tracks=[("GV", "Decisions and controls", "Semantic architect"), ("CP", "Compilation and release train", "Semantic engineers"),
            ("EV", "Events and change requests", "Platform engineering"), ("PE", "Persona service", "Semantic engineers with Security"),
            ("LS", "Evaluation and tracing", "KE lead"), ("RT", "Run-time tools", "Semantic engineers")],
    phases=[("I0", "Decisions", "The open decisions that change the build settled"),
            ("I1", "Vertical slice", "One domain compiled to a Snowflake semantic view and read back"),
            ("I2", "Release train and broker", "Eight CI/CD stages, event topics, outbox and nightly drift job"),
            ("I3", "Persona and change", "Persona service v1 and the Change Request service"),
            ("I4", "LangSmith", "Dual trace export, MTBH datasets and the evaluation gate"),
            ("I5", "Run-time tools and second target", "Policy-answer and persona-resolve tools for Cortex; the same release compiled for Visier")],
    gates=[("D-G0", "Decisions", "LLM mesh product, Copilot-to-Cortex pattern, trace context, LangSmith hosting, Snowflake callout, broker and Autopilot ownership decided", ""),
           ("D-G1", "Vertical slice", "About ten terms and three metrics compiled to a semantic view; read-back check passes; validation rejects a physical name in a metric", ""),
           ("D-G2", "Release train live", "Eight stages run on a release; events published through the outbox; the nightly drift job opens a change request on a forced edit", ""),
           ("D-G3", "Persona and change", "One persona projected as role, grants, entitlement table and agent instructions; change requests validated and routed", ""),
           ("D-G4", "Evaluation gate", "Golden questions run through the Cortex agent; MTBH thresholds gate promotion; runs recorded in LangSmith and the Evidence service", ""),
           ("D-G5", "Run-time tools and second target", "Policy-answer and persona-resolve tools callable by a Cortex agent; same release compiled for Visier; the five vendor-independence controls pass", "")],
    dels=[
        ("DI-0.1", "Settle the open decisions: LLM mesh, Copilot-to-Cortex pattern per use case, trace context, LangSmith SaaS or self-hosted, Snowflake callout, broker, Autopilot", "I0", "GV", "D-G0", 2, "", "Semantic architect with Platform and Security", ""),
        ("DI-1.1", "Vertical slice: one domain, about ten terms and three metrics, Snowflake bindings, semantic view compiler and read-back check, run by hand", "I1", "CP", "D-G1", 4, "DI-0.1", "Semantic engineers", "snowflake-target-adapter, project-release, register-binding"),
        ("DI-2.1", "Release train: the eight CI/CD stages with an exclusive deploy role for SKL_PUB", "I2", "CP", "D-G2", 4, "DI-1.1", "Semantic engineers", "validate-release, publish-release, export-release"),
        ("DI-2.2", "Event topics with CloudEvents, transactional outbox and webhook delivery; nightly drift job", "I2", "EV", "D-G2", 3, "DI-1.1", "Platform engineering", "notify-consumers, reconcile-target, event-backbone"),
        ("DI-3.1", "Persona service v1: persona model, then roles, grants, entitlement table and generated instructions for one agent", "I3", "PE", "D-G3", 4, "DI-2.1", "Semantic engineers with Security", "persona-service, resolve-persona"),
        ("DI-3.2", "Change Request service: API, validation, routing, and automatic intake from drift and Autopilot", "I3", "EV", "D-G3", 4, "DI-2.2", "Semantic engineers", "submit-change-request, impact-agent"),
        ("DI-4.1", "LangSmith: dual trace export, MTBH datasets from the release train, evaluation gate", "I4", "LS", "D-G4", 3, "DI-2.1, DI-3.2", "KE lead", "langsmith-evaluation-adapter, record-evidence"),
        ("DI-5.1", "Run-time tools: policy-answer and persona-resolve as Cortex custom tools, or published lookup tables", "I5", "RT", "D-G5", 3, "DI-3.1, DI-3.2", "Semantic engineers", "cortex-agent-adapter, serve-tools, decision-api"),
        ("DI-5.2", "Second target: the same release compiled for Visier", "I5", "CP", "D-G5", 2, "DI-2.1", "Semantic engineers", "vizier-target-adapter"),
        ("DI-5.3", "Vendor-independence controls: regeneration test, second target, portability report, exclusive ownership, OSI export", "I5", "GV", "D-G5", 1, "DI-4.1, DI-5.1, DI-5.2", "Semantic architect", "")],
    links=[("same-work", "deliverable:DI-1.1", f"{B}:deliverable:W6-07", "The baseline's second target adapter on the same contract; Snowflake is the candidate"),
           ("satisfies", "deliverable:DI-5.2", f"{B}:deliverable:W6-05", "Compiling for Visier needs the Visier adapter"),
           ("satisfies", "deliverable:DI-3.1", "outbound-semantic-services:deliverable:O-2", "The persona service builds on resolve-persona and the entitlement scope"),
           ("satisfies", "deliverable:DI-5.1", "processing-semantic-services:deliverable:P-2", "The policy-answer tool calls the decision-api's applicability logic")])


def table(head, rows, widths=None):
    widths = widths or [max(3, min(40, len(h) + 2)) for h in head]
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("-" * w for w in widths) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) if str(c).strip() else "–" for c in r) + " |")
    return "\n".join(out)


def plan_md(p):
    ids = {d[0] for d in p["dels"]}
    for d in p["dels"]:
        for r in [x.strip() for x in d[6].split(",") if x.strip()]:
            assert r in ids, (d[0], r)
        assert d[4] in {g[0] for g in p["gates"]}, d
    wk = lambda v: int(v) if float(v).is_integer() else v
    return "\n\n".join([
        "#### Program record\n\n" + table(["Field", "Value"], p["record"]),
        "#### Tracks\n\n" + table(["Track ID", "Track", "Owner"], p["tracks"]),
        "#### Phases\n\n" + table(["Phase ID", "Phase", "Outcome"], p["phases"]),
        "#### Gates\n\n" + table(["Gate ID", "Gate", "Passes when", "Target date"], p["gates"], [8, 16, 50, 12]),
        "#### Delivery plan\n\nWeeks are working weeks. Requires lists the deliverables that must finish first.\n\n"
        + table(["ID", "Deliverable", "Phase", "Track", "Gate", "Weeks", "Requires", "Owner", "Components"],
                [(d[0], d[1], d[2], d[3], d[4], wk(d[5]), d[6], d[7], d[8]) for d in p["dels"]],
                [7, 34, 6, 6, 6, 6, 10, 14, 22]),
        "#### Links to other programs\n\nProposed links, recorded in the cross-program graph when the program is loaded. "
        "A link to a program that is not loaded is left out until it is.\n\n"
        + table(["Kind", "This program", "Other program", "Note"], p["links"], [12, 18, 30, 30])])


def components_md(p):
    names = []
    for d in p["dels"]:
        for c in [x.strip() for x in d[8].split(",") if x.strip()]:
            if c not in names:
                names.append(c)
    reg, new = [], []
    for c in names:
        e = CAT.get(c)
        by = ", ".join(d[0] for d in p["dels"] if c in [x.strip() for x in d[8].split(",")])
        if e:
            reg.append((c, TIER.get(e["group"], e["group"]), e["type"].capitalize(), by, e.get("phase", "").replace(" · ", ", ")))
        else:
            new.append((c, by))
    out = "Components the delivery plan names, from the KE Semantic Services agent registry. The registry phase is the phase the registry plans the component in.\n\n"
    out += table(["Component", "Tier", "Type", "Delivered in", "Registry phase"], reg, [24, 10, 11, 14, 26])
    if new:
        out += "\n\nNot in the registry under these names; loading the program records them as component requests for the Semantic Services workbench:\n\n"
        out += table(["Proposed component", "Delivered in"], new)
    return out


for key, p in P.items():
    src = MD / f"{key}.src.md"
    if not src.exists():
        continue
    text = src.read_text()
    text = text.replace("{{PLAN}}", plan_md(p)).replace("{{COMPONENTS}}", components_md(p))
    assert "{{" not in text, key
    (MD / f"{key}.md").write_text(text)
    print(key, "ok", len(p["dels"]), "deliverables")
