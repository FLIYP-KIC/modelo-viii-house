"""Take the house's completeness pictures from straight above (plan S08): the whole house, the ground floor and the
upper floor, as orthographic plan views. Evidence that everything arrived, not of appearance. Run inside the Unreal
Editor with the persistent level open:

    py "<repo>/scripts/unreal/house_screenshots.py" [--out work/s08-screenshots] [--size 1600 900]

A scene capture camera is spawned in the persistent level for the run and destroyed afterwards; if the persistent
level had no unsaved changes before, it is saved again, so the run leaves nothing unsaved. Nothing in the level is
hidden or changed: each view hides components from the capture only. The ground-floor view leaves out every mesh
actor whose lowest point is at or above 240 cm, just below the upper slab's underside (243.84 cm); the upper-floor
view, those at or above 500 cm, just below the roof slab's (502.92 cm). Writes <out>/house-<view>.png.

The capture has no bounce light, so rooms in shadow come out black: the pictures support, but do not replace, the
verify report.
"""

import argparse
from pathlib import Path
import sys

import unreal

REPO = Path(__file__).resolve().parents[2]
HOUSE_CENTRE_CM = (383.54, -798.88)  # slab centre: Blender (3.8354, 7.9888) m with Y negated
CAMERA_HEIGHT_CM = 3000.0
ORTHO_WIDTH_CM = 1900.0  # across the picture, along Unreal Y: the 16 m house plus a margin
VIEWS = [("overhead", None), ("ground-floor", 240.0), ("upper-floor", 500.0)]  # leave out mesh actors at or above (cm)


def mesh_actors():
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if any(c.static_mesh for c in actor.get_components_by_class(unreal.StaticMeshComponent)):
            yield actor


def capture_views(out, size, world):
    lowest = {}
    for actor in mesh_actors():
        origin, extent = actor.get_actor_bounds(False)
        lowest[actor] = origin.z - extent.z
    target = unreal.RenderingLibrary.create_render_target2d(world, size[0], size[1], unreal.TextureRenderTargetFormat.RTF_RGBA8)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    capture = actors.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(HOUSE_CENTRE_CM[0], HOUSE_CENTRE_CM[1], CAMERA_HEIGHT_CM),
                                            unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), transient=True)
    files = []
    try:
        component = capture.capture_component2d
        component.set_editor_property("texture_target", target)
        component.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
        component.set_editor_property("ortho_width", ORTHO_WIDTH_CM)
        component.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        component.set_editor_property("capture_every_frame", False)
        component.set_editor_property("capture_on_movement", False)
        for name, limit in VIEWS:
            component.clear_hidden_components()  # the HiddenActors property refuses Python edits ("templates")
            for actor, low in lowest.items():
                if limit is not None and low >= limit:
                    component.hide_actor_components(actor)
            component.capture_scene()
            unreal.RenderingLibrary.export_render_target(world, target, out.as_posix(), f"house-{name}.png")
            path = out / f"house-{name}.png"
            if not path.is_file():
                raise RuntimeError(f"{path} was not written")
            files.append(path.as_posix())
    finally:
        actors.destroy_actor(capture)
        unreal.RenderingLibrary.release_render_target2d(target)
    return files


def main():
    parser = argparse.ArgumentParser(prog="house_screenshots.py")
    parser.add_argument("--out", default="work/s08-screenshots")
    parser.add_argument("--size", nargs=2, type=int, default=[1600, 900], metavar=("WIDTH", "HEIGHT"))
    args = parser.parse_args(sys.argv[1:])
    out = (REPO / args.out).resolve()
    if not out.is_relative_to(REPO / "work"):
        raise RuntimeError("--out must be a folder under work/")
    out.mkdir(parents=True, exist_ok=True)
    for name, _ in VIEWS:
        (out / f"house-{name}.png").unlink(missing_ok=True)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    persistent = world.get_outermost()
    was_clean = persistent.get_name() not in {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.set_current_level_by_name(persistent.get_name().rsplit("/", 1)[-1]):
        raise RuntimeError("could not make the persistent level current")
    try:
        files = capture_views(out, args.size, world)
    finally:
        if was_clean and not unreal.EditorLoadingAndSavingUtils.save_packages([persistent], False):
            unreal.log_warning(f"house_screenshots: could not save {persistent.get_name()} after removing the capture camera")
    unreal.log(f"house_screenshots: done; files {files}")


main()
