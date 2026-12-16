"""Pre-loading items into the KE Workbench's SSOT Rules & Standards Map.

The Rules Map (tools/ssot-rules-map.html in the KE Workbench) keeps its data embedded in the page as
`const DATA = {...}` with no loader. Rather than rewriting that data, the Virtual Team adds a small
overlay next to it:

  tools/ssot-preload.js      window.SSOT_PRELOAD = {...}   written by the Virtual Team
  tools/ssot-preload.json    the same overlay as plain JSON, for other tools and for review

and inserts two short scripts into the page, right after the embedded data, that read the overlay
and merge it into DATA before the page renders. The embedded data is never changed: an item whose
ID is already in the page is skipped, and removing ssot-preload.js leaves the page exactly as it was.
A copy of the original page is kept as tools/ssot-rules-map.html.pre-ke-vt the first time.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

RULES_MAP = Path("tools") / "ssot-rules-map.html"
PRELOAD_JS = Path("tools") / "ssot-preload.js"
PRELOAD_JSON = Path("tools") / "ssot-preload.json"
BACKUP_SUFFIX = ".pre-ke-vt"
PRELOAD_STATUS = "Pre-loaded (Semantic Services)"
LOADER_VERSION = 2

# Vocabulary of the Rules Map, so extracted items render and filter like the embedded ones.
FUNCTIONS = {
    "GOD": "Governance on demand", "CTL": "Policy conformance per controls", "DEC": "Decisions",
    "EVT": "Orchestration via events", "KNW": "Served knowledge",
}
RULE_TYPES = ["Obligation", "Structural Invariant", "Business Logic", "Threshold", "Reporting Deadline",
              "Prohibition", "Permission"]
LIFECYCLES = ["Discover", "Define", "Design", "Design-Time", "Develop", "Deliver", "Run", "Run-Time"]
# Published calculations are named <prefix>.<metric>; the page only knows these domains' prefixes.
CALC_DOMAINS = ["Knowledge pipeline quality", "Governance and control conformance", "Answer quality and AI integrity",
                "Persona job-step measure", "Value gap and opportunity", "Program delivery", "Existing metric card"]

START = "<!-- ke-vt:ssot-preload start -->"
END = "<!-- ke-vt:ssot-preload end -->"

# Runs after `const DATA = {...}` and before the page's main script. Plain ES5-safe JavaScript.
MERGE_JS = r"""(function () {
  var P = window.SSOT_PRELOAD;
  if (!P || typeof DATA === 'undefined') return;
  var STATUS = %(status)s, PFX = %(pfx)s;
  function ids(list, key) { var s = {}; (list || []).forEach(function (x) { s[key ? x[key] : x[0]] = 1; }); return s; }
  var have = {
    rule: ids(DATA.rules, 'id'), con: ids(DATA.econs, 'id'), calc: ids(DATA.ecalcs, 'id'),
    consumer: ids(DATA.consumers, 'id'), std: ids(DATA.std)
  };
  var added = { rules: 0, cons: 0, calcs: 0, consumers: 0, rows: 0, std: 0, stdLinks: 0, skipped: [] };
  function str(v) { return v == null ? '' : String(v); }
  function base(x) {
    var o = {};
    ['id','kind','name','dom','sub','type','src','jur','trig','logic','prec','life','holon','doc','notes','comps','rel','use']
      .forEach(function (k) { o[k] = str(x[k]); });
    o.fn = (x.fn || []).filter(function (f) { return /^(GOD|CTL|DEC|EVT|KNW)$/.test(f); });
    o.st = STATUS;
    return o;
  }
  (P.rules || []).forEach(function (x) {
    if (!x || !x.id || have.rule[x.id] || have.con[x.id] || have.calc[x.id]) { added.skipped.push(x && x.id); return; }
    var o = base(x); o.kind = 'rule'; DATA.rules.push(o); have.rule[o.id] = 1; added.rules++;
  });
  (P.econs || []).forEach(function (x) {
    if (!x || !/^CON-/.test(x.id) || have.con[x.id]) { added.skipped.push(x && x.id); return; }
    var o = base(x); o.kind = 'con';
    ['applies','ep','form','onv','srcRules'].forEach(function (k) { o[k] = str(x[k]); });
    DATA.econs.push(o);
    DATA.cons.push([o.id, o.name, o.applies, o.logic, o.ep, o.form, o.onv, o.srcRules]);
    have.con[o.id] = 1; added.cons++;
  });
  var owner = P.owner || {};
  (P.consumers || []).forEach(function (c) {
    if (!c || !c.id || have.consumer[c.id]) return;
    DATA.consumers.push({ id: c.id, name: str(c.name), kind: c.kind === 'Agent' ? 'Agent' : 'Microservice',
      grp: str(c.grp), purpose: str(c.purpose), rules: c.rules || [], cons: c.cons || [], calcs: c.calcs || [] });
    have.consumer[c.id] = 1; added.consumers++;
  });
  (P.ecalcs || []).forEach(function (x) {
    if (!x || !/^CALC-/.test(x.id) || have.calc[x.id]) { added.skipped.push(x && x.id); return; }
    var o = base(x); o.kind = 'calc';
    ['inputs','grain','excl','unit','srcRules','by','down','refresh'].forEach(function (k) { o[k] = str(x[k]); });
    // The page names published metrics by domain prefix and looks up their owner: publish only when both exist.
    o.pub = (x.pub === 'Y' && PFX.indexOf(o.dom) >= 0 && owner[o.id] && have.consumer[owner[o.id]]) ? 'Y' : 'N';
    DATA.ecalcs.push(o);
    DATA.calcs.push([o.id, o.name, o.dom, o.logic, o.inputs, o.grain, o.excl, o.unit, o.srcRules, o.by, o.pub, o.down, o.refresh]);
    if (owner[o.id] && have.consumer[owner[o.id]]) DATA.owner[o.id] = owner[o.id];
    have.calc[o.id] = 1; added.calcs++;
  });
  var KIND = { Rule: 'rule', Constraint: 'con', Calculation: 'calc' };
  (P.rows || []).forEach(function (r) {
    if (!r || !have.consumer[r[0]] || !KIND[r[4]] || !have[KIND[r[4]]][r[3]]) return;
    DATA.rows.push([r[0], str(r[1]), r[2], r[3], r[4], str(r[5])]); added.rows++;
  });
  // Crosswalk: new Standards rows (laws, regulations, standards) and approved links on existing rows.
  // The page shows a row under a rule's "Implements" when the rule's ID is in the row's sixth column.
  if (DATA.std) {
    (P.std || []).forEach(function (s) {
      if (!s || !s[0] || have.std[s[0]]) return;
      DATA.std.push([s[0], str(s[1]), str(s[2]), str(s[3]), str(s[4]), str(s[5])]); have.std[s[0]] = 1; added.std++;
    });
    var SL = P.stdLinks || {};
    DATA.std.forEach(function (s) {
      var more = SL[s[0]]; if (!more) return;
      var cur = String(s[5] || '').split(/;\s*/).filter(Boolean);
      more.forEach(function (id) { if (cur.indexOf(id) < 0) { cur.push(id); added.stdLinks++; } });
      s[5] = cur.join('; ');
    });
  }
  window.SSOT_PRELOAD_RESULT = added;
  if (window.console) console.info('SSOT pre-load from the Semantic Services Workbench:', added);
})();"""


def merge_script() -> str:
    return MERGE_JS % {"status": json.dumps(PRELOAD_STATUS), "pfx": json.dumps(CALC_DOMAINS)}


def loader_block() -> str:
    return (f"{START}\n<script src=\"ssot-preload.js\" data-ke-vt=\"ssot-preload\"></script>\n"
            f"<script data-ke-vt=\"ssot-merge\" data-version=\"{LOADER_VERSION}\">\n{merge_script()}\n</script>\n{END}\n")


class WorkbenchError(ValueError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def parse_rules_map(html: str) -> tuple[dict, int, int]:
    """Return (DATA, start, end) where html[start:end] is the JSON literal of the embedded data."""
    i = html.find("const DATA = ")
    if i < 0:
        raise WorkbenchError("this page has no embedded `const DATA = {...}`; is it the SSOT Rules & Standards Map?")
    start = i + len("const DATA = ")
    data, n = json.JSONDecoder().raw_decode(html[start:])
    for key in ("rules", "econs", "ecalcs", "cons", "calcs", "consumers", "rows", "owner"):
        if key not in data:
            raise WorkbenchError(f"the embedded data has no {key!r}; this version of the Rules Map is not supported")
    return data, start, start + n


def strip_loader(html: str) -> str:
    while START in html:
        a = html.index(START)
        b = html.index(END, a) + len(END)
        if html[b:b + 1] == "\n":
            b += 1
        html = html[:a] + html[b:]
    return html


def install_loader(html: str) -> str:
    """Insert (or refresh) the loader right after the <script> that holds the embedded data."""
    html = strip_loader(html)
    _, _, end = parse_rules_map(html)
    close = html.find("</script>", end)
    if close < 0:
        raise WorkbenchError("could not find the end of the data script")
    at = close + len("</script>")
    if html[at:at + 1] == "\n":
        at += 1
    return html[:at] + loader_block() + html[at:]


def find_workbenches(start: Path, depth: int = 3, limit: int = 8) -> list[str]:
    """Folders near this one that contain tools/ssot-rules-map.html (the KE Workbench)."""
    seen, out = set(), []
    roots = [p for p in [Path(start).resolve().parent, Path(start).resolve().parent.parent] if p.exists()]
    for root in roots:
        stack = [(root, 0)]
        while stack and len(out) < limit:
            d, lvl = stack.pop()
            if d in seen:
                continue
            seen.add(d)
            if (d / RULES_MAP).is_file():
                out.append(str(d))
                continue
            if lvl >= depth:
                continue
            try:
                kids = sorted((k for k in d.iterdir() if k.is_dir() and not k.name.startswith((".", "node_modules", "__"))),
                              reverse=True)
            except OSError:
                continue
            stack += [(k, lvl + 1) for k in kids]
    return out


def _object_end(text: str, start: int) -> int:
    """Index just past the JavaScript object literal that starts at text[start] == '{'."""
    depth, i, quote = 0, start, None
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise WorkbenchError("could not read the KE Workbench registry")


class Workbench:
    """The KE Workbench folder on this computer, and its SSOT Rules Map."""

    def __init__(self, folder: str | Path) -> None:
        self.folder = Path(folder).expanduser().resolve()
        self.page = self.folder / RULES_MAP
        if not self.page.is_file():
            raise WorkbenchError(f"{self.folder} has no {RULES_MAP}; choose the KE Workbench folder")
        self._cache: tuple[float, dict] | None = None

    def data(self) -> dict:
        """The Rules Map's embedded data (without the overlay), cached until the page changes."""
        mtime = self.page.stat().st_mtime
        if self._cache is None or self._cache[0] != mtime:
            self._cache = (mtime, parse_rules_map(self.page.read_text(encoding="utf-8"))[0])
        return self._cache[1]

    def index(self) -> dict:
        d = self.data()
        return {
            "rules": {r["id"]: r["name"] for r in d["rules"]},
            "cons": {r["id"]: r["name"] for r in d["econs"]},
            "calcs": {r["id"]: r["name"] for r in d["ecalcs"]},
            "consumers": {c["id"]: c["name"] for c in d["consumers"]},
        }

    def lookup(self, rid: str) -> dict | None:
        d = self.data()
        for key, kind in (("rules", "rule"), ("econs", "constraint"), ("ecalcs", "calculation")):
            for r in d[key]:
                if r["id"] == rid:
                    return {"id": rid, "kind": kind, "name": r["name"], "logic": r.get("logic", "")}
        return None

    def loader_installed(self) -> bool:
        return START in self.page.read_text(encoding="utf-8")

    def status(self) -> dict:
        idx = self.index()
        pre = self.folder / PRELOAD_JSON
        published = None
        if pre.is_file():
            try:
                p = json.loads(pre.read_text(encoding="utf-8"))
                published = {"at": p.get("generated_at"), "rules": len(p.get("rules", [])),
                             "standards": len(p.get("std", [])),
                             "standard_links": sum(len(v) for v in p.get("stdLinks", {}).values()) + sum(
                                 len([x for x in r[5].split("; ") if x]) for r in p.get("std", [])),
                             "constraints": len(p.get("econs", [])), "calcs": len(p.get("ecalcs", [])),
                             "consumers": len(p.get("consumers", [])), "links": len(p.get("rows", []))}
            except (OSError, ValueError):
                published = {"at": None, "error": "ssot-preload.json is not readable"}
        return {"folder": str(self.folder), "page": str(self.page), "loader_installed": self.loader_installed(),
                "tools": {t: self.has_tool(t) for t in ("peo-standards-compliance-map", "peo-standards-compliance-map-guide")},
                "backup": (self.page.with_name(self.page.name + BACKUP_SUFFIX)).is_file(),
                "embedded": {k: len(v) for k, v in idx.items()}, "published": published}

    def install(self) -> bool:
        """Add or refresh the loader. Returns True if the page changed."""
        html = self.page.read_text(encoding="utf-8")
        new = install_loader(html)
        if new == html:
            return False
        backup = self.page.with_name(self.page.name + BACKUP_SUFFIX)
        if not backup.exists():
            backup.write_text(strip_loader(html), encoding="utf-8")
        _atomic(self.page, new)
        return True

    def uninstall(self) -> bool:
        html = self.page.read_text(encoding="utf-8")
        new = strip_loader(html)
        if new == html:
            return False
        _atomic(self.page, new)
        return True

    # ------------------------------------------------------------ tools in the KE Workbench's sidebar
    def registry_file(self) -> Path:
        return self.folder / "assets" / "ke-registry.js"

    def has_tool(self, tool_id: str) -> bool:
        reg = self.registry_file()
        return reg.is_file() and f"id: '{tool_id}'" in reg.read_text(encoding="utf-8")

    def install_tool(self, *, tool_id: str, code: str, filename: str, content: bytes, title: str, desc: str,
                     group: str, after: str | None = None, functions=(), std=()) -> dict:
        """Copy a page into tools/ and list it in a group of the KE Workbench's tool registry (once)."""
        reg = self.registry_file()
        if not reg.is_file():
            raise WorkbenchError(f"{self.folder} has no assets/ke-registry.js; is this the KE Workbench?")
        if not re.fullmatch(r"[a-z0-9-]+\.html", filename):
            raise WorkbenchError("the page name must be lower-case letters, digits and dashes, ending in .html")
        page = self.folder / "tools" / filename
        tmp = page.with_name(page.name + ".tmp")
        tmp.write_bytes(content)
        os.replace(tmp, page)
        text = reg.read_text(encoding="utf-8")
        if f"id: '{tool_id}'" in text:
            return {"page": str(page), "registered": False}
        g = text.find(f"id: '{group}'")
        if g < 0:
            raise WorkbenchError(f"the KE Workbench registry has no group {group!r}")
        js = lambda v: json.dumps(v, ensure_ascii=False).replace('"', "'") if isinstance(v, (list, tuple)) else \
            "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"
        entry = (f"{{ id: '{tool_id}', code: '{code}', file: 'tools/{filename}', title: {js(title)},  /* ke-vt */\n"
                 f"          desc: {js(desc)},\n          functions: {js(list(functions))}, std: {js(list(std))} }}")
        tools_at = text.find("tools: [", g)
        at = text.find(f"{{ id: '{after}'", g) if after else -1
        if after and at >= 0 and (text.find("tools: [", tools_at + 8) < 0 or at < text.find("tools: [", tools_at + 8)):
            end = _object_end(text, at)
            text_new = text[:end] + ",\n        " + entry + text[end:]
        else:
            first = text.find("{", tools_at + 8)
            text_new = text[:first] + entry + ",\n        " + text[first:]
        backup = reg.with_name(reg.name + BACKUP_SUFFIX)
        if not backup.exists():
            backup.write_text(text, encoding="utf-8")
        _atomic(reg, text_new)
        return {"page": str(page), "registered": True}

    def publish(self, overlay: dict) -> dict:
        """Write the overlay next to the Rules Map, installing the loader if it is missing."""
        text = json.dumps(overlay, indent=1, ensure_ascii=False)
        _atomic(self.folder / PRELOAD_JSON, text + "\n")
        # </script> inside a string would end the script element early on file:// loads of the page.
        js = json.dumps(overlay, ensure_ascii=False).replace("</", "<\\/")
        _atomic(self.folder / PRELOAD_JS,
                "/* Written by the Semantic Services Workbench (Design Intake). Do not edit; publish again instead. */\n"
                f"window.SSOT_PRELOAD = {js};\n")
        installed = self.install()
        return {"written": [str(PRELOAD_JS), str(PRELOAD_JSON)], "loader_installed_now": installed,
                **self.status()}


def empty_overlay() -> dict:
    return {"format": "ke-vt-ssot-preload", "format_version": 1, "generated_at": _now(),
            "status": PRELOAD_STATUS, "rules": [], "econs": [], "ecalcs": [], "consumers": [], "rows": [],
            "owner": {}, "sources": [], "std": [], "stdLinks": {}}


ID_PATTERNS = {"rule": re.compile(r"^[A-Z]{2,5}-\d{3}$"), "constraint": re.compile(r"^CON-\d{3}$"),
               "calculation": re.compile(r"^CALC-\d{3}$")}
