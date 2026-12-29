"""bin/check, lancé comme par l'auteur, sur un petit catalogue écrit ici."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "bin/check"


class Check(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.catalogue("un", "deux")
        self.write("CHANGELOG.md", "# Journal\n\n## Unreleased\n\n## v1.2.0 — 2026-01-02\n")
        for name in ("un", "deux"):
            self.manifest(name)
            self.skill(name)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, "utf-8")

    def catalogue(self, *names):
        plugins = [{"name": n, "source": f"./plugins/{n}"} for n in names]
        self.write(".claude-plugin/marketplace.json", json.dumps({"plugins": plugins}))

    def manifest(self, folder, name=None, version="1.2.0"):
        content = json.dumps({"name": name or folder, "version": version})
        self.write(f"plugins/{folder}/.claude-plugin/plugin.json", content)

    def skill(self, plugin, name="faire", description="description: Fait.", folder="faire"):
        self.write(f"plugins/{plugin}/skills/{folder}/SKILL.md", f"---\nname: {name}\n{description}\n---\n")

    def run_check(self):
        return subprocess.run(
            [sys.executable, CHECK, self.root], capture_output=True, text=True, encoding="utf-8"
        )

    def assert_refused(self, message):
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(message, result.stderr)

    def test_accepts_a_consistent_catalogue(self):
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_accepts_a_first_version_not_released_yet(self):
        self.write("CHANGELOG.md", "# Journal\n\n## Unreleased\n")
        self.assertEqual(self.run_check().returncode, 0)

    def test_refuses_a_plugin_missing_from_the_catalogue(self):
        self.catalogue("un")
        self.assert_refused("plugins/deux : absent de marketplace.json")

    def test_refuses_a_declared_plugin_without_folder(self):
        self.catalogue("un", "deux", "trois")
        self.assert_refused("« trois » n'a pas de dossier")

    def test_refuses_another_source(self):
        plugins = [{"name": "un", "source": "./plugins/deux"}, {"name": "deux", "source": "./plugins/deux"}]
        self.write(".claude-plugin/marketplace.json", json.dumps({"plugins": plugins}))
        self.assert_refused("la source de « un »")

    def test_refuses_a_manifest_with_another_name(self):
        self.manifest("un", name="autre")
        self.assert_refused("plugin.json le nomme « autre »")

    def test_refuses_a_version_other_than_the_changelog(self):
        self.manifest("un", version="1.1.0")
        self.assert_refused("version 1.1.0, mais v1.2.0")

    def test_refuses_two_versions_before_the_first_release(self):
        self.write("CHANGELOG.md", "# Journal\n\n## Unreleased\n")
        self.manifest("un", version="1.1.0")
        self.assert_refused("n'ont pas la même version")

    def test_refuses_a_plugin_without_skill(self):
        (self.root / "plugins/un/skills/faire/SKILL.md").unlink()
        self.assert_refused("plugins/un : aucun skill")

    def test_refuses_a_skill_with_another_name(self):
        self.skill("un", name="autre")
        self.assert_refused("SKILL.md le nomme « autre »")

    def test_refuses_the_name_of_a_command_of_claude_code(self):
        self.skill("un", folder="resume", name="resume")
        self.assert_refused("plugins/un/skills/resume : « resume » est déjà une commande")

    def test_refuses_a_plugin_named_like_a_command(self):
        self.catalogue("un", "deux", "session")
        self.manifest("session")
        self.skill("session")
        self.assert_refused("plugins/session : « session » est déjà une commande")

    def test_refuses_a_skill_without_description(self):
        self.skill("un", description="")
        self.assert_refused("pas de description")


if __name__ == "__main__":
    unittest.main()
