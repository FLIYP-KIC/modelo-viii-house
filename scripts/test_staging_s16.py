#!/usr/bin/env python3
"""Offline checks of S16's staging (D050 step 4; the wall art D051-D053) against its approved brief. Run in CI:

    python3 scripts/test_staging_s16.py -v

scripts/test_staging.py checks the whole layout (no piece meets the house, another piece or a door's swing; supports).
This file checks what is S16's own:
- every piece of the brief (evidence/v3/s16-step2/layout-proposal.json) is placed where the brief put it, at most
  2.5 cm away along each axis (pieces moved to stand 1 cm clear of outlet plates and tile bases), at its size, on its
  floor;
- the brief's clearances: 0.6 m beside and beyond each bed, the main paths 0.9 m wide and free;
- the nine paintings match evidence/v3/s16-art/art-proposal.json, hang on a wall with their backs on its face, and
  their textures' record (evidence/v3/s16-art/art-textures.json) matches the boards they fill;
- every piece measured against the house's 1 m scale cube;
- the prisms (round lamps, round mat windows) are closed shells.
"""
import hashlib
import json
import math
from pathlib import Path
import unittest

import staging_art
import staging_parts
import staging_pieces as sp
from test_staging import HOUSE, MATERIALS, STAGING, UNDERLAY, box_solid, house_boxes, local_extent, piece_solid, \
    plan_corners, plans_overlap

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / "evidence/v3/s16-step2/layout-proposal.json").read_text(encoding="utf-8"))
CLEARANCES = json.loads((ROOT / "evidence/v3/s16-step2/clearance-checks.json").read_text(encoding="utf-8"))
ART_PROPOSAL = json.loads((ROOT / "evidence/v3/s16-art/art-proposal.json").read_text(encoding="utf-8"))["art"]
TEXTURES = json.loads((ROOT / "evidence/v3/s16-art/art-textures.json").read_text(encoding="utf-8"))
PIECES = {p["name"]: p for p in STAGING["pieces"]}
BRIEF = {p["name"]: {**p, "room": room, "floor": spec["floor"]}
         for room, spec in LAYOUT["rooms"].items() for p in spec["pieces"]}
MOVED_AT_MOST = 0.025     # m along each axis: a piece moved to stand 1 cm clear of the outlets' plates and the tile base
CLEAR_BED, CLEAR_PATH = 0.6, 0.9
NIGHTSTAND_DEPTH = 0.40   # the side strips start beyond the nightstands (clearance-checks.json's rule)
REACH = 1.8               # an obstacle counts up to 1.8 m above the floor (the A/C heads hang at 1.98 m)
CUBE = "SCALE_REF_1m_cube"


def obstacles(floor_z, exclude):
    """Solids that block a clearance: pieces (not rugs, mats or what hangs flat on a wall), and house objects at least
    5 cm thick in plan (walls, cabinets, fixtures; not the 12 mm outlet plates or tile bases) between the floor and
    REACH above it."""
    found = []
    for piece in STAGING["pieces"]:
        if (piece["name"] in exclude or piece["model"] in UNDERLAY or piece["model"].startswith("bath_mat")
                or piece["on"] == "wall"):
            continue
        solid = piece_solid(piece)
        if solid[1] < floor_z + REACH and solid[2] > floor_z + 0.001:
            found.append((piece["name"], solid))
    for name, (low, high) in house_boxes():
        thick = min(high[0] - low[0], high[1] - low[1]) >= 0.05
        if thick and low[2] < floor_z + REACH and high[2] > floor_z + 0.001:
            found.append((name, box_solid((low, high))))
    return found


def clear_distance(strip, found):
    """How far the strip (plan corners from the bed's edge outwards, its depth along +normal) stays free: the least
    distance from its inner edge to anything it meets, or its full depth."""
    inner, normal, depth = strip
    best = depth
    for _, solid in found:
        probe = inner + [(x + normal[0] * depth, y + normal[1] * depth) for x, y in reversed(inner)]
        if plans_overlap(probe, solid[0]):
            # the nearest point of the obstacle's corners or edges inside the strip, along the normal
            low, high = 0.0, depth
            for _ in range(30):
                mid = (low + high) / 2
                part = inner + [(x + normal[0] * mid, y + normal[1] * mid) for x, y in reversed(inner)]
                low, high = (low, mid) if plans_overlap(part, solid[0]) else (mid, high)
            best = min(best, low)
    return best


def bed_strips(piece):
    """(name, (inner edge, outward normal, depth)) of a bed's two sides (from its foot to the nightstands) and foot."""
    (lx0, ly0, _), (lx1, ly1, _) = local_extent(piece["model"])
    head_stop = ly1 - NIGHTSTAND_DEPTH
    a = math.radians(sp.plan_rotation(piece["facing_deg"]))
    c, s = math.cos(a), math.sin(a)

    def turn(x, y):
        return x * c - y * s + piece["location_m"][0], x * s + y * c + piece["location_m"][1]

    def vector(x, y):
        return x * c - y * s, x * s + y * c

    return (("left side", ([turn(lx0, ly0), turn(lx0, head_stop)], vector(-1, 0), 2.0)),
            ("right side", ([turn(lx1, head_stop), turn(lx1, ly0)], vector(1, 0), 2.0)),
            ("foot", ([turn(lx1, ly0), turn(lx0, ly0)], vector(0, -1), 2.0)))


class Brief(unittest.TestCase):
    def test_every_piece_of_the_brief_is_placed_where_it_was_approved(self):
        for name, brief in BRIEF.items():
            with self.subTest(piece=name):
                self.assertIn(name, PIECES)
                piece = PIECES[name]
                self.assertEqual(piece["room"], brief["room"])
                self.assertEqual(piece["facing_deg"], brief["facing_deg"])
                corners = plan_corners(local_extent(piece["model"]), piece["location_m"], piece["facing_deg"])
                got = (sum(x for x, _ in corners) / 4, sum(y for _, y in corners) / 4)  # the footprint's centre
                if piece["on"] == "wall":  # the brief's centre is the middle of the piece's depth; ours its back
                    turn = math.radians(piece["facing_deg"])
                    got = (piece["location_m"][0] + brief["d"] / 2 * math.cos(turn),
                           piece["location_m"][1] + brief["d"] / 2 * math.sin(turn))
                for axis, want in enumerate((brief["cx"], brief["cy"])):
                    self.assertLessEqual(abs(got[axis] - want), MOVED_AT_MOST + 1e-9, f"{name} moved too far")
                if brief["on"] == "floor":
                    self.assertEqual(piece["on"], "floor")
                    self.assertEqual(piece["location_m"][2], sp.FLOOR_TOPS[brief["floor"]], "on its own floor's tile")
                elif brief["on"] != "wall":
                    self.assertTrue(piece["on"] == brief["on"] or piece["on"].startswith(brief["on"] + " | "))

    def test_built_pieces_have_the_brief_size(self):
        for name, brief in BRIEF.items():
            model = PIECES[name]["model"]
            if model not in sp.SETS["s16"]:
                continue  # reused S11 downloads keep their own size
            with self.subTest(piece=name):
                low, high = sp.extent(sp.PIECES[model])
                for got, want in zip((h - lo for lo, h in zip(low, high)), (brief["w"], brief["d"], brief["h"])):
                    self.assertAlmostEqual(got, want, delta=0.001)
                self.assertAlmostEqual(low[2], 0.0)
                self.assertAlmostEqual((low[0] + high[0]) / 2, 0.0, delta=1e-6)

    def test_rooms_floors_and_the_upper_floor_tile(self):
        self.assertAlmostEqual(HOUSE["Upper floor finish"][1][2], sp.UPPER_FLOOR_Z, delta=1e-6)
        self.assertAlmostEqual(HOUSE["Ground floor finish"][1][2], sp.FLOOR_Z, delta=1e-6)
        for room, spec in LAYOUT["rooms"].items():
            with self.subTest(room=room):
                self.assertAlmostEqual(spec["floor_z_m"], sp.FLOOR_TOPS[spec["floor"]], delta=0.001)

    def test_every_s16_model_is_placed(self):
        used = {p["model"] for p in STAGING["pieces"]}
        self.assertLessEqual(set(sp.SETS["s16"]), used)

    def test_pieces_measured_against_the_scale_cube(self):
        # Every size is in metres: the 1 m cube in the house's record is 1 m, and no piece is a hundred times off.
        low, high = HOUSE[CUBE]
        cube = [h - lo for lo, h in zip(low, high)]
        for got in cube:
            self.assertAlmostEqual(got, 1.0, delta=1e-4)
        for model, parts in sp.SETS["s16"].items():
            with self.subTest(piece=model):
                low, high = sp.extent(parts)
                sizes = [(h - lo) / side for lo, h, side in zip(low, high, cube)]
                self.assertTrue(0.005 <= min(sizes) and max(sizes) <= 3.5, f"{model}: {sizes} cubes")


class Clearances(unittest.TestCase):
    def test_beds_keep_their_sides_and_foot_clear(self):
        for piece in (p for p in STAGING["pieces"] if p["model"] in ("bed_king", "bed_queen")):
            room_pieces = {p["name"] for p in STAGING["pieces"] if p["on"] in (piece["name"],)}
            found = obstacles(piece["location_m"][2], {piece["name"]} | room_pieces)
            for side, strip in bed_strips(piece):
                with self.subTest(bed=piece["name"], side=side):
                    self.assertGreaterEqual(clear_distance(strip, found), CLEAR_BED)

    def test_main_paths_are_wide_and_free(self):
        for room, spec in CLEARANCES["rooms"].items():
            for path, row in spec.get("paths", {}).items():
                x0, y0, x1, y1 = row["box_m"]
                floor = sp.FLOOR_TOPS[LAYOUT["rooms"][room]["floor"]]
                with self.subTest(room=room, path=path):
                    self.assertGreaterEqual(min(x1 - x0, y1 - y0), CLEAR_PATH - 1e-9)
                    box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                    for name, solid in obstacles(floor, set()):
                        self.assertFalse(plans_overlap(box, solid[0]), f"{name} stands in the path")


class WallArt(unittest.TestCase):
    def test_the_frames_match_the_approved_proposal(self):
        self.assertEqual([a.n for a in staging_art.ART], [a["n"] for a in ART_PROPOSAL])
        for art, row in zip(staging_art.ART, ART_PROPOSAL):
            frame = row["frame"]
            with self.subTest(art=art.n):
                self.assertEqual(list(art.outer), frame["outer_m"])
                self.assertEqual(list(art.image), frame["image_m"])
                self.assertEqual((art.mat, art.border, art.finish), (frame["mat_m"], frame["border_m"], frame["finish"]))
                self.assertEqual(staging_art.FRAME_DEPTH, frame["depth_m"])
                self.assertEqual(art.round_window, "mat_window" in frame, "only the plates have round windows (D053)")
                for i in range(2):
                    self.assertAlmostEqual((art.outer[i] - 2 * art.border - art.image[i]) / 2, art.mat, delta=0.001)
                self.assertIn(art.source, {f["file"] for f in json.loads(
                    (ROOT / "evidence/v3/s16-art/art-downloads.json").read_text(encoding="utf-8"))["files"]})

    def test_the_paintings_hang_where_they_were_approved(self):
        for art, row in zip(staging_art.ART, ART_PROPOSAL):
            piece = PIECES[f"Art {art.n}"]
            with self.subTest(art=art.n):
                self.assertEqual((piece["model"], piece["room"], piece["on"]), (art.model, row["room"], "wall"))
                self.assertEqual(piece["facing_deg"], row["facing_deg"])
                turn = math.radians(piece["facing_deg"])
                front = (math.cos(turn), math.sin(turn))
                centre = (piece["location_m"][0] + front[0] * staging_art.FRAME_DEPTH / 2,
                          piece["location_m"][1] + front[1] * staging_art.FRAME_DEPTH / 2,
                          piece["location_m"][2] + art.outer[1] / 2)
                for got, want in zip(centre, row["location_m"]):
                    self.assertAlmostEqual(got, want, delta=0.001)

    def test_wall_pieces_have_their_backs_on_a_wall_face(self):
        boxes = list(house_boxes())
        for piece in (p for p in STAGING["pieces"] if p["on"] == "wall"):
            with self.subTest(piece=piece["name"]):
                self.assertIn(piece["model"], sp.WALL_PIECES)
                (lx0, _, lz0), (lx1, _, lz1) = local_extent(piece["model"])
                turn = math.radians(piece["facing_deg"])
                front, across = (math.cos(turn), math.sin(turn)), (math.sin(turn), -math.cos(turn))
                x, y, z = piece["location_m"]
                for u in (lx0, (lx0 + lx1) / 2, lx1):
                    for h in (z + lz0, z + (lz0 + lz1) / 2, z + lz1):
                        point = (x - across[0] * u, y - across[1] * u)
                        self.assertTrue(any(self.behind(point, h, front, low, high) for _, (low, high) in boxes),
                                        f"nothing behind {piece['name']} at {point}, {h:.3f}")

    @staticmethod
    def behind(point, height, front, low, high):
        """A house box whose face (the one the piece's back rests on) holds this point of the back, within 1 mm."""
        axis = 0 if abs(front[0]) > 0.5 else 1
        face = high[axis] if front[axis] > 0 else low[axis]
        other = 1 - axis
        return (abs(face - point[axis]) <= 0.001 and low[other] - 0.001 <= point[other] <= high[other] + 0.001
                and low[2] - 0.001 <= height <= high[2] + 0.001)

    def test_round_windows_sit_inside_the_frame_and_the_plate(self):
        for art in (a for a in staging_art.ART if a.round_window):
            with self.subTest(art=art.n):
                mat = next(p for p in staging_art.PIECES[art.model] if isinstance(p, staging_parts.Prism))
                radius = max(math.dist(q, (0.0, art.outer[1] / 2)) for q in mat.hole)
                self.assertAlmostEqual(radius, art.window_diameter / 2, delta=1e-9)
                self.assertLess(radius, staging_art.plate_rim_radius(art))
                self.assertLess(art.window_diameter, min(art.outer) - 2 * art.border)

    def test_layers_stack_from_the_wall_out(self):
        # frame back on the wall, painting behind the mat, mat behind the frame's face; the painting fills the window
        for art in staging_art.ART:
            parts = {p.name: p for p in staging_art.PIECES[art.model]}
            painting = parts["painting"]
            with self.subTest(art=art.n):
                self.assertEqual(sp.extent(staging_art.PIECES[art.model])[1][1], 0.0)
                self.assertTrue(-staging_art.FRAME_DEPTH < staging_art.MAT_Y[0] < staging_art.MAT_Y[1]
                                <= staging_art.CANVAS_Y[0] < staging_art.CANVAS_Y[1] < 0.0)
                width, height = staging_art.canvas(art)
                self.assertAlmostEqual(painting.high[0] - painting.low[0], width)
                self.assertAlmostEqual(painting.high[2] - painting.low[2], height)
                window = (art.window_diameter,) * 2 if art.round_window else art.image
                self.assertAlmostEqual(width - window[0], 2 * staging_art.OVERLAP)
                self.assertEqual(painting.material, f"Staging art {art.n}")


class Textures(unittest.TestCase):
    def test_record_matches_the_boards(self):
        self.assertTrue(TEXTURES["all_checked"])
        rows = {r["n"]: r for r in TEXTURES["files"]}
        self.assertEqual(set(rows), {a.n for a in staging_art.ART})
        for art in staging_art.ART:
            row = rows[art.n]
            with self.subTest(art=art.n):
                self.assertTrue(row["checked"])
                self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
                self.assertEqual(row["set"], art.model)
                self.assertEqual(row["file"], f"{art.model}/{art.model}_basecolor.jpg")
                self.assertEqual(max(row["px"]), 2048)
                self.assertTrue(all(v & (v - 1) == 0 for v in row["px"]), "power-of-two sides")
                for got, want in zip(row["canvas_m"], staging_art.canvas(art)):
                    self.assertAlmostEqual(got, want, delta=1e-4)
                if row["px"][0] != row["px"][1]:  # a texture that is not square has its long side across the board's
                    self.assertEqual(row["px"][0] > row["px"][1], staging_art.canvas(art)[0] > staging_art.canvas(art)[1])
                if art.round_window:
                    fit = row["ellipse"]
                    self.assertLess(fit["rms_px"], staging_art.PLATE_FIT_LIMITS["rms_px"])
                    self.assertLess(fit["half_axes_px"][0] / fit["half_axes_px"][1], staging_art.PLATE_FIT_LIMITS["axis_ratio"])
                    self.assertEqual(row["window_inset"], staging_art.WINDOW_INSET)
                else:
                    self.assertEqual(row["trim_px"], list(art.trim_px))

    def test_materials_and_texture_sets(self):
        instances = {r["name"]: r for r in MATERIALS["instances"]}
        rows = {r["set"]: r for r in TEXTURES["files"]}
        for art in staging_art.ART:
            instance = instances[STAGING["built"]["materials"][art.material]]
            spec = MATERIALS["textures"][art.model]
            with self.subTest(art=art.n):
                self.assertEqual(instance["texture_set"], art.model)
                self.assertNotIn("target_colour", instance, "the photo's own colours")
                self.assertEqual(spec["files"], {"BaseColor": Path(rows[art.model]["file"]).name})
                self.assertEqual((spec["covers_m"], spec.get("aspect", 1.0)), (1.0, 1.0), "UVs run 0-1 over the board")
                self.assertEqual(spec["linear_mean"], rows[art.model]["linear_mean"])
                self.assertEqual(spec["evidence"], "evidence/v3/s16-art/art-textures.json")

    def test_local_textures_match_their_record_when_present(self):
        folder = Path(TEXTURES["folder"]).expanduser()
        if not folder.is_dir():
            self.skipTest(f"{folder} is outside Git (D013) and not on this machine")
        for row in TEXTURES["files"]:
            with self.subTest(texture=row["file"]):
                self.assertEqual(hashlib.sha256((folder / row["file"]).read_bytes()).hexdigest(), row["sha256"])


def signed_volume(vertices, faces):
    """The volume a closed mesh encloses: positive when its faces point out (divergence theorem, fan triangles)."""
    total = 0.0
    for face in faces:
        a = vertices[face[0]]
        for b, c in zip((vertices[i] for i in face[1:-1]), (vertices[i] for i in face[2:])):
            total += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                      + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return total


class Prisms(unittest.TestCase):
    def test_prisms_are_closed_shells_facing_out(self):
        for model, parts in sp.SETS["s16"].items():
            for part in (p for p in parts if isinstance(p, staging_parts.Prism)):
                vertices, faces, smooth = staging_parts.prism_mesh(part)
                with self.subTest(piece=model, part=part.name):
                    self.assertEqual(len(faces), len(smooth))
                    walked = [(a, b) for face in faces for a, b in zip(face, face[1:] + face[:1])]
                    self.assertEqual(len(walked), len(set(walked)), "each edge walked once in each direction")
                    self.assertEqual(set(walked), {(b, a) for a, b in walked}, "every edge joins two faces")
                    self.assertGreater(signed_volume(vertices, faces), 0.0, "the faces point out of the solid")
                    low, high = part.low, part.high
                    for v in vertices:
                        self.assertTrue(all(low[i] - 1e-9 <= v[i] <= high[i] + 1e-9 for i in range(3)))

    def test_rectangle_ring_keeps_square_corners(self):
        outline, hole = staging_parts.rectangle_ring(0.4, 0.3, 0.25, 96)
        self.assertEqual(len(outline), len(hole))
        for corner in ((0.4, 0.3), (-0.4, 0.3), (-0.4, -0.3), (0.4, -0.3)):
            self.assertTrue(any(math.dist(corner, p) < 1e-9 for p in outline))
        self.assertTrue(all(abs(abs(x) - 0.4) < 1e-9 or abs(abs(y) - 0.3) < 1e-9 for x, y in outline))
        self.assertTrue(all(abs(math.hypot(x, y) - 0.25) < 1e-9 for x, y in hole))
        with self.assertRaises(ValueError):
            staging_parts.rectangle_ring(0.4, 0.3, 0.3, 96)


if __name__ == "__main__":
    unittest.main()
