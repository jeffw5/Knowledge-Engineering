"""CHG-004 module ontologies: Appreciative Inquiry 0.4.0 (VOC interview document and links) and
Persona Registry 0.3.0 (assembly of a persona instance from the Customer 360 instance graphs)."""
import sys, re
B, OUT = sys.argv[1], sys.argv[2]
NOW = "2026-12-29T15:00:00Z"; TODAY = "2026-12-29"
AI = "https://www.insperity.com/ontology/appreciative-inquiry/"
PRN = "https://www.insperity.com/ontology/domain-persona-registry/"

def cls(pfx, ns, name, label, d, subs, extra=""):
    return f"""
{pfx}:{name} a owl:Class ;
    rdfs:label "{label}"@en ;
    skos:prefLabel "{label}"@en ;
    skos:definition "{d}"@en ;
    rdfs:subClassOf {" , ".join(subs)} ;{extra}
    rdfs:isDefinedBy <{ns}> .
"""
def prop(pfx, ns, name, kind, label, d, dom, rng, extra=""):
    t = "owl:ObjectProperty" if kind == "o" else "owl:DatatypeProperty"
    return f"""
{pfx}:{name} a {t} ;
    rdfs:label "{label}"@en ;
    skos:prefLabel "{label}"@en ;
    skos:definition "{d}"@en ;
    rdfs:domain {dom} ;
    rdfs:range {rng} ;{extra}
    rdfs:isDefinedBy <{ns}> .
"""
# ---------------- Appreciative inquiry 0.4.0 ----------------
s = open(f"{B}/08-appreciative-inquiry-ontology.ttl").read()
s = s.replace("#  Status: Draft 0.3.0, generated 2026-10-22", "#  Status: Draft 0.4.0, written 2026-12-29 for change package CHG-004 (voice of the customer, persona and party)")
s = s.replace("#  Persona interviews run through the 4-D cycle", "#  A voice-of-the-customer (VOC) interview is a document; its record, the persona interview, links it to the\n#  persona instance, the person and the organization it captured. Persona interviews run through the 4-D cycle")
s = s.replace('    owl:imports <https://www.insperity.com/ontology/jobs-to-be-done/> ;',
              '    owl:imports <https://www.insperity.com/ontology/jobs-to-be-done/> , <https://www.insperity.com/ontology/core/> ;')
s = s.replace('<https://www.insperity.com/standard/semantic-governance/1.9/> ;', '<https://www.insperity.com/standard/semantic-governance/2.5/> ;')
s = s.replace('    skos:changeNote "0.3.0', f'    skos:changeNote "0.4.0 ({TODAY}): change package CHG-004. Adds the VOC interview, the document that records a voice-of-the-customer interview and is loaded into the VOC interview instance graph, and the links from its record, the persona interview, to that document, to the persona instance assembled from it, and to the person and organization interviewed; widens the evidence links to the core jobs model. Every VOC interview is mapped to the appreciative inquiry template: its notes and excerpts are placed in the discover, dream, design and destiny phases."@en ,\n        "0.3.0')
s = s.replace('owl:versionInfo "0.3.0" ;\n    owl:versionIRI <https://www.insperity.com/ontology/appreciative-inquiry/0.3.0/> ;',
              'owl:versionInfo "0.4.0" ;\n    owl:versionIRI <https://www.insperity.com/ontology/appreciative-inquiry/0.4.0/> ;')
s = s.replace('    dcterms:modified "2026-10-22T22:00:23Z"^^xsd:dateTime .', f'    dcterms:modified "{NOW}"^^xsd:dateTime .', 1)
s = s.replace('rdfs:range [ a owl:Class ; owl:unionOf ( jtbd:client-persona jtbd:job-to-be-done jtbd:job-map-step jtbd:job-map-stage jtbd:desired-outcome ) ] ;',
              'rdfs:range [ a owl:Class ; owl:unionOf ( jtbd:client-persona jtbd:job-to-be-done jtbd:job-map-step jtbd:job-map-stage jtbd:desired-outcome core:persona core:job core:job-step core:desired-outcome ) ] ;')
s = s.replace('    skos:definition "An object property that relates a persona interview to the client persona the participant represents."@en ;',
              '    skos:definition "An object property that relates a persona interview to the client persona the participant represents."@en ;\n    skos:scopeNote "Points at a persona type, such as a PEO Outcome Benchmark client persona. From 0.4.0 the persona instance captured in the interview is given by ai:interviewsPersonaInstance; this property stays for the type the instance belongs to."@en ;')
A = lambda *a, **k: prop("ai", AI, *a, **k)
add = "\n# ---------------- 0.4.0 (CHG-004): the VOC interview document and its links ----------------\n"
add += cls("ai", AI, "voice-of-the-customer-interview", "Voice of the customer interview",
  "An information asset that records one voice-of-the-customer interview, such as a transcript, a recording or a notes document, kept in the document repository and described in the VOC interview instance graph.",
  ["core:information-asset", "prov:Entity"],
  '\n    skos:altLabel "VOC interview"@en , "VOC interview document"@en ;\n    skos:scopeNote "The document stays in its repository; the instance graph holds its description, location and checksum, like any other document or content. Its IRI is the key that the persona interview, persona, party and jobs instance graphs link to."@en ;')
add += "\n[] a owl:AllDisjointClasses ;\n    owl:members ( ai:voice-of-the-customer-interview ai:interview-note ai:interview-excerpt ) .\n"
add += A("isRecordedIn", "o", "is recorded in", "An object property that relates a persona interview to the VOC interview document that records it.", "ai:persona-interview", "ai:voice-of-the-customer-interview", "\n    owl:inverseOf ai:isRecordOf ;\n    rdfs:subPropertyOf prov:wasInformedBy ;" if False else "\n    owl:inverseOf ai:isRecordOf ;")
add += A("isRecordOf", "o", "is record of", "An object property that relates a VOC interview document to the persona interview it records.", "ai:voice-of-the-customer-interview", "ai:persona-interview")
add += A("interviewsPersonaInstance", "o", "interviews persona instance", "An object property that relates a persona interview to the persona instance assembled from it in the Persona Registry.", "ai:persona-interview", "core:persona")
add += A("hasInterviewee", "o", "has interviewee", "An object property that relates a persona interview to the person who was interviewed.", "ai:persona-interview", "core:person",
  '\n    skos:scopeNote "The person instance IRI is opaque; the person\'s name and contact details are personal data and are held only where Semantic Governance 3.13 allows."@en ;')
add += A("speaksFor", "o", "speaks for", "An object property that relates a persona interview to the organization the interviewee spoke for, such as their employer or client company.", "ai:persona-interview", "core:organization")
add += A("hasDocumentLocation", "d", "has document location", "A data property that gives the address of a VOC interview document in its repository.", "ai:voice-of-the-customer-interview", "xsd:anyURI")
add += A("hasMediaType", "d", "has media type", "A data property that gives the media type of a VOC interview document, such as text/plain or audio/mpeg.", "ai:voice-of-the-customer-interview", "xsd:string")
add += A("hasDocumentChecksum", "d", "has document checksum", "A data property that gives the SHA-256 checksum of a VOC interview document as loaded, so a changed document is detected.", "ai:voice-of-the-customer-interview", "xsd:string")
add += A("hasDocumentIdentifier", "d", "has document identifier", "A data property that gives the stable identifier of a VOC interview document, such as VOC-0001, from which every instance IRI derived from it is built.", "ai:voice-of-the-customer-interview", "xsd:string")
add += A("isPersonalDataScreened", "d", "is personal data screened", "A data property that states whether a VOC interview document was screened for personal data before its content was mapped to the instance graphs.", "ai:voice-of-the-customer-interview", "xsd:boolean")
open(f"{OUT}/ontology-appreciative-inquiry-0.4.0.ttl", "w").write(s + add)

# ---------------- Persona Registry 0.2.0 ----------------
P = lambda *a, **k: prop("pr", PRN, *a, **k)
C = lambda *a, **k: cls("pr", PRN, *a, **k)
pr = f"""# ==========================================================================
#  Persona registry ontology  ·  {PRN}  ·  version 0.3.0  ·  Draft
#  Change package CHG-004 (voice of the customer, persona and party), written {NOW}
#  Target named graph: <{PRN}> (graph IRI = asset URI, Graph Naming Standard)
#  The Persona Registry is an assembly: a persona instance is put together from parts that live in the
#  Customer 360 instance graphs (VOC interview, persona interview, person, organization, title, role, job,
#  job step, desired outcome). The parts keep their own IRIs; the persona instance links to them and does
#  not copy them. The persona model is the SKL Core's; these terms only describe the assembly.
#  Supersedes the proposed Persona Registry ontology 0.1.0 (https://www.insperity.com/ontology/persona-registry/).
# ==========================================================================
@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix skos:    <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix vaem:    <http://www.linkedmodel.org/schema/vaem#> .
@prefix vann:    <http://purl.org/vocab/vann/> .
@prefix core:    <https://www.insperity.com/ontology/core/> .
@prefix jtbd:    <https://www.insperity.com/ontology/jobs-to-be-done/> .
@prefix ai:      <https://www.insperity.com/ontology/appreciative-inquiry/> .
@prefix domaintax:<https://www.insperity.com/taxonomy/core-domain/> .
@prefix pr:      <{PRN}> .

<{PRN}> a owl:Ontology ;
    rdfs:label "Persona registry ontology"@en ;
    skos:prefLabel "Persona registry ontology"@en ;
    dcterms:title "Persona registry ontology"@en ;
    skos:altLabel "Ontology | Domain | Persona registry"@en ;
    dcterms:description "Describes how a persona instance in the Persona Registry is assembled from the parts held in the Customer 360 instance graphs: the voice-of-the-customer interview it came from, the person, organization, title and role it represents, its profile attributes, and its jobs, job steps and desired outcomes. Persona categories can be added later from the commonalities found across instances."@en ;
    owl:imports <https://www.insperity.com/ontology/core/> , <{AI}> ;
    dcterms:subject domaintax:EnterpriseArchitecture ;
    vaem:namespace "{PRN}"^^xsd:anyURI ;
    vann:preferredNamespacePrefix "pr" ;
    dcterms:language "en" ;
    dcterms:creator "Jeffrey Wallk" ;
    dcterms:publisher <https://www.insperity.com/resource/core/Organization/insperity> ;
    dcterms:conformsTo <http://purl.obolibrary.org/obo/bfo/2020/bfo.owl> , <https://www.insperity.com/standard/semantic-governance/2.5/> ;
    dcterms:replaces <https://www.insperity.com/ontology/persona-registry> ;
    skos:changeNote "0.2.0 ({TODAY}): change package CHG-004. Renamed to the Graph Naming Standard (ontology-domain-persona-registry); identifiers brought to the Part III case rules; the persona instance redefined as an assembly of parts from the Customer 360 instance graphs; persona categories reserved for later."@en ,
        "0.3.0 ({TODAY}): the persona profile becomes its own record (pr:persona-profile, held in the profile instance graph), linked from the persona instance by pr:hasProfile; profile attributes now belong to the profile. Semantic Governance 2.5 IG-02, Semantic Architecture 7.3 D61."@en ;
    owl:versionInfo "0.3.0" ;
    owl:versionIRI <{PRN}0.3.0/> ;
    owl:priorVersion <{PRN}0.2.0/> ;
    core:hasLifecycleStatus core:Draft ;
    dcterms:created "{TODAY}"^^xsd:date ;
    dcterms:modified "{NOW}"^^xsd:dateTime .
"""
pr += C("persona-instance", "Persona instance",
  "A persona that describes one real internal or external customer as captured in one voice-of-the-customer interview, assembled from the parts of that interview held in the Customer 360 instance graphs.",
  ["core:persona"], '\n    skos:scopeNote "One VOC interview yields one persona instance. The instance links to its parts (person, organization, title, role, jobs, steps and outcomes) by IRI and copies none of them. Persona types, such as the PEO Outcome Benchmark client personas, are linked by pr:hasPersonaType; persona categories found later from commonalities are linked by pr:hasPersonaCategory."@en ;')
pr += C("persona-profile", "Persona profile",
  "An entity that is the profile of one persona instance: the set of its profile attributes in the seven profile facets, held as its own record in the profile instance graph.",
  ["prov:Entity"], '\n    skos:scopeNote "A profile is kept apart from the persona instance so the instance stays an assembly of links, and so profile data, which may be personal, can be screened, retained and withdrawn on its own."@en ;')
pr += C("profile-attribute", "Profile attribute",
  "An entity that holds one value of a persona profile, classified by a concept of the core persona or party taxonomy and placed in one profile facet.",
  ["prov:Entity"])
pr += C("profile-facet", "Profile facet",
  "An entity that is one of the seven groupings of a persona instance's profile: identification, demographics, party, preferences, type, history and event.",
  ["prov:Entity"])
pr += C("persona-assembly", "Persona assembly",
  "An activity in which the Persona Registry assembly service puts a persona instance together from the parts of one VOC interview held in the Customer 360 instance graphs.",
  ["prov:Activity"])
pr += "\n[] a owl:AllDisjointClasses ;\n    owl:members ( pr:persona-profile pr:profile-attribute pr:profile-facet ) .\n"
facets = [("identification", "Identification", "who the customer is: name, user identifier, contact details, location and language", 1),
          ("demographics", "Demographics", "the customer's industry, company size, segment and similar descriptors", 2),
          ("party", "Party", "the person and organization the persona represents and whether it is an internal or an external customer", 3),
          ("preferences", "Preferences", "how the customer prefers to communicate, the content and topics they want, and their accessibility, notification and privacy settings", 4),
          ("type", "Type", "the persona type and any persona category the instance belongs to", 5),
          ("history", "History", "the customer's prior history, selections, feedback, ratings and journey", 6),
          ("event", "Event", "the voice-of-the-customer interview and the other events that matter to the instance", 7)]
for f, lab, what, n in facets:
    pr += f"""
pr:{f}-facet a owl:NamedIndividual , pr:profile-facet ;
    rdfs:label "{lab}"@en ;
    skos:prefLabel "{lab}"@en ;
    skos:definition "The profile facet that holds {what}."@en ;
    pr:hasFacetOrder {n} ;
    rdfs:isDefinedBy <{PRN}> .
"""
pr += "\n# ---- links from a persona instance to its parts ----\n"
pr += P("isAssembledFrom", "o", "is assembled from", "An object property that relates a persona instance to the VOC interview document whose parts it was assembled from.", "pr:persona-instance", "ai:voice-of-the-customer-interview", "\n    rdfs:subPropertyOf prov:wasDerivedFrom ;")
pr += P("wasAssembledBy", "o", "was assembled by", "An object property that relates a persona instance to the persona assembly run that produced it.", "pr:persona-instance", "pr:persona-assembly", "\n    rdfs:subPropertyOf prov:wasGeneratedBy ;")
pr += P("usedPart", "o", "used part", "An object property that relates a persona assembly run to a part it read from a Customer 360 instance graph.", "pr:persona-assembly", "prov:Entity", "\n    rdfs:subPropertyOf prov:used ;")
pr += P("representsPerson", "o", "represents person", "An object property that relates a persona instance to the person, held in the person instance graph, whose interview it was assembled from.", "pr:persona-instance", "core:person")
pr += P("representsOrganization", "o", "represents organization", "An object property that relates a persona instance to the organization, held in the organization instance graph, that the interviewee spoke for.", "pr:persona-instance", "core:organization")
pr += P("includesTitle", "o", "includes title", "An object property that relates a persona instance to the title the represented person held at the time of the interview.", "pr:persona-instance", "core:title",
  '\n    skos:scopeNote "The person\'s current titles are given by core:hasTitle in the person instance graph; this link keeps the title as it was when the interview took place."@en ;')
pr += P("includesRole", "o", "includes role", "An object property that relates a persona instance to a role the represented person or organization bore at the time of the interview, such as an internal or external customer role.", "pr:persona-instance", "core:role")
pr += P("hasProfile", "o", "has profile", "An object property that relates a persona instance to its persona profile, held in the profile instance graph.", "pr:persona-instance", "pr:persona-profile", "\n    owl:inverseOf pr:isProfileOf ;")
pr += P("isProfileOf", "o", "is profile of", "An object property that relates a persona profile to the persona instance it describes.", "pr:persona-profile", "pr:persona-instance", "\n    owl:inverseOf pr:hasProfile ;")
pr += P("hasProfileAttribute", "o", "has profile attribute", "An object property that relates a persona profile to one of its profile attributes.", "pr:persona-profile", "pr:profile-attribute")
pr += P("isInFacet", "o", "is in facet", "An object property that relates a profile attribute to the profile facet it belongs to.", "pr:profile-attribute", "pr:profile-facet")
pr += P("hasPersonaType", "o", "has persona type", "An object property that relates a persona instance to the persona type it belongs to, such as a PEO Outcome Benchmark client persona.", "pr:persona-instance", "jtbd:client-persona")
pr += P("hasPersonaCategory", "o", "has persona category", "An object property that relates a persona instance to a persona category defined later from the commonalities found across persona instances.", "pr:persona-instance", "skos:Concept",
  '\n    skos:editorialNote "Reserved: no persona category taxonomy exists yet. Categories are to be defined once enough persona instances show commonalities."@en ;')
pr += "\n# ---- data properties ----\n"
pr += P("hasAttributeKey", "d", "has attribute key", "A data property that gives the key of a profile attribute, such as persona-industry, matching the local name of its taxonomy concept.", "pr:profile-attribute", "xsd:string")
pr += P("hasAttributeValue", "d", "has attribute value", "A data property that gives the value of a profile attribute as captured.", "pr:profile-attribute", "xsd:string")
pr += P("isPersonalData", "d", "is personal data", "A data property that states whether a profile attribute holds personal data, such as a name or an email address, and so falls under the personal data rules of Semantic Governance 3.13.", "pr:profile-attribute", "xsd:boolean")
pr += P("hasFacetOrder", "d", "has facet order", "A data property that gives the display position of a profile facet.", "pr:profile-facet", "xsd:integer")
pr += P("hasRegistryStatus", "d", "has registry status", "A data property that gives the status of a persona instance in the registry: Draft, Active or Retired.", "pr:persona-instance", "xsd:string")
pr += P("hasAssemblyTime", "d", "has assembly time", "A data property that gives the time a persona assembly run finished.", "pr:persona-assembly", "xsd:dateTime")
pr += P("hasOutcomeDirection", "d", "has outcome direction", "A data property that gives the direction of a desired outcome: Minimize or Maximize.", "core:desired-outcome", "xsd:string")
open(f"{OUT}/ontology-domain-persona-registry-0.3.0.ttl", "w").write(pr)
print("ok")
