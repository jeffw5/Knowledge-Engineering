import json
P = json.load(open("/home/claude/req/REQ-VOC-0.1.0.json")); R = P["records"]
ix = {k: {o["id"]: o for o in v} for k, v in R.items()}
L = []
a = L.append
a(f"---\ntitle: \"{P['title']}\"\nsubtitle: \"Requirements package {P['id']} {P['version']} · Draft · December 29, 2026\"\nauthor: \"Jeffrey Wallk, Sr. Semantic Architect\"\n---\n")
a("# Document control\n")
a("| Field | Value |\n|---|----------|")
for k, v in [("Package", f"{P['id']} {P['version']}"), ("Status", "Draft: every record imports as Draft or Proposed"), ("Change package", "CHG-004 (voice of the customer, persona and party)"),
             ("Machine-readable form", f"`{P['id']}-{P['version']}.json` (format {P['format']} {P['formatVersion']}), beside this document"),
             ("How to load", "RE Workbench 2.5.0 › REG Explorer › Import requirements package"), ("Sources", "; ".join(P["sources"]))]:
    a(f"| {k} | {v} |")
a("\n# Purpose and scope\n")
a("These requirements cover the work that turns a voice-of-the-customer (VOC) interview into evidence of customer value: storing the interview as a document, mapping it through the appreciative inquiry template to the Customer 360 instance graphs, resolving the people, organizations, titles and roles heard in it, assembling one persona instance per interview in the Persona Registry, and tracing the outcomes it evidences into the Requirements Engineering Graph (REG). The design is in Semantic Governance 2.5 (sections 1.4, 3.2, 3.13), Semantic Architecture 7.3 (sections 6.6, 8.6, 9.5) and REA 2.1 (sections 12.9, 12.10); the services are specified in the VOC and Persona Solution Architecture 0.1.\n")
a("The requirements follow the three levels of REA 2.1: desired outcomes of the people who will use the capability, the features and sub-features that move them, and the shall-statements, with acceptance criteria and design parameters, that specify them. Persona instances are not part of the package: they come from VOC interviews once the services exist.\n")
a(f"![The Persona Registry as an assembly of parts from the instance graphs](/home/claude/voc/fig/fig-c-persona-registry-assembly-nt.png){{width=6.2in}}\n")
a(f"# Strategy context\n\n{ix['portfolios']['PF-EA']['name']} › {R['initiatives'][0]['name']} › {R['projects'][0]['name']} (owner {R['projects'][0]['owner']}).\n")
a("# Outcome level\n## Personas and jobs\n")
a("| Persona | Job | Kind | Job steps |\n|------|--------|----|------------|")
for j in R["jobs"]:
    steps = "; ".join(f"{s['id']} {s['name']}" for s in R["jobSteps"] if s["job"] == j["id"]) or "—"
    a(f"| {ix['personas'][j['persona']]['name']} ({j['persona']}) | {j['id']} {j['name']} | {j['kind']} | {steps} |")
a("\nAll three personas are internal customers of this capability.\n")
a("## Desired outcomes\n")
a("| ID | Desired outcome | Step | Direction | Metric |\n|-----|------------|----|----|----|")
for o in R["outcomes"]:
    a(f"| {o['id']} | {o['text']} ({o['kind'].lower()}) | {o['step']} | {o['direction']} | {o.get('metric','—')} |")
a("\n## Policies that govern them\n")
a("| ID | Policy | Kind | Source |\n|-----|-----------|---|-----|")
for p in R["policies"]: a(f"| {p['id']} | **{p['name']}.** {p['text']} | {p['kind']} | {p['source']} |")
a("\n# Requirement level: features and sub-features\n")
a("| ID | Feature | Addresses outcomes | Policies |\n|-----|----------|-----|----|")
for f in R["features"]:
    nm = ("  ↳ " if f.get("parent") else "") + f["name"] + (f". {f['description']}" if f.get("description") else "")
    a(f"| {f['id']} | {nm} | {', '.join(f['outcomes'])} | {', '.join(f['policies']) or '—'} |")
a("\n# Specification level: shall-statements\n")
a("Each shall-statement is allocated to one feature or sub-feature and addresses one outcome; its acceptance criteria are how it is verified.\n")
for r in R["reqs"]:
    a(f"## {r['id']} · {ix['features'][r['feature']]['name']}\n")
    a(f"**{r['statement']}**\n")
    a(f"| Class | Priority | Right Value | Outcome | Policies |\n|----------|---|---|----|---|\n| {r['cls']} | {r['priority']} | {r['rv']} | {r['outcome']} | {', '.join(r['policies']) or '—'} |\n")
    a(f"*Rationale.* {r['rationale']}\n")
    for c in r["criteria"]:
        ac = ix["acs"][c]; a(f"- *{c} ({ac['method']}).* {ac['text']}")
    if r["dps"]: a("- *Design parameters.* " + "; ".join(f"{d}: {ix['dps'][d]['name']}" for d in r["dps"]))
    if r.get("form"): fm = r["form"]; a(f"- *Structured form.* {fm['s']} {fm['m']} {fm['p']} {fm['o']} ({fm['cond']})")
    a("")
a("# Design elements: agents and services\n")
a("| ID | Name | Kind | Feature | Registry entry | Status |\n|----|------|---|----|------|----|")
for d in R["des"]: a(f"| {d['id']} | {d['name']} | {d['kind']} | {d['feature']} | {d['registryEntry'] or '—'} | {d['registryStatus']} |")
a("\n# Execution roadmaps\n## Semantic Services registry\n")
a("| ID | Entry | Type | Contract | Wave |\n|----|-----|---|-----------|--|")
for x in R["registryProposals"]: a(f"| {x['id']} | {x['entry']} | {x['entryType']} | {x['contract']} | {x['wave']} |")
a("\n## SKL updates\n")
a("| ID | Term | Proposed change | Fulfils |\n|----|-----|----------|----|")
for x in R["extensionRequests"]: a(f"| {x['id']} | {x['term']} | {x['proposed']} | {', '.join(x['fulfils'])} |")
a("\nThe SKL updates are delivered by the CHG-004 load set (Semantic Governance/Change Packages/CHG-004_VOC_Persona_Party/ttl).\n")
a("## SSOT change requests\n")
a("| ID | Item | Proposed | For |\n|-----|-----|----------|----|")
for x in R["ssotRequests"]: a(f"| {x['id']} | {x['name']} | {x['proposed']} | {x['req']} |")
a("\n# Traceability\n")
a("| Outcome | Features | Shall-statements |\n|---|-------|-------|")
for o in R["outcomes"]:
    fs = [f["id"] for f in R["features"] if o["id"] in f["outcomes"]]; rs = [r["id"] for r in R["reqs"] if r["outcome"] == o["id"]]
    a(f"| {o['id']} | {', '.join(fs) or '—'} | {', '.join(rs) or '—'} |")
a("\n# Loading this package\n")
a("1. Open the RE Workbench through `start.command` with GraphDB running, and open **REG Explorer**.\n2. Choose **Import requirements package** and pick `REQ-VOC-0.1.0.json`.\n3. Read the preview: new records, conflicts with records already in the REG, and references that cannot be resolved. Choose **Import into the REG**.\n4. Approve outcomes, features and shall-statements through the usual reviews (REA 2.1 section 12.6); the import approves nothing.\n")
open("/home/claude/req/REQ-VOC-0.1.0.md", "w").write("\n".join(L))
