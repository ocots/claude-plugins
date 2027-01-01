---
name: fix
description: Traite les points ouverts d'un audit avec l'auteur, un par un, puis met la fiche à jour. À utiliser quand l'auteur dit « traite l'audit », « corrige les points de l'audit » ou tape /audits:fix.
argument-hint: "[fiche, PR ou unité]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/audits:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/audits":*)
---

# Traiter un audit

L'audit à traiter : $ARGUMENTS

Le script du registre est `"${CLAUDE_PLUGIN_ROOT}/bin/audits"`, noté `audits` plus bas.

## 1. Retrouver l'audit

La fiche est dans `.agents/audits/`, souvent sur la branche `audit/…` d'une PR en brouillon : travailler dans sa worktree. Si l'auteur n'a rien précisé et qu'il y en a plusieurs, donner la liste et demander.

Le texte a pu changer depuis : relire chaque point sur la source du jour. Un point déjà réglé se note, sans autre changement.

## 2. Décider avec l'auteur

Présenter les points du plus grave au moins grave : ce qui est écrit, ce qui ne va pas, le texte proposé. **Le fond ne change pas sans son accord.** Il répond pour chacun :

- **corriger** ;
- **rejeter** : écrire sa raison sous le point, dans la fiche. Le prochain audit la lira ;
- **reporter** : ouvrir une issue s'il le demande.

S'il a dit d'avance de tout corriger, le faire, sauf un point qui change un énoncé, une définition ou une notation : celui-là se demande toujours.

## 3. Corriger

Un point, ou quelques points liés, par commit. Suivre les règles d'écriture du dépôt. Chercher ce que la correction touche ailleurs : les autres chapitres, les transparents, les exercices, les traductions.

Après chaque correction, `audits set <fiche> <n> fixed` (ou `rejected`, `deferred`).

## 4. Vérifier

1. Lancer les vérifications du dépôt, puis, s'il garde des scripts de vérification (`code/checks/`), ceux des énoncés corrigés. Un script que la correction rend faux se met à jour avec elle, dans le même commit ; s'il échoue pour une autre raison, la correction est à revoir.
2. Faire relire les passages corrigés par l'agent `audits:challenger` : chaque correction règle-t-elle le point, sans rien casser autour ?
3. Quand plus aucun point n'est ouvert et que la relecture est bonne, `audits seal <fiche>` : l'audit vaut alors pour le texte corrigé. Si le texte a changé autrement qu'avec ces corrections, ne pas sceller : l'audit sera refait.
4. `audits check <fiche>`, committer, pousser.

## 5. Rendre

Dire ce qui a été corrigé, rejeté, reporté, et ce qui reste. La PR est prête à relire quand plus rien n'est ouvert ; c'est l'auteur qui la fusionne.
