"""Writes assets/re-lineage-rules.js for the RE Workbench from lineage_spec."""
import json, sys
from lineage_spec import *

out = sys.argv[1]
data = {
    'version': VERSION, 'date': DATE, 'status': STATUS, 'ruleSet': RULESET,
    'stages': [dict(key=k, label=l, classes=c, upstream=u, approver=a, tool=t) for (k, l, c, u, a, t) in STAGES],
    'rules': [dict(id=r[0], name=r[1], type=r[2], effect=r[3], effectLabel=EFFECT_LABEL[r[3]], stage=r[4], text=r[5], logic=r[6], kind=r[7], fix=r[8], comps=r[9]) for r in RULES],
    'measures': [dict(id=m[0], name=m[1], type=m[2], formula=m[3], unit=m[4], target=m[5]) for m in MEASURES],
    'components': COMPONENTS,
    'skills': SKILLS,
}
js = ("/* RE Workbench — lineage rule set, measures and registry entries (REA v1.2 §12).\n"
      "   Generated from lineage_spec.py in Semantic Governance/Change Packages/CHG-002_REG_Lineage. Do not edit by hand:\n"
      "   the SSOT items (ssot-lineage-rules-" + VERSION + ".ttl) and the registry proposal come from the same source.\n"
      "   Status: " + STATUS + ". When the SSOT snapshot carries the rule set, the REG pins it and the check-lineage\n"
      "   microservice runs the shapes; this file mirrors those rules so the workbench can check lineage offline. */\n"
      "window.RLIN_DATA = " + json.dumps(data, indent=1, ensure_ascii=False) + ";\n")
open(out, 'w').write(js)
print('wrote', out, len(js))
