"""tidy, lancé comme par le skill /issue:merge, sur de vrais dépôts locaux : aucun réseau."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TIDY = Path(__file__).resolve().parent.parent / "plugins/issue/bin/tidy"
ENV = os.environ | {
    "GIT_CONFIG_COUNT": "3",
    "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always",
    "GIT_CONFIG_KEY_1": "user.name", "GIT_CONFIG_VALUE_1": "Essai",
    "GIT_CONFIG_KEY_2": "user.email", "GIT_CONFIG_VALUE_2": "essai@example.org",
}


def git(folder, *args):
    run = subprocess.run(["git", "-C", folder, *args], check=True, capture_output=True, text=True, env=ENV)
    return run.stdout.strip()


def commit(folder, name, text="x\n"):
    (folder / name).write_text(text, "utf-8")
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", f"change {name}")
    return git(folder, "rev-parse", "HEAD")


class Tidy(unittest.TestCase):
    """Un distant nu, le dossier principal, la worktree d'une PR fusionnée, et une autre."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name).resolve()
        piece = base / "piece"
        piece.mkdir()
        git(piece, "init", "-q", "-b", "main")
        commit(piece, "a.txt")
        origin, self.main = base / "origin.git", base / "main"
        git(base, "init", "-q", "--bare", "-b", "main", str(origin))
        git(base, "clone", "-q", str(origin), str(self.main))
        git(self.main, "switch", "-qc", "main")
        git(self.main, "submodule", "add", "-q", str(piece), "libs/piece")
        commit(self.main, ".gitignore", "out/\n__pycache__/\n*.secret\nperso/\n")
        git(self.main, "push", "-qu", "origin", "main")
        git(self.main, "remote", "set-head", "origin", "main")
        self.tree, self.other = base / "sujet", base / "autre"
        git(self.main, "worktree", "add", "-q", str(self.tree), "-b", "feat/sujet")
        git(self.main, "worktree", "add", "-q", str(self.other), "-b", "feat/autre")
        git(self.tree, "submodule", "update", "--init", "-q")
        self.head = commit(self.tree, "sujet.txt")
        git(self.tree, "push", "-qu", "origin", "feat/sujet")
        self.merge(origin, base / "github")

    def merge(self, origin, clone):
        """Ce que GitHub fait : un squash sur main, puis la branche distante supprimée."""
        git(self.main, "clone", "-q", str(origin), str(clone))
        git(clone, "merge", "-q", "--squash", "origin/feat/sujet")
        git(clone, "commit", "-qm", "feat: le sujet (#1)")
        git(clone, "push", "-q", "origin", "main")
        git(clone, "push", "-q", "origin", "--delete", "feat/sujet")
        self.merged = git(clone, "rev-parse", "HEAD")

    def tidy(self, *options, code=0, cwd=None, commit=None, env=ENV):
        run = subprocess.run([sys.executable, TIDY, "feat/sujet", commit or self.head, *options],
                             cwd=cwd or self.main, capture_output=True, text=True, env=env, encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def branches(self):
        return git(self.main, "branch", "--format=%(refname:short)").splitlines()

    def assert_kept(self, output, reason):
        self.assertIn(reason, output)
        self.assertTrue((self.tree / "sujet.txt").exists())
        self.assertIn("feat/sujet", self.branches())

    def test_tout_est_range(self):
        (self.tree / "out").mkdir()
        (self.tree / "out/page.html").write_text("x", "utf-8")
        self.tidy()
        self.assertEqual(git(self.main, "rev-parse", "HEAD"), self.merged)
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.branches(), ["feat/autre", "main"])
        self.assertTrue((self.other / ".gitignore").exists())

    def test_une_seconde_fois_rien_a_faire(self):
        self.tidy()
        self.assertIn("rien à retirer", self.tidy())

    def test_un_fichier_non_committe(self):
        for name in ("sujet.txt", "nouveau.txt"):
            with self.subTest(name):
                before = (self.tree / name).read_text("utf-8") if (self.tree / name).exists() else None
                (self.tree / name).write_text("en cours", "utf-8")
                self.assert_kept(self.tidy(code=1), name)
                # main avance quand même : les deux étapes sont indépendantes
                self.assertEqual(git(self.main, "rev-parse", "HEAD"), self.merged)
                if before is None:
                    (self.tree / name).unlink()
                else:
                    (self.tree / name).write_text(before, "utf-8")

    def test_un_commit_qui_n_est_pas_dans_la_pr(self):
        commit(self.tree, "suite.txt")
        self.assert_kept(self.tidy(code=1), "ne sont pas dans la PR fusionnée")

    def test_un_commit_inconnu(self):
        self.assert_kept(self.tidy(code=1, commit="0" * 39 + "1"), "gardé")

    def test_un_sous_module_modifie(self):
        (self.tree / "libs/piece/a.txt").write_text("en cours", "utf-8")
        self.assert_kept(self.tidy(code=1), "libs/piece")

    def test_un_sous_module_avec_un_commit_ou_un_stash(self):
        sub = self.tree / "libs/piece"
        start = git(sub, "rev-parse", "HEAD")
        git(sub, "switch", "-qc", "essai")
        commit(sub, "b.txt")
        git(sub, "checkout", "-q", start)
        self.assert_kept(self.tidy(code=1), "commits non poussés")
        git(sub, "branch", "-D", "essai")
        (sub / "a.txt").write_text("en cours", "utf-8")
        git(sub, "stash")
        self.assert_kept(self.tidy(code=1), "git stash")

    def test_un_fichier_ignore_que_rien_ne_refait(self):
        (self.tree / "cle.secret").write_text("x", "utf-8")
        (self.tree / "perso").mkdir()
        (self.tree / "perso/notes.txt").write_text("x", "utf-8")
        output = self.tidy(code=1)
        self.assert_kept(output, "cle.secret")
        self.assertIn("perso/", output)
        self.tidy("--delete-ignored")
        self.assertFalse(self.tree.exists())

    def test_delete_ignored_ne_force_pas_le_reste(self):
        (self.tree / "nouveau.txt").write_text("en cours", "utf-8")
        self.assert_kept(self.tidy("--delete-ignored", code=1), "nouveau.txt")

    def recreated(self, name):
        """Un faux git : un autre programme écrit `name` dans le dossier pendant sa suppression,
        et git, qui a déjà oublié la worktree, échoue sur un dossier qui n'est pas vide."""
        fake = self.main.parent / "bin/git"
        fake.parent.mkdir(exist_ok=True)
        fake.write_text(f"""#!/bin/sh
"{shutil.which('git')}" "$@" || exit $?
case "$*" in *"worktree remove"*)
  mkdir -p "{self.tree}"; echo x > "{self.tree}/{name}"; echo "Directory not empty" >&2; exit 255;;
esac
""", "utf-8")
        fake.chmod(0o755)
        return ENV | {"PATH": f"{fake.parent}:{ENV['PATH']}"}

    def test_le_finder_recree_son_fichier_pendant_la_suppression(self):
        self.tidy(env=self.recreated(".DS_Store"))
        self.assertFalse(self.tree.exists())
        self.assertNotIn("feat/sujet", self.branches())

    def test_un_autre_fichier_ecrit_pendant_la_suppression(self):
        output = self.tidy(code=1, env=self.recreated("notes.txt"))
        self.assertIn("notes.txt", output)
        self.assertTrue((self.tree / "notes.txt").exists())
        self.assertIn("feat/sujet", self.branches())

    def test_une_worktree_verrouillee(self):
        git(self.main, "worktree", "lock", str(self.tree))
        self.assert_kept(self.tidy(code=1), "verrouillée")

    def test_depuis_la_worktree_a_retirer(self):
        self.assert_kept(self.tidy(code=1, cwd=self.tree), str(self.main))

    def test_le_dossier_principal_en_cours_de_travail(self):
        before = git(self.main, "rev-parse", "HEAD")
        (self.main / ".gitignore").write_text("en cours", "utf-8")
        self.assertIn("modifications en cours", self.tidy(code=1))
        self.assertEqual(git(self.main, "rev-parse", "HEAD"), before)
        self.assertEqual((self.main / ".gitignore").read_text("utf-8"), "en cours")
        self.assertFalse(self.tree.exists())  # elle, n'a rien à perdre

    def test_le_dossier_principal_sur_une_autre_branche(self):
        git(self.main, "switch", "-qc", "essai")
        self.assertIn("est sur essai", self.tidy(code=1))
        self.assertEqual(git(self.main, "branch", "--show-current"), "essai")

    def test_main_a_diverge(self):
        commit(self.main, "local.txt")
        before = git(self.main, "rev-parse", "HEAD")
        self.tidy(code=1)
        self.assertEqual(git(self.main, "rev-parse", "HEAD"), before)

    def test_la_branche_dans_le_dossier_principal(self):
        git(self.main, "worktree", "remove", "--force", str(self.tree))
        git(self.main, "switch", "-q", "feat/sujet")
        self.assertIn("dossier principal", self.tidy(code=1))
        self.assertIn("feat/sujet", self.branches())


if __name__ == "__main__":
    unittest.main()
