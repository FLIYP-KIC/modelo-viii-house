#!/usr/bin/env python3
"""Launch a non-mutating Blender audit, with embedded automatic scripts disabled."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=project["master_model"])
    parser.add_argument("--output", default="work/blender-audit.json")
    args = parser.parse_args()
    model = (ROOT / args.model).resolve()
    output = (ROOT / args.output).resolve()
    if not model.is_relative_to(ROOT) or not model.is_file() or model.suffix != ".blend":
        parser.error("--model must name an existing .blend inside this repository")
    if not output.is_relative_to(ROOT) or output.suffix != ".json" or output.relative_to(ROOT).parts[0] not in {"work", "evidence"}:
        parser.error("--output must be a JSON report under work/ or evidence/")
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        parser.error("Blender not found. Set BLENDER_BIN to the Blender executable; no model audit ran.")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [str(blender), "--background", "--factory-startup", "--disable-autoexec", str(model), "--python-exit-code", "1", "--python", str(ROOT / "scripts/blender_audit.py"), "--", "--output", str(output)]
    print("Auditing", model.relative_to(ROOT), flush=True)
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        return result.returncode
    if not output.is_file():
        print("Blender exited without producing an audit report", file=sys.stderr)
        return 1
    report = json.loads(output.read_text(encoding="utf-8"))
    print(f"{report['status'].upper()}: {len(report['checks'])} checks; report {output.relative_to(ROOT)}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
