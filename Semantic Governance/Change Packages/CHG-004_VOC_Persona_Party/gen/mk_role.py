"""Role vocabulary and taxonomy 0.2.0: add the customer role, internal and external (CHG-004)."""
import re, sys
B, OUT = sys.argv[1], sys.argv[2]
NOW = "2026-12-29T15:00:00Z"; TODAY = "2026-12-29"
NOTE = "Added 2026-12-29 by change package CHG-004 (voice of the customer, persona and party); definition drafted for review before the term moves to Candidate."
META = f'''  owl:versionInfo "0.2.0" ;
  core:hasLifecycleStatus core:Draft ;
  dct:creator "Jeffrey Wallk" ;
  dct:created "{TODAY}"^^xsd:date ;
  dct:modified "{NOW}"^^xsd:dateTime .
'''
def bump(s, iri, note):
    s = s.replace('owl:versionInfo "0.1.0" ;\n  owl:versionIRI <%s0.1.0/>' % iri, 'owl:versionInfo "0.2.0" ;\n  owl:versionIRI <%s0.2.0/>' % iri, 1)
    s = re.sub(r'(<%s>\n(?:.*\n)*?  skos:changeNote )' % re.escape(iri), lambda m: m.group(1) + f'"{note}"@en ,\n      ', s, count=1)
    hdr_end = s.index(' .\n', s.index('<%s>\n' % iri))
    hdr = s[:hdr_end]; i = hdr.rindex('dct:modified ')
    s = hdr[:i] + f'dct:modified "{NOW}"^^xsd:dateTime' + s[hdr_end:]
    s = s.replace('semantic-governance/1.9/>', 'semantic-governance/2.5/>', 1)
    s = s.replace('version 0.1.0  ·  Draft', 'version 0.2.0  ·  Draft', 1)
    return s
# vocabulary
V = "https://www.insperity.com/vocabulary/core-role/"
s = open(f"{B}/vocabulary-core-role-0.1.0.ttl").read()
s = bump(s, V, f"0.2.0 ({TODAY}): change package CHG-004. Adds the terms internal customer and external customer, narrower than customer, used by the core role taxonomy's customer role and by the party instance graphs of Customer 360.")
for t, lab, d in [("internal-customer", "Internal customer", "A customer that is part of the organization, such as an employee or a team, and that receives work, data or services from another part of it."),
                  ("external-customer", "External customer", "A customer outside the organization, such as a client company or one of its worksite employees, that receives the organization's products or services.")]:
    s += f'''
rolevoc:{t}
  a skos:Concept ;
  rdfs:label "{lab}"@en ;
  skos:prefLabel "{lab}"@en ;
  skos:definition "{d}"@en ;
  skos:inScheme <{V}> ;
  skos:broader rolevoc:customer ;
  skos:editorialNote "{NOTE}"@en ;
{META}'''
open(f"{OUT}/vocabulary-core-role-0.2.0.ttl", "w").write(s)
# taxonomy
T = "https://www.insperity.com/taxonomy/core-role/"
s = open(f"{B}/taxonomy-core-role-0.1.0.ttl").read()
s = bump(s, T, f"0.2.0 ({TODAY}): change package CHG-004. Adds the customer role, with internal customer and external customer narrower, under commercial role, so a person or organization interviewed for the voice of the customer can be marked as an internal or external customer. Moves the alternative label Customer off Client to the new concept.")
s = s.replace('''  skos:narrower roletax:broker ,
      roletax:client ,''', '''  skos:narrower roletax:broker ,
      roletax:client ,
      roletax:customer ,''', 1)
assert s.count('skos:altLabel "Client company"@en , "Customer"@en ;') == 1
s = s.replace('skos:altLabel "Client company"@en , "Customer"@en ;', 'skos:altLabel "Client company"@en ;')
for cid, lab, alts, d, br, kids, pt in [
  ("customer", "Customer", ["Customer role"], "A commercial role borne by a party, inside or outside the organization, whose jobs the organization's products, services or work are meant to get done, and whose point of view defines the value of that work.", "commercial-role", ["internal-customer", "external-customer"], "customer"),
  ("internal-customer", "Internal customer", ["Internal stakeholder customer"], "A customer role borne by a person or unit of the organization that receives work, data or services from another part of it.", "customer", [], "internal-customer"),
  ("external-customer", "External customer", ["Client-side customer"], "A customer role borne by a party outside the organization, such as a client company, one of its decision makers or a worksite employee, that receives the organization's products or services.", "customer", [], "external-customer")]:
    s += f'''
roletax:{cid}
  a skos:Concept ;
  rdfs:label "{lab}"@en ;
  skos:prefLabel "{lab}"@en ;
  skos:altLabel {", ".join(f'"{a}"@en' for a in alts)} ;
  skos:definition "{d}"@en ;
  skos:inScheme <{T}> ;
  skos:broader roletax:{br} ;
''' + (("  skos:narrower " + " , ".join("roletax:" + k for k in kids) + " ;\n") if kids else "") + f'''  core:hasPrimaryTerm rolevoc:{pt} ;
  dct:subject rolevoc:{pt} ;
  skos:editorialNote "{NOTE}"@en ;
{META}'''
open(f"{OUT}/taxonomy-core-role-0.2.0.ttl", "w").write(s)
print("ok")
