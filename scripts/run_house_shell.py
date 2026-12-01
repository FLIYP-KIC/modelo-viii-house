#!/usr/bin/env python3
"""Write assets/site/house-shell.json, the house's outside for the S15 step 3 neighbours (D047), by opening the v3.1
master read-only in background Blender (factory settings, embedded scripts disabled); scripts/house_shell.py never
saves it. Run again after the master changes (scripts/test_site.py compares the master's SHA-256):

    python3 scripts/run_house_shell.py
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = "assets/site/house-shell.json"


def main():
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        print("Blender not found. Set BLENDER_BIN to the Blender executable; nothing was written.", file=sys.stderr)
        return 1
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    output = ROOT / OUTPUT
    before = output.read_bytes() if output.is_file() else None
    command = [blender, "--background", "--factory-startup", "--disable-autoexec", str(ROOT / project["master_model"]),
               "--python-exit-code", "1", "--python", str(ROOT / "scripts" / "house_shell.py"), "--", "--output", OUTPUT]
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode != 0 or not output.is_file():  # house_shell.py writes all or nothing, so the old file stands
        print(f"FAILED: Blender exit code {result.returncode}; {OUTPUT} not replaced", file=sys.stderr)
        return 1
    shell = json.loads(output.read_text(encoding="utf-8"))
    counts, (low, high) = shell["counts"], shell["bounds_m"]
    size = " x ".join(f"{h - lo:.2f}" for lo, h in zip(low, high))
    print(f"WROTE {OUTPUT}: {counts['objects']} objects, {counts['vertices']} vertices, {counts['faces']} faces, "
          f"{size} m; materials {shell['materials']}" + ("" if before is None or before != output.read_bytes() else " (unchanged)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
