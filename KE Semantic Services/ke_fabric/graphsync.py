"""Keeps the roadmap, the Agent Registry and the SSOT in step through GraphDB.

Each system owns one graph in the SKL repository and only writes its own:

  roadmap (PLM)     <…/resource/delivery-roadmap/semantic-architecture-roadmap/>   the roadmap page
  agent registry    <…/resource/delivery-roadmap/agent-registry/>                  this module, from registry/catalog.json
  SSOT Rules Map    <…/ssot/rules-map/DATA>                                        the KE Workbench Rules Map editor

This module reads all three and writes two derived graphs:

  SSOT couplings    <…/resource/delivery-roadmap/ssot-couplings/>   typed SSOT items (rule, constraint, calculation) with
                    binding time (design-time, run-time or both), the Rules Map consumers and what each applies,
                    enforces, reads, computes or publishes, and the approved crosswalk to registry components
  impact            <…/resource/delivery-roadmap/impact/>           what a roadmap slip or an SSOT change touches:
                    registry components, the SSOT items coupled to them, roadmap packages and tracks, and
                    enterprise services through approved holon-to-domain links

Impact is flagged, never applied: no other system's dates or phases change. Each run that finds a new slip, a new
SSOT change or a newly unreleased design input adds one record to <https://www.insperity.com/graph/change-log>.

The sync runs on a timer (default 30 s), right after a registry edit, and on demand (POST /api/sync/run).
Standard library only.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SKL = "https://www.insperity.com/"
RM = SKL + "ontology/delivery-roadmap/"
CORE = SKL + "ontology/core/"
G_ROADMAP = SKL + "resource/delivery-roadmap/semantic-architecture-roadmap/"
G_REGISTRY = SKL + "resource/delivery-roadmap/agent-registry/"
G_COUPLINGS = SKL + "resource/delivery-roadmap/ssot-couplings/"
G_IMPACT = SKL + "resource/delivery-roadmap/impact/"
G_SSOT = SKL + "ssot/rules-map/DATA"
G_CHANGELOG = SKL + "graph/change-log"
REQ_BASE = SKL + "resource/delivery-roadmap/requirement/"
SSOT_V = SKL + "ssot/vocab#"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
NS = {"rm": RM, "rmd": G_ROADMAP, "reg": G_REGISTRY, "cpl": G_COUPLINGS, "imp": G_IMPACT, "core": CORE,
      "skos": "http://www.w3.org/2004/02/skos/core#", "dcterms": "http://purl.org/dc/terms/",
      "prov": "http://www.w3.org/ns/prov#", "xsd": "http://www.w3.org/2001/XMLSchema#",
      "rdfs": "http://www.w3.org/2000/01/rdf-schema#", "owl": "http://www.w3.org/2002/07/owl#"}
PREFIXES = "".join(f"@prefix {k}: <{v}> .\n" for k, v in NS.items())
SPARQL_PREFIXES = "".join(f"PREFIX {k}: <{v}>\n" for k, v in NS.items())

GROUP_LABELS = {"ss-inbound": "Inbound", "ss-processing": "Processing", "ss-outbound": "Outbound",
                "ss-common": "Common (shared)"}
TYPE_CLASS = {"agent": "agent", "microservice": "microservice", "foundation": "platform-foundation",
              "calculation": "ssot-calculation"}
MODES = {"Applies": "applies", "Enforces": "enforces", "Reads": "reads", "Computes": "computes",
         "Publishes": "publishes"}
DESIGN_STAGES = {"discover", "define", "design", "design-time", "develop", "deliver"}
RUN_STAGES = {"run", "run-time"}
DEFAULTS = {"url": "http://localhost:7200", "repository": "value-kb", "enabled": False, "interval": 30,
            "readiness_weeks": 4}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "x"


def lit(s) -> str:
    return json.dumps("" if s is None else str(s), ensure_ascii=False)


def gate_of_phase(phase: str) -> str | None:
    """The roadmap gate a registry build phase stands for. 'Later' has none."""
    p = phase or ""
    if p.startswith("Later") or not p:
        return None
    m = re.match(r"Phase (\d)", p)
    if m:
        return {"0": "G0", "1": "G1", "2": "G2", "3": "G3", "4": "PH4"}.get(m.group(1))
    m = re.search(r"\b(M\d|G\d|F\d|DH|PH4)\b", p)
    return m.group(1) if m else None


def binding_time(life: str) -> str:
    """design-time, run-time or both, from the Rules Map lifecycle stage."""
    parts = {x.strip().lower() for x in re.split(r"[/,]| to ", life or "") if x.strip()}
    d, r = bool(parts & DESIGN_STAGES), bool(parts & RUN_STAGES)
    return "both" if d and r else "run-time" if r else "design-time" if d else "unspecified"


def ids_in(text: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"\b[A-Z]{2,5}-\d{3}\b", text or "")))


class GraphError(RuntimeError):
    pass


class GraphDB:
    """Minimal GraphDB / RDF4J client: SPARQL select, update, and the graph store protocol."""

    def __init__(self, url: str, repository: str, timeout: int = 60) -> None:
        self.base = url.rstrip("/") + "/repositories/" + urllib.parse.quote(repository)
        self.timeout = timeout

    def _req(self, method: str, url: str, body: bytes | None = None, ctype: str | None = None,
             accept: str | None = None) -> bytes:
        req = urllib.request.Request(url, data=body, method=method)
        if ctype:
            req.add_header("Content-Type", ctype)
        if accept:
            req.add_header("Accept", accept)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and method == "GET":
                return b""
            raise GraphError(f"GraphDB {method} {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None
        except OSError as e:
            raise GraphError(f"GraphDB is not reachable at {self.base} ({e})") from None

    def select(self, query: str) -> list[dict]:
        body = urllib.parse.urlencode({"query": SPARQL_PREFIXES + query}).encode()
        raw = self._req("POST", self.base, body, "application/x-www-form-urlencoded",
                        "application/sparql-results+json")
        rows = json.loads(raw or b'{"results":{"bindings":[]}}')["results"]["bindings"]
        return [{k: v for k, v in r.items()} for r in rows]

    def update(self, update: str) -> None:
        self._req("POST", self.base + "/statements", (SPARQL_PREFIXES + update).encode("utf-8"),
                  "application/sparql-update")

    def _graph_url(self, g: str) -> str:
        return self.base + "/rdf-graphs/service?graph=" + urllib.parse.quote(g, safe="")

    def put_graph(self, g: str, turtle: str) -> None:
        self._req("PUT", self._graph_url(g), turtle.encode("utf-8"), "text/turtle;charset=UTF-8")

    def get_graph(self, g: str) -> str:
        return self._req("GET", self._graph_url(g), accept="application/n-triples").decode("utf-8")


# ----------------------------------------------------------------------------- Rules Map decoding
def decode_rules_map(rows: list[dict]) -> dict | None:
    """Rebuild the Rules Map DATA object from its graph (the KE Workbench ke-ssot-store encoding)."""
    idx: dict[str, list] = {}

    def key(t: dict) -> str:
        return ("_:" if t["type"] == "bnode" else "") + t["value"]

    for b in rows:
        idx.setdefault(key(b["s"]), []).append((b["p"]["value"], b["o"]))

    def one(k: str, p: str):
        for pp, o in idx.get(k, []):
            if pp == p:
                return o
        return None

    def val(t, depth=0):
        if t is None or depth > 60:
            return None
        if t["type"] == "literal":
            dt = t.get("datatype", "")
            if re.search(r"integer|decimal|double|float|long|int$", dt):
                try:
                    v = float(t["value"])
                    return int(v) if v.is_integer() else v
                except ValueError:
                    return t["value"]
            if dt.endswith("boolean"):
                return t["value"] == "true"
            return t["value"]
        k = key(t)
        types = {o["value"] for p, o in idx.get(k, []) if p == RDF + "type"}
        if SSOT_V + "Seq" in types or RDF + "Seq" in types:
            ln = one(k, SSOT_V + "length")
            n = int(float(ln["value"])) if ln else 0
            return [val(one(k, f"{RDF}_{i}"), depth + 1) for i in range(1, n + 1)]
        ks = one(k, SSOT_V + "keys")
        if ks:
            out = {}
            for kk in json.loads(ks["value"]):
                out[kk] = val(one(k, SSOT_V + urllib.parse.quote(kk, safe="")), depth + 1)
            return out
        return t["value"] if t["type"] == "uri" else None

    for k in idx:
        ks = one(k, SSOT_V + "keys")
        if ks and '"consumers"' in ks["value"] and '"rows"' in ks["value"]:
            return val({"type": "bnode" if k.startswith("_:") else "uri", "value": k.removeprefix("_:")})
    return None


# ----------------------------------------------------------------------------- the sync
class GraphSync:
    def __init__(self, home: Path, catalog, log=None) -> None:
        self.home = Path(home)
        self.catalog = catalog
        # Kept apart from registry/settings.json, which the fabric settings rewrite with their own keys only.
        self.settings_file = self.home / "registry" / "graphdb.json"
        self.state_file = self.home / "registry" / "sync_state.json"
        self.consumers_file = self.home / "registry" / "ssot_consumers.json"
        self.domains_file = self.home / "registry" / "service_domains.json"
        self.log = log
        self._lock = threading.RLock()
        self._wake = threading.Event()
        self._thread: threading.Thread | None = None
        self._stop = False
        self.last: dict = {"at": None, "ok": None, "error": None, "counts": {}, "duration_ms": None}
        self.impact: dict = {"by_component": {}, "by_deliverable": {}, "records": []}
        self._seed_files()

    # ------------------------------------------------------------------ settings and files
    def settings(self) -> dict:
        s = self._read(self.settings_file, {})
        return {**DEFAULTS, **{k: v for k, v in s.items() if k in DEFAULTS}}

    def set_settings(self, body: dict) -> dict:
        g = self.settings()
        for k in ("url", "repository"):
            if k in body:
                v = str(body[k]).strip()
                if not v:
                    raise ValueError(f"{k} is required")
                g[k] = v
        if "enabled" in body:
            g["enabled"] = bool(body["enabled"])
        for k, lo, hi in (("interval", 10, 3600), ("readiness_weeks", 0, 26)):
            if k in body:
                g[k] = max(lo, min(hi, int(body[k])))
        self._write(self.settings_file, g)
        self.wake()
        return g

    @staticmethod
    def _write(path: Path, obj) -> None:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(path)

    def _read(self, path: Path, default):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return default

    def _seed_files(self) -> None:
        seed = Path(__file__).resolve().parent / "seed"
        for target, name in ((self.consumers_file, "ssot_consumers_seed.json"),
                             (self.domains_file, "service_domains_seed.json")):
            if not target.exists() and (seed / name).exists():
                target.write_text((seed / name).read_text(encoding="utf-8"), encoding="utf-8")
        st = self._read(self.state_file, {})
        if not st.get("links_seeded") and (seed / "roadmap_links_seed.json").exists():
            links = json.loads((seed / "roadmap_links_seed.json").read_text(encoding="utf-8"))
            for e in self.catalog.list():
                if "deliverables" not in e and e["id"] in links:
                    try:
                        self.catalog.update(e["id"], {"deliverables": links[e["id"]]})
                    except Exception:  # noqa: BLE001 - a bad seed row must not stop the server
                        pass
            st["links_seeded"] = now_iso()
            self._write(self.state_file, st)

    # ------------------------------------------------------------------ crosswalk review
    def consumers(self) -> dict:
        return self._read(self.consumers_file, {"consumers": {}})

    def decide_consumer(self, cid: str, action: str, components: list[str] | None = None) -> dict:
        if action not in ("approve", "reject", "propose"):
            raise ValueError("action must be approve, reject or propose")
        with self._lock:
            data = self.consumers()
            c = data["consumers"].setdefault(cid, {"components": [], "match": "close", "status": "proposed"})
            if components is not None:
                known = {e["id"] for e in self.catalog.list()}
                bad = [x for x in components if x not in known]
                if bad:
                    raise ValueError(f"unknown registry components: {', '.join(bad)}")
                c["components"] = list(dict.fromkeys(components))
            c["status"] = {"approve": "approved", "reject": "rejected", "propose": "proposed"}[action]
            c["decided_at"] = now_iso()
            self._write(self.consumers_file, data)
        if self.log:
            self.log.add("sync.crosswalk", cid, f"Rules Map consumer {cid} {c['status']}"
                         + (f" as {', '.join(c['components'])}" if c["components"] else ""))
        self.wake()
        return c

    def domains(self) -> dict:
        return self._read(self.domains_file, {"holons": {}})

    def decide_domain(self, holon: str, action: str, domains: list[str] | None = None) -> dict:
        if action not in ("approve", "reject", "propose"):
            raise ValueError("action must be approve, reject or propose")
        with self._lock:
            data = self.domains()
            h = data["holons"].setdefault(holon, {"domains": [], "status": "proposed"})
            if domains is not None:
                h["domains"] = [d for d in dict.fromkeys(domains) if re.fullmatch(r"[a-z0-9.\-]+", d)]
            h["status"] = {"approve": "approved", "reject": "rejected", "propose": "proposed"}[action]
            h["decided_at"] = now_iso()
            self._write(self.domains_file, data)
        if self.log:
            self.log.add("sync.domains", holon, f"Holon {holon} → {', '.join(h['domains']) or 'no domain'} {h['status']}")
        self.wake()
        return h

    # ------------------------------------------------------------------ thread
    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._loop, name="graphsync", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop = True
        self._wake.set()

    def wake(self) -> None:
        self._wake.set()

    def on_change(self, kind: str, target: str, summary: str, **_data) -> None:
        """Hooked to the registry's change events: sync soon after any edit."""
        if kind.startswith("entry."):
            self._wake.set()

    def _loop(self) -> None:
        while not self._stop:
            s = self.settings()
            if s["enabled"]:
                try:
                    self.run()
                except Exception as e:  # noqa: BLE001 - the loop must survive any one failure
                    self.last = {**self.last, "at": now_iso(), "ok": False, "error": str(e)}
            self._wake.wait(timeout=s["interval"])
            self._wake.clear()

    def status(self) -> dict:
        st = self._read(self.state_file, {})
        cons = self.consumers()["consumers"]
        doms = self.domains()["holons"]
        count = lambda d, k: sum(1 for x in d.values() if x.get("status") == k)  # noqa: E731
        return {"settings": self.settings(), "last": self.last,
                "fingerprints": {k: st.get(k) for k in ("roadmap", "ssot", "registry")},
                "crosswalk": {k: count(cons, k) for k in ("proposed", "approved", "rejected")},
                "domains": {k: count(doms, k) for k in ("proposed", "approved", "rejected")},
                "graphs": {"roadmap": G_ROADMAP, "registry": G_REGISTRY, "ssot": G_SSOT,
                           "couplings": G_COUPLINGS, "impact": G_IMPACT}}

    # ------------------------------------------------------------------ one run
    def run(self, force: bool = False) -> dict:
        with self._lock:
            t0 = time.time()
            s = self.settings()
            db = GraphDB(s["url"], s["repository"])
            st = self._read(self.state_file, {})
            entries = self.catalog.list()
            cons = self.consumers()["consumers"]
            doms = self.domains()["holons"]

            roadmap = self._read_roadmap(db)
            ssot_rows = db.select(f"SELECT ?s ?p ?o WHERE {{ GRAPH <{G_SSOT}> {{ ?s ?p ?o }} }}")
            ssot = decode_rules_map(ssot_rows) or {}

            fp_road = hashlib.sha1(json.dumps(roadmap, sort_keys=True).encode()).hexdigest()
            fp_ssot = hashlib.sha1(json.dumps(ssot, sort_keys=True).encode()).hexdigest()
            fp_reg = hashlib.sha1(json.dumps([entries, cons, doms], sort_keys=True).encode()).hexdigest()
            changed = force or (fp_road, fp_ssot, fp_reg) != (st.get("roadmap"), st.get("ssot"), st.get("registry"))

            items = self._ssot_items(ssot)
            if changed:
                db.put_graph(G_REGISTRY, self.registry_ttl(entries, cons, roadmap))
                db.put_graph(G_COUPLINGS, self.couplings_ttl(ssot, items))
            impact = self.compute_impact(entries, roadmap, ssot, items, cons, doms, st, s, db)
            if changed or impact["records_hash"] != st.get("impact_hash"):
                db.put_graph(G_IMPACT, self.impact_ttl(impact))
            news = self._news(impact, st)
            if news["lines"]:
                self._changelog(db, news)
            st.update({"roadmap": fp_road, "ssot": fp_ssot, "registry": fp_reg, "impact_hash": impact["records_hash"],
                       "item_hashes": {i["id"]: i["hash"] for i in items.values()},
                       "slips": impact["slips"], "unreleased": impact["unreleased_keys"],
                       "last_run": now_iso()})
            self._write(self.state_file, st)
            self.impact = impact
            self.last = {"at": now_iso(), "ok": True, "error": None, "changed": changed,
                         "duration_ms": int((time.time() - t0) * 1000),
                         "counts": {"components": len(entries), "deliverables": len(roadmap["deliverables"]),
                                    "ssot_items": len(items), "ssot_consumers": len(ssot.get("consumers") or []),
                                    "impact_records": len(impact["records"]), "slipped_deliverables": len(impact["slips"]),
                                    "new_in_change_log": len(news["lines"])}}
            return self.last

    # ------------------------------------------------------------------ reading the roadmap
    def _read_roadmap(self, db: GraphDB) -> dict:
        rows = db.select(f"""SELECT ?d ?id ?title ?pkg ?pkgId ?pkgName ?trk ?trkName ?gate ?gateDate ?bw ?fw ?status ?fd ?bd WHERE {{
          GRAPH <{G_ROADMAP}> {{ ?d a rm:deliverable ; dcterms:identifier ?id ; skos:prefLabel ?title ;
             rm:baselineWeek ?bw ; rm:forecastWeek ?fw .
             OPTIONAL {{ ?d rm:status/skos:notation ?status }}
             OPTIONAL {{ ?d rm:forecastDate ?fd }} OPTIONAL {{ ?d rm:baselineDate ?bd }}
             OPTIONAL {{ ?d rm:inPackage ?pkg . ?pkg dcterms:identifier ?pkgId ; skos:prefLabel ?pkgName }}
             OPTIONAL {{ ?d rm:inTrack ?trk . ?trk skos:prefLabel ?trkName }}
             OPTIONAL {{ ?d rm:atGate ?g . ?g dcterms:identifier ?gate ; rm:date ?gateDate }} }} }}""")
        dels = {}
        for r in rows:
            v = {k: r[k]["value"] for k in r}
            dels[v["id"]] = {"iri": v["d"], "id": v["id"], "title": v.get("title", ""), "package": v.get("pkg"),
                             "package_id": v.get("pkgId"), "package_name": v.get("pkgName"), "track": v.get("trk"),
                             "track_name": v.get("trkName"), "gate": v.get("gate"), "gate_date": v.get("gateDate"),
                             "baseline_week": int(float(v["bw"])), "forecast_week": int(float(v["fw"])),
                             "status": v.get("status") or "", "forecast_date": v.get("fd"),
                             "baseline_date": v.get("bd")}
        gates = {r["id"]["value"]: {"iri": r["g"]["value"], "date": r["date"]["value"]}
                 for r in db.select(f"SELECT ?g ?id ?date WHERE {{ GRAPH <{G_ROADMAP}> {{ ?g a rm:gate ; dcterms:identifier ?id ; rm:date ?date }} }}")}
        start = db.select(f"SELECT ?s WHERE {{ GRAPH <{G_ROADMAP}> {{ ?p a rm:programme ; rm:startDate ?s }} }} LIMIT 1")
        return {"deliverables": dels, "gates": gates, "start": start[0]["s"]["value"] if start else None}

    # ------------------------------------------------------------------ SSOT items
    @staticmethod
    def _ssot_items(ssot: dict) -> dict:
        items = {}
        for kind, key in (("rule", "rules"), ("constraint", "econs"), ("calculation", "ecalcs")):
            for x in ssot.get(key) or []:
                if not isinstance(x, dict) or not x.get("id"):
                    continue
                core = {k: x.get(k) for k in ("name", "type", "logic", "trig", "prec", "life", "st", "holon", "dom",
                                             "rel", "srcRules", "form", "onv", "applies")}
                items[x["id"]] = {"id": x["id"], "kind": kind, "name": x.get("name") or x["id"],
                                  "binding": binding_time(x.get("life", "")), "life": x.get("life") or "",
                                  "status": x.get("st") or "", "holon": x.get("holon") or "", "dom": x.get("dom") or "",
                                  "related": [i for i in ids_in(f"{x.get('rel', '')} {x.get('srcRules', '')}") if i != x["id"]],
                                  "hash": hashlib.sha1(json.dumps(core, sort_keys=True).encode()).hexdigest()[:16]}
        return items

    @staticmethod
    def released(status: str) -> bool:
        s = (status or "").lower()
        return s.startswith("register") or "released" in s

    @staticmethod
    def item_iri(iid: str) -> str:
        return f"{G_SSOT}/{urllib.parse.quote(iid, safe='')}"

    # ------------------------------------------------------------------ graphs
    def registry_ttl(self, entries: list[dict], cons: dict, roadmap: dict) -> str:
        known = {e["id"] for e in entries}
        out = [PREFIXES,
               f"<{G_REGISTRY}> a prov:Entity ; dcterms:title \"Agent registry (Semantic Services Workbench)\" ; "
               f"dcterms:description \"Semantic services components of the Semantic Services Workbench Agent Registry, written by its server on every change.\" ; "
               f"prov:generatedAtTime \"{now_iso()}\"^^xsd:dateTime .",
               "reg:groups a skos:ConceptScheme ; skos:prefLabel \"Registry groups\" ."]
        for k, v in GROUP_LABELS.items():
            out.append(f"reg:group-{k} a skos:Concept ; skos:inScheme reg:groups ; skos:notation {lit(k)} ; "
                       f"skos:prefLabel {lit('Semantic Services · ' + v)} .")
        by_registry: dict[str, list[tuple[str, str]]] = {}
        for cid, c in cons.items():
            if c.get("status") == "approved":
                for rid in c.get("components", []):
                    by_registry.setdefault(rid, []).append((cid, c.get("match", "close")))
        reqs: dict[str, dict] = {}
        for e in entries:
            p = [f"a rm:{TYPE_CLASS.get(e.get('type'), 'component')}", f"dcterms:identifier {lit(e['id'])}",
                 f"skos:prefLabel {lit(e.get('name') or e['id'])}", f"rm:registryCode {lit(e.get('code', ''))}",
                 f"rm:inGroup reg:group-{e.get('group', 'ss-common')}", f"rm:registryPhase {lit(e.get('phase', ''))}",
                 f"rm:registryStatus {lit(e.get('status', ''))}", f"rm:owner {lit(e.get('owner', ''))}",
                 f"skos:definition {lit(e.get('description', ''))}", f"dcterms:source {lit(e.get('source', ''))}",
                 f"rm:specRevision {int(e.get('spec_revision', 1))}"]
            if e.get("updated_at"):
                p.append(f"dcterms:modified \"{e['updated_at'].replace('+00:00', 'Z')}\"^^xsd:dateTime")
            g = gate_of_phase(e.get("phase", ""))
            if g and g in roadmap["gates"]:
                p.append(f"rm:plannedAtGate <{roadmap['gates'][g]['iri']}>")
            for d in e.get("deliverables") or []:
                if d in roadmap["deliverables"]:
                    p.append(f"rm:builtBy <{roadmap['deliverables'][d]['iri']}>")
            for d in e.get("depends_on") or []:
                if d in known:
                    p.append(f"rm:componentDependsOn reg:component-{slug(d)}")
            for cid, match in by_registry.get(e["id"], []):
                p.append(f"skos:{'exactMatch' if match == 'exact' else 'closeMatch'} <{self.item_iri(cid)}>")
            for r in e.get("requirements") or []:
                p.append(f"rm:justifiedBy <{REQ_BASE}{urllib.parse.quote(r['id'], safe='')}>")
                reqs[r["id"]] = r
            out.append(f"reg:component-{slug(e['id'])}\n  " + " ;\n  ".join(p) + " .")
        for rid, r in sorted(reqs.items()):
            out.append(f"<{REQ_BASE}{urllib.parse.quote(rid, safe='')}> a rm:requirement ; dcterms:identifier {lit(rid)} ; "
                       f"skos:prefLabel {lit(r.get('title', rid))} ; rm:anchoredIn {lit(r.get('anchor', ''))} ; "
                       f"dcterms:source {lit(str(r.get('doc_title', '')) + ' v' + str(r.get('doc_version', '')))} .")
        return "\n".join(out) + "\n"

    def couplings_ttl(self, ssot: dict, items: dict) -> str:
        out = [PREFIXES,
               f"<{G_COUPLINGS}> a prov:Entity ; dcterms:title \"SSOT couplings\" ; "
               f"dcterms:description \"Typed SSOT items from the Rules Map with their binding time, and what each Rules Map consumer applies, enforces, reads, computes or publishes. Derived by the Semantic Services Workbench; edit the Rules Map, not this graph.\" ; "
               f"prov:wasDerivedFrom <{G_SSOT}> ; prov:generatedAtTime \"{now_iso()}\"^^xsd:dateTime ."]
        cls = {"rule": "ssot-rule", "constraint": "ssot-constraint", "calculation": "ssot-calculation-item"}
        for i in items.values():
            p = [f"a rm:{cls[i['kind']]}", f"dcterms:identifier {lit(i['id'])}", f"skos:prefLabel {lit(i['name'])}",
                 f"rm:bindingTime rm:binding-{i['binding']}", f"rm:lifecycleStage {lit(i['life'])}",
                 f"rm:ssotStatus {lit(i['status'])}", f"rm:released {'true' if self.released(i['status']) else 'false'}",
                 f"rm:holon {lit(i['holon'])}", f"rm:ssotDomain {lit(i['dom'])}", f"rm:contentHash {lit(i['hash'])}"]
            p += [f"rm:relatedItem <{self.item_iri(r)}>" for r in i["related"] if r in items]
            out.append(f"<{self.item_iri(i['id'])}>\n  " + " ;\n  ".join(p) + " .")
        for c in ssot.get("consumers") or []:
            if not isinstance(c, dict) or not c.get("id"):
                continue
            out.append(f"<{self.item_iri(c['id'])}> a rm:ssot-consumer ; dcterms:identifier {lit(c['id'])} ; "
                       f"skos:prefLabel {lit(c.get('name', ''))} ; rm:consumerKind {lit(c.get('kind', ''))} ; "
                       f"rm:consumerGroup {lit(c.get('grp', ''))} .")
        for r in ssot.get("rows") or []:
            if isinstance(r, list) and len(r) >= 6 and r[3] in items and r[5] in MODES:
                out.append(f"<{self.item_iri(r[0])}> rm:{MODES[r[5]]} <{self.item_iri(r[3])}> .")
        return "\n".join(out) + "\n"

    # ------------------------------------------------------------------ impact
    def compute_impact(self, entries, roadmap, ssot, items, cons, doms, st, s, db) -> dict:
        dels = roadmap["deliverables"]
        by_entry = {e["id"]: e for e in entries}
        # registry component → SSOT items it is coupled to (through approved Rules Map consumers), with mode
        consumer_items: dict[str, list[tuple[str, str]]] = {}
        for r in ssot.get("rows") or []:
            if isinstance(r, list) and len(r) >= 6 and r[3] in items:
                consumer_items.setdefault(r[0], []).append((r[3], r[5]))
        comp_items: dict[str, dict[str, set]] = {}
        for cid, c in cons.items():
            if c.get("status") != "approved":
                continue
            for rid in c.get("components", []):
                for iid, mode in consumer_items.get(cid, []):
                    comp_items.setdefault(rid, {}).setdefault(iid, set()).add(mode)
        built_by = {e["id"]: [d for d in (e.get("deliverables") or []) if d in dels] for e in entries}
        builds: dict[str, list[str]] = {}
        for rid, ds in built_by.items():
            for d in ds:
                builds.setdefault(d, []).append(rid)
        # holon → enterprise services (approved links only)
        services_by_holon: dict[str, list[dict]] = {}
        approved_domains = {h: v["domains"] for h, v in doms.items() if v.get("status") == "approved" and v.get("domains")}
        if approved_domains:
            wanted = sorted({d for ds in approved_domains.values() for d in ds})
            vals = " ".join(lit(d) for d in wanted)
            rows = db.select(f"""SELECT ?svc ?label ?dom WHERE {{ GRAPH ?g {{ ?svc a core:service ; skos:prefLabel ?label }}
              BIND(REPLACE(STR(?g), "^{SKL}resource/([^/]+)/.*$", "$1") AS ?dom) VALUES ?dom {{ {vals} }} }}""")
            svc_by_dom: dict[str, list[dict]] = {}
            for r in rows:
                svc_by_dom.setdefault(r["dom"]["value"], []).append({"iri": r["svc"]["value"], "label": r["label"]["value"]})
            for h, ds in approved_domains.items():
                services_by_holon[h] = [x for d in ds for x in svc_by_dom.get(d, [])]

        def services_for(holon_text: str) -> list[dict]:
            """Approved holon keys are matched as words inside the item's holon text (it often names several)."""
            out, seen = [], set()
            for h, svcs in services_by_holon.items():
                if h.lower() in (holon_text or "").lower():
                    for x in svcs:
                        if x["iri"] not in seen:
                            seen.add(x["iri"]); out.append(x)
            return out

        records: list[dict] = []

        def rec(kind, cause, affects, label, **extra):
            key = f"{kind}|{cause}|{affects}"
            records.append({"key": key, "id": hashlib.sha1(key.encode()).hexdigest()[:16], "kind": kind,
                            "cause": cause, "affects": affects, "label": label, **extra})

        slips = {}
        for d in dels.values():
            weeks = d["forecast_week"] - d["baseline_week"]
            if weeks <= 0 or d["status"] == "done":
                continue
            slips[d["id"]] = weeks
            cause = d["iri"]
            if d["package"]:
                rec("slip", cause, d["package"], f"{d['id']} slipped {weeks} wk in package {d['package_id']}",
                    weeks=weeks, deliverable=d["id"], target_kind="package", target=d["package_id"])
            if d["track"]:
                rec("slip", cause, d["track"], f"{d['id']} slipped {weeks} wk in track {d['track_name']}",
                    weeks=weeks, deliverable=d["id"], target_kind="track", target=d["track_name"])
            for rid in builds.get(d["id"], []):
                e = by_entry[rid]
                rec("slip", cause, G_REGISTRY + "component-" + slug(rid),
                    f"{rid} is built by {d['id']}, which slipped {weeks} wk", weeks=weeks, deliverable=d["id"],
                    target_kind="component", target=rid)
                for iid, modes in sorted(comp_items.get(rid, {}).items()):
                    it = items[iid]
                    if it["binding"] in ("run-time", "both"):
                        rec("slip", cause, self.item_iri(iid),
                            f"{iid} ({it['kind']}, run-time) can be enforced only once {rid} is live; {d['id']} slipped {weeks} wk",
                            weeks=weeks, deliverable=d["id"], target_kind="ssot", target=iid, via=rid,
                            modes=sorted(modes))
                        for svc in services_for(it["holon"]):
                            rec("slip", cause, svc["iri"],
                                f"{svc['label']} relies on {iid} ({it['holon']}); {d['id']} slipped {weeks} wk",
                                weeks=weeks, deliverable=d["id"], target_kind="service", target=svc["label"],
                                via=rid, item=iid)

        # SSOT items changed since the last run → the components coupled to them, and the deliverables that build those
        prev_hashes = st.get("item_hashes") or {}
        changed_items = [i for i, it in items.items() if i in prev_hashes and prev_hashes[i] != it["hash"]]
        comps_by_item: dict[str, list[str]] = {}
        for rid, its in comp_items.items():
            for iid in its:
                comps_by_item.setdefault(iid, []).append(rid)
        pending_changes = dict(st.get("ssot_changes") or {})
        for iid in changed_items:
            pending_changes[iid] = now_iso()
        for iid, at in pending_changes.items():
            if iid not in items:
                continue
            it = items[iid]
            for rid in comps_by_item.get(iid, []):
                rec("ssot-change", self.item_iri(iid), G_REGISTRY + "component-" + slug(rid),
                    f"{iid} ({it['kind']}, {it['binding']}) changed on {at[:10]}; re-test {rid}",
                    target_kind="component", target=rid, item=iid, changed_at=at)
                for d in built_by.get(rid, []):
                    if dels[d]["status"] != "done" or it["binding"] in ("design-time", "both"):
                        rec("ssot-change", self.item_iri(iid), dels[d]["iri"],
                            f"{iid} changed on {at[:10]}; {d} builds {rid}", target_kind="deliverable", target=d,
                            item=iid, via=rid, changed_at=at)
        st["ssot_changes"] = {k: v for k, v in pending_changes.items()
                              if v >= datetime.fromtimestamp(time.time() - 30 * 86400, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}

        # design-time SSOT inputs not yet released for a build that has started or starts soon
        unreleased = []
        start = roadmap.get("start")
        cur_week = None
        if start:
            try:
                d0 = datetime.fromisoformat(start)
                cur_week = (datetime.now() - d0).days // 7 + 1
            except ValueError:
                cur_week = None
        horizon = s.get("readiness_weeks", 4)
        for rid, its in comp_items.items():
            for d in built_by.get(rid, []):
                dd = dels[d]
                if dd["status"] == "done" or cur_week is None or dd["forecast_week"] - 2 > cur_week + horizon:
                    continue
                for iid in its:
                    it = items[iid]
                    if it["binding"] in ("design-time", "both") and not self.released(it["status"]):
                        unreleased.append(f"{iid}|{rid}|{d}")
                        rec("design-input", self.item_iri(iid), dd["iri"],
                            f"{iid} ({it['kind']}, design-time) is '{it['status']}', not released, and {rid} is built by {d}",
                            target_kind="deliverable", target=d, item=iid, via=rid)

        records.sort(key=lambda r: r["key"])
        by_component: dict[str, list] = {}
        by_deliverable: dict[str, list] = {}
        for r in records:
            if r["target_kind"] == "component":
                by_component.setdefault(r["target"], []).append(r)
            if r.get("via"):
                by_component.setdefault(r["via"], []).append(r)
            if r.get("deliverable"):
                by_deliverable.setdefault(r["deliverable"], []).append(r)
            if r["target_kind"] == "deliverable":
                by_deliverable.setdefault(r["target"], []).append(r)
        couplings = {rid: [{"id": iid, "kind": items[iid]["kind"], "name": items[iid]["name"],
                            "binding": items[iid]["binding"], "status": items[iid]["status"],
                            "released": self.released(items[iid]["status"]), "modes": sorted(m)}
                           for iid, m in sorted(its.items())] for rid, its in comp_items.items()}
        return {"records": records, "by_component": by_component, "by_deliverable": by_deliverable,
                "couplings": couplings, "slips": slips, "unreleased_keys": sorted(set(unreleased)),
                "changed_items": changed_items,
                "records_hash": hashlib.sha1(json.dumps([r["key"] for r in records]).encode()).hexdigest()}

    def impact_ttl(self, impact: dict) -> str:
        out = [PREFIXES,
               f"<{G_IMPACT}> a prov:Entity ; dcterms:title \"Cross-portfolio impact\" ; "
               f"dcterms:description \"What roadmap slips, SSOT changes and unreleased design-time inputs touch across the registry, the SSOT, the roadmap and enterprise services. Flags only; recomputed by the Semantic Services Workbench on every sync.\" ; "
               f"prov:wasDerivedFrom <{G_ROADMAP}>, <{G_REGISTRY}>, <{G_COUPLINGS}> ; prov:generatedAtTime \"{now_iso()}\"^^xsd:dateTime ."]
        for r in impact["records"]:
            p = [f"a rm:impact", f"rm:impactKind rm:impact-{r['kind']}", f"rm:causedBy <{r['cause']}>",
                 f"rm:affects <{r['affects']}>", f"rm:affectsKind {lit(r['target_kind'])}", f"skos:note {lit(r['label'])}"]
            if "weeks" in r:
                p.append(f"rm:slipWeeks {int(r['weeks'])}")
            if r.get("via"):
                p.append(f"rm:viaComponent reg:component-{slug(r['via'])}")
            out.append(f"imp:{r['id']}\n  " + " ;\n  ".join(p) + " .")
        return "\n".join(out) + "\n"

    # ------------------------------------------------------------------ change log
    @staticmethod
    def _news(impact: dict, st: dict) -> dict:
        lines = []
        prev = st.get("slips") or {}
        for d, w in sorted(impact["slips"].items()):
            if prev.get(d) != w:
                lines.append(f"{d} slipped {w} wk" + (f" (was {prev[d]} wk)" if d in prev else ""))
        for d in sorted(set(prev) - set(impact["slips"])):
            lines.append(f"{d} is back on baseline or done")
        for i in impact["changed_items"]:
            lines.append(f"SSOT item {i} changed")
        new_unrel = sorted(set(impact["unreleased_keys"]) - set(st.get("unreleased") or []))
        for k in new_unrel:
            iid, rid, d = k.split("|")
            lines.append(f"Design-time input {iid} not released for {rid} ({d})")
        return {"lines": lines}

    def _changelog(self, db: GraphDB, news: dict) -> None:
        ts = now_iso()
        rec = f"{SKL}resource/change-log/ChangeRecord/{ts.replace(':', '')}-portfolio-sync"
        desc = "Portfolio sync: " + "; ".join(news["lines"][:60]) + (" …" if len(news["lines"]) > 60 else "") + \
               ". Impact is flagged in <" + G_IMPACT + ">; no other system's dates were changed."
        db.update(f"""INSERT DATA {{ GRAPH <{G_CHANGELOG}> {{
          <{rec}> a prov:Activity, dcterms:ProvenanceStatement ; rdfs:label {lit('Portfolio sync, ' + ts)}@en ;
            dcterms:description {lit(desc)}@en ; dcterms:creator "Semantic Services Workbench" ;
            prov:startedAtTime "{ts}"^^xsd:dateTime ; prov:endedAtTime "{ts}"^^xsd:dateTime ;
            prov:used <{G_ROADMAP}>, <{G_REGISTRY}>, <{G_SSOT}> ; prov:generated <{G_IMPACT}> . }} }}""")
        if self.log:
            self.log.add("sync.news", "graphdb", desc[:500])

    # ------------------------------------------------------------------ views for the pages
    def component_view(self, eid: str) -> dict:
        imp = self.impact
        return {"impact": imp.get("by_component", {}).get(eid, []),
                "couplings": imp.get("couplings", {}).get(eid, []),
                "consumers": [cid for cid, c in self.consumers()["consumers"].items()
                              if eid in c.get("components", []) and c.get("status") == "approved"]}

    def summary(self) -> dict:
        imp = self.impact
        return {"by_component": {k: len(v) for k, v in imp.get("by_component", {}).items()},
                "slips": imp.get("slips", {}), "changed_items": imp.get("changed_items", []),
                "unreleased": imp.get("unreleased_keys", []), "records": len(imp.get("records", []))}


ONTOLOGY_UPDATE = f"""
DELETE {{ GRAPH <{RM}> {{ <{RM}> owl:versionInfo ?v }} }} WHERE {{ GRAPH <{RM}> {{ <{RM}> owl:versionInfo ?v }} }} ;
INSERT DATA {{ GRAPH <{RM}> {{
<{RM}> owl:versionInfo "0.3.0" ; skos:changeNote "0.3.0 (2026-12-10): adds typed SSOT items with binding time, the couplings between Rules Map consumers and SSOT items, and impact records that carry roadmap slips and SSOT changes across the portfolios." .
rm:ssot-item a owl:Class ; rdfs:label "SSOT item" ; skos:definition "A rule, constraint or calculation held in the SSOT Rules Map." ; rdfs:isDefinedBy <{RM}> .
rm:ssot-rule a owl:Class ; rdfs:subClassOf rm:ssot-item, core:rule ; rdfs:label "SSOT rule" ; skos:scopeNote "Includes business logic, obligations, thresholds, permissions and prohibitions." ; rdfs:isDefinedBy <{RM}> .
rm:ssot-constraint a owl:Class ; rdfs:subClassOf rm:ssot-item, core:rule ; rdfs:label "SSOT constraint" ; rdfs:isDefinedBy <{RM}> .
rm:ssot-calculation-item a owl:Class ; rdfs:subClassOf rm:ssot-item, core:measure ; rdfs:label "SSOT calculation" ; rdfs:isDefinedBy <{RM}> .
rm:ssot-consumer a owl:Class ; rdfs:label "Rules Map consumer" ; skos:definition "A microservice or agent as the Rules Map names it; matched to registry components through the reviewed crosswalk (skos:exactMatch, skos:closeMatch)." ; rdfs:isDefinedBy <{RM}> .
rm:binding-time a skos:ConceptScheme ; skos:prefLabel "Binding time" .
rm:binding-design-time a skos:Concept ; skos:inScheme rm:binding-time ; skos:prefLabel "Design-time" ; skos:definition "Guides how a component is built; must be released before the build that uses it." .
rm:binding-run-time a skos:Concept ; skos:inScheme rm:binding-time ; skos:prefLabel "Run-time" ; skos:definition "Evaluated while the component runs; enforceable only once the component is live." .
rm:binding-both a skos:Concept ; skos:inScheme rm:binding-time ; skos:prefLabel "Design-time and run-time" .
rm:binding-unspecified a skos:Concept ; skos:inScheme rm:binding-time ; skos:prefLabel "Not specified" .
rm:bindingTime a owl:ObjectProperty ; rdfs:domain rm:ssot-item ; rdfs:range skos:Concept ; rdfs:isDefinedBy <{RM}> .
rm:applies a owl:ObjectProperty ; rdfs:domain rm:ssot-consumer ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:enforces a owl:ObjectProperty ; rdfs:domain rm:ssot-consumer ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:reads a owl:ObjectProperty ; rdfs:domain rm:ssot-consumer ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:computes a owl:ObjectProperty ; rdfs:domain rm:ssot-consumer ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:publishes a owl:ObjectProperty ; rdfs:domain rm:ssot-consumer ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:relatedItem a owl:ObjectProperty ; rdfs:domain rm:ssot-item ; rdfs:range rm:ssot-item ; rdfs:isDefinedBy <{RM}> .
rm:impact a owl:Class ; rdfs:label "Impact" ; skos:definition "A flag that a roadmap slip, an SSOT change or an unreleased design-time input touches something in another portfolio. Flags only; nothing is changed." ; rdfs:isDefinedBy <{RM}> .
rm:impact-kind a skos:ConceptScheme ; skos:prefLabel "Impact kind" .
rm:impact-slip a skos:Concept ; skos:inScheme rm:impact-kind ; skos:prefLabel "Roadmap slip" .
rm:impact-ssot-change a skos:Concept ; skos:inScheme rm:impact-kind ; skos:prefLabel "SSOT change" .
rm:impact-design-input a skos:Concept ; skos:inScheme rm:impact-kind ; skos:prefLabel "Design-time input not released" .
rm:causedBy a owl:ObjectProperty ; rdfs:domain rm:impact ; rdfs:isDefinedBy <{RM}> .
rm:affects a owl:ObjectProperty ; rdfs:domain rm:impact ; rdfs:isDefinedBy <{RM}> .
rm:viaComponent a owl:ObjectProperty ; rdfs:domain rm:impact ; rdfs:range rm:component ; rdfs:isDefinedBy <{RM}> .
rm:impactKind a owl:ObjectProperty ; rdfs:domain rm:impact ; rdfs:isDefinedBy <{RM}> .
rm:slipWeeks a owl:DatatypeProperty ; rdfs:range xsd:integer ; rdfs:isDefinedBy <{RM}> .
rm:affectsKind a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:lifecycleStage a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:ssotStatus a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:released a owl:DatatypeProperty ; rdfs:range xsd:boolean ; rdfs:isDefinedBy <{RM}> .
rm:holon a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:ssotDomain a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:contentHash a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:consumerKind a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:consumerGroup a owl:DatatypeProperty ; rdfs:isDefinedBy <{RM}> .
rm:requirement a owl:Class ; rdfs:subClassOf core:requirement ; rdfs:label "Requirement" ; skos:definition "An approved requirement, loaded through the Semantic Services Workbench's Design Intake, that justifies a change to a registry entry." ; rdfs:isDefinedBy <{RM}> .
rm:justifiedBy a owl:ObjectProperty ; rdfs:domain rm:component ; rdfs:range rm:requirement ; rdfs:isDefinedBy <{RM}> .
rm:anchoredIn a owl:DatatypeProperty ; rdfs:domain rm:requirement ; skos:definition "The Semantic Architecture section(s) the requirement rests on." ; rdfs:isDefinedBy <{RM}> .
}} }}"""
