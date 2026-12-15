# Business Architecture: Version 2.0

Dec 14, 2026 · @jeffrey

## 1. Document control

This is version 2.0 (Draft), issued 2026-12-14, of the Business Architecture: the architecture that connects strategy to execution. It owns two things: strategy (mission, goals, objectives, strategies, courses of action and the capabilities they target) and the execution of change through the portfolio of portfolios. Everything else a business architecture usually covers is referenced from the Semantic Architecture Ecosystem (SAE) member that already owns it. Its metamodel is aligned with the BIZBOK Guide and Gartner. It is built from the PEO Business Architecture Atlas and is the sixth member of the SAE (SAE 2.0, E17).

| **Field** | **Value** |
| --- | --- |
| Document | Business Architecture. Built from the PEO Business Architecture Atlas (demo v1.0, on HSGA v6.1 and the HR Services model). |
| Current version | 2.0 (Draft), issued 2026-12-14. A major change on 1.1: the architecture narrows to strategy and the execution of change, with a metamodel of fifteen classes aligned with the BIZBOK Guide and Gartner (section 4). Metrics, products and service lines, the operating service model, business processes, policies, personas and parties, requirements and value outcomes become references to their owners. Version 1.1 applied the format and versioning of Semantic Architecture 7.2 to version 1.0 and kept its content: the metamodel, strategy, the portfolio of portfolios, the business model and operating service model, three measurement lanes, decisions and risks, change impact simulation, touchpoints with the SAE members and a proposed place in the SAE. |
| Supersedes | 1.1, issued 2026-12-14, which superseded 1.0. The PEO Business Architecture Atlas demo page is the source of 1.0, not an earlier version. |
| Owner | Jeffrey Wallk, as author. The proposed owner role is a business architect with the portfolio office (B7). |
| Status | Draft. Issued for review, not yet reviewed by the governance council |
| Companion | This document is the master. The [Business Architecture](https://ke.enablingvalue.com/Business%20Architecture/Business%20Architecture.html) page (file: Business Architecture.html), the interactive reference with a section navigator and the ten Atlas views, is built from it, carries its version and states nothing this document does not. |
| Related documents | HSGA Build-Out PLM Roadmap: HR360 (3 Nov 2026); Semantic Architecture Roadmap; Semantic Architecture 7.2 (12 Dec 2026); Semantic Architecture Ecosystem 2.0 (14 Dec 2026); Business Architecture metamodel: strategy and change, aligned with the BIZBOK Guide and Gartner (14 Dec 2026); BIZBOK Guide 15.0; Agility Is a Decision Speed Problem (8 Dec 2026); SUDO Agility Blueprint |
| Review cadence | Proposed: at each portfolio gate (M-G1 to M-G4, B-G0 to B-G3), at each annual strategy version and quarterly portfolio review, and on any change class in section 15.1 |

### Versioning rules

- **Number.** MAJOR.MINOR. A major change alters what the architecture owns, a metamodel class or a relation type, or a meta-lifecycle mapping. A minor change adds or extends content, a view, a touchpoint or a decision without breaking those. Wording and correction fixes do not take a new number; record them in the version history as a revision note.
- **Status.** Draft, In review, Approved, Superseded. Only the council moves a version to Approved. Strategy and funding content inside it is approved by the executive sponsor through the planning cycle (5.6).
- **History.** Never edit a past row of the version history. Add a new row at the top.
- **Decisions.** Every open or proposed decision lives in the decision register (section 14). A version is not Approved while a decision it depends on is open.
- **Companion.** The Business Architecture page is rebuilt from this document on every version; it shows the version it was built from.

## 2. Version history

Version 2.0 is the newest row; add each later version above it.

| **Version** | **Date** | **Class** | **What changed** | **Sources** |
| --- | --- | --- | --- | --- |
| 2.0 | 2026-12-14 | Major (scope and metamodel) | Draft. Narrows what the architecture owns to strategy and the execution of change (1, 3.2, 12.1). Replaces section 4 with a metamodel of fifteen classes in two layers, aligned with the BIZBOK Guide 15.0 and Gartner: it owns three of the ten BIZBOK domains (strategies, capabilities, initiatives), adds strategy, course of action, program, work package and gate as classes, and turns nine 1.1 classes (strategic KPI, operational OKR, value indicator, service line, business domain, bounded context, domain service, operational area, system) into references to their owners (4.1, 4.2). Sections 7 and 8 become views over referenced content; 8.4 gives measure targets to the SSOT. Adds 5.7 and decisions B9 to B13 (14.2); B4 is superseded by B12. Updates the SKL binding (13), the touchpoints figure and the glossary. | Owner statement of 14 Dec 2026; Business Architecture metamodel: strategy and change (14 Dec 2026); BIZBOK Guide 15.0; Gartner research abstracts; SAE 2.0 |
| 1.1 | 2026-12-14 | Minor (format and versioning) | Draft. Applies the format and versioning of Semantic Architecture 7.2: document control fields, versioning rules, a Class column in this table, section 14 as roadmap, decisions and risks, a maintenance guide (15), sources as a table (16) and a glossary (Addendum A). Names the Business Architecture page as the companion, built from this version. The architecture content of 1.0 is unchanged. | Semantic Architecture 7.2; SAE Dashboard; Business Architecture 1.0 |
| 1.0 | 2026-12-14 | Major (first issue) | First version. Sets out the business architecture metamodel from the PEO Business Architecture Atlas: strategy (5), the portfolio of portfolios (6), service offerings and the operating service model (7), three measurement lanes (8), decisions, risks and the decision cycle (9), and change impact simulation (10). Places the HSGA build-out roadmaps inside the portfolio of portfolios. Defines touchpoints with the five SAE members (11), proposes its place in the SAE (12) and its SKL binding (13), and decisions B1 to B8 (14). | PEO Business Architecture Atlas demo v1.0; HSGA Build-Out PLM Roadmap: HR360 (3 Nov 2026); Semantic Architecture Roadmap; HSGA Governance Overview v4.0; Agility Is a Decision Speed Problem (8 Dec 2026); SAE 1.2 |

## 3. Purpose and scope

The Business Architecture exists so that a change anywhere in the business can be traced, and tested, from the decision that caused it to the mission it serves. Strategy and change are one connected model in the SKL, linked by reference to the operations, measures and requirements the other architectures own, not three reports.

### 3.1 The problem it solves

Most organizations run several portfolios at once: objectives, investments, capabilities, processes, products and people. Each has its own owners, reports and calendar, and each describes the business in its own terms. The connection breaks at the tactical level, where strategy has to become plans, processes and daily work. Each portfolio can be well run on its own while the organization drifts, because no one sees how a delay in one place affects an objective somewhere else (Agility Is a Decision Speed Problem).

Business agility is therefore a decision cycle, not a delivery method: awareness, understanding, decision and action. The Business Architecture supplies the links that make each step fast:

1. **Awareness.** Run and change signals arrive against the objective they affect.
2. **Understanding.** Every initiative, capability, service and investment is linked to the goal it serves, so a cause can be traced.
3. **Decision.** A choice is tested before it is made, by simulating its impact on the graph (section 10).
4. **Action.** The decision flows into the connected portfolios, so funding, staffing and work change together.

This is the same loop as the SUDO framework (sense, understand, decide, observe and act) applied to the enterprise rather than to one agent.

### 3.2 Scope

- **In scope.** Strategy for the PEO business of Insperity (mission, goals, values, strategies, objectives, courses of action and the capabilities they target), and the execution of change through the portfolio of portfolios (portfolios, programs, initiatives, work packages, gates, dependencies, business and portfolio decisions and portfolio risks), including the HSGA build-out.
- **Referenced, not owned.** Requirements, value and outcomes (Requirements Engineering); business processes, policies, personas and parties, information concepts and the operating service model (the SKL); products and service lines (the business model, in the services and product lines); metrics, including KPI and service-level targets and gate thresholds (Governance, SSOT); the people in each role (the TOM); builds and running components (the ERA). The Business Architecture links to these by versioned reference; it does not hold them.
- **Status of content.** The structure is the architecture. The values loaded in the Atlas demo (mission wording, goals, FY26 objectives, KPI baselines, OKR groupings, systems, service-level figures and PD-series decisions) are illustrative until their owners replace them with governed values (B6). Causal weights marked estimated are uncalibrated.

## 4. The business architecture at a glance

The Business Architecture owns strategy and the execution of change, and nothing else. Its metamodel is fifteen classes in two layers, with capability as the bridge: an objective targets a capability, and an initiative impacts it. The BIZBOK Guide sets the class and relation names; Gartner sets which links must exist (capabilities tied to objectives and used to prioritize investment). Every other part of a business architecture is referenced from the SAE member that already models it.

![The Business Architecture takes three of the ten BIZBOK domains](media/ba_fig04_bizbok_domains.png)

*Figure 1. BIZBOK Guide domains in the SAE · 3 of 10 owned by the Business Architecture*

The figure follows the BIZBOK Guide's own domain figure: four core domains inside, six extended domains around them. Strategies, capabilities and initiatives sit together because they form this architecture's thread from objective to capability to initiative; the seven other domains each name the architecture that models them.

| **BIZBOK domain** | **Where it lives in the SAE** |
| --- | --- |
| Strategies (with goals, objectives, courses of action) | Business Architecture |
| Initiatives (and the portfolios they roll up to) | Business Architecture |
| Capabilities | Business Architecture, as the anchor between strategy and change |
| Value streams, value items, outcomes | Requirements Engineering, for value and outcomes; value streams to confirm (B11) |
| Information | SKL (information concepts) |
| Organization and stakeholders | SKL (party and persona) |
| Policies | SKL (meaning); SSOT (the items that decide) |
| Products | Business model (services and product lines) |
| Metrics | Governance (SSOT) |

### 4.1 Metamodel classes

![The Business Architecture owns strategy and change; the rest is referenced](media/ba_fig05_metamodel.png)

*Figure 2. Business Architecture metamodel · 2 owned layers, 6 referenced architectures*

Strategy reaches change directly too: an objective motivates an initiative, and the initiative realizes the objective. Names follow the BIZBOK Guide; a 1.1 name that differs stays as an alternate label, so Atlas views and queries keep working. Definitions are paraphrased from the BIZBOK 15.0 glossary unless marked as this architecture's own.

**Owned: strategy**

| **Class** | **Definition** | **BIZBOK** | **Gartner** | **In 1.1** |
| --- | --- | --- | --- | --- |
| Mission | Why the business exists, with its vision (own) | Strategy | Mission | Mission |
| Goal | An end toward which effort is directed, in one of four scorecard perspectives | Strategy | Business goal | Strategic goal |
| Value or principle | A guiding value that shapes goals and behaviour (own) | Strategy | None | Value or principle |
| Strategy | A plan that brings goals, policies and action sequences into a whole | Strategy | Business strategy | New |
| Objective | A quantitative, measurable result that defines strategy, set for one plan year | Strategy | Business objective | Annual objective |
| Course of action | A sequence of activities planned to achieve an objective | Strategy | None | New |
| Capability | An ability the business has or exchanges to achieve a purpose or outcome | Capability | Business capability | Capability |

**Owned: execution of change**

| **Class** | **Definition** | **BIZBOK** | **Gartner** | **In 1.1** |
| --- | --- | --- | --- | --- |
| Portfolio of portfolios | The one enterprise portfolio, balancing change against run (own) | Initiative | Investment portfolio | Portfolio of portfolios |
| Portfolio | A gated change portfolio, or the run portfolio (own) | Initiative | Portfolio | Portfolio |
| Program | A workstream that spans portfolios, such as a roadmap track (own) | Initiative | Program | A level, not a class |
| Initiative | A course of action selected for execution; alternate label project | Initiative | Initiative or investment | Project |
| Work package | A deliverable inside an initiative, accepted in the REG (own) | Initiative | None | A level, not a class |
| Gate | A point where a portfolio or initiative passes on measured evidence (own) | Initiative (decision model) | Stage gate | Named, not a class |
| Decision | A business or portfolio decision (own) | Initiative (decision model) | Decision | Decision |
| Risk | A threat to delivery or to a value (own) | None | Risk | Risk |

**Referenced, not owned.** Each is a versioned reference to a released artifact in its owner's store, under the SAE's pin-don't-copy rule.

| **Referenced** | **Owner** | **The Business Architecture uses it to** |
| --- | --- | --- |
| Requirements, stakeholder needs, acceptance criteria | Requirements Engineering (REG) | Trace an initiative's scope; pass a gate on verification results |
| Value and outcomes | Requirements Engineering | Say what an initiative is meant to achieve |
| Business processes | SKL | Show where change lands |
| Policies | SKL (meaning); SSOT (the items that decide) | Guide objectives and constrain initiatives |
| Personas and parties (organizations, business units, stakeholders) | SKL | Name sponsors, owners of capabilities and who receives value |
| Operating service model (domains, bounded contexts, domain services, operational areas, systems) | SKL (HR Services ontology) | Show which services an initiative changes and which realize a capability |
| Products and service lines | Business model (services and product lines) | Show which offerings change affects |
| Metrics: KPIs, OKRs, value indicators, service-level and gate thresholds | Governance (SSOT) | Measure objectives and decide gates |
| People in owner roles; the portfolio board | TOM | Own each strategy and change item |
| Builds and running components | ERA | Complete work packages |

### 4.2 Relationships

Nineteen relations inside the model, and twelve edges across to the other architectures. Inside, the Guild's names are preferred and the 1.1 names stay as alternate labels (initiative impacts capability was project uplifts capability). Across, every edge is a typed, versioned reference with one of the SAE's three propagation kinds.

| **From** | **Relation** | **To** | **Source** |
| --- | --- | --- | --- |
| Goal | realizes | Mission | 1.1 |
| Value or principle | guides | Goal | 1.1 |
| Strategy | achieves | Objective | Guild |
| Objective | advances | Goal | 1.1 |
| Course of action | pursues | Objective | New (BIZBOK definition) |
| Objective | targets | Capability | Guild; Gartner ties capabilities to objectives |
| Objective | motivates | Initiative | Guild |
| Initiative | realizes | Objective | Guild |
| Initiative | executes | Course of action | New |
| Initiative | impacts | Capability | Guild (was uplifts) |
| Initiative | rolls up to | Portfolio | 1.1 |
| Initiative | belongs to | Program | New |
| Program | spans | Portfolio | New |
| Portfolio | rolls up to | Portfolio of portfolios | 1.1 |
| Initiative | has | Work package | New |
| Initiative | precedes | Initiative | 1.1 (53 in the Atlas) |
| Portfolio, Initiative | closes at | Gate | New |
| Decision | constrains; is a precondition of | Initiative; Decision | 1.1 |
| Risk | threatens; erodes | Initiative; Value or principle | 1.1 |

| **Edge across** | **Owner of the target** | **Propagation** |
| --- | --- | --- |
| Objective is measured by a KPI | Governance (SSOT) | Breaks |
| Gate passes on a threshold | Governance (SSOT) | Breaks |
| Gate passes on verification results | Requirements Engineering (REG) | Breaks |
| Initiative scope traces to stakeholder needs and outcomes | Requirements Engineering | Requires review |
| Objective is guided by a policy | SKL | Requires review |
| Initiative changes a service or business process | SKL | Requires review |
| Capability is realized by a domain service | SKL | Requires review |
| Capability uses an information concept | SKL | Requires review |
| Initiative is sponsored by a party (business unit) | SKL | Informs |
| Initiative affects a product or service line | Business model | Requires review |
| A strategy or change item has an owner role | TOM | Requires review |
| Work package is completed by an accepted build | ERA | Informs |

### 4.3 Alignment with the BIZBOK Guide and Gartner

- **BIZBOK Guide 15.0.** The Guild's ten domains are four core (organization, capabilities, value streams, information) and six extended (stakeholders, strategies, policies, products, initiatives, metrics). This architecture holds strategies, capabilities and initiatives, and the Guild's core-metamodel links between them; the other seven are cross-mapped by reference.
- **Gartner.** Business capability models anchored to business objectives, and capability-based investment decisions made through portfolios. Gartner terms are alternate labels; no Gartner-only class is added.
- **Atlas.** The Atlas demo, built on the 1.1 metamodel, loads 252 resources and 909 relations; 832 of the relations (92 percent) are curated and 77 carry an estimated weight. Its views keep working: referenced classes are read from their owners' released versions.

### 4.4 Reading the graph

- **Upstream** of any element is what drives it; **downstream** is what it moves. A click in any Atlas view lights both, because each element is one SKL resource shown in every view.
- **Curated** relations are governed assertions. **Estimated** relations (OKR to KPI, KPI to objective, service line to KPI, risk) carry an uncalibrated weight; any conclusion that depends on one is marked, and a determinism ratio reports how much of an impact rests on curated relations only (section 10).
- **Run and change meet in the graph.** The run portfolio's service lines and the change portfolios' projects roll up to the same portfolio of portfolios, and projects land on the services that realize those service lines.

## 5. Strategy

Strategy is a balanced-scorecard map anchored on the mission: four goals, six FY26 objectives, nine strategic KPIs and nine capabilities, guided by nine values. All values below are the Atlas demo's illustrative content (B6).

### 5.1 Mission and goals

Mission (placeholder wording, to be confirmed against the corporate charter): help businesses succeed so communities prosper.

| **ID** | **Goal** | **Perspective** |
| --- | --- | --- |
| G1 | Win and keep clients through trusted service | Client |
| G2 | Be the most trusted compliance partner in the market | Internal process |
| G3 | Run a governed, AI-enabled HR platform | Learning and growth |
| G4 | Grow profitably at scale | Financial |

### 5.2 Annual objectives and strategic KPIs

Strategic KPIs are Governance (SSOT) items, targets included; this architecture owns which objective each measures. The values are the Atlas demo's illustrative content (B6).

| **ID** | **FY26 objective** | **Advances** | **Measured by** |
| --- | --- | --- | --- |
| O1 | Launch governed Compass to pilot clients | G1, G3 | K4, K6 |
| O2 | Put HR360 on a governed SKL as single source of truth | G3, G2 | K6, K7, K9 |
| O3 | Make compliance response faster and fully auditable | G2 | K2, K3, K9 |
| O4 | Raise client health and retention | G1, G4 | K1 |
| O5 | Measure values and culture without compromising privacy | G3 | K8 |
| O6 | Lower cost-to-serve per worksite employee | G4 | K4, K5 |

| **ID** | **Strategic KPI (SSOT)** | **Target** | **Current** |
| --- | --- | --- | --- |
| K1 | Client retention rate | 90% or more | 86% |
| K2 | Missed statutory deadlines | 0 | 3 a quarter |
| K3 | Audit-evidence preparation time | 55% lower | baseline |
| K4 | Employee self-service deflection | 40% or more | 12% |
| K5 | Cost-to-serve per worksite employee | 8% lower | baseline |
| K6 | MTBH aggregate trust (5D) | 96% or more | not yet measured |
| K7 | Dashboards on governed definitions | 100% | 31% |
| K8 | Employee NPS (eNPS) | 52 or more | 44 |
| K9 | Law change to production policy | 5 days or less | about 45 days |

The Business Architecture owns only which objective each KPI measures. The KPI's identity and definition live in the SKL, its formula and target in the SSOT, and the person accountable for it in the TOM (section 8.4, B12).

### 5.3 Values and principles

Nine values guide the goals: Integrity, Respect, Achieving Goals, Commitment, Accountability, Innovation, Embracing Change, Contributing to Communities and Perseverance. Three of them are also typed as objectives (Achieving Goals, Innovation, Contributing to Communities), because they have outcomes as well as behaviours. Each value is evidenced by one or more of 16 value indicators (section 8.3).

### 5.4 Capabilities

| **ID** | **Capability** | **Enables** |
| --- | --- | --- |
| C1 | Single source of truth for policy | O2, O3 |
| C2 | Personal-model-driven compliance | O3 |
| C3 | On-demand compliance training | O3 |
| C4 | Continuous values measurement | O5 |
| C5 | Faster, auditable compliance response | O3 |
| C6 | Analytics you can trust | O2, O4 |
| C7 | Governance that scales | O2 |
| C8 | Trusted HR assistant (Compass, MTBH-governed) | O1, O6 |
| C9 | Co-employment tenant isolation | O1 |

Capabilities are impacted by initiatives (63 relations, called uplifts in 1.1) and are the bridge between change and strategy: an initiative that impacts no capability and delivers no key result has no line of sight to an objective.

### 5.5 Line of sight

Every element below the mission must reach it through typed relations: initiative to capability or key result, capability to objective, KPI to objective, objective to goal, goal to mission. A proposed meta-check fails any initiative without that path (MC-13, section 12).

### 5.6 Planning cycle

- **Annual.** Goals, objectives, strategies, courses of action and capability priorities are set for the plan year and released as one strategy version; KPI targets are set in the SSOT for the same year.
- **Quarterly.** Objectives and the portfolio mix are reviewed; changes to a released objective are a new version with an effective date.
- **Weekly.** Leaders ask three questions of the graph: what changed, why, and what are we going to do about it (section 9.3).

### 5.7 Strategies and courses of action

New in 2.0. A strategy brings goals, policies and action sequences into a whole and achieves objectives; a course of action is the sequence of activities planned to achieve one objective, and an initiative executes it once selected. The Atlas holds none yet: the first strategy version of the planning cycle (5.6) records them, with their objectives, before initiatives are funded against them.

## 6. Execution: the portfolio of portfolios

All change, and the service delivery it changes, rolls up to one enterprise portfolio: the Enterprise Change and Service Delivery Portfolio. Gated change portfolios sit beside a continuous run portfolio, so an initiative and the service it disrupts are seen in the same place.

![Change and run roll up to one enterprise portfolio](media/ba_fig07_portfolio_v2.png)

*Figure 3. Portfolio of portfolios · 3 portfolios under 1*

The HSGA build-out is the main change program today; its releases are the gated portfolios, and dashed releases are proposed. Its initiatives change the services that the run portfolio's service lines depend on.

### 6.1 Levels

From 2.0, program, work package and gate are classes of their own (4.1), and project carries the BIZBOK name initiative.

| **Level** | **What it is** | **Closes or reviews at** | **Example** |
| --- | --- | --- | --- |
| Portfolio of portfolios | The one enterprise portfolio; balances change against run | Quarterly portfolio review | Enterprise Change and Service Delivery Portfolio |
| Portfolio | A gated change portfolio, or the run portfolio | Its gate, with measured criteria | Phase 1, Compass MVP; MVP1, HR360 on the SKL; Service Delivery (Run) |
| Program | A workstream that spans portfolios | The portfolio gates it feeds | Semantic services; governance across five domains; inbound services track |
| Initiative (project) | A unit of change with an owner, a key result and dependencies | Its PLM stage gates | ISP-08 SHACL-to-policy compilation pipeline |
| Work package | A deliverable inside an initiative | Its acceptance in the REG (section 11) | Compiled policy registry |
| Gate | A point that passes on measured evidence | Its criteria, as REG acceptance criteria and SSOT thresholds (6.3) | Gate 1; M-G4 |
| Service line (run, referenced) | An offering in continuous delivery, from the business model | Its service-level expectation, an SSOT measure | Benefits, SLE 98.1% against 99.0% |

### 6.2 The portfolios today

The HSGA build-out is described three ways in the sources, and all three describe the same change. Until B3 reconciles them, the Business Architecture holds them as one change program with three views:

| **View** | **Source** | **Structure** | **Gates** |
| --- | --- | --- | --- |
| Phases | Atlas, from the Insperity HSGA PLM roadmap | Four gated portfolios, 28 initiatives (ISP-01 to ISP-28): Phase 0 Foundation (months 1 to 2, 5 initiatives), Phase 1 Compass MVP (months 3 to 6, 7), Phase 2 Expansion (months 7 to 12, 9), Phase 3 Enterprise Holarchy (months 13 to 18, 7) | Gate 0 to Gate 3 |
| Releases | HSGA Build-Out PLM Roadmap: HR360 (3 Nov 2026) | MVP1, HR360 on the SKL (2 Nov 2026 to 22 Jan 2027); semantic services baseline (9 Nov 2026 to 24 May 2027); MVP2 (proposed, Feb to May 2027); agent fabric (proposed, from Jun 2027). Four workstreams cross every release: semantic services, governance, operating model, HR360 | M-G1 to M-G4; B-G0 to B-G3 |
| Tracks | Semantic Architecture Roadmap | Ten tracks: HR360 MVP1; governance and decisions; inbound, processing and outbound services; C&DI (SUDA holon and breaker); SKL releases; publishing and analytics lanes; downstream integration; IT adoption gates | The roadmap's gate list |

Two more portfolios sit beside it. **Service Delivery (Run)** holds the nine service lines (section 7). **Architecture change** holds changes to the architectures themselves: the SAE adoption waves 1 to 6, issued 12 to 14 Dec 2026, and the items still open after them.

### 6.3 Gates

Every change portfolio closes at a gate that passes on measured evidence, never on a date alone. Examples: Gate 1 passes when MTBH\_WHERE is 99.5% or more, MTBH\_WHAT 97% or more, 95th-percentile answer time 3 s or less, breaker trip rate 2% or less, self-service deflection 40% or more and there are zero cross-tenant incidents; M-G4 passes when five scenarios pass live and the after report meets targets or explains each gap. Gate criteria are acceptance criteria in the REG, and their thresholds are SSOT items (section 11); the gate itself, and what closes at it, belong to this architecture.

### 6.4 Dependencies and the critical chain

Finish-to-start dependencies are the `precedes` relation (53 in the Atlas). An initiative starts at the later of its portfolio window and its predecessors' finish; the chain that sets the end date is the critical chain. Work packages come from each initiative's deliverables, so a slip is visible at the level where it happens and is carried forward to every dependent initiative and gate.

### 6.5 Nine dimensions

Each initiative is scored on nine dimensions computed from the graph, not typed into a spreadsheet; they change when the graph changes. The classic two-dimensional value against risk grid is one projection of them.

| **Dimension** | **Computed from** |
| --- | --- |
| Strategic alignment | FY26 objectives reached with impact 0.15 or more, out of six |
| KPI value | Sum of impact on strategic KPIs |
| PLM readiness | Initiative maturity from the PLM assessment |
| Delivery risk | Priority, size, readiness, dependencies and threatening risks |
| Operational change load | Services changed plus the operational areas that run them |
| Values alignment | Values reached with impact 0.1 or more, out of nine |
| Dependency centrality | Number of initiatives downstream by `precedes` |
| Decision exposure | Open or proposed decisions that constrain it |
| Schedule pressure | Months its planned finish runs past its portfolio window |

The formulas are SSOT calculations; the Business Architecture owns which dimensions are used and how they are read (B12).

## 7. Where change lands: offerings and operations (referenced)

From 2.0 the Business Architecture does not own this content. Service lines and products are concepts of the business model; domains, bounded contexts, domain services, operational areas, processes and systems are modeled in the SKL (HR Services ontology). This section is the view of where change lands, read from those owners; the figures are the Atlas demo's illustrative values.

Change is only real when it lands on the services the business runs. Nine service lines are realized by 74 domain services in 17 bounded contexts and 8 domains, run by 11 operational areas and supported by 16 systems. 94 `changesService` relations show where the portfolio is changing them.

### 7.1 Service lines

A service line is an offering in the business model. Its service-level expectation (SLE) is the run-side health signal, an SSOT measure, and it drives one or more strategic KPIs. Figures are the Atlas demo's illustrative values (B6).

| **Service line** | **SLE** | **Target** | **Bounded contexts** | **Drives** |
| --- | --- | --- | --- | --- |
| Payroll | 99.6% | 99.5% | Payroll processing and multi-state tax; time, attendance and leave | K5, K1, K2 |
| Benefits | 98.1% | 99.0% | Group health and welfare sponsorship; retirement and 401(k) MEP | K1, K4 |
| Talent Management | 96.4% | 95.0% | Talent acquisition and onboarding; learning, performance and succession | K8, K1 |
| HR Compliance | 97.2% | 99.0% | Co-employment liability and employment practices; workers' compensation and worksite safety | K2, K3 |
| Training | 94.0% | 95.0% | Training and coaching delivery | K8, K3 |
| Coaching | 92.5% | 90.0% | Training and coaching delivery | K8 |
| Monitoring | 95.8% | 97.0% | Performance monitoring and measurement; values monitoring and measurement | K3, K6 |
| Measurement | 93.1% | 95.0% | Performance monitoring and measurement | K7, K8 |
| Values Stewardship | 90.2% | 92.0% | Values promotion and culture; values monitoring; privacy-preserving people analytics | K8 |

Six of the nine are below their SLE target. Adding change to an offering already below target raises run risk, which is why the run portfolio and the change portfolios share one portfolio of portfolios.

### 7.2 Operating service model

The operating model follows domain-driven design and is the HR Services ontology in the SKL, used as is:

- **8 business domains:** workforce administration and payroll; employee benefits and retirement sponsorship; government compliance and employer risk management; talent management and organizational development; client relationship and business development; HR technology platform and employee experience; workforce development, coaching and performance measurement; organizational values, culture and ethics stewardship.
- **17 bounded contexts** that each provide a set of services.
- **74 domain services**, each with its processes (148 mapped), operated by one or more of **11 operational areas** (for example payroll tax accounting and treasury; benefits plan underwriting and carrier relations; employee privacy and people-data protection).
- **16 systems and assets**, including the payroll and tax engine, benefits administration (carrier EDI 834), the 401(k) recordkeeper, the CRM, Box AI content cloud, the SKL in GraphDB, Visier and Compass.

### 7.3 Where change lands

- An initiative **changes services** (94 relations) and **modifies systems** (30). The services it changes tell operations which offerings, operational areas and processes must absorb it.
- The run-change heat map counts, for each service line and change portfolio, the initiatives whose changes land in that offering's services. A dense cell on an offering below its SLE is a portfolio decision, not an operations surprise.
- The anchor domain for the HSGA build-out is employee benefits and retirement sponsorship (HR360 PLM roadmap); payroll, compliance, client relationship and HR technology enter as slices, and talent, workforce development and ethics as references only.

### 7.4 What operations gives back

Operations returns SLE actuals, issue queues, breaker trips and operating measures to the graph. These are the awareness signals of the decision cycle (section 3.1): they reach the KPI, objective and portfolio they affect without a monthly pack.

## 8. Measurement: three lanes into the strategic KPIs (referenced)

From 2.0 every measure, its target included, is a Governance (SSOT) item. The Business Architecture owns only the links that put a measure on a lane: which objective a KPI measures, and which initiative delivers a key result.

Three measurement lanes converge on the same nine strategic KPIs, so every KPI shows which change, which service and which behaviour moves it.

| **Lane** | **Path** | **Signal** | **Relations** |
| --- | --- | --- | --- |
| Change | Initiative key result → operational OKR → strategic KPI → objective → goal | 28 initiative key results into 7 OKRs | deliversKeyResult, contributesTo, measures |
| Run | Service line SLE → strategic KPI → objective → goal → mission | 9 service-level expectations | drivesKPI, measures |
| Values | Value indicator → value → goal or mission | 16 privacy-safe indicators | evidences, guides, reflectedIn |

### 8.1 Change lane

Each initiative delivers one key result into one of seven operational OKRs (for example R1 policy is a single source of truth; R2 Compass answers are trusted; R4 compliance evidence assembles itself). OKRs contribute to KPIs through estimated relations, so a change-lane conclusion is directional until those weights are calibrated (B5).

### 8.2 Run lane

Service-level expectations are the run portfolio's measures. They come from the TOM's operating measures for service levels, and their targets are SSOT items; the Business Architecture owns only which KPI each one drives.

### 8.3 Values lane

Values are measured without surveillance. Each indicator states its collection mode, and none scores an individual's values from the content of their work:

- **Anonymous survey responses,** for example speak-up confidence, the respect and inclusion index, and the innovation and resilience climate score.
- **Aggregations of existing HR system-of-record data,** for example ethics training completion and leader action-plan closure.
- **Organizational outcome metrics,** for example team and company OKR attainment, and improvement ideas implemented.
- **Voluntary opt-in self-report,** for community impact.
- **Manager observation of ordinary work conduct,** for values-in-action behavioural evidence.

Results are suppressed below a minimum group size, and contributing to communities is measured at the organizational level only.

### 8.4 Who owns what in a measure

| **Part of a measure** | **Owner** |
| --- | --- |
| Identity, label and definition | Semantic Architecture (SKL measure identity) |
| Formula, parameters, template and target | Governance (SSOT calculation) |
| The objective it measures and its place in the lanes | Business Architecture |
| The person accountable for it | TOM |
| The running job that computes it | ERA (measure jobs in the governance engineering lane) |

## 9. Decisions, risks and the decision cycle

Decisions are first-class nodes in the same graph as the work they govern. A decision constrains initiatives and portfolios, and may be a precondition of other decisions, so deferring it has a reach that can be counted.

### 9.1 Decisions

The Atlas holds 15 decisions: 9 architecture decisions from the HSGA v6.1 register (D-series) and 6 illustrative portfolio decisions (PD-series). 9 `preconditionOf` relations link decisions to decisions, and 32 `constrains` relations link them to initiatives and portfolios.

| **Kind** | **Owned by** | **Examples** |
| --- | --- | --- |
| Business and portfolio decisions | Business Architecture | PD1 fund the Compass pilot for 3 to 5 client companies (Decided); PD3 Gate 1 go or no-go (Open); PD5 sequence the 50-state rollout by regulatory density (Proposed) |
| Architecture decisions | The member whose register holds them | D9 adopt the lexicon-layer pattern; D14 may an ontology exist at the enterprise tier (Semantic Architecture); E1 to E19 (SAE) |

The Business Architecture links to architecture decisions but never restates them (B8). The reach of a decision is the number of downstream elements a deferral would touch, and the objectives it exposes.

### 9.2 Risks

Seven portfolio risks threaten initiatives (20 relations) and erode values (13). Their weights are estimated.

| **ID** | **Risk** | **Likelihood** | **Impact** | **Mitigation** |
| --- | --- | --- | --- | --- |
| RK1 | Cross-tenant data exposure at the co-employment boundary | Low | High | SAML identity registry, MTBH\_WHERE scoring at 99.5% or more, hard-stop incident response |
| RK2 | LKIF norm drift against fast-moving state regulation | Medium | High | Domain governance review cadence; discovered entities validated before KGCL admission |
| RK3 | AI over-trust on compliance or benefit decisions | Low | High | Phased trust ladder; Simplex action gate on every irreversible action |
| RK4 | Ontology and domain-model sprawl across practice areas | Medium | Medium | Shared holonic grammar governed centrally; domains compose through protocol |
| RK5 | HR admin and employee adoption, change fatigue | Medium | Medium | Feedback loops from pilot day 1; role-adapted interface per persona |
| RK6 | PII and benefits data security exposure | Low | High | Zero-trust access, PEP-enforced role scoping, encryption at rest and in transit |
| RK7 | Carrier and vendor identifier churn | Medium | Medium | Mediation layer decouples the canonical entity model from vendor identifiers |

### 9.3 The decision cycle

The weekly cycle runs on the graph, one objective at a time if need be:

1. **Awareness.** What changed: SLE actuals, KPI movements, slipped work packages and new risks, each arriving against the objective it affects.
2. **Understanding.** Why: walk upstream from the moved KPI or objective to the initiatives, services, decisions and risks that drive it.
3. **Decision.** What to do: simulate two or more options (section 10) and compare their impact before committing money or people.
4. **Action.** Record the decision as a node, apply it to the connected portfolios, and let the next awareness signal show whether it worked.

The cycle is judged by its speed: if the three weekly questions take days to answer, that is the first gap to close.

## 10. Change impact simulation

A proposed change is tested on the graph before it is made: the shock is propagated along typed, weighted relations to every initiative, capability, service, offering, OKR, KPI, objective and portfolio it reaches, with its strongest causal path and a determinism ratio. Services, offerings and measures are referenced content; the walk reads them from their owners.

### 10.1 Scenarios

| **Scenario** | **Trigger** | **What propagates** |
| --- | --- | --- |
| Delay an initiative | An initiative slips by 1 to 6 months | The schedule is recomputed; every dependent initiative slips; slipped initiatives shock what they deliver; gates newly missed are listed |
| Descope or defund an initiative | 10% to 100% of scope cut | Lost key results, capabilities and service changes |
| Defer or reverse a decision | A decision's severity, 20% to 100% | Constrained initiatives and dependent decisions, then their downstream |
| Disrupt a service | A run service, 20% to 100% | The service line and its KPIs, plus every initiative changing that service |
| A risk materialises | A risk's severity, 20% to 100% | Threatened initiatives and eroded values |

### 10.2 How impact is computed

- Impact is the product of relation weights along the strongest path from the trigger, kept while it is 0.04 or more and for at most ten steps.
- Schedule impact is computed separately from the dependency network and then fed in as shocks, so a delay is not counted twice.
- **Determinism ratio** = impact that rests only on curated relations, divided by total impact. A ratio below about 0.6 means the conclusion depends mostly on estimated weights and should be read as direction, not size.

### 10.3 The same walk as the SAE impact walk

The SAE's impact walk (SAE section 10) runs on released artifacts across all six members: a change to an SSOT item reaches the builds that compiled it and the running services that carry it (realizes edges, SAE 8.2). The business simulation continues that walk upward: from the running service to the service line, KPI, objective and goal. Together they answer one question end to end: if this rule, requirement or decision changes, which objectives are at risk and which portfolio decisions must be revisited.

## 11. Touchpoints with the other architectures

The Business Architecture says why change is made and how it is carried out; the other five members say what things mean, how logic works, what is engineered, who does it and how it is built. Every touchpoint is a typed edge to a released version, using the SAE's three propagation kinds (SAE 8.1); section 4.2 lists each edge.

![Every touchpoint is a typed edge to a released version](media/ba_fig06_touchpoints_v2.png)

*Figure 4. Touchpoints · the Business Architecture and the five other members*

Each line carries the strongest propagation on that touchpoint: a gate or KPI breaks when the REG evidence or SSOT measure it points at changes; a business artifact needs review when an SKL definition or a TOM role changes; a build only informs the work package it completes.

| **Member** | **Business Architecture gives it** | **Business Architecture takes from it** | **Edges and propagation** |
| --- | --- | --- | --- |
| Semantic Architecture | Strategy and portfolio instances to publish and query; the change portfolio that its own roadmap sits in | Meaning and identity of every business class and measure; the HR Services ontology (domains, contexts, services, operational areas, processes); policies, personas and parties; IRI rules; the impact walk service | Business instance is typed by an SKL class: **requires review**. Initiative changes an SKL service or process: **requires review** |
| Requirements Engineering (REA) | Stakeholder needs from each initiative's scope; gate criteria to become acceptance criteria; the objective and capability each need serves | Baselines and verification results that show a work package is done and a gate's criteria are met; value and outcomes | Stakeholder need traces to an objective or capability: **requires review**. Gate passes on REG verification results: **breaks** |
| Governance (SSOT) | Business rules to encode (for example PD2, most-stringent-rule precedence); measures and gate thresholds that need a formula; causal weights to calibrate | KPI, OKR and SLE measures with their targets, the nine portfolio dimensions, gate thresholds, weight calibration | Objective or gate points at an SSOT measure version: **breaks**. Business rule implemented by an SSOT item: **requires review** |
| Target Operating Model (TOM) | Owner roles it names for goals, objectives, portfolios, programs and initiatives; the portfolio board as a body | People assigned to those roles; operating measures for service levels; who disposes an impact set and how quickly | Business artifact names an owner role: **requires review**. SLE reads a TOM operating measure: **informs** |
| Engineering Realization (ERA) | Which initiative and work package commissioned each build; priority order across initiatives | Build runs and accepted builds that complete work packages; the running components that change services | Running component realizes a business service and a work package: **informs** upward, **requires review** downward |
| Business model and Personas and Jobs (outside the six) | Initiatives that affect products, service lines and the services jobs are performed through | Products and service lines; personas and jobs that consume services and offerings | Initiative affects a product or service line: **requires review**. Service supports a job: **informs** |

### 11.1 The thread from strategy to a running service

1. An **objective** targets a **capability**, which an **initiative** in a gated **portfolio** impacts.
2. The initiative's scope becomes **stakeholder needs** in the REG, each tracing back to the objective; its gate criteria become **acceptance criteria**.
3. The rules and calculations it needs are **SSOT items**; the terms it uses are **SKL concepts**.
4. The ERA **builds** from the released baseline; the accepted build is a **running component** that completes a **work package** and realizes the business **service** the initiative said it changes.
5. The service realizes a **service line**, whose SLE and KPIs report back to the objective; the **owner** of each step is a TOM role.

### 11.2 Two new realizes edges

To close the thread, SAE section 8.2 gains two edges per running component: the work package that commissioned it, and the business service it realizes. With them, MC-08 (realization chain) reaches from a running component to the objective it serves.

### 11.3 The architectures' own roadmaps are portfolios

The build-out of each member (the HR360 PLM roadmap, the Semantic Architecture Roadmap, the SAE change list) is a change portfolio inside the Business Architecture's portfolio of portfolios. Its initiatives carry the same metamodel as business initiatives: an owner, a key result, the capabilities they impact and the services they change. That is how architecture work earns its place against business work in one portfolio review.

## 12. Place in the SAE

The Business Architecture is the SAE's sixth member (SAE 2.0, E17; B1). It takes ground no member holds, strategy and the execution of change, and adopts the SAE's header, edges, lifecycle and meta-checks like the other five.

### 12.1 Proposed authority row (SAE 6.1)

| **Architecture** | **Authoritative for** | **Store** | **Change cycle** | **Owner role** |
| --- | --- | --- | --- | --- |
| Business | Strategy: mission, goals, values, strategies, objectives, courses of action, capabilities and their line of sight. Change: the portfolio of portfolios, portfolios, programs, initiatives, work packages, dependencies, gates, business and portfolio decisions, portfolio risks | Business architecture graph (ba: module) in the SKL GraphDB | Annual strategy version; quarterly portfolio review; gates per portfolio | Business architect with the portfolio office (proposed, B7) |

The row in SAE 2.0 also claims the business model, the operating service model and KPI and service-level targets. From this version those belong to their owners (B9, B12); the SAE takes the narrower row as SAE 3.0 or as an amendment to draft SAE 2.0 (B13).

### 12.2 Meta-lifecycle mapping (SAE 9.2)

| **Draft** | **Candidate** | **Released** | **Deprecated** | **Retired** |
| --- | --- | --- | --- | --- |
| Proposed (a strategy item drafted; an initiative in discover) | In planning or gate review | Approved: a strategy version in force for its plan year; an initiative funded in its portfolio | Superseded by the next strategy version; an initiative closing | Closed or withdrawn, kept for lineage |

An initiative's PLM stages (discover, define, design, develop, deliver, run) are its delivery progress, not its lifecycle state: a funded initiative is Released at every stage.

### 12.3 Header, edges and change flow

- **Header (SAE 7.1).** Business artifacts carry the common header; Owning architecture gains Business as a value.
- **Edges (SAE 8).** The touchpoints in sections 4.2 and 11 use the three propagation kinds, and the two new realizes edges extend SAE 8.2.
- **Change flow (SAE 10).** When an impact set reaches an objective or a gate, the portfolio office disposes it at the next portfolio review, or at once if a gate is due.

### 12.4 Proposed meta-checks

| **ID** | **Check** | **Fails when** | **Effect** |
| --- | --- | --- | --- |
| MC-13 | Line of sight | A funded initiative rolls up to no portfolio, or delivers no key result and impacts no capability | Blocks |
| MC-14 | Change lands | A funded initiative names no service it changes and is not marked as non-operational | Warns |
| MC-15 | Measured objective | A released objective has no strategic KPI, or a KPI has no SSOT calculation | Blocks |

### 12.5 Changes the other members would make

| **Member** | **Change** |
| --- | --- |
| SAE | Add the Business Architecture as section 5.6, its authority row, lifecycle row and MC-13 to MC-15; extend 8.2 with the two realizes edges (done in SAE 2.0). From 2.0: narrow the Business row to strategy and change, and revise E19 so the whole measure sits with the SSOT (B12, B13) |
| Semantic Architecture | Hold the ba: module classes and relations in the SKL; extend the impact walk across business edges; settle where business instances live (B2) |
| Requirements Engineering | Add a trace from a stakeholder need to the objective or capability it serves; take gate criteria as acceptance criteria |
| Governance (SSOT) | Hold KPI, OKR and SLE measures with their targets, the nine portfolio dimensions, gate thresholds and causal-weight calibration as SSOT items |
| TOM | Add the business architect, the portfolio office and the portfolio board; assign owners for goals, objectives, portfolios, programs and initiatives |
| ERA | Stamp each build run with the work package that commissioned it, and each running component with the business service it realizes |

## 13. SKL binding

Nothing in the Business Architecture is drawn by hand: every view is a query over one graph. Strategy and change are a thin business-architecture module (`ba:`) that imports HSGA core; referenced content stays in its owners' graphs (the HR Services ontology, the business model, the SSOT) and is reached by object properties, never subclassed or copied.

### 13.1 Module and classes

- `ba:Module` imports `hsga:core` and holds the fifteen owned classes only.
- Strategy: `ba:Mission`, `ba:Goal`, `ba:ValueOrPrinciple`, `ba:Strategy`, `ba:Objective` (alternate label annual objective), `ba:CourseOfAction`, `ba:Capability`.
- Change: `ba:PortfolioOfPortfolios`, `ba:Portfolio`, `ba:Program`, `ba:Initiative` (alternate label project), `ba:WorkPackage`, `ba:Gate`, `ba:Decision` (a subclass of `hsga:GovernedChange`), `ba:Risk`. Initiative, program and portfolio are subclasses of `hsga:Holon`, so they form a holarchy.
- The 1.1 subclasses of measure and operating-model classes are replaced by object properties to SKL, SSOT and business-model IRIs, such as `ba:changesService` (range `hr:DomainService`) and `ba:measuredBy` (range an SSOT measure).
- BIZBOK names are `skos:prefLabel`; 1.1 names and Gartner terms are `skos:altLabel`. Each class links to its BIZBOK domain concept with `skos:closeMatch` (SAE E11).

### 13.2 Reified causal links

Every relation the simulation walks is also a governed resource, `ba:CausalLink`, with its source, target, relation, weight (0 to 1) and provenance (`ba:Curated` or `ba:Estimated`), and a link to the KGCL change record that produced it. Weight and provenance are therefore first-class and auditable.

### 13.3 Shapes

- `ba:InitiativeShape` (was `ba:ProjectShape`): an initiative rolls up to at least one portfolio, and delivers at least one key result (the strict form of MC-13).
- `ba:CausalLinkShape`: every causal link has a weight between 0 and 1 and a provenance of Curated or Estimated.

### 13.4 Competency questions

1. Which FY26 objectives does a decision ultimately reach?
2. Which service lines below their SLE are being changed by in-flight initiatives?
3. How much of a KPI's evidence rests on curated relations?
4. Which objectives are exposed if a given SSOT item, requirement or initiative changes?
5. Which initiatives have no line of sight to an objective?

## 14. Roadmap, decisions and risks

Membership in the SAE and the narrower scope are settled first, because the instance namespace, the SAE change and every touchpoint depend on them.

### 14.1 Sequence

| **Order** | **Change** | **Where** | **Why at this point** |
| --- | --- | --- | --- |
| 1 | Decide membership and the instance namespace (B1, B2) | Council | Every touchpoint and the SAE change depend on them |
| 2 | Issue SAE 2.0 with the Business Architecture as a member (done 14 Dec 2026) | SAE | Adds its authority row, lifecycle row and MC-13 to MC-15 |
| 3 | Reconcile the three views of the HSGA build-out (B3) | Portfolio office | One change program before portfolio scoring is trusted |
| 4 | Replace illustrative content with governed values (B6) | Sponsor, portfolio office, SSOT measure owners | Strategy and targets must be real before the decision cycle runs |
| 5 | Make each member's changes in 12.5 | The other five members | Closes the thread from objective to running service |
| 6 | Calibrate estimated weights as SSOT calculations (B5) | Governance | Raises the determinism of simulations |
| 7 | Settle the narrower scope and its SAE change (B9, B12, B13) | Council | The SAE's Business row must match what this architecture owns |
| 8 | Place value streams (B11) | Council, Requirements Engineering | The one BIZBOK core domain with no owner yet |

### 14.2 Decision register

Change the status and record the version in which it changed. B1, B2 and B9 settle first.

| **ID** | **Decision** | **Status** | **Note** |
| --- | --- | --- | --- |
| B1 | The Business Architecture joins the SAE as its sixth member, owning strategy, the change portfolio and the business model | Proposed | Applied in SAE 2.0 as a draft (E17); the council approves. Scope narrowed in 2.0 by B9. Settle first |
| B2 | Business instances (goals, objectives, initiatives, portfolios) live in the Business Architecture's namespace and use `ba:` classes from the SKL | Proposed | The Atlas mints operating-model instances as `hr:` resources; under MC-11 (namespace purity) the Business Architecture may not assert triples about Semantic resources. Settle first |
| B3 | Reconcile the three views of the HSGA build-out into one change program: the HR360 releases as the portfolios, the ISP initiatives mapped to releases, the roadmap tracks as programs | Open | Section 6.2; the HR360 roadmap (3 Nov 2026) is the newest plan |
| B4 | Split each measure four ways: identity in the SKL, formula in the SSOT, target and line of sight in the Business Architecture, owner in the TOM | Superseded | Superseded by B12 in 2.0 |
| B5 | Calibrate estimated causal weights as SSOT calculations against observed outcomes, and report the determinism ratio with every simulation | Proposed | Section 10.2 |
| B6 | Replace the Atlas's illustrative content with governed values: mission wording, goals, FY26 objectives, KPI baselines, OKRs, systems, SLE figures and PD-series decisions | Open | Owners: the executive sponsor for strategy; the portfolio office for portfolios; SSOT measure owners for KPI and SLE targets |
| B7 | Owner of the Business Architecture: a business architect with the portfolio office, not the knowledge engineering lead | Open | Keeps the semantic architect's role unchanged; the TOM assigns the people |
| B8 | Business and portfolio decisions live in the Business Architecture's register; architecture decisions stay in their member's register and are linked, never restated | Proposed | Section 9.1 |

**Added in version 2.0.**

| **ID** | **Decision** | **Status** | **Note** |
| --- | --- | --- | --- |
| B9 | The Business Architecture owns strategy and the execution of change only; everything else is referenced from its owner | Proposed | Owner statement of 14 Dec 2026 (3.2, 4). Settle first |
| B10 | BIZBOK Guide names are the preferred labels; 1.1 names and Gartner terms are alternate labels | Proposed | Keeps Atlas queries working (4.1) |
| B11 | Which architecture owns value streams and value stream stages, if the SAE models them | Open | Requirements Engineering holds value and outcomes; value streams are not yet placed |
| B12 | KPI and service-level targets sit with the SSOT measure; the Business Architecture owns only which objective a measure serves | Proposed | Supersedes B4; SAE E19 is revised to match (8.4) |
| B13 | Issue the narrower Business row as SAE 3.0, or as an amendment to draft SAE 2.0 before council review | Open | Council to choose (12.1) |

### 14.3 Risks and mitigations

The portfolio's own risks (RK1 to RK7) are in 9.2; these are risks to the architecture.

| **Risk** | **Mitigation** |
| --- | --- |
| Illustrative content is read as governed fact | Every illustrative value is marked (3.2, B6); the companion page carries the same notice |
| Two plans for the same change stay in use | One change program with three views until B3 is decided (6.2) |
| Business instances break namespace purity in the SAE | Own namespace for instances (B2); MC-11 runs on the business graph |
| Simulations are trusted beyond their evidence | The determinism ratio is shown with every result; calibration through the SSOT (B5) |
| The architecture widens the semantic architect's role | A business owner role with the portfolio office (B7) |
| Referenced content changes without this architecture knowing | Typed edges with propagation (4.2); the SAE impact walk reaches objectives and gates |

### 14.4 Open questions

- Which fiscal year do the objectives use? The Atlas labels them FY26 while the HR360 releases run into calendar 2027.
- Who approves strategy content inside the architecture: the executive sponsor alone, or the sponsor with the council?
- Does the portfolio board sit in the TOM as a new body, or is it the existing steering group for the HSGA build-out?
- Which operating measures in the TOM's 18 are the service-level expectations for the nine service lines?

## 15. Maintenance guide

Every change follows the same five steps, and its size decides the version number. This process is proposed; adjust it when the council sets its own.

### 15.1 Change classes

| **Class** | **Examples** | **Version effect** |
| --- | --- | --- |
| Major | Change what the architecture owns; add or remove a metamodel class or relation type; change the meta-lifecycle mapping | New MAJOR, status resets to Draft |
| Minor | Add a view, a touchpoint, a dimension, a scenario or a section; settle a decision without changing ownership | New MINOR |
| Content | A new strategy version, portfolio or initiative; governed values replacing illustrative ones | Recorded in the business graph with effective dates, no new document number |
| Revision | Wording, corrections, new examples | Note in the version history, no new number |

### 15.2 Amendment steps

1. Describe the change and its class in a comment on the section it touches.
2. Edit the section. Keep numbering stable; add new subsections at the end of a section.
3. Add a row at the top of the version history: version, date, class, what changed, sources. Do not alter older rows.
4. Update the decision register: new decisions as Proposed or Open, settled ones as Decided with the version in the Note column.
5. Move the status in Document control to In review, and rebuild the Business Architecture page. Only the council sets Approved.

### 15.3 Keep in step

- **SAE first.** A change that touches an SAE rule (an owner, a header field, an edge type, a lifecycle state, a meta-check) reaches the SAE first; this document follows.
- **Semantic Architecture.** When its graph classes, IRI rules, the HR Services ontology, policies, personas or parties change, sections 4, 7 and 13 here are checked.
- **Requirements Engineering.** When its needs, acceptance criteria, value outcomes or baselines change shape, sections 4.2, 6.3 and 11 here are checked.
- **Governance (SSOT).** When measures, targets, templates or calculations change, sections 5.2, 6.5, 8 and 10 here are checked.
- **Business model.** When products or service lines change, sections 7 and 11 here are checked.
- **TOM.** When owner roles, the portfolio board or operating measures change, sections 7, 8.2 and 11 here are checked.
- **ERA.** When the handoff payload or realizes edges change, sections 11.2 and 12.5 here are checked.
- **Roadmaps.** When the HR360 roadmap or the Semantic Architecture Roadmap is reissued, section 6.2 here is checked.
- **The Business Architecture page.** It is generated from this document and the Atlas graph, and states the version it was built from; it is rebuilt, never edited.

### 15.4 Conventions

- Values marked illustrative are placeholders until their owners confirm them (B6).
- A published artifact name never changes; document a rename as a new artifact and a retirement.
- Record facts from source documents with the source in the version history. Mark anything inferred as proposed.

## 16. Sources and related documents

Versions 1.0 and 1.1 draw on these documents; version 2.0 also draws on those listed after the table.

| **Document** | **Date** | **Used for** |
| --- | --- | --- |
| PEO Business Architecture Atlas: Holistic Change Portfolio on the SKL, demo v1.0 (file: Business Architecture/PEO Business Architecture Atlas.html) | not recorded | Metamodel, strategy map, offerings, operations, metrics, portfolio, activities, decisions, simulator and SKL binding; all counts in this document |
| [HSGA Build-Out PLM Roadmap: HR360](https://github.com/jeffw5/Knowledge-Engineering/blob/main/KE%20Roadmap/HSGA%20Build-Out%20PLM%20Roadmap%20HR360.pdf) | 3 Nov 2026 (draft) | Releases, gates, workstreams, anchor domain (6.2, 6.3, 7.3) |
| [Semantic Architecture Roadmap](https://ke.enablingvalue.com/KE%20Roadmap/Semantic%20Architecture%20Roadmap.html) | not recorded | Ten tracks (6.2) |
| [HSGA Governance Overview](https://ke.enablingvalue.com/KE%20Roadmap/overview.html), v4.0 | not recorded | Governance domains and runtime controls behind the gates |
| Agility Is a Decision Speed Problem (file: Business Architecture/Agility Is a Decision Speed Problem.docx) | 8 Dec 2026 | Purpose and the decision cycle (3.1, 9.3) |
| [SUDO Agility Blueprint](https://ke.enablingvalue.com/KE%20Roadmap/SUDO%20Agility%20Blueprint.html) | not recorded | Sense, understand, decide, act (3.1) |
| Semantic Architecture 7.2 | 12 Dec 2026 | Format and versioning of this document; graph classes and IRIs |
| [Semantic Architecture Ecosystem (SAE) 1.2](https://github.com/jeffw5/Knowledge-Engineering/blob/main/Semantic%20Ecosystem/Semantic_Architecture_Ecosystem_v1.2.pdf) | 12 Dec 2026 | Authority map, edges, meta-lifecycle, meta-checks (11, 12) |

**Added in version 2.0.**

| **Document** | **Date** | **Used for** |
| --- | --- | --- |
| [BIZBOK Guide 15.0, introduction](https://cdn.ymaws.com/www.businessarchitectureguild.org/resource/resmgr/bizbok15/BIZBOKv15_introduction.pdf) and [glossary](https://cdn.ymaws.com/www.businessarchitectureguild.org/resource/resmgr/bizbok15/BIZBOKv15_glossary.pdf), Business Architecture Guild | 2026 | The ten domains, class definitions (4) |
| [Business Architecture Core Metamodel, version 2.0](https://cdn.ymaws.com/www.businessarchitectureguild.org/resource/resmgr/public_resources/ba_next_level_foundation_for.pdf), Business Architecture Guild, and its [implementation in Ardoq](https://help.ardoq.com/en/articles/43932-business-architecture-guild-metamodel-in-ardoq) | 2020 | Relation names (4.2) |
| Gartner research abstracts: [How to Anchor Business Capability Models in Business Reality](https://www.gartner.com/en/documents/7585933); [Drive AI Value Realization and Control Sprawl Through Business Architecture](https://www.gartner.com/en/documents/7602365) | Mar 2026 | Capabilities tied to objectives; investment prioritization (4.3) |
| [Business Architecture metamodel: strategy and change, aligned with the BIZBOK Guide and Gartner](https://claude.ai/artifact/GVawALdTuF8ghmbv9uSkcR) | 14 Dec 2026 | Section 4, Figures 1 and 2 |
| [Semantic Architecture Ecosystem (SAE) 2.0](https://claude.ai/artifact/L1mp4Fcc41LNTmgnTtvbmj) | 14 Dec 2026 | Membership, authority row, E17 to E19 (12) |

## Addendum A. Glossary

| **Term** | **Meaning in this document** |
| --- | --- |
| Business Architecture | The architecture of strategy and the execution of change, held as one causal graph in the SKL; from 2.0 it references the business model, operations, measures, policy and parties rather than owning them |
| BIZBOK Guide | A Guide to the Business Architecture Body of Knowledge, from the Business Architecture Guild |
| Capability | An ability the business has or exchanges to achieve a purpose or outcome; the bridge between strategy and change |
| Course of action | A sequence of activities planned to achieve an objective |
| Initiative | A course of action selected for execution; called project in 1.1 |
| Program | A workstream that spans portfolios |
| Work package | A deliverable inside an initiative, accepted in the REG |
| Gate | A point where a portfolio or initiative passes on measured evidence |
| Portfolio of portfolios | The one enterprise portfolio, holding the gated change portfolios and a reference to the run portfolio |
| Change portfolio | A gated set of initiatives, closed by a gate that passes on measured evidence |
| Run portfolio | The service lines in continuous delivery, measured by their service-level expectations; referenced from the business model and the TOM |
| Service line | An offering in the business model, realized by domain services; referenced, not owned |
| SLE | Service-level expectation: the run-side health signal of a service line; an SSOT measure |
| Line of sight | A path of typed relations from an element to the mission |
| Key result | What an initiative delivers into an operational OKR |
| Causal link | A relation with a weight and a provenance, reified as a governed resource |
| Curated, estimated | Provenance of a causal link: a governed assertion, or an uncalibrated weight |
| Determinism ratio | The share of an impact that rests only on curated relations |
| Nine dimensions | The graph-computed scores of an initiative (6.5) |
| Decision cycle | Awareness, understanding, decision and action, run weekly on the graph |
| Atlas | The PEO Business Architecture Atlas demo page this document is built from |
