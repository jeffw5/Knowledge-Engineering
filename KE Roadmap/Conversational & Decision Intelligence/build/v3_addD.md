## Addendum D. Curation envelope example

A curation holon held at G-D. A customer handbook registered by intake uses "PTO bank" where the Insperity lexicon has "paid time off balance". match-candidates proposes an exact match with confidence 0.91; triage classes it as a label in the customer lexicon, so the ops reviewer must decide, and the vocabulary-agent, which proposed it, cannot. Identifiers are illustrative.

```json
{
  "trace_id": "tr_20261207_cur_0187",
  "parent_trace_id": "str_lexicon_build_t7f3a9c21",
  "level": "case",
  "profile": "curation",
  "tenant_id": "t7f3a9c21",
  "subject": "svc:vocabulary-agent",
  "persona": "core:persona/service-vocabulary-agent",
  "skl_release": "skl-core-domain@0.2.0",
  "ssot_release": "ssot@2026.12.1",
  "lexicon_releases": ["lexicon-insperity@1.4.0", "lexicon-customer-t7f3a9c21@0.3.0"],
  "tolerance_set_version": "AI-16@3",
  "asset": {
    "asset_iri": "asset:handbook/t7f3a9c21/employee-handbook-2026",
    "asset_type": "employee-handbook",
    "landing_ref": "staging://t7f3a9c21/7c1e…",
    "checksum": "sha256:4be0…",
    "route_plan_id": "SEM-13/lexicon-build@2"
  },
  "change": {
    "candidates": [
      {
        "span": "PTO bank",
        "evidence": "employee-handbook-2026 §4.2",
        "concept": "benefits:paid-time-off-balance",
        "match_relation": "exact",
        "confidence": 0.91,
        "triage_class": "label-customer-lexicon"
      }
    ],
    "proposer": "svc:vocabulary-agent",
    "required_approver": "core:persona/ops-reviewer",
    "authorization_record": null
  },
  "consequence_class": "K3",
  "plan": ["write-labels", "review", "validate-release", "publish-release"],
  "retries_left": {"G-U": 1, "G-A3": 2},
  "gate_results": [
    {"gate": "G-S", "first_pass": true, "passed": true, "verdict": "PASS"},
    {"gate": "G-U", "first_pass": true, "passed": true, "check": "PR-G1", "verdict": "PASS"},
    {"gate": "G-D", "first_pass": true, "passed": false, "check": "PR-G2",
     "reason": "change of meaning awaits the required approver", "verdict": "FREEZE"}
  ],
  "verdict": "FREEZE"
}
```

When the ops reviewer approves through the review screen, authorize-action writes the authorization record (a person, not the proposer), the holon resumes at Act, and write-labels writes the label record to the customer lexicon's draft graph. The core release does not change.
