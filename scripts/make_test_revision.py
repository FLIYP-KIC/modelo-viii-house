"""Save a test copy of the master with objects moved, for reimport tests (plan S03). Never saves over the master.

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \\
        assets/models/Modelo-VIII-reviewed-v3.1.blend --python-exit-code 1 --python scripts/make_test_revision.py -- \\
        --move "GF powder lavatory v2" 0.05 0 0 --output work/s03/Modelo-VIII-v3.1-s03-test.blend

--move PREFIX DX DY DZ moves, in world space and in metres, every object of the master scene whose name starts
with PREFIX (repeatable). The copy goes under work/ (ignored by Git; discard it once the test is recorded), with
<output>.json beside it listing what moved.
"""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
SCENE = "Modelo VIII - Architectural Model"
parser = argparse.ArgumentParser()
parser.add_argument("--move", nargs=4, action="append", required=True, metavar=("PREFIX", "DX", "DY", "DZ"))
parser.add_argument("--output", required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
output = (ROOT / args.output).resolve()
if not output.is_relative_to(ROOT / "work") or output.suffix != ".blend" or output == source:
    raise SystemExit("--output must be a new .blend under work/")
scene = bpy.data.scenes[SCENE]
moved = []
for prefix, *offset in args.move:
    delta = Vector([float(v) for v in offset])
    targets = [o for o in scene.objects if o.name.startswith(prefix)]
    if not targets:
        raise SystemExit(f"no object starts with {prefix!r}")
    for obj in targets:
        if obj.parent and obj.parent in targets:
            continue  # moves with its parent
        obj.matrix_world = Matrix.Translation(delta) @ obj.matrix_world
        moved.append({"object": obj.name, "offset_m": list(delta)})
output.parent.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False, copy=True, compress=True)
output.with_suffix(".json").write_text(json.dumps({"source": source.relative_to(ROOT).as_posix(), "moved": moved}, indent=1) + "\n")
print("TEST REVISION", output.relative_to(ROOT), "moved", [m["object"] for m in moved])
