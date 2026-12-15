# KE Workbench — build the governed-artifact instance graph from the SSOT store.
#
# Design rule: a policy, standard, guideline, rule, constraint, logic, calculation or
# measure is identified by its RELATIONS to governed SKL concepts (ccl:hasArtifactKind,
# ccl:hasDeonticModality, ccl:hasRuleForm, ccl:aboutSubject), never by an attribute
# value or an rdf:type.
#
# This update is generic: it reads only the mapping asset
#   https://www.insperity.com/mapping/ssot-classification/
# (which store graph supplies artifacts, which concept each stored value stands for, which text
# names which policy, and which chains derive further relations) and the policy registry
#   https://www.insperity.com/resource/policy/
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

# 7b. A measure is defined by its concept in the measure taxonomy (ccl:MeasureDefinition in the mapping
#     names the calculation that computes it), and takes its label from that concept, not from the calculation.
DELETE { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?ms rdfs:label ?old } }
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?ms ccl:measureDefinedBy ?mc ; rdfs:label ?pl ; skos:prefLabel ?pl } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> { ?d a ccl:MeasureDefinition ; ccl:sourceValue ?cid ; ccl:targetConcept ?mc }
  GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?calc skos:notation ?cid . ?ms ccl:calculatedBy ?calc ; rdfs:label ?old }
  GRAPH <https://www.insperity.com/taxonomy/measure/> { ?mc skos:prefLabel ?pl }
} ;

# 9. Jurisdictions of existing individuals (peo-es laws): their jurisdiction individual matches a
#    jurisdiction concept (skos:exactMatch in the jurisdiction taxonomy).
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?s ?tp ?c } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> { ?b a ccl:PropertyBridge ; ccl:sourceGraph ?g ; ccl:sourceProperty ?sp ; ccl:objectVia ?via ; ccl:targetProperty ?tp }
  GRAPH ?g { ?s ?sp ?o }
  GRAPH ?cg { ?c ?via ?o }
  FILTER (isIRI(?s))
} ;

# 10. Jurisdictions and location types from stored text (pattern mappings, case-insensitive unless
#     ccl:patternFlags says otherwise).
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ?prop ?concept } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:PatternMapping ; ccl:sourceField ?f ; ccl:sourcePattern ?pat ; ccl:targetProperty ?prop ; ccl:targetConcept ?concept .
    OPTIONAL { ?m ccl:sourceGraph ?mg } OPTIONAL { ?m ccl:patternFlags ?fl }
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
  FILTER (!BOUND(?mg) || ?mg = ?g)
  FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
  GRAPH ?g { ?r ?f ?text ; ?idf ?rawId }
  FILTER (REGEX(STR(?text), ?pat, COALESCE(?fl, "i")))
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
} ;

# 11. What an artifact derives from: the policies (regulations, statutes, standards, organizational policies,
#     contractual instruments) whose ccl:matchPattern matches one of its text fields.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ccl:derivesFrom ?auth } }
WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?tf a ccl:TextField ; ccl:sourceField ?f . OPTIONAL { ?tf ccl:sourceGraph ?tg }
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
  FILTER (!BOUND(?tg) || ?tg = ?g)
  FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
  GRAPH ?g { ?r ?f ?text ; ?idf ?rawId }
  GRAPH <https://www.insperity.com/resource/policy/> { ?auth ccl:matchPattern ?pat }
  FILTER (REGEX(STR(?text), ?pat, "i"))
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
  FILTER (?i != ?auth)
} ;

# 12. ... and the governed artifacts it names by notation in a text field that declares the shape of
#     notations it may contain (ccl:notationPattern), e.g. "Internal AI governance standard (GOV-014)"
#     derives from GOV-014.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?i ccl:derivesFrom ?j } }
WHERE {
  { SELECT DISTINCT ?i ?text WHERE {
    GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
      ?tf a ccl:TextField ; ccl:sourceField ?f ; ccl:notationPattern ?np . OPTIONAL { ?tf ccl:sourceGraph ?tg }
    ?src a ccl:RecordSource ; ccl:sourceGraph ?g ; ccl:idField ?idf .
    OPTIONAL { ?src ccl:slugId ?slug } OPTIONAL { ?src ccl:unlessGraphHasData ?alt } }
    FILTER (!BOUND(?tg) || ?tg = ?g)
    FILTER (!BOUND(?alt) || NOT EXISTS { GRAPH ?alt { ?ax ?ay ?az } })
    GRAPH ?g { ?r ?f ?text ; ?idf ?rawId }
    FILTER (REGEX(STR(?text), ?np))
  BIND (IF(BOUND(?slug) && ?slug, REPLACE(REPLACE(LCASE(STR(?rawId)), "[^a-z0-9]+", "-"), "^-|-$", ""), STR(?rawId)) AS ?id)
  BIND (IRI(CONCAT("https://www.insperity.com/resource/governance-artifact/", ENCODE_FOR_URI(?id))) AS ?i)
  } }
  GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?j skos:notation ?jn ; ccl:recordedIn ?jr }
  FILTER (CONTAINS(STR(?text), ?jn))
  FILTER (REGEX(STR(?text), CONCAT("(^|[^A-Za-z0-9-])", ?jn, "($|[^A-Za-z0-9-])")))
  FILTER (?i != ?j)
} ;

# 13. Derivation chains, stage by stage (ccl:ChainMapping): a rule derives from its policy and the laws
#     behind its requirements; calculations and logic inherit from the rules that use them; an artifact
#     applies in the jurisdictions of what it derives from; a measure inherits from its calculation.
# stage 1, one step
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && !(BOUND(?i1) && ?i1)) } }
  GRAPH ?g1 { ?a ?p1 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 1, one step, inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && BOUND(?i1) && ?i1) } }
  GRAPH ?g1 { ?c ?p1 ?a }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 1, two steps
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 1, two steps, first inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 1, two steps, second inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 1, two steps, both inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 1 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, one step
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && !(BOUND(?i1) && ?i1)) } }
  GRAPH ?g1 { ?a ?p1 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, one step, inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && BOUND(?i1) && ?i1) } }
  GRAPH ?g1 { ?c ?p1 ?a }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, two steps
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, two steps, first inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, two steps, second inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 2, two steps, both inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 2 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, one step
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && !(BOUND(?i1) && ?i1)) } }
  GRAPH ?g1 { ?a ?p1 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, one step, inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && BOUND(?i1) && ?i1) } }
  GRAPH ?g1 { ?c ?p1 ?a }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, two steps
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, two steps, first inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, two steps, second inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 3, two steps, both inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 3 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, one step
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && !(BOUND(?i1) && ?i1)) } }
  GRAPH ?g1 { ?a ?p1 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, one step, inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (!BOUND(?p2) && BOUND(?i1) && ?i1) } }
  GRAPH ?g1 { ?c ?p1 ?a }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, two steps
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, two steps, first inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && !(BOUND(?i2) && ?i2)) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?b ?p2 ?c }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, two steps, second inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && !(BOUND(?i1) && ?i1) && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?a ?p1 ?b } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# stage 4, two steps, both inverse
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?a ?tp ?c } }
WHERE {
  { SELECT ?m ?p1 ?p2 ?tp ?rk WHERE {
  GRAPH <https://www.insperity.com/mapping/ssot-classification/> {
    ?m a ccl:ChainMapping ; ccl:stage 4 ; ccl:step1 ?p1 ; ccl:targetProperty ?tp .
    OPTIONAL { ?m ccl:step1Inverse ?i1 } OPTIONAL { ?m ccl:step2 ?p2 } OPTIONAL { ?m ccl:step2Inverse ?i2 } OPTIONAL { ?m ccl:requireTargetKind ?rk } }
    FILTER (BOUND(?p2) && BOUND(?i1) && ?i1 && BOUND(?i2) && ?i2) } }
  GRAPH ?g1 { ?b ?p1 ?a } GRAPH ?g2 { ?c ?p2 ?b }
  FILTER (!BOUND(?rk) || EXISTS { GRAPH <https://www.insperity.com/resource/governance-artifact/> { ?c ccl:hasArtifactKind ?k } FILTER (?k = ?rk || EXISTS { GRAPH ?kg { ?k skos:broader+ ?rk } }) })
  FILTER (isIRI(?a) && isIRI(?c) && ?a != ?c)
} ;

# 8. Describe the graph.
INSERT { GRAPH <https://www.insperity.com/resource/governance-artifact/> {
    <https://www.insperity.com/resource/governance-artifact/> a <http://rdfs.org/ns/void#Dataset> ;
      rdfs:label "Governed artifacts"@en ;
      dcterms:description "Policies, standards, guidelines, rules, constraints, logic, calculations and measures, each identified by relations to governed SKL concepts. Built by assets/ke-classify.ru from the SSOT store and the mapping https://www.insperity.com/mapping/ssot-classification/; do not edit by hand."@en ;
      dcterms:source <https://www.insperity.com/mapping/ssot-classification/> ;
      dcterms:modified ?now } }
WHERE { BIND (NOW() AS ?now) }
