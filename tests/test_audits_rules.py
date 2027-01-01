"""Les audits partent des règles (conventions/regles.json) et de ce que la machine a vérifié
(out/internal/checks.json), quand le dépôt les a.

tests/contract/ a un exemple de chaque fichier, copié de la pièce qui l'écrit :
regles.json de ocourses/conventions, checks.json de ocots/doc-engine.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDITS = HERE.parent / "plugins/audits/bin/audits"
ENV = os.environ | {
    "GIT_CONFIG_COUNT": "3",
    "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always",
    "GIT_CONFIG_KEY_1": "user.name", "GIT_CONFIG_VALUE_1": "Essai",
    "GIT_CONFIG_KEY_2": "user.email", "GIT_CONFIG_VALUE_2": "essai@example.org",
}
STRUCTURE = '[[section]]\nid = "chap:un"\nfile = "un.qmd"\n\n[[section]]\nid = "chap:deux"\nfile = "deux.qmd"\n'
PAGE = "# Le polycopié\n\n### P2 — Deux boîtes\n\nPas enchaînées.\n\n### P3 — Une amorce\n\n{amorce}\n\n#### Détail\n\n{detail}\n\n### P4 — Un usage\n\nLa suite s'en sert.\n"


class Rules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.root, self.pages = self.base / "cours", self.base / "conventions"
        for repo in (self.root, self.pages):
            repo.mkdir()
            self.git(repo, "init", "-q", "-b", "main")
        self.conventions()
        self.write("content/structure.toml", STRUCTURE)
        self.write("content/un.qmd", "Le premier.\n")
        self.write("content/deux.qmd", "Le second.\n")
        self.write("audits.toml", 'audits = ["writing"]\n')
        self.write(".gitignore", "out/\n")
        self.commit()

    def git(self, repo, *args):
        run = subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True, env=ENV)
        return run.stdout.strip()

    def write(self, path, text, repo=None):
        file = (repo or self.root) / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, "utf-8")

    def commit(self, repo=None):
        self.git(repo or self.root, "add", "-A")
        self.git(repo or self.root, "commit", "-qm", "essai", "--allow-empty")

    def conventions(self, amorce="Une raison.", detail="Un détail."):
        """Une version des conventions."""
        self.write("regles.json", (HERE / "contract/regles.json").read_text("utf-8"), self.pages)
        self.write("poly.md", PAGE.format(amorce=amorce, detail=detail), self.pages)
        self.commit(self.pages)

    def pin(self):
        """Épingle la dernière version des conventions."""
        if (self.root / "conventions").exists():
            self.git(self.root / "conventions", "pull", "-q", "origin", "main")
        else:
            self.git(self.root, "submodule", "add", "-q", str(self.pages), "conventions")
        self.commit()

    def checks(self, **changes):
        """Le résultat de ./build test, au commit du jour."""
        data = json.loads((HERE / "contract/checks.json").read_text("utf-8"))
        data["commit"] = self.git(self.root, "rev-parse", "HEAD")
        for check in data["checks"]:
            for found in check["findings"] + check.get("ignored", []):
                found["file"] = "content/un.qmd"
        self.write("out/internal/checks.json", json.dumps(data | changes))

    def audits(self, *args, code=0):
        run = subprocess.run([sys.executable, AUDITS, *args], cwd=self.root, capture_output=True, text=True,
                             encoding="utf-8", env=ENV)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def start(self, unit="chap:un", protocol="writing"):
        return json.loads(self.audits("start", protocol, unit, "--date", "2026-01-01"))

    def rules(self, *args):
        return {r["id"]: r for r in self.start(*args)["rules"]}

    def finish(self, record, state="judged"):
        """Remplit la fiche, chaque règle avec ce constat."""
        text = Path(record).read_text("utf-8").replace('model = ""', 'model = "essai"')
        text = text.replace("checked = 0", "checked = 3").replace("À COMPLÉTER", "Aucun.")
        Path(record).write_text(re.sub(r'^(\w+) = ""$', rf'\1 = "{state}"', text, flags=re.MULTILINE), "utf-8")

    # un dépôt sans conventions

    def test_without_conventions_nothing_changes(self):
        out = self.start()
        self.assertEqual(set(out), {"record", "branch", "protocol", "report", "files", "parts"})
        self.assertNotIn("[rules]", Path(out["record"]).read_text("utf-8"))
        self.finish(out["record"])
        self.audits("check")
        self.commit()
        self.assertNotIn("Règles", self.audits("board"))

    def test_old_conventions_without_the_list(self):
        (self.pages / "regles.json").unlink()
        self.commit(self.pages)
        self.pin()
        self.assertNotIn("rules", self.start())

    def test_conventions_that_are_not_fetched(self):
        self.pin()
        self.git(self.root, "submodule", "deinit", "-q", "-f", "conventions")
        self.assertIn("git submodule update --init conventions",
                      self.audits("start", "writing", "chap:un", code=2))
        self.assertFalse((self.root / ".agents").exists())

    # les règles du protocole

    def test_the_rules_with_their_page_and_guarantee(self):
        self.pin()
        rules = self.rules()
        self.assertIn("P3", rules)
        self.assertEqual(rules["P2"]["guarantee"], ["signalée"])
        self.assertEqual(rules["P3"]["guarantee"], [])
        self.assertEqual(rules["P3"]["page"],
                         f"{self.root}/conventions/poly.md#p3--une-phrase-damorce-motivée-avant-chaque-boîte")

    def test_a_family_has_all_its_rules_and_only_them(self):
        self.pin()
        self.write("audits.toml", 'audits = ["slides"]\n')
        self.write("content/structure.toml", STRUCTURE.replace('"un.qmd"', '"un.qmd"\nslides = "un.slides.qmd"'))
        self.write("content/un.slides.qmd", "Un transparent.\n")
        found = self.rules("chap:un", "slides")
        self.assertEqual(set(found), {f"SL{n}" for n in range(1, 17)})

    def test_a_rule_for_latex_only_in_latex(self):
        self.pin()
        self.write("notes/a.tex", "Un texte.\n")
        self.write("audits.toml", 'audits = ["writing"]\n[[unit]]\nid = "notes"\nfiles = ["notes/a.tex"]\n')
        self.assertIn("P8", self.rules("notes"))
        self.assertNotIn("P8", self.rules("chap:un"))

    def test_proofs_are_judged_without_rules(self):
        self.pin()
        self.write("audits.toml", 'audits = ["proofs"]\n')
        self.assertNotIn("rules", self.start("chap:un", "proofs"))

    def test_an_unknown_format_is_refused(self):
        self.write("regles.json", '{"format": 2, "regles": {}}', self.pages)
        self.commit(self.pages)
        self.pin()
        self.assertIn("format 2", self.audits("start", "writing", "chap:un", code=2))

    # ce que la machine a vérifié

    def test_the_results_of_the_day(self):
        self.pin()
        self.checks()
        out = self.start()
        self.assertEqual(out["checks"]["state"], "current")
        rules = {r["id"]: r for r in out["rules"]}
        check = rules["P2"]["checks"][0]
        self.assertEqual((check["name"], check["status"], len(check["findings"])), ("boxes-in-a-row", "ran", 1))
        self.assertEqual(rules["P5"]["checks"][0]["ignored"][0]["reason"], "quatre remarques indépendantes")
        self.assertEqual(rules["P3"]["checks"], [])

    def test_only_what_concerns_the_unit(self):
        self.pin()
        self.checks()
        self.assertEqual(self.rules("chap:deux")["P2"]["checks"][0]["findings"], [])

    def test_results_of_another_text_are_said_old(self):
        self.pin()
        self.checks(modified=True)
        self.assertEqual(self.start()["checks"]["state"], "old")
        self.checks()
        self.commit()
        self.assertEqual(self.start()["checks"]["state"], "old")

    def test_no_result_or_a_format_it_cannot_read(self):
        self.pin()
        self.assertEqual(self.start()["checks"]["state"], "missing")
        self.checks(format=2)
        out = self.start()
        self.assertEqual(out["checks"]["state"], "unknown")
        self.assertEqual(out["rules"][0]["checks"], [])

    def test_a_result_that_cannot_be_read(self):
        self.pin()
        self.write("out/internal/checks.json", "{")
        self.assertIn("audits :", self.audits("start", "writing", "chap:un", code=2))

    # la fiche

    def test_one_line_per_rule_to_fill(self):
        self.pin()
        out = self.start()
        head = tomllib.loads(Path(out["record"]).read_text("utf-8").split("+++\n")[1])
        self.assertEqual(list(head["rules"]), [r["id"] for r in out["rules"]])
        self.assertEqual(head["conventions"], self.git(self.root / "conventions", "rev-parse", "HEAD"))
        self.assertIn("règle P3 : dire machine, judged, unverified", self.audits("check", code=1))
        self.finish(out["record"])
        self.audits("check")
        self.finish(self.start()["record"], "vue")
        self.assertIn("règle P3", self.audits("check", code=1))

    def test_a_point_the_machine_could_find(self):
        self.pin()
        record = Path(self.start()["record"])
        self.finish(record)
        point = '\n[[finding]]\nid = 1\nlevel = "minor"\nwhere = "a"\ntitle = "T"\nmachine = {}\nstate = "open"\n+++\n\n'
        text = record.read_text("utf-8").replace("Aucun.", "### 1. T")
        record.write_text(text.replace("\n+++\n\n", point.format("true"), 1), "utf-8")
        self.audits("check")
        self.audits("set", str(record), "1", "fixed")
        record.write_text(text.replace("\n+++\n\n", point.format('"oui"'), 1), "utf-8")
        self.assertIn("point 1 : machine est true ou false", self.audits("check", code=1))

    # une règle a changé depuis

    def audited(self):
        self.pin()
        self.finish(self.start()["record"])
        self.commit()

    def line(self):
        return next(l for l in json.loads(self.audits("board", "--json")) if l["unit"] == "chap:un")

    def test_a_changed_rule_is_shown_and_the_audit_stays_done(self):
        self.audited()
        self.assertEqual((self.line()["state"], self.line()["rules-changed"]), ("done", []))
        self.assertNotIn("Règles", self.audits("board"))
        self.conventions(amorce="Une raison, et une question.")
        self.pin()
        self.assertEqual((self.line()["state"], self.line()["rules-changed"]), ("done", ["P3"]))
        self.assertIn("Règles changées depuis l'audit : writing chap:un (P3)", self.audits("board"))

    def test_the_subsections_of_a_rule_are_part_of_it(self):
        self.audited()
        self.conventions(detail="Un autre détail.")
        self.pin()
        self.assertEqual(self.line()["rules-changed"], ["P3"])

    def test_a_new_line_break_in_a_rule_is_not_a_change(self):
        self.audited()
        self.conventions(amorce="Une\nraison.")
        self.pin()
        self.assertEqual(self.line()["rules-changed"], [])

    def test_conventions_absent_from_this_clone_are_said(self):
        self.audited()
        self.conventions(amorce="Une raison, et une question.")
        self.pin()
        self.git(self.root, "submodule", "deinit", "-q", "-f", "conventions")
        self.assertIsNone(self.line()["rules-changed"])
        self.assertIn("Règles non comparées", self.audits("board"))


class Contract(unittest.TestCase):
    def test_every_rule_of_a_protocol_exists(self):
        known = json.loads((HERE / "contract/regles.json").read_text("utf-8"))["regles"]
        families = {re.sub(r"\d+$", "", name) for name in known}
        for file in (AUDITS.parent.parent / "protocols").glob("*.md"):
            head = tomllib.loads(file.read_text("utf-8").split("+++\n")[1])
            with self.subTest(file.name):
                self.assertLessEqual(set(head.get("rules", [])), known.keys() | families)


if __name__ == "__main__":
    unittest.main()
