"""The house's outside for the S15 step 3 neighbours (D047): export groups 01-05 and 10 (the slabs and outer walls, the
roof and parapets, the windows and doors, the porch steps), read from the v3.1 master with the same selection the FBX
export uses (scripts/fbx_export.py), written as plain data so scripts/site_neighbours.py can place copies of it
without Blender. Run by scripts/run_house_shell.py, which opens the master read-only in background Blender (factory
settings, embedded scripts disabled); this script never saves it:

    blender --background --factory-startup --disable-autoexec <master> --python scripts/house_shell.py -- --output FILE

Writes FILE (assets/site/house-shell.json): world-space vertices to the millimetre, faces as [material index, vertex
indices...] in the modifiers' evaluated shapes, the material names, counts and bounds, and the master's SHA-256, so
scripts/test_site.py can tell when the master has changed since.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import site_detail as sd  # noqa: E402  (pure Python: the all-or-nothing writer)

GROUPS = ("01", "02", "03", "04", "05", "10")  # the outside; partitions, stairs, fixtures and services stay out
KINDS = {"MESH", "CURVE"}


def selection(scene, spec):
    """fbx_export.select_objects' rule and its checks: the spec's collections (nested ones included) or name
    prefixes, each prefix matching something, minus its excluded names; hidden objects are left out only where the
    spec says skip_hidden, and then none of them may have a child that is kept."""
    prefixes = tuple(spec.get("include_prefixes", []))
    collections = spec.get("include_collections", [])
    missing = [name for name in collections if name not in bpy.data.collections]
    if missing:
        raise RuntimeError(f"{spec['id']}: collections not in the master: {missing}")
    members = {obj.name for name in collections for obj in bpy.data.collections[name].all_objects}
    chosen = [obj for obj in scene.objects if (obj.name in members or (prefixes and obj.name.startswith(prefixes)))
              and obj.name not in spec.get("exclude_names", [])]
    unmatched = [prefix for prefix in prefixes if not any(obj.name.startswith(prefix) for obj in chosen)]
    if unmatched:
        raise RuntimeError(f"{spec['id']}: no object starts with {unmatched}")
    hidden = {obj.name for obj in chosen if obj.hide_get() or obj.hide_viewport or obj.hide_render}
    if hidden and not spec.get("skip_hidden"):
        raise RuntimeError(f"{spec['id']}: hidden objects selected: {sorted(hidden)}")
    orphans = [obj.name for obj in chosen if obj.parent and obj.parent.name in hidden and obj.name not in hidden]
    if orphans:
        raise RuntimeError(f"{spec['id']}: kept objects under hidden parents: {sorted(orphans)}")
    chosen = [obj for obj in chosen if obj.name not in hidden and obj.type in KINDS]
    if not chosen:
        raise RuntimeError(f"{spec['id']}: nothing selected")
    return chosen


def append_object(obj, depsgraph, vertices, faces, materials):
    """An object's evaluated faces in world space. Its materials come from the object's slots, which also resolve
    object-linked slots and a curve's materials; an object mirrored by a negative scale has its faces reversed, so
    every face still winds counter-clockwise seen from outside."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        start = len(vertices)
        world = evaluated.matrix_world
        flip = world.to_3x3().determinant() < 0
        slots = evaluated.material_slots
        vertices.extend([round(c, 3) + 0.0 for c in world @ v.co] for v in mesh.vertices)
        for polygon in mesh.polygons:
            index = polygon.material_index
            material = slots[index].material if index < len(slots) else None
            name = material.name if material else "None"
            if name not in materials:
                materials.append(name)
            ring = list(polygon.vertices)
            faces.append([materials.index(name)] + [start + i for i in (reversed(ring) if flip else ring)])
        return len(mesh.polygons)
    finally:
        evaluated.to_mesh_clear()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="house_shell.py")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    master = ROOT / project["master_model"]
    if Path(bpy.data.filepath).resolve() != master.resolve():
        raise RuntimeError(f"open {project['master_model']}, not {bpy.data.filepath or 'an empty scene'}")
    groups = json.loads((ROOT / project["unreal_house_groups"]).read_text(encoding="utf-8"))
    scene = bpy.data.scenes[project["master_scene"]]
    if bpy.context.window:
        bpy.context.window.scene = scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    vertices, faces, materials, objects = [], [], [], []
    for group in groups["groups"]:
        if group["id"] not in GROUPS:
            continue
        spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
        for obj in sorted(selection(scene, spec), key=lambda o: o.name):
            objects.append({"name": obj.name, "group": group["id"],
                            "faces": append_object(obj, depsgraph, vertices, faces, materials)})
    low = [min(v[i] for v in vertices) for i in range(3)]
    high = [max(v[i] for v in vertices) for i in range(3)]
    return {"scope": "S15 step 3 (D047): the house's outside for the neighbours' copies; export groups "
                     + ", ".join(GROUPS) + " of the master, read-only",
            "master": project["master_model"], "master_sha256": hashlib.sha256(master.read_bytes()).hexdigest(),
            "blender": bpy.app.version_string, "groups": list(GROUPS), "objects": objects,
            "counts": {"objects": len(objects), "vertices": len(vertices), "faces": len(faces)},
            "bounds_m": [low, high], "materials": materials, "vertices": vertices, "faces": faces}, args.output


if __name__ == "__main__":
    try:
        result, out = main()
    except Exception:  # the committed file stays as it was; the runner reports the failure
        print(traceback.format_exc(), file=sys.stderr)
        sys.exit(1)
    sd.write_text_whole(ROOT / out, json.dumps(result, separators=(",", ":")) + "\n")
