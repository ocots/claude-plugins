# claude-plugins

Les plugins [Claude Code](https://code.claude.com/docs/en/plugins) de l'auteur, communs à ses cours et à ses travaux de recherche. Un plugin s'installe une fois et sert dans tous les dépôts.

| Plugin | Commande | Ce qu'elle fait |
|---|---|---|
| `work` | `/work:save` | écrit l'état du travail avant un `/clear`, et donne la commande pour reprendre |
| | `/work:pickup` | retrouve le suivi, le compare à l'état réel, dit où on en est, sans rien modifier |
| `audits` | `/audits:next` | mène le prochain audit et ouvre une PR en brouillon avec le rapport |
| | `/audits:board` | montre ce qui est fait, périmé, en cours |
| | `/audits:fix` | traite les points d'un audit, un par un, avec l'auteur |
| `pins` | `/pins:check` | montre les pièces partagées (sous-modules) en retard, et ce que chaque avancée changerait |
| | `/pins:bump` | avance une pièce, adapte le dépôt, vérifie, ouvre une PR en brouillon |
| | `/pins:release` | depuis une pièce : propose le numéro, ouvre la PR de version, puis dit quels dépôts sont en retard |
| | `/pins:report` | signale un défaut d'une pièce par une issue dans son dépôt |
| `issue` | `/issue:take` | prend une issue : lecture, plan, travail, PR en brouillon |
| | `/issue:land` | range une PR avant sa fusion |
| | `/issue:merge` | fusionne une PR, met `main` à jour, retire la worktree et la branche |

Les commandes se déclenchent aussi en le disant : « on coupe », « on reprend », « fais le prochain audit ».

## Installer

```bash
claude plugin marketplace add ocots/claude-plugins
claude plugin install work@ocots
claude plugin install audits@ocots
claude plugin install pins@ocots
claude plugin install issue@ocots
```

Mettre à jour, après une nouvelle version :

```bash
claude plugin marketplace update ocots
claude plugin update work@ocots
```

## Les audits

Un audit regarde **une question** (les preuves, les notations…) sur **une partie** du document (un chapitre, ou tout). Chaque question a son protocole, dans [`plugins/audits/protocols/`](plugins/audits/protocols).

| Protocole | Partie | Ce qu'il juge |
|---|---|---|
| `proofs` | chapitre | énoncés, hypothèses, preuves, calculs des exemples |
| `exercises` | chapitre, examen | les exercices refaits sans lire le corrigé, puis comparés |
| `bibliography` | chapitre | la source citée, ouverte, dit bien cela |
| `references` | document | le résultat vers lequel on renvoie dit ce qu'on lui fait dire |
| `notations` | document | un symbole, un sens ; un mot, une notion |
| `writing` | chapitre | le fil et les amorces, selon les règles d'écriture du dépôt |
| `slides` | chapitre | l'accord entre les transparents et le texte |
| `numerics` | chapitre | les résultats numériques : le script calcule ce que le texte dit, les valeurs se retrouvent, le résultat tient quand on raffine |

1. **Choisir** : un script prend d'abord ce qui n'a jamais été fait, puis ce dont le texte a changé depuis, puis ce dont le protocole a changé, puis le plus ancien.
2. **Auditer** : un agent sans connaissance du travail précédent suit le protocole et compte tout ce qu'il examine.
3. **Contredire** : un second agent essaie de réfuter les points sérieux. Seuls ceux qui résistent arrivent dans le rapport.
4. **Garder la trace** : une fiche par audit dans `.agents/audits/` du dépôt audité, avec la date, le commit, l'empreinte du texte et les points. Le tableau se calcule des fiches.

**Les règles d'abord.** Dans un cours qui a les [conventions](https://github.com/ocourses/conventions), un protocole nomme les règles qu'il juge. L'auditeur reçoit leur page, leur garantie et ce que `./build test` a trouvé : il laisse à la machine ce qu'elle a vérifié, et la fiche dit, règle par règle, qui l'a vérifiée. Si une règle change ensuite, `audits board` le signale sans périmer l'audit. Les preuves et les exercices se jugent sans règle, et un dépôt sans conventions s'audite de la même façon qu'avant.

Un audit ne corrige rien, et ne remplace pas la relecture de l'auteur : aucun point trouvé ne veut pas dire qu'il n'y a pas d'erreur.

Dans le dépôt audité, `audits.toml` dit quels audits s'y font, par priorité ; le premier `/audits:next` l'écrit. Les chapitres viennent de `content/structure.toml` ([doc-engine](https://github.com/ocots/doc-engine)). Le script y trouve aussi, pour les protocoles qui en ont besoin :

- **les activités** de `content/activities.toml` : la page, les modules du dépôt qu'elle charge, et le seul énoncé qu'elle fait travailler ;
- **les figures et les données d'un chapitre** : légendes, sources, `data/*.csv`, et les scripts de `code/` qui nomment ces fichiers ;
- **le site** : les textes, les figures, les activités, `render/`, et la version du moteur et des pièces de `render/`.

Une partie qui n'a rien pour un protocole ne lui est pas proposée : `exercises` demande un bloc `::: {#exo:…}` (ou `{#exr-…}`, de Quarto), et la partie revient dès qu'elle en a un. `audits board` nomme à la fin ce qui est « Sans objet ». Un texte qui n'est ni `.qmd` ni `.md` reste proposé.

Un audit est périmé quand l'un de ces morceaux change. `audits units` (le script `plugins/audits/bin/audits`) les montre tous. Un dépôt fait autrement nomme ses parties :

```toml
audits = ["proofs", "bibliography"]

[[unit]]
id = "section-2"
files = ["paper/section2.tex"]
```

**Changer un protocole** : son en-tête nomme les règles qu'il juge, une par une ou par famille (`rules = ["P3", "SL"]`). Augmenter sa `version` seulement si un audit déjà fait devait être refait. Puis l'essayer sur un texte où des erreurs ont été glissées (`tests/trials/`), quelques minutes : `python3 bin/trial proofs`.

## Ce qui va ici

Une procédure que l'auteur répète d'un dépôt à l'autre. Le reste a déjà sa place :

- une règle : dans [agent-rules](https://github.com/ocots/agent-rules) ou dans les conventions ; un skill la cite ;
- une vérification qu'une machine peut faire : dans [doc-engine](https://github.com/ocots/doc-engine) ;
- ce qui est propre à un seul dépôt : dans ce dépôt.

## Ajouter ou changer un plugin

Un plugin est un dossier de `plugins/`, avec son `.claude-plugin/plugin.json` et ses `skills/<nom>/SKILL.md`, et une entrée dans `.claude-plugin/marketplace.json`.

```bash
claude --plugin-dir plugins/work        # l'essayer sans l'installer
python3 bin/check                          # le catalogue, les noms, les versions
python3 -m unittest discover -s tests
claude plugin validate --strict .
```

**Tous les plugins ont le numéro de version du dépôt.** Claude Code ne met un plugin à jour que si son numéro change : la PR qui publie écrit `## vX.Y.Z — AAAA-MM-JJ` dans [`CHANGELOG.md`](CHANGELOG.md) et le même numéro dans chaque `plugin.json`. Sa fusion pose le tag et crée la version.

## Licence

[MIT](LICENSE).
