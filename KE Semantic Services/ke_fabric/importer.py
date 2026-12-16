"""Load portfolios and reference documents into a Semantic Services Workbench workbench folder.

    python3 -m ke_fabric.importer semantic-services [--home .]
    python3 -m ke_fabric.importer requirements [--architecture Semantic_Architecture_v7.1.pdf] [--home .]
    python3 -m ke_fabric.importer doc FILE --title "..." --category Architecture [--summary "..."] [--home .]

Both are additive and idempotent: entries that already exist (by name) and documents whose
content is already in the library are skipped. Each run writes one change-log entry, so the
import appears in the next release's notes.
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

from .history import ChangeLog
from .library import CATEGORIES, DocLibrary
from .registry import AgentRegistry, CatalogRegistry, RegistryError


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:48]


def dependency_order(entries: list[dict]) -> list[dict]:
    by_id = {_slug(e["name"]): e for e in entries}
    order, state = [], {}

    def visit(eid: str, path: tuple = ()) -> None:
        if state.get(eid) == "done":
            return
        if state.get(eid) == "active":
            raise RegistryError("dependency cycle: " + " → ".join((*path, eid)))
        state[eid] = "active"
        for d in by_id[eid].get("depends_on", []):
            if d in by_id:
                visit(d, (*path, eid))
        state[eid] = "done"
        order.append(by_id[eid])

    for eid in by_id:
        visit(eid)
    return order


def import_catalog(home: Path, entries: list[dict], conventions: str | None = None,
                   label: str = "portfolio") -> dict:
    home = Path(home)
    AgentRegistry(home / "registry")  # make sure the registry exists
    catalog = CatalogRegistry(home / "registry")  # no per-entry change-log lines; one summary below
    log = ChangeLog(home / "registry" / "changelog.jsonl")
    existing = {e["id"] for e in catalog.list()}
    created, skipped = [], []
    for e in dependency_order(entries):
        eid = _slug(e["name"])
        if eid in existing:
            skipped.append(eid)
            continue
        fields = {k: v for k, v in e.items() if v is not None}
        missing = [d for d in fields.get("depends_on", []) if d not in existing and d not in created]
        if missing:
            raise RegistryError(f"{e['name']} depends on unknown entries {missing}")
        catalog.create(fields)
        created.append(eid)
        existing.add(eid)
    wrote_conventions = False
    conv_path = home / "registry" / "build_conventions.md"
    if conventions and not conv_path.exists():
        conv_path.write_text(conventions.strip() + "\n", encoding="utf-8")
        wrote_conventions = True
    if created or wrote_conventions:
        kinds = {}
        for e in entries:
            if _slug(e["name"]) in created:
                kinds[e["type"]] = kinds.get(e["type"], 0) + 1
        summary = (f"Imported the {label}: {len(created)} entries ("
                   + ", ".join(f"{n} {t}s" for t, n in sorted(kinds.items())) + ")"
                   + ("; added registry/build_conventions.md" if wrote_conventions else ""))
        log.add("entry.create", "catalog", summary, created=len(created))
    return {"created": created, "skipped": skipped, "conventions": wrote_conventions}


def import_document(home: Path, path: Path, title: str, category: str, summary: str = "",
                    owner: str = "", status: str = "draft", note: str = "") -> dict:
    home = Path(home)
    log = ChangeLog(home / "registry" / "changelog.jsonl")
    lib = DocLibrary(home / "docs", on_change=log.add)
    data = Path(path).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    for d in lib.list():
        if any(v["sha256"] == sha for v in d["versions"]):
            return {"skipped": d["id"]}
        if d["title"] == title:
            return {"updated": lib.add_version(d["id"], Path(path).name, data, note or "New version")["id"]}
    doc = lib.add({"title": title, "category": category, "summary": summary, "owner": owner, "status": status},
                  Path(path).name, data, note or "First version")
    return {"created": doc["id"]}


def _doc_id(res: dict) -> str:
    return res.get("created") or res.get("updated") or res.get("skipped")


def import_designs(home: Path, folder: Path) -> list[dict]:
    """Add the December 2026 design PDFs to the library and queue their extractions for review."""
    from .intake import IntakeStore
    from .seed.design_intake_2026_12 import DOCS

    home, folder = Path(home), Path(folder)
    log = ChangeLog(home / "registry" / "changelog.jsonl")
    AgentRegistry(home / "registry")
    catalog = CatalogRegistry(home / "registry", on_change=log.add)
    lib = DocLibrary(home / "docs", on_change=log.add)
    intake = IntakeStore(home / "intake", catalog, on_change=log.add)
    out = []
    pdfs = sorted(folder.glob("*.pdf"))
    for frag, title, summary, extraction in DOCS:
        pdf = next((p for p in pdfs if frag.lower() in p.name.lower()), None)
        if pdf is None:
            out.append({"title": title, "error": f"no PDF with {frag!r} in its name in {folder}"})
            continue
        did = _doc_id(import_document(home, pdf, title, "Design", summary, "KE Architecture", "draft",
                                      "Design document of 3 Dec 2026"))
        doc = lib.get(did)
        version = next(v["version"] for v in doc["versions"]
                       if v["sha256"] == hashlib.sha256(pdf.read_bytes()).hexdigest())
        if any(x["doc_id"] == did and x["doc_version"] == version and x["status"] == "done" for x in intake.list()):
            out.append({"title": title, "doc_id": did, "skipped": "already extracted"})
            continue
        xid = intake.begin(doc, version, lib.path(did, version)[1]["filename"], "claude-chat")
        result = extraction()
        x = intake.finish(xid, {**result, "model": "claude (chat review of the PDF)"})
        out.append({"title": title, "doc_id": did, "extraction": xid, "items": len(x["items"]),
                    "problems": x["error"]})
    return out


def import_requirements(home: Path, architecture: Path | None = None) -> list[dict]:
    """Load the December 2026 requirements, the v7.2 change requests and the KE Virtual Team design v3.

    The requirements and change requests are queued in Design Intake as pending proposals: a person approves them,
    and approving a requirement stamps it on the registry entries it names. Semantic Architecture v7.1, when given,
    is added to the library as the anchor every requirement names.
    """
    from .intake import IntakeStore
    from .seed import requirements_2026_12 as R

    home = Path(home)
    log = ChangeLog(home / "registry" / "changelog.jsonl")
    AgentRegistry(home / "registry")
    catalog = CatalogRegistry(home / "registry", on_change=log.add)
    lib = DocLibrary(home / "docs", on_change=log.add)
    intake = IntakeStore(home / "intake", catalog, on_change=log.add)
    out = []
    if architecture:
        res = import_document(home, Path(architecture), R.ANCHOR_DOC, "Architecture",
                              "The master architecture: the semantic knowledge layer, its services, governance, SUDA holons "
                              "and delivery. Every requirement names the sections it rests on.",
                              "KE Architecture", "approved", "Semantic Architecture v7.1 (6 Dec 2026)")
        out.append({"title": R.ANCHOR_DOC, **res})
    design = R.HERE / "KE_Virtual_Team_Design_v3.md"
    if design.exists():
        res = import_document(home, design, "KE Virtual Team — Design", "Design",
                              note="Version 3: requirements lineage, GraphDB portfolio sync, versioning rule (REQ-LIN-04)")
        out.append({"title": "KE Virtual Team — Design", **res})
    for path, title, category, summary, extraction in R.docs():
        did = _doc_id(import_document(home, path, title, category, summary, "Jeffrey Wallk", "draft",
                                      "Written 10 Dec 2026 from the requests of 9 and 10 Dec 2026"))
        doc = lib.get(did)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        version = next(v["version"] for v in doc["versions"] if v["sha256"] == sha)
        if any(x["doc_id"] == did and x["doc_version"] == version and x["status"] == "done" for x in intake.list()):
            out.append({"title": title, "doc_id": did, "skipped": "already extracted"})
            continue
        xid = intake.begin(doc, version, lib.path(did, version)[1]["filename"], "claude-chat")
        x = intake.finish(xid, {**extraction(), "model": "claude (chat, from the conversation of 9-10 Dec 2026)"})
        out.append({"title": title, "doc_id": did, "extraction": xid, "items": len(x["items"]), "problems": x["error"]})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ke_fabric.importer")
    ap.add_argument("--home", type=Path, default=Path("."), help="the Semantic Services Workbench folder")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("semantic-services", help="load the SKL Semantic Services portfolio")
    d = sub.add_parser("doc", help="add a reference document to the library")
    d.add_argument("file", type=Path)
    d.add_argument("--title", required=True)
    d.add_argument("--category", required=True, choices=CATEGORIES)
    d.add_argument("--summary", default="")
    d.add_argument("--owner", default="")
    d.add_argument("--status", default="draft", choices=["draft", "approved", "superseded"])
    g = sub.add_parser("designs", help="add the Dec 2026 design PDFs and queue their extractions for review")
    g.add_argument("folder", type=Path, help="folder holding the four PDFs")
    q = sub.add_parser("requirements", help="add the Dec 2026 requirements and v7.2 change requests and queue them for review")
    q.add_argument("--architecture", type=Path, help="Semantic_Architecture_v7.1.pdf, to add as the anchor")
    args = ap.parse_args(argv)
    if args.cmd == "requirements":
        for r in import_requirements(args.home, args.architecture):
            print(r)
        return 0
    if args.cmd == "designs":
        for r in import_designs(args.home, args.folder):
            print(r)
        return 0
    if args.cmd == "semantic-services":
        from .seed.semantic_services import BUILD_CONVENTIONS, ENTRIES

        r = import_catalog(args.home, ENTRIES, BUILD_CONVENTIONS, "SKL Semantic Services portfolio")
        print(f"created {len(r['created'])}, already present {len(r['skipped'])}"
              + (", wrote build conventions" if r["conventions"] else ""))
    else:
        print(import_document(args.home, args.file, args.title, args.category, args.summary, args.owner, args.status))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
