"""Import an FBX into a new level with Interchange scene import, or reimport it (plans S03 and S08, D018).

Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/import_fbx_scene.py" --fbx exports/<id>/<file>.fbx --level /Game/House/Maps/L_<Name> --content /Game/House/<Name> [--player-start X Y Z]
    py "<repo>/scripts/unreal/import_fbx_scene.py" --reimport /Game/House/<Name> --level /Game/House/Maps/L_<Name>

Import: refuses an existing level; creates it from the default template and removes the template floor. It imports
with the FBX scene assets pipeline plus the house level pipeline, whose reimport strategy is "Preserve Editor
Changed Properties" (created on first use at /Game/House/Pipelines). Without it, a reimport leaves actor
transforms as they were, so objects moved in Blender stay put (S07b). Interchange stores the pipelines with the
import, so a reimport reuses them. --player-start moves the template's PlayerStart (cm, Unreal axes).

Reimport: what the editor's Reimport on the SceneImport asset does, a scene import with that asset as
reimport_asset. InterchangeManager.reimport_asset() is not that route: in S07b it left the level without its actors.
--level must be the open level holding the imported actors, and the content folder must hold exactly one
SceneImport asset. New meshes a reimport brings in get the pipeline defaults, so run apply_mesh_rules.py again.

Both stop first if a level has unsaved changes, save the level without a revision-control checkout (IMPORT-001),
and write work/unreal-<import|reimport>-<content folder>-<UTC>.json with the assets under the content folder by
class, before and after, and any assets added or removed.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import unreal

REPO = Path(__file__).resolve().parents[2]
TEMPLATE = "/Engine/Maps/Templates/Template_Default"
FBX_ASSETS_PIPELINE = "/Interchange/Pipelines/DefaultFBXOBJSceneAssetsPipeline.DefaultFBXOBJSceneAssetsPipeline"
LEVEL_PIPELINE = "/Interchange/Pipelines/DefaultSceneLevelPipeline"
HOUSE_LEVEL_PIPELINE = "/Game/House/Pipelines/House_SceneLevel_PreserveEditorChanges"
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets_lib = unreal.EditorAssetLibrary


def log(message):
    unreal.log(f"import_fbx_scene: {message}")


def assets_by_class(content):
    found = {}
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        kind = str(assets_lib.find_asset_data(path).asset_class_path.asset_name)
        found.setdefault(kind, []).append(path.split(".")[-1])
    return {k: sorted(v) for k, v in sorted(found.items())}


def refuse_unsaved_levels():
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"unsaved changes in {dirty}: save or discard them, then run this again")


def house_pipelines():
    if assets_lib.does_asset_exist(HOUSE_LEVEL_PIPELINE):
        pipeline = assets_lib.load_asset(HOUSE_LEVEL_PIPELINE)
    else:
        pipeline = assets_lib.duplicate_asset(LEVEL_PIPELINE, HOUSE_LEVEL_PIPELINE)
    pipeline.set_editor_property("reimport_property_strategy", unreal.ReimportStrategyFlags.APPLY_EDITOR_CHANGED_PROPERTIES)
    assets_lib.save_loaded_asset(pipeline)
    strategy = pipeline.get_editor_property("reimport_property_strategy")
    return [FBX_ASSETS_PIPELINE, pipeline.get_path_name()], getattr(strategy, "name", str(strategy))


def new_level(path, player_start):
    if assets_lib.does_asset_exist(path):
        raise RuntimeError(f"{path} already exists; this imports into a new level only")
    if not levels_sub.new_level_from_template(path, TEMPLATE):
        raise RuntimeError(f"could not create {path} from {TEMPLATE}")
    for actor in actors_sub.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor):
            actors_sub.destroy_actor(actor)
        elif isinstance(actor, unreal.PlayerStart) and player_start:
            actor.set_actor_location(unreal.Vector(*player_start), False, False)


def save_open_level():
    """Save the open level without a revision-control checkout. save_current_level() checks the level out even with
    revision control off, which reports "Unable to Check Out From Revision Control!" (IMPORT-001, S08)."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not unreal.EditorLoadingAndSavingUtils.save_packages([world.get_outermost()], False):
        raise RuntimeError(f"could not save {world.get_outermost().get_name()}")


def scene_import_asset(content):
    found = [path for path in assets_lib.list_assets(content, recursive=True, include_folder=False)
             if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) == "InterchangeSceneImportAsset"]
    if len(found) != 1:
        raise RuntimeError(f"{len(found)} SceneImport assets under {content}; give the folder of exactly one import")
    return assets_lib.load_asset(found[0])


def current_level():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]


def import_new(args):
    fbx = (REPO / args.fbx).resolve()
    if not fbx.is_file() or fbx.suffix.lower() != ".fbx" or not fbx.is_relative_to(REPO):
        raise RuntimeError(f"--fbx must be an existing .fbx inside the repository: {args.fbx}")
    if assets_lib.does_directory_exist(args.content) and assets_lib.list_assets(args.content, recursive=True, include_folder=False):
        raise RuntimeError(f"{args.content} already holds assets; import into an empty folder")
    paths, strategy = house_pipelines()  # before the level exists, so a failure here leaves nothing to clean up
    new_level(args.level, args.player_start)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(p) for p in paths]
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = manager.import_scene(args.content, unreal.InterchangeManager.create_source_data(str(fbx)), params)
    if ok:
        save_open_level()
        assets_lib.save_directory(args.content, only_if_is_dirty=True, recursive=True)
    return {"action": "import", "fbx": fbx.relative_to(REPO).as_posix(), "level": args.level, "pipelines": paths,
            "level_pipeline_reimport_strategy": strategy, "import_scene_returned": ok}


def reimport(args):
    if current_level() != args.level:
        raise RuntimeError(f"open {args.level} first; the editor has {current_level()} open")
    asset = scene_import_asset(args.reimport)
    data = asset.get_editor_property("asset_import_data")
    source = data.script_get_first_filename() if data else ""
    if not source or not Path(source).is_file():
        raise RuntimeError(f"the SceneImport asset's source file is missing: {source!r}")
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.reimport_asset = asset
    params.reimport_source_index = -1
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = manager.import_scene("", unreal.InterchangeManager.create_source_data(source), params)
    if ok:
        save_open_level()
        assets_lib.save_directory(args.reimport, only_if_is_dirty=True, recursive=True)
    return {"action": "reimport", "scene_import_asset": asset.get_path_name(), "source": source, "import_scene_returned": ok}


def main():
    parser = argparse.ArgumentParser(prog="import_fbx_scene.py")
    parser.add_argument("--fbx")
    parser.add_argument("--level")
    parser.add_argument("--content")
    parser.add_argument("--player-start", nargs=3, type=float, metavar=("X", "Y", "Z"))
    parser.add_argument("--reimport", metavar="CONTENT")
    args = parser.parse_args(sys.argv[1:])
    folder = args.reimport or args.content
    if not (folder and args.level and folder.startswith("/Game/") and args.level.startswith("/Game/")) or (
            not args.reimport and not args.fbx):
        raise RuntimeError("give --fbx, --level and --content, or --reimport <content folder> and --level (all under /Game/)")
    refuse_unsaved_levels()
    before = assets_by_class(folder)
    result = reimport(args) if args.reimport else import_new(args)
    after = assets_by_class(folder)
    report = {"run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "engine_version": unreal.SystemLibrary.get_engine_version(), "content": folder, **result,
              "assets_before": {k: len(v) for k, v in before.items()}, "assets_after": {k: len(v) for k, v in after.items()},
              "assets_added": sorted(set(sum(after.values(), [])) - set(sum(before.values(), []))),
              "assets_removed": sorted(set(sum(before.values(), [])) - set(sum(after.values(), [])))}
    stamp = report["run_at_utc"].replace(":", "").replace("-", "").replace("+0000", "Z")
    output = REPO / "work" / f"unreal-{result['action']}-{folder.rstrip('/').split('/')[-1]}-{stamp}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1) + "\n")
    if not result["import_scene_returned"]:
        raise RuntimeError(f"{result['action']} FAILED; Interchange returned False (report {output})")
    log(f"{result['action']} done; report {output}")


main()
