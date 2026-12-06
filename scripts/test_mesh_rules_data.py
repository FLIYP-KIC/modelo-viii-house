#!/usr/bin/env python3
"""Offline checks of scripts/mesh_rules_data.py, which reads apply_mesh_rules.py's name lists without Unreal. Run in CI:

    python3 scripts/test_mesh_rules_data.py -v
"""
from pathlib import Path
import tempfile
import unittest

from mesh_rules_data import no_nanite_meshes


class NoNaniteReaderTests(unittest.TestCase):
    def read(self, source: str) -> frozenset[str]:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.py"
            path.write_text(source, encoding="utf-8")
            return no_nanite_meshes(path)

    def test_reads_the_real_rules(self):
        names = no_nanite_meshes()
        self.assertIn("site_wires", names)
        self.assertIn("Kitchen_cooktop_v2", names)

    def test_reads_a_literal_set(self):
        self.assertEqual(self.read('import unreal\nNO_NANITE = {"a", "b"}\n\ndef f(m):\n    return m in NO_NANITE\n'),
                         {"a", "b"})

    def test_refuses_a_set_changed_afterwards(self):
        for later in ('NO_NANITE |= {"c"}', 'NO_NANITE.add("c")', 'NO_NANITE = {"c"}',
                      'def f():\n    global NO_NANITE\n    NO_NANITE = set()'):
            with self.subTest(later=later), self.assertRaises(ValueError):
                self.read(f'NO_NANITE = {{"a"}}\n{later}\n')

    def test_refuses_other_ways_of_writing_it(self):
        for source in ('NO_NANITE: set[str] = {"a"}\n', 'NO_NANITE = set(["a"])\n', 'NO_NANITE = {1, 2}\n',
                       'NO_NANITE = ["a"]\n', 'OTHER = {"a"}\n', 'NO_NANITE, OTHER = {"a"}, {"b"}\n'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.read(source)


if __name__ == "__main__":
    unittest.main()
