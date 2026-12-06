## Addendum G. System views: data flows, sequences and interfaces

Added in version 7.1. This addendum carries the engineering views that were held only in the Semantic Architecture Explorer (its pages on data flows, sequences, interfaces, downstream paths, dbt, Cortex and the release train), so that the Explorer can be built from this document like the Walkthrough. The Explorer keeps them as clickable views. Each view is redrawn for 7.x: holons run on the semantic architecture fabric, Cortex and Visier are workers (D46, D47), the circuit breaker returns one of six verdicts at the gates of section 16.6, and people close every loop (16.15). Sections 16 and 17 remain the normative text. Where a view here and those sections differ, the sections govern and the view is corrected at the next version. Names, URIs and examples in the views are illustrative.

### G.1 Data flows

Three flows carry everything the architecture does: meaning goes in, meaning goes out, and evidence comes back as learning.

FIGURE:fig19.png:Figure 19. Flow 1, the meaning supply chain. Admission and screening come first; people decide before anything is released.

FIGURE:fig20.png:Figure 20. Flow 2, compile, deliver and read back. The dashed return path turns any difference into a governed change.

FIGURE:fig21.png:Figure 21. Flow 3, evidence, measurement and learning. A trip, a breach or a flag starts a holon; people sign off what is learned.

| Flow | From | To | Payload | Mode and protocol |
|---------------|------------------|------------------|----------------------------------------------|------------------------------------|
| Ingest | Sources | Admission | Documents and feeds with tenant tag and provenance | Batch or event; one connector per source type |
| Propose | Candidates, Cortex AI SQL functions | Review | Terms, evidence spans, match relations | Internal; review service state machine |
| Release | Review, council | Graph store | Versioned changes as KGCL triples | Internal; validated release |
| Compile | Release manifest | Targets | DDL, policies, grants, search metadata, datasets, OSI YAML | Push; CI/CD release train (17.5) |
| Notify | Facade | Consumers, trigger rules | URI, version, release, effective date, never the definition | Event; CloudEvents on the broker or a webhook (17.6) |
| Trigger | Broker, registered sources | Fabric | A matched event, the holon level and the service persona | Event; trigger rule in the SSOT (16.14) |
| Invoke | Callers | Fabric | Turn, decision request, status, approval | Request; invocation services over MCP and REST (16.13) |
| Execute | Fabric | Workers | Governed query under the persona's SKL\_P\_ role | Request; semantic views, Cortex Search, Visier data query tools |
| Pull | Consumer | Facade | Definition, policy answer, persona, metric SQL for a context | Request; REST, GraphQL, MCP |
| Trace | Holons, services, workers | Evidence | Spans, gate results and PROV-O triples | OTLP; PROV-O |
| Propose change | Consumers, drift job, trigger holons | Change request service | Proposal naming term URIs, with evidence | REST; events on submit and decision |

### G.2 Sequence 1: a governed turn

A caller submits a turn; the turn holon runs the four phases on the fabric and asks the circuit breaker for a gate result at each boundary. Figure 22 compresses the twelve lifecycle steps of 16.8 to the calls between components.

FIGURE:fig22.png:Figure 22. A governed turn on the fabric, by SUDA phase. Solid arrows are calls, dashed arrows are returns.

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1, 2 | The turn arrives with a session handle and the caller's identity token | submit-turn (16.13); the persona comes from the token through the Persona service, never from the prompt |
| 3 | Sense gate | G-S: identity, tenant, entitlement logged, input screened, role header matches the persona's projection; HALT if any is missing |
| 4 to 6 | Terms and job are resolved | reverse-engineer-prompt, map-to-holons through the lexicons and mapping graph, map-to-jobs, score-relevancy (Dr), classify-intent |
| 7 | Understand gate | G-U: terms anchored, Dr within tolerance; LOOP once, then CLARIFY with the candidates named |
| 8, 9 | Route and plan | Two-axis routing (16.7), plan and budget, rule versions pinned (step 4a); G-D |
| 10 | Rules and calculations | decision-api resolves rule and parameter versions in force on the question date |
| 11, 12 | Workers execute near the data | Compiled metric SQL on semantic views and Cortex Search under the persona's SKL\_P\_ role; Visier data query tools for workforce metrics (C′); results return as slice evidence |
| 13, 14 | Act gates and verdict | G-A1 source, G-A2 generalize, G-A3 grounding, G-A4 release; one of PASS, LOOP, COMPLY, CLARIFY, FREEZE, HALT |
| 15 | Reply | Output, citations and trace ID to the caller; record-answer writes PROV-O and events (step 11) |

### G.3 Sequence 2: publishing a release

FIGURE:fig23.png:Figure 23. Publishing a release through the eight stages of section 17.5.

| Message | Stage | Implementation |
|------|-----------------|-----------------------------------------------------|
| 1, 2 | Tag | Approved KGCL changes form the release candidate; the manifest lists every URI and version that changed |
| 3 | Validate, compile, contract-test | SHACL, metric-to-term references, binding completeness; compile per target; ANSI lint and size limits |
| 4 | Deploy to non-production | Only the dedicated deploy role writes SKL\_PUB objects |
| 5 to 7 | Evaluate | The gold and red-team sets run through submit-turn on the fabric against non-production workers. Promotion needs MTBH in control, the escape rate Re within tolerance and probe potency Rp above 0.60 (16.15). Recorded in Evidence and as a LangSmith experiment |
| 8 to 10 | Promote and verify | Deploy to production; read back every generated object; any difference fails the release |
| 11, 12 | Announce | skl.release.published; caches are invalidated and design-time trigger rules re-run affected gold-set questions (16.14) |

### G.4 Sequence 3: drift becomes a change request

FIGURE:fig24.png:Figure 24. Drift on a generated object starts a trigger holon, which opens a change request. People decide.

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1, 2 | The nightly job finds an object edited in place | Read-back of every generated object, for example after an accepted Semantic View Autopilot suggestion |
| 3, 4 | The difference becomes an event and a trigger rule starts a case holon | skl.projection.drift-detected; the holon runs under the service persona its trigger rule names (16.14) |
| 5, 6 | The holon compares and assesses impact, then proposes | Projections, personas and clients attached; the proposal names term URIs and carries the query as evidence |
| 7, 8 | Validation and a draft change | Schema; URIs exist at baseVersion, else rejected with the current version; SHACL; draft KGCL change |
| 9 to 11 | Routing and decision | Alternate labels and binding fixes to the steward fast path; term, metric, rule and persona changes to the council; skl.change-request.decided |

### G.5 Sequence 4: an exploratory Cortex agent invokes a decision

Cortex Agents stay for analysts' exploratory self-service (D46). When such an agent needs a governed decision, it is a caller like any other: it invokes the decision and receives a verdict, an output and a trace ID.

FIGURE:fig25.png:Figure 25. An exploratory Cortex agent calls invoke-decision. Only this path needs Snowflake outbound access to the facade.

| Message | What happens | Implementation |
|------|-----------------------------------------|-----------------------------------------------------|
| 1 to 3 | Exploratory analytics | X-Snowflake-Role set to the persona's role; Cortex Analyst writes SQL over a semantic view (C7); rows are a lower trust class and never a governed metric |
| 4, 5 | The agent needs a governed decision | A custom tool (a stored procedure calling the facade) or a native MCP connector calls invoke-decision; the role header must match the persona's projection or G-S refuses the call |
| 6 to 9 | The case holon runs on the fabric | Sense, Understand, Decide, Act with gates G-S to G-A4; a K3 action is held for authorize-action |
| 10 to 12 | The result returns | Verdict, output and trace ID; the agent's answer cites the governed part separately from its exploratory part |

If Snowflake may not call out, the agent cannot invoke decisions; it can still read the lookup tables the release train publishes into SKL\_PUB for definitions, the rule index and entitlements (17.6).

### G.6 Interfaces

FIGURE:fig26.png:Figure 26. Interface map. Callers use the facade; the release train pushes to targets; events notify and consumers pull.

| Interface | Style and protocol | Direction | Authentication | Carries | Status |
|----------------|----------------|----------------|----------------|------------------------------|----------------|
| Invocation services | MCP, REST | Caller to fabric | OIDC; persona from the token | Sessions, turns, decisions, status, approvals, events, evidence (16.13) | Specified in 7.0 |
| SKL tools | MCP (serve-tools) | Consumer to SKL | OIDC; access per tool | policy-answer, persona-resolve, term-lookup, metric-sql | Specified; tool names illustrative |
| Facade API | REST, GraphQL | Consumer to SKL | OIDC, service identity | Definitions (SKOS as JSON-LD), metrics, rules, evaluations | Specified |
| Persona API | REST | Consumer to SKL | OIDC | Persona, subject personas, resolve for a context | Specified |
| Change request API | REST plus events | Consumer to SKL | OIDC; entitlement per kind | Proposal naming term URIs; kinds term.create to persona.update | Specified |
| Events | CloudEvents; webhook | SKL to consumers and trigger rules | Signed delivery; fetch through the facade | URI, version, release, effective date | Broker product open |
| Release artifacts | CI/CD push | SKL to targets | Deploy role | DDL, policies, grants, search metadata, datasets, OSI YAML | Specified |
| Worker execution | SQL, Search API, Visier data query | Fabric to workers | Persona's SKL\_P\_ role per query; Visier tenant credentials | Governed queries, retrieval, workforce metrics | Specified in 7.0 (D46, D47) |
| Snowflake custom tools | Stored procedures calling the facade | Snowflake to SKL | Network integration | invoke-decision and lookups for exploratory agents | Needs outbound network; fallback lookup tables |
| Snowflake managed MCP server | MCP | Client to Snowflake | Role; least privilege per tool | Cortex Analyst, Search, agents, custom tools, SQL | Vendor; semantic views only |
| Telemetry | OTLP; PROV-O | Services to Evidence | Service identity | Spans with skl.\* attributes; gate results; answer traces | Specified |
| Identity provisioning | OIDC; SCIM | Entra to Snowflake | Service identity | People and role membership | Specified |

Every span carries skl.release, skl.rule.uri, skl.persona, a hashed tenant ID and, from 7.0, the holon ID and gate. A CloudEvent never carries a definition; the consumer pulls it, so access control always applies.

### G.7 Cortex as the execution layer: what the SKL generates

The 6.2 Explorer described Cortex Agents as the place Compass runs. Under D46 each Cortex component takes the role below; every object marked generated comes from one SKL release and is read back after deploy.

| Component | Role in 7.x | What the SKL generates or serves |
|------------------|-----------------------------------------|-----------------------------------------------------|
| Semantic views | Governed metrics, called by the fabric directly | Generated view DDL in SKL\_PUB: names from preferred labels, synonyms from alternate labels, URI and version in COMMENT, METRICS in ANSI SQL (17.5) |
| Cortex Search | Retrieval worker for content | Search metadata, filter columns and USAGE grants; entitlement filters projected from the SKL |
| Cortex Analyst | Text to SQL for exploratory analytics (C7) only | The same semantic views; verified queries from the gold set |
| AI SQL functions | Bulk extraction and classification at design time | Candidate store inputs; results go to review |
| Cortex Agents | Analysts' exploratory self-service; a caller of the fabric when a decision is needed | Agent specifications, instructions and profile; tools that call invoke-decision |
| Custom tools | Outbound calls to the facade from Snowflake | Stored procedures; fallback lookup tables when outbound calls are not allowed |
| Managed MCP server | Exposes Snowflake tools to outside clients | Per-tool grants from persona entitlements |
| Roles and policies | Decide row and column access for every query, fabric or agent | SKL\_P\_ roles, row-access policies over the entitlement table, tag-based masking (17.7) |

Risks carried from the 6.2 Explorer, restated for 7.x: a missing or wrong role header falls back silently to a default role, so the fabric sets the role on every query and multi-persona users are in the gold set; semantic views cannot carry rules, so a governed answer never comes from data alone; preview features stay off the critical path.

### G.8 dbt and its semantic layer

dbt is a natural home for transformation, tests and metric execution. The SKL is where meaning, rules and personas are authored, so every tool, dbt included, receives the same thing.

| Concern | SKL (graph) | dbt semantic layer | Snowflake semantic view |
|------------------|------------------------|------------------------|------------------------|
| Terms and definitions | Authored: one steward, URI and version | Descriptions only | Generated: names, synonyms, COMMENT |
| Hierarchies and taxonomies | Authored, with the derivation to BFO | Not held | Not held; one view per domain or persona |
| Metrics and calculations | Authored against term URIs, tool-neutral | Authored and executed (MetricFlow) | Generated and executed |
| Rules and policy | Authored: LKIF, SHACL, SWRL with effective dates | Data tests only; a compile target | Executed as row-access and masking policies |
| Personas and entitlements | Authored | Not held | Roles and grants, generated |
| Golden questions and tests | Authored, with MTBH thresholds | Not held | Verified queries, generated |
| Provenance and change control | KGCL and change requests | Git history | Read-back and drift detection |

Four working rules follow. Keep dbt for transformation and tests, with dbt models bound to concepts and dbt tests as a compile target of SKL rules. Author meaning above it, in OWL, SKOS, SHACL and LKIF. Exchange through OSI YAML as a neutral export on every release, not as the source. Decide per consumer whether a MetricFlow projection is worth adding as a target, judged by the regeneration test and the portability report (17.8). dbt plan and licence facts change; check them against the contract.

### G.9 Explorer pages and their sections

| Explorer page (6.2 numbering) | Section in this document |
|-----------------------------------|-----------------------------------------------------|
| 01 Overview, 02 Scaffold over legacy | Sections 3 and 4; Figure 1 |
| 03 Systems architecture | Section 4.3, Figure 2; Figure 11 |
| 04 Data flows | G.1, Figures 19 to 21 |
| 05 Sequence diagrams | G.2 to G.5, Figures 22 to 25 |
| 06 Interfaces | G.6, Figure 26 |
| 07 to 10 Holarchy, semantic design, lexicon, naming | Sections 5, 6 and 7 |
| 11 to 13 Governance domains and standards | Section 5.2; Addendum D |
| 14 to 17 Tenants, services, extensions, operating model | Sections 8 and 9 |
| 18 to 21 Logic, gateway, compiled governance, agents | Sections 10 and 11 |
| 22, 23 Conversational AI | Section 16 |
| 24 SKL as provider | Section 17.1 to 17.4 |
| 25 dbt | G.8 |
| 26 Snowflake Cortex | Section 16.13; G.7; section 17.7 |
| 27 Release train | Section 17.5 and 17.6; G.3, G.4 |
| 28, 29 Measurement, lifecycle fit | Section 12; section 16.11 |
| 30 Six accelerators | The paragraph below |
| 31 Roadmap and open decisions | Section 13 |
| 32 Release notes | Section 2 |
| 33 Glossary and sources | Addendum E; section 15 |

The Explorer's six accelerators share one governance spine and can be adopted alone or together: the holonic architecture itself (section 5); decision modeling, the weighted and reproducible scoring of investment decisions, which sits outside this document; SSOT rules and logic (section 10); the requirements gateway, RDSG (section 11.1); the PLM dashboard, a KE Workbench tool; and the AI circuit breaker (sections 16.6 and 16.15, Addendum F).
