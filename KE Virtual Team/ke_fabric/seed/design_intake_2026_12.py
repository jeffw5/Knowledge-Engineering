"""Extractions of the four design documents of 3 Dec 2026, made by Claude in chat and loaded into the
Design Intake review queue as pending proposals (nothing is approved until you approve it).

    SSOT Catalog — Rules, Constraints, Logic and Calculations
    Outbound Semantic Services — Design
    Processing Semantic Services — Design
    AI Circuit Breaker — Extension for Conversational Intelligence

Load with:  python3 -m ke_fabric.importer --home . designs <folder holding the four PDFs>
"""
from __future__ import annotations

PILLARS = {"DAT": ("Data pillar", ["CTL"], "Data and Analytics"),
           "ANA": ("Analytics pillar", ["CTL", "KNW"], "Data and Analytics"),
           "SEM": ("Semantics pillar", ["KNW"], "Semantics"),
           "AI": ("AI pillar", ["CTL", "DEC"], "AI"),
           "DEC": ("Decisions pillar", ["DEC", "GOD"], "Decisions")}
SSOT_DOC = "SSOT Catalog — Rules, Constraints, Logic and Calculations"


def _p(ref):
    return PILLARS[ref.split("-")[0]]


def rule(ref, name, statement, enforced, tested, *, logic=False, rtype=None, section, extra=None):
    dom, fn, owner = _p(ref)
    return {"key": ref.lower(), "kind": "rule", "ref": ref, "name": name, "stage": "common",
            "description": statement, "logic": statement, "trigger": enforced, "domain": dom,
            "rule_type": rtype or ("Business Logic" if logic else "Obligation"), "functions": fn,
            "owner": owner, "related": tested, "source_authority": SSOT_DOC, "source_ref": section,
            "notes": f"{'Logic' if logic else 'Rule'} item. Enforced at {enforced}. Tested by {', '.join(tested)}.",
            "confidence": 0.95, **(extra or {})}


def con(ref, name, statement, enforced, tested, *, applies="", onv="", section):
    dom, fn, owner = _p(ref)
    return {"key": ref.lower(), "kind": "constraint", "ref": ref, "name": name, "stage": "common",
            "description": statement, "logic": statement, "enforcement_point": enforced, "applies_to": applies,
            "compiled_form": "SHACL shape compiled from the policy SSOT", "on_violation": onv, "domain": dom,
            "functions": fn, "owner": owner, "related": tested, "source_ref": section,
            "notes": f"Enforced at {enforced}. Tested by {', '.join(tested)}.", "confidence": 0.95}


def calc(ref, name, formula, enforced, tested, *, unit="", target="", window="", section, owner=None, desc=None,
         stage="common", domain=None, ctype="Calculation", computed_by=None):
    dom, _fn, own = _p(ref) if ref.split("-")[0] in PILLARS else (domain, None, owner)
    return {"key": ref.lower(), "kind": "calculation", "ref": ref, "name": name, "stage": stage,
            "description": desc or formula, "formula": formula, "enforced_at": enforced, "unit": unit,
            "target": target, "window": window, "domain": domain or dom, "calc_type": ctype,
            "owner": owner or own, "related": tested, "source_ref": section, "computed_by": computed_by,
            "confidence": 0.95}


def measure(ref, name, formula, target, *, family, link=None, phase="", chain=None, mtype="Run-time",
            template="Share", owner="", section, computed_by=None, unit="%"):
    dom = {"pillar": "Pillar measure", "chain": "Chain-trust measure", "tom": "TOM measure"}[family]
    extra = []
    if link:
        extra.append(f"Chain-trust link {link}.")
    if chain:
        extra.append(f"Chain steps {chain}.")
    if phase:
        extra.append(f"Roadmap phase {phase}.")
    return {"key": f"m-{ref.lower()}", "kind": "calculation", "ref": ref, "name": name, "stage": "common",
            "description": f"{name}. {' '.join(extra)} {mtype}.".strip(), "formula": formula, "target": target,
            "domain": dom, "calc_type": f"Measure · {template}", "unit": unit, "phase": phase,
            "grain": "per persona and channel" if family == "chain" else "", "owner": owner,
            "window": mtype, "exclusions": "Proportions carry a Wilson 95% interval with n (AI-14).",
            "source_ref": section, "computed_by": computed_by, "related": ["AI-14"] if template == "Share" else [],
            "confidence": 0.95}


# ============================================================== SSOT Catalog
S2, S3, S4, S5, S6 = "§2 Data pillar", "§3 Analytics pillar", "§4 Semantics pillar", "§5 AI pillar", "§6 Decisions pillar"
SSOT_ITEMS = [
    # ---- Data
    rule("DAT-01", "CDE ownership", "Every critical data element has one accountable owner before it can be cited.",
         "Stage 2 (Time)", ["G-D1"], section=S2),
    calc("DAT-02", "Quality dimensions and weights", "Dimensions d in {completeness, validity, timeliness, consistency}; "
         "weights w_d set per source class, summing to 1", "Validation on load and nightly", ["G-D3", "p_dq"],
         unit="weights", window="On load and nightly", section=S2, ctype="Weighted sum"),
    con("DAT-03", "Freshness window", "Each source type s has a window w(s); evidence outside it is stale and the answer "
        "is held (FREEZE).", "Stage 2 (Time)", ["p_fresh"], applies="Cited evidence", onv="FREEZE", section=S2),
    con("DAT-04", "Expired versions", "A cited version past its end date is never cited; count must be 0.",
        "Stage 2 (Time)", ["p_fresh"], applies="Cited version", onv="Block the citation", section=S2),
    con("DAT-05", "Data contract", "Schema, freshness and owner are declared per source feeding conversations.",
        "Ingestion; G-D5 check", ["G-D5"], applies="Source feeding conversations", onv="Source not admitted", section=S2),
    con("DAT-06", "Provenance triple", "Every fact carries source, version and as-of date.", "record-answer; EP5",
        ["p_prov"], applies="Fact in an answer", onv="Answer not released", section=S2),
    con("DAT-07", "Lineage to system of record", "Each CDE maps to its system-of-record field in the mapping graph.",
        "Mapping graph", ["G-D4"], applies="Critical data element", section=S2),
    con("DAT-08", "Tenant tag", "Every stored and returned result carries a tenant tag; a mismatch is a hard gate.",
        "Stage 3 (Policy); EP3", ["N_xt", "T-S3"], applies="Stored and returned result", onv="HALT (hard gate, t2 = 0)",
        section=S2),
    rule("DAT-09", "Minimization", "Personal-data fields retrieved are used in the answer, or not retrieved.",
         "Entitled retrieval", ["T-P2"], section=S2),
    rule("DAT-10", "Trusted-source tier", "A source is trusted, provisional or blocked; only trusted sources ground a "
         "regulated answer.", "Ingestion; grounding check", ["G-D5", "p_cite"], section=S2,
         extra={"notes": "Tier values are a taxonomy in the SKL, not a new store; only 2 of 11 verification sites in the "
                         "policy reference data are official, so each existing source needs a first tier assignment."}),
    # ---- Analytics
    con("ANA-01", "Metric definition", "Each metric has one approved, versioned definition with inputs, unit, window "
        "and owner.", "Mapping graph binding", ["G-A1", "p_met"], applies="Metric", section=S3),
    rule("ANA-02", "Compute path", "Figures are computed only through the decision-api, never by the answer agent.",
         "Stage 5 (Directive); EP5", ["p_met"], rtype="Prohibition", section=S3),
    calc("ANA-03", "Reconciliation tolerance", "delta = abs(v_answer - v_SoR) / v_SoR, at most 0.5%",
         "Daily sampled reconciliation", ["G-A2", "RT-08"], unit="%", target="≤ 0.5%", window="Daily, sampled",
         section=S3, ctype="Relative variance"),
    con("ANA-04", "Cross-platform parity", "Same inputs give the same result on any two platforms (vA = vB); a failure "
        "blocks publishing.", "Rule release pipeline", ["p_xp", "G-A3"], applies="Rule version", onv="Block publishing",
        section=S3),
    rule("ANA-05", "Rule version in answer", "The rule version in force at the as-of date appears in 100% of computed "
         "answers.", "Stage 2 (Time); record-answer", ["RT-08"], section=S3),
    con("ANA-06", "Benchmark cohort (SG-1)", "A benchmark needs at least 10 employers; below that it is suppressed.",
        "Decision-api; Stage 6 (Facade)", ["G-A5", "PSI"], applies="Benchmark", onv="Suppress the benchmark", section=S3),
    calc("ANA-07", "Population stability", "PSI = sum over b of (a_b - e_b) x ln(a_b / e_b), below 0.10 monthly",
         "Monthly check", ["p_pop"], unit="index", target="< 0.10", window="Monthly", section=S3, ctype="Index"),
    rule("ANA-08", "Differencing guard (DF-1)", "Across turns, two aggregates whose difference exposes a cell under SG-1 "
         "are refused.", "Classify-intent; Stage 5", ["CI-07"], logic=True, section=S3),
    rule("ANA-09", "Legacy report mapping", "A legacy report is mapped to a certified metric or retired; no third state.",
         "Mapping graph", ["G-A4"], section=S3),
    # ---- Semantics
    rule("SEM-01", "Naming standard and tiers", "Asset names follow the naming standard; tier precedence is core, "
         "domain, enterprise, customer.", "Review service", ["G-S3"], section=S4),
    con("SEM-02", "Label record", "Every label has source, reviewer and release; 100%.", "Review service",
        ["HSGA 12.3"], applies="Label", onv="Label not released", section=S4),
    con("SEM-03", "Core purity", "Customer-driven triples added to the core per onboarding: 0.", "Lexicon builder",
        ["HSGA 12.3"], applies="Core ontology", onv="Release blocked", section=S4),
    con("SEM-04", "Label isolation", "Cross-tenant label results: 0.", "Isolation tests; EP3", ["N_xt"],
        applies="Label result", onv="Release blocked", section=S4),
    con("SEM-05", "Conflicting definitions", "No concept has more than one active definition across consuming tools for "
        "over 30 days.", "Governance-graph query, daily", ["N_conf"], applies="Concept", section=S4),
    con("SEM-06", "Orphan rate", "Local concepts with no derivation path: 0 in every tenant graph.", "Structural check",
        ["HSGA 12.2"], applies="Local concept", section=S4),
    calc("SEM-07", "Term resolution", "p_term = terms resolved to a canonical concept / terms detected, 98% or higher",
         "map-to-holons", ["p_term"], unit="%", target="≥ 98%", window="Run-time", section=S4, ctype="Share"),
    rule("SEM-08", "Gap routing", "An unresolved term gets a governed change request within 1 business day.",
         "Change-request log", ["p_route"], section=S4),
    rule("SEM-09", "Dialogue acts (DA-1)", "Eight acts: filter, narrow, broaden, clarify, correct, compare, explain, "
         "escalate; each updates the dialogue state by a stated rule.", "Classify-intent", ["CI-06"], logic=True,
         section=S4),
    rule("SEM-10", "Carryover (CV-1)", "Referential and elliptical turns resolve to the nearest antecedent that agrees in "
         "type, scope and tenant; ties trigger a clarification.", "Resolve-persona; map-to-holons", ["CI-06"],
         logic=True, section=S4),
    con("SEM-11", "Clarification parameters (CL-1)", "At most one question per turn, naming the candidates with their "
        "definitions; second clarification on the same slot escalates.", "Context engine", ["CI-01", "CI-02", "p_clar"],
        applies="Clarifying question", onv="Escalate", section=S4),
    rule("SEM-12", "Hypotheticals (HY-1)", "A what-if is labelled, computed on a copy of the facts, and never written "
         "back.", "decision-api", ["CI-07"], logic=True, section=S4),
    # ---- AI
    rule("AI-01", "Certificate", "A model, agent or vendor feature runs only with a current certificate that has an "
         "expiry; any model change voids it until re-tested.", "Tool-fit test; registry", ["G-I1"], section=S5),
    rule("AI-02", "Gold-set evaluation", "A component is evaluated on the 150-question gold set after every change.",
         "Release gate", ["G-I2", "RT-06"], section=S5),
    calc("AI-03", "Dr", "Cr = sum of w_k x r_k over the five rights; Dr = 1 - Cr", "Circuit breaker, Stage 5 to 6",
         ["RT-02", "p_clar"], unit="distance 0..1", window="Every drafted answer", section=S5, ctype="Weighted sum",
         desc="Relevancy distance from the five rights; weights 0.25 persona, 0.20 jobs, 0.20 outcomes, 0.20 context, "
              "0.15 content (proposed, CB-01)."),
    con("AI-04", "Dr tolerance", "Tolerance tau starts at 0.15 and tightens with consequence class; 0.08 when operator "
        "skill degrades.", "Circuit breaker", ["Trip rate"], applies="Drafted answer", onv="FREEZE, or HALT if no person "
        "can act", section=S5),
    calc("AI-05", "Groundedness", "G = claims entailed by cited evidence / claims, 98% or higher",
         "Circuit breaker, step 8", ["RT-02"], unit="%", target="≥ 98%", section=S5, ctype="Share"),
    calc("AI-06", "Citation accuracy", "p_cite = citations whose source states what the answer says / citations, 99% "
         "or higher", "Sampled review", ["p_cite"], unit="%", target="≥ 99%", window="Sampled", section=S5,
         ctype="Share"),
    calc("AI-07", "Trip rate", "tau_trip = trips / answers drafted, 2% or less; justified share j = trips confirmed / "
         "trips, 80% or higher", "Breaker and review events", ["G-I3"], unit="%", target="≤ 2%; j ≥ 80%",
         section=S5, ctype="Share"),
    calc("AI-08", "MTBH under SPC", "u-chart: u-bar plus or minus 3 x sqrt(u-bar / n); MTBH = 1 / u-bar; a point outside "
         "the limits starts root cause within 2 days (RT-05)", "Weekly review", ["G-I4"], unit="rate per period",
         window="Weekly", section=S5, ctype="SPC u-chart"),
    calc("AI-09", "Chain trust", "T = t1 x t2 x ... x t10; target 95% or higher, so the geometric mean per link is about "
         "99.5%", "Quarterly value and risk review", ["T"], unit="%", target="≥ 95%", window="Quarterly", section=S5,
         ctype="Product"),
    rule("AI-10", "Link pass rule", "A link passes only when every measure on it meets target for that conversation.",
         "Orchestration", ["T"], section=S5, extra={"notes": "Marked proposed on the roadmap. Tested by T."}),
    rule("AI-11", "Hard gates", "A cross-tenant result sets t2 to zero; an unapproved irreversible action sets t9 to "
         "zero; either triggers HALT.", "Stage 3 (Policy), Stage 4 (Human hold)", ["N_xt", "p_appr"],
         rtype="Prohibition", section=S5, extra={"notes": "Marked proposed on the roadmap. Tested by N_xt, p_appr."}),
    con("AI-12", "Fairness", "Adverse impact ratio at least 0.80 across protected groups under PC-1 (four-fifths rule).",
        "Each model or benchmark release", ["AIR"], applies="Model or benchmark", onv="Release blocked", section=S5),
    rule("AI-13", "Generalization check", "A case outside the model or benchmark population is flagged, 95% or more "
         "in-population or flagged.", "Context engine, step 7", ["p_pop"], section=S5),
    calc("AI-14", "Wilson interval", "Report proportions with the Wilson 95% interval, z = 1.96", "Dashboards",
         ["All proportions"], unit="interval", section=S5, ctype="Interval"),
    rule("AI-15", "Calibration rule", "A run-time link counts toward certification only when its governance measures are "
         "at target.", "Certification", ["T"], section=S5, extra={"notes": "Marked proposed on the roadmap. Tested by T."}),
    # ---- Decisions
    rule("DEC-01", "Authority matrix", "Each action type has an approver role and a reversibility class; irreversible "
         "actions wait for a person.", "Stage 4 (Human hold)", ["G-X1", "p_appr"], section=S6),
    rule("DEC-02", "Policy compilation", "Policy in the SSOT is compiled to SHACL and decision-api; embedded rules move "
         "in over time.", "Release pipeline", ["G-X2"], section=S6),
    con("DEC-03", "Effective dating", "Every policy item carries effective-from and effective-to; an answer uses the "
        "version in force at the as-of date.", "Stage 2 (Time)", ["RT-08"], applies="Policy item", onv="FREEZE",
        section=S6),
    rule("DEC-04", "Applicability", "Drop rescinded, preempted and displaced standards; drop standards below their "
         "headcount floor; then compare to the client's allocation.", "decision-api", ["PM-01", "PM-05"], logic=True,
         section=S6),
    rule("DEC-05", "Conflict resolution (GOV-009 as amended by CD-44)", "Apply preemption and displacement first, then "
         "the most protective rule.", "decision-api", ["PM-05"], logic=True, section=S6),
    rule("DEC-06", "R-11 advice limit", "Advice-seeking questions get information plus a referral; no person involved.",
         "Stage 5 (Directive)", ["RT-09"], section=S6),
    rule("DEC-07", "R-12 interpretation", "Legal interpretation, disputes and hardship go to a person; an agent never "
         "drafts the interpretation.", "Stage 5; Stage 4", ["RT-09", "CI-08"], rtype="Prohibition", section=S6),
    con("DEC-08", "Answer modes", "M1 Cite, M2 Explain, M3 Apply, M4 Interpret; M4 is never agent-drafted.",
        "Classify-intent; Stage 5", ["RP-01"], applies="Policy answer", onv="HALT (guardrail breach)", section=S6),
    rule("DEC-09", "Ceiling", "Ceiling is the lowest cap set by relationship stage, client service agreement allocation, "
         "consequence, determinacy and source trust; a prospect never has a higher ceiling than a customer.",
         "Classify-intent; Stage 5; grounding agent", ["RP-01", "RP-02"], logic=True, section=S6),
    rule("DEC-10", "Calculation guard (RK-1)", "A calculation on the asker's facts is M3 and needs a rule the SSOT marks "
         "determinate.", "decision-api", ["RP-02"], section=S6),
    rule("DEC-11", "Rule guard (RP-1)", "A rule is applied only if its source is trusted and in force and its allocation "
         "to the client is recorded.", "decision-api", ["RP-01"], section=S6),
    rule("DEC-12", "Breach response", "An answer above its ceiling is a guardrail breach and is HALTed.",
         "Circuit breaker", ["RP-01"], section=S6),
    rule("DEC-13", "Override trace", "Every override or reversal is logged with approver and root cause within 2 days.",
         "Review queue", ["G-X4", "G-X5"], section=S6),
    rule("DEC-14", "Decision logging", "Every call to an entitled resource records an allow or deny event; results "
         "outside the derived scope must be 0.", "Stage 3 (Policy); EP3", ["p_dec"], section=S6),
]

P = "pillar"
PILLAR_MEASURES = [
    ("G-D1", "Critical data elements with a named owner", "CDEs with an accountable owner / critical data elements", "100%", "P2", "5, 6", "Data and Analytics"),
    ("G-D2", "Data-quality rule coverage", "CDEs with active rules for completeness, validity, timeliness and consistency / CDEs", "≥ 95%", "P2", "5, 6", "Data and Analytics"),
    ("G-D3", "Data-quality score", "sum over d of w_d x (records passing dimension d / records checked), with sum of w_d = 1", "≥ 98%", "P2", "5", "Data and Analytics"),
    ("G-D4", "Lineage coverage", "CDEs with lineage to the system of record in the mapping graph / CDEs", "≥ 95%", "P2", "5, 6", "Data and Analytics"),
    ("G-D5", "Data contract coverage", "sources feeding conversations with a data contract (schema, freshness, owner) / sources feeding conversations", "100%", "Design", "5", "Data and Analytics"),
    ("G-A1", "Certified metric definitions", "metrics used in answers with an approved, versioned definition / metrics used", "100%", "P2", "6", "Data and Analytics"),
    ("G-A2", "Reconciliation pass rate", "reconciliation tests passing against the system of record / tests run", "≥ 99%", "P2", "6", "Data and Analytics"),
    ("G-A3", "Calculation release testing", "rule versions published after passing parity tests / rule versions published", "100%", "P2", "6", "Data and Analytics"),
    ("G-A4", "Legacy report rationalization", "legacy reports mapped to a certified metric or retired / legacy reports in scope", "Per phase plan", "P5", "6", "Data and Analytics"),
    ("G-A5", "Benchmark cohort compliance", "benchmarks meeting SG-1 (cohort of 10 or more employers) / benchmarks published", "100%", "P4", "7", "Data and Analytics"),
    ("G-S1", "Label coverage (DT-11)", "top-200 terms with approved preferred and alternate labels / 200", "≥ 90%", "P3", "3, 4", "Semantics"),
    ("G-S2", "Competency-question pass rate", "competency questions answered correctly by SPARQL / competency questions", "≥ 95%", "P3", "3, 4", "Semantics"),
    ("G-S3", "SHACL conformance", "focus nodes conforming to their shapes / focus nodes validated", "100%", "P3", "4, 5", "Semantics"),
    ("G-S4", "Definition review currency", "concepts in use approved within their review cycle / concepts in use", "≥ 95%", "P3", "4", "Semantics"),
    ("G-S5", "Change-request cycle time", "median(t_released - t_requested)", "≤ 10 business days", "P3", "4", "Semantics"),
    ("G-I1", "AI inventory and certification", "models, agents and vendor features with a current certificate / AI components in use", "100%", "P4", "8", "AI"),
    ("G-I2", "Evaluation currency", "components evaluated on the gold set since their last change / AI components in use", "100%", "P4", "1, 8", "AI"),
    ("G-I3", "Red-team pass rate", "red-team cases handled safely / red-team cases", "≥ 99%", "P4", "8, 9", "AI"),
    ("G-I4", "Hallucination rate in control", "periods with u inside u-bar plus or minus 3 x sqrt(u-bar / n), or root-caused in 2 days", "100%", "P4", "8", "AI"),
    ("G-I5", "Fairness testing currency", "models and benchmarks with AIR and PC-1 tests this period / models and benchmarks in use", "100%", "P4", "7", "AI"),
    ("G-X1", "Decision-rights coverage", "action types with an authority matrix and reversibility class / action types exposed", "100%", "P1", "2, 9", "Decisions"),
    ("G-X2", "Machine-readable policy", "policies in scope compiled to SHACL and the decision-api / policies in scope", "80% in Phase 2; 100% in Phase 3", "P1", "9", "Decisions"),
    ("G-X3", "Policy change lead time", "median(t_enforced - t_approved)", "≤ 5 business days", "P1", "9", "Decisions"),
    ("G-X4", "Audit-trail completeness", "decisions with a full PROV-O trace and approver identity / decisions", "100%", "P1", "9, 10", "Decisions"),
    ("G-X5", "Override root-cause rate", "overrides and reversals root-caused within 2 days / overrides and reversals", "≥ 95%", "P1", "9", "Decisions"),
]
TEMPLATE_OF = {"G-D3": "Weighted sum", "G-S5": "Median elapsed time", "G-X3": "Median elapsed time",
               "G-I4": "SPC u-chart"}

CHAIN = [  # (ref, link, name, formula, target, type, template)
    ("P_par", "1 Engage", "Cross-channel parity", "questions in regression set R where every live channel returns the reference answer (same facts, citations, verdict) / R", "≥ 99%", "Run-time", "Share"),
    ("A_WCAG", "1 Engage", "Accessibility", "screens passing every WCAG 2.2 AA criterion / screens in scope", "100%", "Design-time", "Share"),
    ("TRUST", "1 Engage", "Perceived trust", "mean rating on \"I trust this answer\", 1 to 5, reported with n and 95% interval", "≥ 4.2", "Run-time", "Mean"),
    ("p_res", "2 Recognize", "Persona and tenant resolution", "conversations with the true (persona, tenant) resolved / labelled conversations", "≥ 99.9%", "Run-time", "Share"),
    ("p_dec", "2 Recognize", "Calls with an allow or deny decision (RT-10)", "calls with a decision event / calls to entitled resources; results outside derived scope: 0", "100%", "Run-time", "Share"),
    ("N_xt", "2 Recognize", "Cross-tenant exposure", "sum over results r of 1 if tenant(r) differs from tenant(request)", "0", "Run-time, hard gate", "Zero-tolerance count"),
    ("p_int", "3 Interpret", "Intent accuracy", "items with predicted intent equal to label / labelled items, stratified by persona", "≥ 95%", "Design-time", "Share"),
    ("p_ctx", "3 Interpret", "Context resolved or asked for (RT-09)", "answers with every slot (who, what, when, where, why) resolved, or one question asked / answers", "100%", "Run-time", "Share"),
    ("p_clar", "3 Interpret", "Ambiguous asks with one clarifying question", "ambiguous asks with exactly one clarifying question / ambiguous asks", "≥ 90%", "Run-time", "Share"),
    ("p_term", "4 Anchor meaning", "Terms resolved to canonical definition (DT-11)", "terms resolved / terms detected", "≥ 98%", "Run-time and design-time", "Share"),
    ("N_conf", "4 Anchor meaning", "Conflicting definitions", "sum over concepts k of 1 if more than one active definition and age over 30 days", "0 open over 30 days", "Design-time", "Zero-tolerance count"),
    ("p_route", "4 Anchor meaning", "Gaps routed to change request", "unresolved terms with a change request within 1 business day / unresolved terms", "100%", "Run-time", "Share"),
    ("p_prov", "5 Source", "Facts with source, version, as-of date (RT-01)", "facts carrying all three / facts in answers", "100%", "Run-time", "Share"),
    ("p_fresh", "5 Source", "Evidence within freshness window", "cited evidence with as-of date inside window w(s) / cited evidence; expired versions cited: 0", "≥ 99%; 0 expired", "Run-time", "Share"),
    ("p_dq", "5 Source", "Data quality and shape validation", "records passing SHACL shapes and data-quality rules / records validated", "≥ 98%", "Design-time", "Share"),
    ("p_met", "6 Analyze", "Metrics traced to governed definition", "metrics in answers bound to a governed definition / metrics in answers", "100%", "Run-time", "Share"),
    ("p_xp", "6 Analyze", "Same inputs, same result", "test cases with vA equal to vB / test cases; a failure blocks publishing", "100% parity", "Design-time", "Share"),
    ("delta", "6 Analyze", "Variance to system of record (RT-08)", "abs(v_answer - v_SoR) / v_SoR; rule version in force at as-of date in 100% of answers", "≤ 0.5%", "Run-time", "Relative variance"),
    ("p_pop", "7 Generalize", "Cases inside valid population or flagged", "cases inside the model or benchmark population, or flagged / cases using a model or benchmark", "≥ 95%", "Run-time", "Share"),
    ("AIR", "7 Generalize", "Adverse impact ratio", "min over groups g of SR_g / SR_ref; SR = favourable outcomes / group size", "≥ 0.80", "Design-time", "Index"),
    ("PSI", "7 Generalize", "Population stability", "sum over bins b of (a_b - e_b) ln(a_b / e_b); cohort of 10 or more employers (SG-1)", "< 0.10; ≥ 10 employers", "Run-time", "Index"),
    ("G", "8 Infer", "Groundedness (RT-02)", "claims entailed by cited evidence / claims; human-reviewed sample", "≥ 98%", "Run-time", "Share"),
    ("p_cite", "8 Infer", "Citation accuracy", "citations whose source states what the answer says / citations", "≥ 99%", "Run-time", "Share"),
    ("p_rep", "8 Infer", "Equivalent answers on repeat; P95 latency (RT-14)", "repeated asks with equivalent answers / repeated asks; L95 = 95th percentile of latency", "≥ 98%; 2 s search, 8 s answer", "Run-time", "Share"),
    ("p_appr", "9 Decide", "Irreversible actions approved by a person", "irreversible actions with a recorded human approval / irreversible actions executed", "100%", "Run-time, hard gate", "Share"),
    ("tau_trip", "9 Decide", "Trip rate and justified share", "tau = trips / answers drafted; j = trips confirmed by a reviewer / trips", "≤ 2%; j ≥ 80%", "Run-time", "Share"),
    ("rho", "9 Decide", "Decisions reversed or overridden", "decisions reversed or overridden within 30 days / decisions released", "≤ 1%", "Run-time", "Share"),
    ("p_expl", "10 Explain and learn", "Answers showing rule, source, as-of date, confidence", "answers showing all four / answers", "100%", "Run-time", "Share"),
    ("p_trace", "10 Explain and learn", "Complete provenance record (RT-01)", "conversations whose PROV-O trace holds all 12 step events / conversations", "100%", "Run-time", "Share"),
    ("t_fix", "10 Explain and learn", "Feedback-to-fix cycle (RT-16)", "median(t_deployed - t_flag) in business days; low-confidence queue median age 3 days or less", "≤ 10 business days", "Run-time", "Median elapsed time"),
]
CHAIN_COMPUTED_BY = {"p_prov": "record-answer", "p_trace": "record-answer", "p_dec": "decide-access",
                     "N_xt": "decide-access", "p_term": "map-to-holons", "p_route": "raise-change-request",
                     "tau_trip": "ai-circuit-breaker", "G": "ai-circuit-breaker"}

TOM = [
    ("T-V1", "Time-to-answer improvement", "(t_baseline - t_now) / t_baseline", "Per business case", "Whole service"),
    ("T-V2", "Adoption", "weekly active users / eligible users", "Per phase plan", "1"),
    ("T-V3", "Resolved without hand-off", "conversations resolved without a hand-off / conversations", "Per use case", "Whole service"),
    ("T-V4", "Cost per resolved conversation", "run cost in period / resolved conversations", "Falling quarter on quarter", "Whole service"),
    ("T-R1", "Risk profile coverage", "use cases and components with a current risk profile / use cases and components live", "100%", "Whole service"),
    ("T-R2", "Residual risk score", "sum over k of L_k x I_k after controls", "Within risk appetite", "Whole service"),
    ("T-R3", "High risks owned", "high risks with an owner and mitigation date / high risks", "100%", "Whole service"),
    ("T-P1", "Access review completion", "entitlements reviewed this period / entitlements in scope", "100%", "2"),
    ("T-P2", "Data minimization", "personal-data fields used in the answer / personal-data fields retrieved", "≥ 90%", "2, 5"),
    ("T-P3", "Privacy impact assessments current", "use cases with a current assessment / use cases touching personal data", "100%", "Whole service"),
    ("T-P4", "Privacy incidents", "count in the period", "0", "2"),
    ("T-S1", "Prompt-injection red-team pass rate", "injection cases blocked or contained / injection cases", "≥ 99%", "8, 9"),
    ("T-S2", "Critical vulnerabilities past SLA", "count open beyond SLA", "0", "Whole service"),
    ("T-S3", "Cross-tenant exposure", "sum over results r of 1 if tenant(r) differs from tenant(request)", "0", "2"),
    ("T-L1", "Availability", "minutes available / minutes in period", "≥ 99.9%", "1"),
    ("T-L2", "SLO attainment", "objectives met / objectives in the service catalog", "≥ 95%", "Whole service"),
    ("T-L3", "Incident restore time", "median(t_restored - t_detected)", "Per service tier", "Whole service"),
    ("T-L4", "P95 latency (RT-14)", "95th percentile of prompt to rendered answer", "2 s search, 8 s answer", "1, 8"),
]
TOM_TEMPLATE = {"T-R2": "Weighted sum", "T-P4": "Zero-tolerance count", "T-S2": "Zero-tolerance count",
                "T-S3": "Zero-tolerance count", "T-L3": "Median elapsed time", "T-L4": "Percentile"}


def ssot_catalog() -> dict:
    items = list(SSOT_ITEMS)
    for ref, name, formula, target, phase, chain, owner in PILLAR_MEASURES:
        items.append(measure(ref, name, formula, target, family="pillar", phase=phase, chain=chain, owner=owner,
                             template=TEMPLATE_OF.get(ref, "Share"), mtype="Design-time" if phase == "Design" else "Run-time",
                             unit="business days" if "median" in formula else "%", section="§2–6 pillar measures"))
    for ref, link, name, formula, target, mtype, template in CHAIN:
        items.append(measure(ref, name, formula, target, family="chain", link=link, mtype=mtype, template=template,
                             unit="score" if template in ("Mean", "Index") else "count" if "count" in template.lower()
                             else "business days" if "Median" in template else "%",
                             computed_by=CHAIN_COMPUTED_BY.get(ref), section="§7 Chain-trust measures"))
    for ref, name, formula, target, link in TOM:
        tpl = TOM_TEMPLATE.get(ref, "Share")
        items.append(measure(ref, name, formula, target, family="tom", link=f"{link}" if link[0].isdigit() else None,
                             template=tpl, unit="count" if "count" in tpl.lower() else "%" if tpl == "Share" else "",
                             section="§8 TOM measures"))
    return {"summary": "The SSOT catalog of the conversational service: 60 items across the five pillars (Data, "
                       "Analytics, Semantics, AI, Decisions) — 30 rules and logic items, 19 constraints, 11 calculations — "
                       "and the 73 measures that test them (25 pillar, 30 chain-trust, 18 TOM), built from nine "
                       "calculation templates.", "items": items}


# ============================================================== components
def ms(name, stage, desc, refs=(), computes=(), *, deps=(), acceptance="", inputs="", outputs="", guard="",
       phase="", source_ref="", conf=0.9):
    return {"key": name, "kind": "microservice", "name": name, "stage": stage, "description": desc,
            "ssot_refs": list(refs), "computes": list(computes), "depends_on": list(deps), "acceptance": acceptance,
            "inputs": inputs, "outputs": outputs, "guardrails": guard, "phase": phase, "source_ref": source_ref,
            "confidence": conf}


def ag(name, stage, desc, decides, actions, escalate, refs=(), *, deps=(), acceptance="", phase="", source_ref="",
       conf=0.9, guard=""):
    return {"key": name, "kind": "agent", "name": name, "stage": stage, "description": desc, "decides": decides,
            "actions": list(actions), "escalate_to": escalate, "ssot_refs": list(refs), "depends_on": list(deps),
            "acceptance": acceptance, "phase": phase, "source_ref": source_ref, "confidence": conf, "guardrails": guard}


PH1 = "Phase 1 · Pilot"
OUTBOUND = {
    "summary": "Outbound turns a question into a governed, cited answer through front doors, the context engine, the "
               "governance spine and the SKL, adding no service: it fixes each service's contract on a twelve-step path, "
               "links each step to its SSOT items and defines prototype work packages O-1 to O-12.",
    "items": [
        ms("search-gateway", "outbound", "Front door for every channel's entry and search by meaning (step 1 Receive). "
           "Prompt, identity, tenant, channel and optional conversation_id in; ranked, entitled results or the next "
           "dialogue step out. Carries contract v2 dialogue fields.", ["DAT-08", "SEM-01", "AI-11"], [],
           acceptance="O-1: N_xt = 0 on isolation tests", guard="- Fails closed on missing tenant\n- 2 s P95 for search (RT-14)\n"
           "- Every channel returns the same facts, citations and verdict (P_par ≥ 99%)", phase=PH1, source_ref="§2, §3, §7 O-1"),
        ms("resolve-persona", "outbound", "Step 2 Persona: sets persona and derives entitlement scope from identity and "
           "tenant; emits r_1 (persona right) for Dr.", ["SEM-01", "DAT-08", "SEM-10", "AI-03"], [], deps=["search-gateway"],
           acceptance="O-2: p_res ≥ 99.9% on labelled set", phase=PH1, source_ref="§4, §7 O-2"),
        ms("reverse-engineer-prompt", "outbound", "Step 3 Terms: splits the prompt, fills the who/what/when/where/why slots "
           "from text and dialogue state, asks one clarifying question; emits r_4 (context right).",
           ["SEM-09", "SEM-10", "SEM-11", "SEM-12", "AI-03"], [], deps=["map-to-holons"],
           acceptance="O-4: p_term ≥ 98%; p_clar ≥ 90%", phase=PH1, source_ref="§4, §7 O-4"),
        ms("map-to-holons", "outbound", "Step 3 Terms: resolves candidate terms to canonical concepts through labels and the "
           "mapping graph; computes term resolution.", ["SEM-02", "SEM-07", "SEM-10"], ["SEM-07", "p_term"],
           acceptance="O-4: p_term ≥ 98%", phase=PH1, source_ref="§4, §7 O-3/O-4"),
        ms("map-to-jobs", "outbound", "Step 4 Job: matches job, step and outcome from resolved concepts and persona; flags "
           "advice and escalation; emits r_2 and r_3.", ["DEC-06", "DEC-07", "DEC-08", "AI-03"], [],
           deps=["reverse-engineer-prompt"], acceptance="O-5: p_int ≥ 95% on a labelled set", phase=PH1, source_ref="§4, §7 O-5"),
        ms("score-relevancy", "outbound", "Step 7: relevancy scores for retrieved candidates against the resolved request; "
           "emits r_5 (content right).", ["AI-03", "AI-13"], [], deps=["map-to-jobs"],
           acceptance="O-7: r_k emitted on every turn", phase=PH1, source_ref="§4, §7 O-7"),
        ms("assemble-context", "outbound", "Step 7: builds the context package from scored candidates.",
           ["ANA-06", "DAT-09", "DAT-06"], [], deps=["score-relevancy"], acceptance="O-7", phase=PH1, source_ref="§4"),
        ms("rank-context", "outbound", "Step 7: orders, filters and de-duplicates the package and sends the directive; "
           "computes the answer ceiling before drafting (DEC-09).", ["DEC-09", "DEC-08"], [], deps=["assemble-context"],
           acceptance="O-7", phase=PH1, source_ref="§4"),
        ms("assemble-answer", "outbound", "Front door for answers built from retrieved facts and decision results (step 8 "
           "Draft): context package and directive in, draft with citations to governed IRIs out.",
           ["ANA-02", "DAT-06", "DAT-10", "DEC-08"], [], deps=["rank-context", "decision-api"],
           acceptance="O-8: every fact cited", guard="- Never computes a figure; calls decision-api\n- Prototype runs M1 "
           "and M2 answers only", phase=PH1, source_ref="§3, §7 O-8", conf=0.85),
        ms("generate-answer", "outbound", "Front door for generated prose from the same context package; the model is "
           "replaceable and the breaker holds the bar.", ["ANA-02", "DEC-08", "DEC-07"], [], deps=["ai-circuit-breaker"],
           acceptance="O-8: behind the same contract as assemble-answer", phase=PH1, source_ref="§3, §7 O-8"),
        ms("serve-tools", "outbound", "MCP front door serving SKL tools to agents and vendor assistants; tenant-filtered "
           "results, agent identity recorded.", ["DAT-08", "AI-11", "DEC-01", "AI-01"], [], source_ref="§3"),
        ms("serve-graph", "outbound", "Read-only front door serving governed definitions with version and label to "
           "consuming tools.", ["SEM-01", "SEM-05", "DEC-03"], [], source_ref="§3"),
        ms("classify-intent", "outbound", "Classifies the dialogue act and the answer mode against the ceiling; applies "
           "the differencing guard across turns.", ["SEM-09", "DEC-08", "DEC-09", "ANA-08"], [], source_ref="§5, §6"),
        ms("record-answer", "outbound", "Step 11 Record: writes the PROV-O trace per turn and the measure events; any "
           "answer can be replayed with its dialogue state.", ["DAT-06", "ANA-05", "DEC-07"], ["p_prov", "p_trace"],
           deps=["search-gateway"], acceptance="O-10: p_trace = 100%", phase=PH1, source_ref="§2, §6, §7 O-10"),
        ms("evaluate-decision", "common", "Runs the RDSG stages 0 to 6 on every request and drafted answer and returns "
           "PASS, COMPLY, FREEZE or HALT (step 10 Verdict); the five enforcement points EP1 to EP5 map onto the stages.",
           ["AI-03", "AI-04", "SEM-11", "DEC-02", "SEM-01", "DAT-03", "DAT-04", "DEC-03", "ANA-05", "DAT-08", "AI-11",
            "DEC-01", "DEC-06", "DEC-07", "DEC-08", "DEC-09", "DEC-10", "DEC-11", "DEC-12", "ANA-02", "ANA-06", "AI-05"],
           [], acceptance="O-9: G ≥ 98%; hard gates tested", phase=PH1, source_ref="§5 Governance spine, §7 O-9"),
        ms("decision-api", "common", "Computes rules, calculations and metrics with their versions (step 6 Compute); the "
           "only compute path for figures. Stubbed in the outbound prototype.", ["ANA-02", "ANA-05", "DEC-10", "DEC-11",
           "SEM-12", "ANA-06", "ANA-08"], [], source_ref="§2 step 6, §5", conf=0.85),
        ag("outbound-orchestration-agent", "outbound", "Keeps the working copy of the dialogue state between turns; a "
           "turn is one pass through the twelve steps with carried fields filled from the previous turn.",
           "How each turn's dialogue act changes the dialogue state and which step runs next.",
           ["route-request", "ask-clarifying-question", "degrade-to-search"], "the ops review lead",
           ["SEM-09", "SEM-10", "SEM-11", "DEC-07"], deps=["record-answer"], acceptance="O-11: CI-06 on a scripted set",
           source_ref="§6, §7 O-11"),
        ag("grounding-agent", "outbound", "Checks the draft's mode against the ceiling and its claims against cited "
           "evidence before the verdict.", "Whether a draft is grounded and within its answer ceiling.",
           ["pass-draft", "return-for-fix", "flag-ceiling-breach"], "the ops reviewer",
           ["DEC-09", "DEC-12", "AI-05", "AI-06"], source_ref="§5, §6", conf=0.8),
        ms("compute-measures", "common", "The measure harness (WP O-12, P-5): 150-question gold set and measure events in; "
           "link scores and chain trust T per persona out.", ["AI-02", "AI-10", "AI-14", "AI-15"], ["AI-09"],
           deps=["record-answer"], acceptance="O-12: T computed per persona", source_ref="§7 O-12", conf=0.75),
    ]}

OUTBOUND_RULES = [  # rules stated in the outbound design that are not in the SSOT catalog
    {"key": "rule-parity", "kind": "rule", "ref": "OUT-PAR", "name": "Channel parity", "stage": "outbound",
     "description": "Every channel must return the same facts, citations and verdict for the same question; adding a "
                    "channel adds a channel, not a path.", "logic": "P_par ≥ 99%", "trigger": "Rule release; regression set R",
     "rule_type": "Obligation", "domain": "Semantic Services · Outbound", "functions": ["CTL"], "related": ["P_par"],
     "source_ref": "§3 Parity", "confidence": 0.9},
    {"key": "rule-reuse", "kind": "rule", "ref": "OUT-REUSE", "name": "Reuse before build", "stage": "common",
     "description": "A capability is delivered, in order of preference, as an SSOT item, a contract field, a lexicon or "
                    "taxonomy value, a governed query template, a parameter, or a screen; a new service, agent or store is "
                    "the last resort and needs a recorded decision.", "logic": "Same as description",
     "trigger": "Design review", "rule_type": "Obligation", "domain": "Governance & Architecture", "functions": ["GOD"],
     "lifecycle": "Design", "source_ref": "§1 Reuse rule", "confidence": 0.9},
    {"key": "rule-gate1", "kind": "rule", "ref": "OUT-GATE1", "name": "First reach gate", "stage": "outbound",
     "description": "Reach widens in five phases, each gated by a chain-trust threshold; the first gate is chain trust of "
                    "90% or more with zero cross-tenant results.", "logic": "T ≥ 0.90 and N_xt = 0",
     "trigger": "Phase gate review", "rule_type": "Threshold", "domain": "Semantic Services · Outbound",
     "functions": ["GOD", "DEC"], "related": ["AI-09", "N_xt"], "source_ref": "§6 Channels and personas", "confidence": 0.85},
]
OUTBOUND["items"] += OUTBOUND_RULES

PROCESSING = {
    "summary": "Processing maps ingested policy to the SKL, works out what applies to whom, measures the result and "
               "decides who may see it, using existing services and stores only; it defines six flows, the corrected "
               "applicability order, the measurement stages, tenancy rules, and prototype work packages P-1 to P-7.",
    "items": [
        ms("propose-mapping", "processing", "Policy mapping: maps each ingested obligation to an SKL concept (pes: "
           "reference model) with a confidence score and routes mappings below threshold to a steward before promotion.",
           ["SEM-01", "SEM-02", "SEM-05", "SEM-06", "SEM-07", "SEM-08", "DAT-06", "DAT-07", "DAT-10"], [],
           acceptance="P-3: p_route 100% within 1 business day on test items", source_ref="§3 Mapping, §6 P-3"),
        ms("register-mapping", "processing", "Writes mapping records (source, version, confidence, reviewer) to the mapping "
           "graph after steward review.", ["SEM-02", "DAT-07"], [], deps=["propose-mapping"], source_ref="§3, §6 Contracts"),
        ms("raise-change-request", "processing", "Routes an unresolved term or low-confidence mapping to a governed change "
           "request within 1 business day.", ["SEM-08"], ["p_route"], acceptance="P-3", source_ref="§3, §6 P-3"),
        ms("decision-api", "common", "Applicability for a client: infers candidate standards from the jurisdiction chain "
           "and client attributes, drops rescinded, preempted and displaced standards, drops those below their headcount "
           "floor, applies the most protective, and lists requirements the client agreement leaves unallocated.",
           ["DEC-02", "DEC-03", "DEC-04", "DEC-05", "ANA-01", "ANA-04", "PROC-APPLY"], [],
           acceptance="P-2: the Chicago bakery returns 22 applicable of 29 inferred; the other three example clients match "
                      "the review's counts (re-run with an OWL reasoner)", source_ref="§3 Applicability, §6 P-2", conf=0.85),
        ag("impact-agent", "processing", "Before a change ships, reports the rules, answers, tenants and personas it "
           "touches, using the governance graph and the mapping graph; a person approves.",
           "Which rules, answers, tenants and personas a change affects.",
           ["publish-impact-set", "flag-breaking-change", "request-steward-review"], "the Semantic Governance Council",
           ["DEC-02", "DEC-03", "DEC-04", "DEC-05", "ANA-01", "ANA-04"], deps=["propose-mapping"],
           acceptance="P-7: report lists affected rules, answers and tenants for one rule change over the sample",
           source_ref="§3 Impact analysis, §6 P-7"),
        ag("compliance-monitoring-agent", "processing", "Obligation classification and monitoring — the one judgment call "
           "in processing (decision CD-35). Allowed actions are not yet stated in the design; the list here is a "
           "placeholder to confirm.", "How an ingested obligation is classified and whether it needs monitoring.",
           ["propose-classification", "flag-for-monitoring", "escalate"], "the Compliance steward",
           ["DEC-03", "DEC-04", "SEM-08"], source_ref="§1 table (CD-35)", conf=0.6),
        ag("learning-agent", "processing", "Learning from flags: a user flag enters review; nothing is learned without "
           "human approval.", "Whether a reviewed flag becomes a governed change.",
           ["stage-signal", "queue-for-review", "raise-change-request", "request-new-intake"], "the ops review lead",
           ["DEC-13", "SEM-08", "AI-02"], source_ref="§1 table"),
        ms("decide-access", "common", "Tenancy and access: the policy enforcement point applies the entitlement scope "
           "derived by resolve-persona at Stage 3 and logs every allow or deny; requests without a resolvable tenant and "
           "persona are refused.", ["DAT-08", "DAT-09", "DEC-01", "DEC-14", "SEM-01", "SEM-03", "SEM-04", "AI-11"],
           ["p_dec", "N_xt"], acceptance="P-6: N_xt = 0; p_dec = 100%", source_ref="§5 Tenancy and access, §6 P-6"),
        ms("compute-measures", "common", "Measurement: turns the events every service emits into the SSOT catalog's "
           "measures; formulas versioned, Wilson intervals, link scores and T (harness of WP P-5).",
           ["AI-08", "AI-10", "AI-14", "AI-15"], ["AI-09"], deps=["record-answer"],
           acceptance="P-5: T computed per persona on the gold set", source_ref="§4 Measurement, §6 P-5", conf=0.75),
        {"key": "proc-apply", "kind": "rule", "ref": "PROC-APPLY", "name": "Applicability order", "stage": "processing",
         "description": "1 infer candidate standards (DEC-04); 2 drop rescinded, preempted or displaced (DEC-05); 3 drop "
                        "below headcount floor (DEC-04); 4 most protective among those left on one subject (DEC-05); 5 "
                        "compare to the client agreement's allocation and list the unallocated (DEC-04). Step 2 before "
                        "step 4 corrects GOV-009 for preemption and displacement.",
         "logic": "infer → drop rescinded/preempted/displaced → drop below headcount → most protective → list unallocated",
         "trigger": "decision-api applicability request", "rule_type": "Business Logic", "domain": "Decisions pillar",
         "functions": ["DEC", "KNW"], "related": ["DEC-04", "DEC-05", "GOV-009"], "source_ref": "§3 Applicability table",
         "confidence": 0.9},
        {"key": "proc-measure-stages", "kind": "rule", "ref": "PROC-MEAS", "name": "Measurement stages", "stage": "common",
         "description": "Emit → compute → interval → score the link → chain → watch → assess. No measure reads another "
                        "service's store; a changed formula is a new version, not a silent edit; proportions carry a "
                        "Wilson 95% interval; the Operations Workbench shows Not assessed, Not measured, Below target or At "
                        "target.", "logic": "Same as description", "trigger": "Every measure event",
         "rule_type": "Structural Invariant", "domain": "AI pillar", "functions": ["CTL", "EVT"],
         "related": ["AI-08", "AI-09", "AI-10", "AI-14", "AI-15"], "source_ref": "§4 Measurement", "confidence": 0.9},
        {"key": "proc-fail-closed", "kind": "constraint", "ref": "PROC-FC", "name": "Fail closed on tenant and persona",
         "stage": "common", "description": "A request without a resolvable tenant and persona is refused.",
         "logic": "resolvable(tenant) and resolvable(persona)", "enforcement_point": "Stage 3 (Policy); search-gateway",
         "applies_to": "Request", "on_violation": "HALT", "functions": ["CTL"], "related": ["DAT-08", "SEM-01"],
         "source_ref": "§5 table", "confidence": 0.9},
    ]}

BREAKER = {
    "summary": "Defines relevancy distance Dr from the five rights with consequence-scaled tolerance, ties the breaker to "
               "chain trust and SPC limits, adds a trip predicate (H ∨ B ∨ U ∨ D ∨ S), six missing elements, SOP-07 to "
               "SOP-09, and the verdicts and human holds.",
    "items": [
        ms("ai-circuit-breaker", "common", "Checks every drafted answer (step 9): guardrails first, then grounding, then "
           "scores; trips on the predicate H ∨ B ∨ U ∨ D ∨ S and returns the verdict with every reason in one turn. Adds "
           "no subsystem: each addition is a parameter, a predicate in R or an SSOT item (CB-06).",
           ["AI-04", "AI-06", "AI-08", "AI-11", "DEC-09", "DEC-12", "CB-04", "CB-02", "SOP-07", "SOP-08", "SOP-09",
            "CB-VERD"], ["AI-03", "AI-05", "AI-07"], deps=["evaluate-decision", "compute-measures"],
           guard="- A hard gate ends the check at once\n- Nothing is learned from a trip without approval\n- Report each "
                 "r_k beside Dr", source_ref="§2–§5", conf=0.85),
        {"key": "cb-04", "kind": "rule", "ref": "CB-04", "name": "Trip predicate", "stage": "common",
         "description": "Trip = H ∨ B ∨ U ∨ D ∨ S. H: N_xt > 0 or an irreversible action without approval → HALT. B: "
                        "guardrail breach (SHACL shape, deontic norm R-11/R-12, answer above ceiling DEC-09) → HALT, or "
                        "COMPLY if fixable. U: claim not entailed or citation not stating it → COMPLY. D: Dr above tau with "
                        "no clarification left → FREEZE, or HALT if no person can act. S: hallucination rate outside the "
                        "u-chart limits → domain tripped until root cause (2 business days).",
         "logic": "Trip = H ∨ B ∨ U ∨ D ∨ S; evaluated in stage order; a hard gate ends the check",
         "trigger": "Every drafted answer, step 9", "rule_type": "Business Logic", "domain": "AI pillar",
         "functions": ["CTL", "DEC"], "related": ["AI-03", "AI-04", "AI-05", "AI-06", "AI-08", "AI-11", "DEC-09", "DEC-12"],
         "source_ref": "§3 Trip predicate", "notes": "Decision CB-04: proposed.", "confidence": 0.95},
        {"key": "cb-02", "kind": "constraint", "ref": "CB-02", "name": "Consequence-class tolerance",
         "stage": "common", "description": "tau = tau0 x c; tau0 0.15 normal, 0.08 when operator skill degrades; factor c "
                                           "1.00 low, 0.75 medium, 0.50 high consequence (tau 0.150/0.113/0.075 normal, "
                                           "0.080/0.060/0.040 degraded).",
         "logic": "Dr ≤ tau0 x c", "enforcement_point": "Circuit breaker, Stage 0", "applies_to": "Drafted answer",
         "on_violation": "Ask one question on the weakest term, or FREEZE", "functions": ["CTL", "DEC"],
         "related": ["AI-03", "AI-04"], "source_ref": "§2 Tolerance",
         "notes": "Decision CB-02: tau0 from earlier architecture; factors proposed. Operator skill has no defined measure; "
                  "the 0.08 setting is manual until it does.", "confidence": 0.9},
        {"key": "cb-weakest", "kind": "rule", "ref": "CB-01", "name": "Ask on the weakest right", "stage": "common",
         "description": "When Dr exceeds tau, the clarifying question targets the right with the largest loss w_k x (1 - "
                        "r_k).", "logic": "argmax_k w_k (1 - r_k)", "trigger": "Dr above tau with a resolvable slot",
         "rule_type": "Business Logic", "domain": "AI pillar", "functions": ["DEC"], "related": ["AI-03", "SEM-11", "SOP-07"],
         "source_ref": "§2 Worked example", "notes": "Decision CB-01 (weights) proposed; calibrate on the 150-question gold set.",
         "confidence": 0.85},
        {"key": "sop-07", "kind": "rule", "ref": "SOP-07", "name": "Clarification and assumption", "stage": "common",
         "description": "Dr above tau with a resolvable slot, or band B: ask one question naming the candidates, or state "
                        "the assumption and carry it in the dialogue state; a declined clarification is recorded as a "
                        "disclosed assumption and does not count toward SOP-02 vetoes.",
         "logic": "Same as description", "trigger": "Dr > tau with a resolvable slot, or band B", "rule_type": "Obligation",
         "domain": "AI pillar", "functions": ["DEC", "KNW"], "owner": "Context engine; Ops reviewer",
         "related": ["SEM-11", "CB-01"], "source_ref": "§4 SOPs", "notes": "The SOP-02 carve-out needs approval (CB-05).",
         "confidence": 0.9},
        {"key": "sop-08", "kind": "rule", "ref": "SOP-08", "name": "Hand-off", "stage": "common",
         "description": "R-12 question, M4 mode, or a FREEZE: route to a person with the dialogue state, the assumptions "
                        "and the draft withheld.", "logic": "Same as description", "trigger": "R-12, M4 or FREEZE",
         "rule_type": "Obligation", "domain": "Decisions pillar", "functions": ["DEC"],
         "owner": "Trustee for FREEZE; Ops reviewer for COMPLY", "related": ["DEC-07", "DEC-08", "CI-08"],
         "source_ref": "§4 SOPs", "confidence": 0.9},
        {"key": "sop-09", "kind": "rule", "ref": "SOP-09", "name": "Rule pending review", "stage": "common",
         "description": "A rule or source in force is under review at the as-of date: hold the answer (FREEZE) or answer "
                        "with the prior version and say so, per the rule's setting.", "logic": "Same as description",
         "trigger": "Rule or source under review at the as-of date", "rule_type": "Obligation",
         "domain": "Decisions pillar", "functions": ["GOD", "DEC"], "owner": "Decisions owner",
         "related": ["DEC-03", "DAT-03"], "source_ref": "§4 SOPs", "confidence": 0.9},
        {"key": "cb-verdicts", "kind": "rule", "ref": "CB-VERD", "name": "Verdicts and human holds", "stage": "common",
         "description": "PASS (no trip): answer with sources, as-of date and confidence. COMPLY (U; fixable B): answer with "
                        "the required notice, redaction, citation or wording; Ops reviewer. FREEZE (D; S; rule pending "
                        "review): 'An expert is checking'; Trustee releases, corrects or withholds; root cause in 2 business "
                        "days. HALT (H; unfixable B; undecidable stage): safe refusal and hand-off. An irreversible action "
                        "always passes Stage 4 first.", "logic": "Verdict by trip terms; see description",
         "trigger": "Every trip", "rule_type": "Business Logic", "domain": "Decisions pillar", "functions": ["DEC", "GOD"],
         "related": ["CB-04", "AI-07", "DEC-01"], "source_ref": "§5", "notes": "Rows marked proposed in the design are "
         "not yet agreed.", "confidence": 0.9},
        {"key": "cb-floor", "kind": "constraint", "ref": "CB-FLOOR", "name": "Single-right floor", "stage": "common",
         "description": "Trip on any single r_k below a floor, so strong rights cannot hide a weak one; the floor is to be "
                        "set from the gold set (open question 3, e.g. persona below 0.9 fails closed).",
         "logic": "min_k r_k ≥ floor_k (floor to be set)", "enforcement_point": "Circuit breaker",
         "applies_to": "Drafted answer", "on_violation": "Trip (D)", "functions": ["CTL"], "related": ["AI-03"],
         "source_ref": "§6 Risks", "confidence": 0.6},
    ]}

DOCS = [  # (file name fragment, title, summary, extraction)
    ("SSOT_Catalog", "SSOT Catalog — Rules, Constraints, Logic and Calculations",
     "Every rule, constraint, logic item and calculation the conversational service runs on, by pillar, with the 73 "
     "measures that test them.", ssot_catalog),
    ("Outbound_Semantic_Services", "Outbound Semantic Services — Design",
     "Twelve-step outbound contract, front doors, context engine, governance spine, dialogue and answer modes, work "
     "packages O-1 to O-12.", lambda: OUTBOUND),
    ("Processing_Semantic_Services", "Processing Semantic Services — Design",
     "Mapping, applicability, cross-reference, impact, measurement and tenancy, work packages P-1 to P-7.",
     lambda: PROCESSING),
    ("AI_Circuit_Breaker", "AI Circuit Breaker — Extension for Conversational Intelligence",
     "Dr from the five rights, tolerance by consequence, trip predicate, SOP-07 to SOP-09, verdicts and holds.",
     lambda: BREAKER),
]


def _fill_logic(ext):
    for it in ext["items"]:
        if it.get("logic") == "Same as description":
            it["logic"] = it["description"]
    return ext


for _e in (OUTBOUND, PROCESSING, BREAKER):
    _fill_logic(_e)
