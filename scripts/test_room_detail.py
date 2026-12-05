#!/usr/bin/env python3
"""Offline checks of the S11 reference-room geometry (scripts/room_detail.py), run in CI:

    python3 scripts/test_room_detail.py -v

The cabinet bounds below are the v3 model's (build_v3.py before S11 step 2); a test ties them to the committed build
record. What Blender makes of these boxes is checked by the room audit (evidence/v3/room-audit-*.json) and the
session's pictures, not here.
"""

import json
from pathlib import Path
import unittest

import room_detail as rd

V3_BOUNDS = {  # as Blender reports them: the v2 cabinets sit up to 0.4 mm off the drawn values
    "Kitchen sink base": ((4.569968, 8.788401, 0.0), (7.5184, 9.422384, 0.86868)),
    "Kitchen right base": ((6.882384, 9.422384, 0.0), (7.5184, 9.906, 0.86868)),
    "Kitchen tall cabinet | appliance housing": ((6.882, 9.906, 0.0), (7.518, 10.668, 2.286)),
    "Kitchen wall cabinet | over refrigerator": ((6.882, 10.668, 1.829), (7.518, 11.633, 2.286)),
    "Kitchen wall cabinets | right wall": ((7.213, 9.093, 1.524), (7.518, 9.906, 2.286)),
    "Kitchen wall cabinets | sink wall": ((4.570, 8.788, 1.524), (7.518, 9.093, 2.286)),
}
ISLAND_OUTLINE = ((4.315968, 10.414, 0.0), (5.890768, 11.43, 0.86868))
MM = 0.0005
RECORD = Path(__file__).resolve().parents[1] / "evidence/v3/build-v3-record.json"
BOWLS = (  # Kitchen sink v2 | bowl 1 and 2, untouched by build_v3.py (group 09 export record)
    ((5.329936, 8.921495, 0.77724), (5.6896, 9.348216, 0.92202)),
    ((5.76072, 8.921495, 0.77724), (6.120384, 9.348216, 0.92202)),
)


def boxes_meet(a, b, clearance=0.0):
    return all(a[0][i] < b[1][i] - clearance and b[0][i] < a[1][i] - clearance for i in range(3))


def bounds(boxes):
    return (tuple(min(b[0][i] for b in boxes) for i in range(3)), tuple(max(b[1][i] for b in boxes) for i in range(3)))


def all_cabinets():
    """(spec, low, high) for every rebuilt cabinet, the island with its new cabinet bounds."""
    _, cabinet, spec = rd.island(*ISLAND_OUTLINE)
    return [(c, *V3_BOUNDS[c.name]) for c in rd.CABINETS] + [(spec, *cabinet)]


def facing(spec):
    return rd.AXIS[spec.facing[1]], 1.0 if spec.facing[0] == "+" else -1.0


class Cabinets(unittest.TestCase):
    def test_every_cabinet_keeps_its_bounds(self):
        for spec, low, high in all_cabinets():
            with self.subTest(cabinet=spec.name):
                carcass, _ = rd.cabinet_boxes(spec, low, high)
                got_low, got_high = bounds(carcass)
                for got, want in zip(got_low + got_high, low + high):
                    self.assertAlmostEqual(got, want, delta=1e-9)

    def test_fronts_fill_the_fronted_run_leaving_only_reveals(self):
        for spec, low, high in all_cabinets():
            with self.subTest(cabinet=spec.name):
                a = rd.AXIS[spec.facing[1]]
                run = spec.run or (low[1 - a], high[1 - a])
                bottom = rd.KICK_HEIGHT if spec.kick else low[2]
                covered = sum((f.run[1] - f.run[0]) * (f.z[1] - f.z[0]) for f in spec.fronts)
                covered += sum((u[1] - u[0]) * (z[1] - z[0]) for u, z in spec.openings)
                self.assertAlmostEqual(covered, (run[1] - run[0]) * (high[2] - bottom), delta=0.001)  # within the 0.4 mm offsets

    def test_fronts_sit_flush_with_the_front_plane_and_the_body_behind_them(self):
        for spec, low, high in all_cabinets():
            with self.subTest(cabinet=spec.name):
                a, sign = facing(spec)
                plane = high[a] if sign > 0 else low[a]
                carcass, _ = rd.cabinet_boxes(spec, low, high)
                fronts = carcass[-len(spec.fronts):]
                for f in fronts:
                    outer = f[1][a] if sign > 0 else f[0][a]
                    self.assertAlmostEqual(outer, plane, delta=1e-9)
                    self.assertAlmostEqual(f[1][a] - f[0][a], rd.FRONT, delta=1e-9)
                body = carcass[0]
                self.assertAlmostEqual(body[1][a] if sign > 0 else body[0][a], plane - sign * rd.FRONT, delta=1e-9)

    def test_handles_stand_proud_of_their_own_front(self):
        for spec, low, high in all_cabinets():
            with self.subTest(cabinet=spec.name):
                a, sign = facing(spec)
                plane = high[a] if sign > 0 else low[a]
                _, handles = rd.cabinet_boxes(spec, low, high)
                self.assertEqual(len(handles), 3 * sum(1 for f in spec.fronts if f.handle))
                for h in handles:
                    near, far = (h[0][a], h[1][a]) if sign > 0 else (-h[1][a], -h[0][a])
                    start = plane if sign > 0 else -plane
                    self.assertGreaterEqual(near, start - 1e-9)
                    self.assertLessEqual(far, start + rd.REACH + 1e-9)
                    inside_a_front = any(f.run[0] - MM <= h[0][1 - a] and h[1][1 - a] <= f.run[1] + MM
                                         and f.z[0] - MM <= h[0][2] and h[1][2] <= f.z[1] + MM for f in spec.fronts)
                    self.assertTrue(inside_a_front, f"handle box {h} is not within one front")

    def test_bounds_here_match_the_build_record(self):
        """The record logs each rebuilt cabinet's bounds (rounded to 0.1 mm) and the island's v2 outline."""
        changes = json.loads(RECORD.read_text(encoding="utf-8"))["changes"]
        rebuilt = {c["object"]: c["before"] for c in changes if c["fix"] == "D026" and c["action"].startswith("rebuilt with")}
        for name, (low, high) in V3_BOUNDS.items():
            with self.subTest(cabinet=name):
                for got, want in zip(rebuilt[name][0] + rebuilt[name][1], low + high):
                    self.assertAlmostEqual(got, want, delta=MM)
        island = next(c["before"] for c in changes if c["fix"] == "F-27" and c["object"] == "Kitchen island")
        for got, want in zip(island[0] + island[1], ISLAND_OUTLINE[0] + ISLAND_OUTLINE[1]):
            self.assertAlmostEqual(got, want, delta=MM)

    def test_handles_clear_every_other_cabinet(self):
        built = [(spec.name, *rd.cabinet_boxes(spec, low, high)) for spec, low, high in all_cabinets()]
        for name, _, handles in built:
            for other, carcass, _ in built:
                if other == name:
                    continue
                with self.subTest(handles=name, cabinet=other):
                    self.assertFalse(any(boxes_meet(h, c) for h in handles for c in carcass))

    def test_drawer_pulls_follow_the_drawer_depth(self):
        stack = rd.drawers((0.0, 0.5), (0.102, 0.355, 0.529))
        self.assertEqual([f.handle for f in stack], [("pull", "top"), ("pull", "middle")])

    def test_toe_kick_turns_the_corner_behind_the_right_base(self):
        spec = rd.CABINETS[0]
        carcass, _ = rd.cabinet_boxes(spec, *V3_BOUNDS[spec.name])
        kicks = [b for b in carcass if b[1][2] <= rd.KICK_HEIGHT + 1e-9]
        forward = [b for b in kicks if b[1][1] > 9.422 - 1e-9]
        self.assertEqual(len(forward), 1)
        self.assertAlmostEqual(forward[0][0][0], 6.882 + rd.KICK_SETBACK, delta=1e-9)  # the drawn run end, 6.882

    def test_the_tall_cabinet_is_open_where_elevation_2_draws_the_oven_and_microwave(self):
        spec = next(c for c in rd.CABINETS if c.name == "Kitchen tall cabinet | appliance housing")
        self.assertEqual(spec.openings, (((9.906, 10.668), (0.442, 1.626)),))
        carcass, handles = rd.cabinet_boxes(spec, *V3_BOUNDS[spec.name])
        opening = ((6.882, 9.906 + MM, 0.442 + MM), (6.882 + rd.FRONT - MM, 10.668 - MM, 1.626 - MM))
        self.assertFalse(any(boxes_meet(b, opening) for b in carcass + handles), "something fills the opening")

    def test_an_opening_over_a_front_is_refused(self):
        bad = rd.Cabinet("test", "+y", None, False, (rd.Front((0.0, 1.0), (0.0, 0.5)),), openings=(((0.5, 1.0), (0.4, 1.0)),))
        with self.assertRaises(ValueError):
            rd.cabinet_boxes(bad, (0.0, 0.0, 0.0), (1.0, 0.6, 1.0))

    def test_overlapping_fronts_are_refused(self):
        bad = rd.Cabinet("test", "+y", None, False, (rd.Front((0.0, 0.6), (0.0, 1.0)), rd.Front((0.5, 1.0), (0.0, 1.0))))
        with self.assertRaises(ValueError):
            rd.cabinet_boxes(bad, (0.0, 0.0, 0.0), (1.0, 0.3, 1.0))

    def test_a_front_outside_the_cabinet_is_refused(self):
        bad = rd.Cabinet("test", "-x", None, True, (rd.Front((0.0, 1.0), (0.0, 1.0)),))
        with self.assertRaises(ValueError):
            rd.cabinet_boxes(bad, (0.0, 0.0, 0.0), (0.6, 1.0, 1.0))  # the front reaches into the toe kick


class Island(unittest.TestCase):
    def test_top_takes_the_drawn_outline_and_the_cabinet_sits_inside_it(self):
        (top_low, top_high), (low, high), spec = rd.island(*ISLAND_OUTLINE)
        self.assertEqual((top_low, top_high), (ISLAND_OUTLINE[0][:2], ISLAND_OUTLINE[1][:2]))
        self.assertAlmostEqual(high[0] - low[0], 5 * rd.FOOT, delta=1e-9)
        self.assertAlmostEqual(high[1] - low[1], 2 * rd.FOOT, delta=1e-9)
        self.assertAlmostEqual(low[1] - top_low[1], rd.INCH, delta=1e-9)                       # aisle side
        self.assertAlmostEqual(top_high[1] - high[1], 1 * rd.FOOT + 3 * rd.INCH, delta=1e-9)  # seating overhang
        self.assertAlmostEqual(low[0] - top_low[0], rd.INCH, delta=1e-9)
        self.assertEqual(spec.facing, "-y")

    def test_a_different_outline_is_refused(self):
        with self.assertRaises(ValueError):
            rd.island((0.0, 0.0, 0.0), (1.6, 1.2, 0.869))


class Bands(unittest.TestCase):
    def test_inside_corner_is_mitred_inwards(self):
        (_, _, c, d), (e, _, _, h) = rd.band_footprints(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), False, 0.01)
        self.assertEqual(d, (0.0, 0.01))
        self.assertEqual(c, (0.99, 0.01))
        self.assertEqual((e, h), ((1.0, 0.0), (0.99, 0.01)))

    def test_outside_corners_of_a_stub_are_mitred_outwards(self):
        quads = rd.band_footprints(((0.0, 0.0), (0.0, 1.0), (0.2, 1.0), (0.2, 0.0)), True, 0.01)
        self.assertEqual(len(quads), 4)
        self.assertEqual(quads[0][3], (-0.01, -0.01))
        self.assertEqual(quads[1][3], (-0.01, 1.01))

    def test_every_tile_base_line_is_valid_and_on_the_room_side(self):
        for name, (points, closed) in rd.TILE_BASE.items():
            with self.subTest(line=name):
                quads = rd.band_footprints(points, closed, rd.TILE_BASE_PROUD)
                self.assertEqual(len(quads), len(points) if closed else len(points) - 1)
                for (x0, y0), (x1, y1), (x2, y2), _ in quads:
                    cross = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
                    self.assertGreater(cross, 0, "the offset side must be on the segment's left, in the room")

    def test_a_diagonal_wall_is_refused(self):
        with self.assertRaises(ValueError):
            rd.band_footprints(((0.0, 0.0), (1.0, 1.0)), False, 0.01)


class Backsplash(unittest.TestCase):
    def test_band_and_tile_split_the_panel(self):
        band, tile = rd.backsplash_parts((4.570, 8.788, 0.914), (7.518, 8.800, 1.524))
        self.assertAlmostEqual(band[1][2] - band[0][2], 4 * rd.INCH, delta=1e-9)
        self.assertAlmostEqual(tile[1][2] - tile[0][2], 1 * rd.FOOT + 8 * rd.INCH, delta=0.0005)
        self.assertEqual(band[1][:2], tile[1][:2])

    def test_a_panel_of_another_height_is_refused(self):
        with self.assertRaises(ValueError):
            rd.backsplash_parts((0.0, 0.0, 0.914), (1.0, 0.012, 1.5))


def volume(boxes):
    return sum((b[1][0] - b[0][0]) * (b[1][1] - b[0][1]) * (b[1][2] - b[0][2]) for b in boxes)


class SinkBase(unittest.TestCase):
    """D027 (F-30): the sink base's body is cut away under its bowls."""

    def setUp(self):
        self.spec = next(c for c in rd.CABINETS if c.name == "Kitchen sink base")
        self.low, self.high = V3_BOUNDS[self.spec.name]
        self.cut = rd.sink_cutout(BOWLS)
        self.full, self.full_handles = rd.cabinet_boxes(self.spec, self.low, self.high)
        self.carcass, self.handles = rd.cabinet_boxes(self.spec, self.low, self.high, self.cut)

    def test_bowls_here_match_the_export_record(self):
        root = Path(__file__).resolve().parents[1]
        spec = json.loads((root / "exports/house-v3.1/09-fixtures/export-spec.json").read_text(encoding="utf-8"))
        record = json.loads((root / spec["output_record"]).read_text(encoding="utf-8"))
        found = {o["name"]: o["bounds_m"] for o in record["objects"] if "bounds_m" in o}  # empties have none
        for name, (low, high) in zip(rd.SINK_BOWLS[self.spec.name], BOWLS):
            with self.subTest(bowl=name):
                for got, want in zip(found[name][0] + found[name][1], low + high):
                    self.assertAlmostEqual(got, want, delta=MM)

    def test_no_carcass_box_reaches_into_a_bowl(self):
        for bowl in BOWLS:
            for part in self.carcass:
                self.assertFalse(boxes_meet(part, bowl), f"{part} meets {bowl}")

    def test_the_uncut_body_did_reach_into_the_bowls(self):
        self.assertTrue(any(boxes_meet(part, bowl) for part in self.full for bowl in BOWLS))

    def test_the_cut_keeps_bounds_fronts_and_handles(self):
        self.assertEqual(bounds(self.carcass), bounds(self.full))
        self.assertEqual(self.handles, self.full_handles)
        fronts = len(self.spec.fronts)
        self.assertEqual(self.carcass[-fronts:], self.full[-fronts:])

    def test_the_body_loses_exactly_the_cut_and_its_parts_do_not_overlap(self):
        (cl, ch) = self.cut
        removed = (ch[0] - cl[0]) * (ch[1] - cl[1]) * (self.high[2] - cl[2])
        self.assertAlmostEqual(volume(self.full) - volume(self.carcass), removed, places=9)
        body = self.carcass[:5]
        for i, a in enumerate(body):
            for b in body[i + 1:]:
                self.assertFalse(boxes_meet(a, b), f"{a} overlaps {b}")

    def test_a_cut_that_stops_short_or_leaves_the_body_is_refused(self):
        for cut in (((5.3, 8.9, 0.5), (6.1, 9.3, 0.8)),     # stops below the body's top
                    ((4.0, 8.9, 0.77), (6.1, 9.3, 0.93)),    # past the cabinet's end
                    ((5.3, 8.7, 0.77), (6.1, 9.3, 0.93))):   # through the back
            with self.subTest(cut=cut), self.assertRaises(ValueError):
                rd.cabinet_boxes(self.spec, self.low, self.high, cut)

    def test_a_sink_needs_a_bowl(self):
        with self.assertRaises(ValueError):
            rd.sink_cutout([])


if __name__ == "__main__":
    unittest.main()
