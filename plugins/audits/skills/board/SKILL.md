---
name: board
description: Montre où en sont les audits d'un cours ou d'un article. Ce qui est fait, périmé, en cours, et le prochain. À utiliser quand l'auteur dit « où en sont les audits », « qu'est-ce qui reste à auditer » ou tape /audits:board.
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/audits:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/audits":*)
---

# Où en sont les audits

`git fetch`, puis lancer :

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/audits" board
```

Montrer le tableau à l'auteur, regroupé s'il est long, et finir par trois choses : le prochain audit, **celui de la ligne « Prochain »** et aucun autre, les points ouverts s'il y en a, les PR d'audit en attente. Redire les lignes « Règles changées », « Règles non comparées » et « Sans objet » si elles y sont. Une règle qui a changé ne périme pas l'audit : c'est à l'auteur de voir s'il veut le refaire.

Ne rien modifier. Sans `audits.toml`, dire que le premier `/audits:next` mettra le registre en place.
