#!/usr/bin/env python3
"""Launch a spec-driven FBX export of the master model, with embedded automatic scripts disabled."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOTS = {"exports", "work"}


def inside(path, roots):
    return path.is_relative_to(ROOT) and path.relative_to(ROOT).parts[0] in roots


def main():
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="export spec JSON under exports/")
    parser.add_argument("--model", default=project["master_model"])
    parser.add_argument("--record", help="write the record here instead of the spec's output_record (exports/ or work/)")
    args = parser.parse_args()
    spec_path = (ROOT / args.spec).resolve()
    model = (ROOT / args.model).resolve()
    if not inside(spec_path, {"exports"}) or not spec_path.is_file() or spec_path.suffix != ".json":
        parser.error("--spec must name an existing JSON file under exports/")
    if not model.is_relative_to(ROOT) or not model.is_file() or model.suffix != ".blend":
        parser.error("--model must name an existing .blend inside this repository")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    fbx = (ROOT / spec["output_fbx"]).resolve()
    record = (ROOT / (args.record or spec["output_record"])).resolve()
    if not inside(fbx, OUTPUT_ROOTS) or fbx.suffix != ".fbx":
        parser.error("output_fbx must be an .fbx under exports/ or work/")
    if not inside(record, OUTPUT_ROOTS) or record.suffix != ".json":
        parser.error("output_record must be a .json under exports/ or work/")
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        parser.error("Blender not found. Set BLENDER_BIN to the Blender executable; no export ran.")
    command = [str(blender), "--background", "--factory-startup", "--disable-autoexec", str(model), "--python-exit-code", "1", "--python", str(ROOT / "scripts/fbx_export.py"), "--", "--spec", spec_path.relative_to(ROOT).as_posix()] + (["--record", record.relative_to(ROOT).as_posix()] if args.record else [])
    print("Exporting", model.relative_to(ROOT), "with", spec_path.relative_to(ROOT), flush=True)
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        return result.returncode
    if not record.is_file():
        print("Blender exited without producing an export record", file=sys.stderr)
        return 1
    report = json.loads(record.read_text(encoding="utf-8"))
    print(f"{report['status'].upper()}: {len(report['checks'])} checks; FBX {fbx.relative_to(ROOT)}; record {record.relative_to(ROOT)}")
    if args.record:
        print(f"Note: {fbx.relative_to(ROOT)} was overwritten too. When the test is over, re-export from the master "
              f"without --record so the FBX matches {spec['output_record']} again.")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
