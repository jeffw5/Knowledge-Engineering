"""Safe materialisation of payload artifacts onto disk."""
from __future__ import annotations

from pathlib import Path, PurePosixPath


class UnsafeArtifactPath(ValueError):
    pass


def safe_relative_path(file_path: str) -> Path:
    p = PurePosixPath(file_path.replace("\\", "/").lstrip("/"))
    if not p.parts or any(part in ("..", "") for part in p.parts) or ":" in p.parts[0]:
        raise UnsafeArtifactPath(f"artifact path escapes the workspace: {file_path!r}")
    return Path(*p.parts)


def write_artifacts(artifacts: list[dict], root: Path) -> list[Path]:
    root = root.resolve()
    written = []
    for art in artifacts:
        target = (root / safe_relative_path(art["file_path"])).resolve()
        if root not in target.parents:
            raise UnsafeArtifactPath(f"artifact path escapes the workspace: {art['file_path']!r}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(art["content"], encoding="utf-8")
        written.append(target)
    return written


def load_artifacts(directory: Path, suffixes: tuple[str, ...] = (
    ".py", ".ttl", ".owl", ".rdf", ".jsonld", ".json", ".yaml", ".yml", ".md", ".sparql", ".rq", ".shacl", ".txt",
)) -> list[dict]:
    """Load existing files as starting artifacts (e.g. an ontology the team should extend)."""
    lang = {".py": "python", ".ttl": "turtle", ".owl": "owl", ".rdf": "rdf-xml", ".jsonld": "json-ld",
            ".json": "json", ".yaml": "yaml", ".yml": "yaml", ".md": "markdown", ".sparql": "sparql",
            ".rq": "sparql", ".shacl": "turtle", ".txt": "text"}
    out = []
    directory = directory.resolve()
    for path in sorted(directory.rglob("*")):
        if path.is_file() and path.suffix in suffixes and not any(p.startswith(".") for p in path.relative_to(directory).parts):
            out.append({
                "file_path": path.relative_to(directory).as_posix(),
                "content": path.read_text(encoding="utf-8", errors="replace"),
                "language": lang.get(path.suffix, "text"),
            })
    return out
