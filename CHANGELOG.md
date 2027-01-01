# Journal des versions

Une section par version, la plus récente d'abord. La section « Unreleased » reçoit les changements des PR ; elle devient `## vX.Y.Z — AAAA-MM-JJ` dans la PR qui publie la version, et la fusion de cette PR pose le tag.

## Unreleased

### Ajouté

- **`audits`** : le protocole `numerics` juge les résultats numériques d'un chapitre : le script calcule ce que le texte dit (mêmes paramètres, même critère d'arrêt), chaque valeur se retrouve à la précision affichée, le résultat tient quand on raffine le pas ou la tolérance, une autre méthode donne la même chose, la conclusion n'en dit pas plus. Il part de `./build data --check`, lancé par `/audits:next`. Un chapitre n'est proposé que s'il a des données (#18).

### Modifié

- **`audits`** : les contre-exemples confirmés et les contrôles qui resserviront ne se perdent plus avec le dossier temporaire. L'auditeur et le contradicteur rendent le chemin de leur programme avec chaque point ; `/audits:next` lance avant l'audit les scripts de l'unité (un échec est un point), puis, dans un dépôt qui a `code/checks/`, écrit les scripts au propre dans un commit à part, et la fiche a une ligne « Scripts ». `/audits:fix` relance ceux des énoncés corrigés. Le contradicteur ne lit ni le programme de l'auditeur ni les scripts du dépôt (#30).
- `rules` passe à agent-rules v0.11.0, qui pose les règles `VRF`.

## v0.8.0 — 2027-01-01

### Ajouté

- **`audits`** : dans un dépôt qui a les conventions, `writing`, `slides`, `notations` et `references` partent des règles qu'ils jugent et de ce que `./build test` a trouvé. La fiche a une ligne par règle : `machine`, `judged` ou `unverified` (#15).
- **`audits`** : `audits board` nomme les règles qui ont changé depuis un audit, sans le périmer.
- **`audits`** : un point que la machine aurait pu trouver est marqué `machine = true`. Sans conventions, rien ne change ; les fiches déjà écrites restent valables.
- **`pins`** : `/pins:release` publie une version d'une pièce : le numéro et sa raison, la PR de version, puis les dépôts en retard. Le script a pour cela `pins unreleased`, `pins release` et `pins users` (#25).
- **`pins`** : `/pins:report` signale un défaut d'une pièce par une issue dans son dépôt, tout de suite ; le dépôt qui l'a rencontré ne garde que le contournement (#25).

---

## v0.7.0 — 2027-01-01

### Ajouté

- **`issue`** : `/issue:merge` fusionne une PR à la demande de l'auteur, met `main` à jour en local, puis retire la worktree et la branche. Le script `tidy` garde tout ce qui n'est pas fusionné, et montre les fichiers ignorés avant de les supprimer. `/issue:land` ne parle plus de la fusion (#31).

---

## v0.6.0 — 2026-12-31

### Ajouté

- **`audits`** : le registre connaît les activités, les figures et les données d'un chapitre, et le site. Aucun protocole ne les lit encore : le tableau ne change pas, et les fiches déjà écrites restent valables.
- **`audits`** : `audits units` montre chaque unité et ce que compte son empreinte.

### Corrigé

- **`audits`** : une partie sans aucun exercice n'est plus proposée pour `exercises` ; `audits board` la nomme à la ligne « Sans objet » (#32).

---

## v0.5.0 — 2026-12-30

### Ajouté

- **`issue`** : `/issue:take` prend une issue, du plan à la PR ; `/issue:land` range une PR avant sa fusion.

---

## v0.4.1 — 2026-12-30

### Corrigé

- **`audits`**, **`pins`** : le script du plugin se lance sans demander d'accord à chaque fois.
- **`audits`** : `/audits:board` donne le prochain audit choisi par le script, et non par l'agent.

---

## v0.4.0 — 2026-12-30

### Ajouté

- **`pins`** : `/pins:check` et `/pins:bump`, pour voir les sous-modules en retard sur leur dernière version et les avancer.
- **`audits`** : six protocoles, `exercises`, `bibliography`, `references`, `notations`, `writing` et `slides`, chacun avec son essai dans `tests/trials/`.

### Changé

- **`audits`** : un point qui oppose plusieurs endroits du texte les nomme tous.

---

## v0.3.0 — 2026-12-30

### Ajouté

- **`audits`** : `/audits:next`, `/audits:board` et `/audits:fix`, avec le registre des audits de chaque dépôt et un premier protocole, `proofs`.
- `bin/trial` essaie un protocole sur un texte où des erreurs ont été glissées, et compte ce qu'il trouve.

---

## v0.2.0 — 2026-12-30

### Changé

- **`session` devient `work`**, et `/session:resume` devient `/work:pickup` : `session` et `resume` sont déjà des commandes de Claude Code. `/work:save` ne change que de plugin.

### Ajouté

- `bin/check` refuse un plugin ou un skill qui porte le nom d'une commande de Claude Code (`bin/reserved.txt`).

---

## v0.1.0 — 2026-12-29

### Ajouté

- **`session`** : `/session:save`, repris des dépôts de cours, qui donne maintenant une commande de reprise ; `/session:resume`, nouveau, qui retrouve le suivi et dit où on en est sans rien modifier.
