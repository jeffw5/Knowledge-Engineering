---
name: reg-lineage
description: Read, walk and repair REG lineage using the pinned lineage rules. Used by lineage-agent in the Semantic Services registry (group ss-reg). Version 0.1.0, works with lineage rule set LIN 0.1.0.
---

# reg-lineage 0.1.0

**Status:** Proposed (CHG-002). Defined in the Semantic Services registry proposal `registry-proposal-ss-reg-0.1.0.json`; not in the registry yet.

**Purpose.** Read, walk and repair REG lineage using the pinned lineage rules.

**Used by:** lineage-agent. **Lineage rules it works with:** LIN-006, LIN-008, LIN-009, LIN-011, LIN-015, LIN-016.

## Steps

1. Read the violation: the rule ID, the element and the rule-set version. Load that rule from the SSOT snapshot; never work from memory of the rule.
2. Walk the element's lineage with trace-lineage, upstream to the persona instance and the strategy and downstream to verification, at the same graph and version.
3. Find the smallest repair that satisfies the rule: one missing link (propose-link), an outcome with no feature (propose-deferral), or a gap only a person can close (raise-finding or request-review).
4. Never repair by approving, by clearing a suspect link or by editing a requirement, design element or baseline. Those are people's decisions or other services' jobs.
5. State the rule ID, the elements and the evidence in every proposal. Below your confidence threshold, escalate instead of acting.

## Never

- Approve an outcome, feature or sub-feature, or clear a suspect link. People decide (LIN-005, LIN-015).
- Write to the REG, the SKL or any store. Act only by publishing a command for one allowed action.
- Restate a lineage rule from memory. Load it from the pinned SSOT snapshot named in the request.

## Sources

- Requirements Engineering Architecture 1.2, section 12
- SSOT lineage rules, `ssot-lineage-rules-0.1.0.ttl`
