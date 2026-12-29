"""Generates the SSOT lineage items (Turtle with SHACL) and Rules Map rows from lineage_spec."""
import json, sys
from lineage_spec import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

PFX = """@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix skos:    <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix sh:      <http://www.w3.org/ns/shacl#> .
@prefix ssotv:   <https://www.insperity.com/ssot/vocab#> .
@prefix lin:     <https://www.insperity.com/ssot/lineage/> .
@prefix linsh:   <https://www.insperity.com/ssot/lineage/shapes#> .
@prefix req:     <https://www.insperity.com/ontology/reg/req#> .
@prefix job:     <https://www.insperity.com/ontology/reg/job#> .
@prefix dp:      <https://www.insperity.com/ontology/reg/dp#> .
@prefix spec:    <https://www.insperity.com/ontology/reg/spec#> .
@prefix pm:      <https://www.insperity.com/ontology/reg/pm#> .
@prefix gov:     <https://www.insperity.com/ontology/reg/gov#> .
"""

HEADER = f"""###############################################################################
#  SSOT lineage rules for the Requirements Engineering Graph (REG)
#  Rule set {RULESET} · {STATUS} · {DATE}
#
#  The rules that check REG lineage, from persona instance to verified release,
#  are SSOT items: the SSOT owns logic, the REG owns engineering intent
#  (REA 1.2 section 12.2; federation rules 5 and 8). The REG pins this rule set
#  in <B>reg/ssot-snapshot/<version>; the check-lineage microservice and the
#  RE Workbench Lineage Lanes run it. Nothing here is loaded yet.
#
#  Each item carries the Rules Map fields (ssotv:) so it can be added to the
#  SSOT Rules, Logic & Calcs registry unchanged, and lin:checkedBy names the
#  SHACL shape that enforces it. Shapes target the REG ontology terms of
#  RE Workbench 1.10.0 (reg-ontology.ttl 1.7.0).
#
#  REG namespaces use the REG base IRI https://www.insperity.com/ (terms under
#  ontology/reg/), as in RE Workbench 1.10.0 and REG ontology 1.7.0. With
#  another base, rewrite https://www.insperity.com/ontology/reg/ before loading.
#
#  Generated from lineage_spec.py (CHG-002). Edit that file, not this one.
###############################################################################
"""

def lit(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

SEV = {'block': 'sh:Violation', 'baseline': 'sh:Violation', 'advisory': 'sh:Warning'}

APPROVED = 'gov:approvalStatus "Approved"'

def sparql(rid, sel, where, msg, sev):
    return f"""  sh:sparql [ a sh:SPARQLConstraint ; sh:severity {sev} ;
    sh:message {lit(msg)} ;
    sh:prefixes linsh:prefixes ;
    sh:select \"\"\"
SELECT $this {sel}
WHERE {{
{where}
}}\"\"\" ]"""

def shapes():
    S = {}
    S['LIN-001'] = """linsh:LIN-001 a sh:NodeShape ; sh:targetClass job:PersonaInstance ;
  sh:property [ sh:path job:instanceOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:Persona ;
    sh:message "LIN-001: a persona instance instantiates exactly one pinned persona model." ] ."""
    S['LIN-002'] = """linsh:LIN-002-job a sh:NodeShape ; sh:targetClass job:Job ;
  sh:property [ sh:path job:performedBy ; sh:minCount 1 ; sh:class job:Persona ;
    sh:message "LIN-002: every job is performed by a persona model." ] .
linsh:LIN-002 a sh:NodeShape ; sh:targetClass job:JobStep ;
  sh:property [ sh:path job:stepOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:Job ;
    sh:message "LIN-002: every job step belongs to exactly one job." ] ."""
    S['LIN-003'] = """linsh:LIN-003 a sh:NodeShape ; sh:targetClass job:Outcome ;
  sh:property [ sh:path job:outcomeOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:JobStep ;
    sh:message "LIN-003: every outcome belongs to exactly one job step." ] ;
  sh:xone ( [ sh:class job:FunctionalOutcome ] [ sh:class job:EmotionalOutcome ] ) ;
  sh:message "LIN-003: an outcome is either functional or emotional." .
linsh:LIN-003-functional a sh:NodeShape ; sh:targetClass job:FunctionalOutcome ;
  sh:property [ sh:path job:direction ; sh:minCount 1 ; sh:message "LIN-003: a functional outcome states a direction." ] ;
  sh:property [ sh:path job:metric ; sh:minCount 1 ; sh:message "LIN-003: a functional outcome states a metric." ] .
linsh:LIN-003-emotional a sh:NodeShape ; sh:targetClass job:EmotionalOutcome ;
  sh:property [ sh:path job:direction ; sh:minCount 1 ; sh:message "LIN-003: an emotional outcome states a direction." ] ."""
    S['LIN-004'] = """linsh:LIN-004 a sh:NodeShape ; sh:targetClass job:Outcome ;
  sh:property [ sh:path job:evidencedBy ; sh:minCount 1 ; sh:class job:PersonaInstance ; sh:severity sh:Warning ;
    sh:message "LIN-004: link the persona instances that evidence this outcome." ] ."""
    S['LIN-005'] = "linsh:LIN-005 a sh:NodeShape ; sh:targetSubjectsOf gov:approvalStatus ;\n" + sparql('LIN-005', '', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{
    ?r gov:reviewOf $this ; gov:reviewDecision "Approved" ; gov:reviewerKind "Human" ;
       gov:reviewer ?who ; gov:decisionRights ?rights ; dcterms:created ?t .
    FILTER NOT EXISTS {{ ?r2 gov:reviewOf $this ; gov:reviewerKind "Human" ; dcterms:created ?t2 . FILTER (?t2 > ?t) }}
  }}""", 'LIN-005: Approved without a latest Approved review by a named person with decision rights.', 'sh:Violation') + ' .'
    S['LIN-006'] = "linsh:LIN-006 a sh:NodeShape ; sh:targetClass pm:Feature ;\n" + sparql('LIN-006', '?value', """  FILTER NOT EXISTS { $this a pm:SubFeature }
  { FILTER NOT EXISTS { $this pm:addressesOutcome ?any } BIND ($this AS ?value) }
  UNION
  { $this pm:addressesOutcome ?value . FILTER NOT EXISTS { ?value gov:approvalStatus "Approved" } }""", 'LIN-006: a feature addresses at least one outcome, and only Approved outcomes.', 'sh:Violation') + ' .'
    S['LIN-007'] = """linsh:LIN-007 a sh:NodeShape ; sh:targetClass pm:SubFeature ;
  sh:property [ sh:path pm:subFeatureOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class pm:Feature ;
    sh:message "LIN-007: a sub-feature has exactly one parent feature." ] ;
  sh:property [ sh:path pm:generatedBy ; sh:maxCount 1 ; sh:pattern "^[a-z0-9-]+@[0-9]+\\\\.[0-9]+\\\\.[0-9]+$" ;
    sh:message "LIN-007: pm:generatedBy names the registry entry and version, as entry@major.minor.patch." ] ;
""" + sparql('LIN-007', '?value', """  $this pm:subFeatureOf ?parent ; pm:addressesOutcome ?value .
  FILTER NOT EXISTS { ?parent pm:addressesOutcome ?value }""", 'LIN-007: a sub-feature addresses only outcomes of its parent.', 'sh:Violation') + ' .'
    S['LIN-008'] = "linsh:LIN-008 a sh:NodeShape ; sh:targetClass req:Requirement ;\n" + sparql('LIN-008', '?value', """  $this req:status ?s . FILTER (?s IN ("Validated", "Active"))
  { FILTER NOT EXISTS { $this req:allocatedTo ?any } BIND ($this AS ?value) }
  UNION
  { $this req:allocatedTo ?value . FILTER NOT EXISTS { ?value gov:approvalStatus "Approved" } }""", 'LIN-008: a Validated or Active requirement sits on an Approved feature or sub-feature.', 'sh:Violation') + ' .'
    S['LIN-009'] = """linsh:LIN-009 a sh:NodeShape ; sh:targetClass req:Requirement ;
  sh:property [ sh:path req:derivesFrom ; sh:minCount 1 ; sh:message "LIN-009: a requirement derives from a stakeholder need." ] ;
  sh:property [ sh:path req:addressesOutcome ; sh:minCount 1 ; sh:message "LIN-009: a requirement addresses an outcome." ] ;
  sh:property [ sh:path req:allocatedTo ; sh:minCount 1 ; sh:message "LIN-009: a requirement is allocated to a feature." ] ;
  sh:property [ sh:path req:rightValueAlignment ; sh:minCount 1 ; sh:in ( "Planet" "People" "Profit" ) ;
    sh:message "LIN-009: a requirement carries a Right Value anchor: Planet, People or Profit." ] ;
""" + sparql('LIN-009', '?value', """  $this req:allocatedTo ?f ; req:addressesOutcome ?value .
  FILTER NOT EXISTS { ?f pm:addressesOutcome ?value }""", 'LIN-009: the outcome a requirement addresses is one its feature addresses.', 'sh:Violation') + """ .
linsh:LIN-009-need a sh:NodeShape ; sh:targetClass req:StakeholderNeed ;
  sh:property [ sh:path req:forPersonaInstance ; sh:minCount 1 ; sh:class job:PersonaInstance ;
    sh:message "LIN-009: every stakeholder need names the persona instance it came from." ] ."""
    S['LIN-010'] = "linsh:LIN-010 a sh:NodeShape ; sh:targetClass pm:Feature ;\n" + sparql('LIN-010', '', """  FILTER NOT EXISTS { $this a pm:SubFeature }
  FILTER NOT EXISTS { $this pm:inProject/pm:inInitiative/pm:inPortfolio ?pf }""", 'LIN-010: a feature reaches a portfolio through its project and initiative.', 'sh:Violation') + ' .'
    S['LIN-011'] = "linsh:LIN-011 a sh:NodeShape ; sh:targetClass req:Requirement ;\n" + sparql('LIN-011', '?value', """  $this req:status ?s . FILTER (?s IN ("Validated", "Active"))
  { FILTER NOT EXISTS { $this req:satisfiedBy ?any } BIND ($this AS ?value) }
  UNION
  { $this req:satisfiedBy ?value . FILTER NOT EXISTS { ?de spec:realizes ?value } }""", 'LIN-011: a Validated or Active requirement is satisfied by a design parameter that a design element realizes.', 'sh:Violation') + ' .'
    S['LIN-012'] = "linsh:LIN-012 a sh:NodeShape ; sh:targetClass req:RequirementsFinding ;\n" + sparql('LIN-012', '', """  $this req:status "Open" .""", 'LIN-012: an open blocking finding blocks the next baseline.', 'sh:Violation') + ' .'
    S['LIN-013'] = """linsh:LIN-013 a sh:NodeShape ; sh:targetClass spec:Baseline ;
  sh:property [ sh:path spec:sklSnapshot ; sh:minCount 1 ; sh:message "LIN-013: the baseline pins its SKL snapshot." ] ;
  sh:property [ sh:path spec:ssotSnapshot ; sh:minCount 1 ; sh:message "LIN-013: the baseline pins its SSOT snapshot." ] ;
  sh:property [ sh:path spec:lineageRuleSet ; sh:minCount 1 ; sh:message "LIN-013: the baseline records the lineage rule set it was checked against." ] ."""
    S['LIN-014'] = "linsh:LIN-014 a sh:NodeShape ; sh:targetClass spec:Baseline ;\n" + sparql('LIN-014', '?value', """  ?r a req:Requirement ; req:status "Active" ; req:priority "Must" ; req:hasCriterion ?value .
  FILTER NOT EXISTS { ?res spec:verifies ?value ; spec:outcome "Passed" ; spec:builtAgainst $this }""", 'LIN-014: a Must criterion has no Passed result built against this baseline.', 'sh:Violation') + ' .'
    S['LIN-015'] = "linsh:LIN-015 a sh:NodeShape ; sh:targetClass gov:SuspectLink ;\n" + sparql('LIN-015', '', """  $this gov:linkStatus "Suspect" .""", 'LIN-015: a suspect link blocks the next baseline until a person clears it or re-reviews the downstream element.', 'sh:Violation') + ' .'
    S['LIN-016'] = "linsh:LIN-016 a sh:NodeShape ; sh:targetClass job:Outcome ; sh:severity sh:Warning ;\n" + sparql('LIN-016', '', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{ ?f pm:addressesOutcome $this ; {APPROVED} }}""", 'LIN-016: an approved outcome has no approved feature and no deferral.', 'sh:Warning') + """ .
linsh:LIN-016-element a sh:NodeShape ; sh:targetClass spec:DesignElement ; sh:severity sh:Warning ;
""" + sparql('LIN-016', '', """  FILTER NOT EXISTS { $this spec:realizes ?dp . ?r req:satisfiedBy ?dp }""", 'LIN-016: a design element traces back to no requirement.', 'sh:Warning') + ' .'
    return S

def ttl():
    out = [HEADER, PFX]
    out.append(f"""<https://www.insperity.com/ssot/lineage/> a owl:Ontology ;
  rdfs:label "SSOT lineage rules for the REG" ;
  owl:versionInfo "{VERSION}" ; dcterms:created "{DATE}"^^xsd:date ;
  dcterms:description "Rules, constraints and measures that check REG lineage from persona instance to verified release. {STATUS}." .

lin:LineageRule a owl:Class ; rdfs:label "Lineage rule"@en ;
  skos:definition "An SSOT item that states a link the REG lineage must have, and the shape that checks it."@en .
lin:LineageMeasure a owl:Class ; rdfs:label "Lineage measure"@en ;
  skos:definition "An SSOT calculation over REG lineage, recorded with the graph and rule-set version it was computed on."@en .
lin:effect a owl:DatatypeProperty ; rdfs:label "effect"@en ;
  skos:definition "Blocks (the write or the next baseline), Blocks the baseline (at freeze only) or Advisory."@en .
lin:stage a owl:DatatypeProperty ; rdfs:label "lineage stage"@en .
lin:checkedBy a owl:ObjectProperty ; rdfs:label "checked by"@en ; rdfs:range sh:NodeShape .
lin:fix a owl:DatatypeProperty ; rdfs:label "how to fix"@en .
lin:ruleSet a owl:DatatypeProperty ; rdfs:label "rule set"@en .
""")
    S = shapes()
    for (rid, name, typ, eff, stage, text, logic, kind, fix, comps) in RULES:
        shp = [l.split(' ')[0] for l in S[rid].split('\n') if l.startswith('linsh:')]
        out.append(f"""lin:{rid} a lin:LineageRule ;
  dcterms:identifier "{rid}" ; rdfs:label {lit(name)}@en ; owl:versionInfo "{VERSION}" ; lin:ruleSet "{RULESET}" ;
  ssotv:id "{rid}" ; ssotv:dom "Requirements Lineage" ; ssotv:sub {lit(stage_label(stage))} ; ssotv:name {lit(name)} ;
  ssotv:type {lit(typ)} ; ssotv:src "Requirements Engineering Architecture 1.2, section 12; CHG-002" ; ssotv:jur "Enterprise" ;
  ssotv:trig {lit('On every write to a REG working graph, and at baseline freeze' if eff != 'baseline' else 'At baseline freeze')} ;
  ssotv:logic {lit(logic)} ; ssotv:prec {lit(EFFECT_LABEL[eff])} ; ssotv:life "Design-Time" ;
  ssotv:holon "L3 Gateway Holon (RDSG)" ; ssotv:doc "REA 1.2" ; ssotv:notes {lit(text)} ;
  ssotv:comps {lit(';'.join(comps))} ; ssotv:use "Pinned in reg/ssot-snapshot; run by check-lineage; shown in the RE Workbench Lineage Lanes" ;
  ssotv:st {lit(STATUS)} ;
  lin:effect {lit(EFFECT_LABEL[eff])} ; lin:stage {lit(stage_label(stage))} ; lin:fix {lit(fix)} ;
  lin:checkedBy {' , '.join(shp)} .
""")
    for (mid, name, typ, formula, unit, target) in MEASURES:
        out.append(f"""lin:{mid} a lin:LineageMeasure ;
  dcterms:identifier "{mid}" ; rdfs:label {lit(name)}@en ; owl:versionInfo "{VERSION}" ; lin:ruleSet "{RULESET}" ;
  ssotv:id "{mid}" ; ssotv:dom "Requirements Lineage" ; ssotv:sub "Measures" ; ssotv:name {lit(name)} ; ssotv:type {lit(typ)} ;
  ssotv:src "Requirements Engineering Architecture 1.2, section 12; CHG-002" ; ssotv:logic {lit(formula)} ;
  ssotv:notes {lit(target)} ; ssotv:life "Design-Time" ; ssotv:holon "L3 Gateway Holon (RDSG)" ;
  ssotv:comps "compute-lineage-measures" ; ssotv:st {lit(STATUS)} .
""")
    out.append("""########## Shapes ##########
linsh:prefixes a owl:Ontology ;
  sh:declare [ sh:prefix "req" ; sh:namespace "https://www.insperity.com/ontology/reg/req#"^^xsd:anyURI ] ,
             [ sh:prefix "job" ; sh:namespace "https://www.insperity.com/ontology/reg/job#"^^xsd:anyURI ] ,
             [ sh:prefix "pm" ; sh:namespace "https://www.insperity.com/ontology/reg/pm#"^^xsd:anyURI ] ,
             [ sh:prefix "gov" ; sh:namespace "https://www.insperity.com/ontology/reg/gov#"^^xsd:anyURI ] ,
             [ sh:prefix "spec" ; sh:namespace "https://www.insperity.com/ontology/reg/spec#"^^xsd:anyURI ] ,
             [ sh:prefix "dp" ; sh:namespace "https://www.insperity.com/ontology/reg/dp#"^^xsd:anyURI ] ,
             [ sh:prefix "dcterms" ; sh:namespace "http://purl.org/dc/terms/"^^xsd:anyURI ] .
""")
    for rid, s in S.items():
        out.append(s + '\n')
    return '\n'.join(out)

def rows():
    R = []
    for (rid, name, typ, eff, stage, text, logic, kind, fix, comps) in RULES:
        R.append(dict(id=rid, dom='Requirements Lineage', sub=stage_label(stage), name=name, type=typ,
                      src='Requirements Engineering Architecture 1.2, section 12; CHG-002', jur='Enterprise',
                      trig='On every write to a REG working graph, and at baseline freeze' if eff != 'baseline' else 'At baseline freeze',
                      logic=logic, prec=EFFECT_LABEL[eff], life='Design-Time', holon='L3 Gateway Holon (RDSG)', doc='REA 1.2',
                      notes=text, fn='', comps=';'.join(comps),
                      use='Pinned in reg/ssot-snapshot; run by check-lineage; shown in the RE Workbench Lineage Lanes', rel='', st=STATUS))
    for (mid, name, typ, formula, unit, target) in MEASURES:
        R.append(dict(id=mid, dom='Requirements Lineage', sub='Measures', name=name, type=typ,
                      src='Requirements Engineering Architecture 1.2, section 12; CHG-002', jur='Enterprise', trig='At each baseline and on request',
                      logic=formula, prec='N/A', life='Design-Time', holon='L3 Gateway Holon (RDSG)', doc='REA 1.2', notes=target, fn='',
                      comps='compute-lineage-measures', use='Recorded with the graph and rule-set version', rel='', st=STATUS))
    return {'format': 'ke-ssot-rules-map-rows', 'ruleSet': RULESET, 'status': STATUS, 'date': DATE,
            'note': 'Rows for the SSOT Rules, Logic & Calcs registry (KE Governance), in the Rules Map DATA field order. Add them only after the Governance Architecture is versioned and CHG-002 is approved.',
            'keys': ['id', 'dom', 'sub', 'name', 'type', 'src', 'jur', 'trig', 'logic', 'prec', 'life', 'holon', 'doc', 'notes', 'fn', 'comps', 'use', 'rel', 'st'],
            'rows': R}

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'ssot-lineage-rules-{VERSION}.ttl'), 'w').write(ttl())
    json.dump(rows(), open(os.path.join(OUT, f'rules-map-rows-LIN-{VERSION}.json'), 'w'), indent=1, ensure_ascii=False)
    print('ok', len(RULES), 'rules', len(MEASURES), 'measures')
