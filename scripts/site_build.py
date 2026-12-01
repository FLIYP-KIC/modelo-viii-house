"""Build the S15 site (D045) from scripts/site_detail.py in an empty Blender scene and export one .glb per model. Run
by scripts/run_site_build.py, never on the house master:

    blender --background --factory-startup --disable-autoexec --python scripts/site_build.py -- --output DIR --record FILE

Each model becomes one mesh in house coordinates (placed at the origin, unturned, by staging_place.py). UVs are planar
at 1 UV unit = 1 m, as on the house, so the look-dev textures keep their real size (the far land, D046: one UV unit is
its uv_m, 1 km): a face that looks up or down maps (x, y); a wall face maps (its run along x or y, z). The ground is smooth-shaded, the built works flat. Materials are
plain stand-ins whose names Unreal maps to look-dev instances (unreal/site/site.json "built"). Writes the record ("pieces", as staging_place.py reads it): per
model the .glb's SHA-256, size, bounds and counts, and the terrain record it was built from.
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
import site_detail as sd  # noqa: E402
import site_far  # noqa: E402
import site_neighbours  # noqa: E402
import site_street  # noqa: E402

PREVIEW_COLOURS = {sd.GROUND: (0.40, 0.35, 0.25, 1.0), sd.LAWN: (0.25, 0.40, 0.12, 1.0), sd.CONCRETE: (0.65, 0.64, 0.60, 1.0),
                   sd.ASPHALT: (0.12, 0.12, 0.12, 1.0), sd.WALL: (0.85, 0.83, 0.78, 1.0),
                   site_far.FAR_GROUND: (0.40, 0.35, 0.25, 1.0), site_far.SEA: (0.05, 0.15, 0.25, 1.0),
                   **site_neighbours.PREVIEW, **site_street.PREVIEW}


def material(name):
    found = bpy.data.materials.get(name)
    if found:
        return found
    made = bpy.data.materials.new(name)
    made.diffuse_color = PREVIEW_COLOURS[name]
    return made


def planar_uvs(mesh, metres_per_uv):
    layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        if abs(n.z) >= max(abs(n.x), abs(n.y)):
            axes = (0, 1)
        elif abs(n.x) >= abs(n.y):
            axes = (1, 2)
        else:
            axes = (0, 2)
        for index in poly.loop_indices:
            co = mesh.vertices[mesh.loops[index].vertex_index].co
            layer.data[index].uv = (co[axes[0]] / metres_per_uv, co[axes[1]] / metres_per_uv)


def make_object(name, data):
    names = sorted({m for _, m in data["faces"]})
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(data["vertices"], [], [list(f) for f, _ in data["faces"]])
    for m in names:
        mesh.materials.append(material(m))
    index = {m: i for i, m in enumerate(names)}
    mesh.polygons.foreach_set("material_index", [index[m] for _, m in data["faces"]])
    mesh.polygons.foreach_set("use_smooth", [data["smooth"]] * len(mesh.polygons))
    mesh.update()
    if mesh.validate(verbose=False):
        raise RuntimeError(f"{name}: Blender had to repair the generated mesh")
    planar_uvs(mesh, data.get("uv_m", 1.0))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj, names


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


def build(name, data, folder):
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    obj, names = make_object(name, data)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = folder / f"{name}.glb"
    bpy.ops.export_scene.gltf(**gltf_options(output))
    low, high = sd.bounds(data)
    payload = output.read_bytes()
    return {"piece": name, "file": output.relative_to(ROOT).as_posix(), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(), "bounds_m": [[round(v, 4) for v in low], [round(v, 4) for v in high]],
            "vertices": len(obj.data.vertices), "faces": len(obj.data.polygons), "materials": names,
            "geometry_sha256": sd.digest(data)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="site_build.py")
    parser.add_argument("--output", required=True)
    parser.add_argument("--record", required=True)
    args = parser.parse_args(argv)
    folder, record_path = ROOT / args.output, ROOT / args.record
    folder.mkdir(parents=True, exist_ok=True)
    site = sd.load_site()
    terrain_record = (ROOT / site["terrain"]["record"]).read_bytes()
    record = {"scope": "S15 site (D045): built by script from unreal/site/site.json and the committed lidar heights, "
                       "never in the house master",
              "blender": bpy.app.version_string, "site_sha256": hashlib.sha256((ROOT / sd.SITE).read_bytes()).hexdigest(),
              "terrain_record_sha256": hashlib.sha256(terrain_record).hexdigest(), "pieces": [], "status": "failed"}
    if "far" in site:
        record["far_record_sha256"] = hashlib.sha256((ROOT / site["far"]["record"]).read_bytes()).hexdigest()
    if "neighbours" in site:  # D047: the house's outside and the existing houses' footprints it was built from
        record["neighbours_sha256"] = {key: hashlib.sha256((ROOT / site["neighbours"][key]).read_bytes()).hexdigest()
                                       for key in ("shell", "existing")}
    try:
        terrain = sd.Terrain(site)
        record["pieces"] = [build(name, data, folder) for name, data in sd.models(site, terrain).items()]
        record["status"] = "built"
    except Exception:  # the record says why; the runner turns it into a failure
        record["error"] = traceback.format_exc()
    record_path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    if record["status"] != "built":
        sys.exit(1)


main()
