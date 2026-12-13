"""Requirements lineage: requirement documents in Design Intake, stamps on registry entries, spec edits under a requirement."""
from pathlib import Path

from ke_fabric.importer import import_catalog, import_requirements
from ke_fabric.intake import IntakeStore
from ke_fabric.registry import CatalogRegistry
from ke_fabric.seed import requirements_2026_12 as R
from ke_fabric.seed.semantic_services import ENTRIES


def _home(tmp_path: Path) -> Path:
    import_catalog(tmp_path, ENTRIES, None, "test")
    return tmp_path


def test_every_requirement_is_anchored_and_traced():
    ids = {r[0] for r in R.REQS}
    assert len(ids) == len(R.REQS)
    for rid, _a, _n, st, why, anchor, acc, prompts, *_rest in R.REQS:
        assert "§" in anchor and st and why and acc, rid
        assert prompts and all(p in R.PROMPTS for p in prompts), rid
    for c in R.CRS:
        assert set(c[6]) <= ids, c[0]
    assert {cr.strip() for r in R.REQS for cr in r[11].split(";") if cr.strip()} <= {c[0] for c in R.CRS}
    assert all(p in {q for r in R.REQS for q in r[7]} for p in R.PROMPTS)


def test_import_queues_pending_and_is_idempotent(tmp_path):
    home = _home(tmp_path)
    out = import_requirements(home)
    queued = [o for o in out if "extraction" in o]
    assert [o["items"] for o in queued] == [len(R.REQS), len(R.CRS)]
    assert all(not o["problems"] for o in queued)
    intake = IntakeStore(home / "intake", CatalogRegistry(home / "registry"))
    assert all(i["status"] == "pending" for x in intake.list() for i in intake.get(x["id"])["items"])
    again = import_requirements(home)
    assert all("extraction" not in o for o in again)


def test_approve_stamps_and_reopen_removes(tmp_path):
    home = _home(tmp_path)
    import_requirements(home)
    catalog = CatalogRegistry(home / "registry")
    intake = IntakeStore(home / "intake", catalog)
    x = next(intake.get(e["id"]) for e in intake.list() if e["doc_title"] == R.REQ_DOC)
    it = next(i for i in x["items"] if i["data"]["ref"] == "REQ-REG-05")
    done = intake.approve(x["id"], it["iid"])
    present = {e["id"] for e in catalog.list()}
    affects = it["data"]["affects"]
    assert set(done["targets"]) == {a for a in affects if a in present}
    if set(affects) - present:
        assert "not in the registry" in done["note"]
    for eid in done["targets"]:
        reqs = catalog.get(eid)["requirements"]
        assert [r["id"] for r in reqs] == ["REQ-REG-05"]
        assert reqs[0]["anchor"].startswith(R.ANCHOR_DOC)
    intake.reopen(x["id"], it["iid"])
    for eid in done["targets"]:
        assert not catalog.get(eid).get("requirements")
