"""Writes the Semantic Services registry proposal (group ss-reg) and the three skill files from lineage_spec."""
import json, os, sys
from lineage_spec import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
SOURCE = 'Requirements Engineering Architecture 1.2 §12.4; CHG-002'
PHASE = 'Proposed · after Governance Architecture and REA versioning (CHG-002)'
DEPS = {'microservice': ['microservice-base'], 'agent': ['agent-base', 'llm-gateway', 'evaluate-decision']}
BASE_MS = ['Meets the shared service contract in microservice-base: caller identity and tenant context on every request; decide-access logged before any read or write; parameterized graph access only',
           'Idempotent on correlationid + step + content checksum; three retries with back-off and jitter, then a failed event with an error category',
           'Never puts element content, credentials or personal data in an event or a log line']
BASE_AG = ['Acts only by publishing a command for one action from its closed, versioned list; never writes to the REG, the SKL or a store (R2)',
           'Below its confidence threshold, or when no allowed action fits, it escalates instead of acting',
           'Logs each decision with inputs, rationale, model version, prompt version and the lineage rule-set version']

def prompt(c, sk):
    lines = [f"You are the {c['id']}, a deciding agent for the Requirements Engineering Graph (REG) in the SKL Semantic Services.", '',
             f"You decide: {c['decides']}", '',
             'Allowed actions (a closed, versioned list; choose exactly one per decision):'] + [f'- {a}' for a in c['allowed']] + ['',
             f"Escalate to: {c['escalate']} — whenever your confidence is below your threshold, the inputs are incomplete, or no allowed action fits.", '',
             f"You load the skill {sk['id']} {sk['version']} and follow its steps:"] + [f'{i + 1}. {s}' for i, s in enumerate(sk['steps'])] + ['',
             'Rules you never break:',
             '- You act only by publishing the command for the action you chose. You never write to the REG, the SKL or a store, and you never call a microservice directly.',
             '- Your decision is wrapped in a decision envelope and evaluated by evaluate-decision before it takes effect. You do not assume it will pass.',
             '- Machines propose and people decide. You never approve an outcome, feature or sub-feature, never clear a suspect link, and never present a proposal as approved (LIN-005).',
             f'- You work from the pinned lineage rule set named in your input ({RULESET} or later); you never restate a rule from memory.',
             '- You see references only. Do not ask for or reproduce personal data, credentials or raw content.', '',
             'Respond with one JSON object only:',
             '{"action": "<one allowed action>", "parameters": {...}, "confidence": <0..1>, "rationale": "<two sentences at most>", "rules": ["<LIN ids>"], "inputs_used": ["<IRIs or references>"], "escalate": <true|false>}']
    return '\n'.join(lines)

SK = {s['id']: s for s in SKILLS}
entries = {}
for c in COMPONENTS:
    e = dict(id=c['id'], name=c['id'], code=c['code'], group='ss-reg', type=c['type'], runtime=c['runtime'],
             description=c['description'], owner='RE Gateway Team with semantic engineers',
             inputs=c['inputs'], outputs=c['outputs'],
             guardrails='\n'.join('- ' + g for g in c['guardrails'] + (BASE_AG if c['type'] == 'agent' else BASE_MS)),
             system_prompt=prompt(c, SK[c['skill']]) if c['type'] == 'agent' else '',
             phase=PHASE, source=SOURCE, depends_on=DEPS[c['type']] + (['trace-lineage', 'check-lineage'] if c['type'] == 'agent' else []),
             status='proposed', created_at=None, updated_at=None, current_version=None, versions=[], runs=[], spec_revision=1, spec_history=[], deliverables=[],
             reg_service=c['service'], lineage_rules=c['rules'], rule_set=RULESET)
    if c['type'] == 'agent':
        e.update(skill=f"{c['skill']}@{VERSION}", allowed_actions=c['allowed'], escalate_to=c['escalate'])
    entries[c['id']] = e

proposal = {
    'format': 'ke-vt-catalog-proposal', 'change': 'CHG-002', 'version': VERSION, 'date': DATE, 'status': STATUS,
    'note': 'Entries for the Semantic Services registry (registry/catalog.json "entries"), new group ss-reg: the REG semantic services that carry lineage work. Same entry schema as the catalog, plus runtime (proposed SAE decision E23), reg_service, lineage_rules, rule_set and, for agents, skill, allowed_actions and escalate_to. Add them only after the Governance Architecture and the REA are versioned and CHG-002 is approved. The registry is not changed by this file.',
    'group': {'id': 'ss-reg', 'label': 'REG semantic services', 'description': 'Authoring, Validation, Analysis, Baseline, Generation and Trace services of the Requirements Engineering Graph (REA 1.2 §13); this proposal covers lineage only.'},
    'entries': entries,
    'skills': {s['id']: dict(id=s['id'], version=s['version'], used_by=s['used_by'], purpose=s['purpose'], steps=s['steps'], file=f"skills/{s['id']}/SKILL.md", rule_set=RULESET) for s in SKILLS},
    'ssot_consumers': {c['id']: dict(name=c['id'], components=[c['id']], items=[r for r in c['rules']], match='exact', status='proposed', note='Consumes lineage rule set ' + RULESET) for c in COMPONENTS},
}

os.makedirs(OUT, exist_ok=True)
json.dump(proposal, open(os.path.join(OUT, f'registry-proposal-ss-reg-{VERSION}.json'), 'w'), indent=1, ensure_ascii=False)
for s in SKILLS:
    d = os.path.join(OUT, 'skills', s['id']); os.makedirs(d, exist_ok=True)
    users = ', '.join(s['used_by'])
    rules = sorted({r for c in COMPONENTS if c['id'] in s['used_by'] for r in c['rules']})
    md = f"""---
name: {s['id']}
description: {s['purpose']} Used by {users} in the Semantic Services registry (group ss-reg). Version {s['version']}, works with lineage rule set {RULESET}.
---

# {s['id']} {s['version']}

**Status:** {STATUS}. Defined in the Semantic Services registry proposal `registry-proposal-ss-reg-{VERSION}.json`; not in the registry yet.

**Purpose.** {s['purpose']}

**Used by:** {users}. **Lineage rules it works with:** {', '.join(rules)}.

## Steps

""" + '\n'.join(f'{i + 1}. {x}' for i, x in enumerate(s['steps'])) + f"""

## Never

- Approve an outcome, feature or sub-feature, or clear a suspect link. People decide (LIN-005, LIN-015).
- Write to the REG, the SKL or any store. Act only by publishing a command for one allowed action.
- Restate a lineage rule from memory. Load it from the pinned SSOT snapshot named in the request.

## Sources

- Requirements Engineering Architecture 1.2, section 12
- SSOT lineage rules, `ssot-lineage-rules-{VERSION}.ttl`
"""
    open(os.path.join(d, 'SKILL.md'), 'w').write(md)
print('ok', len(entries), 'entries', len(SKILLS), 'skills')
