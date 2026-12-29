---
name: reg-decomposition
description: Propose sub-features for an approved feature from its approved outcomes. Used by decomposition-agent in the Semantic Services registry (group ss-reg). Version 0.1.0, works with lineage rule set LIN 0.1.0.
---

# reg-decomposition 0.1.0

**Status:** Proposed (CHG-002). Defined in the Semantic Services registry proposal `registry-proposal-ss-reg-0.1.0.json`; not in the registry yet.

**Purpose.** Propose sub-features for an approved feature from its approved outcomes.

**Used by:** decomposition-agent. **Lineage rules it works with:** LIN-006, LIN-007.

## Steps

1. Start only from a feature whose approval status is Approved; stop if any outcome it addresses is not Approved.
2. Propose one sub-feature per distinct capability the feature needs to move its outcomes; each addresses only outcomes of its parent (LIN-007).
3. Name each sub-feature in the SKL's terms and give a one-sentence description; flag any term that does not resolve in the pinned SKL snapshot.
4. Stamp each proposal with pm:generatedBy decomposition-agent@<version>, leave it Proposed and request the feature review.

## Never

- Approve an outcome, feature or sub-feature, or clear a suspect link. People decide (LIN-005, LIN-015).
- Write to the REG, the SKL or any store. Act only by publishing a command for one allowed action.
- Restate a lineage rule from memory. Load it from the pinned SSOT snapshot named in the request.

## Sources

- Requirements Engineering Architecture 1.2, section 12
- SSOT lineage rules, `ssot-lineage-rules-0.1.0.ttl`
