#!/usr/bin/env python3
"""Offline checks of the S11 step 6 renders: unreal/cinematics/s11_renders.json and the maths in scripts/render_shots.py
that scripts/unreal/render_s11.py uses in Unreal. Run in CI:

    python3 scripts/test_render_s11.py -v

Every camera place (each frame of the clip) is checked against every exported object of the house and every staged
piece, so a camera cannot start inside a wall or pass through furniture. Unreal-side results (placement, read-back
checks, frames) are in the session's reports.
"""

import json
import math
from pathlib import Path
import re
import struct
import tempfile
import unittest
import zlib

import render_shots as rs
import staging_pieces as sp

ROOT = Path(__file__).resolve().parents[1]
DATA = rs.load(ROOT / "unreal/cinematics/s11_renders.json")
LIGHTING = json.loads((ROOT / DATA["lighting"]["file"]).read_text(encoding="utf-8"))
STAGING = json.loads((ROOT / "unreal/staging/staging.json").read_text(encoding="utf-8"))
GROUPS = json.loads((ROOT / "exports/house-v3.1/groups.json").read_text(encoding="utf-8"))
FPS = DATA["frame_rate"]
SHOTS = {shot["id"]: shot for shot in DATA["shots"]}
FLOOR_Z_M = sp.FLOOR_Z


def house_boxes():
    """(name, box) of every exported object of every group, in house metres."""
    boxes = []
    for group in GROUPS["groups"]:
        spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
        record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
        boxes += [(f"{group['id']} {o['name']}", tuple(map(tuple, o["bounds_m"]))) for o in record["objects"] if "bounds_m" in o]
    return boxes


def local_extent(model):
    spec = STAGING["models"][model]
    if spec["source"] == "built":
        return sp.extent(sp.PIECES[model])
    return tuple(map(tuple, spec["local_extent_m"]))


def staging_boxes():
    """(name, box) of every staged piece, its local extent turned and moved as in test_staging."""
    boxes = []
    for piece in STAGING["pieces"]:
        low, high = local_extent(piece["model"])
        x0, y0, x1, y1 = sp.footprint((low, high), piece["location_m"], piece["facing_deg"])
        z = piece["location_m"][2]
        boxes.append((piece["name"], ((x0, y0, z + low[2]), (x1, y1, z + high[2]))))
    return boxes


def write_png(path, width, height, depth=8):
    """A plain RGB PNG (only its header matters to png_info)."""
    channels = 3 * depth // 8
    raw = b"".join(b"\x00" + bytes(width * channels) for _ in range(height))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, depth, 2, 0, 0, 0)
    Path(path).write_bytes(rs.PNG_SIGNATURE + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class DataTests(unittest.TestCase):
    def test_data_is_valid(self):
        self.assertEqual(rs.validate(DATA), [])

    def test_uses_the_approved_look(self):
        look = LIGHTING["looks"][DATA["lighting"]["look"]]
        self.assertEqual((look["ev100"], look["fixtures_on"]), (11.0, False))
        self.assertEqual(DATA["lighting"]["sun_label"], LIGHTING["label_prefix"] + "sun")

    def test_unreal_paths(self):
        self.assertEqual(DATA["map"], GROUPS["persistent_level"])
        self.assertTrue(DATA["sublevel"].startswith("/Game/House/Maps/L_House_"))
        self.assertNotIn(DATA["sublevel"], {LIGHTING["sublevel"], STAGING["sublevel"]} | {g["level"] for g in GROUPS["groups"]})
        self.assertTrue(DATA["content"].startswith("/Game/House/Cinematics/"))
        self.assertNotIn(DATA["label_prefix"], {LIGHTING["label_prefix"], STAGING["label_prefix"]})

    def test_outputs_stay_out_of_git(self):
        self.assertTrue(DATA["output_folder"].startswith("work/"))
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("work/", ignored)

    def test_presets(self):
        for kind in rs.KINDS:
            draft, final = rs.preset_for(DATA, "draft", kind), rs.preset_for(DATA, "final", kind)
            self.assertEqual((draft["spatial_samples"], draft["temporal_samples"], draft["anti_aliasing"]), (1, 1, "tsr"))
            self.assertEqual(final["anti_aliasing"], "none")
            self.assertTrue(final["cinematic_quality"] and final["fully_load_textures"])
        self.assertGreaterEqual(rs.preset_for(DATA, "final", "still")["spatial_samples"], 16)
        self.assertGreaterEqual(rs.preset_for(DATA, "final", "move")["temporal_samples"], 8)
        with self.assertRaises(ValueError):
            rs.preset_for(DATA, "best", "still")

    def test_file_names_match_the_unreal_script(self):
        # check_frames expects "<shot>.NNNN.png"; render_s11.py sets the Movie Render Queue name format.
        source = (ROOT / "scripts/unreal/render_s11.py").read_text(encoding="utf-8")
        self.assertIn('FILE_NAME_FORMAT = "{job_name}.{frame_number}"', source)
        self.assertIn('("zero_pad_frame_numbers", shots_lib.FRAME_DIGITS)', source)


class ValidationTests(unittest.TestCase):
    def changed(self, edit):
        data = json.loads(json.dumps(DATA))
        edit(data)
        return rs.validate(data)

    def test_catches_bad_data(self):
        self.assertTrue(self.changed(lambda d: d["shots"].append(dict(d["shots"][0]))))  # duplicate id and sequence
        self.assertTrue(self.changed(lambda d: d["shots"][1].update(rotation_deg=[0, 0, 0])))  # both aims
        self.assertTrue(self.changed(lambda d: d["shots"][2].update(seconds=12.01)))  # not whole frames
        self.assertTrue(self.changed(lambda d: d["shots"][2].update(focus="look_at")))  # focus pull on a move
        self.assertTrue(self.changed(lambda d: d.update(resolution_px=[1920, 1200])))  # aspect differs from the filmback
        self.assertTrue(self.changed(lambda d: d["presets"]["final"]["still"].update(spatial_samples=0)))
        self.assertTrue(self.changed(lambda d: d["presets"]["draft"]["move"].pop("lod_zero")))
        self.assertTrue(self.changed(lambda d: d.update(content="/Game/Other")))
        self.assertTrue(self.changed(lambda d: d["shots"][2]["end"].update(rotation_deg=[-6, 200, 0])))  # over 180
        self.assertTrue(self.changed(lambda d: d["presets"].pop("final")))
        self.assertTrue(self.changed(lambda d: d["limits"].pop("max_speed_m_s")))
        self.assertTrue(self.changed(lambda d: d["limits"].update(min_clearance_m=-1)))


class LensTests(unittest.TestCase):
    def test_fields_of_view(self):
        width = DATA["filmback_mm"][0]
        for shot_id, want in (("wide", 84.0), ("close", 39.6), ("clip", 73.7)):
            self.assertAlmostEqual(rs.horizontal_fov_deg(SHOTS[shot_id]["focal_length_mm"], width), want, delta=0.1)

    def test_rotation_to(self):
        self.assertEqual([round(v, 9) for v in rs.rotation_to((0, 0, 0), (100, 0, 0))], [0, 0, 0])
        self.assertAlmostEqual(rs.rotation_to((0, 0, 0), (0, 100, 0))[1], 90.0)
        self.assertAlmostEqual(rs.rotation_to((0, 0, 0), (0, -100, 0))[1], -90.0)
        self.assertAlmostEqual(rs.rotation_to((0, 0, 0), (100, 0, 100))[0], 45.0)
        location, target = (540, -1230, 120), (568, -1117, 96)
        pitch, yaw, _ = rs.rotation_to(location, target)
        direction = [t - c for t, c in zip(target, location)]
        length = math.hypot(*direction)
        for got, want in zip(rs.forward(pitch, yaw), direction):
            self.assertAlmostEqual(got, want / length)
        with self.assertRaises(ValueError):
            rs.rotation_to(location, location)

    def test_close_still_looks_at_the_bowl(self):
        shot = SHOTS["close"]
        bowl = next(p for p in STAGING["pieces"] if p["name"] == shot["look_at_piece"])
        low, high = local_extent(bowl["model"])
        x, y, z = rs.unreal_cm(bowl["location_m"])
        target = shot["look_at_cm"]
        self.assertLess(math.hypot(target[0] - x, target[1] - y), 2.0)
        self.assertTrue(z + low[2] * 100 <= target[2] <= z + high[2] * 100)

    def test_close_still_is_sharp_on_the_bowl(self):
        shot = SHOTS["close"]
        distance = rs.focus_distance_cm(shot)
        self.assertAlmostEqual(distance, rs.distance_cm(shot["location_cm"], shot["look_at_cm"]))
        self.assertTrue(100 <= distance <= 150)
        near, far = rs.depth_of_field_cm(shot["focal_length_mm"], shot["aperture_f"], distance)
        self.assertLess(near, distance - 5)
        self.assertGreater(far, distance + 5)
        self.assertLess(far, 300)  # the sink wall, about 3 m away, is soft

    def test_depth_of_field_formula(self):
        # 50 mm at f/8, 0.03 mm circle: hyperfocal 10.47 m; focused there, everything past half of it is sharp.
        hyperfocal = (50 * 50 / (8 * 0.03) + 50) / 10
        near, far = rs.depth_of_field_cm(50, 8, hyperfocal)
        self.assertAlmostEqual(near, hyperfocal / 2, delta=1.0)
        self.assertEqual(far, math.inf)

    def test_focus_off(self):
        self.assertIsNone(rs.focus_distance_cm(SHOTS["wide"]))
        self.assertIsNone(rs.focus_distance_cm(SHOTS["clip"]))


class MotionTests(unittest.TestCase):
    def test_frame_counts(self):
        self.assertEqual(rs.frame_count(SHOTS["wide"], FPS), 1)
        self.assertEqual(rs.frame_count(SHOTS["clip"], FPS), 288)
        self.assertEqual(rs.key_frames(SHOTS["clip"], FPS), (0, 287))

    def test_ends_on_its_keys(self):
        shot = SHOTS["clip"]
        first, last = rs.key_frames(shot, FPS)
        self.assertEqual(rs.pose_at(shot, first, FPS), (list(map(float, shot["start"]["location_cm"])),
                                                         list(map(float, shot["start"]["rotation_deg"]))))
        location, rotation = rs.pose_at(shot, last, FPS)
        self.assertEqual(location, list(map(float, shot["end"]["location_cm"])))
        self.assertEqual(rotation, list(map(float, shot["end"]["rotation_deg"])))
        location, _ = rs.pose_at(shot, (first + last) / 2, FPS)
        self.assertEqual(location, [(a + b) / 2 for a, b in zip(shot["start"]["location_cm"], shot["end"]["location_cm"])])

    def test_smoothstep_peaks_at_one_and_a_half_times_the_average(self):
        self.assertEqual((rs.smoothstep(0), rs.smoothstep(0.5), rs.smoothstep(1)), (0.0, 0.5, 1.0))
        self.assertEqual((rs.smoothstep(-1), rs.smoothstep(2)), (0.0, 1.0))
        step = 1e-6
        self.assertAlmostEqual((rs.smoothstep(0.5 + step) - rs.smoothstep(0.5 - step)) / (2 * step), 1.5, places=6)

    def test_clip_is_slow_and_steady(self):
        profile = rs.motion_profile(SHOTS["clip"], FPS)
        limits = DATA["limits"]
        shot = SHOTS["clip"]
        path = math.dist(shot["start"]["location_cm"], shot["end"]["location_cm"]) / 100
        turn = max(abs(b - a) for a, b in zip(rs.pose_rotation(shot["start"]), rs.pose_rotation(shot["end"])))
        self.assertAlmostEqual(profile["path_m"], path, places=3)
        self.assertAlmostEqual(profile["turn_deg"], turn, places=3)
        self.assertTrue(10 <= profile["seconds"] + 1 / FPS <= 15)  # the plan's 10-15 s clip
        self.assertLessEqual(profile["max_speed_m_s"], limits["max_speed_m_s"])
        self.assertLessEqual(profile["max_turn_deg_s"], limits["max_turn_deg_s"])
        self.assertAlmostEqual(profile["max_speed_m_s"], 1.5 * profile["path_m"] / profile["seconds"], delta=0.005)


class ClearanceTests(unittest.TestCase):
    """Every camera place clear of the house's objects and the staged pieces, inside the ground floor, at eye height."""

    @classmethod
    def setUpClass(cls):
        cls.boxes = house_boxes() + staging_boxes()
        shell = [box for name, box in cls.boxes if name.startswith("01 ")]
        cls.outside = (min(b[0][0] for b in shell), min(b[0][1] for b in shell), max(b[1][0] for b in shell),
                       max(b[1][1] for b in shell))

    def test_boxes_were_read(self):
        self.assertGreater(len(self.boxes), 600)

    def test_no_house_object_hides_behind_the_render_prefix(self):
        # verify_house.py --allow "Render" skips mesh actors whose label starts with it (letters and digits only).
        prefix = re.sub(r"[^a-z0-9]", "", DATA["label_prefix"].lower())
        clash = [n for n, _ in house_boxes() if re.sub(r"[^a-z0-9]", "", n.split(" ", 1)[1].lower()).startswith(prefix)]
        self.assertEqual(clash, [])

    def test_every_camera_place(self):
        limits = DATA["limits"]
        x0, y0, x1, y1 = self.outside
        for shot in DATA["shots"]:
            for point_cm in rs.camera_points_cm(shot, FPS):
                point = rs.house_m(point_cm)
                with self.subTest(shot=shot["id"], point=[round(v, 3) for v in point]):
                    self.assertTrue(x0 < point[0] < x1 and y0 < point[1] < y1, "outside the house")
                    height = point[2] - FLOOR_Z_M
                    self.assertTrue(limits["min_eye_height_m"] <= height <= limits["max_eye_height_m"])
                    gap, name = rs.nearest(point, self.boxes)
                    self.assertGreaterEqual(gap, limits["min_clearance_m"], name)

    def test_box_gap(self):
        box = ((0, 0, 0), (1, 1, 1))
        self.assertEqual(rs.box_gap_m((0.5, 0.5, 0.5), box), 0.0)
        self.assertAlmostEqual(rs.box_gap_m((2, 0.5, 0.5), box), 1.0)
        self.assertAlmostEqual(rs.box_gap_m((2, 2, 1), box), math.sqrt(2))
        self.assertEqual(rs.nearest((0, 0, 0), []), (math.inf, None))


class OutputTests(unittest.TestCase):
    def test_frame_names(self):
        self.assertEqual(rs.frame_name("clip", 7), "clip.0007.png")
        self.assertEqual(rs.expected_files(SHOTS["wide"], FPS), ["wide.0000.png"])
        names = rs.expected_files(SHOTS["clip"], FPS)
        self.assertEqual((len(names), names[0], names[-1]), (288, "clip.0000.png", "clip.0287.png"))
        self.assertTrue(all(re.fullmatch(r"clip\.\d{4}\.png", n) for n in names))

    def test_png_info(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.png"
            write_png(path, 32, 18)
            self.assertEqual(rs.png_info(path), {"width": 32, "height": 18, "bit_depth": 8, "colour_type": 2})
            (Path(folder) / "b.png").write_bytes(b"not a picture at all, just text")
            with self.assertRaises(ValueError):
                rs.png_info(Path(folder) / "b.png")

    def test_check_frames(self):
        shot = {"id": "move", "kind": "move", "seconds": 0.125}  # 3 frames at 24 fps
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            self.assertFalse(rs.check_frames(folder / "absent", shot, FPS, (32, 18))["ok"])
            for frame in range(3):
                write_png(folder / rs.frame_name("move", frame), 32, 18)
            result = rs.check_frames(folder, shot, FPS, (32, 18))
            self.assertTrue(result["ok"], result)
            self.assertEqual((result["expected"], result["found"]), (3, 3))
            write_png(folder / "move.0001.png", 16, 9)
            write_png(folder / "move.0009.png", 32, 18)
            (folder / "move.0002.png").unlink()
            result = rs.check_frames(folder, shot, FPS, (32, 18))
            self.assertFalse(result["ok"])
            self.assertEqual(result["missing"], ["move.0002.png"])
            self.assertEqual(result["extra"], ["move.0009.png"])
            self.assertEqual(result["wrong"], ["move.0001.png: 16x9, 8-bit"])
            write_png(folder / "move.0001.png", 32, 18, depth=16)
            self.assertIn("16-bit", rs.check_frames(folder, shot, FPS, (32, 18))["wrong"][0])


if __name__ == "__main__":
    unittest.main()
