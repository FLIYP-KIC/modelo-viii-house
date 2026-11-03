"""Import the house's export groups into L_House and one sub-level per group, or reimport some of them (plan S08).

Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/import_house.py" [--groups exports/house-v3.1/groups.json] [--only 01 04] [--player-start X Y Z]
    py "<repo>/scripts/unreal/import_house.py" --reimport --only 04 [--groups ...]

Import: creates the persistent level (groups.json "persistent_level") from the default template if it does not
exist, removing the template floor, or uses it if it is the open level. For each group not yet imported it creates
an always-loaded sub-level (the group's "level"), makes it current and imports the group's FBX into the group's
"content" folder with the FBX scene assets pipeline plus the house level pipeline ("Preserve Editor Changed
Properties", D018). A group already imported (its sub-level in the world, one SceneImport asset in its folder) is
skipped, and an empty sub-level left by an interrupted run is reused, so the run can be repeated. Lighting and
staging belong in the persistent level; the sub-levels hold only imported geometry (D021).

Reimport (--reimport, needs --only): with L_House open, reimports each named group through its SceneImport asset,
the editor's route (D018), into its own sub-level. The source is the group's FBX in this checkout, which may differ
from the path stored at import (the report records both). Run apply_mesh_rules.py again afterwards.

Both stop first if a level has unsaved changes, save without a revision-control checkout (IMPORT-001, see
house_unreal.py), and write work/unreal-house-<import|reimport>-<UTC>.json with each group's assets before and
after. Then run apply_mesh_rules.py and verify_house.py.
"""

import argparse
import importlib.util
from pathlib import Path
import sys

import unreal

common = None  # house_unreal.py, loaded in main()
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def load_common():
    """house_unreal.py, loaded by path each run so an edited copy is used without restarting the editor."""
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def log(message):
    unreal.log(f"import_house: {message}")


def open_persistent(path, player_start):
    """Create the persistent level from the template, or check it is the open level."""
    world = common.editor_world()
    if common.package_name(world) == path:
        return world, False
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError(f"{path} exists but is not open; open it (double-click it in the Content Browser), then run this again")
    if not levels_sub.new_level_from_template(path, common.TEMPLATE):
        raise RuntimeError(f"could not create {path} from {common.TEMPLATE}")
    for actor in actors_sub.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor):
            actors_sub.destroy_actor(actor)  # the template floor
        elif isinstance(actor, unreal.PlayerStart) and player_start:
            actor.set_actor_location(unreal.Vector(*player_start), False, False)
    world = common.editor_world()
    common.save_packages([world.get_outermost()])
    return world, True


def make_current(level_path):
    """Make a level of the open world current by package path. EditorLevelUtils.make_level_current() takes a
    LevelStreaming only, so the persistent level needs this route; set_current_level_by_name() matches short names."""
    if not levels_sub.set_current_level_by_name(level_path.rsplit("/", 1)[-1]):
        raise RuntimeError(f"could not make {level_path} the current level")


def save_persistent(world, path):
    """Save the persistent level if it has changes: it holds the list of sub-levels."""
    package = world.get_outermost()
    dirty = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}
    if package.get_name() == path and path in dirty:
        common.save_packages([package])


def group_level(world, group):
    """The group's sub-level: reused if it is in the world and its content folder is empty (an interrupted run),
    created otherwise. Returns None when the group was imported already."""
    content, levels = group["content"], common.world_levels(world)
    assets = unreal.EditorAssetLibrary.list_assets(content, recursive=True, include_folder=False) \
        if unreal.EditorAssetLibrary.does_directory_exist(content) else []
    if assets:
        imports = common.scene_import_assets(content)
        if group["level"] in levels and len(imports) == 1:
            return None
        raise RuntimeError(f"{content} holds {len(assets)} assets but no complete import ({len(imports)} SceneImport "
                           f"assets; sub-level in the world: {group['level'] in levels}). Remove that folder's assets "
                           "and the sub-level, then run this again")
    if group["level"] in levels:
        make_current(group["level"])
        return levels[group["level"]]
    if unreal.EditorAssetLibrary.does_asset_exist(group["level"]):
        raise RuntimeError(f"{group['level']} exists but is not a sub-level of this world; delete it or add it, then run this again")
    streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, group["level"], False)
    level = streaming.get_loaded_level() if streaming else None
    if not level:
        raise RuntimeError(f"could not create the sub-level {group['level']}")
    unreal.EditorLevelUtils.make_level_current(streaming)
    return level


def import_group(world, group, pipelines):
    level = group_level(world, group)
    if level is None:
        return {"skipped": "imported earlier: one SceneImport asset and the sub-level are present"}
    source = unreal.InterchangeManager.create_source_data(str(group["fbx"]))
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = manager.import_scene(group["content"], source, common.import_params(level=level, pipelines=pipelines))
    if ok:
        common.save_packages([level.get_outermost()])
        common.save_content(group["content"])
    return {"fbx": group["fbx"].relative_to(common.REPO).as_posix(), "import_scene_returned": ok}


def reimport_group(world, group):
    level = common.world_levels(world).get(group["level"])
    if not level:
        raise RuntimeError(f"{group['level']} is not a sub-level of the open world; open the persistent level first")
    asset = common.scene_import_asset(group["content"])
    data = asset.get_editor_property("asset_import_data")
    stored = data.script_get_first_filename() if data else ""
    make_current(group["level"])
    source = unreal.InterchangeManager.create_source_data(str(group["fbx"]))
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = manager.import_scene("", source, common.import_params(level=level, reimport_asset=asset))
    if ok:
        common.save_packages([level.get_outermost()])
        common.save_content(group["content"])
    return {"scene_import_asset": asset.get_path_name(), "stored_source": stored, "source": str(group["fbx"]),
            "source_changed": stored != str(group["fbx"]), "import_scene_returned": ok}


def main():
    global common
    common = load_common()

    parser = argparse.ArgumentParser(prog="import_house.py")
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    parser.add_argument("--only", nargs="+", metavar="ID")
    parser.add_argument("--reimport", action="store_true")
    parser.add_argument("--player-start", nargs=3, type=float, metavar=("X", "Y", "Z"), help="cm, Unreal axes; used when the persistent level is created")
    args = parser.parse_args(sys.argv[1:])
    if args.reimport and not args.only:
        raise RuntimeError("--reimport needs --only <group ids>, so a reimport is always deliberate")
    house, groups = common.load_groups(args.groups, args.only)
    common.refuse_unsaved_levels()
    report = {"run_at_utc": common.now_utc(), "engine_version": unreal.SystemLibrary.get_engine_version(),
              "action": "reimport" if args.reimport else "import", "groups_file": args.groups,
              "persistent_level": house["persistent_level"], "groups": []}
    if args.reimport:
        world = common.editor_world()
        if common.package_name(world) != house["persistent_level"]:
            raise RuntimeError(f"open {house['persistent_level']} first; the editor has {common.package_name(world)} open")
    else:
        world, created = open_persistent(house["persistent_level"], args.player_start)
        report["persistent_level_created"] = created
        report["pipelines"], report["level_pipeline_reimport_strategy"] = common.house_pipelines()
    failed = []
    try:
        for group in groups:
            before = common.assets_by_class(group["content"])
            result = reimport_group(world, group) if args.reimport else import_group(world, group, report["pipelines"])
            row = {"id": group["id"], "level": group["level"], "content": group["content"], **result,
                   **common.asset_diff(before, common.assets_by_class(group["content"]))}
            report["groups"].append(row)
            if result.get("import_scene_returned") is False:
                failed.append(group["id"])
            log(f"group {group['id']}: {result.get('skipped') or ('done' if result['import_scene_returned'] else 'FAILED')}")
            save_persistent(world, house["persistent_level"])  # after each group, so a crash leaves no unlisted sub-level
    finally:
        try:
            make_current(house["persistent_level"])
            save_persistent(world, house["persistent_level"])
        except Exception as exc:  # report the original error, not this one
            report["final_step_error"] = f"{type(exc).__name__}: {exc}"
        output = common.write_report("unreal-house", report["action"], report)
        log(f"report {output}")
    if failed:
        raise RuntimeError(f"Interchange returned False for groups {failed}; see the report and the Output Log")
    log(f"{report['action']} done: {len(report['groups'])} groups")


main()
