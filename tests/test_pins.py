"""pins, lancé comme par l'auteur, sur de faux dépôts locaux : aucun réseau."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PINS = Path(__file__).resolve().parent.parent / "plugins/pins/bin/pins"
ENV = os.environ | {
    "GIT_CONFIG_COUNT": "3",
    "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always",
    "GIT_CONFIG_KEY_1": "user.name", "GIT_CONFIG_VALUE_1": "Essai",
    "GIT_CONFIG_KEY_2": "user.email", "GIT_CONFIG_VALUE_2": "essai@example.org",
}


def git(folder, *args):
    run = subprocess.run(["git", "-C", folder, *args], check=True, capture_output=True, text=True, env=ENV)
    return run.stdout.strip()


class Pins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.base = Path(folder.name).resolve()
        cls.piece = cls.base / "piece"
        cls.piece.mkdir()
        git(cls.piece, "init", "-q", "-b", "main")
        log = ""
        # v1.10.0 après v1.9.0 : l'ordre des nombres, pas celui des lettres ; v1.10.0 est annoté
        for version in ("v1.0.0", "v1.9.0", "v1.10.0", "v2.0.0"):
            if version != "v1.9.0":
                log = f"## {version} — 2026-01-01\n\n- Change {version}.\n\n---\n\n{log}"
            (cls.piece / "CHANGELOG.md").write_text(f"# Journal\n\n## Unreleased\n\n---\n\n{log}", "utf-8")
            git(cls.piece, "add", "-A")
            git(cls.piece, "commit", "--allow-empty", "-qm", version)
            git(cls.piece, "tag", *(["-a", "-m", "x"] if version == "v1.10.0" else []), version)
        git(cls.piece, "tag", "archive/v9.9.9")
        git(cls.piece, "tag", "v3.0.0-rc1")

    def host(self, commit):
        folder = tempfile.TemporaryDirectory(dir=self.base)
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "submodule", "add", "-q", str(self.piece), "libs/piece")
        git(root / "libs/piece", "checkout", "-q", commit)
        git(root, "add", "-A")
        git(root, "commit", "-qm", "essai")
        return root

    def run_pins(self, root, *args, code=0):
        run = subprocess.run([sys.executable, PINS, *args], cwd=root, capture_output=True, text=True, env=ENV, encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def line(self, commit):
        return json.loads(self.run_pins(self.host(commit), "list", "--json"))[0]

    def test_up_to_date(self):
        line = self.line("v2.0.0")
        self.assertEqual((line["state"], line["step"]), ("à jour", None))

    def test_behind_with_the_order_of_the_numbers(self):
        line = self.line("v1.9.0")
        self.assertEqual(
            (line["pinned"], line["latest"], line["same-major"], line["step"]),
            ("v1.9.0", "v2.0.0", "v1.10.0", "major"),
        )

    def test_an_annotated_tag_is_recognised(self):
        self.assertEqual(self.line("v1.10.0")["pinned"], "v1.10.0")

    def test_a_commit_without_version(self):
        (self.piece / "x").write_text("x", "utf-8")
        git(self.piece, "add", "-A")
        git(self.piece, "commit", "-qm", "après")
        self.addCleanup(git, self.piece, "reset", "-q", "--hard", "v2.0.0")
        self.assertEqual(self.line("main")["state"], "pas sur une version")

    def test_the_table_names_the_version_of_the_same_major(self):
        self.assertIn("en retard (major ; v1.10.0 dans la même majeure)", self.run_pins(self.host("v1.0.0"), "list"))

    def test_notes_from_the_most_recent_without_the_pinned_one(self):
        out = self.run_pins(self.host("v1.0.0"), "notes", "libs/piece")
        self.assertLess(out.index("Change v2.0.0"), out.index("Change v1.10.0"))
        self.assertNotIn("Change v1.0.0", out)
        self.assertIn("## v1.9.0\n\n(pas de section", out)

    def test_notes_up_to_a_version(self):
        out = self.run_pins(self.host("v1.0.0"), "notes", "libs/piece", "v1.10.0")
        self.assertNotIn("Change v2.0.0", out)
        self.assertIn("Change v1.10.0", out)

    def test_refusals(self):
        root = self.host("v1.0.0")
        self.assertIn("n'est pas un sous-module", self.run_pins(root, "notes", "autre", code=2))
        self.assertIn("pas de version v7.0.0", self.run_pins(root, "notes", "libs/piece", "v7.0.0", code=2))

    def test_a_repository_without_submodule(self):
        self.assertIn("aucun sous-module", self.run_pins(self.piece, "list"))


if __name__ == "__main__":
    unittest.main()
