#!/usr/bin/env python3
"""Offline checks of the look-dev graph clearing (scripts/unreal/lookdev_graph.py clear()), run in CI:

    python3 scripts/test_lookdev_graph.py -v

A stand-in `unreal` module copies what UE 5.8's MaterialEditingLibrary.DeleteAllMaterialExpressions does: it removes
expressions from the list it is looping over, so one call leaves about half of them behind.
"""

import importlib.util
from pathlib import Path
import sys
import types
import unittest

GRAPH = Path(__file__).resolve().parent / "unreal/lookdev_graph.py"


class FakeMaterial:
    def __init__(self, count, stuck=False):
        self.expressions = list(range(count))
        self.stuck = stuck

    def get_name(self):
        return "M_Test"


class FakeLibrary:
    @staticmethod
    def get_num_material_expressions(material):
        return len(material.expressions)

    @staticmethod
    def delete_all_material_expressions(material):
        if material.stuck:
            return
        index = 0
        # delete the current one, then step past the one that slid into its place
        while index < len(material.expressions):
            del material.expressions[index]
            index += 1


def load_graph():
    logged = []
    fake = types.ModuleType("unreal")
    fake.MaterialEditingLibrary = FakeLibrary
    fake.log = logged.append
    saved = sys.modules.get("unreal")
    sys.modules["unreal"] = fake
    try:
        spec = importlib.util.spec_from_file_location("lookdev_graph_under_test", GRAPH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        if saved is None:
            sys.modules.pop("unreal", None)
        else:
            sys.modules["unreal"] = saved
    return module, logged


class Clear(unittest.TestCase):
    def test_the_stand_in_leaves_half_like_unreal(self):
        material = FakeMaterial(216)
        FakeLibrary.delete_all_material_expressions(material)
        self.assertEqual(len(material.expressions), 108)

    def test_clear_removes_every_expression(self):
        graph, logged = load_graph()
        for count in (0, 1, 2, 5, 124, 216):
            with self.subTest(count=count):
                material = FakeMaterial(count)
                graph.clear(material)
                self.assertEqual(material.expressions, [])
        self.assertIn("lookdev_graph: M_Test: cleared 216 expressions in 8 passes", logged)

    def test_rebuild_clears_before_building(self):
        graph, _ = load_graph()
        seen = []
        FakeLibrary.layout_material_expressions = staticmethod(lambda material: None)
        FakeLibrary.recompile_material = staticmethod(lambda material: [])
        try:
            material = FakeMaterial(216)
            errors = graph.rebuild(material, lambda m, extra: seen.append((len(m.expressions), extra)), "spec")
        finally:
            del FakeLibrary.layout_material_expressions, FakeLibrary.recompile_material
        self.assertEqual(seen, [(0, "spec")])
        self.assertEqual(errors, [])

    def test_clear_stops_when_a_call_removes_nothing(self):
        graph, _ = load_graph()
        with self.assertRaises(RuntimeError):
            graph.clear(FakeMaterial(10, stuck=True))


if __name__ == "__main__":
    unittest.main()
