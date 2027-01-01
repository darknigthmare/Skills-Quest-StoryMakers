# Mémoire et monde vivant

## Distinguer quatre niveaux

1. **Monde.** Le port a perdu le courant. Un ascenseur est bloqué. Ces deux faits peuvent être constatés sans connaître le responsable.
2. **Personnage.** Noa entend le treuil s’arrêter. Elle connaît la panne mais ignore que le stade puise dans le réseau. Ise connaît le circuit. Vale connaît le contrat de fourniture, mais pas les nouveaux horaires de la relève.
3. **Propos.** Une affirmation peut être vraie, sincère et fausse, ou délibérément trompeuse. Attribuer une provenance et un motif. Si quelqu’un dit « les dockers ont coupé la ligne », créer la rumeur comme telle. Ne pas transformer l’accusation en sabotage avéré.
4. **Réaction.** Une action crédible provient de ce que chacun veut, sait, accepte de risquer et peut faire à cet instant. Une gratitude envers le joueur ne remplace jamais une information manquante.

## Fiche de personnage à renseigner

| Champ | Décision de conception |
| --- | --- |
| Métier et quotidien | Que fait cette personne hors de la scène ? Que touche-t-elle quand on l’interrompt ? |
| Ambition, peur, limite | Que souhaite-t-elle obtenir, que redoute-t-elle et que refuserait-elle même en échange de son but ? |
| Attaches | Qui considère-t-elle comme sa famille, son rival, son employeur, son protégé ? Lequel l’emporte si ces liens entrent en conflit ? |
| Culture et position | Quelle habitude ou opinion lui vient de son milieu ? Sur quoi se sépare-t-elle de sa faction ? |
| Secret et mensonge | Qui possède la preuve ? Quel comportement révèle le coût du mensonge ? Dans quelle situation dirait-elle enfin la vérité ? |
| Mémoire | Distinguer ce qu’elle a vu, entendu d’un tiers, inféré, oublié ou refusé de croire. Noter la source et la date. |
| Évolution | Prévoir un acte qui change sa manière de travailler avec le protagoniste et un désaccord qui survivra à cette évolution. |
| Absence | Si cette personne quitte la zone ou disparaît, que devient la demande ? Qui a les moyens et les raisons de prendre le relais ? |

Un passé douloureux n’est pas une case obligatoire. Écrire des désirs modestes, des plaisirs et des contradictions quotidiennes. Si tout le monde raconte spontanément son histoire au premier inconnu, reprendre les voix.

## Faire naître une opportunité

Relever un changement vérifié du monde, les personnes exposées, ce qu’elles peuvent faire maintenant et le temps disponible. Produire des réponses d’acteurs avant d’inventer un objectif pour le joueur. Donner à la réponse la plus intéressante une accroche visible. Garder les autres comme solutions hors champ ou répercussions. Ne pas multiplier les missions pour remplir une zone.

**Au port.** Une coupure provoque l’immobilisation des nacelles. Les dockers entament la grève à la troisième relève. Noa appelle les remorqueurs. Si le joueur sait remorquer, un contrat peut apparaître. À la sixième relève, les dockers se débrouillent autrement et barrent le chenal. L’offre de sauvetage disparaît. Si le joueur les aide, l’atelier s’ouvre et le blocus est annulé.

**Autre chaîne.** La balise du port attire les bêtes du marais. Une meute suit un convoi jusqu’aux digues et coupe le chemin du retour. Un refuge ouvre sa rampe aux survivants. Un éclaireur travaille déjà sur une diversion. Le joueur peut détourner la meute, tirer un véhicule coincé ou préparer l’arrivée au refuge. Si le convoi est passé avant la crue, ne produire aucune de ces tâches.

Pour industrialiser, conserver le lieu, les identités, le moment initial, les changements réellement survenus, les moyens de communication et les verbes disponibles. Des tirages différents peuvent varier la distribution, jamais remplacer après sauvegarde les personnes déjà rencontrées. Revalider avant l’engagement. Si deux offres réclament l’unique véhicule, réserver la ressource à celle qui est acceptée et proposer un autre moyen à l’autre groupe.

## Rejouer les conséquences du prototype

Depuis le dossier du skill, exécuter `python scripts/chronique.py assets/ville.json` suivi des commandes ci-dessous. Ajouter `--offres assets/offres.json` pour faire apparaître les occasions disponibles et les causes de rejet. Ajouter `--verbe remorquer` pour ne conserver que cette capacité. Les offres sont écrites à l’avance et leur disponibilité est calculée. Les actions de pilotage ou de conversation se passent dans le jeu, pas dans le filtre.

| Décisions | Ce qui doit rester vrai |
| --- | --- |
| `+20` | La finale a lieu sans le joueur. Les dockers ont évacué le terminal puis barré le chenal. |
| `podium +3` | L’appel aux treuils est disponible et motivé par la grève. |
| `podium +3 treuil +10` | Les nacelles sont sauvées. Le blocus n’a pas lieu. La ligue peut reconduire la concession. |
| `couvrir inverser +1 asile batterie +2` | Un geste d’entraide ouvre un accès qui mène à un pacte. |
| `enregistreur inverser` | Ise détient la preuve. Noa a vu le retour du courant sans en connaître la cause. |
| `enregistreur inverser confier publier +18` | Noa relaie la preuve. Vale perd sa concession et la saison des pilotes libres devient possible. |
| `foncer inverser +2` | La bande de la collision permet l’exclusion. La revanche apparaît. |
| `foncer enregistreur projeter +18` | La preuve publique fait obstacle à l’exclusion. La ligue doit répondre de la fraude. |

Comparer les effets immédiats, le retour au lieu, la relève suivante, la décision du conseil et la saison d’après. Propager des faits explicites vers une extension, en prévoyant une version si le contenu facultatif n’existait pas dans une ancienne sauvegarde. Avec un joueur absent, ne jamais présupposer l’accomplissement d’un acte héroïque.
