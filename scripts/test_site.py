#!/usr/bin/env python3
"""Offline checks of the S15 site (D045, D046, D047): the stored lidar heights, the grading, the layout against the
house's own export records (the P-1 boxes, the carport floor, the porch steps, splash block A2-008), the site staying out
of the house, the far land joining the ground without a crack, the neighbours (copies of the house placed by the paving's
rule, the existing houses clear of the street), the street's poles, wires, lights and hydrant (where they stand, their
clearances, the lights' rows in lighting.json), the plants (unreal/site/plants.json: the downloads they come from, the
beds, shrubs and yard trees on their lots, the scatter on the empty land), and the committed .glb models matching a
fresh build of site_detail.py.
Standard library only.

    python3 scripts/test_site.py -v
"""
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import site_detail as sd  # noqa: E402
import site_far as sf  # noqa: E402
import site_neighbours as sn  # noqa: E402
import site_plants as spl  # noqa: E402
import site_street as sst  # noqa: E402
import staging_pieces as sp  # noqa: E402

SITE = sd.load_site()
LAYOUT = SITE["layout"]
TERRAIN = sd.Terrain(SITE)
GRADING = sd.Grading(SITE, TERRAIN)
MODELS = sd.models(SITE, TERRAIN)
HOUSE = (0.0, 7.67, 0.0, 15.978)  # the ground slab's footprint (group 01 export record), x0 x1 y0 y1
COPIES = (sn.COPY, sn.MIRRORED)  # the house's own shape, built where the house stands and placed on other lots
GROUND_LIKE = {name: mesh for name, mesh in MODELS.items() if name not in COPIES + (sst.POLES, sst.WIRES_MODEL)}  # StreetTests: tubes
COPY_PIECES = [p for p in SITE["pieces"] if p["name"].startswith(sn.PIECE_PREFIX)]


def house_object(group, name):
    record = json.loads((ROOT / f"exports/house-v3.1/{group}/export-record.json").read_text(encoding="utf-8"))
    rows = [o for o in record["objects"] if o["name"] == name or o["name"].startswith(name + " |")]
    if len(rows) != 1:
        raise AssertionError(f"{name}: {len(rows)} objects in group {group}")
    return rows[0]["bounds_m"]


def faces_with(mesh, material):
    for indices, m in mesh["faces"]:
        if m == material:
            yield [mesh["vertices"][i] for i in indices]


def normal(points):
    nx = ny = nz = 0.0
    for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:] + points[:1]):
        nx += (y0 - y1) * (z0 + z1)
        ny += (z0 - z1) * (x0 + x1)
        nz += (x0 - x1) * (y0 + y1)
    length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / length, ny / length, nz / length


def top_at(material, x, y):
    """The highest top face of the works with this material over a plan point (None if there is none)."""
    best = None
    for points in faces_with(MODELS["site_works"], material):
        if normal(points)[2] < 0.5:
            continue
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        if min(xs) - 1e-6 <= x <= max(xs) + 1e-6 and min(ys) - 1e-6 <= y <= max(ys) + 1e-6:
            z = plane_z(points, x, y)
            best = z if best is None else max(best, z)
    return best


def plane_z(points, x, y):
    """Height of a planar quad's top over (x, y), from its first three corners."""
    (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = points[:3]
    ax, ay, az, bx, by, bz = x1 - x0, y1 - y0, z1 - z0, x2 - x0, y2 - y0, z2 - z0
    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    return z0 - (nx * (x - x0) + ny * (y - y0)) / nz


class HeightsTests(unittest.TestCase):
    def test_png_round_trip_and_refusals(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "h.png"
            values = [0, 1, 65535, 300, 4000, 12345]
            sd.write_png16(path, 3, 2, values)
            self.assertEqual(sd.read_png16(path), (3, 2, values))
            broken = bytearray(path.read_bytes())
            broken[-20] ^= 0xFF
            path.write_bytes(bytes(broken))
            with self.assertRaises(ValueError):
                sd.read_png16(path)
        with self.assertRaises(ValueError):
            sd.write_png16(Path("unused.png"), 2, 1, [0, 70000])

    def test_stored_heights_match_their_record(self):
        record = json.loads((ROOT / SITE["terrain"]["record"]).read_text(encoding="utf-8"))
        self.assertEqual((TERRAIN.width, TERRAIN.height), (record["columns"], record["rows"]))
        low = TERRAIN.base + min(TERRAIN.values) * TERRAIN.unit
        high = TERRAIN.base + max(TERRAIN.values) * TERRAIN.unit
        self.assertAlmostEqual(low, record["elevation_range_m"][0], delta=0.006)
        self.assertAlmostEqual(high, record["elevation_range_m"][1], delta=0.006)
        self.assertRegex(record["response_sha256"], r"^[0-9a-f]{64}$")

    def test_the_records_keep_coordinates_out(self):
        # No latitude/longitude or window keys, and no number the size of an EPSG:32161 coordinate (about 2 x 10^5 m)
        for spec in (SITE["terrain"], SITE["far"]):
            with self.subTest(record=spec["record"]):
                self.check_no_coordinates(json.loads((ROOT / spec["record"]).read_text(encoding="utf-8")))
        self.assertNotIn("18.03", json.dumps(SITE))
        self.assertNotIn("66.36", json.dumps(SITE))

    def check_no_coordinates(self, record):

        def walk(value, key=""):
            if isinstance(value, dict):
                for k, v in value.items():
                    self.assertNotIn(k.lower(), {"lat", "lon", "latitude", "longitude", "west", "east", "north", "south", "bbox"})
                    walk(v, k)
            elif isinstance(value, list):
                for v in value:
                    walk(v, key)
            elif isinstance(value, (int, float)) and key != "response_bytes":
                self.assertFalse(1e5 <= abs(value) < 1e7, f"{key}: {value} looks like a coordinate")
        walk(record)

    def test_the_pin_is_the_house_grade(self):
        self.assertAlmostEqual(TERRAIN.natural(*LAYOUT["pin_in_house_m"]), LAYOUT["grade_m"], delta=0.01)

    def test_the_whole_ground_lies_inside_the_window(self):
        half = SITE["terrain"]["half_size_m"]
        px, py = LAYOUT["pin_in_house_m"]
        for x in (px - half, px + half):
            for y in (py - half, py + half):
                TERRAIN.elevation(x, y)  # raises if outside


class GradingTests(unittest.TestCase):
    def test_house_lot_keeps_the_grade(self):
        self.assertEqual(GRADING.lot_pad(0), LAYOUT["grade_m"])
        low, high = sd.lot_x_range(LAYOUT, 0)
        for k in range(11):
            self.assertEqual(GRADING.delta(low + (high - low) * k / 10), 0.0)

    def test_profile_is_continuous_and_gentle(self):
        x0, x1 = sd.lots_x_range(LAYOUT)
        xs = [x0 + (x1 - x0) * k / 400 for k in range(401)]
        slopes = [abs(GRADING.delta(b) - GRADING.delta(a)) / (b - a) for a, b in zip(xs, xs[1:])]
        self.assertLess(max(slopes), 0.08, "a street steeper than 8 %")

    def test_ground_hides_under_lawns_at_and_near_every_lot_line(self):
        # The review's case (S15 step 2): the ground has a vertex on every lot line; between two lots at different
        # levels it must lie under the lower lawn there, and under each lawn within 1.5 m either side.
        first, last = LAYOUT["lots"]
        width = LAYOUT["lot_width_m"]
        lines = [sd.lot_centre_x(LAYOUT, k) + width / 2 for k in range(first, last + 2)]
        for line in lines:
            for offset in (0.0, -0.3, 0.3, -0.9, 0.9, -1.5, 1.5):
                x = line + offset
                x0, x1 = sd.lots_x_range(LAYOUT)
                if not x0 <= x <= x1:
                    continue
                touching = {GRADING.lot_index(x + e) for e in (-1e-6, 1e-6)} if offset == 0.0 else {GRADING.lot_index(x)}
                lawn = min(GRADING.lot_pad(i) for i in touching)
                for y in (1.0, 8.0, 15.0, 21.0, sd.mirror_y(LAYOUT, 1.0), sd.mirror_y(LAYOUT, 15.0)):
                    with self.subTest(x=round(x, 2), y=y):
                        self.assertLess(sd.ground_z(GRADING, x, y), lawn - 0.02)

    def test_ground_hides_under_the_frontage_everywhere(self):
        x0, x1 = sd.lots_x_range(LAYOUT)
        s0 = LAYOUT["front_line_y"]
        c0 = LAYOUT["curb_y"][0]
        for k in range(661):
            x = x0 + (x1 - x0) * k / 660
            for y in (s0, (s0 + c0) / 2, c0 + 0.01, sd.mirror_y(LAYOUT, s0), sd.mirror_y(LAYOUT, c0 + 0.01)):
                top = min(LAYOUT["strip_top"] + GRADING.delta(x), GRADING.pad(x))
                with self.subTest(x=round(x, 2), y=y):  # at the street's two ends exactly 2 cm under, by design
                    self.assertLessEqual(sd.ground_z(GRADING, x, y), top - 0.02 + 1e-9)

    def test_lawns_reach_below_their_neighbours_and_the_sidewalk(self):
        first, last = LAYOUT["lots"]
        for i in range(first, last + 1):
            low, high = sd.lot_x_range(LAYOUT, i)
            below = [GRADING.lot_pad(j) for j in (i - 1, i + 1) if first <= j <= last]
            below += [LAYOUT["sidewalk_top"] + GRADING.delta(x) for x in (low, high)]
            with self.subTest(lot=i):
                self.assertLess(GRADING.lawn_bottom(i), min(below))

    def test_ground_starts_under_the_end_lawns(self):
        x0, x1 = sd.lots_x_range(LAYOUT)
        for x in (x0, x1):
            for y in (5.0, 18.0, sd.mirror_y(LAYOUT, 5.0)):
                self.assertLess(sd.ground_z(GRADING, x, y), GRADING.pad(x) - 0.01)

    def test_ground_hides_under_lawns_and_street(self):
        for lot in sd.lots(LAYOUT):
            for fx, fy in ((-4.5, 5.0), (0.0, 12.0), (4.5, 20.0), (0.0, -3.5), (2.0, -5.0)):
                x, y = lot.place(LAYOUT, LAYOUT["pin_in_house_m"][0] + fx, fy)
                lawn = GRADING.lot_pad(lot.index) if (lot.across and y < sd.mirror_y(LAYOUT, LAYOUT["front_line_y"])) or \
                    (not lot.across and y > LAYOUT["front_line_y"]) else LAYOUT["strip_top"] + GRADING.delta(x)
                with self.subTest(lot=lot, x=x, y=y):
                    self.assertLess(sd.ground_z(GRADING, x, y), lawn - 0.02)
        band0, band1 = sd.street_band(LAYOUT)
        for x in (-50.0, 0.0, 3.835, 40.0, 90.0):
            for y in (band0, sd.street_centre_y(LAYOUT), band1):
                self.assertLess(sd.ground_z(GRADING, x, y), LAYOUT["gutter_top"] + GRADING.delta(x) - 0.1)


class HouseFitTests(unittest.TestCase):
    def test_p1_boxes_sit_in_the_planting_strip_flush_or_proud(self):
        p0, p1 = LAYOUT["strip_y"]
        for name in ("P1-011", "P1-001", "P1-003"):
            (x0, y0, _), (x1, y1, top) = house_object("13-plumbing", name)
            with self.subTest(box=name):
                self.assertTrue(p1 < y0 and y1 < p0, "inside the strip's depth")
                self.assertTrue(x1 < LAYOUT["apron_x"][0] or x0 > LAYOUT["apron_x"][1], "clear of the apron")
                strip = top_at(sd.LAWN, (x0 + x1) / 2, (y0 + y1) / 2)
                self.assertIsNotNone(strip)
                self.assertTrue(-0.001 <= top - strip <= 0.03, f"top {top} over the strip {strip}")

    def test_driveway_meets_the_carport_floor_and_the_sidewalk(self):
        (fx0, _, _), (fx1, _, ftop) = house_object("01-gf-shell", "Carport floor")
        x0, x1 = LAYOUT["driveway_x"]
        self.assertTrue(fx0 - 0.005 <= x0 and x1 <= fx1 + 0.005, f"driveway {x0}-{x1} past the floor {fx0}-{fx1}")
        at_house = top_at(sd.CONCRETE, (x0 + x1) / 2, -0.001)
        self.assertTrue(0.0 <= ftop - at_house <= 0.01, f"driveway {at_house} under the floor {ftop}")
        at_line = top_at(sd.CONCRETE, (x0 + x1) / 2, LAYOUT["front_line_y"] + 0.001)
        self.assertAlmostEqual(at_line, LAYOUT["sidewalk_top"], delta=0.002)
        slope = (at_house - at_line) / -LAYOUT["front_line_y"]
        self.assertLess(slope, 0.08)

    def test_walk_reaches_the_porch_step_and_carries_a2_008(self):
        (sx0, sy0, sz0), (sx1, _, _) = house_object("10-porch-steps", "Porch lower step")
        self.assertAlmostEqual(LAYOUT["walk_y_end"], sy0, delta=0.002)
        wx0, wx1 = LAYOUT["walk_x"]
        self.assertTrue(sx0 <= wx0 and wx1 <= sx1, "the walk is no wider than the step")
        (bx0, by0, bz0), (bx1, by1, _) = house_object("13-plumbing", "A2-008")
        self.assertAlmostEqual(bz0, LAYOUT["walk_top"], delta=0.001)
        self.assertAlmostEqual(top_at(sd.CONCRETE, (wx0 + wx1) / 2, (by0 + by1) / 2), LAYOUT["walk_top"], delta=0.001)

    def test_splash_blocks_beside_the_house_sit_on_the_lawn(self):
        for name in ("A2-001", "A2-002", "A2-003", "A2-004", "A2-005", "A2-006", "A2-007"):
            (x0, y0, z0), (x1, y1, _) = house_object("13-plumbing", name)
            with self.subTest(block=name):
                self.assertAlmostEqual(top_at(sd.LAWN, (x0 + x1) / 2, (y0 + y1) / 2), LAYOUT["grade_m"], delta=0.005)
                self.assertAlmostEqual(z0, LAYOUT["grade_m"], delta=0.005)

    def test_nothing_rises_inside_the_house(self):
        x0, x1, y0, y1 = HOUSE
        for model, mesh in GROUND_LIKE.items():
            for x, y, z in mesh["vertices"]:
                if x0 + 0.001 < x < x1 - 0.001 and y0 + 0.001 < y < y1 - 0.001:
                    self.assertLessEqual(z, -0.15 + 1e-6, f"{model} rises to {z:.3f} at ({x:.2f}, {y:.2f})")

    def test_walls_stand_clear_of_the_house_and_its_splash_blocks(self):
        x0, x1, y0, y1 = HOUSE
        for points in faces_with(MODELS["site_works"], sd.WALL):
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            gap_x = max(x0 - max(xs), min(xs) - x1, 0.0)
            gap_y = max(y0 - max(ys), min(ys) - y1, 0.0)
            self.assertGreaterEqual(max(gap_x, gap_y), 1.0, f"a wall within 1 m of the house at x {min(xs):.2f}-{max(xs):.2f}")


class MeshTests(unittest.TestCase):
    def test_faces_face_outward_and_none_face_down(self):
        for model, mesh in GROUND_LIKE.items():  # the house's copies have slab undersides and soffits
            down = sum(1 for indices, _ in mesh["faces"] if normal([mesh["vertices"][i] for i in indices])[2] < -0.5)
            self.assertEqual(down, 0, f"{model}: {down} faces look down")

    def test_lots_are_placed_as_described(self):
        own = [lot for lot in sd.lots(LAYOUT) if lot.index == 0 and not lot.across]
        self.assertEqual(len(own), 1)
        self.assertFalse(own[0].mirrored)
        self.assertEqual(own[0].place(LAYOUT, 1.0, 2.0), (1.0, 2.0))
        across = sd.Lot(0, True, False)
        self.assertEqual(across.place(LAYOUT, LAYOUT["pin_in_house_m"][0], LAYOUT["front_line_y"]),
                         (LAYOUT["pin_in_house_m"][0], sd.mirror_y(LAYOUT, LAYOUT["front_line_y"])))

    def test_materials_map_to_existing_lookdev_instances(self):
        lookdev = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
        names = {r["name"] for r in lookdev["instances"]}
        used = {m for mesh in MODELS.values() for _, m in mesh["faces"]}
        self.assertEqual(used, set(SITE["built"]["materials"]))
        for slot, instance in SITE["built"]["materials"].items():
            with self.subTest(slot=slot):
                self.assertIn(instance, names)

    def test_site_models_are_placed_at_the_origin_unturned(self):
        for piece in SITE["pieces"]:
            if piece in COPY_PIECES:  # NeighbourTests
                continue
            self.assertEqual(sp.location_unreal(piece["location_m"]), (0.0, 0.0, 0.0))
            self.assertEqual(sp.yaw_unreal(piece["facing_deg"]), 0.0)
        self.assertEqual(set(SITE["models"]), set(MODELS))


class FarLandTests(unittest.TestCase):
    FAR = MODELS["site_far"]
    EDGE = sf.edge_ring(SITE)
    HALF = SITE["terrain"]["half_size_m"]

    def land_faces(self):
        return [f for f, m in self.FAR["faces"] if m == sf.FAR_GROUND]

    def test_far_heights_match_their_record(self):
        far = sf.FarTerrain(SITE)
        record = json.loads((ROOT / SITE["far"]["record"]).read_text(encoding="utf-8"))
        land = [far.base + v * far.unit for v in far.values if v != far.sea_value]
        self.assertAlmostEqual(min(land), record["land_range_m"][0], delta=far.unit)
        self.assertAlmostEqual(max(land), record["land_range_m"][1], delta=far.unit)
        self.assertAlmostEqual(1 - len(land) / len(far.values), record["sea_share"], delta=1e-4)
        self.assertLess(record["highest_shore_m"], 15.0)

    def test_far_land_starts_on_the_grounds_own_edge(self):
        # The first ring is the ground mesh's outer row, the very same vertices: the two meshes share their edge.
        ground = set(MODELS["site_ground"]["vertices"])
        first = self.FAR["vertices"][:len(self.EDGE)]
        self.assertEqual(len(first), 2 * (len(sd.ground_lines(SITE)[0]) + len(sd.ground_lines(SITE)[1])) - 4)
        for vertex in first:
            self.assertIn(vertex, ground)

    def test_far_land_has_no_crack_between_its_rings(self):
        # Every edge is shared by two faces, but the ground's edge (shared with the ground) and the skirt's outer edge.
        count = {}
        for face in self.land_faces():
            for a, b in zip(face, face[1:] + face[:1]):
                count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
        self.assertEqual(max(count.values()), 2)
        open_edges = {e for e, n in count.items() if n == 1}
        n = len(self.EDGE)
        inner = {frozenset((k, (k + 1) % n)) for k in range(n)}
        self.assertTrue(inner <= open_edges, "the ground's edge is not used once")
        skirt = open_edges - inner
        for edge in skirt:
            for index in edge:
                x, y, _ = self.FAR["vertices"][index]
                px, py = LAYOUT["pin_in_house_m"]
                self.assertAlmostEqual(max(abs(x - px), abs(y - py)), SITE["far"]["skirt_half_size_m"], delta=0.01)

    def test_far_land_stays_outside_the_ground(self):
        px, py = LAYOUT["pin_in_house_m"]
        for face in self.land_faces():
            for index in face:
                x, y, _ = self.FAR["vertices"][index]
                self.assertGreaterEqual(max(abs(x - px), abs(y - py)), self.HALF - 1e-6)

    def test_the_surveys_agree_and_meet(self):
        self.assertLess(abs(self.FAR["join_offset_m"]), 1.0, "the far heights' datum is off")
        # one ring out, the far land is within a few metres of the edge it leans away from
        size = sf.ring_sizes(self.HALF, SITE["far"])[0]
        ring = self.FAR["vertices"][len(self.EDGE):len(self.EDGE) + len(sf.square_ring((0, 0), size, SITE["far"]["near_step_m"]))]
        for x, y, z in ring:
            nearest = min(self.EDGE, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
            self.assertLess(abs(z - sd.ground_z(GRADING, nearest[0], nearest[1])), 10.0)  # 8.2 m at worst (2026-11-30)

    def test_far_heights_cover_the_far_square_as_turned(self):
        # fetch_site_far.HALF_M was sized for far.half_size_m turned by grid_bearing_deg; sampling raises outside it
        far, half = sf.FarTerrain(SITE), SITE["far"]["half_size_m"]
        px, py = LAYOUT["pin_in_house_m"]
        for dx in (-half, 0.0, half):
            for dy in (-half, 0.0, half):
                far.elevation(px + dx, py + dy)

    def test_every_face_looks_up_and_no_edge_runs_twice_the_same_way(self):
        # A flipped triangle or skirt quad would still share its edges; its winding gives it away.
        seen = set()
        for face, _ in self.FAR["faces"]:
            points = [self.FAR["vertices"][i] for i in face]
            self.assertGreater(normal(points)[2], 0.0, f"face {face} does not look up")
            for a, b in zip(face, face[1:] + face[:1]):
                self.assertNotIn((a, b), seen)
                seen.add((a, b))

    def test_the_sea_lies_at_sea_level_far_below_the_lot_and_to_the_south(self):
        sea = [[self.FAR["vertices"][i] for i in f] for f, m in self.FAR["faces"] if m == sf.SEA]
        self.assertEqual(len(sea), 1)
        self.assertEqual({round(z, 6) for _, _, z in sea[0]}, {round(self.FAR["sea_z"], 6)})
        self.assertLess(self.FAR["sea_z"], min(z for _, _, z in MODELS["site_ground"]["vertices"]) - 40.0)
        under = [(x, y) for x, y, z in self.FAR["vertices"][:-4] if z < self.FAR["sea_z"]]
        self.assertTrue(under, "no land under the sea: the shore is missing")
        px, py = LAYOUT["pin_in_house_m"]
        self.assertGreater(sum(y for _, y in under) / len(under), py, "the sea is not to the south (+Y)")


    def test_the_skirt_rings_lie_where_and_as_high_as_described(self):
        # Two rings: skirt_drop_m past the far edge, then at skirt_half_size_m; each one point per edge point, its
        # height the edge's averaged and sunk where low. The Blender check of 2026-11-30 showed the shore's skirt as
        # strips across the sea to the horizon; the review found ridges running out as streaks.
        spec, (px, py) = SITE["far"], LAYOUT["pin_in_house_m"]
        sea_z, floor = self.FAR["sea_z"], self.FAR["sea_z"] + spec["sea_floor_m"]
        vertices = self.FAR["vertices"][:-4]
        edge = [v for v in vertices if abs(max(abs(v[0] - px), abs(v[1] - py)) - spec["half_size_m"]) < 0.01]
        edge_z = [z for _, _, z in edge]
        for size, either_side in zip((spec["half_size_m"] + spec["skirt_drop_m"], spec["skirt_half_size_m"]),
                                     spec["skirt_smooth_points"]):
            ring = [v for v in vertices if abs(max(abs(v[0] - px), abs(v[1] - py)) - size) < 0.01]
            with self.subTest(ring=size):
                self.assertEqual(len(ring), len(edge))
                want = sf.skirt_heights(edge_z, either_side, sea_z, floor, spec["skirt_coast_m"])
                for (_, _, z), w, k in zip(ring, want, range(len(ring))):
                    self.assertAlmostEqual(z, w, delta=1e-9)
                    near = [edge_z[(k + d) % len(edge)] for d in range(-either_side, either_side + 1)]
                    if sum(near) / len(near) <= sea_z:  # where the edge is sea, the skirt lies under the sea
                        self.assertLess(z, sea_z)


class NeighbourTests(unittest.TestCase):
    """D047: the copies of this house on the street's other lots, and the existing houses behind."""

    def placed(self, piece, point):
        """A model point where Unreal puts it: turned by the piece's facing about the origin, then moved."""
        x, y, z = point
        a = math.radians(sp.plan_rotation(piece["facing_deg"]))
        loc = piece["location_m"]
        return x * math.cos(a) - y * math.sin(a) + loc[0], x * math.sin(a) + y * math.cos(a) + loc[1], z + loc[2]

    def test_the_shell_is_the_masters_outside_now(self):
        import hashlib
        shell = sn.load(SITE, "shell")
        master = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))["master_model"]
        self.assertEqual(shell["master"], master)
        self.assertEqual(shell["master_sha256"], hashlib.sha256((ROOT / master).read_bytes()).hexdigest(),
                         "the master changed since the shell was written: run scripts/run_house_shell.py")
        self.assertEqual(shell["counts"]["vertices"], len(shell["vertices"]))
        self.assertEqual(shell["counts"]["faces"], len(shell["faces"]))
        low, high = shell["bounds_m"]
        self.assertAlmostEqual(high[0] - low[0], 7.67, delta=0.1)  # the house's width, its trims included
        self.assertAlmostEqual(low[1], 0.0, delta=0.2)  # the carport's front

    def test_one_copy_on_every_lot_but_the_houses_own(self):
        self.assertEqual(COPY_PIECES, sn.placements(SITE, GRADING),
                         "site.json's house copies differ from the layout: run scripts/site_neighbours.py --write-pieces")
        lots = sn.copies(LAYOUT)
        self.assertEqual(len(lots), 2 * (LAYOUT["lots"][1] - LAYOUT["lots"][0] + 1) - 1)
        self.assertNotIn((0, False), {(lot.index, lot.across) for lot in lots})
        paints = set(SITE["neighbours"]["paints"])
        for lot, piece in zip(lots, COPY_PIECES):
            with self.subTest(piece=piece["name"]):
                self.assertEqual(piece["model"], sn.MIRRORED if lot.mirrored else sn.COPY)
                self.assertIn(piece["materials"][sn.PAINT], paints)

    def test_each_copy_lands_where_the_paving_rule_puts_the_house(self):
        shell = sn.shell_mesh(sn.load(SITE, "shell"))["vertices"]
        for lot, piece in zip(sn.copies(LAYOUT), COPY_PIECES):
            model = MODELS[piece["model"]]["vertices"]
            self.assertEqual(len(model), len(shell))
            worst = 0.0
            for (x, y, z), point in zip(shell, model):  # every vertex of every copy
                want = (*lot.place(LAYOUT, x, y), z + GRADING.lot_delta(lot.index))
                worst = max(worst, *(abs(g - w) for g, w in zip(self.placed(piece, point), want)))
            self.assertLess(worst, 0.002, piece["name"])

    def test_unreal_puts_each_copy_where_the_house_frame_says(self):
        # The same placement in Unreal's own terms: the mesh imported with Y negated and centimetres
        # (staging_pieces.location_unreal), turned by the actor's yaw (+X towards +Y), then moved to the actor.
        for piece in COPY_PIECES:
            yaw = math.radians(sp.yaw_unreal(piece["facing_deg"]))
            ox, oy, oz = sp.location_unreal(piece["location_m"])
            for point in MODELS[piece["model"]]["vertices"][::101]:
                lx, ly, lz = sp.location_unreal(point)
                ux, uy = lx * math.cos(yaw) - ly * math.sin(yaw) + ox, lx * math.sin(yaw) + ly * math.cos(yaw) + oy
                house = (ux / 100.0, -uy / 100.0, (lz + oz) / 100.0)
                for got, want in zip(house, self.placed(piece, point)):
                    self.assertAlmostEqual(got, want, delta=1e-6, msg=piece["name"])

    def test_the_shells_objects_are_not_inside_out(self):
        # Each closed part encloses a positive volume when its faces wind counter-clockwise from outside; flat parts
        # (panes, trims) enclose about none. A part inside out (a negative scale in the master) would show negative.
        shell = sn.load(SITE, "shell")
        points, start = shell["vertices"], 0
        for obj in shell["objects"]:
            volume = 0.0
            for face in shell["faces"][start:start + obj["faces"]]:
                a, ring = points[face[1]], face[2:]
                for b, c in zip((points[i] for i in ring), (points[i] for i in ring[1:])):
                    volume += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                               + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
            start += obj["faces"]
            self.assertGreater(volume, -1e-4, f"{obj['name']} encloses {volume:.4f} m3: inside out")
        self.assertEqual(start, len(shell["faces"]))

    def test_the_mirrored_copy_faces_keep_their_outward_side(self):
        copy, mirrored = MODELS[sn.COPY], MODELS[sn.MIRRORED]
        self.assertEqual(len(copy["faces"]), len(mirrored["faces"]))
        for (fa, ma), (fb, mb) in zip(copy["faces"], mirrored["faces"]):  # every face
            na = normal([copy["vertices"][i] for i in fa])
            nb = normal([mirrored["vertices"][i] for i in fb])
            self.assertEqual(ma, mb)
            for got, want in zip(nb, (-na[0], na[1], na[2])):
                self.assertAlmostEqual(got, want, delta=1e-6)

    def test_the_copies_drop_only_the_interior_door_and_map_every_material(self):
        shell = sn.load(SITE, "shell")
        dropped = sum(1 for f in shell["faces"] if shell["materials"][f[0]] == sn.DROPPED)
        self.assertEqual(len(MODELS[sn.COPY]["faces"]), len(shell["faces"]) - dropped)
        self.assertEqual({m for _, m in MODELS[sn.COPY]["faces"]}, set(sn.NEIGHBOUR_SLOTS.values()))

    def test_existing_houses_stand_behind_on_their_ground_and_clear_of_the_street(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import site_existing_import as sei
        existing = sn.load(SITE, "existing")
        strip = sei.strip_box(SITE)
        mesh = MODELS[sn.EXISTING]
        start, spec = 0, SITE["neighbours"]
        for ring in existing["footprints"]:
            n = len(ring)
            with self.subTest(footprint=ring[0]):
                self.assertGreater(sd.signed_area(ring), 0)
                xs, ys = [p[0] for p in ring], [p[1] for p in ring]
                self.assertTrue(max(xs) < strip[0] or min(xs) > strip[1] or max(ys) < strip[2] or min(ys) > strip[3])
                ground = [sd.ground_z(GRADING, x, y) for x, y in ring]
                bottom, top = mesh["vertices"][start][2], mesh["vertices"][start + n][2]
                self.assertAlmostEqual(bottom, min(ground) - spec["existing_sink_m"], delta=1e-9)
                self.assertAlmostEqual(top, max(ground) + spec["existing_height_m"], delta=1e-9)
            start += 2 * n
        self.assertEqual(start, len(mesh["vertices"]))

    def test_existing_houses_file_keeps_only_footprints_in_house_metres(self):
        # No OpenStreetMap ids or tags (the importer keeps none of them), and the footprints are in the house's frame,
        # not the projection's: each lies behind the rear wall or past an end of the new street, which only house x
        # and y say (D047; 50 behind, 3 past the west end). Their shapes alone can still be matched to the map, as the
        # ground heights can; the owner was told (S15 step 3 record).
        existing = sn.load(SITE, "existing")
        self.assertEqual(set(existing), {"scope", "source", "credit", "licence", "frame", "selection", "counts", "footprints"})
        self.assertIn("OpenStreetMap", existing["credit"])
        rear = LAYOUT["rear_line_y"] + LAYOUT["rear_wall_thickness_m"]
        x0, x1 = sd.lots_x_range(LAYOUT)
        reach = LAYOUT["blend_m"]
        for ring in existing["footprints"]:
            for point in ring:
                self.assertEqual(len(point), 2)
                self.assertTrue(all(isinstance(v, (int, float)) and abs(v) < 300 for v in point))
            xs, ys = [p[0] for p in ring], [p[1] for p in ring]
            self.assertTrue(min(ys) > rear or max(xs) < x0 - reach or min(xs) > x1 + reach, ring[0])

    def test_every_paint_and_piece_instance_exists(self):
        lookdev = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
        names = {r["name"] for r in lookdev["instances"]}
        for name in SITE["neighbours"]["paints"] + [n for p in SITE["pieces"] for n in p.get("materials", {}).values()]:
            with self.subTest(instance=name):
                self.assertIn(name, names)


def signed_volume(mesh):
    """The enclosed volume of a closed mesh: positive when every face winds counter-clockwise seen from outside."""
    total = 0.0
    for indices, _ in mesh["faces"]:
        a = mesh["vertices"][indices[0]]
        for b, c in zip(indices[1:], indices[2:]):
            total += sst.dot(a, sst.cross(mesh["vertices"][b], mesh["vertices"][c])) / 6.0
    return total


def distance_to_segment(p, a, b):
    ab, ap = sst.sub(b, a), sst.sub(p, a)
    t = max(0.0, min(1.0, sst.dot(ap, ab) / sst.dot(ab, ab)))
    d = sst.sub(ap, sst.scale(ab, t))
    return math.sqrt(sst.dot(d, d))


class StreetTests(unittest.TestCase):
    """S15 step 3 part 2 (D047): poles, wires, street lights and a hydrant (scripts/site_street.py)."""
    POLES = sst.poles(SITE, GRADING)
    MESH = MODELS[sst.POLES]
    WIRES = MODELS[sst.WIRES_MODEL]

    def test_shapes_wind_outward(self):
        box = sst.Mesh()
        box.box(1.0, 3.0, -1.0, 0.5, 2.0, 2.5, "x")
        self.assertAlmostEqual(signed_volume(box.mesh()), 2.0 * 1.5 * 0.5, places=9)
        # away from the origin, so that every face (both caps included) counts toward the volume
        for path in ([(5, 3, 2), (5, 3, 4)], [(5, 3, 2), (8, 3, 2)], [(5, 3, 2), (7, 4, 2.5), (9, 4, 1.5), (10, 6, 2)]):
            tube = sst.Mesh()
            tube.sweep(path, [0.1] * len(path), 24, "x")
            self.assertGreater(signed_volume(tube.mesh()), 0.0, f"a tube along {path} is inside out")
        tube = sst.Mesh()  # a cap turned the wrong way would take its disc off the volume instead of adding it
        tube.sweep([(5, 3, 2), (5, 3, 4)], [0.1, 0.1], 64, "x")
        self.assertAlmostEqual(signed_volume(tube.mesh()), math.pi * 0.01 * 2, delta=0.002)

    def test_poles_stand_in_the_far_strip_on_lot_lines_clear_of_the_aprons(self):
        (p0, p1), first, last = LAYOUT["strip_y"], *LAYOUT["lots"]
        strip = sorted((sd.mirror_y(LAYOUT, p0), sd.mirror_y(LAYOUT, p1)))
        r = sst.POLE_RADII_M[0]
        self.assertEqual(len(self.POLES), 6)
        self.assertEqual([p["number"] for p in self.POLES if p["light"]], [2, 4, 6])
        for pole in self.POLES:
            with self.subTest(pole=pole["number"]):
                self.assertTrue(strip[0] + r < pole["y"] < strip[1] - r, "inside the far planting strip")
                inset = SITE["street"]["end_pole_inset_m"] if pole["k"] in (first, last + 1) else 0.0
                self.assertAlmostEqual(abs(pole["x"] - sst.lot_line_x(LAYOUT, pole["k"])), inset, places=6)
                x0, x1 = sd.lots_x_range(LAYOUT)
                self.assertTrue(x0 + r < pole["x"] < x1 - r, "within the street's lots")
                for lot in (lot for lot in sd.lots(LAYOUT) if lot.across):
                    xs = sorted(lot.place(LAYOUT, x, 0.0)[0] for x in LAYOUT["apron_x"])
                    self.assertGreater(max(xs[0] - pole["x"], pole["x"] - xs[1]) - r, 0.5, f"lot {lot.index}'s apron")
                top = top_at(sd.LAWN, pole["x"], pole["y"])
                self.assertIsNotNone(top)
                # the strip's top runs straight between lot lines, the profile curves: millimetres apart
                self.assertAlmostEqual(pole["ground"], top, delta=0.01, msg="the pole stands on the strip's lawn")

    def test_wires_clear_the_street_and_each_other(self):
        rests = [sst.wire_points(p) for p in self.POLES]
        paths = {name: sst.wire_path([r[name] for r in rests], sag) for name, _, sag in sst.WIRES}
        for name, path in paths.items():
            with self.subTest(wire=name):
                # the wires run over the planting strip, along the street: 4.7 m is the US code's least over a road
                clearance = min(z - sst.strip_ground(GRADING, x) for x, _, z in path)
                self.assertGreater(clearance, 4.7 if name == "telecom" else 7.5, "over the strip below")
                self.assertTrue(all(abs(a[1] - b[1]) < 1e-9 for a, b in zip(path, path[1:])), "a straight run in plan")
                half = sst.WIRE_SEGMENTS // 2
                for span in range(len(self.POLES) - 1):  # each span sags at its middle by about its sag
                    a, mid, b = (path[span * sst.WIRE_SEGMENTS + j] for j in (0, half, sst.WIRE_SEGMENTS))
                    drop = (a[2] + b[2]) / 2 - mid[2]
                    sag = dict((n, s) for n, _, s in sst.WIRES)[name] * (abs(b[0] - a[0]) / sst.NOMINAL_SPAN_M) ** 2
                    self.assertAlmostEqual(drop, sag, delta=0.002, msg=f"span {span + 1}")
                for pole in (p for p in self.POLES if p["light"]):  # and passes clear of the street lights' heads
                    x0, x1, y0, y1, z0, z1 = sst.head_box(pole)
                    gap = min(math.dist(q, (min(max(q[0], x0), x1), min(max(q[1], y0), y1),
                                            min(max(q[2], z0), z1 + sst.HEAD_UPPER_M))) for q in path)
                    self.assertGreater(gap, 0.5, f"pole {pole['number']}'s head")
        names = list(paths)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                gap = min(math.dist(p, q) for p in paths[a] for q in paths[b])
                self.assertGreater(gap, 0.6, f"{a} and {b} come within {gap:.2f} m")
        for pole in self.POLES:  # each wire rests on its pole's insulator or bracket, clear of the light's arm
            for name, point in sst.wire_points(pole).items():
                self.assertLess(math.hypot(point[0] - pole["x"], point[1] - pole["y"]), sst.CROSSARM_HALF_M)
                if pole["light"]:
                    x0, x1, y0, y1, z0, z1 = sst.head_box(pole)
                    arm = ((pole["x"], pole["y"], pole["ground"] + sst.ARM_Z_M), (pole["x"], (y0 + y1) / 2, z1))
                    self.assertGreater(distance_to_segment(point, *arm), 0.9, f"{name} and the light's arm")

    def test_street_lights_in_lighting_json_are_the_heads_built_here(self):
        lighting = json.loads((ROOT / sst.LIGHTING).read_text(encoding="utf-8"))
        self.assertEqual(lighting["site_fixtures"], sst.light_fixtures(SITE, GRADING),
                         "run: python3 scripts/site_street.py --write-lights")
        self.assertIn(SITE["street"]["light_type"], lighting["fixture_types"])
        near, far = LAYOUT["pavement_y"][0], sd.mirror_y(LAYOUT, LAYOUT["pavement_y"][0])
        for row in lighting["site_fixtures"]:
            (x0, y0, z0), (x1, y1, _) = row["housing_bounds_m"]
            with self.subTest(light=row["id"]):
                self.assertTrue(far < y0 < y1 < near, "the lens over the street")
                self.assertTrue(7.5 < z0 - (LAYOUT["crown_top"] + GRADING.delta((x0 + x1) / 2)) < 9.5, "about 8.3 m up")
                face = lighting["fixture_types"][row["type"]]["face_m"]
                self.assertTrue(face[0] <= x1 - x0 and face[1] <= y1 - y0, "the glowing face fits the lens")
                under = [points for points in faces_with(self.MESH, sst.METAL) if normal(points)[2] < -0.99
                         and all(abs(p[2] - z0) < 1e-3 for p in points)
                         and min(p[0] for p in points) <= x0 + 1e-3 and max(p[0] for p in points) >= x1 - 1e-3
                         and min(p[1] for p in points) <= y0 + 1e-3 and max(p[1] for p in points) >= y1 - 1e-3]
                self.assertEqual(len(under), 1, "the lens is the underside of a head built in the model")

    def test_hydrant_stands_in_this_sides_strip_clear_of_the_house_boxes(self):
        x, y, ground, toward = sst.hydrant_place(SITE, GRADING)
        p0, p1 = LAYOUT["strip_y"]
        reach = max(r for _, _, r, _ in sst.HYDRANT_PARTS)
        self.assertTrue(p1 + reach < y < p0 - reach, "inside this side's planting strip")
        self.assertEqual(toward, -1.0, "the pumper nozzle faces the street")
        self.assertAlmostEqual(ground, top_at(sd.LAWN, x, y), delta=0.01)
        for lot in (lot for lot in sd.lots(LAYOUT) if not lot.across):
            xs = sorted(lot.place(LAYOUT, v, 0.0)[0] for v in LAYOUT["apron_x"])
            self.assertGreater(max(xs[0] - x, x - xs[1]), reach + 0.5, f"lot {lot.index}'s apron")
        for name in ("P1-011", "P1-001", "P1-003"):
            (x0, _, _), (x1, _, _) = house_object("13-plumbing", name)
            self.assertGreater(max(x0 - x, x - x1), 2.0, name)

    def test_nothing_in_the_house_or_at_a_camera(self):
        x0, x1, y0, y1 = HOUSE
        views = json.loads((ROOT / "unreal/lookdev/views.json").read_text(encoding="utf-8"))
        cameras = [(s["id"], (s["location"][0] / 100, -s["location"][1] / 100, s["location"][2] / 100))
                   for s in views["spots"]["s15"]]
        vertices = self.MESH["vertices"] + self.WIRES["vertices"]
        for x, y, z in vertices:
            self.assertFalse(x0 < x < x1 and y0 < y < y1, f"inside the house at ({x:.2f}, {y:.2f})")
        for spot, camera in cameras:
            gap = min(math.dist(camera, v) for v in vertices)
            self.assertGreater(gap, 1.0, f"the {spot} camera is {gap:.2f} m from the street's details")

    def test_two_models_placed_at_the_origin(self):
        for name, mesh, slots in ((sst.POLES, self.MESH, {sst.POLE, sst.METAL, sst.HYDRANT}),
                                  (sst.WIRES_MODEL, self.WIRES, {sst.WIRE})):
            with self.subTest(model=name):
                self.assertEqual({m for _, m in mesh["faces"]}, slots)
                self.assertTrue(mesh["smooth"])
                pieces = [p for p in SITE["pieces"] if p["model"] == name]
                self.assertEqual([(p["location_m"], p["facing_deg"]) for p in pieces], [([0, 0, 0], -90)])
                n = len(mesh["vertices"])
                self.assertTrue(all(0 <= i < n for f, _ in mesh["faces"] for i in f))
                self.assertLess(n, 20000, "a light model")

    def test_wires_are_a_model_of_their_own_that_widens_with_distance(self):
        # LOOK-004: M_Site_Wire moves the vertices, so the model is drawn without Nanite, casts no shadow (the wires' real
        # ones are faint) and holds nothing but the wires.
        rules = (ROOT / "scripts/unreal/apply_mesh_rules.py").read_text(encoding="utf-8")
        self.assertIn(f'NO_NANITE = {{"{sst.WIRES_MODEL}"}}', rules)
        piece = next(p for p in SITE["pieces"] if p["model"] == sst.WIRES_MODEL)
        self.assertIs(piece["component"]["cast_shadow"], False)
        lookdev = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
        row = next(r for r in lookdev["instances"] if r["name"] == SITE["built"]["materials"][sst.WIRE])
        self.assertEqual(lookdev["masters"][row["parent"]]["kind"], "wire")
        radius_cm = lookdev["parameters"]["wire"]["scalars"]["WireRadius_cm"]["default"]
        self.assertAlmostEqual(radius_cm, sst.WIRE_RADIUS_M["primary top"] * 100)
        # nothing but the wires' own rings and caps, counted
        rests = [sst.wire_points(p) for p in self.POLES]
        rings = sum(len(sst.wire_path([r[name] for r in rests], sag)) * sst.WIRE_SIDES for name, _, sag in sst.WIRES)
        self.assertEqual(len(self.WIRES["vertices"]), rings + 2 * sst.WIRE_SIDES * len(sst.WIRES), "the rings and two caps each")

    def test_retired_models_are_gone_from_the_build_and_the_list(self):
        self.assertEqual(SITE["retired_models"], ["site_street"])
        for name in SITE["retired_models"]:
            self.assertNotIn(name, SITE["models"])
            self.assertNotIn(name, MODELS)
            self.assertFalse((ROOT / f"exports/site/s15/{name}.glb").exists(), name)


def boxes_overlap(a, b, gap=0.0):
    """Whether two plan boxes (x0, y0, x1, y1) come within `gap` of each other."""
    return a[0] - gap < b[2] and b[0] - gap < a[2] and a[1] - gap < b[3] and b[1] - gap < a[3]


def lot_box(lot, x0, x1, y0, y1):
    """A rectangle of lot 0's layout carried onto a lot, as a plan box."""
    corners = [lot.place(LAYOUT, x, y) for x in (x0, x1) for y in (y0, y1)]
    return (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners))


class PlantTests(unittest.TestCase):
    """S15 step 3 part 3 (D047): the five Poly Haven plants (unreal/site/plants.json, scripts/site_plants.py)."""
    DATA = spl.load()
    PIECES = DATA["pieces"]
    LOTS = {(lot.index, lot.across): lot for lot in sd.lots(LAYOUT)}
    LOOKDEV = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))

    def lot_of(self, piece):
        parts = piece["name"].split("lot ")[1].split(",")[0].split()
        return self.LOTS[(int(parts[0]), parts[1] == "across")]

    def test_pieces_are_the_layouts(self):
        self.assertEqual(self.PIECES, spl.pieces(SITE, GRADING, self.DATA), "run: python3 scripts/site_plants.py --write-pieces")
        names = [p["name"] for p in self.PIECES]
        self.assertEqual(len(names), len(set(names)))
        self.assertLess(len(self.PIECES), 400, "every plant is an actor in the editor")
        for piece in self.PIECES:
            self.assertIn(piece["model"], self.DATA["models"])
            self.assertTrue(0.1 <= piece["scale"] <= 2.0 and -180.0 <= piece["facing_deg"] <= 180.0, piece["name"])

    def test_models_are_checked_downloads_with_cut_out_leaves(self):
        record = json.loads((ROOT / self.DATA["polyhaven"]["s15-plants"]["evidence"]).read_text(encoding="utf-8"))
        self.assertTrue(record["all_md5_match"])
        checked = {r["file"] for r in record["files"] if r["md5_match"]}
        materials = {c["asset"]: set(c["materials"]) for c in record["gltf_checks"]}
        sources = (ROOT / "docs/ASSET_SOURCES.md").read_text(encoding="utf-8")
        for model, spec in self.DATA["models"].items():
            with self.subTest(model=model):
                self.assertEqual((spec["source"], spec["batch"]), ("polyhaven", "s15-plants"))
                self.assertIn(spec["file"], checked)
                self.assertTrue(any(f.startswith(f"{model}/") and f.endswith(".bin") for f in checked))
                self.assertTrue(spec["materials"] and set(spec["materials"]) <= materials[model])
                for slot, name in spec["materials"].items():  # LOOK-005: each leaf slot takes this plant's own foliage instance
                    row = next(r for r in self.LOOKDEV["instances"] if r["name"] == name)
                    self.assertEqual((row["parent"], row["texture_set"]), ("M_Plant_Foliage", model), slot)
                self.assertIs(spec["collision"], False, "the walker passes through foliage; no leaf collision is built")
                self.assertIn(f"{self.DATA['content']}/{model}", sources)

    def test_extents_and_blend_modes_match_the_downloads(self):
        folder = Path(self.DATA["polyhaven"]["s15-plants"]["folder"]).expanduser()
        if not folder.is_dir():
            self.skipTest("the plants' download folder is not on this machine")
        for model, spec in self.DATA["models"].items():
            with self.subTest(model=model):
                gltf = json.loads((folder / spec["file"]).read_text(encoding="utf-8"))
                low, high = [math.inf] * 3, [-math.inf] * 3
                for node in (n for n in gltf["nodes"] if "mesh" in n):
                    self.assertFalse({"matrix", "children", "rotation", "scale"} & set(node))
                    t = node.get("translation", [0, 0, 0])
                    for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                        accessor = gltf["accessors"][primitive["attributes"]["POSITION"]]
                        for i in range(3):
                            low[i] = min(low[i], accessor["min"][i] + t[i])
                            high[i] = max(high[i], accessor["max"][i] + t[i])
                for got, want in zip(spec["local_extent_m"][0] + spec["local_extent_m"][1], sum(sp.gltf_to_local(low, high), ())):
                    self.assertAlmostEqual(got, want, delta=0.001)
                blend = {m["name"] for m in gltf["materials"] if m.get("alphaMode") == "BLEND"}
                self.assertEqual(blend, set(spec["materials"]), "every BLEND material, and only those")
                files = self.LOOKDEV["textures"][model]["files"]
                for m in (m for m in gltf["materials"] if m["name"] in blend):
                    # the instance's maps are the ones the model's own material uses, on UV 0 with no factor of its own;
                    # its colour is a JPEG without transparency, which comes as a map of its own (Alpha)
                    pbr = m["pbrMetallicRoughness"]
                    self.assertNotIn("baseColorFactor", pbr)
                    for role, texture in (("BaseColor", pbr["baseColorTexture"]), ("Normal", m["normalTexture"]),
                                          ("ARM", pbr["metallicRoughnessTexture"])):
                        self.assertEqual(texture.get("texCoord", 0), 0)
                        self.assertNotIn("extensions", texture, "no shift or scale of its own (KHR_texture_transform)")
                        self.assertEqual(gltf["images"][gltf["textures"][texture["index"]]["source"]]["uri"], files[role])
                    self.assertTrue(files["BaseColor"].endswith(".jpg"))

    def test_the_houses_lot_has_periwinkle_beside_the_walk_and_nothing_else(self):
        own = [p for p in self.PIECES if p["name"].startswith(("Periwinkle, lot 0 this side", "Shrub, lot 0 this side",
                                                               "Jacaranda, lot 0 this side"))]
        self.assertEqual(len(own), len(self.DATA["layout"]["garden"]["bed_rows_y"]))
        x0, x1 = sd.lot_x_range(LAYOUT, 0)
        lot0 = (x0, LAYOUT["front_line_y"], x1, LAYOUT["rear_line_y"])
        walk_x0, porch = LAYOUT["walk_x"][0], LAYOUT["walk_y_end"]
        wall_face = x0 + LAYOUT["wall_thickness_m"] / 2
        for piece in self.PIECES:
            box = spl.box(self.DATA, piece)
            if piece in own:
                self.assertEqual(piece["model"], spl.PERIWINKLE)
                self.assertTrue(wall_face + 0.5 < box[0] and box[2] < walk_x0 - 0.1, f"{piece['name']}: beside the walk")
                self.assertTrue(LAYOUT["front_line_y"] < box[1] and box[3] < porch, piece["name"])
                self.assertLess(piece["location_m"][2] + spl.scaled_extent(self.DATA, spl.PERIWINKLE, 1.0)[1][2], 0.3,
                                "low enough not to hide the front")
            else:
                self.assertFalse(boxes_overlap(box, lot0), f"{piece['name']} stands on the house's lot")

    def test_garden_plants_stand_on_their_lots_lawn_clear_of_house_drive_and_walk(self):
        garden = spl.garden(SITE, GRADING, self.DATA["layout"]["garden"])
        self.assertEqual(garden, self.PIECES[:len(garden)])
        (hx0, hy0, _), (hx1, hy1, _) = json.loads((ROOT / SITE["neighbours"]["shell"]).read_text(encoding="utf-8"))["bounds_m"]
        house = (hx0, hx1, hy0, hy1)  # the copies' (and the house's own) outside, from the shell
        for piece in garden:
            lot, box = self.lot_of(piece), spl.box(self.DATA, piece)
            with self.subTest(piece=piece["name"]):
                lx0, lx1 = sd.lot_x_range(LAYOUT, lot.index)
                inner = LAYOUT["wall_thickness_m"] / 2
                self.assertTrue(lx0 + inner < box[0] and box[2] < lx1 - inner, "within the lot's side walls")
                far, near = sorted(sd.mirror_y(LAYOUT, v) if lot.across else v for v in (LAYOUT["front_line_y"], LAYOUT["rear_line_y"]))
                if piece["model"] == spl.JACARANDA:  # its trunk in the back yard; its crown may reach over the rear wall
                    self.assertTrue(far < piece["location_m"][1] < near, "the trunk in the back yard")
                    self.assertTrue(far - 3.0 < box[1] and box[3] < near + 3.0, "the crown at most 3 m over the rear wall")
                else:
                    self.assertTrue(far < box[1] and box[3] < near, "between the front line and the rear wall")
                gap = 0.5 if piece["model"] == spl.JACARANDA else 0.05
                for x0, x1, y0, y1 in (house, (*LAYOUT["driveway_x"], LAYOUT["front_line_y"], 0.0),
                                       (*LAYOUT["walk_x"], LAYOUT["front_line_y"], LAYOUT["walk_y_end"])):
                    self.assertFalse(boxes_overlap(box, lot_box(lot, x0, x1, y0, y1), gap), (x0, x1, y0, y1))
                sink = {spl.PERIWINKLE: "bed_sink_m", spl.SEARSIA: "shrub_sink_m", spl.JACARANDA: "tree_sink_m"}[piece["model"]]
                self.assertAlmostEqual(piece["location_m"][2], GRADING.lot_pad(lot.index) - self.DATA["layout"]["garden"][sink], delta=0.001)

    def test_yard_trees_clear_the_existing_houses(self):
        footprints = json.loads((ROOT / SITE["neighbours"]["existing"]).read_text(encoding="utf-8"))["footprints"]
        trees = [p for p in self.PIECES if p["model"] == spl.JACARANDA]
        self.assertEqual(len(trees), 7)
        for piece in trees:
            box = spl.box(self.DATA, piece)
            for ring in footprints:
                xs, ys = [p[0] for p in ring], [p[1] for p in ring]
                self.assertFalse(boxes_overlap(box, (min(xs), min(ys), max(xs), max(ys)), 0.5), piece["name"])

    def test_scattered_plants_stand_on_open_ground(self):
        spec = self.DATA["layout"]["scatter"]
        footprints = json.loads((ROOT / SITE["neighbours"]["existing"]).read_text(encoding="utf-8"))["footprints"]
        ground = spl.Ground(SITE, spec, footprints, spl.cameras())
        scattered = self.PIECES[len(spl.garden(SITE, GRADING, self.DATA["layout"]["garden"])):]
        self.assertEqual(sum(p["model"] == spl.ISLAND for p in scattered), spec["trees"]["count"])
        self.assertEqual(sum(p["model"] == spl.SEARSIA for p in scattered), spec["scrub"]["count"])
        self.assertEqual(sum(p["model"] == spl.GRASS for p in scattered), spec["trees"]["count"] + spec["scrub"]["count"])
        standing = []
        x0, x1 = sd.lots_x_range(LAYOUT)
        for piece in scattered:
            x, y, z = piece["location_m"]
            with self.subTest(piece=piece["name"]):
                self.assertTrue(ground.allows(x, y, piece["model"], spl.reach(self.DATA, piece["model"], piece["scale"])))
                sink = spec["grass_sink_m"] if piece["model"] == spl.GRASS else \
                    (spec["trees"] if piece["model"] == spl.ISLAND else spec["scrub"])["sink_m"]
                self.assertAlmostEqual(z, sd.ground_z(GRADING, x, y) - sink, delta=0.001)
                self.assertLessEqual(spl.slope(GRADING, x, y), spec["max_slope"])
                (far0, _), (_, near1) = sorted(sd.rear_walls(LAYOUT))
                in_band = far0 - 2 < y < near1 + 2
                self.assertFalse(in_band and x0 - LAYOUT["blend_m"] < x < x1 + LAYOUT["blend_m"],
                                 "not in the graded strip or its blend past the street's ends")
                if piece["model"] != spl.GRASS:
                    standing.append((x, y))
        gaps = [math.dist(a, b) for i, a in enumerate(standing) for b in standing[i + 1:]]
        self.assertGreaterEqual(min(gaps), spec["spacing_m"] - 1e-6)
        for cx, cy, cz in spl.cameras():  # and none within a metre of a camera (a low bed under one is fine)
            for piece in self.PIECES:
                box = spl.box(self.DATA, piece)
                top = piece["location_m"][2] + spl.scaled_extent(self.DATA, piece["model"], piece["scale"])[1][2]
                self.assertFalse(box[0] - 1 < cx < box[2] + 1 and box[1] - 1 < cy < box[3] + 1 and cz < top + 1.0,
                                 f"{piece['name']} at a camera")

    def test_open_ground_refuses_the_strip_the_houses_and_the_cameras(self):
        spec = self.DATA["layout"]["scatter"]
        square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
        self.assertEqual(spl.distance_to_ring(5.0, 5.0, square), 0.0)
        self.assertAlmostEqual(spl.distance_to_ring(13.0, 14.0, square), 5.0)
        self.assertAlmostEqual(spl.distance_to_ring(-2.0, 5.0, square), 2.0)
        far_x = SITE["layout"]["pin_in_house_m"][0] - 130.0  # open land past the street's east end
        house = [(far_x - 5, -60.0), (far_x + 5, -60.0), (far_x + 5, -50.0), (far_x - 5, -50.0)]
        ground = spl.Ground(SITE, spec, [house], [(far_x, -90.0, 1.5)])
        self.assertTrue(ground.allows(far_x, -75.0, spl.ISLAND, 1.0))
        self.assertFalse(ground.allows(far_x, -55.0, spl.ISLAND, 1.0), "inside a house")
        self.assertFalse(ground.allows(far_x, -48.5, spl.ISLAND, 1.0), "within its reach and the gap of a house")
        self.assertFalse(ground.allows(far_x, -91.0, spl.ISLAND, 1.0), "at a camera")
        x0, x1 = sd.lots_x_range(LAYOUT)
        for x in (x0 + 5.0, x1 + LAYOUT["blend_m"] - 1.0):  # on a lot; in the blend past the west end
            self.assertFalse(ground.allows(x, sd.street_centre_y(LAYOUT), spl.SEARSIA, 0.5), x)
        vx0, vx1, vy0, vy1 = spec["rear_view_clear"]
        self.assertFalse(ground.allows((vx0 + vx1) / 2, vy1 - 0.5, spl.ISLAND, 0.1), "in the view over the rear wall")

    def test_rotations_carry_with_the_lots(self):
        for lot in sd.lots(LAYOUT):
            a, b = (0.0, 0.0), (math.cos(math.radians(30.0)), math.sin(math.radians(30.0)))
            pa, pb = lot.place(LAYOUT, *a), lot.place(LAYOUT, *b)
            f = math.radians(spl.lot_facing(lot, 30.0))
            self.assertAlmostEqual(pb[0] - pa[0], math.cos(f), places=9)
            self.assertAlmostEqual(pb[1] - pa[1], math.sin(f), places=9)


class BuildRecordTests(unittest.TestCase):
    def test_committed_models_match_a_fresh_build(self):
        import hashlib
        record = json.loads((ROOT / SITE["built"]["record"]).read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "built")
        self.assertEqual(record["site_sha256"], hashlib.sha256((ROOT / sd.SITE).read_bytes()).hexdigest(),
                         "site.json changed since the build: run scripts/run_site_build.py")
        self.assertEqual(record["terrain_record_sha256"],
                         hashlib.sha256((ROOT / SITE["terrain"]["record"]).read_bytes()).hexdigest())
        self.assertEqual(record["far_record_sha256"], hashlib.sha256((ROOT / SITE["far"]["record"]).read_bytes()).hexdigest())
        for key in ("shell", "existing"):
            self.assertEqual(record["neighbours_sha256"][key],
                             hashlib.sha256((ROOT / SITE["neighbours"][key]).read_bytes()).hexdigest())
        rows = {r["piece"]: r for r in record["pieces"]}
        self.assertEqual(set(rows), set(MODELS))
        for name, mesh in MODELS.items():
            low, high = sd.bounds(mesh)
            with self.subTest(model=name):
                for got, want in zip(rows[name]["bounds_m"][0] + rows[name]["bounds_m"][1], low + high):
                    self.assertAlmostEqual(got, want, delta=0.001)
                path = ROOT / rows[name]["file"]
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), rows[name]["sha256"])
                self.assertEqual(rows[name]["geometry_sha256"], sd.digest(mesh),
                                 "the geometry changed since the build: run scripts/run_site_build.py")


if __name__ == "__main__":
    unittest.main()
