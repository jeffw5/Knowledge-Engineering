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
