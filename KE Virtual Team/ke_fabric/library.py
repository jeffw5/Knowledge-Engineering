"""Reference document library with version history.

docs/
  library.json                 catalogue: title, category, status, owner, summary, versions
  <doc-id>/v<N>/<filename>     every version of every document, never overwritten
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import re
import threading
from pathlib import Path

from .registry import RegistryError, _atomic_write, _noop, _now

CATEGORIES = ["Architecture", "Requirements", "Design", "Roadmap & plans", "Specification", "Standards & governance",
              "Release notes", "Reference", "Meeting notes"]
DOC_STATUSES = ["draft", "approved", "superseded"]
ALLOWED = {".pdf", ".md", ".txt", ".html", ".htm", ".docx", ".xlsx", ".pptx", ".png", ".jpg", ".jpeg",
           ".svg", ".gif", ".ttl", ".owl", ".rdf", ".jsonld", ".json", ".csv", ".yaml", ".yml", ".drawio"}
MAX_BYTES = 25 * 1024 * 1024
TEXT_LIKE = {".md", ".txt", ".ttl", ".owl", ".rdf", ".jsonld", ".json", ".csv", ".yaml", ".yml"}


def media_type(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in TEXT_LIKE:
        return "text/markdown; charset=utf-8" if ext == ".md" else "text/plain; charset=utf-8"
    return mimetypes.guess_type(filename)[0] or "application/octet-stream"


def clean_filename(name: str) -> str:
    name = Path(str(name).replace("\\", "/")).name.strip()
    name = re.sub(r"[^\w.\- &()]+", "_", name)[:140]
    if not name or name.startswith("."):
        raise RegistryError("invalid file name")
    if Path(name).suffix.lower() not in ALLOWED:
        raise RegistryError(f"file type not allowed; use one of {', '.join(sorted(ALLOWED))}")
    return name


class DocLibrary:
    def __init__(self, root: Path, on_change=None) -> None:
        self.root = Path(root)
        self.file = self.root / "library.json"
        self._lock = threading.RLock()
        self._emit = on_change or _noop

    def _load(self) -> dict:
        if not self.file.exists():
            return {"docs": {}}
        return json.loads(self.file.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        _atomic_write(self.file, json.dumps(data, indent=2, ensure_ascii=False))

    def exists(self) -> bool:
        return self.file.exists()

    def list(self) -> list[dict]:
        with self._lock:
            docs = list(self._load()["docs"].values())
        order = {c: i for i, c in enumerate(CATEGORIES)}
        return sorted(docs, key=lambda d: (order.get(d["category"], 99), d["title"].lower()))

    def get(self, did: str) -> dict:
        with self._lock:
            d = self._load()["docs"].get(did)
        if d is None:
            raise RegistryError(f"no document {did!r}")
        return d

    def path(self, did: str, version: int | None = None) -> tuple[Path, dict]:
        d = self.get(did)
        v = version or d["current_version"]
        ver = next((x for x in d["versions"] if x["version"] == v), None)
        if ver is None:
            raise RegistryError(f"{d['title']} has no version {v}")
        return self.root / did / f"v{v}" / ver["filename"], ver

    @staticmethod
    def _validate(fields: dict) -> dict:
        out = {}
        if "title" in fields:
            t = str(fields["title"]).strip()
            if not 2 <= len(t) <= 160:
                raise RegistryError("title must be 2–160 characters")
            out["title"] = t
        if "category" in fields:
            if fields["category"] not in CATEGORIES:
                raise RegistryError(f"category must be one of {', '.join(CATEGORIES)}")
            out["category"] = fields["category"]
        if "status" in fields:
            if fields["status"] not in DOC_STATUSES:
                raise RegistryError(f"status must be one of {', '.join(DOC_STATUSES)}")
            out["status"] = fields["status"]
        for k, limit in (("owner", 120), ("summary", 2000)):
            if k in fields:
                v = str(fields[k] or "").strip()
                if len(v) > limit:
                    raise RegistryError(f"{k} is longer than {limit} characters")
                out[k] = v
        return out

    def _write_version(self, did: str, version: int, filename: str, data: bytes, note: str) -> dict:
        if not data:
            raise RegistryError("the file is empty")
        if len(data) > MAX_BYTES:
            raise RegistryError("documents are limited to 25 MB")
        filename = clean_filename(filename)
        target = self.root / did / f"v{version}" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return {"version": version, "filename": filename, "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(), "media_type": media_type(filename),
                "created_at": _now(), "note": note.strip()[:300]}

    def add(self, fields: dict, filename: str, data: bytes, note: str = "", did: str | None = None,
            quiet: bool = False) -> dict:
        meta = self._validate({"category": "Reference", "status": "draft", "owner": "", "summary": "", **fields})
        if "title" not in meta:
            raise RegistryError("title is required")
        with self._lock:
            lib = self._load()
            base = did or re.sub(r"[^a-z0-9]+", "-", meta["title"].lower()).strip("-")[:56] or "document"
            did, n = base, 2
            while did in lib["docs"]:
                did, n = f"{base}-{n}", n + 1
            ver = self._write_version(did, 1, filename, data, note or "First version")
            now = _now()
            doc = {"id": did, **meta, "created_at": now, "updated_at": now, "current_version": 1, "versions": [ver]}
            lib["docs"][did] = doc
            self._save(lib)
        if not quiet:
            self._emit("doc.create", did, f"Added document “{doc['title']}” ({doc['category']}) v1")
        return doc

    def add_version(self, did: str, filename: str, data: bytes, note: str = "") -> dict:
        with self._lock:
            lib = self._load()
            doc = lib["docs"].get(did)
            if doc is None:
                raise RegistryError(f"no document {did!r}")
            sha = hashlib.sha256(data).hexdigest()
            cur = next(x for x in doc["versions"] if x["version"] == doc["current_version"])
            if cur["sha256"] == sha:
                raise RegistryError("identical to the current version")
            v = max(x["version"] for x in doc["versions"]) + 1
            doc["versions"].append(self._write_version(did, v, filename, data, note))
            doc["current_version"] = v
            doc["updated_at"] = _now()
            self._save(lib)
        self._emit("doc.version", did, f"“{doc['title']}” v{v}" + (f": {note.strip()}" if note.strip() else ""), version=v)
        return doc

    def update(self, did: str, fields: dict) -> dict:
        meta = self._validate(fields)
        with self._lock:
            lib = self._load()
            doc = lib["docs"].get(did)
            if doc is None:
                raise RegistryError(f"no document {did!r}")
            if "current_version" in fields:
                v = int(fields["current_version"])
                if not any(x["version"] == v for x in doc["versions"]):
                    raise RegistryError(f"no version {v}")
                doc["current_version"] = v
                meta["current_version"] = v
            changed = {k: v for k, v in meta.items() if doc.get(k) != v or k == "current_version"}
            doc.update(meta)
            doc["updated_at"] = _now()
            self._save(lib)
        if changed:
            self._emit("doc.update", did, f"“{doc['title']}” " + ", ".join(f"{k} → {v}" for k, v in changed.items()))
        return doc
