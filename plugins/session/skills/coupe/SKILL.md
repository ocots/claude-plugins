---
name: coupe
description: Prépare un /clear sans rien perdre. Écrit l'état du travail dans le suivi de la tâche et le point de reprise, puis conseille un modèle pour la suite et donne la commande à coller pour reprendre. À utiliser quand l'auteur tape /session:coupe, dit « on coupe » ou accepte la proposition de couper.
argument-hint: "[ce qu'il ne faut surtout pas oublier]"
---

# Couper sans rien perdre

But : après `/clear`, une séance neuve reprend le travail sans que l'auteur réexplique rien. Ce qui n'est écrit nulle part est perdu.

Précision éventuelle de l'auteur, à garder en priorité : $ARGUMENTS

Ce qui s'écrit dans un dépôt est dans la langue de ce dépôt ; à l'auteur, on parle dans la sienne.

Ne rien commencer de nouveau : finir ou arrêter proprement l'étape en cours, puis écrire.

## 1. Regarder l'état réel

Ne pas se fier au souvenir de la conversation : `git status` et la branche de chaque worktree touchée, commits non poussés, PR et issues concernées, commandes ou sessions encore en cours.

## 2. Conseiller le modèle de la séance suivante

L'auteur choisit le modèle ; l'avis lui donne de quoi en juger, car lui seul sait ce qu'il a en tête pour la suite. **Opus est le choix par défaut** ; Sonnet est l'exception, pour un travail où il n'y a rien à gagner en qualité.

Quatre questions sur la suite prévue, dans cet ordre :

1. **Un meilleur résultat aurait-il de la valeur ici ?** Oui pour une preuve, un énoncé, une conception, la rédaction du cours : Opus, sans chercher à économiser. Non quand le travail est seulement fait ou pas fait (version, lien, renommage).
2. **Sait-on déjà quoi faire ?** La solution est écrite, ou il faut encore la trouver ou choisir.
3. **Une erreur se verrait-elle ?** Un test, le build ou un coup d'œil la révèle, ou elle peut passer inaperçue. Lean vérifie une preuve, pas que l'énoncé est le bon.
4. **Une erreur se corrigerait-elle facilement ?** En quelques minutes, ou d'autres travaux s'appuieraient déjà dessus (conventions, moteur).

Conseiller Sonnet seulement si la réponse est non à la première et oui aux trois autres. Au moindre doute, Opus : un modèle moins cher par token ne fait rien gagner s'il multiplie les essais ou si la séance est à refaire.

L'avis tient en quelques lignes et parle de ce travail précis, pas de généralités :

- **Modèle conseillé** : Sonnet ou Opus ;
- **Ce qui vient d'être fait**, et ce que cela laisse comme difficulté ;
- **Ce qui est prévu**, tâche par tâche ;
- **Pourquoi ce modèle**, d'après les quatre questions ; pour Sonnet, dire pourquoi Opus ne ferait pas mieux ;
- **Ce qui ferait changer d'avis** : la tâche voisine, ou la surprise, qui demanderait l'autre modèle ;
- **À confirmer par l'auteur** : prévoit-il autre chose dans cette séance ?

Le modèle se choisit au début de la séance suivante, après `/clear` : en changer en cours de route fait relire toute la conversation sans cache.

Si une coupe précédente a conseillé un modèle, dire en une ligne s'il a convenu.

## 3. Mettre à jour le suivi de la tâche

Un seul endroit, le premier qui existe : le fichier de `.agents/runs/` de la branche, sinon la description de la PR, sinon un commentaire sur l'issue. Compléter ce qui est écrit, sans le recopier :

- **Décisions** de l'auteur, chacune avec sa raison ;
- **Fait**, et comment c'est vérifié ; ce qui n'est pas vérifié est dit ;
- **Reste à faire** ;
- **Pistes écartées**, et pourquoi, pour ne pas les réessayer ;
- **Questions** qui attendent l'auteur ;
- **Prochaine action**, une seule, assez précise pour être faite sans contexte ;
- **Modèle conseillé** pour la suite, avec sa raison en une ligne, et si le précédent a convenu.

Un fichier de suivi modifié est committé sur la branche du sujet, jamais sur `main`. Les autres fichiers non committés ne sont ni committés ni effacés : les signaler. Aucune donnée personnelle d'étudiant dans ces textes.

## 4. Mettre à jour le point de reprise

La note « Point de reprise » de la mémoire de l'agent, si elle existe : où en est le projet, un lien vers le suivi, la prochaine action. Elle reste courte : retirer ce qui est fini ou déjà écrit dans GitHub, garder les limites posées par l'auteur et les pièges connus. Sans mémoire, le suivi suffit.

Une préférence durable de l'auteur, apprise pendant la séance, va dans sa propre note de mémoire.

## 5. Relire comme une séance neuve

Relire seulement ce qui vient d'être écrit. Permet-il de dire où on en est, pourquoi, et quoi faire ensuite ? Sinon, compléter.

## 6. Répondre à l'auteur

En quelques lignes :

- où l'état est écrit (liens) ;
- ce qui reste ouvert : fichiers non committés, commandes en cours, questions ;
- l'avis sur le modèle ;
- la commande de reprise, seule dans un bloc de code, avec le chemin du suivi, par exemple :

```text
/session:reprise #123, .agents/runs/feat-123-exemple.md (worktree worktrees/exemple)
```

Puis dire que `/clear` peut être tapé. L'agent ne vide pas la conversation lui-même.
