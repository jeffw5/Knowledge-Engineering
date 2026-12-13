"""Rebuild the Semantic Architecture Explorer and Walkthrough for v7.2 from the v7.1 pages and the v7.2 master.

The tables the pages read from the master (version history, decisions) are re-read from v72.md; version stamps move
to 7.2; release notes, the document-version list and the overview gain a 7.2 entry. Earlier release entries keep
their own wording. Usage:
    python3 build72_pages.py <v71 Explorer.html> <v71 Walkthrough.html> <out dir>
"""
import json
import os
import re
import sys

W = os.environ.get("SA_WORK", "/home/claude/hsga/work/")
VERSION, DATE = "7.2", "12 December 2026"
md = open(W + "v72.md", encoding="utf8").read()
ex_in, wt_in, out = sys.argv[1], sys.argv[2], sys.argv[3]


def md_table(after):
    """Rows of the first pipe table after the line that starts with `after`."""
    i = md.index(after)
    lines = md[i:].split("\n")[1:]
    rows, started = [], False
    for l in lines:
        if l.startswith("|"):
            started = True
            cells = [c.strip().replace("\\_", "_") for c in l.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        elif started:
            break
    return rows[0], rows[1:]


def strip_md(t):
    t = re.sub(r"\*\*(.*?)\*\*", r"\1", t)
    t = re.sub(r"\[(.*?)\]\([^)]*\)", r"\1", t)
    return t.replace("`", "")


_, hist = md_table("Version 7.2 is the newest row")
hist = [[strip_md(c) for c in r] for r in hist]
_, d72 = md_table("**Added in version 7.2.** Decisions D50 to D54")
d72 = [[strip_md(c) for c in r] for r in d72]


def master_obj(s, name):
    i = s.index(name + "={") + len(name) + 1
    depth, j, instr, esc = 0, i, False, False
    while True:
        ch = s[j]
        if instr:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                instr = False
        elif ch == '"':
            instr = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i, j + 1
        j += 1


def update_master(s, walkthrough):
    i, j = master_obj(s, "MASTER")
    m = json.loads(s[i:j])
    assert m["history"]["head"][0] == "Version"
    m["history"]["rows"] = hist
    ids = [r[0] for r in m["decisions"]["rows"]]
    assert "D49" in ids and "D50" not in ids
    m["decisions"]["rows"] += d72
    if walkthrough:
        m["version"], m["date"] = VERSION, DATE
    return s[:i] + json.dumps(m, ensure_ascii=False) + s[j:]


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:90]!r}, found {n}")
    return s.replace(old, new)


def masked(s, starts, fn):
    """Apply fn to s with the entries that begin at each marker in starts left untouched (one JS array entry each)."""
    keep = []
    for st in starts:
        i = s.index(st)
        j = s.index("]],\n", i) + 4 if "]]," in s[i:i + 4000] else s.index("'],\n", i) + 4
        keep.append(s[i:j])
        s = s[:i] + f"@@KEEP{len(keep) - 1}@@" + s[j:]
    s = fn(s)
    for k, v in enumerate(keep):
        s = s.replace(f"@@KEEP{k}@@", v)
    return s


# ---------------------------------------------------------------- Explorer
ex = open(ex_in, encoding="utf8").read()
ex = update_master(ex, False)


def ex_stamps(s):
    s = s.replace("Version 7.1 · built 6 December 2026", f"Version {VERSION} · built {DATE}")
    s = s.replace("Semantic Architecture Explorer version 7.1 · built 6 December 2026 from Semantic Architecture v7.1",
                  f"Semantic Architecture Explorer version {VERSION} · built {DATE} from Semantic Architecture v{VERSION}")
    s = s.replace("the Semantic Architecture v7.1 master", f"the Semantic Architecture v{VERSION} master")
    s = s.replace("built from the v7.1 master", f"built from the v{VERSION} master")
    s = s.replace("rebuilt from the v7.1 master on 6 December 2026", f"rebuilt from the v{VERSION} master on {DATE}")
    s = s.replace("read from the v7.1 master", f"read from the v{VERSION} master")
    s = s.replace("Source: Semantic Architecture v7.1", f"Source: Semantic Architecture v{VERSION}")
    s = s.replace("<div class=\"v\">7.1, built 6 December 2026</div>", f"<div class=\"v\">{VERSION}, built {DATE}</div>")
    s = s.replace("Semantic Architecture v7.1 (draft)", f"Semantic Architecture v{VERSION} (draft)")
    s = s.replace("The current explorer is version 7.1, built 6 December 2026 from Semantic Architecture v7.1.",
                  f"The current explorer is version {VERSION}, built {DATE} from Semantic Architecture v{VERSION}.")
    s = s.replace("Semantic Architecture v7.1, the master", f"Semantic Architecture v{VERSION}, the master")
    return s


ex = masked(ex, ["['r71',", "['v71',", "['n14',", "['n13',"], ex_stamps)
ex = rep(ex, "['r71','Version 7.1','6 December 2026 · 36 pages','current',",
         f"['r72','Version {VERSION}','{DATE} · 36 pages','current','Built from the Semantic Architecture v{VERSION} "
         "master. The document now hosts the Semantic Architecture Ecosystem (SAE): the meta-model and governance graph "
         "of the meta-architecture over five architectures (section 18). The SKL owns what a policy or measure means; "
         "the SSOT owns the items that decide or compute it (D51).','<b>Changed.</b> 01 Overview (new card); 34 "
         "Release notes; the decision and history tables are read from the v7.2 master (D50 to D54). <b>Source.</b> "
         "Semantic Architecture v7.2; Semantic Architecture Ecosystem v1.1.',[['Release notes','releasenotes']]],\n"
         "    ['r71','Version 7.1','6 December 2026 · 36 pages','prior',")
ex = rep(ex, "['v71','7.1','2026-12-06 · Minor','document',",
         f"['v72','{VERSION}','2026-12-12 · Minor','document','Adds section 18: the document hosts the meta-model and "
         "governance graph of the Semantic Architecture Ecosystem (SAE 1.1), policy lineage at clause level, the impact "
         "walk and the meta-checks. Applies the SAE split of meaning (SKL) and logic (SSOT) to sections 10.5 and 17. "
         "Adds D50 to D54.','Class: Minor. No invariant, asset type, naming rule or service contract changes. Source: "
         "Semantic Architecture Ecosystem v1.1; owner statements of 12 Dec 2026.'],\n"
         "    ['v71','7.1','2026-12-06 · Minor','document',")
ex = rep(ex, "['n14','Phased adoption with IT',",
         f"['n15','Semantic Architecture Ecosystem','Meta-model and governance graph for five architectures','{VERSION}',"
         "'This document now hosts the SAE meta-architecture: which architecture owns each artifact, how architectures "
         "reference each other, and how a change is traced before it ships.','Section 18: boundary with the SAE "
         "document, meta-model, governance graph, authority map, policy lineage, impact walk and meta-checks. D50 to "
         "D54. The SAE document states the rules; this document implements them.',[['Release notes','releasenotes']]],\n"
         "    ['n14','Phased adoption with IT',")
open(os.path.join(out, "Semantic Architecture Explorer.html"), "w", encoding="utf8").write(ex)

# ---------------------------------------------------------------- Walkthrough
wt = open(wt_in, encoding="utf8").read()
wt = update_master(wt, True)
wt = rep(wt, "<b>Built from the master.</b> Semantic Architecture v7.1, 6 December 2026, draft.",
         f"<b>Built from the master.</b> Semantic Architecture v{VERSION}, {DATE.replace('12 December', '12 December')}, draft.")
wt = rep(wt, "<b>This edition is built from version 7.1 of the Semantic Architecture, the master document.</b>",
         f"<b>This edition is built from version {VERSION} of the Semantic Architecture, the master document.</b> "
         "Version 7.2 adds section 18: the document now hosts the meta-model and governance graph of the Semantic "
         "Architecture Ecosystem (SAE), the meta-architecture over five architectures.")
wt = rep(wt, "<p class=\"note\"><b>Walkthrough 7.1 (6 December 2026).</b>",
         f"<p class=\"note\"><b>Walkthrough {VERSION} ({DATE}).</b> Built from the Semantic Architecture v{VERSION} "
         "master. Adds the 7.2 row of the version history and decisions D50 to D54; section 18 hosts the Semantic "
         "Architecture Ecosystem.</p><p class=\"note\"><b>Walkthrough 7.1 (6 December 2026).</b>")
wt = rep(wt, "Walkthrough · v7.1 · built from the Semantic Architecture v7.1 master",
         f"Walkthrough · v{VERSION} · built from the Semantic Architecture v{VERSION} master")
wt = rep(wt, "This page is built from the v7.1 master;", f"This page is built from the v{VERSION} master;")
wt = rep(wt, "Built from the Semantic Architecture v7.1 master (titled HSGA up to 7.0)",
         f"Built from the Semantic Architecture v{VERSION} master (titled HSGA up to 7.0)")
open(os.path.join(out, "Semantic Architecture Walkthrough.html"), "w", encoding="utf8").write(wt)
print("pages written", len(ex), len(wt))
