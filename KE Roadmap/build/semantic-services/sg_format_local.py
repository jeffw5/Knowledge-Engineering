"""Build the Semantic Architecture master as Word in the Semantic Governance house layout.

Layout taken from Semantic_Governance_v2.4_DRAFT.docx: Arial; red DRAFT cover with title, blue
subtitle, version line and a list of parts; a one-level Contents list; each section on a new page
with a blue eyebrow (PART n . SECTION n) and a large black title; blue H2, black H3; light tables
with an EEF3F9 header row and hairline rules; a per-section footer "Part: Section title" on the
left and "vX Draft . Page n" on the right.

Usage: python3 sg_format.py <master.md> <out.docx> [edition]   (edition: 7.1 default, or 7.0)
"""
import copy
import re
import subprocess
import os, sys
import zipfile
from xml.sax.saxutils import escape

from lxml import etree

W = os.environ["SG_W"]
SRC_MD, OUT = sys.argv[1], sys.argv[2]
TMPW = os.environ.get("SG_TMP", W)
EDITION = sys.argv[3] if len(sys.argv) > 3 else "7.1"
VERSION, STATUS, DATE = EDITION, "Draft", os.environ.get("SG_DATE", "December 6, 2026")
if EDITION == "7.0":
    TITLE, SUBTITLE = "Holonic Semantic Governance Architecture", "HSGA · Conversational and Decision Intelligence Edition"
    COVER_NOTE = ("Renamed Semantic Architecture from version 7.1, which supersedes this edition and is the master for "
                  "the Semantic Architecture Walkthrough and Explorer.")
else:
    TITLE, SUBTITLE = "Semantic Architecture", "Holonic Semantic Governance Architecture (HSGA)"
    COVER_NOTE = ("Titled the Holonic Semantic Governance Architecture (HSGA) up to version 7.0. This document is "
                  "the master: the Semantic Architecture Walkthrough, the Semantic Architecture Explorer and the KE "
                  "Workbench page are built from it.")

PARTS = [  # (label, title, blurb, section keys)
    ("DOCUMENT CONTROL", "Document Control", None, ["1", "2"]),
    ("PART I", "Architecture Foundations",
     "Purpose and scope, the architecture at a glance, and the holonic structure: a thin semantic layer over the "
     "systems already in place, seven layers and the gateway between them.", ["3", "4", "5"]),
    ("PART II", "Semantic Design and Knowledge",
     "The semantic design and naming standard, the lexicon layer and customer terminology, and tenancy, personas "
     "and access.", ["6", "7", "8"]),
    ("PART III", "Services, Logic and Runtime Governance",
     "Semantic services and operations extensions, the logic single source of truth, runtime governance, and "
     "measurement and assurance.", ["9", "10", "11", "12"]),
    ("PART IV", "Roadmap and Stewardship",
     "Roadmap, decisions and risks; how this document and the pages built from it are maintained; sources and "
     "related documents.", ["13", "14", "15"]),
    ("PART V", "Conversational and Decision Intelligence",
     "One SUDA holon pattern for every question and every decision, hosted on the fabric, with Snowflake and "
     "Visier as the execution layer; triggers, review loops and MTBH; the phased adoption roadmap decided by IT; "
     "and the SKL as provider to downstream consumers.", ["16", "17"]),
    ("PART VI", "Semantic Architecture Ecosystem",
     "The meta-model and governance graph this document hosts for the Semantic Architecture Ecosystem: the boundary "
     "with the SAE document, the authority map, policy lineage, the impact walk and the meta-checks.", ["18"]),
    ("ADDENDA", "Addenda",
     "The service contract, the policy and guardrail model, question corpora, crosswalks, the glossary, Model M "
     "and the AI Circuit Breaker, and the system views.", list("ABCDEFG")),
]
PART_OF = {k: p for p in PARTS for k in p[3]}
if os.environ.get("SG_CONF"):
    exec(open(os.environ["SG_CONF"]).read())
    PART_OF = {k: p for p in PARTS for k in p[3]}

ARIAL = '<w:rFonts w:ascii="Arial" w:cs="Arial" w:eastAsia="Arial" w:hAnsi="Arial"/>'
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
WNS = "{%s}" % NS["w"]
DECL = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def run(text, bold=False, color=None, size=None, extra=""):
    rpr = ARIAL + ("<w:b/><w:bCs/>" if bold else "") + (f'<w:color w:val="{color}"/>' if color else "") + extra
    if size:
        rpr += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(runs, ppr=""):
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"


# ------------------------------------------------------------------ 1. markdown -> sectioned markdown
md = open(SRC_MD, encoding="utf8").read()
md = re.sub(r"\A# .*\n+.*@jeffrey\n+", "", md)            # title and byline go to the cover
lines, out, fence, sections, subs = md.split("\n"), [], False, [], {}
for line in lines:
    if line.startswith("```"):
        fence = not fence
    if not fence and line.startswith("#"):
        m = re.match(r"^(#+)\s+(.*)$", line)
        level, text = len(m.group(1)), m.group(2)
        if level == 2:
            mm = re.match(r"^(?:(\d+)\.|Addendum ([A-G])\.)\s+(.*)$", text)
            key = mm.group(1) or mm.group(2)
            title = mm.group(3)
            sections.append((key, title))
            subs[key] = []
            line = f"# {title}"
        else:
            if level == 3 and sections:
                mm = re.match(r"^((?:\d+|[A-G])\.\d+)\s+(.*)$", text)
                subs[sections[-1][0]].append((mm.group(1), mm.group(2)) if mm else ("", text))
            line = "#" * (level - 1) + " " + text
    out.append(line)
open(TMPW + "sg_tmp.md", "w", encoding="utf8").write("\n".join(out))
_present = {k for k, _ in sections}
PARTS = [(a, b, (c.replace(", and the system views", "") if "G" not in _present and c else c), [k for k in d if k in _present]) for a, b, c, d in PARTS]
PART_OF = {k: p for p in PARTS for k in p[3]}
assert [s[0] for s in sections] == [k for p in PARTS for k in p[3]], [s[0] for s in sections]

subprocess.run(["pandoc", TMPW + "sg_tmp.md", "-f", "markdown-implicit_figures+implicit_figures", "-o", TMPW + "sg_raw.docx",
                "--reference-doc=" + W + "ref/ref_sg.docx"], check=True, cwd=W)

# ------------------------------------------------------------------ 2. open the package
zin = zipfile.ZipFile(TMPW + "sg_raw.docx")
files = {n: zin.read(n) for n in zin.namelist()}
doc = etree.fromstring(files["word/document.xml"])
body = doc.find("w:body", NS)
final_sect = body.find("w:sectPr", NS)
for fr in final_sect.findall("w:footerReference", NS) + final_sect.findall("w:headerReference", NS):
    final_sect.remove(fr)
for el in final_sect.findall("w:pgMar", NS):
    final_sect.remove(el)
pg = final_sect.find("w:pgSz", NS)
if pg is None:
    pg = etree.SubElement(final_sect, WNS + "pgSz")
pg.set(WNS + "w", "12240"); pg.set(WNS + "h", "15840")
pgmar = etree.Element(WNS + "pgMar")
for k, v in dict(top="1440", right="1440", bottom="1300", left="1440", header="708", footer="600", gutter="0").items():
    pgmar.set(WNS + k, v)
pg.addnext(pgmar)

rels = etree.fromstring(files["word/_rels/document.xml.rels"])
ctypes = etree.fromstring(files["[Content_Types].xml"])
RNS = "http://schemas.openxmlformats.org/package/2006/relationships"
footer_n = [0]


def add_footer(left):
    footer_n[0] += 1
    name = f"sgfooter{footer_n[0]}.xml"
    right = f"\tv{VERSION} {STATUS}  ·  Page "
    xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {DECL}><w:p><w:pPr>'
           '<w:pBdr><w:top w:val="single" w:color="D5DBE1" w:sz="4" w:space="4"/></w:pBdr>'
           '<w:tabs><w:tab w:val="right" w:pos="9360"/></w:tabs></w:pPr>'
           + run(left, color="5F6B76", size=15) + run(right, bold=True, color="5F6B76", size=15)
           + f'<w:r><w:rPr>{ARIAL}<w:b/><w:bCs/><w:color w:val="5F6B76"/><w:sz w:val="15"/><w:szCs w:val="15"/></w:rPr>'
           '<w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr><w:b/><w:color w:val="5F6B76"/><w:sz w:val="15"/></w:rPr>'
           '<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
           f'<w:r><w:rPr>{ARIAL}<w:b/><w:color w:val="5F6B76"/><w:sz w:val="15"/></w:rPr><w:t>1</w:t></w:r>'
           '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
    files["word/" + name] = xml.encode()
    rid = f"rIdSgFtr{footer_n[0]}"
    r = etree.SubElement(rels, "{%s}Relationship" % RNS)
    r.set("Id", rid); r.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer")
    r.set("Target", name)
    o = etree.SubElement(ctypes, "{http://schemas.openxmlformats.org/package/2006/content-types}Override")
    o.set("PartName", "/word/" + name)
    o.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml")
    return rid


def sect_break(footer_rid):
    sp = copy.deepcopy(final_sect)
    if footer_rid:
        fr = etree.Element(WNS + "footerReference")
        fr.set(WNS + "type", "default"); fr.set("{%s}id" % NS["r"], footer_rid)
        sp.insert(0, fr)
    p = etree.Element(WNS + "p")
    ppr = etree.SubElement(p, WNS + "pPr")
    ppr.append(sp)
    return p


def frag(xml):
    return etree.fromstring(f"<w:root {DECL}>{xml}</w:root>")[:]


# ------------------------------------------------------------------ 3. cover and contents
cover = [para(run("DRAFT", True, "B03A2E", 56, '<w:spacing w:val="60"/>'), '<w:spacing w:before="900" w:after="160"/>'),
         para(run(TITLE), '<w:pStyle w:val="Title"/>'),
         para(run(SUBTITLE, color="2F6DB5", size=36),
              '<w:pBdr><w:bottom w:val="single" w:color="D5DBE1" w:sz="6" w:space="8"/></w:pBdr><w:spacing w:after="480"/>'),
         para(run(f"Version {VERSION}   ·   {STATUS}   ·   {DATE}", True, size=22), '<w:spacing w:after="360"/>')]
for label, title, blurb, keys in PARTS[1:]:
    cover.append(para(run(label, True, "2F6DB5", 18) + run("   " + title, True, size=24),
                      '<w:spacing w:before="150" w:after="30"/>'))
    cover.append(para(run(blurb, color="5F6B76", size=19), '<w:spacing w:after="80"/>'))
cover.append(para(run(COVER_NOTE, color="5F6B76", size=17),
                  '<w:spacing w:before="360" w:after="0"/>'))

contents = [para(run("Contents"), '<w:pStyle w:val="Heading1"/>')]
for label, title, blurb, keys in PARTS:
    head = (run(label, True, "2F6DB5") + run("   " + title, True, "2F6DB5")) if label not in ("DOCUMENT CONTROL", "ADDENDA") \
        else run(title.upper() if False else title, True, "2F6DB5")
    contents.append(para(head, '<w:keepNext/><w:spacing w:before="200" w:after="60"/>'))
    for k in keys:
        t = dict(sections)[k]
        num = k if k.isdigit() else k
        contents.append(para(run(f"{num}\t", color="5F6B76") + run(t, True),
                             '<w:tabs><w:tab w:val="left" w:pos="1100"/></w:tabs><w:spacing w:after="30"/><w:ind w:left="360"/>'))
        for n, st in subs[k]:
            contents.append(para(run(f"{n}\t", color="5F6B76", size=18) + run(st, size=18),
                                 '<w:tabs><w:tab w:val="left" w:pos="1500"/></w:tabs><w:spacing w:after="20"/><w:ind w:left="720"/>'))

first = body[0]
for x in frag("".join(cover)):
    first.addprevious(x)
first.addprevious(sect_break(None))                     # cover: no footer
for x in frag("".join(contents)):
    first.addprevious(x)
first.addprevious(sect_break(add_footer("Contents")))

# ------------------------------------------------------------------ 4. sections: eyebrow, page break, footer
h1s = [p for p in body.findall("w:p", NS)
       if p.find("w:pPr/w:pStyle", NS) is not None and p.find("w:pPr/w:pStyle", NS).get(WNS + "val") == "Heading1"]
h1s = h1s[1:]                                           # skip the Contents heading
assert len(h1s) == len(sections), (len(h1s), len(sections))
prev_footer = None
for i, (p, (key, title)) in enumerate(zip(h1s, sections)):
    label, ptitle = PART_OF[key][0], PART_OF[key][1]
    if label == "DOCUMENT CONTROL":
        eyebrow, foot = f"DOCUMENT CONTROL   •   SECTION {key}", f"Document Control  ·  Section {key} {title}"
    elif label == "ADDENDA":
        eyebrow, foot = f"ADDENDUM {key}", f"Addendum {key}: {title}"
    else:
        eyebrow = f"{label}   •   SECTION {key}"
        _lab = ' '.join(w.upper() if set(w.upper()) <= set('IVX') else w.capitalize() for w in label.split())
        foot = f"{_lab}: {ptitle}  ·  Section {key} {title}"
        foot = re.sub(r"^Part (I+V?|Iv|V)", lambda m: "Part " + m.group(1).upper(), foot)
    if i > 0:
        p.addprevious(sect_break(prev_footer))
    for x in frag(para(run(eyebrow, True, "2F6DB5", 18), '<w:spacing w:after="60"/>')):
        p.addprevious(x)
    prev_footer = add_footer(foot)
fr = etree.Element(WNS + "footerReference")
fr.set(WNS + "type", "default"); fr.set("{%s}id" % NS["r"], prev_footer)
final_sect.insert(0, fr)

# ------------------------------------------------------------------ 5. tables in the house style
TEXTW = 9360
for tbl in body.iter(WNS + "tbl"):
    tpr = tbl.find("w:tblPr", NS)
    for c in list(tpr):
        if c.tag in (WNS + "tblStyle", WNS + "tblW", WNS + "tblBorders", WNS + "tblLook", WNS + "tblLayout", WNS + "jc"):
            tpr.remove(c)
    tpr.insert(0, etree.fromstring(f'<w:tblW {DECL} w:type="dxa" w:w="{TEXTW}"/>'))
    tpr.append(etree.fromstring(f'<w:tblBorders {DECL}>' + "".join(
        f'<w:{s} w:val="none" w:sz="0" w:space="0" w:color="FFFFFF"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    tpr.append(etree.fromstring(f'<w:tblLayout {DECL} w:type="fixed"/>'))
    grid = tbl.find("w:tblGrid", NS)
    cols = grid.findall("w:gridCol", NS)
    texts = [[ "".join(t.text or "" for t in tc.iter(WNS + "t")) for tc in tr.findall("w:tc", NS)]
             for tr in tbl.findall("w:tr", NS)]
    ws = []
    for ci in range(len(cols)):
        cells = [r[ci] for r in texts if ci < len(r)]
        maxword = max([len(x) for c in cells for wd in c.split() for x in (wd.replace('-', '- ').split() if len(wd) > 12 else [wd])] or [1])
        avg = sum(len(c) for c in cells) / max(1, len(cells))
        ws.append(max(10, 2.4 * min(maxword, 24), min(avg, 80)))
    mins = []
    for ci in range(len(cols)):
        cells = [r[ci] for r in texts if ci < len(r)]
        mw = max([len(x) for c in cells for wd in c.split() for x in (wd.replace('-', '- ').split() if len(wd) > 12 else [wd])] or [1])
        mins.append(min(2400, max(600, mw * 118 + 260)))
    if sum(mins) > TEXTW:
        mins = [m * TEXTW / sum(mins) for m in mins]
    rest = TEXTW - sum(mins)
    tot = sum(ws) or 1
    ws = [round(m + rest * w / tot) for m, w in zip(mins, ws)]
    ws[-1] += TEXTW - sum(ws)
    for c, w in zip(cols, ws):
        c.set(WNS + "w", str(w))
    for ri, tr in enumerate(tbl.findall("w:tr", NS)):
        trpr = tr.find("w:trPr", NS)
        header = trpr is not None and trpr.find("w:tblHeader", NS) is not None
        for ci, tc in enumerate(tr.findall("w:tc", NS)):
            tcpr = tc.find("w:tcPr", NS)
            if tcpr is None:
                tcpr = etree.Element(WNS + "tcPr"); tc.insert(0, tcpr)
            for c in list(tcpr):
                if c.tag in (WNS + "tcW", WNS + "tcBorders", WNS + "shd", WNS + "tcMar"):
                    tcpr.remove(c)
            span = tcpr.find("w:gridSpan", NS)
            w = sum(ws[ci:ci + int(span.get(WNS + "val"))]) if span is not None else ws[min(ci, len(ws) - 1)]
            xml = (f'<w:tcW {DECL} w:type="dxa" w:w="{w}"/>')
            tcpr.insert(0, etree.fromstring(xml))
            tcpr.append(etree.fromstring(f'<w:tcBorders {DECL}><w:top w:val="none" w:sz="0" w:color="FFFFFF"/>'
                                         '<w:left w:val="none" w:sz="0" w:color="FFFFFF"/><w:bottom w:val="single" w:sz="6" w:color="D5DBE1"/>'
                                         '<w:right w:val="none" w:sz="0" w:color="FFFFFF"/></w:tcBorders>'))
            if header:
                tcpr.append(etree.fromstring(f'<w:shd {DECL} w:val="clear" w:color="auto" w:fill="EEF3F9"/>'))
            tcpr.append(etree.fromstring(f'<w:tcMar {DECL}><w:top w:type="dxa" w:w="70"/><w:left w:type="dxa" w:w="100"/>'
                                         '<w:bottom w:type="dxa" w:w="70"/><w:right w:type="dxa" w:w="100"/></w:tcMar>'))
            for p in tc.findall("w:p", NS):
                ppr = p.find("w:pPr", NS)
                if ppr is None:
                    ppr = etree.Element(WNS + "pPr"); p.insert(0, ppr)
                for c in ppr.findall("w:spacing", NS):
                    ppr.remove(c)
                ppr.append(etree.fromstring(f'<w:spacing {DECL} w:before="0" w:after="0" w:line="252" w:lineRule="auto"/>'))
                for r in p.iter(WNS + "r"):
                    rpr = r.find("w:rPr", NS)
                    if rpr is None:
                        rpr = etree.Element(WNS + "rPr"); r.insert(0, rpr)
                    for c in rpr.findall("w:sz", NS) + rpr.findall("w:szCs", NS):
                        rpr.remove(c)
                    if header and rpr.find("w:b", NS) is None:
                        rpr.append(etree.Element(WNS + "b"))
                    rpr.append(etree.fromstring(f'<w:sz {DECL} w:val="18"/>'))
                    rpr.append(etree.fromstring(f'<w:szCs {DECL} w:val="18"/>'))

for tbl in body.iter(WNS + "tbl"):
    nxt = tbl.getnext()
    if nxt is not None and nxt.tag == WNS + "p":
        ppr = nxt.find("w:pPr", NS)
        if ppr is None:
            ppr = etree.Element(WNS + "pPr"); nxt.insert(0, ppr)
        if ppr.find("w:sectPr", NS) is None and ppr.find("w:spacing", NS) is None:
            ppr.append(etree.fromstring(f'<w:spacing {DECL} w:before="160"/>'))

# ------------------------------------------------------------------ 6. figures centred with air
for p in body.iter(WNS + "p"):
    if p.find(".//w:drawing", NS) is not None:
        ppr = p.find("w:pPr", NS)
        if ppr is None:
            ppr = etree.Element(WNS + "pPr"); p.insert(0, ppr)
        for c in ppr.findall("w:jc", NS) + ppr.findall("w:spacing", NS):
            ppr.remove(c)
        ppr.append(etree.fromstring(f'<w:spacing {DECL} w:before="120" w:after="80"/>'))
        ppr.append(etree.fromstring(f'<w:jc {DECL} w:val="center"/>'))
        nxt = p.getnext()
        if nxt is not None and nxt.tag == WNS + "p":
            nppr = nxt.find("w:pPr", NS)
            if nppr is None:
                nppr = etree.Element(WNS + "pPr"); nxt.insert(0, nppr)
            st = nppr.find("w:pStyle", NS)
            if st is None:
                st = etree.Element(WNS + "pStyle"); nppr.insert(0, st)
            st.set(WNS + "val", "ImageCaption")

# ------------------------------------------------------------------ 7. write
files["word/document.xml"] = etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True)
files["word/_rels/document.xml.rels"] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
files["[Content_Types].xml"] = etree.tostring(ctypes, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for n, b in files.items():
        if n.endswith("/"):
            continue
        z.writestr(n, b)
print("sections", len(sections), "footers", footer_n[0])
