"""S16 step 5 (D050, D055) in one line: put step 4's furniture and framed paintings into Unreal and take their pictures.
Run inside the Unreal Editor with L_House open (Output Log, Cmd box; Unreal opens on its startup level, so first
load_level("/Game/House/Maps/L_House")):

    py "<repo>/scripts/unreal/s16_step5.py" [--no-pictures]

Runs these scripts in order, each exactly as if its own line were pasted, and stops at the first failure. A script
that fails leaves the project as it was before it; a failed check (steps 2 and 4) stops the run but undoes nothing
the earlier steps saved. Both are safe to repeat (the look-dev is rebuilt from its file, and staging_place.py replaces
its actors only once every new one is placed), so the line can be run again after a fix:

1. lookdev_build.py: imports the nine paintings' textures into /Game/House/Textures/Art (each file checked against
   evidence/v3/s16-art/art-textures.json first) and makes MI_Staging_Cotton, MI_Staging_MatBoard and
   MI_Staging_Art01...09; as always it rebuilds the masters and every instance from unreal/lookdev/materials.json;
2. lookdev_assign.py --check: read only, the house's look-dev slots and Nanite fallbacks are unchanged (735/736 slots,
   floor fallback 5/5). Its report must say "passed", or this script stops here;
3. staging_place.py: imports the 28 S16 pieces (exports/staging/s16, checked against their build record), reuses
   S11's models, and places all 78 pieces of unreal/staging/staging.json in L_House_Staging, replacing the previous
   run's actors only once every new one is placed;
4. verify_house.py --allow Staging Lighting Render Site Plants: the house itself is unchanged. Every check in its
   report (work/unreal-house-verify.json) must pass (19/19), or this script stops here;
5. s11_views.py --spots s16-step5 --first-warmup 30: 22 spots of unreal/lookdev/views.json, Lit and World Normal, to
   work/s11-views-<UTC>/. They keep coming for a few minutes after this script returns; wait for the
   "s11_views: passed" line. A picture taken within about a minute of a look-dev rebuild can show cache artifacts
   (S15), so the usual order is --no-pictures first, then the s11_views.py line on its own a few minutes later.

Writes nothing of its own besides the log lines "s16_step5: ..."; each script writes its own report in work/.
"""
import argparse
import json
from pathlib import Path
import runpy
import sys
import time

import unreal

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "work"
HOUSE_VERIFY = WORK / "unreal-house-verify.json"  # verify_house.py's default --output
ALLOWED = ["Staging", "Lighting", "Render", "Site", "Plants"]


def assign_check_passed(started):
    """lookdev_assign.py --check logs a failure without raising: read the report it wrote since `started`."""
    reports = [p for p in WORK.glob("lookdev-assign-check-*.json") if p.stat().st_mtime >= started]
    if not reports:
        return "lookdev_assign.py --check wrote no report"
    newest = max(reports, key=lambda p: p.stat().st_mtime)
    report = json.loads(newest.read_text(encoding="utf-8"))
    if report.get("status") != "passed":
        return f"the look-dev check says {report.get('status')!r}: see {newest}"
    return None


def house_check_passed(started):
    """verify_house.py logs failed checks without raising: read its report, which must be this run's."""
    if not HOUSE_VERIFY.is_file() or HOUSE_VERIFY.stat().st_mtime < started:
        return f"verify_house.py did not write {HOUSE_VERIFY}"
    checks = json.loads(HOUSE_VERIFY.read_text(encoding="utf-8")).get("checks", [])
    failed = [c.get("name") for c in checks if c.get("status") != "passed"]
    if not checks or failed:
        return f"the house check failed {failed or 'with no checks'}: see {HOUSE_VERIFY}"
    return None


STEPS = [  # (script, options, gate run after it: returns None when passed, else why it failed)
    ("lookdev_build.py", [], None),
    ("lookdev_assign.py", ["--check"], assign_check_passed),
    ("staging_place.py", [], None),
    ("verify_house.py", ["--allow", *ALLOWED], house_check_passed),
    ("s11_views.py", ["--spots", "s16-step5", "--first-warmup", "30"], None),
]


def main():
    parser = argparse.ArgumentParser(prog="s16_step5.py")
    parser.add_argument("--no-pictures", action="store_true", help="stop after the house check")
    args = parser.parse_args(sys.argv[1:])
    steps = STEPS[:-1] if args.no_pictures else STEPS
    saved = list(sys.argv)
    try:
        for number, (script, options, gate) in enumerate(steps, 1):
            unreal.log(f"s16_step5: step {number}/{len(steps)} {script} {' '.join(options)}")
            sys.argv = [str(HERE / script), *options]
            started = time.time() - 1.0  # file times can trail the clock slightly
            try:
                runpy.run_path(str(HERE / script), run_name="__main__")
            except BaseException as error:  # SystemExit included: a script that exits has failed here
                unreal.log_error(f"s16_step5: stopped at step {number}/{len(steps)} ({script}): {error}")
                raise
            problem = gate(started) if gate else None
            if problem:
                unreal.log_error(f"s16_step5: stopped after step {number}/{len(steps)} ({script}): {problem}")
                raise RuntimeError(problem)
    finally:
        sys.argv = saved
    tail = "; pictures are being taken: wait for the 's11_views: passed' line" if not args.no_pictures else ""
    unreal.log(f"s16_step5: steps 1-{len(steps)} ran{tail}")


main()
