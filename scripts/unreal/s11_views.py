"""Take plan S11's inspection pictures of the living, dining and kitchen (step 1; backlog IMPORT-002). Run inside the
Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/s11_views.py" [--spots s11] [--modes lit normal] [--size 1920 1080] [--warmup 5]
                                            [--first-warmup 10] [--exposure-offsets 1 0 -1]

For the S11 step 3 floor check, use --floor-test alone. This captures kitchen-wide in Lit and Base Color at the
current r.Nanite value, then with r.Nanite temporarily zero if it was enabled. The report includes both actors'
world bounds, materials and mesh settings. With --floor-local-test instead, five Lit frames compare fallback on
the tile, slab and both between two controls. This requires both actors visible, no local override and clean maps. The original console value is restored before the report is written.

If another level is open and has no unsaved changes, L_House is opened first and stays open. For each spot in
unreal/lookdev/views.json ("spots" -> "s11") the level viewport camera moves there and the editor takes one screenshot
(HighResShot) per mode: "lit", the normal lit view, and "normal", Buffer Visualization -> World Normal, the view
IMPORT-002 asks for. After each move it waits --warmup seconds so Lumen, auto exposure and texture streaming settle;
the first spot waits --first-warmup seconds, for the level's streaming and shaders (if the first lit picture still
shows grey materials, run it again). Pictures go to work/s11-views-<UTC>/<id>-<mode>.png and a report to
work/s11-views-<spots>-<UTC>.json; work/ is not in Git, so copy what is kept into evidence/.

With --exposure-offsets (S11 step 5), each spot is taken once per offset, in EV stops added to the level's exposure
through the console variable r.ExposureOffset (SceneView.cpp: added to the post-process exposure bias), so one run
gives a brightness bracket: +1 is one stop brighter (EV100 one lower), -1 one stop darker. The pictures are named
<id>-lit-exp<offset>.png, and the variable's own value is put back afterwards. It takes Lit pictures only (the buffer
views ignore exposure) and needs a manual exposure in the level (lighting_place.py), because auto exposure would still
be adapting between offsets.

Nothing in the levels is changed or saved. Needs the editor's default single viewport with Realtime on (the default;
the script does not switch it: EditorSetViewportRealtime raises an ensure when there is no override to clear). The
engine's view-mode calls set every pane of the level editor, so in a four-pane layout every pane comes back in the
perspective pane's mode. For the run the viewport shows game view (no editor icons), and the editor preference "Use Less
CPU when in Background" (bThrottleCPUWhenNotForeground) is turned off in memory, because with it on the editor stops
all viewport drawing whenever it is not the front app (EditorEngine.cpp), so no picture is taken. Unreal may then sit
behind other windows, but keep part of its window visible and do not minimize it: macOS may stop drawing a window that
is fully covered. Afterwards the camera, view mode, game view and that preference are put back
(the preference is never saved to the config file); a Buffer Visualization view other than World Normal comes back as
Lit, because Python cannot read which buffer was shown.
"""

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import re
import sys
import time

import unreal

HOUSE_LEVEL = "/Game/House/Maps/L_House"
MODES = {"lit": None, "normal": "WorldNormal", "basecolor": "BaseColor"}  # None: the Lit view mode; otherwise a Buffer Visualization name
VIEW_MODES = ("VMI_LIT", "VMI_VISUALIZE_BUFFER", "VMI_UNKNOWN")  # unreal.ViewModeIndex members the script uses
SPOT_ID = re.compile(r"^[a-z0-9-]+$")
MODE_SWITCH_S = 1.5  # same spot, another mode: only the view mode changes
SAVE_STABLE_S = 0.5  # the picture's size must stay the same this long: it is written on a worker thread
SAVE_TIMEOUT_S = 20.0
STALE_MARGIN_S = 60.0  # past its longest possible length, a run counts as stranded (see clear_stale_runs)
EXPOSURE_CVAR = "r.ExposureOffset"
EXPOSURE_RANGE = 5.0  # stops either way
PERFORMANCE_SETTINGS = "/Script/UnrealEd.EditorPerformanceSettings"
THROTTLE = "bThrottleCPUWhenNotForeground"  # C++ name: the class is not exposed to Python by name (as in lookdev_fps)
editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
# Unreal executes this file afresh for each Cmd entry. Keep the guard across invocations.
_running = getattr(unreal, "_modelo_s11_active_views", [])
unreal._modelo_s11_active_views = _running


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def transform(spot):
    pitch, yaw, roll = spot["rotation"]
    return unreal.Vector(*spot["location"]), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def camera_info():
    """The level viewport camera as (location, rotation). The C++ function returns a bool with two out values; the
    Python wrapper may give (ok, location, rotation), (location, rotation) or None."""
    found = editor_sub.get_level_viewport_camera_info()
    if not found or (len(found) == 3 and not found[0]):
        raise RuntimeError("no level viewport camera found: show the level viewport, then run this again")
    return tuple(found[-2:])


def check_view_modes():
    """Fail before anything changes if this build's Python lacks the view-mode enum the restore needs."""
    enum = getattr(unreal, "ViewModeIndex", None)
    missing = [name for name in VIEW_MODES if enum is None or not hasattr(enum, name)]
    if missing:
        raise RuntimeError(f"unreal.ViewModeIndex lacks {missing} in this build; nothing was changed")


def performance_settings():
    """The editor's Performance preferences (class default object), loaded by path like lookdev_fps's Play settings."""
    settings_class = unreal.load_class(None, PERFORMANCE_SETTINGS)
    if settings_class is None:
        raise RuntimeError(f"could not load {PERFORMANCE_SETTINGS}; nothing was changed")
    settings = unreal.get_default_object(settings_class)
    settings.get_editor_property(THROTTLE)  # fail here, before any change, if the property cannot be read
    return settings


def set_mode(mode):
    buffer = MODES[mode]
    if buffer is None:
        unreal.AutomationLibrary.set_editor_viewport_view_mode(unreal.ViewModeIndex.VMI_LIT)
    else:
        unreal.AutomationLibrary.set_editor_viewport_visualize_buffer(buffer)


def floor_state(components_by_label):
    """Read the same two imported mesh actors used in S08 verification. Labels can be sanitized by Interchange."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    result = {}
    for label in ("Ground floor finish", "Ground slab | footprint A-1"):
        key = re.sub(r"[^a-z0-9]", "", label.lower())
        found = [a for a in actors if re.sub(r"[^a-z0-9]", "", a.get_actor_label().lower()) == key]
        if len(found) != 1:
            raise RuntimeError(f"expected one {label} actor, found {len(found)}")
        actor = found[0]
        components = [c for c in actor.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        if len(components) != 1:
            raise RuntimeError(f"expected one mesh component on {label}, found {len(components)}")
        component = components[0]
        components_by_label[label] = component
        settings = meshes.get_nanite_settings(component.static_mesh)
        origin, extent = actor.get_actor_bounds(False)
        materials = [component.get_material(i) for i in range(component.get_num_materials())]
        result[label] = {
            "actor": actor.get_path_name(), "mesh": component.static_mesh.get_path_name(),
            "bounds_cm": [[round(getattr(origin, axis) + sign * getattr(extent, axis), 4) for axis in "xyz"]
                          for sign in (-1, 1)],
            "materials": [m.get_path_name() if m else None for m in materials],
            "nanite_enabled": bool(settings.get_editor_property("enabled")),
            "position_precision": int(settings.get_editor_property("position_precision")),
            "fallback_relative_error": float(settings.get_editor_property("fallback_relative_error")),
        }
    return result


def nanite_value():
    return unreal.SystemLibrary.get_console_variable_int_value("r.Nanite")


def set_nanite(world, value):
    unreal.SystemLibrary.execute_console_command(world, f"r.Nanite {value}")
    if nanite_value() != value:
        raise RuntimeError(f"could not set r.Nanite to {value}")


def exposure_value():
    return unreal.SystemLibrary.get_console_variable_float_value(EXPOSURE_CVAR)


def offset_tag(value):
    """File-name tag of an exposure offset: exp+1, exp0, exp-0.5."""
    value = round(value, 2) + 0.0  # + 0.0 turns -0.0 into 0.0
    return "exp0" if value == 0 else f"exp{value:+g}"


def manual_exposure_volume():
    """Label of an unbound post-process volume with manual exposure in the open world, or None."""
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, unreal.PostProcessVolume) and actor.get_editor_property("unbound"):
            settings = actor.get_editor_property("settings")
            if (settings.get_editor_property("override_auto_exposure_method")
                    and settings.get_editor_property("auto_exposure_method") == unreal.AutoExposureMethod.AEM_MANUAL):
                return actor.get_actor_label()
    return None


def set_exposure(world, value):
    unreal.SystemLibrary.execute_console_command(world, f"{EXPOSURE_CVAR} {value}")
    if abs(exposure_value() - value) > 1e-4:
        raise RuntimeError(f"could not set {EXPOSURE_CVAR} to {value}")


def local_fallback(component, value):
    """Refresh this component's renderer without a property edit transaction or an asset rebuild."""
    if component.disallow_nanite != value:
        component.disallow_nanite = value
        # USceneComponent::OnVisibilityChanged calls MarkRenderStateDirty. Both calls are in the same tick.
        try:
            component.set_visibility(False)
        finally:
            component.set_visibility(True)
        if component.disallow_nanite != value:
            raise RuntimeError("could not set the component Nanite override")


class Run:
    def __init__(self, common, label, spots, modes, size, warmup, first_warmup, out, floor_test=False, local_test=False,
                 exposure_offsets=None):
        self.common, self.label, self.size, self.warmup, self.first_warmup, self.out = (
            common, label, size, warmup, first_warmup, out)
        self.local_test = local_test
        self.exposure = bool(exposure_offsets)
        self.original_exposure = exposure_value() if self.exposure else None
        if self.exposure and abs(self.original_exposure) > 1e-6:
            unreal.log_warning(f"s11_views: {EXPOSURE_CVAR} is {self.original_exposure} before the run (an earlier run or a "
                               "typed command left it); the offsets are applied on their own and that value is put back")
        self.changed_exposure = False
        self.components = {}
        self.original_nanite = nanite_value() if floor_test or local_test else None
        self.changed_nanite = False
        states = [self.original_nanite, 0] if self.original_nanite else [self.original_nanite]
        if local_test:
            if self.original_nanite != 1:
                raise RuntimeError("the local comparison needs r.Nanite 1")
            states = ["baseline", "tile-fallback", "slab-fallback", "both-fallback", "restored"]
        if self.exposure:
            states = [float(v) for v in exposure_offsets]
        self.shots = [(spot, mode, state) for spot in spots for state in states for mode in modes]
        # the longest a run can take: every shot waits its warm-up and then times out
        self.deadline = (time.monotonic() + first_warmup + len(self.shots) * (max(warmup, MODE_SWITCH_S) + SAVE_TIMEOUT_S)
                         + STALE_MARGIN_S)
        self.index, self.phase, self.clock, self.wait = 0, "move", 0.0, 0.0
        self.path, self.last_size, self.stable_for, self.saved = None, -1, 0.0, []
        self.performance = performance_settings()
        self.before = {"camera": camera_info(), "view_mode": unreal.AutomationLibrary.get_editor_active_viewport_view_mode(),
                       "game_view": levels_sub.editor_get_game_view(),
                       "throttle_in_background": bool(self.performance.get_editor_property(THROTTLE))}
        self.report = {"started_at_utc": common.now_utc(), "spots_set": label, "modes": list(modes), "size_px": list(size),
                       "warmup_s": warmup, "first_warmup_s": first_warmup,
                       "engine_version": unreal.SystemLibrary.get_engine_version(),
                       "level": common.package_name(common.editor_world()), "folder": out.relative_to(common.REPO).as_posix()}
        if self.exposure:
            self.report.update(exposure_offsets=states, exposure_offset_before=self.original_exposure)
        if floor_test or local_test:
            self.report.update(floor_actors=floor_state(self.components), nanite_before=self.original_nanite,
                               nanite_comparison=floor_test and len(states) == 2)
        if local_test:
            common.refuse_unsaved_levels()
            for component in self.components.values():
                if component.disallow_nanite or not component.is_visible():
                    raise RuntimeError("the local test requires both components visible with no Nanite override")
        self.handle = None
        try:  # the changes come last; if one fails, undo whatever was already changed and stop
            self.performance.set_editor_property(THROTTLE, False)
            levels_sub.editor_set_game_view(True)
            self.handle = unreal.register_slate_post_tick_callback(self.tick)
        except Exception:
            if self.handle is not None:
                unreal.unregister_slate_post_tick_callback(self.handle)
                self.handle = None
            self.restore()
            raise

    def tick(self, delta):
        try:
            self.step(delta)
        except Exception as exc:  # report and stop rather than raising every frame
            self.finish(f"error: {exc}")

    def step(self, delta):
        if editor_sub.get_game_world():
            self.finish("Play was started during the run")
            return
        self.clock += delta
        spot, mode, state = self.shots[self.index]
        if self.phase == "move":
            moved = self.index == 0 or self.shots[self.index - 1][0] is not spot
            if moved:
                editor_sub.set_level_viewport_camera_info(*transform(spot))
            toggled = self.index > 0 and self.shots[self.index - 1][2] != state
            if self.exposure:
                if self.index == 0 or toggled:  # the first offset may differ from the variable's own value
                    self.changed_exposure = True  # restore even if readback fails
                    set_exposure(self.common.editor_world(), state)
            elif self.local_test:
                local_fallback(self.components["Ground floor finish"], state in ("tile-fallback", "both-fallback"))
                local_fallback(self.components["Ground slab | footprint A-1"], state in ("slab-fallback", "both-fallback"))
            elif toggled:
                self.changed_nanite = True  # restore even if readback fails
                set_nanite(self.common.editor_world(), state)
            set_mode(mode)
            slow = moved or (toggled and not self.exposure)  # a manual exposure change shows at once
            self.wait = self.first_warmup if self.index == 0 else (self.warmup if slow else MODE_SWITCH_S)
            self.phase, self.clock = "settle", 0.0
        elif self.phase == "settle" and self.clock >= self.wait:
            suffix = ""
            if self.exposure:
                if abs(exposure_value() - state) > 1e-4:
                    raise RuntimeError(f"{EXPOSURE_CVAR} changed before the {mode} capture, expected {state}")
                suffix = f"-{offset_tag(state)}"
            elif self.local_test:
                if nanite_value() != self.original_nanite:
                    raise RuntimeError("global Nanite changed during the local test")
                suffix = f"-{state}"
            elif state is not None:
                if nanite_value() != state:
                    raise RuntimeError(f"r.Nanite changed before the {mode} capture, expected {state}")
                suffix = f"-nanite-{state}"
            self.path, self.last_size, self.stable_for = self.out / f"{spot['id']}-{mode}{suffix}.png", -1, 0.0
            command = f'HighResShot {self.size[0]}x{self.size[1]} filename="{self.path.as_posix()}"'
            unreal.SystemLibrary.execute_console_command(self.common.editor_world(), command)
            self.phase, self.clock = "save", 0.0
        elif self.phase == "save":
            self.check_saved(spot, mode, delta)

    def check_saved(self, spot, mode, delta):
        size = self.path.stat().st_size if self.path.is_file() else 0
        self.stable_for = self.stable_for + delta if size > 0 and size == self.last_size else 0.0
        self.last_size = size
        if self.stable_for >= SAVE_STABLE_S:
            self.saved.append({"spot": spot["name"], "mode": mode, "file": self.path.relative_to(self.common.REPO).as_posix(),
                               "bytes": size})
            if self.local_test:
                self.saved[-1].update(condition=self.shots[self.index][2], component_disallow_nanite={
                    label: component.disallow_nanite for label, component in self.components.items()})
            elif self.exposure:
                self.saved[-1][EXPOSURE_CVAR] = self.shots[self.index][2]
            elif self.original_nanite is not None:
                self.saved[-1]["r.Nanite"] = self.shots[self.index][2]
            self.index += 1
            self.phase = "move" if self.index < len(self.shots) else "done"
            if self.phase == "done":
                self.finish("passed")
        elif self.clock > SAVE_TIMEOUT_S:
            self.finish(f"{self.path.name} was not written within {SAVE_TIMEOUT_S:.0f} s (the editor may not be drawing: is "
                        "its window minimized or completely covered? The request stays queued and may still write that file later)")

    def restore(self):
        """Put the viewport back, each step on its own so one failure does not skip the others. Returns the failures."""
        failures = []
        mode = self.before["view_mode"]
        if mode in (unreal.ViewModeIndex.VMI_VISUALIZE_BUFFER, unreal.ViewModeIndex.VMI_UNKNOWN):
            mode = unreal.ViewModeIndex.VMI_LIT
        steps = [("view mode", lambda: unreal.AutomationLibrary.set_editor_viewport_view_mode(mode)),
                 ("game view", lambda: levels_sub.editor_set_game_view(self.before["game_view"])),
                 ("camera", lambda: editor_sub.set_level_viewport_camera_info(*self.before["camera"])),
                 ("background setting", lambda: self.performance.set_editor_property(
                     THROTTLE, self.before["throttle_in_background"]))]
        if self.local_test:
            for label, component in self.components.items():
                steps.append((label, lambda component=component: local_fallback(component, False)))
            steps.append(("clean maps", self.common.refuse_unsaved_levels))
        if self.changed_nanite:
            steps.insert(0, ("r.Nanite", lambda: set_nanite(self.common.editor_world(), self.original_nanite)))
        if self.changed_exposure:
            steps.insert(0, (EXPOSURE_CVAR, lambda: set_exposure(self.common.editor_world(), self.original_exposure)))
        for name, action in steps:
            try:
                action()
            except Exception as exc:  # keep going: the other settings should still come back
                failures.append(f"{name}: {exc}")
        return failures

    def finish(self, status):
        if self.handle is not None:
            unreal.unregister_slate_post_tick_callback(self.handle)
            self.handle = None
        try:
            failures = self.restore()
            if failures:
                status += "; could not restore " + "; ".join(failures)
            if self.original_nanite is not None:
                self.report["nanite_after"] = nanite_value()
            if self.exposure:
                self.report["exposure_offset_after"] = exposure_value()
            self.report.update({"finished_at_utc": self.common.now_utc(), "status": status, "pictures": self.saved,
                                "throttle_in_background_before": self.before["throttle_in_background"],
                                "expected": len(self.shots)})
            output = self.common.write_report("s11-views", self.label, self.report)
            unreal.log(f"s11_views: {status}; {len(self.saved)}/{len(self.shots)} pictures in {self.report['folder']}; "
                       f"report {output}")
        finally:
            if self in _running:
                _running.remove(self)


def clear_stale_runs():
    """Finish runs left in the guard past their longest possible length (their tick was dropped, for example when the
    level changed mid-run), so one stranded run cannot block every later run until the editor restarts. finish() puts
    their settings back and writes their report. The deadline is clock time, so a run whose editor stopped drawing for
    a long while (window covered or minimized) is ended too; a picture it had already asked for may still be written.
    An entry without a deadline comes from a version of this script that never left one behind, so it counts as stale."""
    for run in [run for run in _running if time.monotonic() > getattr(run, "deadline", 0.0)]:
        unreal.log_warning("s11_views: an earlier picture run never finished; ending it and putting its settings back")
        try:
            run.finish("abandoned: it never finished, so a later run ended it")
        except Exception as exc:  # an entry from an older version of this script: drop it anyway
            unreal.log_warning(f"s11_views: could not end the earlier run cleanly ({exc}); check the view settings by hand")
        if run in _running:
            _running.remove(run)


def open_house(common):
    level = common.package_name(common.editor_world())
    if level == HOUSE_LEVEL:
        return
    common.refuse_unsaved_levels()
    unreal.log(f"s11_views: opening {HOUSE_LEVEL} (the editor had {level} open); it stays open afterwards")
    if not levels_sub.load_level(HOUSE_LEVEL) or common.package_name(common.editor_world()) != HOUSE_LEVEL:
        raise RuntimeError(f"could not open {HOUSE_LEVEL}")


def read_spots(common, views_file, name):
    views = json.loads(common.repo_path(views_file, ".json", "unreal").read_text(encoding="utf-8"))
    spots = views["spots"].get(name)
    if not spots:
        raise RuntimeError(f"{views_file} has no spots named {name!r}")
    ids = [spot.get("id", "") for spot in spots]
    if not all(SPOT_ID.match(i) for i in ids) or len(set(ids)) != len(ids):
        raise RuntimeError(f"the {name!r} spots need unique ids of lower-case letters, digits and hyphens; found {ids}")
    return spots


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="s11_views.py")
    test = parser.add_mutually_exclusive_group()
    test.add_argument("--floor-local-test", action="store_true", help="compare fallback on the tile and slab components")
    test.add_argument("--floor-test", action="store_true", help="compare kitchen floor rendering at a fixed camera")
    parser.add_argument("--floor-camera", choices=("kitchen-wide", "kitchen-from-living"), default="kitchen-wide")
    parser.add_argument("--spots", default="s11")
    parser.add_argument("--modes", nargs="+", choices=sorted(MODES), default=["lit", "normal"])
    parser.add_argument("--size", nargs=2, type=int, default=[1920, 1080], metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--warmup", type=float, default=5.0)
    parser.add_argument("--first-warmup", type=float, default=10.0)
    parser.add_argument("--views", default="unreal/lookdev/views.json")
    parser.add_argument("--exposure-offsets", nargs="+", type=float, metavar="STOPS",
                        help="take each spot once per offset (EV stops, +1 = one stop brighter), e.g. 1 0 -1")
    args = parser.parse_args(sys.argv[1:])
    clear_stale_runs()
    if _running:
        raise RuntimeError("a picture run is already going; wait for its report")
    if editor_sub.get_game_world():  # checked first: the editor-world lookup itself refuses to run during Play
        raise RuntimeError("Play is running: stop it, then run this again")
    if not all(64 <= n <= 7680 for n in args.size):
        raise RuntimeError("--size must be between 64 and 7680 pixels each way")
    if not (0 <= args.warmup <= 120 and 0 <= args.first_warmup <= 300):
        raise RuntimeError("--warmup must be 0-120 s and --first-warmup 0-300 s")
    offsets = [round(v, 2) for v in args.exposure_offsets or []]
    if offsets and (args.floor_test or args.floor_local_test):
        raise RuntimeError("--exposure-offsets cannot be combined with a floor test")
    if offsets and args.modes != ["lit"]:
        raise RuntimeError("--exposure-offsets takes Lit pictures only: add --modes lit")
    if any(abs(v) > EXPOSURE_RANGE for v in offsets) or len(set(offsets)) != len(offsets):
        raise RuntimeError(f"--exposure-offsets must be different values (to 0.01) within +/-{EXPOSURE_RANGE:g} stops")
    check_view_modes()
    spots = read_spots(common, args.views, args.spots)
    if args.floor_test or args.floor_local_test:
        unreal.log("s11_views: a floor test uses its own camera and modes; --spots and --modes are ignored")
        spots = [spot for spot in spots if spot["id"] == args.floor_camera]
        if len(spots) != 1:
            raise RuntimeError(f"missing floor inspection spot {args.floor_camera}")
        args.spots, args.modes = "floor-test", ["lit", "basecolor"]
    if args.floor_local_test:
        args.spots, args.modes = "floor-local-test", ["lit"]
    open_house(common)
    if offsets and manual_exposure_volume() is None:
        raise RuntimeError("--exposure-offsets needs a manual exposure in the level (run lighting_place.py first); "
                           "with auto exposure the pictures would still be adapting")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = common.REPO / "work" / f"s11-views-{stamp}"
    out.mkdir(parents=True, exist_ok=False)
    try:
        run = Run(common, args.spots, spots, args.modes, args.size, args.warmup, args.first_warmup,
                  out, args.floor_test, args.floor_local_test, offsets)
        _running.append(run)
    except Exception:
        out.rmdir()  # still empty: the run never started
        raise
    shots = len(_running[-1].shots)
    seconds = args.first_warmup + (len(spots) - 1) * args.warmup + (shots - len(spots)) * MODE_SWITCH_S + shots * 2  # an estimate
    unreal.log(f"s11_views: taking {shots} pictures into {out.relative_to(common.REPO).as_posix()}, about {int(seconds)} s; "
               "Unreal may go behind other windows, but keep part of its window visible and do not minimize it; leave its "
               "viewport alone until the report line appears")


main()
