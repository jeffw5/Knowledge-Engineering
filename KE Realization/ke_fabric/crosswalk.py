"""SSOT crosswalk: which laws, regulations and standards each SSOT rule, constraint and calc answers to.

Authorities come from three places, and each is held once:

  * the PEO Standards & Compliance Map's knowledge graph (peo-standards.ttl): federal, state, county and
    municipal statutes, regulations and ordinances, with citation, agency, threshold, status,
    precedence, the requirements they create and their verification record;
  * the KE governance scheme (ke-governance-scheme.ttl): ISO/IEC standards and W3C specifications,
    with lifecycle status;
  * the SSOT Rules Map's own Standards list, plus a short list of IEEE standards and laws the SSOT
    rules cite that neither source holds (seed/crosswalk_seed.py).

An authority that the Rules Map already lists keeps that row ("same as"); one that sits inside a bundled
row ("Federal and state wage, tax and leave laws") gets its own row marked as part of it. Nothing in the
Rules Map's embedded data is copied or replaced.

Links (rule → authority) are proposed from the Rules Map's existing standard-to-rule mapping (already
in force), from the laws and standards each rule names in its source, and from a curated list. Every
proposal waits for a person's decision; approved links are published with the SSOT pre-load and show
in the Rules Map under each rule's "Implements" line and on the Standards tab.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import re
import threading
from datetime import datetime, timezone
from pathlib import Path

from . import turtle as T
from .registry import _atomic_write

PES = "https://enablingvalue.com/ontology/peo-es#"
KE = "https://enablingvalue.com/ontology/ke-scheme#"
SKOS = "http://www.w3.org/2004/02/skos/core#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
DCT = "http://purl.org/dc/terms/"
SSOT_NS = "https://enablingvalue.com/ssot/"
XW_NS = "https://enablingvalue.com/ontology/ssot-crosswalk#"
SNAPSHOT = Path(__file__).parent / "seed" / "rules_map_snapshot.json.gz"

RELATIONS = ["implements", "conforms-to", "references", "restates"]
LINK_STATUSES = ["existing", "pending", "approved", "rejected"]
LEVELS = ["Federal", "State", "County", "Municipal", "International", "National", "Industry", "Internal"]
STATUS_LABEL = {"InForce": "In force", "InForceChallenged": "In force, under challenge", "Preempted": "Preempted",
                "Rescinded": "Rescinded", "Status_Current": "Published, current",
                "Status_UnderReview": "Published, under systematic review", "Status_ToBeRevised": "Published, to be revised",
                "Status_Draft": "Under development", "Status_Withdrawn": "Withdrawn"}
LEVEL_OF_CLASS = {"FederalJurisdiction": "Federal", "StateJurisdiction": "State", "CountyJurisdiction": "County",
                  "MunicipalJurisdiction": "Municipal"}
YEARS = {str(y) for y in range(1960, 2031)}


class CrosswalkError(ValueError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- sources
def ttl_from_html(html: str) -> dict[str, str]:
    """The Turtle files embedded in a KE map page (<script type="text/turtle" data-file="...">)."""
    out = {m.group(1): m.group(2) for m in
           re.finditer(r'<script type="text/turtle" data-file="([^"]+)">(.*?)</script>', html, re.S)}
    if "peo-standards.ttl" not in out:
        raise CrosswalkError("this page has no embedded peo-standards.ttl; is it the PEO Standards & Compliance Map?")
    return out


def rules_map_snapshot() -> dict:
    with gzip.open(SNAPSHOT, "rt", encoding="utf-8") as f:
        return json.load(f)


def make_snapshot(data: dict) -> dict:
    """The parts of the Rules Map's data the crosswalk reads."""
    keep = ("id", "name", "dom", "type", "src", "jur", "logic", "notes", "doc", "sub", "trig", "st")
    return {"rules": [{k: r.get(k, "") for k in keep} for r in data["rules"]],
            "econs": [{k: r.get(k, "") for k in keep} for r in data["econs"]],
            "ecalcs": [{k: r.get(k, "") for k in keep} for r in data["ecalcs"]],
            "std": data["std"]}


def _numbers(s: str) -> set[str]:
    return {n for n in re.findall(r"(?<![\d.\-])(\d{3,5})(?![\d])", s) if n not in YEARS}


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").upper()


# ---------------------------------------------------------------- authorities
def peo_authorities(ttls: dict[str, str]) -> tuple[list[dict], dict]:
    trip = T.parse(ttls["peo-standards.ttl"])
    if "peo-topics.ttl" in ttls:
        trip += T.parse(ttls["peo-topics.ttl"])
    if "peo-es.ttl" in ttls:
        trip += T.parse(ttls["peo-es.ttl"])
    ix = T.index(trip)
    types = {s: {T.local(t) for t in T.iris(po.get(T.RDF_TYPE))} for s, po in ix.items()}

    def label(iri):
        po = ix.get(iri, {})
        return T.text(po.get(PES + "shortName")) or T.text(po.get(RDFS + "label")) or \
            T.text(po.get(SKOS + "prefLabel")) or T.local(iri)

    def level_of(jur):
        seen = set()
        while jur and jur not in seen:
            seen.add(jur)
            for cls, lvl in LEVEL_OF_CLASS.items():
                if cls in types.get(jur, set()):
                    return lvl
            nxt = T.iris(ix.get(jur, {}).get(PES + "withinJurisdiction"))
            jur = nxt[0] if nxt else None
        return "Federal"

    reqs: dict[str, list[str]] = {}
    for s, po in ix.items():
        if "Requirement" in types.get(s, set()):
            for law in T.iris(po.get(PES + "establishedBy")):
                reqs.setdefault(law, []).append(T.text(po.get(RDFS + "label")))
    out = []
    for s, po in ix.items():
        ty = types.get(s, set())
        kind = next((k for k in ("Statute", "Regulation", "Ordinance") if k in ty), None)
        if not kind:
            continue
        jur = (T.iris(po.get(PES + "appliesIn")) or [None])[0]
        status = (T.iris(po.get(PES + "legalStatus")) or [""])[0]
        prec = {rel: [T.local(x) for x in T.iris(po.get(PES + rel))]
                for rel in ("preemptedBy", "displacedBy", "supplementedBy", "amends", "implements")
                if po.get(PES + rel)}
        ver = T.text(po.get(PES + "lastVerified"))
        out.append({
            "key": T.local(s), "iri": s, "origin": "peo-kg", "kind": kind, "name": T.text(po.get(RDFS + "label")),
            "short": T.text(po.get(PES + "shortName")), "level": level_of(jur), "jurisdiction": label(jur) if jur else "",
            "citation": T.text(po.get(PES + "citation")),
            "agency": ", ".join(label(a) for a in T.iris(po.get(PES + "enforcedBy"))),
            "status": STATUS_LABEL.get(T.local(status), T.local(status)), "status_note": T.text(po.get(PES + "statusNote")),
            "effective": T.text(po.get(PES + "effectiveDate")),
            "threshold": T.text(po.get(PES + "minEmployees")), "threshold_note": T.text(po.get(PES + "thresholdNote")),
            "description": T.text(po.get(DCT + "description")),
            "topics": [label(t) for t in T.iris(po.get(PES + "coversTopic"))],
            "requirements": sorted(reqs.get(s, [])), "precedence": prec,
            "verified": {"date": ver, "source": T.text(po.get(PES + "verifiedAgainst"))} if ver else None,
        })
    return out, {T.local(s): label(s) for s in ix}


def scheme_authorities(ttl: str) -> list[dict]:
    ix = T.index(T.parse(ttl))
    stages: dict[str, list[str]] = {}
    for s, po in ix.items():
        for std in T.iris(po.get(KE + "guidedBy")):
            stages.setdefault(std, []).append(T.text(po.get(SKOS + "prefLabel")))
    out, drafts = [], {}
    for s, po in ix.items():
        ty = {T.local(t) for t in T.iris(po.get(T.RDF_TYPE))}
        if not ty & {"Standard", "StandardSeries", "Specification"}:
            continue
        des = T.text(po.get(KE + "designation")) or T.text(po.get(SKOS + "notation"))
        status = T.local((T.iris(po.get(KE + "status")) or [""])[0])
        rec = {"key": T.local(s), "iri": s, "origin": "ke-scheme",
               "kind": "Specification" if "Specification" in ty else "Standard series" if "StandardSeries" in ty else "Standard",
               "name": T.text(po.get(SKOS + "prefLabel")) or des, "designation": des,
               "body": T.text(po.get(KE + "committee")) or ("W3C" if "Specification" in ty else ""),
               "level": "International", "status": STATUS_LABEL.get(status, ""), "issued": T.text(po.get(DCT + "issued")),
               "description": T.text(po.get(DCT + "description")), "relevance": T.text(po.get(KE + "relevance")),
               "lifecycle_stages": sorted(stages.get(s, [])), "url": T.iris(po.get(KE + "isoPage"))[:1]}
        rec["url"] = rec["url"][0] if rec["url"] else ""
        if re.search(r"\b(DIS|FDIS|CD)\b", des) or status in ("Status_Withdrawn",):
            drafts.setdefault(next(iter(_numbers(des)), ""), []).append(f"{des} ({rec['status'].lower()})")
            continue
        out.append(rec)
    for r in out:
        nums = _numbers(r["designation"])
        extra = [d for n in nums for d in drafts.get(n, [])]
        if extra:
            r["related_editions"] = extra
    return out


def std_authorities(std_rows: list[list]) -> list[dict]:
    out = []
    for s in std_rows:
        name = s[1]
        level = ("International" if re.search(r"\bISO\b|\bIEC\b|W3C|OWASP|CNCF|LKIF|KGCL", name)
                 else "National" if re.search(r"NIST|AICPA|SOC", name)
                 else "Internal" if re.search(r"Holonic|RDSG|Metric Definition|Quality-by-design|Pricing|Data classification", name)
                 else "Federal" if re.search(r"Federal|FTC|Lanham|CAN-SPAM|E-SIGN|ERISA|Title VII|HIPAA|SOX|IRC", name)
                 else "State" if re.search(r"State|CCPA|Colorado", name) else "Industry")
        out.append({"key": s[0], "row_id": s[0], "origin": "rules-map", "kind": s[3], "name": name, "family": s[2],
                    "level": level, "description": s[4], "existing_rules": [x for x in re.split(r";\s*", s[5] or "") if x]})
    return out


def _row_aliases(row_name: str) -> list[tuple[str, bool]]:
    """(pattern, case_sensitive) aliases for an existing Standards row."""
    out = []
    for n in _numbers(row_name):
        out.append((rf"(?<![\d.]){n}(?![\d])", True))
    for tok in re.split(r"[\s;,/()+]+", row_name):
        if len(tok) >= 4 and tok.isupper() and tok.isalpha() and tok not in {"ISO", "IEC", "NIST", "LLM", "TSC", "AIMS", "ISMS", "PIMS"}:
            out.append((rf"\b{re.escape(tok)}\b", True))
    if "SOC 2" in row_name or "SOC 1" in row_name:
        out.append((r"\bSOC ?[12]\b|SSAE ?18", True))
    if "Colorado AI Act" in row_name:
        out.append((r"Colorado AI Act", False))
    return out


# ---------------------------------------------------------------- the store
class Crosswalk:
    def __init__(self, root: Path, on_change=None) -> None:
        self.root = Path(root)
        self.file = self.root / "crosswalk.json"
        self._emit = on_change or (lambda *a, **k: None)
        self._lock = threading.RLock()

    def _load(self) -> dict:
        if not self.file.exists():
            return {"built_at": None, "sources": {}, "authorities": {}, "links": {}}
        return json.loads(self.file.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        _atomic_write(self.file, json.dumps(data, indent=1, ensure_ascii=False))

    def exists(self) -> bool:
        return self.file.exists()

    # ------------------------------------------------------------ build
    def build(self, peo_ttls: dict[str, str] | None, rules_map: dict, overlay: dict | None = None,
              sources: dict | None = None) -> dict:
        from .seed import crosswalk_seed as SEED

        std_rows = rules_map["std"]
        auths: dict[str, dict] = {}
        for a in std_authorities(std_rows):
            auths[a["key"]] = a

        def row_like(sub: str) -> str | None:
            return next((s[0] for s in std_rows if sub.lower() in s[1].lower()), None)

        part_of = {}
        for sub, keys in SEED.PART_OF:
            rid = row_like(sub)
            if rid:
                part_of.update({k: rid for k in keys})
        peo_labels = {}
        if peo_ttls:
            laws, peo_labels = peo_authorities(peo_ttls)
            for a in laws:
                a.update(row_id=f"XW-{_slug(a['key'])}", family=f"Law · {a['level']}", part_of=part_of.get(a["key"]))
                auths[a["key"]] = a
            if "ke-governance-scheme.ttl" in peo_ttls:
                for a in scheme_authorities(peo_ttls["ke-governance-scheme.ttl"]):
                    nums = _numbers(a["designation"])
                    main = sorted(nums, key=len, reverse=True)[0] if nums else None
                    same = None
                    if a["kind"] == "Specification":
                        same = row_like("W3C RDF")
                    elif main:
                        same = next((s[0] for s in std_rows if main in _numbers(s[1])), None)
                    a.update(same_as=same, row_id=same or f"XW-{_slug(a['designation'].split(':')[0])}",
                             family="ISO standards (KE governance scheme)")
                    auths[a["key"]] = a
        for a in SEED.IEEE:
            auths[a["key"]] = {**{k: v for k, v in a.items() if k != "verified"}, "origin": "added", "kind": "Standard",
                               "level": "International", "body": "IEEE", "family": "IEEE standards",
                               "row_id": f"XW-{a['key']}", "verified": {"date": a["verified"][0], "source": a["verified"][1]}}
        for a in SEED.CITED_LAWS:
            same = row_like(a["same_as"]) if a.get("same_as") else None
            auths[a["key"]] = {**{k: v for k, v in a.items() if k not in ("verified", "same_as")}, "origin": "added",
                               "family": f"Law · {a['level']}", "same_as": same, "row_id": same or f"XW-{a['key']}",
                               "verified": {"date": a["verified"][0], "source": a["verified"][1]} if a.get("verified") else None}
        # one row per authority: a "same as" authority shows on the existing row
        for a in auths.values():
            a.setdefault("row_id", a["key"])
            a["new_row"] = a["origin"] != "rules-map" and not a.get("same_as")

        # ---- rules in scope: the Rules Map's own, plus pre-loaded items
        items = []
        for kind, key in (("rule", "rules"), ("con", "econs"), ("calc", "ecalcs")):
            for r in rules_map.get(key, []):
                items.append({**r, "_kind": kind, "_source": "embedded"})
            for r in (overlay or {}).get(key, []):
                items.append({**r, "_kind": kind, "_source": "pre-load"})
        by_id = {r["id"]: r for r in items}

        # ---- aliases
        alias: list[tuple[str, re.Pattern]] = []
        for a in auths.values():
            pats = []
            if a["origin"] == "peo-kg":
                if a.get("short") and a["short"] not in SEED.NO_SHORT:
                    short = a["short"]
                    pats.append((rf"\b{re.escape(short)}\b", len(short) <= 6 and short.isupper()))
                pats.append((re.escape(a["name"]), False))
                pats += [(rf"\b{re.escape(x)}\b" if x[0].isalnum() else re.escape(x), len(x) <= 6 and x.isupper())
                         for x in SEED.ALIASES.get(a["key"], [])]
            elif a["origin"] == "added":
                pats += [(re.escape(x), len(x) <= 6 and x.isupper()) for x in a.get("aliases", [])]
                if a.get("designation"):
                    pats.append((re.escape(a["designation"].split("-")[0]) + r"\b", True))
            elif a["origin"] == "rules-map":
                pats += _row_aliases(a["name"])
            elif a["origin"] == "ke-scheme" and a.get("new_row"):
                for n in _numbers(a["designation"]):
                    pats.append((rf"ISO[^;]{{0,10}}(?<![\d.]){n}(?![\d])", True))
            for p, cs in pats:
                alias.append((a["key"], re.compile(p, 0 if cs else re.I)))

        proposals: dict[str, dict] = {}

        def propose(rule, key, relation, origin, note=""):
            if key not in auths or rule not in by_id:
                return
            r = by_id[rule]
            lid = f"{rule}|{key}"
            cur = proposals.get(lid)
            if cur:
                cur["origins"] = sorted(set(cur["origins"]) | {origin})
                if RELATIONS.index(relation) < RELATIONS.index(cur["relation"]):
                    cur["relation"] = relation
                if note and note not in cur["note"]:
                    cur["note"] = "; ".join(x for x in (cur["note"], note) if x)
                return
            proposals[lid] = {"id": lid, "rule": rule, "rule_name": r.get("name", ""), "rule_kind": r["_kind"],
                              "rule_source": r["_source"], "rule_domain": r.get("dom", ""), "key": key,
                              "relation": relation, "origins": [origin], "note": note}

        # 1. the Rules Map's own standard → rule mapping
        for a in auths.values():
            for rid in a.get("existing_rules", []):
                propose(rid, a["key"], "implements", "rules-map")
        # 2. named in the rule
        for r in items:
            src_txt = " ".join(str(r.get(k, "")) for k in ("name", "src"))
            other = " ".join(str(r.get(k, "")) for k in ("jur", "logic", "notes", "doc", "sub", "trig"))
            for key, pat in alias:
                a = auths[key]
                if a.get("same_as") and a["origin"] == "ke-scheme":
                    continue          # an ISO record shown on an existing row matches through that row
                if pat.search(src_txt):
                    propose(r["id"], key, "implements", "named-in-rule")
                elif pat.search(other):
                    propose(r["id"], key, "references", "named-in-rule")
        # 3. curated
        for rule, key, relation, note in SEED.CURATED:
            if key.startswith("std:"):
                key = row_like(key[4:]) or ""
            propose(rule, key, relation, "curated", note)
        # a link to a "same as" authority is a link to its row's authority
        merged: dict[str, dict] = {}
        for p in proposals.values():
            a = auths[p["key"]]
            if a.get("same_as") and a["same_as"] in auths:
                p = {**p, "id": f"{p['rule']}|{a['same_as']}", "via": a["key"], "key": a["same_as"]}
            if p["id"] in merged:
                m = merged[p["id"]]
                m["origins"] = sorted(set(m["origins"]) | set(p["origins"]))
                m["note"] = "; ".join(x for x in (m["note"], p["note"]) if x and x not in m["note"])
            else:
                merged[p["id"]] = p

        # a rule linked to a law in detail does not also need a proposed link to the bundled row it sits in
        detail = {(p["rule"], auths[p["key"]].get("part_of")) for p in merged.values() if auths[p["key"]].get("part_of")}
        merged = {lid: p for lid, p in merged.items()
                  if not ((p["rule"], p["key"]) in detail and set(p["origins"]) == {"named-in-rule"})}

        with self._lock:
            data = self._load()
            old = data["links"]
            links = {}
            for lid, p in merged.items():
                prev = old.get(lid)
                if "rules-map" in p["origins"]:
                    status, decided = "existing", None
                elif prev and prev["status"] in ("approved", "rejected"):
                    status, decided = prev["status"], prev.get("decided_at")
                else:
                    status, decided = "pending", None
                links[lid] = {**p, "status": status, "decided_at": decided}
            kept = [lid for lid, l in old.items() if lid not in links and l["status"] == "approved"]
            for lid in kept:            # an approved link whose basis disappeared stays, marked
                links[lid] = {**old[lid], "orphaned": True}
            data.update(built_at=_now(), authorities=auths, links=links,
                        items=[{"id": r["id"], "name": r.get("name", ""), "dom": r.get("dom", ""), "kind": r["_kind"],
                                "source": r["_source"]} for r in items],
                        sources={**(sources or {}), "peo_labels": len(peo_labels)})
            self._save(data)
        summary = self.summary()
        self._emit("crosswalk.build", "crosswalk", f"Built the SSOT crosswalk: {summary['authorities']} authorities, "
                   f"{summary['links']['existing']} existing links, {summary['links']['pending']} proposed")
        return summary

    # ------------------------------------------------------------ reading
    def summary(self) -> dict:
        with self._lock:
            data = self._load()
        auths, links = data["authorities"], data["links"]
        by_status = {s: 0 for s in LINK_STATUSES}
        for l in links.values():
            by_status[l["status"]] += 1
        fam: dict[str, int] = {}
        for a in auths.values():
            fam[a.get("family", "Other")] = fam.get(a.get("family", "Other"), 0) + 1
        live = [l for l in links.values() if l["status"] in ("existing", "approved")]
        rules_linked = {l["rule"] for l in live}
        return {"built_at": data["built_at"], "authorities": len(auths), "families": fam,
                "new_rows": sum(1 for a in auths.values() if a.get("new_row")), "links": by_status,
                "rules_linked": len(rules_linked), "sources": data.get("sources", {})}

    def view(self) -> dict:
        with self._lock:
            data = self._load()
        auths, links = data["authorities"], data["links"]
        per: dict[str, dict] = {k: {s: 0 for s in LINK_STATUSES} for k in auths}
        for l in links.values():
            per.setdefault(l["key"], {s: 0 for s in LINK_STATUSES})[l["status"]] += 1
        alist = []
        for a in auths.values():
            if a.get("same_as") and a["same_as"] in auths:
                continue           # shown on the row it is the same as
            alist.append({k: a.get(k) for k in ("key", "row_id", "name", "short", "family", "level", "kind", "jurisdiction",
                                                "citation", "designation", "status", "origin", "new_row", "part_of",
                                                "verified")} | {"links": per.get(a["key"])})
        live = {l["rule"] for l in links.values() if l["status"] in ("existing", "approved")}
        proposed = {l["rule"] for l in links.values() if l["status"] == "pending"}
        unlinked = [dict(i, proposed=i["id"] in proposed) for i in data.get("items", []) if i["id"] not in live]
        return {**self.summary(), "authority_list": sorted(alist, key=lambda a: (a["family"] or "", a["name"] or "")),
                "items_total": len(data.get("items", [])), "unlinked": unlinked,
                "link_list": sorted(links.values(), key=lambda l: (l["rule"], l["key"])),
                "relations": RELATIONS, "statuses": LINK_STATUSES}

    def authority(self, key: str) -> dict:
        with self._lock:
            data = self._load()
        a = data["authorities"].get(key)
        if a is None:
            raise CrosswalkError(f"no authority {key!r}")
        same = [b for b in data["authorities"].values() if b.get("same_as") == key]
        return {**a, "same_as_records": same, "links": [l for l in data["links"].values() if l["key"] == key]}

    # ------------------------------------------------------------ decisions
    def decide(self, lid: str, action: str, relation: str | None = None) -> dict:
        if action not in ("approve", "reject", "reopen"):
            raise CrosswalkError("action is approve, reject or reopen")
        with self._lock:
            data = self._load()
            l = data["links"].get(lid)
            if l is None:
                raise CrosswalkError(f"no link {lid!r}")
            if l["status"] == "existing":
                raise CrosswalkError("this link is already in the Rules Map's own data; change it in the SSOT Editor")
            if relation:
                if relation not in RELATIONS:
                    raise CrosswalkError(f"relation is one of {', '.join(RELATIONS)}")
                l["relation"] = relation
            l["status"] = {"approve": "approved", "reject": "rejected", "reopen": "pending"}[action]
            l["decided_at"] = _now() if action != "reopen" else None
            self._save(data)
        name = data["authorities"].get(l["key"], {}).get("name", l["key"])
        past = {"approve": "Approved", "reject": "Rejected", "reopen": "Reopened"}[action]
        self._emit(f"crosswalk.{action}", l["rule"], f"{past} crosswalk link {l['rule']} {l['relation']} {name}")
        return l

    def approve_all(self, *, origin: str | None = None, key: str | None = None, rule: str | None = None) -> dict:
        n = 0
        with self._lock:
            data = self._load()
            for l in data["links"].values():
                if l["status"] != "pending":
                    continue
                if (origin and origin not in l["origins"]) or (key and l["key"] != key) or (rule and l["rule"] != rule):
                    continue
                l.update(status="approved", decided_at=_now())
                n += 1
            self._save(data)
        what = " ".join(x for x in (origin and f"from {origin}", key and f"for {key}", rule and f"on {rule}") if x)
        self._emit("crosswalk.approve", "crosswalk", f"Approved {n} crosswalk links {what}".strip())
        return {"approved": n}

    # ------------------------------------------------------------ output
    def _requires(self, a: dict, auths: dict) -> str:
        bits = [a.get("description") or a.get("relevance") or ""]
        if a.get("citation"):
            bits.append(f"Citation: {a['citation']}.")
        if a.get("designation") and a["origin"] != "peo-kg":
            bits.append(f"Designation: {a['designation']}" + (f" ({a['body']})" if a.get("body") else "") + ".")
        if a.get("agency"):
            bits.append(f"Enforced by {a['agency']}.")
        if a.get("threshold") and a["threshold"] not in ("", "1"):
            bits.append(f"Applies from {a['threshold']} employees.")
        if a.get("threshold_note"):
            bits.append(a["threshold_note"])
        if a.get("requirements"):
            bits.append("Creates: " + "; ".join(a["requirements"]) + ".")
        rel_words = {"preemptedBy": "Preempted by", "displacedBy": "Displaced by", "supplementedBy": "Supplemented by",
                     "amends": "Amends", "implements": "Implements"}
        for rel, keys in (a.get("precedence") or {}).items():
            names = [auths.get(k, {}).get("short") or auths.get(k, {}).get("name") or k for k in keys]
            bits.append(f"{rel_words[rel]} {', '.join(names)}.")
        if a.get("status_note"):
            bits.append(a["status_note"])
        if a.get("lifecycle_stages"):
            bits.append("Guides lifecycle stages: " + "; ".join(a["lifecycle_stages"]) + ".")
        if a.get("related_editions"):
            bits.append("Related editions: " + "; ".join(a["related_editions"]) + ".")
        if a.get("part_of"):
            bits.append(f"Detail of {a['part_of']} in this map.")
        v = a.get("verified")
        bits.append(f"Verified {v['date']} against {v['source']}." if v and v.get("date") else "Not yet verified.")
        src = {"peo-kg": "PEO Standards & Compliance Map", "ke-scheme": "KE governance scheme",
               "added": "SSOT crosswalk"}.get(a["origin"], "")
        if src:
            bits.append(f"Source: {src}.")
        return " ".join(b for b in bits if b)

    def contribution(self) -> dict:
        """What the crosswalk adds to the Rules Map pre-load: new Standards rows and new links on existing rows."""
        with self._lock:
            data = self._load()
        auths, links = data["authorities"], data["links"]
        approved: dict[str, list[str]] = {}
        for l in links.values():
            if l["status"] == "approved":
                approved.setdefault(auths.get(l["key"], {}).get("row_id", l["key"]), []).append(l["rule"])
        rows, std_links = [], {}
        for a in sorted(auths.values(), key=lambda a: (a.get("family", ""), a.get("name", ""))):
            if a.get("new_row"):
                kind = " · ".join(x for x in (a.get("kind"), a.get("jurisdiction") or a.get("body"), a.get("status")) if x)
                rows.append([a["row_id"], a.get("name", ""), a.get("family", ""), kind, self._requires(a, auths),
                             "; ".join(sorted(set(approved.get(a["row_id"], []))))])
            elif a["origin"] == "rules-map" and approved.get(a["row_id"]):
                std_links[a["row_id"]] = sorted(set(approved[a["row_id"]]) - set(a.get("existing_rules", [])))
        return {"std": rows, "stdLinks": {k: v for k, v in std_links.items() if v}}

    def turtle(self) -> str:
        with self._lock:
            data = self._load()
        auths = data["authorities"]
        lines = [f"@prefix xw: <{XW_NS}> .", f"@prefix ssot: <{SSOT_NS}rule/> .",
                 f"@prefix rdfs: <{RDFS}> .", f"@prefix dcterms: <{DCT}> .", "",
                 f"<{SSOT_NS}crosswalk> a xw:Crosswalk ; dcterms:modified \"{data['built_at'] or _now()}\" .", ""]

        def iri(a):
            return a.get("iri") or f"{SSOT_NS}authority/{a['key']}"

        def lit(s):
            return json.dumps(s, ensure_ascii=False)

        for a in auths.values():
            lines.append(f"<{iri(a)}> rdfs:label {lit(a.get('name', ''))} ; xw:rulesMapRow {lit(a.get('row_id', ''))}"
                         + (f" ; xw:sameRowAs <{iri(auths[a['same_as']])}>" if a.get("same_as") in auths else "") + " .")
        lines.append("")
        prop = {"implements": "implements", "conforms-to": "conformsTo", "references": "references", "restates": "restates"}
        for l in sorted(data["links"].values(), key=lambda l: l["id"]):
            if l["status"] in ("existing", "approved") and l["key"] in auths:
                rid = re.sub(r"[^A-Za-z0-9_-]", "_", l["rule"])
                lines.append(f"ssot:{rid} xw:{prop[l['relation']]} <{iri(auths[l['key']])}> .")
        return "\n".join(lines) + "\n"

    def fingerprint(self) -> dict:
        s = self.summary()
        c = self.contribution()
        return {"authorities": s["authorities"], "links": s["links"], "rules_linked": s["rules_linked"],
                "sha256": hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False).encode()).hexdigest()}
