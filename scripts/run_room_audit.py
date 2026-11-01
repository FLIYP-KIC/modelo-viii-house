#!/usr/bin/env python3
"""Launch the non-mutating room audit, with embedded automatic scripts disabled."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def inside(path, roots):
    return path.is_relative_to(ROOT) and path.relative_to(ROOT).parts[0] in roots


def main():
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=project["master_model"])
    parser.add_argument("--spec", default="evidence/v3/room-expectations.json")
    parser.add_argument("--output", default="work/room-audit.json")
    args = parser.parse_args()
    model = (ROOT / args.model).resolve()
    spec = (ROOT / args.spec).resolve()
    output = (ROOT / args.output).resolve()
    if not model.is_relative_to(ROOT) or not model.is_file() or model.suffix != ".blend":
        parser.error("--model must name an existing .blend inside this repository")
    if not inside(spec, {"evidence", "work"}) or not spec.is_file():
        parser.error("--spec must be an existing JSON file under evidence/ or work/")
    if not inside(output, {"evidence", "work"}) or output.suffix != ".json":
        parser.error("--output must be a JSON report under work/ or evidence/")
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        parser.error("Blender not found. Set BLENDER_BIN to the Blender executable; no room audit ran.")
    command = [str(blender), "--background", "--factory-startup", "--disable-autoexec", str(model), "--python-exit-code", "1",
               "--python", str(ROOT / "scripts/room_audit.py"), "--", "--spec", str(spec.relative_to(ROOT)),
               "--output", str(output.relative_to(ROOT))]
    print("Room audit of", model.relative_to(ROOT), flush=True)
    result = subprocess.run(command, cwd=ROOT)
    if not output.is_file():
        print("Blender exited without producing a room audit report", file=sys.stderr)
        return 1
    report = json.loads(output.read_text(encoding="utf-8"))
    print(f"{report['status'].upper()}: {report.get('summary')}; report {output.relative_to(ROOT)}")
    for row in report.get("results", []):
        if row["status"] != "ok":
            detail = row.get("actual_ft_in") or row.get("error") or (f"not found: {row['missing']}" if row.get("missing") else f"{row.get('actual')} matching objects")
            print(f"  {row['status']:7} {row['id']:6} {row['area']}: {row['what']} expected {row['expected']}, got {detail}")
    return 0 if result.returncode == 0 and report["status"] == "ran" else 1


if __name__ == "__main__":
    sys.exit(main())
