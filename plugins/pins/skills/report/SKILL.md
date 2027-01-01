---
name: report
description: Signale un défaut d'une pièce partagée par une issue dans son dépôt, avec la cause, un exemple réduit et le contournement. À utiliser quand l'auteur dit « signale-le au moteur », « ouvre une issue dans la pièce » ou tape /pins:report.
argument-hint: "[le défaut, ou la pièce]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/pins:*), Bash("${CLAUDE_PLUGIN_ROOT}/bin/pins":*)
---

# Signaler un défaut d'une pièce

Le défaut : $ARGUMENTS (sinon, celui dont on vient de parler)

Le script est `"${CLAUDE_PLUGIN_ROOT}/bin/pins"`, noté `pins` plus bas. Ce skill ne corrige pas la pièce et ne modifie jamais un sous-module. Un défaut que personne n'a demandé de signaler se propose à l'auteur, il ne s'envoie pas.

## 1. Est-ce bien la pièce ?

1. `pins list --json` donne les pièces du dépôt, leur adresse et leur version épinglée. Trouver celle qui est en cause **en lisant son code** : le défaut vient peut-être du dépôt, ou d'une autre pièce.
2. La pièce est en retard : `pins notes <chemin>`. Si une version plus récente règle le défaut, il n'y a pas d'issue à ouvrir : proposer `/pins:bump`.
3. Chercher une issue qui en parle déjà, ouverte ou fermée : `gh issue list --repo <pièce> --state all --search "<mots>"`. S'il y en a une, y ajouter en commentaire ce qu'elle ne dit pas encore, et rien de plus.

## 2. Réduire

Un exemple, le plus petit possible, qui montre le défaut **hors du dépôt**, dans un dossier temporaire, avec la dernière version de la pièce. Le lancer : ce qu'il donne se copie, ne se devine pas.

**La pièce est peut-être publique, et le dépôt privé.** L'exemple est inventé : ni texte du cours, ni énoncé d'examen, ni nom, ni chemin de la machine, ni lien vers un dépôt privé. Relire l'issue avec cette seule question avant de l'envoyer.

Sans exemple réduit, le dire dans l'issue, avec ce qui a été essayé. Une cause qui n'est pas prouvée s'écrit comme une hypothèse.

## 3. Ouvrir l'issue

Dans la langue du dépôt de la pièce, selon ses instructions et ses modèles d'issue s'il en a :

- **ce qui se passe**, et ce que l'on attendait ; la version de la pièce ;
- **l'exemple réduit**, la commande et sa sortie ;
- **la cause**, avec le fichier et la ligne dans la pièce ;
- **le contournement**, s'il y en a un ;
- **fini quand** : ce qui montrera que c'est réglé, souvent l'exemple devenu un test.

Un défaut par issue.

## 4. Noter le contournement

Si le dépôt contourne le défaut, le dire là où il note ses contournements, ou à côté du code concerné : une ligne, avec le lien de l'issue. Le défaut lui-même est décrit dans l'issue, pas une seconde fois ici. `/pins:bump` retrouvera cette ligne quand une version l'aura réglé.

Répondre à l'auteur : le lien, la cause en une phrase, et si le défaut le bloque ou non.
