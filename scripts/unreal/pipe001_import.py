"""PIPE-001 Unreal import: run inside the Unreal Editor (Output Log, Python mode).

    py "<repo>/scripts/unreal/pipe001_import.py"

Creates /Game/House/Maps/L_PIPE001_PowderRoom from the engine's default level
template, removes the template floor so it cannot overlap the slab, then
imports the powder-room FBX into that level with Interchange scene import and
the project's default scene pipelines. Nothing is scaled or rotated here: the
point of the test is to see what Unreal does with the file as exported.

Interchange imports asynchronously, so run pipe001_verify.py once the import
notification has finished.
"""

from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
FBX = REPO / "exports/pipe001-powder-room/Modelo-VIII-v2-powder-room.fbx"
LEVEL = "/Game/House/Maps/L_PIPE001_PowderRoom"
TEMPLATE = "/Engine/Maps/Templates/Template_Default"
CONTENT = "/Game/House/PowderRoom"


def log(message):
    unreal.log(f"PIPE001 import: {message}")


def open_test_level():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        raise RuntimeError(f"{LEVEL} already exists; this script only does the first import")
    if not levels.new_level_from_template(LEVEL, TEMPLATE):
        raise RuntimeError(f"could not create {LEVEL} from {TEMPLATE}")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor):
            log(f"removing template mesh {actor.get_actor_label()}")
            actors.destroy_actor(actor)


def import_fbx():
    if not FBX.is_file():
        raise RuntimeError(f"missing {FBX}")
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    source = unreal.InterchangeManager.create_source_data(str(FBX))
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    if not manager.import_scene(CONTENT, source, params):
        raise RuntimeError("Interchange import_scene returned False")


def main():
    log(f"engine {unreal.SystemLibrary.get_engine_version()}")
    open_test_level()
    import_fbx()
    log(f"started; level {LEVEL}, assets {CONTENT}. Save the level, then run pipe001_verify.py")


main()
