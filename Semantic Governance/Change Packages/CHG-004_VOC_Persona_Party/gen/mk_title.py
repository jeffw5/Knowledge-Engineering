"""Title vocabulary and taxonomy 0.1.0, written in the Baseline Core layout (KE ingest header fields, Part III §3.11)."""
NOW = "2026-12-29T15:00:00Z"; TODAY = "2026-12-29"
HEAD = """@prefix core: <https://www.insperity.com/ontology/core/> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix domaintax: <https://www.insperity.com/taxonomy/core-domain/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix titlevoc: <https://www.insperity.com/vocabulary/core-title/> .
@prefix titletax: <https://www.insperity.com/taxonomy/core-title/> .
@prefix rolevoc: <https://www.insperity.com/vocabulary/core-role/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix vaem: <http://www.linkedmodel.org/schema/vaem#> .
@prefix vann: <http://purl.org/vocab/vann/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""
NOTE = "Added 2026-12-29 by change package CHG-004 (voice of the customer, persona and party); definition drafted for review before the term moves to Candidate."
def meta(indent="  "):
    return (f'{indent}owl:versionInfo "0.1.0" ;\n{indent}core:hasLifecycleStatus core:Draft ;\n{indent}dct:creator "Jeffrey Wallk" ;\n'
            f'{indent}dct:created "{TODAY}"^^xsd:date ;\n{indent}dct:modified "{NOW}"^^xsd:dateTime .')
def header(iri, kind, title, alt, desc, prefix, tops):
    SRC = "\n  dct:source <https://www.insperity.com/vocabulary/core-title/> , <https://www.insperity.com/vocabulary/core-role/> ;" if kind=="taxonomy" else ""
    return f"""<{iri}>
  a skos:ConceptScheme ;
  rdfs:label "{title}"@en ;
  skos:prefLabel "{title}"@en ;
  dct:title "{title}"@en ;
  skos:altLabel "{alt}"@en ;
  dct:description "{desc}"@en ;
  skos:hasTopConcept {", ".join(tops)} ;
  dct:subject domaintax:EnterpriseArchitecture ;
  vaem:namespace "{iri}"^^xsd:anyURI ;
  vann:preferredNamespacePrefix "{prefix}" ;
  dct:language "en" ;{SRC}
  dct:publisher <https://www.insperity.com/resource/core/Organization/insperity> ;
  dct:conformsTo <https://www.insperity.com/standard/semantic-governance/2.5/> ;
  skos:changeNote "0.1.0 ({TODAY}): new asset, change package CHG-004. Holds the terms and concepts of the core title class (core:title), mapped to person and organization the way role is."@en ;
  owl:versionInfo "0.1.0" ;
  owl:versionIRI <{iri}0.1.0/> ;
  core:hasLifecycleStatus core:Draft ;
  dct:creator "Jeffrey Wallk" ;
  dct:contributor "Jeffrey Wallk" ;
  dct:created "{TODAY}"^^xsd:date ;
  dct:modified "{NOW}"^^xsd:dateTime .
"""
VOC = "https://www.insperity.com/vocabulary/core-title/"; TAX = "https://www.insperity.com/taxonomy/core-title/"
terms = [  # id, label, definition
 ("title", "title", "A name for a position that a party holds in or for an organization."),
 ("executive", "executive", "A position whose holder is accountable for the direction of an organization or a major unit of it."),
 ("management", "management", "A position whose holder directs the work of a team or function and is accountable for its results."),
 ("professional", "professional", "A position whose holder applies specialized knowledge or a credential to the work of an organization."),
 ("administrative", "administrative", "A position whose holder carries out the recurring transactions, records and support work of an organization."),
 ("owner", "owner", "A position whose holder owns all or part of an organization and decides on its direction and its providers."),
]
voc = HEAD + "\n" + header(VOC, "vocabulary", "Core title vocabulary", "Vocabulary | Core | Title",
  "A controlled vocabulary of the terms that name kinds of title: the designations of the positions parties hold in or for an organization. It supplies the terms that the core title class and the concepts of the core title taxonomy are anchored to.",
  "titlevoc", [f"titlevoc:{t[0]}" for t in terms])
for t, lab, d in terms:
    voc += f"""
titlevoc:{t}
  a skos:Concept ;
  rdfs:label "{lab}"@en ;
  skos:prefLabel "{lab}"@en ;
  skos:definition "{d}"@en ;
  skos:inScheme <{VOC}> ;
  skos:topConceptOf <{VOC}> ;
  skos:editorialNote "{NOTE}"@en ;
{meta()}
"""
concepts = [  # id, label, alt, def, broader, primary term
 ("title", "Title", ["Job title", "Position title"], "A designation of the position that a party, a person or an organization, holds in or for an organization, and that signifies the roles its holder is expected to bear.", None, "title"),
 ("executive-title", "Executive title", ["Chief officer title"], "A title that designates a position accountable for the direction of an organization or a major unit of it, such as chief executive officer or chief financial officer.", "title", "executive"),
 ("management-title", "Management title", ["Manager title", "Director title"], "A title that designates a position that directs the work of a team or function, such as payroll manager or human resources director.", "title", "management"),
 ("professional-title", "Professional title", ["Specialist title"], "A title that designates a position that applies specialized knowledge or a credential, such as benefits specialist or certified public accountant.", "title", "professional"),
 ("administrative-title", "Administrative title", ["Coordinator title"], "A title that designates a position that carries out recurring transactions, records and support work, such as payroll administrator or office coordinator.", "title", "administrative"),
 ("owner-title", "Owner title", ["Founder title", "Proprietor title"], "A title that designates a position held by an owner of an organization, such as founder, owner or managing partner.", "title", "owner"),
]
tax = HEAD + "\n" + header(TAX, "taxonomy", "Core title taxonomy", "Taxonomy | Core | Title",
  "A taxonomy of the kinds of title that parties hold in or for an organization, from executive to administrative. Each concept is formalized by the core title class; title instances, such as payroll manager, are kept in an instance graph and classified by these concepts.",
  "titletax", ["titletax:title"])
for cid, lab, alts, d, br, pt in concepts:
    tax += f"""
titletax:{cid}
  a skos:Concept ;
  rdfs:label "{lab}"@en ;
  skos:prefLabel "{lab}"@en ;
  skos:altLabel {", ".join(f'"{a}"@en' for a in alts)} ;
  skos:definition "{d}"@en ;
  skos:inScheme <{TAX}> ;
"""
    tax += (f"  skos:topConceptOf <{TAX}> ;\n" if not br else f"  skos:broader titletax:{br} ;\n")
    kids = [c[0] for c in concepts if c[4] == cid]
    if kids: tax += "  skos:narrower " + ", ".join(f"titletax:{k}" for k in kids) + " ;\n"
    tax += f"""  core:hasPrimaryTerm titlevoc:{pt} ;
  dct:subject titlevoc:{pt} ;
  core:formalizedBy core:title ;
  skos:editorialNote "{NOTE} The kinds are a seed set for review by business subject matter experts."@en ;
{meta()}
"""
import sys
out = sys.argv[1]
open(out + "/vocabulary-core-title-0.1.0.ttl", "w").write(f"# Core title vocabulary\n# {VOC}  ·  version 0.1.0  ·  Draft\n# Written for change package CHG-004 on {NOW}\n# Standards: Semantic Governance: Services, Architecture & Integration v2.5 (Draft), Part III\n\n" + voc)
open(out + "/taxonomy-core-title-0.1.0.ttl", "w").write(f"# Core title taxonomy\n# {TAX}  ·  version 0.1.0  ·  Draft\n# Written for change package CHG-004 on {NOW}\n# Standards: Semantic Governance: Services, Architecture & Integration v2.5 (Draft), Part III\n\n" + tax)
print("ok")
