"""Design intake, the SSOT overlay and the Rules Map loader."""
import json
import threading
import urllib.request
from pathlib import Path

import pytest

from ke_fabric.importer import import_catalog
from ke_fabric.intake import IntakeError, IntakeStore, demo_extractor, normalize_item
from ke_fabric.registry import CatalogRegistry
from ke_fabric.ssot import END, START, Workbench, WorkbenchError, install_loader, parse_rules_map, strip_loader

RULES_MAP = """<!DOCTYPE html><html><body><script>
const DATA = %s;
</script>
<script>(function(){ document.title = DATA.rules.length; })();</script></body></html>"""


def tiny_map(folder: Path) -> Path:
    data = {"rules": [{"id": "GOV-001", "name": "Existing rule", "fn": [], "st": "Register"}],
            "std": [], "annexa": [], "cons": [], "calcs": [], "econs": [], "ecalcs": [],
            "consumers": [{"id": "MS-01", "name": "x", "kind": "Microservice", "grp": "Platform"}],
            "rows": [], "owner": {}, "editorUrl": "ssot-editor.html"}
    (folder / "tools").mkdir(parents=True)
    (folder / "tools" / "ssot-rules-map.html").write_text(RULES_MAP % json.dumps(data), encoding="utf-8")
    return folder


def store(tmp_path, entries=()):
    cat = CatalogRegistry(tmp_path / "registry")
    for e in entries:
        cat.create(e)
    return IntakeStore(tmp_path / "intake", cat), cat


def run_demo(st):
    xid = st.begin({"id": "doc", "title": "Outbound — Design"}, 1, "d.md", "demo")
    st.finish(xid, demo_extractor(title="Outbound — Design"))
    return xid


def test_normalize_keeps_kind_fields_only():
    d = normalize_item({"kind": "rule", "name": "R", "logic": "x", "inputs": "dropped", "functions": ["ctl", "zzz"],
                        "related": "A-01; B-02", "stage": "weird"})
    assert "inputs" not in d and d["functions"] == ["CTL"] and d["related"] == ["A-01", "B-02"]
    assert d["stage"] == "common" and d["key"]
    with pytest.raises(IntakeError):
        normalize_item({"kind": "widget", "name": "x"})


def test_approve_links_existing_component_and_builds_overlay(tmp_path):
    st, cat = store(tmp_path, [{"name": "record-answer", "group": "ss-outbound", "type": "microservice"}])
    xid = run_demo(st)
    x = st.get(xid)
    ms = next(i for i in x["items"] if i["data"]["kind"] == "microservice")
    assert ms["match"]["id"] == "record-answer"
    r = st.approve_all(xid)
    assert r["approved"] == 5 and not r["failed"]
    assert len([e for e in cat.list() if e["name"] == "record-answer"]) == 1      # linked, not duplicated
    assert any(e["type"] == "calculation" for e in cat.list())                      # calc became an entry
    ov = st.overlay()
    assert [r["id"] for r in ov["rules"]] == ["DEMO-01"]
    assert ov["econs"][0]["id"].startswith("CON-") and ov["ecalcs"][0]["id"].startswith("CALC-")
    modes = {(r[1], r[5]) for r in ov["rows"]}
    assert ("record-answer", "Computes") in modes and ("demo-review-agent", "Applies") in modes
    calc = ov["ecalcs"][0]["id"]
    assert ov["owner"][calc] in {c["id"] for c in ov["consumers"]}
    # the build specification of the linked entry lists its SSOT items
    cat.ssot_lookup = st.ssot_for_entry
    assert "DEMO-01" in cat.spec_text(cat.get("record-answer"))


def test_reject_reopen_and_edit(tmp_path):
    st, _ = store(tmp_path)
    xid = run_demo(st)
    it = st.get(xid)["items"][0]
    st.edit(xid, it["iid"], {"name": "Renamed rule"})
    assert st.get(xid)["items"][0]["data"]["name"] == "Renamed rule"
    st.approve(xid, it["iid"])
    assert st.overlay()["rules"]
    with pytest.raises(IntakeError):
        st.edit(xid, it["iid"], {"name": "x"})
    st.reopen(xid, it["iid"])
    assert not st.overlay()["rules"]
    st.reject(xid, it["iid"])
    assert st.get(xid)["items"][0]["status"] == "rejected"


def test_second_document_links_by_ref_and_name(tmp_path):
    st, cat = store(tmp_path)
    a = run_demo(st)
    st.approve_all(a)
    b = st.begin({"id": "doc2", "title": "Again"}, 1, "e.md", "demo")
    st.finish(b, {"items": [
        {"key": "x", "kind": "rule", "ref": "DEMO-01", "name": "Outbound: tenant tag on every result", "stage": "common",
         "description": "dup"},
        {"key": "m", "kind": "microservice", "name": "record-answer", "stage": "outbound", "description": "again",
         "ssot_refs": ["DEMO-01"]}]})
    st.approve_all(b)
    ov = st.overlay()
    assert len(ov["rules"]) == 1                                   # the duplicate linked, not added
    assert sum(1 for e in cat.list() if e["name"] == "record-answer") == 1


def test_loader_is_idempotent_and_removable(tmp_path):
    html = (tiny_map(tmp_path) / "tools" / "ssot-rules-map.html").read_text()
    once = install_loader(html)
    assert once.count(START) == 1 and install_loader(once) == once
    assert strip_loader(once) == html
    parse_rules_map(once)                                          # data still parses
    with pytest.raises(WorkbenchError):
        parse_rules_map("<html></html>")


def test_publish_writes_overlay_and_keeps_backup(tmp_path):
    wb_dir = tiny_map(tmp_path / "wb")
    st, _ = store(tmp_path, [{"name": "record-answer", "group": "ss-outbound", "type": "microservice"}])
    st.approve_all(run_demo(st))
    wb = Workbench(wb_dir)
    out = wb.publish(st.overlay())
    assert out["loader_installed_now"] and out["published"]["rules"] == 1
    js = (wb_dir / "tools" / "ssot-preload.js").read_text()
    assert js.startswith("/*") and "window.SSOT_PRELOAD" in js and "</script" not in js
    assert (wb_dir / "tools" / "ssot-rules-map.html.pre-ke-vt").read_text().count(START) == 0
    assert wb.publish(st.overlay())["loader_installed_now"] is False
    assert wb.uninstall() and END not in wb.page.read_text()


def test_seeded_design_extractions(tmp_path):
    from ke_fabric.seed.design_intake_2026_12 import BREAKER, OUTBOUND, PROCESSING, ssot_catalog
    from ke_fabric.seed.semantic_services import ENTRIES

    cat_items = ssot_catalog()["items"]
    kinds = [i["kind"] for i in cat_items]
    assert kinds.count("rule") == 30 and kinds.count("constraint") == 19 and kinds.count("calculation") == 11 + 73
    import_catalog(tmp_path, ENTRIES)
    st, cat = store(tmp_path)
    ids = []
    for n, ext in enumerate([ssot_catalog(), OUTBOUND, PROCESSING, BREAKER]):
        xid = st.begin({"id": f"d{n}", "title": f"Doc {n}"}, 1, "f.pdf", "seed")
        st.finish(xid, ext)
        ids.append(xid)
    for xid in ids:
        assert not st.approve_all(xid)["failed"]
    ov = st.overlay()
    assert len(ov["rules"]) > 30 and len(ov["consumers"]) > 20 and len(ov["rows"]) > 100
    assert sum(1 for e in cat.list() if e["name"] == "decision-api") == 1     # both designs name it once
    dec = next(c for c in ov["consumers"] if c["name"] == "decide-access")
    assert any(r[0] == dec["id"] and r[5] == "Computes" for r in ov["rows"])


def test_web_routes(tmp_path):
    from ke_fabric.web.server import serve

    wb_dir = tiny_map(tmp_path / "wb")
    home = tmp_path / "home"
    home.mkdir()
    httpd = serve(home, port=0, demo=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/api/"

    def call(method, path, body=None):
        req = urllib.request.Request(base + path, method=method, data=json.dumps(body or {}).encode() if method != "GET" else None,
                                     headers={"X-KE-VT": "1", "Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())

    try:
        doc = httpd.app.library.list()[0]
        xid = call("POST", "intake", {"doc_id": doc["id"], "wait": True})["extraction_id"]
        assert call("GET", f"intake/{xid}")["status"] == "done"
        assert call("POST", f"intake/{xid}/approve-all")["approved"] == 5
        assert call("GET", "intake")["overlay"]["rules"] == 1
        assert call("PUT", "ssot/workbench", {"folder": str(wb_dir)})["status"]["loader_installed"] is False
        assert call("POST", "ssot/publish")["published"]["rules"] == 1
        with pytest.raises(urllib.error.HTTPError):
            call("PUT", "ssot/workbench", {"folder": str(tmp_path)})       # no Rules Map there
    finally:
        httpd.shutdown()


# ---------------------------------------------------------------- crosswalk
TTL_LAWS = """@prefix pes: <https://enablingvalue.com/ontology/peo-es#> .
@prefix esd: <https://enablingvalue.com/ontology/peo-es/data#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
esd:US a owl:NamedIndividual , pes:FederalJurisdiction ; rdfs:label "United States"@en ; pes:shortName "US" .
esd:Chicago a pes:MunicipalJurisdiction ; rdfs:label "Chicago, IL"@en ; pes:withinJurisdiction esd:US .
esd:FLSA a owl:NamedIndividual , pes:Statute ; rdfs:label "Fair Labor Standards Act"@en ; pes:shortName "FLSA" ;
    pes:citation "29 U.S.C. § 201 et seq." ; pes:appliesIn esd:US ; pes:minEmployees 1 ; pes:legalStatus pes:InForce .
esd:CHI_FWW a pes:Ordinance ; rdfs:label "Chicago Fair Workweek Ordinance"@en ; pes:appliesIn esd:Chicago ;
    pes:minEmployees 100 ; pes:legalStatus pes:InForce ; pes:lastVerified "2026-09-30"^^xsd:date ;
    pes:verifiedAgainst "https://example.org/x"^^xsd:anyURI .
esd:Req_AdvanceSchedule a pes:Requirement ; rdfs:label "Give schedules in advance"@en ; pes:establishedBy esd:CHI_FWW .
"""


def tiny_rules_map():
    return {"rules": [{"id": "PAY-008", "name": "Weekly overtime", "dom": "Payroll", "src": "FLSA (federal)", "jur": "Federal",
                       "logic": "1.5x over 40", "notes": "", "doc": "", "sub": "", "trig": ""},
                      {"id": "PAY-009", "name": "Predictive scheduling", "dom": "Payroll", "src": "Local ordinances",
                       "jur": "Local", "logic": "Fair Workweek notice", "notes": "", "doc": "", "sub": "", "trig": ""},
                      {"id": "GOV-001", "name": "Internal rule", "dom": "Gov", "src": "Internal", "jur": "N/A",
                       "logic": "", "notes": "", "doc": "", "sub": "", "trig": ""}],
            "econs": [], "ecalcs": [],
            "std": [["S50", "Federal and state wage, tax and leave laws (FLSA, SUTA, PFML, PSL)", "Law · employment",
                     "Statutes", "Wage rules", "PAY-008"],
                    ["S12", "ISO/IEC 42001:2023 (AIMS)", "AI management", "Standard", "AIMS", ""]]}


def test_turtle_reader():
    from ke_fabric import turtle as T
    t = T.parse(TTL_LAWS)
    ix = T.index(t)
    flsa = ix["https://enablingvalue.com/ontology/peo-es/data#FLSA"]
    assert T.text(flsa["http://www.w3.org/2000/01/rdf-schema#label"]) == "Fair Labor Standards Act"
    assert ("lit", "1", None, "http://www.w3.org/2001/XMLSchema#integer") in flsa["https://enablingvalue.com/ontology/peo-es#minEmployees"]


def test_crosswalk_build_decide_and_publish(tmp_path):
    from ke_fabric.crosswalk import Crosswalk, CrosswalkError

    cw = Crosswalk(tmp_path / "xw")
    s = cw.build({"peo-standards.ttl": TTL_LAWS}, tiny_rules_map())
    links = {l["id"]: l for l in cw.view()["link_list"]}
    assert links["PAY-008|S50"]["status"] == "existing"            # the Rules Map's own link is kept
    assert links["PAY-008|FLSA"]["status"] == "pending"            # named in the rule's source
    assert "PAY-008|S50" in links and not any(k.startswith("PAY-008|S50") and v["status"] == "pending" for k, v in links.items())
    assert links["PAY-009|CHI_FWW"]["relation"] == "implements"    # curated (Req: advance schedule)
    a = cw.authority("CHI_FWW")
    assert a["level"] == "Municipal" and a["part_of"] == "S50" and a["requirements"] == ["Give schedules in advance"]
    assert s["links"]["existing"] == 1
    with pytest.raises(CrosswalkError):
        cw.decide("PAY-008|S50", "reject")
    cw.decide("PAY-008|FLSA", "approve")
    cw.decide("PAY-009|CHI_FWW", "reject")
    cw.build({"peo-standards.ttl": TTL_LAWS}, tiny_rules_map())   # decisions survive a rebuild
    links = {l["id"]: l for l in cw.view()["link_list"]}
    assert links["PAY-008|FLSA"]["status"] == "approved" and links["PAY-009|CHI_FWW"]["status"] == "rejected"
    c = cw.contribution()
    rows = {r[0]: r for r in c["std"]}
    assert rows["XW-FLSA"][5] == "PAY-008" and rows["XW-FLSA"][2] == "Law · Federal"
    assert "Verified 2026-09-30" in rows["XW-CHI-FWW"][4] and "Detail of S50" in rows["XW-CHI-FWW"][4]
    assert "XW-IEEE-7003" in rows and "S50" not in rows               # existing rows are not repeated
    assert "ssot:PAY-008 xw:implements <https://enablingvalue.com/ontology/peo-es/data#FLSA>" in cw.turtle()
    # the loader adds the rows and the links to the page's own Standards list
    wb_dir = tiny_map(tmp_path / "wb")
    from ke_fabric.ssot import empty_overlay
    out = Workbench(wb_dir).publish({**empty_overlay(), **c})
    assert out["published"]["standards"] == len(c["std"])
    js = (wb_dir / "tools" / "ssot-rules-map.html").read_text()
    assert "stdLinks" in js and "data-version=\"2\"" in js


def test_install_tool_in_workbench_registry(tmp_path):
    wb_dir = tiny_map(tmp_path / "wb")
    (wb_dir / "assets").mkdir()
    (wb_dir / "assets" / "ke-registry.js").write_text("""window.KE_REGISTRY = { groups: [
    { id: 'rules', label: 'Rules & logic', tools: [
        { id: 'ssot-rules-map', code: 'RS', file: 'tools/ssot-rules-map.html', title: 'Map', functions: ['A'], std: ['3.5'] },
        { id: 'ssot-editor', code: 'SE', file: 'tools/ssot-editor.html', title: 'Editor', functions: [], std: [] }
    ] } ] };""")
    wb = Workbench(wb_dir)
    r = wb.install_tool(tool_id="peo-map", code="PM", filename="peo-map.html", content=b"<html></html>", title="PEO's map",
                        desc="d", group="rules", after="ssot-rules-map")
    assert r["registered"] and (wb_dir / "tools" / "peo-map.html").exists()
    text = (wb_dir / "assets" / "ke-registry.js").read_text()
    assert text.index("ssot-rules-map") < text.index("peo-map") < text.index("ssot-editor")
    assert "title: 'PEO\\'s map'" in text
    assert wb.install_tool(tool_id="peo-map", code="PM", filename="peo-map.html", content=b"x", title="t", desc="d",
                           group="rules")["registered"] is False
    assert wb.status()["tools"]["peo-standards-compliance-map"] is False
