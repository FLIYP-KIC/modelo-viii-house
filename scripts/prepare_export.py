"""Export-readiness stage (plan S07): make v3 clean to export, saving a new revision. Run through run_build_v3.py --stage export.

On the master scene's meshes only: rename mesh data to the object name (stable Unreal asset names),
write a world-space box projection at 1 UV unit = 1 m on architecture (and on any other mesh without
UVs), recalculate face normals outward on closed meshes, and list non-manifold walls and walls thinner than 10 cm.
Geometry does not move. The input file is never saved.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
SCENE = "Modelo VIII - Architectural Model"
ARCHITECTURE = ("01 ", "02 ", "03 ", "04 ", "05 ", "06 ", "07 ", "08 ", "10 ")  # box-projected; fixtures keep their UVs
WALL_WORDS = ("| wall", "sill wall", "nib", "partition", "parapet", "| jamb return", "| head wall", "column", "pier")
MIN_WALL_M = 0.10
parser = argparse.ArgumentParser()
parser.add_argument("--output", required=True)
parser.add_argument("--record", required=True)
parser.add_argument("--previews", default="")  # accepted for the shared launcher; this stage renders nothing
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
scene = bpy.data.scenes[SCENE]
bpy.context.window.scene = scene


def meshes():
    return [o for o in scene.objects if o.type == "MESH"]


def is_architecture(o):
    return any(c.name.startswith(ARCHITECTURE) for c in o.users_collection)


def remove_empty():
    """Mesh objects with no vertices (v2 leftovers) would export as empty assets; remove and record them."""
    empty = [o for o in meshes() if not o.data.vertices]
    names = [o.name for o in empty]
    for o in empty:
        data = o.data
        bpy.data.objects.remove(o)
        if data.users == 0:
            bpy.data.meshes.remove(data)
    return names


def rename_data():
    """Mesh data takes its object's name; a different mesh already holding that name is renamed out of the way first."""
    renamed, freed = 0, 0
    for o in meshes():
        if o.data.name == o.name:
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        holder = bpy.data.meshes.get(o.name)
        if holder is not None and holder is not o.data:
            holder.name = o.name + " | not master"
            freed += 1
        o.data.name = o.name
        renamed += 1
    mismatched = [o.name for o in meshes() if o.data.name != o.name]
    return {"renamed": renamed, "other_meshes_renamed_to_free_a_name": freed, "mismatches_after": mismatched}


def box_project(o, bm):
    """World-space cube projection: each face maps the two world axes across its dominant normal, 1 UV unit = 1 m."""
    layer = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    to_world, turn = o.matrix_world, o.matrix_world.to_3x3()
    for face in bm.faces:
        normal = turn @ face.normal
        axis = max(range(3), key=lambda i: abs(normal[i]))
        u, v = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[axis]
        for loop in face.loops:
            point = to_world @ loop.vert.co
            loop[layer].uv = (point[u], point[v])


def uvs_and_normals():
    projected, kept, flipped, open_walls, inward = [], 0, {}, [], []
    for o in meshes():
        bm = bmesh.new()
        bm.from_mesh(o.data)
        closed = all(e.is_manifold for e in bm.edges)
        if closed and bm.calc_volume(signed=True) < 0:  # a cavity body (e.g. a sink bowl) or an inverted solid: leave it, report it
            inward.append(o.name)
        elif closed:  # open surfaces (glass, water, labels) keep their authored normals
            before = [f.normal.copy() for f in bm.faces]
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            turned = sum(1 for f, n in zip(bm.faces, before) if f.normal.dot(n) < 0)
            if turned:
                flipped[o.name] = turned
        if is_architecture(o) or not o.data.uv_layers:
            box_project(o, bm)
            projected.append(o.name)
        else:
            kept += 1
        if any(word in o.name for word in WALL_WORDS) and any(not e.is_manifold for e in bm.edges):
            open_walls.append(o.name)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    missing = [o.name for o in meshes() if not o.data.uv_layers]
    return {"box_projected": len(projected), "fixture_uvs_kept": kept, "meshes_without_uvs_after": missing,
            "faces_flipped_outward": flipped, "closed_meshes_left_inward": inward, "non_manifold_walls": open_walls,
            "architecture_uvs_replaced_or_added": sum(1 for o in meshes() if o.name in projected and is_architecture(o))}


def thin_walls():
    """Wall-like meshes whose horizontal thickness is under 10 cm (software Lumen light-leak risk)."""
    rows = []
    for o in meshes():
        if not any(word in o.name for word in WALL_WORDS):
            continue
        points = [o.matrix_world @ v.co for v in o.data.vertices]
        if not points:
            rows.append({"object": o.name, "thickness_m": None, "height_m": None, "source": "empty mesh"})
            continue
        size = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
        thickness = min(size[0], size[1])
        if thickness < MIN_WALL_M - 1e-4:
            rows.append({"object": o.name, "thickness_m": round(thickness, 4), "height_m": round(size[2], 4),
                         "source": str(o.get("fix_ref", "")) or "v2 geometry"})
    return rows


record = {
    "schema_version": 1,
    "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "blender_version": bpy.app.version_string,
    "input_model": source.relative_to(ROOT).as_posix(),
    "output_model": args.output,
    "scope": "Plan S07: stable mesh names, UVs at 1 UV unit = 1 m, outward normals; geometry unchanged",
    "status": "failed",
}
try:
    record["removed_empty_meshes"] = remove_empty()
    record["names"] = rename_data()
    record["uvs_and_normals"] = uvs_and_normals()
    record["walls_under_10_cm"] = thin_walls()
    record["curves_left_for_export_conversion"] = [o.name for o in scene.objects if o.type == "CURVE"]
    scene["model_revision"] = "v3.1"
    output = (ROOT / args.output).resolve()
    if output == source:
        raise RuntimeError("refusing to save over the input model")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False, compress=True)
    record["status"] = "built"
except Exception as error:
    record["error"] = repr(error)
finally:
    path = (ROOT / args.record).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
if record["status"] != "built":
    raise SystemExit(1)
