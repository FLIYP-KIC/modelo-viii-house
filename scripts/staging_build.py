"""Build one set of staging pieces (S11 D028, S16 D050-D053) from scripts/staging_pieces.py in an empty Blender scene
and export one .glb each. Run by scripts/run_staging_build.py, never on the house master:

    blender --background --factory-startup --disable-autoexec --python scripts/staging_build.py -- --set s16 \
        --output DIR --record FILE

Each box becomes a mesh with a bevel (harden normals on, so flat faces stay flat); each prism (staging_parts.Prism: a
round lamp, a mat board with a round window) a closed mesh with its round walls shaded smooth. The parts of a piece
are joined into one object with its origin on the floor under the piece, and box UVs are written in the piece's own
space at 1 UV unit = 1 m (as on the house, so the look-dev textures keep their real size; a top face's V runs along X,
the grain of a table top along its length). A painting's faces ("Staging art N") instead map its texture once over the
painting's board, 0-1 across and up. Materials are plain stand-ins whose names Unreal maps to look-dev instances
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

SCOPES = {"s11": "S11 staging (D028): pieces built by script, never in the house master",
          "s16": "S16 staging (D050-D053): the bedrooms', baths' and laundry's pieces and the nine framed paintings, built "
                 "by script, never in the house master"}

PREVIEW_COLOURS = {sp.FABRIC: (0.6, 0.57, 0.52, 1.0), sp.OAK: (0.52, 0.37, 0.21, 1.0), sp.METAL: (0.05, 0.05, 0.05, 1.0),
                   sp.JUTE: (0.4, 0.3, 0.18, 1.0), sp.SCREEN: (0.02, 0.02, 0.02, 1.0),
                   sp.COTTON: (0.8, 0.79, 0.76, 1.0), sp.MAT_BOARD: (0.83, 0.82, 0.79, 1.0)}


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


def prism_object(prism):
    """A closed mesh from staging_parts.prism_mesh, its normals made to point out, its round walls smooth."""
    vertices, faces, smooth = sp.prism_mesh(prism)
    mesh = bpy.data.meshes.new(prism.name)
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in vertices]
    for face, flag in zip(faces, smooth):
        bm.faces.new([verts[i] for i in face]).smooth = flag
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(prism.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(material(prism.material))
    return obj


def box_uvs(mesh, art_boards):
    """1 UV unit = 1 m in the piece's space: X/Y faces map across and up; top and bottom faces map (Y, X). A painting's
    faces (art_boards: {material name: (low, high)} of its board) map 0-1 across X and up Z instead, so its texture
    fills the board once (Blender's V runs up the image; the glTF export flips it as glTF expects)."""
    layer = mesh.uv_layers.new(name="UVMap") if not mesh.uv_layers else mesh.uv_layers[0]
    names = [m.name for m in mesh.materials]
    for poly in mesh.polygons:
        board = art_boards.get(names[poly.material_index]) if names else None
        axis = max(range(3), key=lambda i: abs(poly.normal[i]))
        u, v = {0: (1, 2), 1: (0, 2), 2: (1, 0)}[axis]
        for index in poly.loop_indices:
            co = mesh.vertices[mesh.loops[index].vertex_index].co
            if board:
                (x0, _, z0), (x1, _, z1) = board
                layer.data[index].uv = ((co[0] - x0) / (x1 - x0), (co[2] - z0) / (z1 - z0))
            else:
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
    objects = [prism_object(p) if isinstance(p, sp.Prism) else box_object(p) for p in parts]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target="MESH")  # applies each bevel
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    box_uvs(joined.data, {p.material: (p.low, p.high) for p in parts if p.material.startswith(sp.ART_PREFIX)})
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
    parser.add_argument("--set", default="s11", choices=sorted(sp.SETS))
    parser.add_argument("--output", required=True)
    parser.add_argument("--record", required=True)
    args = parser.parse_args(argv)
    folder, record_path = ROOT / args.output, ROOT / args.record
    folder.mkdir(parents=True, exist_ok=True)
    record = {"scope": SCOPES[args.set], "set": args.set, "blender": bpy.app.version_string, "pieces": [], "status": "failed"}
    try:
        record["pieces"] = [build(name, parts, folder) for name, parts in sp.SETS[args.set].items()]
        record["status"] = "built"
    except Exception:  # the record says why; the runner turns it into a failure
        record["error"] = traceback.format_exc()
    record_path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    if record["status"] != "built":
        sys.exit(1)


main()
