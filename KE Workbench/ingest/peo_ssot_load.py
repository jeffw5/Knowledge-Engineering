#!/usr/bin/env python3
"""Load the PEO SSOT into GraphDB and verify it.

The seven Turtle files in data/peo-ssot/ are the source. Each is written to its
own named graph (the graph IRI is the file's ontology IRI), replacing what was
there, through the GraphDB Graph Store protocol. The script then checks, with
SPARQL against GraphDB itself, that every graph is present and that the counts
of standards, requirements, wage rates, policies, business rules, calculations,
logic rules and SHACL shapes match the files, and that every SKL core concept
the SSOT aligns to exists in the repository.

GraphDB is the only source: the Standards & Compliance Map reads these
graphs through the workbench proxy and carries no copy of its own.

Usage (from the KE Workbench folder, with GraphDB running):
    python3 ingest/peo_ssot_load.py                 # load, then verify
    python3 ingest/peo_ssot_load.py --verify-only   # check what GraphDB holds now
    python3 ingest/peo_ssot_load.py --repo value-kb --url http://localhost:7200

Exit code 0 when everything verifies, 1 otherwise.
"""
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_DIR = os.path.join(ROOT, 'data', 'peo-ssot')

GRAPHS = {
    'peo-es.ttl': 'https://enablingvalue.com/ontology/peo-es',
    'peo-topics.ttl': 'https://enablingvalue.com/ontology/peo-es/topics',
    'peo-standards.ttl': 'https://enablingvalue.com/ontology/peo-es/data',
    'peo-examples.ttl': 'https://enablingvalue.com/ontology/peo-es/examples',
    'peo-rules.ttl': 'https://enablingvalue.com/ontology/peo-es/rules',
    'peo-shapes.ttl': 'https://enablingvalue.com/ontology/peo-es/shapes',
    'ke-governance-scheme.ttl': 'https://enablingvalue.com/ontology/ke-scheme',
}
PES = 'https://enablingvalue.com/ontology/peo-es#'
KINDS = [  # label, classes counted, how to count them in the source files
    ('standards', ['Statute', 'Regulation', 'Ordinance']),
    ('requirements', ['Requirement']),
    ('wage rates', ['WageRate']),
    ('policies', ['Policy']),
    ('business rules', ['BusinessRule']),
    ('calculations', ['Calculation']),
    ('logic rules', ['LogicRule']),
]


def http(method, url, data=None, ctype=None, accept=None):
    req = urllib.request.Request(url, data=data, method=method)
    if ctype: req.add_header('Content-Type', ctype)
    if accept: req.add_header('Accept', accept)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read()


def sparql(base, repo, query):
    url = f"{base}/repositories/{urllib.parse.quote(repo)}?infer=false"
    _, body = http('POST', url, query.encode('utf-8'), 'application/sparql-query', 'application/sparql-results+json')
    return json.loads(body)['results']['bindings']


def expected_from_files():
    text = {f: open(os.path.join(SRC_DIR, f), encoding='utf-8').read() for f in GRAPHS}
    allt = '\n'.join(text.values())
    exp = {}
    for label, classes in KINDS:
        exp[label] = sum(len(re.findall(r'a owl:NamedIndividual , pes:%s\b' % c, allt)) for c in classes)
    exp['constraints'] = len(re.findall(r'\ba sh:NodeShape\b', allt))
    skl = sorted(set(re.findall(r'<(https://www\.insperity\.com/[^>\s]+)>', text['peo-rules.ttl'])))
    return text, exp, skl


def load(base, repo, text):
    for f, g in GRAPHS.items():
        url = f"{base}/repositories/{urllib.parse.quote(repo)}/rdf-graphs/service?graph={urllib.parse.quote(g, safe='')}"
        http('PUT', url, text[f].encode('utf-8'), 'text/turtle')
        print(f"  loaded  {f:26} -> <{g}>")


def reclassify(base, repo):
    """Rebuild the governed-artifact classification in the SKL (assets/ke-classify.ru) after a load,
    so every policy, rule, constraint, calculation and measure stays related to its governed concepts.
    Skipped when the classification assets are not loaded yet (run ingest/classify_governance.py once)."""
    m = 'https://www.insperity.com/mapping/ssot-classification/'
    rows = sparql(base, repo, f"SELECT (COUNT(*) AS ?n) WHERE {{ GRAPH <{m}> {{ ?s ?p ?o }} }}")
    if not rows or not int(rows[0]['n']['value']):
        print("  SKL classification: not set up yet, run python3 ingest/classify_governance.py")
        return
    ru = os.path.join(ROOT, 'assets', 'ke-classify.ru')
    http('POST', f"{base}/repositories/{urllib.parse.quote(repo)}/statements", open(ru, 'rb').read(), 'application/sparql-update')
    print("  SKL classification rebuilt (assets/ke-classify.ru)")


def verify(base, repo, exp, skl):
    ok = True
    vals = ' '.join(f'<{g}>' for g in GRAPHS.values())
    rows = sparql(base, repo, f"SELECT ?g (COUNT(*) AS ?n) WHERE {{ VALUES ?g {{ {vals} }} GRAPH ?g {{ ?s ?p ?o }} }} GROUP BY ?g")
    have = {r['g']['value']: int(r['n']['value']) for r in rows}
    print('\nNamed graphs in GraphDB')
    for f, g in GRAPHS.items():
        n = have.get(g, 0)
        print(f"  {'PASS' if n else 'FAIL'}  {f:26} {n:6} triples")
        ok &= bool(n)
    pairs = ' '.join(f'("{lab}" pes:{c})' for lab, cs in KINDS for c in cs) + ' ("constraints" sh:NodeShape)'
    rows = sparql(base, repo, f"""PREFIX pes: <{PES}>
PREFIX sh: <http://www.w3.org/ns/shacl#>
SELECT ?k (COUNT(DISTINCT ?x) AS ?n) WHERE {{ VALUES ?g {{ {vals} }} VALUES (?k ?c) {{ {pairs} }} GRAPH ?g {{ ?x a ?c }} }} GROUP BY ?k""")
    got = {r['k']['value']: int(r['n']['value']) for r in rows}
    print('\nSSOT content (GraphDB vs files)')
    for k, n in exp.items():
        g = got.get(k, 0)
        print(f"  {'PASS' if g == n else 'FAIL'}  {k:16} {g:4} in GraphDB, {n:4} in files")
        ok &= g == n
    print('\nSKL core concepts the SSOT aligns to')
    if skl:
        rows = sparql(base, repo, "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\nSELECT DISTINCT ?s ?l WHERE { VALUES ?s { "
                      + ' '.join(f'<{i}>' for i in skl) + " } GRAPH ?g { ?s skos:prefLabel|<http://www.w3.org/2000/01/rdf-schema#label> ?l } }")
        found = {r['s']['value']: r['l']['value'] for r in rows}
        for i in skl:
            print(f"  {'PASS' if i in found else 'FAIL'}  {found.get(i, '(not in GraphDB)'):28} {i}")
            ok &= i in found
    return ok



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--url', default=os.environ.get('GRAPHDB_URL', 'http://localhost:7200'))
    ap.add_argument('--repo', default=os.environ.get('KE_REPO', 'value-kb'))
    ap.add_argument('--verify-only', action='store_true')
    a = ap.parse_args()
    text, exp, skl = expected_from_files()
    print(f"GraphDB {a.url}, repository {a.repo}")
    try:
        if not a.verify_only:
            load(a.url, a.repo, text)
            reclassify(a.url, a.repo)
        ok = verify(a.url, a.repo, exp, skl)
    except urllib.error.HTTPError as e:
        sys.exit(f"GraphDB answered {e.code} {e.reason}: {e.read()[:300].decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Cannot reach GraphDB at {a.url} ({e.reason}). Is it running?")
    print('\nResult:', 'all checks pass' if ok else 'some checks FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
