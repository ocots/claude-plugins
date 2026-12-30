---
name: land
description: Range une PR avant sa fusion. Description à jour, restes en issues, fichier de suivi retiré, vérifications passées, puis PR prête à relire. À utiliser quand l'auteur dit « range la PR », « prépare la fusion » ou tape /issue:land.
argument-hint: "[PR ou branche]"
---

# Ranger une PR avant sa fusion

La PR : $ARGUMENTS (sinon, celle de la branche courante)

Les règles du dépôt font foi (`AGENTS.md`, `RULES.md`, et `plan-template.md` pour la durée de vie du suivi).

1. **À jour ?** Fusionner la branche principale dans la branche s'il le faut. Pas de rebase d'une branche publiée.
2. **Tout est là ?** Relire l'issue et le plan : chaque point est fait, reporté ou abandonné, et c'est écrit. Répondre aux commentaires de la PR restés ouverts.
3. **Le diff** : le relire en entier. N'y garder que le sujet ; ni fichier d'essai, ni donnée personnelle.
4. **Le suivi** (`.agents/runs/<sujet>.md`), quand les règles du dépôt demandent de le retirer :
   - ce qui sert encore va dans la description de la PR ; ce qui reste à faire va dans une issue, que la description cite ;
   - le dernier commit retire le fichier, et la description garde un lien permanent vers sa dernière version.

   Certains dépôts gardent leurs suivis : regarder ce que fait la branche principale, et suivre cet usage.
5. **Vérifier** : toutes les vérifications du dépôt, sur le dernier commit. Une CI rouge s'explique avant de continuer.
6. **Marquer la PR prête à relire**, et dire à l'auteur, en quelques lignes : ce que la fusion change, ce qu'il faut regarder en premier, ce qui reste.

Ne pas fusionner, sauf si l'auteur l'a demandé pour cette PR.

Après la fusion, s'il le demande : retirer la worktree et la branche locale, seulement si tout est poussé et que rien n'y traîne.
