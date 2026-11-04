#!/usr/bin/env python3
"""Export every group of a house export (plan S08) with run_fbx_export.py, then check the groups against each other.

    python3 scripts/run_house_export.py [--groups exports/house-v3.1/groups.json] [--only 01 04]
    python3 scripts/run_house_export.py --only 04 06 --model work/<test>.blend --records work/<test>-records   (a test)

Each group's spec is exported in its own background Blender run, exactly as `run_fbx_export.py --spec <spec>` would.
Afterwards the records are compared: no object may be exported by two groups, the 1 m cube must be in exactly one,
and every record must come from the same master file (same SHA-256). Each exported group is also compared with
its previous committed record: objects added, removed, or changed (bounds beyond 0.1 mm, shape, materials, parent,
mesh or type; shape needs a "geometry" fingerprint in both records). A group whose FBX on disk no longer matches
its committed record (a test export overwrote it) is listed too. "changed_groups" is what Unreal must reimport to
match the master (plan S09). Writes <groups folder>/export-summary.json.

A test export (--model, a test copy of the master under work/, with --records, a folder under work/) writes each
record and the summary into that folder, compares with the committed records, and leaves them in place. It still
overwrites the groups' FBX files, which Unreal reimports from: when the test is over, export those groups again from
the master (plan S09, docs/UPDATE_RUNBOOK.md).
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CUBE = "SCALE_REF_1m_cube"
BOUNDS_TOLERANCE_M = 0.0001
COMPARED = ("type", "parent", "mesh", "materials")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def under_exports(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT / "exports"):
        raise ValueError(f"{relative} is not under exports/")
    return path


def object_changes(old, new):
    """Objects added, removed or changed between two export records' object lists."""
    before, after = {o["name"]: o for o in old}, {o["name"]: o for o in new}
    changed = []
    for name in sorted(before.keys() & after.keys()):
        a, b = before[name], after[name]
        moved = (a.get("bounds_m") is None) != (b.get("bounds_m") is None) or (a.get("bounds_m") and max(
            abs(x - y) for corner_a, corner_b in zip(a["bounds_m"], b["bounds_m"]) for x, y in zip(corner_a, corner_b)) > BOUNDS_TOLERANCE_M)
        reshaped = "geometry" in a and "geometry" in b and a["geometry"] != b["geometry"]
        if moved or reshaped or any(a.get(k) != b.get(k) for k in COMPARED):
            changed.append(name)
    return {"added": sorted(after.keys() - before.keys()), "removed": sorted(before.keys() - after.keys()), "changed": changed}


def record_path(group, records):
    """The group's committed export record, or its test record in --records."""
    if records:
        return records / f"{group['id']}-export-record.json"
    spec = json.loads(under_exports(group["spec"]).read_text(encoding="utf-8"))
    return under_exports(spec["output_record"])


def summarise(house, groups_path, changes, records=None):
    rows, owners, checks = [], {}, []
    for group in house["groups"]:
        path = record_path(group, records)
        if records and not path.is_file():  # a test exports only some groups; the others keep their committed records
            path = record_path(group, None)
        record = json.loads(path.read_text(encoding="utf-8"))
        objects = record.get("objects", [])
        for obj in objects:
            owners.setdefault(obj["name"], []).append(group["id"])
        rows.append({"id": group["id"], "status": record["status"], "input_sha256": record["input_sha256"],
                     "objects": len(objects), "meshes": sum(o["type"] == "MESH" for o in objects),
                     "empties": sum(o["type"] == "EMPTY" for o in objects),
                     "converted_from_curve": sum(o.get("converted_from_curve", False) for o in objects),
                     "skipped_hidden": record.get("skipped_hidden", []), "fbx": record.get("fbx", {})})
    twice = {name: ids for name, ids in owners.items() if len(ids) > 1}
    checks.append({"name": "every_group_passed", "passed": all(r["status"] == "passed" for r in rows),
                   "actual": [r["id"] for r in rows if r["status"] != "passed"]})
    checks.append({"name": "no_object_in_two_groups", "passed": not twice, "actual": twice})
    checks.append({"name": "scale_reference_in_one_group", "passed": len(owners.get(CUBE, [])) == 1, "actual": owners.get(CUBE, [])})
    sources = sorted({r["input_sha256"] for r in rows})
    if not records:  # a test mixes its copy's records with the master's
        checks.append({"name": "one_master_file", "passed": len(sources) == 1, "actual": sources})
    changed_groups = sorted(gid for gid, c in changes.items() if c is None or any(c.values()))  # values: lists, or True
    summary = {"schema_version": 1, "house": house["id"], "groups_file": groups_path.relative_to(ROOT).as_posix(),
               "totals": {"objects": sum(r["objects"] for r in rows), "meshes": sum(r["meshes"] for r in rows),
                          "empties": sum(r["empties"] for r in rows)},
               "checks": checks, "groups": rows,
               "changes_since_previous_export": changes, "changed_groups": changed_groups,
               "status": "passed" if all(c["passed"] for c in checks) else "failed"}
    output = (records or groups_path.parent) / "export-summary.json"
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary, output


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    parser.add_argument("--only", nargs="+", metavar="ID", help="export only these group ids (the summary still reads every record)")
    parser.add_argument("--model", help="a test copy of the master under work/ (needs --records and --only)")
    parser.add_argument("--records", help="folder under work/ for a test's records and summary")
    args = parser.parse_args()
    records = (ROOT / args.records).resolve() if args.records else None
    if bool(args.model) != bool(records) or (records and not args.only):
        parser.error("a test export needs --model, --records and --only together")
    if records and not (records.is_relative_to(ROOT / "work") and (ROOT / args.model).resolve().is_relative_to(ROOT / "work")):
        parser.error("--model and --records must be under work/")
    groups_path = (ROOT / args.groups).resolve()
    if not groups_path.is_relative_to(ROOT / "exports") or not groups_path.is_file():
        parser.error("--groups must name an existing JSON file under exports/")
    house = json.loads(groups_path.read_text(encoding="utf-8"))
    known = [g["id"] for g in house["groups"]]
    unknown = sorted(set(args.only or []) - set(known))
    if unknown:
        parser.error(f"unknown group ids {unknown}; known: {known}")
    if records:
        records.mkdir(parents=True, exist_ok=True)
    ((records or groups_path.parent) / "export-summary.json").unlink(missing_ok=True)  # a failed run must not leave the old one
    failed, changes = [], {}
    for group in house["groups"]:
        if args.only and group["id"] not in args.only:
            continue
        committed, record = record_path(group, None), record_path(group, records)
        old = json.loads(committed.read_text(encoding="utf-8")) if committed.is_file() else None
        previous = old.get("objects", []) if old else None
        spec = json.loads(under_exports(group["spec"]).read_text(encoding="utf-8"))
        fbx = under_exports(spec["output_fbx"])
        stale = bool(old) and not records and (not fbx.is_file() or sha256(fbx) != old.get("fbx", {}).get("sha256"))
        record.unlink(missing_ok=True)  # a failed run must not leave the old record to summarise
        test = ["--model", args.model, "--record", record.relative_to(ROOT).as_posix()] if records else []
        result = subprocess.run([sys.executable, str(ROOT / "scripts/run_fbx_export.py"), "--spec", group["spec"], *test], cwd=ROOT)
        if result.returncode:
            failed.append(group["id"])
        elif record.is_file():  # None: no previous record, so the whole group is new
            new = json.loads(record.read_text(encoding="utf-8")).get("objects", [])
            changes[group["id"]] = object_changes(previous, new) if previous is not None else None
            if stale and changes[group["id"]] is not None:  # Unreal may hold what a test export left in that FBX
                changes[group["id"]]["fbx_on_disk_differed_from_record"] = True
    try:
        summary, output = summarise(house, groups_path, changes, records)
    except FileNotFoundError as exc:
        print(f"Cannot summarise: a group has no record ({exc.filename}); its export failed or never ran", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Cannot summarise: {exc}", file=sys.stderr)
        return 1
    for check in summary["checks"]:
        print(("PASS" if check["passed"] else "FAIL") + f": {check['name']} {check['actual'] if not check['passed'] else ''}")
    for gid, change in summary["changes_since_previous_export"].items():
        if change is None or any(change.values()):
            names = [n for v in change.values() if isinstance(v, list) for n in v] if change else []
            print(f"CHANGED group {gid}: " + ("new group" if change is None else
                  ", ".join(k if v is True else f"{len(v)} {k}" for k, v in change.items() if v) + f" {names[:5]}"))
    print(f"Groups to reimport in Unreal: {summary['changed_groups'] or 'none'}")
    print(f"{summary['status'].upper()}: {len(summary['groups'])} groups, {summary['totals']['meshes']} meshes; summary {output.relative_to(ROOT)}")
    return 0 if summary["status"] == "passed" and not failed else 1


if __name__ == "__main__":
    sys.exit(main())
