import sys
CONF = {
 "inbound": ("Inbound Semantic Services", "Solution Architecture · The Governed Front Door of the SKL",
   "Built from the Inbound Semantic Services Architecture v1.0 and Implementation Roadmap v1.0, with the Design Frameworks and Agent Catalog. One of four Semantic Services programs under the SKL Semantic Services Baseline. Section 8 is the program plan KE Roadmap loads.",
   [("PART I","Concept and System","Purpose, scope, the inbound flow and rules, microservices and agents, operating modes and learning.",["2","3","4","5","6"]),
    ("PART II","Gates, Plan and Decisions","Inbound gates and measures, the program plan KE Roadmap loads, decisions, risks and next steps.",["7","8","9"])]),
 "processing": ("Processing Semantic Services", "Solution Architecture · Mapping, Applicability, Measurement and Access",
   "Built from Processing Semantic Services: Design, with the Design Frameworks and Agent Catalog. One of four Semantic Services programs under the SKL Semantic Services Baseline. Section 8 is the program plan KE Roadmap loads; its weeks are proposed estimates.",
   [("PART I","Concept and System","Purpose, scope, the six flows, mapping and applicability, measurement, tenancy and components.",["2","3","4","5","6","7"]),
    ("PART II","Plan and Decisions","The program plan KE Roadmap loads, decisions, risks and next steps.",["8","9"])]),
 "outbound": ("Outbound Semantic Services", "Solution Architecture · One Governed Path from Question to Answer",
   "Built from Outbound Semantic Services: Design, with the Design Frameworks and Agent Catalog. One of four Semantic Services programs under the SKL Semantic Services Baseline. Section 8 is the program plan KE Roadmap loads; its weeks are proposed estimates.",
   [("PART I","Concept and System","Purpose, scope, the twelve-step contract, front doors, context engine, governance spine and components.",["2","3","4","5","6","7"]),
    ("PART II","Plan and Decisions","The program plan KE Roadmap loads, open questions, risks and next steps.",["8","9"])]),
 "downstream": ("SKL Downstream Integration", "Solution Architecture · Snowflake, Cortex and LangSmith",
   "Built from SKL Downstream Integration: Snowflake, Cortex and LangSmith, with the Design Frameworks and Agent Catalog. One of four Semantic Services programs under the SKL Semantic Services Baseline. Section 8 is the program plan KE Roadmap loads; its weeks are proposed estimates.",
   [("PART I","Concept and System","Purpose, the five decisions, federated orchestration, the services catalog, release train, events, personas and LangSmith.",["2","3","4","5"]),
    ("PART II","Independence, Plan and Decisions","Vendor independence, risks, the program plan KE Roadmap loads, open decisions and next steps.",["6","7","8","9"])]),
}
k = sys.argv[1]; t, sub, note, parts = CONF[k]
print(f'''VERSION, STATUS, DATE = "1.0", "Draft", "December 17, 2026"
TITLE = {t!r}
SUBTITLE = {sub!r}
COVER_NOTE = {note!r}
PARTS = [("DOCUMENT CONTROL", "Document Control", None, ["1"])] + {parts!r}
''')
