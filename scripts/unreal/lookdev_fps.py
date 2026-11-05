"""Measure frame rates at fixed camera spots (plan S10). Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/lookdev_fps.py" --setup                 once per editor session: Play window 1920 x 1080
    py "<repo>/scripts/unreal/lookdev_fps.py" --spots house           then click Play (New Editor Window) within 2 minutes
    py "<repo>/scripts/unreal/lookdev_fps.py" --spots lookdev
    py "<repo>/scripts/unreal/lookdev_fps.py" --spots house --editor  the level viewport instead of a Play window

The spots are in unreal/lookdev/views.json ("house" needs L_House open, "lookdev" L_LookDev). With Play, the script
waits for the Play window, then for each spot moves the player there (flying, so it stays put) and turns it to the
spot's view, so the template's third-person camera looks from just behind that point; it waits --warmup seconds (Lumen and streaming settle) and records every frame for --seconds. It then ends Play by itself and
writes work/lookdev-fps-<spots>-<UTC>.json: frames, mean and median frame rate, the slowest 5 % of frames, the Play
viewport's actual size in pixels (on a Retina screen it may differ from the 1920 x 1080 asked for), the screen
percentage, the scalability levels and the frame-rate cap. --editor moves the level viewport camera instead; its
pixel size is not readable from Python, so its report says so.

--setup changes the editor's Play settings (New Window Size, centred), not the levels. The change lasts at least for
the editor session and may be kept in the owner's per-user settings (Saved/, not in Git); to undo it, set Play >
Advanced Settings > New Window Size back by hand.

Frame times come from the editor's frame tick (unreal.register_slate_post_tick_callback), which includes the
editor's own drawing: a packaged game would run somewhat faster. Nothing in the levels is changed or saved.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import statistics
import sys

import unreal

LEVELS = {"house": "/Game/House/Maps/L_House", "lookdev": "/Game/House/Maps/L_LookDev"}
CVARS_FLOAT = ["r.ScreenPercentage", "t.MaxFPS"]
CVARS_INT = ["r.VSync", "sg.ResolutionQuality", "sg.GlobalIlluminationQuality", "sg.ReflectionQuality", "sg.ShadowQuality",
             "sg.PostProcessQuality", "sg.TextureQuality", "sg.EffectsQuality", "r.Lumen.HardwareRayTracing",
             "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod", "r.AntiAliasingMethod"]
WAIT_FOR_PLAY_S = 120.0
WAIT_FOR_PLAYER_S = 10.0
editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
_running = []  # keeps the active measurement alive between ticks; one at a time


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def transform(spot):
    pitch, yaw, roll = spot["rotation"]
    return unreal.Vector(*spot["location"]), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def settings():
    found = {name: unreal.SystemLibrary.get_console_variable_float_value(name) for name in CVARS_FLOAT}
    found.update({name: unreal.SystemLibrary.get_console_variable_int_value(name) for name in CVARS_INT})
    return found


def summary(frames):
    if not frames:
        return {"frames": 0}
    ordered = sorted(frames)
    slowest = ordered[int(len(ordered) * 0.95):] or ordered[-1:]
    return {"frames": len(frames), "seconds": round(sum(frames), 3), "mean_fps": round(len(frames) / sum(frames), 1),
            "median_fps": round(1.0 / statistics.median(frames), 1), "slowest_5pct_mean_ms": round(1000 * statistics.mean(slowest), 1),
            "worst_ms": round(1000 * ordered[-1], 1)}


class Measurement:
    def __init__(self, common, name, spots, use_play, warmup, seconds):
        self.common, self.name, self.spots, self.use_play = common, name, spots, use_play
        self.warmup, self.seconds = warmup, seconds
        self.phase, self.clock, self.index, self.frames, self.results = ("wait" if use_play else "spot"), 0.0, 0, [], []
        self.world, self.viewport = None, None
        self.report = {"started_at_utc": common.now_utc(), "spots_set": name, "mode": "play window" if use_play else "editor viewport",
                       "engine_version": unreal.SystemLibrary.get_engine_version(), "warmup_s": warmup, "measure_s": seconds}
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def tick(self, delta):
        try:
            self.step(delta)
        except Exception as exc:  # report and stop rather than raising every frame
            self.finish(f"error: {exc}")

    def step(self, delta):
        self.clock += delta
        if self.phase == "wait":
            world = editor_sub.get_game_world()
            if world:
                self.world, self.phase, self.clock = world, "spot", 0.0
            elif self.clock > WAIT_FOR_PLAY_S:
                self.finish("no Play session started within 2 minutes")
            return
        if self.use_play and not editor_sub.get_game_world():
            self.finish("Play was stopped before the measurement ended")
            return
        if self.phase == "spot":
            if not self.view(self.spots[self.index]):
                if self.clock > WAIT_FOR_PLAYER_S:
                    self.finish("the Play world has no player after 10 seconds")
                return  # the Play world exists a few frames before its player does
            self.phase, self.clock, self.frames = "warmup", 0.0, []
        elif self.phase == "warmup" and self.clock >= self.warmup:
            self.phase, self.clock = "measure", 0.0
            if self.use_play and self.viewport is None:
                size = unreal.WidgetLayoutLibrary.get_viewport_size(self.world)
                self.viewport = [int(size.x), int(size.y)]
        elif self.phase == "measure":
            self.frames.append(delta)
            if self.clock >= self.seconds:
                self.results.append({"spot": self.spots[self.index]["name"], **summary(self.frames)})
                self.index += 1
                self.phase = "spot" if self.index < len(self.spots) else "done"
                if self.phase == "done":
                    self.finish("passed")

    def view(self, spot):
        """Editor: move the level viewport camera to the spot. Play: Python cannot spawn into the Play world
        (EditorScriptingHelpers::CheckIfInEditorAndPIE) and the deferred-spawn nodes are not exposed to it, so the
        player is moved there instead, set to flying so it stays put, and turned to the spot's view. The template's
        third-person camera then looks from just behind the player, as a walkthrough would."""
        location, rotation = transform(spot)
        if not self.use_play:
            editor_sub.set_level_viewport_camera_info(location, rotation)
            return True
        pawn = unreal.GameplayStatics.get_player_pawn(self.world, 0)
        controller = unreal.GameplayStatics.get_player_controller(self.world, 0)
        if pawn is None or controller is None:
            return False
        movement = getattr(pawn, "character_movement", None)
        if movement is not None:
            movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
        pawn.set_actor_location(location, False, True)
        controller.set_control_rotation(rotation)
        return True

    def finish(self, status):
        if self.handle is not None:
            unreal.unregister_slate_post_tick_callback(self.handle)
            self.handle = None
        self.report.update({"finished_at_utc": self.common.now_utc(), "status": status, "settings": settings(),
                            "viewport_px": self.viewport if self.use_play else "not readable for the level viewport",
                            "spots": self.results})
        output = self.common.write_report("lookdev-fps", self.name, self.report)
        if self.use_play and editor_sub.get_game_world():
            levels_sub.editor_request_end_play()
        unreal.log(f"lookdev_fps ({self.name}): {status}; " + "; ".join(
            f"{r['spot']}: {r.get('mean_fps')} fps" for r in self.results) + f"; report {output}")
        if self in _running:
            _running.remove(self)


def setup():
    # ULevelEditorPlaySettings is not exposed to Python by name (S10), so load the class by its path. The object then
    # wraps as a plain unreal.Object, whose name table lacks this class's Python names, so set_editor_property needs
    # the C++ property names (PyWrapperObject.cpp FindEditorPropertyImpl resolves through the wrapper's table).
    play_class = unreal.load_class(None, "/Script/UnrealEd.LevelEditorPlaySettings")
    if play_class is None:
        raise RuntimeError("could not load the Play settings class /Script/UnrealEd.LevelEditorPlaySettings")
    play = unreal.get_default_object(play_class)
    play.set_editor_property("NewWindowWidth", 1920)
    play.set_editor_property("NewWindowHeight", 1080)
    play.set_editor_property("CenterNewWindow", True)
    unreal.log(f"lookdev_fps: Play window size now {play.get_editor_property('NewWindowWidth')} x "
               f"{play.get_editor_property('NewWindowHeight')}")
    unreal.log("lookdev_fps: Play windows open at 1920 x 1080 for this editor session. Choosing Play > New Editor Window "
               "(PIE) from the menu next to the Play button starts Play at once; stop it, after which the Play button keeps "
               "that choice.")


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="lookdev_fps.py")
    parser.add_argument("--setup", action="store_true")
    parser.add_argument("--spots", choices=sorted(LEVELS))
    parser.add_argument("--editor", action="store_true", help="measure in the level viewport instead of a Play window")
    parser.add_argument("--views", default="unreal/lookdev/views.json")
    parser.add_argument("--warmup", type=float, default=3.0)
    parser.add_argument("--seconds", type=float, default=5.0)
    args = parser.parse_args(sys.argv[1:])
    if args.setup:
        setup()
        return
    if not args.spots:
        raise RuntimeError("give --setup or --spots house|lookdev")
    if _running:
        raise RuntimeError("a measurement is already running; wait for its report")
    if editor_sub.get_game_world():  # checked first: the editor-world lookup itself refuses to run during Play
        raise RuntimeError("Play is running: stop it (the Stop button, or Esc in the Play window), then run this again "
                           "and click Play")
    level = common.package_name(common.editor_world())
    if level != LEVELS[args.spots]:
        raise RuntimeError(f"open {LEVELS[args.spots]} first; the editor has {level} open")
    views = json.loads(common.repo_path(args.views, ".json", "unreal").read_text(encoding="utf-8"))
    if args.editor:
        levels_sub.editor_set_viewport_realtime(True)
    _running.append(Measurement(common, args.spots, views["spots"][args.spots], not args.editor, args.warmup, args.seconds))
    unreal.log(f"lookdev_fps: ready; {'click Play (New Editor Window) now' if not args.editor else 'measuring in the viewport'}; "
               f"about {int(len(views['spots'][args.spots]) * (args.warmup + args.seconds)) + 1} s")


main()
