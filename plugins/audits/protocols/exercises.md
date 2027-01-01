+++
version = 1
order = 2
summary = "exercices refaits sans lire le corrigé, puis comparés"
scope = "unit"
units = ["section", "supplement", "exam"]
reads = ["text"]
needs = ["exo:", "exr-"]
+++

# Audit des exercices

Question : **un lecteur peut-il faire chaque exercice avec ce que le document lui a donné, et le corrigé est-il juste ?**

## Ce qui est examiné

Chaque exercice, question par question, avec son corrigé. Un exercice sans corrigé est un point `important`, sauf si les conventions du dépôt l'admettent.

## Comment

1. **Dresser la liste** des exercices et de leurs questions.
2. **Résoudre chaque question avant de lire sa réponse.** Écrire sa propre solution à part, hors du dépôt (son chemin va avec le point). Lire le corrigé d'abord fait accepter ses erreurs.
3. **Comparer.** Deux résultats différents : refaire les deux, puis contrôler par le calcul (valeur numérique, substitution dans l'équation, cas particulier).
4. **Regarder l'énoncé** : toutes les données y sont-elles ? Une question a-t-elle une seule lecture possible ? Une réponse annoncée dans la question suivante est-elle la bonne ? Ce qui est demandé existe-t-il ?
5. **Regarder les moyens** : le résultat du document dont on a besoin est-il établi avant, et ses hypothèses sont-elles remplies ici ? Le corrigé le cite-t-il ?
6. **Regarder le corrigé** : répond-il à toute la question, avec les étapes que l'on attend du lecteur ?

## Niveaux

- **blocking** : un corrigé faux, une question impossible ou fausse.
- **important** : une donnée qui manque, une question ambiguë, un résultat utilisé avant d'être vu, une étape essentielle passée sous silence, pas de corrigé.
- **minor** : une justification à préciser, un calcul détourné quand un plus court existe dans le document.
