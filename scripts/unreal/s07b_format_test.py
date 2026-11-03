"""S07b Unreal-side format test: run inside the Unreal Editor (Output Log, Python mode).

    py "<repo>/scripts/unreal/s07b_format_test.py"
    py "<repo>/scripts/unreal/s07b_format_test.py" --reset    (deletes /Game/Tests/S07b first)

Needs the S07a test exports, made in Blender beforehand:
    python3 scripts/run_format_test.py --record work/format-test/format-test-record.json
    python3 scripts/run_format_test.py --edit --out work/format-test/edited --record work/format-test/edited/format-test-record.json

Three passes, each in its own level /Game/Tests/S07b/Maps/L_S07b_<PASS> made from the default template
(template floor removed): FBX with the default scene pipelines; FBX with the scene level pipeline's reimport
strategy set to "Preserve Editor Changed Properties"; USD. Each copies its export to
work/format-test/unreal-source/ and imports it into the level. FBX goes through Interchange scene import
(synchronous from Python in UE 5.8). USD goes through the USD Importer plugin's stage importer, UE 5.8's
supported USD route: Interchange's own USD translator is the separate, experimental InterchangeOpenUSD
plugin, which this project does not enable. Records actors, static meshes, material slots, collision and
bounds against work/format-test/source-objects.json. Then makes the UNREAL_EDITS in Unreal, copies the
Blender-edited export over the source file, reimports and records, per edited object, whether the Blender
change arrived and the Unreal edit survived. Writes work/format-test/unreal-format-test.json. Saves only
under /Game/Tests/S07b, and stops first if another level has unsaved changes.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import sys

import unreal

REPO = Path(__file__).resolve().parents[2]
WORK = REPO / "work/format-test"
STAGED = WORK / "unreal-source"
OUTPUT = WORK / "unreal-format-test.json"
ROOT = "/Game/Tests/S07b"
TEMPLATE = "/Engine/Maps/Templates/Template_Default"
FORMATS = {"fbx": "format-test.fbx", "fbx_preserve": "format-test.fbx", "usd": "format-test.usdc"}
FBX_ASSETS_PIPELINE = "/Interchange/Pipelines/DefaultFBXOBJSceneAssetsPipeline.DefaultFBXOBJSceneAssetsPipeline"
LEVEL_PIPELINE = "/Interchange/Pipelines/DefaultSceneLevelPipeline"  # BaseEngine.ini scene stack, with the above
PRESERVE_PIPELINE = f"{ROOT}/Pipelines/S07b_SceneLevel_PreserveEditorChanges"
TOLERANCE_CM = 0.5
MARKER = "/Engine/BasicShapes/BasicShapeMaterial"  # stands in for a staged Unreal material
UNREAL_MOVE_CM = 50.0
# Unreal-side edits after the first import, each paired with what Blender changes (work/format-test/edited/edits.json):
UNREAL_EDITS = (
    ("Powder room rear | wall", "override"),  # Blender moves it +10 cm in X
    ("Powder room right | wall", "override"),  # Blender leaves it alone
    ("Under-stair closet left | wall", "move_up"),  # Blender moves it +10 cm in X: a transform conflict
    ("Under-stair closet side | wall", "move_up"),  # Blender leaves it alone
    ("Kitchen stair wall | wall", "mesh_slot"),  # Blender raises its mesh 5 cm
    ("Kitchen island", "mesh_slot"),  # Blender leaves it alone
)
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
meshes_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assets_lib = unreal.EditorAssetLibrary


def log(message):
    unreal.log(f"S07b: {message}")


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def reset():
    if assets_lib.does_directory_exist(ROOT):
        unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
        assets_lib.delete_directory(ROOT)  # returns False when only the empty folder is left behind
        for label in FORMATS:  # delete_directory leaves level (.umap) packages in place
            level = level_path(label)
            if assets_lib.does_asset_exist(level) and not assets_lib.delete_asset(level):
                raise RuntimeError(f"could not delete {level}")
        unreal.SystemLibrary.collect_garbage()
        left = assets_lib.list_assets(ROOT, recursive=True, include_folder=False)
        if left:
            raise RuntimeError(f"could not delete {len(left)} assets under {ROOT}")
        log(f"deleted the assets and levels under {ROOT}")


def level_path(label):
    return f"{ROOT}/Maps/L_S07b_{label.upper()}"


def new_level(label):
    path = level_path(label)
    if assets_lib.does_asset_exist(path):
        raise RuntimeError(f"{path} already exists; run with --reset")
    if not levels_sub.new_level_from_template(path, TEMPLATE):
        raise RuntimeError(f"could not create {path} from {TEMPLATE}")
    for actor in actors_sub.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor):
            actors_sub.destroy_actor(actor)
    return path


def stage(source):
    """Copy an export to the fixed path Unreal imports from, as a re-export to the same file would."""
    STAGED.mkdir(exist_ok=True)
    target = STAGED / source.name
    shutil.copy2(source, target)
    if (source.parent / "textures").is_dir():
        shutil.copytree(source.parent / "textures", STAGED / "textures", dirs_exist_ok=True)
    return target


def preserve_pipelines():
    """The FBX scene stack with the level pipeline's reimport strategy set to keep editor-changed actor properties.
    Given at the first import, Interchange stores it in the import data and reuses it on reimport."""
    if assets_lib.does_asset_exist(PRESERVE_PIPELINE):
        pipeline = assets_lib.load_asset(PRESERVE_PIPELINE)
    else:
        pipeline = assets_lib.duplicate_asset(LEVEL_PIPELINE, PRESERVE_PIPELINE)
    pipeline.set_editor_property("reimport_property_strategy", unreal.ReimportStrategyFlags.APPLY_EDITOR_CHANGED_PROPERTIES)
    assets_lib.save_loaded_asset(pipeline)
    strategy = pipeline.get_editor_property("reimport_property_strategy")
    return [FBX_ASSETS_PIPELINE, pipeline.get_path_name()], getattr(strategy, "name", str(strategy))


def import_scene(path, content, preserve=False):
    if path.suffix == ".usdc":
        return import_usd(path, content)
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    source = unreal.InterchangeManager.create_source_data(str(path))
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    result = {"route": "Interchange import_scene", "pipelines": "project default scene stack (BaseEngine.ini)"}
    if preserve:
        paths, strategy = preserve_pipelines()
        params.override_pipelines = [unreal.SoftObjectPath(p) for p in paths]
        result.update({"pipelines": paths, "level_pipeline_reimport_strategy": strategy})
    translatable = manager.can_translate_source_data(source, True)
    ok = manager.import_scene(content, source, params) if translatable else False
    return {**result, "translator_found": translatable, "import_scene_returned": ok}


def import_usd(path, content):
    """USD stage importer with replace policies, so a second run over the same file is its reimport."""
    options = unreal.UsdStageImportOptions()
    for name, value in (("import_actors", True), ("import_geometry", True), ("import_materials", True),
                        ("existing_actor_policy", unreal.ReplaceActorPolicy.REPLACE),
                        ("existing_asset_policy", unreal.ReplaceAssetPolicy.REPLACE)):
        options.set_editor_property(name, value)
    task = unreal.AssetImportTask()
    for name, value in (("filename", str(path)), ("destination_path", content), ("automated", True),
                        ("replace_existing", True), ("save", False), ("options", options)):
        task.set_editor_property(name, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = list(task.get_editor_property("imported_object_paths"))
    return {"route": "USD stage importer (AssetImportTask)", "imported_objects": len(imported),
            "import_scene_returned": bool(imported)}


def scene_asset(content):
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) == "InterchangeSceneImportAsset":
            return assets_lib.load_asset(path)
    return None


def reimport(asset, path, content):
    """FBX: what the editor's Reimport on the SceneImport asset does (AssetDefinition_InterchangeSceneImportAsset):
    a scene import with the asset as ReimportAsset and no content path. ReimportAsset() is not that route: it
    reimports as an asset import and, in a first S07b run, left the level without the imported actors.
    USD has no SceneImport asset: its reimport is the stage importer run again with replace policies."""
    if path.suffix == ".usdc":
        again = import_usd(path, content)
        return {"route": again["route"] + ", replace policies", "ok": again["import_scene_returned"]}
    if asset is None:
        return {"route": "no SceneImport asset found", "ok": False}
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.reimport_asset = asset
    params.reimport_source_index = -1
    source = unreal.InterchangeManager.create_source_data(str(path))
    return {"route": "import_scene with the SceneImport asset as reimport_asset (editor Reimport)",
            "ok": manager.import_scene("", source, params)}


def box(actor):
    origin, extent = actor.get_actor_bounds(False)
    return [[origin.x - extent.x, origin.y - extent.y, origin.z - extent.z],
            [origin.x + extent.x, origin.y + extent.y, origin.z + extent.z]]


def expected_box(row):
    (x0, y0, z0), (x1, y1, z1) = row["min"], row["max"]
    return [[x0 * 100, -y1 * 100, z0 * 100], [x1 * 100, -y0 * 100, z1 * 100]]


def drift(a, b):
    return max(abs(p - q) for ca, cb in zip(a, b) for p, q in zip(ca, cb))


def mesh_row(mesh):
    row = {"asset": mesh.get_path_name().split(".")[-1], "path": mesh.get_path_name(),
           "slots": [], "uv_channels": meshes_sub.get_num_uv_channels(mesh, 0)}
    for slot in mesh.get_editor_property("static_materials"):
        material = slot.get_editor_property("material_interface")
        row["slots"].append({"slot": str(slot.get_editor_property("material_slot_name")),
                             "material": material.get_path_name() if material else None})
    try:
        body = mesh.get_editor_property("body_setup")
        geometry = body.get_editor_property("agg_geom")
        trace = body.get_editor_property("collision_trace_flag")
        row["collision"] = {"trace": getattr(trace, "name", str(trace)),
                            "boxes": len(geometry.get_editor_property("box_elems")),
                            "convex": len(geometry.get_editor_property("convex_elems")),
                            "spheres": len(geometry.get_editor_property("sphere_elems")),
                            "capsules": len(geometry.get_editor_property("sphyl_elems"))}
    except Exception as error:  # a mesh without a body setup is a finding, not a crash
        row["collision"] = {"error": repr(error)}
    return row


def snapshot(content):
    """Every level actor that renders a static mesh, keyed by its normalised label; assets under content by class;
    and the level's actor list as a whole, which also shows duplicates of actors without meshes."""
    rows, assets = {}, {}
    level_actors = actors_sub.get_all_level_actors()
    assets["_level_actor_entries"] = [len(level_actors), len({a.get_path_name() for a in level_actors})]
    for actor in level_actors:
        components = [c for c in actor.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        if not components:
            continue
        parent = actor.get_attach_parent_actor()
        component = components[0]
        rows.setdefault(key(actor.get_actor_label()), []).append({
            "label": actor.get_actor_label(),
            "parent": parent.get_actor_label() if parent else None,
            "mesh": mesh_row(component.static_mesh),
            "overrides": [m.get_path_name() if m else None for m in component.get_editor_property("override_materials")],
            "bounds_cm": [[round(v, 3) for v in corner] for corner in box(actor)],
            "components": len(components),
        })
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        kind = str(assets_lib.find_asset_data(path).asset_class_path.asset_name)
        assets.setdefault(kind, []).append(path.split(".")[-1])
    return rows, assets


def find(rows, name):
    found = rows.get(key(name), [])
    return found[0] if len(found) == 1 else None


def compare(rows, assets, expected, skip=()):
    """skip: objects left out of the bounds drift because a test edit moves them on purpose."""
    entries, distinct = assets["_level_actor_entries"]
    assets = {k: v for k, v in assets.items() if not k.startswith("_")}
    out = {"level_actor_entries": entries, "level_actors_distinct": distinct,
           "actors_with_meshes": sum(len(v) for v in rows.values()),
           "static_mesh_components": sum(a["components"] for v in rows.values() for a in v),
           "assets_by_class": {k: len(v) for k, v in sorted(assets.items())},
           "material_assets": sorted(n for k, v in assets.items() if "Material" in k for n in v)}
    matched, unmatched, drifts, kept_flip = {}, [], [], []
    for name, row in expected.items():
        found = rows.get(key(name), [])
        if len(found) != 1:
            unmatched.append({"object": name, "matches": len(found)})
            continue
        actor = matched[name] = found[0]
        if name not in skip:
            drifts.append(drift(actor["bounds_cm"], expected_box(row)))
        unflipped = [[v * 100 for v in row["min"]], [v * 100 for v in row["max"]]]
        kept_flip.append(drift(actor["bounds_cm"], unflipped))
    names = {n: key(a["mesh"]["asset"]) for n, a in matched.items()}
    out.update({
        "objects_expected": len(expected), "objects_matched_once": len(matched), "unmatched": unmatched,
        "bounds_drift_excludes": list(skip),
        "max_bounds_drift_cm_y_negated": round(max(drifts), 4) if drifts else None,
        "bounds_within_tolerance": bool(drifts) and not unmatched and max(drifts) <= TOLERANCE_CM,
        "y_kept_mapping_max_drift_cm": round(max(kept_flip), 4) if kept_flip else None,
        "mesh_asset_named_as_object": sum(1 for n, k in names.items() if k == key(n)),
        "mesh_asset_names_differing": sorted(f"{n} -> {matched[n]['mesh']['asset']}" for n, k in names.items() if k != key(n)),
        "slot_names_match_blender_materials": sum(
            1 for n, a in matched.items() if sorted(key(s["slot"]) for s in a["mesh"]["slots"]) == sorted(key(m) for m in expected[n]["materials"])),
        "slot_name_examples": sorted({s["slot"] for a in matched.values() for s in a["mesh"]["slots"]})[:8],
        "objects_with_parents": sum(1 for n in matched if expected[n]["parent"]),
        "parents_kept": sum(1 for n, a in matched.items() if expected[n]["parent"] and a["parent"] and key(a["parent"]) == key(expected[n]["parent"])),
        "meshes_with_uvs": sum(1 for a in matched.values() if a["mesh"]["uv_channels"] >= 1),
        "collision": summarise_collision(matched.values()),
    })
    return out, matched


def summarise_collision(actors):
    kinds = {}
    for actor in actors:
        c = actor["mesh"]["collision"]
        label = "error" if "error" in c else f"{c['trace']}, simple shapes {c['boxes'] + c['convex'] + c['spheres'] + c['capsules']}"
        kinds[label] = kinds.get(label, 0) + 1
    return kinds


def presentation_edits():
    """Apply UNREAL_EDITS: a component material override, a 50 cm move up, or a material on the mesh asset's slot 0.
    An object that is not exactly one actor (USD imports everything as one actor) is recorded as not applied."""
    marker = unreal.load_asset(MARKER)
    by_label = {}
    for actor in actors_sub.get_all_level_actors():
        by_label.setdefault(key(actor.get_actor_label()), {})[actor.get_path_name()] = actor
    done = {}
    for name, kind in UNREAL_EDITS:
        found = list(by_label.get(key(name), {}).values())
        components = found[0].get_components_by_class(unreal.StaticMeshComponent) if len(found) == 1 else []
        if not components:
            done[name] = {"edit": kind, "applied": False, "reason": f"{len(found)} matching actors"}
            continue
        if kind == "override":
            components[0].set_material(0, marker)
        elif kind == "move_up":
            found[0].add_actor_world_offset(unreal.Vector(0, 0, UNREAL_MOVE_CM), False, False)
        else:
            components[0].static_mesh.set_material(0, marker)
            assets_lib.save_loaded_asset(components[0].static_mesh)
        done[name] = {"edit": kind, "applied": True}
    return done


def blender_changes(edits):
    """Expected change of each edited object's bounds, in Unreal centimetres (Blender Y negated)."""
    changes = {}
    for row in edits.get("moved", []):
        x, y, z = (v * 100 for v in row["offset_m"])
        changes[row["object"]] = {"kind": "move", "min": [x, -y, z], "max": [x, -y, z]}
    if edits.get("mesh_raised"):
        rise = edits["mesh_raised"]["rise_m"] * 100
        changes[edits["mesh_raised"]["object"]] = {"kind": "mesh raised", "min": [0, 0, rise], "max": [0, 0, rise]}
    return changes


def near(a, b):
    return all(abs(p - q) <= TOLERANCE_CM for p, q in zip(a, b))


def has_marker(materials):
    return any(m and MARKER.split("/")[-1] in m for m in materials)


def edit_cases(before, after, edits, applied):
    """For each object with a Blender change or an Unreal edit: how its bounds moved from the first import, whether the
    Blender change arrived and whether the Unreal edit survived (None when it could not be applied or measured)."""
    changes = blender_changes(edits)
    cases = {}
    for name in sorted(set(changes) | {n for n, _ in UNREAL_EDITS}):
        old, new = find(before, name), find(after, name)
        edit = applied.get(name, {"edit": None, "applied": False})
        change = changes.get(name, {"kind": None, "min": [0, 0, 0], "max": [0, 0, 0]})
        case = {"blender_change": change["kind"], "unreal_edit": edit["edit"], "unreal_edit_applied": edit["applied"],
                "delta_min_cm": None, "delta_max_cm": None, "blender_change_arrived": None, "unreal_edit_survived": None}
        if old and new:
            moved_up = [0, 0, UNREAL_MOVE_CM if edit["applied"] and edit["edit"] == "move_up" else 0]
            dmin = [n - o for n, o in zip(new["bounds_cm"][0], old["bounds_cm"][0])]
            dmax = [n - o for n, o in zip(new["bounds_cm"][1], old["bounds_cm"][1])]
            case.update({"delta_min_cm": [round(v, 3) for v in dmin], "delta_max_cm": [round(v, 3) for v in dmax]})
            if change["kind"]:  # arrived = the bounds moved by the Blender change, give or take a kept Unreal move
                case["blender_change_arrived"] = (near(dmin, [a + b for a, b in zip(change["min"], moved_up)])
                                                  or near(dmin, change["min"])) and near(
                    [a - b for a, b in zip(dmax, dmin)], [a - b for a, b in zip(change["max"], change["min"])])
            if edit["applied"]:
                case["unreal_edit_survived"] = {
                    "override": has_marker(new["overrides"]),
                    "mesh_slot": has_marker([s["material"] for s in new["mesh"]["slots"][:1]]),
                    "move_up": abs(dmin[2] - change["min"][2] - UNREAL_MOVE_CM) <= TOLERANCE_CM,
                }[edit["edit"]]
        cases[name] = case
    return cases


def after_reimport(before, after, edits, applied):
    """What the reimport changed, and which Unreal-side edits survived it."""
    same_asset = sum(1 for k, v in before.items() if len(v) == 1 and len(after.get(k, [])) == 1
                     and v[0]["mesh"]["path"] == after[k][0]["mesh"]["path"])
    return {
        "actors_with_meshes_before_after": [sum(len(v) for v in before.values()), sum(len(v) for v in after.values())],
        "duplicated_labels_after": sorted(v[0]["label"] for v in after.values() if len(v) > 1),
        "mesh_asset_paths_unchanged": same_asset,
        "edit_cases": edit_cases(before, after, edits, applied),
    }


def run_format(label, expected, expected_after, edits):
    content = f"{ROOT}/{label.upper()}"
    result = {"level": new_level(label), "content": content}
    path = stage(WORK / FORMATS[label])
    result["import"] = import_scene(path, content, preserve=label == "fbx_preserve")
    if not result["import"]["import_scene_returned"]:
        return result
    rows, assets = snapshot(content)
    result["first_import"], _ = compare(rows, assets, expected)
    result["first_import"]["level_actors"] = {k: v for k, v in sorted(rows.items())}
    result["unreal_edits"] = applied = presentation_edits()
    levels_sub.save_current_level()
    assets_lib.save_directory(ROOT, only_if_is_dirty=True, recursive=True)
    stage(WORK / "edited" / FORMATS[label])
    result["reimport"] = reimport(scene_asset(content), path, content)
    if not result["reimport"]["ok"]:  # no metrics from a failed reimport
        return result
    after, after_assets = snapshot(content)
    edited = sorted({n for n, _ in UNREAL_EDITS} | set(blender_changes(edits)))
    result["after_reimport"], _ = compare(after, after_assets, expected_after, skip=edited)
    result["after_reimport"].update(after_reimport(rows, after, edits, applied))
    levels_sub.save_current_level()
    assets_lib.save_directory(ROOT, only_if_is_dirty=True, recursive=True)
    return result


def refuse_unsaved_levels():
    """Each pass opens a new level without saving the open one, so stop if a level outside ROOT has unsaved changes."""
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
             if not p.get_name().startswith(ROOT + "/")]
    if dirty:
        raise RuntimeError(f"unsaved changes in {dirty}: save or discard them, then run this again")


def main():
    refuse_unsaved_levels()
    if "--reset" in sys.argv[1:]:
        reset()
    expected = json.loads((WORK / "source-objects.json").read_text())
    expected_after = json.loads((WORK / "edited/source-objects.json").read_text())
    edits = json.loads((WORK / "edited/edits.json").read_text())
    report = {"checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "engine_version": unreal.SystemLibrary.get_engine_version(), "tolerance_cm": TOLERANCE_CM,
              "presentation_marker_material": MARKER, "unreal_move_cm": UNREAL_MOVE_CM, "blender_edits": edits,
              "unreal_edits": [{"object": n, "edit": k} for n, k in UNREAL_EDITS], "formats": {}}
    for label in FORMATS:
        try:
            report["formats"][label] = run_format(label, expected, expected_after, edits)
        except Exception as error:  # record and continue, so one format's failure still leaves the other's evidence
            report["formats"][label] = {"error": repr(error)}
        log(f"{label}: {json.dumps({k: v for k, v in report['formats'][label].items() if k in ('import', 'reimport', 'error')})}")
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n")
    log(f"done; report {OUTPUT}")


main()
