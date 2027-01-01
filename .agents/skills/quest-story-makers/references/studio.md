# Concevoir à partir d’un geste, vérifier dans le jeu

Au phare, le joueur essaie un miroir. Le rayon dérape, traverse le plafond et éclaire du givre sur les ailes d’un avion. En bas du bâtiment, quelqu’un tape sur un treuil. Le joueur connaît maintenant les deux bénéficiaires de la chaleur. Que fera-t-il de la seule charge qui lui reste ?

Un geste simple suffit à porter une histoire si le joueur en comprend le risque et peut imaginer sa propre solution. Avant de multiplier les objectifs, essayer de supprimer le donneur de mission, le journal et la prime. Rejouer l’instant où l’action devient désirable.

## Partir du projet

Depuis la racine du guide, exécuter au besoin les commandes suivantes en remplaçant le chemin par celui du projet à lire.

```sh
python scripts/ancrage.py ../mon-jeu
python scripts/ancrage.py ../mon-jeu --source docs/bible.md --source game/player.js --source game/mission.js
python scripts/ancrage.py ../mon-jeu --profil ../mon-jeu/identite.json --limite 96
```

Le [lecteur](../scripts/ancrage.py) croise les fichiers narratifs, points d’entrée de code, README et bibles repérés. Il lit le texte localement. Un projet atypique peut fournir explicitement ses sources. Les tests ne votent pas. Les déclarations d’identité sont conservées à part. Le résultat cite les termes connus, le fichier et la ligne. Les preuves textuelles restent faillibles, notamment face aux négations complexes et au code inutilisé. Ouvrir les passages retenus et confirmer les commandes dans une partie ou un test du système concerné.

Deux groupes de signes doivent être représentés pour proposer chaque [angle](../assets/empreintes.json). Deux sources de natures distinctes dont le code donnent un appui croisé. Un dossier incomplet, une lecture refusée, un conflit entre profils ou une égalité en tête laissent l’orientation indécise. Les interdits déclarés restent prioritaires. Contrôler ensuite le rôle, les verbes, le lieu et la loi du monde avec [le profil du jeu](identite.md).

| Angle de départ | Ce qui change dès la première action | Épreuve à tenter |
| --- | --- | --- |
| Traque rituelle | Le rival peut lire la piste que l’on brouille | Épargner la proie et observer le clan |
| Opération de secours | Le guide de la navette est aussi le seul porteur disponible | Réaffecter le guide durant le repli |
| Survie itinérante | La remorque cédée manque au camp suivant | Partir avant le retour du groupe |
| Exploration de seuils | L’objet envoyé en éclaireur revient vieilli | Fermer le passage depuis l’autre rive |
| Enquête spectrale | Un témoin peut contredire le lieu restauré | Éprouver une seconde interprétation |
| Équipage blindé | Le pilote dépend du seul poste qui voit la sortie | Couper l’interphone et essayer une autre coopération |
| Poursuite temporelle | Le détour passé modifie le point d’interception | Repasser par la même rue après le saut |
| Comédie d’imposture | Une maladresse peut servir d’alibi | Masquer un geste par un salut devant témoin |

Prendre un mécanisme et le transposer dans la réalité du projet. Si l’équipe ne peut ni déléguer, ni déplacer une remorque, chercher ce qu’elle peut effectivement céder. Une capacité indisponible reste une proposition avec son coût.

## Cent scènes à éprouver

Les fiches Q001 à Q100 sont des créations originales. Le [corpus documenté](corpus.md) conserve ses propres identifiants. Les commandes suivantes donnent une recherche locale, une fiche complète, un protocole de repérage et l’Atlas autonome.

```sh
python scripts/repertoire.py --famille Livraisons
python scripts/repertoire.py Q007 --details
python scripts/repertoire.py Q051 --reperage
python scripts/atlas.py Atlas-V6.html
```

| Famille | Fiches | Entrée en jeu |
| --- | --- | --- |
| [Principales](../assets/missions-01.json) | Q001–010 | Garder le faisceau sur un récepteur avant de lâcher la chaleur |
| [Secondaires](../assets/missions-02.json) | Q011–020 | Faire galoper un cheval de lumière sur les façades du marché |
| [Enquêtes](../assets/missions-03.json) | Q021–030 | Confondre l’auteur d’une fausse piste avant la disparition d’une preuve |
| [Traques](../assets/missions-04.json) | Q031–040 | Devancer la pluie à cheval pour suivre des traces lumineuses dans la lave |
| [Infiltration](../assets/missions-05.json) | Q041–050 | Se fondre dans le balancement des porteurs d’une statue |
| [Survie](../assets/missions-06.json) | Q051–060 | Déplacer une cloche qui attire les marcheurs de vase |
| [Exploration](../assets/missions-07.json) | Q061–070 | Répondre à une silhouette sur la falaise en déployant son aile |
| [Diplomatie](../assets/missions-08.json) | Q071–080 | Équilibrer le pont à bascule avec les marchandises des deux camps |
| [Compagnons](../assets/missions-09.json) | Q081–090 | Rester plein gaz pendant qu’Isa déplace son poids dans le panier |
| [Livraisons](../assets/missions-10.json) | Q091–100 | Maintenir une dérive sur du sel friable avec une lentille en charge |

Chaque fiche précise le personnage, le rôle jouable, l’univers, le lieu, le déclencheur, deux signes dans le monde, le désir d’un PNJ, une réplique, un geste, son obstacle, deux voies et leurs effets au retour. Elle prévoit aussi l’échec, la reprise, une trace persistante, l’inaction, la couleur émotionnelle, deux besoins de production et deux essais.

### Éprouver le guidage sans interface

1. Poser les deux signes dans le lieu, à des distances réalistes. Retirer le marqueur. Garder les options d’accessibilité demandées par la personne.
2. Cacher un signe et observer où la personne va, ce qu’elle regarde et ce qu’elle essaie. Inverser les signes avec une personne qui ne connaît pas la scène. Deux signes visuels peuvent partager le même angle mort.
3. Une fois la décision prise, demander quels indices ont permis de prévoir le résultat. Si le revers est incompréhensible, rendre la relation physique lisible avant le choix. Exemple au phare, laisser suivre le rayon avant le tir.
4. Supprimer l’un des trajets et vérifier la reprise avec [la passerelle de niveaux](passerelle.md). Retester après chargement et après départ du PNJ.

### Jouer les scènes étendues

L’onglet **100 originales** permet de choisir, de passer son chemin ou de simuler le revers de chaque fiche. C’est une lecture interactive de la structure. Les scènes suivantes ajoutent de véritables règles.

- **Les Détroits de verre**, Q001 à Q003 dans le navigateur. A change d’étage, B et C renvoient le faisceau. Utiliser les flèches et S ou les commandes tactiles. Le sonar révèle la carte jusqu’au mouvement suivant. Les appels répétés attirent le patrouilleur. La tour inverse l’orientation de la lanterne. La sauvegarde reste dans le navigateur si le stockage local est disponible. L’essai direct de la finale démarre sans avantages.
- [Le virage des fantômes](instruction.md), Q021. Collecter les témoignages dans son ordre, contredire un alibi, perdre une preuve et étayer une accusation.
- [La cloche des grèves](initiatives.md), Q051. Provoquer la crise, la laisser évoluer, confier le travail à une équipe, secourir les retardataires ou intervenir soi-même.
- [Les ailes de sel](finale.md), Q091. Mettre à l’épreuve les acquis sans dépendre d’un détour facultatif. Composer aussi une succession d’émotions pour plusieurs missions.

### Observer avec accord

Dans les deux onglets de la V6, ouvrir **Test de jeu local**. Expliquer le relevé, laisser la personne accepter et garder désactivé si elle ne le souhaite pas. L’observation enregistre seulement numéro, scène, événement autorisé et millisecondes relatives. Le journal reste en mémoire. L’arrêt suspend les événements, la purge et le rechargement les effacent. L’export crée un fichier local à conserver ou supprimer séparément. La progression du jeu est indépendante.

```sh
python scripts/observatoire.py observations-detroits.json
python scripts/essai_studio.py Atlas-V6.html
```

Le [bilan](../scripts/observatoire.py) sépare les fichiers d’automatisation déclarés par le navigateur et les fichiers d’essai, sans garantir la provenance d’un fichier modifié. Il indique l’attente avant le premier geste par séquence, les reprises, détours, dialogues passés, retours et réponses à une question sur la conséquence. Le bouton « Poursuivre ma route » enregistre l’inaction. Un départ explicite en cours de jeu est distinct d’une fermeture sans trace. Un détour vers l’ouest est un indice à relire. Le temps comprend la lecture et les interruptions. Aucun de ces éléments ne prouve l’ennui ou l’intérêt.

Le [test navigateur](../scripts/essai_studio.py) demande Playwright et Chromium ou Chrome. Il rejoue les dix combinaisons de traversée, les 200 retours et 100 absences, vérifie la reprise après rechargement, les contrôles tactiles, le consentement, le fichier exporté et sa purge. Les réponses d’un automate ne constituent jamais un avis de joueur.
