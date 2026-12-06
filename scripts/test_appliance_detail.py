#!/usr/bin/env python3
"""Offline checks of the S16 appliances (scripts/appliance_detail.py), run in CI:

    python3 scripts/test_appliance_detail.py -v

The neighbours' bounds below are the v3.1 model's (export records of groups 02, 07 and 09 before S16 step 3). What
Blender makes of these solids is checked by the room audit (evidence/v3/room-audit-*.json) and the session's pictures.
"""
import json
from pathlib import Path
import unittest

import appliance_detail as ad
from mesh_rules_data import no_nanite_meshes
import room_detail as rd

MM = 0.0005
ROOT = Path(__file__).resolve().parents[1]
NEIGHBOURS = {  # the fixed things around the appliances
    "Kitchen wall cabinet | over refrigerator": ((6.882, 10.668, 1.829), (7.518, 11.633, 2.286)),
    "Kitchen island stone top": ((4.315968, 10.414, 0.86868), (5.890768, 11.43, 0.9144)),
    "Laundry utility sink v2 | tub": ((4.7085, 10.3876, 3.11872), (5.1975, 10.9366, 3.46202)),
    "Laundry wire shelf | brackets": ((4.866, 10.3876, 3.9148), (7.224, 10.668, 4.1148)),
    "Tile base | laundry (partition run)": ((4.572, 10.3876, 2.59842), (7.5184, 10.3996, 2.67462)),
    "Laundry door's swing": ((4.543, 11.07, 2.59842), (5.39, 11.914, 4.95)),
}
LAUNDRY = ((4.572, 10.3876, ad.UF_TOP), (7.5184, 11.9136, 5.0292))   # wall faces, floor top, ceiling
RIGHT_WALL = 7.5184
TALL_BOUNDS = ((6.882, 9.906, 0.0), (7.518, 10.668, 2.286))


def boxes_meet(a, b):
    return all(a[0][i] < b[1][i] - MM and b[0][i] < a[1][i] - MM for i in range(3))


def inside(box, low, high):
    return all(low[i] - MM <= box[0][i] and box[1][i] <= high[i] + MM for i in range(3))


def solid_boxes(part):
    return [ad.bounds((solid,)) for solid in part.solids]


PARTS = {p.name: p for p in ad.parts()}


class Solids(unittest.TestCase):
    def test_every_solid_is_two_equal_flat_parallel_loops(self):
        for part in PARTS.values():
            for solid in part.solids:
                with self.subTest(part=part.name):
                    self.assertEqual(len(solid), 2)
                    self.assertEqual(len(solid[0]), len(solid[1]))
                    self.assertGreaterEqual(len(solid[0]), 4)
                    # each loop lies in one plane across one axis, the same axis for both, at two different places
                    axis = next(i for i in range(3) if len({round(p[i], 9) for p in solid[0]}) == 1)
                    self.assertEqual(len({round(p[axis], 9) for p in solid[1]}), 1)
                    self.assertNotAlmostEqual(solid[0][0][axis], solid[1][0][axis], places=6)
                    # and the second end is the first moved straight along that axis: a prism, not a twisted shape
                    shift = [b - a for a, b in zip(solid[0][0], solid[1][0])]
                    for a, b in zip(solid[0], solid[1]):
                        for i in range(3):
                            self.assertAlmostEqual(b[i] - a[i], shift[i] if i == axis else 0.0, places=9)

    def test_names_are_unique_and_the_audit_still_finds_them(self):
        names = [p.name for p in ad.parts()]
        self.assertEqual(len(names), len(set(names)))
        for name in ("Washing machine", "Dryer", "Fridge", "Kitchen cooktop v2"):   # PR-05
            self.assertIn(name, PARTS)
        self.assertTrue(any("microwave" in n.lower() for n in names) and any("oven" in n.lower() for n in names))  # PR-09

    def test_reshaped_v2_objects_keep_their_names_and_materials(self):
        """All but the refrigerator's case, which turns from v2's dark metal to stainless."""
        materials = {"Fridge": ad.STAINLESS, "Kitchen cooktop v2": ad.BLACK_GLASS, "Washing machine": ad.ENAMEL,
                     "Dryer": ad.ENAMEL, "Laundry circular door": ad.BLACK_GLASS, "Laundry circular door.001": ad.BLACK_GLASS,
                     **{name: ad.CHROME for name in ad.ZONES}}
        self.assertEqual(set(materials), set(ad.BEFORE))
        for name, material in materials.items():
            self.assertEqual(PARTS[name].material, material, name)

    def test_only_the_four_appliance_finishes_are_used(self):
        self.assertEqual({p.material for p in PARTS.values()}, {ad.STAINLESS, ad.BLACK_GLASS, ad.ENAMEL, ad.CHROME})

    def test_bad_shapes_are_refused(self):
        for call in (lambda: ad.box((0, 0, 0), (1, 0, 1)), lambda: ad.disc("x", (0, 0), 1, (0, 1)),
                     lambda: ad.ring("y", (0, 0), 0.2, 0.1, (0, 1)), lambda: ad.disc("y", (0, 0), 1, (1, 0))):
            with self.assertRaises(ValueError):
                call()


class Kitchen(unittest.TestCase):
    def test_the_refrigerator_is_centred_in_the_drawn_space_under_its_cabinet(self):
        low, high = ad.bounds(PARTS["Fridge"].solids)
        self.assertAlmostEqual(high[1] - low[1], 0.91, delta=1e-9)
        self.assertAlmostEqual((low[1] + high[1]) / 2, sum(ad.SPACE_Y) / 2, delta=1e-9)
        self.assertAlmostEqual(high[2], 1.78, delta=1e-9)
        cabinet = NEIGHBOURS["Kitchen wall cabinet | over refrigerator"]
        self.assertGreater(cabinet[0][2] - high[2], 0.04)
        self.assertLess(high[0], RIGHT_WALL - 0.03)

    def test_the_refrigerator_doors_stand_8_cm_proud_of_the_cabinets(self):
        doors = ad.bounds(PARTS["Fridge | doors"].solids + PARTS["Fridge | freezer drawer"].solids)
        self.assertAlmostEqual(ad.CABINET_FRONT - doors[0][0], 0.08, delta=1e-9)
        case = ad.bounds(PARTS["Fridge"].solids)
        self.assertAlmostEqual(doors[1][0], case[0][0], delta=1e-9)   # the doors close on the case

    def test_the_oven_and_microwave_fill_the_tall_cabinets_opening(self):
        (oy0, oy1), (oz0, oz1) = ad.OPENING_Y, ad.OPENING_Z
        frames = [ad.bounds(PARTS[n].solids) for n in ("Wall oven", "Built-in microwave")]
        self.assertAlmostEqual(frames[0][0][2], oz0 + ad.REVEAL, delta=1e-9)
        self.assertAlmostEqual(frames[1][1][2], oz1 - ad.REVEAL, delta=1e-9)
        self.assertAlmostEqual(frames[0][1][2], ad.OVEN_TOP - ad.REVEAL, delta=1e-9)
        self.assertAlmostEqual(frames[1][0][2], ad.OVEN_TOP + ad.REVEAL, delta=1e-9)
        for low, high in frames:
            self.assertAlmostEqual(low[1], oy0 + ad.REVEAL, delta=1e-9)
            self.assertAlmostEqual(high[1], oy1 - ad.REVEAL, delta=1e-9)
            self.assertAlmostEqual(high[0], ad.BODY_FRONT, delta=1e-9)         # against the cabinet's body
            self.assertLess(low[0], ad.CABINET_FRONT)                          # a little proud of the doors

    def test_the_oven_and_microwave_parts_stay_in_front_of_the_opening(self):
        names = [n for n in PARTS if n.startswith(("Wall oven", "Built-in microwave"))]
        self.assertEqual(len(names), 8)
        (oy0, oy1), (oz0, oz1) = ad.OPENING_Y, ad.OPENING_Z
        for name in names:
            low, high = ad.bounds(PARTS[name].solids)
            with self.subTest(part=name):
                self.assertTrue(oy0 < low[1] and high[1] < oy1 and oz0 < low[2] and high[2] < oz1)
                self.assertLessEqual(high[0], ad.BODY_FRONT + 1e-9)
                self.assertGreater(low[0], ad.CABINET_FRONT - 0.08)

    def test_the_tall_cabinet_leaves_the_appliances_room(self):
        spec = next(c for c in rd.CABINETS if c.name == ad.TALL)
        carcass, handles = rd.cabinet_boxes(spec, *TALL_BOUNDS)
        for name in (n for n in PARTS if n.startswith(("Wall oven", "Built-in microwave"))):
            for box in solid_boxes(PARTS[name]):
                with self.subTest(part=name):
                    self.assertFalse(any(boxes_meet(box, other) for other in carcass + handles))

    def test_the_cooktop_lies_on_the_island_with_its_zones_inside_the_glass(self):
        glass = ad.bounds(PARTS["Kitchen cooktop v2"].solids)
        top = NEIGHBOURS["Kitchen island stone top"]
        self.assertAlmostEqual(glass[0][2], top[1][2], delta=1e-9)
        self.assertAlmostEqual(glass[1][0] - glass[0][0], 30 * 0.0254, delta=1e-6)
        self.assertTrue(top[0][0] < glass[0][0] and glass[1][0] < top[1][0] and top[0][1] < glass[0][1] and glass[1][1] < top[1][1])
        zones = [ad.bounds(PARTS[n].solids) for n in ad.ZONES]
        for i, (low, high) in enumerate(zones):
            for k in (0, 1):
                self.assertGreater(low[k] - glass[0][k], 0.025)
                self.assertGreater(glass[1][k] - high[k], 0.025)
            self.assertAlmostEqual(low[2], glass[1][2], delta=1e-9)
            for other in zones[i + 1:]:
                self.assertFalse(boxes_meet((low, high), other))

    def test_the_cooktop_and_zones_keep_v2s_layout(self):
        old_low, old_high = ad.BEFORE["Kitchen cooktop v2"]
        glass = ad.bounds(PARTS["Kitchen cooktop v2"].solids)
        for k in (0, 1):
            self.assertAlmostEqual((glass[0][k] + glass[1][k]) / 2, (old_low[k] + old_high[k]) / 2, delta=1e-6)
        for name, (x, y, _) in ad.ZONES.items():   # each zone stays in its burner's quarter
            low, high = ad.BEFORE[name]
            self.assertLess(abs(x - (low[0] + high[0]) / 2), 0.03, name)
            self.assertLess(abs(y - (low[1] + high[1]) / 2), 0.03, name)

    def test_unreal_draws_the_cooktop_without_nanite(self):
        # The rings stand 0.5 mm proud of the glass. In step 3's Unreal pictures they showed only once the glass, too,
        # was drawn without Nanite (D054). The mesh asset names are read from the last Unreal house check, so a
        # renamed object or asset fails here rather than drawing with Nanite again.
        check = json.loads((ROOT / "exports/house-v3.1/unreal-import-check.json").read_text(encoding="utf-8"))
        objects = {row["name"]: row for row in check["objects"]["09"]}
        for name in ("Kitchen cooktop v2", *ad.ZONES):
            with self.subTest(name=name):
                (mesh,) = objects[name]["static_meshes"]
                self.assertIn(mesh.rsplit(".", 1)[1], no_nanite_meshes())

    def test_the_kitchen_appliances_match_the_approved_plan(self):
        """x and y within 1 cm of the step 2 brief; the oven's and the microwave's heights follow A-5 instead."""
        brief = {a["name"]: a for a in json.loads((ROOT / "evidence/v3/s16-step2/layout-proposal.json").read_text())["appliances"]}
        pairs = {"Refrigerator": ("Fridge", "Fridge | doors"), "Cooktop": ("Kitchen cooktop v2",)}
        for item, names in pairs.items():
            low, high = ad.bounds(tuple(s for n in names for s in PARTS[n].solids))
            for k, axis in ((0, "x"), (1, "y")):
                self.assertLess(abs(low[k] - brief[item][axis][0]), 0.01, f"{item} {axis}")
                self.assertLess(abs(high[k] - brief[item][axis][1]), 0.01, f"{item} {axis}")
        # The heights follow A-5 elevation 2, not the brief (a note under D051): the oven fills the opening up to the drawn
        # OVEN_TOP and the microwave the rest, where the brief's microwave would have run into the upper doors.
        oven, micro = ad.bounds(PARTS["Wall oven"].solids), ad.bounds(PARTS["Built-in microwave"].solids)
        self.assertAlmostEqual(oven[0][2], ad.OPENING_Z[0], delta=0.002)
        self.assertAlmostEqual(oven[1][2], ad.OVEN_TOP, delta=0.002)
        self.assertAlmostEqual(micro[0][2], ad.OVEN_TOP, delta=0.002)
        self.assertAlmostEqual(micro[1][2], ad.OPENING_Z[1], delta=0.002)
        self.assertGreater(brief["Built-in microwave"]["z"][1], ad.OPENING_Z[1] + 0.25)


class Laundry(unittest.TestCase):
    def unit(self, name):
        return [n for n in PARTS if n == name or n.startswith(name + " | ") or n == ad.UNITS[name][0]]

    def test_the_pair_is_27_inches_wide_on_the_floor_under_the_shelf(self):
        brackets = NEIGHBOURS["Laundry wire shelf | brackets"]
        for name in ad.UNITS:
            low, high = ad.bounds(PARTS[name].solids)
            with self.subTest(unit=name):
                self.assertAlmostEqual(high[0] - low[0], 27 * 0.0254, delta=0.001)
                self.assertAlmostEqual(low[2], ad.UF_TOP, delta=1e-9)
                self.assertGreater(brackets[0][2] - high[2], 0.3)

    def test_the_pair_stays_on_v2s_centres_and_the_brief(self):
        brief = {a["name"]: a for a in json.loads((ROOT / "evidence/v3/s16-step2/layout-proposal.json").read_text())["appliances"]}
        for name, item in (("Washing machine", "Washer"), ("Dryer", "Dryer")):
            low, high = ad.bounds(PARTS[name].solids)
            old_low, old_high = ad.BEFORE[name]
            self.assertAlmostEqual((low[0] + high[0]) / 2, (old_low[0] + old_high[0]) / 2, delta=0.001)
            self.assertLess(abs(low[0] - brief[item]["x"][0]), 0.01)
            self.assertLess(abs(high[0] - brief[item]["x"][1]), 0.01)

    def test_every_laundry_part_is_in_the_room_and_clear_of_its_fixtures(self):
        for name in ad.UNITS:
            for part in self.unit(name):
                for box in solid_boxes(PARTS[part]):
                    with self.subTest(part=part):
                        self.assertTrue(inside(box, *LAUNDRY))
                        for other, fixed in NEIGHBOURS.items():
                            self.assertFalse(boxes_meet(box, fixed), other)

    def test_the_washer_and_dryer_do_not_touch(self):
        washer = ad.bounds(tuple(s for n in self.unit("Washing machine") for s in PARTS[n].solids))
        dryer = ad.bounds(tuple(s for n in self.unit("Dryer") for s in PARTS[n].solids))
        self.assertGreater(dryer[0][0] - washer[1][0], 0.1)

    def test_a_person_can_stand_at_the_doors(self):
        front = max(ad.bounds(PARTS[n].solids)[1][1] for name in ad.UNITS for n in self.unit(name))
        self.assertGreater(LAUNDRY[1][1] - front, 0.65)

    def test_the_door_rings_frame_the_windows(self):
        for name, (window, cx) in ad.UNITS.items():
            ring = ad.bounds(PARTS[f"{name} | door ring"].solids)
            glass = ad.bounds(PARTS[window].solids)
            body = ad.bounds(PARTS[name].solids)
            with self.subTest(unit=name):
                self.assertAlmostEqual((ring[0][0] + ring[1][0]) / 2, cx, delta=1e-6)
                self.assertAlmostEqual(ring[0][1], body[1][1], delta=1e-9)
                self.assertTrue(ring[0][0] < glass[0][0] and glass[1][0] < ring[1][0])
                self.assertLess(glass[1][1], ring[1][1])   # the window sits back in its ring
                self.assertTrue(body[0][0] < ring[0][0] and ring[1][0] < body[1][0])


class KitchenNeighbours(unittest.TestCase):
    def test_kitchen_parts_clear_the_cabinet_over_the_refrigerator_and_the_island(self):
        kitchen = [n for n in PARTS if n.startswith(("Fridge", "Wall oven", "Built-in microwave"))]
        for name in kitchen:
            for box in solid_boxes(PARTS[name]):
                with self.subTest(part=name):
                    for other in ("Kitchen wall cabinet | over refrigerator", "Kitchen island stone top"):
                        self.assertFalse(boxes_meet(box, NEIGHBOURS[other]), other)

    def test_the_aisle_from_the_island_to_the_refrigerator_handles(self):
        handles = ad.bounds(PARTS["Fridge | handles"].solids)
        self.assertGreater(handles[0][0] - NEIGHBOURS["Kitchen island stone top"][1][0], 0.84)


if __name__ == "__main__":
    unittest.main()
