+++
version = 1
order = 5
summary = "un symbole, un sens ; un mot, une notion ; accord avec la page des notations"
scope = "document"
units = ["section", "supplement"]
reads = ["text"]
also = ["content/notations.toml", "content/macros.tex"]
rules = ["C2", "C3"]
+++

# Audit des notations

Question : **un lecteur qui ouvre le document n'importe où sait-il ce que désigne chaque symbole et chaque mot ?**

## Ce qui est examiné

Tout le document d'un seul tenant : un audit chapitre par chapitre ne verrait pas les changements de l'un à l'autre.

## Comment

1. **Relever les symboles et les termes** : pour chacun, où il est introduit, ce qu'il désigne, où il change. Écrire cette table au fur et à mesure, hors du dépôt. Le bilan en reprend les lignes : une par symbole ou terme.
2. **Chercher les écarts** :
   - un même symbole pour deux objets, surtout dans une même section ;
   - deux notations ou deux mots pour le même objet ;
   - un symbole employé avant d'être introduit, ou jamais ;
   - un même objet dont la nature change : ligne ou colonne, vecteur ou fonction, valeur ou application ;
   - une convention de signe ou de normalisation qui change d'un chapitre à l'autre ;
   - une formule tapée à la main alors qu'une macro existe.
3. **Comparer à la page des notations** du dépôt, si elle existe : ce qui y manque, ce qui n'est plus employé, ce qui y est décrit autrement.
4. **Compter les occurrences** de chaque forme, et donner les lignes : le nombre dit ce qu'un changement coûte, pas quelle forme est la bonne.

## Ce qui n'est pas un point

- Une variable muette ou locale, introduite et abandonnée dans la même preuve ou le même exemple.
- Deux notations là où le document compare deux notions.
- Un double emploi que le texte signale au lecteur.

## Niveaux

- **blocking** : une formule fausse si on la lit avec la notation annoncée.
- **important** : un lecteur peut se tromper d'objet, ou croire à deux notions.
- **minor** : une incohérence visible mais sans risque, une entrée à ajouter à la page des notations.

L'auteur choisit entre deux formes : proposer, avec les comptes, sans trancher.
