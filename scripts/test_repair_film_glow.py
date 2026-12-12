"""Tests for scripts/repair_film_glow.py on small made-up frames; skipped where numpy, scipy or Pillow is missing."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import numpy as np
    from PIL import Image
    import repair_film_glow as rg
except ImportError:
    rg = None

SIZE = (160, 240)


def scene() -> "np.ndarray":
    """A dark window frame with a paler pane below and to the right of its corner at (60, 80), and a bright lamp."""
    picture = np.full(SIZE + (3,), 30, np.float32)
    picture[60:, 80:] = (120, 110, 100)
    picture[20:30, 200:214] = 250
    return picture


def add_glow(picture, y, x, strength=90.0):
    r = np.hypot(*np.ogrid[-y:SIZE[0] - y, -x:SIZE[1] - x])
    light = np.interp(r, range(len(rg.DISC)), rg.DISC, right=0) * strength
    return np.clip(picture + light[..., None], 0, 255).astype(np.float32)


def write(path, pixels):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.dstack([pixels, np.full(pixels.shape[:2], 255)]).astype(np.uint8)).save(path)


@unittest.skipIf(rg is None, "needs numpy, scipy and Pillow")
class SpotTests(unittest.TestCase):
    def test_a_glow_is_found_where_it_is(self):
        found = rg.candidates(add_glow(scene(), 60, 80), scene())
        self.assertEqual(len(found), 1)
        y, x, shape, glow = found[0]
        self.assertLess(abs(y - 60) + abs(x - 80), 4)
        self.assertGreater(shape, 0.9)
        self.assertGreater(glow, 60)

    def test_a_lamp_in_both_films_is_not_a_glow(self):
        dimmer = scene()
        dimmer[20:30, 200:214] = 235  # the two renders never agree exactly
        self.assertFalse([s for s in rg.candidates(scene(), dimmer) if s[2] >= 0.8])
        self.assertEqual(len(rg.candidates(add_glow(scene(), 60, 80), dimmer)[:1]), 1)

    def test_a_pair_across_a_narrow_post_is_two_glows(self):
        found = rg.candidates(add_glow(add_glow(scene(), 40, 50), 40, 64), scene())
        self.assertEqual(sorted(round(x / 7) for _, x, _, _ in found), [7, 9])
        self.assertTrue(all(abs(y - 40) <= 1 and shape > 0.87 for y, _, shape, _ in found), found)

    def test_a_glow_cut_by_the_pictures_edge_is_found_and_repaired(self):
        for y, x in ((2, 50), (40, 1), (SIZE[0] - 2, 40)):
            final = add_glow(scene(), y, x)
            found = rg.candidates(final, scene())
            self.assertEqual(len(found), 1, (y, x))
            self.assertTrue(rg.is_glow([(0, found[0])]), found)
            fixed = rg.repair(final, scene(), [found[0][:2]])
            self.assertLess(np.abs(fixed - scene())[max(0, y - 8):y + 9, max(0, x - 8):x + 9].max(), 3)

    def test_a_moved_edge_is_not_a_glow(self):
        moved = scene()
        moved[58:60, 80:] = moved[70, 100]
        self.assertFalse([s for s in rg.candidates(moved, scene()) if s[2] >= 0.8])

    def test_the_repair_removes_the_glow_and_nothing_else(self):
        final, draft = add_glow(scene(), 60, 80), scene()
        fixed = rg.repair(final, draft, [(60, 80)])
        away = np.hypot(*np.ogrid[-60:SIZE[0] - 60, -80:SIZE[1] - 80])
        error = np.abs(fixed - scene()).max(2)
        flat = (np.abs(np.arange(SIZE[0]) - 60) > 3)[:, None] & (np.abs(np.arange(SIZE[1]) - 80) > 3)
        self.assertLess(error[(away <= 11) & flat].max(), 2)      # the core, off the softened edges
        self.assertLess(error[away <= 11].max(), 25)              # and on them: 90 to begin with
        np.testing.assert_array_equal(fixed[away > 22], final[away > 22])
        self.assertTrue((np.abs(fixed - final).max(2)[(away > 14) & (away < 18) & flat] <= 20).all())
        np.testing.assert_array_equal(rg.repair(final, draft, []), final)

    def test_two_patches_that_overlap_agree(self):
        final = add_glow(add_glow(scene(), 40, 50), 46, 66)
        fixed = rg.repair(final, scene(), [(40, 50), (46, 66)])
        self.assertLess(np.abs(fixed - scene())[34:52, 44:72].max(), 2)

    def test_the_drafts_own_bright_speck_is_not_copied(self):
        for speck in ((slice(58, 59), slice(78, 79)), (slice(57, 59), slice(77, 79))):
            draft = scene()
            draft[speck] = 255
            self.assertLess(rg.repair(add_glow(scene(), 60, 80), draft, [(60, 80)])[58, 78].max(), 60)

    def test_a_thin_bright_line_in_the_draft_is_kept(self):
        for line in ((slice(None), 76), (56, slice(None))):
            draft = scene()
            draft[line] = 200
            np.testing.assert_array_equal(rg.without_lone_pixels(draft), draft)
            fixed = rg.repair(add_glow(draft, 60, 80), draft, [(60, 80)])
            self.assertGreater(fixed[58 if line[0] != 56 else 56, 76].min(), 110)

    def test_the_repair_keeps_the_finals_brightness(self):
        fixed = rg.repair(add_glow(scene() + 5, 60, 80), scene(), [(60, 80)])
        self.assertLess(np.abs(fixed - (scene() + 5))[50:56, 70:76].max(), 2.5)


@unittest.skipIf(rg is None, "needs numpy, scipy and Pillow")
class TrackTests(unittest.TestCase):
    def test_a_moving_spot_is_one_track_and_its_gap_is_filled(self):
        seen = {n: [(50 + 2 * n, 80 - 3 * n, 0.95, 80.0)] if n not in (4, 5) else [] for n in range(10)}
        joined = rg.tracks(seen)
        self.assertEqual(len(joined), 1)
        self.assertEqual(rg.places(joined)[4], [(58, 68)])
        self.assertEqual(len(rg.places(joined)), 10)

    def test_a_jittering_spot_stays_one_track_over_a_gap(self):
        seen = {0: [(50, 50, 0.95, 80.0)], 1: [(50, 53, 0.95, 80.0)], 6: [(50, 54, 0.95, 80.0)]}
        self.assertEqual(len(rg.tracks({n: seen.get(n, []) for n in range(8)})), 1)

    def test_a_long_gap_ends_a_track_and_neighbours_do_not_mix(self):
        seen = {n: [(50, 50, 0.95, 80.0)] if n in (0, 12) else [] for n in range(14)}
        self.assertEqual(len(rg.tracks(seen)), 2)
        self.assertEqual(sorted(rg.places(rg.tracks(seen))), [0, 12])
        pair = {n: [(50, 50 + n, 0.95, 80.0), (50, 64 + n, 0.95, 80.0)] for n in range(10)}
        self.assertEqual(sorted(len(t) for t in rg.tracks(pair)), [10, 10])

    def test_weak_or_passing_likenesses_are_left_alone(self):
        self.assertFalse(rg.is_glow([(n, (5, 5, 0.75, 90.0)) for n in range(40)]))   # never the shape
        self.assertFalse(rg.is_glow([(n, (5, 5, 0.90, 12.0)) for n in range(40)]))   # never the light
        self.assertFalse(rg.is_glow([(0, (5, 5, 0.88, 30.0))]))                      # one frame, not sure
        self.assertTrue(rg.is_glow([(0, (5, 5, 0.95, 60.0))]))
        self.assertTrue(rg.is_glow([(n, (5, 5, 0.55 if n else 0.9, 30.0)) for n in range(3)]))

    def test_a_stills_faint_spot_counts_when_the_film_has_it_there(self):
        found = [(50, 50, 0.6, 20.0), (90, 90, 0.88, 30.0), (20, 20, 0.9, 70.0)]
        self.assertEqual(rg.still_spots(found, [(54, 47)]), [(50, 50), (20, 20)])


@unittest.skipIf(rg is None, "needs numpy, scipy and Pillow")
class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for n in range(6):
            glow = add_glow(scene(), 60, 80 + n) if n in (0, 1, 3) else scene()  # unseen in frame 2: filled in
            write(self.root / f"final/s01-a/s01-a.{n:04d}.png", glow)
            write(self.root / f"draft/s01-a/s01-a.{n:04d}.png", scene())
        write(self.root / "stills/s01-a/s01-a-still.0002.png", add_glow(scene(), 60, 82))
        write(self.root / "stills/s02-b/s02-b-still.0002.png", scene())  # a shot that is not in this run

    def run_tool(self, *extra):
        return rg.main(["--final", str(self.root / "final"), "--draft", str(self.root / "draft"),
                        "--out", str(self.root / "out"), "--workers", "2", *extra])

    def test_a_whole_run(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*.png")}
        self.assertEqual(self.run_tool("--stills", str(self.root / "stills")), 0)
        self.assertEqual({p: p.read_bytes() for p in before}, before)  # the renders are only read
        report = json.loads((self.root / "out/repair-report.json").read_text())
        self.assertEqual(report["shots"]["s01-a"], {"frames": 6, "frames_changed": 4, "spots": 4})
        self.assertEqual(report["stills"], {"s01-a-still.0002.png": 1})
        for n in range(6):
            name = f"s01-a/s01-a.{n:04d}.png"
            fixed, final = rg.load(self.root / "out" / name), rg.load(self.root / "final" / name)
            self.assertLess(np.abs(fixed - scene())[50:56, 70:76].max(), 2)
            away = np.hypot(*np.ogrid[-60:SIZE[0] - 60, -80 - n:SIZE[1] - 80 - n]) > 24
            np.testing.assert_array_equal(fixed[away], final[away])
        self.assertFalse((self.root / "out.partial").exists())
        self.assertEqual((self.root / "out/s01-a/s01-a.0005.png").read_bytes(),
                         (self.root / "final/s01-a/s01-a.0005.png").read_bytes())  # untouched frames: byte for byte
        with Image.open(self.root / "out/s01-a/s01-a.0000.png") as image:
            self.assertEqual((image.mode, image.size), ("RGBA", (SIZE[1], SIZE[0])))
            self.assertEqual(image.getchannel("A").getextrema(), (255, 255))

    def test_a_shot_to_keep_is_copied_byte_for_byte(self):
        self.run_tool("--keep", "s01-a", "--stills", str(self.root / "stills"))
        for made, source in (("s01-a/s01-a.0001.png", "final/s01-a/s01-a.0001.png"),
                             ("stills/s01-a-still.0002.png", "stills/s01-a/s01-a-still.0002.png")):
            self.assertEqual((self.root / "out" / made).read_bytes(), (self.root / source).read_bytes())
        self.assertTrue(json.loads((self.root / "out/repair-report.json").read_text())["shots"]["s01-a"]["kept"])

    def refused(self, *extra):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()) as said:
            self.run_tool(*extra)
        return said.getvalue()

    def test_nothing_is_replaced(self):
        for name in ("out", "out.partial"):
            (self.root / name).mkdir()
            self.assertIn("nothing is replaced", self.refused())
            (self.root / name).rmdir()

    def test_frames_that_do_not_match_stop_the_run_before_it_writes(self):
        (self.root / "draft/s01-a/s01-a.0003.png").unlink()
        self.assertIn("do not match", self.refused())
        self.assertIn("not in this run", self.refused("--keep", "s09-none"))
        self.assertIn("no final frames", self.refused("--shots", "s09-none"))
        write(self.root / "stills/s01-a/s01-a-still.0003.png", scene())
        self.assertIn("s01-a.0003.png is missing", self.refused("--stills", str(self.root / "stills")))
        self.assertFalse(list(self.root.glob("out*")))

    def test_sizes_and_names_are_checked_before_it_writes(self):
        small = scene()[:-10]
        write(self.root / "stills/s01-a/s01-a-still.0003.png", small)
        self.assertIn("s01-a-still.0003.png: ", self.refused("--stills", str(self.root / "stills")))
        (self.root / "stills/s01-a/s01-a-still.0003.png").unlink()
        write(self.root / "stills/again/s01-a-still.0002.png", scene())
        self.assertIn("more than one still", self.refused("--stills", str(self.root / "stills")))
        write(self.root / "draft/s01-a/s01-a.0000.png", small)
        self.assertIn("but its draft frame has", self.refused())
        self.assertFalse(list(self.root.glob("out*")))

    def test_a_run_that_fails_part_way_is_not_taken_for_complete(self):
        (self.root / "draft/s01-a/s01-a.0003.png").write_bytes(b"not a picture")
        with self.assertRaises(Exception):
            self.run_tool()
        self.assertFalse((self.root / "out").exists())


if __name__ == "__main__":
    unittest.main()
