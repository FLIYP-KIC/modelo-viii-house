"""Check the imported house against its Blender export records (plan S08). Run inside the Unreal Editor with the
persistent level open:

    py "<repo>/scripts/unreal/verify_house.py" [--groups exports/house-v3.1/groups.json] [--output work/<name>.json]
        [--allow <label prefix> ...]

For every group it matches each mesh in the group's export record to exactly one level actor (by label, ignoring
case and punctuation, as pipe001_verify.py does), compares world bounds with Blender's (metres to centimetres, Y
negated), and checks that the actor sits in the group's sub-level and that its static mesh asset carries the mesh's
name inside the group's content folder. Every level actor with a static mesh must belong to a record (actors
labelled with an --allow prefix, such as staging, are left out). The house's levels must have no unsaved changes.
With --records <folder under work/>, a group's test record there (<id>-export-record.json, from run_house_export.py
--records) replaces its committed one (plan S09).

House checks, against project.json "expected": the 1 m cube is 100 cm; the ground, upper and roof slabs are
767.08 cm wide with tops at 0, 259.08 and 515.62 cm; the three toilets face Unreal -Y (ground floor powder room),
+Y (upper shared bath) and +X (primary bath), Blender's +Y, -Y and +X with Y negated (D003); the window module
counts are D 13, E 2, F 3, counted as the blender_audit.py does. Writes the report (default
work/unreal-house-verify.json) and never saves assets or levels.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

import unreal

TOLERANCE_CM = 0.5
CUBE = "SCALE_REF_1m_cube"
SLABS = {"Ground slab | footprint A-1": 0.0, "Upper floor slab | 6 in": "upper_floor_m", "Roof slab | 5 in nominal": "roof_top_m"}
WINDOW_PREFIXES = {"D": ("GF D ", "UF D "), "E": ("UF E ",), "F": ("Window F |", "UF F ")}


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def check(checks, name, passed, actual, expected=None):
    checks.append({"name": name, "status": "passed" if passed else "failed", "actual": actual, "expected": expected})


def blender_box_cm(bounds_m):
    (x0, y0, z0), (x1, y1, z1) = bounds_m
    return [[x0 * 100, -y1 * 100, z0 * 100], [x1 * 100, -y0 * 100, z1 * 100]]


def actor_box(actor):
    origin, extent = actor.get_actor_bounds(False)
    centre, half = [origin.x, origin.y, origin.z], [extent.x, extent.y, extent.z]
    return [[c - h for c, h in zip(centre, half)], [c + h for c, h in zip(centre, half)]]


def drift(box, ref):
    return max(abs(a - b) for corner, ref_corner in zip(box, ref) for a, b in zip(corner, ref_corner))


def centre(box):
    return [(a + b) / 2 for a, b in zip(*box)]


def mesh_components(actor):
    return [c for c in actor.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]


def describe(actor, common):
    components = mesh_components(actor)
    materials = [m.get_name() if m else None for c in components for m in (c.get_material(i) for i in range(c.get_num_materials()))]
    return {"actor_label": actor.get_actor_label(), "level": common.package_name(actor.get_outer()),  # an actor's outer is its level
            "static_meshes": [c.static_mesh.get_path_name() for c in components], "materials": materials}


def verify_group(group, by_key, common, boxes):
    meshes = [o for o in group["record"]["objects"] if o["type"] == "MESH"]
    stable = group["spec_data"].get("stable_mesh_names", False)
    rows, missing, duplicated, wrong_level, wrong_asset, worst = [], [], {}, [], {}, 0.0
    for obj in meshes:
        found = by_key.get(key(obj["name"]), [])
        if not found:
            missing.append(obj["name"])
            continue
        if len(found) > 1:
            duplicated[obj["name"]] = len(found)
            continue
        actor = found[0]
        box = actor_box(actor)
        boxes[obj["name"]] = box
        row = {"name": obj["name"], **describe(actor, common), "bounds_cm": [[round(v, 3) for v in c] for c in box],
               "drift_cm": round(drift(box, blender_box_cm(obj["bounds_m"])), 4)}
        worst = max(worst, row["drift_cm"])
        if row["level"] != group["level"]:
            wrong_level.append(obj["name"])
        assets = row["static_meshes"]
        if stable and (len(assets) != 1 or key(assets[0].split(".")[-1]) != key(obj["mesh"])
                       or not assets[0].startswith(group["content"].rstrip("/") + "/")):
            wrong_asset[obj["name"]] = assets
        rows.append(row)
    expected = {key(o["mesh"]) for o in meshes if o.get("mesh")}
    orphans = [n for n in common.assets_by_class(group["content"]).get("StaticMesh", []) if key(n) not in expected]
    summary = {"id": group["id"], "level": group["level"], "content": group["content"], "record_meshes": len(meshes),
               "orphan_mesh_assets": orphans,
               "matched_once": len(rows), "missing": missing, "duplicated": duplicated, "max_drift_cm": round(worst, 4),
               "in_wrong_level": wrong_level, "wrong_mesh_asset": wrong_asset,
               "fbx_sha256": group["record"]["fbx"]["sha256"]}
    return summary, rows


def house_checks(checks, boxes, matched_names, expected):
    if CUBE in boxes:
        size = [round(b - a, 3) for a, b in zip(*boxes[CUBE])]
        check(checks, "scale_reference_100cm", all(abs(s - 100) <= TOLERANCE_CM for s in size), size, [100, 100, 100])
    else:
        check(checks, "scale_reference_100cm", False, "cube not matched", [100, 100, 100])
    for name, top in SLABS.items():
        top_cm = round((expected[top] if isinstance(top, str) else top) * 100, 3)
        box = boxes.get(name)
        actual = {"width_cm": round(box[1][0] - box[0][0], 3), "top_cm": round(box[1][2], 3)} if box else "not matched"
        passed = bool(box) and abs(actual["width_cm"] - expected["width_m"] * 100) <= TOLERANCE_CM and abs(actual["top_cm"] - top_cm) <= TOLERANCE_CM
        check(checks, f"slab:{name}", passed, actual, {"width_cm": round(expected["width_m"] * 100, 3), "top_cm": top_cm})
    for name, (bx, by) in expected["toilet_facing_xy"].items():
        bowl, tank = boxes.get(f"{name} | bowl"), boxes.get(f"{name} | tank")
        want = [bx, -by]  # Unreal direction: Blender Y negated
        if not (bowl and tank):
            check(checks, f"toilet_facing:{name}", False, "bowl or tank not matched", want)
            continue
        facing = [round(b - t, 2) for b, t in zip(centre(bowl), centre(tank))][:2]
        along = facing[0] * want[0] + facing[1] * want[1]
        across = abs(facing[0] * want[1] - facing[1] * want[0])
        check(checks, f"toilet_facing:{name}", along > 5 and along > across, {"bowl_minus_tank_xy_cm": facing}, want)
    for kind, prefixes in WINDOW_PREFIXES.items():
        panels = sorted(n for n in matched_names if n.startswith(prefixes) and "| glass" in n)
        check(checks, f"window_modules:{kind}", len(panels) == expected["window_modules"][kind], len(panels), expected["window_modules"][kind])


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="verify_house.py")
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    parser.add_argument("--output", default="work/unreal-house-verify.json")
    parser.add_argument("--allow", nargs="*", default=[], help="actor label prefixes that are not part of the import")
    parser.add_argument("--records", help="folder under work/ with test records that replace the committed ones")
    args = parser.parse_args(sys.argv[1:])
    output = common.repo_path(args.output, ".json", "work", must_exist=False)
    house, groups = common.load_groups(args.groups)
    if args.records:
        common.use_test_records(groups, args.records)
    expected = json.loads((common.REPO / "project.json").read_text(encoding="utf-8"))["expected"]
    world = common.editor_world()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    by_key = {}
    for actor in actors:
        by_key.setdefault(key(actor.get_actor_label()), []).append(actor)

    checks, summaries, objects, boxes = [], [], {}, {}
    check(checks, "persistent_level_open", common.package_name(world) == house["persistent_level"],
          common.package_name(world), house["persistent_level"])
    sublevels = common.world_levels(world)
    check(checks, "every_group_sub_level_loaded", all(g["level"] in sublevels for g in groups),
          sorted(g["level"] for g in groups if g["level"] not in sublevels), [])
    for group in groups:
        summary, rows = verify_group(group, by_key, common, boxes)
        summaries.append(summary)
        objects[group["id"]] = rows
    check(checks, "every_mesh_matched_once", all(s["matched_once"] == s["record_meshes"] for s in summaries),
          {s["id"]: {"missing": s["missing"], "duplicated": s["duplicated"]} for s in summaries if s["missing"] or s["duplicated"]},
          f"{sum(s['record_meshes'] for s in summaries)} meshes")
    worst = max((s["max_drift_cm"] for s in summaries), default=None)
    check(checks, "bounds_match_blender_with_y_negated", worst is not None and worst <= TOLERANCE_CM,
          {"max_drift_cm": worst, "compared": sum(s["matched_once"] for s in summaries)}, f"<= {TOLERANCE_CM} cm")
    check(checks, "actors_in_their_group_sub_level", not any(s["in_wrong_level"] for s in summaries),
          {s["id"]: s["in_wrong_level"] for s in summaries if s["in_wrong_level"]}, "each group's actors in its own sub-level")
    check(checks, "mesh_assets_named_after_meshes", not any(s["wrong_mesh_asset"] for s in summaries),
          {s["id"]: s["wrong_mesh_asset"] for s in summaries if s["wrong_mesh_asset"]}, "asset name = mesh name, in the group's folder")
    check(checks, "no_orphan_mesh_assets", not any(s["orphan_mesh_assets"] for s in summaries),
          {s["id"]: s["orphan_mesh_assets"] for s in summaries if s["orphan_mesh_assets"]},
          "every mesh asset in a group's folder belongs to its record (import_house.py --delete-orphans removes the rest)")
    expected_keys = {key(o["name"]) for g in groups for o in g["record"]["objects"]}
    allowed = tuple(k for k in (key(p) for p in args.allow) if k) or ("\0",)  # an empty prefix would allow everything
    stale = sorted(a.get_actor_label() for a in actors if mesh_components(a)
                   and key(a.get_actor_label()) not in expected_keys and not key(a.get_actor_label()).startswith(allowed))
    check(checks, "no_mesh_actors_outside_records", not stale, stale, "every mesh actor belongs to a record")
    house_levels = {house["persistent_level"]} | {g["level"] for g in groups}
    unsaved = sorted(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() in house_levels)
    check(checks, "house_levels_saved", not unsaved, unsaved, "no unsaved changes in the house's levels")
    house_checks(checks, boxes, set(boxes), expected)

    report = {"checked_at_utc": common.now_utc(), "engine_version": unreal.SystemLibrary.get_engine_version(),
              "persistent_level": common.package_name(world), "groups_file": args.groups, "tolerance_cm": TOLERANCE_CM,
              "test_records": {g["id"]: g["record_source"] for g in groups if "record_source" in g},
              "checks": checks, "groups": summaries, "objects": objects,
              "level_actor_count": len(actors), "mesh_actor_count": sum(1 for a in actors if mesh_components(a))}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for item in checks:
        unreal.log(f"verify_house: {item['status']} {item['name']} {item['actual'] if item['status'] != 'passed' else ''}")
    failed = [c["name"] for c in checks if c["status"] != "passed"]
    unreal.log(f"verify_house: {len(checks) - len(failed)}/{len(checks)} passed; report {output}")


main()
