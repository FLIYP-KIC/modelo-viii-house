"""PIPE-001 Unreal checks: run inside the Unreal Editor after pipe001_import.py.

    py "<repo>/scripts/unreal/pipe001_verify.py"

Matches every mesh in exports/pipe001-powder-room/export-record.json to an
actor in the open level and compares world bounds. Blender metres become
centimetres; the right- to left-handed conversion is expected to negate Y, and
both Y mappings are scored so the result shows which one Unreal used. Writes
work/unreal-pipe001-verify.json and never saves assets or the level.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re

import unreal

REPO = Path(__file__).resolve().parents[2]
RECORD = REPO / "exports/pipe001-powder-room/export-record.json"
OUTPUT = REPO / "work/unreal-pipe001-verify.json"
TOLERANCE_CM = 0.5
SLAB = "Ground slab | footprint A-1"
CUBE = "SCALE_REF_1m_cube"
TOILET = "GF powder toilet v2"


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def check(checks, name, passed, actual, expected=None):
    checks.append({"name": name, "status": "passed" if passed else "failed",
                   "actual": actual, "expected": expected})


def expected_box(bounds_m, flip_y):
    (x0, y0, z0), (x1, y1, z1) = bounds_m
    if flip_y:
        y0, y1 = -y1, -y0
    return [[x0 * 100, y0 * 100, z0 * 100], [x1 * 100, y1 * 100, z1 * 100]]


def actor_box(actor):
    origin, extent = actor.get_actor_bounds(False)
    centre = [origin.x, origin.y, origin.z]
    half = [extent.x, extent.y, extent.z]
    return [[c - h for c, h in zip(centre, half)], [c + h for c, h in zip(centre, half)]]


def drift(box, ref):
    return max(abs(a - b) for corner, ref_corner in zip(box, ref) for a, b in zip(corner, ref_corner))


def centre(box):
    return [(a + b) / 2 for a, b in zip(*box)]


def mesh_info(actor):
    components = actor.get_components_by_class(unreal.StaticMeshComponent)
    meshes = [c.static_mesh for c in components if c.static_mesh]
    materials = []
    for component in components:
        for index in range(component.get_num_materials()):
            material = component.get_material(index)
            materials.append(material.get_name() if material else None)
    return [m.get_path_name() for m in meshes], materials


def main():
    record = json.loads(RECORD.read_text())
    meshes = [o for o in record["objects"] if o["type"] == "MESH"]
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    by_key = {}
    for actor in actors:
        by_key.setdefault(key(actor.get_actor_label()), []).append(actor)

    checks, objects, boxes = [], [], {}
    for obj in meshes:
        found = by_key.get(key(obj["name"]), [])
        entry = {"name": obj["name"], "matches": len(found)}
        if len(found) == 1:
            actor = found[0]
            box = actor_box(actor)
            boxes[obj["name"]] = box
            mesh_paths, materials = mesh_info(actor)
            entry.update({
                "actor_label": actor.get_actor_label(),
                "actor_class": actor.get_class().get_name(),
                "parent": actor.get_attach_parent_actor().get_actor_label() if actor.get_attach_parent_actor() else None,
                "static_meshes": mesh_paths,
                "materials": materials,
                "bounds_cm": [[round(v, 3) for v in corner] for corner in box],
                "drift_cm_y_negated": round(drift(box, expected_box(obj["bounds_m"], True)), 4),
                "drift_cm_y_kept": round(drift(box, expected_box(obj["bounds_m"], False)), 4),
            })
        objects.append(entry)

    matched = [o for o in objects if o["matches"] == 1]
    check(checks, "every_mesh_matched_once", len(matched) == len(meshes),
          {o["name"]: o["matches"] for o in objects if o["matches"] != 1}, f"{len(meshes)} meshes")
    negated = max((o["drift_cm_y_negated"] for o in matched), default=None)
    kept = max((o["drift_cm_y_kept"] for o in matched), default=None)
    check(checks, "bounds_match_blender_with_y_negated", negated is not None and negated <= TOLERANCE_CM,
          {"max_drift_cm": negated, "compared": len(matched)}, f"<= {TOLERANCE_CM} cm")
    check(checks, "y_kept_mapping_rejected", kept is not None and kept > TOLERANCE_CM,
          {"max_drift_cm": kept}, "differs, proving the Y flip is real")

    if CUBE in boxes:
        size = [round(b - a, 3) for a, b in zip(*boxes[CUBE])]
        check(checks, "scale_reference_100cm", all(abs(s - 100) <= TOLERANCE_CM for s in size), size, [100, 100, 100])
    if SLAB in boxes:
        width = round(boxes[SLAB][1][0] - boxes[SLAB][0][0], 3)
        check(checks, "slab_width_767_08cm", abs(width - 767.08) <= TOLERANCE_CM, width, 767.08)
    bowl, tank = boxes.get(f"{TOILET} | bowl"), boxes.get(f"{TOILET} | tank")
    if bowl and tank:
        facing = [round(b - t, 2) for b, t in zip(centre(bowl), centre(tank))]
        check(checks, "toilet_faces_minus_y", facing[1] < 0 and abs(facing[1]) > abs(facing[0]),
              {"bowl_minus_tank_cm": facing}, "Blender +Y -> Unreal -Y")

    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "engine_version": unreal.SystemLibrary.get_engine_version(),
        "level": unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).get_current_level().get_path_name(),
        "fbx_sha256": record["fbx"].get("sha256"),
        "tolerance_cm": TOLERANCE_CM,
        "checks": checks,
        "objects": objects,
        "level_actor_labels": sorted(a.get_actor_label() for a in actors),
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
    for item in checks:
        unreal.log(f"PIPE001 verify: {item['status']} {item['name']} {item['actual']}")
    failed = [c["name"] for c in checks if c["status"] != "passed"]
    unreal.log(f"PIPE001 verify: {len(checks) - len(failed)}/{len(checks)} passed; report {OUTPUT}")


main()
