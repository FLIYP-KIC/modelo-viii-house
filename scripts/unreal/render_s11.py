"""Place and render plan S11's stills and camera clip (step 6) with Movie Render Queue. Run inside the Unreal Editor
with L_House open (Output Log, Cmd box). Start Unreal with -EnablePlugins=MovieRenderPipeline: it brings Movie Render
Queue and Sequencer Scripting, which every mode needs (both are off in the project otherwise):

    py "<repo>/scripts/unreal/render_s11.py"                         place or replace the cameras and level sequences
    py "<repo>/scripts/unreal/render_s11.py" --check                 compare what is in Unreal with the data
    py "<repo>/scripts/unreal/render_s11.py" --render draft          render every shot quickly (framing and light)
    py "<repo>/scripts/unreal/render_s11.py" --render final [--shots wide close]
    py "<repo>/scripts/unreal/render_s11.py" --remove                take away the cameras and level sequences

From unreal/cinematics/s11_renders.json, with the maths in scripts/render_shots.py (tested offline):
1. Placing makes or reuses the always-loaded sub-level L_House_Cinematics and puts one cine camera per shot in it,
   labelled "Render <shot id>" in the outliner folder "Render": full-frame 16:9 filmback, the shot's focal length and
   aperture, focus on the look-at point (close still) or off. Each shot gets a level sequence in
   /Game/House/Cinematics/S11 at the data's frame rate: the camera as a possessable, a camera cut over the whole
   playback range, and for the clip a transform track with two keys whose tangents are flat (smoothstep easing).
   Earlier cameras are removed first and earlier sequences cleared, so placing again rebuilds everything from the data.
   Every value is read back; only when all checks pass are the sub-level, L_House and the sequences saved (without a
   revision-control checkout, IMPORT-001). On a failure nothing is saved.
2. --check compares the cameras, sequences and saved state with the data, and that the lighting is the approved look.
3. --render runs --check's comparison first, then queues one Movie Render Queue job per shot (a separate queue: the
   Movie Render Queue window's own queue is not touched) with the preset's settings, and renders them in a Play-in-
   Editor window. Frames go to work/s11-renders/<UTC>-<preset>/<shot>/<shot>.NNNN.png (8-bit PNG). The lighting's
   manual exposure applies (the cameras do not change brightness). While it renders, the editor preference "Use Less
   CPU when in Background" is off in memory and is put back afterwards. When it ends, every expected frame is checked
   (name, PNG header, 1920 x 1080, 8-bit) and work/render-s11-render-<preset>-<UTC>.json records the settings, times
   and results. Keep part of Unreal's windows visible and leave it alone until the report line appears.
4. --remove deletes the cameras and the sequences and saves; the sub-level stays in L_House, empty (as with lighting).

It never touches the house's imported actors, their sub-levels, the staging or the lighting. Afterwards
verify_house.py needs --allow "Staging" "Lighting" "Render" (each cine camera carries an editor-only camera mesh).
"""

import argparse
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import sys
import time

import unreal

HERE = Path(__file__).resolve().parent
LOCATION_TOLERANCE_CM = 0.05
ANGLE_TOLERANCE_DEG = 1e-3
VALUE_TOLERANCE = 1e-3
FOV_TOLERANCE_DEG = 0.05
STALE_AFTER_S = 180.0
LOOK_TAG = "lighting_look="  # set on the sun by lighting_place.py
EXPOSURE_CVAR = "r.ExposureOffset"
FILE_NAME_FORMAT = "{job_name}.{frame_number}"
PERFORMANCE_SETTINGS = "/Script/UnrealEd.EditorPerformanceSettings"
THROTTLE = "bThrottleCPUWhenNotForeground"  # C++ name: the class is not exposed to Python by name (as in s11_views)
TRANSFORM_CHANNELS = (("Location.X", "location", 0), ("Location.Y", "location", 1), ("Location.Z", "location", 2),
                      ("Rotation.X", "rotation", 2), ("Rotation.Y", "rotation", 0), ("Rotation.Z", "rotation", 1))
REOPEN = ("close L_House and choose Don't Save (for the sequences too), open it again, then run render_s11.py --check "
          "(or place again) to see where it stands")
assets_lib = unreal.EditorAssetLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Unreal executes this file afresh for each Cmd entry. Keep the guard across invocations.
_running = getattr(unreal, "_modelo_render_s11_active", [])
unreal._modelo_render_s11_active = _running


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")
shots_lib = load("render_shots", HERE.parent / "render_shots.py")


def vec(values):
    return unreal.Vector(*[float(v) for v in values])


def rotator(rotation):
    pitch, yaw, roll = (float(v) for v in rotation)
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def start_pose(shot):
    return shot if shot["kind"] == "still" else shot["start"]


def sequence_path(data, shot):
    return f"{data['content']}/{shot['sequence']}"


def object_path(package):
    return f"{package}.{package.rsplit('/', 1)[-1]}"


# ---------------------------------------------------------------- checks

def check(checks, name, ok, expected, actual):
    checks.append({"name": name, "status": "passed" if ok else "failed", "expected": expected, "actual": actual})


def failed(checks):
    return [c["name"] for c in checks if c["status"] != "passed"]


def near(a, b, tolerance):
    return all(abs(float(x) - float(y)) <= tolerance for x, y in zip(a, b))


def angle_gap(a, b):
    return abs((float(a) - float(b) + 180.0) % 360.0 - 180.0)


def xyz(vector):
    return [round(vector.x, 4), round(vector.y, 4), round(vector.z, 4)]


def same(got, want):
    """Equal by value. A struct without a Python == (MovieSceneObjectBindingID, DirectoryPath) falls back to identity
    (PyWrapperStruct RichCmp returns NotImplemented), so two wrappers of equal structs compare unequal; for structs
    compare the exported text, which lists every property (export_text passes the struct as its own defaults)."""
    if isinstance(got, unreal.StructBase) or isinstance(want, unreal.StructBase):
        return type(got) is type(want) and got.export_text() == want.export_text()
    return got == want


def check_value(checks, name, want, got):
    ok = abs(float(got) - float(want)) <= VALUE_TOLERANCE if isinstance(want, float) else same(got, want)
    check(checks, name, ok, str(want), str(got))


# ---------------------------------------------------------------- level and cameras

def cinematics_level(world, path):
    """The cinematics sub-level, made current: reused if it is in the world, created (always loaded) otherwise."""
    levels = common.world_levels(world)
    if path in levels:
        if not levels_sub.set_current_level_by_name(path.rsplit("/", 1)[-1]):
            raise RuntimeError(f"could not make {path} the current level")
        return levels[path], False
    if assets_lib.does_asset_exist(path):
        # create_new_streaming_level saves the new level file at once (EditorLevelUtils.cpp), so a failed first run
        # whose L_House changes were discarded leaves it on disk, outside the world: add it back.
        streaming = unreal.EditorLevelUtils.add_level_to_world(world, path, unreal.LevelStreamingAlwaysLoaded)
    else:
        streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, path, False)
    level = streaming.get_loaded_level() if streaming else None
    if not level:
        raise RuntimeError(f"could not create or add the sub-level {path}")
    unreal.EditorLevelUtils.make_level_current(streaming)
    return level, True


def placed_actors(data):
    """Actors whose label starts with the render prefix: (in the cinematics sub-level, anywhere else)."""
    found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(data["label_prefix"])]
    inside = [a for a in found if common.package_name(a) == data["sublevel"]]
    return inside, [a for a in found if a not in inside]


def by_label(data, actors):
    return {a.get_actor_label()[len(data["label_prefix"]):]: a for a in actors}


def camera_values(data, shot):
    """(property, value) pairs of the cine camera component, in the order they are set."""
    focus = shots_lib.focus_distance_cm(shot)
    method = unreal.CameraFocusMethod.MANUAL if focus is not None else unreal.CameraFocusMethod.DISABLE
    return {"sensor_width": float(data["filmback_mm"][0]), "sensor_height": float(data["filmback_mm"][1]),
            "current_focal_length": float(shot["focal_length_mm"]), "current_aperture": float(shot["aperture_f"]),
            # the lighting's manual exposure decides brightness; the camera's own exposure (default Enabled) stays out
            "exposure_method": unreal.CameraExposureMethod.DO_NOT_OVERRIDE,
            "focus_method": method, "manual_focus_distance": float(focus) if focus is not None else None}


def dress_camera(data, shot, actor):
    camera = actor.get_cine_camera_component()
    want = camera_values(data, shot)
    filmback = camera.get_editor_property("filmback")
    filmback.set_editor_property("sensor_width", want["sensor_width"])
    filmback.set_editor_property("sensor_height", want["sensor_height"])
    camera.set_editor_property("filmback", filmback)
    camera.set_editor_property("current_focal_length", want["current_focal_length"])
    camera.set_editor_property("current_aperture", want["current_aperture"])
    camera.set_editor_property("exposure_method", want["exposure_method"])
    focus = camera.get_editor_property("focus_settings")
    focus.set_editor_property("focus_method", want["focus_method"])
    if want["manual_focus_distance"] is not None:
        focus.set_editor_property("manual_focus_distance", want["manual_focus_distance"])
    camera.set_editor_property("focus_settings", focus)


def place_camera(data, shot, new):
    pose = start_pose(shot)
    label = data["label_prefix"] + shot["id"]
    actor = actors_sub.spawn_actor_from_class(unreal.CineCameraActor, vec(pose["location_cm"]),
                                              rotator(shots_lib.pose_rotation(pose)))
    if actor is None:
        raise RuntimeError(f"could not place {label}")
    new[shot["id"]] = actor  # tracked at once, so a later failure can still name it
    actor.set_actor_label(label)
    actor.set_folder_path(data["outliner_folder"])
    dress_camera(data, shot, actor)
    return actor


def check_camera(checks, data, shot, actor):
    label = f"{shot['id']} camera"
    pose = start_pose(shot)
    got = actor.get_actor_location()
    check(checks, f"{label}: location", near(pose["location_cm"], (got.x, got.y, got.z), LOCATION_TOLERANCE_CM),
          [round(float(v), 3) for v in pose["location_cm"]], xyz(got))
    want = shots_lib.pose_rotation(pose)
    rot = actor.get_actor_rotation()
    gaps = [angle_gap(w, g) for w, g in zip(want, (rot.pitch, rot.yaw, rot.roll))]
    check(checks, f"{label}: rotation", max(gaps) <= ANGLE_TOLERANCE_DEG, [round(v, 4) for v in want],
          [round(rot.pitch, 4), round(rot.yaw, 4), round(rot.roll, 4)])
    camera = actor.get_cine_camera_component()
    values = camera_values(data, shot)
    filmback = camera.get_editor_property("filmback")
    for name in ("sensor_width", "sensor_height"):
        check_value(checks, f"{label}: {name}", values[name], filmback.get_editor_property(name))
    for name in ("current_focal_length", "current_aperture", "exposure_method"):
        check_value(checks, f"{label}: {name}", values[name], camera.get_editor_property(name))
    fov = shots_lib.horizontal_fov_deg(values["current_focal_length"], values["sensor_width"])
    got_fov = camera.get_editor_property("current_horizontal_fov")
    check(checks, f"{label}: horizontal field of view", abs(got_fov - fov) <= FOV_TOLERANCE_DEG, round(fov, 3),
          round(got_fov, 3))
    focus = camera.get_editor_property("focus_settings")
    check_value(checks, f"{label}: focus method", values["focus_method"], focus.get_editor_property("focus_method"))
    if values["manual_focus_distance"] is not None:
        check_value(checks, f"{label}: focus distance cm", values["manual_focus_distance"],
                    focus.get_editor_property("manual_focus_distance"))


# ---------------------------------------------------------------- sequences

def fresh_sequence(data, shot):
    """The shot's level sequence, emptied if it exists, created otherwise. Not saved here."""
    path = sequence_path(data, shot)
    if not assets_lib.does_asset_exist(path):
        sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            shot["sequence"], data["content"], unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        if sequence is None:
            raise RuntimeError(f"could not create {path}")
        return sequence
    sequence = assets_lib.load_asset(path)
    if not isinstance(sequence, unreal.LevelSequence):
        raise RuntimeError(f"{path} exists but is a {sequence.get_class().get_name()}; nothing more was changed")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(sequence)
    for binding in sequence.get_bindings():
        binding.remove()
    for track in sequence.get_tracks():
        if not sequence.remove_track(track):
            raise RuntimeError(f"could not clear the track {track.get_name()} from {path}")
    return sequence


def flat_key(channel, frame, value):
    key = channel.add_key(unreal.FrameNumber(frame), float(value))
    key.set_interpolation_mode(unreal.RichCurveInterpMode.RCIM_CUBIC)
    key.set_tangent_mode(unreal.RichCurveTangentMode.RCTM_USER)
    key.set_arrive_tangent(0.0)
    key.set_leave_tangent(0.0)


def transform_track(binding, shot, frames, fps):
    section = binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
    section.set_range(0, frames)
    first, last = shots_lib.key_frames(shot, fps)
    poses = ((first, shot["start"]), (last, shot["end"]))
    for name, part, index in TRANSFORM_CHANNELS:
        channel = section.get_channel(name)
        for frame, pose in poses:
            value = pose["location_cm"][index] if part == "location" else shots_lib.pose_rotation(pose)[index]
            flat_key(channel, frame, value)
    for name in ("Scale.X", "Scale.Y", "Scale.Z"):
        section.get_channel(name).set_default(1.0)


def build_sequence(data, shot, camera):
    fps = data["frame_rate"]
    frames = shots_lib.frame_count(shot, fps)
    sequence = fresh_sequence(data, shot)
    sequence.set_display_rate(unreal.FrameRate(fps, 1))
    sequence.set_playback_start(0)
    sequence.set_playback_end(frames)
    binding = sequence.add_possessable(camera)
    cut = sequence.add_track(unreal.MovieSceneCameraCutTrack).add_section()
    cut.set_range(0, frames)
    cut.set_camera_binding_id(sequence.get_binding_id(binding))
    if shot["kind"] == "move":
        transform_track(binding, shot, frames, fps)
    return sequence


def check_keys(checks, label, section, shot, fps):
    first, last = shots_lib.key_frames(shot, fps)
    for name, part, index in TRANSFORM_CHANNELS:
        want = [(first, shot["start"]), (last, shot["end"])]
        keys = section.get_channel(name).get_keys()
        got = [(k.get_time().frame_number.value, round(k.get_value(), 4)) for k in keys]
        values = [(f, round(p["location_cm"][index] if part == "location" else shots_lib.pose_rotation(p)[index], 4))
                  for f, p in want]
        same = len(got) == 2 and all(fg == fw and abs(vg - vw) <= VALUE_TOLERANCE
                                     for (fg, vg), (fw, vw) in zip(got, values))
        check(checks, f"{label}: {name} keys", same, values, got)
        flat = all(k.get_interpolation_mode() == unreal.RichCurveInterpMode.RCIM_CUBIC
                   and k.get_tangent_mode() == unreal.RichCurveTangentMode.RCTM_USER
                   and abs(k.get_arrive_tangent()) < 1e-9 and abs(k.get_leave_tangent()) < 1e-9 for k in keys)
        check(checks, f"{label}: {name} eased (cubic, flat tangents)", flat, True, flat)


def check_sequence(checks, data, shot, camera, world):
    label = f"{shot['id']} sequence"
    path = sequence_path(data, shot)
    sequence = assets_lib.load_asset(path) if assets_lib.does_asset_exist(path) else None
    check(checks, f"{label}: exists", isinstance(sequence, unreal.LevelSequence), path, str(sequence))
    if not isinstance(sequence, unreal.LevelSequence):
        return
    fps = data["frame_rate"]
    frames = shots_lib.frame_count(shot, fps)
    rate = sequence.get_display_rate()
    check(checks, f"{label}: frame rate", (rate.numerator, rate.denominator) == (fps, 1), [fps, 1],
          [rate.numerator, rate.denominator])
    check(checks, f"{label}: playback range", (sequence.get_playback_start(), sequence.get_playback_end()) == (0, frames),
          [0, frames], [sequence.get_playback_start(), sequence.get_playback_end()])
    bindings = sequence.get_bindings()
    bound = list(sequence.locate_bound_objects(bindings[0], world)) if len(bindings) == 1 else []
    check(checks, f"{label}: bound to its camera only", len(bindings) == 1 and bound == [camera],
          camera.get_actor_label(), [getattr(b, "get_actor_label", b.get_name)() for b in bound] + [len(bindings)])
    if len(bindings) != 1:
        return
    cuts = sequence.find_tracks_by_type(unreal.MovieSceneCameraCutTrack)
    sections = cuts[0].get_sections() if len(cuts) == 1 else []
    ok = len(sections) == 1 and (sections[0].get_start_frame(), sections[0].get_end_frame()) == (0, frames)
    check(checks, f"{label}: one camera cut over the playback range", ok, [0, frames],
          [(s.get_start_frame(), s.get_end_frame()) for s in sections])
    if ok:
        got, want = sections[0].get_camera_binding_id(), sequence.get_binding_id(bindings[0])
        empty = unreal.MovieSceneObjectBindingID().export_text()
        ok = same(got, want) and want.export_text() != empty
        check(checks, f"{label}: camera cut uses the camera", ok, want.export_text(), got.export_text())
    tracks = bindings[0].find_tracks_by_type(unreal.MovieScene3DTransformTrack)
    want_tracks = 1 if shot["kind"] == "move" else 0
    check(checks, f"{label}: transform tracks", len(tracks) == want_tracks, want_tracks, len(tracks))
    if shot["kind"] == "move" and len(tracks) == 1:
        moves = tracks[0].get_sections()
        ok = len(moves) == 1 and (moves[0].get_start_frame(), moves[0].get_end_frame()) == (0, frames)
        check(checks, f"{label}: one transform section over the playback range", ok, [0, frames],
              [(s.get_start_frame(), s.get_end_frame()) for s in moves])
        if ok:
            check_keys(checks, label, moves[0], shot, fps)


# ---------------------------------------------------------------- whole-state checks

def lighting_look(data):
    """The look tag on the lighting's sun, or None."""
    suns = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label() == data["lighting"]["sun_label"]]
    tags = [str(t) for sun in suns for t in sun.get_editor_property("tags") if str(t).startswith(LOOK_TAG)]
    return tags[0][len(LOOK_TAG):] if len(suns) == 1 and len(tags) == 1 else None


def unexpected_assets(data):
    want = {object_path(sequence_path(data, shot)) for shot in data["shots"]}
    found = assets_lib.list_assets(data["content"], recursive=True, include_folder=False) \
        if assets_lib.does_directory_exist(data["content"]) else []
    return sorted(str(p) for p in found if str(p) not in want)


def check_all(data, world):
    """Every camera and sequence against the data, and the lighting look the renders need."""
    checks = []
    inside, elsewhere = placed_actors(data)
    actors = by_label(data, inside)
    expected = {shot["id"] for shot in data["shots"]}
    check(checks, "cameras: exactly the expected set", set(actors) == expected and len(actors) == len(inside),
          sorted(expected), sorted(a.get_actor_label() for a in inside))
    check(checks, "no render actors outside the sub-level", not elsewhere, [], [a.get_actor_label() for a in elsewhere])
    check(checks, "no other assets in the content folder", not unexpected_assets(data), [], unexpected_assets(data))
    look = lighting_look(data)
    check(checks, "lighting: the approved look is placed", look == data["lighting"]["look"], data["lighting"]["look"], look)
    for shot in data["shots"]:
        camera = actors.get(shot["id"])
        if not isinstance(camera, unreal.CineCameraActor):
            check(checks, f"{shot['id']} camera: is a cine camera", False, "CineCameraActor", str(camera))
            continue
        check_camera(checks, data, shot, camera)
        check_sequence(checks, data, shot, camera, world)
    return checks


def check_saved(checks, data, persistent):
    levels = {data["sublevel"], persistent}
    maps = sorted(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() in levels)
    check(checks, "levels saved", not maps, [], maps)
    sequences = {sequence_path(data, shot) for shot in data["shots"]}
    content = sorted(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
                     if p.get_name() in sequences)
    check(checks, "sequences saved", not content, [], content)


# ---------------------------------------------------------------- place, check, remove

def save_all(world, level, persistent, sequences):
    common.save_packages([level.get_outermost(), world.get_outermost()] + [s.get_outermost() for s in sequences])
    if not levels_sub.set_current_level_by_name(persistent.rsplit("/", 1)[-1]):
        unreal.log_error(f"render_s11: saved, but could not make {persistent} the current level again: in the Levels "
                         "panel, double-click L_House before running other scripts")


def run_place(data, world, persistent, report):
    old, _ = placed_actors(data)
    level, created = cinematics_level(world, data["sublevel"])
    new, sequences = {}, []
    try:
        for actor in old:
            actors_sub.destroy_actor(actor)
        for shot in data["shots"]:
            sequences.append(build_sequence(data, shot, place_camera(data, shot, new)))
        checks = check_all(data, world)
        if failed(checks):
            raise RuntimeError(f"these values did not stick: {failed(checks)}")
    except Exception as error:
        unreal.log_error(f"render_s11: placing failed ({error}); nothing was saved: {REOPEN}")
        raise
    try:
        save_all(world, level, persistent, sequences)
    except Exception as error:  # past the point of no return: say exactly what to do
        unreal.log_error(f"render_s11: everything was placed and checked, but saving failed ({error}): {REOPEN}")
        raise
    report.update({"removed": len(old), "sublevel_created": created, "placed": sorted(new),
                   "sequences": [s.get_path_name() for s in sequences], "checks_before_save": checks})


def run_check(data, world, persistent, report):
    checks = check_all(data, world)
    check_saved(checks, data, persistent)
    report["checks"] = checks
    return checks


def run_remove(data, world, persistent, report):
    inside, _ = placed_actors(data)
    levels = common.world_levels(world)
    paths = [sequence_path(data, shot) for shot in data["shots"] if assets_lib.does_asset_exist(sequence_path(data, shot))]
    try:
        for actor in inside:
            actors_sub.destroy_actor(actor)
        editors = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
        for path in paths:
            editors.close_all_editors_for_asset(assets_lib.load_asset(path))
            if not assets_lib.delete_asset(path):
                raise RuntimeError(f"could not delete {path}")
    except Exception as error:
        unreal.log_error(f"render_s11: --remove stopped part-way ({error}); the levels are not saved: {REOPEN}")
        raise
    checks = []
    left, _ = placed_actors(data)
    check(checks, "render cameras removed", not left, [], [a.get_actor_label() for a in left])
    still = [p for p in paths if assets_lib.does_asset_exist(p)]
    check(checks, "sequences deleted", not still, [], still)
    if failed(checks):
        raise RuntimeError(f"--remove did not take: {failed(checks)}; the levels are not saved: {REOPEN}")
    packages = [world.get_outermost()] + ([levels[data["sublevel"]].get_outermost()] if data["sublevel"] in levels else [])
    try:
        common.save_packages(packages)
    except Exception as error:
        unreal.log_error(f"render_s11: --remove changed the levels but saving failed ({error}): {REOPEN}")
        raise
    report.update({"removed_cameras": len(inside), "deleted_sequences": paths, "checks": checks})


# ---------------------------------------------------------------- render

def performance_settings():
    """The editor's Performance preferences (class default object), loaded by path as in s11_views."""
    settings_class = unreal.load_class(None, PERFORMANCE_SETTINGS)
    if settings_class is None:
        raise RuntimeError(f"could not load {PERFORMANCE_SETTINGS}; nothing was changed")
    settings = unreal.get_default_object(settings_class)
    settings.get_editor_property(THROTTLE)  # fail here, before any change, if the property cannot be read
    return settings


def set_props(target, values):
    """Set each (name, value) and read it back; returns {name: value as read}."""
    got = {}
    for name, value in values:
        target.set_editor_property(name, value)
        read = target.get_editor_property(name)
        ok = abs(float(read) - float(value)) <= VALUE_TOLERANCE if isinstance(value, float) else same(read, value)
        if not ok:
            raise RuntimeError(f"{target.get_class().get_name()}.{name}: set {value}, read back {read}")
        got[name] = read.export_text() if isinstance(read, unreal.StructBase) else str(read)
    return got


def configure_job(queue, data, shot, settings, folder):
    """One Movie Render Queue job for a shot; returns the settings as read back."""
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.set_editor_property("job_name", shot["id"])
    job.set_editor_property("sequence", unreal.SoftObjectPath(object_path(sequence_path(data, shot))))
    job.set_editor_property("map", unreal.SoftObjectPath(object_path(data["map"])))
    if job.is_using_graph_configuration() or job.is_using_basic_configuration():
        raise RuntimeError("a new job is not using the classic settings; nothing was rendered")
    config = job.get_configuration()
    width, height = data["resolution_px"]
    aa_method = unreal.AntiAliasingMethod.AAM_NONE if settings["anti_aliasing"] == "none" else unreal.AntiAliasingMethod.AAM_TSR
    streaming = (unreal.MoviePipelineTextureStreamingMethod.FULLY_LOAD if settings["fully_load_textures"]
                 else unreal.MoviePipelineTextureStreamingMethod.NONE)
    used = {"output": set_props(config.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting), (
        ("output_directory", unreal.DirectoryPath(path=folder.as_posix())), ("file_name_format", FILE_NAME_FORMAT),
        ("output_resolution", unreal.IntPoint(width, height)), ("use_custom_frame_rate", False),
        ("zero_pad_frame_numbers", shots_lib.FRAME_DIGITS), ("override_existing_output", True), ("auto_version", False),
        ("handle_frame_count", 0), ("output_frame_step", 1), ("use_custom_playback_range", False)))}
    used["anti_aliasing"] = set_props(config.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting), (
        ("spatial_sample_count", settings["spatial_samples"]), ("temporal_sample_count", settings["temporal_samples"]),
        ("override_anti_aliasing", True), ("anti_aliasing_method", aa_method),
        ("render_warm_up_count", settings["warm_up_renders"]), ("use_camera_cut_for_warm_up", False),
        ("engine_warm_up_count", settings["warm_up_ticks"]), ("render_warm_up_frames", False)))
    used["game"] = set_props(config.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting), (
        ("cinematic_quality_settings", settings["cinematic_quality"]), ("texture_streaming", streaming),
        ("use_lod_zero", settings["lod_zero"]), ("disable_hlods", True),
        ("use_high_quality_shadows", settings["cinematic_quality"]), ("flush_streaming_managers", True)))
    config.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    config.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    used["all_settings"] = sorted(s.get_class().get_name() for s in config.get_all_settings())
    return job, used


class Render:
    """One --render run: owns the queue and executor until Movie Render Queue says it has finished."""

    def __init__(self, data, preset, shots, folder, subsystem, report):
        self.data, self.preset, self.shots, self.folder, self.subsystem = data, preset, shots, folder, subsystem
        self.report, self.jobs, self.started = report, {}, time.monotonic()
        self.errors, self.done = [], False
        self.performance = performance_settings()
        self.throttle_before = bool(self.performance.get_editor_property(THROTTLE))
        self.queue = unreal.new_object(unreal.MoviePipelineQueue)
        report["jobs"] = {}
        for shot in shots:
            kind_settings = shots_lib.preset_for(data, preset, shot["kind"])
            out = folder / shot["id"]
            job, used = configure_job(self.queue, data, shot, kind_settings, out)
            report["jobs"][shot["id"]] = {"preset": kind_settings, "settings_read_back": used,
                                          "folder": out.relative_to(common.REPO).as_posix(),
                                          "frames": shots_lib.frame_count(shot, data["frame_rate"])}
        self.executor = unreal.MoviePipelinePIEExecutor()
        self.executor.on_individual_job_started_delegate.add_callable(self.job_started)
        self.executor.on_individual_job_work_finished_delegate.add_callable(self.job_finished)
        self.executor.on_executor_errored_delegate.add_callable(self.errored)
        self.executor.on_executor_finished_delegate.add_callable(self.finished)

    def start(self):
        self.performance.set_editor_property(THROTTLE, False)
        try:
            self.subsystem.render_queue_instance_with_executor_instance(self.queue, self.executor)
        except Exception:
            self.performance.set_editor_property(THROTTLE, self.throttle_before)
            raise

    def job_started(self, job):
        self.jobs[str(job.get_editor_property("job_name"))] = {"started": time.monotonic(), "started_at_utc": common.now_utc()}

    def job_finished(self, output):
        """FMoviePipelineOutputData: the finished job and whether it succeeded."""
        job = output.get_editor_property("job")
        name = str(job.get_editor_property("job_name")) if job else "?"
        entry = self.jobs.setdefault(name, {"started": self.started})
        entry.update(finished=time.monotonic(), success=bool(output.get_editor_property("success")))

    def errored(self, executor, pipeline, is_fatal, error_text):
        self.errors.append({"fatal": bool(is_fatal), "text": str(error_text)})

    def finished(self, executor, success):
        self.finish(bool(success))

    def finish(self, success, note=None):
        if self.done:
            return
        self.done = True
        try:
            try:
                self.performance.set_editor_property(THROTTLE, self.throttle_before)
            except Exception as exc:  # report it; the frames still get checked
                self.errors.append({"fatal": False, "text": f"could not put back 'Use Less CPU when in Background': {exc}"})
            self.write_report(success, note)
        finally:
            if self in _running:
                _running.remove(self)

    def write_report(self, success, note):
        fps, size = self.data["frame_rate"], self.data["resolution_px"]
        results, seconds = {}, round(time.monotonic() - self.started, 1)
        for shot in self.shots:
            result = shots_lib.check_frames(self.folder / shot["id"], shot, fps, size)
            timing = self.jobs.get(shot["id"], {})
            if "finished" in timing:
                result["seconds"] = round(timing["finished"] - timing["started"], 1)
                result["seconds_per_frame"] = round(result["seconds"] / result["expected"], 2)
            result["job_succeeded"] = timing.get("success")
            results[shot["id"]] = result
            self.report["jobs"][shot["id"]]["result"] = result
        ok = success and not self.errors and all(r["ok"] and r["job_succeeded"] for r in results.values())
        status = "passed" if ok else "failed"
        self.report.update({"finished_at_utc": common.now_utc(), "seconds": seconds, "executor_success": success,
                            "errors": self.errors, "note": note, "status": status,
                            "throttle_in_background_before": self.throttle_before})
        output = common.write_report("render-s11", f"render-{self.preset}", self.report)
        frames = ", ".join(f"{k} {r['found']}/{r['expected']}" + (f" in {r['seconds']} s" if "seconds" in r else "")
                           for k, r in results.items())
        log = unreal.log if ok else unreal.log_error
        log(f"render_s11 (render {self.preset}): {status}; {frames}; {seconds / 60:.1f} min in all; "
            f"frames in {self.report['folder']}; report {output}")


def clear_stale_renders(subsystem):
    """A run whose Movie Render Queue is no longer rendering never got its finish call (for example the editor
    dropped the executor): finish it now so it cannot block every later run."""
    if subsystem.is_rendering():
        return
    # Movie Render Queue reports rendering only once its Play session is up, so a run younger than that is not stale.
    for run in [r for r in _running if time.monotonic() - getattr(r, "started", 0.0) > STALE_AFTER_S]:
        unreal.log_warning("render_s11: an earlier render never reported back; ending it and checking its frames")
        try:
            run.finish(False, "abandoned: it never reported back, so a later run ended it")
        except Exception as exc:  # an entry from an older version of this script: drop it anyway
            unreal.log_warning(f"render_s11: could not end the earlier render cleanly ({exc})")
        if run in _running:
            _running.remove(run)


def run_render(data, world, persistent, preset, ids, report):
    subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    clear_stale_renders(subsystem)
    if _running or subsystem.is_rendering():
        raise RuntimeError("a render is already going (or started under 3 minutes ago); wait for its report line")
    offset = unreal.SystemLibrary.get_console_variable_float_value(EXPOSURE_CVAR)
    if abs(offset) > 1e-6:
        raise RuntimeError(f"{EXPOSURE_CVAR} is {offset}, which would change the approved exposure: type "
                           f"'{EXPOSURE_CVAR} 0' in the Cmd box, then run this again")
    checks = run_check(data, world, persistent, report)
    if failed(checks):
        raise RuntimeError(f"the cameras or sequences do not match the data: {failed(checks)}; place them again first")
    shots = [shot for shot in data["shots"] if not ids or shot["id"] in ids]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = common.repo_path(f"{data['output_folder']}/{stamp}-{preset}", under="work", must_exist=False)
    folder.mkdir(parents=True, exist_ok=False)
    report.update({"preset": preset, "shots": [s["id"] for s in shots], "folder": folder.relative_to(common.REPO).as_posix(),
                   "started_at_utc": common.now_utc(), "exposure_offset": offset})
    run = Render(data, preset, shots, folder, subsystem, report)
    _running.append(run)
    try:
        run.start()
    except Exception:
        if run in _running:
            _running.remove(run)
        raise
    if run.done:  # Movie Render Queue refused the queue at once; its report line is already in the log
        return
    frames = sum(shots_lib.frame_count(s, data["frame_rate"]) for s in shots)
    unreal.log(f"render_s11: rendering {', '.join(s['id'] for s in shots)} ({frames} frames, preset {preset}) into "
               f"{report['folder']}; a render window opens. Keep part of Unreal visible, do not minimize it, and leave "
               "it alone until the report line appears")


# ---------------------------------------------------------------- main

def require_plugins():
    """Movie Render Queue and Sequencer Scripting (its dependency) are off unless Unreal was started with the switch."""
    missing = [name for name in ("MoviePipelineQueueSubsystem", "MovieSceneSequenceExtensions", "LevelSequence")
               if not hasattr(unreal, name)]
    if missing:
        raise RuntimeError(f"{missing} are not loaded: quit Unreal and start it again with -EnablePlugins=MovieRenderPipeline "
                           "(docs/LIGHTING.md, Stills and clip); nothing was changed")


def main():
    require_plugins()
    parser = argparse.ArgumentParser(prog="render_s11.py")
    parser.add_argument("--data", default="unreal/cinematics/s11_renders.json")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--check", action="store_true", help="compare Unreal with the data; changes nothing")
    mode_group.add_argument("--remove", action="store_true", help="take away the cameras and sequences")
    mode_group.add_argument("--render", choices=("draft", "final"), help="render the shots with this preset")
    parser.add_argument("--shots", nargs="+", help="with --render: only these shot ids")
    args = parser.parse_args(sys.argv[1:])
    data = shots_lib.load(common.repo_path(args.data, ".json", "unreal"))
    problems = shots_lib.validate(data)
    if problems:
        raise RuntimeError(f"{args.data} has problems: {problems}; nothing was changed")
    known = {shot["id"] for shot in data["shots"]}
    if args.shots and (not args.render or set(args.shots) - known):
        raise RuntimeError(f"--shots goes with --render and takes shot ids from {sorted(known)}")
    if editor_sub.get_game_world():  # checked first: the editor-world lookup itself refuses to run during Play
        raise RuntimeError("Play is running: stop it, then run this again")
    persistent, world = data["map"], common.editor_world()
    if common.package_name(world) != persistent:
        raise RuntimeError(f"open {persistent} first; the editor has {common.package_name(world)} open")
    mode = "check" if args.check else "remove" if args.remove else "render" if args.render else "place"
    if mode != "check":
        common.refuse_unsaved_levels()
    _, elsewhere = placed_actors(data)
    if elsewhere and mode in ("place", "remove"):
        raise RuntimeError(f"render-labelled actors outside {data['sublevel']}: "
                           f"{[a.get_actor_label() for a in elsewhere][:10]}; move or delete them first")
    report = {"run_at_utc": common.now_utc(), "mode": mode, "data_file": args.data, "sublevel": data["sublevel"],
              "persistent_level": persistent, "engine_version": unreal.SystemLibrary.get_engine_version()}
    if mode == "render":
        run_render(data, world, persistent, args.render, args.shots, report)
        return  # the report is written when Movie Render Queue finishes
    if mode == "place":
        run_place(data, world, persistent, report)
    if mode == "remove":
        run_remove(data, world, persistent, report)
        status = "passed"  # run_remove raises on any failed check
    else:
        status = "failed" if failed(run_check(data, world, persistent, report)) else "passed"
    report["status"] = status
    output = common.write_report("render-s11", mode, report)
    passed = len(report["checks"]) - len(failed(report["checks"]))
    log = unreal.log if status == "passed" else unreal.log_error
    log(f"render_s11 ({mode}): {status}; {passed}/{len(report['checks'])} checks; report {output}")
    if status != "passed":
        raise RuntimeError(f"render_s11: failed checks {failed(report['checks'])}; report {output}")


main()
