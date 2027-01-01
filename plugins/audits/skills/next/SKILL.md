---
name: next
description: Mène le prochain audit d'un cours ou d'un article (preuves, exercices, notations, renvois, bibliographie, rédaction, transparents), choisi dans le registre, et ouvre une PR en brouillon avec le rapport. À utiliser quand l'auteur dit « fais le prochain audit », « audite les preuves du chapitre 5 » ou tape /audits:next.
argument-hint: "[protocole] [unité]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/audits:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/audits":*)
---

# Mener un audit

L'auteur a demandé : $ARGUMENTS

Le script du registre est `"${CLAUDE_PLUGIN_ROOT}/bin/audits"`, noté `audits` plus bas. Un seul audit par demande, sauf si l'auteur en veut plusieurs. Le texte du document n'est pas modifié ; s'ajoutent la fiche et, à l'étape 5, les scripts de vérification.

## 1. Choisir

`git fetch`, puis :

- **l'auteur n'a rien précisé** : `audits next --json`. Prendre ce qu'il donne, sans le discuter ;
- **il a nommé un audit ou un chapitre** : trouver le protocole et l'unité dans `audits board --json` ;
- **pas d'`audits.toml`** : voir « La première fois ».

Dire en une ligne quel audit commence, et pourquoi lui.

## 2. Préparer

1. Lire les instructions du dépôt (`AGENTS.md`).
2. Créer une worktree neuve depuis la branche principale à jour, là où le dépôt range les siennes, sur la branche `audit/<protocole>-<unité>`. Récupérer les sous-modules dont les instructions ou les vérifications du dépôt ont besoin.
3. Si le dépôt a doc-engine, lancer ses vérifications dans cette worktree (`./build test`) avant d'écrire quoi que ce soit : l'auditeur en lira le résultat, qui ne vaut que pour un commit sans modification. Un échec n'arrête pas l'audit ; le dire dans la fiche.
   Si le dépôt garde des scripts de vérification (règles `VRF`, dossier `code/checks/`), lancer ceux qui portent sur l'unité : `./build checks <mot>`, ou chaque script dont le nom est une étiquette de l'unité. **Un script qui échoue est un point**, ou, si c'est le script qui est faux, à dire dans la fiche. Ne pas les donner à l'auditeur ni au contradicteur.
   Pour le protocole `numerics`, lancer aussi `./build data --check` dans la worktree (des minutes, Julia) : sa sortie est donnée à l'auditeur telle quelle. S'il ne peut pas tourner, ou échoue, l'audit continue et la fiche le dit dans « Non vérifié ».
4. Dans cette worktree, `audits start <protocole> <unité>` écrit la fiche et donne le protocole, le guide du rapport et les fichiers à lire ; `parts` dit, pour un fichier dont une partie seulement est auditée, laquelle (l'étiquette d'un énoncé, le nom d'une activité). Dans un dépôt qui a les conventions, `rules` donne les règles à juger, avec leur page, leur garantie et ce que la machine a trouvé ; `checks` dit ce que vaut ce résultat : `current`, `old`, `missing` ou `unknown`.

## 3. Auditer

Lancer l'agent `audits:auditor`, avec seulement les chemins donnés par `start` : le protocole, le guide, les fichiers (et leurs `parts`), les `rules` et `checks` tels quels s'il y en a, la sortie de `./build data --check` pour `numerics`, la racine de la worktree. Ne lui dire ni ce qu'on s'attend à trouver, ni ce que l'on sait du document : il doit juger par lui-même.

Un audit incomplet (des objets du texte absents du tableau, une règle sans constat) se complète avant de continuer : renvoyer l'auditeur sur ce qui manque.

## 4. Contredire

Lancer l'agent `audits:challenger` sur tous les points `blocking` et `important`, avec les fichiers. S'il n'y en a aucun, passer cette étape.

- **confirmé** : le point reste, au niveau corrigé s'il y a lieu ;
- **réfuté** : il va dans « Points écartés », avec la raison ;
- **indécis** : trancher en refaisant la vérification ; sinon, le mettre dans « Non vérifié ».

## 5. Garder les scripts

Seulement si le dépôt a un dossier de vérifications (`code/checks/`, règles `VRF`) : sinon, ne pas le créer, le dire dans la fiche.

1. Reprendre, des dossiers temporaires, le programme de chaque point **confirmé** et de chaque contrôle qui resservira. Jamais celui d'un point réfuté ni d'un essai sans suite.
2. Les écrire au propre selon les règles `VRF` du dépôt (lues dans ses règles communes) : un script par énoncé, nommé d'après son étiquette, en-tête, verdict et code de sortie. Un brouillon d'agent ne se garde pas tel quel.
3. Les lancer : ils passent. Un script qui existe déjà et que le texte contredit n'est pas réécrit pour qu'il passe : c'est un point.
4. Les committer seuls : `test(audit): <protocole>, <unité>`, avant la fiche.

## 6. Écrire la fiche

Selon le guide du rapport, avec une ligne par règle et la ligne « Scripts ». Puis `audits check <fiche>`, jusqu'à ce que tout aille bien.

## 7. Rendre

1. Lancer les vérifications que le dépôt demande avant un commit, puis committer la fiche seule : `docs(audit): <protocole>, <unité>`. Si un garde-fou refuse le commit, en chercher la cause, ne pas le contourner.
2. Pousser et ouvrir une **PR en brouillon**, sans la fusionner. Son texte : « En bref », la liste des points avec leur niveau, et ce qui n'a pas été vérifié. Sans dépôt distant, s'arrêter au commit et le dire.
3. Répondre à l'auteur en quelques lignes, dans sa langue (à défaut, celle du dépôt) : combien de points et de quel niveau, le plus important en une phrase, le lien. Nommer à part les points que la machine aurait pu trouver : ce sont des idées de vérification, à signaler au moteur s'il le veut. Puis proposer `/audits:fix`.

## La première fois

Dans la worktree de l'audit, `audits init` écrit `audits.toml`. Retirer les protocoles qui n'ont pas d'objet ici et exclure les pages qui ne sont pas du contenu, puis reprendre avec `audits next --worktree`. Le fichier part dans la même PR, dans un commit à part ; dire à l'auteur ce qui a été retiré.
