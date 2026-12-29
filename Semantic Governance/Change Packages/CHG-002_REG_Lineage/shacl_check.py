import rdflib, pyshacl, sys, json, re
from rdflib import Dataset, Graph, URIRef
nq, onto, shapes = sys.argv[1:4]
ds = Dataset(); ds.parse(nq, format='nquads')
data = Graph()
for g in ds.graphs():
    for t in g: data.add(t)
data.parse(onto)          # REG ontology: subclass axioms (outcome kinds, sub-features)
sg = Graph(); sg.parse(shapes)
conforms, rg, txt = pyshacl.validate(data, shacl_graph=sg, inference='rdfs', advanced=True, allow_warnings=True)
SH = rdflib.Namespace('http://www.w3.org/ns/shacl#')
res = []
for r in rg.subjects(rdflib.RDF.type, SH.ValidationResult):
    focus = rg.value(r, SH.focusNode); msg = str(rg.value(r, SH.resultMessage)); sev = str(rg.value(r, SH.resultSeverity)).split('#')[1]
    rid = re.match(r'(LIN-\d+)', msg).group(1) if re.match(r'(LIN-\d+)', msg) else '?'
    res.append((rid, sev, str(focus).rsplit('/',1)[-1], msg))
for x in sorted(set(res)): print(*x, sep=' | ')
print('conforms', conforms, len(set(res)))
