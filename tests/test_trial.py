"""Le score d'un essai (bin/trial), sans lancer Claude ; et la réponse de chaque essai."""

import importlib.machinery
import importlib.util
import re
import sys
import tomllib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("trial", str(HERE.parent / "bin/trial"))
trial = importlib.util.module_from_spec(importlib.util.spec_from_loader("trial", loader))
loader.exec_module(trial)

EXPECTED = {"planted": {"thm:a": "faux", "prop:b": "faux"}, "sound": {"def:c": "juste"}}


def point(where, level="blocking"):
    return {"where": where, "level": level, "title": "Titre"}


class Score(unittest.TestCase):
    def test_found_and_missed(self):
        found, missed, alarms, others = trial.score(EXPECTED, [point("thm:a, preuve")])
        self.assertEqual((found, missed, alarms, others), (["thm:a"], ["prop:b"], [], []))

    def test_a_point_may_name_two_places(self):
        self.assertEqual(trial.score(EXPECTED, [point("def:c, thm:a")])[0::2], (["thm:a"], []))

    def test_a_serious_point_on_a_sound_object_is_an_alarm_a_minor_one_is_not(self):
        self.assertEqual(len(trial.score(EXPECTED, [point("def:c")])[2]), 1)
        self.assertEqual(trial.score(EXPECTED, [point("def:c", "minor")])[2], [])

    def test_the_rest_is_to_look_at(self):
        self.assertEqual(len(trial.score(EXPECTED, [point("thm:autre"), point("introduction")])[3]), 2)


class Trials(unittest.TestCase):
    def test_every_expected_label_is_in_the_text(self):
        for folder in (HERE / "trials").iterdir():
            with self.subTest(folder.name):
                expected = tomllib.loads((folder / "expected.toml").read_text("utf-8"))
                text = "".join(f.read_text("utf-8") for f in (folder / "content").rglob("*.qmd"))
                labels = set(re.findall(r"\{#([a-z]+:[a-z0-9-]+)", text))
                self.assertLessEqual(expected["planted"].keys() | expected["sound"].keys(), labels)


if __name__ == "__main__":
    unittest.main()
