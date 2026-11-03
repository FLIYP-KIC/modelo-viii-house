"""Save a test copy of the master with objects moved, stretched, deleted or renamed, for reimport tests (plans S03,
S09). Never saves over the master.

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \\
        assets/models/Modelo-VIII-reviewed-v3.1.blend --python-exit-code 1 --python scripts/make_test_revision.py -- \\
        --move "GF powder lavatory v2" 0.05 0 0 --output work/s03/Modelo-VIII-v3.1-s03-test.blend

Each option is repeatable, and at least one is needed:
- --move PREFIX DX DY DZ moves, in world space and in metres, every object of the master scene whose name starts
  with PREFIX;
- --stretch NAME AXIS DELTA moves the object's far face along a world axis (x, y or z) by DELTA metres: its vertices
  within 1 mm of its maximum on that axis (the object has no modifiers that change that, such as a rotation);
- --delete NAME removes the object;
- --rename OLD NEW renames the object (its mesh takes the new name at export, with stable_mesh_names).
The copy goes under work/ (ignored by Git; discard it once the test is recorded), with <output>.json beside it
listing every change.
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
parser.add_argument("--move", nargs=4, action="append", default=[], metavar=("PREFIX", "DX", "DY", "DZ"))
parser.add_argument("--stretch", nargs=3, action="append", default=[], metavar=("NAME", "AXIS", "DELTA"))
parser.add_argument("--delete", action="append", default=[], metavar="NAME")
parser.add_argument("--rename", nargs=2, action="append", default=[], metavar=("OLD", "NEW"))
parser.add_argument("--output", required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
output = (ROOT / args.output).resolve()
if not output.is_relative_to(ROOT / "work") or output.suffix != ".blend" or output == source:
    raise SystemExit("--output must be a new .blend under work/")
if not (args.move or args.stretch or args.delete or args.rename):
    raise SystemExit("give at least one of --move, --stretch, --delete, --rename")
scene = bpy.data.scenes[SCENE]


def named(name):
    found = scene.objects.get(name)
    if found is None:
        raise SystemExit(f"no object named {name!r}")
    return found


moved, stretched, deleted, renamed = [], [], [], []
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
for name, axis, delta in args.stretch:
    if axis not in ("x", "y", "z"):
        raise SystemExit(f"--stretch axis must be x, y or z, not {axis!r}")
    obj, i = named(name), "xyz".index(axis)
    if obj.type != "MESH":
        raise SystemExit(f"--stretch needs a mesh object; {name!r} is a {obj.type}")
    if obj.data.users > 1:
        obj.data = obj.data.copy()  # stretch this object only, not every user of the mesh
    to_world, to_local = obj.matrix_world, obj.matrix_world.inverted()
    far = max((to_world @ v.co)[i] for v in obj.data.vertices)
    count = 0
    for vertex in obj.data.vertices:
        point = to_world @ vertex.co
        if point[i] > far - 0.001:
            point[i] += float(delta)
            vertex.co = to_local @ point
            count += 1
    obj.data.update()
    stretched.append({"object": name, "axis": axis, "delta_m": float(delta), "vertices_moved": count})
for name in args.delete:
    obj = named(name)
    if obj.children:
        raise SystemExit(f"{name!r} has children; delete those first or choose another object")
    bpy.data.objects.remove(obj)
    deleted.append(name)
for old, new in args.rename:
    if bpy.data.objects.get(new) is not None:  # any scene: Blender would add a .001 suffix
        raise SystemExit(f"an object named {new!r} already exists")
    named(old).name = new
    renamed.append({"from": old, "to": new})
output.parent.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False, copy=True, compress=True)
output.with_suffix(".json").write_text(json.dumps({"source": source.relative_to(ROOT).as_posix(), "moved": moved,
                                                  "stretched": stretched, "deleted": deleted, "renamed": renamed}, indent=1) + "\n")
print("TEST REVISION", output.relative_to(ROOT), "moved", [m["object"] for m in moved], "stretched",
      [s["object"] for s in stretched], "deleted", deleted, "renamed", renamed)
