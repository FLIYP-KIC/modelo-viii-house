"""S17 (TOUR-001): the walkthrough character. Run inside the Unreal Editor with L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/walkthrough_setup.py" --inspect    read what Play uses today; change nothing

--inspect (S17 step 2, first pass) reads, without changing or saving anything:
1. Which game mode Play uses in L_House: the level's own override (World Settings, "GameMode Override") or, without
   one, the project default (DefaultEngine.ini sets the Third Person game mode), and the pawn class it spawns.
2. For each Blueprint in the First Person and Third Person template folders: its parent class and class defaults. For
   characters: the capsule's radius and half-height, the walking settings (speed, acceleration, step height, walkable
   slope, jump) and the eye height, plus every component the Blueprint adds (the camera's place sets the eye height;
   the arms' visibility). For game modes: the pawn and controller classes. For the controller and camera manager:
   the view limits and field of view.
3. Every PlayerStart in the open world: its level, place and turn.
4. The staged furniture (the actors of L_House_Staging): each one's mesh, collision complexity, number of simple
   collision shapes and collision setting, mesh and component, plus the actor's size.
Then it checks that no level or asset became unsaved during the run (the run is read-only) and names any that did.
"The game mode Play uses" is the level's override, else the project default: the map-prefix and alias rules are not
used in this project. A value Unreal does not expose, or one item that cannot be read, becomes an "unreadable" entry
(counted in the log line) instead of stopping the run; the report is written even when the run stops.

The plan's later passes (--apply: BP_Walker, GM_Walkthrough on L_House; the furniture's collision in step 3) are
written from this report's facts, not from the template's documented defaults.

Writes work/walkthrough-inspect-<UTC>.json.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import unreal

HERE = Path(__file__).resolve().parent
HOUSE_LEVEL = "/Game/House/Maps/L_House"
TEMPLATE_FOLDERS = ("/Game/FirstPerson/Blueprints", "/Game/ThirdPerson/Blueprints")
CHARACTER_FIELDS = ("base_eye_height", "crouched_eye_height", "use_controller_rotation_yaw")
MOVEMENT_FIELDS = ("max_walk_speed", "max_walk_speed_crouched", "max_acceleration", "braking_deceleration_walking",
                   "ground_friction", "max_step_height", "walkable_floor_angle", "jump_z_velocity", "gravity_scale",
                   "can_walk_off_ledges", "orient_rotation_to_movement")
GAME_MODE_FIELDS = ("default_pawn_class", "player_controller_class", "hud_class")
CONTROLLER_FIELDS = ("player_camera_manager_class",)
CAMERA_MANAGER_FIELDS = ("view_pitch_min", "view_pitch_max", "default_fov")
SCENE_FIELDS = ("relative_location", "relative_rotation", "visible", "hidden_in_game")
PRIMITIVE_FIELDS = ("owner_no_see", "only_owner_see", "cast_shadow")
CAMERA_FIELDS = ("field_of_view", "use_pawn_control_rotation")
assets_lib = unreal.EditorAssetLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meshes_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")


def plain(value):
    """A JSON-ready form of an Unreal value: vectors and turns as lists, enums by name, objects and classes by path."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, unreal.EnumBase):
        return value.name
    if isinstance(value, unreal.Vector):
        return [round(value.x, 3), round(value.y, 3), round(value.z, 3)]
    if isinstance(value, unreal.Rotator):
        return {"pitch": round(value.pitch, 3), "yaw": round(value.yaw, 3), "roll": round(value.roll, 3)}
    if isinstance(value, (list, tuple, unreal.Array)):
        return [plain(v) for v in value]
    if hasattr(value, "get_path_name"):
        return value.get_path_name()
    if hasattr(value, "export_text"):
        return value.export_text()
    return str(value)


def unreadable(label, error):
    return {"unreadable": f"{label}: {error}"}


def read(obj, field):
    """A property's value, or the reason it could not be read (kept in the report, so a gap shows instead of hiding)."""
    try:
        return plain(obj.get_editor_property(field))
    except Exception as error:
        return unreadable(field, error)


def fields(obj, names):
    return {name: read(obj, name) for name in names}


def call(label, function):
    try:
        return plain(function())
    except Exception as error:
        return unreadable(label, error)


def class_path(value):
    """A class path from a SoftClassPath or class value, or None when unset or unreadable."""
    if isinstance(value, dict) or value is None:
        return None
    text = call("class path", lambda: value.export_text() if hasattr(value, "export_text") else plain(value))
    if isinstance(text, dict):
        text = call("asset path", lambda: str(value.get_editor_property("asset_path")))
    if isinstance(text, dict):
        return None  # the raw value is kept in the report beside it
    text = str(text).strip().strip('"')
    return None if text in ("", "None", "None.") else text


def blueprint_class(path):
    name = path.rsplit("/", 1)[-1].split(".")[0]
    cls = unreal.load_class(None, f"{path.split('.')[0]}.{name}_C")
    if cls is None:
        raise RuntimeError("its class did not load")
    return cls


def component_row(library, handle):
    data = library.get_data(handle)
    template = library.get_object(data)
    if template is None or not isinstance(template, unreal.ActorComponent):
        return None  # the actor itself
    row = {"name": call("variable name", lambda: str(library.get_variable_name(data))),
           "class": template.get_class().get_name(),
           "inherited": call("inherited", lambda: library.is_inherited_component(data)),
           "attach_socket": None}
    if isinstance(template, unreal.SceneComponent):
        row["attach_socket"] = call("socket", lambda: str(template.get_attach_socket_name()))
        row.update(fields(template, SCENE_FIELDS))
    if isinstance(template, unreal.PrimitiveComponent):
        row.update(fields(template, PRIMITIVE_FIELDS))
    if isinstance(template, unreal.CameraComponent):
        row.update(fields(template, CAMERA_FIELDS))
    return row


def blueprint_components(blueprint):
    """The components a Blueprint holds, inherited ones included, as the Blueprint editor lists them."""
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    rows = []
    for index, handle in enumerate(subsystem.k2_gather_subobject_data_for_blueprint(blueprint)):
        try:
            row = component_row(library, handle)
        except Exception as error:
            row = unreadable(f"component {index}", error)
        if row is not None:
            rows.append(row)
    return rows


def character_defaults(cdo):
    row = {}
    try:
        capsule = cdo.get_editor_property("capsule_component")
        row["capsule_radius_cm"] = call("radius", capsule.get_unscaled_capsule_radius)
        row["capsule_half_height_cm"] = call("half height", capsule.get_unscaled_capsule_half_height)
    except Exception as error:
        row["capsule"] = unreadable("capsule", error)
    row["character"] = fields(cdo, CHARACTER_FIELDS)
    try:
        row["movement"] = fields(cdo.get_editor_property("character_movement"), MOVEMENT_FIELDS)
    except Exception as error:
        row["movement"] = unreadable("movement", error)
    return row


def blueprint_row(path, data):
    row = {"parent_class": call("parent", lambda: str(data.get_tag_value("ParentClass"))),
           "native_parent_class": call("native parent", lambda: str(data.get_tag_value("NativeParentClass")))}
    cdo = unreal.get_default_object(blueprint_class(path))
    if isinstance(cdo, unreal.Character):
        row.update(character_defaults(cdo))
        row["components"] = blueprint_components(assets_lib.load_asset(path.split(".")[0]))
    elif isinstance(cdo, unreal.GameModeBase):
        row["game_mode"] = fields(cdo, GAME_MODE_FIELDS)
    elif isinstance(cdo, unreal.PlayerController):
        row["controller"] = fields(cdo, CONTROLLER_FIELDS)
    elif isinstance(cdo, unreal.PlayerCameraManager):
        row["camera_manager"] = fields(cdo, CAMERA_MANAGER_FIELDS)
    return row


def template_blueprints():
    rows = {}
    for folder in TEMPLATE_FOLDERS:
        for path in assets_lib.list_assets(folder, recursive=False, include_folder=False):
            data = assets_lib.find_asset_data(path)
            if str(data.asset_class_path.asset_name) != "Blueprint":
                continue
            try:
                rows[path.split(".")[0]] = blueprint_row(path, data)
            except Exception as error:
                rows[path.split(".")[0]] = unreadable("blueprint", error)
    return rows


def play_setup(world):
    try:
        override_raw = world.get_world_settings().get_editor_property("default_game_mode")
    except Exception as error:
        override_raw = unreadable("level override", error)
    try:
        project_raw = unreal.get_default_object(unreal.GameMapsSettings).get_editor_property("global_default_game_mode")
    except Exception as error:
        project_raw = unreadable("project default", error)
    override, project = class_path(override_raw), class_path(project_raw)
    used = override or project
    pawn = None
    if used:
        cls = unreal.load_class(None, used)
        pawn = (read(unreal.get_default_object(cls), "default_pawn_class") if cls is not None
                else unreadable("pawn", f"{used} did not load"))
    return {"level_game_mode_override": override, "level_override_raw": plain(override_raw),
            "project_default_game_mode": project, "project_default_raw": plain(project_raw),
            "game_mode_play_uses": used, "pawn_play_spawns": pawn}


def player_starts():
    return [{"label": a.get_actor_label(), "level": common.package_name(a),
             "location_cm": plain(a.get_actor_location()), "rotation": plain(a.get_actor_rotation())}
            for a in actors_sub.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]


def furniture_row(actor):
    component = actor.get_editor_property("static_mesh_component")
    mesh = component.get_editor_property("static_mesh")
    _, extent = actor.get_actor_bounds(False)
    row = {"label": actor.get_actor_label(), "mesh": mesh.get_path_name() if mesh else None,
           "size_cm": plain([extent.x * 2.0, extent.y * 2.0, extent.z * 2.0]),
           "component_collision": call("enabled", component.get_collision_enabled),
           "component_profile": call("profile", lambda: str(component.get_collision_profile_name()))}
    if mesh:
        row["collision_complexity"] = call("complexity", lambda: meshes_sub.get_collision_complexity(mesh))
        row["simple_shapes"] = call("simple", lambda: meshes_sub.get_simple_collision_count(mesh))
        row["mesh_collision"] = call("mesh collision", lambda: mesh.get_editor_property("body_setup")
                                     .get_editor_property("default_instance").get_editor_property("collision_enabled"))
    return row


def staged_furniture(staging_level):
    rows = []
    for actor in actors_sub.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor) or common.package_name(actor) != staging_level:
            continue
        try:
            rows.append(furniture_row(actor))
        except Exception as error:
            rows.append({"label": actor.get_actor_label(), **unreadable("furniture", error)})
    return sorted(rows, key=lambda r: r["label"])


def dirty_packages():
    utils = unreal.EditorLoadingAndSavingUtils
    packages = list(utils.get_dirty_map_packages()) + list(utils.get_dirty_content_packages())
    return sorted({p.get_name() for p in packages})


def count_unreadable(value):
    if isinstance(value, dict):
        return ("unreadable" in value) + sum(count_unreadable(v) for v in value.values())
    if isinstance(value, list):
        return sum(count_unreadable(v) for v in value)
    return 0


def summary(report, expected_pieces):
    play, starts, furniture = report["play"], report["player_starts"], report["staged_furniture"]
    pawn = play["pawn_play_spawns"]
    key = str(pawn).split(".")[0] if isinstance(pawn, str) else None
    walker = report["blueprints"].get(key) if key else None
    if isinstance(walker, dict) and "capsule_radius_cm" in walker:
        movement = walker.get("movement", {})
        pawn_text = (f"pawn {pawn}; capsule r {walker['capsule_radius_cm']} cm, half-height "
                     f"{walker.get('capsule_half_height_cm')} cm; walk speed "
                     f"{movement.get('max_walk_speed') if isinstance(movement, dict) else movement} cm/s")
    else:
        pawn_text = f"pawn {pawn} (not a template Blueprint read here)"
    shapes = [r for r in furniture if (isinstance(r.get("simple_shapes"), int) and r["simple_shapes"] > 0)
              or r.get("collision_complexity") == "CTF_USE_COMPLEX_AS_SIMPLE"]
    pieces = f"{len(furniture)} staged pieces"
    if len(furniture) != expected_pieces:
        pieces += f" (WARNING: staging.json lists {expected_pieces}; is L_House_Staging loaded?)"
    return (f"game mode {play['game_mode_play_uses']} (level override {play['level_game_mode_override']}); "
            f"{pawn_text}; {len(starts)} PlayerStart(s); {pieces}, {len(shapes)} with collision shapes on their mesh")


def inspect():
    world = common.editor_world()
    if common.package_name(world) != HOUSE_LEVEL:
        raise RuntimeError(f"open {HOUSE_LEVEL} first (load_level line), then run this again")
    staging = json.loads(common.repo_path("unreal/staging/staging.json").read_text(encoding="utf-8"))
    report = {"run_at_utc": common.now_utc(), "mode": "inspect", "level": HOUSE_LEVEL, "finished": False}
    before = dirty_packages()
    try:
        report["play"] = play_setup(world)
        report["blueprints"] = template_blueprints()
        report["player_starts"] = player_starts()
        report["staged_furniture"] = staged_furniture(staging["sublevel"])
        report["finished"] = True
    finally:
        after = dirty_packages()
        report["unsaved_before"], report["newly_unsaved"] = before, sorted(set(after) - set(before))
        report["changed_nothing"] = after == before
        report["unreadable_entries"] = count_unreadable(report)
        if report["finished"]:
            report["summary"] = summary(report, len(staging["pieces"]))
        output = common.write_report("walkthrough", "inspect", report)
    unreal.log(f"walkthrough_setup (inspect): {report['summary']}; {report['unreadable_entries']} unreadable entries; "
               f"{'changed nothing' if report['changed_nothing'] else 'WARNING: newly unsaved ' + str(report['newly_unsaved'])}; "
               f"report {output}")


def main():
    parser = argparse.ArgumentParser(prog="walkthrough_setup.py")
    parser.add_argument("--inspect", action="store_true", help="read what Play uses today; change nothing")
    args = parser.parse_args(sys.argv[1:])
    if not args.inspect:
        raise RuntimeError("give --inspect (the only pass written so far; --apply follows from its report)")
    inspect()


main()
