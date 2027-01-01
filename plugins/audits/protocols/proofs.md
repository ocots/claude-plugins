+++
version = 1
order = 1
summary = "énoncés, hypothèses, preuves, calculs des exemples"
scope = "unit"
units = ["section", "supplement"]
reads = ["text"]
+++

# Audit des preuves

Question : **chaque énoncé est-il vrai tel qu'il est écrit, et sa preuve le démontre-t-elle ?**

## Ce qui est examiné

Dans l'ordre du texte, sans en sauter : chaque définition, hypothèse, énoncé (théorème, proposition, lemme, corollaire), preuve et exemple, puis **les affirmations mathématiques faites dans le texte courant**, entre les boîtes. Une formule d'un tableau ou d'une légende en est une.

Pas ici : les exercices et leurs corrigés (`exercises`), le style, le choix des notations.

## Comment

1. **Dresser la liste** des objets, avec leur étiquette, avant de juger. Le bilan a une ligne par objet.
2. **Lire l'énoncé seul, et chercher à le mettre en défaut** avant de lire la preuve : cas dégénérés (ensemble vide, dimension 0 ou 1, fonction constante, intervalle réduit), bord du domaine, constante nulle ou négative, objet qui n'existe pas ou n'est pas unique, « pour tout » et « il existe » dans le mauvais ordre.
3. **Lire la preuve ligne à ligne.** Pour chaque passage : de quoi se déduit-il ? Refaire le calcul, ne pas le relire. Regarder surtout :
   - une hypothèse utilisée sans être dans l'énoncé, ou qui ne sert nulle part ;
   - un résultat cité : l'ouvrir, et vérifier que ses hypothèses sont remplies **ici** et que sa conclusion est bien celle dont on se sert ;
   - un signe, une transposée, un indice, une borne d'intégrale, la dimension de chaque produit ;
   - un passage à la limite, une dérivée sous l'intégrale, un échange d'intégrales, un « presque partout » ;
   - la régularité dont on a besoin et celle que l'on a ;
   - une démonstration qui suppose ce qu'elle montre, ou qui ne traite qu'un des cas ;
   - « de même », « on vérifie que », « clairement » : le vérifier.
4. **Contrôler par le calcul** tout ce qui s'y prête, avec un court programme hors du dépôt (son chemin va avec le point) : une valeur, un gradient contre des différences finies, une solution contre une intégration numérique, une inégalité sur des tirages. Un calcul qui confirme ne prouve pas ; un calcul qui contredit se refait avant de conclure.
5. **Un énoncé admis** se dit admis, avec une référence. Sinon, c'est un point.

## Niveaux

- **blocking** : un énoncé faux, une preuve fausse, une formule ou une valeur fausse.
- **important** : un énoncé juste à qui il manque une hypothèse que le contexte donne, une étape qui manque et que le lecteur visé ne retrouverait pas, un renvoi à un résultat qui ne suffit pas.
- **minor** : une justification à préciser, une hypothèse inutile.

Un choix de l'auteur n'est pas une erreur : une hypothèse commode, un résultat admis qui se dit admis, une rigueur choisie pour le lecteur du document.
