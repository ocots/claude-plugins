+++
version = 1
order = 4
summary = "chaque renvoi interne mène au bon résultat, qui dit bien ce qu'on lui fait dire"
scope = "document"
units = ["section", "supplement"]
reads = ["text"]
rules = ["C5"]
+++

# Audit des renvois internes

Question : **quand le texte renvoie à un résultat, une figure ou une section, y trouve-t-on ce qu'il annonce ?**

Un renvoi vers une étiquette qui n'existe pas se voit à la construction : ce n'est pas le sujet, sauf si le dépôt ne le vérifie pas. Ici, on juge le sens.

## Comment

1. **Relever tous les renvois**, par un `grep` sur la forme qu'ils ont dans ce dépôt, avec leur ligne. Le bilan les compte tous et donne une ligne par cible.
2. **Pour chaque renvoi, ouvrir la cible** et comparer avec la phrase qui la cite :
   - le résultat dit-il cela, et pas seulement quelque chose de proche ?
   - ses hypothèses sont-elles remplies à l'endroit où on l'utilise ?
   - est-ce la meilleure cible : le théorème plutôt que l'exemple qui l'illustre, la définition plutôt que la section ?
   - le mot qui l'accompagne est-il juste (« d'après la proposition » pour un corollaire) ?
3. **Suivre les annonces** : « nous verrons au chapitre 6 », « comme on l'a montré », « voir plus bas ». Est-ce fait, à cet endroit, et sous cette forme ? Une annonce sans renvoi se cherche aussi.
4. **Suivre l'ordre** : un résultat utilisé avant d'être établi, sans que le texte le dise ; deux preuves qui s'appuient l'une sur l'autre.
5. **Chercher les renvois qui manquent** : un résultat du document utilisé sans être cité, une figure jamais citée, un numéro tapé à la main.

Une annonce d'un chapitre qui n'est pas encore écrit n'est pas un point : la compter dans « Non vérifié ».

## Niveaux

- **blocking** : une preuve s'appuie sur un résultat qui ne dit pas ce qu'il faut, ou un raisonnement circulaire.
- **important** : une cible qui n'est pas la bonne, une promesse non tenue.
- **minor** : un renvoi à ajouter, une cible plus précise.
