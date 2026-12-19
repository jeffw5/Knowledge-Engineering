"""Build the Business Architecture page: one self-contained HTML file in the KE Workbench shell.

The page is a companion of the Business Architecture document and carries its version. It has
a left-hand navigator of the document's sections and the ten interactive views of the PEO
Business Architecture Atlas, rebuilt in the same shell as the SAE Dashboard.

Usage (from Business Architecture/build):
    python3 build_ba.py <Business Architecture md export> <PEO Atlas html> <out.html>
Inputs beside this script: ba_template.html, parse_sae.py, sa_style.css and ke-theme.css
(a copy of KE Workbench/assets/ke-theme.css).
"""
import sys; sys.dont_write_bytecode = True
import json, re, sys
from urllib.parse import quote
from parse_sae import parse

md, atlas_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
doc = parse(md)
m = re.search(r'Version (\d+\.\d+)', doc['title'])
version = m.group(1) if m else '?'

# ---------------------------------------------------------------- the Atlas
atlas = open(atlas_path, encoding='utf-8').read()
acss = re.search(r'<style>(.*?)</style>', atlas, re.S).group(1)
ajs = re.search(r'<script>(.*?)</script>', atlas, re.S).group(1)

SKIP = re.compile(r'^\s*(:root|\*|html|body|header\.top|\.top |\.top\.|\.brandmark|\.brandtext|\.doctag|nav\.views|footer|main\b|\.wrap\b)')


def scope(css):
    """Prefix every Atlas rule with .atlas, drop its page chrome, keep @media blocks."""
    out, i = [], 0
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    while i < len(css):
        j = css.find('{', i)
        if j < 0:
            break
        sel = css[i:j].strip()
        if sel.startswith('@media'):
            depth, k = 1, j + 1
            while depth:
                depth += {'{': 1, '}': -1}.get(css[k], 0)
                k += 1
            out.append(sel + '{' + scope(css[j + 1:k - 1]) + '}')
            i = k
            continue
        k = css.find('}', j)
        body = css[j + 1:k]
        i = k + 1
        if SKIP.match(sel):
            continue
        sels = ','.join('.atlas ' + s.strip() for s in sel.split(','))
        out.append(sels + '{' + body + '}')
    return '\n'.join(out)


atlas_css = scope(acss).replace('background:#fff', 'background:var(--surface)')
# goals sit on the dark navy in both themes; navy2 becomes a text colour in dark mode
atlas_css = atlas_css.replace('.atlas .sm.goal{background:var(--navy2);', '.atlas .sm.goal{background:var(--navy);')

js = ajs
# no page router of its own: the shell routes, and calls ATLAS.render(view)
js = re.sub(r'/\* =+ router =+ \*/.*$', '', js, flags=re.S)
js += r'''
document.addEventListener('click',ev=>{const g=ev.target.closest('.atlas [data-goto]');if(g){ev.preventDefault();const id=g.dataset.goto;if(GR&&GR.V&&GR.V.has(id))GR.select(id);else side(id);return;}
  const s=ev.target.closest('.atlas [data-simfrom]');if(s){const id=s.dataset.simfrom;const t=NODE[id].t;SIMIN={type:t==='project'?'delay':t,target:id,amt:t==='project'?2:80};
    if(location.hash==='#simulate')window.ATLAS.render('simulate');else location.hash='simulate';}});
window.ATLAS={render:function(k){document.getElementById('view').onclick=null;GR=null;R[k]();},DATA:DATA,EDGES:EDGES,byType:byType,BASE:BASE,TY:TY,
  clearSim:function(){SIM={};}};
'''
js = '(function(){\n' + js + '\n})();'
assert 'route();' not in js.split('window.ATLAS')[0][-200:]

# ---------------------------------------------------------------- registry
GH_REPO = 'https://github.com/jeffw5/Knowledge-Engineering/blob/main/'
GH_PAGES = 'https://ke.enablingvalue.com/'


def href(path):
    enc = '/'.join(quote(p) for p in path.split('/'))
    return (GH_PAGES if path.lower().endswith('.html') else GH_REPO) + enc


V = version
REFS = [
    ('Business Architecture, version %s (PDF)' % V, 'Current', 'Business Architecture/Business_Architecture_v%s.pdf' % V),
    ('Business Architecture, version %s (Word)' % V, 'Current', 'Business Architecture/Business_Architecture_v%s.docx' % V),
    ('Business Architecture, version %s (Markdown master export)' % V, 'Current', 'Business Architecture/Business_Architecture_v%s.md' % V),
    ('Business Architecture (this page)', 'Companion', 'Business Architecture/Business Architecture.html'),
    ('PEO Business Architecture Atlas, demo v1.0', 'Source', 'Business Architecture/PEO Business Architecture Atlas.html'),
    ('Agility Is a Decision Speed Problem', 'Source', 'Business Architecture/Agility Is a Decision Speed Problem.docx'),
    ('HSGA Build-Out PLM Roadmap: HR360', 'Related', 'KE Roadmap/HSGA Build-Out PLM Roadmap HR360.pdf'),
    ('Semantic Architecture Roadmap', 'Related', 'KE Roadmap/Semantic Architecture Roadmap.html'),
    ('HSGA Governance Overview', 'Related', 'KE Roadmap/overview.html'),
    ('SUDO Agility Blueprint', 'Related', 'KE Roadmap/SUDO Agility Blueprint.html'),
    ('Business Architecture, version 1.1 (PDF)', 'Superseded', 'Business Architecture/Business_Architecture_v1.1.pdf'),
    ('Business Architecture, version 1.0 (PDF)', 'Superseded', 'Business Architecture/Business_Architecture_v1.0.pdf'),
    ('Business Architecture metamodel: strategy and change (BIZBOK and Gartner)', 'Related', 'Business Architecture/Business_Architecture_metamodel.pdf'),
    ('Semantic Architecture Ecosystem (SAE), version 2.0', 'Related', 'Semantic Ecosystem/Semantic_Architecture_Ecosystem_v2.0.pdf'),
    ('SAE Dashboard', 'Related', 'Semantic Ecosystem/SAE Dashboard.html'),
    ('Semantic Architecture 7.2', 'Related', 'Semantic Architecture/Semantic_Architecture_v7.2.pdf'),
]
refs = [{'title': t, 'kind': k, 'path': p, 'href': href(p)} for t, k, p in REFS]
data = {'doc': doc, 'refs': refs, 'repo': GH_REPO.replace('/blob/main/', ''), 'pages': GH_PAGES,
        'repo_paths': [r['path'] for r in refs]}
model = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

# The Execution group embeds the roadmap page of the KE Roadmap app (KE Roadmap/app). Its pages call the app's own
# API, so the page is loaded from the running app, not as a file.
ROADMAP_SRC = 'http://127.0.0.1:3002/web/roadmap.html'
if '--roadmap-src' in sys.argv:
    ROADMAP_SRC = sys.argv[sys.argv.index('--roadmap-src') + 1]
HTML = open('ba_template.html', encoding='utf-8').read()
html = (HTML.replace('__KETHEME__', open('ke-theme.css', encoding='utf-8').read())
        .replace('__CSS__', open('sa_style.css', encoding='utf-8').read())
        .replace('__ATLAS_CSS__', atlas_css)
        .replace('__ATLAS_JS__', js.replace('</', '<\\/'))
        .replace('__MODEL__', model).replace('__VERSION__', version)
        .replace('__ROADMAP_SRC__', ROADMAP_SRC))
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes; Business Architecture', version)
if '--paths' in sys.argv:
    print('\n'.join(data['repo_paths']))
