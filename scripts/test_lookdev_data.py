#!/usr/bin/env python3
"""Offline checks of the S10 look-dev data (unreal/lookdev/materials.json and views.json), run in CI:

    python3 scripts/test_lookdev_data.py -v

They cover what can be known without Unreal: every Blender material of the material map, and every material the
house's export records name for its meshes, has an instance; every value an instance sets exists on its
master and lies in the documented range; colours are physically plausible; every texture is registered in
docs/ASSET_SOURCES.md and was a checked download (its set's record); the look-dev level has room for every instance. Unreal-side
results (compiles, assignment, frame rates) are in the session's reports, not here.
"""

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "unreal/lookdev/materials.json").read_text(encoding="utf-8"))
VIEWS = json.loads((ROOT / "unreal/lookdev/views.json").read_text(encoding="utf-8"))
MAP = json.loads((ROOT / "exports/material-map.json").read_text(encoding="utf-8"))
GROUPS = json.loads((ROOT / "exports/house-v3.1/groups.json").read_text(encoding="utf-8"))
DOWNLOADS_PATH = "evidence/lookdev/2026-11-03-s10-texture-downloads.json"  # lookdev_build.EVIDENCE, the default record
DOWNLOADS = json.loads((ROOT / DOWNLOADS_PATH).read_text(encoding="utf-8"))
ASSET_SOURCES = (ROOT / "docs/ASSET_SOURCES.md").read_text(encoding="utf-8")
FAMILY_EXCEPTIONS = {"M_Arch_Water": "M_Arch_Glass"}  # materials.json notes: water is a glass instance
NON_METAL_ALBEDO = (0.02, 0.9)
MAX_TINT_SPREAD = 1.6  # largest / smallest channel of a target_colour's tint; the others were 1.01-1.49 in S15


def key(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def master_parameters(master):
    """{kind: {name: spec}} of what an instance of this master may set."""
    spec = MATERIALS["masters"][master]
    p = MATERIALS["parameters"]
    if spec["kind"] == "glass":
        return {"scalars": dict(p["glass"]["scalars"]), "vectors": dict(p["glass"]["vectors"]), "switches": {}}
    if spec["kind"] in ("foliage", "wire"):  # S15 LOOK-005 and LOOK-004: the plants' leaves and the overhead wires
        return {"scalars": dict(p[spec["kind"]]["scalars"]), "vectors": dict(p[spec["kind"]]["vectors"]), "switches": {}}
    scalars, vectors = dict(p["opaque"]["scalars"]), dict(p["opaque"]["vectors"])
    switches = dict(p["opaque"]["switches"])
    if spec["tile_grid"]:
        scalars.update(p["tile_grid"]["scalars"])
        vectors.update(p["tile_grid"]["vectors"])
        switches.update(p["tile_grid"]["switches"])
    if spec["grain"]:
        scalars.update(p["grain"]["scalars"])
    if spec["metallic"]:
        scalars.update(p["metallic"]["scalars"])
    return {"scalars": scalars, "vectors": vectors, "switches": switches}


def is_foliage(row, rows):
    return MATERIALS["masters"][root_master(row["parent"], rows)]["kind"] == "foliage"


def root_master(name, rows):
    while name not in MATERIALS["masters"]:
        name = rows[name]["parent"]
    return name


class LookDevData(unittest.TestCase):
    def setUp(self):
        self.rows = {r["name"]: r for r in MATERIALS["instances"] + MATERIALS["lookdev_instances"]}

    def test_every_material_map_row_has_its_instance(self):
        house = [r for r in MATERIALS["instances"] if r.get("blender")]  # rows without one are room variants
        by_blender = {r["blender"]: r for r in house}
        self.assertEqual(len(by_blender), len(house), "one instance per Blender material")
        for row in MAP["materials"]:
            with self.subTest(blender=row["blender"]):
                instance = by_blender.get(row["blender"])
                self.assertIsNotNone(instance)
                self.assertEqual(instance["name"], row["unreal_instance"])
                self.assertEqual(instance["parent"], FAMILY_EXCEPTIONS.get(row["unreal_family"], row["unreal_family"]))
        self.assertEqual(set(by_blender), {r["blender"] for r in MAP["materials"]}, "no instance without a map row")

    def test_every_exported_material_maps_to_an_instance(self):
        # The export records, not Unreal's check report: since S10 the check lists the instances the overrides put
        # on the actors, while lookdev_assign.py matches slots by these Blender names. An empty slot (None) has
        # no material and no actor slot in Unreal; the 1 m scale cube's record lists no material.
        table = {key(r["blender"]) for r in MATERIALS["instances"] if r.get("blender")}
        seen = set()
        for group in GROUPS["groups"]:
            spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
            record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
            for obj in (o for o in record["objects"] if o["type"] == "MESH"):
                for material in filter(None, obj.get("materials", [])):
                    seen.add(material)
                    self.assertIn(key(material), table, f"{group['id']} {obj['name']}: {material}")
        self.assertGreaterEqual(len(seen), 14)

    def test_object_overrides_name_real_slots_and_room_variants(self):
        # lookdev_assign.py stops when an override matches no slot; this catches it before Unreal. A room variant is a
        # child of the house instance for the overridden Blender material (LOOKDEV.md, How to dress a room).
        house = {key(r["blender"]): r["name"] for r in MATERIALS["instances"] if r.get("blender")}
        records = {}
        for group in GROUPS["groups"]:
            spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
            record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
            records[group["id"]] = {o["name"]: o.get("materials", []) for o in record["objects"] if o["type"] == "MESH"}
        seen = set()
        for row in MATERIALS.get("object_overrides", []):
            with self.subTest(instance=row["instance"]):
                variant = self.rows.get(row["instance"])
                self.assertIsNotNone(variant, "the override's instance must be in materials.json")
                self.assertNotIn("blender", variant, "a room variant has no 'blender' name")
                self.assertEqual(variant["parent"], house.get(key(row["blender"])),
                                 "a room variant is a child of the house instance for that Blender material")
                self.assertIn(row["group"], records)
                for name in row["objects"]:
                    self.assertIn(name, records[row["group"]], f"{row['group']} {name} is not in the export record")
                    self.assertIn(key(row["blender"]), {key(m) for m in records[row["group"]][name] if m},
                                  f"{name} has no {row['blender']} slot")
                    slot = (row["group"], name, key(row["blender"]))
                    self.assertNotIn(slot, seen, f"{name} is overridden twice")
                    seen.add(slot)

    def test_glass_instances_and_glass_slot_names_agree(self):
        # apply_mesh_rules.py turns Nanite off by slot name (Interchange names slots after the Blender materials),
        # while lookdev_assign.py puts the glass master's instances on those slots. Both must pick the same slots,
        # or a translucent instance lands on a Nanite mesh ("Invalid material used on Nanite", S10).
        words = re.compile(r"(?<![a-z])(glass|water)(?![a-z])")
        for row in (r for r in MATERIALS["instances"] if r.get("blender")):
            with self.subTest(instance=row["name"]):
                is_glass = MATERIALS["masters"][root_master(row["parent"], self.rows)]["kind"] == "glass"
                self.assertEqual(is_glass, bool(words.search(row["blender"].lower())),
                                 "a glass-master instance needs 'glass' or 'water' in its Blender material name, "
                                 "and only those (or change apply_mesh_rules.py)")

    def test_parents_exist_and_come_first(self):
        built = set(MATERIALS["masters"])
        for row in MATERIALS["instances"] + MATERIALS["lookdev_instances"]:
            with self.subTest(instance=row["name"]):
                self.assertIn(row["parent"], built)
                self.assertTrue(row["name"].startswith("MI_"))
                built.add(row["name"])

    def test_values_exist_on_the_master_and_lie_in_range(self):
        for name, row in self.rows.items():
            allowed = master_parameters(root_master(row["parent"], self.rows))
            for kind in ("scalars", "vectors", "switches"):
                for parameter, value in row.get(kind, {}).items():
                    with self.subTest(instance=name, parameter=parameter):
                        self.assertIn(parameter, allowed[kind])
                        if kind == "scalars":
                            low, high = allowed[kind][parameter]["range"]
                            self.assertTrue(low <= value <= high, f"{value} outside {low}-{high}")
            if (row.get("texture_set") and not is_foliage(row, self.rows)) or row.get("base_colour"):
                self.assertIn("BaseColor", allowed["vectors"], name)

    def test_colours_are_plausible(self):
        for name, row in self.rows.items():
            metallic = row.get("scalars", {}).get("Metallic", 0.0)
            colours = [row[k] for k in ("base_colour", "target_colour") if k in row]
            for colour in colours:
                with self.subTest(instance=name):
                    self.assertEqual(len(colour), 3)
                    low, high = (0.5, 1.0) if metallic >= 0.5 else NON_METAL_ALBEDO
                    self.assertTrue(all(low <= c <= high for c in colour), f"{colour} outside {low}-{high}")
            if row.get("target_colour"):
                mean = MATERIALS["textures"][row["texture_set"]]["linear_mean"]
                tint = [t / m for t, m in zip(row["target_colour"], mean)]
                self.assertTrue(all(0.25 <= t <= 4.0 for t in tint), f"{name}: tint {tint} is extreme")
                # The tint multiplies every pixel, so channels far apart change the hue of the photo's own details,
                # not only its average: S15's first lawn tint (1.0, 0.74, 2.61) turned Grass007's brown stems purple.
                self.assertLessEqual(max(tint) / min(tint), MAX_TINT_SPREAD, f"{name}: tint {tint} shifts the hue")

    def test_textures_are_registered_and_checked(self):
        # The same rule as lookdev_build.approved_files: a matching MD5 (Poly Haven) or "checked" (ambientCG, no checksum).
        self.assertTrue(DOWNLOADS["all_md5_match"])
        used = {r["texture_set"] for r in self.rows.values() if r.get("texture_set")}
        used.update((MATERIALS["default_texture_set"], MATERIALS["default_foliage_set"]))
        used.add(VIEWS["lookdev"]["sky"]["hdri_set"])
        for set_name in used:
            with self.subTest(texture_set=set_name):
                self.assertIn(set_name, MATERIALS["textures"])
                texture_set = MATERIALS["textures"][set_name]
                self.assertLessEqual(set(texture_set.get("role_sources", {})), set(texture_set["files"]))
                folder = texture_set.get("unreal_folder", MATERIALS["folders"]["textures"])
                self.assertIn(f"{folder}/{set_name}", ASSET_SOURCES)
                for role, relative in texture_set["files"].items():
                    origin = {**texture_set, **texture_set.get("role_sources", {}).get(role, {})}
                    record = json.loads((ROOT / origin.get("evidence", DOWNLOADS_PATH)).read_text(encoding="utf-8"))
                    checked = {Path(r["file"]).name: r["sha256"] for r in record["files"] if r.get("md5_match") or r.get("checked")}
                    file_name = Path(relative).name
                    self.assertIn(file_name, checked)
                    self.assertRegex(checked[file_name], r"^[0-9a-f]{64}$")

    def test_switched_on_maps_exist_in_the_texture_set(self):
        # lookdev_build.py refuses a row that switches on a map its set lacks (the S11 stone has no ARM map).
        for name, row in self.rows.items():
            if not row.get("texture_set"):
                continue
            files = MATERIALS["textures"][row["texture_set"]]["files"]
            for role in ("BaseColor", "Normal", "ARM"):
                if row.get("switches", {}).get(f"Use{role}Tex"):
                    with self.subTest(instance=name, role=role):
                        self.assertIn(role, files)

    def test_foliage_instances_have_every_map_and_no_one_else_has_a_transparency_map(self):
        # lookdev_build.py takes a set with an Alpha map for a plant's leaves: all four maps, the photos as they are.
        for name, row in self.rows.items():
            files = MATERIALS["textures"].get(row.get("texture_set"), {}).get("files", {})
            with self.subTest(instance=name):
                self.assertEqual(is_foliage(row, self.rows), "Alpha" in files)
                if "Alpha" in files:
                    self.assertEqual(set(files), {"BaseColor", "Normal", "ARM", "Alpha"})
                    self.assertEqual(MATERIALS["textures"][row["texture_set"]]["normal_format"], "opengl", "a glTF's normal map")
        self.assertIn("Alpha", MATERIALS["textures"][MATERIALS["default_foliage_set"]]["files"])

    def test_lookdev_level_has_room_and_spots_are_valid(self):
        wall = VIEWS["lookdev"]["sample_wall"]
        self.assertGreaterEqual(len(wall["columns_x"]) * len(wall["rows_z"]), len(MATERIALS["instances"]))
        for group, spots in VIEWS["spots"].items():
            for spot in spots:
                with self.subTest(group=group, spot=spot["name"]):
                    self.assertEqual(len(spot["location"]), 3)
                    self.assertEqual(len(spot["rotation"]), 3)
                    self.assertTrue(-90 <= spot["rotation"][0] <= 90)
        self.assertIn("s11", VIEWS["spots"], "views.json needs the S11 inspection spots (scripts/unreal/s11_views.py)")
        for group in ("s11", "family", "powder"):  # the ground-floor groups that s11_views.py takes pictures of
            ids = [spot.get("id", "") for spot in VIEWS["spots"][group]]
            self.assertEqual(len(ids), len(set(ids)), f"{group} spot ids name the pictures, so they must be unique")
            for spot in VIEWS["spots"][group]:
                with self.subTest(group=group, spot_id=spot.get("id")):
                    self.assertRegex(spot.get("id", ""), r"^[a-z0-9-]+$")
                    x, y, z = spot["location"]
                    self.assertTrue(0 < x < 767 and -1598 < y < 0 and 0 < z < 259.08, "spots are inside the ground floor")
        for group in ("doors", "s12", "s16", "s16-step5", "s16-step5-laundry", "s16-stills"):  # DOOR-001's, S12's, S16's, both floors
            ids = [spot.get("id", "") for spot in VIEWS["spots"][group]]
            self.assertEqual(len(ids), len(set(ids)), f"{group} spot ids name the pictures, so they must be unique")
            for spot in VIEWS["spots"][group]:
                with self.subTest(group=group, spot_id=spot.get("id")):
                    self.assertRegex(spot.get("id", ""), r"^[a-z0-9-]+$")
                    x, y, z = spot["location"]
                    self.assertTrue(0 < x < 767 and -1598 < y < 0, "spots are inside the house's plan")
                    self.assertTrue(0 < z < 243.84 or 259.08 < z < 502.92, "spots are between a floor and its ceiling")
        floor = VIEWS["lookdev"]["floor"]
        self.assertEqual(self.rows[floor["material"]]["scalars"]["UVToMetres"], floor["size_m"],
                         "the look-dev floor's UVToMetres must equal its size, or its tiles will not be to scale")


if __name__ == "__main__":
    unittest.main()
