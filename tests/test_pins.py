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


CHANGELOG = """# Journal

La section « Unreleased » reçoit les changements.

## Unreleased

### Ajouté

- Une commande.

---

## v1.2.3 — 2026-01-01

- Le début.
"""


class Release(unittest.TestCase):
    """Publier une version : la pièce a un dépôt distant (local, ici), où sont ses tags."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.root = self.base / "piece"
        git(self.base, "init", "-q", "--bare", "-b", "main", "distant.git")
        git(self.base, "init", "-q", "-b", "main", "piece")
        git(self.root, "remote", "add", "origin", str(self.base / "distant.git"))
        self.write(CHANGELOG.replace("- Une commande.", ""))
        git(self.root, "tag", "v1.2.3")
        self.write(CHANGELOG)
        git(self.root, "push", "-q", "--tags", "origin", "main")

    def write(self, text):
        (self.root / "CHANGELOG.md").write_text(text, "utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "--allow-empty", "-qm", "feat: une commande")
        git(self.root, "push", "-q", "origin", "main")

    def run_pins(self, *args, code=0, env=None):
        run = subprocess.run([sys.executable, PINS, *args], cwd=self.root, capture_output=True, text=True,
                             env=ENV | (env or {}), encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def changelog(self):
        return (self.root / "CHANGELOG.md").read_text("utf-8")

    def test_what_waits_for_a_version(self):
        out = json.loads(self.run_pins("unreleased", "--json"))
        self.assertEqual(out["latest"], "v1.2.3")
        self.assertEqual(out["next"], {"major": "v2.0.0", "minor": "v1.3.0", "patch": "v1.2.4"})
        self.assertEqual(out["notes"], "### Ajouté\n\n- Une commande.")
        self.assertEqual([c.split(" ", 1)[1] for c in out["merged"]], ["feat: une commande"])

    def test_it_reads_the_main_branch_not_the_folder(self):
        (self.root / "CHANGELOG.md").write_text("# Journal\n", "utf-8")
        self.assertIn("- Une commande.", self.run_pins("unreleased"))

    def test_nothing_waits(self):
        self.write(CHANGELOG.replace("### Ajouté\n\n- Une commande.\n\n", ""))
        out = self.run_pins("unreleased")
        self.assertIn("rien sous « Unreleased »", out)
        self.assertIn("feat: une commande", out)  # fusionné sans être dans le journal

    def test_a_version_written_but_not_tagged(self):
        self.write(CHANGELOG.replace("## Unreleased", "## v1.3.0 — 2026-02-01"))
        self.assertIn("v1.3.0 est dans le journal, sans tag", self.run_pins("unreleased", code=2))

    def test_the_section_takes_the_number_and_the_date(self):
        self.run_pins("release", "v1.3.0", "--date", "2026-02-01")
        self.assertEqual(self.changelog(), CHANGELOG.replace("## Unreleased", "## v1.3.0 — 2026-02-01"))

    def test_a_french_journal(self):
        self.write(CHANGELOG.replace("## Unreleased", "## Non publié"))
        self.run_pins("release", "v1.3.0", "--date", "2026-02-01")
        self.assertIn("## v1.3.0 — 2026-02-01\n\n### Ajouté", self.changelog())

    def test_a_number_that_does_not_follow(self):
        for version in ("v1.2.3", "v1.4.0", "v1.2.5", "v3.0.0", "1.3.0"):
            with self.subTest(version):
                self.assertIn("v2.0.0, v1.3.0 ou v1.2.4", self.run_pins("release", version, code=2))
        self.assertEqual(self.changelog(), CHANGELOG)

    def test_an_empty_section_is_not_released(self):
        self.write(CHANGELOG.replace("### Ajouté\n\n- Une commande.\n\n", ""))
        self.assertIn("rien sous « Unreleased »", self.run_pins("release", "v1.2.4", code=2))

    def test_without_changelog(self):
        (self.root / "CHANGELOG.md").unlink()
        self.assertIn("CHANGELOG.md", self.run_pins("release", "v1.3.0", code=2))

    def test_the_first_version_has_any_number(self):
        git(self.root, "tag", "-d", "v1.2.3")
        git(self.root, "push", "-q", "origin", ":refs/tags/v1.2.3")
        self.write(CHANGELOG.split("\n---")[0] + "\n")
        self.run_pins("release", "v0.1.0", "--date", "2026-02-01")
        self.assertIn("## v0.1.0 — 2026-02-01", self.changelog())

    # qui s'en sert

    def github(self, repos, organizations=()):
        """Un faux gh : les dépôts de chaque compte et leurs sous-modules."""
        answers = self.base / "answers.json"
        answers.write_text(json.dumps({"repos": repos, "organizations": organizations}), "utf-8")
        fake = self.base / "bin/gh"
        fake.parent.mkdir(exist_ok=True)
        fake.write_text(f"""#!{sys.executable}
import json, sys
known = json.load(open({str(answers)!r}))
owner = next((a[6:] for a in sys.argv if a.startswith("owner=")), None)
if owner is None:
    print("\\n".join(["moi", *known["organizations"]]))
elif owner not in known["repos"]:
    sys.exit("gh: Could not resolve to a RepositoryOwner")
else:
    for name, modules in known["repos"][owner].items():
        print(json.dumps({{"nameWithOwner": f"{{owner}}/{{name}}", "submodules": {{"nodes": [
            dict(zip(("path", "gitUrl", "subprojectCommitOid"), m)) for m in modules]}}}}))
""", "utf-8")
        fake.chmod(0o755)
        return {"PATH": f"{fake.parent}{os.pathsep}{ENV['PATH']}"}

    def users(self, *args, **options):
        """La pièce est « atelier/outil » ; ses versions viennent du dépôt distant local."""
        url = f"url.{self.base / 'distant.git'}.insteadOf"
        env = {"GIT_CONFIG_COUNT": "4", "GIT_CONFIG_KEY_3": url,
               "GIT_CONFIG_VALUE_3": "https://github.com/atelier/outil"}
        commit = git(self.root, "rev-parse", "v1.2.3")
        git(self.root, "tag", "v1.3.0", "main")
        git(self.root, "push", "-q", "--tags", "origin")
        last = git(self.root, "rev-parse", "v1.3.0")
        fake = self.github({
            "moi": {"ancien": [["libs/outil", "https://github.com/atelier/outil", commit]],
                    "autre": [["libs/x", "https://github.com/atelier/outillage", commit]],
                    "sans": []},
            "atelier": {"neuf": [["outil", "git@github.com:Atelier/outil.git", last]]},
        }, ["atelier"])
        return self.run_pins("users", *args, env=env | fake, **options)

    def test_the_repositories_that_use_it(self):
        found = json.loads(self.users("atelier/outil", "--json"))
        self.assertEqual([(u["repository"], u["path"], u["pinned"], u["state"]) for u in found],
                         [("moi/ancien", "libs/outil", "v1.2.3", "en retard"),
                          ("atelier/neuf", "outil", "v1.3.0", "à jour")])

    def test_only_some_accounts(self):
        out = self.users("atelier/outil", "--owner", "atelier")
        self.assertIn("atelier/neuf", out)
        self.assertNotIn("moi/ancien", out)

    def test_an_account_that_does_not_exist(self):
        self.assertIn("Could not resolve", self.users("atelier/outil", "--owner", "personne", code=2))

    def test_a_remote_that_is_not_on_github(self):
        self.assertIn("donner le dépôt", self.run_pins("users", code=2))


if __name__ == "__main__":
    unittest.main()
