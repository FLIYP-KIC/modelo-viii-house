#!/usr/bin/env python3
"""Build one set of staging pieces (S11 D028; S16 D050-D053) in background Blender: an empty scene (--factory-startup,
embedded automatic scripts disabled), never the house master. Writes exports/staging/<set>/<piece>.glb and its record.

    python3 scripts/run_staging_build.py              the S11 pieces (exports/staging/s11)
    python3 scripts/run_staging_build.py --set s16    the S16 furniture and paintings (exports/staging/s16)

Each set has its own folder and record, so building one never changes the other's files.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from staging_pieces import BUILDS  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Build one set of staging pieces in background Blender.")
    parser.add_argument("--set", default="s11", choices=sorted(BUILDS))
    args = parser.parse_args()
    output, record_name = BUILDS[args.set]["output"], BUILDS[args.set]["record"]
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        print("Blender not found. Set BLENDER_BIN to the Blender executable; nothing was built.", file=sys.stderr)
        return 1
    record = ROOT / record_name
    record.unlink(missing_ok=True)  # never report a previous run's record as this one's
    command = [blender, "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
               "--python", str(ROOT / "scripts" / "staging_build.py"), "--", "--set", args.set, "--output", output,
               "--record", record_name]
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
    print(f"BUILT: {len(report['pieces'])} pieces; record {record_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
