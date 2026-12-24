# Architecture principles 0.1.0 (Draft, 21 Dec 2026)

> **On hold under change CHG-001. Do not adopt these files.** The SAE and the Governance Architecture are versioned first. Version 0.2.0 will move the checks to the SSOT and the scenarios to the REG, and add effective dates and the missing metadata. See `../Change Packages/CHG-001_Architecture_Principles_v0.1.docx`.

Principles governed as policy, each with a check, quality scenarios and a waiver record. The document `Architecture_Principle_Model_v0.1.0` explains the model and holds the proposed decisions E21 to E23.

Nothing here is loaded in GraphDB, and no existing file in the repository was changed.

| File | Holds | Named graph |
| --- | --- | --- |
| `ontology-core-principles-0.1.0.ttl` | Classes and relations for checks, scenarios, waivers and source statements | `https://www.insperity.com/ontology/core-principles/` |
| `registry-principle-0.1.0.ttl` | 19 principles, 19 checks, 10 scenarios, 112 source statements | `https://www.insperity.com/resource/principle/` |
| `shapes-principle-0.1.0.ttl` | SHACL shapes for the registry and for waivers | `https://www.insperity.com/shapes/principle/` |
| `example-waiver.ttl` | An example waiver. Do not load it | none |

## Amended assets

Each file is a complete new version of an existing asset. Apart from version, date and the additions listed, the only text changed is the definition of Policy, which now names principles.

| New file | Replaces | Adds |
| --- | --- | --- |
| `taxonomy-core-policy-0.3.0.ttl` | `KE Baseline/Baseline Core v1.0/ttl/taxonomy-core-policy-0.2.0.ttl` | Principle, Architecture principle, Design principle |
| `ke-governance-scheme.ttl` (0.5.0) | `KE Workbench/data/peo-ssot/ke-governance-scheme.ttl` (0.4.0) | Six standards in a new group |
| `registry-policy-0.4.0.ttl` | `KE Workbench/data/governance-classification/registry-policy-0.3.0.ttl` | Match patterns and issuers for the six standards |
| `registry-authority-0.2.0.ttl` | `KE Workbench/data/governance-classification/registry-authority-0.1.1.ttl` | ISO/IEC JTC 1/SC 7 and ISO/TC 159/SC 4 |

## To adopt after approval (applies to 0.2.0 or later, not to this version)

1. Move each amended asset to the folder of the file it replaces, and archive the old version.
2. In `KE Workbench/ingest/classify_governance.py`, update the two registry file names in `ASSETS`.
3. Add a change record for the core policy taxonomy.
4. Load the amended assets, then the ontology, the registry and the shapes, each into its named graph.
5. Validate with the shapes. They need the ontology, the registry, the core policy taxonomy and the authority registry loaded together.
