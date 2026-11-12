"""Build the S11 staging pieces (D028) from scripts/staging_pieces.py in an empty Blender scene and export one .glb
each. Run by scripts/run_staging_build.py, never on the house master:

    blender --background --factory-startup --disable-autoexec --python scripts/staging_build.py -- --output DIR --record FILE

Each box becomes a mesh with a bevel (harden normals on, so flat faces stay flat), the boxes of a piece are joined into
one object with its origin on the floor under the piece, and box UVs are written in the piece's own space at 1 UV unit
= 1 m (as on the house, so the look-dev textures keep their real size; a top face's V runs along X, the grain of a
table top along its length). Materials are plain stand-ins whose names Unreal maps to look-dev instances
(unreal/staging/staging.json). Writes the record: per piece the .glb's SHA-256, size, bounds and counts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import staging_pieces as sp  # noqa: E402

PREVIEW_COLOURS = {sp.FABRIC: (0.6, 0.57, 0.52, 1.0), sp.OAK: (0.52, 0.37, 0.21, 1.0), sp.METAL: (0.05, 0.05, 0.05, 1.0),
                   sp.JUTE: (0.4, 0.3, 0.18, 1.0), sp.SCREEN: (0.02, 0.02, 0.02, 1.0)}


def material(name):
    found = bpy.data.materials.get(name)
    if found:
        return found
    made = bpy.data.materials.new(name)
    made.diffuse_color = PREVIEW_COLOURS.get(name, (0.5, 0.5, 0.5, 1.0))
    return made


def box_object(part):
    mesh = bpy.data.meshes.new(part.name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for vert in bm.verts:
        vert.co = [part.low[i] if vert.co[i] < 0 else part.high[i] for i in range(3)]
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(part.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(material(part.material))
    if part.bevel:  # smooth shading with hardened normals keeps the faces flat and rounds only the bevels
        for poly in mesh.polygons:
            poly.use_smooth = True
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments, bevel.harden_normals = part.bevel, 3, True
    return obj


def box_uvs(mesh):
    """1 UV unit = 1 m in the piece's space: X/Y faces map across and up; top and bottom faces map (Y, X)."""
    layer = mesh.uv_layers.new(name="UVMap") if not mesh.uv_layers else mesh.uv_layers[0]
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(poly.normal[i]))
        u, v = {0: (1, 2), 1: (0, 2), 2: (1, 0)}[axis]
        for index in poly.loop_indices:
            co = mesh.vertices[mesh.loops[index].vertex_index].co
            layer.data[index].uv = (co[u], co[v])


def gltf_options(path):
    """The glTF exporter's options, kept to the ones this Blender version has (they change between versions)."""
    wanted = {"filepath": str(path), "export_format": "GLB", "use_selection": True, "export_yup": True,
              "export_apply": True, "export_texcoords": True, "export_normals": True, "export_materials": "EXPORT",
              "export_cameras": False, "export_lights": False, "export_extras": False, "export_animations": False}
    known = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    missing = {"filepath", "export_format", "use_selection", "export_yup", "export_apply"} - known
    if missing:
        raise RuntimeError(f"the glTF exporter lacks {sorted(missing)}")
    return {k: v for k, v in wanted.items() if k in known}


def build(name, parts, folder):
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    objects = [box_object(p) for p in parts]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target="MESH")  # applies each bevel
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    box_uvs(joined.data)
    output = folder / f"{name}.glb"
    bpy.ops.export_scene.gltf(**gltf_options(output))
    points = [v.co for v in joined.data.vertices]
    low = [round(min(p[i] for p in points), 4) for i in range(3)]
    high = [round(max(p[i] for p in points), 4) for i in range(3)]
    data = output.read_bytes()
    return {"piece": name, "file": output.relative_to(ROOT).as_posix(), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "bounds_m": [low, high], "boxes": len(parts),
            "vertices": len(joined.data.vertices), "faces": len(joined.data.polygons),
            "materials": sorted({p.material for p in parts})}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="staging_build.py")
    parser.add_argument("--output", required=True)
    parser.add_argument("--record", required=True)
    args = parser.parse_args(argv)
    folder, record_path = ROOT / args.output, ROOT / args.record
    folder.mkdir(parents=True, exist_ok=True)
    record = {"scope": "S11 staging (D028): pieces built by script, never in the house master",
              "blender": bpy.app.version_string, "pieces": [], "status": "failed"}
    try:
        record["pieces"] = [build(name, parts, folder) for name, parts in sp.PIECES.items()]
        record["status"] = "built"
    except Exception:  # the record says why; the runner turns it into a failure
        record["error"] = traceback.format_exc()
    record_path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    if record["status"] != "built":
        sys.exit(1)


main()
