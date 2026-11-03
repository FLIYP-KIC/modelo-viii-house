"""FBX against USD on one or more collections, Blender side (plan S07). Run through run_format_test.py; never saves a .blend.

Exports the collections both ways, then re-imports each file into an empty session and compares what came
back with the source: object and mesh names, parents, material names, UV maps, custom properties and
bounds. Writes the source description to <out>/source-objects.json for the Unreal side (S07b,
scripts/unreal/s07b_format_test.py), and the edits made, if any, to <out>/edits.json. --edit first applies
the small S07b reimport edits in memory: two objects moved, one mesh raised.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
SCENE = "Modelo VIII - Architectural Model"
# S07b edits, metres. The second moved wall is also moved in Unreal, to test a Blender/Unreal transform conflict.
MOVES = (("Powder room rear | wall", (0.10, 0.0, 0.0)), ("Under-stair closet left | wall", (0.10, 0.0, 0.0)))
RAISE = ("Kitchen stair wall | wall", 0.05)  # mesh vertices up: the asset changes, the object transform does not
parser = argparse.ArgumentParser()
parser.add_argument("--collections", required=True, help="collection names separated by ';'")
parser.add_argument("--out", required=True)
parser.add_argument("--record", required=True)
parser.add_argument("--edit", action="store_true", help="apply the S07b reimport edits before exporting")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = (ROOT / args.out).resolve()
out.mkdir(parents=True, exist_ok=True)
source = Path(bpy.data.filepath).resolve()


def describe(objects):
    rows = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for o in objects:
        if o.type != "MESH":
            continue
        evaluated = o.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
        rows[o.name] = {
            "mesh": o.data.name,
            "parent": o.parent.name if o.parent else None,
            "materials": [s.material.name for s in o.material_slots if s.material],
            "uv_maps": len(o.data.uv_layers),
            "uv_bounds": uv_bounds(o.data),
            "custom_properties": sorted(k for k in o.keys() if not k.startswith("_")),
            "min": [round(min(p[i] for p in points), 4) for i in range(3)] if points else None,
            "max": [round(max(p[i] for p in points), 4) for i in range(3)] if points else None,
        }
        evaluated.to_mesh_clear()
    return rows


def uv_bounds(mesh):
    if not mesh.uv_layers:
        return None
    coords = [d.uv for d in mesh.uv_layers[0].data]
    return [round(min(c[i] for c in coords), 3) for i in range(2)] + [round(max(c[i] for c in coords), 3) for i in range(2)] if coords else None


def options(operator, wanted):
    known = operator.get_rna_type().properties.keys()
    return {k: v for k, v in wanted.items() if k in known}


def usd_name(name):
    """USD prim names allow only letters, digits and underscores; Blender's exporter replaces the rest."""
    return re.sub(r"[^A-Za-z0-9_]", "_", name)


def apply_edits(members):
    """The S07b reimport edits, in memory only: world-space moves of whole objects and a world-space rise of one mesh."""
    exported = {o.name for o in members}
    for name in [n for n, _ in MOVES] + [RAISE[0]]:
        if name not in exported:
            raise RuntimeError(f"edit target {name} is not in the exported collections")
    for name, offset in MOVES:
        moved = bpy.data.objects[name]
        moved.matrix_world = Matrix.Translation(Vector(offset)) @ moved.matrix_world
    name, rise = RAISE
    raised = bpy.data.objects[name]
    if raised.data.users != 1:
        raise RuntimeError(f"{name} shares its mesh; editing it would change other objects")
    local = raised.matrix_world.to_3x3().inverted() @ Vector((0.0, 0.0, rise))
    for vertex in raised.data.vertices:
        vertex.co += local
    raised.data.update()
    bpy.context.view_layer.update()
    return {"moved": [{"object": n, "offset_m": list(o)} for n, o in MOVES],
            "mesh_raised": {"object": RAISE[0], "rise_m": rise}}


def compare(original, imported):
    """Match each source object to its import, by exact name or else by its USD-sanitised name."""
    match = {n: n if n in imported else usd_name(n) for n in original if n in imported or usd_name(n) in imported}
    found = list(match)
    back = {n: imported[match[n]] for n in found}
    bounds_ok = [n for n in found if original[n]["min"] and back[n]["min"] and
                 all(abs(a - b) <= 0.001 for a, b in zip(original[n]["min"] + original[n]["max"], back[n]["min"] + back[n]["max"]))]
    return {
        "objects_exported": len(original),
        "meshes_back": len(imported),
        "object_names_kept": sum(1 for n in found if match[n] == n),
        "objects_matched_by_sanitised_name": sum(1 for n in found if match[n] != n),
        "example_names_back": sorted(imported)[:5],
        "mesh_names_kept": sum(1 for n in found if back[n]["mesh"] == original[n]["mesh"]),
        "mesh_name_examples": sorted({f"{original[n]['mesh']} -> {back[n]['mesh']}" for n in found if back[n]["mesh"] != original[n]["mesh"]})[:4],
        "materials_kept": sum(1 for n in found if back[n]["materials"] == original[n]["materials"]),
        "material_name_examples": sorted({m for n in found for m in back[n]["materials"]})[:6],
        "uv_values_kept": sum(1 for n in found if back[n]["uv_bounds"] == original[n]["uv_bounds"]),
        "objects_with_custom_properties": sum(1 for n in found if original[n]["custom_properties"]),
        "custom_properties_kept": sum(1 for n in found if original[n]["custom_properties"]
                                      and set(original[n]["custom_properties"]) <= set(back[n]["custom_properties"])),
        "objects_with_parents": sum(1 for n in found if original[n]["parent"]),
        "parents_kept": sum(1 for n in found if original[n]["parent"]
                            and back[n]["parent"] in (original[n]["parent"], usd_name(original[n]["parent"]))),
        "bounds_within_1mm": len(bounds_ok),
    }


record = {"schema_version": 1, "tested_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
          "blender_version": bpy.app.version_string, "input_model": source.relative_to(ROOT).as_posix(),
          "collections": args.collections.split(";"), "status": "failed"}
try:
    scene = bpy.data.scenes[SCENE]
    bpy.context.window.scene = scene
    members = [o for name in args.collections.split(";") for o in bpy.data.collections[name].all_objects if o.name in scene.objects]
    bpy.ops.object.select_all(action="DESELECT")
    for o in members:
        o.select_set(True)
    bpy.context.view_layer.objects.active = members[0]
    if args.edit:
        record["edits"] = apply_edits(members)
    original = describe(members)
    (out / "source-objects.json").write_text(json.dumps(original, indent=1) + "\n", encoding="utf-8")
    (out / "edits.json").write_text(json.dumps(record.get("edits", {}), indent=1) + "\n", encoding="utf-8")
    fbx, usd = out / "format-test.fbx", out / "format-test.usdc"
    fbx_settings = json.loads((ROOT / "exports/pipe001-powder-room/export-spec.json").read_text(encoding="utf-8"))["fbx_settings"]
    fbx_settings = {**fbx_settings, "use_custom_props": True}  # PIPE-001's spec had it off; S08 should turn it on
    bpy.ops.export_scene.fbx(filepath=str(fbx), use_selection=True,
                             **{k: set(v) if isinstance(v, list) else v for k, v in fbx_settings.items()})  # enum sets
    usd_settings = options(bpy.ops.wm.usd_export, {"selected_objects_only": True, "export_materials": True, "export_uvmaps": True,
                                                  "export_normals": True, "export_custom_properties": True, "apply_modifiers": True,
                                                  "evaluation_mode": "RENDER"})
    bpy.ops.wm.usd_export(filepath=str(usd), **usd_settings)
    record["settings"] = {"fbx": fbx_settings, "usd": usd_settings}
    results = {}
    for label, path, importer in (("fbx", fbx, lambda p: bpy.ops.import_scene.fbx(filepath=p, use_custom_props=True)),
                                  ("usd", usd, lambda p: bpy.ops.wm.usd_import(filepath=p))):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        importer(str(path))
        results[label] = {"file_bytes": path.stat().st_size, **compare(original, describe(list(bpy.data.objects)))}
    record["results"] = results
    record["status"] = "ran"
except Exception as error:
    record["error"] = repr(error)
finally:
    path = (ROOT / args.record).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
if record["status"] != "ran":
    raise SystemExit(1)
