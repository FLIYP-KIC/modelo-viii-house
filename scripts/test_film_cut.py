#!/usr/bin/env python3
"""Tests of the film's cut list (scripts/film_cut.py) and its assembly (scripts/assemble_film.swift), S19 step 3:

    python3 scripts/test_film_cut.py -v

The cut list's tests are standard Python and run in CI. The assembly test makes a whole made-up film on a Mac (small
coloured frames for all 14 shots and a 91-second test tone), assembles it with Swift and checks the decoded file; it
is skipped where Swift or macOS is missing (CI runs on Linux).
"""

import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zlib

import cinematic_shots as cs
import film_cut as fc
import render_shots as rs

ROOT = Path(__file__).resolve().parents[1]
DATA = cs.load()
FPS = DATA["frame_rate"]
SMALL = [64, 36]
SWIFT = shutil.which("swift")


def write_colour_png(path: Path, width: int, height: int, rgb) -> None:
    """A solid-colour 8-bit RGB PNG."""
    row = b"\x00" + bytes(rgb) * width
    body = zlib.compress(row * height)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(rs.PNG_SIGNATURE + chunk(b"IHDR", header) + chunk(b"IDAT", body) + chunk(b"IEND", b""))


def shot_colour(number: int) -> tuple:
    """The made-up frames' colour for the shot at this index: each shot its own."""
    return (40 + 15 * number, 200 - 10 * number, 90 + 8 * number)


def write_frames(root: Path, size, skip=()) -> None:
    """Every frame of every shot, each shot its own colour; `skip` leaves out (shot id, frame) pairs."""
    for number, shot in enumerate(DATA["shots"]):
        folder = root / shot["id"]
        folder.mkdir(parents=True)
        colour = shot_colour(number)
        for frame in range(rs.frame_count(shot, FPS)):
            if (shot["id"], frame) not in skip:
                write_colour_png(folder / rs.frame_name(shot["id"], frame), size[0], size[1], colour)


def write_tone(path: Path, seconds: float, rate=48000, channels=2, width=2) -> None:
    """A quiet 220 Hz tone (about -14 dBFS), in the score's format by default."""
    frames = int(round(seconds * rate))
    peak = 0.2 * (2 ** (8 * width - 1) - 1)
    samples = bytearray()
    for i in range(frames):
        value = struct.pack("<h", int(peak * math.sin(2 * math.pi * 220 * i / rate))) if width == 2 else b"\x80"
        samples += value * channels
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(width)
        wav.setframerate(rate)
        wav.writeframes(bytes(samples))


class RampTests(unittest.TestCase):
    def test_ramp(self):
        self.assertEqual(fc.ramp(1.0, 1.0, 5.0, 0.5), 0.0)
        self.assertAlmostEqual(fc.ramp(1.25, 1.0, 5.0, 0.5), 0.5)
        self.assertEqual(fc.ramp(3.0, 1.0, 5.0, 0.5), 1.0)
        self.assertAlmostEqual(fc.ramp(4.75, 1.0, 5.0, 0.5), 0.5)
        self.assertEqual(fc.ramp(5.0, 1.0, 5.0, 0.5), 0.0)
        self.assertEqual(fc.ramp(9.0, 1.0, 5.0, 0.5), 0.0)


class CutTests(unittest.TestCase):
    ROWS = fc.cut_frames(DATA)

    def test_length_is_the_films(self):
        self.assertEqual(len(self.ROWS), 2730)  # 86 s of shots and the 5 s card at 30 fps
        self.assertEqual(len(self.ROWS), cs.timeline(DATA)["frames"])

    def test_every_shot_frame_in_order_once(self):
        pictures = [row["picture"] for row in self.ROWS[:2580]]
        want = [f"{shot['id']}/{rs.frame_name(shot['id'], frame)}" for shot in DATA["shots"]
                for frame in range(rs.frame_count(shot, FPS))]
        self.assertEqual(pictures, want)
        spans = fc.shot_spans(DATA)
        self.assertEqual([s["start_frame"] for s in spans][:3], [0, 240, 420])  # 8 s, then 6 s
        self.assertEqual(spans[-1]["start_frame"] + spans[-1]["frames"], 2580)

    def test_fades_in_from_black_over_the_first_second(self):
        alphas = [row["picture_alpha"] for row in self.ROWS[:31]]
        self.assertEqual(alphas[0], 0.0)
        self.assertAlmostEqual(alphas[15], 0.5)
        self.assertEqual(alphas[30], 1.0)
        self.assertTrue(all(a < b for a, b in zip(alphas[:30], alphas[1:31])))
        self.assertTrue(all(row["picture_alpha"] == 1.0 for row in self.ROWS[30:2580]))  # straight cuts after

    def test_title_from_one_and_a_half_seconds_for_four(self):
        title = [row["title_alpha"] for row in self.ROWS]
        shown = [i for i, alpha in enumerate(title) if alpha > 0]
        self.assertEqual((shown[0], shown[-1]), (46, 164))  # 1.5 s is frame 45 (alpha 0); 5.5 s is frame 165
        self.assertTrue(all(title[i] == 1.0 for i in range(68, 143)))  # held between the 0.75 s fades
        self.assertTrue(all(alpha == 0 for alpha in title[165:]))

    def test_end_card_fades_in_over_the_last_picture_and_out_to_black(self):
        card = self.ROWS[2580:]
        self.assertEqual(len(card), 150)
        last = f"s14-aerial-out/{rs.frame_name('s14-aerial-out', 239)}"
        self.assertTrue(all(row["picture"] == last for row in card[:29]))  # the camera has come to rest
        self.assertTrue(all(row["picture"] is None and row["picture_alpha"] == 0 for row in card[29:]))
        for row in card[:30]:
            self.assertAlmostEqual(row["picture_alpha"] + row["card_alpha"], 1.0, places=3)
        self.assertGreater(card[0]["card_alpha"], 0)  # the card's first frame is not the last shot frame again
        self.assertAlmostEqual(card[14]["picture_alpha"], 0.5)
        self.assertTrue(all(row["card_alpha"] == 1.0 for row in card[29:120]))
        self.assertTrue(all(a > b for a, b in zip([r["card_alpha"] for r in card[120:]], [r["card_alpha"] for r in card[121:]])))
        self.assertEqual(card[-1], {"picture": None, "picture_alpha": 0.0, "title_alpha": 0.0, "card_alpha": 0.0})
        self.assertTrue(all(row["card_alpha"] == 0 for row in self.ROWS[:2580]))

    def test_sheet(self):
        sheet = fc.sheet_frames(DATA)
        self.assertEqual(len(sheet), 16)
        self.assertEqual(sheet[0], {"frame": 105, "label": "title"})  # 1.5 + 2 s
        self.assertEqual(sheet[1], {"frame": 119, "label": "1 s01-aerial"})  # (240 - 1) // 2, as the stills
        living = next(s for s in sheet if s["label"] == "4 s04-living")
        self.assertEqual(living["frame"], 600 + 104)  # the still's frame (RenderRouteTests)
        self.assertEqual(sheet[-1], {"frame": 2655, "label": "end card"})
        self.assertGreater(self.ROWS[105]["title_alpha"], 0.9)
        self.assertEqual(self.ROWS[2655]["card_alpha"], 1.0)

    def test_probes(self):
        probes = {p["frame"]: p["label"] for p in fc.probe_frames(DATA)}
        for frame in (0, 15, 30, 2579, 2580, 2594, 2729):
            self.assertIn(frame, probes)
        self.assertEqual(probes[0], "first frame; s01-aerial first")  # one entry per frame
        self.assertEqual(len([label for label in probes.values() if label.endswith(" last")]), 14)
        self.assertAlmostEqual(self.ROWS[2594]["picture_alpha"], 0.5)

    def test_dissolve_is_refused(self):
        data = json.loads(json.dumps(DATA))
        data["shots"][3]["transition_in"] = "dissolve"
        with self.assertRaises(ValueError):
            fc.cut_frames(data)


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        write_frames(cls.root / "frames", SMALL, skip={("s09-stair", 17)})
        write_tone(cls.root / "score.wav", 91.0)
        write_tone(cls.root / "short.wav", 60.0)
        write_tone(cls.root / "mono.wav", 91.0, channels=1)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_missing_frame_stops_it(self):
        cut, problems = fc.build_cut(DATA, self.root / "frames", self.root / "score.wav", SMALL)
        self.assertIsNone(cut)
        self.assertEqual(len(problems), 1)
        self.assertIn("s09-stair", problems[0])
        self.assertIn(rs.frame_name("s09-stair", 17), problems[0])

    def test_complete_frames_make_a_cut(self):
        write_colour_png(self.root / "frames/s09-stair" / rs.frame_name("s09-stair", 17), *SMALL, (1, 2, 3))
        try:
            cut, problems = fc.build_cut(DATA, self.root / "frames", self.root / "score.wav", SMALL)
            self.assertEqual(problems, [])
            self.assertEqual(cut["expected"], {"frames": 2730, "duration_s": 91.0, "audio_s": 91.0})
            self.assertEqual(cut["size_px"], SMALL)
            self.assertEqual(cut["title"]["lines"], ["Modelo VIII", "Santa Isabel, Puerto Rico"])
            self.assertEqual(cut["card"]["lines"][0], "Modelo VIII")
            self.assertEqual(cut["audio_bitrate_bps"], 192000)
            self.assertEqual(cut["video_bitrate_bps"], 20_000_000)
            self.assertEqual(cut["proxy"], {"size_px": [640, 360], "video_bitrate_bps": 2_000_000})
            self.assertEqual(len(cut["probes"]), len(fc.probe_frames(DATA)))
            self.assertEqual(cut["music"]["channels"], 2)
            self.assertEqual(len(cut["frames"]), 2730)
            wrong, problems = fc.build_cut(DATA, self.root / "frames", self.root / "score.wav", [128, 72])
            self.assertIsNone(wrong)  # frames of another size
            self.assertEqual(len(problems), 14)
        finally:
            (self.root / "frames/s09-stair" / rs.frame_name("s09-stair", 17)).unlink()

    def test_music_must_fit_the_film(self):
        _, problems = fc.build_cut(DATA, self.root / "frames", self.root / "short.wav", SMALL)
        self.assertTrue(any("the music is 60.0 s" in p for p in problems), problems)
        _, problems = fc.build_cut(DATA, self.root / "frames", self.root / "mono.wav", SMALL)
        self.assertTrue(any("1 channels" in p for p in problems), problems)
        _, problems = fc.build_cut(DATA, self.root / "frames", self.root / "none.wav", SMALL)
        self.assertTrue(any("not a readable WAV" in p for p in problems), problems)

    def test_command_line_never_replaces(self):
        out = self.root / "exists.json"
        out.write_text("{}")
        self.assertEqual(fc.main(["--frames", str(self.root / "frames"), "--out", str(out), "--size", "64x36"]), 1)
        self.assertEqual(out.read_text(), "{}")
        self.assertEqual(fc.main(["--frames", str(self.root / "frames"), "--out", str(self.root / "cut.txt")]), 1)


@unittest.skipUnless(sys.platform == "darwin" and SWIFT, "needs Swift and macOS (AVFoundation)")
class AssemblyTests(unittest.TestCase):
    """The whole made-up film through scripts/assemble_film.swift, decoded back."""
    SIZE = [192, 108]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        write_frames(cls.root / "frames", cls.SIZE)
        write_tone(cls.root / "score.wav", 91.0)
        cls.cut = cls.root / "cut.json"
        code = fc.main(["--frames", str(cls.root / "frames"), "--music", str(cls.root / "score.wav"),
                        "--out", str(cls.cut), "--size", "192x108"])
        assert code == 0, "film_cut failed"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def assemble(self, cut, name, *extra):
        out = self.root / f"{name}.mp4"
        report = self.root / f"{name}-report.json"
        run = subprocess.run([SWIFT, str(ROOT / "scripts/assemble_film.swift"), "--cut", str(cut), "--out", str(out),
                              "--report", str(report), *extra], capture_output=True, text=True, timeout=900)
        return run, out, report

    def test_film_assembles_and_decodes(self):
        sheet = self.root / "sheet.jpg"
        run, out, report_path = self.assemble(self.cut, "film", "--sheet", str(sheet))
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])
        report = json.loads(report_path.read_text())
        self.assertEqual(report["status"], "passed", [c for c in report["checks"] if c["status"] != "passed"])
        self.assertEqual(report["decoded_frames"], 2730)
        self.assertEqual(report["size_px"], self.SIZE)
        self.assertAlmostEqual(report["video_duration_s"], 91.0, places=2)
        self.assertAlmostEqual(report["audio_decoded_s"], 91.0, delta=0.05)
        self.assertEqual((report["audio_channels"], report["audio_sample_rate_hz"]), (2, 48000))
        self.assertGreater(report["audio_peak_dbfs"], -20)
        self.assertLess(report["first_frame_mean_luma"], 0.01)
        self.assertGreater(report["card_frame_max_luma"], 0.75)  # full size: the text is white
        self.assertEqual(len(report["sheet_frames"]), 16)
        self.assertEqual(report["video_bitrate_bps"], 20_000_000)
        self.check_pictures(report)
        self.assertTrue(out.is_file() and sheet.is_file())
        # an existing file is never replaced
        again, _, _ = self.assemble(self.cut, "film")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("exists", again.stderr)
        self.assertEqual(json.loads(report_path.read_text())["status"], "passed")  # the first report is kept

    def check_pictures(self, report):
        """The decoded colours: every shot in its place, the fades at the right strength, the title drawn."""
        probes = {p["frame"]: p for p in report["probes"]}
        spans = fc.shot_spans(DATA)

        def near(frame, colour, scale=1.0, tolerance=6):
            got = probes[frame]["mean_rgb"]
            want = [scale * c for c in colour]
            self.assertTrue(all(abs(g - w) <= tolerance for g, w in zip(got, want)),
                            f"frame {frame} ({probes[frame]['label']}): {got}, expected about {want}")

        for number, span in enumerate(spans):
            last = span["start_frame"] + span["frames"] - 1
            near(last, shot_colour(number))  # each shot's last frame shows that shot
            if number:
                near(span["start_frame"], shot_colour(number))  # and the cut lands on the next shot's first
        near(15, shot_colour(0), 0.5)  # half way through the fade in
        near(30, shot_colour(0))
        near(2580, shot_colour(13), 29 / 30, tolerance=8)  # the end card starts over the held picture
        near(2594, shot_colour(13), 0.5, tolerance=14)  # half way across, the card's text half drawn over it
        self.assertLess(probes[2594]["mean_luma"], probes[2579]["mean_luma"])
        self.assertGreater(probes[105]["max_luma"], probes[239]["max_luma"] + 0.2)  # the title is drawn over shot 1
        self.assertLess(probes[105]["max_luma"] - probes[239]["max_luma"], 1)
        self.assertEqual(report["black_frames"], [0, 2729])
        self.assertLess(report["black_frames_max_mean_luma"], 0.01)

    def test_proxy_size(self):
        run, out, report_path = self.assemble(self.cut, "proxy", "--size", "64x36", "--bitrate", "200000")
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])
        self.assertEqual(json.loads(report_path.read_text())["size_px"], [64, 36])

    def test_missing_font_stops_it_and_leaves_no_file(self):
        cut = json.loads(self.cut.read_text())
        cut["card"]["type"]["line_font"] = "NoSuchFont-Regular"
        bad = self.root / "bad-font.json"
        bad.write_text(json.dumps(cut))
        run, out, _ = self.assemble(bad, "bad-font")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("NoSuchFont-Regular", run.stderr)
        self.assertFalse(out.exists())

    def test_shots_swapped_are_caught(self):
        """The colour check is not blind: shot 6 drawn from shot 5's frames fails it."""
        cut = json.loads(self.cut.read_text())
        kitchen = next(span for span in fc.shot_spans(DATA) if span["id"] == "s06-kitchen")
        for row in cut["frames"][kitchen["start_frame"]:kitchen["start_frame"] + kitchen["frames"]]:
            row["picture"] = row["picture"].replace("s06-kitchen", "s05-dining")  # dining has as many frames
        bad = self.root / "swapped.json"
        bad.write_text(json.dumps(cut))
        run, _, report_path = self.assemble(bad, "swapped")
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])  # the file itself is sound
        with self.assertRaisesRegex(AssertionError, "s06-kitchen"):
            self.check_pictures(json.loads(report_path.read_text()))

    def test_path_outside_the_frames_is_refused(self):
        cut = json.loads(self.cut.read_text())
        cut["frames"][5]["picture"] = "../outside.png"
        bad = self.root / "bad-path.json"
        bad.write_text(json.dumps(cut))
        run, out, _ = self.assemble(bad, "bad-path")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("inside frames_root", run.stderr)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
