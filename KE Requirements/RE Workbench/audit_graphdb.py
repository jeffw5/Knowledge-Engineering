#!/usr/bin/env python3
"""Requirements lineage triple audit (REA 1.2 §12).

Counts, stage by stage, the artifacts of the end-to-end requirements flow that are held as triples in
GraphDB, in the four repositories they live in (REA 2.1 §12.11):

  value-kb                Customer 360 model and reference data: persona types and job, step and outcome templates
  instances-customer-360  Customer 360 instance data: interviews, persona instances, profiles, parties, jobs,
                          steps, outcomes, SME outcome reviews, Job Study runs, demand requests
  instances-requirements  REG level records, one record graph each: strategy, portfolio, personas, jobs, steps,
                          outcomes, scores and demand requests pinned from Customer 360; features, sub-features,
                          needs, specifications, design records
  reg                     REG ontology and governance records: pins, policies, reviews, roadmaps, check runs and
                          findings, baselines and their generated outputs, verification, suspect links, changes

RE Workbench 1.10.0 writes the REG under https://www.insperity.com/ (graphs graph/reg/…, terms
ontology/reg/…); a REG under the old placeholder http://example.org/reg/ is still recognized and flagged.

and checks the links between them that lineage needs. Nothing is written.

  python3 audit_graphdb.py                       # GraphDB at http://localhost:7200
  GRAPHDB_URL=http://host:7200 KE_REPO=value-kb C360_REPO=instances-customer-360 INST_REPO=instances-requirements REG_REPO=reg python3 audit_graphdb.py
  python3 audit_graphdb.py --files a.ttl b.trig  # audit files instead (testing; needs rdflib)
  python3 audit_graphdb.py --md report.md        # also write the report as Markdown
"""
import argparse, json, os, sys, urllib.parse, urllib.request

KE = 'https://www.insperity.com/'
J, AI, DP, ORV = KE + 'ontology/jobs-to-be-done/', KE + 'ontology/appreciative-inquiry/', KE + 'ontology/demand-planning/', KE + 'ontology/outcome-review/'
RDF_TYPE = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type'


class GraphDB:
    def __init__(self, url, repo):
        self.ep, self.repo = url.rstrip('/') + '/repositories/' + urllib.parse.quote(repo), repo

    def select(self, q):
        data = urllib.parse.urlencode({'query': q, 'infer': 'false'}).encode()
        req = urllib.request.Request(self.ep, data=data, headers={'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded'})
        with urllib.request.urlopen(req, timeout=60) as r:
            j = json.load(r)
        return [{k: v['value'] for k, v in b.items()} for b in j['results']['bindings']]


class Files:
    def __init__(self, paths):
        import rdflib
        self.ds, self.repo = rdflib.Dataset(), 'files'
        for p in paths:
            fmt = 'trig' if p.endswith('.trig') else 'nquads' if p.endswith('.nq') else 'turtle'
            if fmt == 'turtle':
                self.ds.graph(rdflib.URIRef('file:' + os.path.basename(p))).parse(p, format='turtle')
            else:
                self.ds.parse(p, format=fmt)

    def select(self, q):
        return [{str(k): str(v) for k, v in r.asdict().items()} for r in self.ds.query(q)]


def count(db, cls, where=''):
    q = f'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {{ GRAPH ?g {{ ?s <{RDF_TYPE}> <{cls}> {where} }} }}'
    try:
        r = db.select(q)
        return int(float(r[0]['n'])) if r else 0
    except Exception as e:
        return f'error: {e}'


def reg_base(db):
    """Returns (base, graphs, layout): layout 'current' (graph/reg/…) or 'legacy' (<base>reg/…, before 1.10.0)."""
    try:
        rows = db.select('SELECT DISTINCT ?g WHERE { GRAPH ?g { ?s ?p ?o } }')
    except Exception as e:
        return None, str(e), None
    gs = [x['g'] for x in rows]
    for g in gs:
        for tail in ('graph/reg/lifecycle', 'graph/reg/governance', 'graph/reg/requirements'):
            if g.endswith(tail):
                return g[:-len(tail)], gs, 'current'
    for g in gs:
        if g.endswith('reg/lifecycle') or g.endswith('reg/requirements'):
            return g.rsplit('reg/', 1)[0], gs, 'legacy'
    return None, gs, None


def predicates_like(db, words):
    flt = ' || '.join(f'CONTAINS(LCASE(STR(?p)), "{w}")' for w in words)
    try:
        return [r['p'] for r in db.select(f'SELECT DISTINCT ?p WHERE {{ GRAPH ?g {{ ?s ?p ?o }} FILTER({flt}) }} LIMIT 20')]
    except Exception:
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--files', nargs='*'); ap.add_argument('--md')
    a = ap.parse_args()
    url = os.environ.get('GRAPHDB_URL', 'http://localhost:7200')
    if a.files:
        ke = reg = inst = c360 = Files(a.files)
    else:
        ke, reg = GraphDB(url, os.environ.get('KE_REPO', 'value-kb')), GraphDB(url, os.environ.get('REG_REPO', 'reg'))
        inst, c360 = GraphDB(url, os.environ.get('INST_REPO', 'instances-requirements')), GraphDB(url, os.environ.get('C360_REPO', 'instances-customer-360'))
    B, graphs, layout = reg_base(reg)
    if isinstance(graphs, str):
        print('REG repository not reachable:', graphs)
    O = (B + 'ont/') if layout == 'legacy' else (B or KE) + 'ontology/reg/'
    req, job, dp_, spec, pm, gov, mp = O + 'req#', O + 'job#', O + 'dp#', O + 'spec#', O + 'pm#', O + 'gov#', O + 'map#'

    rows = []  # stage, artifact, repo, count, note
    def add(stage, art, db, cls, where='', note=''):
        rows.append((stage, art, db.repo, count(db, cls, where), note))
    def gap(stage, art, note):
        rows.append((stage, art, '—', 'not triples', note))

    add('0 Strategy and policy', 'Strategic objective pinned from the Business Architecture (REG)', inst, pm + 'StrategicObjective', note='REA 2.0 §12.3')
    add('0 Strategy and policy', 'Capability pinned from the Business Architecture (REG)', inst, pm + 'Capability')
    add('0 Strategy and policy', 'Policy (REG)', reg, gov + 'Policy')
    add('0 Strategy and policy', 'of which with a policy kind', reg, gov + 'Policy', f'; <{gov}policyKind> ?k')
    add('0 Strategy and policy', 'Outcome that serves an objective', inst, job + 'Outcome', f'; <{mp}servesObjective> ?o')
    add('0 Strategy and policy', 'Feature that realizes a capability or serves an objective', inst, pm + 'Feature', f'. {{ ?s <{mp}realizesCapability> ?c }} UNION {{ ?s <{mp}servesObjective> ?c }}')
    add('1 Persona instance', 'Client persona type (Customer 360 model)', ke, J + 'client-persona')
    add('1 Persona instance', 'Persona instance (Customer 360)', c360, KE + 'ontology/domain-persona-registry/persona-instance')
    add('1 Persona instance', 'Persona profile (Customer 360)', c360, KE + 'ontology/domain-persona-registry/persona-profile')
    add('1 Persona instance', 'VOC interview (Customer 360)', c360, AI + 'voice-of-the-customer-interview')
    add('1 Persona instance', 'Persona model pinned in the REG', inst, job + 'Persona')
    add('1 Persona instance', 'Persona instance pinned in the REG', inst, job + 'PersonaInstance')
    add('1 Persona instance', 'Interview (evidence)', c360, AI + 'persona-interview')
    add('2 Job and steps', 'Core functional job', ke, J + 'core-functional-job')
    add('2 Job and steps', 'Emotional job', ke, J + 'emotional-job')
    add('2 Job and steps', 'Job map step', ke, J + 'job-map-step')
    add('2 Job and steps', 'Job pinned in the REG', inst, job + 'Job')
    add('2 Job and steps', 'Job step pinned in the REG', inst, job + 'JobStep')
    add('3 Desired outcomes', 'Desired outcome (Customer 360)', ke, J + 'desired-outcome')
    add('3 Desired outcomes', 'Outcome pinned in the REG', inst, job + 'Outcome')
    add('3 Desired outcomes', 'Functional outcome (REG)', inst, job + 'FunctionalOutcome')
    add('3 Desired outcomes', 'Emotional outcome (REG)', inst, job + 'EmotionalOutcome')
    add('3 Desired outcomes', 'Mapping between outcomes (refines, depends on, conflicts with, contributes to)', inst, job + 'Outcome', f'. {{ ?s <{mp}refines> ?x }} UNION {{ ?s <{mp}dependsOn> ?x }} UNION {{ ?s <{mp}conflictsWith> ?x }} UNION {{ ?s <{mp}contributesTo> ?x }}')
    add('3 Value gap', 'Opportunity score per outcome and segment (REG)', inst, job + 'OpportunityScore', note='pinned from the Job Study by Customer 360 Pin')
    add('3 Value gap', 'Value gap and playbook action per outcome (REG)', inst, job + 'ValueGap')
    ex = count(inst, job + 'ValueGap', f'; <{job}exampleData> true')
    if isinstance(ex, int) and ex: rows.append(('3 Value gap', 'of which Job Study example data', inst.repo, ex, 'load real results in the Job Study and pin again'))
    add('4 Outcome review', 'SME item review (Customer 360)', c360, ORV + 'item-review')
    add('4 Outcome review', 'Final review decision (Customer 360)', c360, ORV + 'review-decision')
    add('4 Outcome review', 'Review in the REG (outcomes and features)', reg, gov + 'Review')
    add('5 Features', 'Demand request (Customer 360)', c360, DP + 'demand-request')
    add('5 Features', 'Demand request pinned in the REG', inst, pm + 'DemandRequest')
    add('5 Features', 'Feature (REG)', inst, pm + 'Feature')
    add('5 Features', 'Sub-feature (REG)', inst, pm + 'SubFeature')
    add('5 Features', 'Portfolio, initiative, project (REG)', inst, pm + 'Project')
    add('5 Features', 'Mapping between features (depends on, conflicts with, contributes to)', inst, pm + 'Feature', f'. {{ ?s <{mp}dependsOn> ?x }} UNION {{ ?s <{mp}conflictsWith> ?x }} UNION {{ ?s <{mp}contributesTo> ?x }}')
    add('6 Requirements', 'Stakeholder need', inst, req + 'StakeholderNeed')
    add('6 Requirements', 'Requirement', inst, req + 'Requirement')
    add('6 Requirements', 'Acceptance criterion', inst, req + 'AcceptanceCriterion')
    add('6 Requirements', 'UCA constraint', inst, req + 'UCAConstraint')
    add('7 Specification', 'Design parameter', inst, dp_ + 'DesignParameter')
    add('7 Specification', 'Design element', inst, spec + 'DesignElement')
    add('7 Specification', 'Interface', inst, spec + 'Interface')
    fmt = lambda f: f'; <{spec}format> "{f}"'
    add('7 Specification', 'SysML v2 text stored with its baseline', reg, spec + 'GeneratedArtifact', fmt('SysML v2 text'))
    add('8 Consistency', 'Check run (consistency and lineage)', reg, gov + 'CheckRun')
    add('8 Consistency', 'Consistency finding of the latest run', reg, req + 'ConsistencyFinding', note='zero is right when the model passes every check')
    add('8 Consistency', 'Lineage finding of the latest run', reg, gov + 'LineageFinding', note='zero is right when the model passes every lineage rule')
    add('8 Consistency', 'Requirements finding (all kinds)', reg, req + 'RequirementsFinding')
    add('8 Consistency', 'Finding disposition', reg, gov + 'Disposition')
    add('9 Baseline', 'Baseline', reg, spec + 'Baseline')
    add('9 Baseline', 'Readable specification stored with its baseline', reg, spec + 'GeneratedArtifact', fmt('Readable specification'))
    add('9 Baseline', 'OSLC RM/QM Turtle stored with its baseline', reg, spec + 'GeneratedArtifact', fmt('OSLC RM/QM (Turtle)'))
    add('9 Baseline', 'JSON-LD build packet stored with its baseline', reg, spec + 'GeneratedArtifact', fmt('Build packet (JSON-LD)'))
    add('9 Baseline', 'Customer 360 pin', reg, gov + 'SourcePin')
    nb = count(reg, spec + 'Baseline', f'; <{spec}sourcePin> ?pin')
    rows.append(('9 Baseline', 'Baseline that names its Customer 360 pin', reg.repo, nb, 'baselines frozen from RE Workbench 1.10.0 on'))
    if not isinstance(graphs, str):
        lg = [g for g in graphs if '/graph/reg/lineage/' in g]
        rows.append(('9 Baseline', 'Lineage version graph (graph/reg/lineage/<version>)', reg.repo, len(lg), ''))
    nbs = count(reg, spec + 'Baseline', f'; <{spec}strategyPin> ?pin')
    rows.append(('9 Baseline', 'Baseline that names its Business Architecture pin', reg.repo, nbs, 'baselines frozen from RE Workbench 2.0.0 on'))
    add('10 Execution roadmap', 'Execution roadmap (SSOT, SKL, registry)', reg, pm + 'ExecutionRoadmap', note='REA 2.0 §12.4')
    add('10 Execution roadmap', 'SSOT change request', reg, gov + 'SSOTChangeRequest')
    add('10 Execution roadmap', 'SKL update request', reg, gov + 'SKLUpdateRequest')
    add('10 Execution roadmap', 'Registry entry proposal (agents and services)', reg, pm + 'RegistryEntryProposal')
    add('10 Execution roadmap', 'Design element with a registry entry', inst, spec + 'DesignElement', f'; <{spec}registryEntry> ?e')
    add('10 Trace', 'Build cycle', reg, spec + 'BuildCycle')
    add('10 Trace', 'Verification result', reg, spec + 'VerificationResult')
    add('11 Lineage', 'Suspect link', reg, gov + 'SuspectLink')
    add('11 Lineage', 'Change record', reg, gov + 'ChangeRecord')
    lin = count(reg, KE + 'ssot/lineage/LineageRule'); rows.append(('11 Lineage', 'Lineage rules (SSOT, CHG-003, LIN 0.2.0)', reg.repo, lin, 'proposed, not loaded until CHG-003 is approved' if lin == 0 else ''))

    # cross-repository links lineage depends on
    links = []
    if B:
        try:
            ex = inst.select('SELECT DISTINCT ?o WHERE { GRAPH ?g { ?s <http://www.w3.org/2004/02/skos/core#exactMatch> ?o } }')
            objs = [r['o'] for r in ex]
            c360 = [o for o in objs if o.startswith(KE + 'resource/')]
            found = 0
            for i in range(0, len(c360), 100):
                vals = ' '.join(f'<{o}>' for o in c360[i:i + 100])
                q = f'SELECT DISTINCT ?s WHERE {{ VALUES ?s {{ {vals} }} GRAPH ?g {{ ?s ?p ?o }} }}'
                found += len({r['s'] for db in (ke, c360) for r in db.select(q)})
            links.append(('REG elements pinned from the SKL or Customer 360 (skos:exactMatch)', len(objs)))
            links.append(('of which point to Customer 360 resources', len(c360)))
            links.append(('of which resolve in ' + ke.repo + ' or ' + c360.repo, found))
            for cls, label in ((job + 'Outcome', 'outcomes'), (job + 'Persona', 'personas'), (job + 'JobStep', 'job steps')):
                n = inst.select(f'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {{ GRAPH ?g {{ ?s a <{cls}> ; <http://www.w3.org/2004/02/skos/core#exactMatch> ?o FILTER(STRSTARTS(STR(?o), "{KE}resource/")) }} }}')
                links.append((f'REG {label} linked to Customer 360', int(float(n[0]['n'])) if n else 0))
        except Exception as e:
            links.append(('Cross-repository check failed', str(e)))
    links.append(('REG base IRI', (B or 'REG not found') + (' (layout before 1.10.0)' if layout == 'legacy' else '')))
    if layout == 'legacy' or (B and 'example.org' in B):
        links.append(('Warning', 'the REG is still under the placeholder base ' + B + ': initialize it again from REG Explorer (RE Workbench 1.10.0) to write it under https://www.insperity.com/'))

    # report
    out = ['# Requirements lineage triple audit', '', f'GraphDB {url if not a.files else "files"} · Customer 360 repository `{ke.repo}` · REG repository `{reg.repo}`', '',
           '| Stage | Artifact | Repository | Count | Note |', '| --- | --- | --- | --- | --- |']
    for s, art, r, n, note in rows:
        flag = ' **(not triples)**' if n == 'not triples' else ' *(none yet)*' if n == 0 else ''
        out.append(f'| {s} | {art}{flag} | {r} | {n} | {note} |')
    out += ['', '## Links between the repositories', '', '| Check | Result |', '| --- | --- |'] + [f'| {k} | {v} |' for k, v in links]
    gaps = [r for r in rows if r[3] == 'not triples']
    empty = [r for r in rows if r[3] == 0]
    out += ['', f'{len(gaps)} of {len(rows)} artifact types are not held as triples. {len(empty)} have no records in this data yet: '
            'a zero means nothing of that kind has been captured, pinned or frozen, not that it cannot be.']
    text = '\n'.join(out)
    print(text)
    if a.md:
        open(a.md, 'w').write(text + '\n')


if __name__ == '__main__':
    main()
