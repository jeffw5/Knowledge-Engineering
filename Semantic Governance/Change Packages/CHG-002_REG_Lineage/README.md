# CHG-002 · REG lineage rules and registry entries 0.1.0 (Proposed, 28 Dec 2026)

> **Superseded before adoption (28 Dec 2026).** CHG-003 (`../CHG-003_REG_Levels`) replaces this package: Requirements Engineering Architecture 2.0 sets three levels, and rule set LIN 0.2.0 groups the checks by level and carries every LIN 0.1.0 rule into a level rule (see its supersession map). Do not load LIN 0.1.0. This package is kept as the record of REA 1.2.

> **Proposed. Nothing here is loaded in GraphDB, added to the SSOT registry or added to the Semantic Services registry.** Under change control, the Governance Architecture and the SSOT Catalog are versioned to carry the rule set first, then the registry changes (REA 1.2 decision RE-D13).

This change brings the RDSG Requirements Lineage Graph into the RE Workbench, with its instructions, on governed footing:

- **Lineage rules live in the Governance SSOT.** Sixteen rules (LIN-001 to LIN-016) and four measures (LIN-M01 to LIN-M04), each with the SHACL shape that enforces it. The REG pins them in `reg/ssot-snapshot/<version>`.
- **Agent skills live in the Semantic Services registry.** Seven entries in a new group, `ss-reg` (four deterministic microservices, three agents), and the three skills the agents load. They support the REG and use the SSOT rules.
- **The architecture defines it.** Requirements Engineering Architecture 1.2, section 12 (KE Requirements).
- **The workbench shows it.** RE Workbench 1.6.0, Lineage Lanes (KE Requirements/RE Workbench/tools/lineage.html), with a how-to guide.

## Stages in the change order

| Stage | What | State |
| --- | --- | --- |
| 1 | Governance Architecture and SSOT Catalog versioned to carry the lineage rule set | Not started |
| 2 | Lineage rules added to the SSOT (`ssot-lineage-rules-0.1.0.ttl`, `rules-map-rows-LIN-0.1.0.json`) | Proposed (this package) |
| 3 | Requirements Engineering Architecture versioned | Done: REA 1.2 Draft, 28 Dec 2026 |
| 4 | Registry entries and skills added (`registry-proposal-ss-reg-0.1.0.json`, `skills/`) | Proposed (this package) |
| 5 | REG re-initialized with ontology 1.6.0; SSOT snapshot pinned with the rule set | Not started |

## Files

| File | Holds |
| --- | --- |
| `lineage_spec.py` | The single source: stages, rules, measures, registry entries and skills. Edit this, then regenerate |
| `gen_ssot.py` | Writes the SSOT Turtle and the Rules Map rows |
| `gen_registry.py` | Writes the registry proposal and the skill files |
| `gen_js.py` | Writes `RE Workbench/assets/re-lineage-rules.js`, so the workbench checks the same rules offline |
| `shacl_check.py` | Validates a REG export (N-Quads) against the shapes with pySHACL |
| `ssot-lineage-rules-0.1.0.ttl` | 16 rules and 4 measures as SSOT items with Rules Map fields, and 21 SHACL shapes |
| `rules-map-rows-LIN-0.1.0.json` | The same items as rows for the SSOT Rules, Logic & Calcs registry (KE Governance) |
| `registry-proposal-ss-reg-0.1.0.json` | Seven catalog entries in the registry's entry schema, the skills and the SSOT consumer rows |
| `skills/<id>/SKILL.md` | The three agent skills: `reg-lineage`, `reg-decomposition`, `reg-review-packet` |

To regenerate after editing the spec, from this folder:

```
python3 gen_ssot.py .
python3 gen_registry.py .
python3 gen_js.py "../../../KE Requirements/RE Workbench/assets/re-lineage-rules.js"
```

## Verified

The shapes were run with pySHACL over the RE Workbench sample model exported as N-Quads, with the REG ontology 1.6.0. They report the same violations, on the same elements, as the workbench's own check: six on the sample (LIN-001, -004, -005, -006, -015, -016), and ten after a person sends FT-03.1 back for revision and a baseline is frozen (adding LIN-008, -013, -014 and a second LIN-015).

```
python3 shacl_check.py reg-export.nq "../../../KE Requirements/RE Workbench/ontology/reg-ontology.ttl" ssot-lineage-rules-0.1.0.ttl
```

The REG namespaces in the shapes use the REG base IRI `https://www.insperity.com/` (terms under `ontology/reg/`), as in RE Workbench 1.10.0 and REG ontology 1.7.0. The placeholder `http://example.org/reg/` used before RE Workbench 1.10.0 is retired.

## To adopt after approval

1. Add the rows in `rules-map-rows-LIN-0.1.0.json` to the SSOT Rules, Logic & Calcs registry, and load `ssot-lineage-rules-0.1.0.ttl` into the SSOT graph.
2. Add the entries in `registry-proposal-ss-reg-0.1.0.json` to `KE Semantic Services/registry/catalog.json` (group `ss-reg`), its `ssot_consumers` rows to `ssot_consumers.json`, and the skill files to the registry's prompts or skills folder.
3. Pin the SSOT snapshot that carries the rule set in the REG, and re-initialize the REG from REG Explorer to load ontology 1.6.0.
4. Record a change record for each step, and move the decisions RE-D11 and RE-D13 to Decided.
