#!/usr/bin/env python3
"""Tests for scripts/archive_unreal.py on a small fake Unreal project in a temporary folder.

Set RUN_SLOW_TESTS=1 to also archive a sparse file over 2 GiB (ZIP64).
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive_unreal as au  # noqa: E402

NOW = datetime(2026, 11, 2, 12, 0, 0, tzinfo=timezone.utc)
KEPT = ["Config/DefaultEngine.ini", "Content/House/Maps/L_Test.umap", "Content/House/Saved/Note.uasset",
        "Content/House/Wall.uasset", "Plugins/Tool/Content/Icon.uasset", "Plugins/Tool/Tool.uplugin", "Proj.uproject"]


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.project, self.dest, self.record = base / "Proj", base / "icloud", base / "archives.json"
        files = {
            "Proj.uproject": json.dumps({"FileVersion": 3, "EngineAssociation": "5.8"}),
            "Config/DefaultEngine.ini": "[/Script/Engine.RendererSettings]\nr.ReflectionMethod=1\n",
            "Content/House/Maps/L_Test.umap": "map bytes",
            "Content/House/Wall.uasset": "asset bytes",
            "Content/House/Saved/Note.uasset": "content folder that happens to be called Saved",
            "Plugins/Tool/Tool.uplugin": "{}",
            "Plugins/Tool/Content/Icon.uasset": "plugin content",
            "Plugins/Tool/Binaries/Mac/lib.dylib": "generated",
            "Saved/Config/MacEditor/EditorPerProjectUserSettings.ini": "per user",
            "Intermediate/junk.bin": "generated",
            "DerivedDataCache/ddc.bin": "cache",
            "Content/.DS_Store": "finder",
            ".ruff_cache/CACHEDIR.TAG": "tool cache",
        }
        for rel, text in files.items():
            path = self.project / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, now=NOW):
        entry = au.archive(self.project, self.dest, self.record, note="test", now=now)
        return entry, self.dest / entry["name"]

    def clone(self):
        """A checkout without content: the .uproject and Config/ only, as Git has them."""
        fresh = Path(self.tmp.name) / "Clone"
        (fresh / "Config").mkdir(parents=True)
        shutil.copy2(self.project / "Proj.uproject", fresh)
        shutil.copy2(self.project / "Config/DefaultEngine.ini", fresh / "Config")
        return fresh

    def test_archive_keeps_project_files_and_drops_generated_ones(self):
        entry, path = self.make()
        with zipfile.ZipFile(path) as archive:
            self.assertEqual(sorted(archive.namelist()), KEPT)
        self.assertEqual(entry["name"], "Proj-20261102T120000Z.zip")
        self.assertEqual((entry["files"], entry["engine_association"], entry["note"]), (7, "5.8", "test"))
        self.assertEqual(json.loads(self.record.read_text())["archives"], [entry])
        self.assertFalse(list(self.dest.glob("*.partial")))

    def test_verify_passes_then_catches_changed_bytes_and_a_changed_tree(self):
        entry, path = self.make()
        self.assertEqual(au.verify(path, self.record), [])
        data = json.loads(self.record.read_text())
        data["archives"][0]["tree_sha256"] = "0" * 64
        self.record.write_text(json.dumps(data))
        self.assertEqual(au.verify(path, self.record), ["archived files differ from the record"])
        raw = bytearray(path.read_bytes())
        raw[-30] ^= 0xFF
        path.write_bytes(bytes(raw))
        self.assertIn("SHA-256 differs from the record", au.verify(path, self.record))

    def test_renamed_copy_is_found_by_hash_and_missing_file_is_reported(self):
        _, path = self.make()
        copy = path.with_name("Proj copy 2.zip")
        shutil.copy2(path, copy)
        self.assertEqual(au.verify(copy, self.record), [])
        self.assertTrue(au.verify(self.dest / "missing.zip", self.record))

    def test_same_files_give_the_same_zip_and_tree_hash(self):
        first, _ = self.make()
        second, _ = self.make(now=datetime(2026, 11, 3, tzinfo=timezone.utc))
        self.assertEqual((first["sha256"], first["tree_sha256"]), (second["sha256"], second["tree_sha256"]))
        self.assertEqual(len(json.loads(self.record.read_text())["archives"]), 2)

    def test_existing_archive_is_never_overwritten(self):
        self.make()
        with self.assertRaises(FileExistsError):
            self.make()

    def test_status_reports_no_archive_then_content_changes(self):
        self.assertEqual(au.status(self.project, self.record), "no archive recorded yet")
        self.make()
        self.assertIn("unchanged since", au.status(self.project, self.record))
        (self.project / "Content/House/Wall.uasset").write_text("edited")
        self.assertIn("changed since", au.status(self.project, self.record))

    def test_restore_rebuilds_the_tree_and_refuses_to_overwrite(self):
        _, path = self.make()
        fresh = self.clone()
        count, differences = au.restore(path, fresh, self.record)
        self.assertEqual((count, differences), (5, []))
        self.assertEqual(au.tree_hash((r, au.file_hash(p)) for r, p in au.collect(fresh)),
                         json.loads(self.record.read_text())["archives"][0]["tree_sha256"])
        with self.assertRaises(FileExistsError):
            au.restore(path, fresh, self.record)

    def test_restore_warns_when_the_checkout_config_differs(self):
        _, path = self.make()
        fresh = self.clone()
        (fresh / "Config/DefaultEngine.ini").write_text("newer settings")
        _, differences = au.restore(path, fresh, self.record)
        self.assertEqual(differences, ["Config/DefaultEngine.ini"])

    def test_failed_restore_leaves_the_project_untouched(self):
        _, path = self.make()
        fresh = self.clone()
        calls = {"n": 0}
        real = shutil.copyfileobj

        def flaky(source, sink, length=0):
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError("disk full")
            return real(source, sink, length)

        with mock.patch.object(au.shutil, "copyfileobj", flaky), self.assertRaises(OSError):
            au.restore(path, fresh, self.record)
        self.assertEqual(sorted(p.name for p in fresh.iterdir()), ["Config", "Proj.uproject"])

    def test_restore_refuses_paths_that_leave_the_project(self):
        path = self.dest / "evil.zip"
        self.dest.mkdir()
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("Content/../../outside.txt", "x")
        tree, count = au.zip_tree(path)
        self.record.write_text(json.dumps({"schema_version": 1, "archives": [
            {"name": "evil.zip", "bytes": path.stat().st_size, "sha256": au.file_hash(path),
             "files": count, "tree_sha256": tree}]}))
        with self.assertRaises(ValueError):
            au.restore(path, self.clone(), self.record)
        self.assertFalse((Path(self.tmp.name) / "outside.txt").exists())

    def test_symlinks_are_refused_in_content_but_ignored_in_generated_folders(self):
        (self.project / "Binaries/Mac").mkdir(parents=True)
        os.symlink(self.project / "Proj.uproject", self.project / "Binaries/Mac/Current")
        self.assertEqual([rel for rel, _ in au.collect(self.project)], KEPT)
        os.symlink(self.project / "Proj.uproject", self.project / "Content/Link.uasset")
        with self.assertRaises(ValueError):
            au.collect(self.project)

    def test_project_without_uproject_is_refused(self):
        (self.project / "Proj.uproject").unlink()
        with self.assertRaises(ValueError):
            au.collect(self.project)

    def test_prune_keeps_newest_three_and_milestones_and_moves_the_rest_to_trash(self):
        trash = Path(self.tmp.name) / "Trash"
        stamps = [datetime(2026, 11, day, tzinfo=timezone.utc) for day in range(1, 7)]
        names = []
        for i, when in enumerate(stamps):
            entry = au.archive(self.project, self.dest, self.record, now=when, milestone=(i == 1))
            names.append(entry["name"])
        moved, missing = au.prune(self.dest, self.record, trash=trash, now=stamps[-1])
        self.assertEqual((moved, missing), ([names[0], names[2]], []))
        self.assertEqual(sorted(p.name for p in trash.iterdir()), sorted(moved))
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()), sorted([names[1]] + names[3:]))
        entries = {e["name"]: e for e in json.loads(self.record.read_text())["archives"]}
        self.assertEqual(sorted(n for n, e in entries.items() if e.get("pruned_utc")), sorted(moved))
        self.assertEqual(au.prune(self.dest, self.record, trash=trash), ([], []))

    def test_prune_never_overwrites_the_trash_and_skips_missing_files(self):
        trash = Path(self.tmp.name) / "Trash"
        names = [au.archive(self.project, self.dest, self.record, now=datetime(2026, 11, d, tzinfo=timezone.utc))["name"]
                 for d in range(1, 6)]
        trash.mkdir()
        (trash / names[0]).write_text("an older copy already in the Trash")
        (self.dest / names[1]).unlink()  # offloaded by iCloud
        moved, missing = au.prune(self.dest, self.record, trash=trash)
        self.assertEqual((moved, missing), ([names[0]], [names[1]]))
        self.assertEqual((trash / names[0]).read_text(), "an older copy already in the Trash")
        self.assertTrue((trash / names[0].replace(".zip", " (1).zip")).is_file())
        entries = {e["name"]: e for e in json.loads(self.record.read_text())["archives"]}
        self.assertNotIn("pruned_utc", entries[names[1]])

    def test_prune_refuses_when_a_kept_archive_is_missing(self):
        names = [au.archive(self.project, self.dest, self.record, now=datetime(2026, 11, d, tzinfo=timezone.utc))["name"]
                 for d in range(1, 5)]
        (self.dest / names[2]).unlink()
        with self.assertRaises(ValueError):
            au.prune(self.dest, self.record, trash=Path(self.tmp.name) / "Trash")
        self.assertTrue((self.dest / names[0]).is_file())

    def test_prune_refuses_when_the_newest_archive_does_not_verify(self):
        trash = Path(self.tmp.name) / "Trash"
        for day in (1, 2, 3, 4):
            _, path = self.make(now=datetime(2026, 11, day, tzinfo=timezone.utc))
        raw = bytearray(path.read_bytes())
        raw[-30] ^= 0xFF
        path.write_bytes(bytes(raw))
        with self.assertRaises(ValueError):
            au.prune(self.dest, self.record, trash=trash)
        self.assertFalse(trash.exists())

    @unittest.skipUnless(os.environ.get("RUN_SLOW_TESTS"), "set RUN_SLOW_TESTS=1 to archive a >2 GiB file")
    def test_file_over_2_gib_uses_zip64(self):
        with (self.project / "Content/Big.uasset").open("wb") as big:
            big.truncate(2**31 + 10)
        _, path = self.make()
        self.assertEqual(au.verify(path, self.record), [])


if __name__ == "__main__":
    unittest.main()
