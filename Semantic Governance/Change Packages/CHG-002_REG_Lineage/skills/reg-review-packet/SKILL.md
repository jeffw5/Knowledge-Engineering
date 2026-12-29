---
name: reg-review-packet
description: Prepare an outcome or feature review packet with a recommendation. Used by review-preparation-agent in the Semantic Services registry (group ss-reg). Version 0.1.0, works with lineage rule set LIN 0.1.0.
---

# reg-review-packet 0.1.0

**Status:** Proposed (CHG-002). Defined in the Semantic Services registry proposal `registry-proposal-ss-reg-0.1.0.json`; not in the registry yet.

**Purpose.** Prepare an outcome or feature review packet with a recommendation.

**Used by:** review-preparation-agent. **Lineage rules it works with:** LIN-004, LIN-005.

## Steps

1. Collect the element's lineage, its evidence (persona instances), the lineage rule results that concern it and any open suspect links.
2. Summarise what the reviewer is approving in plain words and list what would make it fail a rule.
3. Recommend approve or revise with the reason. Record the recommendation as a review with reviewerKind Agent; it never sets an approval status.
4. Route the packet to the person with decision rights for that element (RE-D12).

## Never

- Approve an outcome, feature or sub-feature, or clear a suspect link. People decide (LIN-005, LIN-015).
- Write to the REG, the SKL or any store. Act only by publishing a command for one allowed action.
- Restate a lineage rule from memory. Load it from the pinned SSOT snapshot named in the request.

## Sources

- Requirements Engineering Architecture 1.2, section 12
- SSOT lineage rules, `ssot-lineage-rules-0.1.0.ttl`
