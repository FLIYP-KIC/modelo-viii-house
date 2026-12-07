"""S17 step 3 (TOUR-001, D058): box collision on the staged furniture, so the walker stops at it. Run inside the
Unreal Editor with L_House open and Play off (Output Log, Cmd box):

    py "<repo>/scripts/unreal/walkthrough_collision.py" --check     read which pieces have a box; change nothing
    py "<repo>/scripts/unreal/walkthrough_collision.py" --apply     add the boxes, read them back, save the meshes
    py "<repo>/scripts/unreal/walkthrough_collision.py" --remove    take this script's boxes away again

Which pieces (staging.json, the 78 pieces of L_House_Staging): every piece standing on the floor gets one box, the
size of its mesh's bounds (Unreal's "Add Box Simplified Collision"), except the flat ones (rugs and bath mats), which a
walker crosses. Pieces on furniture, shelves or walls (lamps, TVs, vases, bowls, bottles, towels, the paintings, the
laundry basket) get none: the piece under them already blocks, and nothing on a wall is in the way. The floor plants
(the leafy and the tall plant) count as floor pieces.

Collision lives on the static mesh asset, so every piece sharing a mesh shares it: --apply refuses if a mesh is used by
a piece that should have a box and by one that should not. It also refuses before changing anything if a mesh to box
already has collision shapes other than this script's one box (a rerun skips the meshes already boxed), or has unsaved
changes of its own. The house's
own meshes, the walker and the levels are not touched; only the boxed meshes' packages are saved. On a failure it
removes the boxes it added in this run (as --remove does, the mesh then keeps Unreal's "customized collision" mark with
no shapes, which blocks nothing). A reimport of a staging model (staging_place.py) may drop its box: run
--apply again after one.

The capsule collides with simple shapes only (the inspection of 2026-12-07 found 0 on every piece, so nothing blocked
it); a box is a simple shape. Traces that use complex collision (cameras, clicks) still see the real mesh.

Writes work/walkthrough-collision-<mode>-<UTC>.json.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import unreal

HERE = Path(__file__).resolve().parent
HOUSE_LEVEL = "/Game/House/Maps/L_House"
FLAT_MODELS = ("rug", "rug_bedroom", "bath_mat_shower", "bath_mat_vanity", "bath_mat_small")
SIZE_TOLERANCE_CM = 1.0
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meshes_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")


def enum_name(value):
    return value.name if isinstance(value, unreal.EnumBase) else str(value)


def wants_box(piece):
    return piece.get("on") == "floor" and piece.get("model") not in FLAT_MODELS


def staging():
    return json.loads(common.repo_path("unreal/staging/staging.json").read_text(encoding="utf-8"))


def house_world():
    """L_House, open in the editor, with Play off."""
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
        raise RuntimeError("stop Play first (Esc), then run this again")
    world = common.editor_world()
    if common.package_name(world) != HOUSE_LEVEL:
        raise RuntimeError(f"open {HOUSE_LEVEL} first (load_level line), then run this again")
    return world


def staged_actors(data):
    """Each piece's actor in the staging sub-level, by its label; refused if any is missing or doubled."""
    found = {}
    for actor in actors_sub.get_all_level_actors():
        if isinstance(actor, unreal.StaticMeshActor) and common.package_name(actor) == data["sublevel"]:
            found.setdefault(actor.get_actor_label(), []).append(actor)
    labels = [data["label_prefix"] + p["name"] for p in data["pieces"]]
    missing = [label for label in labels if label not in found]
    doubled = [label for label in labels if len(found.get(label, [])) > 1]
    if missing or doubled:
        raise RuntimeError(f"L_House_Staging does not match staging.json: missing {missing}, doubled {doubled}")
    return {label: found[label][0] for label in labels}


def boxes(mesh):
    """This mesh's simple boxes as [centre, size] in cm, read from its body setup."""
    geom = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    rows = []
    for box in geom.get_editor_property("box_elems"):
        centre = box.get_editor_property("center")
        rows.append({"centre_cm": [round(centre.x, 2), round(centre.y, 2), round(centre.z, 2)],
                     "size_cm": [round(box.get_editor_property(a), 2) for a in ("x", "y", "z")]})
    return rows


def mesh_size(mesh):
    bounds = mesh.get_bounding_box()
    return [round(bounds.max.x - bounds.min.x, 2), round(bounds.max.y - bounds.min.y, 2),
            round(bounds.max.z - bounds.min.z, 2)]


def mesh_state(mesh):
    """The mesh's collision as the report and the checks read it."""
    count = meshes_sub.get_simple_collision_count(mesh)
    if count < 0:
        raise RuntimeError(f"Unreal could not read the collision of {mesh.get_path_name()}")
    return {"simple_shapes": count, "boxes": boxes(mesh),
            "mesh_size_cm": mesh_size(mesh),
            "complexity": enum_name(meshes_sub.get_collision_complexity(mesh))}


def one_fitting_box(state):
    """True when the mesh has exactly one box, the size of its bounds (what this script adds)."""
    if state["simple_shapes"] != 1 or len(state["boxes"]) != 1:
        return False
    return all(abs(a - b) <= SIZE_TOLERANCE_CM for a, b in zip(state["boxes"][0]["size_cm"], state["mesh_size_cm"]))


def plan(data):
    """Each mesh with the pieces that use it and whether it gets a box; refused if a mesh's pieces disagree."""
    actors = staged_actors(data)
    meshes, pieces = {}, []
    for piece in data["pieces"]:
        actor = actors[data["label_prefix"] + piece["name"]]
        component = actor.get_editor_property("static_mesh_component")
        mesh = component.get_editor_property("static_mesh")
        if mesh is None:
            raise RuntimeError(f"{piece['name']} has no mesh")
        path, box = mesh.get_path_name(), wants_box(piece)
        entry = meshes.setdefault(path, {"mesh": mesh, "box": box, "pieces": []})
        if entry["box"] != box:
            raise RuntimeError(f"{path} is used by pieces that should and should not have a box: "
                               f"{entry['pieces'] + [piece['name']]}")
        entry["pieces"].append(piece["name"])
        pieces.append({"name": piece["name"], "room": piece.get("room"), "on": piece.get("on"), "box": box,
                       "mesh": path, "component_collision": enum_name(component.get_collision_enabled()),
                       "component_profile": str(component.get_collision_profile_name())})
    return meshes, pieces


def dirty_packages():
    utils = unreal.EditorLoadingAndSavingUtils
    packages = list(utils.get_dirty_map_packages()) + list(utils.get_dirty_content_packages())
    return sorted({p.get_name() for p in packages})


def summary(rows, pieces):
    boxed = [r for r in rows if r["box"]]
    good = [r for r in boxed if one_fitting_box(r["after"])]
    stray = [r["mesh"] for r in rows if not r["box"] and r["after"]["simple_shapes"]]
    blocked = [p["name"] for p in pieces if p["box"] and p["component_collision"] != "QUERY_AND_PHYSICS"]
    text = (f"{sum(p['box'] for p in pieces)} of {len(pieces)} pieces should block ({len(boxed)} meshes); "
            f"{len(good)} of {len(boxed)} meshes have their one fitting box")
    if stray:
        text += f"; WARNING: meshes that should have none have shapes: {stray}"
    if blocked:
        text += f"; WARNING: pieces whose collision is not on: {blocked}"
    return text, len(good) == len(boxed) and not stray and not blocked


def check():
    house_world()
    data = staging()
    meshes, pieces = plan(data)
    rows = [{"mesh": path, "box": e["box"], "pieces": e["pieces"], "after": mesh_state(e["mesh"])}
            for path, e in sorted(meshes.items())]
    text, ok = summary(rows, pieces)
    report = {"run_at_utc": common.now_utc(), "mode": "check", "meshes": rows, "pieces": pieces, "all_good": ok,
              "summary": text}
    output = common.write_report("walkthrough-collision", "check", report)
    unreal.log(f"walkthrough_collision (check): {text}; {'ALL GOOD' if ok else 'NOT ALL GOOD'}; report {output}")


def refuse_foreign_shapes(meshes):
    """Before any change: a mesh to box may hold nothing, or exactly this script's fitting box."""
    foreign = []
    for path, entry in meshes.items():
        state = mesh_state(entry["mesh"])
        entry["before"] = state
        if entry["box"] and state["simple_shapes"] and not one_fitting_box(state):
            foreign.append(f"{path} ({state['simple_shapes']} shapes)")
    if foreign:
        raise RuntimeError(f"these meshes already have other collision; not touched: {foreign}")


def apply():
    house_world()
    common.refuse_unsaved_levels()
    data = staging()
    meshes, pieces = plan(data)
    refuse_foreign_shapes(meshes)
    before_dirty = dirty_packages()
    pending = sorted({path.split(".")[0] for path, e in meshes.items() if e["box"]} & set(before_dirty))
    if pending:
        raise RuntimeError(f"these meshes have unsaved changes: save or discard them first, then run this again: {pending}")
    report = {"run_at_utc": common.now_utc(), "mode": "apply", "finished": False, "added": [], "skipped": []}
    try:
        for path, entry in sorted(meshes.items()):
            if not entry["box"]:
                continue
            if entry["before"]["simple_shapes"]:
                report["skipped"].append(path)
                continue
            index = meshes_sub.add_simple_collisions(entry["mesh"], unreal.ScriptCollisionShapeType.BOX)
            if index < 0:
                raise RuntimeError(f"Unreal could not add a box to {path}")
            report["added"].append(path)
        rows = [{"mesh": path, "box": e["box"], "pieces": e["pieces"], "before": e["before"],
                 "after": mesh_state(e["mesh"])} for path, e in sorted(meshes.items())]
        wrong = [f"{r['mesh']} (boxes {r['after']['boxes']}, mesh size {r['after']['mesh_size_cm']} cm)"
                 for r in rows if r["box"] and not one_fitting_box(r["after"])]
        if wrong:
            raise RuntimeError(f"these meshes do not read back with one box the size of the mesh: {wrong}")
        allowed = {path.split(".")[0] for path in report["added"]}
        strays = sorted(set(dirty_packages()) - set(before_dirty) - allowed)
        if strays:
            raise RuntimeError(f"other packages became unsaved during the run, stopping before any save: {strays}")
        common.save_packages([meshes[path]["mesh"].get_outermost() for path in report["added"]])
        report["meshes"], report["pieces"] = rows, pieces
        report["summary"], report["all_good"] = summary(rows, pieces)
        report["finished"] = True
    except Exception as error:
        report["error"] = str(error)
        report["undone"] = undo(meshes, report["added"])
        raise
    finally:
        report["unsaved_after"] = dirty_packages()
        output = common.write_report("walkthrough-collision", "apply", report)
        unreal.log(f"walkthrough_collision (apply): report {output}")
    saved = f"saved {len(report['added'])} meshes" if report["added"] else "nothing to add, all already boxed"
    unreal.log(f"walkthrough_collision (apply): {report['summary']}; added {len(report['added'])}, already boxed "
               f"{len(report['skipped'])}; {'ALL GOOD' if report['all_good'] else 'NOT ALL GOOD'}; {saved}")


def undo(meshes, added):
    """Take away the boxes this run added and save those meshes as they were; report what could not be undone."""
    failed = []
    for path in added:
        mesh = meshes[path]["mesh"]
        try:
            if not meshes_sub.remove_collisions(mesh) or meshes_sub.get_simple_collision_count(mesh) != 0:
                failed.append(path)
                continue
            common.save_packages([mesh.get_outermost()])
        except Exception as error:
            failed.append(f"{path}: {error}")
    return {"removed": [p for p in added if p not in failed], "failed": failed}


def remove():
    """Take away only the boxes this script adds (one fitting box on a mesh that should have one)."""
    house_world()
    common.refuse_unsaved_levels()
    data = staging()
    meshes, _ = plan(data)
    report = {"run_at_utc": common.now_utc(), "mode": "remove", "removed": [], "left": []}
    try:
        for path, entry in sorted(meshes.items()):
            if not entry["box"]:
                continue
            state = mesh_state(entry["mesh"])
            if not one_fitting_box(state):
                if state["simple_shapes"]:
                    report["left"].append(f"{path} ({state['simple_shapes']} shapes, not this script's box)")
                continue
            if not meshes_sub.remove_collisions(entry["mesh"]) or meshes_sub.get_simple_collision_count(entry["mesh"]):
                raise RuntimeError(f"could not remove the box from {path}")
            common.save_packages([entry["mesh"].get_outermost()])
            report["removed"].append(path)
    finally:
        report["unsaved_after"] = dirty_packages()
        output = common.write_report("walkthrough-collision", "remove", report)
    unreal.log(f"walkthrough_collision (remove): removed {len(report['removed'])} boxes, left "
               f"{report['left'] or 'none'}; report {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true", help="read which pieces have a box; change nothing")
    modes.add_argument("--apply", action="store_true", help="add the boxes, read them back, save the meshes")
    modes.add_argument("--remove", action="store_true", help="take this script's boxes away again")
    args = parser.parse_args(sys.argv[1:])
    if args.check:
        check()
    elif args.apply:
        apply()
    else:
        remove()


main()
