#!/usr/bin/env python3
"""Offline checks of the S15 site (D045, D046): the stored lidar heights, the grading, the layout against the house's
own export records (the P-1 boxes, the carport floor, the porch steps, splash block A2-008), the site staying out of the
house, the far land joining the ground without a crack, and the committed .glb models matching a fresh build of
site_detail.py. Standard library only.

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

SITE = sd.load_site()
LAYOUT = SITE["layout"]
TERRAIN = sd.Terrain(SITE)
GRADING = sd.Grading(SITE, TERRAIN)
MODELS = sd.models(SITE, TERRAIN)
HOUSE = (0.0, 7.67, 0.0, 15.978)  # the ground slab's footprint (group 01 export record), x0 x1 y0 y1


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
        for model, mesh in MODELS.items():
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
        for model, mesh in MODELS.items():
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
        sys.path.insert(0, str(ROOT / "scripts"))
        import staging_pieces as sp
        for piece in SITE["pieces"]:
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
