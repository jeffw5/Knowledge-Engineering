"""Render the Semantic Architecture master (v71.md) as the KE Workbench reference page.

The page is generated, never edited by hand (section 14.3). Re-run after every change to the master.
"""
import html
import os
import re
import shutil
import subprocess
from PIL import Image

W = "/home/claude/hsga/work/"
FIGS = "/home/claude/hsga/figs/"
OUT = "/home/claude/hsga/wb/tools/"
ASSET_DIR = "semantic-architecture/"
import os
VERSION, DATE, STATUS = os.environ.get("SA_VERSION", "7.1"), "6 December 2026", "Draft"
WALKTHROUGH = "https://claude.ai/artifact/Q8ecGLiZZrvwHR3Q6bge63"

os.makedirs(OUT + ASSET_DIR, exist_ok=True)
for f in os.listdir(OUT + ASSET_DIR):
    os.remove(OUT + ASSET_DIR + f)

md = open(W + "v" + VERSION.replace(".", "") + ".md", encoding="utf8").read()
# drop the title and byline; the page header carries them
md = re.sub(r"\A# .*\n+.*@jeffrey\n+", "", md)


def fig_src(m):
    name = m.group(1)
    stem = name.rsplit(".", 1)[0]
    if os.path.exists(FIGS + stem + ".svg") and stem.startswith("fig"):
        shutil.copy(FIGS + stem + ".svg", OUT + ASSET_DIR + stem + ".svg")
        return f"![]({ASSET_DIR}{stem}.svg)"
    im = Image.open(W + "media/" + name).convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(OUT + ASSET_DIR + stem + ".webp", "WEBP", quality=88, method=6)
    return f"![]({ASSET_DIR}{stem}.webp)"


md = re.sub(r"!\[\]\(media/([A-Za-z0-9_.]+)\)\{[^}]*\}", fig_src, md)
body = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md, capture_output=True,
                      text=True, check=True).stdout

# figures: image paragraph followed by an italic caption paragraph
body = re.sub(r'<p><img src="([^"]+)" /></p>\s*<p><em>(Figure [^<]*(?:<[^>]+>[^<]*)*?)</em></p>',
              lambda m: f'<figure><a href="{m.group(1)}" target="_blank" rel="noopener"><img src="{m.group(1)}" '
                        f'alt="{html.escape(re.sub("<[^>]+>", "", m.group(2)), quote=True)}" loading="lazy"></a>'
                        f'<figcaption>{m.group(2)}</figcaption></figure>', body)
body = re.sub(r'<p><img src="([^"]+)" /></p>', r'<figure><img src="\1" alt="" loading="lazy"></figure>', body)
body = re.sub(r"<table[^>]*>", '<div class="tw"><table>', body).replace("</table>", "</table></div>")
body = re.sub(r"<colgroup>.*?</colgroup>", "", body, flags=re.S)

# table of contents from h2 and h3
toc, cur = [], None
for lvl, hid, txt in re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body):
    t = re.sub("<[^>]+>", "", txt)
    if lvl == "2":
        cur = {"id": hid, "t": t, "c": []}
        toc.append(cur)
    elif cur:
        cur["c"].append({"id": hid, "t": t})
nav = "".join(
    f'<li><a href="#{e["id"]}">{html.escape(e["t"])}</a>'
    + (f'<ul>{"".join(f"<li><a href=\"#{c["id"]}\">{html.escape(c["t"])}</a></li>" for c in e["c"])}</ul>'
       if e["c"] else "")
    + "</li>" for e in toc)
nfig = len(re.findall(r"<figure>", body))
ndec = len(set(re.findall(r"<td>(D\d+)</td>", body)))

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Semantic Architecture v{VERSION}</title>
<link rel="stylesheet" href="../assets/ke-theme.css">
<script src="../assets/ke-bridge.js"></script>
<style>
/* VOICE: the master document, set as a well-made reference manual
   IDEA: a bound specification with a running index down the left
   PICTURE: the document's own figures, white plates on the page
   COLOUR and TYPE: workbench tokens (ke-theme.css), Liberation Sans as in the Word edition
   LAYOUT: sticky contents rail and search left, 760px reading column right; rail folds away below 960px */
*,*::before,*::after{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:16px}}
body{{margin:0;font:15px/1.6 var(--ke-sans);background:var(--ke-bg);color:var(--ke-ink);-webkit-font-smoothing:antialiased;overflow-x:clip}}
a{{color:var(--ke-accent)}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
.shell{{display:grid;grid-template-columns:300px minmax(0,1fr);min-height:100vh}}
.rail{{position:sticky;top:0;height:100vh;overflow:auto;border-right:1px solid var(--ke-line);background:var(--ke-surface);padding:20px 16px 40px}}
.rail .doc{{font-weight:700;font-size:15px;line-height:1.3}}
.rail .ver{{font-size:12px;color:var(--ke-muted);margin:4px 0 14px}}
.rail input{{width:100%;font:inherit;font-size:16px;padding:9px 11px;border:1px solid var(--ke-line);border-radius:var(--ke-radius);background:var(--ke-sunk);color:var(--ke-ink)}}
.rail input:focus-visible{{outline:2px solid var(--ke-accent);outline-offset:1px}}
.hits{{font-size:12px;color:var(--ke-muted);margin:6px 2px 10px;min-height:18px}}
.rail ul{{list-style:none;margin:0;padding:0}}
.rail li a{{display:block;padding:5px 8px;border-radius:5px;text-decoration:none;color:var(--ke-ink2);font-size:13.5px;line-height:1.35}}
.rail li a:hover{{background:var(--ke-accent-soft);color:var(--ke-ink)}}
.rail li a.on{{background:var(--ke-accent-soft);color:var(--ke-accent);font-weight:700}}
.rail li ul a{{padding-left:20px;font-size:12.5px;color:var(--ke-muted)}}
.rail li ul{{display:none}}.rail li.open>ul{{display:block}}
.main{{padding:28px clamp(16px,4vw,56px) 80px}}
.col{{max-width:820px}}
.stamp{{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;font-size:12.5px;color:var(--ke-muted);padding:10px 14px;border:1px solid var(--ke-line);border-radius:var(--ke-radius-lg);background:var(--ke-surface)}}
.stamp b{{color:var(--ke-ink)}}.stamp .draft{{color:var(--ke-draft);font-weight:700;letter-spacing:.06em}}
.top h1{{font-size:clamp(30px,4vw,42px);line-height:1.08;letter-spacing:-.015em;margin:22px 0 8px;text-wrap:balance}}
.top p{{font-size:16px;color:var(--ke-ink2);margin:0 0 18px;max-width:680px}}
.facts{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border:1px solid var(--ke-line);border-radius:var(--ke-radius-lg);background:var(--ke-surface);overflow:hidden;margin-bottom:12px}}
.facts div{{padding:12px 14px;border-left:1px solid var(--ke-line-soft)}}.facts div:first-child{{border-left:0}}
.facts b{{display:block;font-size:22px;line-height:1.2}}.facts span{{font-size:12px;color:var(--ke-muted)}}
@media(max-width:600px){{.facts{{grid-template-columns:repeat(2,minmax(0,1fr))}}.facts div:nth-child(3){{border-left:0}}}}
</style>
</head>
<body>
<div class="shell">
<nav class="rail ke-rail" aria-label="Contents">
  <div class="doc">Semantic Architecture</div>
  <div class="ver">Version {VERSION} · {DATE} · {STATUS}</div>
  <input id="q" type="search" placeholder="Search the document" aria-label="Search the document">
  <div class="hits" id="hits"></div>
  <ul id="toc">{nav}</ul>
</nav>
<main class="main">
<div class="col">
<header class="top">
  <div class="stamp"><span class="draft">{STATUS.upper()}</span><span>Master document</span><span><b>v{VERSION}</b> · built {DATE}</span><span>Generated from the master; do not edit this page</span></div>
  <h1>Semantic Architecture v{VERSION}</h1>
  <p>The master for the semantic knowledge layer, its services and the governed conversational and decision intelligence that runs on the fabric. Titled HSGA up to version 7.0. The <a href="{WALKTHROUGH}" target="_blank" rel="noopener">Walkthrough</a> (guided overview), the <a href="semantic-architecture-explorer.html">Explorer</a> (engineering reference) and the <a href="../docs/Semantic_Architecture_v{VERSION}.pdf" target="_blank" rel="noopener">PDF edition</a> are built from this document.</p>
  <div class="facts"><div><b>{len(toc)}</b><span>sections and addenda</span></div><div><b>{nfig}</b><span>figures</span></div><div><b>{ndec}</b><span>decisions in the register</span></div><div><b>{VERSION}</b><span>master for the Walkthrough and Explorer</span></div></div>
</header>
<style>
.doc h2{{font-size:26px;line-height:1.2;margin:56px 0 12px;padding-top:14px;border-top:2px solid var(--ke-ink);text-wrap:balance}}
.doc h3{{font-size:19px;line-height:1.3;margin:34px 0 8px;color:var(--ke-accent)}}
.doc h4{{font-size:15.5px;margin:24px 0 6px}}
.doc p,.doc li{{max-width:72ch}}
.doc ul,.doc ol{{padding-left:22px}}
.doc li{{margin:4px 0}}
.doc code{{font-family:var(--ke-mono);font-size:.88em;background:var(--ke-sunk);padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}}
.doc pre{{background:var(--ke-sunk);border:1px solid var(--ke-line);border-radius:var(--ke-radius);padding:12px 14px;overflow-x:auto;font-size:12.5px;line-height:1.5}}
.doc pre code{{background:none;padding:0}}
.tw{{overflow-x:auto;margin:14px 0 18px;border:1px solid var(--ke-line);border-radius:var(--ke-radius)}}
.doc table{{border-collapse:collapse;width:100%;font-size:13px;line-height:1.45;background:var(--ke-surface)}}
.doc th{{text-align:left;background:#1F3A5F;color:#fff;padding:8px 10px;font-weight:700;vertical-align:bottom}}
.doc td{{padding:7px 10px;border-top:1px solid var(--ke-line-soft);vertical-align:top}}
.doc tbody tr:nth-child(even) td{{background:var(--ke-sunk)}}
.doc th strong{{font-weight:700}}
.doc figure{{margin:22px 0;padding:14px;background:#fff;border:1px solid var(--ke-line);border-radius:var(--ke-radius-lg)}}
.doc figure img{{display:block;width:100%;height:auto}}
.doc figcaption{{font-size:13px;color:#4B5563;margin-top:10px;font-style:italic}}
.doc blockquote{{margin:12px 0;padding:4px 14px;border-left:3px solid var(--ke-line);color:var(--ke-ink2)}}
mark{{background:var(--ke-warn-soft);color:inherit;border-radius:2px}}
.doc section.hide{{display:none}}
@media(max-width:960px){{.shell{{display:block}}.rail{{position:static;height:auto;border-right:0;border-bottom:1px solid var(--ke-line)}}.rail #toc{{max-height:260px;overflow:auto}}}}
@media(max-width:600px){{.doc td,.doc th{{min-width:9.5em}}.doc td:first-child{{min-width:7em}}}}
@media print{{.rail{{display:none}}.shell{{display:block}}}}
</style>
<article class="doc" id="doc">
{body}
</article>
<p style="margin-top:48px;font-size:12.5px;color:var(--ke-muted)">Semantic Architecture v{VERSION} · {STATUS} · {DATE}. Generated from the master document; change the master, then rebuild this page (section 14.3).</p>
</div>
</main>
</div>
<script>
{{
const doc=document.getElementById('doc'),q=document.getElementById('q'),hits=document.getElementById('hits');
const links=[...document.querySelectorAll('#toc a')];
const byId=new Map(links.map(a=>[a.getAttribute('href').slice(1),a]));
const heads=[...doc.querySelectorAll('h2[id],h3[id]')];
let lastOn=null;
const spy=new IntersectionObserver(es=>{{for(const e of es){{if(e.isIntersecting){{const a=byId.get(e.target.id);if(!a)continue;
  if(lastOn)lastOn.classList.remove('on');a.classList.add('on');lastOn=a;
  document.querySelectorAll('#toc li.open').forEach(li=>li.classList.remove('open'));
  const top=a.closest('#toc>li');if(top)top.classList.add('open');}}}}}},{{rootMargin:'0px 0px -75% 0px'}});
heads.forEach(h=>spy.observe(h));
const blocks=[...doc.querySelectorAll('p,li,td,th,figcaption,h2,h3,h4')];
const orig=new Map();
function clear(){{for(const[el,h]of orig)el.innerHTML=h;orig.clear();}}
function esc(s){{return s.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&');}}
let t=null;
q.addEventListener('input',()=>{{clearTimeout(t);t=setTimeout(run,180);}});
q.addEventListener('keydown',e=>{{if(e.key==='Enter'){{const m=doc.querySelector('mark');if(m)m.scrollIntoView({{block:'center'}});}}}});
function run(){{
  clear();const v=q.value.trim();if(v.length<2){{hits.textContent='';return;}}
  const re=new RegExp(esc(v),'gi');let n=0,first=null;
  for(const el of blocks){{if(el.querySelector('p,li,td,table'))continue;const txt=el.textContent;if(!re.test(txt))continue;re.lastIndex=0;
    orig.set(el,el.innerHTML);
    const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);const nodes=[];while(w.nextNode())nodes.push(w.currentNode);
    for(const node of nodes){{const s=node.nodeValue;if(!re.test(s)){{re.lastIndex=0;continue;}}re.lastIndex=0;
      const f=document.createDocumentFragment();let i=0;s.replace(re,(m,o)=>{{f.append(s.slice(i,o));const k=document.createElement('mark');k.textContent=m;f.append(k);i=o+m.length;n++;return m;}});
      f.append(s.slice(i));node.replaceWith(f);}}
    if(!first)first=el;}}
  hits.textContent=n?n+' match'+(n>1?'es':'')+' · Enter to jump':'No matches';
  if(first)first.scrollIntoView({{block:'center'}});
}}
}}
</script>
</body>
</html>
"""
open(OUT + "semantic-architecture.html", "w", encoding="utf8").write(page)
sz = sum(os.path.getsize(OUT + ASSET_DIR + f) for f in os.listdir(OUT + ASSET_DIR))
print("page", len(page), "assets", len(os.listdir(OUT + ASSET_DIR)), sz, "figs", nfig, "toc", len(toc), "decisions", ndec)
