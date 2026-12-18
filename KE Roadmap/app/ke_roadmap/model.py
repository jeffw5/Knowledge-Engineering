"""Program documents and their RDF form.

A program document is the working shape of one program (one named graph). Field names for deliverables, register
items, the plan config and forecast changes are the same as the MVP1 tracker's, so the Project Tracker can read and
write them unchanged.

    {id, label, altLabel, folder, graph, start, startConfirmed, requestedStart, queueStatus, queuePriority,
     pauses: [{from, to}], tracks: [{id, label, definition}], packages: [{id, label, role, definition}],
     gates: [{id, label, week, day, acceptance}], deliverables: [...], register: [...], components: [...],
     log: [...], rebaselined, rebaselinedBy, source}

to_turtle() writes the delivery-roadmap vocabulary (rm:, 0.1.0 plus 0.2.0/0.3.0 additions) under the program's own
namespace; from_ntriples() rebuilds the document from what GraphDB returns, so GraphDB is the record.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timezone

SKL = "https://www.insperity.com/"
RM = SKL + "ontology/delivery-roadmap/"
CORE = SKL + "ontology/core/"
RES = SKL + "resource/delivery-roadmap/"
G_XP = RES + "cross-program/"
G_REG = RES + "agent-registry/"
G_SHAPES = SKL + "shapes/delivery-roadmap/"
BA = "https://enablingvalue.com/ont/ba#"

RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
OWL = "http://www.w3.org/2002/07/owl#"
XSD = "http://www.w3.org/2001/XMLSchema#"
SKOS = "http://www.w3.org/2004/02/skos/core#"
DCT = "http://purl.org/dc/terms/"
PROV = "http://www.w3.org/ns/prov#"
NS = {"rm": RM, "core": CORE, "rdf": RDF, "rdfs": RDFS, "owl": OWL, "xsd": XSD, "skos": SKOS, "dcterms": DCT,
      "prov": PROV, "reg": G_REG, "xp": G_XP, "ba": BA}

STATUS = [("not-started", "Not started"), ("in-progress", "In progress"), ("at-risk", "At risk"),
          ("blocked", "Blocked"), ("done", "Done")]
DISC = {"DT": "Discover", "RE-P": "Define · policy", "RE-S": "Define · service and trust", "ODD": "Design",
        "KE": "Develop · knowledge", "DE": "Develop · data", "SE": "Develop · systems", "OPR": "Deliver · operations",
        "GOV": "Run · governance", "SLM": "Run · service lifecycle"}
KCLS = {"D": "dependency", "R": "risk", "A": "assumption", "X": "other-cause"}
CLSK = {v: k for k, v in KCLS.items()}
QUEUE_STATUS = ["intake", "queued", "scheduled", "active", "closed"]
LINK_KINDS = ["satisfies", "partly-satisfies", "same-work", "same-gate", "external", "starts-after"]


def slug(s) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "x"


def graph_iri(pid: str) -> str:
    return RES + slug(pid) + "/"


def now_ms() -> int:
    return int(datetime.now(timezone.utc).timestamp() * 1000)


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# ------------------------------------------------------------------ Turtle writing
def lit(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f'"{v}"^^xsd:decimal'
    s = str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return f'"{s}"'


def dlit(s: str) -> str:
    return f'"{s}"^^xsd:date'


def dtlit(ms) -> str:
    return '"' + datetime.fromtimestamp(ms / 1000, timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z") + '"^^xsd:dateTime'


class Turtle:
    def __init__(self, header: str, prefixes: dict):
        self.header, self.prefixes, self.subjects = header, prefixes, []

    def add(self, s: str, pos: list) -> None:
        keep = []
        for p, o in pos:
            if o is None or o == "" or o == []:
                continue
            os_ = o if isinstance(o, list) else [o]
            keep.append((p, [x if isinstance(x, str) else lit(x) for x in os_]))
        if keep:
            self.subjects.append((s, keep))

    def text(self) -> str:
        out = [self.header] + [f"@prefix {p}: <{u}> ." for p, u in self.prefixes.items()] + [""]
        for s, pos in self.subjects:
            out.append(s + "\n  " + " ;\n  ".join(f"{p} {', '.join(os)}" for p, os in pos) + " .\n")
        return "\n".join(out)


def normalize(doc: dict) -> dict:
    for x in doc.get("deliverables", []):
        for k in ("requires", "deps", "reasons", "components"):
            x[k] = sorted(set(x.get(k) or []))
    return doc


def to_turtle(doc: dict) -> str:
    """One program document as Turtle in its own graph's namespace."""
    normalize(doc)
    g = doc["graph"]
    P = "p"
    pre = {P: g, "rm": RM, "core": CORE, "skos": SKOS, "dcterms": DCT, "prov": PROV, "xsd": XSD, "reg": G_REG}
    t = Turtle(f"# {doc['label']} · program graph {g}\n# Written by the KE Roadmap app {now_iso()}. Weeks are the source of truth; rm:*Date values are derived.\n", pre)
    t.add(f"<{g}>", [("a", "prov:Entity"), ("dcterms:title", lit(doc["label"] + " · program graph")),
                     ("dcterms:source", lit(doc.get("source", {}).get("text", "")) if doc.get("source") else None),
                     ("prov:generatedAtTime", f'"{now_iso()}"^^xsd:dateTime')])
    t.add(f"{P}:programme", [
        ("a", "rm:programme"), ("dcterms:identifier", lit(doc["id"])), ("rm:managedBy", lit("ke-roadmap-app")), ("skos:prefLabel", lit(doc["label"])),
        ("skos:altLabel", lit(doc["altLabel"]) if doc.get("altLabel") else None),
        ("skos:definition", lit(doc["definition"]) if doc.get("definition") else None),
        ("rm:folder", lit(doc["folder"]) if doc.get("folder") else None),
        ("rm:startDate", dlit(doc["start"]) if doc.get("start") else None),
        ("rm:startConfirmed", lit(bool(doc.get("startConfirmed")))),
        ("rm:requestedStart", dlit(doc["requestedStart"]) if doc.get("requestedStart") else None),
        ("rm:queueStatus", f"rm:queue-{doc.get('queueStatus', 'queued')}"),
        ("rm:queuePriority", int(doc.get("queuePriority", 50))),
        ("rm:planWeeks", int(doc["planWeeks"]) if doc.get("planWeeks") else None),
        ("rm:rebaselinedAt", dtlit(doc["rebaselined"]) if doc.get("rebaselined") else None),
        ("rm:rebaselinedBy", lit(doc["rebaselinedBy"]) if doc.get("rebaselinedBy") else None),
        ("dcterms:source", lit(doc["source"]["file"]) if doc.get("source", {}).get("file") else None),
        ("rm:sourceNote", lit(doc["source"]["text"]) if doc.get("source", {}).get("text") else None)])
    for i, pz in enumerate(doc.get("pauses", []), 1):
        t.add(f"{P}:pause-{i}", [("a", "rm:pause"), ("rm:inProgramme", f"{P}:programme"),
                                 ("rm:pauseFrom", dlit(pz["from"])), ("rm:pauseTo", dlit(pz["to"]))])
    t.add(f"{P}:scheme-status", [("a", "skos:ConceptScheme"), ("skos:prefLabel", lit("Deliverable status"))])
    for k, l in STATUS:
        t.add(f"{P}:status-{k}", [("a", "skos:Concept"), ("skos:inScheme", f"{P}:scheme-status"), ("skos:notation", lit(k)), ("skos:prefLabel", lit(l))])
    t.add(f"{P}:scheme-discipline", [("a", "skos:ConceptScheme"), ("skos:prefLabel", lit("PLM disciplines"))])
    for k, l in DISC.items():
        t.add(f"{P}:discipline-{slug(k)}", [("a", "skos:Concept"), ("skos:inScheme", f"{P}:scheme-discipline"), ("skos:notation", lit(k)), ("skos:prefLabel", lit(l))])
    for i, x in enumerate(doc.get("tracks", []), 1):
        t.add(f"{P}:track-{slug(x['id'])}", [("a", "rm:track"), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x["label"])),
                                             ("skos:definition", lit(x.get("definition", ""))), ("rm:order", i), ("rm:inProgramme", f"{P}:programme")])
    for i, x in enumerate(doc.get("packages", []), 1):
        t.add(f"{P}:package-{slug(x['id'])}", [("a", "rm:package"), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x["label"])),
                                               ("rm:role", lit(x.get("role", ""))), ("skos:definition", lit(x.get("definition", ""))),
                                               ("rm:order", i), ("rm:inProgramme", f"{P}:programme")])
    for i, x in enumerate(doc.get("gates", []), 1):
        t.add(f"{P}:gate-{slug(x['id'])}", [("a", "rm:gate"), ("rm:order", i), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x["label"])),
                                            ("rm:week", int(x["week"])), ("rm:dayOffset", int(x.get("day", 4))),
                                            ("rm:acceptance", lit(x.get("acceptance", ""))), ("rm:inProgramme", f"{P}:programme")])
    for i, r in enumerate(doc.get("register", []), 1):
        t.add(f"{P}:item-{slug(r['code'])}", [("rm:order", i),
            ("a", "rm:" + KCLS.get(r.get("kind"), "register-item")), ("dcterms:identifier", lit(r["code"])),
            ("skos:prefLabel", lit(r.get("title") or r["code"])), ("rm:owner", lit(r.get("owner", ""))),
            ("rm:registerStatus", lit(r.get("status", ""))), ("rm:likelihood", lit(r.get("L", ""))), ("rm:impact", lit(r.get("I", ""))),
            ("rm:effect", lit(r.get("effect", ""))), ("rm:mitigation", lit(r.get("mitigation", ""))), ("skos:note", lit(r.get("note", ""))),
            ("rm:inProgramme", f"{P}:programme"), ("dcterms:modified", dtlit(r["updatedAt"]) if r.get("updatedAt") else None),
            ("rm:updatedBy", lit(r["updatedBy"]) if r.get("updatedBy") else None)])
    for i, c in enumerate(doc.get("components", []), 1):
        cls = "rm:component-use" if c.get("source") in ("registry", "skl") else "rm:component-request"
        t.add(f"{P}:component-{slug(c['id'])}", [("rm:order", i),
            ("a", cls), ("dcterms:identifier", lit(c["id"])), ("skos:prefLabel", lit(c.get("label") or c["id"])),
            ("rm:componentSource", lit(c.get("source", "new"))), ("rm:usesComponent", f"<{c['iri']}>" if c.get("iri") else None),
            ("rm:componentGroup", lit(c.get("group", ""))), ("rm:reviewStatus", lit(c.get("status", "proposed"))),
            ("rm:mentions", int(c.get("count", 0))), ("rm:evidence", lit(c.get("evidence", ""))),
            ("rm:atGate", f"{P}:gate-{slug(c['gate'])}" if c.get("gate") else None),
            ("rm:registryPhase", lit(c.get("phase", ""))),
            ("skos:definition", lit(c.get("description", ""))), ("rm:inProgramme", f"{P}:programme")])
    for i, x in enumerate(doc.get("deliverables", []), 1):
        t.add(f"{P}:deliverable-{slug(x['id'])}", [("rm:order", i),
            ("a", "rm:deliverable"), ("dcterms:identifier", lit(x["id"])), ("skos:prefLabel", lit(x.get("title") or x["id"])),
            ("rm:inProgramme", f"{P}:programme"),
            ("rm:inPackage", f"{P}:package-{slug(x['proj'])}" if x.get("proj") else None),
            ("rm:inTrack", f"{P}:track-{slug(x['ws'])}" if x.get("ws") else None),
            ("rm:atGate", f"{P}:gate-{slug(x['gate'])}" if x.get("gate") else None),
            ("rm:discipline", f"{P}:discipline-{slug(x['disc'])}" if x.get("disc") else None),
            ("rm:owner", lit(x.get("owner", ""))), ("rm:lifecycleStage", lit(x.get("life", ""))),
            ("rm:durationWeeks", (int(x["dur"]) if float(x["dur"]).is_integer() else float(x["dur"])) if isinstance(x.get("dur"), (int, float)) else None),
            ("rm:baselineWeek", int(x["base"])), ("rm:forecastWeek", int(x["fcst"])),
            ("rm:actualWeek", int(x["actual"]) if x.get("actual") else None),
            ("rm:status", f"{P}:status-{x.get('status') or 'not-started'}"), ("rm:percentComplete", int(x.get("pct") or 0)),
            ("rm:requires", [f"{P}:deliverable-{slug(d)}" for d in x.get("requires", [])]),
            ("rm:dependsOn", [f"{P}:item-{slug(c)}" for c in x.get("deps", [])]),
            ("rm:slipReason", [f"{P}:item-{slug(c)}" for c in x.get("reasons", [])]),
            ("rm:buildsComponent", [f"{P}:component-{slug(c)}" for c in x.get("components", [])]),
            ("rm:reasonNote", lit(x.get("reasonNote", ""))), ("rm:evidence", lit(x.get("evidence", ""))),
            ("skos:note", lit(x.get("notes", ""))), ("rm:deliverableText", lit(x.get("deliv", ""))),
            ("rm:acceptance", lit(x.get("accept", ""))), ("rm:addedLater", lit(True) if x.get("added") else None),
            ("dcterms:modified", dtlit(x["updatedAt"]) if x.get("updatedAt") else None),
            ("rm:updatedBy", lit(x["updatedBy"]) if x.get("updatedBy") else None)])
    for i, l in enumerate(doc.get("log", [])):
        t.add(f"{P}:change-{int(l.get('at') or 0)}-{i}", [
            ("a", "rm:forecast-change"), ("rm:ofDeliverable", f"{P}:deliverable-{slug(l['del'])}"),
            ("rm:fromWeek", int(l["from"]) if l.get("from") is not None else None), ("rm:toWeek", int(l["to"]) if l.get("to") is not None else None),
            ("rm:baselineWeek", int(l["base"]) if l.get("base") is not None else None),
            ("rm:slipReason", [f"{P}:item-{slug(c)}" for c in l.get("reasons", [])]), ("rm:reasonNote", lit(l.get("note", ""))),
            ("prov:atTime", dtlit(l["at"]) if l.get("at") else None), ("rm:updatedBy", lit(l.get("by", "")))])
    return t.text()


def cross_to_turtle(links: list, programs: dict) -> str:
    pre = {"xp": G_XP, "rm": RM, "skos": SKOS, "dcterms": DCT, "prov": PROV, "xsd": XSD, "ba": BA}
    t = Turtle(f"# Cross-program mapping · {G_XP}\n# Written by the KE Roadmap app {now_iso()}. The only graph that points from one program to another.\n", pre)
    t.add(f"<{G_XP}>", [("a", "prov:Entity"), ("dcterms:title", lit("Cross-program mapping for the KE Roadmap")),
                        ("dcterms:hasPart", [f"<{d['graph']}>" for d in programs.values()]),
                        ("prov:generatedAtTime", f'"{now_iso()}"^^xsd:dateTime')])
    for l in links:
        t.add(f"xp:link-{slug(l['id'])}", [
            ("a", "rm:cross-program-link"), ("dcterms:identifier", lit(l["id"])), ("rm:linkKind", f"rm:link-{l['kind']}"),
            ("rm:fromItem", f"<{ref_iri(l['from'], programs)}>"), ("rm:toItem", f"<{ref_iri(l['to'], programs)}>" if l.get("to") else None),
            ("rm:neededByWeek", int(l["neededByWeek"]) if l.get("neededByWeek") else None),
            ("rm:mappingStatus", f"rm:mapping-{l.get('status', 'proposed')}"), ("skos:note", lit(l.get("note", "")))])
        if l["kind"] in ("same-work", "same-gate") and l.get("to") and l.get("status") != "rejected":
            rel = "skos:exactMatch" if l["kind"] == "same-gate" else "skos:closeMatch"
            t.add(f"<{ref_iri(l['from'], programs)}>", [(rel, f"<{ref_iri(l['to'], programs)}>")])
    for rmc, bac in [("programme", "Portfolio"), ("track", "Program"), ("package", "Initiative"), ("deliverable", "WorkPackage"), ("gate", "Gate"), ("risk", "Risk")]:
        t.add(f"rm:{rmc}", [("skos:closeMatch", f"ba:{bac}")])
    return t.text()


def ref_iri(ref: str, programs: dict) -> str:
    """'mvp1:item:D3' / 'skl-services-baseline:deliverable:W2-05' / 'mvp1:gate:B-G0' / 'mvp1:programme' → IRI."""
    parts = ref.split(":", 2)
    pid = parts[0]
    g = programs[pid]["graph"] if pid in programs else graph_iri(pid)
    if len(parts) == 2:
        return g + parts[1]
    return g + parts[1] + "-" + slug(parts[2])


# ------------------------------------------------------------------ N-Triples reading
_NT = re.compile(r'^(<[^>]*>|_:\S+)\s+<([^>]*)>\s+(<[^>]*>|_:\S+|"(?:[^"\\]|\\.)*"(?:\^\^<[^>]*>|@[\w-]+)?)\s*\.\s*$')


def _unesc(s: str) -> str:
    return re.sub(r'\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)', lambda m: (chr(int(m.group(1)[1:], 16)) if m.group(1)[0] in "uU"
                  else {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(1))), s)


def parse_ntriples(text: str) -> dict:
    """{subject: {predicate: [objects]}}; IRIs as plain strings, literals as Python values."""
    subj: dict = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _NT.match(line)
        if not m:
            continue
        s, p, o = m.group(1).strip("<>"), m.group(2), m.group(3)
        if o.startswith("<"):
            v = o[1:-1]
        elif o.startswith('"'):
            mm = re.match(r'^"((?:[^"\\]|\\.)*)"(?:\^\^<([^>]*)>|@[\w-]+)?$', o)
            raw, dt = _unesc(mm.group(1)), mm.group(2)
            if dt in (XSD + "integer", XSD + "int", XSD + "long"):
                v = int(raw)
            elif dt in (XSD + "decimal", XSD + "double", XSD + "float"):
                v = float(raw)
            elif dt == XSD + "boolean":
                v = raw == "true"
            else:
                v = raw
        else:
            v = o
        subj.setdefault(s, {}).setdefault(p, []).append(v)
    return subj


def _one(po: dict, p: str, default=None):
    v = po.get(p)
    return v[0] if v else default


def _ms(v):
    if not v:
        return None
    try:
        return int(datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp() * 1000)
    except ValueError:
        return None


def from_ntriples(text: str, graph: str) -> dict | None:
    s = parse_ntriples(text)
    typ = lambda po: [t.replace(RM, "rm:") for t in po.get(RDF + "type", [])]
    tail = lambda iri, kind: iri[len(graph) + len(kind) + 1:] if iri and iri.startswith(graph + kind + "-") else None
    ident = lambda iri: _one(s.get(iri, {}), DCT + "identifier")
    prog = next((po for k, po in s.items() if "rm:programme" in typ(po)), None)
    if not prog:
        return None
    doc = {"graph": graph, "id": _one(prog, DCT + "identifier"), "label": _one(prog, SKOS + "prefLabel"),
           "altLabel": _one(prog, SKOS + "altLabel", ""), "definition": _one(prog, SKOS + "definition", ""),
           "folder": _one(prog, RM + "folder", ""), "start": _one(prog, RM + "startDate"),
           "startConfirmed": bool(_one(prog, RM + "startConfirmed", False)), "requestedStart": _one(prog, RM + "requestedStart"),
           "queueStatus": (_one(prog, RM + "queueStatus", RM + "queue-queued") or "").replace(RM + "queue-", ""),
           "queuePriority": _one(prog, RM + "queuePriority", 50), "planWeeks": _one(prog, RM + "planWeeks"),
           "rebaselined": _ms(_one(prog, RM + "rebaselinedAt")), "rebaselinedBy": _one(prog, RM + "rebaselinedBy"),
           "source": {"file": _one(prog, DCT + "source", ""), "text": _one(prog, RM + "sourceNote", "")},
           "pauses": [], "tracks": [], "packages": [], "gates": [], "deliverables": [], "register": [], "components": [], "log": []}
    order = lambda po: _one(po, RM + "order", 999)
    rows = sorted(s.items(), key=lambda kv: (order(kv[1]), kv[0]))
    for k, po in rows:
        ty = typ(po)
        if "rm:pause" in ty:
            doc["pauses"].append({"from": _one(po, RM + "pauseFrom"), "to": _one(po, RM + "pauseTo")})
        elif "rm:track" in ty:
            doc["tracks"].append({"id": ident(k), "label": _one(po, SKOS + "prefLabel"), "definition": _one(po, SKOS + "definition", "")})
        elif "rm:package" in ty:
            doc["packages"].append({"id": ident(k), "label": _one(po, SKOS + "prefLabel"), "role": _one(po, RM + "role", ""),
                                    "definition": _one(po, SKOS + "definition", "")})
        elif "rm:gate" in ty:
            doc["gates"].append({"id": ident(k), "label": _one(po, SKOS + "prefLabel"), "week": _one(po, RM + "week"),
                                 "day": _one(po, RM + "dayOffset", 4), "acceptance": _one(po, RM + "acceptance", "")})
        elif any(c in ty for c in ("rm:dependency", "rm:risk", "rm:assumption", "rm:other-cause")):
            kind = next(CLSK[c[3:]] for c in ty if c[3:] in CLSK)
            r = {"code": ident(k), "kind": kind, "title": _one(po, SKOS + "prefLabel"), "owner": _one(po, RM + "owner", ""),
                 "status": _one(po, RM + "registerStatus", ""), "effect": _one(po, RM + "effect", ""),
                 "mitigation": _one(po, RM + "mitigation", ""), "note": _one(po, SKOS + "note", "")}
            if _one(po, RM + "likelihood"):
                r["L"], r["I"] = _one(po, RM + "likelihood"), _one(po, RM + "impact")
            if _one(po, DCT + "modified"):
                r["updatedAt"], r["updatedBy"] = _ms(_one(po, DCT + "modified")), _one(po, RM + "updatedBy")
            doc["register"].append(r)
        elif "rm:component-use" in ty or "rm:component-request" in ty:
            doc["components"].append({"id": ident(k), "label": _one(po, SKOS + "prefLabel"), "source": _one(po, RM + "componentSource", "new"),
                                      "iri": _one(po, RM + "usesComponent"), "group": _one(po, RM + "componentGroup", ""),
                                      "status": _one(po, RM + "reviewStatus", "proposed"), "count": _one(po, RM + "mentions", 0),
                                      "evidence": _one(po, RM + "evidence", ""), "description": _one(po, SKOS + "definition", ""),
                                      "gate": ident(_one(po, RM + "atGate")), "phase": _one(po, RM + "registryPhase", "")})
        elif "rm:forecast-change" in ty:
            doc["log"].append({"del": ident(_one(po, RM + "ofDeliverable")), "from": _one(po, RM + "fromWeek"), "to": _one(po, RM + "toWeek"),
                               "base": _one(po, RM + "baselineWeek"), "reasons": [ident(r) for r in po.get(RM + "slipReason", [])],
                               "note": _one(po, RM + "reasonNote", ""), "at": _ms(_one(po, PROV + "atTime")), "by": _one(po, RM + "updatedBy", "")})
    for k, po in rows:
        if "rm:deliverable" not in typ(po):
            continue
        x = {"id": ident(k), "title": _one(po, SKOS + "prefLabel"), "proj": ident(_one(po, RM + "inPackage")),
             "ws": ident(_one(po, RM + "inTrack")), "gate": ident(_one(po, RM + "atGate")),
             "disc": (tail(_one(po, RM + "discipline"), "discipline") or "").upper() or None,
             "owner": _one(po, RM + "owner", ""), "life": _one(po, RM + "lifecycleStage", ""),
             "dur": _one(po, RM + "durationWeeks"), "base": _one(po, RM + "baselineWeek"), "fcst": _one(po, RM + "forecastWeek"),
             "actual": _one(po, RM + "actualWeek"), "status": tail(_one(po, RM + "status"), "status") or "not-started",
             "pct": _one(po, RM + "percentComplete", 0),
             "requires": sorted(ident(r) for r in po.get(RM + "requires", [])),
             "deps": sorted(ident(r) for r in po.get(RM + "dependsOn", [])),
             "reasons": sorted(ident(r) for r in po.get(RM + "slipReason", [])),
             "components": sorted(ident(r) for r in po.get(RM + "buildsComponent", [])),
             "reasonNote": _one(po, RM + "reasonNote", ""), "evidence": _one(po, RM + "evidence", ""), "notes": _one(po, SKOS + "note", ""),
             "deliv": _one(po, RM + "deliverableText", ""), "accept": _one(po, RM + "acceptance", "")}
        if x["disc"]:
            x["disc"] = {slug(k2).upper(): k2 for k2 in DISC}.get(x["disc"], x["disc"])
        if _one(po, RM + "addedLater"):
            x["added"] = True
        if _one(po, DCT + "modified"):
            x["updatedAt"], x["updatedBy"] = _ms(_one(po, DCT + "modified")), _one(po, RM + "updatedBy")
        doc["deliverables"].append(x)
    doc["log"].sort(key=lambda l: -(l.get("at") or 0))
    return doc


def cross_from_ntriples(text: str, programs: dict) -> list:
    s = parse_ntriples(text)
    rev = {}
    for pid, d in programs.items():
        rev[d["graph"]] = pid
    def to_ref(iri):
        if not iri:
            return None
        for g, pid in rev.items():
            if iri.startswith(g):
                local = iri[len(g):]
                if local == "programme":
                    return f"{pid}:programme"
                d = programs[pid]
                lists = {"deliverable": [x["id"] for x in d.get("deliverables", [])], "item": [x["code"] for x in d.get("register", [])],
                         "gate": [x["id"] for x in d.get("gates", [])], "package": [x["id"] for x in d.get("packages", [])],
                         "track": [x["id"] for x in d.get("tracks", [])]}
                for kind, ids in lists.items():
                    if local.startswith(kind + "-"):
                        sl = local[len(kind) + 1:]
                        orig = next((i for i in ids if slug(i) == sl), sl)
                        return f"{pid}:{kind}:{orig}"
        return iri
    out = []
    for k, po in s.items():
        if RM + "cross-program-link" not in po.get(RDF + "type", []):
            continue
        out.append({"id": _one(po, DCT + "identifier"), "kind": _one(po, RM + "linkKind", "").replace(RM + "link-", ""),
                    "from": to_ref(_one(po, RM + "fromItem")), "to": to_ref(_one(po, RM + "toItem")),
                    "neededByWeek": _one(po, RM + "neededByWeek"), "status": _one(po, RM + "mappingStatus", "").replace(RM + "mapping-", ""),
                    "note": _one(po, SKOS + "note", "")})
    return sorted(out, key=lambda l: l["id"])
