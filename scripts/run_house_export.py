#!/usr/bin/env python3
"""Export every group of a house export (plan S08) with run_fbx_export.py, then check the groups against each other.

    python3 scripts/run_house_export.py [--groups exports/house-v3.1/groups.json] [--only 01 04]

Each group's spec is exported in its own background Blender run, exactly as `run_fbx_export.py --spec <spec>` would.
Afterwards the records are compared: no object may be exported by two groups, the 1 m cube must be in exactly one,
and every record must come from the same master file (same SHA-256). Writes <groups folder>/export-summary.json.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CUBE = "SCALE_REF_1m_cube"


def under_exports(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT / "exports"):
        raise ValueError(f"{relative} is not under exports/")
    return path


def summarise(house, groups_path):
    rows, owners, checks = [], {}, []
    for group in house["groups"]:
        spec = json.loads(under_exports(group["spec"]).read_text(encoding="utf-8"))
        record = json.loads(under_exports(spec["output_record"]).read_text(encoding="utf-8"))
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
    checks.append({"name": "one_master_file", "passed": len(sources) == 1, "actual": sources})
    summary = {"schema_version": 1, "house": house["id"], "groups_file": groups_path.relative_to(ROOT).as_posix(),
               "totals": {"objects": sum(r["objects"] for r in rows), "meshes": sum(r["meshes"] for r in rows),
                          "empties": sum(r["empties"] for r in rows)},
               "checks": checks, "groups": rows,
               "status": "passed" if all(c["passed"] for c in checks) else "failed"}
    output = groups_path.parent / "export-summary.json"
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary, output


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    parser.add_argument("--only", nargs="+", metavar="ID", help="export only these group ids (the summary still reads every record)")
    args = parser.parse_args()
    groups_path = (ROOT / args.groups).resolve()
    if not groups_path.is_relative_to(ROOT / "exports") or not groups_path.is_file():
        parser.error("--groups must name an existing JSON file under exports/")
    house = json.loads(groups_path.read_text(encoding="utf-8"))
    known = [g["id"] for g in house["groups"]]
    unknown = sorted(set(args.only or []) - set(known))
    if unknown:
        parser.error(f"unknown group ids {unknown}; known: {known}")
    (groups_path.parent / "export-summary.json").unlink(missing_ok=True)  # a failed run must not leave the old one
    failed = []
    for group in house["groups"]:
        if args.only and group["id"] not in args.only:
            continue
        spec = json.loads(under_exports(group["spec"]).read_text(encoding="utf-8"))
        under_exports(spec["output_record"]).unlink(missing_ok=True)  # a failed run must not leave the old record to summarise
        result = subprocess.run([sys.executable, str(ROOT / "scripts/run_fbx_export.py"), "--spec", group["spec"]], cwd=ROOT)
        if result.returncode:
            failed.append(group["id"])
    try:
        summary, output = summarise(house, groups_path)
    except FileNotFoundError as exc:
        print(f"Cannot summarise: a group has no record ({exc.filename}); its export failed or never ran", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Cannot summarise: {exc}", file=sys.stderr)
        return 1
    for check in summary["checks"]:
        print(("PASS" if check["passed"] else "FAIL") + f": {check['name']} {check['actual'] if not check['passed'] else ''}")
    print(f"{summary['status'].upper()}: {len(summary['groups'])} groups, {summary['totals']['meshes']} meshes; summary {output.relative_to(ROOT)}")
    return 0 if summary["status"] == "passed" and not failed else 1


if __name__ == "__main__":
    sys.exit(main())
