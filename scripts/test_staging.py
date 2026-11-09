#!/usr/bin/env python3
"""Offline checks of the S11 staging (D028): the built pieces (scripts/staging_pieces.py), their exported .glb files,
and the layout in unreal/staging/staging.json against the house's export records. Run in CI:

    python3 scripts/test_staging.py -v

The layout checks work on plan boxes: each piece's local extent turned to its facing and moved to its location, as an
axis-aligned box (conservative for the angled armchair). A piece must not meet any house object it shares height
with, any other piece (the rug lies under furniture, and a piece may stand on the piece or record object it names in
"on"), or the swing of a hinged door. Unreal-side results (imports, placement, pictures) are in the session's reports.
"""

import hashlib
import json
import math
from pathlib import Path
import unittest

import staging_pieces as sp

ROOT = Path(__file__).resolve().parents[1]
STAGING = json.loads((ROOT / "unreal/staging/staging.json").read_text(encoding="utf-8"))
MATERIALS = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
GROUPS = json.loads((ROOT / "exports/house-v3.1/groups.json").read_text(encoding="utf-8"))
ASSET_SOURCES = (ROOT / "docs/ASSET_SOURCES.md").read_text(encoding="utf-8")
EPS = 1e-4
# Hinged doors that open into the staged rooms: their leaves sweep these plan boxes (front door 1 opens in from the
# porch; powder-room door 7's swing side is not drawn, so both sides of its wall are kept clear).
DOOR_SWINGS = {"Door 1 | main entrance": (0.18, 6.04, 1.24, 7.00), "Door 7 | powder room": (2.87, 7.69, 3.56, 8.35)}
UNDERLAY = {"rug"}


def records():
    found = {}
    for group in GROUPS["groups"]:
        spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
        record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
        found.update({o["name"]: o["bounds_m"] for o in record["objects"] if o.get("bounds_m")})
    return found


HOUSE = records()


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


class BuiltPieces(unittest.TestCase):
    SIZES = {"sofa": (2.10, 0.90, 0.80), "dining_table": (1.60, 0.90, 0.75), "dining_chair": (0.45, 0.45, 0.80),
             "counter_stool": (0.40, 0.40, 0.65), "rug": (2.00, 2.20, 0.008)}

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
    """staging.json copies each Poly Haven model's extent from its .gltf (accessor bounds with node transforms). The
    downloads stay out of Git (D013), so this runs only where they are, as on the owner's Mac."""

    def test_extents_match_the_downloads(self):
        folder = Path(STAGING["polyhaven"]["folder"]).expanduser()
        if not folder.is_dir():
            self.skipTest(f"{folder} is not on this machine")
        for model, spec in STAGING["models"].items():
            if spec["source"] != "polyhaven":
                continue
            with self.subTest(model=model):
                gltf = json.loads((folder / spec["file"]).read_text(encoding="utf-8"))
                low, high = [math.inf] * 3, [-math.inf] * 3
                for node in (n for n in gltf["nodes"] if "mesh" in n):
                    self.assertNotIn("rotation", node, "a turned part would need a full transform here")
                    t, s = node.get("translation", [0, 0, 0]), node.get("scale", [1, 1, 1])
                    for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                        accessor = gltf["accessors"][primitive["attributes"]["POSITION"]]
                        for i in range(3):
                            low[i] = min(low[i], accessor["min"][i] * s[i] + t[i])
                            high[i] = max(high[i], accessor["max"][i] * s[i] + t[i])
                want = sp.gltf_to_local(low, high)
                for got, expected in zip(spec["local_extent_m"][0] + spec["local_extent_m"][1], want[0] + want[1]):
                    self.assertAlmostEqual(got, expected, delta=0.001)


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
        record = json.loads((ROOT / STAGING["polyhaven"]["evidence"]).read_text(encoding="utf-8"))
        self.assertTrue(record["all_md5_match"])
        checked = {r["file"] for r in record["files"] if r["md5_match"]}
        for model, spec in STAGING["models"].items():
            if spec["source"] != "polyhaven":
                continue
            with self.subTest(model=model):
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
                if piece["on"] in self.by_name:
                    s_low, s_high = piece_box(self.by_name[piece["on"]])
                else:
                    s_low, s_high = HOUSE[piece["on"]]
                self.assertAlmostEqual(piece["location_m"][2], s_high[2], delta=0.002, msg="sits on the support's top")
                self.assertTrue(s_low[0] <= low[0] and high[0] <= s_high[0] and s_low[1] <= low[1] and high[1] <= s_high[1],
                                f"{piece['name']} overhangs {piece['on']}")

    def test_no_piece_meets_the_house(self):
        for piece in self.pieces:
            box = piece_box(piece)
            for name, (low, high) in HOUSE.items():
                if name == piece["on"] or high[2] <= sp.FLOOR_Z + EPS:
                    continue  # its support, and the floor itself
                with self.subTest(piece=piece["name"], house=name):
                    self.assertFalse(meet(box, (tuple(low), tuple(high))))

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
