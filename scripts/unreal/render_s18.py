"""Place the S18 film's cameras and render its storyboard (plan S18 step 3, D061, D062), its draft and final frames and
its stills (S19 step 3, D065) with Movie Render Queue. Run
inside the Unreal Editor with L_House open (Output Log, Cmd box), Unreal started with -EnablePlugins=MovieRenderPipeline
(it brings Movie Render Queue and Sequencer Scripting, both off in the project otherwise):

    py "<repo>/scripts/unreal/render_s18.py"                          place or replace the cameras and level sequences
    py "<repo>/scripts/unreal/render_s18.py" --check                  compare what is in Unreal with the data
    py "<repo>/scripts/unreal/render_s18.py" --render storyboard [--shots s01-aerial s02-front]
    py "<repo>/scripts/unreal/render_s18.py" --render draft|final|stills [--shots ...]
    py "<repo>/scripts/unreal/render_s18.py" --remove                 take away the cameras and level sequences

From unreal/cinematics/s18_shots.json, checked by scripts/cinematic_shots.py (tested offline) before anything changes.
The S11 route (scripts/unreal/render_s11.py), with the film's differences:
1. Placing puts one cine camera per shot in the always-loaded sub-level L_House_Cinematics, labelled "Film <shot id>"
   in the outliner folder "Film" (S11's "Render" cameras there are left alone), and a level sequence per shot in
   /Game/House/Cinematics/S18 at 30 fps: the camera, a camera cut over the playback range and a transform track with
   two keys. A "linear" shot's keys are linear, so the camera moves at one speed and is moving at every cut (D062);
   the "ease-out" shot's keys are cubic with user tangents 2 x change / key span and 0 (stored per tick of the
   sequence's tick resolution), which is 1 - (1 - t)^2, as the offline check samples. Everything is read back; only
   when all checks pass are the sub-level, L_House and the sequences saved. On a failure nothing is saved.
2. --check compares the cameras, sequences and saved state with the data, and that the lighting is the film's look
   (golden hour; one look for every shot).
3. --render <route> runs --check first, then renders in a separate queue (the Movie Render Queue window's queue is not
   touched). The routes (cinematic_shots.RENDER_ROUTES, where the job lists are tested offline):
   - storyboard: each shot's first and last frame as two one-frame jobs (each with its own warm-up; an eased shot's
     middle frame too, where the curve shows) at the storyboard size (960 x 540), with the storyboard preset;
   - draft and final: one job per shot over the sequence's playback range, every frame at 1920 x 1080, with the
     draft preset (one TSR pass) or the final one (16 passes across the shutter), files <shot>.0000.png onward;
   - stills: one one-frame job at the middle frame of each shot on the stills list, with the final still settings.
   It refuses to start if the frames might not fit on the disk (their raw size and 5 GB to spare). Before it
   starts, the 1 m scale cube is hidden in memory (not saved; it comes back when the level reopens, and the script puts
   each part back as it was when the render ends). Frames go to work/s18-renders/<UTC>-<route>/<shot>/<job>.NNNN.png
   (<job> is the shot id for a whole shot, or <shot>-first, -mid, -last or -still for a one-frame job, whose number is
   Movie Render Queue's and is recorded, not assumed). Afterwards every frame is checked (all of them, no gaps, PNG
   header, size, 8-bit) and work/render-s18-render-<route>-<UTC>.json records the settings, each job's time and seconds
   a frame, and the results. Keep part of Unreal's windows visible and leave it alone until the report
   line appears. If a render never reports back (Play closed by hand), the cube stays hidden and "Use Less CPU when in
   Background" stays off until the next --render (it ends the stale run and puts both back) or until L_House is
   closed without saving and opened again.
4. --remove deletes the film's cameras and sequences and saves; the sub-level stays.

It never touches the house's imported actors, the staging, the lighting or S11's cameras. Afterwards verify_house.py
needs --allow "Staging" "Lighting" "Render" "Site" "Plants" "Film".
"""

import argparse
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import shutil
import sys
import time

import unreal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # cinematic_shots imports its siblings by name
LOCATION_TOLERANCE_CM = 0.05
ANGLE_TOLERANCE_DEG = 1e-3
VALUE_TOLERANCE = 1e-3
TANGENT_TOLERANCE = 1e-5  # relative: per-tick tangents are small numbers (about 1e-2 to 1e-6)
EVALUATE_TOLERANCE = 0.5  # cm or degrees, an eased shot's camera at its middle frame (a wrong curve is metres out)
FOV_TOLERANCE_DEG = 0.05
STALE_AFTER_S = 180.0
LOOK_TAG = "lighting_look="  # set on the sun by lighting_place.py
EXPOSURE_CVAR = "r.ExposureOffset"
FILE_NAME_FORMAT = "{job_name}.{frame_number}"
PERFORMANCE_SETTINGS = "/Script/UnrealEd.EditorPerformanceSettings"
THROTTLE = "bThrottleCPUWhenNotForeground"
TRANSFORM_CHANNELS = (("Location.X", "location", 0), ("Location.Y", "location", 1), ("Location.Z", "location", 2),
                      ("Rotation.X", "rotation", 2), ("Rotation.Y", "rotation", 0), ("Rotation.Z", "rotation", 1))
REOPEN = ("close L_House and choose Don't Save (for the sequences too), open it again, then run render_s18.py --check "
          "(or place again) to see where it stands")
assets_lib = unreal.EditorAssetLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Unreal executes this file afresh for each Cmd entry. Keep the guard across invocations.
_running = getattr(unreal, "_modelo_render_s18_active", [])
unreal._modelo_render_s18_active = _running


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")
shots_lib = load("render_shots", HERE.parent / "render_shots.py")
film = load("cinematic_shots", HERE.parent / "cinematic_shots.py")


def vec(values):
    return unreal.Vector(*[float(v) for v in values])


def rotator(rotation):
    pitch, yaw, roll = (float(v) for v in rotation)
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def sequence_path(data, shot):
    return f"{data['content']}/{shot['sequence']}"


def object_path(package):
    return f"{package}.{package.rsplit('/', 1)[-1]}"


def film_look(data):
    looks = {shot["look"] for shot in data["shots"]}
    if len(looks) != 1:
        raise RuntimeError(f"the film's shots use {sorted(looks)}; a render needs one look (D062)")
    return looks.pop()


# ---------------------------------------------------------------- checks

def check(checks, name, ok, expected, actual):
    checks.append({"name": name, "status": "passed" if ok else "failed", "expected": expected, "actual": actual})


def failed(checks):
    """Names of failed checks; a "skipped" check (one this Unreal could not run) does not block."""
    return [c["name"] for c in checks if c["status"] == "failed"]


def near(a, b, tolerance):
    return all(abs(float(x) - float(y)) <= tolerance for x, y in zip(a, b))


def angle_gap(a, b):
    return abs((float(a) - float(b) + 180.0) % 360.0 - 180.0)


def xyz(vector):
    return [round(vector.x, 4), round(vector.y, 4), round(vector.z, 4)]


def same(got, want):
    """Equal by value; structs compare by exported text (see render_s11.same)."""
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
        streaming = unreal.EditorLevelUtils.add_level_to_world(world, path, unreal.LevelStreamingAlwaysLoaded)
    else:
        streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, path, False)
    level = streaming.get_loaded_level() if streaming else None
    if not level:
        raise RuntimeError(f"could not create or add the sub-level {path}")
    unreal.EditorLevelUtils.make_level_current(streaming)
    return level, True


def placed_actors(data):
    """Actors whose label starts with the film's prefix: (in the cinematics sub-level, anywhere else)."""
    found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(data["label_prefix"])]
    inside = [a for a in found if common.package_name(a) == data["sublevel"]]
    return inside, [a for a in found if a not in inside]


def by_label(data, actors):
    return {a.get_actor_label()[len(data["label_prefix"]):]: a for a in actors}


def camera_values(data, shot):
    """The cine camera's settings: the film keeps focus off (f/8, everything sharp; D061)."""
    return {"sensor_width": float(data["filmback_mm"][0]), "sensor_height": float(data["filmback_mm"][1]),
            "current_focal_length": float(shot["focal_length_mm"]), "current_aperture": float(shot["aperture_f"]),
            "exposure_method": unreal.CameraExposureMethod.DO_NOT_OVERRIDE,
            "focus_method": unreal.CameraFocusMethod.DISABLE}


def place_camera(data, shot, new):
    pose = shot["start"]
    label = data["label_prefix"] + shot["id"]
    actor = actors_sub.spawn_actor_from_class(unreal.CineCameraActor, vec(pose["location_cm"]),
                                              rotator(shots_lib.pose_rotation(pose)))
    if actor is None:
        raise RuntimeError(f"could not place {label}")
    new[shot["id"]] = actor
    actor.set_actor_label(label)
    actor.set_folder_path(data["outliner_folder"])
    camera = actor.get_cine_camera_component()
    want = camera_values(data, shot)
    filmback = camera.get_editor_property("filmback")
    filmback.set_editor_property("sensor_width", want["sensor_width"])
    filmback.set_editor_property("sensor_height", want["sensor_height"])
    camera.set_editor_property("filmback", filmback)
    for name in ("current_focal_length", "current_aperture", "exposure_method"):
        camera.set_editor_property(name, want[name])
    focus = camera.get_editor_property("focus_settings")
    focus.set_editor_property("focus_method", want["focus_method"])
    camera.set_editor_property("focus_settings", focus)
    return actor


def check_camera(checks, data, shot, actor):
    label = f"{shot['id']} camera"
    pose = shot["start"]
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
    check_value(checks, f"{label}: focus off", values["focus_method"], focus.get_editor_property("focus_method"))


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


def ticks_per_second(sequence):
    rate = sequence.get_tick_resolution()
    return rate.numerator / rate.denominator


def pose_value(pose, part, index):
    return pose["location_cm"][index] if part == "location" else shots_lib.pose_rotation(pose)[index]


def wanted_keys(shot, fps, part, index, ticks):
    """[(frame, value, interpolation, arrive tangent, leave tangent)] for one channel; tangents per tick, None for
    linear keys (their tangents are not used)."""
    first, last = shots_lib.key_frames(shot, fps)
    a, b = pose_value(shot["start"], part, index), pose_value(shot["end"], part, index)
    leave, arrive = film.key_tangents(a, b, film.key_span_seconds(shot, fps), shot["easing"])
    if leave is None:
        mode = unreal.RichCurveInterpMode.RCIM_LINEAR
        return [(first, a, mode, None, None), (last, b, mode, None, None)]
    mode = unreal.RichCurveInterpMode.RCIM_CUBIC
    leave, arrive = film.per_tick(leave, ticks), film.per_tick(arrive, ticks)
    return [(first, a, mode, leave, leave), (last, b, mode, arrive, arrive)]


def transform_track(binding, sequence, shot, frames, fps):
    section = binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
    section.set_range(0, frames)
    ticks = ticks_per_second(sequence)
    for name, part, index in TRANSFORM_CHANNELS:
        channel = section.get_channel(name)
        for frame, value, mode, arrive, leave in wanted_keys(shot, fps, part, index, ticks):
            key = channel.add_key(unreal.FrameNumber(frame), float(value))
            key.set_interpolation_mode(mode)
            if mode == unreal.RichCurveInterpMode.RCIM_CUBIC:
                key.set_tangent_mode(unreal.RichCurveTangentMode.RCTM_USER)
                key.set_arrive_tangent(float(arrive))
                key.set_leave_tangent(float(leave))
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
    transform_track(binding, sequence, shot, frames, fps)
    return sequence


def tangent_ok(got, want):
    return want is None or abs(got - want) <= TANGENT_TOLERANCE * abs(want) + 1e-12


def check_middle(checks, label, name, channel, sequence, shot, fps, part, index):
    """An eased shot: what Unreal evaluates at the middle frame against the planned curve (the keys alone cannot show
    a wrong tangent unit). Skipped, not failed, if this Unreal's channel cannot evaluate from Python."""
    first, last = shots_lib.key_frames(shot, fps)
    middle = (first + last) // 2
    location, rotation = film.pose_at(shot, middle, fps)
    want = location[index] if part == "location" else rotation[index]
    try:
        # The sequence's own range maker: a SequencerScriptingRange built in Python keeps its default internal rate
        # (60000/s, not settable from Python), so frame 119 would be read as 119/60000 s, the start of the shot.
        span = sequence.make_range(middle, 1)
        got = float(list(channel.evaluate_keys(span, sequence.get_display_rate()))[0])
    except Exception as error:
        checks.append({"name": f"{label}: {name} at frame {middle}", "status": "skipped", "expected": round(want, 3),
                       "actual": f"could not evaluate here ({error}); the -mid storyboard frame shows it"})
        return
    check(checks, f"{label}: {name} at frame {middle}", abs(got - want) <= EVALUATE_TOLERANCE, round(want, 3),
          round(got, 3))


def check_keys(checks, label, section, sequence, shot, fps):
    ticks = ticks_per_second(sequence)
    for name, part, index in TRANSFORM_CHANNELS:
        want = wanted_keys(shot, fps, part, index, ticks)
        keys = section.get_channel(name).get_keys()
        got = [(k.get_time().frame_number.value, round(k.get_value(), 4)) for k in keys]
        values = [(frame, round(value, 4)) for frame, value, *_ in want]
        ok = len(got) == 2 and all(fg == fw and abs(vg - vw) <= VALUE_TOLERANCE
                                   for (fg, vg), (fw, vw) in zip(got, values))
        check(checks, f"{label}: {name} keys", ok, values, got)
        if len(keys) != 2:
            continue
        shape = all(k.get_interpolation_mode() == w[2]
                    and (w[2] != unreal.RichCurveInterpMode.RCIM_CUBIC
                         or (k.get_tangent_mode() == unreal.RichCurveTangentMode.RCTM_USER
                             and tangent_ok(k.get_arrive_tangent(), w[3]) and tangent_ok(k.get_leave_tangent(), w[4])))
                    for k, w in zip(keys, want))
        check(checks, f"{label}: {name} {shot['easing']}", shape, [str(w[2]) for w in want],
              [str(k.get_interpolation_mode()) for k in keys])
        if shot["easing"] != "linear":
            check_middle(checks, label, name, section.get_channel(name), sequence, shot, fps, part, index)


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
        check(checks, f"{label}: camera cut uses the camera", same(got, want) and want.export_text() != empty,
              want.export_text(), got.export_text())
    tracks = bindings[0].find_tracks_by_type(unreal.MovieScene3DTransformTrack)
    check(checks, f"{label}: one transform track", len(tracks) == 1, 1, len(tracks))
    if len(tracks) == 1:
        moves = tracks[0].get_sections()
        ok = len(moves) == 1 and (moves[0].get_start_frame(), moves[0].get_end_frame()) == (0, frames)
        check(checks, f"{label}: one transform section over the playback range", ok, [0, frames],
              [(s.get_start_frame(), s.get_end_frame()) for s in moves])
        if ok:
            check_keys(checks, label, moves[0], sequence, shot, fps)


# ---------------------------------------------------------------- whole-state checks

def lighting_look(data):
    """The look tag on the lighting's sun, or None."""
    suns = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label() == data["sun_label"]]
    tags = [str(t) for sun in suns for t in sun.get_editor_property("tags") if str(t).startswith(LOOK_TAG)]
    return tags[0][len(LOOK_TAG):] if len(suns) == 1 and len(tags) == 1 else None


def unexpected_assets(data):
    want = {object_path(sequence_path(data, shot)) for shot in data["shots"]}
    found = assets_lib.list_assets(data["content"], recursive=True, include_folder=False) \
        if assets_lib.does_directory_exist(data["content"]) else []
    return sorted(str(p) for p in found if str(p) not in want)


def check_all(data, world):
    checks = []
    inside, elsewhere = placed_actors(data)
    actors = by_label(data, inside)
    expected = {shot["id"] for shot in data["shots"]}
    check(checks, "cameras: exactly the expected set", set(actors) == expected and len(actors) == len(inside),
          sorted(expected), sorted(a.get_actor_label() for a in inside))
    check(checks, "no film actors outside the sub-level", not elsewhere, [], [a.get_actor_label() for a in elsewhere])
    check(checks, "no other assets in the content folder", not unexpected_assets(data), [], unexpected_assets(data))
    look, want = lighting_look(data), film_look(data)
    check(checks, f"lighting: the {want} look is placed", look == want, want, look)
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
        unreal.log_error(f"render_s18: placing failed ({error}); nothing was saved: {REOPEN}")
        raise
    try:
        common.save_packages([level.get_outermost(), world.get_outermost()] + [s.get_outermost() for s in sequences])
    except Exception as error:
        unreal.log_error(f"render_s18: everything was placed and checked, but saving failed ({error}): {REOPEN}")
        raise
    if not levels_sub.set_current_level_by_name(persistent.rsplit("/", 1)[-1]):
        unreal.log_error(f"render_s18: saved, but could not make {persistent} the current level again: in the Levels "
                         "panel, double-click L_House before running other scripts")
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
        unreal.log_error(f"render_s18: --remove stopped part-way ({error}); the levels are not saved: {REOPEN}")
        raise
    checks = []
    left, _ = placed_actors(data)
    check(checks, "film cameras removed", not left, [], [a.get_actor_label() for a in left])
    still = [p for p in paths if assets_lib.does_asset_exist(p)]
    check(checks, "sequences deleted", not still, [], still)
    if failed(checks):
        raise RuntimeError(f"--remove did not take: {failed(checks)}; the levels are not saved: {REOPEN}")
    packages = [world.get_outermost()] + ([levels[data["sublevel"]].get_outermost()] if data["sublevel"] in levels else [])
    try:
        common.save_packages(packages)
    except Exception as error:
        unreal.log_error(f"render_s18: --remove changed the levels but saving failed ({error}): {REOPEN}")
        raise
    report.update({"removed_cameras": len(inside), "deleted_sequences": paths, "checks": checks})


# ---------------------------------------------------------------- the scale cube

def scale_cube_components(data):
    """The 1 m scale cube's mesh components: exactly one actor with its label, or an error."""
    found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label() == data["scale_cube"]]
    if len(found) != 1:
        raise RuntimeError(f"expected one actor labelled {data['scale_cube']}, found {len(found)}; nothing was rendered")
    components = list(found[0].get_components_by_class(unreal.StaticMeshComponent))
    if not components:
        raise RuntimeError(f"{data['scale_cube']} has no mesh component; nothing was rendered")
    return found[0], components


def set_cube_visible(components, visible):
    """Set every component to `visible` (a bool) or each to its own value (a list, as read before hiding)."""
    wanted = visible if isinstance(visible, list) else [visible] * len(components)
    for component, value in zip(components, wanted):
        component.set_visibility(value, False)
    return [component.is_visible() for component in components] == wanted


# ---------------------------------------------------------------- render

def performance_settings():
    settings_class = unreal.load_class(None, PERFORMANCE_SETTINGS)
    if settings_class is None:
        raise RuntimeError(f"could not load {PERFORMANCE_SETTINGS}; nothing was changed")
    settings = unreal.get_default_object(settings_class)
    settings.get_editor_property(THROTTLE)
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


def configure_job(queue, data, shot, spec, size, folder):
    """One Movie Render Queue job from cinematic_shots.render_jobs: a whole shot over the sequence's playback range
    (spec["range"] None) or the frames [first, end) of a custom range; returns the job and its settings as read back."""
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.set_editor_property("job_name", spec["name"])
    job.set_editor_property("sequence", unreal.SoftObjectPath(object_path(sequence_path(data, shot))))
    job.set_editor_property("map", unreal.SoftObjectPath(object_path(data["map"])))
    if job.is_using_graph_configuration() or job.is_using_basic_configuration():
        raise RuntimeError("a new job is not using the classic settings; nothing was rendered")
    config = job.get_configuration()
    settings = spec["settings"]
    if spec["range"] is None:
        frame_range = (("use_custom_playback_range", False),)
    else:
        frame_range = (("use_custom_playback_range", True), ("custom_start_frame", spec["range"][0]),
                       ("custom_end_frame", spec["range"][1]))
    aa_method = unreal.AntiAliasingMethod.AAM_NONE if settings["anti_aliasing"] == "none" else unreal.AntiAliasingMethod.AAM_TSR
    streaming = (unreal.MoviePipelineTextureStreamingMethod.FULLY_LOAD if settings["fully_load_textures"]
                 else unreal.MoviePipelineTextureStreamingMethod.NONE)
    used = {"output": set_props(config.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting), (
        ("output_directory", unreal.DirectoryPath(path=folder.as_posix())), ("file_name_format", FILE_NAME_FORMAT),
        ("output_resolution", unreal.IntPoint(*size)), ("use_custom_frame_rate", False),
        ("zero_pad_frame_numbers", shots_lib.FRAME_DIGITS), ("override_existing_output", True), ("auto_version", False),
        ("handle_frame_count", 0), ("output_frame_step", 1)) + frame_range)}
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
    """One --render run: owns the queue, the executor and the hidden cube until Movie Render Queue has finished."""

    def __init__(self, data, route, shots, folder, subsystem, report, cube, cube_before):
        self.data, self.route, self.shots, self.folder, self.subsystem = data, route, shots, folder, subsystem
        self.report, self.jobs, self.started = report, {}, time.monotonic()
        self.errors, self.done, self.cube, self.cube_before = [], False, cube, cube_before
        self.performance = performance_settings()
        self.throttle_before = bool(self.performance.get_editor_property(THROTTLE))
        self.queue = unreal.new_object(unreal.MoviePipelineQueue)
        self.specs = film.render_jobs(data, route, shots)
        size, by_id = film.render_size(data, route), {shot["id"]: shot for shot in shots}
        report["jobs"] = {}
        for spec in self.specs:
            shot = by_id[spec["shot"]]
            out = folder / shot["id"]
            _, used = configure_job(self.queue, data, shot, spec, size, out)
            report["jobs"][spec["name"]] = {"shot": shot["id"], "range": spec["range"], "kind": spec["kind"],
                                            "frames": film.job_frames(spec, shot, data["frame_rate"]),
                                            "preset": spec["settings"], "settings_read_back": used,
                                            "folder": out.relative_to(common.REPO).as_posix()}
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
            self.restore()
            raise

    def restore(self):
        """Put back what the render changed in memory: the background throttle and the cube's visibility."""
        try:
            self.performance.set_editor_property(THROTTLE, self.throttle_before)
        except Exception as exc:
            self.errors.append({"fatal": False, "text": f"could not put back 'Use Less CPU when in Background': {exc}"})
        try:
            if not set_cube_visible(self.cube, self.cube_before):
                self.errors.append({"fatal": False, "text": "the scale cube did not show again; reopen L_House"})
        except Exception as exc:
            self.errors.append({"fatal": False, "text": f"could not show the scale cube again ({exc}); reopen L_House"})

    def job_started(self, job):
        self.jobs[str(job.get_editor_property("job_name"))] = {"started": time.monotonic()}

    def job_finished(self, output):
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
            self.restore()
            self.write_report(success, note)
        finally:
            if self in _running:
                _running.remove(self)

    def write_report(self, success, note):
        results, seconds = {}, round(time.monotonic() - self.started, 1)
        for shot in self.shots:
            result = film.check_render_frames(self.folder / shot["id"], self.data, self.route, shot)
            specs = [spec for spec in self.specs if spec["shot"] == shot["id"]]
            timings = [self.jobs.get(spec["name"], {}) for spec in specs]
            result["job_seconds"] = [round(t["finished"] - t["started"], 1) if "finished" in t else None for t in timings]
            frames = sum(film.job_frames(spec, shot, self.data["frame_rate"]) for spec in specs)
            if all(s is not None for s in result["job_seconds"]):
                result["seconds_per_frame"] = round(sum(result["job_seconds"]) / frames, 2)  # each job's warm-up included
            result["jobs_succeeded"] = all(t.get("success") for t in timings)
            results[shot["id"]] = result
        self.report["results"] = results
        ok = success and not self.errors and all(r["ok"] and r["jobs_succeeded"] for r in results.values())
        status = "passed" if ok else "failed"
        self.report.update({"finished_at_utc": common.now_utc(), "seconds": seconds, "executor_success": success,
                            "errors": self.errors, "note": note, "status": status,
                            "throttle_in_background_before": self.throttle_before})
        output = common.write_report("render-s18", f"render-{self.route}", self.report)
        frames = sum(r["found"] for r in results.values())
        expected = sum(r["expected"] for r in results.values())
        log = unreal.log if ok else unreal.log_error
        log(f"render_s18 (render {self.route}): {status}; {frames}/{expected} frames; {seconds / 60:.1f} min in all; "
            f"frames in {self.report['folder']}; report {output}")


def clear_stale_renders(subsystem):
    if subsystem.is_rendering():
        return
    for run in [r for r in _running if time.monotonic() - getattr(r, "started", 0.0) > STALE_AFTER_S]:
        unreal.log_warning("render_s18: an earlier render never reported back; ending it and checking its frames")
        try:
            run.finish(False, "abandoned: it never reported back, so a later run ended it")
        except Exception as exc:
            unreal.log_warning(f"render_s18: could not end the earlier render cleanly ({exc})")
        if run in _running:
            _running.remove(run)


def run_render(data, world, persistent, route, ids, report):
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
        raise RuntimeError(f"the cameras, sequences or look do not match the data: {failed(checks)}; place them "
                           "again (or place the look) first")
    cube_actor, cube = scale_cube_components(data)
    shots = film.route_shots(data, route, ids)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = common.repo_path(f"{data['output_folder']}/{stamp}-{route}", under="work", must_exist=False)
    needed = film.render_bytes_bound(data, route, shots) + film.DISK_MARGIN_BYTES
    free = shutil.disk_usage(common.REPO).free  # work/ is on the repository's disk
    if free < needed:
        raise RuntimeError(f"the frames' raw size and 5 GB to spare come to {needed / 1024 ** 3:.1f} GB and the disk has "
                           f"{free / 1024 ** 3:.1f} GB free (PNGs usually take about a quarter of the raw size, but "
                           "this is the safe bound); make room first; nothing was rendered")
    folder.mkdir(parents=True, exist_ok=False)  # an empty folder is left if the render cannot start: harmless
    spec = film.RENDER_ROUTES[route]
    report.update({"route": route, "preset": spec["preset"], "what": spec["what"], "look": film_look(data),
                   "shots": [s["id"] for s in shots], "size_px": film.render_size(data, route),
                   "folder": folder.relative_to(common.REPO).as_posix(), "started_at_utc": common.now_utc(),
                   "exposure_offset": offset, "scale_cube_hidden": cube_actor.get_actor_label(),
                   "disk_free_bytes_before": free, "disk_bound_bytes": needed})
    cube_before = [component.is_visible() for component in cube]
    try:
        if not set_cube_visible(cube, False):
            raise RuntimeError("could not hide the scale cube; nothing was rendered")
        run = Render(data, route, shots, folder, subsystem, report, cube, cube_before)
    except Exception:
        set_cube_visible(cube, cube_before)
        raise
    _running.append(run)
    try:
        run.start()
    except Exception:
        if run in _running:
            _running.remove(run)
        raise
    if run.done:
        return
    frames = sum(job["frames"] for job in report["jobs"].values())
    unreal.log(f"render_s18: rendering {spec['what']}: {len(shots)} shots, {len(run.specs)} jobs, {frames} frames "
               f"(preset {spec['preset']}, look {report['look']}) into {report['folder']}; a render window opens. "
               "Keep part of Unreal visible, do not minimize it, and leave it alone until the report line appears")


# ---------------------------------------------------------------- main

def require_plugins():
    missing = [name for name in ("MoviePipelineQueueSubsystem", "MovieSceneSequenceExtensions", "LevelSequence")
               if not hasattr(unreal, name)]
    if missing:
        raise RuntimeError(f"{missing} are not loaded: quit Unreal and start it again with -EnablePlugins=MovieRenderPipeline "
                           "(docs/LIGHTING.md, Stills and clip); nothing was changed")


def main():
    require_plugins()
    parser = argparse.ArgumentParser(prog="render_s18.py")
    parser.add_argument("--data", default="unreal/cinematics/s18_shots.json")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--check", action="store_true", help="compare Unreal with the data; changes nothing")
    mode_group.add_argument("--remove", action="store_true", help="take away the film's cameras and sequences")
    mode_group.add_argument("--render", choices=sorted(film.RENDER_ROUTES), help="render a route's frames")
    parser.add_argument("--shots", nargs="+", help="with --render: only these shot ids")
    args = parser.parse_args(sys.argv[1:])
    data = film.load(common.repo_path(args.data, ".json", "unreal"))
    problems = film.validate(data, film.lighting(data)["looks"])
    if problems:
        raise RuntimeError(f"{args.data} has problems: {problems}; nothing was changed")
    if args.shots and not args.render:
        raise RuntimeError("--shots goes with --render")
    if args.render:
        try:
            film.route_shots(data, args.render, args.shots)
        except ValueError as error:
            raise RuntimeError(f"{error}; nothing was changed") from None
    if editor_sub.get_game_world():
        raise RuntimeError("Play is running: stop it, then run this again")
    persistent, world = data["map"], common.editor_world()
    if common.package_name(world) != persistent:
        raise RuntimeError(f"open {persistent} first; the editor has {common.package_name(world)} open")
    mode = "check" if args.check else "remove" if args.remove else "render" if args.render else "place"
    if mode != "check":
        common.refuse_unsaved_levels()
    _, elsewhere = placed_actors(data)
    if elsewhere and mode in ("place", "remove"):
        raise RuntimeError(f"film-labelled actors outside {data['sublevel']}: "
                           f"{[a.get_actor_label() for a in elsewhere][:10]}; move or delete them first")
    report = {"run_at_utc": common.now_utc(), "mode": mode, "data_file": args.data, "sublevel": data["sublevel"],
              "persistent_level": persistent, "engine_version": unreal.SystemLibrary.get_engine_version()}
    if mode == "render":
        run_render(data, world, persistent, args.render, args.shots, report)
        return
    if mode == "place":
        run_place(data, world, persistent, report)
    if mode == "remove":
        run_remove(data, world, persistent, report)
        status = "passed"
    else:
        status = "failed" if failed(run_check(data, world, persistent, report)) else "passed"
    report["status"] = status
    output = common.write_report("render-s18", mode, report)
    passed = sum(c["status"] == "passed" for c in report["checks"])
    skipped = sum(c["status"] == "skipped" for c in report["checks"])
    log = unreal.log if status == "passed" else unreal.log_error
    log(f"render_s18 ({mode}): {status}; {passed}/{len(report['checks'])} checks passed"
        f"{f', {skipped} could not run here (see the report)' if skipped else ''}; report {output}")
    if status != "passed":
        raise RuntimeError(f"render_s18: failed checks {failed(report['checks'])}; report {output}")


main()
