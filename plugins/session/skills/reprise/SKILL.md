---
name: reprise
description: Reprend un travail laissé par une séance précédente. Retrouve le suivi, le compare à l'état réel des dépôts, puis dit où on en est et quoi faire ensuite, sans rien modifier. À utiliser quand l'auteur tape /session:reprise, dit « on reprend », « reprends #123 » ou « où en était-on ».
argument-hint: "[issue, PR, fichier de suivi ou worktree]"
---

# Reprendre là où on s'était arrêté

But : dire à l'auteur où en est le travail, sans qu'il réexplique rien. C'est le pendant de `/session:coupe`.

Ce que l'auteur veut reprendre : $ARGUMENTS

**Ne rien modifier avant sa réponse** : ni fichier, ni branche, ni GitHub. Un `git fetch` est permis.

## 1. Retrouver le suivi

- **L'auteur a donné un repère** (issue, PR, fichier, worktree) : partir de lui.
- **Sinon**, regarder la note « Point de reprise » de la mémoire de l'agent, puis les worktrees (`git worktree list`), leurs fichiers de `.agents/runs/` et les PR ouvertes de l'auteur.
- **Plusieurs travaux sont possibles** : en donner la liste, une ligne chacun, le plus récent d'abord, et demander lequel. Ne pas choisir à sa place.
- **Aucun suivi** : le dire, et décrire ce que montrent les branches et les PR, sans inventer les décisions.

Le suivi est, dans l'ordre, le fichier de `.agents/runs/` de la branche, la description de la PR, ou un commentaire sur l'issue. Le lire en entier, avec les instructions du dépôt (`AGENTS.md`, et ce qu'il demande de lire).

## 2. Comparer à l'état réel

Le suivi décrit le jour où il a été écrit. Vérifier :

- la branche et la worktree : existent-elles, y a-t-il des fichiers non committés, des commits non poussés, un retard sur `main` ?
- la PR et l'issue : fusionnée, fermée, commentée depuis ? Une réponse de l'auteur sur GitHub compte comme une décision ;
- ce que le suivi dit « fait » : les commits sont-ils là ?
- la prochaine action : est-elle encore à faire ?

Des fichiers non committés sont peut-être le travail en cours de l'auteur : les signaler, ne pas y toucher.

## 3. Répondre à l'auteur

En quelques lignes, dans sa langue :

- **où on en est** : ce qui est fait, ce qui reste ;
- **ce qui a changé depuis le suivi**, ou ce qui le contredit ; rien : le dire ;
- **les questions qui attendent l'auteur**, chacune avec une recommandation ;
- **la prochaine action** proposée, une seule.

Puis s'arrêter et attendre son accord. Les pistes que le suivi a écartées ne se proposent pas à nouveau sans un fait nouveau.
