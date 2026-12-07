"""S17 (TOUR-001): the walkthrough character. Run inside the Unreal Editor with L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/walkthrough_setup.py" --inspect          read what Play uses today; change nothing
    py "<repo>/scripts/unreal/walkthrough_setup.py" --apply [--mesh-z Z]  build the walker and set it on L_House
    py "<repo>/scripts/unreal/walkthrough_setup.py" --measure           with Play running: read the live walker
    py "<repo>/scripts/unreal/walkthrough_setup.py" --remove            take L_House's override and the assets away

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

--apply (S17 step 2, D058; written from the inspection of 2026-12-07, evidence/unreal/2026-12-07-s17-step2/):
1. Refuses to run with unsaved levels, with Play on, or unless L_House is the open (persistent) level.
2. Makes, or reuses if its parent is right, /Game/House/Walkthrough/BP_Walker, a child of the First Person character
   (so it keeps the template's move and look input graph, which Python cannot write), and sets on BP_Walker's own
   component templates (SubobjectDataSubsystem, as the Blueprint editor does; refused if a template is not in
   BP_Walker's package) and its class defaults:
   capsule radius 28 cm (56 cm wide: Door 7 is 63.1 cm) and half-height 88 cm (a 176 cm person); walking speed
   140 cm/s; a step height of 25 cm (S17 step 3: the template's 45 cm would climb the 39 cm coffee table once furniture
   blocks; the stair's risers are 17.3 cm); no jump (JumpMaxCount 0 and jump speed 0: Space would lift the walker about 90 cm, onto counters); the body ("Mesh")
   lowered in the capsule (--mesh-z, default -93.5 cm, measured to put the eyes at 162 cm); the arms
   ("FirstPersonMesh") hidden in game.
   The eye height is not a number here: the template's camera rides the arms' head socket (inferred from its turn in
   the inspection), so the body's height sets it. --measure reads it in Play; --apply --mesh-z <value> corrects it.
3. Makes or reuses /Game/House/Walkthrough/GM_Walkthrough, a child of the First Person game mode (its controller and
   camera manager), spawning BP_Walker.
4. Compiles both, reads every value back from the compiled classes, stops if a First Person template became unsaved,
   saves them, then sets GM_Walkthrough as L_House's GameMode Override (World Settings), reads it back and saves
   L_House. The project's default game mode, the templates and the PlayerStart are not touched. On any failure it
   undoes this run (the override restored, the assets it created deleted) and still writes its report.

--measure runs while Play is on (the walker standing still on the ground floor): it reads the live pawn's class,
capsule, walking speed, jump count, the arms' visibility, the game mode, and the camera's height above the capsule's
foot and above the ground floor's tile top (z 0.762 cm), with the --mesh-z that would bring the eye to 162 cm.

--remove (Play off) clears L_House's override if it is GM_Walkthrough (refused if it is anything else) and deletes the
two assets, each only if nothing but L_House and the other asset refers to it.

Writes work/walkthrough-<mode>-<UTC>.json.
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
WALK_FOLDER = "/Game/House/Walkthrough"
WALKER, GAME_MODE = f"{WALK_FOLDER}/BP_Walker", f"{WALK_FOLDER}/GM_Walkthrough"
FP_CHARACTER = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
FP_GAME_MODE = "/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode"
CAPSULE_RADIUS_CM, CAPSULE_HALF_HEIGHT_CM = 28.0, 88.0
WALK_SPEED_CM_S = 140.0
MAX_STEP_HEIGHT_CM = 25.0
JUMP_MAX_COUNT = 0
DEFAULT_MESH_Z_CM = -93.5  # measured in Play 2026-12-07: -88 (feet at the capsule's foot) gave eyes at 167.5 cm
TARGET_EYE_CM = 162.0
GROUND_FLOOR_TOP_CM = 0.762  # tile top, staging.json's "purpose"
TOLERANCE = 0.01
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


def blueprint(path, parent_path):
    """The Blueprint at path, created as a child of parent_path if missing; refused if it exists with another parent.
    Returns (blueprint, created in this run)."""
    parent = blueprint_class(parent_path)
    if assets_lib.does_asset_exist(path):
        tag = str(assets_lib.find_asset_data(path).get_tag_value("ParentClass"))
        if parent.get_path_name() not in tag:
            raise RuntimeError(f"{path} exists with parent {tag}, not {parent.get_path_name()}; nothing was changed")
        return assets_lib.load_asset(path), False
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", parent)
    folder, name = path.rsplit("/", 1)
    created = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Blueprint, factory)
    if created is None:
        raise RuntimeError(f"could not create {path}")
    return created, True


def editable(bp, component):
    """The component template this Blueprint edits, by its name: for an inherited Blueprint component, the child's own
    override (GetObjectForBlueprint creates it in the child's inherited-component handler, UE 5.8
    SubobjectData.cpp); for a native one, the child's class-default subobject. Refused unless it lives in this
    Blueprint's package, so an edit can never land on the First Person template."""
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    for handle in subsystem.k2_gather_subobject_data_for_blueprint(bp):
        data = library.get_data(handle)
        if str(library.get_variable_name(data)) == component:
            template = library.get_object_for_blueprint(data, bp)
            if template is None:
                raise RuntimeError(f"{bp.get_name()}: {component} is not editable here")
            if common.package_name(template) != common.package_name(bp):
                raise RuntimeError(f"{bp.get_name()}: {component}'s template is {template.get_path_name()}, "
                                   "outside this Blueprint; nothing was set")
            return template
    raise RuntimeError(f"{bp.get_name()} has no component {component}")


def compiled_class(bp):
    """Compile, then the class and its new class-default object; a compile that is not up to date stops the run."""
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    status = read(bp, "status")
    if isinstance(status, str) and "UP_TO_DATE" not in status:
        raise RuntimeError(f"{bp.get_name()} did not compile cleanly ({status})")
    cls = blueprint_class(bp.get_path_name())
    return cls, unreal.get_default_object(cls)


def close(a, b):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= TOLERANCE


def set_walker(bp, mesh_z):
    capsule = editable(bp, "CapsuleComponent")
    capsule.set_editor_property("capsule_radius", CAPSULE_RADIUS_CM)
    capsule.set_editor_property("capsule_half_height", CAPSULE_HALF_HEIGHT_CM)
    movement = editable(bp, "CharacterMovement")
    movement.set_editor_property("max_walk_speed", WALK_SPEED_CM_S)
    movement.set_editor_property("jump_z_velocity", 0.0)
    movement.set_editor_property("max_step_height", MAX_STEP_HEIGHT_CM)
    mesh = editable(bp, "Mesh")
    place = mesh.get_editor_property("relative_location")
    mesh.set_editor_property("relative_location", unreal.Vector(place.x, place.y, mesh_z))
    arms = editable(bp, "FirstPersonMesh")
    arms.set_editor_property("hidden_in_game", True)
    _, cdo = compiled_class(bp)
    cdo.set_editor_property("jump_max_count", JUMP_MAX_COUNT)
    cls, cdo = compiled_class(bp)
    capsule, movement = cdo.get_editor_property("capsule_component"), cdo.get_editor_property("character_movement")
    back = {"capsule_radius_cm": capsule.get_unscaled_capsule_radius(),
            "capsule_half_height_cm": capsule.get_unscaled_capsule_half_height(),
            "max_walk_speed": movement.get_editor_property("max_walk_speed"),
            "jump_z_velocity": movement.get_editor_property("jump_z_velocity"),
            "max_step_height_cm": movement.get_editor_property("max_step_height"),
            "jump_max_count": cdo.get_editor_property("jump_max_count"),
            "mesh_relative_location": plain(cdo.get_editor_property("mesh").get_editor_property("relative_location")),
            "arms_hidden_in_game": editable(bp, "FirstPersonMesh").get_editor_property("hidden_in_game"),
            "arms_template": editable(bp, "FirstPersonMesh").get_path_name()}
    wanted = {"capsule_radius_cm": CAPSULE_RADIUS_CM, "capsule_half_height_cm": CAPSULE_HALF_HEIGHT_CM,
              "max_walk_speed": WALK_SPEED_CM_S, "jump_z_velocity": 0.0, "jump_max_count": JUMP_MAX_COUNT,
              "max_step_height_cm": MAX_STEP_HEIGHT_CM}
    wrong = [k for k, v in wanted.items() if not close(back[k], v)]
    if not close(back["mesh_relative_location"][2], mesh_z):
        wrong.append("mesh_relative_location")
    if back["arms_hidden_in_game"] is not True:
        wrong.append("arms_hidden_in_game")  # the arms' template is BP_Walker's own; --measure proves it in Play
    if wrong:
        raise RuntimeError(f"BP_Walker did not take {wrong} (read back {back})")
    return cls, back


def set_game_mode(bp, walker_cls):
    _, cdo = compiled_class(bp)
    cdo.set_editor_property("default_pawn_class", walker_cls)
    cls, cdo = compiled_class(bp)
    pawn = cdo.get_editor_property("default_pawn_class")
    if pawn is None or pawn.get_path_name() != walker_cls.get_path_name():
        raise RuntimeError(f"GM_Walkthrough's pawn reads back as {plain(pawn)}")
    return cls, pawn.get_path_name()


def override_path(world):
    value = world.get_world_settings().get_editor_property("default_game_mode")
    return value.get_path_name() if value else None


def set_override(world, game_mode_cls):
    """Set L_House's GameMode Override (None clears it), read it back and save L_House."""
    settings = world.get_world_settings()
    settings.modify()
    settings.set_editor_property("default_game_mode", game_mode_cls)
    expected = game_mode_cls.get_path_name() if game_mode_cls else None
    if override_path(world) != expected:
        raise RuntimeError(f"L_House's GameMode Override reads back as {override_path(world)}, not {expected}")
    common.save_packages([world.get_outermost()])
    return expected


def house_world():
    """L_House, open in the editor, with Play off."""
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
        raise RuntimeError("stop Play first (Esc), then run this again")
    world = common.editor_world()
    if common.package_name(world) != HOUSE_LEVEL:
        raise RuntimeError(f"open {HOUSE_LEVEL} first (load_level line), then run this again")
    return world


def walker_class_path(path):
    return f"{path}.{path.rsplit('/', 1)[-1]}_C"


def apply(mesh_z):
    """Build, read back, save; on any failure undo this run's changes (new assets deleted, override restored)."""
    world = house_world()
    common.refuse_unsaved_levels()
    report = {"run_at_utc": common.now_utc(), "mode": "apply", "level": HOUSE_LEVEL, "mesh_z_cm": mesh_z,
              "finished": False, "override_before": override_path(world)}
    template_package = FP_CHARACTER
    created = []
    try:
        walker, new = blueprint(WALKER, FP_CHARACTER)
        created += [WALKER] if new else []
        walker_cls, report["walker"] = set_walker(walker, mesh_z)
        game_mode, new = blueprint(GAME_MODE, FP_GAME_MODE)
        created += [GAME_MODE] if new else []
        game_mode_cls, report["game_mode_pawn"] = set_game_mode(game_mode, walker_cls)
        if template_package in dirty_packages() or FP_GAME_MODE in dirty_packages():
            raise RuntimeError("a First Person template became unsaved during the build; stopping before any save")
        for asset in (walker, game_mode):
            if not assets_lib.save_loaded_asset(asset, False):
                raise RuntimeError(f"could not save {asset.get_path_name()}")
        report["level_game_mode_override"] = set_override(world, game_mode_cls)
        report["finished"] = True
    except Exception as error:
        report["error"] = str(error)
        report["undone"] = undo_apply(world, report["override_before"], created)
        raise
    finally:
        report["created"] = created
        report["unsaved_after"] = dirty_packages()
        output = common.write_report("walkthrough", "apply", report)
        unreal.log(f"walkthrough_setup (apply): report {output}")
    walker = report["walker"]
    unreal.log(f"walkthrough_setup (apply): BP_Walker r {walker['capsule_radius_cm']} cm, half-height "
               f"{walker['capsule_half_height_cm']} cm, {walker['max_walk_speed']} cm/s, step {walker['max_step_height_cm']} cm, "
               f"jumps {walker['jump_max_count']}, "
               f"body z {mesh_z} cm, arms hidden; L_House override {report['level_game_mode_override']}; saved")


def undo_apply(world, override_before, created):
    """After a failed --apply: the override back to what it was, and the assets this run created deleted."""
    done = []
    try:
        if override_path(world) != override_before:
            before = unreal.load_class(None, override_before) if override_before else None
            set_override(world, before)
            done.append(f"override restored to {override_before}")
        for path in reversed(created):
            if assets_lib.does_asset_exist(path) and assets_lib.delete_asset(path):
                done.append(f"deleted {path}")
    except Exception as error:
        done.append(f"UNDO INCOMPLETE: {error}")
    return done


def referencers(path):
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    found = registry.get_referencers(path, unreal.AssetRegistryDependencyOptions()) or []
    return sorted(str(name) for name in found)


def remove():
    """Clear L_House's override if it is GM_Walkthrough, then delete the two assets if nothing else uses them."""
    world = house_world()
    common.refuse_unsaved_levels()
    current = override_path(world)
    if current not in (None, walker_class_path(GAME_MODE)):
        raise RuntimeError(f"L_House's GameMode Override is {current}, not GM_Walkthrough; nothing was changed")
    report = {"run_at_utc": common.now_utc(), "mode": "remove", "level": HOUSE_LEVEL, "override_before": current,
              "deleted": []}
    if current is not None:
        set_override(world, None)
    report["level_game_mode_override"] = override_path(world)
    allowed = {HOUSE_LEVEL, GAME_MODE, WALKER}
    for path in (GAME_MODE, WALKER):
        if not assets_lib.does_asset_exist(path):
            continue
        others = [r for r in referencers(path) if r not in allowed]
        if others:
            raise RuntimeError(f"{path} is still used by {others}; left in place")
        if not assets_lib.delete_asset(path):
            raise RuntimeError(f"could not delete {path}")
        report["deleted"].append(path)
    output = common.write_report("walkthrough", "remove", report)
    unreal.log(f"walkthrough_setup (remove): L_House override {report['level_game_mode_override']}, deleted "
               f"{report['deleted']}; report {output}")


def live_component(pawn, prefix):
    found = [c for c in pawn.get_components_by_class(unreal.ActorComponent) if c.get_name().startswith(prefix)]
    if len(found) != 1:
        raise RuntimeError(f"the live walker has {len(found)} components named {prefix}*")
    return found[0]


def attachment(component):
    parent = component.get_attach_parent()
    return {"parent": parent.get_name() if parent else None, "socket": str(component.get_attach_socket_name())}


def measure():
    """Read the live walker in Play. The eye is measured from the ground floor's tile top when the walker stands on
    it (its capsule floats about 2 cm above the floor, so the foot is not the floor); one sample, so run it twice."""
    game = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if game is None:
        raise RuntimeError("press Play first and let the walker stand still, then run this again")
    pawn = unreal.GameplayStatics.get_player_pawn(game, 0)
    manager = unreal.GameplayStatics.get_player_camera_manager(game, 0)
    mode = unreal.GameplayStatics.get_game_mode(game)
    if pawn is None or manager is None or mode is None:
        raise RuntimeError(f"Play is on but pawn {pawn}, camera {manager}, game mode {mode}: is Play still starting?")
    if pawn.get_class().get_path_name() != walker_class_path(WALKER):
        raise RuntimeError(f"Play spawned {pawn.get_class().get_path_name()}, not BP_Walker: run --apply first")
    capsule = pawn.get_editor_property("capsule_component")
    half = capsule.get_scaled_capsule_half_height()
    foot = pawn.get_actor_location().z - half
    camera = manager.get_camera_location()
    body, arms = live_component(pawn, "CharacterMesh"), live_component(pawn, "FirstPersonMesh")
    lens = live_component(pawn, "FirstPersonCamera")
    mesh_z = body.get_editor_property("relative_location").z
    on_ground = abs(foot - GROUND_FLOOR_TOP_CM) < 4.0
    eye_floor = camera.z - GROUND_FLOOR_TOP_CM
    report = {"run_at_utc": common.now_utc(), "mode": "measure", "game_mode": mode.get_class().get_path_name(),
              "pawn_class": pawn.get_class().get_path_name(),
              "capsule_radius_cm": capsule.get_scaled_capsule_radius(), "capsule_half_height_cm": half,
              "max_walk_speed": pawn.get_editor_property("character_movement").get_editor_property("max_walk_speed"),
              "max_step_height_cm": pawn.get_editor_property("character_movement").get_editor_property("max_step_height"),
              "jump_max_count": pawn.get_editor_property("jump_max_count"),
              "arms_hidden_in_game": arms.get_editor_property("hidden_in_game"),
              "arms_attached_to": attachment(arms), "camera_attached_to": attachment(lens),
              "pawn_location_cm": plain(pawn.get_actor_location()), "camera_location_cm": plain(camera),
              "capsule_foot_z_cm": round(foot, 3), "eye_above_capsule_foot_cm": round(camera.z - foot, 3),
              "on_ground_floor": on_ground, "eye_above_ground_floor_cm": round(eye_floor, 3) if on_ground else None,
              "mesh_z_cm": mesh_z,
              "mesh_z_for_target_eye_cm": round(mesh_z + TARGET_EYE_CM - eye_floor, 1) if on_ground else None}
    output = common.write_report("walkthrough", "measure", report)
    eye = (f"eye {report['eye_above_ground_floor_cm']} cm above the ground floor; --mesh-z for {TARGET_EYE_CM:g} cm: "
           f"{report['mesh_z_for_target_eye_cm']}" if on_ground else "NOT on the ground floor: walk back to the start")
    unreal.log(f"walkthrough_setup (measure): BP_Walker r {report['capsule_radius_cm']} cm, "
               f"{report['max_walk_speed']} cm/s, arms hidden {report['arms_hidden_in_game']}, camera on "
               f"{report['camera_attached_to']}; {eye}; report {output}")


def main():
    parser = argparse.ArgumentParser(prog="walkthrough_setup.py")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--inspect", action="store_true", help="read what Play uses today; change nothing")
    modes.add_argument("--apply", action="store_true", help="build BP_Walker and GM_Walkthrough, set it on L_House")
    modes.add_argument("--measure", action="store_true", help="with Play running: read the live walker")
    modes.add_argument("--remove", action="store_true", help="clear L_House's override, delete the two assets")
    parser.add_argument("--mesh-z", type=float, default=DEFAULT_MESH_Z_CM,
                        help="the body's height in the capsule, cm (--apply); --measure gives the value for 162 cm eyes")
    args = parser.parse_args(sys.argv[1:])
    if args.inspect:
        inspect()
    elif args.apply:
        if not -120.0 <= args.mesh_z <= -40.0:
            raise RuntimeError("--mesh-z must be between -120 and -40 cm")
        apply(args.mesh_z)
    elif args.measure:
        measure()
    else:
        remove()


main()
