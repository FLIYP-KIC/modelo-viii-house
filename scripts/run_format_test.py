#!/usr/bin/env python3
"""Run the Blender-side FBX against USD comparison on collections of the master, read-only, auto-run scripts disabled."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAIN, EDITED = "work/format-test", "work/format-test/edited"  # read by scripts/unreal/s07b_format_test.py


def main():
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=project["master_model"])
    parser.add_argument("--collections", default="06 Ground floor - interior partitions;09 Kitchen laundry and bathroom fixtures",
                        help="collection names separated by ';' (09 holds the parented fixture parts)")
    parser.add_argument("--out", help=f"folder for the exported files, inside work/ (default {PLAIN}, or {EDITED} with --edit)")
    parser.add_argument("--record", help="default evidence/v3/format-test-record.json, or <out>/format-test-record.json with --edit")
    parser.add_argument("--edit", action="store_true", help="apply the S07b reimport edits before exporting; the record stays inside --out")
    args = parser.parse_args()
    args.out = args.out or (EDITED if args.edit else PLAIN)
    args.record = args.record or (f"{args.out}/format-test-record.json" if args.edit else "evidence/v3/format-test-record.json")
    model, out, record = ((ROOT / v).resolve() for v in (args.model, args.out, args.record))
    plain, edited, work = ((ROOT / v).resolve() for v in (PLAIN, EDITED, "work"))
    if not model.is_relative_to(ROOT) or not model.is_file() or model.suffix != ".blend":
        parser.error("--model must name an existing .blend inside this repository")
    if not out.is_relative_to(work) or out == work:
        parser.error("--out must be a folder inside work/")
    if not record.is_relative_to(ROOT) or record.relative_to(ROOT).parts[0] not in {"evidence", "work"} or record.suffix != ".json":
        parser.error("--record must be a .json under evidence/ or work/")
    if args.edit and (out == plain or not record.is_relative_to(out)):
        parser.error(f"--edit writes an edited copy: --out must not be {PLAIN}, and --record must be inside --out")
    if not args.edit and out == edited:
        parser.error(f"{EDITED} holds the edited copy; export the plain one elsewhere")
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        parser.error("Blender not found. Set BLENDER_BIN to the Blender executable; no test ran.")
    before = hashlib.sha256(model.read_bytes()).hexdigest()
    record.unlink(missing_ok=True)
    command = [str(blender), "--background", "--factory-startup", "--disable-autoexec", str(model), "--python-exit-code", "1",
               "--python", str(ROOT / "scripts/format_test.py"), "--", "--collections", args.collections,
               "--out", out.relative_to(ROOT).as_posix(), "--record", record.relative_to(ROOT).as_posix()] + (["--edit"] if args.edit else [])
    result = subprocess.run(command, cwd=ROOT)
    if hashlib.sha256(model.read_bytes()).hexdigest() != before:
        print(f"FAIL: {model.relative_to(ROOT)} changed during the test", file=sys.stderr)
        return 1
    if not record.is_file():
        print("Blender exited without writing a record", file=sys.stderr)
        return 1
    report = json.loads(record.read_text(encoding="utf-8"))
    report["input_sha256"] = before
    record.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for label, row in report.get("results", {}).items():
        print(label.upper(), {k: v for k, v in row.items() if k not in ("example_names_back", "parents_back", "mesh_name_examples", "material_name_examples")})
    print(report["status"].upper(), "; record", record.relative_to(ROOT), report.get("error", ""))
    return 0 if result.returncode == 0 and report["status"] == "ran" else 1


if __name__ == "__main__":
    sys.exit(main())
