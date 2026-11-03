#!/usr/bin/env python3
"""Tests for the change detection in scripts/run_house_export.py, which decides which groups Unreal reimports (S09)."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_house_export as rhe  # noqa: E402


def mesh(name, bounds=((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), geometry="a", materials=("Plaster",), parent=None):
    row = {"name": name, "type": "MESH", "parent": parent, "mesh": name, "materials": list(materials),
           "bounds_m": [list(bounds[0]), list(bounds[1])]}
    if geometry is not None:
        row["geometry"] = {"vertices": 8, "faces": 6, "sha256": geometry}
    return row


class ObjectChangesTests(unittest.TestCase):
    def test_identical_records_have_no_changes(self):
        self.assertEqual(rhe.object_changes([mesh("Wall")], [mesh("Wall")]), {"added": [], "removed": [], "changed": []})

    def test_added_removed_and_renamed(self):
        changes = rhe.object_changes([mesh("Wall"), mesh("Door")], [mesh("Wall renamed"), mesh("Door")])
        self.assertEqual(changes, {"added": ["Wall renamed"], "removed": ["Wall"], "changed": []})

    def test_bounds_beyond_tolerance_change(self):
        moved = mesh("Wall", bounds=((0.0002, 0.0, 0.0), (1.0002, 1.0, 1.0)))
        self.assertEqual(rhe.object_changes([mesh("Wall")], [moved])["changed"], ["Wall"])

    def test_bounds_within_tolerance_do_not_change(self):
        nudged = mesh("Wall", bounds=((0.00005, 0.0, 0.0), (1.00005, 1.0, 1.0)))
        self.assertEqual(rhe.object_changes([mesh("Wall")], [nudged])["changed"], [])

    def test_shape_change_with_same_bounds_is_caught(self):
        self.assertEqual(rhe.object_changes([mesh("Wall")], [mesh("Wall", geometry="b")])["changed"], ["Wall"])

    def test_missing_fingerprint_falls_back_to_bounds(self):
        self.assertEqual(rhe.object_changes([mesh("Wall", geometry=None)], [mesh("Wall", geometry="b")])["changed"], [])

    def test_material_and_parent_changes(self):
        changes = rhe.object_changes([mesh("A"), mesh("B")], [mesh("A", materials=("Oak",)), mesh("B", parent="Group")])
        self.assertEqual(changes["changed"], ["A", "B"])

    def test_empty_without_bounds_is_compared_by_fields(self):
        empty = {"name": "Toilet", "type": "EMPTY", "parent": None, "materials": []}
        self.assertEqual(rhe.object_changes([empty], [dict(empty)])["changed"], [])


if __name__ == "__main__":
    unittest.main()
