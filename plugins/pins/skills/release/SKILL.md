---
name: release
description: Publie une version d'une pièce partagée, depuis son dépôt. Propose le numéro avec sa raison, ouvre la PR de version, puis dit quels dépôts sont en retard. À utiliser quand l'auteur dit « publie une version », « sors la version du moteur » ou tape /pins:release.
argument-hint: "[dossier de la pièce] [version]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/pins:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/pins":*)
---

# Publier une version

À publier : $ARGUMENTS (sinon, la pièce du dossier courant)

Le script est `"${CLAUDE_PLUGIN_ROOT}/bin/pins"`, noté `pins` plus bas ; il se lance dans le dépôt de la pièce. Les règles sont celles du dépôt et de `shared-pieces.md` (agent-rules), *Versions*. **Personne ne pose de tag à la main** : la fusion de la PR publie, et c'est l'auteur qui fusionne.

## 1. Voir ce qui attend

`git fetch --tags`, puis `pins unreleased` : la section « Unreleased », les numéros possibles, et ce qui a été fusionné depuis la dernière version. S'arrêter et le dire si :

- **rien n'attend** ;
- **la version précédente n'a pas de tag** : sa publication a échoué ou n'est pas finie. Lire le journal du workflow ;
- **une PR de version est déjà ouverte** : la reprendre, ne pas en ouvrir une seconde.

Comparer les deux listes. Un changement fusionné que le journal ne dit pas, et qui compte pour un dépôt qui se sert de la pièce, s'ajoute au journal dans la même PR, d'après la PR d'origine.

## 2. Choisir le numéro

D'après le contenu, pas d'après les titres des sections : ce qu'un dépôt doit changer, ce que le lecteur verra, le reste. Tant que la pièce est en `v0`, regarder comment ses versions précédentes ont compté.

Le numéro demandé par l'auteur l'emporte ; s'il ne va pas avec le contenu, le dire. Une version **majeure** qu'il n'a pas demandée : lui poser la question avant la PR, avec ce que chaque dépôt devrait changer.

## 3. Ouvrir la PR

1. Une worktree neuve depuis la branche principale à jour. Le nom de la branche, du commit et de la PR : ceux de la version précédente (`git log`).
2. `pins release <version>` donne à la section son numéro et sa date.
3. Le numéro est peut-être écrit ailleurs (un manifeste, un paquet) : regarder les instructions du dépôt, et les fichiers que la PR de version précédente a changés.
4. Toutes les vérifications du dépôt, puis un seul commit, et la PR. Elle dit le numéro et sa raison, ce qui change pour un dépôt qui s'en sert, et que la fusion publie. Rien d'autre que la version n'y entre. Ne pas y nommer un dépôt privé.

Répondre à l'auteur : le numéro, pourquoi lui, le lien. S'arrêter là.

## 4. Après la fusion

Quand l'auteur a fusionné, ou s'il rappelle cette commande à ce moment-là :

1. Attendre la fin du workflow de publication, puis contrôler que le tag et la version existent (`gh release view <version>`). Sinon, lire son journal et dire ce qui a échoué.
2. `pins users` : les dépôts qui épinglent la pièce, et leur retard. Le montrer à l'auteur avec, pour chacun, ce que la version lui demande de changer. Un dépôt qui appelle la pièce autrement que par un sous-module (`uses:`) n'y est pas.
3. Proposer `/pins:bump` là où c'est utile. Ne pas avancer la pièce sans son accord.
