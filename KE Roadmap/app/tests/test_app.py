"""Tests for the KE Roadmap app against a mock GraphDB, on a temporary copy of the repository's inputs.

    cd "KE Roadmap/app" && python3 -m pytest -q tests        (needs: pip3 install pytest rdflib)
Nothing here touches the real repository's state or a real GraphDB.
"""
import json
import shutil
import sys
import urllib.request
from datetime import date
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]
sys.path.insert(0, str(APP))
sys.path.insert(0, str(APP / "tests"))

from mock_graphdb import MockGraphDB  # noqa: E402
from ke_roadmap import model, schedule  # noqa: E402

INPUTS = ["KE Roadmap/MVP1/data.json", "KE Roadmap/MVP1/MVP1_Tracker_offline.html",
          "KE Roadmap/MVP2/PLM Lifecycle Dashboard · SKL Semantic Services Baseline.html",
          "KE Roadmap/Semantic Architecture Roadmap.html", "KE Semantic Services/registry/catalog.json"]

SA_DOC = """# Widget Insights Solution Architecture

| Service | Does |
|---|---|
| resolve-persona | Reused from the registry |
| submit-turn | Runs a turn |
| score-widget | Scores a widget |

The `grounding-agent` checks every claim. A new taxonomy-core-widget holds the widget types; the fan-out is end-to-end.
"""


@pytest.fixture()
def env(tmp_path):
    root = tmp_path / "repo"
    for rel in INPUTS:
        src = REPO / rel
        if src.exists():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, root / rel)
    for d in ("KE Roadmap/build", "KE Roadmap/graphs"):
        shutil.copytree(REPO / d, root / d, ignore=shutil.ignore_patterns("*.ttl" if d.endswith("graphs") else "__pycache__"))
    for f in (REPO / "KE Roadmap/graphs").glob("*additions.ttl"):
        shutil.copy2(f, root / "KE Roadmap/graphs" / f.name)
    shutil.copy2(REPO / "KE Roadmap/graphs/shapes-delivery-roadmap.ttl", root / "KE Roadmap/graphs/")
    app_dir = root / "KE Roadmap/app"
    shutil.copytree(APP, app_dir, ignore=shutil.ignore_patterns("state", "settings.json", "__pycache__"))
    (root / "KE Roadmap/Widget Insights").mkdir(parents=True)
    (root / "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).md").write_text(SA_DOC)
    (root / "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).pdf").write_bytes(b"%PDF-1.4\n%%EOF\n")
    (root / "KE Roadmap/Widget Insights/Notes on the Solution Architecture.md").write_text("not a PDF")
    m = MockGraphDB()
    (app_dir / "settings.json").write_text(json.dumps({"graphdb": {"url": m.url, "repository": "value-kb", "enabled": True}}))
    from ke_roadmap.server import App
    yield App(app_dir), m, root
    m.stop()


def test_seed_round_trips_through_graphdb(env):
    app, m, root = env
    assert app.store.source == "seed"
    assert set(app.store.programs) == {"mvp1", "skl-services-baseline"}
    shutil.rmtree(app.store.state)
    from ke_roadmap.server import App
    again = App(app.store.app_dir)
    assert again.store.source == "graphdb"
    for pid, d in app.store.programs.items():
        e = again.store.programs[pid]
        clean = lambda xs: [{k: v for k, v in x.items() if v not in (None, "", [])} for x in xs]
        for k in ("deliverables", "register", "gates", "tracks", "packages", "components", "pauses"):
            assert clean(d[k]) == clean(e[k]), (pid, k)
    assert app.store.links == again.store.links


def test_vocabulary_installed_once(env):
    app, m, root = env
    db = app.store.db()
    assert app.store.ensure_vocabulary(db) == []          # already loaded at first start
    rows = db.select(f"SELECT ?p WHERE {{ GRAPH <{model.RM}> {{ <{model.RM}component-request> ?p ?o }} }}")
    assert rows


def test_program_graphs_are_insulated(env):
    app, m, root = env
    res = app.store.export()
    assert not res["errors"]
    for pid in app.store.programs:
        ttl = (root / "KE Roadmap/graphs" / f"{model.slug(pid)}.ttl").read_text()
        for other, d in app.store.programs.items():
            if other != pid:
                assert d["graph"] not in ttl


def test_baseline_plan_matches_dashboard(env):
    app, m, root = env
    r = app.roadmap(today="2026-12-17")
    base = next(p for p in r["programs"] if p["id"] == "skl-services-baseline")
    assert {g["id"]: g["planned"] for g in base["gates"]} == {"G0": "2026-12-21", "G1": "2027-03-08", "G2": "2027-05-03", "G3": "2027-05-24"}


def test_queue_holds_a_program_until_its_prerequisite_gate(env):
    app, m, root = env
    app.set_queue("mvp1", {"requestedStart": "2027-01-04", "prerequisites": ["skl-services-baseline:gate:G0"]})
    r = app.roadmap(today="2026-12-17")
    mv = next(p for p in r["programs"] if p["id"] == "mvp1")
    assert mv["effectiveStart"] == "2027-01-04"                # G0 (21 Dec) passes first: not held
    app.set_queue("mvp1", {"prerequisites": ["skl-services-baseline:gate:G1"]})
    r = app.roadmap(today="2026-12-17")
    mv = next(p for p in r["programs"] if p["id"] == "mvp1")
    assert mv["effectiveStart"] == "2027-03-15"                # Monday after G1 (8 Mar)
    assert any(c["type"] == "held" for c in r["conflicts"])
    assert r["order"].index("skl-services-baseline") < r["order"].index("mvp1")


def test_cross_program_slack_follows_the_start(env):
    app, m, root = env
    app.set_queue("mvp1", {"requestedStart": "2026-12-01"})
    r = app.roadmap(today="2026-12-17")
    d3 = next(l for l in r["links"] if l["from"] == "mvp1:item:D3")
    assert d3["slackDays"] == -4 and any(c.get("link") == d3["id"] for c in r["conflicts"])


def test_tracker_records_and_forecast_change(env):
    app, m, root = env
    rec = app.records("mvp1")["deliverables/03.3"]
    rec.update(fcst=7, status="at-risk", reasons=["D5"], reasonNote="late", updatedBy="tester")
    assert app.put_record("mvp1", "deliverables/03.3", rec)["published"]
    app.add_slip("mvp1", {"del": "03.3", "from": 5, "to": 7, "base": 5, "reasons": ["D5"], "note": "late", "by": "tester"})
    nt = app.store.db().get_graph(model.graph_iri("mvp1"))
    back = model.from_ntriples(nt, model.graph_iri("mvp1"))
    x = next(d for d in back["deliverables"] if d["id"] == "03.3")
    assert (x["fcst"], x["status"], x["reasons"]) == (7, "at-risk", ["D5"])
    assert back["log"][0]["del"] == "03.3" and back["log"][0]["to"] == 7


def test_intake_proposes_and_creates_a_queued_program(env):
    app, m, root = env
    from ke_roadmap import intake
    assert [c["path"] for c in intake.candidates(root)] == ["KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).pdf"]
    with pytest.raises(ValueError):
        app.extract({"path": "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).md"})
    with pytest.raises(ValueError):
        app.extract({"upload": {"name": "notes.md", "data": ""}})
    res = app.extract({"path": "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).pdf"})
    reuse = {c["id"] for c in res["reuse"]}
    new = {c["id"] for c in res["new"]}
    assets = {c["id"] for c in res["skl"]}
    assert {"resolve-persona", "grounding-agent"} <= reuse
    assert {"submit-turn", "score-widget"} <= new and "end-to-end" not in new and "fan-out" not in new
    assert "taxonomy-core-widget" in assets
    assert res["suggest"]["folder"] == "Widget Insights"
    comps = res["reuse"] + res["skl"] + [dict(c, status="approved") for c in res["new"]]
    out = app.create({"name": "Widget Insights", "id": "widget", "folder": "Widget Insights", "components": comps,
                      "path": "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).pdf",
                      "prerequisites": ["mvp1:gate:M-G4"]})
    assert out["published"]
    d = app.store.programs["widget"]
    assert d["queueStatus"] == "queued" and d["start"] is None
    r = app.roadmap(today="2026-12-17")
    w = next(p for p in r["programs"] if p["id"] == "widget")
    mvp1 = next(p for p in r["programs"] if p["id"] == "mvp1")
    m4 = next(g["forecast"] for g in mvp1["gates"] if g["id"] == "M-G4")
    assert w["effectiveStart"] == schedule.next_monday(date.fromisoformat(m4)).isoformat()
    req = [c for c in d["components"] if c["source"] == "new"]
    assert req and all(c["status"] == "approved" for c in req)
    assert "rm:component-request" in model.to_turtle(d)


def test_writes_need_the_header(env):
    app, m, root = env
    import threading
    from http.server import ThreadingHTTPServer
    from ke_roadmap.server import make_handler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(app))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/api/export"
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(urllib.request.Request(url, data=b"{}", method="POST"))
    assert e.value.code == 403
    ok = urllib.request.urlopen(urllib.request.Request(url, data=b"{}", method="POST", headers={"X-KE-RM": "1"}))
    assert ok.status == 200
    srv.shutdown()


def test_registry_components_link_by_deliverable_and_gate_date(env):
    app, m, root = env
    base = {c["id"]: c for c in app.store.programs["skl-services-baseline"]["components"]}
    mv = {c["id"]: c for c in app.store.programs["mvp1"]["components"]}
    assert len(base) == 64 and {c["gate"] for c in base.values()} == {"G0", "G1", "G2", "G3"}
    assert base["schema-registry"]["gate"] == "G0"
    assert "holon-runtime" in mv and mv["holon-runtime"]["gate"] == "M-G3"
    assert {"receive-request", "grounding-agent", "resolve-persona"} <= set(mv)
    assert "receive-request" in next(d for d in app.store.programs["mvp1"]["deliverables"] if d["id"] == "03.3")["components"]
    assert app.sync_components("mvp1")["added"] == []                     # idempotent
    left = {c["id"] for c in app.unassigned_components()}
    assert "promote-feedback" in left and "search-gateway" in left       # Phase 4 and Later: no program yet


def _graphs(m):
    return {str(g.identifier) for g in m.ds.graphs() if len(g)}


def test_remove_drops_graph_links_and_exports_then_restore(env):
    app, m, root = env
    app.store.export()
    g = app.store.programs["mvp1"]["graph"]
    assert g in _graphs(m) and (root / "KE Roadmap/graphs/mvp1.ttl").exists()
    n_links = len(app.store.links)
    r = app.remove_program("mvp1")
    assert r["graphDropped"] and r["linksRemoved"] > 0 and "graphs/mvp1.ttl" in r["filesDeleted"]
    assert "mvp1" not in app.store.programs and g not in _graphs(m)
    assert not any(app.store.link_touches(l, "mvp1") for l in app.store.links)
    assert not (root / "KE Roadmap/graphs/mvp1.ttl").exists() and (root / "KE Roadmap/MVP1/data.json").exists()
    from ke_roadmap.server import App
    assert "mvp1" not in App(app.store.app_dir).store.programs          # GraphDB and cache agree after a restart
    app.roadmap(today="2026-12-17")                                     # the portfolio still harmonizes
    b = app.store.removed()[0]
    assert b["id"] == "mvp1" and b["why"] == "removed"
    app.store.restore(b["file"])
    assert "mvp1" in app.store.programs and g in _graphs(m) and len(app.store.links) == n_links


def test_remove_while_graphdb_is_down_drops_the_graph_later(env):
    app, m, root = env
    g = app.store.programs["mvp1"]["graph"]
    app.store.save_settings({"url": "http://127.0.0.1:9", "enabled": True})
    r = app.remove_program("mvp1")
    assert not r["graphDropped"] and g in app.store._drops()
    app.store.save_settings({"url": m.url})
    from ke_roadmap.server import App
    again = App(app.store.app_dir)
    assert "mvp1" not in again.store.programs and g not in _graphs(m) and not again.store._drops()


def test_reload_seeded_program_keeps_progress(env):
    app, m, root = env
    d = app.store.programs["mvp1"]
    x = d["deliverables"][0]
    x.update(status="in-progress", pct=40, evidence="draft catalog")
    d["queuePriority"] = 7
    d["deliverables"].append(dict(x, id="99.9", title="Added by hand"))
    app.store.save("mvp1")
    r = app.reload_program("mvp1", {"keepProgress": True})
    d = app.store.programs["mvp1"]
    y = next(v for v in d["deliverables"] if v["id"] == x["id"])
    assert (y["status"], y["pct"], y["evidence"]) == ("in-progress", 40, "draft catalog") and d["queuePriority"] == 7
    assert r["progressLost"] == ["99.9"] and not any(v["id"] == "99.9" for v in d["deliverables"])
    assert len(d["deliverables"]) == 48 and r["backup"].endswith("reloaded.json")
    r = app.reload_program("mvp1", {"keepProgress": False})
    assert next(v for v in app.store.programs["mvp1"]["deliverables"] if v["id"] == x["id"])["status"] == "not-started"
    assert {l["id"] for l in app.store.links} and len({(l["kind"], l["from"], l.get("to")) for l in app.store.links}) == len(app.store.links)


def test_reload_and_replace_an_intake_program(env):
    app, m, root = env
    pdf = "KE Roadmap/Widget Insights/Solution Architecture (Widget Insights).pdf"
    res = app.extract({"path": pdf})
    comps = res["reuse"] + res["skl"] + [dict(c, status="approved") for c in res["new"]]
    app.create({"name": "Widget Insights", "id": "widget", "folder": "Widget Insights", "components": comps, "path": pdf,
                "prerequisites": ["mvp1:gate:M-G4"]})
    d = app.store.programs["widget"]
    next(c for c in d["components"] if c["id"] == "submit-turn")["status"] = "rejected"
    d["deliverables"][0]["status"] = "done"
    app.store.save("widget")
    r = app.reload_program("widget", {})
    d = app.store.programs["widget"]
    assert d["deliverables"][0]["status"] == "done"
    assert next(c for c in d["components"] if c["id"] == "submit-turn")["status"] == "rejected"
    assert any(l["kind"] == "starts-after" and l["from"] == "widget:programme" for l in app.store.links)
    with pytest.raises(ValueError):
        app.create({"name": "Widget Insights", "id": "widget", "folder": "Widget Insights", "components": comps, "path": pdf})
    out = app.create({"name": "Widget Insights", "id": "widget", "folder": "Widget Insights", "components": comps, "path": pdf,
                      "prerequisites": ["mvp1:gate:M-G4"], "replace": True})
    assert out["replaced"] and out["published"]
    assert sum(1 for l in app.store.links if l["kind"] == "starts-after" and l["from"] == "widget:programme") == 1
    (root / pdf).unlink()
    (root / pdf).with_suffix(".md").unlink()
    with pytest.raises(ValueError):
        app.reload_program("widget", {})


def test_intake_builds_from_the_documents_delivery_plan(env):
    app, m, root = env
    from ke_roadmap import intake
    f = root / "KE Roadmap/Inbound Semantic Services"
    f.mkdir(parents=True)
    (f / "Solution Architecture (Inbound Semantic Services).md").write_text((APP / "tests/fixtures/plan-inbound.md").read_text())
    (f / "Solution Architecture (Inbound Semantic Services).pdf").write_bytes(b"%PDF-1.4\n%%EOF\n")
    pdf = "KE Roadmap/Inbound Semantic Services/Solution Architecture (Inbound Semantic Services).pdf"
    res = app.extract({"path": pdf})
    assert res["plan"]["deliverables"] == 28 and res["suggest"]["id"] == "inbound-semantic-services"
    assert all(c["status"] == "proposed" for c in res["reuse"] if c["id"] not in res["plan"]["components"])
    out = app.create({"name": res["suggest"]["name"], "id": res["suggest"]["id"], "folder": res["suggest"]["folder"], "path": pdf,
                      "components": res["reuse"] + res["skl"] + res["new"]})
    d = app.store.programs[out["id"]]
    assert d["start"] == "2026-11-23" and d["queuePriority"] == 15 and d["pauses"] == [{"from": "2026-12-21", "to": "2027-01-03"}]
    assert {c["id"] for c in d["components"] if c["status"] == "approved"} >= {"screen-asset", "inbound-orchestration-agent"}
    r = app.roadmap(today="2026-12-17")
    p = next(x for x in r["programs"] if x["id"] == out["id"])
    gates = {g["id"]: g["forecast"] for g in p["gates"]}
    assert gates["G1"] == "2027-03-05" and gates["G3"] == "2027-05-21"
    kinds = {(l["kind"], l["to"]) for l in app.store.links if l["from"].startswith(out["id"])}
    assert ("same-gate", "skl-services-baseline:gate:G1") in kinds and ("same-work", "mvp1:deliverable:03.3") in kinds
    d["deliverables"][0]["status"] = "done"
    app.store.save(out["id"])
    n = len(app.store.links)
    app.reload_program(out["id"], {})
    assert app.store.programs[out["id"]]["deliverables"][0]["status"] == "done" and len(app.store.links) == n
    assert intake.parse_plan("# no plan here\n\n| a | b |\n|---|---|\n| 1 | 2 |") is None
