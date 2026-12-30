"""Les activités, les figures, les données et le site, comme unités du registre des audits.

Le plugin est copié dans un dossier temporaire, avec des protocoles d'essai qui les lisent."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins/audits"

PROTOCOL = """+++
version = 1
order = {order}
summary = "essai"
scope = "unit"
units = {units}
reads = {reads}
+++
"""

PROTOCOLS = {
    "essai-activites": (["activity"], ["text"]),
    "essai-figures": (["section"], ["figures"]),
    "essai-donnees": (["section"], ["data"]),
    "essai-site": (["site"], ["text"]),
}

FILES = {
    "content/structure.toml": """
[[section]]
id = "chap:un"
file = "un.qmd"
picture = "fig:carte"

[[section]]
id = "chap:deux"
file = "deux.qmd"

[[section]]
id = "chap:brouillon"
file = "brouillon.qmd"
status = "draft"
""",
    "content/un.qmd": """# Un

Le début, avec la @fig:courbe.

::: {#thm:a}
### Un théorème
Un énoncé.

:::: {variant="full"}
Un détail.
::::

La fin de l'énoncé.
:::

::: {#fig:courbe}
Une courbe.
:::

```markdown
::: {#fig:exemple}
Ceci montre la syntaxe.
:::
```
""",
    "content/deux.qmd": "# Deux\n\n::: {#def:b}\nUne définition.\n:::\n\n::: {#fig:autre}\nUne autre.\n:::\n",
    "content/brouillon.qmd": "::: {#def:c}\nPas encore.\n:::\n",
    "content/figures/courbe.tex": "\\addplot table {courbe.csv};\n% voir aussi data/autre.csv\n",
    "content/figures/courbe.ojs": 'FileAttachment("generated/data/courbe.csv")\n',
    "content/figures/autre.tex": "\\addplot table {autre.csv};\n",
    "content/figures/carte.tex": "\\draw (0,0);\n",
    "data/courbe.csv": "x,y\n0,1\n",
    "data/autre.csv": "x,y\n0,2\n",
    "code/experiments/courbe.jl": '# écrit data/courbe.csv\n',
    "code/experiments/autre.jl": '# écrit data/autre.csv\n',
    "content/activities.toml": """
[[activity]]
name = "tracer"
about = "thm:a"
title.fr = "Tracer"

[[activity]]
name = "lire"
about = "def:b"
title.fr = "Lire"

[[activity]]
name = "regarder"
about = "fig:autre"
title.fr = "Regarder"

[[activity]]
name = "plus-tard"
about = "def:c"
title.fr = "Plus tard"
""",
    "render/_quarto.yml": "project: site\n",
    "render/activites/activites.css": "p {}\n",
    "render/activites/tracer.html": """<link rel="stylesheet" href="activites.css">
<script type="module" src="commun.js"></script>
<script type="module" src="tracer.js"></script>
<script src="https://example.org/ailleurs.js"></script>
""",
    "render/activites/tracer.js": """// Un commentaire : import { x } from './disparu.js';
import {
  modele,
} from './modele.js';
import { bouton } from '../kit/js/bouton.js';
""",
    "render/activites/modele.js": "import './tracer.js';\nexport const modele = 1;\n",
    "render/activites/commun.js": "export const commun = 1;\n",
    "render/activites/lire.html": """<script type="module">
  import { commun } from './commun.js';
  import { Q } from './questions.js';
</script>
""",
    "render/activites/questions.js": "export const Q = [];\n",
    "render/activites/regarder.html": "<p>Regarder.</p>\n",
    "render/activites/plus-tard.html": "<p>Plus tard.</p>\n",
    "audits.toml": f"audits = {json.dumps(list(PROTOCOLS))}\n",
    ".gitmodules": '[submodule "render/kit"]\n\tpath = render/kit\n\turl = https://github.com/ocourses/site-kit\n'
                   '[submodule "tools"]\n\tpath = tools\n\turl = https://github.com/ocots/doc-engine\n'
                   '[submodule "rules"]\n\tpath = rules\n\turl = https://github.com/ocots/agent-rules\n',
}
ACTIVITIES = ["activity:tracer", "activity:lire", "activity:regarder"]


class Units(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Deux dépôts préparés une fois : rien d'audité, puis tout audité. Chaque test en copie un."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.base = Path(folder.name).resolve()
        cls.script = cls.base / "plugin/bin/audits"
        shutil.copytree(PLUGIN / "bin", cls.script.parent)
        (cls.base / "plugin/protocols").mkdir()
        for order, (name, (units, reads)) in enumerate(PROTOCOLS.items(), 1):
            text = PROTOCOL.format(order=order, units=json.dumps(units), reads=json.dumps(reads))
            (cls.base / f"plugin/protocols/{name}.md").write_text(text, "utf-8")
        maker = cls()
        maker.root = cls.base / "neuf"
        maker.root.mkdir()
        maker.git("init", "-q", "-b", "main")
        maker.git("config", "user.name", "Essai")
        maker.git("config", "user.email", "essai@example.org")
        for path, text in FILES.items():
            maker.write(path, text)
        maker.git("add", "-A")
        for path in ("render/kit", "tools", "rules"):
            maker.pin(path, "1")
        maker.commit()
        shutil.copytree(maker.root, cls.base / "audité")
        maker.root = cls.base / "audité"
        for line in json.loads(maker.run_audits("board", "--json")):
            maker.run_audits("start", line["audit"], line["unit"], "--date", "2026-01-01")
        maker.git("add", "-A", ".agents")
        maker.commit()
        maker.assertEqual(maker.stale(), [])

    def setUp(self):
        self.use("neuf")

    def use(self, name):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "cours"
        shutil.copytree(self.base / name, self.root)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, "utf-8")

    def replace(self, path, old, new):
        text = (self.root / path).read_text("utf-8")
        self.assertIn(old, text)
        self.write(path, text.replace(old, new))
        self.git("add", path)

    def pin(self, path, digit):
        """Un sous-module à ce commit, sans le récupérer."""
        self.git("update-index", "--add", "--cacheinfo", f"160000,{digit * 40},{path}")

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True)

    def commit(self):
        self.git("commit", "-qm", "essai", "--allow-empty")

    def run_audits(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, self.script, *args], cwd=self.root, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def units(self, *args):
        return {u["id"]: u for u in json.loads(self.run_audits("units", "--json", *args))}

    def stale(self):
        """Les audits que le dernier commit périme."""
        board = json.loads(self.run_audits("board", "--json"))
        return sorted(f"{l['audit']} {l['unit']}" for l in board if l["state"] != "done")

    def assertStale(self, *expected):
        self.commit()
        self.assertEqual(self.stale(), sorted(expected))

    # ce que sont les unités

    def test_the_activities_of_published_statements_and_the_site_are_units(self):
        self.assertEqual(list(self.units()), ["chap:un", "chap:deux", *ACTIVITIES, "site"])

    def test_what_an_activity_counts(self):
        self.assertEqual(self.units()["activity:tracer"]["text"], [
            "content/activities.toml#tracer",
            "render/activites/tracer.html",
            "render/activites/commun.js",
            "render/activites/tracer.js",
            "render/activites/modele.js",
            "content/un.qmd#thm:a",
        ])

    def test_an_activity_about_a_figure_counts_its_drawing_and_data(self):
        self.assertEqual(self.units()["activity:regarder"]["text"][-3:],
                         ["content/deux.qmd#fig:autre", "content/figures/autre.tex", "data/autre.csv"])

    def test_what_the_figures_of_a_chapter_count(self):
        unit = self.units()["chap:un"]
        self.assertEqual(unit["figures"], [
            "content/un.qmd#fig:courbe", "content/figures/courbe.tex", "content/figures/courbe.ojs",
            "data/courbe.csv", "content/figures/carte.tex",
        ])
        self.assertEqual(unit["data"], ["data/courbe.csv", "code/experiments/courbe.jl"])

    def test_a_picture_may_be_an_image(self):
        self.replace("content/structure.toml", "fig:carte", "figures/carte.png")
        (self.root / "content/figures/carte.png").write_bytes(b"\x89PNG\xff\xfe")
        self.git("add", "-A", "content")
        self.commit()
        self.assertEqual(self.units()["chap:un"]["figures"][-1], "content/figures/carte.png")
        self.run_audits("start", "essai-figures", "chap:un")

    def test_the_site_counts_its_pages_and_the_pieces_that_make_its_look(self):
        text = self.units()["site"]["text"]
        for piece in ("content/un.qmd", "content/figures/autre.tex", "data/courbe.csv", "content/activities.toml",
                      "render/_quarto.yml", "render/activites/activites.css", "render/kit", "tools"):
            self.assertIn(piece, text)
        self.assertNotIn("rules", text)
        self.assertNotIn("content/brouillon.qmd", text)

    def test_units_reads_well(self):
        out = self.run_audits("units")
        self.assertIn("activity:lire (activity)\n  text", out)
        self.assertIn("render/activites/questions.js", out)

    def test_exclude(self):
        self.write("audits.toml", 'audits = ["essai-activites"]\nexclude = ["activity:lire", "site"]\n')
        self.git("add", "audits.toml")
        self.commit()
        self.assertEqual(list(self.units()), ["chap:un", "chap:deux", "activity:tracer", "activity:regarder"])

    # ce qui périme un audit

    def test_a_module_of_one_activity(self):
        self.use("audité")
        self.replace("render/activites/modele.js", "modele = 1", "modele = 2")
        self.assertStale("essai-activites activity:tracer", "essai-site site")

    def test_a_shared_module(self):
        self.use("audité")
        self.replace("render/activites/commun.js", "commun = 1", "commun = 2")
        self.assertStale("essai-activites activity:tracer", "essai-activites activity:lire", "essai-site site")

    def test_the_entry_of_an_activity(self):
        self.use("audité")
        self.replace("content/activities.toml", '"Lire"', '"Lire bien"')
        self.assertStale("essai-activites activity:lire", "essai-site site")

    def test_the_statement_an_activity_is_about(self):
        self.use("audité")
        self.replace("content/un.qmd", "La fin de l'énoncé.", "Une autre fin.")
        self.assertStale("essai-activites activity:tracer", "essai-site site")

    def test_the_rest_of_the_chapter(self):
        self.use("audité")
        self.replace("content/un.qmd", "Le début", "Un autre début")
        self.assertStale("essai-site site")

    def test_the_data_of_a_figure(self):
        self.use("audité")
        self.replace("data/courbe.csv", "0,1", "0,3")
        self.assertStale("essai-donnees chap:un", "essai-figures chap:un", "essai-site site")

    def test_the_script_that_writes_the_data(self):
        self.use("audité")
        self.replace("code/experiments/courbe.jl", "écrit", "écrit bien")
        self.assertStale("essai-donnees chap:un")

    def test_a_piece_that_makes_the_look(self):
        self.use("audité")
        self.pin("render/kit", "2")
        self.assertStale("essai-site site")
        self.pin("rules", "2")
        self.assertStale("essai-site site")

    def test_the_look_of_the_activities(self):
        self.use("audité")
        self.replace("render/activites/activites.css", "p {}", "p { color: red }")
        self.assertStale("essai-site site")

    # lancer l'audit

    def test_start_names_the_part_to_read(self):
        out = json.loads(self.run_audits("start", "essai-activites", "activity:tracer"))
        self.assertEqual(out["branch"], "audit/essai-activites-tracer")
        self.assertIn(str(self.root / "content/un.qmd"), out["files"])
        self.assertEqual(out["parts"], {
            str(self.root / "content/activities.toml"): ["tracer"],
            str(self.root / "content/un.qmd"): ["thm:a"],
        })

    def test_start_gives_only_files_to_read(self):
        out = json.loads(self.run_audits("start", "essai-site"))
        self.assertTrue(all(Path(f).is_file() for f in out["files"]), out["files"])
        self.assertEqual(out["parts"], {})

    # ce qui est refusé

    def refuses(self, message):
        self.git("add", "-A", "content", "render/activites", "data")
        self.commit()
        self.assertIn(message, self.run_audits("units", code=2))

    def test_refuses_a_missing_page(self):
        (self.root / "render/activites/lire.html").unlink()
        self.refuses("render/activites/lire.html n'existe pas")

    def test_refuses_a_missing_module(self):
        (self.root / "render/activites/modele.js").unlink()
        self.refuses("render/activites/tracer.js charge render/activites/modele.js, qui n'existe pas")

    def test_refuses_an_unknown_statement(self):
        self.replace("content/activities.toml", "def:b", "def:nulle-part")
        self.refuses("activité « lire » : aucun chapitre n'a l'énoncé def:nulle-part")

    def test_refuses_missing_data(self):
        (self.root / "data/autre.csv").unlink()
        self.refuses("content/figures/autre.tex lit data/autre.csv, qui n'existe pas")

    def test_refuses_a_block_never_closed(self):
        self.write("content/deux.qmd", "::: {#def:b}\nUne définition.\n")
        self.refuses("content/deux.qmd : le bloc def:b n'est pas fermé")

    # un dépôt qui n'a rien de tout cela

    def test_a_repository_without_any_of_this(self):
        for path in ("content/activities.toml", "render", "data", "code", "content/figures", ".gitmodules"):
            self.git("rm", "-rqf", "--cached", path)
            target = self.root / path
            shutil.rmtree(target) if target.is_dir() else target.unlink()
        self.git("rm", "-qf", "--cached", "tools", "rules")
        self.write("content/un.qmd", "Du texte.\n")
        self.write("content/deux.qmd", "Du texte.\n")
        self.replace("content/structure.toml", 'picture = "fig:carte"', "")
        self.git("add", "-A")
        self.commit()
        self.assertEqual(list(self.units()), ["chap:un", "chap:deux"])
        self.assertEqual(json.loads(self.run_audits("board", "--json")), [])


class OldRecords(unittest.TestCase):
    """Les empreintes déjà écrites sont encore reconnues."""

    def test_the_fingerprint_of_whole_files_has_not_changed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "-q", root], check=True)
            (root / "content").mkdir()
            (root / "content/structure.toml").write_text('[[section]]\nid = "chap:un"\nfile = "un.qmd"\n', "utf-8")
            (root / "content/un.qmd").write_text("Un  énoncé.\n\nSa preuve.\n", "utf-8")
            (root / "audits.toml").write_text('audits = ["proofs"]\n', "utf-8")
            for args in (["add", "-A"], ["-c", "user.name=E", "-c", "user.email=e@example.org", "commit", "-qm", "e"]):
                subprocess.run(["git", "-C", root, *args], check=True)
            out = subprocess.run([sys.executable, PLUGIN / "bin/audits", "start", "proofs"], cwd=root,
                                 check=True, capture_output=True, text=True).stdout
            record = Path(json.loads(out)["record"]).read_text("utf-8")
        self.assertEqual(re.search(r'fingerprint = "(\w+)"', record)[1], "dfa557969dadbbba")


if __name__ == "__main__":
    unittest.main()
