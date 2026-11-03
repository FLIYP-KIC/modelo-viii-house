"""Export a selection plus an optional 1 m reference to FBX, then re-read the file. Run through run_fbx_export.py; never saves the input file.

The spec selects objects by "include_prefixes" (object-name prefixes), "include_collections" (every object in those
collections, nested ones included), or both, minus "exclude_names". Selected objects hidden in the viewport or for
rendering fail the visibility check, unless the spec sets "skip_hidden": true; then they are left out and listed in
the record (S08).

With "stable_mesh_names": true in the spec, each exported mesh first gets, in memory, a modifier-free mesh named after
its object, so FBX geometry names (and Unreal static mesh asset names, which follow them) equal object names; the
exporter's own evaluated copies of modifier meshes would otherwise carry ".001" suffixes (S07b, D018).
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
FBX_CM_PER_METRE = 100.0
TOLERANCE_M = 0.001
BLENDER_NAME_BYTES = 63
project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
parser = argparse.ArgumentParser()
parser.add_argument("--spec", required=True)
parser.add_argument("--record", help="record path instead of the spec's output_record")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
spec = json.loads((ROOT / args.spec).read_text(encoding="utf-8"))
source = Path(bpy.data.filepath).resolve()
fbx_path = ROOT / spec["output_fbx"]
record_path = ROOT / (args.record or spec["output_record"])
reference = spec.get("scale_reference")
record = {
    "schema_version": 1,
    "export_id": spec["id"],
    "exported_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "blender_version": bpy.app.version_string,
    "input_model": source.relative_to(ROOT).as_posix(),
    "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "scene": project["master_scene"],
    "spec": args.spec,
    "drawing_reference": spec["drawing_reference"],
    "fbx_settings": spec["fbx_settings"],
    "scope": "Blender-side export and FBX re-read only; Unreal import/reimport not run by this script",
    "unreal": {"version": None, "import": "not run", "reimport": "not run"},
    "checks": [],
}


def check(name, passed, actual, expected=None):
    row = {"name": name, "passed": bool(passed), "actual": actual}
    if expected is not None:
        row["expected"] = expected
    record["checks"].append(row)


def bounds(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        vertices = [evaluated.matrix_world @ vertex.co for vertex in mesh.vertices]
        if not vertices:
            raise ValueError(f"No evaluated vertices: {obj.name}")
        return [[round(min(v[i] for v in vertices), 6) for i in range(3)], [round(max(v[i] for v in vertices), 6) for i in range(3)]]
    finally:
        evaluated.to_mesh_clear()


def geometry(obj, depsgraph):
    """Vertex and face counts, and a SHA-256 of the evaluated world-space vertices (to 0.1 mm) and faces: a change in
    shape that keeps the bounds (a moved vertex, a new cut-out) changes it. Compared between exports by
    run_house_export.py (plan S09)."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        digest = hashlib.sha256()
        for vertex in mesh.vertices:
            point = evaluated.matrix_world @ vertex.co
            digest.update(("%d,%d,%d;" % tuple(round(point[i] * 10000) for i in range(3))).encode())
        for polygon in mesh.polygons:
            digest.update((",".join(map(str, polygon.vertices)) + ";").encode())
        return {"vertices": len(mesh.vertices), "faces": len(mesh.polygons), "sha256": digest.hexdigest()}
    finally:
        evaluated.to_mesh_clear()


def select_objects(scene):
    prefixes = tuple(spec.get("include_prefixes", []))
    collections = spec.get("include_collections", [])
    missing = [name for name in collections if name not in bpy.data.collections]
    check("selection_collections_found", not missing, missing, [])
    members = {obj.name for name in collections if name in bpy.data.collections for obj in bpy.data.collections[name].all_objects}
    chosen = [obj for obj in scene.objects if (obj.name in members or (prefixes and obj.name.startswith(prefixes)))
              and obj.name not in spec.get("exclude_names", [])]
    unmatched = [prefix for prefix in prefixes if not any(obj.name.startswith(prefix) for obj in chosen)]
    check("selection_prefixes_matched", not unmatched, unmatched, [])
    check("selection_not_empty", bool(chosen), len(chosen))
    hidden = [obj.name for obj in chosen if obj.hide_get() or obj.hide_viewport or obj.hide_render]
    if spec.get("skip_hidden"):
        record["skipped_hidden"] = sorted(hidden)
        hidden_children = [obj.name for obj in chosen if obj.parent and obj.parent.name in hidden and obj.name not in hidden]
        check("skipped_objects_have_no_exported_children", not hidden_children, hidden_children, [])
        return [obj for obj in chosen if obj.name not in hidden]
    check("selection_visible", not hidden, hidden, [])
    return chosen


def mesh_from_curve(obj, depsgraph):
    """Replace a curve with an evaluated mesh copy in memory so mesh-only FBX export keeps it."""
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    if not mesh.materials:
        for slot in obj.material_slots:
            mesh.materials.append(slot.material)
    name = obj.name
    obj.name = name + " (curve source)"
    copy = bpy.data.objects.new(name, mesh)
    copy.parent = obj.parent
    copy.matrix_parent_inverse = obj.matrix_parent_inverse.copy()
    copy.matrix_basis = obj.matrix_basis.copy()
    for collection in obj.users_collection:
        collection.objects.link(copy)
    return copy


def bake_stable_names(objects, depsgraph):
    """Replace each mesh object's data, in memory, with its evaluated mesh named after the object, modifiers cleared."""
    for obj in objects:
        if obj.type != "MESH":
            continue
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
        holder = bpy.data.meshes.get(obj.name)
        if holder is not None and holder is not mesh:
            holder.name = obj.name + " (pre-export)"
        mesh.name = obj.name
        obj.modifiers.clear()
        obj.data = mesh


def scale_reference(scene):
    mesh = bpy.data.meshes.new(reference["name"])
    shape = bmesh.new()
    bmesh.ops.create_cube(shape, size=reference["size_m"])
    bmesh.ops.translate(shape, verts=shape.verts, vec=Vector([reference["size_m"] / 2] * 3))
    shape.to_mesh(mesh)
    shape.free()
    obj = bpy.data.objects.new(reference["name"], mesh)
    obj.location = reference["min_corner_m"]
    scene.collection.objects.link(obj)
    return obj


def fbx_contents(path):
    from io_scene_fbx import parse_fbx

    root, version = parse_fbx.parse(str(path))

    def child(elem, key):
        return next((e for e in elem.elems if e.id == key), None)

    def properties(elem):
        block = child(elem, b"Properties70")
        return {e.props[0].decode(): list(e.props[4:]) for e in block.elems} if block else {}

    settings = properties(child(root, b"GlobalSettings"))
    objects = child(root, b"Objects")
    models = {e.props[0]: e for e in objects.elems if e.id == b"Model"}
    geometries = {e.props[0]: e for e in objects.elems if e.id == b"Geometry"}
    links = [(c.props[1], c.props[2]) for c in child(root, b"Connections").elems if c.props[0] == b"OO"]
    names = {uid: model.props[1].split(b"\x00\x01")[0].decode() for uid, model in models.items()}
    geometry_names = sorted(g.props[1].split(b"\x00\x01")[0].decode() for g in geometries.values())
    unit = settings["UnitScaleFactor"][0]
    extent_cm = None
    if reference:
        ref_id = next(uid for uid, name in names.items() if name == reference["name"])
        geometry = next(geometries[c] for c, parent in links if parent == ref_id and c in geometries)
        vertices = child(geometry, b"Vertices").props[0]
        scaling = properties(models[ref_id]).get("Lcl Scaling", [1.0, 1.0, 1.0])
        extent_cm = [round((max(vertices[i::3]) - min(vertices[i::3])) * scaling[i] * unit, 4) for i in range(3)]
    axes = {key: settings[key][0] for key in ("UpAxis", "UpAxisSign", "FrontAxis", "FrontAxisSign", "CoordAxis", "CoordAxisSign") if key in settings}
    return {"fbx_version": version, "unit_scale_factor_cm": unit, "axes": axes, "model_names": sorted(names.values()),
            "geometry_names": geometry_names, "scale_reference_extent_cm": extent_cm}


try:
    scene = bpy.data.scenes[project["master_scene"]]
    bpy.context.window.scene = scene
    chosen = select_objects(scene)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    curves = [obj for obj in chosen if obj.type == "CURVE"]
    converted = {obj.name for obj in curves}  # Capture before mesh_from_curve renames the curve sources.
    chosen = [obj for obj in chosen if obj.type != "CURVE"] + [mesh_from_curve(obj, depsgraph) for obj in curves]
    if reference:
        chosen.append(scale_reference(scene))
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    if spec.get("stable_mesh_names"):
        bake_stable_names(chosen, depsgraph)
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        unstable = [o.name for o in chosen if o.type == "MESH" and o.data.name != o.name]
        check("mesh_names_equal_object_names", not unstable, unstable, [])
    exported = []
    for obj in sorted(chosen, key=lambda o: o.name):
        row = {"name": obj.name, "type": obj.type, "parent": obj.parent.name if obj.parent else None,
               "converted_from_curve": obj.name in converted, "materials": [slot.material.name if slot.material else None for slot in obj.material_slots]}
        if obj.type == "MESH":
            row["mesh"] = obj.data.name
            row["bounds_m"] = bounds(obj, depsgraph)
            row["geometry"] = geometry(obj, depsgraph)
        exported.append(row)
    record["objects"] = exported
    check("curves_converted_to_mesh", bool(converted) == bool(curves) and all(scene.objects[name].type == "MESH" for name in converted), sorted(converted))

    bpy.ops.object.select_all(action="DESELECT")
    for obj in chosen:
        obj.select_set(True)
    settings = dict(spec["fbx_settings"], object_types=set(spec["fbx_settings"]["object_types"]))
    fbx_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(fbx_path), use_selection=True, **settings)
    check("fbx_written", fbx_path.is_file(), fbx_path.relative_to(ROOT).as_posix())
    record["fbx"] = {"path": fbx_path.relative_to(ROOT).as_posix(), "bytes": fbx_path.stat().st_size, "sha256": hashlib.sha256(fbx_path.read_bytes()).hexdigest()}

    contents = fbx_contents(fbx_path)
    record["fbx_contents"] = contents
    check("fbx_unit_scale_cm_per_unit", abs(contents["unit_scale_factor_cm"] - FBX_CM_PER_METRE) < 1e-6, contents["unit_scale_factor_cm"], FBX_CM_PER_METRE)
    if reference:
        expected_cm = reference["size_m"] * FBX_CM_PER_METRE
        check("fbx_scale_reference_is_100_cm", all(abs(v - expected_cm) < 0.01 for v in contents["scale_reference_extent_cm"]), contents["scale_reference_extent_cm"], [expected_cm] * 3)
    check("fbx_model_set_matches_export", contents["model_names"] == sorted(row["name"] for row in exported), len(contents["model_names"]), len(exported))
    if spec.get("stable_mesh_names"):
        meshes = sorted(row["name"] for row in exported if row["type"] == "MESH")
        check("fbx_geometry_names_equal_object_names", contents["geometry_names"] == meshes,
              sorted(set(contents["geometry_names"]) ^ set(meshes)) or "same names, different counts", [])
        unreal_names = {}
        for name in meshes:  # Unreal replaces characters outside letters, digits, _ and - with _ ("Wall.001" and "Wall_001" collide)
            unreal_names.setdefault(re.sub(r"[^A-Za-z0-9_-]", "_", name), []).append(name)
        clashes = {k: v for k, v in unreal_names.items() if len(v) > 1}
        check("unreal_asset_names_unique", not clashes, clashes, {})

    # Re-import into an empty file: checks the FBX itself carries every object at its original size and position.
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    imported = {obj.name: obj for obj in bpy.context.scene.objects}
    # Blender's FBX reader keeps at most 63 bytes of a name, as <first 55 characters>_<7-character hash>. The FBX
    # itself holds the full name (fbx_model_set_matches_export), so map the shortened name back for this re-read.
    truncated = {}
    for row in exported:
        name = row["name"]
        if name not in imported and len(name.encode()) > BLENDER_NAME_BYTES:
            stem = name.encode()[:BLENDER_NAME_BYTES - 8].decode(errors="ignore")
            found = [n for n in imported if n.startswith(stem + "_") and len(n.encode()) <= BLENDER_NAME_BYTES]
            if len(found) == 1:
                truncated[name] = found[0]
                imported[name] = imported[found[0]]
    if truncated:
        record["blender_reimport_truncated_names"] = truncated
    missing = [row["name"] for row in exported if row["name"] not in imported]
    check("reimport_object_names", not missing, missing, [])
    drift = {}
    measured = [row for row in exported if "bounds_m" in row]
    compared = 0
    for row in measured:
        obj = imported.get(row["name"])
        if obj is not None and obj.type == "MESH":
            compared += 1
            back = bounds(obj, depsgraph)
            worst = max(abs(a - b) for pair in zip(back, row["bounds_m"]) for a, b in zip(*pair))
            if worst > TOLERANCE_M:
                drift[row["name"]] = round(worst, 6)
    check("reimport_bounds_within_1mm", compared == len(measured) and not drift, {"compared": compared, "over_tolerance_m": drift}, {"compared": len(measured), "over_tolerance_m": {}})
    check("input_model_unchanged", hashlib.sha256(source.read_bytes()).hexdigest() == record["input_sha256"], "sha256 compared after export")
except Exception as exc:
    check("export_execution", False, f"{type(exc).__name__}: {exc}")

record["status"] = "passed" if all(row["passed"] for row in record["checks"]) else "failed"
record_path.parent.mkdir(parents=True, exist_ok=True)
record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
for item in record["checks"]:
    print(("PASS" if item["passed"] else "FAIL") + ": " + item["name"])
if record["status"] != "passed":
    raise RuntimeError(f"Export checks failed; inspect {record_path.name}")
