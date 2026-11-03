#!/usr/bin/env python3
"""Archive the Unreal project to iCloud Drive and record it (D013), or verify or restore an archive.

    python3 scripts/archive_unreal.py [--note TEXT]        archive unreal/ModelVIII (quit the editor first)
    python3 scripts/archive_unreal.py --verify ZIP         check a zip against unreal/archives.json
    python3 scripts/archive_unreal.py --restore ZIP        verify, then unpack Content/ into the project
    python3 scripts/archive_unreal.py --status             is the project unchanged since the last archive?
    python3 scripts/archive_unreal.py --prune              keep the 3 newest archives and milestones; Trash the rest

D020: add --milestone when archiving at the end of a plan phase, before a bulk change or before a hand-over.
--prune acts only when the newest archive verifies and the other kept archives are on this Mac; it moves the other
archives to the macOS Trash (never overwriting or deleting) and marks their record entries "pruned_utc", so the
history stays. An archive not on this Mac (offloaded by iCloud) is reported and left unmarked.

Git keeps the .uproject and Config/; the zip holds those too, plus Content/ and any Plugins/, so a Git
checkout plus one archive rebuilds the project's files (empty folders are not archived). Left out: the
generated folders (DerivedDataCache, Intermediate, Saved, Binaries) at the top of the project or of a
plugin, and hidden files and top-level hidden folders (tool caches, Finder files). unreal/archives.json
records each archive's name, date, size, SHA-256, file count and tree hash (a hash of every archived path
and file hash). The tree hash is the portable check; the zip's own hash repeats only with the same
Python and zlib. After archiving, run scripts/update_manifest.py and commit unreal/archives.json with
assets/manifest.json.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "unreal/ModelVIII"
RECORD = ROOT / "unreal/archives.json"
DEST = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/Modelo VIII Unreal archives"
GENERATED = {"DerivedDataCache", "Intermediate", "Saved", "Binaries", ".vs"}
RESTORED = {"Content", "Plugins"}  # Git provides the .uproject and Config/
ZIP_TIME = (1980, 1, 1, 0, 0, 0)  # fixed, so the zip's bytes depend only on its files (and zlib)
BLOCK = 1024 * 1024
KEEP_NEWEST = 3  # D020
TRASH = Path.home() / ".Trash"


def file_hash(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(BLOCK), b""):
            result.update(block)
    return result.hexdigest()


def excluded_dir(rel_dir):
    """Generated folders at the project's or a plugin's top level, and hidden top-level folders."""
    parts = rel_dir.parts
    if len(parts) == 1:
        return parts[0] in GENERATED or parts[0].startswith(".")
    return len(parts) == 3 and parts[0] == "Plugins" and parts[2] in GENERATED


def collect(project):
    """Every file to archive, as sorted (relative posix path, absolute path) pairs."""
    rows = []
    for folder, dirs, files in os.walk(project):
        here = Path(folder).relative_to(project)
        dirs[:] = sorted(d for d in dirs if not excluded_dir(here / d))
        for name in files:
            path, rel = Path(folder) / name, here / name
            if name.startswith("."):
                continue
            if path.is_symlink():
                raise ValueError(f"symlink in the project, not archived: {rel.as_posix()}")
            rows.append((rel.as_posix(), path))
        for name in dirs:
            if (Path(folder) / name).is_symlink():
                raise ValueError(f"symlinked folder in the project, not archived: {(here / name).as_posix()}")
    if not any(rel.endswith(".uproject") and "/" not in rel for rel, _ in rows):
        raise ValueError(f"no .uproject at the top of {project}")
    return sorted(rows)


def tree_hash(pairs):
    """Hash of every (relative path, file SHA-256) pair, independent of zip details."""
    lines = "".join(f"{rel}\t{digest}\n" for rel, digest in sorted(pairs))
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def write_zip(rows, target):
    """Write the zip and return (relative path, SHA-256) of each file as it was written."""
    pairs = []
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for rel, path in rows:
            info = zipfile.ZipInfo(rel, date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix, on every platform
            info.external_attr = 0o644 << 16
            info.file_size = path.stat().st_size  # lets zipfile switch to ZIP64 for files over 2 GiB
            digest = hashlib.sha256()
            with path.open("rb") as source, archive.open(info, "w", force_zip64=info.file_size > 2**31 - 1) as sink:
                for block in iter(lambda: source.read(BLOCK), b""):
                    digest.update(block)
                    sink.write(block)
            pairs.append((rel, digest.hexdigest()))
    return pairs


def zip_tree(path):
    """Tree hash and file count read back from a zip."""
    pairs = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            digest = hashlib.sha256()
            with archive.open(info) as stream:
                for block in iter(lambda: stream.read(BLOCK), b""):
                    digest.update(block)
            pairs.append((info.filename, digest.hexdigest()))
    return tree_hash(pairs), len(pairs)


def load_record(record):
    if not record.is_file():
        return {"schema_version": 1, "archives": []}
    data = json.loads(record.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not isinstance(data.get("archives"), list):
        raise ValueError(f"unsupported archive record: {record}")
    return data


def save_record(record, data):
    temporary = record.with_name(record.name + ".tmp")
    temporary.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, record)


def git_state():
    """HEAD and whether the working tree had changes; the commit that adds the record entry is the one to clone."""
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
        return head.stdout.strip(), bool(dirty.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return None, None


def editor_running():
    return subprocess.run(["pgrep", "-x", "UnrealEditor"], capture_output=True).returncode == 0


def archive(project, dest, record, note="", now=None, milestone=False):
    """Write <dest>/<project>-<UTC time>.zip, check it, then append its entry to the record. Returns the entry."""
    now = now or datetime.now(timezone.utc)
    data = load_record(record)  # fail before writing anything if the record is unreadable
    rows = collect(project)
    size = sum(path.stat().st_size for _, path in rows)
    dest.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(dest).free < 2 * size:
        raise OSError(f"less than twice the project's {size:,} bytes free at {dest}")
    name = f"{project.name}-{now.strftime('%Y%m%dT%H%M%SZ')}.zip"
    target, partial = dest / name, dest / (name + ".partial")
    if target.exists() or partial.exists():
        raise FileExistsError(target)
    try:
        pairs = write_zip(rows, partial)
        if zip_tree(partial) != (tree_hash(pairs), len(pairs)):
            raise OSError(f"{partial} does not read back as written")
        partial.rename(target)
    finally:
        partial.unlink(missing_ok=True)
    uproject = next(path for rel, path in rows if rel.endswith(".uproject") and "/" not in rel)
    commit, dirty = git_state()
    entry = {
        "name": name,
        "created_utc": now.isoformat(timespec="seconds"),
        "project": project.relative_to(ROOT).as_posix() if project.is_relative_to(ROOT) else project.name,
        "engine_association": json.loads(uproject.read_text(encoding="utf-8")).get("EngineAssociation"),
        "location": str(dest).replace(str(Path.home()), "~"),
        "bytes": target.stat().st_size,
        "sha256": file_hash(target),
        "files": len(pairs),
        "tree_sha256": tree_hash(pairs),
        "git_head": commit,
        "git_tree_had_changes": dirty,
        "note": note,
        "milestone": milestone,
    }
    data["archives"].append(entry)
    save_record(record, data)
    return entry


def find_entry(path, record):
    """The record entry for a zip, by name or, for a renamed copy, by SHA-256."""
    archives = load_record(record)["archives"]
    entries = [e for e in archives if e["name"] == path.name]
    if not entries:
        digest = file_hash(path)
        entries = [e for e in archives if e["sha256"] == digest]
    return entries


def verify(path, record):
    """Problems with a zip against its record entry; an empty list means it matches."""
    if not path.is_file():
        return [f"{path}: no such file"]
    entries = find_entry(path, record)
    if len(entries) != 1:
        return [f"{path.name}: {len(entries)} record entries"]
    entry, problems = entries[0], []
    if path.stat().st_size != entry["bytes"]:
        problems.append(f"size {path.stat().st_size} != recorded {entry['bytes']}")
    if file_hash(path) != entry["sha256"]:
        problems.append("SHA-256 differs from the record")
    try:
        tree, count = zip_tree(path)
    except zipfile.BadZipFile as error:
        return problems + [f"not a readable zip: {error}"]
    if (tree, count) != (entry["tree_sha256"], entry["files"]):
        problems.append("archived files differ from the record")
    return problems


def checkout_differences(path, project):
    """Archived .uproject and Config/ files that differ from the project's own (Git) copies."""
    differences = []
    with zipfile.ZipFile(path) as archive:
        for member in archive.namelist():
            if member.split("/")[0] in RESTORED or member.endswith("/"):
                continue
            local = project / member
            if not local.is_file() or hashlib.sha256(archive.read(member)).hexdigest() != file_hash(local):
                differences.append(member)
    return differences


def restore(path, project, record):
    """Verify, then unpack the archive's Content/ and Plugins/ into the project; never overwrites.
    Unpacks into a temporary folder beside them first, so a failure leaves the project untouched.
    Returns (files restored, archived .uproject/Config files that differ from the project's)."""
    problems = verify(path, record)
    if problems:
        raise ValueError("; ".join(problems))
    with zipfile.ZipFile(path) as archive:
        members = [m for m in archive.namelist() if m.split("/")[0] in RESTORED and not m.endswith("/")]
        for member in members:
            if not (project / member).resolve().is_relative_to(project.resolve()):
                raise ValueError(f"unsafe path in archive: {member}")
        tops = sorted({m.split("/")[0] for m in members})
        for top in tops:
            if (project / top).exists():
                raise FileExistsError(f"{project / top} exists; restore into a project without it")
        with tempfile.TemporaryDirectory(dir=project, prefix=".restore-") as scratch:
            for member in members:
                target = Path(scratch) / member
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open("wb") as sink:
                    shutil.copyfileobj(source, sink, BLOCK)
            for top in tops:
                os.replace(Path(scratch) / top, project / top)
    return len(members), checkout_differences(path, project)


def trash_target(trash, name):
    """A Trash path that does not exist yet, so nothing already in the Trash is overwritten."""
    target, stem, suffix, n = trash / name, Path(name).stem, Path(name).suffix, 1
    while target.exists():
        target, n = trash / f"{stem} ({n}){suffix}", n + 1
    return target


def prune(dest, record, trash=TRASH, keep_newest=KEEP_NEWEST, now=None):
    """Move archives that D020 does not keep to the Trash and mark them pruned.
    Acts only when the newest archive verifies and every other kept archive is present as a file. An entry whose
    zip is not on this Mac (deleted, or offloaded by iCloud) is reported, not marked. The record is saved after
    each move. Returns (names moved, names not found)."""
    now = now or datetime.now(timezone.utc)
    data = load_record(record)
    live = [e for e in data["archives"] if not e.get("pruned_utc")]
    if not live:
        return [], []
    newest = dest / live[-1]["name"]
    problems = verify(newest, record)
    if problems:
        raise ValueError(f"the newest archive {newest.name} does not verify, so nothing is pruned: {'; '.join(problems)}")
    keep = {e["name"] for e in live[-keep_newest:]} | {e["name"] for e in live if e.get("milestone")}
    absent = sorted(name for name in keep if not (dest / name).is_file())
    if absent:
        raise ValueError(f"kept archives are not on this Mac ({', '.join(absent)}); download them from iCloud first")
    moved, missing = [], []
    for entry in live:
        if entry["name"] in keep:
            continue
        source = dest / entry["name"]
        if not source.is_file():
            missing.append(entry["name"])
            continue
        trash.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(trash_target(trash, source.name)))
        entry["pruned_utc"] = now.isoformat(timespec="seconds")
        save_record(record, data)
        moved.append(entry["name"])
    return moved, missing


def status(project, record):
    archives = load_record(record)["archives"]
    if not archives:
        return "no archive recorded yet"
    current = tree_hash((rel, file_hash(path)) for rel, path in collect(project))
    last = archives[-1]
    state = "unchanged since" if last["tree_sha256"] == current else "changed since"
    return f"{project.name} is {state} the last archive, {last['name']}"


def run(args, parser):
    if not PROJECT.is_dir():
        parser.error(f"no project at {PROJECT}")
    if args.verify:
        problems = verify(args.verify, RECORD)
        print("\n".join(problems) if problems else f"OK: {args.verify.name} matches {RECORD.relative_to(ROOT)}")
        return 1 if problems else 0
    if args.restore:
        count, differences = restore(args.restore, PROJECT, RECORD)
        print(f"Restored {count} files into {PROJECT.relative_to(ROOT)}")
        if differences:
            print("Warning: these archived files differ from the checkout; the archive was made at another commit:")
            print("\n".join(f"  {name}" for name in differences))
        return 0
    if args.status:
        print(status(PROJECT, RECORD))
        return 0
    if args.prune:
        moved, missing = prune(args.dest, RECORD)
        print(f"Moved {len(moved)} archives to the Trash: {', '.join(moved)}" if moved else "Nothing moved (D020 keeps the rest)")
        if missing:
            print(f"Not on this Mac, left unmarked: {', '.join(missing)} (offloaded by iCloud or deleted; download and prune again)")
        if moved:
            print("Next: python3 scripts/update_manifest.py, then commit unreal/archives.json and assets/manifest.json.")
        return 0
    if editor_running() and not args.allow_running_editor:
        parser.error("Unreal Editor is running; quit it so Content/ is fully saved, then archive")
    entry = archive(PROJECT, args.dest, RECORD, note=args.note, milestone=args.milestone)
    print(f"Archived {entry['files']} files to {entry['location']}/{entry['name']} "
          f"({entry['bytes']:,} bytes, SHA-256 {entry['sha256']}); recorded in {RECORD.relative_to(ROOT)}.")
    print("Next: python3 scripts/update_manifest.py, then commit unreal/archives.json and assets/manifest.json.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--verify", type=Path, metavar="ZIP")
    action.add_argument("--restore", type=Path, metavar="ZIP")
    action.add_argument("--status", action="store_true")
    action.add_argument("--prune", action="store_true", help="D020: keep the 3 newest and milestones, Trash the rest")
    parser.add_argument("--milestone", action="store_true", help="mark the new archive as kept by --prune (D020)")
    parser.add_argument("--note", default="", help="why this archive was made")
    parser.add_argument("--dest", type=Path, default=Path(os.environ.get("MODELO_ARCHIVE_DIR", DEST)))
    parser.add_argument("--allow-running-editor", action="store_true",
                        help="archive while Unreal runs (only if everything is saved)")
    args = parser.parse_args()
    if args.milestone and (args.verify or args.restore or args.status or args.prune):
        parser.error("--milestone only applies when making a new archive")
    try:
        return run(args, parser)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"archive_unreal: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
