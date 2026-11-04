"""Create or refresh the look-dev review level, L_LookDev (plan S10). Run inside the Unreal Editor (Output Log, Cmd box),
after lookdev_build.py:

    py "<repo>/scripts/unreal/lookdev_level.py" [--views unreal/lookdev/views.json] [--materials unreal/lookdev/materials.json]

It opens L_LookDev (creating an empty level the first time), deletes every actor whose label starts with "LookDev "
and places them again from unreal/lookdev/views.json, so a re-run gives the same level:
- a neutral sky: a sky light fed by the approved HDRI (a cube texture) and the same HDRI on a large unlit sphere, which
  casts no shadow and adds no indirect light (the sky light already lights the scene);
- an unbound post-process volume with manual exposure (the project keeps auto exposure elsewhere until S14);
- a 6 x 6 m floor in the floor-tile instance; the floor tile repeats every 60 cm from the floor's centre;
- a sample wall: one 1 m engine cube per house instance (their UVs run 0-1 per face, 1 UV unit = 1 m, as on the
  house's meshes), each with its name below it;
- the 1 m reference cube, standing on the floor with one edge on a tile joint (x 0 to 100 cm), an 18 % grey card and a
  mirror chrome ball;
- the "LookDev camera" at the first look-dev spot, and a player start for Play tests.
It never opens or changes the house's levels. It refuses to run while another open level has unsaved changes, and
saves only L_LookDev, without a revision-control checkout (IMPORT-001). Writes work/lookdev-level-<UTC>.json.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import unreal

actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
CUBE, PLANE, SPHERE = "/Engine/BasicShapes/Cube.Cube", "/Engine/BasicShapes/Plane.Plane", "/Engine/BasicShapes/Sphere.Sphere"


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rotator(pitch_yaw_roll):
    pitch, yaw, roll = pitch_yaw_roll
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def open_level(common, path):
    """Open L_LookDev, creating it empty the first time. Returns True when it was created."""
    if common.package_name(common.editor_world()) == path:
        return False
    common.refuse_unsaved_levels()
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        if not levels_sub.load_level(path):
            raise RuntimeError(f"could not open {path}")
        return False
    if not levels_sub.new_level(path):
        raise RuntimeError(f"could not create {path}")
    return True


class Placer:
    def __init__(self, prefix, materials):
        self.prefix, self.materials, self.placed = prefix, materials, []

    def mesh(self, label, mesh, centre, scale, material, rotation=(0, 0, 0)):
        actor = actors_sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*centre), rotator(rotation))
        actor.set_actor_label(self.prefix + label)
        component = actor.static_mesh_component
        component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(mesh))
        actor.set_actor_scale3d(unreal.Vector(*scale))
        if material:
            component.set_material(0, self.materials(material))
        self.placed.append(actor.get_actor_label())
        return actor

    def actor(self, label, cls, location, rotation=(0, 0, 0)):
        actor = actors_sub.spawn_actor_from_class(cls, unreal.Vector(*location), rotator(rotation))
        actor.set_actor_label(self.prefix + label)
        self.placed.append(actor.get_actor_label())
        return actor

    def label(self, text, location, size):
        actor = self.actor(f"label {text}", unreal.TextRenderActor, location, (0, -90, 0))  # text faces -Y, toward the camera
        component = actor.text_render
        component.set_text(unreal.Text(text))
        component.set_editor_property("world_size", float(size))
        component.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        component.set_editor_property("text_render_color", unreal.Color(r=20, g=20, b=20, a=255))


def place_sky(place, spec, cube, sky_material):
    light = place.actor("sky light", unreal.SkyLight, (0, 0, 300))
    component = light.light_component
    component.set_mobility(unreal.ComponentMobility.MOVABLE)
    component.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    component.set_editor_property("cubemap", cube)
    component.set_editor_property("intensity", float(spec["sky_light_intensity"]))
    component.recapture_sky()
    scale = spec["backdrop_diameter_m"]  # the engine sphere is 1 m across
    backdrop = place.mesh("sky backdrop", SPHERE, (0, 0, 0), (scale, scale, scale), None)
    sphere = backdrop.static_mesh_component
    sphere.set_material(0, sky_material)
    for prop in ("cast_shadow", "affect_dynamic_indirect_lighting", "affect_distance_field_lighting", "visible_in_ray_tracing"):
        sphere.set_editor_property(prop, False)
    sphere.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)


def place_exposure(place, spec):
    volume = place.actor("post process", unreal.PostProcessVolume, (0, 0, 0))
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for prop, value in (("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                        ("override_auto_exposure_bias", True), ("auto_exposure_bias", float(spec["bias"])),
                        ("override_auto_exposure_apply_physical_camera_exposure", True),
                        ("auto_exposure_apply_physical_camera_exposure", False)):
        settings.set_editor_property(prop, value)
    volume.set_editor_property("settings", settings)


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="lookdev_level.py")
    parser.add_argument("--views", default="unreal/lookdev/views.json")
    parser.add_argument("--materials", default="unreal/lookdev/materials.json")
    args = parser.parse_args(sys.argv[1:])
    views = json.loads(common.repo_path(args.views, ".json", "unreal").read_text(encoding="utf-8"))
    data = json.loads(common.repo_path(args.materials, ".json", "unreal").read_text(encoding="utf-8"))
    spec = views["lookdev"]
    folders = data["folders"]

    def material(name):
        folder = folders["lookdev"] if name.startswith(("MI_LookDev_", "M_LookDev_")) else folders["instances"]
        path = f"{folder}/{name}"
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"{path} does not exist; run lookdev_build.py first")
        return unreal.EditorAssetLibrary.load_asset(path)

    hdri = f"{folders['textures']}/{spec['sky']['hdri_set']}/T_{spec['sky']['hdri_set']}_HDRI"
    if not unreal.EditorAssetLibrary.does_asset_exist(hdri):
        raise RuntimeError(f"{hdri} does not exist; run lookdev_build.py first")
    sky_material = material("M_LookDev_SkyBackdrop")
    instances = [material(row["name"]) for row in data["instances"]]  # all checked before the level changes

    created = open_level(common, spec["level"])
    prefix = spec["label_prefix"]
    removed = [a.get_actor_label() for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(prefix)]
    for actor in [a for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(prefix)]:
        actors_sub.destroy_actor(actor)

    place = Placer(prefix, material)
    place_sky(place, spec["sky"], unreal.EditorAssetLibrary.load_asset(hdri), sky_material)
    place_exposure(place, spec["exposure"])
    size = spec["floor"]["size_m"]
    place.mesh("floor", PLANE, spec["floor"]["centre"], (size, size, 1), spec["floor"]["material"])
    wall = spec["sample_wall"]
    slots = [(x, z) for z in wall["rows_z"] for x in wall["columns_x"]]
    if len(instances) > len(slots):
        raise RuntimeError(f"{len(instances)} instances but {len(slots)} places on the sample wall (views.json)")
    for instance, (x, z) in zip(instances, slots):
        name = instance.get_name()
        place.mesh(f"swatch {name}", CUBE, (x, wall["y"], z), (1, 1, 1), name)
        place.label(name, (x, wall["y"] - 51, z - 44), wall["label_size_cm"])
    place.mesh("1 m cube", CUBE, spec["reference_cube"]["centre"], (1, 1, 1), spec["reference_cube"]["material"])
    card = spec["grey_card"]
    place.mesh("grey card", CUBE, card["centre"], card["scale"], card["material"])
    ball = spec["chrome_ball"]
    diameter = ball["diameter_cm"] / 100.0
    place.mesh("chrome ball", SPHERE, ball["centre"], (diameter, diameter, diameter), ball["material"])
    shot = views["spots"]["lookdev"][0]
    place.actor("camera", unreal.CameraActor, shot["location"], shot["rotation"])
    start = spec["player_start"]
    place.actor("player start", unreal.PlayerStart, start["location"], start["rotation"])

    world = common.editor_world()
    common.save_packages([world.get_outermost()])
    report = {"run_at_utc": common.now_utc(), "level": common.package_name(world), "created": created,
              "removed": removed, "placed": place.placed, "views_file": args.views}
    output = common.write_report("lookdev-level", "build", report)
    unreal.log(f"lookdev_level: {len(place.placed)} actors placed in {report['level']}; report {output}")


main()
