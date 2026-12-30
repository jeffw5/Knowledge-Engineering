# RE Workbench showcase data (synthetic)

One worked example of the whole requirements flow, for demonstrations. Every person and company in it is invented
(“Participant 0001”, “Lakeside Fabrication (synthetic)”); nothing here is real customer data.

**Quickest:** double-click `start.command` at the top of Knowledge-Engineering: it starts GraphDB and the workbenches and
loads the showcase into an empty GraphDB. Or, with GraphDB running, double-click `load-showcase.command` here. If GraphDB
already holds other RE Workbench data, double-click `replace-with-showcase.command`: it lists what it will delete, asks you
to type yes, then loads the showcase (the Customer 360 model and the REG ontology stay). `python3 load_showcase.py --remove`
takes the showcase out.
Then click **Reload from GraphDB** in the workbench.

Or load it from the **Graph Catalog** (06 Govern & operate) with **Load showcase data**. It loads only when the
instance repositories are empty, the REG is empty and the Customer 360 model is loaded, and **Remove showcase data**
drops exactly the graphs listed in `manifest.json`. After removing it, initialize the empty REG in REG Explorer before
entering your own data.

| File | Repository | Holds |
|---|---|---|
| showcase-instances-customer-360.trig | instances-customer-360 | VOC interview documents, persona interviews (4-D notes, excerpts, coded jobs, steps and outcomes), persons, organizations, titles, roles, persona instances and their profiles, SME outcome reviews and decisions, the Job Study result set, demand requests |
| showcase-instances-requirements.trig | instances-requirements | REG level records: Business Architecture objectives and capabilities, persona types and instances, jobs, steps, outcomes, scores and value gaps pinned from Customer 360, demand requests, portfolio, features, sub-features, stakeholder needs, shall-statements, acceptance criteria, UCA constraints, design parameters, process variables, design elements, interfaces |
| showcase-reg.trig | reg | Pins, policies, SSOT designations, reviews, roadmaps and requests, check runs and findings, change records (the REG ontology is loaded separately) |
| manifest.json | | Every graph the showcase adds, per repository, with triple counts |

## The story

A PEO's clients, heard in eight VOC interviews (December 2026), one or more for each of the seven benchmark persona types:

| Interview | Persona type | Organization (invented) | Heard about |
|---|---|---|---|
| VOC-0001 | Finance Leader | Lakeside Fabrication | Pay changes after the cutoff; funding that missed the bank deadline (O003, O006, plus a new job, step and outcome) |
| VOC-0002 | HR Leader | Northwind Clinics | Missed enrollment windows; deductions that don't match elections (O048, O047, plus a new outcome) |
| VOC-0003 | Finance Leader | Harbor Logistics | A missed local tax registration; a late deposit (O012, O013) |
| VOC-0004 | Business Owner | Cedar Dental Group | Benefits that compete with large employers (O039, O040) |
| VOC-0005 | Operations & Safety Leader | Ridgeway Builders | Hazards reported days late; slow claims (O090, O093) |
| VOC-0006 | People Manager | Bluebird Bakery Co. | Performance problems found late; the annual form (O125, O128) |
| VOC-0007 | Worksite Employee | Northwind Clinics | Choosing a plan; adding a newborn (O063, O066) |
| VOC-0008 | IT & Systems Administrator | Harbor Logistics | Re-keying new hires; access kept after termination (O178, O181) |

From there:
- **Personas and review:** one persona instance per interview in the Persona Registry, each with a seven-facet profile and the benchmark job it performs, with that job's steps and outcomes. An SME outcome review accepts 16 outcomes and sends O004 for discussion.
- **Job Study and demand:** the Job Study example results are saved as the showcase study, and the Outcome Playbook and the pins read them. Five demand requests go through the gateway.
- **Pins:** the Business Architecture and the customer evidence for all seven persona types are pinned into the REG.

On top of the pins, `gen/showcase-reg.js` adds the requirement and specification levels:

- **Features** FT-01 Payroll change cutoff guard (FT-01.1, FT-01.2), FT-02 Multi-state tax account assistant (FT-02.1),
  FT-03 Benefit deduction reconciliation (FT-03.1); mapped to outcomes, capabilities, objectives, policies and each other.
- **Shall-statements** FR-PAY-001 to 003, FR-TAX-001 and 002, FR-BEN-001 and 002, with acceptance criteria, design
  parameters, process variables, design elements (two agents, three services), interfaces and UCA constraints.
- **Reviews and roadmaps:** approvals by people with decision rights, an SSOT change request, an SKL update request and registry entry proposals.
- **Baseline 1.0.0**, frozen through Baseline & Generation on that clean model. The open advisory findings were accepted first, and the
  freeze stores the generated outputs, `requirements/1.0.0`, `specification/1.0.0` and `lineage/1.0.0`.
- **Release 1.1 in progress** (`SHOWCASE_DEFECTS`): FT-04 and FR-PAY-004 are added, and O006, FT-02.1, FR-TAX-002, IF-03 and DE-03 are changed.
  Each change carries one deliberate defect, so the release checks show the next baseline blocked.

## Deliberate defects (what the checks find)

| Rule | Where | What |
|---|---|---|
| LO-07 | O006 ↔ O003 | Approved outcomes that conflict, with no recorded resolution (release 1.1) |
| LR-01 | FT-04 | A feature that addresses no outcome |
| LR-03 | FT-02.1 | Approved only on an agent's recommendation |
| LS-06 | FR-PAY-004, FR-TAX-002 | Shall-statements without an acceptance criterion |
| LS-06 | IF-03 | Producer and consumer shapes differ |
| RM-01 | DE-03 | A design element with no registry entry and no registry proposal |

All of these were introduced after baseline 1.0.0, so Baseline & Generation shows 1.0.0 frozen and the next freeze blocked.
The RDSG Lineage Graph keeps its own built-in demonstration set (it is preserved byte for byte) and does not read the REG.

## Rebuilding

`gen/build_showcase.py` drives the workbench pages against an **empty** GraphDB (or the test mock) so every record is
written by the pages' own code, then exports the three repositories to the files above:

    python3 gen/build_showcase.py http://localhost:3000 .

Never run it against a GraphDB that holds real data.
