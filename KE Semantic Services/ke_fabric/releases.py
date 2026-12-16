"""Releases of the Semantic Services Workbench.

A release pins the exact version of every agent prompt, Semantic Services entry and reference
document, records the changes since the previous release, and regenerates the release notes
(kept as a versioned document in the library and as RELEASE_NOTES.md in this folder).

releases/
  releases.json                 release history (newest last)
  <version>/manifest.json       what the release contains
"""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from .history import KIND_GROUPS, ChangeLog
from .library import DocLibrary
from .registry import GROUPS, AgentRegistry, CatalogRegistry, RegistryError, _atomic_write, _now

SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
NOTES_DOC = "release-notes"

# What was delivered before releases were tracked in the workbench itself.
HISTORY = [
    {"version": "0.1.0", "date": "2026-11-23", "title": "Agentic fabric runtime",
     "notes": "- Four agents from the specification: Router (hub), Builder, Tester, Maintenance, with the spec's system prompts verbatim\n"
              "- Handoff payload schema and lifecycle state machine enforced in code; rejected handoffs returned with the reason\n"
              "- Immutable request fields, append-only feedback log, step limit, workspace path safety\n"
              "- Optional real test execution before the Tester's verdict\n"
              "- Claude Code subagents and a /fabric hub command\n- 19 automated tests"},
    {"version": "0.2.0", "date": "2026-11-30", "title": "Semantic Services Workbench interface",
     "notes": "- KE Workbench-style shell: grouped sidebar, tools in tabs, shared theme and bridge, light and dark\n"
              "- Run Console: start, follow and stop runs from the browser\n"
              "- Operations Dashboard: KPIs, team load, run timelines, artifacts, run records, run again\n"
              "- Agent Registry: Virtual Team prompt versions with protected guardrails; Semantic Services catalog "
              "(inbound, processing, outbound, common) of agents and microservices with build, re-test and extend\n"
              "- Fabric settings, demo mode with scripted agents, CSRF-guarded local API\n- 28 automated tests"},
]


def parse(v: str) -> tuple[int, int, int]:
    m = SEMVER.match(v or "")
    if not m:
        raise RegistryError("version must look like 1.2.3")
    return tuple(int(x) for x in m.groups())  # type: ignore[return-value]


class ReleaseManager:
    intake = None      # set by the web app / CLI: the Design Intake store, so releases pin the SSOT pre-load
    crosswalk = None   # set by the web app / CLI: the SSOT crosswalk

    def __init__(self, home: Path, agents: AgentRegistry, catalog: CatalogRegistry, library: DocLibrary,
                 changelog: ChangeLog) -> None:
        self.home = Path(home)
        self.root = self.home / "releases"
        self.file = self.root / "releases.json"
        self.agents, self.catalog, self.library, self.log = agents, catalog, library, changelog
        self._lock = threading.RLock()

    def _load(self) -> dict:
        if not self.file.exists():
            return {"releases": []}
        return json.loads(self.file.read_text(encoding="utf-8"))

    def releases(self) -> list[dict]:
        return list(reversed(self._load()["releases"]))  # newest first

    def current(self) -> dict | None:
        r = self._load()["releases"]
        return r[-1] if r else None

    def manifest(self, version: str) -> dict:
        parse(version)
        path = self.root / version / "manifest.json"
        if not path.exists():
            raise RegistryError(f"release {version} has no manifest")
        return json.loads(path.read_text(encoding="utf-8"))

    def snapshot(self) -> dict:
        return {
            "virtual_team": {a: {"prompt_version": v, "model": self.agents.models().get(a)}
                             for a, v in self.agents.active_versions().items()},
            "semantic_services": {e["id"]: {"name": e["name"], "group": e["group"], "type": e["type"],
                                            "status": e["status"], "current_version": e["current_version"],
                                            "spec_revision": e.get("spec_revision", 1)}
                                  for e in self.catalog.list()},
            "documents": {d["id"]: {"title": d["title"], "category": d["category"], "status": d["status"],
                                    "current_version": d["current_version"]}
                          for d in self.library.list() if d["id"] != NOTES_DOC},
            **({"design_intake": self._intake_snapshot()} if self.intake is not None else {}),
            **({"crosswalk": self.crosswalk.fingerprint()} if self.crosswalk is not None and self.crosswalk.exists() else {}),
        }

    def _intake_snapshot(self) -> dict:
        import hashlib

        xs = {x["id"]: {"doc_id": x["doc_id"], "doc_title": x["doc_title"], "doc_version": x["doc_version"],
                        "status": x["status"],
                        **{s: sum(c[s] for c in x["counts"].values()) for s in ("pending", "approved", "rejected")}}
              for x in self.intake.list()}
        ov = self.intake.overlay()
        body = {k: ov[k] for k in ("rules", "econs", "ecalcs", "consumers", "rows", "owner")}
        return {"extractions": xs,
                "ssot_preload": {"rules": len(ov["rules"]), "constraints": len(ov["econs"]), "calcs": len(ov["ecalcs"]),
                                 "consumers": len(ov["consumers"]), "links": len(ov["rows"]),
                                 "sha256": hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False)
                                                          .encode("utf-8")).hexdigest()}}

    def unreleased(self) -> list[dict]:
        cur = self.current()
        return [e for e in self.log.entries(after_seq=cur.get("log_seq", 0) if cur else None)
                if not e["kind"].startswith("release.") and e["target"] != NOTES_DOC]

    def suggest(self) -> dict:
        cur = self.current()
        if not cur:
            return {"patch": "1.0.0", "minor": "1.0.0", "major": "1.0.0"}
        a, b, c = parse(cur["version"])
        return {"patch": f"{a}.{b}.{c + 1}", "minor": f"{a}.{b + 1}.0", "major": f"{a + 1}.0.0"}

    @staticmethod
    def _diff(old: dict | None, new: dict) -> list[str]:
        if not old:
            return []
        out = []
        for a, cur in new["virtual_team"].items():
            prev = old["virtual_team"].get(a)
            if prev and prev["prompt_version"] != cur["prompt_version"]:
                out.append(f"{a} prompt v{prev['prompt_version']} → v{cur['prompt_version']}")
        for eid, cur in new["semantic_services"].items():
            prev = old["semantic_services"].get(eid)
            if not prev:
                out.append(f"New: {cur['name']} ({GROUPS.get(cur['group'], cur['group'])}, {cur['type']})")
                continue
            bits = []
            if prev["current_version"] != cur["current_version"]:
                bits.append(f"build v{prev['current_version'] or '–'} → v{cur['current_version'] or '–'}")
            if prev.get("spec_revision") != cur.get("spec_revision"):
                bits.append(f"spec r{prev.get('spec_revision')} → r{cur.get('spec_revision')}")
            if prev["status"] != cur["status"]:
                bits.append(f"{prev['status']} → {cur['status']}")
            if bits:
                out.append(f"{cur['name']}: " + ", ".join(bits))
        for did, cur in new["documents"].items():
            prev = old["documents"].get(did)
            if not prev:
                out.append(f"New document: {cur['title']}")
            elif prev["current_version"] != cur["current_version"]:
                out.append(f"{cur['title']} v{prev['current_version']} → v{cur['current_version']}")
        di_new, di_old = new.get("design_intake"), old.get("design_intake") or {"extractions": {}, "ssot_preload": None}
        if di_new:
            for xid, x in di_new["extractions"].items():
                p = di_old["extractions"].get(xid)
                if not p:
                    out.append(f"Design intake: {x['doc_title']} v{x['doc_version']} — {x['approved']} approved, "
                               f"{x['rejected']} rejected, {x['pending']} pending")
                elif (p["approved"], p["rejected"]) != (x["approved"], x["rejected"]):
                    out.append(f"Design intake: {x['doc_title']} — approved {p['approved']} → {x['approved']}, "
                               f"rejected {p['rejected']} → {x['rejected']}")
            sp, op = di_new["ssot_preload"], di_old.get("ssot_preload")
            if not op or op["sha256"] != sp["sha256"]:
                out.append(f"SSOT pre-load: {sp['rules']} rules, {sp['constraints']} constraints, {sp['calcs']} calcs, "
                           f"{sp['consumers']} consumers, {sp['links']} links")
        cw_new, cw_old = new.get("crosswalk"), old.get("crosswalk")
        if cw_new and (not cw_old or cw_old["sha256"] != cw_new["sha256"] or cw_old["links"] != cw_new["links"]):
            lk = cw_new["links"]
            out.append(f"SSOT crosswalk: {cw_new['authorities']} authorities; {lk['existing']} existing, {lk['approved']} approved, "
                       f"{lk['pending']} pending, {lk['rejected']} rejected links; {cw_new['rules_linked']} SSOT items linked")
        return out

    def cut(self, version: str, title: str, notes: str, git_info: dict | None = None) -> dict:
        new = parse(version)
        title = (title or "").strip()
        if not title:
            raise RegistryError("give the release a title")
        with self._lock:
            data = self._load()
            if data["releases"]:
                last = data["releases"][-1]
                if new <= parse(last["version"]):
                    raise RegistryError(f"version must be greater than {last['version']}")
                prev_manifest = self.manifest(last["version"]) if (self.root / last["version"] / "manifest.json").exists() else None
            else:
                prev_manifest = None
            changes = self.unreleased()
            log_seq = self.log.seq
            snap = self.snapshot()
            manifest = {"version": version, "title": title, "released_at": _now(), "contents": snap,
                        "git": git_info or None}
            (self.root / version).mkdir(parents=True, exist_ok=True)
            _atomic_write(self.root / version / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
            rel = {"version": version, "title": title, "date": manifest["released_at"][:10], "at": manifest["released_at"],
                   "notes": notes.strip(), "changes": [{"kind": c["kind"], "summary": c["summary"]} for c in reversed(changes)],
                   "content_changes": self._diff(prev_manifest and prev_manifest["contents"], snap),
                   "manifest": f"releases/{version}/manifest.json", "log_seq": log_seq}
            data["releases"].append(rel)
            _atomic_write(self.file, json.dumps(data, indent=2, ensure_ascii=False))
        self.log.add("release.cut", version, f"Released {version}: {title}")
        self.publish_notes(f"Release {version}")
        return rel

    def seed(self) -> None:
        """First start: record the delivery history and cut 1.0.0 from the current contents."""
        with self._lock:
            if self.file.exists():
                return
            data = {"releases": [{**h, "at": None, "changes": [], "content_changes": [], "manifest": None} for h in HISTORY]}
            _atomic_write(self.file, json.dumps(data, indent=2, ensure_ascii=False))
        self.cut("1.0.0", "Versioned workbench: index.html, document library, releases",
                 "- Runs from index.html with `python3 proxy.py`, like the KE Workbench\n"
                 "- Document Library with versioned reference documents, seeded with the Agentic Fabric "
                 "Specification and the Semantic Services Workbench Design\n"
                 "- Change log of every prompt, registry, document and settings change; spec revision history "
                 "on Semantic Services entries\n"
                 "- Releases pin the version of every prompt, entry and document and regenerate these notes\n"
                 "- Git status, commit and tag scoped to the Semantic Services Workbench folder")

    # ---------------------------------------------------------- notes
    def notes_markdown(self) -> str:
        lines = ["# Semantic Services Workbench — Release Notes", "",
                 "Generated by the workbench at each release. Every release pins the exact version of each "
                 "Virtual Team prompt, Semantic Services entry, reference document and, from 2.0.0, the Design Intake "
                 "decisions and SSOT pre-load; see "
                 "`releases/<version>/manifest.json`.", ""]
        for r in self.releases():
            lines += [f"## {r['version']} — {r['title']}", f"*{r['date']}*", ""]
            if r.get("notes"):
                lines += [r["notes"], ""]
            if r.get("content_changes"):
                lines += ["**What changed in the release contents**", ""] + [f"- {c}" for c in r["content_changes"]] + [""]
            if r.get("changes"):
                grouped: dict[str, list[str]] = {}
                for c in r["changes"]:
                    g = next((k for k, kinds in KIND_GROUPS.items() if c["kind"] in kinds), "Other")
                    grouped.setdefault(g, []).append(c["summary"])
                lines += ["**Change log**", ""]
                for g, items in grouped.items():
                    lines += [f"*{g}*", ""] + [f"- {i}" for i in items] + [""]
        return "\n".join(lines).rstrip() + "\n"

    def publish_notes(self, note: str) -> None:
        text = self.notes_markdown()
        (self.home / "RELEASE_NOTES.md").write_text(text, encoding="utf-8")
        data = text.encode("utf-8")
        try:
            self.library.get(NOTES_DOC)
        except RegistryError:
            self.library.add({"title": "Semantic Services Workbench — Release Notes", "category": "Release notes",
                              "status": "approved", "owner": "KE Architecture",
                              "summary": "Generated at every release: what each release contains and what changed."},
                             "RELEASE_NOTES.md", data, note, did=NOTES_DOC, quiet=True)
            return
        try:
            self.library.add_version(NOTES_DOC, "RELEASE_NOTES.md", data, note)
        except RegistryError:
            pass  # identical text
