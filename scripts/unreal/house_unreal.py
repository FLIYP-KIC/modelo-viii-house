"""Helpers shared by the house's Unreal Editor scripts (plan S08). Not run on its own.

The scripts load this file by path on every run, so an edited copy is picked up without restarting the editor (a
plain import would stay cached in the editor's Python session).

Saving (IMPORT-001): LevelEditorSubsystem.save_current_level() always asks revision control to check the level out,
even when revision control is off, and then reports "Unable to Check Out From Revision Control!" for the level
(UE 5.8.4 LevelEditorSubsystem.cpp, SaveCurrentLevel). save_packages() below goes through
EditorLoadingAndSavingUtils.save_packages(), which asks revision control only when it is enabled (FileHelpers.cpp,
InternalCheckoutAndSavePackages), so a scripted import or reimport saves without that message.
"""

from datetime import datetime, timezone
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TEMPLATE = "/Engine/Maps/Templates/Template_Default"
FBX_ASSETS_PIPELINE = "/Interchange/Pipelines/DefaultFBXOBJSceneAssetsPipeline.DefaultFBXOBJSceneAssetsPipeline"
LEVEL_PIPELINE = "/Interchange/Pipelines/DefaultSceneLevelPipeline"
HOUSE_LEVEL_PIPELINE = "/Game/House/Pipelines/House_SceneLevel_PreserveEditorChanges"
assets_lib = unreal.EditorAssetLibrary


def repo_path(relative, suffix=None, under="", must_exist=True):
    """Resolve a repository-relative path, refusing anything outside REPO/<under> or with the wrong suffix."""
    path = (REPO / relative).resolve()
    if not path.is_relative_to(REPO / under) or (suffix and path.suffix.lower() != suffix) or (must_exist and not path.is_file()):
        raise RuntimeError(f"{relative} must be an existing {suffix or 'file'} under {REPO / under}")
    return path


def load_groups(groups_file, only=None):
    """Read exports/<house>/groups.json; return (house, the selected groups, each with its spec and record loaded)."""
    house = json.loads(repo_path(groups_file, ".json", "exports").read_text(encoding="utf-8"))
    known = [g["id"] for g in house["groups"]]
    unknown = sorted(set(only or []) - set(known))
    if unknown:
        raise RuntimeError(f"unknown group ids {unknown}; known: {known}")
    selected = []
    for group in house["groups"]:
        if only and group["id"] not in only:
            continue
        if not (group["level"].startswith("/Game/") and group["content"].startswith("/Game/")):
            raise RuntimeError(f"group {group['id']}: level and content must be under /Game/")
        spec = json.loads(repo_path(group["spec"], ".json", "exports").read_text(encoding="utf-8"))
        record = json.loads(repo_path(spec["output_record"], ".json", "exports").read_text(encoding="utf-8"))
        selected.append(dict(group, spec_data=spec, record=record, fbx=repo_path(spec["output_fbx"], ".fbx", "exports")))
    return house, selected


def use_test_records(groups, records):
    """Replace each group's committed record with its test record in a folder under work/, where one exists (S09).
    Refuses a missing or empty folder, so a mistyped path cannot silently fall back to the committed records."""
    folder = repo_path(records, under="work", must_exist=False)
    found = sorted(folder.glob("*-export-record.json")) if folder.is_dir() else []
    if not found:
        raise RuntimeError(f"no test records (<id>-export-record.json) in {records}")
    for group in groups:
        test = folder / f"{group['id']}-export-record.json"
        if test.is_file():
            group["record"] = json.loads(test.read_text(encoding="utf-8"))
            group["record_source"] = test.relative_to(REPO).as_posix()


def editor_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def package_name(obj):
    return obj.get_outermost().get_name()


def world_levels(world):
    """Levels of the open world, persistent level included, by package name."""
    return {package_name(level): level for level in unreal.EditorLevelUtils.get_levels(world)}


def refuse_unsaved_levels():
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"unsaved changes in {dirty}: save or discard them, then run this again")


def assets_by_class(content):
    found = {}
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        kind = str(assets_lib.find_asset_data(path).asset_class_path.asset_name)
        found.setdefault(kind, []).append(path.split(".")[-1])
    return {k: sorted(v) for k, v in sorted(found.items())}


def asset_diff(before, after):
    old, new = set(sum(before.values(), [])), set(sum(after.values(), []))
    return {"assets_before": {k: len(v) for k, v in before.items()}, "assets_after": {k: len(v) for k, v in after.items()},
            "assets_added": sorted(new - old), "assets_removed": sorted(old - new)}


def house_pipelines():
    """The FBX scene assets pipeline plus the house level pipeline, whose reimport strategy is 'Preserve Editor
    Changed Properties' (D018); created on first use."""
    if assets_lib.does_asset_exist(HOUSE_LEVEL_PIPELINE):
        pipeline = assets_lib.load_asset(HOUSE_LEVEL_PIPELINE)
    else:
        pipeline = assets_lib.duplicate_asset(LEVEL_PIPELINE, HOUSE_LEVEL_PIPELINE)
    if pipeline.get_editor_property("reimport_property_strategy") != unreal.ReimportStrategyFlags.APPLY_EDITOR_CHANGED_PROPERTIES:
        pipeline.set_editor_property("reimport_property_strategy", unreal.ReimportStrategyFlags.APPLY_EDITOR_CHANGED_PROPERTIES)
        assets_lib.save_loaded_asset(pipeline)
    strategy = pipeline.get_editor_property("reimport_property_strategy")
    return [FBX_ASSETS_PIPELINE, pipeline.get_path_name()], getattr(strategy, "name", str(strategy))


def scene_import_assets(content):
    return [path for path in assets_lib.list_assets(content, recursive=True, include_folder=False)
            if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) == "InterchangeSceneImportAsset"]


def scene_import_asset(content):
    found = scene_import_assets(content)
    if len(found) != 1:
        raise RuntimeError(f"{len(found)} SceneImport assets under {content}; give the folder of exactly one import")
    return assets_lib.load_asset(found[0])


def import_params(level=None, pipelines=None, reimport_asset=None):
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    if pipelines:
        params.override_pipelines = [unreal.SoftObjectPath(p) for p in pipelines]
    if reimport_asset:
        params.reimport_asset = reimport_asset
        params.reimport_source_index = -1
    if level:
        params.set_editor_property("import_level", level)  # Interchange spawns new actors here (else the current level)
    return params


def save_packages(packages):
    """Save these packages without a revision-control checkout when revision control is off (IMPORT-001)."""
    packages = [p for p in packages if p]
    if packages and not unreal.EditorLoadingAndSavingUtils.save_packages(packages, False):
        raise RuntimeError(f"could not save {[p.get_name() for p in packages]}")


def save_content(content):
    assets_lib.save_directory(content, only_if_is_dirty=True, recursive=True)


def write_report(prefix, label, report):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = REPO / "work" / f"{prefix}-{label}-{stamp}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def now_utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
