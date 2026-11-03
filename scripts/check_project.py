#!/usr/bin/env python3
"""Standard-library integrity/document checks; optional Git PR handoff check."""
import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from update_manifest import ROOT, digest, registered_files

REQUIRED = (
    "AGENTS.md", "README.md", "CONTRIBUTING.md", "CHANGELOG.md", "project.json",
    "docs/STATUS.md", "docs/HANDOFF.md", "docs/DECISIONS.md", "docs/BACKLOG.md",
    "docs/MODEL_REFERENCE.md", "docs/WORK_IN_PROGRESS.md", "docs/VALIDATION.md",
    "docs/AGENT_ONBOARDING.md", "docs/BLENDER_TO_UNREAL.md", "docs/SOURCES_AND_RIGHTS.md",
    "docs/ASSET_SOURCES.md", "docs/REALISM_BRIEF.md", "docs/templates/SESSION.md",
    "CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md",
    ".cursor/rules/project.mdc", ".windsurf/rules/project.md", "assets/manifest.json",
    ".github/workflows/project-checks.yml", ".github/pull_request_template.md",
    "scripts/run_blender_audit.py", "scripts/blender_audit.py",
)
SESSION_HEADINGS = ("Identity", "Changes", "Evidence", "Validation", "Open questions", "Next action")
SKIP_DIRS = {".git", "work", "renders", "__pycache__", ".venv", "venv", "DerivedDataCache", "Intermediate", "Saved", "Binaries"}


def safe_path(root, value):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts:
        raise ValueError(f"Unsafe repository path: {value!r}")
    path = root / value
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path leaves repository: {value!r}")
    return path


def source_files(root):
    # rglob does not recurse into symlinked directories. Exclude local generated work.
    return [p for p in root.rglob("*") if p.is_file() and not SKIP_DIRS.intersection(p.relative_to(root).parts)]


def check_handoff(root, base, head, errors):
    result = subprocess.run(
        ["git", "diff", "--name-status", "--no-renames", base, head],
        cwd=root, capture_output=True, text=True, check=True,
    )
    rows = [line.split("\t", 1) for line in result.stdout.splitlines() if line]
    if not rows:
        return
    changed = {row[1] for row in rows}
    for required in ("docs/STATUS.md", "docs/HANDOFF.md", "CHANGELOG.md"):
        if required not in changed:
            errors.append(f"PR continuity: update {required}")
        else:
            contents = subprocess.run(["git", "show", f"{head}:{required}"], cwd=root, capture_output=True, text=True)
            if contents.returncode or len(contents.stdout.strip()) < 30:
                errors.append(f"PR continuity: {required} must exist and contain a substantive update")
    sessions = [name for status, name in rows if status == "A" and name.startswith("docs/sessions/") and name.endswith(".md")]
    if not sessions:
        errors.append("PR continuity: add a new docs/sessions/*.md record")
    for name in sessions:
        record = subprocess.run(["git", "show", f"{head}:{name}"], cwd=root, capture_output=True, text=True, check=True).stdout
        for heading in SESSION_HEADINGS:
            if f"## {heading}\n" not in record:
                errors.append(f"PR continuity: {name} is missing section {heading}")
    for status, name in rows:
        if name.startswith("docs/sessions/") and name.endswith(".md") and status != "A":
            errors.append(f"PR continuity: preserve prior session record {name}; add a correction record")
    rule_change = any(
        name in {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"}
        or name.startswith((".cursor/rules/", ".windsurf/rules/"))
        for name in changed
    )
    if rule_change and "docs/DECISIONS.md" not in changed:
        errors.append("PR continuity: shared instruction changes require docs/DECISIONS.md")


def check_repository(root):
    errors = []
    for name in REQUIRED:
        if not (root / name).is_file():
            errors.append(f"Missing required file: {name}")
    try:
        project = json.loads((root / "project.json").read_text(encoding="utf-8"))
        if project.get("visibility") != "private":
            errors.append("project.json must describe a private repository")
        if project.get("schema_version") != 1:
            errors.append("Unsupported project schema")
        for key in ("source_pdf", "master_model", "presentation_model", "current_video", "asset_manifest"):
            if not safe_path(root, project[key]).is_file():
                errors.append(f"Missing project asset: {key}")
        if project.get("unreal_project") is not None and not safe_path(root, project["unreal_project"]).is_file():
            errors.append("Configured Unreal project does not exist")
        for asset_key, audit_key in (("master_model", "master_audit"), ("presentation_model", "presentation_audit")):
            audit_path = safe_path(root, project["validation"][audit_key])
            audit = json.loads(audit_path.read_text(encoding="utf-8"))
            model = safe_path(root, project[asset_key])
            if audit.get("input_model") != project[asset_key] or audit.get("input_sha256") != digest(model):
                errors.append(f"Stale/mismatched Blender audit: {audit_key}")
            checks = audit.get("checks", [])
            if audit.get("status") != "passed" or not checks or any(row.get("passed") is not True for row in checks):
                errors.append(f"Blender evidence is missing passing checks: {audit_key}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Invalid project configuration: {exc}")
    # A test export (run_house_export.py --model) overwrites a group's FBX but writes its record under work/; an FBX
    # left like that no longer matches its committed record, and Unreal would reimport the test geometry (S09).
    for record_path in sorted((root / "exports").rglob("export-record.json")):
        try:
            record = json.loads(record_path.read_text(encoding="utf-8"))
            fbx = safe_path(root, record["fbx"]["path"])
            if not fbx.is_file() or digest(fbx) != record["fbx"]["sha256"]:
                errors.append(f"FBX does not match its export record: {record_path.relative_to(root).as_posix()}")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"Unreadable export record {record_path.relative_to(root).as_posix()}: {exc}")
    try:
        manifest = json.loads((root / "assets/manifest.json").read_text(encoding="utf-8"))
        if manifest.get("schema_version") != 1 or manifest.get("algorithm") != "sha256":
            errors.append("Unsupported asset manifest schema/algorithm")
        inventory = {p.relative_to(root).as_posix() for p in registered_files(root)}
        listed = set()
        for row in manifest["files"]:
            path = safe_path(root, row["path"])
            if row["path"] in listed:
                errors.append(f"Duplicate manifest entry: {row['path']}")
            listed.add(row["path"])
            if not path.is_file():
                errors.append(f"Missing registered asset: {row['path']}")
            elif path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
                errors.append(f"Asset changed without matching registration: {row['path']}")
            if row["bytes"] > 50 * 1024 * 1024:
                errors.append(f"Asset exceeds project 50 MiB ordinary-Git budget; choose storage first: {row['path']}")
        for path in sorted(inventory ^ listed):
            errors.append(f"Asset inventory mismatch: {path}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Invalid asset manifest: {exc}")

    for path in source_files(root):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append(f"Symlink requires explicit supported storage policy: {rel}")
        if (path.name == ".env" or path.name.startswith(".env.") and path.name != ".env.example"
                or path.suffix in {".pem", ".key", ".p12", ".pfx"}):
            errors.append(f"Forbidden credential file: {rel}")
        if path.suffix == ".py":
            try:
                ast.parse(path.read_text(encoding="utf-8"), filename=rel)
            except (SyntaxError, UnicodeError) as exc:
                errors.append(f"Python syntax: {rel}: {exc}")
        if path.suffix not in {".md", ".mdc", ".py", ".json", ".yml", ".yaml", ".toml", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in (r"gh[pousr]_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{50,}", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"):
            if re.search(pattern, text):
                errors.append(f"Possible credential material: {rel}")
        if path.suffix in {".md", ".mdc"}:
            # Remove fenced code; check local inline Markdown links, including image targets.
            prose = re.sub(r"```.*?```", "", text, flags=re.S)
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", prose):
                target = target.strip().removeprefix("<").removesuffix(">")
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                if "<" in target or ">" in target:  # Template variables are not concrete file links.
                    continue
                dest = (path.parent / unquote(parsed.path)).resolve()
                if not dest.is_relative_to(root.resolve()) or not dest.exists():
                    errors.append(f"Broken/local external Markdown link: {rel}: {target}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    parser.add_argument("--head", default="HEAD")
    args = parser.parse_args()
    errors = check_repository(ROOT)
    if args.base:
        try:
            check_handoff(ROOT, args.base, args.head, errors)
        except subprocess.CalledProcessError as exc:
            errors.append(f"Cannot inspect Git comparison: {exc.stderr.strip()}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: repository files, asset inventory/hashes, Python syntax and local document links")
    if args.base:
        print("PASS: PR status, handoff, changelog, session and rule-decision continuity")
    return 0


if __name__ == "__main__":
    sys.exit(main())
