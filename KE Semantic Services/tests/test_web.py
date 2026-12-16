"""Web interface API, run with the scripted demo agent (no API calls)."""
from __future__ import annotations

import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ke_fabric.history import ChangeLog
from ke_fabric.registry import AgentRegistry, CatalogRegistry, RegistryError
from ke_fabric.web.demo import DemoAgent
from ke_fabric.web.server import serve


@pytest.fixture()
def server(tmp_path):
    httpd = serve(tmp_path, port=0, runner_factory=lambda s, m: DemoAgent(delay=0.05), demo=True)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    yield base, httpd.app, tmp_path
    httpd.shutdown()
    httpd.server_close()


def call(base, method, path, body=None, headers=None):
    h = {"Content-Type": "application/json", "X-KE-VT": "1"} if method != "GET" else {}
    h.update(headers or {})
    req = urllib.request.Request(base + path, method=method, headers=h,
                                 data=json.dumps(body or {}).encode() if method != "GET" else None)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            ctype = r.headers.get("Content-Type", "")
            raw = r.read()
            return r.status, (json.loads(raw) if "json" in ctype else raw)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def wait_done(base, run_id, timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        _, d = call(base, "GET", f"api/runs/{run_id}")
        if d["summary"]["status"] != "running":
            return d
        time.sleep(0.1)
    raise AssertionError("run did not finish")


def test_pages_and_assets_served(server):
    base, _, _ = server
    for path in ("", "tools/overview.html", "tools/run-console.html", "tools/ops-dashboard.html",
                 "tools/agent-registry.html", "tools/fabric-reference.html", "assets/ke-theme.css",
                 "assets/ke-bridge.js", "assets/vt-shell.js"):
        status, _ = call(base, "GET", path)
        assert status == 200, path
    assert call(base, "GET", "../ke_fabric/registry.py")[0] == 404
    assert call(base, "GET", "tools/../../server.py")[0] == 404


def test_writes_need_header_and_same_origin(server):
    base, _, _ = server
    req = urllib.request.Request(base + "api/settings", method="PUT", data=b"{}",
                                 headers={"Content-Type": "application/json"})
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req)
    assert e.value.code == 403
    status, _ = call(base, "PUT", "api/settings", {"max_steps": 12}, {"Origin": "https://evil.example"})
    assert status == 403
    status, s = call(base, "PUT", "api/settings", {"max_steps": 12})
    assert status == 200 and s["max_steps"] == 12
    assert call(base, "PUT", "api/settings", {"max_steps": 1})[0] == 400


def test_run_from_browser_then_save_to_new_entry(server):
    base, app, home = server
    status, r = call(base, "POST", "api/runs", {"request": "Build an alternate-label lookup service",
                                                "files": [{"file_path": "vocab/hr.ttl", "content": "@prefix x: <y> .", "language": "turtle"}]})
    assert status == 201
    d = wait_done(base, r["run_id"])
    assert d["summary"]["status"] == "approved"
    assert d["summary"]["revisions"] == 1                      # demo agent revises once
    assert d["meta"]["launched_from"] == "web"
    assert d["meta"]["prompt_versions"] == {"ROUTER_AGENT": 1, "BUILDER_AGENT": 1, "TESTER_AGENT": 1, "MAINTENANCE_AGENT": 1}
    assert "vocab/hr.ttl" in [a["file_path"] for a in d["artifacts"]]
    status, e = call(base, "POST", "api/components", {"run_id": r["run_id"], "name": "Alt Label Lookup",
                                                      "group": "ss-processing", "type": "microservice"})
    assert status == 201 and e["current_version"] == 1 and e["status"] == "approved"
    assert (home / "registry" / "catalog" / e["id"] / "v1" / "DEMO_OUTPUT.md").exists()
    # the same run cannot be saved twice
    assert call(base, "POST", f"api/components/{e['id']}/versions", {"run_id": r["run_id"]})[0] == 400


def test_planned_entry_build_links_run_and_passes_dependencies(server):
    base, app, _ = server
    _, dep = call(base, "POST", "api/components", {"name": "Lineage Service", "group": "ss-common", "type": "microservice"})
    assert dep["status"] == "planned" and dep["current_version"] is None
    # dependency gets a build first
    _, r0 = call(base, "POST", f"api/components/{dep['id']}/run", {"mode": "build"})
    wait_done(base, r0["run_id"])
    call(base, "POST", f"api/components/{dep['id']}/versions", {"run_id": r0["run_id"]})
    _, agent = call(base, "POST", "api/components", {
        "name": "Intake Agent", "group": "ss-inbound", "type": "agent", "description": "Classify records",
        "guardrails": "- never drop a record", "system_prompt": "You are the Intake Agent.", "depends_on": [dep["id"]]})
    assert call(base, "POST", f"api/components/{agent['id']}/run", {"mode": "retest"})[0] == 400  # nothing built yet
    _, r = call(base, "POST", f"api/components/{agent['id']}/run", {"mode": "build"})
    d = wait_done(base, r["run_id"])
    first = d["timeline"][0]
    assert d["meta"]["component_id"] == agent["id"] and d["meta"]["purpose"] == "build"
    assert any(f.startswith(f"{dep['id']}/") for f in d["meta"]["context_files"])
    _, detail = call(base, "GET", f"api/components/{agent['id']}")
    assert r["run_id"] in [x["run_id"] for x in detail["run_history"]]
    assert detail["dependencies"][0]["id"] == dep["id"]
    _, depd = call(base, "GET", f"api/components/{dep['id']}")
    assert depd["dependents"][0]["id"] == agent["id"]
    assert first["agent"] == "USER"


def test_unknown_dependency_and_bad_group_rejected(server):
    base, _, _ = server
    assert call(base, "POST", "api/components", {"name": "X", "depends_on": ["nope"]})[0] == 400
    assert call(base, "POST", "api/components", {"name": "X", "group": "ss-elsewhere"})[0] == 400


def test_prompt_versions_guardrails_and_activation(server):
    base, app, _ = server
    _, d = call(base, "GET", "api/agents/builder")
    bad = d["prompt"].replace("- You must not mark state as APPROVED.", "")
    status, err = call(base, "POST", "api/agents/builder/versions", {"prompt": bad})
    assert status == 400 and "protected lines" in err["error"]
    status, v = call(base, "POST", "api/agents/builder/versions", {"prompt": d["prompt"] + "\n- Prefer Turtle.", "note": "t"})
    assert status == 201 and v["version"] == 2
    assert call(base, "POST", "api/agents/builder/versions", {"prompt": d["prompt"] + "\n- Prefer Turtle."})[0] == 400
    _, r = call(base, "POST", "api/runs", {"request": "Build a thing"})
    d2 = wait_done(base, r["run_id"])
    assert d2["meta"]["prompt_versions"]["BUILDER_AGENT"] == 2
    assert call(base, "POST", "api/agents/builder/activate", {"version": 1})[0] == 200
    _, d = call(base, "GET", "api/agents/builder")
    assert d["active_version"] == 1 and {v["version"]: v["runs"] for v in d["versions"]}[2] == 1


def test_stop_and_rerun(server):
    base, app, _ = server
    app.manager.runner_factory = lambda s, m: DemoAgent(delay=0.4)
    _, r = call(base, "POST", "api/runs", {"request": "Build slowly"})
    time.sleep(0.2)
    assert call(base, "POST", f"api/runs/{r['run_id']}/stop")[1]["stopping"] is True
    d = wait_done(base, r["run_id"])
    assert d["summary"]["status"] == "stopped"
    app.manager.runner_factory = lambda s, m: DemoAgent(delay=0.02)
    _, r2 = call(base, "POST", f"api/runs/{r['run_id']}/rerun")
    d2 = wait_done(base, r2["run_id"])
    assert d2["summary"]["status"] == "approved" and d2["meta"]["rerun_of"] == r["run_id"]


def test_real_mode_refuses_without_sdk_or_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    httpd = serve(tmp_path, port=0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        status, err = call(base, "POST", "api/runs", {"request": "x"})
        assert status == 400 and "ANTHROPIC_API_KEY" in err["error"]
        _, st = call(base, "GET", "api/status")
        assert st["environment"]["ready"] is False
    finally:
        httpd.shutdown(); httpd.server_close()


def test_registry_units(tmp_path):
    agents = AgentRegistry(tmp_path)
    assert agents.active_versions() == {a: 1 for a in agents.active_versions()}
    with pytest.raises(RegistryError, match="runtime contract"):
        agents.add_version("ROUTER_AGENT", agents.prompt("ROUTER_AGENT") + "\nRUNTIME CONTRACT")
    cat = CatalogRegistry(tmp_path)
    a = cat.create({"name": "Policy Enforcement Agent", "group": "ss-common"})
    b = cat.create({"name": "Policy Engine", "group": "ss-common", "type": "microservice"})
    assert a["code"] != b["code"]
    with pytest.raises(RegistryError, match="itself"):
        cat.update(a["id"], {"depends_on": [a["id"]]})
    with pytest.raises(RegistryError, match="build it first"):
        cat.run_request(a["id"], "extend")


# ---------------------------------------------------------------- library, change log, releases, git
import base64
import subprocess


def b64(text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def test_first_start_seeds_library_and_release(server):
    base, app, home = server
    _, lib = call(base, "GET", "api/library")
    ids = {d["id"] for d in lib["docs"]}
    assert {"ke-virtual-team-design", "release-notes"} <= ids
    _, rel = call(base, "GET", "api/releases")
    assert rel["current"]["version"] == "1.0.0" and [r["version"] for r in rel["releases"]] == ["1.0.0", "0.2.0", "0.1.0"]
    assert (home / "releases" / "1.0.0" / "manifest.json").exists()
    assert "1.0.0" in (home / "RELEASE_NOTES.md").read_text()
    status, md = call(base, "GET", "api/library/ke-virtual-team-design/file")
    assert status == 200 and b"Semantic Services catalog" in md
    _, st = call(base, "GET", "api/status")
    assert st["release"] == "1.0.0"


def test_document_versions_and_sandboxed_html(server):
    base, app, home = server
    status, d = call(base, "POST", "api/library", {"title": "SKL Standards", "category": "Standards & governance",
                                                  "filename": "skl.md", "data_base64": b64("# SKL\nv1")})
    assert status == 201 and d["current_version"] == 1
    assert call(base, "POST", f"api/library/{d['id']}/versions", {"filename": "skl.md", "data_base64": b64("# SKL\nv1")})[0] == 400  # identical
    _, d2 = call(base, "POST", f"api/library/{d['id']}/versions", {"filename": "skl.md", "data_base64": b64("# SKL\nv2"), "note": "rev"})
    assert d2["current_version"] == 2
    assert call(base, "GET", f"api/library/{d['id']}/file?version=1")[1] == b"# SKL\nv1"
    assert call(base, "POST", "api/library", {"title": "Bad", "filename": "run.exe", "data_base64": b64("x")})[0] == 400
    assert call(base, "POST", "api/library/release-notes/versions", {"filename": "x.md", "data_base64": b64("x")})[0] == 400
    _, h = call(base, "POST", "api/library", {"title": "Page", "filename": "p.html", "data_base64": b64("<script>alert(1)</script>")})
    req = urllib.request.Request(base + f"api/library/{h['id']}/file")
    with urllib.request.urlopen(req) as r:
        assert "sandbox" in r.headers["Content-Security-Policy"]


def test_changes_flow_into_a_release(server):
    base, app, home = server
    _, d = call(base, "GET", "api/agents/tester")
    call(base, "POST", "api/agents/tester/versions", {"prompt": d["prompt"] + "\n- Cite the criterion.", "note": "cite"})
    _, e = call(base, "POST", "api/components", {"name": "Audit Log Service", "group": "ss-common", "type": "microservice"})
    call(base, "PUT", f"api/components/{e['id']}", {"description": "Append-only audit", "status": "deployed"})
    call(base, "PUT", "api/settings", {"max_steps": 30})
    _, rel = call(base, "GET", "api/releases")
    kinds = {c["kind"] for c in rel["unreleased"]}
    assert {"prompt.version", "entry.create", "entry.update", "entry.status", "settings.update"} <= kinds
    assert call(base, "POST", "api/releases", {"version": "0.9.0", "title": "older"})[0] == 400
    status, out = call(base, "POST", "api/releases", {"version": "1.1.0", "title": "Audit + tester", "notes": "- audit"})
    assert status == 201
    assert "TESTER_AGENT prompt v1 → v2" in out["release"]["content_changes"]
    assert any("Audit Log Service" in c for c in out["release"]["content_changes"])
    _, rel = call(base, "GET", "api/releases")
    assert rel["unreleased"] == [] and rel["current"]["version"] == "1.1.0"
    _, m = call(base, "GET", "api/releases/1.1.0/manifest")
    assert m["contents"]["virtual_team"]["TESTER_AGENT"]["prompt_version"] == 2
    _, notes = call(base, "GET", "api/library/release-notes")
    assert notes["current_version"] == 2
    _, entry = call(base, "GET", f"api/components/{e['id']}")
    assert entry["spec_revision"] == 2 and entry["spec_history"][0]["spec"]["description"] == ""


def test_git_commit_and_tag_scoped_to_folder(tmp_path):
    repo = tmp_path / "repo"
    home = repo / "KE Virtual Team"
    home.mkdir(parents=True)
    run = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, text=True)
    run("init", "-q")
    run("config", "user.email", "t@example.com")
    run("config", "user.name", "Test")
    (repo / "other.txt").write_text("outside")       # must never be committed by the workbench
    httpd = serve(home, port=0, runner_factory=lambda s, m: DemoAgent(delay=0.01), demo=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    try:
        _, g = call(base, "GET", "api/git")
        assert g["available"] and g["changes"]
        assert all(not c["path"].startswith("other.txt") for c in g["changes"])
        assert any(c["path"].startswith("KE Virtual Team/registry/") for c in g["changes"])
        status, out = call(base, "POST", "api/releases", {"version": "1.1.0", "title": "first commit", "git_commit": True, "git_tag": True})
        assert status == 201 and out.get("commit") and out.get("tag") == "vt-v1.1.0", out
        committed = [l for l in run("-c", "core.quotepath=off", "show", "--name-only", "--pretty=format:", "HEAD").stdout.splitlines() if l]
        assert committed and all(p.startswith("KE Virtual Team/") for p in committed)
        assert "other.txt" in run("status", "--porcelain").stdout
        _, g = call(base, "GET", "api/git")
        assert g["changes"] == [] and "vt-v1.1.0" in g["tags"]
        assert call(base, "POST", "api/git/commit", {"message": "nothing"})[0] == 400
    finally:
        httpd.shutdown(); httpd.server_close()


# ---------------------------------------------------------------- semantic services portfolio import
def test_portfolio_import_is_complete_ordered_and_idempotent(tmp_path):
    from ke_fabric.importer import import_catalog, import_document
    from ke_fabric.seed.semantic_services import BUILD_CONVENTIONS, ENTRIES

    r = import_catalog(tmp_path, ENTRIES, BUILD_CONVENTIONS, "SKL Semantic Services portfolio")
    assert len(r["created"]) == len(ENTRIES) == 92 and r["conventions"]
    again = import_catalog(tmp_path, ENTRIES, BUILD_CONVENTIONS)
    assert again["created"] == [] and len(again["skipped"]) == 92
    cat = CatalogRegistry(tmp_path / "registry")
    agents = [e for e in cat.list() if e["type"] == "agent"]
    assert len(agents) == 19 and all("Allowed actions" in a["system_prompt"] for a in agents)
    assert {e["group"] for e in cat.list()} == {"ss-inbound", "ss-processing", "ss-outbound", "ss-common"}
    req, files = cat.run_request("extract-asset", "build")
    assert "Build conventions" in req and "BaseMicroservice" in req and "Specified in" in req
    log = ChangeLog(tmp_path / "registry" / "changelog.jsonl").entries()
    assert len([e for e in log if e["kind"] == "entry.create"]) == 1
    doc = tmp_path / "a.pdf"
    doc.write_bytes(b"%PDF-1.4 test")
    assert "created" in import_document(tmp_path, doc, "Inbound Architecture", "Architecture")
    assert "skipped" in import_document(tmp_path, doc, "Inbound Architecture", "Architecture")


def test_changelog_seq_survives_two_writers(tmp_path):
    a, b = ChangeLog(tmp_path / "log.jsonl"), ChangeLog(tmp_path / "log.jsonl")
    a.add("x", "t", "one"); b.add("x", "t", "two"); a.add("x", "t", "three")
    assert [e["seq"] for e in a.entries()] == [3, 2, 1]
