# KE Workbench — build the governed-artifact instance graph from the SSOT store.
#
# Design rule: a policy, standard, guideline, rule, constraint, logic, calculation or
# measure is identified by its RELATIONS to governed SKL concepts (ccl:hasArtifactKind,
# ccl:hasDeonticModality, ccl:hasRuleForm, ccl:aboutSubject), never by an attribute
# value or an rdf:type.
#
# This update is generic: it reads only the mapping asset
#   https://www.insperity.com/mapping/ssot-classification/
# (which store graph supplies artifacts, and which concept each stored value stands for)
# and rebuilds
#   https://www.insperity.com/resource/governance-artifact/
# Run it after the SSOT changes. The workbench runs it after the SSOT Editor saves
# (assets/ke-classify.js), and ingest/classify_governance.py runs the same file.
# The SSOT store graphs and the peo-es / ke-scheme graphs are only read, never changed.

PREFIX ccl: <https://www.insperity.com/ontology/core-classification/>
PREFIX v: <https://www.insperity.com/ssot/vocab#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

CLEAR SILENT GRAPH <https://www.insperity.com/resource/governance-artifact/> ;

# 1. One artifact per store record that has an identifier, with its label, notation and record.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i skos:notation ?id ; rdfs:label ?label ; ccl:recordedIn ?r } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf ; ccl:labelField ?lf .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
  FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
  GRAPH ?g { ?r a v:Record ; ?idf ?rawId . OPTIONAL { ?r ?lf ?label } }
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
} ;

# 2. Classifications that hold for every record of a source.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ?prop ?concept } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf ; ccl:defaultClassification ?d .
    ?d ccl:targetProperty ?prop ; ccl:targetConcept ?concept .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
  FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
  GRAPH ?g { ?r a v:Record ; ?idf ?rawId }
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
} ;

# 3. Classifications from stored values (value mappings; optionally scoped to one source
#    graph and to a second field, e.g. Sub_Category within its Domain).
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ?prop ?concept } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ValueMapping ; ccl:sourceField ?f ; ccl:sourceValue ?val ; ccl:targetProperty ?prop ; ccl:targetConcept ?concept .
    OPTIONAL { ?m ccl:sourceGraph ?mg } OPTIONAL { ?m ccl:andField ?f2 ; ccl:andValue ?v2 }
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
  FILTER (!BOUND(?mg) || ?mg = ?g)
  FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
  GRAPH ?g { ?r ?f ?val ; ?idf ?rawId }
  FILTER (!BOUND(?f2) || EXISTS { GRAPH ?g { ?r ?f2 ?v2 } })
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
} ;

# 4. Existing typed individuals (peo-es, ke-scheme) keep their own IRIs and get relations.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?s ?prop ?concept } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:TypeMapping ; ccl:sourceGraph ?g ; ccl:sourceType ?t ; ccl:targetProperty ?prop ; ccl:targetConcept ?concept }
  GRAPH ?g { ?s a ?t }
  FILTER (isIRI(?s))
} ;

# 5. Related artifacts, from a field that lists identifiers (e.g. "EXT-015; MET-013").
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ?prop ?j . ?j ?prop ?i } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:RelationMapping ; ccl:sourceField ?f ; ccl:listSeparator ?sep ; ccl:targetProperty ?prop }
  GRAPH ?g { ?r ?f ?list }
  FILTER (STRLEN(?list) > 0)
  GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ccl:recordedIn ?r . ?j skos:notation ?jid }
  FILTER (CONTAINS(CONCAT(?sep, REPLACE(?list, CONCAT("\\s*", ?sep, "\\s*"), ?sep), ?sep), CONCAT(?sep, ?jid, ?sep)))
  FILTER (?i != ?j)
} ;

# 6. Measures: every calculation that the measure rule selects publishes a measure built from it.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> {
    ?ms skos:notation ?mid ; rdfs:label ?label ; ccl:hasArtifactKind ?kind ; ccl:calculatedBy ?calc . ?calc ccl:calculates ?ms } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?mr a ccl:MeasureRule ; ccl:sourceGraph ?g ; ccl:idField ?idf ; ccl:labelField ?lf ;
        ccl:sourceField ?f ; ccl:sourceValue ?val ; ccl:andField ?f2 ; ccl:andValue ?v2 ;
        ccl:measureIdPattern ?pat ; ccl:measureIdReplacement ?rep ; ccl:measureKind ?kind }
  GRAPH ?g { ?r ?f ?val ; ?f2 ?v2 ; ?idf ?rawId ; ?lf ?label }
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(STR(?rawId)))) AS ?calc)
  BIND (REPLACE(STR(?rawId), ?pat, ?rep) AS ?mid)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?mid))) AS ?ms)
} ;

# 7. A measure is about what its calculation is about, and is defined by the related rules
#    that are themselves about measurement (found by relation to the rule domain concept).
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?ms ccl:aboutSubject ?subj } }
WHERE { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?ms ccl:calculatedBy ?calc . ?calc ccl:aboutSubject ?subj } } ;

INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?ms ccl:definedBy ?rule } }
WHERE { GRAPH <https://www.insperity.com/resource/governance-artifact/> {
    ?ms ccl:calculatedBy ?calc . ?calc ccl:relatedArtifact ?rule .
    ?rule ccl:hasArtifactKind <https://www.insperity.com/taxonomy/core-rules/business-rule> ;
          ccl:aboutSubject <https://www.insperity.com/taxonomy/rule-domain/analytics-and-measurement> } } ;

# 8. Describe the graph.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> {
    <https://www.insperity.com/resource/governance-artifact/> a <http://rdfs.org/ns/void#Dataset> ;
      rdfs:label "Governed artifacts"@en ;
      dcterms:description "Policies, standards, guidelines, rules, constraints, logic, calculations and measures, each identified by relations to governed SKL concepts. Built by assets/ke-classify.ru from the SSOT store and the mapping https://www.insperity.com/mapping/ssot-classification/; do not edit by hand."@en ;
      dcterms:source <https://www.insperity.com/mapping/ssot-classification/> ;
      dcterms:modified ?now } }
WHERE { BIND (NOW() AS ?now) }
