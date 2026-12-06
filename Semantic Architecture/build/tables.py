import sys, zipfile, shutil
from lxml import etree

SRC, DST = sys.argv[1], sys.argv[2]
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: "{%s}%s" % (W, t)

zin = zipfile.ZipFile(SRC)
root = etree.fromstring(zin.read("word/document.xml"))


def el(tag, **attrs):
    e = etree.Element(q(tag))
    for k, v in attrs.items():
        e.set(q(k), v)
    return e


def borders():
    b = el("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b.append(el(side, val="single", sz="4", space="0", color="B8C0CC"))
    return b


def set_shd(tc, fill):
    tcPr = tc.find(q("tcPr"))
    if tcPr is None:
        tcPr = el("tcPr")
        tc.insert(0, tcPr)
    old = tcPr.find(q("shd"))
    if old is not None:
        tcPr.remove(old)
    tcPr.append(el("shd", val="clear", color="auto", fill=fill))


def style_paragraphs(tc, header):
    for p in tc.iter(q("p")):
        pPr = p.find(q("pPr"))
        if pPr is None:
            pPr = el("pPr")
            p.insert(0, pPr)
        for t in ("spacing", "jc"):
            o = pPr.find(q(t))
            if o is not None:
                pPr.remove(o)
        ps = pPr.find(q("pStyle"))
        if ps is None:
            ps = el("pStyle", val="Compact")
            pPr.insert(0, ps)
        ps.set(q("val"), "Compact")
        pPr.append(el("spacing", after="40", before="40"))
        pPr.append(el("jc", val="left"))
        for r in p.iter(q("r")):
            rPr = r.find(q("rPr"))
            if rPr is None:
                rPr = el("rPr")
                r.insert(0, rPr)
            for t in ("sz", "color") if header else ("sz",):
                o = rPr.find(q(t))
                if o is not None:
                    rPr.remove(o)
            if header:
                if rPr.find(q("b")) is None:
                    rPr.insert(0, el("b"))
                rPr.append(el("color", val="FFFFFF"))
            rPr.append(el("sz", val="17"))



PPR = "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange".split()
TCPR = "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark headers cellIns cellDel cellMerge tcPrChange".split()
RPR = "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath".split()


def reorder(parent, order):
    if parent is None:
        return
    kids = list(parent)
    def key(e):
        name = etree.QName(e).localname
        return order.index(name) if name in order else len(order)
    kids.sort(key=key)
    for k in kids:
        parent.remove(k)
    for k in kids:
        parent.append(k)

n = 0
for tbl in root.iter(q("tbl")):
    n += 1
    tblPr = tbl.find(q("tblPr"))
    for t in ("tblBorders",):
        o = tblPr.find(q(t))
        if o is not None:
            tblPr.remove(o)
    ts = tblPr.find(q("tblStyle"))
    if ts is not None:
        ts.set(q("val"), "Table")
    tw = tblPr.find(q("tblW"))
    if tw is not None:
        tw.set(q("type"), "pct")
        tw.set(q("w"), "5000")
    tblPr.append(borders())
    rows = tbl.findall(q("tr"))
    for i, tr in enumerate(rows):
        header = i == 0
        if header:
            trPr = tr.find(q("trPr"))
            if trPr is None:
                trPr = el("trPr")
                tr.insert(0, trPr)
            if trPr.find(q("tblHeader")) is None:
                trPr.append(el("tblHeader", val="true"))
        for tc in tr.findall(q("tc")):
            if header:
                set_shd(tc, "1F3A5F")
            elif i % 2 == 0:
                set_shd(tc, "F2F4F7")
            style_paragraphs(tc, header)
            reorder(tc.find(q("tcPr")), TCPR)
            for p in tc.iter(q("p")):
                reorder(p.find(q("pPr")), PPR)
                for r in p.iter(q("r")):
                    reorder(r.find(q("rPr")), RPR)

import re as _re
rels = zin.read("word/_rels/document.xml.rels").decode()
used = set(_re.findall(r'Target="(media/[^"]+)"', rels))
drop = {n for n in zin.namelist() if n.startswith("word/media/") and n[5:] not in used}
TBLPR = "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription".split()
for t in root.iter(q("tbl")):
    reorder(t.find(q("tblPr")), TBLPR)
for pm in root.iter(q("pgMar")):
    for a, v in (("header", "720"), ("footer", "720"), ("gutter", "0")):
        if pm.get(q(a)) is None:
            pm.set(q(a), v)
for p in root.iter(q("p")):
    reorder(p.find(q("pPr")), PPR)
    for r in p.iter(q("r")):
        reorder(r.find(q("rPr")), RPR)
zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    if item.filename in drop:
        continue
    data = zin.read(item.filename)
    if item.filename == "[Content_Types].xml":
        ct = data.decode()
        for d in drop:
            ct = _re.sub(r'<Override PartName="/%s"[^>]*/>' % _re.escape(d), "", ct)
        for ext, mime in (("png", "image/png"), ("jpeg", "image/jpeg"), ("jpg", "image/jpeg")):
            if 'Extension="%s"' % ext not in ct:
                ct = ct.replace("<Default ", '<Default Extension="%s" ContentType="%s"/><Default ' % (ext, mime), 1)
        data = ct.encode()
    if item.filename == "word/document.xml":
        data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    zout.writestr(item, data)
zout.close()
print("tables styled:", n)
