# Factions, pouvoirs et mémoire collective

## Construire un conflit qui survivra au départ du joueur

Partir d’une ressource disputée, d’un moyen d’action limité et d’une raison crédible de ne pas attendre. Dans **Contrepoids**, les voyageurs sont déjà sauvés. L’accumulateur peut chauffer la pépinière ou relancer la ligne. Le treuil de chantier reste disponible une seule fois. La ville doit pourtant tenir tout l’hiver.

| Groupe | Direction | Conviction concurrente | Moyen d’agir |
| --- | --- | --- | --- |
| Alliance des Serres | Nève veut préserver les arbres dont dépendent les deux gares. | Rami accepterait de vider les serres pour garder les familles dans la vallée. | Une équipe peut dévier le retour d’eau chaude. Deux équipes peuvent déplacer les arbres. |
| Syndicat des Quais | Ivo veut assurer un trajet à toutes les familles. | Maud veut garder des places abordables pour les habitants, quitte à contrôler le passage des marchandises. | Une équipe peut ouvrir la voie de service. Deux équipes peuvent réquisitionner la benne. |

Le [profil des factions](../assets/factions.json) décrit les personnes, moyens et décisions. Le [catalogue des héritages](../assets/heritage.json) relie les traces à une nouvelle expédition. Modifier le monde ne donne jamais par défaut la connaissance de l’événement à chaque habitant.

## Essayer quatre histoires à partir du même sauvetage

Depuis le dossier du skill, exécuter les commandes souhaitées. Le registre est un document fictif affiché en gare. L’option `--publier` modélise son affichage, sans transfert externe.

```sh
python scripts/heritage.py --choix serres --bref
python scripts/heritage.py --choix quais --faire contourner
python scripts/heritage.py --choix absence --faire marcher franchir
python scripts/heritage.py --choix serres --publier --faire relayer
```

- **Chauffer.** Le relais thermique évite la marche jusqu’au levier. La voie normale passe encore sur le pont. Si Maud prend la direction du Syndicat, le péage finit par faire naître une école de portage sur le sentier.
- **Rouvrir.** Le laissez-passer donne accès à la bretelle du funiculaire. Les voyageurs peuvent contourner le pont. Si Rami ferme le marché des semences, les premiers noyaux arrivent clandestinement sous les banquettes. Après cinq ans, le verger accueille les plants fragiles.
- **Partir.** Le gel emporte l’accumulateur. Les deux factions convoitent le même treuil. Le camp devancé peut encore agir autrement. Les deux assemblées basculent, le marché se ferme et un quartier indépendant finit par obtenir sa gare.
- **Afficher la feuille au septième jour.** Les délégués apprennent qui a effectivement participé au secours. Ils peuvent éviter la scission et partager des ressources. Le nouveau droit de passage ne remplace jamais l’accumulateur perdu.

Ces suites sont des scénarios éditables. Une dépense plus forte, une équipe absente, un témoin manquant ou une direction différente peuvent modifier les projets réalisables. Ne pas imposer de réconciliation pour récompenser la recherche de toutes les preuves.

## Résoudre une échéance

Le [moteur politique](../scripts/factions.py) s’appuie sur [la chronologie de la V2](memoire.md). La région suit six échéances au jour zéro, au lendemain, à la semaine, au mois, à un an et à cinq ans. Une échéance est un point de décision. Les événements différés du monde se produisent également entre ces dates.

1. Appliquer les changements déjà programmés, puis l’éventuelle intervention du joueur. Un choix doit être explicitement autorisé ce jour-là.
2. Préparer les projets de tous les groupes à partir du même état. Filtrer les prérequis, les moyens manquants et les connaissances nécessaires. Pour un secret, exiger `sait` en plus d’une condition sur le monde. Une hypothèse n’équivaut pas à une preuve.
3. Classer chaque proposition par sa priorité de situation augmentée du poids que la direction accorde à sa cause. À égalité, l’identifiant du camp puis celui du projet départagent les prétendants. Un changement de direction modifie les arbitrages futurs.
4. Vérifier de nouveau les conditions avant l’engagement. Si une ressource commune a disparu, inscrire la tentative comme « devancé » et laisser une autre possibilité au camp. Débiter seulement le projet retenu. Chaque groupe dispose d’une seule initiative réussie par date.
5. Conserver les actes, leurs dates, les réserves, les dirigeants et les sources de chaque témoignage. En cas d’erreur d’application, annuler toute l’échéance. Une initiative rendue possible par une autre faction en cours de tour pourra être proposée à une échéance ultérieure si elle est inscrite dans le calendrier.

La simulation utilise des projets écrits et des poids déclarés. Elle n’invente pas de ressources, de personnages, de terrains, de déplacements physiques ou d’actions hors catalogue.

### Adapter à une nouvelle région

- Déclarer un `monde` au format de [la mémoire](memoire.md), avec un identifiant de version propre au jeu. Décrire ce que chaque groupe veut, le prix qu’il refuse de payer et l’activité de ses membres lorsque le joueur ne vient jamais.
- Définir `jours` comme une série croissante d’entiers à partir de zéro, puis `factions`. Une faction contient `nom`, `projet`, `chef`, `reserve` et `conseils`. Chaque dirigeant figure dans les habitants et son conseil associe une préférence entière à chaque cause de son camp.
- Répartir exactement les actions du monde entre `interventions`, de l’identifiant à la date, et `initiatives`. Une initiative contient `camp`, `jour`, `priorite`, `cause` et éventuellement `depense`, `recette`, `succession`. Pour une ressource contestée, la condition `si` doit exiger le fait et `retire` le consommer. Les stocks privés sont distincts.
- Donner aux divisions internes une expression jouable. Un conflit de travail peut fermer un quai, ouvrir un relais ou déplacer un atelier. Une succession ne transfère pas automatiquement les secrets. Écrire la remise d’un carnet ou un témoignage si la personne qui reprend le poste doit savoir.
- Pour une guerre, faire circuler l’information par les éclaireurs, réfugiés et intendants. Décider quelle force protège réellement le territoire et d’où viennent ses vivres. Pour un quartier détruit, prévoir une possibilité de reconstruction, son coût et un usage qui change après les travaux.

## Faire jouer une récompense

Le [lecteur d’héritages](../scripts/heritage.py) croise le fait encore actif et la trace de son attribution. Une entrée contient un nom de `gain`, sa `capacite`, son `origine`, l’action ou l’événement faisant `preuve` et la commande qu’il `ouvre` au départ de la prochaine mission. Décrire qui remet la récompense et par quel moyen elle fonctionne. Un accès n’est utile que si la porte existe encore.

Une première vérification examine tous les gestes du catalogue. Une autre retire les voies qui demandent un avantage absent de la partie, puis contrôle que les trajets restants aboutissent. Enfin, retirer le gain seul doit faire disparaître précisément sa commande. Le chemin manuel doit rester possible avec un inventaire vide. Le registre est relu sans verser deux fois le même gain.

Cette convention couvre les récompenses persistantes, avec une commande au point de départ. Exprimer une récompense consommable ou une interaction acquise en cours de mission dans un graphe distinct avec `ajoute` et `retire`. Une récompense narrative peut simplement devenir un détail du décor ou une ligne de dialogue. Éviter de créer un pouvoir pour justifier chaque détour.

## Transmettre une histoire sans donner raison aux rumeurs

Associer un `auteur`, un `jour`, un `fait` attesté, un `theme`, une `lecture`, un `mode` et un `texte` à chaque témoignage. Retrouver la mémoire du témoin au jour exact du récit. Une pièce communiquée plus tard ne justifie jamais un savoir antérieur. Les modes peuvent distinguer un souvenir, une tribune, une hypothèse, un extrait d’archive ou une légende.

Les divergences signalent des lectures concurrentes du même thème. Elles ne désignent pas automatiquement un mensonge. Une voix peut interpréter un fait, le minimiser ou s’en attribuer le mérite. Le texte de la déclaration reste isolé des conditions du monde. Pour faire réagir une faction à la propagande, modéliser la **diffusion du récit** comme son propre événement avec destinataires et conséquences.

Rejouer les conséquences à l’aide du journal de décisions. L’exemple ci-dessous écrit un emplacement neuf. Le dernier appel conserve l’échéance de la sauvegarde. Incrémenter `monde.version` si les décisions ou les conséquences changent, puis migrer explicitement les parties anciennes.

```sh
python scripts/factions.py --choix serres --jusqua 1 --sauver hiver.json
python scripts/factions.py --reprendre hiver.json --intervenir 7=publier --jusqua 1825 --sauver printemps.json
python scripts/heritage.py --reprendre printemps.json --faire chauffer franchir
```

Pour un nouveau profil, utiliser `Region(profil)`, `region.avancer(action)`, `region.attendre(jour)`, puis `archive(region, catalogue)` et `recompenses(region, catalogue)`. L’interface de commande de `heritage.py` et l’aide `epilogue(choix)` ciblent l’exemple Contrepoids. La bibliothèque n’écrit aucun fichier sans option explicite.
