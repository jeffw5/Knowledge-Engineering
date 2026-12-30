#!/usr/bin/env python3
"""Populates GraphDB with everything the RE Workbench showcase needs, in one run (Python 3 standard library only):

  1. creates any missing repository: reg, value-kb, instances-customer-360, instances-requirements
  2. loads the Customer 360 model into value-kb (the same files, in the same order, as Graph Catalog > Load Customer 360 model)
  3. loads the REG ontology into reg (as REG Explorer > Initialize empty REG)
  4. loads the showcase data (synthetic) into instances-customer-360, instances-requirements and reg

  python3 load_showcase.py                    # GraphDB at http://localhost:7200
  python3 load_showcase.py --remove           # removes exactly the showcase graphs (the model and the ontology stay)
  python3 load_showcase.py --if-needed        # as start.command runs it: loads when GraphDB is empty, otherwise just reports
  python3 load_showcase.py --status           # what each repository holds now (changes nothing)
  python3 load_showcase.py --replace          # asks first, then empties instances-customer-360, instances-requirements and
                                              # the REG (its ontology stays) and loads the showcase into them
  GRAPHDB_URL=http://host:7200 python3 load_showcase.py

Like the Graph Catalog button, it loads the showcase only into empty instance repositories and an empty REG, so it
never mixes with real data. Afterwards click "Reload from GraphDB" (or reload the page) in the workbench.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request, uuid

GDB = os.environ.get('GRAPHDB_URL', 'http://localhost:7200').rstrip('/')
HERE = os.path.dirname(os.path.abspath(__file__))
WB = os.path.dirname(os.path.dirname(HERE))                      # RE Workbench folder
C360 = os.path.join(WB, 'data', 'c360')
BASE = 'https://www.insperity.com/'
REG_G = BASE + 'graph/reg/'
REPOS = [('reg', 'Requirements Engineering Graph (REG): ontology and governance records'),
         ('value-kb', 'Customer 360 model and reference data'),
         ('instances-customer-360', 'Customer 360 instance data'),
         ('instances-requirements', 'Requirements instances (features, sub-features, specifications, pinned outcome-level records)')]

def req(method, path, body=None, ctype=None, accept=None):
    r = urllib.request.Request(GDB + path, data=body, method=method)
    if ctype: r.add_header('Content-Type', ctype)
    if accept: r.add_header('Accept', accept)
    try:
        with urllib.request.urlopen(r, timeout=600) as resp: return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f'GraphDB refused {method} {path}: {e.code} {e.read()[:300].decode(errors="replace")}')
    except urllib.error.URLError as e:
        raise SystemExit(f'Cannot reach GraphDB at {GDB} ({e.reason}). Start GraphDB, or set GRAPHDB_URL.')

def repos():
    return [x['id'] for x in json.loads(req('GET', '/rest/repositories', accept='application/json')[1])]

def create(rid, label):
    cfg = ('@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n@prefix rep: <http://www.openrdf.org/config/repository#> .\n'
           '@prefix sr: <http://www.openrdf.org/config/repository/sail#> .\n@prefix sail: <http://www.openrdf.org/config/sail#> .\n'
           '@prefix graphdb: <http://www.ontotext.com/config/graphdb#> .\n\n'
           f'[] a rep:Repository ; rep:repositoryID "{rid}" ; rdfs:label "{label}" ;\n'
           '  rep:repositoryImpl [ rep:repositoryType "graphdb:SailRepository" ;\n'
           f'    sr:sailImpl [ sail:sailType "graphdb:Sail" ; graphdb:ruleset "empty" ; graphdb:base-URL "{BASE}" ; graphdb:enable-context-index "true" ] ] .\n')
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="config"; filename="config.ttl"\r\nContent-Type: text/turtle\r\n\r\n{cfg}\r\n--{b}--\r\n').encode()
    req('POST', '/rest/repositories', body, f'multipart/form-data; boundary={b}')

def graph_counts(repo):
    q = 'SELECT ?g (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } } GROUP BY ?g'
    j = json.loads(req('POST', f'/repositories/{repo}', urllib.parse.urlencode({'query': q}).encode(), 'application/x-www-form-urlencoded', 'application/sparql-results+json')[1])
    return {b['g']['value']: int(b['n']['value']) for b in j['results']['bindings']}

def put_graph(repo, g, path):
    req('PUT', f'/repositories/{repo}/statements?context=' + urllib.parse.quote(f'<{g}>'), open(path, 'rb').read(), 'text/turtle')

def drop(repo, g):
    req('POST', f'/repositories/{repo}/statements', f'DROP SILENT GRAPH <{g}>'.encode(), 'application/sparql-update')

def model_files():
    m = json.load(open(os.path.join(C360, 'manifest.json')))
    files = [(f['graph'], os.path.join(C360, f['file'])) for f in m['files']]
    for ext in m.get('extensions', []):          # later files replace earlier ones with the same graph, as in the workbench
        em = json.load(open(os.path.join(C360, ext)))
        d = os.path.dirname(os.path.join(C360, ext))
        files += [(f['graph'], os.path.join(d, f['file'])) for f in em['files']]
    return files

def main():
    man = json.load(open(os.path.join(HERE, 'manifest.json')))
    have = repos()
    if '--status' in sys.argv:
        print('GraphDB', GDB, '· repositories:', ', '.join(have) or 'none')
        for rid in [r for r, _ in REPOS] + ['persona-instances']:
            if rid not in have: print(f'  {rid:26s} missing'); continue
            c = graph_counts(rid); line = f'  {rid:26s} {len(c):5d} graphs {sum(c.values()):8,d} triples'
            if rid in man['repositories']:
                gs = man['repositories'][rid]['graphs']; line += f'   showcase graphs present: {sum(1 for g in gs if c.get(g))} of {len(gs)}'
            if rid == 'instances-customer-360':
                per = [g for g in c if '/graph/customer-360/persona/' in g]; prof = [g for g in c if '/graph/customer-360/profile/' in g]
                line += f'\n  {"":26s} persona instances: {len(per)} · profiles: {len(prof)}'
            if rid == 'value-kb': line += '   model ' + ('loaded' if c.get(BASE + 'graph/outcome-benchmark/client-personas') else 'NOT loaded')
            print(line)
        return
    if '--remove' in sys.argv:
        for repo, r in man['repositories'].items():
            if repo not in have: continue
            print(f'Removing {len(r["graphs"])} showcase graphs from {repo}…')
            for g in r['graphs']: drop(repo, g)   # in reg these are its lifecycle, governance, verification and change graphs
        print('Done. In REG Explorer, click Initialize empty REG before entering your own data.')
        return
    for rid, label in REPOS:
        if rid not in have: print('Creating repository', rid); create(rid, label)
    cnt = {r: graph_counts(r) for r, _ in REPOS}
    if '--replace' in sys.argv:
        gone = {r: [g for g in cnt[r] if r != 'reg' or g != REG_G + 'ontology'] for r in ('instances-customer-360', 'instances-requirements', 'reg')}
        n = sum(cnt[r][g] for r in gone for g in gone[r])
        print(f'This deletes {sum(len(v) for v in gone.values())} graphs ({n:,} triples): everything in instances-customer-360 and')
        print('instances-requirements, and everything in reg except its ontology. The Customer 360 model in value-kb stays.')
        if input('Type yes to replace them with the showcase data: ').strip().lower() != 'yes': raise SystemExit('Nothing was changed.')
        for r, gs in gone.items():
            for g in gs: drop(r, g)
        cnt = {r: graph_counts(r) for r, _ in REPOS}
    # the Customer 360 model
    if not cnt['value-kb'].get(BASE + 'graph/outcome-benchmark/client-personas'):
        files = model_files(); print(f'Loading the Customer 360 model into value-kb ({len(files)} files)…')
        for g, p in files: put_graph('value-kb', g, p)
    # the showcase loads only into empty repositories (the same rule as the Graph Catalog)
    show = {g for r in man['repositories'].values() for g in r['graphs']}
    # reg's graph names (lifecycle, governance, …) exist in every REG, so "already loaded" is judged on the instance graphs only
    inst = [(r, g) for r in ('instances-customer-360', 'instances-requirements') for g in man['repositories'][r]['graphs']]
    present = sum(1 for r, g in inst if cnt[r].get(g))
    if present:
        raise SystemExit(f'The showcase is already loaded ({present} of {len(inst)} instance graphs present). Run with --remove first to load it again.')
    for repo in ('instances-customer-360', 'instances-requirements'):
        other = [g for g in cnt[repo] if g not in show]
        if other: raise SystemExit(f'{repo} already holds {len(other)} graphs of other data: the showcase loads only into empty instance repositories.')
    # An empty REG still holds its settings (Model), gates, the three default execution roadmaps, change records and the
    # check runs of pages opened on it. Anything else (features, shall-statements, reviews, pins, policies, baselines…) is
    # real REG work and blocks the load.
    AUTO = {'Model', 'Gate', 'ExecutionRoadmap', 'ChangeRecord', 'CheckRun', 'RequirementsFinding', 'ConsistencyFinding', 'LineageFinding', 'Disposition'}
    q = ('SELECT ?t (COUNT(DISTINCT ?s) AS ?n) WHERE { GRAPH ?g { ?s a ?t } FILTER(STRSTARTS(STR(?g), "' + REG_G + '") && ?g != <' + REG_G + 'ontology>) } GROUP BY ?t')
    j = json.loads(req('POST', '/repositories/reg', urllib.parse.urlencode({'query': q}).encode(), 'application/x-www-form-urlencoded', 'application/sparql-results+json')[1])
    work = [f"{b['n']['value']} {b['t']['value'].rsplit('#', 1)[-1]}" for b in j['results']['bindings'] if b['t']['value'].rsplit('#', 1)[-1] not in AUTO]
    if work: raise SystemExit('The REG already holds work (' + ', '.join(work) + '): the showcase loads only into an empty REG.')
    # REG ontology, then the showcase files; the empty REG's settings, gates, default roadmaps and empty-page check runs
    # are replaced by the showcase's (its change records are kept)
    for g in (REG_G + 'lifecycle', REG_G + 'governance', REG_G + 'verification'): drop('reg', g)
    put_graph('reg', REG_G + 'ontology', os.path.join(WB, 'ontology', 'reg-ontology.ttl'))
    for repo, r in man['repositories'].items():
        print(f'Loading {r["file"]} into {repo} ({len(r["graphs"])} graphs, {r["triples"]:,} triples)…')
        req('POST', f'/repositories/{repo}/statements', open(os.path.join(HERE, r['file']), 'rb').read(), 'application/x-trig')
    after = {r: sum(graph_counts(r).values()) for r, _ in REPOS}
    print('Done:', ', '.join(f'{r} {n:,} triples' for r, n in after.items()))
    print('Open the RE Workbench and click "Reload from GraphDB" on any page (or reload it). Start with VOC (Persona Interviews) (01 Outcomes).')

if __name__ == '__main__':
    if '--if-needed' in sys.argv:
        # from start.command: "already loaded" and "real data present" are reports, not failures
        try: main()
        except SystemExit as e:
            msg = str(e.code) if e.code not in (None, 0) else ''
            if 'already loaded' in msg: print('✓ Showcase data is in GraphDB')
            elif 'already holds' in msg: print('✓ GraphDB holds other RE Workbench data, so the showcase was not loaded (' + msg + '). To replace it with the showcase, double-click replace-with-showcase.command in KE Requirements/RE Workbench/data/showcase.')
            elif msg: print('✗ ' + msg)
    else:
        main()
