#!/usr/bin/env python3
"""Build the S11 staging pieces (D028) in background Blender: an empty scene (--factory-startup, embedded automatic
scripts disabled), never the house master. Writes exports/staging/s11/<piece>.glb and its record.

    python3 scripts/run_staging_build.py
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = "exports/staging/s11"
RECORD = "exports/staging/s11/staging-build-record.json"


def main():
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        print("Blender not found. Set BLENDER_BIN to the Blender executable; nothing was built.", file=sys.stderr)
        return 1
    record = ROOT / RECORD
    record.unlink(missing_ok=True)  # never report a previous run's record as this one's
    command = [blender, "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
               "--python", str(ROOT / "scripts" / "staging_build.py"), "--", "--output", OUTPUT, "--record", RECORD]
    result = subprocess.run(command, cwd=ROOT)
    if not record.is_file():
        print("Blender exited without writing a record", file=sys.stderr)
        return 1
    report = json.loads(record.read_text(encoding="utf-8"))
    if result.returncode != 0 or report.get("status") != "built":
        print("FAILED:", report.get("error", f"exit code {result.returncode}"), file=sys.stderr)
        return 1
    for piece in report["pieces"]:
        low, high = piece["bounds_m"]
        size = " x ".join(f"{(h - lo) * 100:.0f}" for lo, h in zip(low, high))
        print(f"  {piece['piece']}: {size} cm, {piece['vertices']} vertices, {piece['bytes']:,} bytes")
    print(f"BUILT: {len(report['pieces'])} pieces; record {RECORD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
