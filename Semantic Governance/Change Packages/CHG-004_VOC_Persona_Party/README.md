# CHG-004 · Voice of the customer, persona and party (proposed)

*Proposed (CHG-004) · 2026-12-29 · Draft*

Adds **title** to the SKL Core, mapped to person and organization the way **role** is; the **customer role** (internal and external) to the role taxonomy; the **VOC interview document** and its links to the Appreciative Inquiry ontology; and the **Persona Registry** as an assembly of parts from the Customer 360 instance graphs. Governed by Semantic Governance 2.5 (sections 1.4, 3.2, 3.13), Semantic Architecture 7.3 (6.6, 8.6, 9.5) and REA 2.1 (12.9, 12.10). Requirements: REQ-VOC 0.1.0. Services: VOC and Persona Solution Architecture 0.1.

## Load set for the KE Workbench (`ttl/`)

One asset per file. Each passes the Standards Conformance rules (`KE Workbench/assets/ke-rules.js`) with no findings beyond those the Baseline Core 0.1.0 files already carry (domain-range warnings on inherited core relations, the shapes URI-pattern warning, genus notes on legacy role terms).

| File | Asset | What changes |
|---|---|---|
| ontology-core-0.2.0.ttl | Ontology Core | `core:title` (BFO_0000031); `core:hasTitle` / `core:titleOf` (domain and range `core:party`, as `hasRole` / `roleOf`); `core:signifiesRole`; imports the title taxonomy. Built with `build_core.py --version 0.2.0` from `ingest/core/ontology-core.source.ttl`; BFO lineage check passes |
| shapes-core-0.2.0.ttl | Core shapes | Rebuilt at 0.2.0 (no shape changes) |
| vocabulary-core-title-0.1.0.ttl, taxonomy-core-title-0.1.0.ttl | Title | New: title; executive, management, professional, administrative and owner titles (formalized by `core:title`) |
| vocabulary-core-role-0.2.0.ttl, taxonomy-core-role-0.2.0.ttl | Role | Customer role under commercial role, with internal customer and external customer; the alt label Customer moves off Client |
| ontology-appreciative-inquiry-0.4.0.ttl | Appreciative Inquiry | `ai:voice-of-the-customer-interview` (alt label VOC interview); `isRecordedIn` / `isRecordOf`, `interviewsPersonaInstance`, `hasInterviewee`, `speaksFor`; document location, media type, checksum, identifier, screening; evidence links widened to the core jobs model |
| ontology-domain-persona-registry-0.3.0.ttl | Persona registry | Replaces the proposed Persona Registry ontology 0.1.0: `pr:persona-instance`, `pr:persona-profile` (0.3.0: the profile is its own record, linked by `hasProfile` / `isProfileOf`), `pr:profile-attribute`, `pr:profile-facet` (7 facets), `pr:persona-assembly`; links to the parts (`isAssembledFrom`, `representsPerson`, `representsOrganization`, `includesTitle`, `includesRole`, `hasProfileAttribute`); `hasPersonaCategory` reserved |
| shapes-domain-customer-360-0.2.0.ttl | Instance shapes | 13 shapes for the instance graphs (VOC interview, persona interview, note, person, organization, title, role, job, job step, outcome, persona instance, persona profile, profile attribute); 0.2.0 adds the profile and lets a Draft persona instance have no jobs yet |
| instances-customer-360-example-0.1.0.trig | Synthetic example | One interview (VOC-0001) across eleven class graphs of `instances-customer-360`, one record graph each (for example `persona/VOC-0001`, `profile/VOC-0001`); conforms to the shapes. Development only, never production |

`trig/` holds the TriG forms of the core, title and role assets, as Baseline Core keeps them. The same core, title and role files are also written to `KE Baseline/Baseline Core v1.0/ttl` and `trig`.

**Load order:** ontology-core-0.2.0 and the title and role vocabularies and taxonomies (SKL Core, `skl-core-domain`), then the Appreciative Inquiry and Persona registry ontologies, then the shapes. Create the GraphDB repository `instances-customer-360` for instance data; load the example only in development.

## Other changes

- `KE Workbench/ingest/core/ontology-core.source.ttl`: title terms and the 0.2.0 change note (source of the core build).
- `KE Workbench/ingest/ke-ingest.config.json`: approved expansion VOC = voice of the customer; conformsTo Semantic Governance 2.5.
- `KE Workbench/data/c360/08-appreciative-inquiry-ontology.ttl`: now the 0.4.0 content (same file name, so Customer 360 keeps loading it).

## Generators (`gen/`)

`mk_title.py`, `mk_role.py`, `mk_modules.py`, `mk_instances.py` write the files above; `mk_figs.py` draws the four figures in `figures/` (A ingestion flow, B instance graph model, C Persona Registry assembly, D title and role).

## Open items

GN-D8 (instance scope and tier word); retention period (SCR-VOC-2); persona categories (deferred); whether the Appreciative Inquiry ontology is renamed `ontology-domain-appreciative-inquiry`; the RE Workbench Persona Registry page wrote the 2.4.0 `persona-instances` graphs until the assembly service is built.


## Revision, 29 Dec 2026 (afternoon)

Instance data has one repository per instance scope (Semantic Governance 2.5 IG-01 to IG-03, Semantic Architecture 7.3 D61, REA 2.1 section 12.11): `instances-customer-360` and `instances-requirements`; later events and scenarios. The persona profile is its own class graph (`profile/{id}`), so the Persona registry ontology moves to 0.3.0 and the shapes to 0.2.0; the 0.2.0 ontology and 0.1.0 shapes are in `_to_delete/`. The example now uses record graphs under each class graph.
