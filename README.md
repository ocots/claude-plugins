# claude-plugins

Les plugins [Claude Code](https://code.claude.com/docs/en/plugins) de l'auteur, communs à ses cours et à ses travaux de recherche. Un plugin s'installe une fois et sert dans tous les dépôts.

| Plugin | Commande | Ce qu'elle fait |
|---|---|---|
| `session` | `/session:coupe` | écrit l'état du travail avant un `/clear`, et donne la commande pour reprendre |
| | `/session:reprise` | retrouve le suivi, le compare à l'état réel, dit où on en est, sans rien modifier |

Les commandes se déclenchent aussi en le disant : « on coupe », « on reprend ».

## Installer

```bash
claude plugin marketplace add ocots/claude-plugins
claude plugin install session@ocots
```

Mettre à jour, après une nouvelle version :

```bash
claude plugin marketplace update ocots
claude plugin update session@ocots
```

## Ce qui va ici

Une procédure que l'auteur répète d'un dépôt à l'autre. Le reste a déjà sa place :

- une règle : dans [agent-rules](https://github.com/ocots/agent-rules) ou dans les conventions ; un skill la cite ;
- une vérification qu'une machine peut faire : dans [doc-engine](https://github.com/ocots/doc-engine) ;
- ce qui est propre à un seul dépôt : dans ce dépôt.

## Ajouter ou changer un plugin

Un plugin est un dossier de `plugins/`, avec son `.claude-plugin/plugin.json` et ses `skills/<nom>/SKILL.md`, et une entrée dans `.claude-plugin/marketplace.json`.

```bash
claude --plugin-dir plugins/session        # l'essayer sans l'installer
python3 bin/check                          # le catalogue, les noms, les versions
python3 -m unittest discover -s tests
claude plugin validate --strict .
```

**Tous les plugins ont le numéro de version du dépôt.** Claude Code ne met un plugin à jour que si son numéro change : la PR qui publie écrit `## vX.Y.Z — AAAA-MM-JJ` dans [`CHANGELOG.md`](CHANGELOG.md) et le même numéro dans chaque `plugin.json`. Sa fusion pose le tag et crée la version.

## Licence

[MIT](LICENSE).
