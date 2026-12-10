"""GraphDB sync: registry, SSOT couplings and cross-portfolio impact (no GraphDB needed)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from ke_fabric.graphsync import (G_REGISTRY, G_ROADMAP, G_SSOT, GraphSync, binding_time, decode_rules_map,
                                 gate_of_phase)
from ke_fabric.registry import CatalogRegistry, RegistryError


def test_gate_of_phase():
    assert gate_of_phase("Phase 0 · Foundations · G0 21 Dec 2026") == "G0"
    assert gate_of_phase("Phase 1 · Pilot routes · G1 8 Mar 2027") == "G1"
    assert gate_of_phase("Phase 4 · Learning live · Aug 2027") == "PH4"
    assert gate_of_phase("MVP1 · HR 360 conversation · M3 2 Apr 2027") == "M3"
    assert gate_of_phase("Later · outbound serving (after G3)") is None
    assert gate_of_phase("") is None


@pytest.mark.parametrize("life,want", [("Run", "run-time"), ("Run-Time", "run-time"), ("Design-Time", "design-time"),
                                       ("Define", "design-time"), ("Design-Time to Run-Time", "both"),
                                       ("Define/Run", "both"), ("", "unspecified")])
def test_binding_time(life, want):
    assert binding_time(life) == want


def _lit(v, dt=None):
    t = {"type": "literal", "value": str(v)}
    if dt:
        t["datatype"] = "http://www.w3.org/2001/XMLSchema#" + dt
    return t


def _encode(value):
    """Encode a JS-style value the way the KE Workbench store does, as SPARQL JSON rows."""
    V, RDF = "https://www.insperity.com/ssot/vocab#", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    rows, n = [], [0]

    def node(v):
        if isinstance(v, (list, dict)):
            n[0] += 1
            b = {"type": "bnode", "value": f"b{n[0]}"}
            if isinstance(v, list):
                rows.append({"s": b, "p": {"type": "uri", "value": RDF + "type"}, "o": {"type": "uri", "value": V + "Seq"}})
                rows.append({"s": b, "p": {"type": "uri", "value": V + "length"}, "o": _lit(len(v), "integer")})
                for i, x in enumerate(v, 1):
                    rows.append({"s": b, "p": {"type": "uri", "value": f"{RDF}_{i}"}, "o": node(x)})
            else:
                rows.append({"s": b, "p": {"type": "uri", "value": V + "keys"}, "o": _lit(json.dumps(list(v)))})
                for k, x in v.items():
                    rows.append({"s": b, "p": {"type": "uri", "value": V + k}, "o": node(x)})
            return b
        if isinstance(v, bool):
            return _lit("true" if v else "false", "boolean")
        if isinstance(v, (int, float)):
            return _lit(v, "integer" if isinstance(v, int) else "decimal")
        return _lit(v)

    node(value)
    return rows


SSOT = {
    "rules": [{"id": "GOD-001", "name": "Policy answer before any read", "life": "Run", "st": "Register",
               "holon": "Client Relationship Domain Holon (isp-sal)", "rel": "GOD-002", "logic": "deny by default"},
              {"id": "GOD-002", "name": "Waivers are time-boxed", "life": "Design-Time", "st": "Proposed (Sales Advisor)",
               "holon": "Enterprise (L4)", "rel": "", "logic": "max 30 days"}],
    "econs": [{"id": "CON-001", "name": "Unique canonical identity", "life": "Design-Time to Run-Time", "st": "Register",
               "holon": "Lateral Mediation Holon (SAML)", "srcRules": "GOD-001"}],
    "ecalcs": [], "cons": [], "calcs": [],
    "consumers": [{"id": "MS-01", "name": "Policy Decision Service (PDP)", "kind": "Microservice", "grp": "Platform",
                   "rules": ["GOD-001", "GOD-002"], "cons": ["CON-001"], "calcs": []}],
    "rows": [["MS-01", "Policy Decision Service (PDP)", "Microservice", "GOD-001", "Rule", "Applies"],
             ["MS-01", "Policy Decision Service (PDP)", "Microservice", "GOD-002", "Rule", "Applies"],
             ["MS-01", "Policy Decision Service (PDP)", "Microservice", "CON-001", "Constraint", "Enforces"]],
    "owner": {},
}


def test_decode_rules_map_round_trip():
    assert decode_rules_map(_encode(SSOT)) == SSOT


class FakeDB:
    def __init__(self, services=None):
        self.services = services or []
        self.put = {}
        self.updates = []

    def select(self, q):
        if "core:service" in q:
            return [{"svc": {"value": s}, "label": {"value": l}, "dom": {"value": d}} for s, l, d in self.services]
        return []

    def put_graph(self, g, ttl):
        self.put[g] = ttl

    def update(self, u):
        self.updates.append(u)


ROADMAP = {
    "start": "2026-11-23",
    "gates": {"G0": {"iri": G_ROADMAP + "gate-g0", "date": "2026-12-21"}, "M3": {"iri": G_ROADMAP + "gate-m3", "date": "2027-04-02"}},
    "deliverables": {
        "IN-P0.3": {"iri": G_ROADMAP + "deliverable-in-p0-3", "id": "IN-P0.3", "title": "Agent base", "package": G_ROADMAP + "package-in-p0",
                    "package_id": "IN-P0", "package_name": "Foundations", "track": G_ROADMAP + "track-in", "track_name": "Inbound services",
                    "gate": "G0", "gate_date": "2026-12-21", "baseline_week": 3, "forecast_week": 5, "status": "in-progress"},
        "04.3": {"iri": G_ROADMAP + "deliverable-04-3", "id": "04.3", "title": "Entitlement filter", "package": None, "package_id": None,
                 "package_name": None, "track": None, "track_name": None, "gate": "M3", "gate_date": "2027-04-02",
                 "baseline_week": 18, "forecast_week": 18, "status": "not-started"},
    },
}


def _sync(tmp_path: Path, approve=True, domains=False):
    cat = CatalogRegistry(tmp_path / "registry")
    cat.create({"name": "decide-access", "group": "ss-common", "type": "microservice", "phase": "Phase 0 · Foundations · G0 21 Dec 2026",
                "deliverables": ["IN-P0.3", "04.3"]})
    cat.create({"name": "search-gateway", "group": "ss-outbound", "type": "microservice", "phase": "Later · outbound serving (after G3)",
                "depends_on": ["decide-access"]})
    s = GraphSync(tmp_path, cat)
    s._write(s.consumers_file, {"consumers": {"MS-01": {"components": ["decide-access"], "match": "close",
                                                         "status": "approved" if approve else "proposed"}}})
    s._write(s.domains_file, {"holons": {"Client Relationship Domain Holon": {"domains": ["domain-pricing"],
                                                                                "status": "approved" if domains else "proposed"}}})
    return s, cat


def test_registry_ttl_links(tmp_path):
    s, cat = _sync(tmp_path)
    ttl = s.registry_ttl(cat.list(), s.consumers()["consumers"], ROADMAP)
    assert f"rm:builtBy <{G_ROADMAP}deliverable-in-p0-3>" in ttl
    assert f"rm:plannedAtGate <{G_ROADMAP}gate-g0>" in ttl
    assert f"skos:closeMatch <{G_SSOT}/MS-01>" in ttl
    assert "rm:componentDependsOn reg:component-decide-access" in ttl
    block = ttl.split("\nreg:component-search-gateway\n")[1].split(" .\n")[0]
    assert "plannedAtGate" not in block           # "Later" has no gate


def test_couplings_ttl(tmp_path):
    s, _ = _sync(tmp_path)
    items = s._ssot_items(SSOT)
    ttl = s.couplings_ttl(SSOT, items)
    assert f"<{G_SSOT}/MS-01> rm:applies <{G_SSOT}/GOD-001> ." in ttl
    assert f"<{G_SSOT}/MS-01> rm:enforces <{G_SSOT}/CON-001> ." in ttl
    assert "rm:bindingTime rm:binding-both" in ttl
    assert "rm:released false" in ttl.split("GOD-002>")[1].split(" .")[0] or "rm:released false" in ttl


def test_slip_flags_components_ssot_and_services(tmp_path):
    s, cat = _sync(tmp_path, approve=True, domains=True)
    items = s._ssot_items(SSOT)
    db = FakeDB(services=[("https://www.insperity.com/resource/domain-pricing/service/rate-management", "Rate management", "domain-pricing")])
    imp = s.compute_impact(cat.list(), ROADMAP, SSOT, items, s.consumers()["consumers"], s.domains()["holons"], {}, s.settings(), db)
    kinds = {(r["kind"], r["target_kind"], r["target"]) for r in imp["records"]}
    assert ("slip", "package", "IN-P0") in kinds
    assert ("slip", "track", "Inbound services") in kinds
    assert ("slip", "component", "decide-access") in kinds
    assert ("slip", "ssot", "GOD-001") in kinds            # run-time rule, enforced by decide-access
    assert ("slip", "ssot", "CON-001") in kinds            # design-time and run-time
    assert ("slip", "ssot", "GOD-002") not in kinds        # design-time only: a slip does not delay it
    assert ("slip", "service", "Rate management") in kinds  # through the approved holon link
    assert imp["slips"] == {"IN-P0.3": 2}


def test_unapproved_links_carry_nothing(tmp_path):
    s, cat = _sync(tmp_path, approve=False, domains=False)
    items = s._ssot_items(SSOT)
    imp = s.compute_impact(cat.list(), ROADMAP, SSOT, items, s.consumers()["consumers"], s.domains()["holons"], {}, s.settings(), FakeDB())
    assert not any(r["target_kind"] in ("ssot", "service") for r in imp["records"])
    assert any(r["target_kind"] == "component" for r in imp["records"])


def test_ssot_change_flags_components_and_deliverables(tmp_path):
    s, cat = _sync(tmp_path)
    items = s._ssot_items(SSOT)
    st = {"item_hashes": {i: ("old" if i == "GOD-001" else it["hash"]) for i, it in items.items()}}
    imp = s.compute_impact(cat.list(), ROADMAP, SSOT, items, s.consumers()["consumers"], s.domains()["holons"], st, s.settings(), FakeDB())
    assert imp["changed_items"] == ["GOD-001"]
    hit = {(r["target_kind"], r["target"]) for r in imp["records"] if r["kind"] == "ssot-change"}
    assert ("component", "decide-access") in hit and ("deliverable", "04.3") in hit
    assert "GOD-001" in st["ssot_changes"]                  # kept for 30 days so the flag survives later runs


def test_unreleased_design_input_flagged(tmp_path):
    s, cat = _sync(tmp_path)
    items = s._ssot_items(SSOT)
    rm = json.loads(json.dumps(ROADMAP))
    rm["start"] = "2020-01-06"                              # every build is due, so readiness is checked
    imp = s.compute_impact(cat.list(), rm, SSOT, items, s.consumers()["consumers"], s.domains()["holons"], {}, s.settings(), FakeDB())
    assert "GOD-002|decide-access|IN-P0.3" in imp["unreleased_keys"]
    assert not any(k.startswith("CON-001") for k in imp["unreleased_keys"])   # released (Register)


def test_news_lines(tmp_path):
    s, _ = _sync(tmp_path)
    news = s._news({"slips": {"IN-P0.3": 2}, "changed_items": ["GOD-001"], "unreleased_keys": ["GOD-002|decide-access|IN-P0.3"]},
                   {"slips": {"IN-P0.3": 1, "01.1": 3}, "unreleased": []})
    assert "IN-P0.3 slipped 2 wk (was 1 wk)" in news["lines"]
    assert "01.1 is back on baseline or done" in news["lines"]
    assert any("GOD-002" in x for x in news["lines"])


def test_registry_deliverables_field(tmp_path):
    cat = CatalogRegistry(tmp_path / "registry")
    e = cat.create({"name": "x-service", "group": "ss-common", "type": "microservice", "deliverables": "IN-P0.3, 04.3"})
    assert e["deliverables"] == ["IN-P0.3", "04.3"]
    events = []
    cat._emit = lambda kind, *a, **k: events.append(kind)
    cat.update(e["id"], {"deliverables": ["IN-P0.3"]})
    assert "entry.links" in events
    with pytest.raises(RegistryError):
        cat.update(e["id"], {"deliverables": ["bad id!"]})


def test_crosswalk_decisions(tmp_path):
    s, _ = _sync(tmp_path)
    c = s.decide_consumer("MS-01", "approve", ["decide-access", "search-gateway"])
    assert c["status"] == "approved" and c["components"] == ["decide-access", "search-gateway"]
    with pytest.raises(ValueError):
        s.decide_consumer("MS-01", "approve", ["no-such-component"])
    h = s.decide_domain("Client Relationship Domain Holon", "reject")
    assert h["status"] == "rejected"


def test_settings_kept_apart_from_fabric_settings(tmp_path):
    s, _ = _sync(tmp_path)
    assert s.settings()["enabled"] is False
    g = s.set_settings({"enabled": True, "url": "http://localhost:7200", "interval": 5})
    assert g["enabled"] and g["interval"] == 10       # clamped to the minimum
    assert json.loads((tmp_path / "registry" / "graphdb.json").read_text())["enabled"] is True
