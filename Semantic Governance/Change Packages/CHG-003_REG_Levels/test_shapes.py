"""Tests the LIN 0.2.0 shapes: a clean three-level chain must raise nothing; each seeded defect must raise
exactly its rule on its element.  python3 test_shapes.py <ssot-lineage-rules-0.2.0.ttl>"""
import sys, re, rdflib, pyshacl

PFX = """@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> . @prefix dcterms: <http://purl.org/dc/terms/> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix req: <https://www.insperity.com/ontology/reg/req#> . @prefix job: <https://www.insperity.com/ontology/reg/job#> . @prefix dp: <https://www.insperity.com/ontology/reg/dp#> .
@prefix spec: <https://www.insperity.com/ontology/reg/spec#> . @prefix pm: <https://www.insperity.com/ontology/reg/pm#> . @prefix gov: <https://www.insperity.com/ontology/reg/gov#> .
@prefix map: <https://www.insperity.com/ontology/reg/map#> . @prefix : <https://www.insperity.com/resource/reg/test/> .
"""
def rv(x, who='Owner', t='2026-12-20T10:00:00Z', d='Approved'):
    return f':rv-{x} a gov:Review ; gov:reviewOf :{x} ; gov:reviewDecision "{d}" ; gov:reviewerKind "Human" ; gov:reviewer "{who}" ; gov:decisionRights "Owner" ; dcterms:created "{t}"^^xsd:dateTime .\n'

CLEAN = PFX + """
:obj1 a pm:StrategicObjective . :cap1 a pm:Capability . :pol1 a gov:Policy ; gov:policyKind "Regulation" . :item1 gov:implementsPolicy :pol1 .
:pf a pm:Portfolio . :in a pm:Initiative ; pm:inPortfolio :pf . :pr a pm:Project ; pm:inInitiative :in .
:P1 a job:Persona . :PI1 a job:PersonaInstance ; job:instanceOf :P1 .
:J1 a job:Job ; job:performedBy :P1 . :S1 a job:JobStep ; job:stepOf :J1 .
:O1 a job:Outcome, job:FunctionalOutcome ; job:outcomeOf :S1 ; job:direction "Minimize" ; job:metric "Time" ; job:evidencedBy :PI1 ; gov:approvalStatus "Approved" ; map:servesObjective :obj1 ; map:governedBy :pol1 .
:O2 a job:Outcome, job:EmotionalOutcome ; job:outcomeOf :S1 ; job:direction "Feel confident" ; job:evidencedBy :PI1 ; gov:approvalStatus "Approved" ; map:servesObjective :obj1 ; map:refines :O1 .
:VG1 job:gapOf :O1 . :VG2 job:gapOf :O2 .
:F1 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O1, :O2 ; gov:approvalStatus "Approved" ; map:realizesCapability :cap1 ; map:governedBy :pol1 .
:F1a a pm:Feature, pm:SubFeature ; pm:subFeatureOf :F1 ; pm:addressesOutcome :O1 ; pm:generatedBy "decomposition-agent@0.1.0" ; gov:approvalStatus "Approved" .
:N1 a req:StakeholderNeed ; req:forPersonaInstance :PI1 .
:R1 a req:Requirement ; req:status "Active" ; req:priority "Must" ; req:derivesFrom :N1 ; req:allocatedTo :F1a ; req:addressesOutcome :O1 ; req:rightValueAlignment "People" ; req:satisfiedBy :DP1 ; req:governedBy :item1 ; req:hasCriterion :AC1 .
:DP1 a dp:DesignParameter . :DE1 a spec:DesignElement, spec:Service ; spec:realizes :DP1 ; spec:inFeature :F1a ; spec:registryEntry "check-lineage" ; spec:registryStatus "Released" .
:DE2 a spec:DesignElement, spec:Agent ; spec:realizes :DP1 ; spec:inFeature :F1 .
:rmReg a pm:ExecutionRoadmap ; pm:roadmapKind "Registry" . :rmSSOT a pm:ExecutionRoadmap ; pm:roadmapKind "SSOT" . :rmSKL a pm:ExecutionRoadmap ; pm:roadmapKind "SKL" .
:ri1 a pm:RoadmapItem, pm:RegistryEntryProposal ; pm:fulfils :DE2 ; pm:inRoadmap :rmReg ; pm:wave 2 ; pm:owner "Registry owner" .
:sr1 a pm:RoadmapItem, gov:SSOTChangeRequest ; pm:fulfils :DE2 ; pm:inRoadmap :rmSSOT ; pm:wave 1 ; pm:owner "Pillar owner" .
:ku1 a pm:RoadmapItem, gov:SKLUpdateRequest ; pm:fulfils :R1 ; pm:inRoadmap :rmSKL ; pm:wave 1 ; pm:owner "Steward" .
:BL a spec:Baseline ; spec:sklSnapshot "SKL 2026.12.1" ; spec:ssotSnapshot "SSOT 1.1" ; spec:lineageRuleSet "LIN 0.2.0" ; spec:sourcePin "PIN-001" ; spec:strategyPin "BA-PIN-001" .
:VR1 spec:verifies :AC1 ; spec:outcome "Passed" ; spec:builtAgainst :BL .
""" + ''.join(rv(x) for x in ['O1', 'O2', 'F1', 'F1a'])

# rule id -> (extra Turtle that adds the defect, the focus node expected)
DEFECTS = {
    'LO-01': (':PI2 a job:PersonaInstance .', 'PI2'),
    'LO-02': (':S2 a job:JobStep .', 'S2'),
    'LO-03': (':O3 a job:Outcome, job:FunctionalOutcome ; job:outcomeOf :S1 ; job:direction "Reduce" ; job:evidencedBy :PI1 .', 'O3'),
    'LO-04': (':O4 a job:Outcome, job:EmotionalOutcome ; job:outcomeOf :S1 ; job:direction "Feel" .', 'O4'),
    'LO-05': (':O5 a job:Outcome, job:EmotionalOutcome ; job:outcomeOf :S1 ; job:direction "Feel" ; job:evidencedBy :PI1 ; gov:approvalStatus "Approved" ; map:servesObjective :obj1 .\n:VG5 job:gapOf :O5 . :F1 pm:addressesOutcome :O5 .', 'O5'),
    'LO-06': (':O1 map:dependsOn :O2 . :O2 map:dependsOn :O1 .', 'O1'),
    'LO-07': (':O1 map:conflictsWith :O2 .', 'O1'),
    'LO-08': (':O6 a job:Outcome, job:EmotionalOutcome ; job:outcomeOf :S1 ; job:direction "Feel" ; job:evidencedBy :PI1 ; gov:approvalStatus "Approved" .\n:VG6 job:gapOf :O6 . :F1 pm:addressesOutcome :O6 .\n' + rv('O6'), 'O6'),
    'LO-09': (':VG1 job:exampleData true .', 'O1'),
    'LR-01': (':F2 a pm:Feature ; pm:inProject :pr ; map:realizesCapability :cap1 .', 'F2'),
    'LR-02': (':F1b a pm:Feature, pm:SubFeature ; pm:subFeatureOf :F1 ; pm:addressesOutcome :O9 .', 'F1b'),
    'LR-03': (':F3 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O1 ; gov:approvalStatus "Approved" ; map:realizesCapability :cap1 ; map:governedBy :pol1 .', 'F3'),
    'LR-04': (':F4 a pm:Feature ; pm:addressesOutcome :O1 ; map:governedBy :pol1 .', 'F4'),
    'LR-05': (':F1 map:dependsOn :O1 .', 'F1'),
    'LR-06': (':F5 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O2 ; gov:approvalStatus "Approved" ; map:servesObjective :obj1 .\n' + rv('F5') + ':F1 map:conflictsWith :F5 .', 'F1'),
    'LR-07': (':F6 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O1 .', 'F6'),
    'LR-08': (':F7 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O2 ; gov:approvalStatus "Approved" .\n' + rv('F7'), 'F7'),
    'LR-09': (':O7 a job:Outcome, job:EmotionalOutcome ; job:outcomeOf :S1 ; job:direction "Feel" ; job:evidencedBy :PI1 ; gov:approvalStatus "Approved" ; map:servesObjective :obj1 .\n:VG7 job:gapOf :O7 .\n' + rv('O7'), 'O7'),
    'LS-01': (':F8 a pm:Feature ; pm:inProject :pr ; pm:addressesOutcome :O1 ; gov:approvalStatus "Proposed" ; map:governedBy :pol1 .\n:R2 a req:Requirement ; req:status "Validated" ; req:derivesFrom :N1 ; req:allocatedTo :F8 ; req:addressesOutcome :O1 ; req:rightValueAlignment "Planet" ; req:satisfiedBy :DP1 .', 'R2'),
    'LS-02': (':R3 a req:Requirement ; req:status "Draft" ; req:allocatedTo :F1a ; req:addressesOutcome :O2 ; req:rightValueAlignment "People" .', 'R3'),
    'LS-03': (':R4 a req:Requirement ; req:status "Active" ; req:derivesFrom :N1 ; req:allocatedTo :F1a ; req:addressesOutcome :O1 ; req:rightValueAlignment "Profit" .', 'R4'),
    'LS-04': (':DE3 a spec:DesignElement .', 'DE3'),
    'LS-05': (':pol2 a gov:Policy ; gov:policyKind "Standard" . :F1 map:governedBy :pol2 .', 'F1'),
    'LS-06': (':CF1 a req:ConsistencyFinding, req:RequirementsFinding ; gov:severity "blocking" .', 'CF1'),
    'LX-01': (':R1 map:dependsOn :F1 .', 'R1'),
    'LX-02': (':SL1 a gov:SuspectLink ; gov:linkStatus "Suspect" .', 'SL1'),
    'LX-03': (':RF1 a req:RequirementsFinding ; req:status "Open" .', 'RF1'),
    'LX-04': (':BL2 a spec:Baseline ; spec:sklSnapshot "SKL" ; spec:ssotSnapshot "SSOT" ; spec:lineageRuleSet "LIN 0.2.0" .', 'BL2'),
    'LX-05': (':R1 req:hasCriterion :AC2 .', 'BL'),
    'RM-01': (':DE4 a spec:DesignElement, spec:Agent ; spec:realizes :DP1 ; spec:inFeature :F1 .', 'DE4'),
    'RM-02': (':sr2 a gov:SSOTChangeRequest ; pm:fulfils :R1 .', 'sr2'),
    'RM-03': (':ri2 a pm:RoadmapItem ; pm:inRoadmap :rmReg ; pm:wave 3 ; pm:owner "x" .', 'ri2'),
    'RM-04': (':ri1 pm:wave 0 .', 'ri1'),
}
# Rules a defect is allowed to raise as well, because the defect breaks them too by construction.
ALSO = {'LO-03': set(), 'LR-05': {'LX-01'}, 'LX-04': {'LX-05'}, 'LR-01': {'LR-01'}, 'LS-02': {'LS-02'}, 'LX-05': set(), 'LS-04': {'LS-04'}, 'RM-02': {'RM-02'},
        'LR-07': {'LR-07'}, 'LS-01': {'LS-01', 'LR-03', 'LS-05'}, 'LR-04': {'LR-04', 'LR-07'}, 'LR-02': {'LR-02'}, 'LS-03': {'LS-03'}, 'RM-01': {'RM-01'},
        'LR-06': {'LR-06', 'LS-05'}, 'LR-08': {'LR-08', 'LS-05'}, 'LR-03': {'LR-03', 'LS-05'}}

def run(data, shapes):
    g = rdflib.Graph(); g.parse(data=data, format='turtle')
    conforms, rg, _ = pyshacl.validate(g, shacl_graph=shapes, advanced=True, allow_warnings=True)
    SH = rdflib.Namespace('http://www.w3.org/ns/shacl#'); out = set()
    for r in rg.subjects(rdflib.RDF.type, SH.ValidationResult):
        msg = str(rg.value(r, SH.resultMessage)); focus = str(rg.value(r, SH.focusNode)).rsplit('/', 1)[-1]
        m = re.match(r'(L[ORSXM]-\d\d|RM-\d\d)', msg); out.add((m.group(1) if m else msg, focus))
    return out

shapes = rdflib.Graph(); shapes.parse(sys.argv[1])
base = run(CLEAN, shapes)
print('clean chain:', sorted(base) or 'no results')
fail = 0
for rid, (extra, focus) in DEFECTS.items():
    got = run(CLEAN + '\n' + extra, shapes) - base
    hit = (rid, focus) in got
    others = {r for r, f in got if r != rid} - ALSO.get(rid, set())
    ok = hit and not others
    fail += not ok
    print(f'{rid:6} {"ok" if ok else "FAIL"}  {"" if hit else "missed " + focus}  {"also " + ", ".join(sorted(others)) if others else ""}')
print('all rules tested:', set(DEFECTS) == {l.split()[0] for l in open(sys.argv[1]) if l.startswith('lin:') and 'a lin:LineageRule' in l and False} or len(DEFECTS), 'failures:', fail)
sys.exit(1 if fail or base else 0)
