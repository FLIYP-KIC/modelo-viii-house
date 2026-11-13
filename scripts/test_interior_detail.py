#!/usr/bin/env python3
"""Offline checks of the S12 interior geometry (scripts/interior_detail.py), run in CI:

    python3 scripts/test_interior_detail.py -v

The wall faces below are the v3 model's (export records before S12 step 2). What Blender makes of these boxes is
checked by the room audit (evidence/v3/room-audit-*.json) and the session's pictures, not here.
"""
import unittest

import interior_detail as idt
import room_detail

MM = 0.0005


def boxes_meet(a, b):
    return all(a[0][i] < b[1][i] - MM and b[0][i] < a[1][i] - MM for i in range(3))


def no_overlaps(test, boxes, label):
    for i, a in enumerate(boxes):
        test.assertTrue(all(a[0][k] < a[1][k] for k in range(3)), f"{label}: empty box {a}")
        for b in boxes[i + 1:]:
            test.assertFalse(boxes_meet(a, b), f"{label}: {a} and {b} overlap")


def inside(box, low, high):
    return all(low[i] - MM <= box[0][i] and box[1][i] <= high[i] + MM for i in range(3))


class TileBase(unittest.TestCase):
    def test_every_room_line_draws(self):
        for name, (top, polylines) in idt.TILE_BASE.items():
            with self.subTest(name=name):
                self.assertTrue(name.startswith("Tile base | "))
                self.assertIn(top, (idt.GF_FLOOR, idt.UF_FLOOR))
                footprints = idt.tile_base_footprints(polylines)
                self.assertEqual(len(footprints), sum(len(p) - (0 if c else 1) for p, c in polylines))

    def test_names_match_the_proposed_checks(self):
        names = " ".join(n.lower() for n in idt.TILE_BASE)
        for keyword in ("tile base | half bath", "tile base | ground-floor hall", "tile base | upstairs hall",
                        "tile base | bedroom 1", "tile base | bedroom 2", "tile base | bedroom 3", "tile base | master bedroom",
                        "tile base | walk-in closet", "tile base | closet", "tile base | laundry", "tile base | shared bath",
                        "tile base | master bath"):
            self.assertIn(keyword, names)

    def test_no_base_in_the_storage_closet_or_showers(self):
        for _, (top, polylines) in idt.TILE_BASE.items():
            for points, _ in polylines:
                for x, y in points:
                    if top == idt.GF_FLOOR:
                        self.assertFalse(4.6208 < x < 6.7808 and 6.5532 < y < 7.5448, "storage closet")
                    else:
                        self.assertFalse(1.4224 < x < 3.0480 and 0.4572 < y < 1.2192, "master shower")
                        self.assertFalse(6.7649 < x < 7.5184 and 8.7620 < y < 10.2860, "shared shower")


class StairBase(unittest.TestCase):
    LOWER = [(4.4704 + i * 0.2794, 4.4704 + (i + 1) * 0.2794, 0.1727 * (i + 1)) for i in range(7)]   # treads 1-7

    def test_lower_flight_steps_and_risers(self):
        boxes = idt.stepped_base(self.LOWER, 8.6360, -1, (4.4704, 6.4262))
        self.assertEqual(len(boxes), 7 + 6)          # a strip per tread, a riser strip between each pair
        no_overlaps(self, boxes, "lower flight")
        for low, high in boxes:
            self.assertAlmostEqual(high[1], 8.6360, places=4)
            self.assertAlmostEqual(high[1] - low[1], idt.BASE_PROUD, places=4)
        risers = [b for b in boxes if b[1][2] - b[0][2] > idt.BASE_HEIGHT + MM]
        for low, high in risers:   # each climbs on the lower tread, against the next riser
            self.assertAlmostEqual(high[0] - low[0], idt.BASE_HEIGHT, places=4)

    def test_upper_flight_rises_toward_minus_x(self):
        upper = [(6.1468 - i * 0.2794, 6.4262 - i * 0.2794, 1.3818 + 0.1727 * i) for i in range(4)]
        boxes = idt.stepped_base(upper, 7.5448, -1, (4.4704, 6.4262))
        no_overlaps(self, boxes, "upper flight")
        risers = [b for b in boxes if b[1][2] - b[0][2] > idt.BASE_HEIGHT + MM]
        self.assertEqual(len(risers), 3)
        for (low, high), (x0, x1, top) in zip(sorted(risers), sorted(upper)[1:]):   # on the lower (higher-x) step
            self.assertAlmostEqual(low[0], x0, places=4)

    def test_pieces_outside_the_wall_are_dropped(self):
        boxes = idt.stepped_base(self.LOWER, 7.6464, 1, (5.0, 6.4262))
        self.assertTrue(all(b[0][0] >= 5.0 - MM for b in boxes))

    def test_runs_and_landing(self):
        self.assertEqual(len(idt.STAIR_RUNS), 4)
        for run in idt.STAIR_RUNS:
            self.assertIn(run.sign, (1, -1))
            self.assertLess(run.limits[0], run.limits[1])
        footprints = room_detail.band_footprints(*idt.STAIR_LANDING, idt.BASE_PROUD)
        self.assertEqual(len(footprints), 2)

    def test_treads_must_meet(self):
        with self.assertRaises(ValueError):
            idt.stepped_base([(0.0, 1.0, 0.2), (1.1, 2.0, 0.4)], 0.0, 1, (0.0, 2.0))


class Showers(unittest.TestCase):
    def test_panels_are_2_6(self):
        for name, (low, high) in idt.SCREENS.items():
            span = max(high[0] - low[0], high[1] - low[1])
            self.assertAlmostEqual(span, 0.762, places=3, msg=name)
            self.assertAlmostEqual(high[2] - low[2], 6 * idt.FOOT, places=3, msg=f"{name} stays 6'-0\" high (B-07, B-14)")

    def test_wall_tile_stays_in_its_room_and_skin(self):
        rooms = {"Shared shower wall tile": ((5.8928, 8.7620, idt.UF_FLOOR), (7.5184, 10.2860, idt.UF_CEILING)),
                 "Master shower wall tile": ((1.4224, 0.4572, idt.UF_FLOOR), (3.0480, 2.8956, idt.UF_CEILING))}
        for name, boxes in idt.WALL_TILE.items():
            no_overlaps(self, list(boxes), name)
            for low, high in boxes:
                self.assertTrue(inside((low, high), *rooms[name]), f"{name}: {low}-{high}")
                self.assertAlmostEqual(min(high[0] - low[0], high[1] - low[1]), idt.TILE_SKIN, places=4)

    def test_windows_are_left_open(self):
        for low, high in idt.WALL_TILE["Shared shower wall tile"]:
            if low[1] < 9.8308 - MM and high[1] > 9.2212 + MM and low[0] > 7.5:   # the right wall at window F
                self.assertLessEqual(high[2], idt.WINDOW_SILL_E + MM)
        for low, high in idt.WALL_TILE["Master shower wall tile"]:
            if low[1] < 2.8448 - MM and high[1] > 1.6256 + MM and low[0] < 1.44:  # the exterior wall at window E
                self.assertLessEqual(high[2], idt.WINDOW_SILL_E + MM)

    def test_fittings(self):
        for shower in idt.SHOWERS:
            parts = idt.shower_fittings(shower)
            self.assertEqual(sorted(parts), sorted(f"{shower.name} shower {p}" for p in ("drain", "head", "valve")))
            head = parts[f"{shower.name} shower head"]
            self.assertAlmostEqual(min(b[0][2] for b in head), idt.UF_CEILING - 2 * idt.FOOT, places=4)
            for name, boxes in parts.items():
                no_overlaps(self, boxes, name)


class Fixtures(unittest.TestCase):
    def test_vanities_hang_and_keep_their_tops(self):
        for vanity in idt.VANITIES:
            with self.subTest(name=vanity.spec.name):
                carcass, handles = room_detail.cabinet_boxes(vanity.spec, vanity.low, vanity.high)
                self.assertGreater(vanity.low[2], 0.2 if vanity.low[2] < 1 else 2.8)
                self.assertTrue(handles)
                for box in carcass:
                    self.assertTrue(inside(box, vanity.low, vanity.high))
        self.assertAlmostEqual(idt.POWDER_HIGH[0] - idt.POWDER_LOW[0], 0.6985, places=4)
        self.assertAlmostEqual(idt.POWDER_STONE_TOP[1][2], 0.762, places=4)

    def test_laundry_tub(self):
        basin, legs = idt.laundry_tub()
        no_overlaps(self, basin + legs, "tub")
        self.assertAlmostEqual((idt.TUB_X[0] + idt.TUB_X[1]) / 2 - 4.5720, 15 * 0.0254, places=4)   # B-08
        self.assertAlmostEqual(max(b[1][2] for b in basin) - idt.UF_SLAB_TOP, 0.8636 + idt.UF_FLOOR - idt.UF_SLAB_TOP, places=4)
        self.assertEqual(len(legs), 4)
        self.assertTrue(all(abs(b[0][2] - idt.UF_FLOOR) < MM and abs(b[1][2] - idt.TUB_BOTTOM) < MM for b in legs))

    def test_brackets_hang_under_the_shelf(self):
        no_overlaps(self, idt.shelf_brackets(), "brackets")
        self.assertTrue(all(b[1][2] <= idt.SHELF_BOTTOM + MM for b in idt.shelf_brackets()))


class Closets(unittest.TestCase):
    BOUNDS = {  # each closet's floor, x-y, from its walls' faces
        "bedroom 1 closet": ((4.4704, 12.0152), (7.5184, 12.5527)),
        "bedroom 2 walk-in closet": ((0.1524, 10.1600), (1.8796, 11.9136)),
        "bedroom 3 walk-in closet": ((1.4224, 4.7752), (3.4036, 6.4516)),
        "master walk-in closet": ((4.5720, 4.8502), (7.5184, 6.3744)),
    }

    def test_shelves_and_rods_stay_inside_and_touch_a_wall(self):
        self.assertEqual(set(idt.CLOSETS), set(self.BOUNDS))
        for name, runs in idt.CLOSETS.items():
            shelves, rods = idt.closet_parts(runs)
            (x0, y0), (x1, y1) = self.BOUNDS[name]
            low, high = (x0, y0, idt.UF_FLOOR), (x1, y1, idt.UF_CEILING)
            no_overlaps(self, shelves + rods, name)
            for box in shelves + rods:
                self.assertTrue(inside(box, low, high), f"{name}: {box}")
            for shelf in shelves:   # fixed to the wall: one face on a wall's face
                self.assertTrue(any(abs(shelf[0][i] - low[i]) < MM or abs(shelf[1][i] - high[i]) < MM for i in (0, 1)))
                self.assertAlmostEqual(shelf[1][2], idt.UF_FLOOR + 6 * idt.FOOT, places=4)

    def test_door_swings_stay_clear_of_the_walk_in_shelving(self):
        swings = {"bedroom 2 walk-in closet": ((1.8796, 11.9136), 0.76), "bedroom 3 walk-in closet": ((3.4036, 6.4516), 0.76),
                  "master walk-in closet": ((4.5720, 4.8502), 0.76)}
        for name, ((hx, hy), radius) in swings.items():
            shelves, rods = idt.closet_parts(idt.CLOSETS[name])
            for (a, b) in shelves + rods:
                nearest = ((min(max(hx, a[0]), b[0]) - hx) ** 2 + (min(max(hy, a[1]), b[1]) - hy) ** 2) ** 0.5
                self.assertGreater(nearest, radius, f"{name}: {a}-{b} is in the door's swing")

    def test_old_shelves_and_linen(self):
        self.assertEqual(len(idt.OLD_SHELVES), 12)
        shelves = idt.linen_shelves()
        self.assertEqual(len(shelves), 4)
        no_overlaps(self, shelves, "linen")


class FacadeFrame(unittest.TestCase):
    def test_kept_frame_stays_out_of_the_bath(self):
        boxes = list(idt.FRAME_FASCIA_KEEP)
        no_overlaps(self, boxes, "fascia")
        self.assertTrue(all(b[0][0] >= idt.BATH_PARTITION_OUTER - MM for b in boxes))
        low, high = idt.FRAME_FASCIA_BOUNDS
        self.assertTrue(all(inside(b, low, high) for b in boxes))


class Floors(unittest.TestCase):
    def test_subtract_keeps_the_area_and_leaves_no_overlap(self):
        rest = idt.subtract(list(idt.GF_FINISH), list(idt.CARPORT_FLOOR + idt.CLOSET_FLOOR))
        total = idt.area(rest) + idt.area(idt.CARPORT_FLOOR) + idt.area(idt.CLOSET_FLOOR)
        self.assertAlmostEqual(total, idt.area(idt.GF_FINISH), places=6)
        pieces = [((a[0], a[1], 0.0), (b[0], b[1], 1.0)) for a, b in rest + list(idt.CARPORT_FLOOR + idt.CLOSET_FLOOR)]
        no_overlaps(self, pieces, "floor")

    def test_subtract_simple(self):
        rest = idt.subtract([((0.0, 0.0), (2.0, 2.0))], [((0.5, 0.5), (1.0, 1.0))])
        self.assertAlmostEqual(idt.area(rest), 3.75, places=9)

    def test_closet_wall_fill(self):
        boxes = idt.closet_wall_fill(2.0930)
        no_overlaps(self, boxes, "fill")
        self.assertAlmostEqual(max(b[1][2] for b in boxes), idt.GF_CEILING, places=4)
        self.assertTrue(all(abs(b[0][2] - idt.CLOSET_WALL_TOP) < MM for b in boxes))


if __name__ == "__main__":
    unittest.main()
