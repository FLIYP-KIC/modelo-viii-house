#!/usr/bin/env python3
"""Register source, model, presentation, archive and evidence files by hash."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets/manifest.json"
REGISTERED_ROOTS = ("assets", "archive", "evidence", "exports", "unreal")


def registered_files(root=ROOT):
    for directory in REGISTERED_ROOTS:
        for path in sorted((root / directory).rglob("*")):
            if not path.is_file() or path == root / "assets/manifest.json":
                continue
            if any(part in {"__pycache__", "DerivedDataCache", "Intermediate", "Saved", "Binaries", ".vs"} for part in path.parts):
                continue
            if path.name.startswith(".") or path.suffix in {".pyc", ".log", ".tmp", ".bak", ".uasset", ".umap"}:
                continue
            if directory == "unreal" and "Content" in path.relative_to(root / directory).parts:
                continue  # Unreal content is archived, not committed (D013)
            yield path


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def main():
    files = []
    for path in sorted(registered_files()):
        rel = path.relative_to(ROOT).as_posix()
        files.append({"path": rel, "bytes": path.stat().st_size, "sha256": digest(path)})
    data = {"schema_version": 1, "algorithm": "sha256", "files": files}
    MANIFEST.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Registered {len(files)} files ({sum(row['bytes'] for row in files):,} bytes). Review assets/manifest.json before committing.")


if __name__ == "__main__":
    main()
