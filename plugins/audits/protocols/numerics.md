+++
version = 1
order = 8
summary = "les résultats numériques : le script calcule ce que le texte dit, les valeurs se retrouvent, le résultat tient"
scope = "unit"
units = ["section", "supplement"]
reads = ["text", "data"]
rules = ["ILL4"]
+++

# Audit des résultats numériques

Question : **chaque résultat numérique du texte est-il celui que calcule le script, et le calcul est-il assez fin pour le dire ?**

Règles : `NUM1` à `NUM5`, `RPR3`, `RPR4` et `VRF`, dans les règles communes (`open-documents.md`), et `ILL4` dans les conventions (`illustrations.md`, donnée avec les règles du protocole quand le dépôt les a). Les lire, ne pas les recopier.

## Ce qui est examiné

Chaque valeur que le texte imprime et qui vient d'un calcul : dans le texte courant, un tableau, une légende. Avec, pour chacune, le script de `code/` et les données de `data/` dont elle vient. Les scripts et les données viennent avec les fichiers à lire.

Pas ici : l'image d'une figure, sa lisibilité (le protocole des figures) ; la preuve d'un énoncé et le calcul d'un exemple à la main (`proofs`).

## La machine d'abord

`./build data --check` dit si `data/` est encore ce que les scripts écrivent. Son résultat est donné tel quel :

- une différence (fichier, colonne, plus grand écart) est un endroit à regarder : un point si la valeur est dans le texte ;
- un script qui échoue, ou une table qu'aucun script n'écrit, est un point `important` ;
- sans résultat (commande absente, Julia manquant), le dire dans « Non vérifié » : rien ne dit alors que les données sont celles des scripts.

Les écarts que cette commande accepte (`rtol`, `atol`) ne se rejugent pas ; leur choix se juge, s'il est écrit, selon `RPR4`.

## Comment

1. **Dresser la liste** des valeurs imprimées, chacune avec l'endroit du texte, le script et la donnée dont elle vient. Une valeur que rien ne permet de retrouver (`NUM1`) est un point.
2. **Le script calcule ce que le texte dit.** Même problème, mêmes paramètres (dimension, pas, horizon, graine), même critère d'arrêt, même point de départ. Comparer le texte et le script, paramètre par paramètre : la différence la plus fréquente est un paramètre changé dans l'un et pas dans l'autre.
3. **Retrouver chaque valeur, à la précision affichée** (`NUM2`). Lire la donnée ou relancer le script, hors du dépôt. Une valeur arrondie puis réutilisée comme si elle était exacte est un point.
4. **Raffiner.** Relancer avec un pas plus petit ou une tolérance plus serrée : le résultat change-t-il au chiffre imprimé (`NUM3`) ? Le texte dit-il son pas ou sa tolérance, et son critère d'arrêt ?
5. **Refaire par une autre méthode**, écrite sans lire le script du dépôt ni le programme d'un autre : une autre discrétisation, une formule exacte, un autre solveur. Même résultat au chiffre imprimé ?
6. **Une comparaison de méthodes est équitable** (`NUM4`) : même problème, même discrétisation, même départ, même critère d'arrêt, et le texte dit ce qui est mesuré.
7. **La conclusion n'en dit pas plus que le calcul** (`NUM5`) : un résultat pour ces paramètres n'est pas un énoncé pour tous ; un calcul qui confirme ne prouve rien (`VRF5`).
8. **Reproductible** : versions fixées, graine fixée, tolérance écrite (`RPR3`, `RPR4`).

Un programme qui porte un point va avec lui, comme dans le guide du rapport.

## Niveaux

- **blocking** : une valeur du texte que le calcul ne donne pas, un paramètre qui diffère entre le texte et le script, un résultat faux.
- **important** : un pas ou une tolérance trop grands pour le chiffre imprimé, une comparaison inéquitable, une conclusion que le calcul ne permet pas, un script qui échoue ou une donnée qu'aucun script n'écrit.
- **minor** : une valeur mal arrondie sans conséquence, une tolérance ou un critère d'arrêt non écrits.

Un choix de l'auteur n'est pas une erreur : un pas choisi, une graine, un solveur, tant que le texte dit ce qu'il a fait et ne tire pas plus du calcul.
