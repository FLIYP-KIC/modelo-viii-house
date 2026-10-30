"""Read-only audit. Run through run_blender_audit.py, never save the input file."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
parser = argparse.ArgumentParser()
parser.add_argument("--output", required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
report = {
    "schema_version": 1,
    "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "blender_version": bpy.app.version_string,
    "input_model": source.relative_to(ROOT).as_posix(),
    "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "scope": "Read-only regression checks; not a complete source drawing review or construction certification",
    "scenes": list(bpy.data.scenes.keys()),
    "checks": [],
}


def check(name, passed, actual, expected=None):
    row = {"name": name, "passed": bool(passed), "actual": actual}
    if expected is not None:
        row["expected"] = expected
    report["checks"].append(row)


def bounds(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        vertices = [evaluated.matrix_world @ vertex.co for vertex in mesh.vertices]
        if not vertices:
            raise ValueError(f"No evaluated vertices: {obj.name}")
        low = Vector(tuple(min(v[i] for v in vertices) for i in range(3)))
        high = Vector(tuple(max(v[i] for v in vertices) for i in range(3)))
        return low, high
    finally:
        evaluated.to_mesh_clear()


try:
    scene = bpy.data.scenes.get(project["master_scene"])
    check("master_scene_present", scene is not None, scene.name if scene else None, project["master_scene"])
    if scene is not None:
        bpy.context.window.scene = scene
        depsgraph = bpy.context.evaluated_depsgraph_get()
        report["master_scene_objects"] = len(scene.objects)
        check("geometry_unit_scale", abs(scene.unit_settings.scale_length - project["blender_unit_scale"]) < 1e-8, scene.unit_settings.scale_length, project["blender_unit_scale"])
        expected = project["expected"]
        for name, top in [("Ground slab | footprint A-1", 0.0), ("Upper floor slab | 6 in", expected["upper_floor_m"]), ("Roof slab | 5 in nominal", expected["roof_top_m"])]:
            obj = scene.objects.get(name)
            check(f"present:{name}", obj is not None, obj.name if obj else None)
            if obj:
                low, high = bounds(obj, depsgraph)
                check(f"width_m:{name}", abs(high.x - low.x - expected["width_m"]) < 0.002, round(high.x - low.x, 6), expected["width_m"])
                check(f"top_m:{name}", abs(high.z - top) < 0.002, round(high.z, 6), top)
        for name, intended in expected["toilet_facing_xy"].items():
            group = scene.objects.get(name)
            tank = scene.objects.get(name + " | tank")
            bowl = scene.objects.get(name + " | bowl")
            check(f"fixture_parts:{name}", all(o is not None for o in (group, tank, bowl)), [o.name if o is not None else None for o in (group, tank, bowl)])
            if group is not None:
                metadata = list(group.get("front_vector_xy", []))
                check(f"fixture_intent:{name}", metadata == intended, metadata, intended)
            if tank is not None and bowl is not None:
                ta, tb = bounds(tank, depsgraph)
                ba, bb = bounds(bowl, depsgraph)
                direction = ((ba + bb) / 2 - (ta + tb) / 2).to_2d()
                target = Vector(intended)
                projection = direction.dot(target)
                alignment = direction.normalized().dot(target) if direction.length else 0
                check(f"fixture_geometry_direction:{name}", projection > 0.05 and alignment > 0.98, {"tank_to_bowl_forward_m": round(projection, 6), "direction_alignment": round(alignment, 6)}, {"forward_m_min": 0.05, "alignment_min": 0.98})
        basins = [name for name in ("Primary vanity v2 | basin 1", "Primary vanity v2 | basin 2") if scene.objects.get(name) is not None]
        check("primary_vanity_basin_count", len(basins) == 2, len(basins), 2)
        for kind, prefixes in [("D", ("GF D ", "UF D ")), ("E", ("UF E ",)), ("F", ("Window F |", "UF F "))]:
            panels = [obj.name for obj in scene.objects if obj.name.startswith(prefixes) and "| glass" in obj.name]
            check(f"window_modules:{kind}", len(panels) == expected["window_modules"][kind], len(panels), expected["window_modules"][kind])

    external = []
    missing = []
    for image in bpy.data.images:
        if image.source in {"GENERATED", "VIEWER"} or image.packed_file or len(image.packed_files):
            continue
        if not image.filepath:
            continue
        path = Path(bpy.path.abspath(image.filepath, library=image.library))
        # Tiled/sequenced image dependencies need a deliberate future audit extension.
        if image.source in {"TILED", "SEQUENCE", "MOVIE"}:
            missing.append({"image": image.name, "reason": "Unsupported dependency type requires explicit review", "type": image.source})
            continue
        entry = {"image": image.name, "exists": path.is_file()}
        external.append(entry)
        if not path.is_file():
            missing.append(entry)
    for library in bpy.data.libraries:
        path = Path(bpy.path.abspath(library.filepath))
        entry = {"library": library.name, "exists": path.is_file()}
        external.append(entry)
        if not path.is_file():
            missing.append(entry)
    report["external_dependencies"] = external
    check("external_image_library_dependencies", not missing, missing, [])
except Exception as exc:
    check("audit_execution", False, f"{type(exc).__name__}: {exc}")

report["status"] = "passed" if all(row["passed"] for row in report["checks"]) else "failed"
output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
for item in report["checks"]:
    print(("PASS" if item["passed"] else "FAIL") + ": " + item["name"])
if report["status"] != "passed":
    raise RuntimeError(f"Audit failed; inspect {output.name}")
