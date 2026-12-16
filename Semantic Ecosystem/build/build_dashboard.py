"""Build the SAE Dashboard: one self-contained HTML page in the KE Workbench shell.

It folds in the former SAE Explorer and adds a page per member architecture, plus
Versioning, Reference documents and Release notes sections.

Inputs beside this script: dashboard_template.html, sa_style.css and ke-theme.css (a copy of
KE Workbench/assets/ke-theme.css, the KE Workbench design tokens).

Usage (from the build/ folder):
    python3 build_dashboard.py <SAE md export> <change list md export> <out.html>
Sources: the SAE master document and the SAE architecture change list (Claude Docs
Markdown exports). The registry below (VERSIONS, REFS) records where each member's
documents live in the repository; update it when a member issues a new version.
"""
import os
import json, re, sys
from urllib.parse import quote
from parse_sae import parse, inline, clean

sae_md, cl_md, out = sys.argv[1], sys.argv[2], sys.argv[3]
sae = parse(sae_md)

# ---------------------------------------------------------------- change list
members_cl, waves, cur = [], [], None
for ln in open(cl_md, encoding='utf-8').read().split('\n'):
    if ln.startswith('## '):
        name = clean(ln[3:])
        cur = None if name in ('Sequence', 'Sources') else {'name': name, 'items': []}
        if cur:
            members_cl.append(cur)
    m = re.match(r'^\*\*Wave (\d) issued ([^:]+):\*\*\s*(.*)', ln)
    if m:
        waves.append({'n': int(m.group(1)), 'date': m.group(2), 'text': inline(m.group(3))})
    m = re.match(r'^- \[([ x])\] \*\*(Meta|Kotar)\.\*\*\s*(.*)', ln)
    if m and cur:
        cur['items'].append({'done': m.group(1) == 'x', 'tag': m.group(2), 'text': inline(m.group(3))})

# ---------------------------------------------------------------- registry
ONLINE = {
    'sae': 'https://claude.ai/artifact/L1mp4Fcc41LNTmgnTtvbmj',
    'sae12': 'https://claude.ai/artifact/8zZSaWGDVM4UeU7U9prDy2',
    'ba': 'https://claude.ai/artifact/2bJ93w73Ro7vvXEKfeKfQY',
    'ba_page': 'https://claude.ai/artifact/KTiRm1apro7gT58ufYG5cv',
    'atlas': 'https://claude.ai/artifact/Q26okiq7GCoVQLV6neL3k6',
    'changes': 'https://claude.ai/artifact/Cuud47LWzT9zESieZauqWW',
    'deck': 'https://claude.ai/artifact/X2aBrtBZdvziAo2U9fumtP',
    'rea': 'https://claude.ai/artifact/9289TPApW8QLaeD4egCkmV',
    'era': 'https://claude.ai/artifact/2U94BRE5bxyivecKwk32E6',
    'catalog': 'https://claude.ai/artifact/HP2g5g5GxwngLUoHQ5R944',
    'sa_explorer': 'https://claude.ai/artifact/CyyiC8nVMg3oKxdLGduZwK',
    'sa_walk': 'https://claude.ai/artifact/Q8ecGLiZZrvwHR3Q6bge63',
}
# key: member key; cl: change-list heading; own: SAE 6.1 row; lc: SAE 9.2 row; ad: SAE 13 row; slot: colour
MEMBERS = [
    {'key': 'bus', 'code': 'BA', 'name': 'Business Architecture', 'short': 'Business', 'sub': '5.6', 'cl': 'Business Architecture',
     'own': 'Business', 'lc': 'Business', 'ad': 'Business Architecture', 'slot': 6},
    {'key': 'sem', 'code': 'SA', 'name': 'Semantic Architecture', 'short': 'Semantic', 'sub': '5.1', 'cl': 'Semantic Architecture',
     'own': 'Semantic', 'lc': 'Semantic', 'ad': 'Semantic Architecture', 'slot': 1},
    {'key': 'req', 'code': 'RE', 'name': 'Requirements Engineering Architecture', 'short': 'Requirements', 'sub': '5.2',
     'cl': 'Requirements Engineering Architecture', 'own': 'Requirements', 'lc': 'Requirements', 'ad': 'Requirements Engineering', 'slot': 2},
    {'key': 'gov', 'code': 'GV', 'name': 'Governance Architecture (SSOT)', 'short': 'Governance', 'sub': '5.3',
     'title': 'Governance Architecture (Policy & SSOT)',
     'cl': 'Governance Architecture (SSOT)', 'own': 'Governance', 'lc': 'Governance', 'ad': 'Governance Architecture', 'slot': 3},
    {'key': 'tom', 'code': 'TM', 'name': 'Target Operating Model', 'short': 'Operating model', 'sub': '5.4',
     'cl': 'Target Operating Model', 'own': 'Operating model', 'lc': 'Operating model', 'ad': 'Target Operating Model', 'slot': 4},
    {'key': 'ssa', 'code': 'SS', 'name': 'Semantic Services Architecture (SSA)', 'short': 'Semantic Services', 'sub': '5.5',
     'cl': 'Semantic Services Architecture (SSA)', 'own': 'Semantic services', 'lc': 'Semantic services',
     'ad': 'Semantic Services', 'slot': 5},
]
# document versions, newest first per member (dates from the SAE sources table and the member documents)
VERSIONS = [
    ('sae', 'Semantic Architecture Ecosystem (SAE)', '2.0', '14 Dec 2026', '1.2', '12 Dec 2026'),
    ('bus', 'Business Architecture', '1.1 (draft)', '14 Dec 2026', '1.0', '14 Dec 2026'),
    ('sem', 'Semantic Architecture', '7.2', '12 Dec 2026', '7.1', '6 Dec 2026'),
    ('req', 'Requirements Engineering Architecture', '1.1', '12 Dec 2026', '1.0 (draft)', '11 Dec 2026'),
    ('gov', 'SSOT Logic Architecture', 'v4', '12 Dec 2026', 'v3', '3 Dec 2026'),
    ('gov', 'SSOT Catalog', '1.1', '12 Dec 2026', 'first issue', '3 Dec 2026'),
    ('tom', 'TOM Architecture', '1.6 (draft)', '12 Dec 2026', '1.5 (draft)', '20 Nov 2026'),
    ('ssa', 'Semantic Services Architecture', '2.1', '15 Dec 2026', 'Engineering Realization Architecture (ERA) 2.0', '12 Dec 2026'),
]
# reference documents: (member, title, kind, repo path relative to the repository root, or None, online url or None)
REFS = [
    ('sae', 'SAE, version 2.0 (PDF)', 'Current', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.0.pdf', ONLINE['sae']),
    ('sae', 'SAE, version 2.0 (Word)', 'Current', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.0.docx', None),
    ('sae', 'SAE, version 2.0 (Markdown master export)', 'Current', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.0.md', None),
    ('sae', 'SAE architecture change list (Markdown export)', 'Companion', 'Semantic Ecosystem/SAE_architecture_change_list.md', None),
    ('sae', 'SAE Dashboard (this page)', 'Companion', 'Semantic Ecosystem/SAE Dashboard.html', None),
    ('sae', 'Semantic architecture ecosystem deck', 'Companion', 'Semantic Ecosystem/Semantic architecture ecosystem.pptx', ONLINE['deck']),
    ('sae', 'SAE, version 1.2 (PDF)', 'Previous', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v1.2.pdf', ONLINE['sae12']),
    ('sae', 'SAE, version 1.1 (PDF)', 'Previous', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v1.1.pdf', None),
    ('sae', 'SAE, version 1.0 (PDF)', 'Previous', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v1.0.pdf', None),
    ('bus', 'Business Architecture 1.1 draft (PDF)', 'Current', 'Business Architecture/Business_Architecture_v1.1.pdf', ONLINE['ba']),
    ('bus', 'Business Architecture 1.1 draft (Word)', 'Current', 'Business Architecture/Business_Architecture_v1.1.docx', None),
    ('bus', 'Business Architecture 1.1 draft (Markdown)', 'Current', 'Business Architecture/Business_Architecture_v1.1.md', None),
    ('bus', 'Business Architecture page', 'Companion', 'Business Architecture/Business Architecture.html', ONLINE['ba_page']),
    ('bus', 'PEO Business Architecture Atlas (demo v1.0)', 'Tool', 'Business Architecture/PEO Business Architecture Atlas.html', ONLINE['atlas']),
    ('bus', 'Business Architecture 1.0 (PDF)', 'Previous', 'Business Architecture/Business_Architecture_v1.0.pdf', None),
    ('sem', 'Semantic Architecture 7.2 (PDF)', 'Current', 'Semantic Architecture/Semantic_Architecture_v7.2.pdf', None),
    ('sem', 'Semantic Architecture 7.2 (Word)', 'Current', 'Semantic Architecture/Semantic_Architecture_v7.2.docx', None),
    ('sem', 'Semantic Architecture Explorer', 'Companion', 'Semantic Architecture/Semantic Architecture Explorer.html', ONLINE['sa_explorer']),
    ('sem', 'Semantic Architecture Walkthrough', 'Companion', 'Semantic Architecture/Semantic Architecture Walkthrough.html', ONLINE['sa_walk']),
    ('sem', 'Semantic Architecture 7.1 (PDF)', 'Previous', 'Semantic Architecture/Semantic_Architecture_v7.1.pdf', None),
    ('req', 'Requirements Engineering Architecture 1.1 (PDF)', 'Current', 'KE Requirements/Requirements Engineering Architecture v1.1.pdf', ONLINE['rea']),
    ('req', 'Requirements Engineering Architecture 1.1 (Word)', 'Current', 'KE Requirements/Requirements Engineering Architecture v1.1.docx', None),
    ('req', 'RE Workbench (run with proxy.py)', 'Tool', 'KE Requirements/RE Workbench/index.html', None),
    ('req', 'REG lifecycle ontology', 'Tool', 'KE Requirements/RE Workbench/ontology/reg-ontology.ttl', None),
    ('req', 'Requirements Engineering Architecture 1.0 (PDF)', 'Previous', 'KE Requirements/Requirements Engineering Architecture v1.0.pdf', None),
    ('gov', 'SSOT Logic Architecture v4 (PDF)', 'Current', 'Semantic Architecture/Governance SSOT/SSOT_Logic_Architecture_v4.pdf', None),
    ('gov', 'SSOT Logic Architecture v4 (Word)', 'Current', 'Semantic Architecture/Governance SSOT/SSOT_Logic_Architecture_v4.docx', None),
    ('gov', 'SSOT Catalog 1.1 (PDF)', 'Current', 'Semantic Architecture/Governance SSOT/SSOT_Catalog_v1.1.pdf', ONLINE['catalog']),
    ('gov', 'SSOT Dashboard prototype', 'Tool', 'Semantic Architecture/Governance SSOT/SSOT_Dashboard_Prototype.html', None),
    ('gov', 'SSOT Logic Architecture v3 (Word)', 'Previous', 'Semantic Architecture/Governance SSOT/SSOT_Logic_Architecture_v3.docx', None),
    ('tom', 'TOM Architecture 1.6 draft (PDF)', 'Current', 'Semantic TOM/TOM_Architecture_v1.6_DRAFT.pdf', None),
    ('tom', 'TOM Architecture 1.6 draft (Word)', 'Current', 'Semantic TOM/TOM_Architecture_v1.6_DRAFT.docx', None),
    ('tom', 'TOM working demo 1.5', 'Tool', 'Semantic TOM/TOM_Working_Demo_v1.5.html', None),
    ('tom', 'TOM Architecture 1.5 draft (PDF)', 'Previous', 'Semantic TOM/TOM_Architecture_v1.5_DRAFT.pdf', None),
    ('ssa', 'Semantic Services Architecture 2.1 (PDF)', 'Current', 'KE Semantic Services/Semantic Services Architecture v2.1.pdf', None),
    ('ssa', 'Semantic Services Architecture 2.1 (Word)', 'Current', 'KE Semantic Services/Semantic Services Architecture v2.1.docx', None),
    ('ssa', 'Semantic Services workbench (Virtual Team; run with proxy.py)', 'Tool', 'KE Semantic Services/index.html', None),
    ('ssa', 'Workbench release notes', 'Tool', 'KE Semantic Services/RELEASE_NOTES.md', None),
    ('ssa', 'Engineering Realization Architecture 2.0 (PDF)', 'Previous', 'KE Semantic Services/Engineering Realization Architecture v2.0.pdf', ONLINE['era']),
    ('ssa', 'Virtual Engineering Team & Agentic Fabric Specification (version 1)', 'Previous',
     'KE Semantic Services/Virtual Engineering Team & Agentic Fabric Specification.pdf', None),
]


# each member's own HTML pages: (label, repo path, online url or None); the first is opened from the navigator
HTML_PAGES = {
    'bus': [('Business Architecture page', 'Business Architecture/Business Architecture.html', ONLINE['ba_page']),
            ('PEO Business Architecture Atlas', 'Business Architecture/PEO Business Architecture Atlas.html', ONLINE['atlas'])],
    'sem': [('KE Workbench', 'KE Workbench/index.html', None)],
    'req': [('RE Workbench', 'KE Requirements/RE Workbench/index.html', None)],
    'gov': [('KE Governance', 'Semantic Governance/KE Governance.html', None)],
    'tom': [('TOM working demo 1.5', 'Semantic TOM/TOM_Working_Demo_v1.5.html', None),
            ('TOM Part 3 working demo 1.5', 'Semantic TOM/TOM_Part3_Working_Demo_v1.5.html', None)],
    'ssa': [('Semantic Services Architecture', 'KE Semantic Services/index.html', None)],
}
# HTML pages that need a server for their live data, with the note shown on their button
WORKBENCH = {'KE Requirements/RE Workbench/index.html': 'live data: start.command',
             'KE Workbench/index.html': 'live data: start.command',
             'Semantic Governance/KE Governance.html': 'live data: start.command',
             'KE Semantic Services/index.html': 'live data: start.command'}


# HTML pages that open in the dashboard's own tab instead of a new one
SAME_TAB = {'KE Requirements/RE Workbench/index.html', 'Semantic Governance/KE Governance.html',
            'Semantic TOM/TOM_Working_Demo_v1.5.html', 'Semantic TOM/TOM_Part3_Working_Demo_v1.5.html',
            'KE Semantic Services/index.html',
            'Business Architecture/Business Architecture.html', 'Business Architecture/PEO Business Architecture Atlas.html',
            'KE Workbench/index.html'}


# Links are relative to the page, inside the repository; the repository is laid out like the website
# (ke.enablingvalue.com), so the same links work locally and online. ROOT stands for the way up to the
# repository root from each generated page: ../ from the SAE Dashboard, ../../ from KE Governance's pages.
ROOT = '@@ROOT@@'
GH_REPO = 'https://github.com/jeffw5/Knowledge-Engineering'


def href(path):
    """Relative address of a repository file, from the generated page."""
    return ROOT + '/'.join(quote(p) for p in path.split('/'))


refs = [{'m': m, 'title': t, 'kind': k, 'path': p, 'href': href(p)} for m, t, k, p, u in REFS if p]
versions = [{'m': m, 'doc': d, 'cur': c, 'date': dt, 'prev': p, 'pdate': pd} for m, d, c, dt, p, pd in VERSIONS]
for mb in MEMBERS:
    mb['html'] = [{'label': l, 'path': p, 'href': href(p), 'wb': WORKBENCH.get(p, ''), 'same': p in SAME_TAB} for l, p, u in HTML_PAGES[mb['key']]]
    cl = next((c for c in members_cl if c['name'] == mb['cl']), {'items': []})
    mb['items'] = cl['items']

data = {'doc': sae, 'members': MEMBERS, 'waves': waves, 'refs': refs, 'versions': versions,
        'changes': href('Semantic Ecosystem/SAE_architecture_change_list.md'), 'repo': GH_REPO, 'dash': href('Semantic Ecosystem/SAE Dashboard.html'),
        'repo_paths': sorted({r['path'] for r in refs if r['path']} | {p for v in HTML_PAGES.values() for _, p, _ in v})}
# links in the SAE text point at claude.ai copies; point them at the same documents in the repository
TO_GITHUB = {
    ONLINE['sae']: 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.0.pdf',
    ONLINE['sae12']: 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v1.2.pdf',
    ONLINE['ba']: 'Business Architecture/Business_Architecture_v1.1.pdf',
    ONLINE['ba_page']: 'Business Architecture/Business Architecture.html',
    ONLINE['atlas']: 'Business Architecture/PEO Business Architecture Atlas.html',
    ONLINE['changes']: 'Semantic Ecosystem/SAE_architecture_change_list.md',
    ONLINE['deck']: 'Semantic Ecosystem/Semantic architecture ecosystem.pptx',
    ONLINE['rea']: 'KE Requirements/Requirements Engineering Architecture v1.1.pdf',
    ONLINE['era']: 'KE Semantic Services/Engineering Realization Architecture v2.0.pdf',
    ONLINE['catalog']: 'Semantic Architecture/Governance SSOT/SSOT_Catalog_v1.1.pdf',
    ONLINE['sa_explorer']: 'Semantic Architecture/Semantic Architecture Explorer.html',
    ONLINE['sa_walk']: 'Semantic Architecture/Semantic Architecture Walkthrough.html',
    'https://claude.ai/artifact/2YkytWQznzakLdsVE38rxk': 'Semantic Ecosystem/SAE Dashboard.html',
}
model = json.dumps(data, ensure_ascii=False)
for url, path in TO_GITHUB.items():
    model = model.replace(url, href(path))
left = re.findall(r'https://claude\.ai/artifact/\w+', model)
if left:
    print('warning: claude.ai links with no repository file:', sorted(set(left)))
model = model.replace('</', '<\\/')
m = re.search(r'Version (\d+\.\d+)', sae['title'])
version = m.group(1) if m else '?'

HTML = open('dashboard_template.html', encoding='utf-8').read()
css = open('sa_style.css', encoding='utf-8').read()
ke = open('ke-theme.css', encoding='utf-8').read()  # copy of KE Workbench/assets/ke-theme.css
base = HTML.replace('__KETHEME__', ke).replace('__CSS__', css).replace('__MODEL__', model).replace('__VERSION__', version)
html = base.replace('__EMBED__', 'null').replace('__HEADEXTRA__', '').replace(ROOT, '../')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes; SAE', version, '; refs', len(refs))

# --governance <Semantic Governance folder>: the Overview, Reference Docs and Release Notes pages of KE Governance
# (Semantic Governance/KE Governance.html), one view each of the Governance member, in the workbench look.
# They go in its KE Governance/ subfolder and reach the workbench as ../../KE Workbench/ (relative to the repository).
if '--governance' in sys.argv:
    sg = sys.argv[sys.argv.index('--governance') + 1]
    os.makedirs(os.path.join(sg, 'KE Governance'), exist_ok=True)
    for view, name in (('overview', 'governance-overview'), ('refs', 'governance-reference'), ('releases', 'governance-releases')):
        page = base.replace('__EMBED__', json.dumps({'m': 'gov', 'view': view})).replace(
            '__HEADEXTRA__', '<script src="../../KE Workbench/assets/ke-bridge.js"></script>').replace(ROOT, '../../')
        path = os.path.join(sg, 'KE Governance', name + '.html')
        open(path, 'w', encoding='utf-8').write(page)
        print('wrote', path, len(page), 'bytes')
if len(sys.argv) > 4 and sys.argv[4] == '--paths':
    print('\n'.join(data['repo_paths']))
