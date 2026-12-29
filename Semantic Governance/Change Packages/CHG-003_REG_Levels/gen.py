"""Generates the CHG-003 SSOT items (Turtle with SHACL), Rules Map rows, supersession map and registry delta
from levels_spec.py.  python3 gen.py <out-folder>"""
import json, os, sys
from levels_spec import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
B = 'https://www.insperity.com/ontology/reg/'
NS = dict(req=B + 'req#', job=B + 'job#', dp=B + 'dp#', spec=B + 'spec#', pm=B + 'pm#', gov=B + 'gov#', map=B + 'map#')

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
""" + ''.join(f'@prefix {k + ":":<8} <{v}> .\n' for k, v in NS.items())

HEADER = f"""###############################################################################
#  SSOT lineage rules for the Requirements Engineering Graph (REG), by level
#  Rule set {RULESET} · {STATUS} · {DATE}
#
#  Three levels: desired outcomes > requirements (features and sub-features) >
#  specifications (SysML v2), with mappings within and between them, lineage back
#  to strategy and policy, and forward to the execution roadmaps for the SSOT,
#  SKL updates and the Semantic Services registry (REA 2.0 section 12).
#  Rule IDs name the level: LO outcome, LR requirement, LS specification,
#  LX across levels and at release, RM execution roadmap. Supersedes LIN 0.1.0
#  (CHG-002), which was never adopted; lin:replaces maps the old IDs.
#
#  The rules are SSOT items: the SSOT owns logic, the REG owns engineering intent.
#  The REG pins this rule set in <B>graph/reg/ssot-snapshot/<version>. Nothing is
#  loaded yet. Shapes target the REG terms proposed in REA 2.0 section 6.7
#  (map:, the strategy, policy and roadmap terms), implemented with REG ontology 2.0.
#
#  Generated from levels_spec.py (CHG-003). Edit that file, not this one.
###############################################################################
"""

def lit(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
APPROVED = 'gov:approvalStatus "Approved"'

def sparql(sel, where, msg, sev='sh:Violation'):
    return f"""  sh:sparql [ a sh:SPARQLConstraint ; sh:severity {sev} ;
    sh:message {lit(msg)} ;
    sh:prefixes linsh:prefixes ;
    sh:select \"\"\"
SELECT $this {sel}
WHERE {{
{where}
}}\"\"\" ]"""

def node(name, target, *parts, sev=None):
    s = f'linsh:{name} a sh:NodeShape ; {target}' + (f' ; sh:severity {sev}' if sev else '') + ' ;\n'
    return s + ' ;\n'.join(parts) + ' .'

def latest_human(cls, rid, who):
    return node(rid, f'sh:targetClass {cls}', sparql('', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{
    ?r gov:reviewOf $this ; gov:reviewDecision "Approved" ; gov:reviewerKind "Human" ;
       gov:reviewer ?who ; gov:decisionRights ?rights ; dcterms:created ?t .
    FILTER NOT EXISTS {{ ?r2 gov:reviewOf $this ; gov:reviewerKind "Human" ; dcterms:created ?t2 . FILTER (?t2 > ?t) }}
  }}""", f'{rid}: Approved without a latest Approved review by a named {who} with decision rights.'))

def same_level(rid, cls, label, props):
    vals = ', '.join(props)
    return node(rid, f'sh:targetClass {cls}', sparql('?path ?value', f"""  $this ?path ?value .
  FILTER (?path IN ({vals}))
  FILTER NOT EXISTS {{ ?value a {cls} }}""", f'{rid}: a within-level link from {label} points to {label}.'))

def cycle(rid, cls, prop, label):
    return node(rid + '-cycle', f'sh:targetClass {cls}', sparql('', f"""  $this {prop}+ $this .""", f'{rid}: {label} reaches itself through {prop}.'))

def conflict(rid, cls, label, where):
    return node(rid, f'sh:targetClass {cls}', sparql('?value', f"""  $this {APPROVED} ; map:conflictsWith ?value . ?value {APPROVED} .
  FILTER NOT EXISTS {{ $this map:conflictResolution ?d }}
  FILTER NOT EXISTS {{ ?value map:conflictResolution ?d2 }}""", f'{rid}: two approved {label} conflict with no recorded resolution.'))

TOP = 'FILTER NOT EXISTS { $this a pm:SubFeature }'
WITHIN = ['map:refines', 'map:dependsOn', 'map:conflictsWith', 'map:contributesTo']

def shapes():
    S = {}
    S['LO-01'] = node('LO-01', 'sh:targetClass job:PersonaInstance',
        '  sh:property [ sh:path job:instanceOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:Persona ;\n    sh:message "LO-01: a persona instance instantiates exactly one pinned persona model." ]')
    S['LO-02'] = (node('LO-02-job', 'sh:targetClass job:Job',
        '  sh:property [ sh:path job:performedBy ; sh:minCount 1 ; sh:class job:Persona ; sh:message "LO-02: every job is performed by a persona model." ]') + '\n' +
        node('LO-02', 'sh:targetClass job:JobStep',
        '  sh:property [ sh:path job:stepOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:Job ; sh:message "LO-02: every job step belongs to exactly one job." ]'))
    S['LO-03'] = (node('LO-03', 'sh:targetClass job:Outcome',
        '  sh:property [ sh:path job:outcomeOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class job:JobStep ; sh:message "LO-03: every outcome belongs to exactly one job step." ]',
        '  sh:property [ sh:path job:direction ; sh:minCount 1 ; sh:message "LO-03: an outcome states a direction." ]',
        '  sh:xone ( [ sh:class job:FunctionalOutcome ] [ sh:class job:EmotionalOutcome ] )',
        '  sh:message "LO-03: an outcome is either functional or emotional."') + '\n' +
        node('LO-03-functional', 'sh:targetClass job:FunctionalOutcome',
        '  sh:property [ sh:path job:metric ; sh:minCount 1 ; sh:message "LO-03: a functional outcome states a metric." ]'))
    S['LO-04'] = node('LO-04', 'sh:targetClass job:Outcome',
        '  sh:property [ sh:path job:evidencedBy ; sh:minCount 1 ; sh:class job:PersonaInstance ; sh:severity sh:Warning ;\n    sh:message "LO-04: link the persona instances that evidence this outcome." ]')
    S['LO-05'] = latest_human('job:Outcome', 'LO-05', 'person')
    S['LO-06'] = same_level('LO-06', 'job:Outcome', 'an outcome', WITHIN) + '\n' + cycle('LO-06', 'job:Outcome', '(map:refines|map:dependsOn)', 'an outcome')
    S['LO-07'] = conflict('LO-07', 'job:Outcome', 'outcomes', '')
    S['LO-08'] = node('LO-08', 'sh:targetClass job:Outcome', sparql('', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{ $this map:servesObjective ?o . ?o a pm:StrategicObjective }}""", 'LO-08: an approved outcome serves no strategic objective.', 'sh:Warning'), sev='sh:Warning')
    S['LO-09'] = node('LO-09', 'sh:targetClass job:Outcome', sparql('', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{ ?g job:gapOf $this . FILTER NOT EXISTS {{ ?g job:exampleData true }} }}""", 'LO-09: an approved outcome has no value gap from fielded Job Study results.', 'sh:Warning'), sev='sh:Warning')
    S['LR-01'] = node('LR-01', 'sh:targetClass pm:Feature', sparql('?value', f"""  {TOP}
  {{ FILTER NOT EXISTS {{ $this pm:addressesOutcome ?any }} BIND ($this AS ?value) }}
  UNION
  {{ $this pm:addressesOutcome ?value . FILTER NOT EXISTS {{ ?value {APPROVED} }} }}""", 'LR-01: a feature addresses at least one outcome, and only Approved outcomes.'))
    S['LR-02'] = node('LR-02', 'sh:targetClass pm:SubFeature',
        '  sh:property [ sh:path pm:subFeatureOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:class pm:Feature ; sh:message "LR-02: a sub-feature has exactly one parent feature." ]',
        '  sh:property [ sh:path pm:generatedBy ; sh:maxCount 1 ; sh:pattern "^[a-z0-9-]+@[0-9]+\\\\.[0-9]+\\\\.[0-9]+$" ;\n    sh:message "LR-02: pm:generatedBy names the registry entry and version, as entry@major.minor.patch." ]',
        sparql('?value', """  $this pm:subFeatureOf ?parent ; pm:addressesOutcome ?value .
  FILTER NOT EXISTS { ?parent pm:addressesOutcome ?value }""", 'LR-02: a sub-feature addresses only outcomes of its parent.'))
    S['LR-03'] = latest_human('pm:Feature', 'LR-03', 'person')
    S['LR-04'] = node('LR-04', 'sh:targetClass pm:Feature', sparql('', f"""  {TOP}
  FILTER NOT EXISTS {{ $this pm:inProject/pm:inInitiative/pm:inPortfolio ?pf }}""", 'LR-04: a feature reaches a portfolio through its project and initiative.'))
    S['LR-05'] = (same_level('LR-05', 'pm:Feature', 'a feature', ['map:dependsOn', 'map:conflictsWith', 'map:contributesTo', 'map:refines']) + '\n' +
        cycle('LR-05', 'pm:Feature', 'map:dependsOn', 'a feature') + '\n' +
        node('LR-05-rejected', 'sh:targetClass pm:Feature', sparql('?value', f"""  $this {APPROVED} ; map:dependsOn ?value . ?value gov:approvalStatus "Rejected" .""", 'LR-05: an approved feature depends on a rejected one.')))
    S['LR-06'] = conflict('LR-06', 'pm:Feature', 'features', '')
    S['LR-07'] = node('LR-07', 'sh:targetClass pm:Feature', sparql('?value', """  $this pm:addressesOutcome ?o . ?o map:governedBy ?value .
  FILTER NOT EXISTS { $this map:governedBy ?value }
  FILTER NOT EXISTS { $this pm:subFeatureOf ?parent . ?parent map:governedBy ?value }""", 'LR-07: the feature addresses an outcome governed by a policy it does not carry.'))
    S['LR-08'] = node('LR-08', 'sh:targetClass pm:Feature', sparql('', f"""  {TOP}
  $this {APPROVED} .
  FILTER NOT EXISTS {{ $this map:realizesCapability|map:servesObjective ?s }}""", 'LR-08: an approved feature realizes no capability and serves no objective.', 'sh:Warning'), sev='sh:Warning')
    S['LR-09'] = node('LR-09', 'sh:targetClass job:Outcome', sparql('', f"""  $this {APPROVED} .
  FILTER NOT EXISTS {{ ?f pm:addressesOutcome $this ; {APPROVED} }}""", 'LR-09: an approved outcome has no approved feature and no deferral.', 'sh:Warning'), sev='sh:Warning')
    S['LS-01'] = node('LS-01', 'sh:targetClass req:Requirement', sparql('?value', f"""  $this req:status ?s . FILTER (?s IN ("Validated", "Active"))
  {{ FILTER NOT EXISTS {{ $this req:allocatedTo ?any }} BIND ($this AS ?value) }}
  UNION
  {{ $this req:allocatedTo ?value . FILTER NOT EXISTS {{ ?value {APPROVED} }} }}""", 'LS-01: a Validated or Active shall-statement sits on an Approved feature or sub-feature.'))
    S['LS-02'] = (node('LS-02', 'sh:targetClass req:Requirement',
        '  sh:property [ sh:path req:derivesFrom ; sh:minCount 1 ; sh:message "LS-02: a shall-statement derives from a stakeholder need." ]',
        '  sh:property [ sh:path req:addressesOutcome ; sh:minCount 1 ; sh:message "LS-02: a shall-statement addresses an outcome." ]',
        '  sh:property [ sh:path req:allocatedTo ; sh:minCount 1 ; sh:message "LS-02: a shall-statement is allocated to a feature." ]',
        '  sh:property [ sh:path req:rightValueAlignment ; sh:minCount 1 ; sh:in ( "Planet" "People" "Profit" ) ;\n    sh:message "LS-02: a shall-statement carries a Right Value anchor: Planet, People or Profit." ]',
        sparql('?value', """  $this req:allocatedTo ?f ; req:addressesOutcome ?value .
  FILTER NOT EXISTS { ?f pm:addressesOutcome ?value }""", 'LS-02: the outcome a shall-statement addresses is one its feature addresses.')) + '\n' +
        node('LS-02-need', 'sh:targetClass req:StakeholderNeed',
        '  sh:property [ sh:path req:forPersonaInstance ; sh:minCount 1 ; sh:class job:PersonaInstance ;\n    sh:message "LS-02: every stakeholder need names the persona instance it came from." ]'))
    S['LS-03'] = node('LS-03', 'sh:targetClass req:Requirement', sparql('?value', """  $this req:status ?s . FILTER (?s IN ("Validated", "Active"))
  { FILTER NOT EXISTS { $this req:satisfiedBy ?any } BIND ($this AS ?value) }
  UNION
  { $this req:satisfiedBy ?value . FILTER NOT EXISTS { ?de spec:realizes ?value } }""", 'LS-03: a Validated or Active shall-statement is satisfied by a design parameter that a design element realizes.'))
    S['LS-04'] = node('LS-04', 'sh:targetClass spec:DesignElement', sparql('?value', f"""  {{ FILTER NOT EXISTS {{ $this spec:inFeature ?f . ?f {APPROVED} }} BIND ("not in an approved feature" AS ?value) }}
  UNION
  {{ FILTER NOT EXISTS {{ $this spec:realizes ?dp . ?r req:satisfiedBy ?dp }} BIND ("traces back to no shall-statement" AS ?value) }}""", 'LS-04: a design element sits in an approved feature and traces back to a shall-statement.'))
    S['LS-05'] = node('LS-05', 'sh:targetClass pm:Feature', sparql('?value', f"""  $this {APPROVED} ; map:governedBy ?value .
  FILTER NOT EXISTS {{
    ?r req:allocatedTo ?f ; req:governedBy ?item .
    FILTER (?f = $this || EXISTS {{ ?f pm:subFeatureOf $this }})
    FILTER (?item = ?value || EXISTS {{ ?item gov:implementsPolicy ?value }})
  }}""", 'LS-05: a policy on an approved feature is carried by no shall-statement allocated to it.'))
    S['LS-06'] = node('LS-06', 'sh:targetClass req:ConsistencyFinding', sparql('', """  $this gov:severity ?s . FILTER (?s IN ("block", "blocking"))
  FILTER NOT EXISTS { $this gov:disposition ?d }""", 'LS-06: a blocking consistency finding is open.'))
    S['LX-01'] = node('LX-01', 'sh:targetSubjectsOf map:refines, map:dependsOn, map:conflictsWith, map:contributesTo', sparql('?value', """  $this ?p ?value .
  FILTER (?p IN (map:refines, map:dependsOn, map:conflictsWith, map:contributesTo))
  $this a ?lvl .
  FILTER (?lvl IN (job:Outcome, pm:Feature, req:Requirement, spec:DesignElement, dp:DesignParameter, spec:Interface))
  FILTER NOT EXISTS { ?value a ?lvl }
  FILTER NOT EXISTS { $this a req:Requirement . ?value a req:Requirement }""", 'LX-01: a within-level link joins elements of two levels; use the between-level link instead.'))
    S['LX-02'] = node('LX-02', 'sh:targetClass gov:SuspectLink', sparql('', '  $this gov:linkStatus "Suspect" .', 'LX-02: a suspect link blocks the next baseline until a person clears it or re-reviews the downstream element.'))
    S['LX-03'] = node('LX-03', 'sh:targetClass req:RequirementsFinding', sparql('', '  $this req:status "Open" .', 'LX-03: an open blocking finding blocks the next baseline.'))
    S['LX-04'] = node('LX-04', 'sh:targetClass spec:Baseline', *[
        f'  sh:property [ sh:path {p} ; sh:minCount 1 ; sh:message "LX-04: the baseline records {m}." ]' for p, m in
        [('spec:sklSnapshot', 'its SKL snapshot'), ('spec:ssotSnapshot', 'its SSOT snapshot'), ('spec:lineageRuleSet', 'the lineage rule set'),
         ('spec:sourcePin', 'the Customer 360 pin'), ('spec:strategyPin', 'the Business Architecture pin')]])
    S['LX-05'] = node('LX-05', 'sh:targetClass spec:Baseline', sparql('?value', """  ?r a req:Requirement ; req:status "Active" ; req:priority "Must" ; req:hasCriterion ?value .
  FILTER NOT EXISTS { ?res spec:verifies ?value ; spec:outcome "Passed" ; spec:builtAgainst $this }""", 'LX-05: a Must criterion has no Passed result built against this baseline.'))
    S['RM-01'] = node('RM-01', 'sh:targetClass spec:DesignElement', sparql('', """  $this a ?kind . FILTER (?kind IN (spec:Agent, spec:Service))
  FILTER NOT EXISTS { $this spec:registryEntry ?e ; spec:registryStatus "Released" }
  FILTER NOT EXISTS { ?i pm:fulfils $this ; pm:inRoadmap ?rm . ?rm pm:roadmapKind "Registry" }""", 'RM-01: an agent or service has no released registry entry and no item on the Registry roadmap.'))
    S['RM-02'] = (node('RM-02', 'sh:targetClass gov:SSOTChangeRequest', sparql('', """  FILTER NOT EXISTS { $this pm:inRoadmap ?rm . ?rm pm:roadmapKind "SSOT" . $this pm:wave ?w ; pm:owner ?o }""", 'RM-02: an SSOT change request is not on the SSOT roadmap with a wave and an owner.')) + '\n' +
        node('RM-02-skl', 'sh:targetClass gov:SKLUpdateRequest', sparql('', """  FILTER NOT EXISTS { $this pm:inRoadmap ?rm . ?rm pm:roadmapKind "SKL" . $this pm:wave ?w ; pm:owner ?o }""", 'RM-02: an SKL update request is not on the SKL roadmap with a wave and an owner.')))
    S['RM-03'] = node('RM-03', 'sh:targetClass pm:RoadmapItem', sparql('', """  FILTER NOT EXISTS { $this pm:fulfils ?x }""", 'RM-03: a roadmap item fulfils no specification element.', 'sh:Warning'), sev='sh:Warning')
    S['RM-04'] = node('RM-04', 'sh:targetClass pm:RoadmapItem', sparql('?value', """  { $this pm:wave ?w ; pm:dependsOn ?value . ?value pm:wave ?w2 . FILTER (?w < ?w2) }
  UNION
  { $this pm:wave ?w ; pm:inRoadmap ?rm ; pm:fulfils ?x . ?rm pm:roadmapKind "Registry" .
    ?value pm:fulfils ?x ; pm:inRoadmap ?rm2 ; pm:wave ?w2 . ?rm2 pm:roadmapKind ?k . FILTER (?k IN ("SSOT", "SKL") && ?w < ?w2) }""", 'RM-04: the item is scheduled before an item it depends on.', 'sh:Warning'), sev='sh:Warning')
    assert set(S) == {r[0] for r in RULES}, set(S) ^ {r[0] for r in RULES}
    return S

def shape_names(s): return [l.split(' ')[0] for l in s.split('\n') if l.startswith('linsh:')]

def ttl():
    S = shapes()
    out = [HEADER, PFX, f"""<https://www.insperity.com/ssot/lineage/> a owl:Ontology ;
  rdfs:label "SSOT lineage rules for the REG, by level" ;
  owl:versionInfo "{VERSION}" ; dcterms:created "{DATE}"^^xsd:date ;
  dcterms:description "Rules, constraints and measures that check the three REG levels (desired outcomes, requirements, specifications), the mappings within and between them, lineage back to strategy and policy and forward to the execution roadmaps. {STATUS}. Supersedes LIN 0.1.0 (CHG-002)." .

lin:LineageRule a owl:Class ; rdfs:label "Lineage rule"@en ;
  skos:definition "An SSOT item that states a link the REG must have, at one level or across levels, and the shape that checks it."@en .
lin:LineageMeasure a owl:Class ; rdfs:label "Lineage measure"@en ;
  skos:definition "An SSOT calculation over REG lineage, recorded with the graph and rule-set version it was computed on."@en .
lin:effect a owl:DatatypeProperty ; rdfs:label "effect"@en ;
  skos:definition "Blocks (the write or the next baseline), Blocks the baseline (at freeze only) or Advisory."@en .
lin:level a owl:DatatypeProperty ; rdfs:label "level"@en ;
  skos:definition "Outcome level, Requirement level, Specification level, Across levels or Execution roadmap."@en .
lin:checkedBy a owl:ObjectProperty ; rdfs:label "checked by"@en ; rdfs:range sh:NodeShape .
lin:fix a owl:DatatypeProperty ; rdfs:label "how to fix"@en .
lin:ruleSet a owl:DatatypeProperty ; rdfs:label "rule set"@en .
lin:replaces a owl:DatatypeProperty ; rdfs:label "replaces"@en ; skos:definition "The LIN 0.1.0 rule this rule takes over."@en .
"""]
    for (rid, name, level, eff, text, logic, fix, repl, comps) in RULES:
        rp = ''.join(f' lin:replaces "{x}" ;' for x in repl)
        out.append(f"""lin:{rid} a lin:LineageRule ;
  dcterms:identifier "{rid}" ; rdfs:label {lit(name)}@en ; owl:versionInfo "{VERSION}" ; lin:ruleSet "{RULESET}" ;{rp}
  ssotv:id "{rid}" ; ssotv:dom "Requirements Lineage" ; ssotv:sub {lit(LEVEL_LABEL[level])} ; ssotv:name {lit(name)} ;
  ssotv:type {lit('Policy constraint' if rid in ('LO-05', 'LR-03') else 'Structural constraint (SHACL)')} ; ssotv:src {lit(SRC)} ; ssotv:jur "Enterprise" ;
  ssotv:trig {lit('At baseline freeze' if eff == 'baseline' else 'On every write to a REG working graph, and at baseline freeze')} ;
  ssotv:logic {lit(logic)} ; ssotv:prec {lit(EFFECT_LABEL[eff])} ; ssotv:life "Design-Time" ;
  ssotv:holon "L3 Gateway Holon (RDSG)" ; ssotv:doc "REA 2.0" ; ssotv:notes {lit(text)} ;
  ssotv:comps {lit(';'.join(comps))} ; ssotv:use "Pinned in graph/reg/ssot-snapshot; run by check-lineage; shown by level in the RE Workbench" ;
  ssotv:st {lit(STATUS)} ;
  lin:effect {lit(EFFECT_LABEL[eff])} ; lin:level {lit(LEVEL_LABEL[level])} ; lin:fix {lit(fix)} ;
  lin:checkedBy {' , '.join(shape_names(S[rid]))} .
""")
    for (mid, name, level, formula, target) in MEASURES:
        old = [k for k, v in SUPERSEDED_MEASURES.items() if v == mid]
        rp = ''.join(f' lin:replaces "{x}" ;' for x in old)
        out.append(f"""lin:{mid} a lin:LineageMeasure ;
  dcterms:identifier "{mid}" ; rdfs:label {lit(name)}@en ; owl:versionInfo "{VERSION}" ; lin:ruleSet "{RULESET}" ;{rp}
  ssotv:id "{mid}" ; ssotv:dom "Requirements Lineage" ; ssotv:sub "Measures" ; ssotv:name {lit(name)} ; ssotv:type "Calculation" ;
  ssotv:src {lit(SRC)} ; ssotv:logic {lit(formula)} ; ssotv:notes {lit(target)} ; ssotv:life "Design-Time" ;
  ssotv:holon "L3 Gateway Holon (RDSG)" ; ssotv:comps "compute-lineage-measures" ; ssotv:st {lit(STATUS)} ;
  lin:level {lit(LEVEL_LABEL[level])} .
""")
    out.append('########## Shapes ##########\nlinsh:prefixes a owl:Ontology ;\n  sh:declare ' + ' ,\n             '.join(
        f'[ sh:prefix "{k}" ; sh:namespace "{v}"^^xsd:anyURI ]' for k, v in list(NS.items()) + [('dcterms', 'http://purl.org/dc/terms/')]) + ' .\n')
    for rid, s in S.items():
        out.append(s + '\n')
    return '\n'.join(out)

def rows():
    R = []
    for (rid, name, level, eff, text, logic, fix, repl, comps) in RULES:
        R.append(dict(id=rid, dom='Requirements Lineage', sub=LEVEL_LABEL[level], name=name,
                      type='Policy constraint' if rid in ('LO-05', 'LR-03') else 'Structural constraint (SHACL)', src=SRC, jur='Enterprise',
                      trig='At baseline freeze' if eff == 'baseline' else 'On every write to a REG working graph, and at baseline freeze',
                      logic=logic, prec=EFFECT_LABEL[eff], life='Design-Time', holon='L3 Gateway Holon (RDSG)', doc='REA 2.0', notes=text, fn='',
                      comps=';'.join(comps), use='Pinned in graph/reg/ssot-snapshot; run by check-lineage; shown by level in the RE Workbench',
                      rel=';'.join(repl), st=STATUS))
    for (mid, name, level, formula, target) in MEASURES:
        R.append(dict(id=mid, dom='Requirements Lineage', sub='Measures', name=name, type='Calculation', src=SRC, jur='Enterprise',
                      trig='At each baseline and on request', logic=formula, prec='N/A', life='Design-Time', holon='L3 Gateway Holon (RDSG)', doc='REA 2.0',
                      notes=target, fn='', comps='compute-lineage-measures', use='Recorded with the graph and rule-set version',
                      rel=';'.join(k for k, v in SUPERSEDED_MEASURES.items() if v == mid), st=STATUS))
    return {'format': 'ke-ssot-rules-map-rows', 'ruleSet': RULESET, 'status': STATUS, 'date': DATE,
            'note': 'Rows for the SSOT Rules, Logic & Calcs registry (KE Governance), in the Rules Map field order. rel lists the LIN 0.1.0 items each row replaces. Add them only after the Governance Architecture is versioned and CHG-003 is approved.',
            'keys': ['id', 'dom', 'sub', 'name', 'type', 'src', 'jur', 'trig', 'logic', 'prec', 'life', 'holon', 'doc', 'notes', 'fn', 'comps', 'use', 'rel', 'st'], 'rows': R}

def supersession():
    old = {}
    for r in RULES:
        for x in r[7]: old.setdefault(x, []).append(r[0])
    return {'from': 'LIN 0.1.0 (CHG-002)', 'to': RULESET + ' (CHG-003)', 'rules': {k: old[k] for k in sorted(old)},
            'measures': SUPERSEDED_MEASURES, 'new': [r[0] for r in RULES if not r[7]]}

def registry():
    return {'format': 'ke-registry-delta', 'group': 'ss-reg', 'ruleSet': RULESET, 'status': STATUS, 'date': DATE,
            'note': 'Changes to the seven ss-reg entries proposed in CHG-002, and three new entries. Nothing is added to the Semantic Services registry until the Governance Architecture and REA 2.0 are versioned.',
            'entries': [dict(action=a, id=e, runtime=t, reg_service=s, change=c) for a, e, t, s, c in REGISTRY]}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'ssot-lineage-rules-{VERSION}.ttl'), 'w').write(ttl())
    for name, obj in [(f'rules-map-rows-LIN-{VERSION}.json', rows()), (f'supersession-LIN-0.1.0-to-{VERSION}.json', supersession()), (f'registry-delta-ss-reg-{VERSION}.json', registry())]:
        json.dump(obj, open(os.path.join(OUT, name), 'w'), indent=1, ensure_ascii=False)
    print('ok', len(RULES), 'rules', len(MEASURES), 'measures', len(REGISTRY), 'registry changes')

def readme():
    L = [f'# CHG-003 · Three-level requirements model and lineage rules by level ({RULESET}, proposed)', '',
         f'*{STATUS} · {DATE} · supersedes CHG-002 (LIN 0.1.0), which was never adopted.*', '',
         'Defines the requirements model as three levels, **desired outcomes > requirements (features and sub-features) > specifications (SysML v2)**, '
         'with mappings within and between the levels, lineage back to strategy and policy (regulations, standards, guidelines) and forward to the '
         'execution roadmaps for the SSOT, SKL updates and the Semantic Services registry (agents and microservices). The checks are grouped by level. '
         'The architecture is Requirements Engineering Architecture 2.0, section 12.', '',
         '## The levels', '', '| Level | Holds | Mappings within | Link to the level above | Owner |', '|---|---|---|---|---|']
    L += [f'| {lab} | {holds} | {within} | {up} | {own} |' for k, lab, holds, within, up, own, tool in LEVELS]
    L += ['', '| Context | Holds | Links | Owner |', '|---|---|---|---|'] + [f'| {lab} | {holds} | {links} | {own} |' for k, lab, holds, links, own in CONTEXT]
    L += ['', '## Rules by level', '', 'Rule IDs name the level: **LO** outcome, **LR** requirement, **LS** specification, **LX** across levels and at release, **RM** execution roadmap. '
          '**Blocks** stops the write or the next baseline; **Blocks the baseline** stops a freeze; **Advisory** must be accepted or acted on before a baseline.', '']
    for lv in ['outcome', 'requirement', 'specification', 'cross', 'roadmap']:
        L += [f'### {LEVEL_LABEL[lv]}', '', '| ID | Rule | Effect | Replaces |', '|---|---|---|---|']
        L += [f'| {r[0]} | **{r[1]}.** {r[4]} | {EFFECT_LABEL[r[3]]} | {", ".join(r[7]) or "new"} |' for r in RULES if r[2] == lv] + ['']
    L += ['### Measures', '', '| ID | Measure | Level | Formula | Target |', '|---|---|---|---|---|']
    L += [f'| {m[0]} | {m[1]} | {LEVEL_LABEL[m[2]]} | {m[3]} | {m[4]} |' for m in MEASURES]
    L += ['', '## REG terms the rules use', '', 'Proposed in REA 2.0 section 6.7; added to the REG ontology with RE Workbench 2.0.', '', '| Term | Kind | Meaning |', '|---|---|---|']
    L += [f'| `{t}` | {k} | {m} |' for t, k, m in TERMS]
    L += ['', '## Registry changes (group ss-reg)', '', '| Change | Entry | Runtime | REG service | What changes |', '|---|---|---|---|---|']
    L += [f'| {a} | `{e}` | {t} | {s} | {c} |' for a, e, t, s, c in REGISTRY]
    L += ['', '## Files', '', '| File | What it is |', '|---|---|',
          '| `levels_spec.py` | The single source: levels, context, terms, rules, measures, registry changes. Edit this, then regenerate |',
          '| `gen.py` | Writes every file below from the spec |',
          '| `gen_js.py` | Writes `assets/re-lineage-rules.js` for RE Workbench 2.0 from the same spec, so the workbench checks and the shapes stay one rule set: `python3 gen_js.py "<RE Workbench>/assets/re-lineage-rules.js"` |',
          f'| `ssot-lineage-rules-{VERSION}.ttl` | The rules and measures as SSOT items with Rules Map fields (`ssotv:`), `lin:replaces` for the LIN 0.1.0 IDs, and the SHACL shapes that check them |',
          f'| `rules-map-rows-LIN-{VERSION}.json` | The same rows for the SSOT Rules, Logic & Calcs registry (KE Governance) |',
          f'| `supersession-LIN-0.1.0-to-{VERSION}.json` | Which new rule takes over each LIN 0.1.0 rule and measure |',
          f'| `registry-delta-ss-reg-{VERSION}.json` | Changes to the ss-reg registry entries proposed in CHG-002, and three new entries |',
          '| `test_shapes.py` | A clean three-level chain raises nothing; each of the 33 seeded defects raises its own rule |', '',
          '## Regenerate and test', '', '```', 'python3 gen.py .', f'python3 test_shapes.py ssot-lineage-rules-{VERSION}.ttl', '```', '',
          'The shapes use SPARQL constraints without VALUES, MINUS or SERVICE, as SHACL requires, and pass pySHACL 0.40.', '',
          '## To adopt after approval', '', 'In the change order: Governance Architecture first, then the SSOT, then the architectures, then the registry and the workbench.', '',
          '1. Version the Governance Architecture and the SSOT Catalog to carry lineage rules by level (REA 2.0 decision RE-D14).',
          f'2. Add the rows in `rules-map-rows-LIN-{VERSION}.json` to the SSOT Rules, Logic & Calcs registry and load the Turtle into the SSOT graph. Do not load LIN 0.1.0.',
          '3. Approve Requirements Engineering Architecture 2.0.',
          '4. Apply the registry delta to the Semantic Services registry (group ss-reg).',
          '5. Build RE Workbench 2.0 to REA 2.0: REG ontology 2.0 with the section 6.7 terms, the sidebar regrouped as Outcomes, Requirements, Specifications and Execution roadmap, Feature Authoring, mapping editors per level, strategy and policy pins, and the execution roadmap view.',
          '6. Pin the rule set in the REG SSOT snapshot; baselines then record LIN 0.2.0.']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    open(os.path.join(OUT, 'README.md'), 'w').write(readme())
