"""S15 step 2 (D045) in one line: put the site into Unreal and take its pictures. Run inside the Unreal Editor with
L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/s15_site_step2.py" [--no-pictures]

Runs these scripts in order, each exactly as if its own line were pasted, and stops at the first failure (each one
leaves the project as it was when it fails, so the line can be run again after a fix):

1. lookdev_build.py: makes the three new site instances (MI_Site_DryGround, MI_Site_Lawn, MI_Site_Asphalt) and, as
   always, rebuilds the masters and every instance from unreal/lookdev/materials.json;
2. staging_place.py --staging unreal/site/site.json: imports the two site models (exports/site/s15, checked against
   their build record) and places them in the sub-level L_House_Site;
3. staging_place.py --staging unreal/site/plants.json (S15 step 3 part 3, D047): imports the five Poly Haven plants
   (checked against their download record), puts the cut-out leaf materials on them (LOOK-005) and places them in
   L_House_Plants;
4. apply_mesh_rules.py --content /Game/House/Site: exact-shape collision ("complex as simple"), so in Play mode the
   ground and paving carry the walker and the ground's outline does not wall in the house, and Nanite on;
5. apply_mesh_rules.py --content /Game/House/Plants --no-collision --preserve-area: the plants with no collision,
   Nanite on and keeping their leaves' area with distance;
6. lighting_place.py --look day: the sun for the house's new facing (lighting.json plan_y_bearing_deg 188);
7. verify_house.py --allow Staging Lighting Render Site Plants: the house itself is unchanged;
8. s11_views.py --spots s15 --first-warmup 30: eight pictures to work/s11-views-<UTC>/. They keep coming for a few
   minutes after this script returns; wait for the "s11_views: passed" line.

Writes nothing of its own besides the log lines "s15_site_step2: ..."; each script writes its own report in work/.
"""
import argparse
from pathlib import Path
import runpy
import sys

import unreal

HERE = Path(__file__).resolve().parent
STEPS = [
    ("lookdev_build.py", []),
    ("staging_place.py", ["--staging", "unreal/site/site.json"]),
    ("staging_place.py", ["--staging", "unreal/site/plants.json"]),
    ("apply_mesh_rules.py", ["--content", "/Game/House/Site"]),
    ("apply_mesh_rules.py", ["--content", "/Game/House/Plants", "--no-collision", "--preserve-area"]),
    ("lighting_place.py", ["--look", "day"]),
    ("verify_house.py", ["--allow", "Staging", "Lighting", "Render", "Site", "Plants"]),
    ("s11_views.py", ["--spots", "s15", "--first-warmup", "30"]),
]


def main():
    parser = argparse.ArgumentParser(prog="s15_site_step2.py")
    parser.add_argument("--no-pictures", action="store_true", help="stop after the house check")
    args = parser.parse_args(sys.argv[1:])
    steps = STEPS[:-1] if args.no_pictures else STEPS
    saved = list(sys.argv)
    try:
        for number, (script, options) in enumerate(steps, 1):
            unreal.log(f"s15_site_step2: step {number}/{len(steps)} {script} {' '.join(options)}")
            sys.argv = [str(HERE / script), *options]
            try:
                runpy.run_path(str(HERE / script), run_name="__main__")
            except BaseException as error:  # SystemExit included: a script that exits has failed here
                unreal.log_error(f"s15_site_step2: stopped at step {number}/{len(steps)} ({script}): {error}")
                raise
    finally:
        sys.argv = saved
    tail = "; pictures are being taken: wait for the 's11_views: passed' line" if not args.no_pictures else ""
    unreal.log(f"s15_site_step2: steps 1-{len(steps)} ran{tail}")


main()
