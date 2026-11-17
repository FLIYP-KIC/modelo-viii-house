#!/usr/bin/env python3
"""Offline checks of the S13 exterior geometry (scripts/exterior_detail.py), run in CI:

    python3 scripts/test_exterior_detail.py -v

The part boxes below are the v3 model's (export records before S13 step 2). What Blender makes of the new boxes is
checked by the room audit (evidence/v3/room-audit-*.json) and the session's pictures, not here.
"""
import unittest

import exterior_detail as edt

MM = 0.0005
P = edt.PROFILE

UF_A = {
    "fixed-light divider": ((3.1496, 0.6645, 3.5306), (4.9784, 0.7071, 3.555)),
    "glass": ((3.177, 0.6805, 2.9484), (4.0366, 0.6911, 5.0272)),
    "glass.001": ((4.0914, 0.6805, 2.9484), (4.951, 0.6911, 5.0272)),
    "jamb": ((3.1496, 0.6645, 2.921), (3.177, 0.7071, 5.0546)),
    "jamb.001": ((4.951, 0.6645, 2.921), (4.9784, 0.7071, 5.0546)),
    "mullion": ((4.0503, 0.6645, 2.921), (4.0777, 0.7071, 5.0546)),
    "rail": ((3.1496, 0.6645, 2.921), (4.9784, 0.7071, 2.9484)),
    "rail.001": ((3.1496, 0.6645, 5.0272), (4.9784, 0.7071, 5.0546)),
}
DOOR_2 = {
    "glass": ((0.1798, 15.0569, 0.0274), (0.9378, 15.0675, 2.3602)),
    "glass.001": ((0.9926, 15.0569, 0.0274), (1.7506, 15.0675, 2.3602)),
    "glass.002": ((1.8054, 15.0569, 0.0274), (2.5634, 15.0675, 2.3602)),
    "glass.003": ((2.6182, 15.0569, 0.0274), (3.3762, 15.0675, 2.3602)),
    "handle": ((0.8799, 15.0241, 0.9144), (0.8981, 15.1003, 1.1278)),
    "handle.001": ((1.6927, 15.0241, 0.9144), (1.7109, 15.1003, 1.1278)),
    "handle.002": ((2.5055, 15.0241, 0.9144), (2.5237, 15.1003, 1.1278)),
    "handle.003": ((3.3183, 15.0241, 0.9144), (3.3365, 15.1003, 1.1278)),
    "jamb": ((0.1524, 15.0409, 0.0), (0.1798, 15.0835, 2.3876)),
    "jamb.001": ((3.3762, 15.0409, 0.0), (3.4036, 15.0835, 2.3876)),
    "mullion": ((0.9515, 15.0409, 0.0), (0.9789, 15.0835, 2.3876)),
    "mullion.001": ((1.7643, 15.0409, 0.0), (1.7917, 15.0835, 2.3876)),
    "mullion.002": ((2.5771, 15.0409, 0.0), (2.6045, 15.0835, 2.3876)),
    "rail": ((0.1524, 15.0409, 0.0), (3.4036, 15.0835, 0.0274)),
    "rail.001": ((0.1524, 15.0409, 2.3602), (3.4036, 15.0835, 2.4384)),
}
DOOR_1 = {
    "glass": ((0.1798, 6.0145, 0.0274), (1.2405, 6.0251, 2.3602)),
    "handle": ((1.1826, 5.9817, 0.9144), (1.2009, 6.0579, 1.1278)),
    "jamb": ((0.1524, 5.9985, 0.0), (0.1798, 6.0411, 2.3876)),
    "jamb.001": ((1.2405, 5.9985, 0.0), (1.268, 6.0411, 2.3876)),
    "rail": ((0.1524, 5.9985, 0.0), (1.268, 6.0411, 0.0274)),
    "rail.001": ((0.1524, 5.9985, 2.3602), (1.268, 6.0411, 2.4384)),
}
UF_E = {   # two windows E in the bath's left return (x 1.27-1.4224), seen from the left
    "glass": ((1.3409, 3.2522, 4.447), (1.3515, 4.4166, 5.0018)),
    "glass.001": ((1.3409, 1.653, 4.447), (1.3515, 2.8174, 5.0018)),
    "jamb": ((1.3249, 3.2248, 4.4196), (1.3675, 3.2522, 5.0292)),
    "jamb.001": ((1.3249, 4.4166, 4.4196), (1.3675, 4.444, 5.0292)),
    "jamb.002": ((1.3249, 1.6256, 4.4196), (1.3675, 1.653, 5.0292)),
    "jamb.003": ((1.3249, 2.8174, 4.4196), (1.3675, 2.8448, 5.0292)),
    "rail": ((1.3249, 3.2248, 4.4196), (1.3675, 4.444, 4.447)),
    "rail.001": ((1.3249, 3.2248, 5.0018), (1.3675, 4.444, 5.0292)),
    "rail.002": ((1.3249, 1.6256, 4.4196), (1.3675, 2.8448, 4.447)),
    "rail.003": ((1.3249, 1.6256, 5.0018), (1.3675, 2.8448, 5.0292)),
}
D_PAIR = {  # one opening of `GF D paired side window`: two single-hung units side by side
    "jamb": ((0.0551, 7.772, 1.0668), (0.0977, 7.7994, 2.4384)),
    "jamb.001": ((0.0551, 9.2686, 1.0668), (0.0977, 9.296, 2.4384)),
    "mullion": ((0.0551, 8.5203, 1.0668), (0.0977, 8.5477, 2.4384)),
    "rail": ((0.0551, 7.772, 1.0668), (0.0977, 9.296, 1.0942)),
    "rail.001": ((0.0551, 7.772, 2.411), (0.0977, 9.296, 2.4384)),
    "glass": ((0.0711, 7.7994, 1.0942), (0.0817, 8.5066, 2.411)),
    "glass.001": ((0.0711, 8.5614, 1.0942), (0.0817, 9.2686, 2.411)),
}


UF_C = {   # x+ wall (the right side)
    "glass": ((7.589, 3.963, 3.533), (7.6, 4.671, 5.002)),
    "jamb": ((7.573, 3.936, 3.505), (7.616, 3.963, 5.029)),
    "jamb.001": ((7.573, 4.671, 3.505), (7.616, 4.698, 5.029)),
    "rail": ((7.573, 3.936, 3.505), (7.616, 4.698, 3.533)),
    "rail.001": ((7.573, 3.936, 5.002), (7.616, 4.698, 5.029)),
}
GF_D_REAR = {   # y+ wall (the rear), one unit
    "jamb": ((3.556, 15.041, 1.067), (3.583, 15.084, 2.438)),
    "jamb.001": ((4.289, 15.041, 1.067), (4.316, 15.084, 2.438)),
    "rail": ((3.556, 15.041, 1.067), (4.316, 15.084, 1.094)),
    "rail.001": ((3.556, 15.041, 2.411), (4.316, 15.084, 2.438)),
    "glass": ((3.583, 15.057, 1.094), (4.289, 15.068, 2.411)),
}
DOOR_3 = {   # y- wall seen from the carport, handle beside the left jamb
    "glass": ((3.583, 6.167, 0.027), (4.494, 6.178, 2.36)),
    "handle": ((3.623, 6.134, 0.914), (3.641, 6.21, 1.128)),
    "jamb": ((3.556, 6.151, 0.0), (3.583, 6.194, 2.388)),
    "jamb.001": ((4.494, 6.151, 0.0), (4.521, 6.194, 2.388)),
    "rail": ((3.556, 6.151, 0.0), (4.521, 6.194, 0.027)),
    "rail.001": ((3.556, 6.151, 2.36), (4.521, 6.194, 2.438)),
}


def named(prefix, parts):
    return {f"{prefix} | {k}": v for k, v in parts.items()}


def size(box, i):
    return box[1][i] - box[0][i]


def meet(a, b):
    return all(a[0][i] < b[1][i] - MM and b[0][i] < a[1][i] - MM for i in range(3))


def inside(box, outer):
    return all(outer[0][i] - MM <= box[0][i] and box[1][i] <= outer[1][i] + MM for i in range(3))


class Windows(unittest.TestCase):
    def build(self, prefix, parts):
        parts = named(prefix, parts)
        return parts, edt.layout(edt.ASSEMBLIES[prefix], parts)

    def check_no_overlaps(self, out):
        boxes = [b for bs in out["parts"].values() for b in bs] + out["meeting rail"]
        for i, a in enumerate(boxes):
            self.assertTrue(all(a[0][k] < a[1][k] for k in range(3)), f"empty box {a}")
            for b in boxes[i + 1:]:
                self.assertFalse(meet(a, b), f"{a} and {b} overlap")

    def test_master_window_a(self):
        parts, out = self.build("UF A master front glazing", UF_A)
        self.check_no_overlaps(out)
        p = "UF A master front glazing | "
        sill, head = out["parts"][p + "rail"][0], out["parts"][p + "rail.001"][0]
        self.assertAlmostEqual(size(sill, 2), P.sill)
        self.assertAlmostEqual(5.0292 - head[0][2], P.head)                     # below the roof slab (head_limit)
        self.assertAlmostEqual(size(out["parts"][p + "jamb"][0], 0), P.jamb)
        self.assertAlmostEqual(size(out["parts"][p + "fixed-light divider"][0], 2), P.mullion)
        # A-6: the mullion stands only between the two projected sashes, over the divider
        mullion, divider = out["parts"][p + "mullion"][0], out["parts"][p + "fixed-light divider"][0]
        self.assertAlmostEqual(mullion[0][2], divider[1][2])
        # three panes: two sashes above, one fixed light across the whole width below
        panes = sorted(b for bs in (out["parts"][p + "glass"], out["parts"][p + "glass.001"]) for b in bs)
        self.assertEqual(len(panes), 3)
        lower = min(panes, key=lambda b: b[0][2])
        self.assertAlmostEqual(lower[0][0], 3.1496 + P.jamb)
        self.assertAlmostEqual(lower[1][0], 4.9784 - P.jamb)
        # the frame 3 3/4" deep, 1" in from the facade's outer face (y 0.6096), the glass in its middle
        self.assertAlmostEqual(sill[0][1], 0.6096 + P.reveal, places=3)
        self.assertAlmostEqual(size(sill, 1), P.depth)
        self.assertAlmostEqual(size(panes[0], 1), P.glass)
        self.assertEqual(len(out["exterior sill"]), 1)
        self.assertEqual(len(out["head drip"]), 1)
        self.assertEqual(out["meeting rail"], [])

    def test_single_hung_pair_gets_meeting_rails(self):
        parts, out = self.build("GF D paired side window", D_PAIR)
        self.check_no_overlaps(out)
        self.assertEqual(len(out["meeting rail"]), 2)                  # one per unit
        p = "GF D paired side window | "
        for g in ("glass", "glass.001"):
            panes = sorted(out["parts"][p + g], key=lambda b: b[0][2])
            self.assertEqual(len(panes), 2)
            self.assertAlmostEqual(size(panes[0], 2), size(panes[1], 2))   # two equal sashes
        # the coupling mullion between the units
        self.assertAlmostEqual(size(out["parts"][p + "mullion"][0], 1), P.mullion)
        # left wall: the outside is -x, so the frame starts 1" in from x 0
        self.assertAlmostEqual(out["parts"][p + "rail"][0][0][0], P.reveal, places=3)

    def test_two_openings_in_one_assembly(self):
        parts, out = self.build("UF E bathroom high window", UF_E)
        self.check_no_overlaps(out)
        self.assertEqual(len(out["exterior sill"]), 2)
        self.assertEqual(len(out["head drip"]), 2)
        for g in ("glass", "glass.001"):
            self.assertEqual(len(out["parts"]["UF E bathroom high window | " + g]), 1)

    def test_sill_wedge_falls_outward(self):
        parts, out = self.build("UF E bathroom high window", UF_E)
        wedge = out["exterior sill"][0]
        self.assertEqual(len(wedge), 6)
        high = max(wedge[:3], key=lambda q: q[2])
        low_outer = min(wedge[:3], key=lambda q: q[0])          # the outside is -x
        self.assertAlmostEqual(high[2] - low_outer[2], P.sill_rise)
        self.assertAlmostEqual(low_outer[0], 1.27, places=3)      # the wall's outer face
        self.assertGreater(high[0], low_outer[0])

    def test_door_two_handles_follow_their_stiles(self):
        parts, out = self.build("Door 2 | rear four-panel glazing", DOOR_2)
        self.check_no_overlaps(out)
        self.assertEqual(out["exterior sill"], [])               # doors: no sill, no drip
        p = "Door 2 | rear four-panel glazing | "
        self.assertEqual(len(out["moves"]), 4)
        for h in ("handle", "handle.001", "handle.002", "handle.003"):
            dx, dy, dz = out["moves"][p + h]
            box = parts[p + h]
            moved = ((box[0][0] + dx, box[0][1] + dy, box[0][2]), (box[1][0] + dx, box[1][1] + dy, box[1][2]))
            for name, boxes in out["parts"].items():
                if "glass" not in name:
                    self.assertFalse(any(meet(moved, b) for b in boxes), f"{h} runs into {name}")

    def test_heads_in_the_slab_hang_below_it(self):
        parts, out = self.build("UF A master front glazing", UF_A)
        p = "UF A master front glazing | "
        head = out["parts"][p + "rail.001"][0]
        self.assertAlmostEqual(head[1][2], 5.0546)                               # the drawn top stays (EL-10)
        self.assertAlmostEqual(5.0292 - head[0][2], P.head)                      # a full head below the slab
        drip = out["head drip"][0]
        self.assertAlmostEqual(drip[1][2], 5.0292)
        self.assertTrue(all(b[1][2] <= 5.0292 - P.head + MM for g in ("glass", "glass.001") for b in out["parts"][p + g]))

    def test_lower_pane_goes_to_the_first_glass(self):
        parts, out = self.build("UF A master front glazing", UF_A)
        lower = min(out["parts"]["UF A master front glazing | glass"], key=lambda b: b[0][2])
        self.assertLess(lower[0][2], 3.2)                                       # the fixed light, not a sash

    def test_right_wall_sill_and_drip_face_outward(self):
        parts, out = self.build("UF C master side window", UF_C)
        wedge, drip = out["exterior sill"][0], out["head drip"][0]
        high = max(wedge[:3], key=lambda q: q[2])
        outer = max(wedge[:3], key=lambda q: q[0])
        self.assertAlmostEqual(outer[0], 7.6705, places=3)                      # the wall's outer face (x+)
        self.assertLess(high[0], outer[0])
        self.assertAlmostEqual(drip[1][0], outer[0], places=4)
        frame = out["parts"]["UF C master side window | rail"][0]
        self.assertAlmostEqual(frame[1][0], outer[0] - P.reveal, places=4)

    def test_rear_wall_sill_faces_outward(self):
        parts, out = self.build("GF D rear window", GF_D_REAR)
        wedge = out["exterior sill"][0]
        outer = max(wedge[:3], key=lambda q: q[1])
        high = max(wedge[:3], key=lambda q: q[2])
        self.assertLess(high[1], outer[1])
        self.assertEqual(len(out["meeting rail"]), 1)

    def test_door_three_handle_follows_its_jamb(self):
        parts, out = self.build("Door 3 | carport entrance", DOOR_3)
        dx, dy, dz = out["moves"]["Door 3 | carport entrance | handle"]
        jamb = out["parts"]["Door 3 | carport entrance | jamb"][0]
        self.assertAlmostEqual(3.623 + dx - jamb[1][0], 3.623 - 3.583)         # same gap to the jamb as before
        self.assertGreater(dx, 0)

    def test_every_assembly_is_listed_once(self):
        self.assertEqual(len(edt.ASSEMBLIES), 15)
        self.assertEqual(sum(a.door for a in edt.ASSEMBLIES.values()), 3)
        self.assertEqual(sum(a.single_hung for a in edt.ASSEMBLIES.values()), 5)   # D: 4 + 2 + 2 + 4 + 1 = 13 units


class PullBar(unittest.TestCase):
    def test_door_one_pull(self):
        parts = named("Door 1 | main entrance", DOOR_1)
        out = edt.layout(edt.ASSEMBLIES["Door 1 | main entrance"], parts)
        jamb = out["parts"]["Door 1 | main entrance | jamb.001"][0]
        glass = out["parts"]["Door 1 | main entrance | glass"][0]
        door = edt.span([parts[n] for n in parts if "handle" not in n], "y")
        bar = edt.pull_bar("y", ((door[0][0], door[1][0], door[2][0]), (door[0][1], door[1][1], door[2][1])), jamb,
                           (glass[0][1] + glass[1][1]) / 2)
        self.assertAlmostEqual(size(bar, 2), 3 * edt.FOOT)
        self.assertAlmostEqual(bar[0][2], edt.GF_FLOOR + 2.5 * edt.FOOT)      # 2'-6" above the floor finish
        self.assertAlmostEqual(jamb[0][0] - bar[1][0], edt.PULL_CLEAR)   # clear of the latch jamb
        self.assertFalse(meet(bar, jamb))


class Facade(unittest.TestCase):
    def test_top_band(self):
        low, high = edt.frame_top_band()
        self.assertAlmostEqual(low[1], edt.FRONT)
        self.assertAlmostEqual(high[1] - low[1], 2.5 * edt.FOOT, delta=0.02)    # A-3: 2'-6" deep
        self.assertAlmostEqual(high[2], 18 * edt.FOOT)
        self.assertAlmostEqual(low[2], edt.ROOF_SLAB[1])                         # on the roof slab, not in it

    def test_left_member(self):
        boxes = edt.frame_left_member()
        for low, high in boxes:
            self.assertAlmostEqual(high[0] - low[0], 20 * edt.INCH)
            self.assertAlmostEqual(high[2], edt.ROOF_SLAB[0])
        self.assertAlmostEqual(boxes[0][0][1], edt.FRONT)
        self.assertAlmostEqual(boxes[-1][1][1], edt.BATH_FACE)
        self.assertFalse(meet(*boxes))
        self.assertFalse(any(meet(b, edt.frame_top_band()) for b in boxes))

    def test_concrete_panel(self):
        wall, panel = edt.concrete_panel()
        (low, high) = panel
        self.assertAlmostEqual(high[1] - low[1], 1 * edt.FOOT)
        self.assertAlmostEqual(high[1], edt.VOLUME_FACE)
        self.assertAlmostEqual(high[0], edt.RIGHT_FACE)                        # flush, nothing proud of the facade
        self.assertAlmostEqual(low[2], 9.5 * edt.FOOT)
        pieces = wall + [panel]
        for i, a in enumerate(pieces):                                         # the pieces fill the old wall exactly
            for b in pieces[i + 1:]:
                self.assertFalse(meet(a, b))
        volume = sum(size(b, 0) * size(b, 1) * size(b, 2) for b in pieces)
        self.assertAlmostEqual(volume, size(edt.RIGHT_WALL_BOUNDS, 0) * size(edt.RIGHT_WALL_BOUNDS, 1) * size(edt.RIGHT_WALL_BOUNDS, 2))


class Outlets(unittest.TestCase):
    def test_outlet_over_each_block(self):
        block = ((-0.4577, 15.443, -0.2032), (-0.0005, 15.901, -0.1524))
        low, high = edt.outlet(block, edt.OUTLET_WALLS["A2-001"])
        self.assertAlmostEqual(high[0], 0.0)                      # from the left wall's face, outward
        self.assertAlmostEqual(low[0], -edt.OUTLET_REACH)
        self.assertAlmostEqual(low[2], -0.1524 + edt.OUTLET_GAP)
        self.assertAlmostEqual((low[1] + high[1]) / 2, (15.443 + 15.901) / 2)
        self.assertEqual(len(edt.OUTLET_WALLS), 8)

    def test_floating_blocks_go_down(self):
        self.assertEqual(set(edt.FLOATING_BLOCKS), {"A2-003", "A2-008"})
        self.assertLess(edt.FLOATING_BLOCKS["A2-003"], 0)


class Overlaps(unittest.TestCase):
    def test_tall_facade_clears_the_walls(self):
        boxes = edt.tall_facade()
        wall = edt.RIGHT_WALL_BOUNDS
        bedroom = ((edt.FRAME_X[1], edt.BEDROOM_FACE, edt.UF_SLAB_TOP), (7.5184, 0.762, edt.ROOF_SLAB[0]))
        parapet = ((7.5186, -0.152, edt.ROOF_SLAB[1]), (7.671, 15.978, edt.PARAPET_TOP))
        slab = ((0.0, -0.1524, edt.ROOF_SLAB[0]), (edt.RIGHT_FACE, 15.9776, edt.ROOF_SLAB[1]))
        for b in boxes:
            for other in (wall, bedroom, parapet, slab):
                self.assertFalse(meet(b, other), f"{b} runs into {other}")
        self.assertAlmostEqual(max(b[1][2] for b in boxes), 5.9436)          # still 19'-6"
        self.assertAlmostEqual(max(b[1][0] for b in boxes), edt.RIGHT_FACE)   # and to the corner above the parapet
        self.assertAlmostEqual(min(b[0][1] for b in boxes), edt.VOLUME_FACE)  # its face unchanged


if __name__ == "__main__":
    unittest.main()
