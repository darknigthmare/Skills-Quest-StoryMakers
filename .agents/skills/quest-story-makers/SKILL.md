---
name: quest-story-makers
description: Concevoir, écrire, auditer, réécrire et intégrer les quêtes, missions, campagnes, arcs de personnages, dialogues, enquêtes et événements procéduraux de jeux vidéo. Utiliser pour un scénario de jeu, une bible narrative, du quest design ou du game writing, des choix et conséquences, des missions FedEx, des objectifs répétitifs, des PNJ peu crédibles, une incohérence de lore, un récit environnemental ou une mission à rendre diégétique et jouable. Convient aux jeux linéaires, émergents, solo et coop. Ne pas déclencher pour une simple tâche technique sans portée narrative.
---

# Skills-Quest&StoryMakers

## Chercher d’abord ce qui donne envie de jouer

Partir d’une action qu’on aurait plaisir à tenter, d’un risque qu’on choisit de prendre ou d’une question dont on veut vraiment connaître la réponse. Le lore explique pourquoi cela arrive ici et à ces personnages. Une justification crédible ne suffit jamais à rendre une action intéressante.

1. Lire les contraintes du jeu ci-dessous. Puis consulter le [corpus de 50 missions](references/corpus.md) à la section la plus proche. Pour une création ou une refonte complète, rapprocher une mission du même genre et une autre qui fait jouer le même verbe autrement. Pour une réplique isolée, aller droit au texte.
2. En extraire l’action, ce qui résiste, la façon dont le joueur influe sur le résultat et le moment mémorable. Repérer aussi une limite ou un contre-exemple. Composer une situation originale avec les moyens du jeu. Garder les références comme notes de conception, sauf demande d’analyse. Ne jamais copier une scène.
3. Éprouver le concept avec [le test du joueur](references/selection.md). Retirer la prose, le butin et les cases à cocher. Formuler ce que le joueur espère réussir et ce qu’il peut tenter dans les prochaines secondes. Une découverte, un geste expressif, une négociation ou la maîtrise d’un déplacement peuvent suffire. Si la seule réponse est « faire avancer la quête », changer le geste, fondre le passage dans une autre activité ou le supprimer.
4. **Déléguer la comptabilité au jeu.** Ne pas faire compter des lits, comparer des listes, scanner des décors, relever des chiffres, appuyer sur chaque interrupteur ni confirmer des faits que le personnage sait déjà. Exception quand déduire une règle, organiser une production, exercer une compétence de simulation ou coordonner une équipe constitue réellement le jeu. Montrer précisément comment l’information change l’action.
5. Pour une **FedEx**, tester le cas où l’objet est déjà acquis et celui du trajet le plus court. Décrire ce que la nature du colis, le chemin, le destinataire ou l’envie de le garder change aux gestes et aux décisions. Un service ordinaire peut tenir en une ligne sur la route, une activité d’ambiance peut se découvrir librement. Ne pas les gonfler en mission complète.
6. Revoir la proposition qui satisfait la logique mais ennuie. Ne pas remplacer un compteur par une lecture obligatoire, ajouter des ennemis sans rapport, un drame familial, un minuteur ou une trahison de série pour sauver la corvée. Repartir du geste. Suivre une demande explicite d’activité tranquille ou répétitive en travaillant le plaisir propre à cette activité.

Pour filtrer les exemples, utiliser la table ou, dans une copie locale du skill, `python scripts/corpus.py --tag fedex`, `--tag infiltration`, `--jeu "Death Stranding"` ou `--id M03 M11 M24`. Ne pas prétendre avoir consulté le corpus si la ressource manque.

## Partir du jeu réel

1. Identifier la demande exacte, le genre, le point de vue, les verbes disponibles, la place dans la progression, le ton et le budget. Lire les consignes du projet, la bible, une mission livrée, les lieux, les dialogues et les systèmes de progression pertinents s’ils existent. Relever les fichiers ou passages qui contraignent la scène.
2. Séparer **établi**, **supposé**, **proposé** et **contradictoire**. Respecter les décisions explicites de l’auteur et la continuité choisie. Distinguer une croyance locale d’une loi du monde. Si le jeu et la bible divergent, nommer l’écart, préserver ce qui fonctionne et proposer la correction minimale. Sans sources, avancer avec les hypothèses réversibles les plus sobres. Ne jamais présenter un ajout comme canonique.
3. Reconstituer la situation sans le joueur. Qui veut quoi, pour quelle raison aujourd’hui, que fait cette personne pendant ce temps, que coûte l’inaction ? Pourquoi le protagoniste s’en mêlerait-il et pourquoi un autre habitant ne s’en est-il pas déjà chargé ? Accepter aussi un détour libre, une rivalité, une obligation de métier ou une enquête sans donneur de quête.
4. Si disponibles, utiliser les références de fidélité du projet pour les contraintes du monde et Level Design Master pour le parcours. Garder ici la responsabilité du lien entre action, sens et conséquence. N’imposer aucun outil, moteur ou système supplémentaire pour une idée qui fonctionne déjà.

## Écrire à la bonne échelle

- **Campagne ou histoire principale** — Lire [Campagne et personnages](references/campagne.md). Partir de la situation finale vécue par le joueur, remonter aux préparations indispensables, puis dérouler dans l’ordre du jeu. Faire évoluer les relations à travers des actions. Tester le chemin sans contenu facultatif.
- **Mission, quête secondaire ou scène** — Lire [Mise en scène et dialogue](references/scenes.md). Construire d’abord le moment que le joueur raconterait à un ami. Décrire ce qu’il perçoit et ce qu’il fait pendant les trente secondes les plus importantes. Écrire les répliques réellement entendues et les réactions du lieu.
- **Série, génération ou genre particulier** — Lire [Genres et génération](references/genres.md). Partir des états du monde, comparer les missions voisines sans leur habillage, varier la manière de jouer. Écarter un candidat incompatible. En cas de quantité imposée, signaler le manque et proposer une variation jouable ou les moyens à prévoir.
- **Audit ou réécriture** — Lire [Relecture et essais](references/essais.md). Rejouer le parcours initial. Localiser le moment faible, préserver les réussites, choisir entre conserver, couper, fusionner, déplacer ou réécrire. Montrer la version corrigée et la vérifier. Ne modifier le projet que si la demande porte sur sa réalisation.
- **Intégration ou embranchements** — Lire [États et contrôle](references/etats.md). Employer le format du jeu. Suivre déclencheurs, conditions, conséquences, sauvegarde et reprise jusqu’au premier rappel. Tester dans le moteur si possible. Pour une maquette séparée, utiliser le simulateur fourni.

Pour des exemples originaux, lire [La sirène](references/sirene.md), livraison sous la menace et chasse en coopération, ou [Changement de cible](references/contrats.md), missions de poursuite, infiltration, duel et escroquerie. Pour choisir une technique adaptée, consulter [Atelier de références](references/atelier.md). Emprunter un procédé et écrire des situations originales. Ne pas calquer les personnages, scènes ou répliques des œuvres de référence.

## Passer du désir à l’action

- **Accroche** — Faire percevoir quelque chose qui mérite l’attention avant toute consigne. Identifier ce que le joueur espère gagner, apprendre, éprouver ou préserver. Vérifier ce qui reste si l’on masque l’XP et le marqueur. Garder les aides d’orientation et d’accessibilité utiles.
- **Jeu** — Décrire une action précise avec une résistance intelligible, un retour perceptible et une possibilité d’apprendre ou de s’exprimer. Chaque étape doit modifier le savoir, la stratégie, la relation, le rythme ou le plaisir du geste. Tester la solution évidente que tenterait un joueur pressé. Si elle marche, l’accepter ou expliquer matériellement sa limite.
- **Écriture** — Attribuer à chaque interlocuteur une intention, des connaissances justifiées et un détail de vie qui influence sa manière d’agir. Laisser une part à déduire. Séparer le fait perçu, l’hypothèse, la vérité d’auteur et le texte du journal. Retirer les explications que l’image ou le jeu donnent déjà.
- **Conséquence** — Montrer ce que l’action déplace, même à petite échelle. Distinguer l’expression d’un caractère, le choix d’une méthode et une bifurcation durable. Ne promettre que les différences produites. Une histoire linéaire peut porter sur la façon de faire ou sur la compréhension d’un événement inévitable.
- **Continuité** — Accepter un résultat déjà obtenu. Revenir après un refus, une interruption, une erreur ou une absence. Conserver ce qui a changé et établir comment chaque témoin l’apprend. Ne pas sanctionner un délai invisible. Si le jeu exige une reprise stricte, définir le point de reprise et son coût.

## Livrer et vérifier

Donner d’abord le contenu demandé, dans la langue et au niveau de détail souhaités. Garder les outils de travail en coulisse pour une simple idée ou une réplique. Commencer par faire vivre la scène. Ne pas imposer de tableau au joueur ni d’explication du procédé dans le dialogue. Pour une mission complète, adapter la [fiche de production](assets/fiche.md) aux besoins, en séparant ce que voit le joueur des secrets d’auteur. Inclure les actions, le texte final utile, les variations vraiment prises en charge, les ressources et les tests. Pour un lot, livrer une vue de l’enchaînement et vérifier les dépendances entre missions.

Avant de rendre, essayer le trajet direct, le détour raisonnable et la reprise la plus fragile. Corriger toute contradiction établie, information impossible, fausse promesse ou impasse involontaire. Refaire le passage. Si retirer la mission améliore le jeu, le dire et proposer la coupe ou la fusion concrète. Indiquer ce qui est conçu, simulé, exécuté dans le jeu ou observé avec des joueurs. Un contrôle de graphe ne mesure ni l’émotion ni le plaisir.
