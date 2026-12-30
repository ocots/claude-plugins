---
name: bump
description: Avance une pièce partagée (sous-module) à une version publiée, adapte le dépôt, vérifie, et ouvre une PR. À utiliser quand l'auteur dit « avance le moteur », « mets les pièces à jour » ou tape /pins:bump.
argument-hint: "[chemin ou nom de la pièce] [version]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/pins:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/pins":*)
---

# Avancer une pièce

À avancer : $ARGUMENTS

Le script est `"${CLAUDE_PLUGIN_ROOT}/bin/pins"`, noté `pins` plus bas. **Une pièce par PR**, sauf si le journal dit que deux pièces avancent ensemble. Sans précision de l'auteur, `pins list`, puis commencer par la pièce dont les autres dépendent ; faire les autres seulement s'il les a demandées.

## 1. Savoir ce qui change

`pins notes <chemin> [version]`, en entier. Relever ce que le dépôt doit changer, ce qui se verra, et ce qui permet de retirer un contournement : chercher dans le dépôt les notes qui citent la pièce.

Une version **majeure**, ou un changement que le lecteur verra : dire à l'auteur ce qui l'attend avant de commencer, sauf s'il a demandé cette version-là. Les instructions du dépôt passent avant : certaines imposent de rester sur une majeure.

## 2. Avancer

1. Une worktree neuve depuis la branche principale à jour, là où le dépôt range les siennes, sur la branche `chore/<pièce>-<version>`.
2. **Avant de changer quoi que ce soit**, construire et garder les sorties : sans elles, on ne saura pas ce que la version a changé.
3. Mettre le sous-module sur le tag, jamais sur une branche :

   ```bash
   git submodule update --init <chemin>
   git -C <chemin> fetch --tags
   git -C <chemin> checkout <version>
   git -C <chemin> submodule update --init --recursive
   git add <chemin>
   ```

   Un `git submodule update` lancé à la racine avant ce `git add` remettrait l'ancienne version.
4. Un premier commit avec le pointeur seul : `chore(deps): <pièce> <version>`. Les adaptations viennent dans des commits à part. Ne jamais modifier le sous-module lui-même : un défaut se signale dans son dépôt.

## 3. Vérifier

Toutes les vérifications du dépôt, puis la construction complète. Comparer avec les sorties d'avant : le texte des PDF et des pages est-il le même ? Chaque différence s'explique par le journal, ou se dit à l'auteur. Regarder les pages quand le rendu change.

Une vérification échoue à cause de la nouvelle version : ne pas la contourner. Dire ce qui échoue, et s'il vaut mieux attendre une correction de la pièce.

## 4. Rendre

Pousser et ouvrir la PR en brouillon : les versions franchies avec un lien, ce qui change pour ce dépôt, ce qui a été vérifié et ce qui ne l'a pas été. L'auteur fusionne.
