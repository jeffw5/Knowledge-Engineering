# Persona Instances

The Persona Registry keeps **one persona instance per voice-of-the-customer (VOC) interview** in a GraphDB repository of its own, `persona-instances`, so instance data stays out of the SKL. Each persona instance is its own named graph, `https://www.insperity.com/graph/persona-registry/<id>`, holding:

- **Profile**, in seven facets: Identification, Demographics, Party (internal or external customer), Preferences, Type, History, Event (the VOC interview). Each value is a `pr:ProfileAttribute` classified (`dcterms:subject`) by a concept of the SKL persona or party taxonomy.
- **Jobs**, functional and emotional (`core:job`), performed by the instance (`core:performsJob`).
- **Job steps** of each functional job (`core:job-step`, `core:isStepOf`).
- **Desired outcomes** at each step, this Customer's own (`core:desired-outcome`, `core:outcomeOf`).

The persona model is the SKL's Core Domain (Baseline Core v1.0). The instances also carry the jobs-to-be-done types, so the Customer 360 tools can read them.

| File | What it is |
|---|---|
| `persona-registry-ontology-0.1.0.ttl` | A thin registry layer over the SKL Core Domain: `pr:PersonaInstance` (a `core:persona`), `pr:ProfileAttribute`, the seven facets and a few properties. Draft, proposed for SKL review; not part of the SKL. |
| `persona-types-and-templates-0.4.0.trig` | The PEO Outcome Benchmark as **persona types** (7 client personas, P1 to P7) and **templates**: 42 jobs, 189 job steps, 224 desired outcomes (with Job Study survey wording), plus the jobs-to-be-done model and vocabularies. Persona instances take their type from here and can start their jobs from these templates. |
| `manifest.json` | Counts and named graphs of the templates file |
| `peo-outcome-benchmark-ttl.zip` | The original benchmark set, Draft 0.1.0 |

## Loading

In the RE Workbench, open **Persona Registry** (01 Outcomes) through `start.command` (http://localhost:3000/KE%20Requirements/RE%20Workbench/) with GraphDB running:

1. **Create the persona-instances repository**, if GraphDB does not have it.
2. **Load persona types and job templates**: loads both files above.
3. **New persona instance**, or **Import VOC interviews** (one instance per Appreciative Inquiry interview in Customer 360).
4. Fill in the profile, add jobs (from a template or from scratch), steps and outcomes, and save.
5. **Pin into the REG**. Template-derived outcomes add the instance as evidence to the template outcome; the instance's own outcomes become REG outcomes of their own.
