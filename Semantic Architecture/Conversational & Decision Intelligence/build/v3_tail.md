## 18. Decisions, open items and next steps

### 18.1 Decisions this document depends on

| ID | Decision | Status |
|------|------------------------------------------------------------------|-------------|
| D32 to D45 | SUDA holon contract, envelope, gates, verdicts, routing, budgets and measures (section 16 of the master) | Proposed in v7.0 |
| D46 | Cortex as the execution layer under the fabric | Target state only from v7.1, reached through D49 |
| D47 | Vee pattern C′ for governed metrics, C for exploration | Proposed |
| D49 | Phased adoption with IT: one question type at a time, side-by-side evidence, IT decides at F1 to F4 | Proposed to IT |
| D50 | One holon contract for all three service tiers: intake, curation and publish profiles beside conversation and decision; tier gates kept as checks inside the SUDA gates (section 12) | Proposed in 3.0; service contract model change, so the council classifies it |
| D51 | evaluate-decision is the breaker's gate-evaluation endpoint for every tier, with the six verdicts replacing the four of Guide 2.7 | Proposed in 3.0; amends the Guide |
| D52 | Every agent is bound to a phase, maps each allowed action to a requested verdict, and has a verdict ceiling; changes of meaning are K3 or K4 at design time | Proposed in 3.0 |
| D53 | The three orchestration agents are the Decide planners; approved route plans are SSOT items (SEM-13) and are the envelope's plan | Proposed in 3.0; settles the route-plan format |
| D54 | Transport retries stay below the holon; exception-agent outcomes map to LOOP, COMPLY or FREEZE and spend gate budgets | Proposed in 3.0 |
| D55 | Settle D24: generate-answer drafts (assemble mode for HR 360); audit-answer and grounding-agent are the breaker's G-A3 checks | Proposed in 3.0 |
| D56 | SKL core 0.2.0: holon, gate, verdict, consequence-class, digital-agent, service-persona and related classes aligned to PROV-O; taxonomy-core-holon; additions to the decision, services, persona, event, measure and governance taxonomies; new shapes (section 17) | Proposed in 3.0; additive minor release |
| D57 | SSOT items AI-16 to AI-18, DEC-15 to DEC-18, SEM-13, SEM-14, DAT-11, DAT-12 (IDs proposed) | Proposed in 3.0 |
| D58 | One event topic pattern: skl.* topics renamed into the knowledge.* pattern, both names published for one release | Proposed in 3.0 |

### 18.2 Open items

| Item | Owner | Needed by |
|------------------------------------------------------------------|----------------------|----------------|
| Confirm the move criteria and the side-by-side window for F1 | IT architecture lead | Before 1 Feb 2027 |
| Query tags that separate native and fabric costs | IT data platform | Before 1 Feb 2027 |
| Gold set labelled by question type, with expected answers | Domain SMEs | Before 1 Feb 2027 |
| Starting tolerances calibrated in shadow mode | Semantic architecture | M3 |
| Aggregation function for R\_obs (D36) | AI assurance | Before the first sign-off |
| Confirm or replace the ten proposed microservice names (nine from the Frameworks catalog and capture-session) | Governance council | G0, 21 Dec 2026 |
| Classify D50 and D51 as a major change to the Guide's service model, or as an extension | Governance council | G0, 21 Dec 2026 |
| Consequence class for each triage class and action type (DEC-16, with D37) | Decisions pillar lead | Before the decision phase after M4 |
| Who owns the persona and job catalog, including service personas for agents | Personas & Jobs | G1, 8 Mar 2027 |
| Retention for traces and capture sessions (DAT-11, DAT-12, D39) | Privacy (TOM) | G2, 3 May 2027 |
| Re-run the applicability counts of the Processing design (P-2) with an OWL reasoner | Semantic architecture | Before P-2 results reach an answer |

### 18.3 Next steps

1. Walk IT through sections 2, 5 and 11 and agree the adoption principles.
2. Take sections 12 to 17 to the governance council with the Frameworks catalog, and agree D50 to D58 or their changes before G0.
3. Raise the S1 SKL change requests (section 17.9) through the curation holon, so the holon vocabulary and the trace shapes are released before shadow mode reports at M3.
4. Stand up the measurement pack for the side-by-side run (latency, first-pass yield, cost per resolved conversation, gold-set agreement).
5. Run shadow mode through M3 and M4 to baseline first-pass yield per gate, for the conversation profile first and the intake and curation profiles on the pilot customer's sources.
6. Present the F1 pack at 8 March 2027 for IT's decision.

### 18.4 Prototype work packages by profile

The work packages of the Outbound design (O-1 to O-12), the Processing design (P-1 to P-7) and the inbound implementation roadmap are kept. Each now lands in one profile and closes at the gate it serves; the holon packages H-1 to H-5 are added.

| Profile | Existing packages | Added in 3.0 | Acceptance |
|------------------|-----------------------------------------------|-------------------------------------------------|----------------------------------|
| All | None | H-1 Envelope with profile field and design-time groups; H-2 evaluate-decision with six verdicts for every tier | Every holon writes one trace with one verdict; shapes of 17.4 pass |
| Intake | Inbound roadmap routes for the four source types | H-3 Admission prefix and planner split; exception-agent actions mapped to verdicts | IN-G1 to IN-G4 reported as checks inside G-S, G-A3, G-A4 |
| Curation | P-1 to P-4, P-7 | H-4 Triage class to consequence class (DEC-16); FREEZE released only by authorize-action | Zero changes of meaning released without an authorization record |
| Conversation | O-1 to O-12 | None | As in the Outbound design |
| Publish | Inbound pilot gate G2 publish route | H-5 Breaking-change FREEZE; drift trigger to curation | OUT-G3 and OUT-G4 inside G-A3 and G-A4 |
| Measurement and tenancy | P-5, P-6 | First-pass yield per gate for every profile (SU-01) | T computed per persona; N\_xt = 0 |
