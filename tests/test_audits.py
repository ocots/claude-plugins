"""Le registre des audits, lancé comme par l'auteur, dans un petit dépôt git écrit ici."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AUDITS = Path(__file__).resolve().parent.parent / "plugins/audits/bin/audits"

STRUCTURE = """
[[section]]
id = "chap:un"
file = "un.qmd"
slides = "un.slides.qmd"
status = "published"

[[part]]
id = "part:suite"
file = "suite.qmd"
status = "published"

  [[part.section]]
  id = "chap:deux"
  file = "deux.qmd"
  status = "published"

  [[part.section]]
  id = "chap:trois"
  file = "trois.qmd"
  status = "draft"

[[supplement]]
id = "chap:annexe"
file = "annexe.qmd"
"""

EXERCISE = "::: {#exo:a}\nCalculer.\n:::\n"

FINDING = """
[[finding]]
id = {id}
level = "{level}"
where = "thm:a"
title = "Faux"
state = "{state}"
"""


class Audits(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Essai")
        self.git("config", "user.email", "essai@example.org")
        self.write("content/structure.toml", STRUCTURE)
        for name in ("un", "un.slides", "suite", "deux", "trois", "annexe"):
            self.write(f"content/{name}.qmd", f"Le texte de {name}.\n")
        self.write("audits.toml", 'audits = ["proofs"]\n')
        self.commit()

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, "utf-8")

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "essai", "--allow-empty")

    def run_audits(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, AUDITS, *args], cwd=self.root, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def board(self):
        return {l["unit"]: l for l in json.loads(self.run_audits("board", "--json"))}

    def next(self):
        return json.loads(self.run_audits("next", "--json"))["unit"]

    def audit(self, unit, date="2026-01-01", findings=""):
        """Une fiche complète pour cette unité."""
        out = json.loads(self.run_audits("start", "proofs", unit, "--date", date))
        file = Path(out["record"])
        text = file.read_text("utf-8").replace('model = ""', 'model = "essai"')
        text = text.replace("checked = 0\n", f"checked = 3\n{findings}")
        ids = re.findall(r"^id = (\d+)", findings, re.MULTILINE)
        text = text.replace("À COMPLÉTER", "\n".join(f"### {i}. Faux" for i in ids) or "Aucun.")
        file.write_text(text, "utf-8")
        return str(file)

    # le choix

    def test_the_units_are_the_published_chapters(self):
        self.assertEqual(list(self.board()), ["chap:un", "chap:deux", "chap:annexe"])

    def test_never_done_comes_first_in_the_order_of_the_document(self):
        self.audit("chap:un")
        self.commit()
        self.assertEqual(self.next(), "chap:deux")

    def test_then_the_text_changed_since_even_if_more_recent(self):
        for unit, date in (("chap:un", "2026-01-01"), ("chap:deux", "2026-01-02"), ("chap:annexe", "2026-01-03")):
            self.audit(unit, date)
        self.commit()
        self.assertEqual(self.next(), "chap:un")
        self.write("content/annexe.qmd", "Un autre texte.\n")
        self.commit()
        self.assertEqual(self.board()["chap:annexe"]["state"], "text")
        self.assertEqual(self.next(), "chap:annexe")

    def test_then_the_protocol_changed_since(self):
        for unit in ("chap:un", "chap:deux"):
            self.audit(unit)
        old = Path(self.audit("chap:annexe", "2026-01-03"))
        old.write_text(re.sub(r"protocol = \d+", "protocol = 0", old.read_text("utf-8")), "utf-8")
        self.commit()
        self.assertEqual(self.board()["chap:annexe"]["state"], "protocol")
        self.assertEqual(self.next(), "chap:annexe")

    def test_the_last_record_counts(self):
        self.audit("chap:un", "2026-01-01")
        self.write("content/un.qmd", "Réécrit.\n")
        self.audit("chap:un", "2026-02-01")
        self.commit()
        self.assertEqual(self.board()["chap:un"]["state"], "done")
        self.assertEqual(self.board()["chap:un"]["date"], "2026-02-01")

    def test_two_audits_the_same_day_have_two_records(self):
        first, second = self.audit("chap:un"), self.audit("chap:un")
        self.assertNotEqual(first, second)

    def test_a_new_line_break_is_not_a_change(self):
        self.audit("chap:un")
        self.write("content/un.qmd", "Le texte\nde un.\n")
        self.commit()
        self.assertEqual(self.board()["chap:un"]["state"], "done")

    def test_the_slides_do_not_change_the_audit_of_the_proofs(self):
        self.audit("chap:un")
        self.write("content/un.slides.qmd", "Autres.\n")
        self.commit()
        self.assertEqual(self.board()["chap:un"]["state"], "done")

    def test_an_audit_on_a_branch_is_running(self):
        self.git("switch", "-qc", "audit/proofs-un")
        self.audit("chap:un")
        self.commit()
        self.git("switch", "-q", "main")
        self.assertEqual(self.board()["chap:un"]["branch"], "audit/proofs-un")
        self.assertEqual(self.next(), "chap:deux")

    def test_a_merged_branch_is_not_running(self):
        self.git("switch", "-qc", "audit/proofs-un")
        self.audit("chap:un")
        self.commit()
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--squash", "audit/proofs-un")
        self.commit()
        line = self.board()["chap:un"]
        self.assertEqual((line["branch"], line["state"]), (None, "done"))

    def test_it_reads_the_main_branch_not_the_folder(self):
        self.audit("chap:un")
        self.assertEqual(self.board()["chap:un"]["state"], "never")
        self.assertIn("chap:deux", self.run_audits("next", "--worktree"))

    def test_the_board_names_the_next_audit(self):
        self.audit("chap:un")
        self.commit()
        self.assertIn("Prochain : proofs chap:deux (jamais fait)", self.run_audits("board"))

    # les réglages

    def test_exclude_and_added_units(self):
        self.write("notes/libre.md", "Un texte.\n")
        self.write("audits.toml", 'audits = ["proofs"]\nexclude = ["chap:un"]\n[[unit]]\nid = "libre"\nfiles = ["notes/libre.md"]\n')
        self.commit()
        self.assertEqual(list(self.board()), ["chap:deux", "chap:annexe", "libre"])

    def test_init_lists_every_protocol_and_is_readable(self):
        (self.root / "audits.toml").unlink()
        self.run_audits("init")
        self.commit()
        self.assertIn("proofs", self.run_audits("board"))
        self.assertIn("existe déjà", self.run_audits("init", code=2))

    def test_refuses_an_unknown_protocol(self):
        self.write("audits.toml", 'audits = ["prooofs"]\n')
        self.commit()
        self.assertIn("« prooofs » inconnu", self.run_audits("board", code=2))

    def test_refuses_without_settings(self):
        (self.root / "audits.toml").unlink()
        self.commit()
        self.assertIn("audits init", self.run_audits("next", code=2))

    def test_refuses_a_missing_source(self):
        (self.root / "content/deux.qmd").unlink()
        self.audit("chap:un")
        self.commit()
        self.assertIn("content/deux.qmd n'existe pas", self.run_audits("start", "proofs", "chap:deux", code=2))

    def test_start_asks_for_the_unit(self):
        self.assertIn("quelle unité ? chap:un", self.run_audits("start", "proofs", code=2))

    # sans objet : une unité qui n'a rien pour un protocole

    def exercises(self, **files):
        """Les preuves et les exercices, avec ces textes."""
        self.write("audits.toml", 'audits = ["proofs", "exercises"]\n')
        for name, text in files.items():
            self.write(f"content/{name}.qmd", text)
        self.commit()

    def units_of(self, audit):
        return [l["unit"] for l in json.loads(self.run_audits("board", "--json")) if l["audit"] == audit]

    def test_a_unit_without_exercise_is_not_offered_for_exercises(self):
        self.exercises(deux=EXERCISE)
        self.assertEqual(self.units_of("exercises"), ["chap:deux"])
        self.assertEqual(self.units_of("proofs"), ["chap:un", "chap:deux", "chap:annexe"])
        self.assertIn("quelle unité ? chap:deux", self.run_audits("start", "exercises", "chap:un", code=2))

    def test_it_comes_back_with_its_first_exercise(self):
        self.exercises(deux=EXERCISE)
        self.write("content/annexe.qmd", "::: {#exr-b}\nCalculer.\n:::\n")
        self.commit()
        self.assertEqual(self.units_of("exercises"), ["chap:deux", "chap:annexe"])

    def test_an_exercise_quoted_in_code_does_not_count(self):
        self.exercises(un=f"````markdown\n{EXERCISE}````\n", deux=EXERCISE)
        self.assertEqual(self.units_of("exercises"), ["chap:deux"])

    def test_a_text_the_script_cannot_read_stays_offered(self):
        self.write("notes/examen.tex", "\\begin{exercise}\\end{exercise}\n")
        self.write("audits.toml", 'audits = ["exercises"]\n[[unit]]\nid = "examen"\nfiles = ["notes/examen.tex"]\n')
        self.commit()
        self.assertEqual(self.units_of("exercises"), ["examen"])

    def test_the_board_names_what_has_nothing_to_examine(self):
        self.exercises(deux=EXERCISE)
        out = self.run_audits("board")
        self.assertIn("Sans objet : exercises chap:un, exercises chap:annexe", out)
        self.assertIn("4 à faire sur 4", out)

    def test_nothing_to_examine_at_all(self):
        self.write("audits.toml", 'audits = ["exercises"]\n')
        self.commit()
        self.assertIn("Sans objet : exercises chap:un", self.run_audits("board"))
        self.assertIn("aucun audit n'a d'objet", self.run_audits("next", code=2))

    def test_numerics_is_offered_for_a_chapter_with_data_only(self):
        self.write("content/un.qmd", "::: {#fig:courbe}\nUne courbe.\n:::\n")
        self.write("content/figures/courbe.tex", "\\addplot table {courbe.csv};\n")
        self.write("data/courbe.csv", "x,y\n0,1\n")
        self.write("code/experiments/courbe.jl", "# écrit data/courbe.csv\n")
        self.write("audits.toml", 'audits = ["numerics"]\n')
        self.commit()
        self.assertEqual(self.units_of("numerics"), ["chap:un"])
        self.assertIn("data/courbe.csv", self.run_audits("start", "numerics", "chap:un"))

    # les fiches

    def test_check_accepts_a_complete_record(self):
        self.audit("chap:un", findings=FINDING.format(id=1, level="blocking", state="open"))
        self.assertIn("1 fiche(s) : tout va bien", self.run_audits("check"))

    def test_check_refuses_a_record_just_started(self):
        self.run_audits("start", "proofs", "chap:un")
        out = self.run_audits("check", code=1)
        for problem in ("model manque", "checked vaut 0", "À COMPLÉTER"):
            self.assertIn(problem, out)

    def test_check_refuses_bad_words_and_numbers(self):
        bad = FINDING.format(id=2, level="grave", state="ouvert")
        out_of = self.audit("chap:un", findings=bad)
        out = self.run_audits("check", out_of, code=1)
        for problem in ("level est", "state est", "se numérotent"):
            self.assertIn(problem, out)

    def test_check_refuses_a_point_without_text(self):
        file = Path(self.audit("chap:un", findings=FINDING.format(id=1, level="minor", state="open")))
        file.write_text(file.read_text("utf-8").replace("### 1. Faux", ""), "utf-8")
        self.assertIn("le texte (### 1. …) []", self.run_audits("check", code=1))

    def test_set_changes_one_point_only(self):
        two = FINDING.format(id=1, level="minor", state="open") + FINDING.format(id=2, level="minor", state="open")
        record = self.audit("chap:un", findings=two)
        self.run_audits("set", record, "2", "rejected")
        self.assertEqual(re.findall(r'state = "(\w+)"', Path(record).read_text("utf-8")), ["open", "rejected"])
        self.assertIn("pas de point 3", self.run_audits("set", record, "3", "fixed", code=2))
        self.commit()
        self.assertEqual(self.board()["chap:un"]["open"], 1)

    def test_seal_covers_the_corrected_text(self):
        record = self.audit("chap:un", findings=FINDING.format(id=1, level="minor", state="open"))
        self.write("content/un.qmd", "Corrigé.\n")
        self.assertIn("encore ouverts : [1]", self.run_audits("seal", record, code=2))
        self.run_audits("set", record, "1", "fixed")
        self.run_audits("seal", record)
        self.run_audits("seal", record)
        self.run_audits("check")
        self.commit()
        self.assertEqual(self.board()["chap:un"]["state"], "done")
        self.write("content/un.qmd", "Encore autre chose.\n")
        self.commit()
        self.assertEqual(self.board()["chap:un"]["state"], "text")


class Protocols(unittest.TestCase):
    """Chaque protocole a l'en-tête que le script attend."""

    def test_headers(self):
        import tomllib

        folder = AUDITS.parent.parent / "protocols"
        orders = []
        for file in folder.glob("*.md"):
            with self.subTest(file.name):
                head = tomllib.loads(file.read_text("utf-8").split("+++\n")[1])
                self.assertIn(head["scope"], ("unit", "document"))
                self.assertLessEqual(set(head["reads"]), {"text", "slides", "figures", "data"})
                self.assertIsInstance(head["version"], int)
                self.assertTrue(head["units"] and head["summary"])
                orders.append(head["order"])
        self.assertEqual(len(orders), len(set(orders)))


if __name__ == "__main__":
    unittest.main()
