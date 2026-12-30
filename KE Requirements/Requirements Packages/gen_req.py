"""REQ-VOC 0.1.0: requirements for VOC interview ingestion, the Customer 360 instance graphs, title in the SKL Core and
the Persona Registry assembly. Writes the REG requirements package (JSON) and the requirements document (Markdown)."""
import json, datetime
NOW = "2026-12-29T15:00:00Z"; V = "0.1.0"
R = {}
R["portfolios"] = [dict(id="PF-EA", name="Enterprise Analytics", owner="Enterprise Analytics leadership")]
R["initiatives"] = [dict(id="IN-VOC", name="Customer value from the voice of the customer", portfolio="PF-EA", outcomes=[], owner="Jeffrey Wallk, Sr. Semantic Architect", status="Proposed")]
R["projects"] = [dict(id="PRJ-VOC", name="VOC interview ingestion and the Persona Registry", initiative="IN-VOC", owner="Jeffrey Wallk, Sr. Semantic Architect", status="Proposed")]
R["personas"] = [
  dict(id="P-VOC-1", name="Customer insights researcher", kind="Internal", description="Runs voice-of-the-customer interviews with appreciative inquiry and codes what customers say into jobs, steps and outcomes."),
  dict(id="P-VOC-2", name="Product owner", kind="Internal", description="Decides which features to build from approved desired outcomes ranked by value gap."),
  dict(id="P-VOC-3", name="Persona Registry steward", kind="Internal", description="Keeps persona instances and the personal data behind them accurate, lawful and current.")]
R["jobs"] = [
  dict(id="JOB-VOC-1", name="Turn a VOC interview into evidence of customer value", persona="P-VOC-1", kind="Functional"),
  dict(id="JOB-VOC-2", name="Decide which features move customer value", persona="P-VOC-2", kind="Functional"),
  dict(id="JOB-VOC-3", name="Keep persona data trustworthy and lawful", persona="P-VOC-3", kind="Functional"),
  dict(id="JOB-VOC-4", name="Feel confident that a persona reflects what the customer actually said", persona="P-VOC-2", kind="Emotional")]
R["jobSteps"] = [
  dict(id="JS-VOC-1", name="Capture and store the interview", job="JOB-VOC-1", order=1),
  dict(id="JS-VOC-2", name="Place what was said in the inquiry phases", job="JOB-VOC-1", order=2),
  dict(id="JS-VOC-3", name="Code jobs, steps, outcomes and the parties heard", job="JOB-VOC-1", order=3),
  dict(id="JS-VOC-4", name="Review and publish the persona instance", job="JOB-VOC-1", order=4),
  dict(id="JS-VOC-5", name="Find the persona instances and outcomes for a segment", job="JOB-VOC-2", order=1),
  dict(id="JS-VOC-6", name="Trace a requirement back to the customer's words", job="JOB-VOC-2", order=2),
  dict(id="JS-VOC-7", name="Control personal data and consent", job="JOB-VOC-3", order=1),
  dict(id="JS-VOC-8", name="Supersede and retire persona instances", job="JOB-VOC-3", order=2)]
def O(i, text, step, d, metric, kind="Functional"):
    return dict(id=f"OUT-VOC-{i:02d}", kind=kind, text=text, step=step, direction=d, metric=metric, status="Proposed", evidence=[], objectives=[], policies=[], refines=[], dependsOn=[], conflictsWith=[], contributesTo=[])
R["outcomes"] = [
  O(1, "Minimize the time from a finished interview to a reviewed persona instance", "JS-VOC-4", "Minimize", "working days"),
  O(2, "Minimize the number of interview passages not placed in an inquiry phase", "JS-VOC-2", "Minimize", "passages per interview"),
  O(3, "Minimize the number of jobs and outcomes recorded without a supporting excerpt", "JS-VOC-3", "Minimize", "unsupported items per interview"),
  O(4, "Minimize the re-entry of people, organizations, titles and roles already held", "JS-VOC-3", "Minimize", "duplicate party records per month"),
  O(5, "Minimize the time to find the persona instances for a role, title or segment", "JS-VOC-5", "Minimize", "minutes per search"),
  O(6, "Minimize the number of steps to trace a requirement to the customer's words", "JS-VOC-6", "Minimize", "navigation steps"),
  O(7, "Minimize the personal data held outside the identification facet", "JS-VOC-7", "Minimize", "personal values outside the facet"),
  O(8, "Minimize the persona instances loaded without recorded consent", "JS-VOC-7", "Minimize", "instances without consent"),
  O(9, "Minimize the persona instances left Active after they are superseded", "JS-VOC-8", "Minimize", "stale Active instances"),
  O(10, "Feel confident that each persona instance says what the customer said", "JS-VOC-4", "Maximize", "", "Emotional")]
R["outcomes"][9].pop("metric")
for o, pol in zip(R["outcomes"], [[], [], [], [], [], [], ["POL-VOC-3"], ["POL-VOC-2"], [], []]): o["policies"] = pol
R["initiatives"][0]["outcomes"] = [o["id"] for o in R["outcomes"]]
R["policies"] = [
  dict(id="POL-VOC-1", name="No protected attributes", kind="Standard", text="Personas, jobs and outcomes describe work, never age, gender, ethnicity, health or other protected characteristics.", source="Semantic Governance 2.5 §3.13, Rules"),
  dict(id="POL-VOC-2", name="Consent before mapping", kind="Standard", text="A VOC interview without recorded consent is not mapped to the instance graphs.", source="Semantic Governance 2.5 §3.13, Rules added in v2.5"),
  dict(id="POL-VOC-3", name="Personal data out of IRIs and person instances", kind="Standard", text="No name or contact detail appears in an IRI or on a person instance; personal values are profile attributes marked as personal data.", source="Semantic Governance 2.5 §3.2 IG-04"),
  dict(id="POL-VOC-4", name="Instance graphs validated before load", kind="Standard", text="Every load of a Customer 360 instance graph passes shapes-domain-customer-360; a violation blocks the load.", source="Semantic Governance 2.5 §3.2 IG-06"),
  dict(id="POL-VOC-5", name="Instance data is not promoted", kind="Standard", text="Instance data is loaded per environment and never promoted; synthetic examples never reach production.", source="Semantic Governance 2.5 §3.2 IG-07")]
F = lambda i, name, outs, pols, parent=None, desc="": dict(id=i, name=name, **({"parent": parent} if parent else {"project": "PRJ-VOC"}), description=desc, outcomes=outs, status="Proposed", dependsOn=[], conflictsWith=[], contributesTo=[], objectives=[], capabilities=[], policies=pols)
R["features"] = [
  F("FT-VOC-1", "VOC interview capture and its instance graph", ["OUT-VOC-01", "OUT-VOC-08"], ["POL-VOC-2", "POL-VOC-4"], desc="Register a VOC interview document, keep it in its repository and describe it in the voice-of-the-customer-interview graph."),
  F("FT-VOC-1.1", "Document registration and checksum", ["OUT-VOC-01"], [], "FT-VOC-1"),
  F("FT-VOC-1.2", "Consent and personal-data screening", ["OUT-VOC-08", "OUT-VOC-07"], ["POL-VOC-2", "POL-VOC-3"], "FT-VOC-1"),
  F("FT-VOC-2", "Appreciative inquiry mapping", ["OUT-VOC-02", "OUT-VOC-03"], ["POL-VOC-1"], desc="Place every passage in the discover, dream, design or destiny phase and code excerpts as evidence for jobs, steps and outcomes."),
  F("FT-VOC-2.1", "Inquiry phase segmentation", ["OUT-VOC-02"], [], "FT-VOC-2"),
  F("FT-VOC-2.2", "Excerpt coding with researcher review", ["OUT-VOC-03", "OUT-VOC-10"], [], "FT-VOC-2"),
  F("FT-VOC-3", "Party resolution: person, organization, title and role", ["OUT-VOC-04"], ["POL-VOC-3"], desc="Resolve the parties heard to existing instances or mint new ones; titles shared, roles owned by one bearer."),
  F("FT-VOC-3.1", "Title normalization against the core title taxonomy", ["OUT-VOC-04", "OUT-VOC-05"], [], "FT-VOC-3"),
  F("FT-VOC-3.2", "Customer role assignment, internal or external", ["OUT-VOC-05"], [], "FT-VOC-3"),
  F("FT-VOC-4", "Persona Registry assembly", ["OUT-VOC-01", "OUT-VOC-05", "OUT-VOC-09", "OUT-VOC-10"], ["POL-VOC-3", "POL-VOC-4"], desc="Assemble one persona instance per interview by linking its parts by IRI, with profile facets, provenance and status."),
  F("FT-VOC-4.1", "Profile attributes in seven facets", ["OUT-VOC-05", "OUT-VOC-07"], ["POL-VOC-3"], "FT-VOC-4"),
  F("FT-VOC-4.2", "Assembly provenance", ["OUT-VOC-10"], [], "FT-VOC-4"),
  F("FT-VOC-4.3", "Persona instance status lifecycle", ["OUT-VOC-09"], [], "FT-VOC-4"),
  F("FT-VOC-5", "REG pin of persona instances and evidence lineage", ["OUT-VOC-06", "OUT-VOC-10"], [], desc="Pin Active persona instances by IRI at the outcome level and trace outcome evidence to interview excerpts."),
  F("FT-VOC-6", "Requirements package import", ["OUT-VOC-06"], [], desc="Import a REG requirements package (JSON) into the REG as Draft, with a preview of counts and conflicts.")]
R["dps"] = [dict(id=f"DP-VOC-{i}", name=n) for i, n in enumerate([
  "Instance IRI pattern https://www.insperity.com/resource/customer-360/{class}/{stable-id}",
  "One named graph per class in instances-customer-360",
  "VOC identifier VOC-nnnn as the stable key; derived ids -j, -s, -o",
  "SHACL shapes shapes-domain-customer-360 0.2.0",
  "Title normalization rule (lower-case hyphenated designation)",
  "Profile facets and taxonomy concepts of the core persona taxonomy",
  "Persona assembly record (pr:persona-assembly, pr:usedPart)",
  "REG requirements package format ke-reg-requirements-package 1.0"], 1)]
R["acs"] = []
def AC(i, method, text): R["acs"].append(dict(id=f"AC-VOC-{i:02d}", method=method, text=text)); return f"AC-VOC-{i:02d}"
R["reqs"] = []
def REQ(i, feature, outcome, cls, statement, rationale, acs, dps, pols=[], priority="Must", rv="People", form=None):
    r = dict(id=f"FR-VOC-{i:03d}", feature=feature, outcome=outcome, policies=pols, cls=cls, priority=priority, status="Draft", version="0.1.0", rv=rv, statement=statement, rationale=rationale, criteria=acs, dps=dps, ucas=[], dependsOn=[], conflictsWith=[])
    if form: r["form"] = form
    R["reqs"].append(r)
REQ(1, "FT-VOC-1.1", "OUT-VOC-01", "FunctionalRequirement", "The ingestion service shall register each VOC interview document with a unique identifier VOC-nnnn, its repository location, media type and SHA-256 checksum in the voice-of-the-customer-interview graph.",
    "The document stays in its repository; its IRI is the key every other instance links to.", [AC(1, "Test", "SPARQL ASK: every ai:voice-of-the-customer-interview has exactly one identifier matching ^VOC-[0-9]{4,}$, one location, one media type and one checksum.")], ["DP-VOC-1", "DP-VOC-3"],
    form=dict(s="ai:voice-of-the-customer-interview", m="shall", p="has", o="ai:hasDocumentChecksum", cond="per document"))
REQ(2, "FT-VOC-1.1", "OUT-VOC-01", "FunctionalRequirement", "The ingestion service shall detect a changed document by its checksum and create a new load rather than overwrite the earlier instances.",
    "Instances keep the evidence they were coded from.", [AC(2, "Test", "Loading a document whose checksum differs from the registered one produces a change record and leaves the earlier load intact.")], ["DP-VOC-3"], priority="Should")
REQ(3, "FT-VOC-1.2", "OUT-VOC-08", "ComplianceRequirement", "The ingestion service shall not map an interview to any instance graph until consent is recorded on its persona interview.",
    "Policy POL-VOC-2.", [AC(3, "Test", "SHACL: persona-interview-shape requires ai:isConsentRecorded true; a load without it is blocked.")], ["DP-VOC-4"], ["POL-VOC-2"])
REQ(4, "FT-VOC-1.2", "OUT-VOC-07", "ComplianceRequirement", "The screening step shall locate personal data in the document and pass it on only as profile attributes marked pr:isPersonalData in the identification facet.",
    "Policy POL-VOC-3; personal data stays out of IRIs and person instances.", [AC(4, "Test", "SHACL: person-shape forbids rdfs:label and skos:prefLabel on core:person; SPARQL ASK finds no IRI containing a name or email.")], ["DP-VOC-1", "DP-VOC-6"], ["POL-VOC-3"])
REQ(5, "FT-VOC-2.1", "OUT-VOC-02", "FunctionalRequirement", "The mapping step shall place every note taken from the interview in exactly one inquiry phase: discover, dream, design or destiny.",
    "Every interview is warehoused through the appreciative inquiry template.", [AC(5, "Test", "SHACL: interview-note-shape requires exactly one ai:hasInquiryPhase.")], ["DP-VOC-4"])
REQ(6, "FT-VOC-2.2", "OUT-VOC-03", "FunctionalRequirement", "The coding agent shall propose each job, job step and desired outcome together with at least one excerpt linked to it by ai:isEvidenceFor, and a researcher shall accept or correct the proposal before the load.",
    "Evidence before authority; agents propose, people approve.", [AC(6, "Demonstration", "A coded interview is reviewed in the workbench; no job, step or outcome reaches the load without an excerpt and a recorded acceptance.")], [], ["POL-VOC-1"])
REQ(7, "FT-VOC-2.2", "OUT-VOC-03", "ControlRequirement", "The coding agent shall not record age, gender, ethnicity, health or any other protected characteristic in a job, step, outcome or profile attribute.",
    "Policy POL-VOC-1.", [AC(7, "Inspection", "A sample of coded interviews is inspected each release; any protected characteristic is a defect.")], [], ["POL-VOC-1"])
REQ(8, "FT-VOC-3", "OUT-VOC-04", "FunctionalRequirement", "The party resolution step shall link the interviewee to an existing person instance when one is matched, and mint an opaque identifier only for a new person.",
    "Avoids duplicate parties across interviews.", [AC(8, "Test", "Two interviews with the same matched person produce one core:person with two persona instances.")], ["DP-VOC-1"])
REQ(9, "FT-VOC-3.1", "OUT-VOC-04", "FunctionalRequirement", "The party resolution step shall link each person to a shared core:title instance named from the normalized title, classified by one concept of the core title taxonomy, through core:hasTitle.",
    "Title is mapped to person and organization the way role is (Ontology Core 0.2.0).", [AC(9, "Test", "SHACL: title-shape requires one skos:prefLabel and one dcterms:subject in the core title taxonomy; two persons with the title payroll manager share one instance.")], ["DP-VOC-5"],
    form=dict(s="core:person", m="shall", p="core:hasTitle", o="core:title", cond="when a title is heard"))
REQ(10, "FT-VOC-3.2", "OUT-VOC-05", "FunctionalRequirement", "The party resolution step shall give each interviewed person a role owned by that person and classified as an internal or an external customer in the core role taxonomy 0.2.0.",
    "Whether a persona is internal or external is a role, not a literal (D59).", [AC(10, "Test", "SHACL: role-shape requires exactly one core:roleOf and a dcterms:subject in the core role taxonomy; every persona instance includes a customer role.")], [])
REQ(11, "FT-VOC-4", "OUT-VOC-01", "FunctionalRequirement", "The Persona Registry assembly service shall assemble exactly one persona instance per VOC interview, linked by IRI to its interview, person, organization, title, roles, profile attributes, jobs, job steps and desired outcomes, and copy none of them.",
    "The registry is an assembly of parts from the instance graphs.", [AC(11, "Test", "SHACL: persona-instance-shape (at most one pr:isAssembledFrom, one pr:representsPerson, at least one pr:includesRole); an Active instance has at least one core:performsJob; SPARQL ASK finds no persona graph triple about a part other than the links.")], ["DP-VOC-2", "DP-VOC-7"], ["POL-VOC-4"])
REQ(12, "FT-VOC-4.1", "OUT-VOC-05", "FunctionalRequirement", "The assembly service shall place each profile attribute in one of the seven profile facets and classify it with one concept of the core persona or party taxonomy.",
    "Identification, demographics, party, preferences, type, history and event.", [AC(12, "Test", "SHACL: profile-attribute-shape requires one key, value, facet, dcterms:subject and isPersonalData.")], ["DP-VOC-6"], ["POL-VOC-3"])
REQ(13, "FT-VOC-4.2", "OUT-VOC-10", "FunctionalRequirement", "The assembly service shall record each run as a pr:persona-assembly with its finish time and every part it used.",
    "Provenance lets a product owner see what a persona rests on.", [AC(13, "Test", "Every persona instance has pr:wasAssembledBy a run whose pr:usedPart includes its interview.")], ["DP-VOC-7"])
REQ(14, "FT-VOC-4.3", "OUT-VOC-09", "FunctionalRequirement", "The Persona Registry shall hold a persona instance as Draft until a researcher reviews it, as Active once reviewed, and as Retired, never deleted, when it is superseded.",
    "Persona instances are evidence; history must survive.", [AC(14, "Demonstration", "A persona instance is reviewed, activated and superseded in the workbench; the retired instance remains readable.")], [])
REQ(15, "FT-VOC-4", "OUT-VOC-01", "NonFunctionalRequirement", "The ingestion and assembly services shall load the instance graphs of one interview only when all of them pass shapes-domain-customer-360, and shall load nothing otherwise.",
    "Policy POL-VOC-4; a partial load would break the lineage.", [AC(15, "Test", "A load with one violating graph leaves instances-customer-360 unchanged and reports the violation.")], ["DP-VOC-4"], ["POL-VOC-4"])
REQ(16, "FT-VOC-5", "OUT-VOC-06", "FunctionalRequirement", "The RE Workbench shall pin Active persona instances into the REG by IRI with their jobs, job steps and outcomes, without any profile attribute or personal data.",
    "RE-D19.", [AC(16, "Test", "After a pin, SPARQL on the REG finds the persona instance IRI and no pr:hasAttributeValue.")], [], ["POL-VOC-3"])
REQ(17, "FT-VOC-5", "OUT-VOC-06", "FunctionalRequirement", "The REG lineage view shall trace a shall-statement through its feature and outcome to the interview excerpts that evidence the outcome.",
    "RE-D20; the customer's words at the end of the thread.", [AC(17, "Demonstration", "Selecting a shall-statement in the Lineage Graph shows the excerpt text of its outcome's evidence.")], [], priority="Should")
REQ(18, "FT-VOC-6", "OUT-VOC-06", "FunctionalRequirement", "The RE Workbench shall import a requirements package into the REG as Draft or Proposed records, preview counts and ID conflicts first, and never overwrite an existing record unless the user chooses to.",
    "RE-D21.", [AC(18, "Test", "Importing REQ-VOC 0.1.0 into an empty REG adds every record with Draft or Proposed status; importing it again reports every ID as a conflict and changes nothing.")], ["DP-VOC-8"])
R["des"] = [dict(id=f"DE-VOC-{i}", feature=f, name=n, kind=k, dps=d, registryEntry=e, registryStatus=s) for i, (f, n, k, d, e, s) in enumerate([
  ("FT-VOC-1", "Inbound orchestration agent", "agent", [], "inbound-orchestration-agent", "Planned"),
  ("FT-VOC-1.1", "Locate, access and extract asset", "service", ["DP-VOC-3"], "extract-asset", "Planned"),
  ("FT-VOC-1.2", "Screen asset (personal data and consent)", "service", ["DP-VOC-6"], "screen-asset", "Planned"),
  ("FT-VOC-2.1", "Segment inquiry phases", "service", [], "segment-inquiry-phases", "Proposed"),
  ("FT-VOC-2.2", "VOC coding agent", "agent", [], "voc-coding-agent", "Proposed"),
  ("FT-VOC-2.2", "Code JTBD elements", "service", [], "code-jtbd-elements", "Proposed"),
  ("FT-VOC-3", "Resolve parties", "service", ["DP-VOC-1", "DP-VOC-5"], "resolve-parties", "Proposed"),
  ("FT-VOC-4", "Assemble persona instance", "service", ["DP-VOC-2", "DP-VOC-7"], "assemble-persona-instance", "Proposed"),
  ("FT-VOC-4", "Persona assembly agent", "agent", ["DP-VOC-7"], "persona-assembly-agent", "Proposed"),
  ("FT-VOC-1", "Validate, package and load graph", "service", ["DP-VOC-4"], "load-graph", "Planned"),
  ("FT-VOC-6", "RE Workbench requirements import", "service", ["DP-VOC-8"], "", "Built (RE Workbench 2.5.0)")], 1)]
R["roadmaps"] = [dict(id="RM-SSOT", name="SSOT roadmap", kind="SSOT", owner="SSOT pillar owners"), dict(id="RM-SKL", name="SKL update roadmap", kind="SKL", owner="SKL domain stewards"), dict(id="RM-REG", name="Registry roadmap", kind="Registry", owner="Semantic Services registry owner")]
R["registryProposals"] = [dict(id=f"RP-VOC-{i}", name=n, entry=e, entryType=t, contract=c, status="Proposed", roadmap="RM-REG", wave=w, owner="Semantic Services registry owner", fulfils=fl, dependsOn=[]) for i, (n, e, t, c, w, fl) in enumerate([
  ("Segment inquiry phases", "segment-inquiry-phases", "microservice", "Splits extracted interview text into notes and assigns each to discover, dream, design or destiny; emits ai:interview-note triples.", 1, ["DE-VOC-4"]),
  ("Code JTBD elements", "code-jtbd-elements", "microservice", "Proposes jobs, job steps and desired outcomes with the excerpts that evidence them; never writes without review.", 1, ["DE-VOC-6"]),
  ("Resolve parties", "resolve-parties", "microservice", "Matches or mints person, organization, title and role instances; normalizes titles; assigns customer roles.", 1, ["DE-VOC-7"]),
  ("Assemble persona instance", "assemble-persona-instance", "microservice", "Assembles one persona instance per interview by IRI links and records the assembly run.", 2, ["DE-VOC-8"]),
  ("VOC coding agent", "voc-coding-agent", "agent", "Drives phase segmentation and JTBD coding, presents proposals for researcher review; allowed actions: propose-note, propose-excerpt, propose-job, propose-outcome.", 1, ["DE-VOC-5"]),
  ("Persona assembly agent", "persona-assembly-agent", "agent", "Orchestrates the assembly, status changes and supersession of persona instances; allowed actions: assemble, activate, retire.", 2, ["DE-VOC-9"])], 1)]
R["extensionRequests"] = [dict(id=f"ER-VOC-{i}", term=t, proposed=p, status="Proposed", kind=k, roadmap="RM-SKL", wave=1, owner="SKL domain stewards", fulfils=fl, dependsOn=[]) for i, (t, p, k, fl) in enumerate([
  ("core:title", "Ontology Core 0.2.0: core:title, core:hasTitle, core:titleOf, core:signifiesRole (CHG-004)", "Ontology", ["FR-VOC-009"]),
  ("Core title vocabulary and taxonomy", "vocabulary-core-title and taxonomy-core-title 0.1.0", "Taxonomy", ["FR-VOC-009"]),
  ("Customer role", "vocabulary-core-role and taxonomy-core-role 0.2.0: customer, internal customer, external customer", "Taxonomy", ["FR-VOC-010"]),
  ("ai:voice-of-the-customer-interview", "Appreciative Inquiry ontology 0.4.0: the VOC interview document and its links", "Ontology", ["FR-VOC-001", "FR-VOC-005"]),
  ("Persona registry ontology", "ontology-domain-persona-registry 0.3.0: persona instance assembly and persona profile terms", "Ontology", ["FR-VOC-011", "FR-VOC-012", "FR-VOC-013"]),
  ("Customer 360 instance shapes", "shapes-domain-customer-360 0.2.0", "Shapes", ["FR-VOC-015"])], 1)]
R["ssotRequests"] = [dict(id=f"SCR-VOC-{i}", name=n, proposed=p, status="Proposed", req=rq, roadmap="RM-SSOT", wave=w, owner="SSOT pillar owners", fulfils=[rq], dependsOn=[]) for i, (n, p, rq, w) in enumerate([
  ("Consent rule for VOC interviews", "Rule: an interview is mapped only when consent is recorded; the evidence of consent is kept with the document.", "FR-VOC-003", 1),
  ("Retention of VOC documents and personal profile attributes", "Constraint: retention period per document class and for attributes marked personal data; deletion or anonymization on expiry.", "FR-VOC-004", 1),
  ("Title normalization", "Rule: how a spoken title is normalized to a shared title instance and its taxonomy concept.", "FR-VOC-009", 1)], 1)]
pkg = dict(format="ke-reg-requirements-package", formatVersion="1.0", id="REQ-VOC", version=V, title="Requirements: VOC interview ingestion, Customer 360 instance graphs and the Persona Registry",
  created=NOW, author="Jeffrey Wallk", status="Draft", changePackage="CHG-004",
  sources=["Semantic Governance 2.5 (Draft) sections 1.4, 3.2, 3.13", "Semantic Architecture 7.3 sections 6.6, 8.6, 9.5", "Requirements Engineering Architecture 2.1 sections 12.9, 12.10"],
  note="Every record imports as Draft or Proposed. Persona instances are not part of the package: they come from VOC interviews through the Persona Registry.",
  records=R)
json.dump(pkg, open("/home/claude/req/REQ-VOC-0.1.0.json", "w"), indent=2, ensure_ascii=False)
print({k: len(v) for k, v in R.items()})
