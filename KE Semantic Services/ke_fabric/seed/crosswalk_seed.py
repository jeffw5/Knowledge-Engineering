"""Authorities and curated links for the SSOT crosswalk that are not in the PEO knowledge graph or the
Rules Map's standards list.

Convention (the same as the PEO knowledge graph): `verified` is set only on records checked against a
published source, with the date and the source; everything else is entered from domain knowledge and
shows as "not yet verified" until someone checks it.
"""
from __future__ import annotations

CHECKED = "2026-12-04"

# ---------------------------------------------------------------- IEEE standards
IEEE = [
    {"key": "IEEE-7000", "name": "IEEE 7000-2021 — Model process for addressing ethical concerns during system design",
     "designation": "IEEE 7000-2021", "issued": "2021", "status": "Active",
     "description": "Model process for identifying stakeholder values and turning them into traceable system requirements "
                    "during concept exploration, requirements and design.",
     "verified": (CHECKED, "https://standards.ieee.org/develop/indiv/ieee-7000/")},
    {"key": "IEEE-7001", "name": "IEEE 7001-2021 — Transparency of autonomous systems",
     "designation": "IEEE 7001-2021", "issued": "2021", "status": "Active",
     "description": "Measurable, testable levels of transparency so autonomous systems can be assessed objectively.",
     "verified": (CHECKED, "https://webstore.ansi.org/standards/ieee/ieee70012021")},
    {"key": "IEEE-7002", "name": "IEEE 7002-2022 — Data privacy process",
     "designation": "IEEE 7002-2022", "issued": "2022", "status": "Active",
     "description": "Systems-engineering process requirements for privacy in products, services and systems that use "
                    "employee, customer or other personal data; includes privacy impact assessment.",
     "verified": (CHECKED, "https://standards.ieee.org/ieee/7002/6898/")},
    {"key": "IEEE-7003", "name": "IEEE 7003-2024 — Algorithmic bias considerations",
     "designation": "IEEE 7003-2024", "issued": "2025", "status": "Active",
     "description": "Processes to define, measure and mitigate algorithmic bias across the system lifecycle: bias profile, "
                    "validation data selection, application boundaries, user expectation management. Published 24 Jan 2025.",
     "verified": (CHECKED, "https://standards.ieee.org/ieee/7003/11357")},
    {"key": "IEEE-7005", "name": "IEEE 7005-2021 — Transparent employer data governance",
     "designation": "IEEE 7005-2021", "issued": "2021", "status": "Active",
     "description": "Methods for employers accessing, collecting, storing, using, sharing and destroying employee data, "
                    "with metrics and conformance criteria.",
     "verified": (CHECKED, "https://standards.ieee.org/ieee/C62.41.1/7014/")},
    {"key": "IEEE-3119", "name": "IEEE 3119-2025 — Procurement of AI and automated decision systems",
     "designation": "IEEE 3119-2025", "issued": "2025", "status": "Active",
     "description": "Process steps and AI-specific risk management for buying commercial AI products and services: problem "
                    "definition, solicitation, vendor and solution evaluation, contracting and contract monitoring.",
     "verified": (CHECKED, "https://standards.ieee.org/ieee/P3119/10729/")},
]

# ---------------------------------------------------------------- laws the SSOT rules cite that the PEO graph lacks
# same_as: a substring of an existing Rules Map standards row that already stands for this authority.
CITED_LAWS = [
    {"key": "UGESP", "name": "Uniform Guidelines on Employee Selection Procedures (1978)", "level": "Federal",
     "kind": "Regulation", "jurisdiction": "United States", "citation": "29 C.F.R. Part 1607 (four-fifths rule, § 1607.4(D))",
     "agency": "EEOC", "status": "In force", "aliases": ["Uniform Guidelines", "UGESP", "four-fifths", "1607"],
     "description": "Adverse impact and the four-fifths rule for selection procedures; validation standards.",
     "verified": (CHECKED, "https://www.law.cornell.edu/cfr/text/29/part-1607")},
    {"key": "GINA", "name": "Genetic Information Nondiscrimination Act", "level": "Federal", "kind": "Statute",
     "jurisdiction": "United States", "citation": "42 U.S.C. § 2000ff et seq.", "agency": "EEOC", "status": "In force",
     "aliases": ["GINA"], "same_as": "GINA"},
    {"key": "FCRA", "name": "Fair Credit Reporting Act", "level": "Federal", "kind": "Statute",
     "jurisdiction": "United States", "citation": "15 U.S.C. § 1681 et seq.", "agency": "FTC / CFPB", "status": "In force",
     "aliases": ["FCRA", "Fair Credit Reporting Act"]},
    {"key": "HIPAA", "name": "HIPAA Privacy and Security Rules", "level": "Federal", "kind": "Regulation",
     "jurisdiction": "United States", "citation": "45 C.F.R. Parts 160 and 164", "agency": "HHS OCR", "status": "In force",
     "aliases": ["HIPAA"], "same_as": "HIPAA"},
    {"key": "MHPAEA", "name": "Mental Health Parity and Addiction Equity Act", "level": "Federal", "kind": "Statute",
     "jurisdiction": "United States", "citation": "29 U.S.C. § 1185a", "agency": "DOL EBSA / HHS / Treasury",
     "status": "In force", "aliases": ["MHPAEA", "Mental Health Parity"]},
    {"key": "SECURE2", "name": "SECURE 2.0 Act of 2022", "level": "Federal", "kind": "Statute",
     "jurisdiction": "United States", "citation": "Division T of the Consolidated Appropriations Act, 2023",
     "agency": "IRS / DOL EBSA", "status": "In force", "aliases": ["SECURE 2.0"]},
    {"key": "CAA2021", "name": "Consolidated Appropriations Act, 2021 — health plan transparency and RxDC reporting",
     "level": "Federal", "kind": "Statute", "jurisdiction": "United States", "citation": "Pub. L. 116-260",
     "agency": "DOL EBSA / HHS / Treasury", "status": "In force",
     "aliases": ["Consolidated Appropriations Act", "Transparency in Coverage", "RxDC"]},
    {"key": "PUMP", "name": "PUMP for Nursing Mothers Act", "level": "Federal", "kind": "Statute",
     "jurisdiction": "United States", "citation": "29 U.S.C. § 218d", "agency": "US DOL WHD", "status": "In force",
     "aliases": ["PUMP Act", "PUMP for Nursing Mothers"]},
    {"key": "IRC125", "name": "Internal Revenue Code § 125 (cafeteria plans) and § 105(h)", "level": "Federal",
     "kind": "Statute", "jurisdiction": "United States", "citation": "26 U.S.C. §§ 125, 105(h)", "agency": "IRS",
     "status": "In force", "aliases": ["Section 125", "IRC §125", "§125", "105/125"]},
    {"key": "OSHA-1904", "name": "OSHA injury and illness recordkeeping rule", "level": "Federal", "kind": "Regulation",
     "jurisdiction": "United States", "citation": "29 C.F.R. Part 1904", "agency": "OSHA", "status": "In force",
     "aliases": ["OSHA recordkeeping", "Injury Tracking Application", "OSHA ITA", "Form 300"]},
    {"key": "EEO1", "name": "EEO-1 Component 1 reporting", "level": "Federal", "kind": "Regulation",
     "jurisdiction": "United States", "citation": "29 C.F.R. § 1602.7", "agency": "EEOC", "status": "In force",
     "aliases": ["EEO-1"]},
    {"key": "CA-LC510", "name": "California Labor Code § 510 (daily overtime)", "level": "State", "kind": "Statute",
     "jurisdiction": "California", "citation": "Cal. Lab. Code § 510", "agency": "California Labor Commissioner",
     "status": "In force", "aliases": ["Labor Code Section 510", "Cal. Lab. Code § 510"]},
    {"key": "CA-SB553", "name": "California workplace violence prevention (SB 553)", "level": "State", "kind": "Statute",
     "jurisdiction": "California", "citation": "Cal. Lab. Code § 6401.9", "agency": "Cal/OSHA", "status": "In force",
     "aliases": ["SB 553"]},
    {"key": "CA-SB1343", "name": "California harassment prevention training (SB 1343)", "level": "State",
     "kind": "Statute", "jurisdiction": "California", "citation": "Cal. Gov. Code § 12950.1",
     "agency": "California Civil Rights Department", "status": "In force", "aliases": ["SB 1343"]},
    {"key": "NY-201G", "name": "New York sexual harassment prevention training", "level": "State", "kind": "Statute",
     "jurisdiction": "New York State", "citation": "N.Y. Lab. Law § 201-g", "agency": "NYS DOL", "status": "In force",
     "aliases": ["NY state training mandate", "201-g"]},
    {"key": "CCPA", "name": "California Consumer Privacy Act, as amended by the CPRA", "level": "State", "kind": "Statute",
     "jurisdiction": "California", "citation": "Cal. Civ. Code § 1798.100 et seq.", "agency": "California Privacy Protection Agency",
     "status": "In force", "aliases": ["CCPA", "CPRA"], "same_as": "CCPA"},
    {"key": "CO-AI", "name": "Colorado AI Act (SB 24-205)", "level": "State", "kind": "Statute", "jurisdiction": "Colorado",
     "citation": "C.R.S. § 6-1-1701 et seq.", "agency": "Colorado Attorney General", "status": "Enacted; effective date deferred",
     "aliases": ["Colorado AI Act", "SB 24-205"], "same_as": "Colorado AI Act"},
]

# ---------------------------------------------------------------- PEO-graph laws that sit inside a bundled Rules Map row
# (substring of the Rules Map standards row name, [PEO graph local names])
PART_OF = [
    ("State PEO licensing acts", ["CPEO", "TX_PEOAct"]),
    ("ERISA; ACA; COBRA", ["ERISA", "ACA_4980H", "COBRA"]),
    ("Federal and state wage, tax and leave laws", ["FLSA", "FLSA_OT2024", "FICA_FUTA", "IL_MWL", "TX_MWA", "TX_Payday",
                                                    "CA_MinWage", "NY_MinWage", "IL_PLAWA", "CA_PSL", "NY_PSL",
                                                    "NY_PrenatalLeave", "FMLA", "CFRA", "COOK_MWO", "COOK_PLO",
                                                    "CHI_MWO", "CHI_PLO", "CHI_FWW", "NYC_ESSTA", "AUS_EST"]),
    ("Title VII, ADA, GINA", ["TitleVII", "ADA"]),
    ("Colorado AI Act", ["IL_AI_HB3773", "NYC_LL144"]),
    ("CCPA/CPRA and other state privacy laws", ["BIPA"]),
]

# Extra names the SSOT rules use for PEO-graph laws (matched case-sensitively when short and upper-case).
ALIASES = {
    "CPEO": ["IRC Section 7705", "§7705", "Section 7705", "CPEO"],
    "ACA_4980H": ["ACA employer mandate", "ACA affordability", "ACA /", "ACA"],
    "NYC_LL144": ["Local Law 144", "LL 144", "AEDT"],
    "IRCA": ["Immigration Reform and Control Act", "I-9", "E-Verify"],
    "OSHAct": ["OSHA", "Occupational Safety and Health Act"],
    "TitleVII": ["Title VII"],
    "CHI_FWW": ["Fair Workweek"],
    "PWFA": ["PWFA", "Pregnant Workers Fairness Act"],
    "ADA": ["ADA", "Americans with Disabilities Act"],
    "FMLA": ["FMLA"],
    "ERISA": ["ERISA"],
    "COBRA": ["COBRA"],
    "ADEA": ["ADEA"],
    "FLSA": ["FLSA", "Fair Labor Standards Act"],
    "FICA_FUTA": ["FUTA", "FICA", "Form 941"],
    "TX_PEOAct": ["State PEO licensing", "Model PEO Acts"],
}
# Short names that are too ambiguous to match on their own.
NO_SHORT = {"EPA"}

# ---------------------------------------------------------------- curated proposals
# (rule id, authority key, relation, note). Authority keys: PEO-graph local names, CITED_LAWS / IEEE keys,
# scheme keys (ke-scheme local names), or "std:<substring of a Rules Map standards row name>".
CURATED = [
    # wage and hour
    ("PAY-001", "FLSA", "implements", "Req: pay overtime to non-exempt workers; exempt salary rate"),
    ("PAY-001", "FLSA_OT2024", "references", "Rescinded 2024 rule; restored the $684/week threshold"),
    ("PAY-008", "FLSA", "implements", "Req: pay overtime to non-exempt workers"),
    ("PAY-008", "IL_MWL", "references", "Illinois overtime under the Minimum Wage Law"),
    ("PAY-005", "CA-LC510", "implements", "Daily overtime"), ("PAY-006", "CA-LC510", "implements", "Double time"),
    ("PAY-009", "CHI_FWW", "implements", "Req: advance schedule notice"),
    ("PAY-016", "FLSA", "implements", "Tip credit"), ("PAY-016", "IL_MWL", "implements", "Illinois tipped rate"),
    ("PAY-016", "COOK_MWO", "implements", "Cook County tipped rate"), ("PAY-016", "CHI_MWO", "implements", "Chicago tipped rate"),
    ("PAY-025", "TX_Payday", "references", "Req: pay on time, including final pay"),
    ("PAY-021", "FICA_FUTA", "implements", "Req: withhold and deposit employment taxes"),
    ("PAY-022", "FICA_FUTA", "implements", "Annual information returns"),
    ("PAY-027", "FICA_FUTA", "implements", "FUTA wage base"),
    ("PAY-023", "CPEO", "implements", "CPEO quarterly attestations"), ("PAY-024", "CPEO", "implements", "CPEO surety bond"),
    *[("PAY-026", k, "implements", "Req: pay at least the applicable minimum wage; highest rate governs")
      for k in ("FLSA", "IL_MWL", "COOK_MWO", "CHI_MWO", "TX_MWA", "CA_MinWage", "NY_MinWage")],
    # benefits
    *[(r, "ACA_4980H", "implements", "Req: offer health coverage") for r in ("BEN-001", "BEN-002", "BEN-003", "BEN-004", "BEN-020")],
    *[(r, "ERISA", "implements", "Req: act as plan fiduciary") for r in ("BEN-005", "BEN-006", "BEN-007")],
    ("BEN-015", "COBRA", "implements", "Req: offer COBRA continuation"),
    ("BEN-008", "IRC125", "implements", "Non-discrimination testing"), ("BEN-017", "IRC125", "implements", "Pretax elections"),
    ("BEN-022", "IRC125", "implements", "Qualifying life events"),
    *[(r, "SECURE2", "implements", "") for r in ("BEN-009", "BEN-010", "BEN-011")],
    ("BEN-012", "CAA2021", "implements", "Machine-readable files"), ("BEN-013", "CAA2021", "implements", "RxDC"),
    ("BEN-014", "MHPAEA", "implements", "Comparative analysis"),
    ("BEN-016", "HIPAA", "implements", ""),
    # safety, leave and accommodation
    *[(r, "OSHAct", "implements", "Req: keep a safe workplace") for r in ("CMP-001", "CMP-002", "CMP-006", "CMP-021")],
    *[(r, "OSHA-1904", "implements", "Recordkeeping and electronic submission") for r in ("CMP-001", "CMP-002", "CMP-021")],
    *[(r, "CA-SB553", "implements", "") for r in ("CMP-003", "CMP-004", "CMP-005")],
    ("CMP-011", "ADA", "implements", "Req: provide reasonable accommodation"),
    ("CMP-012", "PWFA", "implements", "Req: provide reasonable accommodation"),
    ("CMP-013", "PUMP", "implements", ""),
    *[("CMP-014", k, "references", "State civil rights statute with its own interactive process")
      for k in ("IHRA", "FEHA", "NYSHRL", "TCHRA")],
    ("CMP-016", "FMLA", "implements", "Req: provide family and medical leave"),
    ("CMP-016", "CFRA", "references", "California family leave runs with FMLA"),
    ("CMP-016", "NY_PrenatalLeave", "references", "Separate paid prenatal leave bank in New York"),
    *[("CMP-019", k, "implements", "Req: provide accrued paid sick or any-purpose leave")
      for k in ("IL_PLAWA", "COOK_PLO", "CHI_PLO", "CA_PSL", "NY_PSL", "NYC_ESSTA")],
    ("CMP-019", "AUS_EST", "references", "Held preempted by the Texas Minimum Wage Act; keep out of accrual rules"),
    # talent
    ("TAL-001", "TitleVII", "implements", "Req: do not discriminate"), ("TAL-001", "ADEA", "implements", "Req: do not discriminate"),
    ("TAL-001", "GINA", "implements", ""),
    ("TAL-002", "UGESP", "implements", "Adverse impact and the four-fifths rule"),
    ("TAL-003", "NYC_LL144", "implements", "Req: annual bias audit"),
    ("TAL-003", "IL_AI_HB3773", "references", "Req: no discriminatory use of AI"),
    ("TAL-003", "UGESP", "references", "Impact ratios follow the four-fifths convention"),
    ("TAL-003", "IEEE-7003", "references", "Bias profile and validation data"),
    ("TAL-004", "NYC_LL144", "implements", "Req: notice of AI use"), ("TAL-004", "IL_AI_HB3773", "implements", "Req: notice of AI use"),
    *[("TAL-005", k, "implements", "Req: post the pay range") for k in ("CA_PayTransparency", "NYC_PayTransparency", "IL_EPA_Transparency")],
    ("TAL-006", "EPA", "references", "Equal pay for equal work"),
    ("TAL-010", "FCRA", "implements", ""), ("TAL-011", "FCRA", "implements", ""),
    ("TAL-012", "CA-SB1343", "implements", ""), ("TAL-012", "NY-201G", "implements", ""), ("TAL-013", "CA-SB1343", "implements", ""),
    ("TAL-014", "IRCA", "implements", "Req: verify work eligibility"),
    ("TAL-015", "EEO1", "implements", ""), ("TAL-016", "IL_EPA_Transparency", "references", "Illinois equal pay"),
    ("TAL-016", "EPA", "references", ""),
    # PEO
    *[(r, "CPEO", "implements", "") for r in ("PEO-001", "PEO-002", "PEO-003")],
    ("PEO-006", "TX_PEOAct", "implements", "Allocation of employer responsibilities"),
    ("PEO-007", "TX_PEOAct", "implements", "Req: hold a PEO license"),
    # technology, privacy and AI governance
    ("TEC-004", "HIPAA", "implements", ""), ("TEC-006", "CCPA", "implements", ""),
    ("TEC-010", "BIPA", "references", "Req: biometric consent"), ("TEC-011", "IEEE-7005", "references", "Employee data minimization"),
    ("TEC-011", "IEEE-7002", "references", "Privacy engineering process"), ("TEC-019", "IEEE-7005", "references", "Destroying employee data"),
    ("AIG-005", "IEEE-7000", "references", "Values-based requirements in the impact assessment"),
    ("AIG-010", "IEEE-7003", "conforms-to", "Bias profile and validation data"),
    ("AIG-010", "UGESP", "references", "Four-fifths rule"),
    ("AIG-011", "IEEE-7001", "references", "Transparency levels for model and agent cards"),
    ("AIG-001", "IEEE-3119", "references", "Vendor AI features enter the registry through procurement"),
    # SSOT catalog items (pre-loaded from the 3 Dec 2026 design documents)
    ("AI-12", "UGESP", "implements", "Adverse impact ratio ≥ 0.80 is the four-fifths rule"),
    ("AI-12", "IEEE-7003", "references", ""), ("AI-12", "IL_AI_HB3773", "references", ""),
    ("AI-01", "ISO42001", "conforms-to", "Certificate per AI component"), ("AI-01", "IEEE-3119", "references", "Vendor features"),
    ("DAT-09", "IEEE-7005", "references", ""), ("DAT-09", "IEEE-7002", "references", ""),
    ("DAT-06", "W3C_PROV", "conforms-to", "Provenance triple as PROV-O"),
    ("SEM-02", "ISO25964", "conforms-to", "Label records"), ("SEM-01", "ISO704", "conforms-to", "Naming and definitions"),
    ("DEC-02", "W3C_SHACL", "conforms-to", "Policy compiled to SHACL"),
    ("DAT-02", "std:ISO/IEC 25012", "conforms-to", "Data quality dimensions"),
    ("AI-02", "std:ISO/IEC 25059", "references", "Quality model for AI systems"),
    ("AI-08", "std:RDSG Semantic Gateway and MTBH", "implements", ""),
    ("DEC-13", "ISO30300", "references", "Records of overrides"),
    ("ANA-01", "ISO30414", "references", "Human capital metric definitions"),
]
