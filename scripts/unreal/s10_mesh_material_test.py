"""Does a material set on an imported mesh asset survive a reimport with the per-sub-level route? (plan S10; an open
question in UPDATE_RUNBOOK.md "Not yet tested").

A one-off test, kept so it can be repeated (for example with a reimport that changes the mesh). It is not part of the
workflow: house materials go on actors as overrides (D023, lookdev_assign.py). It edits one imported mesh asset's
material slot, never its geometry, and --remove puts the imported material back. S10 result: the test material
survived a no-change reimport of group 10 (evidence/unreal/2026-11-03-s10/5a-5e).

Run inside the Unreal Editor with L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/s10_mesh_material_test.py" --apply    give the porch upper step's mesh asset a test material
    py "<repo>/scripts/unreal/import_house.py" --reimport --only 10 a no-change reimport of the porch steps (group 10)
    py "<repo>/scripts/unreal/s10_mesh_material_test.py" --check    read only: is the test material still on the asset?
    py "<repo>/scripts/unreal/s10_mesh_material_test.py" --remove   put the asset's imported material back

The test changes slot 0 of the static mesh asset "Porch upper step" (not an actor) to the engine's basic shape
material, and records the material it replaced in work/s10-mesh-material-test.json. --check also reports the
actor-level material on the same object, which lookdev_assign.py sets, as a second data point for the proven route.
Each run writes work/s10-mesh-material-test-<mode>-<UTC>.json. Only that one asset is saved.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

import unreal

GROUP, OBJECT = "10", "Porch upper step"
TEST_MATERIAL = "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"
STATE = "work/s10-mesh-material-test.json"
assets_lib = unreal.EditorAssetLibrary


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def mesh_asset(group):
    paths = [p for p in assets_lib.list_assets(group["content"], recursive=True, include_folder=False)
             if key(p.split(".")[-1]) == key(OBJECT)
             and str(assets_lib.find_asset_data(p).asset_class_path.asset_name) == "StaticMesh"]
    if len(paths) != 1:
        raise RuntimeError(f"{len(paths)} static meshes named like {OBJECT!r} in {group['content']}; expected one")
    return assets_lib.load_asset(paths[0])


def actor_material():
    actors = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if key(a.get_actor_label()) == key(OBJECT)]
    if len(actors) != 1:
        return f"{len(actors)} actors"
    material = actors[0].get_components_by_class(unreal.StaticMeshComponent)[0].get_material(0)
    return material.get_path_name() if material else None


def slot0(mesh):
    material = mesh.get_material(0)
    return material.get_path_name() if material else None


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="s10_mesh_material_test.py")
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("apply", "check", "remove"):
        mode.add_argument(f"--{name}", action="store_true")
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    args = parser.parse_args(sys.argv[1:])
    selected = "apply" if args.apply else "check" if args.check else "remove"
    house, groups = common.load_groups(args.groups, only=[GROUP])
    if common.package_name(common.editor_world()) != house["persistent_level"]:
        raise RuntimeError(f"open {house['persistent_level']} first")
    mesh = mesh_asset(groups[0])
    state_file = common.REPO / STATE
    report = {"run_at_utc": common.now_utc(), "mode": selected, "mesh_asset": mesh.get_path_name()}
    if selected == "apply":
        if state_file.is_file():
            raise RuntimeError(f"{STATE} exists: a test is in progress; run --check or --remove")
        report["original_material"] = slot0(mesh)
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        mesh.set_material(0, assets_lib.load_asset(TEST_MATERIAL))
        assets_lib.save_loaded_asset(mesh)
    elif not state_file.is_file():
        raise RuntimeError(f"{STATE} is missing; run --apply first")
    else:
        state = json.loads(state_file.read_text(encoding="utf-8"))
        report["original_material"] = state["original_material"]
        if selected == "check":
            report["survived"] = slot0(mesh) == TEST_MATERIAL
        else:
            original = state["original_material"]
            mesh.set_material(0, assets_lib.load_asset(original) if original else None)
            assets_lib.save_loaded_asset(mesh)
            state_file.unlink()
    report["mesh_slot0_now"] = slot0(mesh)
    report["actor_slot0_now"] = actor_material()
    output = common.write_report("s10-mesh-material-test", selected, report)
    reminder = "; the test material stays on the asset until you run --remove" if selected != "remove" else ""
    unreal.log(f"s10_mesh_material_test ({selected}): mesh slot 0 = {report['mesh_slot0_now']}"
               + (f"; survived: {report['survived']}" if "survived" in report else "") + reminder + f"; report {output}")


main()
