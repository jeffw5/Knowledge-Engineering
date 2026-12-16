"""Change log and Git integration for the KE Virtual Team Workbench.

Every change made through the workbench (prompt versions, registry entries, documents,
settings, releases) is appended to registry/changelog.jsonl. Releases summarise the log
since the previous release. Git operations are optional and scoped to this folder only.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ChangeLog:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()

    def _max_seq(self) -> int:
        # Read from the file every time, so a second writer (for example an import run while the
        # workbench server is up) can never produce duplicate sequence numbers.
        if not self.path.exists():
            return 0
        top = 0
        for line in self.path.read_text(encoding="utf-8").splitlines():
            try:
                top = max(top, int(json.loads(line).get("seq", 0)))
            except (ValueError, json.JSONDecodeError):
                continue
        return top

    @property
    def seq(self) -> int:
        """Sequence number of the newest entry (0 when empty)."""
        return self._max_seq()

    def add(self, kind: str, target: str, summary: str, **data) -> dict:
        with self._lock:
            entry = {"seq": self._max_seq() + 1, "at": _now(), "kind": kind, "target": target, "summary": summary, **data}
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def entries(self, after_seq: int | None = None, limit: int | None = None) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if after_seq is None or e.get("seq", 0) > after_seq:
                out.append(e)
        out.reverse()  # newest first
        return out[:limit] if limit else out


# Kinds, grouped for release notes
KIND_GROUPS = {
    "Virtual Team": ("prompt.version", "prompt.activate", "prompt.adopt", "agent.model"),
    "Semantic Services": ("entry.create", "entry.update", "entry.status", "entry.version", "entry.current"),
    "Documents": ("doc.create", "doc.version", "doc.update"),
    "Design intake & SSOT": ("intake.extract", "intake.approve", "intake.reject", "intake.reopen", "intake.seed",
                             "ssot.publish", "ssot.uninstall", "ssot.install-tool"),
    "SSOT crosswalk": ("crosswalk.build", "crosswalk.approve", "crosswalk.reject", "crosswalk.reopen"),
    "Settings": ("settings.update",),
}


class Git:
    """Thin, folder-scoped wrapper around the git command line."""

    def __init__(self, folder: Path) -> None:
        self.folder = Path(folder).resolve()

    def _run(self, *args: str, check: bool = True) -> str:
        proc = subprocess.run(["git", *args], cwd=self.folder, capture_output=True, text=True, timeout=30)
        if check and proc.returncode != 0:
            raise RuntimeError((proc.stderr or proc.stdout).strip() or f"git {args[0]} failed")
        return proc.stdout.strip()

    def available(self) -> bool:
        if shutil.which("git") is None:
            return False
        try:
            return self._run("rev-parse", "--is-inside-work-tree") == "true"
        except (RuntimeError, subprocess.TimeoutExpired, OSError):
            return False

    def status(self) -> dict:
        if not self.available():
            return {"available": False}
        root = Path(self._run("rev-parse", "--show-toplevel"))
        branch = self._run("rev-parse", "--abbrev-ref", "HEAD", check=False) or "(no commits yet)"
        head = self._run("rev-parse", "--short", "HEAD", check=False)
        changes = []
        raw = subprocess.run(["git", "status", "--porcelain", "-z", "--untracked-files=all", "--", "."],
                             cwd=self.folder, capture_output=True, text=True, timeout=30).stdout
        items = raw.split("\0")
        i = 0
        while i < len(items):
            item = items[i]
            i += 1
            if len(item) < 4:
                continue
            code, path = item[:2], item[3:]
            if code[0] in "RC":
                i += 1  # the rename source follows
            changes.append({"code": code.strip() or "?", "path": path})
        log = []
        raw = self._run("log", "-n", "8", "--pretty=format:%h%x1f%cI%x1f%s", "--", ".", check=False)
        for line in raw.splitlines():
            h, at, subject = (line.split("\x1f") + ["", ""])[:3]
            log.append({"hash": h, "at": at, "subject": subject})
        try:
            folder = str(self.folder.relative_to(root)) or "."
        except ValueError:
            folder = str(self.folder)
        tags = self._run("tag", "--list", "vt-v*", "--sort=-creatordate", check=False).splitlines()[:10]
        return {"available": True, "repo_root": str(root), "folder": folder, "branch": branch, "head": head,
                "changes": changes, "log": log, "tags": tags}

    def commit(self, message: str) -> str:
        message = message.strip()
        if not message:
            raise RuntimeError("write a commit message")
        if not self.available():
            raise RuntimeError("this folder is not inside a Git repository")
        self._run("add", "-A", "--", ".")
        staged = self._run("diff", "--cached", "--name-only", "--", ".")
        if not staged:
            raise RuntimeError("nothing to commit in this folder")
        self._run("commit", "-m", message, "--", ".")
        return self._run("rev-parse", "--short", "HEAD")

    def tag(self, name: str, message: str) -> None:
        self._run("tag", "-a", name, "-m", message)
