#!/usr/bin/env python3
"""Classify governed artifacts in the SKL by relations to governed concepts, and verify.

Design rule: a policy, standard, guideline, rule, constraint, logic, calculation or
measure is identified by its relations to governed SKL concepts (ccl:hasArtifactKind,
ccl:hasDeonticModality, ccl:hasRuleForm, ccl:aboutSubject), never by an attribute value
or an rdf:type.

1. Loads the governed classification assets from data/governance-classification/ into
   GraphDB, one named graph each (only graphs GraphDB does not hold yet, unless --replace;
   a graph whose file version is newer than the one GraphDB holds is always reloaded):
     ontology-core-classification     https://www.insperity.com/ontology/core-classification/
     taxonomy-rule-domain             https://www.insperity.com/taxonomy/rule-domain/
     taxonomy-jurisdiction            https://www.insperity.com/taxonomy/jurisdiction/
     taxonomy-measure                 https://www.insperity.com/taxonomy/measure/
     ontology-core-relations          https://www.insperity.com/ontology/core-relations/
     registry-policy                  https://www.insperity.com/resource/policy/
     registry-authority               https://www.insperity.com/resource/authority/
     mapping-ssot-classification      https://www.insperity.com/mapping/ssot-classification/
     shapes-governance-artifact       https://www.insperity.com/shapes/governance-artifact/
2. Runs assets/ke-classify.ru (the same update the workbench runs after an SSOT save),
   which rebuilds https://www.insperity.com/resource/governance-artifact/ from the SSOT
   store and the mapping. The SSOT store graphs are only read.
3. Verifies the result with the checks in shapes-governance-artifact as SPARQL, and
   prints what is classified as what.

Usage (from the KE Workbench folder, with GraphDB running):
    python3 ingest/classify_governance.py                 # load missing assets, classify, verify
    python3 ingest/classify_governance.py --verify-only   # only verify what GraphDB holds
    python3 ingest/classify_governance.py --replace       # reload the four assets first
    python3 ingest/classify_governance.py --repo value-kb --url http://localhost:7200

Exit code 0 when every Violation-level check passes (Warnings are reported), 1 otherwise.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEED = os.path.join(ROOT, 'data', 'governance-classification')
UPDATE = os.path.join(ROOT, 'assets', 'ke-classify.ru')
ISP = 'https://www.insperity.com/'
INST = ISP + 'resource/governance-artifact/'
ASSETS = [
    ('ontology-core-classification-0.4.0.ttl', ISP + 'ontology/core-classification/'),
    ('ontology-core-relations-0.2.0.ttl', ISP + 'ontology/core-relations/'),
    ('taxonomy-rule-domain-0.1.0.ttl', ISP + 'taxonomy/rule-domain/'),
    ('taxonomy-jurisdiction-0.1.0.ttl', ISP + 'taxonomy/jurisdiction/'),
    ('taxonomy-measure-0.1.0.ttl', ISP + 'taxonomy/measure/'),
    ('registry-policy-0.3.0.ttl', ISP + 'resource/policy/'),
    ('registry-authority-0.1.1.ttl', ISP + 'resource/authority/'),
    ('mapping-ssot-classification-0.3.0.ttl', ISP + 'mapping/ssot-classification/'),
    ('shapes-governance-artifact-0.4.0.ttl', ISP + 'shapes/governance-artifact/'),
]
P = """PREFIX ccl: <https://www.insperity.com/ontology/core-classification/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX rel: <https://www.insperity.com/ontology/core-relations/>
PREFIX pes: <https://enablingvalue.com/ontology/peo-es#>
"""
G = f'<{INST}>'
# (name, severity, SPARQL returning ?x for each failing node)
CHECKS = [
    ('every artifact has an artifact kind', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:recordedIn ?r FILTER NOT EXISTS {{ ?x ccl:hasArtifactKind ?k }} }} }}'),
    ('every classification points at a SKOS concept in the SKL', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ?p ?c }} VALUES ?p {{ ccl:hasArtifactKind ccl:hasDeonticModality ccl:hasRuleForm ccl:aboutSubject }} '
     f'FILTER NOT EXISTS {{ GRAPH ?cg {{ ?c a skos:Concept }} }} }}'),
    ('every artifact has exactly one notation', 'Violation',
     f'SELECT ?x WHERE {{ GRAPH {G} {{ ?x ccl:recordedIn ?r ; skos:notation ?n }} }} GROUP BY ?x HAVING (COUNT(DISTINCT ?n) != 1)'),
    ('every measure is built from a calculation', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:hasArtifactKind <{ISP}taxonomy/core-measure/derived-measure> '
     f'FILTER NOT EXISTS {{ ?x ccl:calculatedBy ?c . ?c ccl:hasArtifactKind <{ISP}taxonomy/core-measure/calculation> }} }} }}'),
    ('whatever an artifact derives from is itself classified', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?a ccl:derivesFrom ?x }} FILTER NOT EXISTS {{ GRAPH ?kg {{ ?x ccl:hasArtifactKind ?k }} }} }}'),
    ('every jurisdiction and location is a SKOS concept in the SKL', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ?p ?c }} VALUES ?p {{ ccl:appliesInJurisdiction ccl:appliesAtJurisdictionLevel ccl:appliesAtLocationType }} '
     f'FILTER NOT EXISTS {{ GRAPH ?cg {{ ?c a skos:Concept }} }} }}'),
    ('every rule, constraint, calculation, logic and measure derives from a policy', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:hasArtifactKind ?k FILTER NOT EXISTS {{ ?x ccl:derivesFrom ?s }} }} '
     f'VALUES ?root {{ <{ISP}taxonomy/core-rules/business-rule> <{ISP}taxonomy/core-requirements/constraint> <{ISP}taxonomy/core-measure/calculation> '
     f'<{ISP}taxonomy/core-measure/derived-measure> <{ISP}taxonomy/core-logic/reasoning-logic> }} GRAPH ?kg {{ ?k skos:broader* ?root }} }}'),
    ('every SSOT artifact and measure has a jurisdiction', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ {{ ?x ccl:recordedIn ?r }} UNION {{ ?x ccl:calculatedBy ?c }} '
     f'FILTER NOT EXISTS {{ ?x ccl:appliesInJurisdiction ?j }} FILTER NOT EXISTS {{ ?x ccl:appliesAtJurisdictionLevel ?l }} }} }}'),
    ('every SSOT artifact has a subject concept', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:recordedIn ?r FILTER NOT EXISTS {{ ?x ccl:aboutSubject ?s }} }} }}'),
    ('every SSOT rule or constraint has a rule form or a deontic modality', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:recordedIn ?r ; ccl:hasArtifactKind ?k '
     f'FILTER (?k IN (<{ISP}taxonomy/core-rules/business-rule>, <{ISP}taxonomy/core-requirements/constraint>)) '
     f'FILTER NOT EXISTS {{ ?x ccl:hasRuleForm ?f }} FILTER NOT EXISTS {{ ?x ccl:hasDeonticModality ?d }} }} }}'),
    ('every issuer, enforcer and owner is a party classified as an authority', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ ?p rel:issuedBy|rel:enforcedBy|rel:ownedBy|pes:enforcedBy ?x '
     f'FILTER NOT EXISTS {{ ?x ccl:hasPartyKind ?pk . ?pk skos:broader* <{ISP}taxonomy/core-party/authority> }} }}'),
    ('every policy owner is an internal authority', 'Violation',
     f'SELECT DISTINCT ?x WHERE {{ ?p rel:ownedBy ?x '
     f'FILTER NOT EXISTS {{ ?x ccl:hasPartyKind ?pk . ?pk skos:broader* <{ISP}taxonomy/core-party/internal-authority> }} }}'),
    ('every measure is defined by a concept in the measure taxonomy', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?x ccl:hasArtifactKind <{ISP}taxonomy/core-measure/derived-measure> FILTER NOT EXISTS {{ ?x ccl:measureDefinedBy ?c }} }} }}'),
    ('every policy artifacts derive from has an issuer', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?a ccl:derivesFrom ?x }} ?x ccl:hasArtifactKind ?k GRAPH ?pg {{ ?k skos:broader* <{ISP}taxonomy/core-policy/policy> }} '
     f'FILTER NOT EXISTS {{ ?x rel:issuedBy ?i }} }}'),
    ('every law or regulation artifacts derive from has an enforcing authority', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?a ccl:derivesFrom ?x }} ?x ccl:hasArtifactKind ?k GRAPH ?pg {{ ?k skos:broader* <{ISP}taxonomy/core-policy/legal-norm-source> }} '
     f'FILTER NOT EXISTS {{ ?x rel:enforcedBy|pes:enforcedBy ?e }} }}'),
    ('every policy artifacts derive from has an internal owner', 'Warning',
     f'SELECT DISTINCT ?x WHERE {{ GRAPH {G} {{ ?a ccl:derivesFrom ?x }} ?x ccl:hasArtifactKind ?k GRAPH ?pg {{ ?k skos:broader* <{ISP}taxonomy/core-policy/policy> }} '
     f'FILTER NOT EXISTS {{ ?x rel:ownedBy ?o }} }}'),
]


def http(method, url, data=None, ctype=None, accept=None):
    req = urllib.request.Request(url, data=data, method=method)
    if ctype: req.add_header('Content-Type', ctype)
    if accept: req.add_header('Accept', accept)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.status, r.read()


def sparql(a, q):
    _, body = http('POST', f"{a.url}/repositories/{urllib.parse.quote(a.repo)}?infer=false", (P + q).encode('utf-8'),
                   'application/sparql-query', 'application/sparql-results+json')
    return json.loads(body)['results']['bindings']


def graph_size(a, g):
    r = sparql(a, f'SELECT (COUNT(*) AS ?n) WHERE {{ GRAPH <{g}> {{ ?s ?p ?o }} }}')
    return int(r[0]['n']['value']) if r else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--url', default=os.environ.get('GRAPHDB_URL', 'http://localhost:7200'))
    ap.add_argument('--repo', default=os.environ.get('KE_REPO', 'value-kb'))
    ap.add_argument('--verify-only', action='store_true')
    ap.add_argument('--replace', action='store_true')
    a = ap.parse_args()
    print(f"GraphDB {a.url}, repository {a.repo}")
    try:
        if not a.verify_only:
            for f, g in ASSETS:
                have = graph_size(a, g)
                fver = f.rsplit('-', 1)[1][:-4]
                gv = sparql(a, f'SELECT ?v WHERE {{ GRAPH <{g}> {{ <{g}> <http://www.w3.org/2002/07/owl#versionInfo> ?v }} }}')
                if have and gv and gv[0]['v']['value'] != fver:
                    print(f"  version {gv[0]['v']['value']} in GraphDB, {fver} in the file: reloading")
                    have = 0
                if have and not a.replace:
                    print(f"  kept    {g:62} {have:6} triples (use --replace to reload)")
                    continue
                url = f"{a.url}/repositories/{urllib.parse.quote(a.repo)}/rdf-graphs/service?graph={urllib.parse.quote(g, safe='')}"
                http('PUT', url, open(os.path.join(SEED, f), 'rb').read(), 'text/turtle')
                print(f"  loaded  {g:62} {graph_size(a, g):6} triples")
            http('POST', f"{a.url}/repositories/{urllib.parse.quote(a.repo)}/statements",
                 open(UPDATE, 'rb').read(), 'application/sparql-update')
            print(f"  classified: rebuilt {INST}")
        n = graph_size(a, INST)
        print(f"\nInstance graph: {n} triples")
        rows = sparql(a, f"""SELECT ?label (COUNT(DISTINCT ?x) AS ?n) WHERE {{ GRAPH {G} {{ ?x ccl:hasArtifactKind ?k }}
  GRAPH ?cg {{ ?k skos:prefLabel ?label FILTER(LANG(?label) = 'en' || LANG(?label) = '') }} }} GROUP BY ?label ORDER BY DESC(?n)""")
        print("Artifacts by kind (hasArtifactKind):")
        for r in rows:
            print(f"  {int(r['n']['value']):5}  {r['label']['value']}")
        for title, prop in [('Derives from (top policies)', 'derivesFrom'), ('Applies in jurisdiction', 'appliesInJurisdiction'),
                            ('Applies at jurisdiction level', 'appliesAtJurisdictionLevel'), ('Applies at location type', 'appliesAtLocationType')]:
            rows = sparql(a, f"""SELECT ?label (COUNT(DISTINCT ?x) AS ?n) WHERE {{ GRAPH {G} {{ ?x ccl:{prop} ?t }}
  GRAPH ?lg {{ ?t skos:prefLabel|rdfs:label ?label }} }} GROUP BY ?label ORDER BY DESC(?n) LIMIT 12""")
            print(f"{title}:")
            for r in rows:
                print(f"  {int(r['n']['value']):5}  {r['label']['value']}")
        ok = n > 0
        print("\nChecks (shapes-governance-artifact):")
        for name, sev, q in CHECKS:
            bad = sparql(a, q)
            state = 'PASS' if not bad else ('FAIL' if sev == 'Violation' else 'WARN')
            ok &= state != 'FAIL'
            ex = ', '.join(b['x']['value'].rsplit('/', 1)[-1] for b in bad[:6])
            print(f"  {state}  {name}" + (f"  ({len(bad)}: {ex}{' …' if len(bad) > 6 else ''})" if bad else ''))
    except urllib.error.HTTPError as e:
        sys.exit(f"GraphDB answered {e.code} {e.reason}: {e.read()[:300].decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Cannot reach GraphDB at {a.url} ({e.reason}). Is it running?")
    print('\nResult:', 'all Violation checks pass' if ok else 'some checks FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
