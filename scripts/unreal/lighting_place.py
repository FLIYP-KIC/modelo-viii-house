"""Light the S11 reference area (plan S11 step 5): sun, sky light, manual exposure and the E-sheet ceiling lights of
the living, dining, family room and kitchen, in their own sub-level of L_House. Run inside the Unreal Editor with
L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/lighting_place.py" [--look day]   place or replace everything for one look
    py "<repo>/scripts/unreal/lighting_place.py" --check        compare what is in the level with the data
    py "<repo>/scripts/unreal/lighting_place.py" --remove       take it all away and switch the template's back on

From unreal/lighting/lighting.json, with the maths in scripts/lighting_math.py (tested offline):
1. Works out the look without changing anything: the sun's direction from the site, date and time; each fixture's
   light and glowing face under the centre of its E-sheet housing (group 12's export record) or, for the site's
   street lights (S15, D047; lighting.json site_fixtures), under its head's lens; each bedside lamp's bulb (S19,
   LOOK-007; lighting.json lamps, from the staging pieces in unreal/staging/staging.json); and checks that the
   template's sun, sky light and height fog are each in L_House exactly once.
2. Rebuilds the face material M_Light_Diffuser and one instance per fixture type and output in /Game/House/Lighting
   (colour of the light's temperature times its luminance, lumens / (pi x face area)), and one per glowing lamp shade
   (its chosen luminance), read back and saved.
3. Makes or reuses the always-loaded sub-level L_House_Lighting and places, labelled "Lighting <name>" in the outliner
   folder "Lighting": the sun (directional light, lux, atmosphere sun), the sky light (real-time capture), an
   unbound post-process volume at a high priority (manual exposure, bias = -EV100: the look's outside exposure), one
   bound box volume per `exposure.inside` row at a higher priority with a short blend (the look's inside exposure,
   S14, D043), and per fixture a rect light (lumens, colour
   temperature, shadows; switched off when the look has the fixtures off, or, for a fixture that names its looks
   (on_in_looks: the street lights), in every other look) and its glowing face (hidden when off); per bedside lamp a
   point light at its bulb (lumens, colour temperature, shadows; off when the look has the fixtures off). The sun
   carries the look's name as a tag.
   A lamp type with a glowing slot (the table lamps' shade) also sets that slot on its staging actor, in
   L_House_Staging: the glowing shade instance when the lamp is on, the staging's own instance when it is off. Those
   actors are not placed here: run staging_place.py first, and this script again after any staging_place.py run.
4. Switches the template's sun and sky light off (Affects World) and hides its height fog, then checks every value it
   set by reading it back, and that no other post-process volume overrides the exposure. Only when that passes are
   the previous run's actors removed; on any failure the new actors are removed and the template's switches go back as
   they were (the lamp shades too). A failed first run keeps the new, empty sub-level in L_House; the next run reuses
   it.
5. Saves the sub-level, the staging sub-level when the lamps are in the data, and L_House without a revision-control
   checkout (IMPORT-001), makes L_House current again, and runs --check once more on the saved result.

--remove also puts the staging's own instance back on the lamp shades (it stops before any change if a lamp's staging
actor is doubled; one that is gone is passed over). It never touches the house's imported actors
or their sub-levels, and of the staging only the lamp shades' glowing slot. Afterwards verify_house.py needs
--allow "Staging" "Lighting" (the glowing faces are mesh actors). Writes work/lighting-place-<mode>-<UTC>.json.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import unreal

HERE = Path(__file__).resolve().parent
LOOK_TAG = "lighting_look="
LOCATION_TOLERANCE_CM = 0.05
EXPOSURE_PRIORITY = 100.0  # above any other unbound volume a later session might add at the default 0
INSIDE_PRIORITY = EXPOSURE_PRIORITY + 1.0  # the inside boxes win over the outside (unbound) exposure (S14, D043)
BOX_TOLERANCE_CM = 0.5  # an inside box's placed bounds against its data
LOOKDEV_FILE = "unreal/lookdev/materials.json"  # its folders.instances holds the staging's own shade instance
REOPEN = ("close L_House and choose Don't Save, open it again, then run lighting_place.py --check (or --remove) "
          "to see where it stands")
DIRECTION_TOLERANCE = 1e-4
VALUE_TOLERANCE = 1e-3
assets_lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")
maths = load("lighting_math", HERE.parent / "lighting_math.py")
graph = load("lookdev_graph", HERE / "lookdev_graph.py")


def vec(values):
    return unreal.Vector(*[float(v) for v in values])


def rotator(pitch, yaw, roll=0.0):
    return unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw))


def component(actor, cls):
    found = actor.get_component_by_class(cls)
    if found is None:
        raise RuntimeError(f"{actor.get_actor_label()} has no {cls.__name__}")
    return found


def set_props(target, values):
    for name, value in values:
        target.set_editor_property(name, value)


# ---------------------------------------------------------------- template actors

def template_actors(data, persistent):
    """[(spec, actor)]: each template actor to switch, found exactly once in the persistent level."""
    found = []
    for spec in data["template_actors"]:
        cls = getattr(unreal, spec["class"])
        hits = [a for a in actors_sub.get_all_level_actors() if isinstance(a, cls)
                and common.package_name(a) == persistent and not a.get_actor_label().startswith(data["label_prefix"])]
        if len(hits) != 1:
            raise RuntimeError(f"expected one {spec['class']} in {persistent}, found {len(hits)}; nothing was changed")
        found.append((spec, hits[0]))
    return found


def switch_target(spec, actor):
    if spec["switch"] == "affects_world":
        return component(actor, unreal.LightComponentBase)
    if spec["switch"] == "visible":
        return actor.root_component
    raise RuntimeError(f"unknown switch {spec['switch']!r} for {spec['class']}")


def template_state(spec, actor):
    return bool(switch_target(spec, actor).get_editor_property(spec["switch"]))


def set_template(spec, actor, on):
    switch_target(spec, actor).set_editor_property(spec["switch"], bool(on))


# ---------------------------------------------------------------- materials

def create(name, folder, asset_class, factory):
    path = f"{folder}/{name}"
    if assets_lib.does_asset_exist(path):
        asset = assets_lib.load_asset(path)
        if not isinstance(asset, asset_class):
            raise RuntimeError(f"{path} exists but is a {asset.get_class().get_name()}")
        return asset
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, asset_class, factory)
    if asset is None:
        raise RuntimeError(f"could not create {path}")
    return asset


def face_instance(name, folder, material, fixture):
    instance = create(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(instance, material)
    mel.clear_all_material_instance_parameters(instance)
    # The set_* calls return False even when they work (MaterialEditingLibrary.cpp), so the values are read back.
    mel.set_material_instance_vector_parameter_value(instance, "Colour", unreal.LinearColor(*fixture["face_rgb"], 1.0))
    mel.set_material_instance_scalar_parameter_value(instance, "Luminance_nits", fixture["face_luminance_nits"])
    mel.update_material_instance(instance)
    got = mel.get_material_instance_vector_parameter_value(instance, "Colour")
    nits = mel.get_material_instance_scalar_parameter_value(instance, "Luminance_nits")
    if (max(abs(a - b) for a, b in zip((got.r, got.g, got.b), fixture["face_rgb"])) > 1e-4
            or abs(nits - fixture["face_luminance_nits"]) > VALUE_TOLERANCE):
        raise RuntimeError(f"{name}: its values did not stick ({got}, {nits})")
    if not assets_lib.save_loaded_asset(instance, False):
        raise RuntimeError(f"could not save {instance.get_path_name()}")
    return instance


def face_materials(data, plan):
    """{instance name: instance} for the glowing faces, after rebuilding their material from lookdev_graph."""
    folder = data["content"]
    material = create(data["diffuser"]["material"], folder, unreal.Material, unreal.MaterialFactoryNew())
    try:
        errors = graph.rebuild(material, graph.build_diffuser)
    except Exception:
        unreal.log_error(f"lighting_place: rebuilding {material.get_name()} failed; it holds unsaved changes: do not save "
                         "it (choose Don't Save when Unreal asks); no level was changed")
        raise
    if errors:
        raise RuntimeError(f"{material.get_name()} has compile errors: {errors}; it is unsaved (do not save it); "
                           "no level was changed")
    if not assets_lib.save_loaded_asset(material, False):
        raise RuntimeError(f"could not save {material.get_path_name()}")
    instances = {}
    for fixture in plan["fixtures"]:
        name = maths.diffuser_instance_name(data, fixture)
        if name not in instances:
            instances[name] = face_instance(name, folder, material, fixture)
    for lamp in plan["lamps"]:  # a glowing shade: the same unlit face material at the shade's chosen luminance
        name = lamp.get("shade_instance_on")
        if name and name not in instances:
            instances[name] = face_instance(name, folder, material, lamp)
    return instances


# ---------------------------------------------------------------- bedside lamps (S19, LOOK-007)

def glowing(plan):
    return [lamp for lamp in plan["lamps"] if lamp["glowing_slot"]]


def shade_materials(plan, instances, lookdev_folder):
    """{instance name: material} for every instance a lamp shade can show: the glowing ones (built with the faces) and
    the staging's own, loaded from the look-dev instances folder. Loaded before anything changes."""
    found = dict(instances)
    for lamp in glowing(plan):
        name = lamp["shade_instance_off"]
        if name not in found:
            path = f"{lookdev_folder}/{name}"
            asset = assets_lib.load_asset(path) if assets_lib.does_asset_exist(path) else None
            if not isinstance(asset, unreal.MaterialInterface):
                raise RuntimeError(f"{path} is not a material; run lookdev_build.py first. Nothing was changed")
            found[name] = asset
    return found


def shade_path(data, lookdev_folder, lamp):
    """The object path of the instance a lamp's shade shows in this look."""
    name = lamp["shade_instance"]
    folder = data["content"] if name == lamp["shade_instance_on"] else lookdev_folder
    return f"{folder}/{name}.{name}"


def shade_targets(staging, plan):
    """({lamp id: (mesh component, glowing slot index)}, [problems], [absent labels]) for the lamps with a glowing
    slot: each lamp's staging actor, found by its label in the staging sub-level, and the one slot of its mesh with
    that name. A lamp with no actor at all is listed as absent, anything else wrong as a problem: placing and checking
    refuse both, --remove only problems (an absent lamp has nothing to put back)."""
    by_label = {}
    for actor in actors_sub.get_all_level_actors():
        if common.package_name(actor) == staging["sublevel"]:
            by_label.setdefault(actor.get_actor_label(), []).append(actor)
    targets, problems, absent = {}, [], []
    for lamp in glowing(plan):
        hits = by_label.get(lamp["staging_label"], [])
        if not hits:
            absent.append(lamp["staging_label"])
            continue
        mesh = hits[0].static_mesh_component if len(hits) == 1 and isinstance(hits[0], unreal.StaticMeshActor) else None
        if mesh is None:
            problems.append(f"{lamp['staging_label']}: {len(hits)} actors in {staging['sublevel']}, expected one static "
                            "mesh actor (delete the extra copies, or run staging_place.py again)")
            continue
        slots = [i for i, slot in enumerate(mesh.get_material_slot_names())
                 if maths.slot_key(slot) == maths.slot_key(lamp["glowing_slot"])]
        if len(slots) != 1:
            problems.append(f"{lamp['staging_label']}: {len(slots)} slots named {lamp['glowing_slot']!r}, expected one")
            continue
        targets[lamp["id"]] = (mesh, slots[0])
    return targets, problems, absent


def set_shades(plan, targets, materials, done):
    """Show each glowing slot's instance for this look. Each change joins `done` (mesh, slot, material before) as it is
    made, so the caller can undo a part-way run."""
    for lamp in glowing(plan):
        mesh, index = targets[lamp["id"]]
        done.append((mesh, index, mesh.get_material(index)))
        mesh.set_material(index, materials[lamp["shade_instance"]])


def undo_shades(done):
    for mesh, index, material in reversed(done):
        mesh.set_material(index, material)


def lamp_label(lamp):
    return f"lamp {lamp['id']}"


def lamp_values(lamp):
    return (("intensity", lamp["lumens"]), ("use_temperature", True), ("temperature", lamp["temperature_k"]),
            ("source_radius", lamp["source_radius_cm"]), ("attenuation_radius", lamp["attenuation_radius_cm"]),
            ("cast_shadows", lamp["cast_shadows"]), ("affects_world", lamp["on"]))


def place_lamp(data, lamp, new):
    actor = spawn(data, new, lamp_label(lamp), unreal.PointLight, lamp["light_location_cm"], rotator(0, 0))
    light = component(actor, unreal.PointLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)  # units first, then the value in them
    set_props(light, lamp_values(lamp))


# ---------------------------------------------------------------- level and actors

def lighting_level(world, path):
    """The lighting sub-level, made current: reused if it is in the world, created (always loaded) otherwise."""
    levels = common.world_levels(world)
    if path in levels:
        if not levels_sub.set_current_level_by_name(path.rsplit("/", 1)[-1]):
            raise RuntimeError(f"could not make {path} the current level")
        return levels[path], False
    if assets_lib.does_asset_exist(path):
        raise RuntimeError(f"{path} exists but is not a sub-level of this world; add it or delete it, then run this again")
    streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, path, False)
    level = streaming.get_loaded_level() if streaming else None
    if not level:
        raise RuntimeError(f"could not create the sub-level {path}")
    unreal.EditorLevelUtils.make_level_current(streaming)
    return level, True


def placed_actors(data):
    """Actors whose label starts with the lighting prefix: (in the lighting sub-level, anywhere else)."""
    found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(data["label_prefix"])]
    inside = [a for a in found if common.package_name(a) == data["sublevel"]]
    return inside, [a for a in found if a not in inside]


def spawn(data, new, label, cls, location, rotation):
    actor = actors_sub.spawn_actor_from_class(cls, vec(location), rotation)
    if actor is None:
        raise RuntimeError(f"could not place {label}")
    new[label] = actor  # tracked at once, so a failure while dressing it still lets the caller remove it
    actor.set_actor_label(data["label_prefix"] + label)
    actor.set_folder_path(data["outliner_folder"])
    return actor


def place_sun(data, plan, new):
    rotation = plan["sun_rotation"]
    actor = spawn(data, new, "sun", unreal.DirectionalLight, data["sun"]["location_cm"],
                  rotator(rotation["pitch"], rotation["yaw"]))
    light = component(actor, unreal.DirectionalLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    set_props(light, (("intensity", float(data["sun"]["illuminance_lux"])),
                      ("light_source_angle", float(data["sun"]["source_angle_deg"])),
                      ("atmosphere_sun_light", True),
                      ("atmosphere_sun_light_index", int(data["sun"]["atmosphere_sun_light_index"])),
                      ("use_temperature", False), ("cast_shadows", True), ("affects_world", True),
                      ("diffuse_scale", float(plan["sun_surface_scale"])),
                      ("specular_scale", float(plan["sun_surface_scale"]))))
    actor.set_editor_property("tags", [unreal.Name(LOOK_TAG + plan["look"])])


def place_sky(data, new):
    actor = spawn(data, new, "sky light", unreal.SkyLight, data["sky_light"]["location_cm"], rotator(0, 0))
    light = component(actor, unreal.SkyLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)  # real-time capture needs a movable sky light
    sky = data["sky_light"]
    set_props(light, (("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE),
                      ("real_time_capture", bool(sky["real_time_capture"])), ("intensity", float(sky["intensity"])),
                      ("lower_hemisphere_is_black", bool(sky["lower_hemisphere_is_black"])), ("affects_world", True)))


def exposure_values(bias):
    return (("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
            ("override_auto_exposure_bias", True), ("auto_exposure_bias", float(bias)),
            ("override_auto_exposure_apply_physical_camera_exposure", True),
            ("auto_exposure_apply_physical_camera_exposure", False))


def inside_label(box):
    return f"exposure inside {box['name']}"


def set_exposure_settings(volume, bias):
    settings = volume.get_editor_property("settings")
    set_props(settings, exposure_values(bias))
    volume.set_editor_property("settings", settings)


def brush_shape(volume):
    builder = volume.get_editor_property("brush_builder")
    return builder.get_class().get_name() if builder is not None else None


def place_exposure(data, plan, new):
    """The outside exposure (unbound) and one inside box per data row (bound, higher priority, blended)."""
    volume = spawn(data, new, "exposure", unreal.PostProcessVolume, data["exposure"]["location_cm"], rotator(0, 0))
    volume.set_editor_property("unbound", True)
    volume.set_editor_property("priority", EXPOSURE_PRIORITY)
    set_exposure_settings(volume, plan["exposure_bias_outside"])
    for box in plan["inside_volumes"]:
        place_inside_exposure(data, plan, box, new)


def place_inside_exposure(data, plan, box, new):
    label = inside_label(box)
    volume = spawn(data, new, label, unreal.PostProcessVolume, box["centre_cm"], rotator(0, 0))
    # The editor's box-volume factory gives a volume placed from Python a cube brush (UActorFactoryBoxVolume, a
    # UCubeBuilder); scaling the actor sizes it. Any other shape, or none, would not cover the box: refuse.
    if brush_shape(volume) != "CubeBuilder":
        raise RuntimeError(f"{label}: the placed volume's brush is {brush_shape(volume)}, not a box")
    _, extent = volume.get_actor_bounds(False)
    if min(extent.x, extent.y, extent.z) < 1.0:
        raise RuntimeError(f"{label}: the placed volume has no size ({extent})")
    half = box["half_size_cm"]
    volume.set_actor_scale3d(unreal.Vector(half[0] / extent.x, half[1] / extent.y, half[2] / extent.z))
    volume.set_editor_property("unbound", False)
    volume.set_editor_property("priority", INSIDE_PRIORITY)
    volume.set_editor_property("blend_radius", float(data["exposure"]["inside_blend_radius_cm"]))
    set_exposure_settings(volume, plan["exposure_bias"])


def place_fixture(data, fixture, instance, plane, new):
    kind = data["fixture_types"][fixture["type"]]
    actor = spawn(data, new, f"light {fixture['id']}", unreal.RectLight, fixture["light_location_cm"], rotator(-90, 0))
    light = component(actor, unreal.RectLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)  # units first, then the value in them
    width_cm, height_cm = (m * 100.0 for m in fixture["face_m"])
    set_props(light, (("intensity", fixture["lumens"]), ("use_temperature", True),
                      ("temperature", fixture["temperature_k"]), ("source_width", width_cm), ("source_height", height_cm),
                      ("barn_door_length", float(kind["barn_door_length_cm"])),
                      ("attenuation_radius", float(kind["attenuation_radius_cm"])),
                      ("cast_shadows", bool(kind["cast_shadows"])), ("affects_world", fixture["on"])))
    label = f"face {fixture['id']}"
    face = actors_sub.spawn_actor_from_object(plane, vec(fixture["face_location_cm"]), rotator(0, 0, 180))  # faces down
    if face is None:
        raise RuntimeError(f"could not place {label}")
    new[label] = face
    face.set_actor_label(data["label_prefix"] + label)
    face.set_folder_path(data["outliner_folder"])
    size = data["diffuser"]["mesh_size_cm"]
    face.set_actor_scale3d(unreal.Vector(width_cm / size, height_cm / size, 1.0))
    mesh = face.static_mesh_component
    mesh.set_material(0, instance)
    mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    set_props(mesh, (("cast_shadow", False), ("affect_dynamic_indirect_lighting", False),
                     ("affect_distance_field_lighting", False), ("visible_in_ray_tracing", False),
                     ("visible", fixture["on"])))


# ---------------------------------------------------------------- checks

def check(checks, name, ok, expected, actual):
    checks.append({"name": name, "status": "passed" if ok else "failed", "expected": expected, "actual": actual})


def near(a, b, tolerance):
    return all(abs(float(x) - float(y)) <= tolerance for x, y in zip(a, b))


def xyz(vector):
    return [round(vector.x, 4), round(vector.y, 4), round(vector.z, 4)]


def check_props(checks, label, target, expected):
    for prop, want in expected:
        got = target.get_editor_property(prop)
        ok = abs(float(got) - float(want)) <= VALUE_TOLERANCE if isinstance(want, float) else got == want
        check(checks, f"{label}: {prop}", ok, str(want), str(got))


def check_sun(checks, data, plan, actor):
    rotation = plan["sun_rotation"]
    want = maths.forward_from_rotation(rotation["pitch"], rotation["yaw"])
    got = actor.get_actor_forward_vector()
    check(checks, "sun: direction", near(want, (got.x, got.y, got.z), DIRECTION_TOLERANCE), [round(v, 4) for v in want], xyz(got))
    tags = [str(t) for t in actor.get_editor_property("tags")]
    check(checks, "sun: look tag", LOOK_TAG + plan["look"] in tags, LOOK_TAG + plan["look"], tags)
    light = component(actor, unreal.DirectionalLightComponent)
    check(checks, "sun: movable", light.mobility == unreal.ComponentMobility.MOVABLE, "MOVABLE", str(light.mobility))
    check_props(checks, "sun", light, (("intensity", float(data["sun"]["illuminance_lux"])),
                                       ("light_source_angle", float(data["sun"]["source_angle_deg"])),
                                       ("atmosphere_sun_light", True),
                                       ("atmosphere_sun_light_index", int(data["sun"]["atmosphere_sun_light_index"])),
                                       ("affects_world", True), ("diffuse_scale", float(plan["sun_surface_scale"])),
                                       ("specular_scale", float(plan["sun_surface_scale"]))))


def check_sky(checks, data, actor):
    light = component(actor, unreal.SkyLightComponent)
    sky = data["sky_light"]
    check(checks, "sky light: movable", light.mobility == unreal.ComponentMobility.MOVABLE, "MOVABLE", str(light.mobility))
    check_props(checks, "sky light", light, (("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE),
                                             ("real_time_capture", bool(sky["real_time_capture"])),
                                             ("intensity", float(sky["intensity"])),
                                             ("lower_hemisphere_is_black", bool(sky["lower_hemisphere_is_black"])),
                                             ("affects_world", True)))


def check_exposure(checks, data, plan, actors):
    volume = actors["exposure"]
    check(checks, "exposure: unbound", bool(volume.get_editor_property("unbound")), True, volume.get_editor_property("unbound"))
    check_props(checks, "exposure", volume, (("priority", EXPOSURE_PRIORITY),))
    check_props(checks, "exposure", volume.get_editor_property("settings"), exposure_values(plan["exposure_bias_outside"]))
    for box in plan["inside_volumes"]:
        label, inside = inside_label(box), actors[inside_label(box)]
        check(checks, f"{label}: bound", not inside.get_editor_property("unbound"), False, inside.get_editor_property("unbound"))
        check(checks, f"{label}: box brush", brush_shape(inside) == "CubeBuilder", "CubeBuilder", brush_shape(inside))
        origin, extent = inside.get_actor_bounds(False)
        check(checks, f"{label}: centre", near(box["centre_cm"], (origin.x, origin.y, origin.z), BOX_TOLERANCE_CM),
              box["centre_cm"], xyz(origin))
        check(checks, f"{label}: half size", near(box["half_size_cm"], (extent.x, extent.y, extent.z), BOX_TOLERANCE_CM),
              box["half_size_cm"], xyz(extent))
        check_props(checks, label, inside, (("priority", INSIDE_PRIORITY),
                                            ("blend_radius", float(data["exposure"]["inside_blend_radius_cm"]))))
        check_props(checks, label, inside.get_editor_property("settings"), exposure_values(plan["exposure_bias"]))
    rivals = []
    for other in actors_sub.get_all_level_actors():
        # This script's own volumes are left to the expected-set check: a re-run's previous volume still stands
        # until the new one passes.
        if not isinstance(other, unreal.PostProcessVolume) or other.get_actor_label().startswith(data["label_prefix"]):
            continue
        settings = other.get_editor_property("settings")
        if any(settings.get_editor_property(f"override_auto_exposure_{p}") for p in ("method", "bias")):
            rivals.append(f"{other.get_actor_label()} (priority {other.get_editor_property('priority')})")
    check(checks, "exposure: no other volume overrides it", not rivals, [], rivals)


def check_fixture(checks, data, fixture, light_actor, face_actor, instance):
    kind, label = data["fixture_types"][fixture["type"]], fixture["id"]
    got = light_actor.get_actor_location()
    check(checks, f"{label} light: location", near(fixture["light_location_cm"], (got.x, got.y, got.z), LOCATION_TOLERANCE_CM),
          [round(v, 3) for v in fixture["light_location_cm"]], xyz(got))
    down = light_actor.get_actor_forward_vector()
    check(checks, f"{label} light: points down", near((0, 0, -1), (down.x, down.y, down.z), DIRECTION_TOLERANCE), [0, 0, -1], xyz(down))
    light = component(light_actor, unreal.RectLightComponent)
    width_cm, height_cm = (m * 100.0 for m in fixture["face_m"])
    check_props(checks, f"{label} light", light, (
        ("intensity_units", unreal.LightUnits.LUMENS), ("intensity", fixture["lumens"]), ("use_temperature", True),
        ("temperature", fixture["temperature_k"]), ("source_width", width_cm), ("source_height", height_cm),
        ("barn_door_length", float(kind["barn_door_length_cm"])), ("attenuation_radius", float(kind["attenuation_radius_cm"])),
        ("cast_shadows", bool(kind["cast_shadows"])), ("affects_world", fixture["on"])))
    got = face_actor.get_actor_location()
    check(checks, f"{label} face: location", near(fixture["face_location_cm"], (got.x, got.y, got.z), LOCATION_TOLERANCE_CM),
          [round(v, 3) for v in fixture["face_location_cm"]], xyz(got))
    scale = face_actor.get_actor_scale3d()
    size = data["diffuser"]["mesh_size_cm"]
    want_scale = (fixture["face_m"][0] * 100.0 / size, fixture["face_m"][1] * 100.0 / size, 1.0)
    check(checks, f"{label} face: size", near(want_scale, (scale.x, scale.y, scale.z), 1e-5), list(want_scale), xyz(scale))
    shape = face_actor.static_mesh_component.static_mesh
    check(checks, f"{label} face: mesh", shape is not None and shape.get_path_name() == data["diffuser"]["mesh"],
          data["diffuser"]["mesh"], shape.get_path_name() if shape else None)
    normal = face_actor.get_actor_up_vector()
    check(checks, f"{label} face: faces down", near((0, 0, -1), (normal.x, normal.y, normal.z), DIRECTION_TOLERANCE),
          [0, 0, -1], xyz(normal))
    mesh = face_actor.static_mesh_component
    material = mesh.get_material(0)
    check(checks, f"{label} face: material", material is not None and material.get_path_name() == instance,
          instance, material.get_path_name() if material else None)
    check_props(checks, f"{label} face", mesh, (("visible", fixture["on"]), ("cast_shadow", False),
                                                ("affect_dynamic_indirect_lighting", False)))


def check_lamp(checks, lamp, actor):
    label = lamp_label(lamp)
    got = actor.get_actor_location()
    check(checks, f"{label}: location", near(lamp["light_location_cm"], (got.x, got.y, got.z), LOCATION_TOLERANCE_CM),
          lamp["light_location_cm"], xyz(got))
    light = component(actor, unreal.PointLightComponent)
    check(checks, f"{label}: movable", light.mobility == unreal.ComponentMobility.MOVABLE, "MOVABLE", str(light.mobility))
    check_props(checks, label, light, (("intensity_units", unreal.LightUnits.LUMENS),) + lamp_values(lamp))


def check_shades(checks, data, plan, lamps):
    """Each glowing slot shows its instance for this look (lamps: {"targets", "lookdev_folder"})."""
    for lamp in glowing(plan):
        want = shade_path(data, lamps["lookdev_folder"], lamp)
        target = lamps["targets"].get(lamp["id"])
        material = target[0].get_material(target[1]) if target else None
        got = material.get_path_name() if material else None
        check(checks, f"{lamp['id']} shade: material", got == want, want, got)


def instance_path(data, fixture):
    name = maths.diffuser_instance_name(data, fixture)
    return f"{data['content']}/{name}.{name}"


def check_all(data, plan, actors, template, lamps):
    """Every value this script sets, read back from the actors given ({label: actor}), the lamp shades' slots and the
    template's switches."""
    checks = []
    expected = ({"sun", "sky light", "exposure"} | {inside_label(b) for b in plan["inside_volumes"]}
                | {f"{k} {f['id']}" for f in plan["fixtures"] for k in ("light", "face")}
                | {lamp_label(lamp) for lamp in plan["lamps"]})
    check(checks, "actors: exactly the expected set", set(actors) == expected,
          sorted(expected), sorted(actors))
    if set(actors) != expected:
        return checks
    check_sun(checks, data, plan, actors["sun"])
    check_sky(checks, data, actors["sky light"])
    check_exposure(checks, data, plan, actors)
    for fixture in plan["fixtures"]:
        check_fixture(checks, data, fixture, actors[f"light {fixture['id']}"], actors[f"face {fixture['id']}"],
                      instance_path(data, fixture))
    for lamp in plan["lamps"]:
        check_lamp(checks, lamp, actors[lamp_label(lamp)])
    check_shades(checks, data, plan, lamps)
    for spec, actor in template:
        state = template_state(spec, actor)
        check(checks, f"template {spec['class']}: {spec['switch']} off", not state, False, state)
    return checks


def failed(checks):
    return [c["name"] for c in checks if c["status"] != "passed"]


# ---------------------------------------------------------------- modes

def save_levels(world, level, persistent, extra=()):
    common.save_packages([level.get_outermost(), *[e.get_outermost() for e in extra], world.get_outermost()])
    if not levels_sub.set_current_level_by_name(persistent.rsplit("/", 1)[-1]):
        unreal.log_error(f"lighting_place: saved, but could not make {persistent} the current level again: in the "
                         "Levels panel, double-click L_House before running other scripts")


def by_label(data, actors):
    return {a.get_actor_label()[len(data["label_prefix"]):]: a for a in actors}


def place_all(data, plan, instances, plane, new):
    place_sun(data, plan, new)
    place_sky(data, new)
    place_exposure(data, plan, new)
    for fixture in plan["fixtures"]:
        place_fixture(data, fixture, instances[maths.diffuser_instance_name(data, fixture)], plane, new)
    for lamp in plan["lamps"]:
        place_lamp(data, lamp, new)


def staging_levels(world, lamps):
    """[the staging sub-level] when a lamp has a glowing slot (its shades are set there), else []."""
    if not lamps["glowing"]:
        return []
    levels = common.world_levels(world)
    if lamps["sublevel"] not in levels:
        raise RuntimeError(f"{lamps['sublevel']} is not a sub-level of this world; place the staging first "
                           "(staging_place.py). Nothing was changed")
    return [levels[lamps["sublevel"]]]


def run_place(data, plan, world, persistent, template, lamps, report):
    plane = assets_lib.load_asset(data["diffuser"]["mesh"])
    if not isinstance(plane, unreal.StaticMesh):
        raise RuntimeError(f"{data['diffuser']['mesh']} is not a static mesh; nothing was changed")
    extra = staging_levels(world, lamps)
    if lamps["problems"] or lamps["absent"]:
        raise RuntimeError(f"the lamps' staging actors are not as expected: {lamps['problems']}; not placed: "
                           f"{lamps['absent']} (run staging_place.py first); nothing was changed")
    instances = face_materials(data, plan)
    materials = shade_materials(plan, instances, lamps["lookdev_folder"])
    old, _ = placed_actors(data)
    before = [(spec, actor, template_state(spec, actor)) for spec, actor in template]
    level, created, new, shades = None, False, {}, []
    try:
        level, created = lighting_level(world, data["sublevel"])
        place_all(data, plan, instances, plane, new)
        set_shades(plan, lamps["targets"], materials, shades)
        for spec, actor in template:
            set_template(spec, actor, False)
        checks = check_all(data, plan, new, template, lamps)
        if failed(checks):
            raise RuntimeError(f"these values did not stick: {failed(checks)}")
    except Exception as error:  # put everything back as it was: the previous run's actors are still there
        for actor in new.values():
            actors_sub.destroy_actor(actor)
        try:
            for spec, actor, state in before:
                set_template(spec, actor, state)
            undo_shades(shades)
            if level is not None:
                save_levels(world, level, persistent, extra)
            elif persistent in {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}:
                unreal.log_error(f"lighting_place: making the sub-level failed ({error}) and L_House holds unsaved "
                                 f"changes: {REOPEN}")
        except Exception as cleanup:  # keep the first error; say the levels may hold unsaved changes
            unreal.log_error(f"lighting_place: placing failed ({error}), and the clean-up failed too ({cleanup}): {REOPEN}")
        raise
    for actor in old:
        actors_sub.destroy_actor(actor)
    try:
        save_levels(world, level, persistent, extra)
    except Exception as error:  # past the point of no return: say exactly what to do
        unreal.log_error(f"lighting_place: everything was placed and checked, but saving failed ({error}): {REOPEN}")
        raise
    report.update({"removed": len(old), "sublevel_created": created, "placed": len(new),
                   "face_instances": sorted(instances), "lamp_shades_set": len(shades), "checks_before_save": checks})


def run_check(data, plan, template, lamps, report):
    inside, elsewhere = placed_actors(data)
    checks = check_all(data, plan, by_label(data, inside), template, lamps)
    for problem in lamps["problems"] + [f"{label}: not placed" for label in lamps["absent"]]:
        check(checks, "lamp staging actor", False, "one actor with one glowing slot", problem)
    levels = {data["sublevel"], report["persistent_level"]} | ({lamps["sublevel"]} if lamps["glowing"] else set())
    unsaved = sorted(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() in levels)
    check(checks, "levels saved", not unsaved, [], unsaved)
    check(checks, "no lighting actors outside the sub-level", not elsewhere, [], [a.get_actor_label() for a in elsewhere])
    labels = [a.get_actor_label() for a in inside]
    duplicates = sorted({label for label in labels if labels.count(label) > 1})
    check(checks, "no two lighting actors share a label", not duplicates, [], duplicates)  # by_label keeps one of each
    report["checks"] = checks
    return checks


def run_remove(data, world, persistent, template, lamps, report):
    """Take away what this script placed and put the staging's own instance back on the lamp shades it finds. A lamp
    whose staging actor is gone has nothing to put back; a doubled actor or a shade slot not found once stops the run
    before anything changes."""
    if lamps["problems"]:
        raise RuntimeError(f"the lamps' staging actors are not as expected: {lamps['problems']}; nothing was changed")
    inside, _ = placed_actors(data)
    levels = common.world_levels(world)
    off = lamps["off_plan"]
    materials = shade_materials(off, {}, lamps["lookdev_folder"])
    found = lamps["targets"]
    shown = {"lamps": [lamp for lamp in off["lamps"] if lamp["id"] in found]}
    try:
        for actor in inside:
            actors_sub.destroy_actor(actor)
        set_shades(shown, found, materials, [])
        for spec, actor in template:
            set_template(spec, actor, True)
    except Exception as error:
        unreal.log_error(f"lighting_place: --remove stopped part-way ({error}); nothing was saved: {REOPEN}")
        raise
    checks = []
    left, _ = placed_actors(data)
    check(checks, "lighting actors removed", not left, [], [a.get_actor_label() for a in left])
    check_shades(checks, data, shown, lamps)
    for spec, actor in template:
        state = template_state(spec, actor)
        check(checks, f"template {spec['class']}: {spec['switch']} on", state, True, state)
    if failed(checks):
        raise RuntimeError(f"--remove did not take: {failed(checks)}; nothing was saved: {REOPEN}")
    packages = [world.get_outermost()] + ([levels[data["sublevel"]].get_outermost()] if data["sublevel"] in levels else [])
    if shown["lamps"]:
        packages.append(levels[lamps["sublevel"]].get_outermost())
    try:
        common.save_packages(packages)
    except Exception as error:
        unreal.log_error(f"lighting_place: --remove changed the levels but saving failed ({error}): {REOPEN}")
        raise
    report.update({"removed": len(inside), "template_switched_on": [spec["class"] for spec, _ in template],
                   "lamp_shades_restored": len(shown["lamps"]), "checks": checks})


def lamp_context(data, staging):
    """What the lamps need in every mode: the staging sub-level, each glowing lamp's staging actor and slot (found
    once, before anything changes; what is missing is listed in "problems"), the look-dev instances folder and the
    lamps' plan with every lamp off (what --remove puts back)."""
    lookdev = json.loads(common.repo_path(LOOKDEV_FILE, ".json", "unreal").read_text(encoding="utf-8"))
    off_plan = {"lamps": maths.lamp_plan(data, staging, "off", {"fixtures_on": False}) if staging else []}
    targets, problems, absent = shade_targets(staging, off_plan) if staging else ({}, [], [])
    return {"sublevel": staging["sublevel"] if staging else None, "glowing": bool(glowing(off_plan)), "targets": targets,
            "problems": problems, "absent": absent, "lookdev_folder": lookdev["folders"]["instances"],
            "off_plan": off_plan}


def look_of_sun(data):
    inside, _ = placed_actors(data)
    sun = by_label(data, inside).get("sun")
    tags = [str(t) for t in sun.get_editor_property("tags")] if sun else []
    looks = [t[len(LOOK_TAG):] for t in tags if t.startswith(LOOK_TAG)]
    if len(looks) != 1:
        raise RuntimeError("no placed sun with a look tag: run lighting_place.py (with --look) first, or give --look")
    return looks[0]


def main():
    parser = argparse.ArgumentParser(prog="lighting_place.py")
    parser.add_argument("--lighting", default="unreal/lighting/lighting.json")
    parser.add_argument("--look", help="a look in lighting.json (default: its default_look; for --check: the placed one)")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--check", action="store_true", help="compare the level with the data; changes nothing")
    mode_group.add_argument("--remove", action="store_true", help="take away what this script placed")
    args = parser.parse_args(sys.argv[1:])
    data = json.loads(common.repo_path(args.lighting, ".json", "unreal").read_text(encoding="utf-8"))
    record = json.loads(common.repo_path(data["export_record"], ".json", "exports").read_text(encoding="utf-8"))
    house, _ = common.load_groups("exports/house-v3.1/groups.json")
    persistent, world = house["persistent_level"], common.editor_world()
    if common.package_name(world) != persistent:
        raise RuntimeError(f"open {persistent} first; the editor has {common.package_name(world)} open")
    mode = "check" if args.check else "remove" if args.remove else "place"
    if mode != "check":
        common.refuse_unsaved_levels()
    _, elsewhere = placed_actors(data)
    if elsewhere and mode != "check":
        raise RuntimeError(f"lighting-labelled actors outside {data['sublevel']}: "
                           f"{[a.get_actor_label() for a in elsewhere][:10]}; move or delete them first")
    template = template_actors(data, persistent)
    staging = (json.loads(common.repo_path(data["lamps"]["staging"], ".json", "unreal").read_text(encoding="utf-8"))
               if data.get("lamps") else None)
    lamps = lamp_context(data, staging)
    report = {"run_at_utc": common.now_utc(), "mode": mode, "lighting_file": args.lighting, "sublevel": data["sublevel"],
              "persistent_level": persistent, "engine_version": unreal.SystemLibrary.get_engine_version()}
    if mode == "remove":
        run_remove(data, world, persistent, template, lamps, report)
        status = "passed"  # run_remove raises on any failed check
    else:
        plan = maths.look_plan(data, record, args.look or (look_of_sun(data) if mode == "check" else None), staging)
        report["plan"] = plan
        if mode == "place":
            run_place(data, plan, world, persistent, template, lamps, report)
        status = "failed" if failed(run_check(data, plan, template, lamps, report)) else "passed"
    report["status"] = status
    output = common.write_report("lighting-place", mode, report)
    summary = ""
    if "plan" in report:
        plan = report["plan"]
        summary = (f"look {plan['look']}, sun azimuth {plan['sun_azimuth_deg']:.1f} elevation {plan['sun_elevation_deg']:.1f}, "
                   f"EV100 {plan['ev100']}, {sum(f['on'] for f in plan['fixtures'])} of {len(plan['fixtures'])} "
                   f"fixtures on, {sum(lamp['on'] for lamp in plan['lamps'])} of {len(plan['lamps'])} lamps on; "
                   f"{len(report['checks']) - len(failed(report['checks']))}/{len(report['checks'])} checks; ")
    log = unreal.log if status == "passed" else unreal.log_error
    log(f"lighting_place ({mode}): {status}; {summary}report {output}")
    if status != "passed":
        raise RuntimeError(f"lighting_place: failed checks {failed(report['checks'])}; report {output}")


main()
