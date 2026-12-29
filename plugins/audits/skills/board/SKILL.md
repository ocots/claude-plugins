---
name: board
description: Montre où en sont les audits d'un cours ou d'un article. Ce qui est fait, périmé, en cours, et le prochain. À utiliser quand l'auteur dit « où en sont les audits », « qu'est-ce qui reste à auditer » ou tape /audits:board.
---

# Où en sont les audits

`git fetch`, puis lancer :

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/audits" board
```

Montrer le tableau à l'auteur, regroupé s'il est long, et finir par trois choses : le prochain audit et pourquoi lui, les points ouverts s'il y en a, les PR d'audit en attente.

Ne rien modifier. Sans `audits.toml`, dire que le premier `/audits:next` mettra le registre en place.
