"""Representative Unreal-side work for the update-loop proof (plan S09): apply it, check it survived reimports, remove it.
Run inside the Unreal Editor with L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/s09_overrides.py" --apply      material overrides on 4 imported actors, a light and a prop
    py "<repo>/scripts/unreal/s09_overrides.py" --check      read only: is each still there, unchanged?
    py "<repo>/scripts/unreal/s09_overrides.py" --remove     clear the overrides, delete the light and the prop

The overrides stand in for presentation work (D004: Unreal owns materials, lighting and staging):
- an actor-level material override on two walls (one Blender lengthens in the test, one it leaves alone), on the
  ground floor finish (its group is reimported unchanged), and on a door jamb Blender moves;
- a point light and a staging prop (the engine's cube) in the persistent level, where D021 puts presentation work.
--apply records what it set in work/s09-overrides.json; --check compares with it. Each run saves the levels it
changed without a revision-control checkout and writes work/s09-overrides-<mode>-<UTC>.json. While the prop exists,
run verify_house.py with --allow "S09 test prop" (after any --records), or it fails on an actor outside the records.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

import unreal

OVERRIDE_MATERIAL = "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"
PROP_MESH = "/Engine/BasicShapes/Cube.Cube"
TARGETS = ["Powder room right | wall", "Kitchen stair wall | wall", "Ground floor finish", "Door 3 | carport entrance | jamb"]
LIGHT_LABEL, PROP_LABEL = "S09 test light", "S09 test prop"
LIGHT_AT, PROP_AT = (150.0, -1100.0, 220.0), (150.0, -1100.0, 25.0)  # cm, in the living room
STATE = "work/s09-overrides.json"
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def find(label):
    found = [a for a in actors_sub.get_all_level_actors() if key(a.get_actor_label()) == key(label)]
    if len(found) != 1:
        raise RuntimeError(f"{len(found)} actors labelled like {label!r}; expected exactly one")
    return found[0]


def component(actor):
    return actor.get_components_by_class(unreal.StaticMeshComponent)[0]


def location(actor):
    point = actor.get_actor_location()
    return [round(point.x, 3), round(point.y, 3), round(point.z, 3)]


def set_override(actor, material):
    """set_material() does not mark the actor's level as changed, so modify() first, or the save would skip it."""
    actor.modify()
    component(actor).set_material(0, material)


def apply(common):
    for label in (LIGHT_LABEL, PROP_LABEL):
        if [a for a in actors_sub.get_all_level_actors() if a.get_actor_label() == label]:
            raise RuntimeError(f"{label!r} already exists; run --remove first")
    targets = [find(label) for label in TARGETS]  # all found before anything changes
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.set_current_level_by_name(common.package_name(common.editor_world()).rsplit("/", 1)[-1]):
        raise RuntimeError("could not make the persistent level current")
    material = unreal.EditorAssetLibrary.load_asset(OVERRIDE_MATERIAL)
    for actor in targets:
        set_override(actor, material)
    light = actors_sub.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*LIGHT_AT))
    light.set_actor_label(LIGHT_LABEL)
    prop = actors_sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*PROP_AT))
    prop.set_actor_label(PROP_LABEL)
    prop.static_mesh_component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(PROP_MESH))
    prop.set_actor_scale3d(unreal.Vector(0.5, 0.5, 0.5))


def state():
    rows = {}
    for label in TARGETS:
        try:
            actor = find(label)
        except RuntimeError as exc:
            rows[label] = {"error": str(exc)}
            continue
        material = component(actor).get_material(0)
        rows[label] = {"material_slot_0": material.get_path_name() if material else None, "location_cm": location(actor)}
    for label in (LIGHT_LABEL, PROP_LABEL):
        found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label() == label]
        rows[label] = {"count": len(found), "location_cm": location(found[0]) if found else None}
    return rows


def remove():
    for actor in [find(label) for label in TARGETS]:
        set_override(actor, None)  # back to the mesh's own material
    for actor in actors_sub.get_all_level_actors():
        if actor.get_actor_label() in (LIGHT_LABEL, PROP_LABEL):
            actors_sub.destroy_actor(actor)


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="s09_overrides.py")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--remove", action="store_true")
    args = parser.parse_args(sys.argv[1:])
    world = common.editor_world()
    if not common.package_name(world).endswith("/L_House"):
        raise RuntimeError(f"open L_House first; the editor has {common.package_name(world)} open")
    saved_state = common.REPO / STATE
    report = {"run_at_utc": common.now_utc(), "mode": "apply" if args.apply else "check" if args.check else "remove"}
    if args.check:
        if not saved_state.is_file():
            raise RuntimeError(f"{STATE} is missing; run --apply first")
        expected, actual = json.loads(saved_state.read_text(encoding="utf-8")), state()
        survived = "material_slot_0", "count"  # what must be unchanged: the override, or the light's and prop's presence
        report["differences"] = {label: {"expected": expected.get(label), "actual": row} for label, row in actual.items()
                                 if any(row.get(k) != expected.get(label, {}).get(k) for k in survived)}
        report["moved_cm"] = {}  # informational: a Blender move of an overridden actor should arrive
        for label, row in actual.items():
            before = expected.get(label, {}).get("location_cm")
            if row.get("location_cm") and before and row["location_cm"] != before:
                report["moved_cm"][label] = [round(b - a, 3) for a, b in zip(before, row["location_cm"])]
        report["status"] = "passed" if not report["differences"] else "failed"
    else:
        common.refuse_unsaved_levels()
        if args.apply:
            apply(common)
        else:
            remove()
        common.save_packages(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
        if args.apply:
            saved_state.parent.mkdir(parents=True, exist_ok=True)
            saved_state.write_text(json.dumps(state(), indent=1) + "\n", encoding="utf-8")
    report["state"] = state()
    output = common.write_report("s09-overrides", report["mode"], report)
    unreal.log(f"s09_overrides ({report['mode']}): {report.get('status', 'done')}; report {output}")


main()
