# Tester une proposition avant de la produire

Tous les exemples se lancent depuis le dossier complet de Quest & StoryMakers, avec Python 3.9 ou plus récent. Les résultats décrivent les données fournies. Ils ne constituent pas une mesure de plaisir ou une partie jouée par un humain.

## Diagnostic et réécriture

`python scripts/atelier.py --famille chasser` filtre les cent situations. Répéter `--verbe` pour déclarer plusieurs verbes disponibles. Le filtre accepte une correspondance exacte sans accents. Conserver seulement une variante compatible avec les contrôles du jeu.

`python scripts/atelier.py --audit assets/avant-apres.json` examine deux versions d’une chasse. La première doit être rejetée. Le code de sortie 1 est donc attendu. Une liste sans point à reprendre donne 0, un format invalide donne 2. Le fichier contient une liste de missions. Chaque mission fournit un `id` unique, des `etapes` et des `preuves`. Une étape porte un `verbe` et peut préciser `fois`, `jeu`, `deduction`, `evolution` et `deja_fait`. Déclarer `contradictions` pour tracer les écarts établis avec le jeu. Documenter `difference` quand deux missions utilisent les mêmes gestes avec des intentions distinctes.

| Axe de preuve | Question à trancher |
| --- | --- |
| envie | Pourquoi commencer sans connaître la récompense ? |
| singularite | Pourquoi ici et avec ces personnes ? |
| geste | Que fait-on au moment fort ? |
| initiative | Que devient la solution évidente ou anticipée ? |
| cause | Que se passe-t-il sans le joueur ? |
| temps | Quel détour ou quelle attente a été supprimé ? |
| souvenir | Quel moment appartient au joueur ? |
| trace | Qui peut percevoir la conséquence et comment ? |
| variation | En quoi la mission change-t-elle une habitude ? |
| gain | Que rapporte le geste dans ce monde ? |

Le script relève des champs absents, des répétitions et des conflits à partir de déclarations structurées. Il ne comprend pas la qualité d’une phrase. Rejouer chaque preuve. Un texte creux peut passer la vérification formelle. Corriger directement quand le résultat est « corriger » ou « refondre ». Documenter les hypothèses, puis relancer uniquement la proposition retenue.

## Douze profils, des hypothèses explicites

`python scripts/profils.py assets/orage.json assets/lectures.json`. Pour une fin précise ajouter `--fin libres`. Pour exiger une voie sans affrontement, ajouter `--exiger pacifiste`. Un profil non pertinent peut rester sans parcours. Signaler une erreur de promesse seulement si le jeu le garantit.

Dans le fichier d’annotations, associer à chaque clé `scène/action` une durée strictement positive en secondes et des marqueurs. Chaque chemin témoin minimise le temps estimé sous ses propres contraintes. La recherche suit les faits du monde et les marqueurs restant à rencontrer. Les chiffres d’exemple sont des hypothèses de conception. Les remplacer par des mesures de jeu. Des profils peuvent emprunter le même chemin. La commande donne aussi un témoin par issue recherchée ou signale son absence.

| Profil | Contrainte appliquée | Limite à vérifier en jeu |
| --- | --- | --- |
| Pressé | Temps minimal | Trajet réellement lisible à pleine vitesse |
| Explorateur | Passer par `secret` | Indice qui donne envie de bifurquer |
| Agressif | Rencontrer `combat` | Réaction à une victoire très rapide |
| Pacifiste | Éviter `combat` et `tuer` | Aucun affrontement implicite dans une cinématique |
| Infiltration | Passer par `discret` sans `alarme` ni `combat` | Détection après le passage |
| Collectionneur | Trouver `secret` et `butin` | Possibilité de récupérer les objets manqués |
| Sans dialogue | Éviter `parole` | Compréhension des enjeux par les autres canaux |
| Solution connue | Employer `anticipation` sans `tutoriel` | Résolution avant l’activation officielle |
| Contournement | Déclencher `hors_ordre` | État persistant lors du retour au tracé |
| Coopératif | Passer par `coordination` | Déconnexion et partage des commandes |
| Débutant | Éviter `expert` et pondérer `risque` de 60, `precision` de 40 | Ces pénalités de recherche ne s’ajoutent pas au temps rapporté. Tester la prise en main. |
| Expérimenté | Réussir un passage `expert` | Raccourci réel et marge de reprise |

## Monde, mémoire et conséquences

`python scripts/chronique.py assets/ville.json podium +3 treuil +10`. Une commande joue une action disponible. `+3` avance de trois unités de scénario. Une unité représente ici une relève, pas une durée en minutes. Les appels sans avance restent au même instant. Dans une intégration, l’horloge du jeu ou le franchissement d’un chapitre décide du temps écoulé. Ne jamais infliger un délai caché.

Le moteur enregistre séparément les faits actuels, les constats de chaque témoin, les informations rapportées et la confiance. Une personne peut se souvenir d’un événement qui n’est plus l’état présent. Un récit rapporté garde sa provenance. Les mensonges, interprétations ou rumeurs doivent avoir leur propre identifiant de croyance. Ne jamais inscrire une rumeur dans la vérité du monde. Les descriptions de personnalités guident l’écriture. Seuls leurs critères explicitement modélisés agissent sur les conditions.

- Les clés `si` et `sauf` consultent l’état du monde. `sait` interroge la mémoire par habitant. `minimum` et `maximum` fixent des seuils de confiance. `liens` définit les évolutions observables à écrire.
- `ajoute` et `retire` modifient les faits. `temoins` consigne un fait constatable après le changement. `transmet` contient des triplets émetteur, destinataire, fait déjà connu de l’émetteur.
- Les événements se déclenchent une fois quand leurs conditions restent réunies pendant `delai`. S’ils deviennent caducs, le délai est annulé. En cas d’égalité, l’ordre du fichier tranche, puis les conditions sont réévaluées. Un contrat non pertinent disparaît du tableau `disponibles`.
- Utiliser `--sauver partie.json` pour un journal neuf et `--reprendre partie.json` pour le rejouer sur la même définition. Changer la version si les règles changent. Le journal est un outil de conception. Il ne remplace pas le système de sauvegarde du jeu.

## Traverser la saison entière

`python scripts/saison.py assets/orage.json assets/lectures.json assets/ville.json assets/saison.json --toutes`. Le contrat associe les faits de la finale à des actions dans le monde, puis chaque issue à une dernière commande. `transmission` contrôle la conservation des faits décisifs. `horizons` donne les dates d’observation. `attendus` donne les faits à retrouver à la dernière date sans autre intervention. Ajouter `--json` pour voir la chronologie détaillée.

Le contrôle par défaut parcourt douze profils et trois fins. L’option `--toutes` ajoute un témoin pour chaque état final accessible, y compris ceux qu’aucun profil n’emprunte au moindre coût. Elle ne prétend pas explorer toutes les suites d’entrées possibles. À chaque date la sauvegarde est sérialisée et rejouée pour détecter les pertes de mémoire. Les variantes manuelles, comme la publication différée de la preuve ou les secours, se testent avec le simulateur du monde.
