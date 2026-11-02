#!/usr/bin/env python3
"""Build the v3 master from the v2 master in background Blender, with embedded automatic scripts disabled.

The input file is opened read-only and must keep its SHA-256; the new model is saved separately.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def inside(path, roots):
    return path.is_relative_to(ROOT) and len(path.relative_to(ROOT).parts) > 1 and path.relative_to(ROOT).parts[0] in roots


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="assets/models/Modelo-VIII-reviewed-v2.blend")
    parser.add_argument("--output", default="assets/models/Modelo-VIII-reviewed-v3.blend")
    parser.add_argument("--record", default="evidence/v3/build-v3-record.json")
    parser.add_argument("--previews", default="", help="folder under assets/ or work/ for the floor previews; omit to skip rendering")
    parser.add_argument("--force", action="store_true", help="replace an existing output model")
    args = parser.parse_args()
    source, output, record = ((ROOT / value).resolve() for value in (args.source, args.output, args.record))
    if not source.is_relative_to(ROOT) or not source.is_file() or source.suffix != ".blend":
        parser.error("--source must name an existing .blend inside this repository")
    allowed = (inside(output, {"work"}) or (output.parent == ROOT / "assets/models" and output.name.startswith("Modelo-VIII-reviewed-v3")))
    if output == source or not allowed or output.suffix != ".blend" or (output.exists() and os.path.samefile(output, source)):
        parser.error("--output must be a .blend under work/ or assets/models/Modelo-VIII-reviewed-v3*.blend, never the source")
    if output.exists() and not args.force:
        parser.error(f"{output.relative_to(ROOT)} exists; pass --force to rebuild it")
    if not inside(record, {"evidence", "work"}) or record.suffix != ".json":
        parser.error("--record must be a .json under evidence/ or work/")
    previews = (ROOT / args.previews).resolve() if args.previews else None
    if previews and not inside(previews / "x", {"assets", "work"}):
        parser.error("--previews must be a folder under assets/ or work/")
    candidates = [os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    blender = next((value for value in candidates if value and Path(value).is_file()), None)
    if not blender:
        parser.error("Blender not found. Set BLENDER_BIN to the Blender executable; nothing was built.")
    before = digest(source)
    record.unlink(missing_ok=True)  # never report a previous run's record as this one's
    command = [str(blender), "--background", "--factory-startup", "--disable-autoexec", str(source), "--python-exit-code", "1",
               "--python", str(ROOT / "scripts/build_v3.py"), "--", "--output", output.relative_to(ROOT).as_posix(),
               "--record", record.relative_to(ROOT).as_posix(),
               "--previews", previews.relative_to(ROOT).as_posix() if previews else ""]
    print("Building", output.relative_to(ROOT), "from", source.relative_to(ROOT), flush=True)
    result = subprocess.run(command, cwd=ROOT)
    if digest(source) != before:
        print(f"FAIL: {source.relative_to(ROOT)} changed during the build", file=sys.stderr)
        return 1
    if not record.is_file():
        print("Blender exited without writing a build record", file=sys.stderr)
        return 1
    report = json.loads(record.read_text(encoding="utf-8"))
    built = result.returncode == 0 and report.get("status") == "built" and output.is_file()
    report["input_sha256"] = before
    if built:
        report["output_sha256"] = digest(output)
    else:
        report["status"] = "failed"
    record.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status'].upper()}: {len(report.get('changes', []))} changes; record {record.relative_to(ROOT)}")
    if report.get("error"):
        print("  error:", report["error"], file=sys.stderr)
    return 0 if built else 1


if __name__ == "__main__":
    sys.exit(main())
