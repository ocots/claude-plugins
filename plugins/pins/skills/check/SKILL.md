---
name: check
description: Montre les pièces partagées (sous-modules) d'un dépôt en retard sur leur dernière version, et ce que chaque avancée changerait. À utiliser quand l'auteur dit « les pièces sont-elles à jour », « qu'est-ce qui est en retard » ou tape /pins:check.
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/pins:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/pins":*)
---

# Les pièces en retard

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/pins" list
```

Pour chaque pièce en retard, `pins notes <chemin>` donne le journal des versions à franchir. Répondre dans la langue de l'auteur (à défaut, celle du dépôt), avec un tableau : la pièce, de quelle version à quelle version, ce qui change **pour ce dépôt** en une phrase, et ce qu'il faudrait y modifier.

Lire les instructions du dépôt : s'il dit de rester sur une version majeure, s'y tenir et le rappeler. Une pièce épinglée hors d'une version est à signaler.

Ne rien modifier. Finir par l'ordre conseillé, et proposer `/pins:bump`.
