# Instructions pour les agents

Langue de ce dépôt : français.

Les règles communes aux dépôts de l'auteur sont dans `rules/RULES.md` (sous-module agent-rules) : les lire d'abord. Propre à ce dépôt :

- **Un plugin ne connaît aucun cours ni aucun article.** Ce qu'il doit savoir d'un dépôt, il le lit dans son `AGENTS.md`.
- **Les plugins et les commandes ont un nom anglais, qui n'est pas déjà une commande de Claude Code** (`bin/reserved.txt`, à compléter quand il en ajoute) ; la description d'un skill garde les mots que l'auteur dit en français (« on coupe »).
- **Un skill cite les règles, il ne les recopie pas.**
- **La description d'un skill est lue à chaque séance** : elle dit ce qu'il fait et quand l'utiliser, en peu de mots.
- **Aucune donnée personnelle** : ce dépôt est public. Les exemples sont inventés.
- Avant chaque push : `python3 bin/check`, `python3 -m unittest discover -s tests` et `claude plugin validate --strict .`.
