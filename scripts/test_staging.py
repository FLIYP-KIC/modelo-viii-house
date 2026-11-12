#!/usr/bin/env python3
"""Offline checks of the S11 staging (D028; the family room, STAGE-001): the built pieces (scripts/staging_pieces.py),
their exported .glb files, and the layout in unreal/staging/staging.json against the house's export records. Run in CI:

    python3 scripts/test_staging.py -v

The layout checks work on plan boxes: each piece's local extent turned to its facing and moved to its location, as an
axis-aligned box (conservative for the angled armchair). A piece must not meet any house object it shares height
with, any other piece (the rug lies under furniture, and a piece may stand on the piece or record object it names in
"on"), or the swing of a hinged door. A tile base is checked as its real strips along the walls (room_detail.TILE_BASE),
not its record's bounding box, which spans a whole room. A piece on a shelf ("surface") must stand on that shelf, inside
its plan, and fit under the shelf above. Unreal-side results (imports, placement, pictures) are in the session's reports.
"""

import hashlib
import json
import math
from pathlib import Path
import struct
import unittest

import room_detail
import staging_pieces as sp

ROOT = Path(__file__).resolve().parents[1]
STAGING = json.loads((ROOT / "unreal/staging/staging.json").read_text(encoding="utf-8"))
MATERIALS = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
GROUPS = json.loads((ROOT / "exports/house-v3.1/groups.json").read_text(encoding="utf-8"))
ASSET_SOURCES = (ROOT / "docs/ASSET_SOURCES.md").read_text(encoding="utf-8")
EPS = 1e-4
# Hinged doors that open into the staged rooms: their leaves sweep these plan boxes (front door 1 opens in from the
# porch; powder-room door 7, in the half bath's right wall, opens into the bath, hinged at its rear wall: F-31; carport
# door 3 opens in toward the rear, hinged by the storage closet's wall: F-35).
DOOR_SWINGS = {"Door 1 | main entrance": (0.18, 6.04, 1.24, 7.00), "Door 7 | powder room": (2.80, 6.93, 3.56, 7.62),
               "Door 3 | carport entrance": (3.56, 6.19, 4.52, 7.14)}
UNDERLAY = {"rug"}


def records():
    found = {}
    for group in GROUPS["groups"]:
        spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
        record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
        found.update({o["name"]: o["bounds_m"] for o in record["objects"] if o.get("bounds_m")})
    return found


HOUSE = records()


def tile_base_strips(name, bounds):
    """The boxes of one tile base: a strip TILE_BASE_PROUD deep on the room side (the left) of each wall-face segment."""
    corners, closed = room_detail.TILE_BASE[name]
    points = list(corners) + ([corners[0]] if closed else [])
    strips = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        ox, oy = -(y1 - y0) / length * room_detail.TILE_BASE_PROUD, (x1 - x0) / length * room_detail.TILE_BASE_PROUD
        xs, ys = (x0, x1, x0 + ox, x1 + ox), (y0, y1, y0 + oy, y1 + oy)
        strips.append(((min(xs), min(ys), bounds[0][2]), (max(xs), max(ys), bounds[1][2])))
    return strips


def house_boxes():
    """(name, box) of every house object; a tile base as its strips."""
    for name, (low, high) in HOUSE.items():
        if name in room_detail.TILE_BASE:
            yield from ((name, strip) for strip in tile_base_strips(name, (low, high)))
        else:
            yield name, (tuple(low), tuple(high))


def local_extent(model):
    spec = STAGING["models"][model]
    if spec["source"] == "built":
        return sp.extent(sp.PIECES[model])
    return tuple(map(tuple, spec["local_extent_m"]))


def piece_box(piece):
    """((x0, y0, z0), (x1, y1, z1)) a piece occupies in house metres."""
    low, high = local_extent(piece["model"])
    x0, y0, x1, y1 = sp.footprint((low, high), piece["location_m"], piece["facing_deg"])
    z = piece["location_m"][2]
    return (x0, y0, z + low[2]), (x1, y1, z + high[2])


def meet(a, b):
    return all(a[0][i] < b[1][i] - EPS and b[0][i] < a[1][i] - EPS for i in range(3))


def quaternion_turn(q, v):
    """v turned by the unit quaternion q = (x, y, z, w), glTF's order."""
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def gltf_triangles(folder, gltf):
    """Every triangle of a .gltf's mesh nodes, in the file's own frame (Y up), node transforms applied."""
    buffer = (folder / gltf["buffers"][0]["uri"]).read_bytes()

    def read(index):
        accessor = gltf["accessors"][index]
        view = gltf["bufferViews"][accessor["bufferView"]]
        code, size = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[accessor["componentType"]]
        count = {"SCALAR": 1, "VEC3": 3}[accessor["type"]]
        start, stride = view.get("byteOffset", 0) + accessor.get("byteOffset", 0), view.get("byteStride", size * count)
        return [struct.unpack_from("<" + code * count, buffer, start + i * stride) for i in range(accessor["count"])]

    for node in (n for n in gltf["nodes"] if "mesh" in n):
        t, s, q = node.get("translation", [0, 0, 0]), node.get("scale", [1, 1, 1]), node.get("rotation", [0, 0, 0, 1])
        for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
            points = [tuple(a + b for a, b in zip(quaternion_turn(q, [p[i] * s[i] for i in range(3)]), t))
                      for p in read(primitive["attributes"]["POSITION"])]
            corners = [i[0] for i in read(primitive["indices"])]
            for k in range(0, len(corners) - 2, 3):
                yield points[corners[k]], points[corners[k + 1]], points[corners[k + 2]]


def flat_faces(triangles):
    """{height: (area, plan (low, high) in the local frame)} of upward faces, and {height: area} of downward ones."""
    up, down = {}, {}
    for a, b, c in triangles:
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        area = 0.5 * math.sqrt(sum(n * n for n in normal))
        if not area or abs(normal[1] / (2 * area)) < 0.99:
            continue
        height = round((a[1] + b[1] + c[1]) / 3, 3)
        if normal[1] < 0:
            down[height] = down.get(height, 0.0) + area
            continue
        old_area, (low, high) = up.get(height, (0.0, ((math.inf, math.inf), (-math.inf, -math.inf))))
        xs, ys = [p[0] for p in (a, b, c)], [-p[2] for p in (a, b, c)]  # local x across, local y = -glTF z
        up[height] = (old_area + area, ((min(low[0], *xs), min(low[1], *ys)), (max(high[0], *xs), max(high[1], *ys))))
    return up, down


class BuiltPieces(unittest.TestCase):
    SIZES = {"sofa": (2.10, 0.90, 0.80), "dining_table": (1.60, 0.90, 0.75), "dining_chair": (0.45, 0.45, 0.80),
             "counter_stool": (0.40, 0.40, 0.65), "rug": (2.00, 2.20, 0.008), "tv": (1.45, 0.24, 0.90)}

    def test_sizes_and_floor_origin(self):
        for name, parts in sp.PIECES.items():
            with self.subTest(piece=name):
                low, high = sp.extent(parts)
                for got, want in zip((h - lo for lo, h in zip(low, high)), self.SIZES[name]):
                    self.assertAlmostEqual(got, want, delta=1e-6)
                self.assertAlmostEqual(low[2], 0.0)
                self.assertAlmostEqual((low[0] + high[0]) / 2, 0.0, delta=1e-6)

    def test_seats_face_minus_y(self):
        backs = {"sofa": "back", "dining_chair": "backrest"}
        for name, part_name in backs.items():
            with self.subTest(piece=name):
                back = next(p for p in sp.PIECES[name] if p.name == part_name)
                self.assertGreater(back.low[1], 0.0, "the back is at +Y, so the front looks along -Y")

    def test_boxes_are_real_and_bevels_fit(self):
        for name, parts in sp.PIECES.items():
            for part in parts:
                with self.subTest(piece=name, part=part.name):
                    sizes = [h - lo for lo, h in zip(part.low, part.high)]
                    self.assertTrue(all(s > 0 for s in sizes))
                    self.assertLess(2 * part.bevel, min(sizes) + 1e-9, "a bevel wider than half the box would invert it")
                    self.assertIn(part.material, STAGING["built"]["materials"])

    def test_exports_match_their_record(self):
        record = json.loads((ROOT / STAGING["built"]["record"]).read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "built")
        self.assertEqual({p["piece"] for p in record["pieces"]}, set(sp.PIECES))
        for piece in record["pieces"]:
            with self.subTest(piece=piece["piece"]):
                data = (ROOT / piece["file"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), piece["sha256"])
                low, high = sp.extent(sp.PIECES[piece["piece"]])
                for got, want in zip(piece["bounds_m"][0] + piece["bounds_m"][1], low + high):
                    self.assertAlmostEqual(got, want, delta=0.0006)


class Placement(unittest.TestCase):
    def test_conversion_to_unreal(self):
        self.assertEqual(sp.location_unreal((1.0, 2.0, 0.5)), (100.0, -200.0, 50.0))
        # A model's front is local -Y in house terms, +Y in Unreal. Facing -90 (towards the street) needs no turn.
        for facing, yaw in ((-90, 0.0), (0, -90.0), (180, 90.0), (90, -180.0)):
            self.assertAlmostEqual(sp.yaw_unreal(facing), yaw)
            front_house = (math.cos(math.radians(facing)), math.sin(math.radians(facing)))
            r = math.radians(yaw)  # Unreal yaw turns +X towards +Y
            front_unreal = (-math.sin(r), math.cos(r))  # where local +Y goes
            self.assertAlmostEqual(front_unreal[0], front_house[0], places=9)
            self.assertAlmostEqual(front_unreal[1], -front_house[1], places=9)

    def test_footprint_turns_with_facing(self):
        extent = ((-1.0, -0.5, 0.0), (1.0, 0.5, 1.0))
        self.assertEqual(tuple(round(v, 9) for v in sp.footprint(extent, (0, 0, 0), -90)), (-1.0, -0.5, 1.0, 0.5))
        self.assertEqual(tuple(round(v, 9) for v in sp.footprint(extent, (0, 0, 0), 0)), (-0.5, -1.0, 0.5, 1.0))

    def test_gltf_bounds_to_local(self):
        self.assertEqual(sp.gltf_to_local((-1, 0, -3), (1, 2, 4)), ((-1, -4, 0), (1, 3, 2)))


class PolyHavenExtents(unittest.TestCase):
    """staging.json copies each Poly Haven model's extent from its .gltf (accessor bounds with node transforms; a turned
    part's eight box corners are turned too, as the TV console's right door is) and each shelf from the model's flat
    faces. The downloads stay out of Git (D013), so this runs only where they are, as on the owner's Mac."""

    def models(self):
        """(model, spec, .gltf path or None when its batch's folder is not on this machine) of each Poly Haven model."""
        found = []
        for model, spec in STAGING["models"].items():
            if spec["source"] != "polyhaven":
                continue
            folder = Path(sp.download_batch(STAGING, spec)["folder"]).expanduser()
            found.append((model, spec, folder / spec["file"] if folder.is_dir() else None))
        return found

    def test_extents_match_the_downloads(self):
        for model, spec, path in self.models():
            with self.subTest(model=model):
                if path is None:
                    self.skipTest(f"{model}: its download folder is not on this machine")
                gltf = json.loads(path.read_text(encoding="utf-8"))
                low, high = [math.inf] * 3, [-math.inf] * 3
                for node in (n for n in gltf["nodes"] if "mesh" in n):
                    self.assertNotIn("matrix", node)
                    self.assertNotIn("children", node, "a parent's transform would need applying here")
                    t, s = node.get("translation", [0, 0, 0]), node.get("scale", [1, 1, 1])
                    q = node.get("rotation", [0, 0, 0, 1])
                    for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                        accessor = gltf["accessors"][primitive["attributes"]["POSITION"]]
                        lo, hi = accessor["min"], accessor["max"]
                        for corner in ((x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])):
                            point = quaternion_turn(q, [corner[i] * s[i] for i in range(3)])
                            for i in range(3):
                                low[i] = min(low[i], point[i] + t[i])
                                high[i] = max(high[i], point[i] + t[i])
                want = sp.gltf_to_local(low, high)
                for got, expected in zip(spec["local_extent_m"][0] + spec["local_extent_m"][1], want[0] + want[1]):
                    self.assertAlmostEqual(got, expected, delta=0.001)

    def test_shelves_match_the_downloads(self):
        for model, spec, path in self.models():
            if "surfaces_m" not in spec:
                continue
            if path is None:
                with self.subTest(model=model):
                    self.skipTest(f"{model}: its download folder is not on this machine")
                continue
            gltf = json.loads(path.read_text(encoding="utf-8"))
            up, down = flat_faces(gltf_triangles(path.parent, gltf))
            for name, surface in spec["surfaces_m"].items():
                with self.subTest(model=model, surface=name):
                    tops = [h for h, (area, _) in up.items() if abs(h - surface["z"]) <= 0.002 and area > 0.05]
                    self.assertTrue(tops, f"no upward face of over 0.05 m2 at {surface['z']} m")
                    plans = [up[h][1] for h in tops]
                    low = (min(p[0][0] for p in plans), min(p[0][1] for p in plans))
                    high = (max(p[1][0] for p in plans), max(p[1][1] for p in plans))
                    for got, want in zip(surface["plan"][0] + surface["plan"][1], low + high):
                        self.assertAlmostEqual(got, want, delta=0.002)
                    above = sorted(h for h, area in down.items() if h > max(tops) + 0.005 and area > 0.05)
                    if surface["clear"] is None:
                        self.assertFalse([h for h in above if h < spec["local_extent_m"][1][2] - 0.2],
                                         "nothing above an open top shelf but the frame's ends")
                    else:
                        self.assertAlmostEqual(surface["z"] + surface["clear"], above[0], delta=0.002)


class Layout(unittest.TestCase):
    def setUp(self):
        self.pieces = STAGING["pieces"]
        self.by_name = {p["name"]: p for p in self.pieces}

    def test_names_models_and_labels(self):
        self.assertEqual(len(self.by_name), len(self.pieces), "piece names label the actors, so they must be unique")
        for piece in self.pieces:
            with self.subTest(piece=piece["name"]):
                self.assertIn(piece["model"], STAGING["models"])
                self.assertNotIn("|", piece["name"])
        self.assertEqual(STAGING["label_prefix"], "Staging | ")
        self.assertTrue(STAGING["sublevel"].startswith("/Game/House/Maps/L_House_"))
        self.assertTrue(STAGING["content"].startswith("/Game/House/Staging"))
        used = {p["model"] for p in self.pieces}
        self.assertEqual(used, set(STAGING["models"]), "every model is placed, and only listed models")

    def test_built_materials_are_lookdev_instances(self):
        instances = {r["name"] for r in MATERIALS["instances"]}
        for slot, instance in STAGING["built"]["materials"].items():
            with self.subTest(slot=slot):
                self.assertIn(instance, instances)

    def test_polyhaven_models_are_registered_and_checked(self):
        for model, spec in STAGING["models"].items():
            if spec["source"] != "polyhaven":
                continue
            with self.subTest(model=model):
                record = json.loads((ROOT / sp.download_batch(STAGING, spec)["evidence"]).read_text(encoding="utf-8"))
                self.assertTrue(record["all_md5_match"])
                checked = {r["file"] for r in record["files"] if r["md5_match"]}
                self.assertIn(spec["file"], checked)
                self.assertTrue(any(f.startswith(f"{model}/") and f.endswith(".bin") for f in checked))
                self.assertIn(f"{STAGING['content']}/{model}", ASSET_SOURCES)

    def test_floor_pieces_stand_on_the_floor_and_others_on_their_support(self):
        for piece in self.pieces:
            with self.subTest(piece=piece["name"]):
                low, high = piece_box(piece)
                if piece["on"] == "floor":
                    self.assertAlmostEqual(piece["location_m"][2], sp.FLOOR_Z)
                    continue
                if "surface" in piece:
                    self.check_on_surface(piece, low, high)
                    continue
                if piece["on"] in self.by_name:
                    s_low, s_high = piece_box(self.by_name[piece["on"]])
                else:
                    s_low, s_high = HOUSE[piece["on"]]
                self.assertAlmostEqual(piece["location_m"][2], s_high[2], delta=0.002, msg="sits on the support's top")
                self.assertTrue(s_low[0] <= low[0] and high[0] <= s_high[0] and s_low[1] <= low[1] and high[1] <= s_high[1],
                                f"{piece['name']} overhangs {piece['on']}")

    def check_on_surface(self, piece, low, high):
        support = self.by_name[piece["on"]]
        surface = STAGING["models"][support["model"]]["surfaces_m"][piece["surface"]]
        self.assertAlmostEqual(piece["location_m"][2], support["location_m"][2] + surface["z"], delta=0.0005)
        (px0, py0), (px1, py1) = surface["plan"]
        x0, y0, x1, y1 = sp.footprint(((px0, py0, 0.0), (px1, py1, 0.0)), support["location_m"], support["facing_deg"])
        self.assertTrue(x0 <= low[0] and high[0] <= x1 and y0 <= low[1] and high[1] <= y1,
                        f"{piece['name']} overhangs the {piece['surface']} of {piece['on']}")
        if surface["clear"] is not None:
            self.assertLessEqual(high[2] - low[2], surface["clear"], f"{piece['name']} does not fit under the shelf above")

    def test_surfaces_lie_inside_their_model(self):
        for model, spec in STAGING["models"].items():
            for name, surface in spec.get("surfaces_m", {}).items():
                with self.subTest(model=model, surface=name):
                    (lx0, ly0, lz0), (lx1, ly1, lz1) = spec["local_extent_m"]
                    (px0, py0), (px1, py1) = surface["plan"]
                    self.assertTrue(lx0 <= px0 < px1 <= lx1 and ly0 <= py0 < py1 <= ly1)
                    self.assertTrue(lz0 < surface["z"] < lz1)
                    if surface["clear"] is not None:
                        self.assertLess(surface["z"] + surface["clear"], lz1)

    def test_tile_base_strips_fill_their_records(self):
        """The strips of each tile base span exactly its exported bounds, so the path matches the built object."""
        for name in room_detail.TILE_BASE:
            with self.subTest(tile_base=name):
                low, high = HOUSE[name]
                strips = tile_base_strips(name, (low, high))
                for i in range(2):
                    self.assertAlmostEqual(min(s[0][i] for s in strips), low[i], delta=0.001)
                    self.assertAlmostEqual(max(s[1][i] for s in strips), high[i], delta=0.001)

    def test_no_piece_meets_the_house(self):
        for piece in self.pieces:
            box = piece_box(piece)
            for name, (low, high) in house_boxes():
                if name == piece["on"] or high[2] <= sp.FLOOR_Z + EPS:
                    continue  # its support, and the floor itself
                with self.subTest(piece=piece["name"], house=name):
                    self.assertFalse(meet(box, (low, high)))

    def test_no_piece_meets_another(self):
        for i, a in enumerate(self.pieces):
            for b in self.pieces[i + 1:]:
                if {a["model"], b["model"]} & UNDERLAY or a["on"] == b["name"] or b["on"] == a["name"]:
                    continue
                with self.subTest(a=a["name"], b=b["name"]):
                    self.assertFalse(meet(piece_box(a), piece_box(b)))

    def test_door_swings_stay_clear(self):
        for piece in self.pieces:
            x0, y0, x1, y1 = sp.footprint(local_extent(piece["model"]), piece["location_m"], piece["facing_deg"])
            for door, (dx0, dy0, dx1, dy1) in DOOR_SWINGS.items():
                with self.subTest(piece=piece["name"], door=door):
                    self.assertFalse(x0 < dx1 and dx0 < x1 and y0 < dy1 and dy0 < y1)


if __name__ == "__main__":
    unittest.main()
