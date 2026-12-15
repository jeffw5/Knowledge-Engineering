#!/usr/bin/env python3
"""Load the Rules & logic tools' data into GraphDB and verify it.

The SSOT Rules, Logic & Calcs Registry, the SSOT Editor, the Rules, Constraints & Logic
dashboard and the Decision Question Baseline read their data only from GraphDB.
Each data set is one named graph,

    https://www.insperity.com/ssot/<tool>/<CONSTANT>

seeded from data/ssot-tools/<tool>/<CONSTANT>.nt (N-Triples, written once when
the data moved out of the pages; the encoding is described in
assets/ke-ssot-store.js). The SSOT Editor also stores its change log, reviews
and any loaded register in GraphDB under https://www.insperity.com/ssot/editor/.

By default only graphs GraphDB does not hold yet are loaded, so running this
again never overwrites what is in GraphDB. --replace reloads every seed graph
(the Editor's change log, reviews and loaded register are never touched).

Usage (from the KE Workbench folder, with GraphDB running):
    python3 ingest/ssot_tools_load.py                # load missing graphs, then verify
    python3 ingest/ssot_tools_load.py --verify-only  # check what GraphDB holds now
    python3 ingest/ssot_tools_load.py --replace      # reset every seed graph from data/ssot-tools/
    python3 ingest/ssot_tools_load.py --repo value-kb --url http://localhost:7200

Exit code 0 when everything verifies, 1 otherwise.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEED = os.path.join(ROOT, 'data', 'ssot-tools')
BASE = 'https://www.insperity.com/ssot/'
VALUE = 'https://www.insperity.com/ssot/vocab#value'
TOOLS = {
    'rules-map': 'SSOT Rules, Logic & Calcs Registry',
    'editor': 'SSOT Editor',
    'dashboard': 'Rules, Constraints & Logic',
    'dq-baseline': 'Decision Question Baseline',
}


def http(method, url, data=None, ctype=None, accept=None):
    req = urllib.request.Request(url, data=data, method=method)
    if ctype: req.add_header('Content-Type', ctype)
    if accept: req.add_header('Accept', accept)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


def sparql(base, repo, q):
    _, body = http('POST', f"{base}/repositories/{urllib.parse.quote(repo)}?infer=false", q.encode('utf-8'),
                   'application/sparql-query', 'application/sparql-results+json')
    return json.loads(body)['results']['bindings']


def seeds():
    out = []
    for tool in TOOLS:
        d = os.path.join(SEED, tool)
        if not os.path.isdir(d):
            sys.exit(f"missing seed folder {os.path.relpath(d, ROOT)}")
        for f in sorted(os.listdir(d)):
            if f.endswith('.nt'):
                p = os.path.join(d, f)
                n = sum(1 for line in open(p, encoding='utf-8') if line.strip())
                out.append((tool, f[:-3], BASE + tool + '/' + f[:-3], p, n))
    return out


def counts(base, repo, graphs):
    have = {}
    for i in range(0, len(graphs), 25):
        chunk = graphs[i:i + 25]
        rows = sparql(base, repo, "SELECT ?g (COUNT(*) AS ?n) WHERE { VALUES ?g { " + ' '.join(f'<{g}>' for g in chunk)
                      + " } GRAPH ?g { ?s ?p ?o } } GROUP BY ?g")
        have.update({r['g']['value']: int(r['n']['value']) for r in rows})
    return have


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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--url', default=os.environ.get('GRAPHDB_URL', 'http://localhost:7200'))
    ap.add_argument('--repo', default=os.environ.get('KE_REPO', 'value-kb'))
    ap.add_argument('--verify-only', action='store_true')
    ap.add_argument('--replace', action='store_true')
    a = ap.parse_args()
    S = seeds()
    print(f"GraphDB {a.url}, repository {a.repo} · {len(S)} seed graphs for {len(TOOLS)} tools")
    try:
        have = counts(a.url, a.repo, [s[2] for s in S])
        if not a.verify_only:
            todo = [s for s in S if a.replace or not have.get(s[2])]
            for tool, name, g, p, n in todo:
                url = f"{a.url}/repositories/{urllib.parse.quote(a.repo)}/rdf-graphs/service?graph={urllib.parse.quote(g, safe='')}"
                http('PUT', url, open(p, 'rb').read(), 'application/n-triples')
                print(f"  loaded  ssot/{tool}/{name:28} {n:7} triples")
            if not todo:
                print("  nothing to load: GraphDB already holds every graph (use --replace to reset them)")
            else:
                reclassify(a.url, a.repo)
            have = counts(a.url, a.repo, [s[2] for s in S])
        ok = True
        for tool, title in TOOLS.items():
            ts = [s for s in S if s[0] == tool]
            print(f"\n{title} (ssot/{tool}/)")
            for _, name, g, _, n in ts:
                got = have.get(g, 0)
                state = 'PASS' if got == n else ('FAIL' if got == 0 else 'DIFF')
                ok &= state == 'PASS'
                print(f"  {state}  {name:28} {got:7} in GraphDB, {n:7} in the seed")
            roots = sparql(a.url, a.repo, "SELECT (COUNT(DISTINCT ?g) AS ?n) WHERE { VALUES ?g { " + ' '.join(f'<{s[2]}>' for s in ts)
                           + f" }} GRAPH ?g {{ ?g <{VALUE}> ?v }} }}")
            r = int(roots[0]['n']['value']) if roots else 0
            print(f"  {'PASS' if r == len(ts) else 'FAIL'}  every graph has its root value ({r} of {len(ts)})")
            ok &= r == len(ts)
        docs = sparql(a.url, a.repo, f"""SELECT ?c (COUNT(DISTINCT ?g) AS ?n) WHERE {{ GRAPH ?g {{ ?g <{VALUE}> ?v }}
  FILTER(STRSTARTS(STR(?g), "{BASE}editor/")) BIND(REPLACE(STR(?g), "^{BASE}editor/([^/]+)/.*$", "$1") AS ?c) FILTER(?c != STR(?g)) }} GROUP BY ?c""")
        stored = {d['c']['value']: d['n']['value'] for d in docs}
        loaded = have.get(BASE + 'editor/REGISTER_LOADED')
        print(f"\nStored by the SSOT Editor: {stored.get('changes', 0)} changes, {stored.get('reviews', 0)} reviews"
              + (", a loaded register" if loaded or counts(a.url, a.repo, [BASE + 'editor/REGISTER_LOADED']) else ""))
    except urllib.error.HTTPError as e:
        sys.exit(f"GraphDB answered {e.code} {e.reason}: {e.read()[:300].decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Cannot reach GraphDB at {a.url} ({e.reason}). Is it running?")
    print('\nResult:', 'all checks pass' if ok else 'some checks FAILED (DIFF means GraphDB was changed after seeding; --replace resets it)')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
