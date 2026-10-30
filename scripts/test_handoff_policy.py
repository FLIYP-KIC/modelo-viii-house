#!/usr/bin/env python3
"""Exercise handoff policy against real temporary Git histories, no project edits."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from check_project import check_handoff

SESSION = "\n".join("## " + heading + "\nRecorded outcome.\n" for heading in ("Identity", "Changes", "Evidence", "Validation", "Open questions", "Next action"))


class HandoffPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Policy test")
        self.git("config", "user.email", "policy-test@example.invalid")
        for name in ("docs/STATUS.md", "docs/HANDOFF.md", "CHANGELOG.md", "docs/DECISIONS.md", "AGENTS.md"):
            self.write(name, "Original record with substantive context.\n")
        self.write("docs/sessions/old.md", SESSION)
        self.base = self.commit()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, check=True).stdout.strip()

    def write(self, name, value):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Policy fixture")
        return self.git("rev-parse", "HEAD")

    def context(self):
        for name in ("docs/STATUS.md", "docs/HANDOFF.md", "CHANGELOG.md"):
            self.write(name, "Updated record with concrete current task context.\n")
        self.write("docs/sessions/new.md", SESSION)

    def errors(self):
        errors = []
        check_handoff(self.root, self.base, self.commit(), errors)
        return errors

    def test_change_without_handoff_is_rejected(self):
        self.write("model.txt", "A changed asset\n")
        self.assertTrue(any("STATUS" in message for message in self.errors()))

    def test_complete_handoff_passes(self):
        self.context()
        self.write("model.txt", "A changed asset\n")
        self.assertEqual(self.errors(), [])

    def test_policy_change_requires_decision(self):
        self.context()
        self.write("AGENTS.md", "Changed shared working rules.\n")
        self.assertTrue(any("DECISIONS" in message for message in self.errors()))

    def test_policy_change_with_decision_passes(self):
        self.context()
        self.write("AGENTS.md", "Changed shared working rules.\n")
        self.write("docs/DECISIONS.md", "Reason for the shared policy change.\n")
        self.assertEqual(self.errors(), [])

    def test_old_session_rewrite_is_rejected(self):
        self.context()
        self.write("docs/sessions/old.md", SESSION + "Rewritten history\n")
        self.assertTrue(any("preserve prior" in message for message in self.errors()))

    def test_incomplete_new_record_is_rejected(self):
        self.context()
        self.write("docs/sessions/new.md", "## Identity\nOnly one section\n")
        self.assertTrue(any("missing section" in message for message in self.errors()))


if __name__ == "__main__":
    unittest.main()
