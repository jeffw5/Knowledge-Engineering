"""SHACL shapes for the Customer 360 instance graphs and a synthetic example across the ten graphs (CHG-004)."""
import sys
OUT = sys.argv[1]; NOW = "2026-12-29T15:00:00Z"; TODAY = "2026-12-29"
SH = "https://www.insperity.com/shapes/domain-customer-360/"
PFX = """@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix skos:    <http://www.w3.org/2004/02/skos/core#> .
@prefix sh:      <http://www.w3.org/ns/shacl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix vaem:    <http://www.linkedmodel.org/schema/vaem#> .
@prefix vann:    <http://purl.org/vocab/vann/> .
@prefix core:    <https://www.insperity.com/ontology/core/> .
@prefix jtbd:    <https://www.insperity.com/ontology/jobs-to-be-done/> .
@prefix ai:      <https://www.insperity.com/ontology/appreciative-inquiry/> .
@prefix pr:      <https://www.insperity.com/ontology/domain-persona-registry/> .
@prefix domaintax:<https://www.insperity.com/taxonomy/core-domain/> .
"""
def shape(name, target, label, d, props):
    out = f"""
c360sh:{name}-shape a sh:NodeShape ;
    rdfs:label "{label} shape"@en ;
    skos:prefLabel "{label} shape"@en ;
    skos:definition "{d}"@en ;
    sh:targetClass {target} ;
    rdfs:isDefinedBy <{SH}> ;
"""
    ps = []
    for p in props:
        body = " ; ".join(p[1:])
        ps.append(f"    sh:property [ sh:path {p[0]} ; {body} ]")
    return out + " ;\n".join(ps) + " .\n"
s = PFX + f"@prefix c360sh:  <{SH}> .\n\n" + f"""<{SH}> a owl:Ontology ;
    rdfs:label "Customer 360 instance shapes"@en ;
    skos:prefLabel "Customer 360 instance shapes"@en ;
    dcterms:title "Customer 360 instance shapes"@en ;
    skos:altLabel "Shapes | Domain | Customer 360"@en ;
    dcterms:description "SHACL shapes that the Customer 360 instance graphs must meet before they are loaded into the instances-customer-360 repository: the voice of the customer interview document, its persona interview record, the person, organization, title and role it captured, the jobs, job steps and desired outcomes coded from it, the persona instance assembled from those parts and its profile."@en ;
    owl:imports <https://www.insperity.com/ontology/core/> , <https://www.insperity.com/ontology/appreciative-inquiry/> , <https://www.insperity.com/ontology/domain-persona-registry/> ;
    dcterms:subject domaintax:EnterpriseArchitecture ;
    vaem:namespace "{SH}"^^xsd:anyURI ;
    vann:preferredNamespacePrefix "c360sh" ;
    dcterms:language "en" ;
    dcterms:creator "Jeffrey Wallk" ;
    dcterms:publisher <https://www.insperity.com/resource/core/Organization/insperity> ;
    dcterms:conformsTo <https://www.insperity.com/standard/semantic-governance/2.5/> ;
    skos:changeNote "0.1.0 ({TODAY}): new asset, change package CHG-004."@en ,
        "0.2.0 ({TODAY}): persona profile shape; a persona instance links to its profile (Persona registry ontology 0.3.0); a Draft persona instance may have no jobs yet, and a job may be derived from a benchmark template."@en ;
    owl:versionInfo "0.2.0" ;
    owl:versionIRI <{SH}0.2.0/> ;
    owl:priorVersion <{SH}0.1.0/> ;
    core:hasLifecycleStatus core:Draft ;
    dcterms:created "{TODAY}"^^xsd:date ;
    dcterms:modified "{NOW}"^^xsd:dateTime .
"""
s += shape("voice-of-the-customer-interview", "ai:voice-of-the-customer-interview", "Voice of the customer interview",
  "A VOC interview document has one identifier, one location in its repository, one media type and at most one checksum (recorded when the ingestion service reads the document), has been screened for personal data, and is the record of exactly one persona interview.",
  [("ai:hasDocumentIdentifier", "sh:minCount 1", "sh:maxCount 1", 'sh:pattern "^VOC-[0-9]{4,}$"'),
   ("ai:hasDocumentLocation", "sh:minCount 1", "sh:maxCount 1", "sh:datatype xsd:anyURI"),
   ("ai:hasMediaType", "sh:minCount 1", "sh:maxCount 1"),
   ("ai:hasDocumentChecksum", "sh:maxCount 1"),
   ("ai:isPersonalDataScreened", "sh:minCount 1", "sh:hasValue true"),
   ("ai:isRecordOf", "sh:minCount 1", "sh:maxCount 1", "sh:class ai:persona-interview")])
s += shape("persona-interview", "ai:persona-interview", "Persona interview",
  "A persona interview is recorded in one VOC interview document, has recorded consent, one interviewee and at most one persona instance, and its notes are placed in an inquiry phase.",
  [("ai:isRecordedIn", "sh:minCount 1", "sh:maxCount 1", "sh:class ai:voice-of-the-customer-interview"),
   ("ai:isConsentRecorded", "sh:minCount 1", "sh:hasValue true"),
   ("ai:hasInterviewDate", "sh:minCount 1", "sh:maxCount 1", "sh:datatype xsd:date"),
   ("ai:hasInterviewee", "sh:minCount 1", "sh:maxCount 1", "sh:class core:person"),
   ("ai:speaksFor", "sh:maxCount 1", "sh:class core:organization"),
   ("ai:interviewsPersonaInstance", "sh:maxCount 1", "sh:class pr:persona-instance"),
   ("ai:hasInterviewNote", "sh:class ai:interview-note")])
s += shape("interview-note", "ai:interview-note", "Interview note",
  "An interview note is placed in exactly one appreciative inquiry phase: discover, dream, design or destiny.",
  [("ai:hasInquiryPhase", "sh:minCount 1", "sh:maxCount 1", "sh:nodeKind sh:IRI"),
   ("ai:hasNoteText", "sh:minCount 1")])
s += shape("person", "core:person", "Person",
  "A person in the person instance graph bears at least one role and holds titles only through core:hasTitle; names and contact details are not held on the person.",
  [("core:hasRole", "sh:minCount 1", "sh:class core:role"),
   ("core:hasTitle", "sh:class core:title"),
   ("core:memberOf", "sh:class core:organization"),
   ("rdfs:label", "sh:maxCount 0", 'sh:message "Person instances carry no name; names are profile attributes marked as personal data."@en'),
   ("skos:prefLabel", "sh:maxCount 0")])
s += shape("organization", "core:organization", "Organization",
  "An organization in the organization instance graph has one name; the roles it bears, such as client, are core:role instances.",
  [("skos:prefLabel", "sh:minCount 1", "sh:maxCount 1"),
   ("core:hasRole", "sh:class core:role")])
s += shape("title", "core:title", "Title",
  "A title in the title instance graph has one name and is classified by one concept of the core title taxonomy.",
  [("skos:prefLabel", "sh:minCount 1", "sh:maxCount 1"),
   ("dcterms:subject", "sh:minCount 1", "sh:maxCount 1", 'sh:pattern "^https://www.insperity.com/taxonomy/core-title/"'),
   ("core:signifiesRole", "sh:nodeKind sh:IRI")])
s += shape("role", "core:role", "Role",
  "A role in the role instance graph is borne by exactly one party and classified by one concept of the core role taxonomy.",
  [("core:roleOf", "sh:minCount 1", "sh:maxCount 1", "sh:class core:party"),
   ("dcterms:subject", "sh:minCount 1", "sh:maxCount 1", 'sh:pattern "^https://www.insperity.com/taxonomy/core-role/"')])
s += shape("job", "core:job", "Job",
  "A job in the job instance graph has one statement and names what it was derived from: the VOC interview it was coded from, or the benchmark job template it was copied from.",
  [("skos:prefLabel", "sh:minCount 1", "sh:maxCount 1"),
   ("prov:wasDerivedFrom", "sh:minCount 1", "sh:nodeKind sh:IRI")])
s += shape("job-step", "core:job-step", "Job step",
  "A job step is a step of exactly one job.",
  [("core:isStepOf", "sh:minCount 1", "sh:maxCount 1", "sh:class core:job"),
   ("skos:prefLabel", "sh:minCount 1", "sh:maxCount 1")])
s += shape("desired-outcome", "core:desired-outcome", "Desired outcome",
  "A desired outcome is mapped to exactly one job step and has a direction, Minimize or Maximize.",
  [("core:outcomeOf", "sh:minCount 1", "sh:maxCount 1", "sh:class core:job-step"),
   ("pr:hasOutcomeDirection", "sh:minCount 1", "sh:maxCount 1", 'sh:in ( "Minimize" "Maximize" )'),
   ("skos:prefLabel", "sh:minCount 1", "sh:maxCount 1")])
s += shape("persona-instance", "pr:persona-instance", "Persona instance",
  "A persona instance is assembled from at most one VOC interview, represents one person and includes at least one customer role; its jobs are core:job instances. A Draft instance may have no jobs yet.",
  [("pr:isAssembledFrom", "sh:maxCount 1", "sh:class ai:voice-of-the-customer-interview"),
   ("pr:representsPerson", "sh:minCount 1", "sh:maxCount 1", "sh:class core:person"),
   ("pr:representsOrganization", "sh:maxCount 1", "sh:class core:organization"),
   ("pr:includesRole", "sh:minCount 1", "sh:class core:role"),
   ("pr:includesTitle", "sh:class core:title"),
   ("core:performsJob", "sh:class core:job"),
   ("pr:hasProfile", "sh:maxCount 1", "sh:class pr:persona-profile"),
   ("pr:hasRegistryStatus", "sh:minCount 1", "sh:maxCount 1", 'sh:in ( "Draft" "Active" "Retired" )')])
s += shape("persona-profile", "pr:persona-profile", "Persona profile",
  "A persona profile describes exactly one persona instance and holds its profile attributes.",
  [("pr:isProfileOf", "sh:minCount 1", "sh:maxCount 1", "sh:class pr:persona-instance"),
   ("pr:hasProfileAttribute", "sh:class pr:profile-attribute")])
s += shape("profile-attribute", "pr:profile-attribute", "Profile attribute",
  "A profile attribute has one key, one value, one facet, one taxonomy concept and says whether it is personal data.",
  [("pr:hasAttributeKey", "sh:minCount 1", "sh:maxCount 1"), ("pr:hasAttributeValue", "sh:minCount 1", "sh:maxCount 1"),
   ("pr:isInFacet", "sh:minCount 1", "sh:maxCount 1", "sh:class pr:profile-facet"),
   ("dcterms:subject", "sh:minCount 1", "sh:maxCount 1", "sh:nodeKind sh:IRI"),
   ("pr:isPersonalData", "sh:minCount 1", "sh:maxCount 1", "sh:datatype xsd:boolean")])
open(f"{OUT}/shapes-domain-customer-360-0.2.0.ttl", "w").write(f"# Customer 360 instance shapes  ·  {SH}  ·  version 0.2.0  ·  Draft\n# Change package CHG-004, written {NOW}\n\n" + s)

# ---------------- synthetic example across the eleven instance graphs ----------------
G = "https://www.insperity.com/graph/customer-360/"; R = "https://www.insperity.com/resource/customer-360/"
V = "VOC-0001"
t = PFX + f"""@prefix roletax: <https://www.insperity.com/taxonomy/core-role/> .
@prefix titletax:<https://www.insperity.com/taxonomy/core-title/> .
@prefix ptax:    <https://www.insperity.com/taxonomy/core-persona/> .
@prefix phase:   <https://www.insperity.com/vocabulary/inquiry-phase/> .
@prefix voc:     <{R}voice-of-the-customer-interview/> .
@prefix pint:    <{R}persona-interview/> .
@prefix person:  <{R}person/> .
@prefix org:     <{R}organization/> .
@prefix title:   <{R}title/> .
@prefix role:    <{R}role/> .
@prefix job:     <{R}job/> .
@prefix step:    <{R}job-step/> .
@prefix outc:    <{R}desired-outcome/> .
@prefix pi:      <{R}persona/> .
@prefix prof:    <{R}profile/> .

# SYNTHETIC EXAMPLE, change package CHG-004, {TODAY}. Not a real interview, person or company.
# One VOC interview ({V}) mapped to the eleven Customer 360 class graphs (one record graph each) of the instances-customer-360 repository.
# Every instance IRI is built from the VOC interview's stable identifier, except shared titles and parties.

GRAPH <{G}voice-of-the-customer-interview/{V}> {{
  voc:{V} a ai:voice-of-the-customer-interview ;
    ai:hasDocumentIdentifier "{V}" ;
    ai:hasDocumentLocation "https://documents.insperity.example/voc/{V}.txt"^^xsd:anyURI ;
    ai:hasMediaType "text/plain" ;
    ai:hasDocumentChecksum "sha256:5f2b0c1e9a7d4b3c8e6f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d" ;
    ai:isPersonalDataScreened true ;
    ai:isRecordOf pint:{V} .
}}

GRAPH <{G}persona-interview/{V}> {{
  pint:{V} a ai:persona-interview ;
    ai:hasInterviewIdentifier "{V}" ;
    ai:isRecordedIn voc:{V} ;
    ai:hasInterviewDate "2026-12-10"^^xsd:date ;
    ai:hasInterviewer "Researcher A" ;
    ai:isConsentRecorded true ;
    ai:hasAffirmativeTopic "Payroll runs that close without surprises" ;
    ai:hasInterviewee person:p-7f3a91 ;
    ai:speaksFor org:o-2c18d4 ;
    ai:interviewsPersonaInstance pi:{V} ;
    ai:hasInterviewNote pint:{V}-n1 , pint:{V}-n2 .
  pint:{V}-n1 a ai:interview-note ; ai:hasInquiryPhase phase:discover ;
    ai:hasNoteText "Best payroll close: every change was in before the cutoff and nothing came back from the bank." .
  pint:{V}-n2 a ai:interview-note ; ai:hasInquiryPhase phase:dream ;
    ai:hasNoteText "Ideal: I see exceptions the day they happen, not on payday." .
  pint:{V}-x1 a ai:interview-excerpt ; ai:hasInquiryPhase phase:discover ;
    ai:hasExcerptText "nothing came back from the bank" ;
    ai:isEvidenceFor outc:{V}-j1-s1-o1 .
}}

GRAPH <{G}person/p-7f3a91> {{
  person:p-7f3a91 a core:person ;
    core:hasRole role:p-7f3a91-external-customer ;
    core:hasTitle title:payroll-manager ;
    core:memberOf org:o-2c18d4 .
}}

GRAPH <{G}organization/o-2c18d4> {{
  org:o-2c18d4 a core:organization ;
    skos:prefLabel "Example Manufacturing Co."@en ;
    core:hasRole role:o-2c18d4-client ;
    core:hasMember person:p-7f3a91 .
  role:o-2c18d4-client a core:role ;
    core:roleOf org:o-2c18d4 ;
    dcterms:subject roletax:client .
}}

GRAPH <{G}title/payroll-manager> {{
  title:payroll-manager a core:title ;
    skos:prefLabel "Payroll manager"@en ;
    dcterms:subject titletax:management-title ;
    core:signifiesRole role:p-7f3a91-external-customer .
}}

GRAPH <{G}role/p-7f3a91-roles> {{
  role:p-7f3a91-external-customer a core:role ;
    core:roleOf person:p-7f3a91 ;
    dcterms:subject roletax:external-customer .
}}

GRAPH <{G}job/{V}> {{
  job:{V}-j1 a core:job , jtbd:core-functional-job ;
    skos:prefLabel "Close payroll for a pay period"@en ;
    core:hasStep step:{V}-j1-s1 ;
    prov:wasDerivedFrom voc:{V} .
  job:{V}-j2 a core:job , jtbd:emotional-job ;
    skos:prefLabel "Feel confident that employees are paid correctly"@en ;
    prov:wasDerivedFrom voc:{V} .
}}

GRAPH <{G}job-step/{V}> {{
  step:{V}-j1-s1 a core:job-step ;
    skos:prefLabel "Confirm all pay changes are in before the cutoff"@en ;
    core:isStepOf job:{V}-j1 ;
    core:hasOutcome outc:{V}-j1-s1-o1 .
}}

GRAPH <{G}desired-outcome/{V}> {{
  outc:{V}-j1-s1-o1 a core:desired-outcome ;
    skos:prefLabel "Minimize the number of pay changes that arrive after the cutoff"@en ;
    pr:hasOutcomeDirection "Minimize" ;
    core:outcomeOf step:{V}-j1-s1 .
}}

GRAPH <{G}persona/{V}> {{
  pi:{V} a pr:persona-instance ;
    skos:prefLabel "Persona instance {V}"@en ;
    pr:hasRegistryStatus "Draft" ;
    pr:isAssembledFrom voc:{V} ;
    pr:wasAssembledBy pi:{V}-assembly-1 ;
    pr:representsPerson person:p-7f3a91 ;
    pr:representsOrganization org:o-2c18d4 ;
    pr:includesTitle title:payroll-manager ;
    pr:includesRole role:p-7f3a91-external-customer ;
    core:performsJob job:{V}-j1 , job:{V}-j2 ;
    pr:hasProfile prof:{V} .
  pi:{V}-assembly-1 a pr:persona-assembly ;
    pr:hasAssemblyTime "2026-12-29T15:00:00Z"^^xsd:dateTime ;
    pr:usedPart voc:{V} , pint:{V} , person:p-7f3a91 , org:o-2c18d4 , title:payroll-manager , role:p-7f3a91-external-customer ,
      job:{V}-j1 , job:{V}-j2 , step:{V}-j1-s1 , outc:{V}-j1-s1-o1 .
}}

GRAPH <{G}profile/{V}> {{
  prof:{V} a pr:persona-profile ;
    pr:isProfileOf pi:{V} ;
    pr:hasProfileAttribute prof:{V}-a1 , prof:{V}-a2 .
  prof:{V}-a1 a pr:profile-attribute ; pr:hasAttributeKey "persona-industry" ; pr:hasAttributeValue "Manufacturing" ;
    pr:isInFacet pr:demographics-facet ; dcterms:subject ptax:persona-industry ; pr:isPersonalData false .
  prof:{V}-a2 a pr:profile-attribute ; pr:hasAttributeKey "preferred-communication" ; pr:hasAttributeValue "Email summary each Monday" ;
    pr:isInFacet pr:preferences-facet ; dcterms:subject ptax:preferred-communication ; pr:isPersonalData false .
}}
"""
open(f"{OUT}/instances-customer-360-example-0.1.0.trig", "w").write(t)
print("ok")
