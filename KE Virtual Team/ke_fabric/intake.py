"""Design intake: turn design documents into registry entries and SSOT Rules Map items.

A design document in the Document Library (a PDF, or Markdown/text) is read by Claude, which
proposes the agents, microservices, calculations, rules and constraints it specifies, and how
they link: which rules a component applies, which constraints it enforces, which calculations
it computes or reads. Every proposal waits in a review queue. Nothing is loaded until a person
approves it:

  agent, microservice   → a Semantic Services entry in the Agent Registry (or, when one with the
                          same name exists, a link to it), and a consumer in the SSOT Rules Map
  calculation           → an "SSOT calculation" entry in the Agent Registry and a calc in the Rules Map
  rule, constraint      → an item in the Rules Map
  requirement           → the source of record for a change: approving it stamps its ID on every Agent
                          Registry entry it names in `affects`, so each registry change traces back to an
                          approved requirement, its document and the Semantic Architecture section it rests on

The approved SSOT items, consumers and links make up the pre-load overlay (see ssot.py), which the
Virtual Team publishes to the KE Workbench's Rules Map.

intake/intake.json holds every extraction and the decision on every item; it is never rewritten
except to record a new extraction or a decision.
"""
from __future__ import annotations

import base64
import json
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .registry import GROUPS, TYPES, CatalogRegistry, RegistryError, _atomic_write
from .ssot import CALC_DOMAINS, FUNCTIONS, LIFECYCLES, PRELOAD_STATUS, RULE_TYPES, empty_overlay

KINDS = ["agent", "microservice", "calculation", "rule", "constraint", "requirement"]
STAGES = ["inbound", "processing", "outbound", "common"]
ITEM_STATUSES = ["pending", "approved", "rejected"]
APPLY_ORDER = {"rule": 0, "constraint": 1, "calculation": 2, "microservice": 3, "agent": 4, "requirement": 5}
TIER_LABEL = {"inbound": "inbound tier", "processing": "processing tier", "outbound": "outbound tier",
              "common": "common layer (all tiers)"}
RULE_ID = re.compile(r"^[A-Z][A-Z0-9]{1,4}-\d{2,3}$")

# Fields kept per kind (anything else Claude returns is dropped). Lists are lists of strings.
COMMON = {"key": 80, "kind": 20, "name": 160, "ref": 40, "stage": 20, "description": 4000, "source_ref": 200,
          "phase": 80, "confidence": None}
FIELDS = {
    "agent": {"inputs": 3000, "outputs": 3000, "guardrails": 4000, "decides": 1000, "actions": [],
              "escalate_to": 200, "depends_on": [], "ssot_refs": [], "computes": [], "acceptance": 2000},
    "microservice": {"inputs": 3000, "outputs": 3000, "guardrails": 4000, "depends_on": [], "ssot_refs": [],
                     "computes": [], "acceptance": 2000},
    "calculation": {"formula": 2000, "calc_inputs": 2000, "grain": 300, "exclusions": 1000, "unit": 80,
                    "target": 200, "window": 200, "domain": 120, "calc_type": 80, "computed_by": 80,
                    "published": None, "downstream": 500, "enforced_at": 400, "related": [], "owner": 120},
    "rule": {"domain": 120, "sub": 300, "rule_type": 60, "source_authority": 400, "jurisdiction": 120,
             "trigger": 600, "logic": 3000, "precedence": 800, "lifecycle": 40, "holon": 200, "functions": [],
             "related": [], "owner": 120, "notes": 1500},
    "requirement": {"statement": 3000, "rationale": 2000, "anchor": 600, "acceptance": 3000, "affects": [],
                    "origin": 1500, "priority": 40, "req_status": 60, "artifacts": [], "change_request": 300,
                    "related": []},
    "constraint": {"domain": 120, "applies_to": 300, "enforcement_point": 600, "logic": 3000,
                   "compiled_form": 600, "on_violation": 400, "precedence": 800, "lifecycle": 40,
                   "functions": [], "related": [], "owner": 120, "notes": 1500},
}


class IntakeError(ValueError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


def normalize_item(raw: dict) -> dict:
    """Keep the fields that belong to the item's kind, as clean strings and string lists."""
    kind = str(raw.get("kind", "")).strip().lower()
    if kind not in KINDS:
        raise IntakeError(f"unknown kind {kind!r}")
    out: dict = {}
    for k, limit in {**COMMON, **FIELDS[kind]}.items():
        if k not in raw or raw[k] is None:
            continue
        v = raw[k]
        if limit == []:
            if isinstance(v, str):
                v = [x.strip() for x in re.split(r"[;,\n]", v) if x.strip()]
            out[k] = [str(x).strip()[:120] for x in (v or []) if str(x).strip()][:60]
        elif k == "confidence":
            try:
                out[k] = max(0.0, min(1.0, float(v)))
            except (TypeError, ValueError):
                pass
        elif k == "published":
            out[k] = bool(v)
        else:
            out[k] = str(v).replace("\r\n", "\n").strip()[:limit]
    out["kind"] = kind
    if not out.get("name"):
        raise IntakeError("every item needs a name")
    if out.get("stage") not in STAGES:
        out["stage"] = "common"
    if kind in ("rule", "constraint"):
        out["functions"] = [f for f in (x.upper() for x in out.get("functions", [])) if f in FUNCTIONS]
    out["key"] = out.get("key") or re.sub(r"[^a-z0-9]+", "-", f"{kind}-{out['name']}".lower()).strip("-")[:80]
    return out


# ---------------------------------------------------------------- extraction with Claude
EXTRACT_TOOL = {
    "name": "record_design_items",
    "description": "Record every buildable component and every SSOT item that the design document specifies.",
    "input_schema": {
        "type": "object",
        "required": ["summary", "items"],
        "properties": {
            "summary": {"type": "string", "description": "Two or three sentences: what the document specifies."},
            "items": {"type": "array", "items": {
                "type": "object",
                "required": ["key", "kind", "name", "stage", "description"],
                "properties": {
                    "key": {"type": "string", "description": "Unique within this answer, e.g. ms-decision-api, rule-dat-08."},
                    "kind": {"type": "string", "enum": KINDS},
                    "name": {"type": "string", "description": "Components: the document's own name, kebab-case "
                             "({verb}-{object} for microservices, {responsibility}-agent for agents). SSOT items: a short title."},
                    "ref": {"type": "string", "description": "The document's own identifier for the item, if it has one "
                            "(e.g. DAT-08, G-D1, SOP-07, P-2)."},
                    "stage": {"type": "string", "enum": STAGES},
                    "description": {"type": "string"},
                    "source_ref": {"type": "string", "description": "Section, table or page it comes from."},
                    "phase": {"type": "string"},
                    "confidence": {"type": "number", "description": "0..1: how clearly the document specifies it."},
                    "inputs": {"type": "string"}, "outputs": {"type": "string"}, "guardrails": {"type": "string"},
                    "decides": {"type": "string", "description": "Agents: the judgment it makes."},
                    "actions": {"type": "array", "items": {"type": "string"}, "description": "Agents: closed list of allowed actions."},
                    "escalate_to": {"type": "string"},
                    "depends_on": {"type": "array", "items": {"type": "string"},
                                   "description": "Keys of components in this answer, or names of existing components."},
                    "ssot_refs": {"type": "array", "items": {"type": "string"},
                                  "description": "Rules it applies, constraints it enforces and calculations it reads: "
                                                 "keys or refs of items in this answer, or existing SSOT IDs."},
                    "computes": {"type": "array", "items": {"type": "string"},
                                 "description": "Calculations this component computes (keys, refs or existing IDs)."},
                    "acceptance": {"type": "string", "description": "Acceptance tests the document states for it."},
                    "formula": {"type": "string"}, "calc_inputs": {"type": "string"}, "grain": {"type": "string"},
                    "exclusions": {"type": "string"}, "unit": {"type": "string"}, "target": {"type": "string"},
                    "window": {"type": "string"}, "calc_type": {"type": "string"},
                    "computed_by": {"type": "string", "description": "Key or name of the component that computes it."},
                    "published": {"type": "boolean"}, "downstream": {"type": "string"},
                    "enforced_at": {"type": "string"},
                    "domain": {"type": "string"}, "sub": {"type": "string"},
                    "rule_type": {"type": "string", "enum": RULE_TYPES},
                    "source_authority": {"type": "string"}, "jurisdiction": {"type": "string"},
                    "trigger": {"type": "string"}, "logic": {"type": "string"}, "precedence": {"type": "string"},
                    "lifecycle": {"type": "string", "enum": LIFECYCLES}, "holon": {"type": "string"},
                    "functions": {"type": "array", "items": {"type": "string", "enum": list(FUNCTIONS)}},
                    "related": {"type": "array", "items": {"type": "string"}},
                    "applies_to": {"type": "string"}, "enforcement_point": {"type": "string"},
                    "compiled_form": {"type": "string"}, "on_violation": {"type": "string"},
                    "owner": {"type": "string"}, "notes": {"type": "string"},
                    "statement": {"type": "string", "description": "Requirements: the shall-statement."},
                    "rationale": {"type": "string"},
                    "anchor": {"type": "string", "description": "Requirements: the Semantic Architecture section(s) it rests on, e.g. §16.12."},
                    "affects": {"type": "array", "items": {"type": "string"},
                                "description": "Requirements: names or IDs of Agent Registry entries whose change it justifies."},
                    "origin": {"type": "string", "description": "Requirements: who asked for it, when, and in what words."},
                    "priority": {"type": "string"}, "req_status": {"type": "string"},
                    "artifacts": {"type": "array", "items": {"type": "string"}, "description": "Requirements: files, graphs or tools that implement it."},
                    "change_request": {"type": "string", "description": "Requirements: the architecture change request it needs, if the architecture does not yet cover it."},
                }}},
        },
    },
}

EXTRACT_SYSTEM = """You read architecture and design documents for the SKL Semantic Services and record, item by item, what they specify for the KE Virtual Team to build and for the SSOT Rules & Standards Map to hold.

Kinds:
- agent: a deciding component with a closed list of allowed actions and an escalation path.
- microservice: a deterministic component that makes no model calls.
- calculation: a formula with named inputs, unit and window — including every measure (KPI, rate, score, index).
- rule: a policy, governance statement or decision procedure (logic) that decides allow, change or hold.
- constraint: a condition a value or structure must satisfy (usually compiled to SHACL or checked at a gate).
- requirement: a numbered requirement (shall-statement) that justifies a change; record its anchor in the Semantic Architecture, the registry entries it affects, its acceptance criteria and its origin.

Record everything the document specifies, even when there are many items; do not summarise a table into one item.
Use the document's own identifiers in `ref` and its own wording for statements and formulas.
When the document reuses a component that already exists (see the catalog below), record it under that exact name so it links instead of duplicating, and put what this document adds (contract fields, acceptance tests, SSOT items it reads) in its fields.
Link components to the SSOT items they apply, enforce, read or compute, using keys or refs. Do not invent items the document does not state; leave a field out rather than guess.
Stage: inbound, processing or outbound for components of that tier; common for shared components and for SSOT items that serve all tiers.
Functions for rules and constraints: GOD governance on demand, CTL policy conformance per controls, DEC decisions, EVT orchestration via events, KNW served knowledge."""


def extraction_context(catalog: list[dict], ssot_index: dict | None, approved_refs: list[str]) -> str:
    lines = ["Existing Agent Registry components (name — type, stage):"]
    lines += [f"- {e['name']} — {e['type']}, {e['group'].removeprefix('ss-')}" for e in catalog if e["type"] != "calculation"]
    if approved_refs:
        lines.append("\nSSOT items already loaded from other design documents (refs): " + ", ".join(approved_refs[:400]))
    if ssot_index:
        lines.append("\nExisting SSOT Rules Map IDs (id — name), link to these where the document means them:")
        for key in ("rules", "cons", "calcs"):
            lines += [f"- {i} — {n}" for i, n in list(ssot_index.get(key, {}).items())[:400]]
    return "\n".join(lines)


class ClaudeExtractor:
    """Calls the Messages API with the document and forces one structured tool call."""

    def __init__(self, model: str, max_tokens: int = 32000, client=None) -> None:
        self.model, self.max_tokens = model, max_tokens
        if client is None:
            import anthropic

            client = anthropic.Anthropic()
        self.client = client

    def __call__(self, *, filename: str, media_type: str, data: bytes, title: str, context: str,
                 instructions: str = "") -> dict:
        if media_type.startswith("application/pdf"):
            doc = {"type": "document", "title": title,
                   "source": {"type": "base64", "media_type": "application/pdf",
                              "data": base64.b64encode(data).decode("ascii")}}
        elif media_type.startswith("text/") or filename.lower().endswith((".md", ".txt", ".ttl", ".json", ".yaml", ".yml", ".csv")):
            doc = {"type": "document", "title": title,
                   "source": {"type": "text", "media_type": "text/plain", "data": data.decode("utf-8", "replace")}}
        else:
            raise IntakeError("extraction reads PDF and text documents; save this one as PDF and upload it as a new version")
        ask = (f"Record every component and SSOT item that “{title}” specifies.\n\n{context}"
               + (f"\n\nAlso: {instructions.strip()}" if instructions.strip() else ""))
        with self.client.messages.stream(
            model=self.model, max_tokens=self.max_tokens, system=EXTRACT_SYSTEM,
            tools=[EXTRACT_TOOL], tool_choice={"type": "tool", "name": EXTRACT_TOOL["name"]},
            messages=[{"role": "user", "content": [doc, {"type": "text", "text": ask}]}],
        ) as stream:
            msg = stream.get_final_message()
        if msg.stop_reason == "max_tokens":
            raise IntakeError(f"the extraction was cut off at {self.max_tokens} tokens; raise Max tokens in Settings "
                              "or split the document")
        block = next((b for b in msg.content if getattr(b, "type", "") == "tool_use"), None)
        if block is None:
            raise IntakeError("Claude returned no structured result")
        usage = getattr(msg, "usage", None)
        return {"summary": block.input.get("summary", ""), "items": block.input.get("items", []),
                "model": self.model,
                "usage": {"input_tokens": getattr(usage, "input_tokens", None),
                          "output_tokens": getattr(usage, "output_tokens", None)} if usage else None}


def demo_extractor(*, title: str, **_k) -> dict:
    """Scripted extraction for demo mode and tests: no API call."""
    t = title.split("—")[0].strip() or "Design"
    return {"summary": f"Demo extraction of {t}.", "model": "demo", "items": [
        {"key": "r1", "kind": "rule", "ref": "DEMO-01", "name": f"{t}: tenant tag on every result", "stage": "common",
         "description": "Every stored and returned result carries a tenant tag.", "rule_type": "Obligation",
         "trigger": "Stage 3 (Policy)", "logic": "tenant(result) = tenant(request)", "functions": ["CTL"]},
        {"key": "c1", "kind": "constraint", "ref": "DEMO-02", "name": f"{t}: provenance triple", "stage": "common",
         "description": "Every fact carries source, version and as-of date.", "applies_to": "Fact",
         "enforcement_point": "record-answer", "logic": "count(source)=1 and count(version)=1 and count(asOf)=1",
         "on_violation": "Block release", "related": ["r1"]},
        {"key": "k1", "kind": "calculation", "ref": "DEMO-03", "name": f"{t}: provenance coverage", "stage": "common",
         "description": "Share of facts carrying all three provenance fields.", "formula": "facts with all three / facts",
         "unit": "%", "target": "100%", "computed_by": "ms1", "related": ["c1"]},
        {"key": "ms1", "kind": "microservice", "name": "record-answer", "stage": "outbound",
         "description": "Writes the PROV-O trace and measure events.", "ssot_refs": ["r1", "c1"], "computes": ["k1"]},
        {"key": "ag1", "kind": "agent", "name": "demo-review-agent", "stage": "processing",
         "description": "Decides whether a flagged answer goes to review.", "decides": "Whether a flag needs review",
         "actions": ["queue-for-review", "dismiss"], "escalate_to": "the ops reviewer", "ssot_refs": ["r1"],
         "depends_on": ["ms1"]},
    ]}


Extractor = Callable[..., dict]


# ---------------------------------------------------------------- the store
class IntakeStore:
    def __init__(self, root: Path, catalog: CatalogRegistry, on_change=None, ssot_index=None) -> None:
        self.root = Path(root)
        self.file = self.root / "intake.json"
        self.catalog = catalog
        self._emit = on_change or (lambda *a, **k: None)
        self.ssot_index = ssot_index or (lambda: None)   # callable → Workbench.index() or None
        self._lock = threading.RLock()

    # ------------------------------------------------------------ storage
    def _load(self) -> dict:
        if not self.file.exists():
            return {"extractions": {}, "consumers": {}, "seq": {"rule": 0, "con": 600, "calc": 600, "ag": 0, "ms": 0}}
        return json.loads(self.file.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        _atomic_write(self.file, json.dumps(data, indent=1, ensure_ascii=False))

    # ------------------------------------------------------------ reading
    def list(self) -> list[dict]:
        with self._lock:
            xs = list(self._load()["extractions"].values())
        out = []
        for x in sorted(xs, key=lambda x: x["created_at"], reverse=True):
            counts = {k: {s: 0 for s in ITEM_STATUSES} for k in KINDS}
            for it in x.get("items", []):
                counts[it["data"]["kind"]][it["status"]] += 1
            out.append({k: x.get(k) for k in ("id", "doc_id", "doc_version", "doc_title", "filename", "created_at",
                                              "finished_at", "status", "error", "model", "by", "summary", "usage")}
                       | {"counts": counts, "total": len(x.get("items", []))})
        return out

    def get(self, xid: str) -> dict:
        with self._lock:
            x = self._load()["extractions"].get(xid)
        if x is None:
            raise IntakeError(f"no extraction {xid!r}")
        return x

    def approved_refs(self) -> list[str]:
        with self._lock:
            data = self._load()
        return sorted({it["data"]["ref"] for x in data["extractions"].values() for it in x.get("items", [])
                       if it["status"] == "approved" and it["data"].get("ref")})

    # ------------------------------------------------------------ extraction
    def begin(self, doc: dict, version: int, filename: str, by: str) -> str:
        with self._lock:
            data = self._load()
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
            xid, n = f"{stamp}-{doc['id']}"[:80], 2
            while xid in data["extractions"]:
                xid, n = f"{stamp}-{doc['id']}-{n}"[:84], n + 1
            data["extractions"][xid] = {"id": xid, "doc_id": doc["id"], "doc_version": version,
                                        "doc_title": doc["title"], "filename": filename, "created_at": _now(),
                                        "finished_at": None, "status": "running", "error": None, "by": by,
                                        "model": None, "summary": "", "usage": None, "items": []}
            self._save(data)
        return xid

    def finish(self, xid: str, result: dict) -> dict:
        items, problems, seen = [], [], set()
        for n, raw in enumerate(result.get("items") or [], 1):
            try:
                d = normalize_item(raw if isinstance(raw, dict) else {})
            except IntakeError as exc:
                problems.append(f"item {n}: {exc}")
                continue
            if d["key"] in seen:
                d["key"] = f"{d['key']}-{n}"
            seen.add(d["key"])
            items.append({"iid": f"i{len(items) + 1:03d}", "status": "pending", "data": d, "match": None,
                          "target": None, "ssot_id": None, "decided_at": None, "note": ""})
        with self._lock:
            data = self._load()
            x = data["extractions"][xid]
            x.update(status="done", finished_at=_now(), model=result.get("model"), usage=result.get("usage"),
                     summary=str(result.get("summary") or "")[:2000], items=items,
                     error=("; ".join(problems)[:2000] or None))
            for it in items:
                it["match"] = self._match(it["data"], data)
            self._save(data)
        self._emit("intake.extract", x["doc_id"], f"Extracted {len(items)} proposals from {x['doc_title']} "
                   f"v{x['doc_version']} for review")
        return x

    def fail(self, xid: str, error: str) -> None:
        with self._lock:
            data = self._load()
            data["extractions"][xid].update(status="failed", finished_at=_now(), error=str(error)[:2000])
            self._save(data)

    def run(self, xid: str, extractor: Extractor, **kwargs) -> None:
        try:
            self.finish(xid, extractor(**kwargs))
        except Exception as exc:  # noqa: BLE001 — record any failure on the extraction
            self.fail(xid, f"{type(exc).__name__}: {exc}" if not isinstance(exc, IntakeError) else str(exc))

    # ------------------------------------------------------------ matching
    def _match(self, d: dict, data: dict) -> dict | None:
        """An existing thing this proposal is the same as: a registry entry, an SSOT item, or an approved requirement."""
        if d["kind"] == "requirement":
            for x in data["extractions"].values():
                for it in x.get("items", []):
                    if it["status"] == "approved" and it["data"]["kind"] == "requirement" and d.get("ref") \
                            and it["data"].get("ref") == d["ref"]:
                        return {"kind": "intake", "id": d["ref"], "name": it["data"]["name"], "uid": f"{x['id']}:{it['iid']}"}
            return None
        if d["kind"] in ("agent", "microservice", "calculation"):
            want = {norm(d["name"])} | ({norm(f"{d['ref']} {d['name']}")} if d.get("ref") else set())
            for e in self.catalog.list():
                if norm(e["name"]) in want or norm(e["id"]) in want:
                    return {"kind": "registry", "id": e["id"], "name": e["name"]}
        if d["kind"] in ("rule", "constraint", "calculation"):
            for x in data["extractions"].values():
                for it in x.get("items", []):
                    if it["status"] == "approved" and it["data"]["kind"] == d["kind"] and (
                            (d.get("ref") and it["data"].get("ref") == d["ref"]) or norm(it["data"]["name"]) == norm(d["name"])):
                        return {"kind": "intake", "id": it["ssot_id"], "name": it["data"]["name"], "uid": f"{x['id']}:{it['iid']}"}
            idx = self.ssot_index()
            if idx:
                pool = idx["rules"] if d["kind"] == "rule" else idx["cons"] if d["kind"] == "constraint" else idx["calcs"]
                for i, n in pool.items():
                    if norm(n) == norm(d["name"]) or (d.get("ref") and i == d["ref"]):
                        return {"kind": "ssot", "id": i, "name": n}
        return None

    def rematch(self, xid: str) -> None:
        with self._lock:
            data = self._load()
            for it in data["extractions"][xid]["items"]:
                if it["status"] == "pending":
                    it["match"] = self._match(it["data"], data)
            self._save(data)

    # ------------------------------------------------------------ review
    def _item(self, data: dict, xid: str, iid: str) -> tuple[dict, dict]:
        x = data["extractions"].get(xid)
        if x is None:
            raise IntakeError(f"no extraction {xid!r}")
        it = next((i for i in x["items"] if i["iid"] == iid), None)
        if it is None:
            raise IntakeError(f"no item {iid!r} in {xid}")
        return x, it

    def edit(self, xid: str, iid: str, fields: dict) -> dict:
        with self._lock:
            data = self._load()
            _, it = self._item(data, xid, iid)
            if it["status"] != "pending":
                raise IntakeError("only a pending proposal can be edited; reopen it first")
            new = normalize_item({**it["data"], **fields, "kind": fields.get("kind", it["data"]["kind"]),
                                  "key": it["data"]["key"]})
            it["data"] = new
            it["match"] = self._match(new, data)
            self._save(data)
        return it

    def reject(self, xid: str, iid: str, note: str = "") -> dict:
        with self._lock:
            data = self._load()
            x, it = self._item(data, xid, iid)
            it.update(status="rejected", decided_at=_now(), note=note.strip()[:300])
            self._save(data)
        self._emit("intake.reject", x["doc_id"], f"Rejected proposal {it['data']['name']} ({it['data']['kind']}) "
                   f"from {x['doc_title']}")
        return it

    def reopen(self, xid: str, iid: str) -> dict:
        with self._lock:
            data = self._load()
            x, it = self._item(data, xid, iid)
            was = it["status"]
            if was == "approved" and it["data"]["kind"] == "requirement":
                for eid in it.get("targets") or []:
                    try:
                        self.catalog.remove_requirement(eid, it["data"].get("ref") or it["data"]["key"], x["id"])
                    except RegistryError:
                        pass
                it["targets"] = []
            it.update(status="pending", decided_at=None)
            it["match"] = self._match(it["data"], data)
            self._save(data)
        if was == "approved":
            self._emit("intake.reopen", x["doc_id"], f"Withdrew {it['data']['name']} from the SSOT pre-load"
                       + (f"; registry entry {it['target']} is kept" if it.get("target") else ""))
        return it

    def approve(self, xid: str, iid: str, mode: str = "auto") -> dict:
        """mode: auto (link when it matches something existing, else create), new (always create)."""
        with self._lock:
            data = self._load()
            x, it = self._item(data, xid, iid)
            if it["status"] == "approved":
                return it
            d = it["data"]
            # Match again now: something with this name may have been created since the extraction.
            match = self._match(d, data) if mode == "auto" else None
            it["match"] = match
            if d["kind"] in ("rule", "constraint", "calculation"):
                if match and match["kind"] in ("ssot", "intake") and match.get("id"):
                    it["ssot_id"] = match["id"]
                    it["linked"] = True
                elif not it.get("ssot_id") or it.get("linked"):
                    it["ssot_id"] = self._allocate(d, data)
                    it["linked"] = False
            if d["kind"] == "requirement":
                it["targets"], missing = self._stamp_requirement(x, it)
                it["note"] = (f"not in the registry: {', '.join(missing)}" if missing else it.get("note", ""))[:300]
            if d["kind"] in ("agent", "microservice", "calculation"):
                it["target"] = self._to_registry(x, it, data, match)
            if d["kind"] in ("agent", "microservice"):
                cons = data.setdefault("consumers", {})
                if it["target"] not in cons:
                    seq = data["seq"]
                    k = "ag" if d["kind"] == "agent" else "ms"
                    seq[k] += 1
                    cons[it["target"]] = f"{'AG' if k == 'ag' else 'MS'}-S{seq[k]:02d}"
            it.update(status="approved", decided_at=_now())
            self._save(data)
        what = (f"→ registry {it['target']}" if it.get("target") else "") + (f" → SSOT {it['ssot_id']}" if it.get("ssot_id") else "") \
            + (f" → stamped on {len(it.get('targets') or [])} registry entries" if d["kind"] == "requirement" else "")
        self._emit("intake.approve", x["doc_id"], f"Approved {d['kind']} {d['name']} from {x['doc_title']} {what}".strip())
        return it

    def approve_all(self, xid: str, kinds: list[str] | None = None) -> dict:
        x = self.get(xid)
        todo = sorted((i for i in x["items"] if i["status"] == "pending" and (not kinds or i["data"]["kind"] in kinds)),
                      key=lambda i: APPLY_ORDER[i["data"]["kind"]])
        done, failed = 0, []
        for it in todo:
            try:
                self.approve(xid, it["iid"])
                done += 1
            except (IntakeError, RegistryError) as exc:
                failed.append({"iid": it["iid"], "name": it["data"]["name"], "error": str(exc)})
        return {"approved": done, "failed": failed}

    # ------------------------------------------------------------ applying
    def _stamp_requirement(self, x: dict, it: dict) -> tuple[list[str], list[str]]:
        """Record an approved requirement on each registry entry it affects: the source of record for the change."""
        d = it["data"]
        entries = self.catalog.list()
        stamped, missing = [], []
        for tok in d.get("affects", []):
            hit = next((e["id"] for e in entries if e["id"] == tok or norm(e["name"]) == norm(tok)), None)
            if not hit:
                missing.append(tok)
                continue
            self.catalog.add_requirement(hit, {"id": d.get("ref") or d["key"], "title": d["name"],
                                               "doc_id": x["doc_id"], "doc_title": x["doc_title"],
                                               "doc_version": x["doc_version"], "extraction": x["id"], "item": it["iid"],
                                               "anchor": d.get("anchor", ""), "approved_at": _now()})
            stamped.append(hit)
        return list(dict.fromkeys(stamped)), missing

    def requirements_for_entry(self, eid: str) -> list[dict]:
        return list((self.catalog.get(eid).get("requirements") or []))

    def _allocate(self, d: dict, data: dict) -> str:
        taken = {it.get("ssot_id") for x in data["extractions"].values() for it in x.get("items", []) if it.get("ssot_id")}
        idx = self.ssot_index() or {}
        for pool in idx.values():
            taken |= set(pool)
        if d["kind"] == "rule":
            ref = (d.get("ref") or "").upper()
            if RULE_ID.match(ref) and not ref.startswith(("CON-", "CALC-")) and ref not in taken:
                return ref
            seq, prefix, width = "rule", "SSR-", 3
        elif d["kind"] == "constraint":
            seq, prefix, width = "con", "CON-", 3
        else:
            seq, prefix, width = "calc", "CALC-", 3
        while True:
            data["seq"][seq] += 1
            sid = f"{prefix}{data['seq'][seq]:0{width}d}"
            if sid not in taken:
                return sid

    def _resolve(self, xid: str, token: str, data: dict) -> tuple[str, dict] | None:
        """A link token → ('item', item) for an approved proposal, or ('id', {'id': ...}) for an existing ID."""
        token = str(token or "").strip()
        if not token:
            return None
        x = data["extractions"].get(xid)
        cands = []
        if x:
            cands += [i for i in x["items"] if i["data"]["key"] == token or i["data"].get("ref") == token
                      or norm(i["data"]["name"]) == norm(token)]
        cands += [i for y in data["extractions"].values() if y["id"] != xid for i in y["items"]
                  if i["data"].get("ref") == token]
        for it in cands:
            if it["status"] == "approved":
                return "item", it
        if re.match(r"^(CON|CALC)-\d{3}$|^[A-Z]{2,5}-\d{2,3}$", token):
            return "id", {"id": token}
        return None

    def _to_registry(self, x: dict, it: dict, data: dict, match: dict | None) -> str:
        d = it["data"]
        source = f"{x['doc_title']}" + (f" {d['source_ref']}" if d.get("source_ref") else "")
        deps = []
        for tok in d.get("depends_on", []):
            r = self._resolve(x["id"], tok, data)
            if r and r[0] == "item" and r[1].get("target"):
                deps.append(r[1]["target"])
            else:
                hit = next((e["id"] for e in self.catalog.list() if norm(e["name"]) == norm(tok) or e["id"] == tok), None)
                if hit:
                    deps.append(hit)
        if d["kind"] == "calculation":
            name = f"{d['ref']} {d['name']}" if d.get("ref") and not d["name"].startswith(d["ref"]) else d["name"]
            desc = d.get("description", "")
            fields = {"name": name[:120], "type": "calculation", "group": f"ss-{d['stage']}",
                      "description": "\n\n".join(p for p in [desc, f"Formula: {d['formula']}" if d.get("formula") else "",
                                                             f"Target: {d['target']}" if d.get("target") else "",
                                                             f"Window: {d['window']}" if d.get("window") else ""] if p),
                      "inputs": d.get("calc_inputs", ""),
                      "outputs": " · ".join(p for p in [d.get("unit") and f"unit {d['unit']}",
                                                        d.get("grain") and f"grain {d['grain']}"] if p),
                      "guardrails": "\n".join(p for p in [d.get("exclusions") and f"- Exclusions: {d['exclusions']}",
                                                          "- A changed formula is a new version, never a silent edit.",
                                                          "- Proportions are reported with a Wilson 95% interval."] if p),
                      "owner": d.get("owner", ""), "phase": d.get("phase", ""), "source": source[:300]}
        else:
            guard = d.get("guardrails", "")
            if d.get("acceptance"):
                guard = (guard + "\n" if guard else "") + f"- Acceptance: {d['acceptance']}"
            fields = {"name": d["name"][:120], "type": d["kind"], "group": f"ss-{d['stage']}",
                      "description": d.get("description", ""), "inputs": d.get("inputs", ""),
                      "outputs": d.get("outputs", ""), "guardrails": guard, "phase": d.get("phase", ""),
                      "source": source[:300]}
            if d["kind"] == "agent":
                from .seed.semantic_services import agent_prompt

                fields["system_prompt"] = agent_prompt(d["name"], TIER_LABEL[d["stage"]], d.get("decides", ""),
                                                       d.get("actions", []), d.get("escalate_to", ""))
        fields["depends_on"] = deps
        if match and match["kind"] == "registry":
            e = self.catalog.get(match["id"])
            # Linking to an existing entry: fill only what it lacks; its own spec stays authoritative.
            fill = {k: v for k, v in fields.items() if k in ("description", "inputs", "outputs", "guardrails",
                                                             "phase", "owner") and v and not e.get(k)}
            src = e.get("source") or ""
            if x["doc_title"] not in src:
                fill["source"] = (f"{src}; {source}" if src else source)[:300]
            newdeps = [dd for dd in deps if dd not in (e.get("depends_on") or []) and dd != e["id"]]
            if newdeps:
                fill["depends_on"] = (e.get("depends_on") or []) + newdeps
            if fill:
                self.catalog.update(e["id"], fill)
            return e["id"]
        return self.catalog.create(fields)["id"]

    # ------------------------------------------------------------ overlay and lookups
    def overlay(self) -> dict:
        with self._lock:
            data = self._load()
        ov = empty_overlay()
        approved = [(x, it) for x in data["extractions"].values() for it in x.get("items", []) if it["status"] == "approved"]
        consumers: dict = {}   # consumer id → consumer
        rows: set = set()
        owner: dict = {}
        cons_ids = data.get("consumers", {})
        entries = {e["id"]: e for e in self.catalog.list()}

        def ssot_kind(it_or_id) -> str | None:
            if isinstance(it_or_id, dict):
                k = it_or_id["data"]["kind"]
                return {"rule": "Rule", "constraint": "Constraint", "calculation": "Calculation"}.get(k)
            i = it_or_id
            return "Constraint" if i.startswith("CON-") else "Calculation" if i.startswith("CALC-") else "Rule"

        def target_id(xid: str, tok: str) -> tuple[str, str] | None:
            r = self._resolve(xid, tok, data)
            if not r:
                return None
            if r[0] == "item":
                k = ssot_kind(r[1])
                return (r[1]["ssot_id"], k) if k and r[1].get("ssot_id") else None
            return r[1]["id"], ssot_kind(r[1]["id"])

        for x, it in approved:
            d = it["data"]
            if d["kind"] not in ("agent", "microservice") or not it.get("target"):
                continue
            cid = cons_ids.get(it["target"])
            if not cid:
                continue
            e = entries.get(it["target"], {})
            c = consumers.setdefault(cid, {"id": cid, "name": e.get("name", d["name"]),
                                           "kind": "Agent" if d["kind"] == "agent" else "Microservice",
                                           "grp": GROUPS.get(e.get("group", f"ss-{d['stage']}"), "Semantic Services"),
                                           "purpose": (e.get("description") or d.get("description", ""))[:400],
                                           "rules": [], "cons": [], "calcs": [], "registry_id": it["target"]})
            for tok in d.get("ssot_refs", []):
                t = target_id(x["id"], tok)
                if t:
                    mode = {"Rule": "Applies", "Constraint": "Enforces", "Calculation": "Reads"}[t[1]]
                    rows.add((cid, c["name"], c["kind"], t[0], t[1], mode))
            for tok in d.get("computes", []):
                t = target_id(x["id"], tok)
                if t and t[1] == "Calculation":
                    rows.add((cid, c["name"], c["kind"], t[0], "Calculation", "Computes"))
                    owner.setdefault(t[0], cid)
        # A calculation names the component that computes it.
        for x, it in approved:
            d = it["data"]
            if d["kind"] == "calculation" and d.get("computed_by") and it.get("ssot_id"):
                r = self._resolve(x["id"], d["computed_by"], data)
                if r and r[0] == "item" and r[1].get("target") in cons_ids:
                    cid = cons_ids[r[1]["target"]]
                    if cid in consumers:
                        c = consumers[cid]
                        rows.add((cid, c["name"], c["kind"], it["ssot_id"], "Calculation", "Computes"))
                        owner.setdefault(it["ssot_id"], cid)
        # Calculations that do not resolve to a computing consumer are listed with the "Reads" rows removed
        # from "Computes" counts automatically by the page.
        rows_l = sorted(rows, key=lambda r: (r[0], r[4], r[3]))
        users: dict = {}
        for r in rows_l:
            users.setdefault(r[3], []).append(r[1])
        for c in consumers.values():
            mine = [r for r in rows_l if r[0] == c["id"]]
            c["rules"] = sorted({r[3] for r in mine if r[4] == "Rule"})
            c["cons"] = sorted({r[3] for r in mine if r[4] == "Constraint"})
            c["calcs"] = sorted({r[3] for r in mine if r[4] == "Calculation"})

        sources = {}
        for x, it in approved:
            d = it["data"]
            if d["kind"] not in ("rule", "constraint", "calculation") or it.get("linked") or not it.get("ssot_id"):
                continue
            sources[x["doc_id"]] = {"doc_id": x["doc_id"], "version": x["doc_version"], "title": x["doc_title"]}
            rel = []
            for tok in d.get("related", []):
                t = target_id(x["id"], tok)
                rel.append(t[0] if t else tok)
            used = sorted(set(users.get(it["ssot_id"], [])))
            doc = f"{x['doc_title']}" + (f" · {d['source_ref']}" if d.get("source_ref") else "")
            ref_note = f"Design ID {d['ref']}. " if d.get("ref") and d["ref"] != it["ssot_id"] else ""
            name = d["name"] if not d.get("ref") or d["ref"] == it["ssot_id"] or d["name"].startswith(d["ref"]) \
                else f"{d['ref']} · {d['name']}"
            base = {"id": it["ssot_id"], "name": name, "dom": d.get("domain") or "Semantic Services",
                    "src": d.get("source_authority") or x["doc_title"],
                    "jur": d.get("jurisdiction") or "N/A - system-wide", "prec": d.get("precedence", ""),
                    "life": d.get("lifecycle") or "Run", "holon": d.get("holon", ""), "doc": doc,
                    "notes": (ref_note + (d.get("notes") or d.get("description", "")))[:1500],
                    "fn": d.get("functions", []), "comps": d["stage"], "rel": "; ".join(rel),
                    "use": ("Used by " + ", ".join(used) + ".") if used else "", "st": PRELOAD_STATUS,
                    "intake": {"extraction": x["id"], "item": it["iid"], "ref": d.get("ref", "")}}
            if d["kind"] == "rule":
                ov["rules"].append({**base, "kind": "rule", "sub": d.get("sub", ""), "type": d.get("rule_type") or "Obligation",
                                    "trig": d.get("trigger", ""), "logic": d.get("logic") or d.get("description", "")})
            elif d["kind"] == "constraint":
                ov["econs"].append({**base, "kind": "con", "sub": d.get("applies_to", ""), "type": "Constraint",
                                    "trig": d.get("enforcement_point", ""), "logic": d.get("logic") or d.get("description", ""),
                                    "applies": d.get("applies_to", ""), "ep": d.get("enforcement_point", ""),
                                    "form": d.get("compiled_form", ""), "onv": d.get("on_violation", ""),
                                    "srcRules": "; ".join(rel)})
            else:
                by = owner.get(it["ssot_id"])
                ov["ecalcs"].append({**base, "kind": "calc", "sub": d.get("grain", ""),
                                     "dom": d.get("domain") or "Semantic Services measure",
                                     "type": d.get("calc_type") or "Measure",
                                     "trig": d.get("window") or d.get("enforced_at", ""),
                                     "logic": d.get("formula") or d.get("description", ""),
                                     "inputs": d.get("calc_inputs", ""), "grain": d.get("grain", ""),
                                     "excl": d.get("exclusions", ""), "unit": d.get("unit", ""),
                                     "srcRules": "; ".join(rel),
                                     "by": consumers[by]["name"] if by in consumers else (d.get("enforced_at") or ""),
                                     "pub": "Y" if d.get("published") and d.get("domain") in CALC_DOMAINS and by else "N",
                                     "down": d.get("downstream", ""), "refresh": d.get("window", ""),
                                     "target": d.get("target", ""), "registry_id": it.get("target")})
        ov["consumers"] = sorted(consumers.values(), key=lambda c: c["id"])
        ov["rows"] = [list(r) for r in rows_l]
        ov["owner"] = owner
        ov["sources"] = list(sources.values())
        return ov

    def ssot_for_entry(self, eid: str) -> list[dict]:
        """SSOT items a registry entry applies, enforces, reads or computes, for its build specification."""
        ov = self.overlay()
        cons = {c["registry_id"]: c for c in ov["consumers"]}
        items = {i["id"]: i for i in ov["rules"] + ov["econs"] + ov["ecalcs"]}
        out = []
        c = cons.get(eid)
        if c:
            for r in ov["rows"]:
                if r[0] == c["id"]:
                    it = items.get(r[3], {})
                    out.append({"id": r[3], "kind": r[4], "mode": r[5], "name": it.get("name", ""),
                                "logic": it.get("logic", ""), "target": it.get("target", "")})
        for i in ov["ecalcs"]:
            if i.get("registry_id") == eid:
                out.append({"id": i["id"], "kind": "Calculation", "mode": "Defines", "name": i["name"],
                            "logic": i["logic"], "target": i.get("target", "")})
        return out
