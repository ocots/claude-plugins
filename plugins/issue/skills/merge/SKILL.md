---
name: merge
description: Fusionne une PR, met la branche principale à jour en local et retire la worktree et la branche. À utiliser seulement quand l'auteur demande la fusion, par exemple « fusionne la PR 12 », « fusionne et nettoie », ou tape /issue:merge.
argument-hint: "[PR ou branche]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/tidy:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/tidy":*)
---

# Fusionner une PR, puis nettoyer

La PR : $ARGUMENTS (sinon, celle de la branche courante)

L'appel de ce skill est la demande de l'auteur pour **cette PR, et elle seule**. S'il n'est pas clair de quelle PR il s'agit, demander. Les règles du dépôt font foi : s'il réserve la fusion à une personne ou à un outil, s'arrêter.

## 1. Ranger

Si la PR est un brouillon, ou si l'un des points de `/issue:land` n'est pas fait, suivre ce skill d'abord. Ne pas refaire des vérifications déjà passées sur le dernier commit.

## 2. Regarder ce qui s'oppose à la fusion

```bash
gh pr view <PR> --json number,state,isDraft,mergeable,mergeStateStatus,reviewDecision,headRefName,headRefOid,baseRefName,statusCheckRollup
```

S'arrêter **sans rien fusionner**, et dire pourquoi à l'auteur, dans chacun de ces cas :

- un conflit (`mergeable` vaut `CONFLICTING`) ; `UNKNOWN` se redemande après quelques secondes ;
- un commentaire ou un fil de relecture sans réponse, ou une relecture qui demande des changements ;
- une vérification en échec ou encore en cours. Lire la raison que GitHub donne (journal, annotations du job), ne pas la supposer.

Ne jamais contourner une protection (`--admin`), même si `gh` le propose.

## 3. Fusionner

À la façon du dépôt : ses règles, sinon ce que montre l'historique de la branche principale (`--merge`, `--squash` ou `--rebase`). Seulement le commit vérifié :

```bash
gh pr merge <PR> --merge --match-head-commit <headRefOid>
```

Si `gh` refuse parce que la PR a reçu un nouveau commit, reprendre à l'étape 2. Contrôler ensuite que `state` vaut `MERGED` ; une fusion mise en file d'attente n'est pas faite, et le nettoyage attend.

## 4. Mettre à jour et nettoyer

Depuis le dossier principal (le premier de `git worktree list`), pas depuis la worktree à retirer :

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/tidy" <headRefName> <headRefOid>
```

Le script avance la branche principale et ses sous-modules, puis retire la worktree et la branche locale si rien ne s'y perd. Ce qu'il garde, il le dit : **ne pas le faire à sa place** avec d'autres commandes. S'il montre des fichiers ignorés par git, donner la liste à l'auteur, et n'ajouter `--delete-ignored` qu'après son accord.

La branche distante est souvent supprimée par GitHub. Sinon, la laisser et le dire.

## 5. Rendre

En quelques lignes : le commit de fusion, ce qui a été mis à jour et retiré, ce qui est gardé et pourquoi, ce qui reste (les issues que `land` a ouvertes, une version à publier). Mettre à jour la note « Point de reprise » de la mémoire, si elle cite cette PR.
