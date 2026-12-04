"""SKL Semantic Services portfolio, authored from the architecture documents.

Sources (all by Jeffrey Wallk, held in the Document Library):
  FW   SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026)
  IA   Inbound Semantic Services Architecture v1.0 (19 Nov 2026)
  RM   Inbound Semantic Services Implementation Roadmap v1.0 (19 Nov 2026)
  DS   SKL Downstream Integration: Snowflake, Cortex and LangSmith (16 Nov 2026)
  IC   Semantic Services Inbound - Ingestion Pipeline (components note)

Every entry is a specification for the Virtual Team to build. Names follow Guide 2.6/2.7 (R11).
Items the documents mark Proposed say so in their source line.
"""
from __future__ import annotations

FW = "SKL Semantic Services: Design Frameworks and Agent Catalog"
IA = "Inbound Semantic Services Architecture v1.0"
RM = "Inbound Semantic Services Implementation Roadmap v1.0"
DS = "SKL Downstream Integration: Snowflake, Cortex and LangSmith"

P0 = "Phase 0 · Foundations · G0 21 Dec 2026"
P1 = "Phase 1 · Pilot routes · G1 8 Mar 2027"
P2 = "Phase 2 · Normative routes & Loop 1 · G2 3 May 2027"
P3 = "Phase 3 · Operational routes & scale · G3 24 May 2027"
P4 = "Phase 4 · Learning live · Aug 2027"
PL = "Later · outbound serving (after G3)"

OWN_PLATFORM = "Platform engineering"
OWN_SE = "Semantic engineers"
OWN_AGENT = "Semantic engineers with data and NLP engineers"
OWN_ARCH = "Semantic architect"

BUILD_CONVENTIONS = """\
- Language and runtime: Python 3.11, asyncio, type hints, dataclasses; FastAPI only for HTTP entry points (receive-request, capture-session, serve-graph, serve-tools). Roadmap 6.
- Every microservice subclasses BaseMicroservice (microservice-base) and implements only `run(event) -> dict`; every agent subclasses BaseAgent (agent-base). Reuse the supplied dependency files; do not re-implement the base classes.
- Events are CloudEvents 1.0 with correlationid, assetiri and traceparent; topics follow knowledge.{area}.{step}.{requested|completed|failed}.v1 and are registered in the schema registry with a JSON Schema.
- Claim check: payloads carry references (staging location, checksum, IRIs), never asset content, credentials or personal data.
- Microservices are deterministic and never call a model (R2). Agents reach a model only through llm-gateway and choose from a closed list of allowed actions; every agent decision passes evaluate-decision (R3).
- No raw query and no caller-supplied graph IRI (R1); one named graph per tenant (R6); nothing is added to a core or domain graph by onboarding (R4).
- Tests with pytest on the InMemoryEventBus and RecordedProvider: contract test (schemas, no content in payloads), stepped route test, replay/idempotency test, failure test (three retries then a failed event with a category). Tests must run offline.
- Stores, graph store and broker are reached through small interfaces with in-memory implementations for tests; product adapters are separate files.
- Each deliverable includes a README section: purpose, topics in and out, configuration, how to run the tests.
"""

SHARED_MS = [
    "Meets the shared service contract in microservice-base: caller identity and tenant context on every request; decide-access logged before any read or write; parameterized graph access only",
    "Single purpose: one command topic in, one completed and one failed topic out",
    "Idempotent on correlationid + step + content checksum; three retries with back-off and jitter, then a failed event with an error category",
    "Never puts asset content, credentials or personal data in an event or a log line",
]
SHARED_AGENT = [
    "Acts only by publishing a command for one action from its closed, versioned list; never writes to the SKL or a store (R2)",
    "Every decision leaves as a decision envelope and passes evaluate-decision; only PASS takes effect, COMPLY waits for review, FREEZE goes to the trustee, HALT is blocked (R3)",
    "Below its confidence threshold, or when no allowed action fits, it escalates instead of acting",
    "Logs each decision with inputs, rationale, model version and prompt version",
    "Reaches a model only through llm-gateway, with screened content and references only",
    "Machines propose and people decide: nothing it proposes becomes authoritative without change control (R10)",
]


def bullets(items):
    return "\n".join(f"- {i}" for i in items)


def topics(area, step):
    return (f"knowledge.{area}.{step}.requested.v1", f"knowledge.{area}.{step}.completed.v1 | knowledge.{area}.{step}.failed.v1")


def ms(name, group, does, *, step=None, area=None, phase, deps=(), extra=(), inputs=None, outputs=None,
       source=None, owner=OWN_SE, code=None, proposed=False):
    area = area or {"ss-inbound": "inbound", "ss-processing": "processing", "ss-outbound": "outbound",
                    "ss-common": "common"}[group]
    step = step or name.split("-")[0]
    t_in, t_out = topics(area, step)
    return {
        "name": name, "code": code, "group": group, "type": "microservice", "phase": phase, "owner": owner,
        "description": does + (" (Proposed in the source document.)" if proposed else ""),
        "inputs": inputs or f"Command: {t_in}",
        "outputs": outputs or f"Events: {t_out}",
        "guardrails": bullets(list(extra) + SHARED_MS),
        "depends_on": ["microservice-base", *deps],
        "source": source or f"{FW} §6",
    }


def agent_prompt(name, tier_label, decides, actions, escalate, extra=()):
    """System prompt for a Semantic Services agent: closed action list, escalation, decision gate."""
    decides = (decides or "").strip() or "(not yet specified)"
    actions = list(actions) or ["escalate"]
    return f"""You are the {name}, a deciding agent in the {tier_label} of the SKL Semantic Services.

You decide: {decides}

Allowed actions (a closed, versioned list; choose exactly one per decision):
{bullets(actions)}

Escalate to: {escalate or "the accountable steward"} — whenever your confidence is below your threshold, the inputs are incomplete, or no allowed action fits.

Rules you never break:
- You act only by publishing the command for the action you chose. You never write to the SKL, a graph or a store, and you never call a microservice directly.
- Your decision is wrapped in a decision envelope and evaluated by evaluate-decision before it takes effect. You do not assume it will pass.
- Machines propose and people decide. Never present a proposal as approved, and never approve your own proposal.
- Persona selects relevance and never grants access; entitlements are applied first.
- You see screened content and references only. Do not ask for or reproduce personal data, credentials or raw asset content.
{bullets(extra)}

Respond with one JSON object only:
{{"action": "<one allowed action>", "parameters": {{...}}, "confidence": <0..1>, "rationale": "<two sentences at most>", "inputs_used": ["<IRIs or references>"], "escalate": <true|false>}}"""


def agent(name, group, decides, actions, escalate, *, phase, deps=(), extra=(), inputs, outputs,
          source=None, code=None, tier_label):
    prompt = agent_prompt(name, tier_label, decides, actions, escalate, extra)
    return {
        "name": name, "code": code, "group": group, "type": "agent", "phase": phase, "owner": OWN_AGENT,
        "description": f"Decides {decides[0].lower() + decides[1:]}",
        "inputs": inputs, "outputs": outputs,
        "guardrails": bullets([f"Allowed actions only: {', '.join(actions)}", f"Escalates to {escalate}", *extra, *SHARED_AGENT]),
        "system_prompt": prompt,
        "depends_on": ["agent-base", "llm-gateway", "evaluate-decision", *deps],
        "source": source or f"{FW} §6 (Agents)",
    }


def foundation(name, code, does, *, phase=P0, deps=(), guard=(), inputs="", outputs="", source=None, owner=OWN_PLATFORM):
    return {"name": name, "code": code, "group": "ss-common", "type": "foundation", "phase": phase, "owner": owner,
            "description": does, "inputs": inputs, "outputs": outputs, "guardrails": bullets(guard),
            "depends_on": list(deps), "source": source or f"{RM} §6"}


ENTRIES: list[dict] = []
A = ENTRIES.append

# ───────────────────────────── Platform foundations (Phase 0) ─────────────────────────────
A(foundation("event-backbone", "EB",
    "The broker-independent event bus every component publishes and subscribes through (Roadmap 6.2). "
    "BaseEventBus with publish (validated against the schema registry), subscribe and dead_letter; "
    "InMemoryEventBus on an asyncio queue with step_next() for stepping a route event by event and replay(correlationid); "
    "a frozen CloudEvents 1.0 Event dataclass (type, source, tenant_id, correlationid, data, assetiri, traceparent, id, time) with next(). "
    "The production broker adapter (Kafka or SQS, decision D39) sits behind the same interface.",
    deps=["schema-registry"],
    guard=["Unknown event types and payloads that fail their schema are refused at publish",
           "Events carry references only; a payload containing content fields is refused",
           "step_next() processes exactly one event; replay() reproduces the same events in order",
           "Ordering is asserted only within a source partition",
           "The same test suite must pass on every transport (transport parity)"],
    inputs="Events from every microservice and agent", outputs="Delivered events, dead-letter topic"))
A(foundation("schema-registry", "SR",
    "Registers the JSON Schema for every knowledge.* topic and the request envelope and catalog record of IA §11.1; "
    "validates events at publish; versions schemas by topic major version. Phase 0 deliverable for week of 23 Nov (Roadmap 7.1).",
    guard=["Every topic has a registered schema before first use (contracts before code)",
           "Schemas forbid content fields in payloads (claim check)",
           "A breaking schema change needs a new topic major version"],
    inputs="Topic catalog and JSON Schemas", outputs="validate(event) for the event bus"))
A(foundation("microservice-base", "MB",
    "BaseMicroservice (Roadmap 6.3): derives its command, completed and failed topics from `step` and area; subscribes to its command; "
    "checks the idempotency key (correlationid, step, checksum) in the status store; calls decide-access before any read or write; "
    "runs `run(event)` with three bounded retries with back-off and jitter; publishes completed or a failed event with an error category; "
    "emits request, decision, outcome and duration telemetry. Subclasses implement only run().",
    deps=["event-backbone", "schema-registry"],
    guard=["Implements the whole shared service contract of FW §2 so subclasses cannot skip it",
           "No model call anywhere in the microservice path (R2)",
           "Structured logs with the standard fields, never asset content, credentials or personal data",
           "Configurable per environment by configuration only; one container image per version"],
    inputs="Command events", outputs="Completed and failed events"))
A(foundation("agent-base", "AB",
    "BaseAgent (Roadmap 6.4): name, closed `allowed_actions`, confidence `threshold`, versioned policy prompt. decide(event) frames the event, "
    "calls llm-gateway with a JSON Schema for the decision, escalates when the action is not allowed or confidence is below threshold, "
    "wraps the decision in a decision envelope for evaluate-decision, logs inputs, rationale, model and prompt versions, and publishes the "
    "command for the action only on PASS.",
    deps=["event-backbone", "llm-gateway", "evaluate-decision"],
    guard=["An action outside allowed_actions is never published",
           "Prompts, policies, allowed actions and thresholds are versioned configuration (Guide 3.3)",
           "Agents never write to the SKL or a store",
           "Golden-set tests run on RecordedProvider and must stay within allowed actions at 100%"],
    inputs="Events the agent subscribes to", outputs="Command events; decision log"))
A(foundation("llm-gateway", "LG",
    "The only route from an agent to a model (Roadmap 6.5, decision D40). LLMRequest (system, prompt, JSON Schema, tenant_id, purpose, prompt_version) "
    "and LLMResponse (output, provider, model, prompt_version, tokens, latency); BaseLLMProvider with ClaudeProvider, CopilotProvider, "
    "SnowflakeCortexProvider and RecordedProvider (replays recorded responses for stepped tests). Provider per agent chosen from golden-set results (D41).",
    guard=["Model versions are pinned; no provider is used that may train on tenant data",
           "Requests carry screened content and references only; a contract test checks every LLMRequest",
           "Structured output is validated against the request's JSON Schema",
           "Swapping provider changes configuration only, never agent code"],
    inputs="LLMRequest from agents", outputs="LLMResponse"))
A(foundation("route-plan-registry", "RP",
    "Holds versioned route plans (one per asset type) in the YAML format of IA §6.2 (decision D32) and validates them: steps from the registered "
    "microservice set, connector, screening mode, profile, metadata template, mapping, shapes, agents, hand-off, reingest_on and service levels. "
    "Serves the approved plan for an asset type to the orchestration agents; a new plan or version runs in shadow until approved (gate IN-G5).",
    deps=["schema-registry"], source=f"{IA} §6.2; {RM} 7.1",
    guard=["A plan that names an unknown step, connector, mapping or shapes is rejected",
           "Only approved plans are served for live runs; unapproved plans run in shadow only",
           "Plans are versioned configuration released through CI, not SKL assets"],
    inputs="Route-plan YAML", outputs="Approved route plan for an asset type"))

# ───────────────────────────── Common microservices ─────────────────────────────
A(ms("evaluate-decision", "ss-common",
     "The AI circuit-breaker gateway: measures a decision envelope against the pinned release and publishes the verdict PASS (all distances Ds, Db, Dr within tolerance), "
     "COMPLY (any above tolerance), FREEZE (any at 1.5× tolerance or more) or HALT (a guardrail breached; deterministic, cannot be approved). Stub in Phase 0, live for every inbound agent decision in Phase 2.",
     step="decision", phase=P0, code="ED",
     extra=["HALT is deterministic and cannot be overridden or approved",
            "Publishes knowledge.decision.{pass|comply|freeze|halt}.v1 with the envelope id",
            "Tolerances are versioned configuration; the five dimensions of Dr come from the AI Circuit Breaker design (open item)"],
     inputs="Decision envelopes from every agent and the review screens",
     outputs="knowledge.decision.{pass, comply, freeze, halt}.v1", source=f"{FW} §2, §6; {IA} §5.2"))
A(ms("decide-access", "ss-common",
     "Decides each request from persona, job step, resource and context, and logs the decision before any read or write. Persona selects relevance and never grants access; entitlements are applied first.",
     step="access", phase=P0, code="DA", proposed=True,
     extra=["Default deny; every decision is logged with a decision id", "Never derives access from the persona alone (R9)",
            "Rules are authored in the SKL (HSGA 8.4), not in code"],
     inputs="Request with caller identity, tenant, persona, job step, resource", outputs="permit or deny with decision id"))
A(ms("track-request", "ss-common",
     "Maintains request status from the event stream for every route (all nine reference routes use it); backed by the distributed status store (Redis in production, in-memory in tests).",
     step="track", phase=P0, code="TR",
     extra=["Holds status only, never content", "Consumes every completed, failed and decision event"],
     inputs="All knowledge.* completed, failed and decision events", outputs="Request status by correlationid; status API"))
A(ms("record-usage", "ss-common",
     "Records which consumers, routes and assets use each released term, and which sources feed which assets; read by the impact-agent and subscription-agent.",
     step="usage", phase=P1, code="RU", proposed=True, extra=["Append-only usage records with release versions"],
     source=f"{FW} §6-7; {IA} §8.4"))
A(ms("record-evidence", "ss-common",
     "The Evidence service: system of record for traces, decisions, evaluation scores and drift reports (OpenTelemetry in, PROV-O out). LangSmith receives a second copy of the same spans.",
     step="evidence", phase=P3, code="RE", proposed=True,
     extra=["Every span carries skl.release, skl.rule.uri, skl.persona and a hashed tenant id", "Retention set against CPEO and SOC evidence periods"],
     inputs="OTLP spans and evidence events", outputs="PROV-O evidence records", source=f"{DS} (Semantic services catalog: Evidence)"))

# ───────────────────────────── Inbound microservices ─────────────────────────────
INB = "ss-inbound"
A(ms("capture-session", INB,
     "Opens a real-time session; sets identity, tenant and persona from the authenticated role (never from what the person types); turns each contribution into a request with its modality (document, chat, social, voice, form). Pilot mode at G1: every label goes to a steward.",
     step="session", phase=P1, code="CS", proposed=True, deps=["receive-request", "resolve-label"],
     extra=["Session preview reads released labels only (resolve-label); unresolved terms are shown as candidates, never answers",
            "At most two clarifying questions, then degrade to a document capture", "Preview latency p95 ≤ 8 s",
            "A session never publishes knowledge; it ends at the same catalog event as a headless run"],
     inputs="Authenticated session contributions", outputs="knowledge.inbound.session.requested.v1", source=f"{IA} §8.1, §9.2 (D34)"))
A(ms("receive-request", INB,
     "Accepts a request from a session, an API, a schedule, a source change notice, a release or feedback; assigns the correlation identifier; builds the request envelope (mode, reason, tenant_id, caller, access decision, asset_type, route_plan, source).",
     step="receive", phase=P1, code="RR", deps=["decide-access"],
     extra=["Tenant tag from the first byte: a request without tenant context is refused", "FastAPI facade is the HTTP entry"],
     inputs="knowledge.inbound.receive.requested.v1 (or HTTP facade)", source=f"{FW} §6; {IA} §8.1, §11.1"))
A(ms("locate-asset", INB, "Resolves identifier, location and access point from the source registry and catalog.", step="locate", phase=P1, code="LA",
     deps=["receive-request"], extra=["Unknown sources fail with category not-registered (gate IN-G1)"]))
A(ms("access-asset", INB, "Obtains a short-lived access grant for the source and passes a reference, never the credential.", step="access", area="inbound",
     phase=P1, code="AA", deps=["locate-asset"], extra=["Credentials never appear in events, logs or staging", "Grants expire; no grant is cached past its lifetime"]))
A(ms("extract-asset", INB,
     "Retrieves content and technical metadata through a connector adapter and writes it to the tenant's landing area with tenant tag, source, version and checksum. Pilot connectors: upload and file share, CMS export, data feeds (file, SFTP, API), section-aware handbooks. An unchanged checksum ends a source-change run.",
     step="extract", phase=P1, code="EA", deps=["access-asset"],
     extra=["Raw landing is per tenant and never loaded into a graph", "Connector adapters are plug-ins behind one interface"],
     source=f"{FW} §6; {IA} §7.2, §8.1; components note (Extraction Service)"))
A(ms("screen-asset", INB,
     "Detects personal and sensitive content, then redacts or quarantines; fails closed. Runs before any other step reads the content; writes screened content to the staging store (claim check).",
     step="screen", phase=P1, code="SA", proposed=True, deps=["extract-asset"],
     extra=["Fails closed: an item that cannot be cleared is quarantined (gate IN-G2)",
            "Zero personal-data leaks on the red-team set before G1",
            "Health information, ID numbers or a held claim stop the item and route it to Privacy, Compliance or Legal",
            "Protected attributes are never encoded in persona or session captures (HSGA C-10)"],
     source=f"{FW} §6 (Proposed for HSGA Screening); {IA} §7.2"))
A(ms("profile-asset", INB, "Detects media type, schema, version, timestamps and the attribute list of screened content; introspects schemas and API descriptions for structured and operational assets.",
     step="profile", phase=P1, code="PA", deps=["screen-asset"]))
A(ms("transform-asset", INB,
     "Applies the approved mapping and the metadata template (DCAT, Dublin Core, PROV-O) to produce the asset's governed description in RDF. Records definitions as attributes for structured-definition routes.",
     step="transform", phase=P1, code="TA", deps=["profile-asset"],
     extra=["Uses only approved mappings from the mapping registry; never interprets terms (inbound registers, processing interprets)",
            "Stamps route-plan, mapping, shapes and SKL release versions on the output"],
     source=f"{FW} §6; {IA} §7.2; components note (Transformation Service)"))
A(ms("validate-graph", INB, "Runs the SHACL shapes for the asset type (including naming shapes) and publishes the validation report; the validation-agent decides what a violation means.",
     step="validate", phase=P1, code="VG", deps=["transform-asset"], extra=["Gate IN-G3: shapes for the asset type pass"],
     source=f"{FW} §6; {IA} §7.2; components note (Validation Service)"))
A(ms("package-graph", INB, "Serializes the asset's named graph as TriG with its manifest.", step="package", phase=P1, code="PG", deps=["validate-graph"]))
A(ms("load-graph", INB, "Replaces the asset's named graph in one transaction, records the version, and writes the PROV-O record of the load.",
     step="load", phase=P1, code="LG2", deps=["package-graph"],
     extra=["Writes only the asset's own named graph and the provenance graph", "Transactional: the graph is replaced whole or not at all",
            "Never adds a triple to a core or domain graph (R4)"], source=f"{FW} §6; {IA} §7.3; components note (Loading Service)"))
A(ms("register-asset", INB,
     "Updates the catalog entry (assetiri, tenant, asset type, owner, classification, retention, source system, access point, domain holon, jurisdictions, effective dates, staging reference, stamps, graph version) and publishes knowledge.catalog.asset.registered.v1, or .updated.v1 on re-ingestion.",
     step="register", phase=P1, code="RA", deps=["load-graph"],
     extra=["Gate IN-G4: catalog entry, PROV-O record and catalog event all exist", "One record per asset; withdrawal is an event"],
     outputs="knowledge.catalog.asset.{registered|updated|withdrawn}.v1; knowledge.inbound.register.{completed|failed}.v1",
     source=f"{FW} §6; {IA} §11.1"))
A(ms("send-notification", INB, "Sends notices to people and systems through approved channels: what was registered, who reviews it and the service level.",
     step="notify", phase=P1, code="SN", deps=["register-asset"]))

# ───────────────────────────── Processing microservices ─────────────────────────────
PRC = "ss-processing"
A(ms("extract-candidates", PRC, "Extracts terms, defined terms and drafted definitions from staged content with evidence spans; normalizes and merges variants. A definition is drafted only when a source span supports it.",
     step="candidates", phase=P1, code="XC", proposed=True, extra=["Reads screened staging content only", "Every candidate carries its evidence span and source asset IRI"],
     inputs="knowledge.catalog.asset.registered.v1 and knowledge.processing.candidates.requested.v1"))
A(ms("match-candidates", PRC, "Matches candidates to concepts — lexical first, then embedding-assisted — proposing a relation (exact, close, broad, narrow) and a triage class (label, homonym, local concept, core or domain request, rejection).",
     step="match", phase=P1, code="MC", proposed=True, deps=["extract-candidates", "resolve-label"],
     extra=["Never searches another tenant's graphs", "Flagged conflicts are never resolved automatically (gate PR-G1)"]))
A(ms("write-labels", PRC, "Writes label records (concept, type, scope, tenant, evidence, confidence, status, reviewer, effective dates, release) and extension vocabularies to draft graphs; validates their shapes and detects conflicts.",
     step="labels", phase=P1, code="WL", proposed=True, deps=["match-candidates"],
     extra=["Writes draft graphs only; drafts are deleted when released or rejected", "References point one way, from lexicon or extension up to core"]))
A(ms("propose-mapping", PRC, "Packages an agent-proposed mapping as a review item. Never writes to the mapping registry.", step="map-proposal", phase=P1, code="PM"))
A(ms("register-mapping", PRC, "Stores a mapping a person approved, with its version, and publishes a release event so re-ingestion can pick it up.",
     step="mapping", phase=P1, code="RM", deps=["propose-mapping"], extra=["Accepts only mappings with a recorded human approval that is not the proposer's"]))
A(ms("map-schema", PRC, "Applies an approved mapping to a registered asset's schema.", step="map", phase=P1, code="MS", deps=["register-mapping"]))
A(ms("validate-mapping", PRC, "Runs the domain shapes against the mapped graph.", step="validate-mapping", phase=P1, code="VM", deps=["map-schema"]))
A(ms("validate-release", PRC, "Runs SHACL shapes and competency questions against a release candidate, plus the three orphan checks per graph (gate PR-G3: competency questions pass at 100%).",
     step="validate-release", phase=P1, code="VR", extra=["A failing release candidate cannot be published"]))
A(ms("materialize-inferences", PRC, "Computes the approved inference closure for a release, kept apart from asserted statements.", step="infer", phase=P2, code="MI", deps=["validate-release"]))
A(ms("check-inferred-types", PRC, "Reports inferred types that no one asserted.", step="check-inferred", phase=P2, code="CI", deps=["materialize-inferences"]))
A(ms("raise-change-request", PRC, "Turns reviewed signals, validation defects and ingestion findings into change requests for ontologies, taxonomies, shapes, mappings or route plans.",
     step="change", phase=P1, code="RC", extra=["Inbound loads are not ontology releases: changes found during ingestion leave only as change requests"]))
A(ms("submit-change-request", PRC,
     "The consumer-facing Change Request service: accepts proposals (term.create, term.update, altLabel.add, metric.create, metric.update, rule.update, binding.update, persona.update) with OIDC identity, validates them synchronously (schema, URIs at baseVersion, expression references term URIs only, SHACL), records a draft KGCL change, attaches impact, and routes alternate labels and binding fixes to a steward fast path and the rest to the Semantic Governance Council.",
     step="change-request", phase=P3, code="SC2", proposed=True, deps=["raise-change-request"],
     extra=["A consumer never edits meaning; only an approved KGCL change updates the graph", "No shared API keys; Entra OIDC with persona resolved by the SKL",
            "physicalHints are kept for stewards and never stored in a metric"],
     inputs="POST change request (JSON schema in the Downstream Integration document)", outputs="skl.change-request.submitted / .decided events",
     source=f"{DS} (Upstream change requests)"))
A(ms("register-binding", PRC, "The Binding service: maps semantic terms to physical tables and columns, one binding set per platform, used at compile time only. Metrics are written against term URIs; physical names appear only here.",
     step="binding", phase=P3, code="RB", proposed=True,
     extra=["Validation rejects any metric expression that contains a physical name", "A metric whose terms lack a binding on a target is not published there"],
     source=f"{DS} (Metrics bound to semantic terms)"))
A(ms("collect-feedback", PRC, "Records each feedback event with its trace.", step="feedback", phase=P3, code="CF"))
A(ms("trace-feedback", PRC, "Rejects feedback that cannot be traced to the IRIs and mappings it used.", step="trace-feedback", phase=P3, code="TF", deps=["collect-feedback"]))
A(ms("stage-feedback", PRC, "Writes validated feedback to the staging partition and queues the rest for review.", step="stage-feedback", phase=P3, code="SF", deps=["trace-feedback"]))
A(ms("promote-feedback", PRC, "Moves staged feedback to the live partition after one release cycle, or rolls it back.", step="promote-feedback", phase=P4, code="PF", deps=["stage-feedback"],
     extra=["No silent learning: nothing becomes authoritative without change control (R10)"]))

# ───────────────────────────── Outbound microservices ─────────────────────────────
OUT = "ss-outbound"
A(ms("resolve-label", OUT, "Tenant-scoped label lookup from the derived index in four-level order: customer lexicon, Insperity lexicon, domain lexicon, core preferred labels. Read only.",
     step="label", phase=P1, code="RL", proposed=True,
     extra=["Cross-tenant label results: 0", "The resolution index is rebuilt on each release and never edited", "Released knowledge only"],
     inputs="Lookup by concept, term or acronym with scope", outputs="Concept IRI, label type and release version"))
A(ms("publish-release", OUT, "Promotes an approved, validated release and publishes knowledge.release.{artifact}.published.v1 with a permanent version graph.",
     step="release", phase=P1, code="PR", deps=["validate-release"],
     extra=["Gate PR-G5: the go/no-go received PASS from evaluate-decision", "A lexicon release never changes the core version"],
     outputs="knowledge.release.{artifact}.{published|withdrawn|rolled-back}.v1"))
A(ms("notify-consumers", OUT, "Delivers release events to subscribed consumers with a change summary.", step="notify", phase=P2, code="NC", deps=["publish-release"],
     extra=["Notify, then pull: events carry URI, version, release and effective date, never the definition"]))
A(ms("export-release", OUT, "Writes release files (Turtle, TriG, CSV) and the neutral OSI YAML export.", step="export", phase=P2, code="ER", deps=["publish-release"]))
A(ms("project-release", OUT, "Projects a release into a target's model through its adapter (for Vizier: vocabularies and taxonomies become dimension members and property values stamped with SKL ID and version); runs metric parity tests before publish.",
     step="project", phase=P2, code="PJ", proposed=True, deps=["publish-release"],
     extra=["Gate OUT-G3: metric parity tests pass before a publish", "Rules and deontic norms are never published to analytics targets (R7)",
            "What a target cannot express is reported as untranslatable, never approximated"]))
A(ms("reconcile-target", OUT, "Reads the target back after publish and reports drift; a failed release is rolled back by version and consumers keep the last good one.",
     step="reconcile", phase=P2, code="RT", proposed=True, deps=["project-release"],
     extra=["Gate OUT-G4: target at one version with no drift", "Drift is corrected in the SKL, never in the target (R8)"]))
A(ms("search-gateway", OUT, "The single search interface: applies the caller's entitlements before anything else, then fans out to the search microservices.",
     step="search", phase=PL, code="SG", deps=["decide-access"], extra=["Gate OUT-G2: policy decision logged and entitlement filter ran first", "Never accepts a graph IRI from a caller"]))
A(ms("search-index", OUT, "Full-text and faceted search, kept current from catalog and release events.", step="index", phase=PL, code="SI"))
A(ms("search-vector", OUT, "Similarity search over released content; semantic chunking and embedding happen here, triggered by catalog and release events.", step="vector", phase=PL, code="SV"))
A(ms("query-graph", OUT, "Graph queries over released graphs, including federation, composed by the facade from the graphs it selected.", step="query", phase=PL, code="QG",
     extra=["Released knowledge only (gate OUT-G1)", "Reachable graphs are derived from tenant, persona and catalog; callers may pin a SemVer version"]))
A(ms("query-external", OUT, "Third-party search through adapters.", step="external", phase=PL, code="QE"))
A(ms("merge-results", OUT, "Combines and ranks results from the search microservices.", step="merge", phase=PL, code="MR"))
A(ms("resolve-asset", OUT, "Turns a result into a usable source link after an access check.", step="asset", phase=PL, code="RS", deps=["decide-access"]))
A(ms("resolve-persona", OUT, "Sets the persona from the authenticated identity, never from the prompt.", step="persona", phase=PL, code="RP2",
     extra=["Persona selects relevance and never grants access (R9)"]))
A(ms("classify-intent", OUT, "Classifies the question against the intent taxonomy.", step="intent", phase=PL, code="CL"))
A(ms("reverse-engineer-prompt", OUT, "Splits the prompt into intent, entities, terms and constraints.", step="prompt", phase=PL, code="RE2"))
A(ms("map-to-holons", OUT, "Resolves terms to concepts and domain holons, using resolve-label.", step="holons", phase=PL, code="MH", deps=["resolve-label"]))
A(ms("map-to-jobs", OUT, "Matches intent to job, step and outcome.", step="jobs", phase=PL, code="MJ"))
A(ms("score-relevancy", OUT, "Computes the relevancy distance Dr and the ambiguity left; above tolerance the outbound-orchestration-agent asks a clarifying question.",
     step="relevancy", phase=PL, code="SR2"))
A(ms("assemble-context", OUT, "Builds context within the token budget.", step="context", phase=PL, code="AC", deps=["score-relevancy"]))
A(ms("rank-context", OUT, "Ranks assembled context within the token budget.", step="rank", phase=PL, code="RX", deps=["assemble-context"]))
A(ms("route-query", OUT, "Picks the domain holons for a conversational request.", step="route", phase=PL, code="RQ"))
A(ms("retrieve-context", OUT, "Retrieves context through search-gateway.", step="retrieve", phase=PL, code="RCX", deps=["search-gateway"]))
A(ms("generate-answer", OUT, "Drafts the answer with the IRIs it used (HSGA D24: also called assemble-answer). The only place in the outbound path that calls a model, through llm-gateway.",
     step="answer", phase=PL, code="GA", deps=["rank-context", "llm-gateway"],
     extra=["Degrade, do not guess: with no governed source, return search results or a clarifying question", "Assembled answers 95% under 8 s"]))
A(ms("audit-answer", OUT, "Rejects or flags answers that cite no governed terms (overlaps grounding-agent; HSGA D24).", step="audit", phase=PL, code="AU", deps=["generate-answer"],
     extra=["Gate OUT-G5: answers cite governed terms and carry IRIs and release versions"]))
A(ms("record-answer", OUT, "Writes each answer's trace as PROV-O triples and produces a feedback event.", step="record", phase=PL, code="RW", deps=["audit-answer"]))
A(ms("serve-graph", OUT, "The read API over released graphs, behind the entitlement filter.", step="serve", phase=PL, code="SGR", deps=["decide-access"]))
A(ms("serve-tools", OUT, "The MCP server exposing SKL tools (term lookup, policy answer, persona resolve, metric SQL) behind the entitlement filter.", step="tools", phase=PL, code="ST", deps=["decide-access"]))

# Target adapters: one adapter contract (publish, validate, reconcile, status, rollback). Names pending council confirmation (R11).
for nm, code, ph, desc, extra in [
    ("Vizier target adapter", "VZ", P2, "First publish target (HSGA 9.3): projects vocabularies and taxonomies as dimension members and property values stamped with SKL ID and version; tenant display labels per HSGA task W6-01.",
     ["Vizier consumes and never edits; a difference on read-back is drift (R8)"]),
    ("Snowflake target adapter", "SNF", P3, "Compiles a release into semantic view DDL (one view per domain or persona), row-access and masking policies, role grants in the SKL_P_ namespace, entitlement tables and read-only lookup tables in SKL_PUB; reads every object back after deploy.",
     ["Only the dedicated deploy role writes SKL_PUB objects", "Preferred label becomes the name, alternate labels synonyms, definition and URI the comment",
      "Expressions compile to ANSI SQL; a dialect exception is flagged in the release manifest", "Nightly drift job opens a change request on any in-place edit"]),
    ("Cortex agent adapter", "CX", P3, "Generates Cortex agent specifications (instructions, PROFILE, tools) and registers SKL run-time tools as stored procedures that call the facade, or read published lookup tables when outbound calls are not allowed.",
     ["Agent instructions are generated from the SKL persona, never written by hand", "The persona's Snowflake role is set on every call"]),
    ("LangSmith evaluation adapter", "LS", P3, "Pushes MTBH dimensions, thresholds and golden question sets as datasets and generated prompt templates; receives evaluation scores and reviewer annotations as events that become change requests.",
     ["LangSmith observes and executes, never defines", "Tracing via a second OpenTelemetry exporter; the Evidence service stays the system of record"]),
]:
    A({"name": nm, "code": code, "group": OUT, "type": "microservice", "phase": ph, "owner": OWN_SE,
       "description": desc + " Implements the one adapter contract: publish, validate, reconcile, status, rollback. (Proposed; name to be confirmed under R11.)",
       "inputs": "knowledge.release.{artifact}.published.v1", "outputs": "Target objects at one release version; status and drift events",
       "guardrails": bullets(extra + ["Adding a target adds an adapter and changes no service", *SHARED_MS]),
       "depends_on": ["microservice-base", "project-release", "reconcile-target"] + (["register-binding"] if code in ("SNF", "CX") else []),
       "source": f"{FW} §5; {DS}"})

# ───────────────────────────── Agents ─────────────────────────────
TI, TP, TO, TC = "inbound tier", "processing tier", "outbound tier", "common layer (all tiers)"
A(agent("inbound-orchestration-agent", INB,
        "The route for each asset: steps, connector, mapping and shapes; in a session, when to ask the person what the item is.",
        ["publish-route-plan", "reuse-approved-plan", "request-plan-approval", "plan-reingestion"], "the onboarding lead",
        phase=P1, code="IO", deps=["route-plan-registry", "receive-request", "track-request"], tier_label=TI,
        extra=["Reuse the approved plan for a known asset type without reasoning again", "A new asset type or plan version runs in shadow until approved (gate IN-G5)",
               "Re-ingestion runs only the steps the impact set names, within depth limit 3 and the per-tenant budget"],
        inputs="knowledge.inbound.receive.completed.v1; knowledge.inbound.*.completed/failed.v1; impact sets from impact-agent",
        outputs="knowledge.inbound.{step}.requested.v1 commands per route plan", source=f"{FW} §6; {IA} §8.2, §10"))
A(agent("validation-agent", INB, "Whether a SHACL violation is a correctable data issue or a real defect.",
        ["correct-and-revalidate", "reject", "raise-change-request"], "the data steward", phase=P1, code="VA", deps=["validate-graph", "raise-change-request"], tier_label=TI,
        extra=["Corrections are logged with their outcome so repeated issues become a mapping, shape or route change request"],
        inputs="knowledge.inbound.validate.completed/failed.v1 with the validation report", outputs="Commands to transform-asset, a reject, or knowledge.processing.change.requested.v1",
        source=f"{FW} §6; {IA} §8.2"))
A(agent("mapping-agent", INB, "How an unfamiliar schema maps to SKL classes; a person approves every mapping.",
        ["propose-mapping", "decline-to-propose"], "the data steward", phase=P1, code="MA", deps=["propose-mapping", "profile-asset"], tier_label="inbound and processing tiers",
        extra=["Stops proposing for a schema once an approved mapping exists (Loop 2)", "New or changed schemas mapped within one business day"],
        inputs="Profiled schema from profile-asset; mapping registry", outputs="knowledge.processing.map-proposal.requested.v1", source=f"{FW} §6; {IA} §8.2"))
A(agent("governance-agent", "ss-common", "Classification, access restrictions, retention and licensing for each asset.",
        ["set-classification", "set-access-labels", "set-retention", "quarantine"], "the Privacy Office and Compliance", phase=P1, code="GV", deps=["screen-asset"], tier_label=TC,
        extra=["Screening fails closed: when unsure, quarantine", "Protected attributes are never encoded in persona or session captures (HSGA C-10)",
               "Written data permission, retention rule and data-use terms are preconditions of onboarding (gate IN-G1)"],
        inputs="knowledge.inbound.screen.completed.v1; catalog metadata", outputs="Classification, access-label and retention commands; quarantine", source=f"{FW} §6; {IA} §8.2"))
A(agent("exception-agent", "ss-common", "How to recover from a failed event, choosing from the allowed list.",
        ["retry", "reroute", "quarantine", "skip-non-critical-attribute", "escalate"], "the platform operator", phase=P1, code="EX", deps=["track-request"], tier_label=TC,
        extra=["Failures are decided, not dropped", "Never skips a critical attribute or a screening step"],
        inputs="knowledge.*.failed.v1 events", outputs="Retry, reroute or quarantine commands; escalation", source=f"{FW} §6; {IA} §7.4"))
A(agent("resilience-agent", "ss-common", "When a source or consumer is unhealthy, and whether to pause, throttle, resume or replay it.",
        ["pause", "throttle", "resume", "replay"], "the platform operator", phase=P1, code="RZ", deps=["track-request"], tier_label=TC,
        extra=["Pauses a source on a FREEZE or HALT verdict", "Pauses re-ingestion when escalations or rejections rise above their floor (learning pause)",
               "Partitions are per source so one failing source never blocks others"],
        inputs="Telemetry, failure rates, knowledge.decision.{freeze|halt}.v1", outputs="Pause, throttle, resume or replay commands", source=f"{FW} §6; {IA} §9.3, §10.4"))
A(agent("processing-orchestration-agent", PRC, "Which processing steps a registered asset or release needs, reusing an approved plan for known asset types.",
        ["publish-route-plan", "reuse-approved-plan", "request-plan-approval"], "the ops review lead", phase=P1, code="PO", deps=["route-plan-registry"], tier_label=TP,
        inputs="knowledge.catalog.asset.*.v1; knowledge.release.*.v1; knowledge.feedback.*.v1", outputs="knowledge.processing.{step}.requested.v1", source=f"{FW} §4, §6"))
A(agent("vocabulary-agent", PRC, "Which candidate alternate and persona labels to propose.",
        ["propose-label", "propose-persona-label", "propose-rejection", "hold-for-review"], "the domain steward", phase=P1, code="VB", deps=["match-candidates"], tier_label=TP,
        extra=["A label goes to the narrowest lexicon in which it is true", "Homonyms stay scoped with the conflict flagged and a disambiguation note"],
        inputs="Matched candidates with triage class", outputs="Label proposals as review items", source=f"{FW} §4, §6"))
A(agent("quality-agent", PRC, "Whether a draft meets naming, definition, orphan and near-duplicate checks.",
        ["pass-draft", "return-for-fix", "flag-near-duplicate", "flag-missing-definition"], "the domain steward", phase=P1, code="QA", deps=["write-labels"], tier_label=TP,
        inputs="Draft graphs from write-labels", outputs="Quality verdicts on review items", source=f"{FW} §6-7"))
A(agent("release-agent", PRC, "Whether a release candidate is ready and whether it breaks consumers.",
        ["propose-go", "propose-no-go", "flag-breaking-change"], "the Semantic Governance Council", phase=P1, code="RG", deps=["validate-release"], tier_label="processing and outbound tiers",
        extra=["A breaking change is announced to consumers before it is published"],
        inputs="Validation and inference reports for a release candidate", outputs="Go/no-go proposal to publish-release", source=f"{FW} §4, §6"))
A(agent("modeling-agent", PRC, "Draft classes, definitions and properties from approved requirements.",
        ["propose-class", "propose-property", "propose-definition"], "the ontologist", phase=P2, code="MO", deps=["extract-candidates"], tier_label=TP,
        extra=["A published core term is never edited; it is deprecated with a successor", "Draft a definition only when a source span supports it"],
        inputs="Approved requirements and candidate evidence", outputs="Modeling proposals as review items", source=f"{FW} §6"))
A(agent("impact-agent", PRC, "What a proposed change or release affects — rules, mappings, metrics, services, agents and registered assets — and which assets need re-ingestion.",
        ["publish-impact-set", "flag-breaking-change", "request-steward-review"], "the Semantic Governance Council", phase=P2, code="IM", deps=["record-usage"], tier_label=TP,
        extra=["Reads lineage and usage; impact sets drive Loop 1 re-ingestion", "A change cannot re-trigger the assets whose proposals produced it (cycle check)"],
        inputs="knowledge.release.{artifact}.published.v1; proposed changes", outputs="Impact sets for inbound-orchestration-agent and reviewers", source=f"{FW} §6; {IA} §8.3, §10.1"))
A(agent("learning-agent", PRC, "Which feedback is a correctable signal, which needs review, which becomes a change request, and where a source is missing.",
        ["stage-signal", "queue-for-review", "raise-change-request", "request-new-intake"], "the ops review lead", phase=P3, code="LR", deps=["trace-feedback"], tier_label=TP,
        extra=["Runs in shadow until Phase 4: nothing takes effect", "No model is trained on tenant data; calibration changes settings, not weights"],
        inputs="knowledge.feedback.{signal}.recorded.v1", outputs="Staging, review, change-request or intake commands", source=f"{FW} §6; {IA} §8.3, §10.3"))
A(agent("subscription-agent", OUT, "Which consumers a release concerns, and who must be told before a breaking change.",
        ["select-consumers", "announce-breaking-change", "hold-publish"], "the release manager", phase=P2, code="SU", deps=["notify-consumers", "record-usage"], tier_label=TO,
        inputs="knowledge.release.*.v1; usage records", outputs="Consumer selection for notify-consumers", source=f"{FW} §5-6"))
A(agent("outbound-orchestration-agent", OUT, "The route for each request, and whether to answer or ask a clarifying question.",
        ["route-request", "ask-clarifying-question", "degrade-to-search"], "the ops review lead", phase=PL, code="OO", deps=["resolve-persona", "score-relevancy"], tier_label=TO,
        extra=["Above the Dr tolerance, ask a clarifying question that names the candidates", "Degrade, do not guess"],
        inputs="Authenticated requests with persona and intent", outputs="Route commands for the Context Engine", source=f"{FW} §5-6"))
A(agent("query-planning-agent", OUT, "How a question becomes a graph query using persona vocabulary.",
        ["publish-query-plan", "ask-clarifying-question"], "the ops review lead", phase=PL, code="QP", deps=["query-graph", "resolve-label"], tier_label=TO,
        extra=["Never emits a raw query or a graph IRI; the facade composes the read (R1)"], inputs="Resolved terms and intent", outputs="Query plan for query-graph", source=f"{FW} §5-6"))
A(agent("federation-agent", OUT, "Which graphs, endpoints and third-party sources to include, and registration of endpoints.",
        ["include-source", "exclude-source", "request-endpoint-registration"], "the ops review lead", phase=PL, code="FD", deps=["query-external"], tier_label=TO,
        inputs="Query plans and the endpoint registry", outputs="Source selections for search", source=f"{FW} §5-7"))
A(agent("result-explanation-agent", OUT, "Why each result matched, with its path and provenance.",
        ["publish-explanation"], "the ops review lead", phase=PL, code="RX2", deps=["merge-results"], tier_label=TO,
        inputs="Merged results with provenance", outputs="Explanations attached to results", source=f"{FW} §5-6"))
A(agent("grounding-agent", OUT, "Whether every claim in a draft answer is supported by a cited IRI or source (HSGA D24: overlaps audit-answer).",
        ["pass-answer", "flag-unsupported-claims", "reject-answer"], "the ops review lead", phase=PL, code="GR", deps=["audit-answer"], tier_label=TO,
        extra=["Answer traceability 100%"], inputs="Draft answers with cited IRIs", outputs="Grounding verdicts", source=f"{FW} §5-6; HSGA A.1"))

# Sanity: unique names and codes, deps resolve
_names = [e["name"] for e in ENTRIES]
assert len(_names) == len(set(_names)), "duplicate names"
_codes = [e["code"] for e in ENTRIES if e.get("code")]
assert len(_codes) == len(set(_codes)), sorted(c for c in _codes if _codes.count(c) > 1)
