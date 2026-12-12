#!/usr/bin/env python3
"""Offline checks of the S18 film's shots (D061): unreal/cinematics/s18_shots.json, checked by scripts/cinematic_shots.py.
Run in CI:

    python3 scripts/test_cinematic_s18.py -v

Every camera place of every frame is checked against its zone: inside the house's walls and clear of every exported
object and staged piece, or outside at standing height above the site's ground and clear of the house, the neighbours'
copies and the existing houses; speeds and turns within the zone's limits; the film's rules (D061) and timing.
"""

import ast
import json
import math
from pathlib import Path
import re
import tempfile
import unittest

import cinematic_shots as cs
import make_score as ms
import render_shots as rs
from test_render_s11 import write_png

DATA = cs.load()
LOOKS = cs.lighting(DATA)["looks"]
SHOTS = {shot["id"]: shot for shot in DATA["shots"]}


class DataTests(unittest.TestCase):
    def test_data_is_valid(self):
        self.assertEqual(cs.validate(DATA, LOOKS), [])

    def test_the_owners_choices(self):
        self.assertEqual(DATA["frame_rate"], 30)  # D061
        self.assertEqual(DATA["resolution_px"], [1920, 1080])  # D010
        self.assertEqual(DATA["storyboard_px"], [960, 540])
        self.assertEqual(DATA["decision"], "D062")

    def test_one_look_golden_hour(self):
        # D062: the owner's choice, every shot at golden hour, inside too; so no dissolves
        self.assertEqual({shot["look"] for shot in DATA["shots"]}, {"golden-hour"})
        self.assertFalse(any(shot["transition_in"] == "dissolve" for shot in DATA["shots"]))
        self.assertTrue(LOOKS["golden-hour"]["fixtures_on"])

    def test_bedside_lamps_lit_for_the_upper_floor(self):
        self.assertTrue(any(shot["zone"] == "inside-UF" for shot in DATA["shots"]))
        self.assertIs(DATA["bedside_lamps_lit"], True)

    def test_the_film_ends_from_the_air(self):
        # the research: open and close on the place; the closing shot rises away from the sunlit side
        self.assertEqual((DATA["shots"][0]["zone"], DATA["shots"][-1]["zone"]), ("aerial", "aerial"))
        last = cs.flow(DATA["shots"][-1])
        self.assertLess(last["push_m"], 0)
        self.assertGreater(last["rise_m"], 0)

    def test_unreal_paths_differ_from_s11(self):
        s11 = rs.load(cs.ROOT / "unreal/cinematics/s11_renders.json")
        self.assertEqual(DATA["map"], s11["map"])
        self.assertNotEqual(DATA["content"], s11["content"])
        self.assertTrue(DATA["output_folder"].startswith("work/"))
        names = {shot["sequence"] for shot in s11["shots"]}
        self.assertFalse(names & {shot["sequence"] for shot in DATA["shots"]})

    def test_end_card_carries_the_honesty_labels(self):
        card = next(c for c in DATA["cards"] if c["id"] == "end")
        text = " ".join(card["lines"]).lower()
        for words in ("virtual staging", "finishes proposed", "not surveyed", "not construction documents",
                      "oller", "campeche", "public domain", "© openstreetmap contributors"):
            self.assertIn(words, text)

    def test_the_plan_page_names_every_shot(self):
        page = (cs.ROOT / "docs/CINEMATIC_PLAN.md").read_text(encoding="utf-8")
        for shot in DATA["shots"]:
            self.assertIn(shot["id"], page)
        for line in next(c for c in DATA["cards"] if c["id"] == "end")["lines"]:
            self.assertIn(line, page)

    def test_stills_list(self):
        self.assertEqual(len(DATA["stills"]["exterior"]), 4)  # D061, D062
        self.assertEqual(len(DATA["stills"]["rooms"]), 7)


class ValidationTests(unittest.TestCase):
    def changed(self, edit):
        data = json.loads(json.dumps(DATA))
        edit(data)
        return cs.validate(data, LOOKS)

    def test_catches_bad_data(self):
        self.assertTrue(self.changed(lambda d: d.update(frame_rate=60)))
        self.assertTrue(self.changed(lambda d: d.update(storyboard_px=[960, 600])))
        self.assertTrue(self.changed(lambda d: d.update(output_folder="renders")))
        self.assertTrue(self.changed(lambda d: d["shots"][0].update(transition_in="cut")))  # no opening fade
        self.assertTrue(self.changed(lambda d: d["shots"][3].update(transition_in="dissolve")))  # same look
        self.assertTrue(self.changed(lambda d: d["shots"][4].update(look="day")))  # a look change needs a dissolve
        self.assertTrue(self.changed(lambda d: d["shots"][2].update(look="golden-hour-lights-off")))
        self.assertTrue(self.changed(lambda d: d["shots"][2].update(zone="garden")))
        self.assertTrue(self.changed(lambda d: d["shots"][2].update(number=7)))
        self.assertTrue(self.changed(lambda d: d["shots"][5].update(seconds=6.01)))  # not whole frames at 30 fps
        self.assertTrue(self.changed(lambda d: d["zones"]["outside"].pop("max_speed_m_s")))
        self.assertTrue(self.changed(lambda d: d["stills"]["rooms"].append("s99-nowhere")))
        self.assertTrue(self.changed(lambda d: d["cards"][0].update(over_shot="s99-nowhere")))
        self.assertTrue(self.changed(lambda d: d["presets"].pop("storyboard")))
        self.assertTrue(self.changed(lambda d: d.pop("zones")))
        self.assertTrue(self.changed(lambda d: d["zones"]["inside-UF"].pop("floor")))  # not silently outside
        self.assertTrue(self.changed(lambda d: d["zones"]["inside-UF"].update(floor="GF")))
        self.assertTrue(self.changed(lambda d: d["zones"]["outside"].update(floor="GF")))
        self.assertTrue(self.changed(lambda d: d["zones"]["outside"].update(min_height_m=3.0)))  # above its max
        self.assertTrue(self.changed(lambda d: d["zones"]["outside"].update(max_speed_m_s=True)))
        self.assertTrue(self.changed(lambda d: d["cards"][1].update(after_shot="s02-front")))  # not the last shot
        self.assertTrue(self.changed(lambda d: d["cards"][0].update(seconds=6.0)))  # the title outlasts its shot
        self.assertTrue(self.changed(lambda d: d["presets"].pop("draft")))
        self.assertTrue(self.changed(lambda d: d["cards"][0].update(fade_s=2.5)))  # two fades longer than the card
        self.assertTrue(self.changed(lambda d: d["cards"][1].pop("fade_s")))
        self.assertTrue(self.changed(lambda d: d["cards"][1].update(lines=[])))
        self.assertTrue(self.changed(lambda d: d["cards"][0]["type"].update(font="Avenir Next")))  # not a PostScript name
        self.assertTrue(self.changed(lambda d: d["cards"][0]["type"].update(size=0.5)))
        self.assertTrue(self.changed(lambda d: d["cards"][1]["type"].pop("shadow")))
        self.assertTrue(self.changed(lambda d: d["delivery"].update(audio_channels=1)))
        self.assertTrue(self.changed(lambda d: d["delivery"].update(proxy_px=[640, 480])))  # not the film's shape
        self.assertTrue(self.changed(lambda d: d["music"].update(file="assets/audio/score.wav")))  # not under work/
        self.assertTrue(self.changed(lambda d: d.pop("delivery")))
        self.assertTrue(self.changed(lambda d: d["delivery"].pop("video_bitrate_bps")))  # the encoder would guess
        self.assertTrue(self.changed(lambda d: d["delivery"].update(proxy_video_bitrate_bps=20_000_000)))
        self.assertTrue(self.changed(lambda d: d["stills"].pop("rooms")))

    def test_upper_floor_with_lights_on_needs_the_lamps(self):
        problems = self.changed(lambda d: d.update(bedside_lamps_lit=False))
        self.assertTrue(problems)
        self.assertTrue(all("bedside lamps" in p for p in problems), problems)
        self.assertTrue(self.changed(lambda d: d.update(bedside_lamps_lit="yes")))


class FlowTests(unittest.TestCase):
    """D062: the camera keeps moving through every cut, one way across the screen."""

    def changed(self, edit):
        data = json.loads(json.dumps(DATA))
        edit(data)
        return " ".join(cs.validate(data, LOOKS))

    def test_easing_is_exact(self):
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            self.assertAlmostEqual(cs.eased(t, "linear"), t)
            # Unreal's cubic (Hermite) curve with tangents 2 and 0
            hermite = (t**3 - 2 * t**2 + t) * 2 + (-2 * t**3 + 3 * t**2)
            self.assertAlmostEqual(cs.eased(t, "ease-out"), hermite)
        # step 3's keys in value per second: a 12 m rise over 8 s leaves at 3 m/s (twice the average) and arrives at 0
        self.assertEqual(cs.key_tangents(1800, 3000, 8.0, "ease-out"), (300.0, 0.0))
        self.assertEqual(cs.key_tangents(0, 100, 5.0, "linear"), (None, None))
        closing = DATA["shots"][-1]
        speed = cs.motion_profile(closing, DATA["frame_rate"])["max_speed_m_s"]
        path = math.dist(closing["start"]["location_cm"], closing["end"]["location_cm"]) / 100
        self.assertAlmostEqual(speed, 2 * path / closing["seconds"], delta=0.05)

    def speeds(self, shot, frame_a, frame_b):
        fps = DATA["frame_rate"]
        (l0, r0), (l1, r1) = cs.pose_at(shot, frame_a, fps), cs.pose_at(shot, frame_b, fps)
        return math.dist(l0, l1) / 100 * fps, max(abs(b - a) for a, b in zip(r0, r1)) * fps  # m/s, deg/s

    def test_moving_at_every_cut(self):
        fps = DATA["frame_rate"]
        for shot in DATA["shots"][:-1]:
            first, last = rs.key_frames(shot, fps)
            begin, end = self.speeds(shot, first, first + 1), self.speeds(shot, last - 1, last)
            self.assertGreater(max(begin), 0, shot["id"])  # moving as it is cut in
            for a, b in zip(begin, end):  # one steady speed, travel and turn
                self.assertAlmostEqual(a, b, places=6, msg=shot["id"])
        closing = DATA["shots"][-1]
        first, last = rs.key_frames(closing, fps)
        self.assertLess(self.speeds(closing, last - 1, last)[0], 0.05 * self.speeds(closing, first, first + 1)[0])

    def test_one_screen_direction(self):
        sideways = [cs.flow(shot)["lateral"] for shot in DATA["shots"]]
        self.assertEqual(set(sideways) - {None}, {DATA["lateral_direction"]})
        self.assertGreaterEqual(sideways.count("right"), 4)

    def test_catches_broken_flow(self):
        def reverse(shot):
            shot["start"], shot["end"] = shot["end"], shot["start"]
        def shot(d, shot_id):
            return next(s for s in d["shots"] if s["id"] == shot_id)
        self.assertIn("easing", self.changed(lambda d: shot(d, "s05-dining").update(easing="smooth")))
        self.assertIn("eases out", self.changed(lambda d: shot(d, "s05-dining").update(easing="ease-out")))
        self.assertIn("across the screen", self.changed(lambda d: reverse(shot(d, "s05-dining"))))  # the track
        self.assertIn("pulls back", self.changed(lambda d: reverse(shot(d, "s02-front"))))  # backing away
        self.assertIn("barely moves", self.changed(lambda d: shot(d, "s12-bedroom1")["end"].update(
            location_cm=list(shot(d, "s12-bedroom1")["start"]["location_cm"]))))
        # each rule reports on its own: a bad lamp flag does not hide the shots' own checks
        both = self.changed(lambda d: (d.update(bedside_lamps_lit="yes"), shot(d, "s05-dining").update(easing="x")))
        self.assertIn("bedside_lamps_lit", both)
        self.assertIn("easing", both)
        self.assertIn("lateral_direction", self.changed(lambda d: d.update(lateral_direction="up")))

    def test_flow_reads_unreal_directions(self):
        # yaw 0 faces +X; moving +Y is to the camera's right; yaw growing is a turn to the right
        shot = {"start": {"location_cm": [0, 0, 0], "rotation_deg": [0, 0, 0]},
                "end": {"location_cm": [0, 100, 0], "rotation_deg": [0, 0, 0]}}
        self.assertEqual((cs.flow(shot)["truck_m"], cs.flow(shot)["lateral"]), (1.0, "right"))
        shot["end"] = {"location_cm": [0, 0, 0], "rotation_deg": [0, 10, 0]}
        self.assertEqual(cs.flow(shot)["lateral"], "right")
        shot["end"] = {"location_cm": [100, 0, 0], "rotation_deg": [0, 0, 0]}
        self.assertEqual((cs.flow(shot)["push_m"], cs.flow(shot)["lateral"]), (1.0, None))
        # a camera looking down that cranes up is not pulling back (push is level)
        shot = {"start": {"location_cm": [0, 0, 0], "rotation_deg": [-60, 0, 0]},
                "end": {"location_cm": [0, 0, 300], "rotation_deg": [-60, 0, 0]}}
        self.assertEqual((cs.flow(shot)["push_m"], cs.flow(shot)["rise_m"]), (0.0, 3.0))


class StoryboardTests(unittest.TestCase):
    """Step 3: what scripts/unreal/render_s18.py takes from this module, checked here without Unreal."""

    SCRIPT = cs.ROOT / "scripts/unreal/render_s18.py"

    def test_labels_and_folder_differ_from_s11(self):
        s11 = rs.load(cs.ROOT / "unreal/cinematics/s11_renders.json")
        self.assertEqual(DATA["sublevel"], s11["sublevel"])  # same sub-level, so the labels must not overlap
        self.assertFalse(DATA["label_prefix"].startswith(s11["label_prefix"]))
        self.assertFalse(s11["label_prefix"].startswith(DATA["label_prefix"]))
        self.assertNotEqual(DATA["outliner_folder"], s11["outliner_folder"])

    def test_key_span_is_first_to_last_frame(self):
        fps = DATA["frame_rate"]
        for shot in DATA["shots"]:
            self.assertAlmostEqual(cs.key_span_seconds(shot, fps), (rs.frame_count(shot, fps) - 1) / fps)

    def test_ease_out_keys_in_ticks_match_the_curve(self):
        """Unreal's Bezier between two keys a tick gap DX apart: P1 = P0 + leave x DX / 3, P2 = P3 - arrive x DX / 3."""
        fps, ticks = DATA["frame_rate"], 24000.0
        closing = SHOTS["s14-aerial-out"]
        first, last = rs.key_frames(closing, fps)
        a, b = closing["start"]["location_cm"][2], closing["end"]["location_cm"][2]
        leave, arrive = cs.key_tangents(a, b, cs.key_span_seconds(closing, fps), closing["easing"])
        leave, arrive = cs.per_tick(leave, ticks), cs.per_tick(arrive, ticks)
        dx = (last - first) / fps * ticks
        p0, p1, p2, p3 = a, a + leave * dx / 3, b - arrive * dx / 3, b
        for frame in range(first, last + 1, 17):
            t = (frame - first) / (last - first)
            bezier = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
            self.assertAlmostEqual(bezier, a + (b - a) * cs.eased(t, "ease-out"), places=6)
        self.assertEqual(cs.per_tick(300.0, 24000.0), 0.0125)

    def test_jobs_per_shot(self):
        fps = DATA["frame_rate"]
        jobs = [job for shot in DATA["shots"] for job in cs.storyboard_jobs(shot, fps)]
        eased = [shot for shot in DATA["shots"] if shot["easing"] != "linear"]
        self.assertEqual(len(jobs), 2 * len(DATA["shots"]) + len(eased))
        self.assertEqual(len({name for name, _ in jobs}), len(jobs))
        front = SHOTS["s02-front"]
        self.assertEqual(cs.storyboard_jobs(front, fps), [("s02-front-first", 0),
                                                          ("s02-front-last", rs.frame_count(front, fps) - 1)])
        closing = SHOTS["s14-aerial-out"]
        first, last = rs.key_frames(closing, fps)
        self.assertEqual([name for name, _ in cs.storyboard_jobs(closing, fps)],
                         ["s14-aerial-out-first", "s14-aerial-out-mid", "s14-aerial-out-last"])
        middle = cs.storyboard_jobs(closing, fps)[1][1]
        # halfway through the ease-out the camera has done three quarters of its travel, not half
        travelled = math.dist(cs.pose_at(closing, first, fps)[0], cs.pose_at(closing, middle, fps)[0])
        whole = math.dist(closing["start"]["location_cm"], closing["end"]["location_cm"])
        self.assertAlmostEqual(travelled / whole, cs.eased((middle - first) / (last - first), "ease-out"))
        self.assertGreater(travelled / whole, 0.7)

    def test_storyboard_frames_are_checked(self):
        fps, size = DATA["frame_rate"], DATA["storyboard_px"]
        self.assertEqual(size, [960, 540])
        shot = SHOTS["s02-front"]
        names = [rs.frame_name(job, frame) for job, frame in cs.storyboard_jobs(shot, fps)]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            absent = cs.check_storyboard_frames(folder / "absent", shot, fps, size)
            self.assertEqual(absent["missing"], ["s02-front-first", "s02-front-last"])
            for name in names:
                write_png(folder / name, *size)
            result = cs.check_storyboard_frames(folder, shot, fps, size)
            self.assertTrue(result["ok"], result)
            self.assertEqual((result["expected"], result["found"]), (2, 2))
            self.assertEqual(result["files"]["s02-front-last"], [names[1]])
            # Movie Render Queue's number under a custom range is not assumed: a last frame written as .0000 passes
            (folder / names[1]).unlink()
            write_png(folder / "s02-front-last.0000.png", *size)
            self.assertTrue(cs.check_storyboard_frames(folder, shot, fps, size)["ok"])
            write_png(folder / "s02-front-last.0000.png", 1920, 1080)
            write_png(folder / "s02-front.0001.png", *size)
            write_png(folder / "s02-front-first.0001.png", *size)  # two frames from one job
            (folder / names[0]).write_bytes(b"not a png")
            result = cs.check_storyboard_frames(folder, shot, fps, size)
            self.assertFalse(result["ok"])
            self.assertEqual(result["extra"], ["s02-front-first.0001.png", "s02-front.0001.png"])
            self.assertEqual(len(result["wrong"]), 2)
            write_png(folder / "s02-front-last.0000.png", *size, depth=16)
            self.assertIn("16-bit", " ".join(cs.check_storyboard_frames(folder, shot, fps, size)["wrong"]))

    def test_render_script_uses_what_exists(self):
        """Every film.* and shots_lib.* name the Unreal script calls is defined, and its file names match the check."""
        source = self.SCRIPT.read_text(encoding="utf-8")
        used = {}
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in ("film", "shots_lib"):
                used.setdefault(node.value.id, set()).add(node.attr)
        for name in used["film"]:
            self.assertTrue(hasattr(cs, name), f"cinematic_shots.{name}")
        for name in used["shots_lib"]:
            self.assertTrue(hasattr(rs, name), f"render_shots.{name}")
        self.assertIn('FILE_NAME_FORMAT = "{job_name}.{frame_number}"', source)
        self.assertEqual(rs.frame_name("s02-front-first", 0), "s02-front-first.0000.png")
        keys = set(re.findall(r'data\["(\w+)"\]', source)) | set(re.findall(r"data\['(\w+)'\]", source))
        self.assertTrue({"label_prefix", "outliner_folder", "sun_label", "scale_cube", "frame_rate"} <= keys)
        self.assertNotIn("PRESETS", source)  # the routes come from cinematic_shots.RENDER_ROUTES, tested here
        self.assertIn("choices=sorted(film.RENDER_ROUTES)", source)
        for key in keys:  # every key the Unreal script reads is required by the offline check
            self.assertIn(key, cs.TOP_KEYS)


class RenderRouteTests(unittest.TestCase):
    """S19 step 3 (D065): what render_s18.py --render draft|final|stills makes, without Unreal."""
    FPS = DATA["frame_rate"]

    def test_every_route_has_its_preset_and_size(self):
        self.assertEqual(sorted(cs.RENDER_ROUTES), ["draft", "final", "stills", "storyboard"])
        for name, route in cs.RENDER_ROUTES.items():
            self.assertIn(route["preset"], DATA["presets"], name)
            self.assertEqual(len(cs.render_size(DATA, name)), 2)
        self.assertEqual(cs.render_size(DATA, "storyboard"), [960, 540])
        for name in ("draft", "final", "stills"):
            self.assertEqual(cs.render_size(DATA, name), [1920, 1080])

    def test_draft_is_one_tsr_pass_with_the_finals_light(self):
        draft, final = DATA["presets"]["draft"]["move"], DATA["presets"]["final"]["move"]
        self.assertEqual((draft["spatial_samples"], draft["temporal_samples"], draft["anti_aliasing"]), (1, 1, "tsr"))
        for key in ("cinematic_quality", "fully_load_textures", "lod_zero"):
            self.assertEqual(draft[key], final[key], key)
        self.assertEqual(final["temporal_samples"], 16)  # S11's approved final

    def test_storyboard_route_is_the_storyboard(self):
        shots = DATA["shots"]
        jobs = cs.render_jobs(DATA, "storyboard", shots)
        want = [(name, [frame, frame + 1]) for shot in shots for name, frame in cs.storyboard_jobs(shot, self.FPS)]
        self.assertEqual([(job["name"], job["range"]) for job in jobs], want)
        self.assertTrue(all(job["settings"] == DATA["presets"]["storyboard"]["move"] for job in jobs))

    def test_whole_shot_routes(self):
        for route in ("draft", "final"):
            jobs = cs.render_jobs(DATA, route, DATA["shots"])
            self.assertEqual([job["name"] for job in jobs], [shot["id"] for shot in DATA["shots"]])
            self.assertTrue(all(job["range"] is None and job["kind"] == "move" for job in jobs))
            self.assertTrue(all(job["settings"] == DATA["presets"][route]["move"] for job in jobs))
            frames = sum(cs.job_frames(job, shot, self.FPS) for job, shot in zip(jobs, DATA["shots"]))
            self.assertEqual(frames, 2580)  # 86 s of shots at 30 fps
        # raw RGBA: a PNG of 8-bit RGBA (deflate, one filter byte a row) cannot be much larger, so the disk check is a
        # true upper bound; real frames are about a quarter of it (S11: about 2 MB a frame)
        self.assertEqual(cs.render_bytes_bound(DATA, "final", DATA["shots"]), 2580 * 1920 * 1080 * 4)

    def test_stills_are_the_listed_shots_middle_frames(self):
        shots = cs.route_shots(DATA, "stills")
        self.assertEqual([s["id"] for s in shots], DATA["stills"]["exterior"] + DATA["stills"]["rooms"])
        jobs = cs.render_jobs(DATA, "stills", shots)
        self.assertEqual(len(jobs), 11)
        for job, shot in zip(jobs, shots):
            first, last = rs.key_frames(shot, self.FPS)
            self.assertEqual(job["name"], f"{shot['id']}-still")
            self.assertEqual(job["range"], [(first + last) // 2, (first + last) // 2 + 1])
            self.assertEqual(job["kind"], "still")
            self.assertEqual(job["settings"], DATA["presets"]["final"]["still"])  # 64 passes in place
        living = next(job for job in jobs if job["shot"] == "s04-living")
        self.assertEqual(living["range"], [104, 105])  # 7 s: frames 0-209, the middle 104

    def test_route_shots_narrow_and_refuse(self):
        self.assertEqual([s["id"] for s in cs.route_shots(DATA, "final", ["s14-aerial-out", "s02-front"])],
                         ["s02-front", "s14-aerial-out"])  # the film's order, not the order asked
        with self.assertRaises(ValueError):
            cs.route_shots(DATA, "draft", ["s99-nowhere"])
        with self.assertRaises(ValueError):
            cs.route_shots(DATA, "stills", ["s07-detail"])  # not on the stills list

    def test_whole_shot_frames_are_checked(self):
        shot = next(s for s in DATA["shots"] if s["id"] == "s07-detail")  # 5 s, 150 frames
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for frame in range(150):
                write_png(folder / rs.frame_name(shot["id"], frame), 1920, 1080)
            self.assertTrue(cs.check_render_frames(folder, DATA, "draft", shot)["ok"])
            (folder / rs.frame_name(shot["id"], 77)).unlink()
            result = cs.check_render_frames(folder, DATA, "final", shot)
            self.assertFalse(result["ok"])
            self.assertEqual(result["missing"], [rs.frame_name(shot["id"], 77)])
            write_png(folder / rs.frame_name(shot["id"], 77), 960, 540)  # storyboard size in a full-size render
            self.assertIn("960x540", " ".join(cs.check_render_frames(folder, DATA, "draft", shot)["wrong"]))

    def test_still_frames_are_checked(self):
        shot = next(s for s in DATA["shots"] if s["id"] == "s04-living")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertFalse(cs.check_render_frames(folder, DATA, "stills", shot)["ok"])
            write_png(folder / "s04-living-still.0104.png", 1920, 1080)
            self.assertTrue(cs.check_render_frames(folder, DATA, "stills", shot)["ok"])
            write_png(folder / "s04-living-still.0105.png", 1920, 1080)  # one frame a job, not two
            self.assertFalse(cs.check_render_frames(folder, DATA, "stills", shot)["ok"])


class ShotTests(unittest.TestCase):
    """Every shot clear, at its height, slow and steady (cinematic_shots.check_shot)."""

    @classmethod
    def setUpClass(cls):
        cls.scene = cs.Scene()
        cls.results = {shot["id"]: cs.check_shot(cls.scene, DATA, shot) for shot in DATA["shots"]}

    def test_scene_was_read(self):
        self.assertGreater(len(self.scene.house), 600)
        self.assertGreater(len(self.scene.staging), 70)
        self.assertEqual(sum(name.startswith("copy lot") for name, _ in self.scene.neighbours), 29)
        self.assertGreater(sum(name.startswith("existing") for name, _ in self.scene.neighbours), 40)

    def test_every_shot(self):
        for shot_id, result in self.results.items():
            with self.subTest(shot=shot_id):
                self.assertEqual(result["problems"], [])

    def test_a_camera_in_a_wall_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s04-living"]))
        shot["start"]["location_cm"] = [290, -620, 155]  # the front wall of the living room, about y 6.0 m
        self.assertFalse(cs.check_shot(self.scene, DATA, shot)["ok"])

    def test_a_fast_camera_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s04-living"]))
        shot["seconds"] = 2
        self.assertIn("top speed", " ".join(cs.check_shot(self.scene, DATA, shot)["problems"]))

    def test_a_low_street_camera_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s02-front"]))
        for pose in (shot["start"], shot["end"]):
            pose["location_cm"][2] = 20
        self.assertIn("height", " ".join(cs.check_shot(self.scene, DATA, shot)["problems"]))

    def test_a_camera_in_the_furniture_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s06-kitchen"]))
        (low, high) = next(box for name, box in self.scene.staging if name == "staging Bar shelf")
        x, y, z = ((a + b) / 2 for a, b in zip(low, high))
        for pose in (shot["start"], shot["end"]):
            pose["location_cm"] = [x * 100, -y * 100, z * 100]  # house metres to Unreal centimetres
        self.assertIn("staging Bar shelf", " ".join(cs.check_shot(self.scene, DATA, shot)["problems"]))

    def test_a_fast_turn_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s11-master-bath"]))
        shot["end"]["rotation_deg"][1] += 160
        self.assertIn("top turn", " ".join(cs.check_shot(self.scene, DATA, shot)["problems"]))

    def test_a_camera_outside_the_upper_floor_is_caught(self):
        shot = json.loads(json.dumps(SHOTS["s10-master"]))
        shot["start"]["location_cm"][1] = 900  # 9 m in front of the house (Unreal y is negated)
        self.assertIn("outline", " ".join(cs.check_shot(self.scene, DATA, shot)["problems"]))

    def test_plan_drawings_are_made(self):
        try:
            import matplotlib  # noqa: F401  (drawing only; CI may not have it)
        except ImportError:
            self.skipTest("matplotlib is not installed")
        with tempfile.TemporaryDirectory() as folder:
            written = cs.draw_plans(DATA, self.scene, Path(folder))
            self.assertEqual(len(written), 3)
            for path in written:
                self.assertGreater(Path(path).stat().st_size, 10_000)

    def test_the_neighbours_are_where_their_pieces_are(self):
        # a copy's box must surround its site.json piece's origin (the house's own origin moved onto the lot)
        site = json.loads((cs.ROOT / "unreal/site/site.json").read_text(encoding="utf-8"))
        boxes = [box for name, box in self.scene.neighbours if name.startswith("copy lot")]
        for piece in (p for p in site["pieces"] if p["model"].startswith("site_house_copy")):
            x, y, _ = piece["location_m"]
            self.assertTrue(any(b[0][0] - 0.1 <= x <= b[1][0] + 0.1 and b[0][1] - 0.2 <= y <= b[1][1] + 0.2 for b in boxes),
                            piece["name"])


class TimingTests(unittest.TestCase):
    def test_running_time_about_ninety_seconds(self):
        t = cs.timeline(DATA)
        self.assertTrue(85 <= t["total_s"] <= 95, t["total_s"])  # D010: about 90 s
        self.assertEqual(t["frames"], round(t["total_s"] * 30))
        dissolves = sum(shot["transition_in"] == "dissolve" for shot in DATA["shots"])
        card = next(c for c in DATA["cards"] if "after_shot" in c)["seconds"]
        self.assertAlmostEqual(t["total_s"], sum(s["seconds"] for s in DATA["shots"]) + card - dissolves * DATA["dissolve_s"])

    def test_shots_follow_each_other(self):
        rows = cs.timeline(DATA)["rows"]
        for previous, row, shot in zip(rows, rows[1:], DATA["shots"][1:]):
            overlap = DATA["dissolve_s"] if shot["transition_in"] == "dissolve" else 0.0
            self.assertAlmostEqual(row["start_s"], previous["end_s"] - overlap)

    def test_title_fits_its_shot(self):
        title = next(c for c in DATA["cards"] if c["id"] == "title")
        self.assertLessEqual(title["from_s"] + title["seconds"], SHOTS[title["over_shot"]]["seconds"] - 1)

    def test_every_shot_is_four_to_eight_seconds(self):
        for shot in DATA["shots"]:
            self.assertTrue(4 <= shot["seconds"] <= 8, shot["id"])
            self.assertEqual(rs.frame_count(shot, 30), shot["seconds"] * 30)


class LensTests(unittest.TestCase):
    def test_restrained_lenses(self):
        # the realism brief: restrained wide lenses; 20 mm is the widest (84 degrees across)
        for shot in DATA["shots"]:
            self.assertIn(shot["focal_length_mm"], (20, 24, 28, 50), shot["id"])
        self.assertAlmostEqual(rs.horizontal_fov_deg(20, DATA["filmback_mm"][0]), 84.0, delta=0.1)

    def test_detail_shot_looks_at_the_bowl(self):
        shot = SHOTS["s07-detail"]
        s11 = rs.load(cs.ROOT / "unreal/cinematics/s11_renders.json")
        bowl = next(s for s in s11["shots"] if s["id"] == "close")["look_at_cm"]
        for pose in (shot["start"], shot["end"]):
            self.assertEqual(pose["look_at_cm"], bowl)
            self.assertTrue(100 <= math.dist(pose["location_cm"], bowl) <= 150)


class ScoreTests(unittest.TestCase):
    """scripts/make_score.py: the v2 score's music, as long as the film (D061)."""

    def test_same_chords_as_the_v2_script(self):
        source = (cs.ROOT / "archive/session-scripts/tour/create_music.py").read_text(encoding="utf-8")
        line = next(l for l in source.splitlines() if l.startswith("chords="))
        v2 = [(root, tuple(intervals)) for root, intervals in ast.literal_eval(line.split("=", 1)[1])]
        self.assertEqual(v2, list(ms.V2_CHORDS))
        self.assertIn("beat=60/72", source)

    def test_progression_fills_the_film_and_ends_a_to_d(self):
        chords = ms.progression(91.0)
        self.assertEqual(len(chords), 27)  # 27 bars of 10/3 s end 1 s before 91 s
        self.assertEqual(chords[:18], list(ms.V2_CHORDS))
        self.assertEqual(chords[-2:], [(45, ms.MAJOR), (50, ms.MAJOR)])
        with self.assertRaises(ValueError):
            ms.progression(5.0)

    def test_a_short_render_is_quiet_and_fades(self):
        left, right, scale, bars = ms.render(12.0)
        self.assertEqual((len(left), bars), (12 * ms.RATE, 3))
        peak = max(max(map(abs, left)), max(map(abs, right))) * scale
        self.assertAlmostEqual(peak, ms.PEAK, places=6)
        self.assertEqual((left[0], right[0]), (0.0, 0.0))  # fades in from silence
        self.assertLess(abs(left[-1] * scale), 1e-3)  # and out to it


if __name__ == "__main__":
    unittest.main()
