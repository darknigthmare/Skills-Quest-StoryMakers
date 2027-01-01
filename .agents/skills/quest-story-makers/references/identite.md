# Reconnaître le jeu et faire naître une histoire

## Partir du projet ouvert

Commencer par une minute de jeu typique. Qu’est-ce que cette personne sait faire, qui attend quelque chose d’elle et comment le lieu résiste-t-il ? Dans une simulation de conduite, une pente givrée peut suffire. Dans un jeu d’enquête, la même pente devient un témoin si un véhicule y a laissé une trace impossible. Garder la version utile au projet.

Depuis le dossier du skill, exécuter au besoin les commandes indépendantes ci-dessous.

```sh
python scripts/identite.py . --source assets/identite.json --source assets/histoires.json
python scripts/identite.py "../mon-jeu"
python scripts/identite.py "../mon-jeu" --source BIBLE.md --source game/mission.js --profil mon-profil.json --besoin scene.json
```

Le [lecteur](../scripts/identite.py) fonctionne localement et sans exécution du jeu. Sans chemin ciblé, il reprend les candidats de l’[audit de dépôt](direction.md), le README et les fichiers finissant par `identite.json` à la racine. Il privilégie les profils et les bibles avant le code. Limite initiale de 64 fichiers, modifiable par `--limite`. Les fichiers d’une autre extension ou d’un autre nom se sélectionnent par `--source`. Les chemins ciblés sont relatifs au jeu. Les chemins de `--profil` et de `--besoin` sont relatifs au dossier courant ou absolus.

Chaque correspondance du petit lexique français et anglais livre un terme normalisé avec son axe, son fichier et sa première ligne par fichier. Lire autour du repère. « On ne sait plus piloter » contient bien le mot « piloter ». Une hypothèse, un commentaire ou une plaisanterie de PNJ ne crée aucune capacité. Examiner aussi les axes sans indice. Aucun besoin d’ajouter un profil à un jeu pour consulter ces repères.

| Question de direction | Sources à comparer avant d’affirmer | Erreur à prévenir |
| --- | --- | --- |
| À quelle époque et selon quelles lois ? | Chronologie, état de sauvegarde, architecture et technologies disponibles | Rétablir un réseau coupé sans cause |
| Qui habite ici, que respecte-t-on ? | Groupes, espèces, rites, interdits, statut des visiteurs, dissidences | Prêter une opinion unanime à une population |
| Quel rôle le joueur défend-il ? | Gestes réellement accessibles, responsabilité professionnelle, réputation | Confier au pilote une action que seul l’aiguilleur peut accomplir |
| Quel ton le jeu supporte-t-il ? | Exemples de scènes livrées, réaction à la perte, humour, violence, âge visé | Forcer le pathos sur une rencontre légère |
| Quel plaisir mérite ce détour ? | Observation d’un essai, trace moteur, outils déjà débloqués | Répéter une transaction pour alimenter artificiellement le journal |

## Déclarer ce qui est établi

Adapter [le profil de Contrepoids](../assets/identite.json) à ce que les sources soutiennent. Garder l’emplacement exact des preuves dans les notes du projet. Les valeurs d’exemple sont propres à cette fiction. Un profil complet comporte `titre`, un objet `canon` de règles textuelles stables et quatre listes `roles`, `verbes`, `lieux` et `registres`. Ajouter éventuellement `interdits`. Représenter les alliances ou ressources qui changent par des faits du monde.

La présence de deux profils divergents impose de vérifier la portée et la version de chacun. Pour évaluer un besoin, déclarer seulement les contraintes demandées. Exemple d’une mission qui supposerait une technologie incompatible avec Contrepoids.

```json
{
  "roles": ["pilote"],
  "verbes": ["téléportation"],
  "canon": {"energie": "plusieurs accumulateurs indépendants"},
  "themes": ["sauvetage"]
}
```

Une interdiction ou une contradiction identifiée rend l’idée incompatible. Un verbe, un lieu, un registre, un rôle ou une loi sans source demande vérification. Les thèmes facultatifs sont confrontés aux interdits. La comparaison normalise casse et accents sur les valeurs et vérifie les clés telles quelles. Elle exige une déclaration structurée et n’interprète pas les synonymes ou la logique d’une scène en prose. Code 0 pour un profil lu sans divergence sur le périmètre et, s’il est demandé, un besoin compatible. Code 1 pour un désaccord ou une capacité non documentée. Code 2 pour une simple liste d’indices, une lecture partielle ou des données invalides.

## Faire évoluer le monde

Dans Contrepoids, la cabine transporte des évacués des Hautes-Serres vers les Quais. Une fois la vallée sauvée, l’unique accumulateur alimente les cultures ou la reprise du trafic. Choisir la branche `serres` ou `quais`. La [banque](../assets/histoires.json) assemble des scènes écrites et des conditions explicites. Une autre fiction exige ses propres situations et un socle correspondant. Le [générateur](../scripts/histoires.py) s’arrête si le profil contredit ce socle.

```sh
python scripts/histoires.py serres --graine 42
python scripts/histoires.py quais --graine 42 --nombre 1 --graphe depart.quest.json --carnet episode.campagne.json
python scripts/parcours.py depart.quest.json --jouer
python scripts/direction.py episode.campagne.json
```

Le graphe conserve une approche facultative et les issues proposées. Le carnet représente les chemins d’un épisode pour l’audit de direction. Les fichiers de sortie doivent être nouveaux. Le choix de la première mission du lot reste stable avec la même banque, le même profil, le même état, la même version de Python et la même graine.

### Une suite qui dépend du joueur

Avec la banque fournie, la première proposition des Quais à la graine 42 est **Sur la voie du retour**. Libérer de la place dans le fret pour un réparateur exige de larguer des patins. Ceux-ci restent suspendus au-dessus du torrent. La récupération des patins devient la seule mission de reprise. Les trois solutions retirent le blocage des départs. Le journal conserve la cause de l’arrêt. Essayer aussi l’issue `ralentir` dans une autre sauvegarde. Le passage par le toit sauve le matériel et provoque une demande d’arrêt permanent.

```sh
python scripts/histoires.py quais --graine 42 --nombre 1 --issue larguer --sauver vallée.json
python scripts/histoires.py --etat vallée.json --nombre 1
```

Les clés d’issue sont données dans `contrats[0].issues`. Ajouter `--aider` pour consacrer une ressource à l’approche et ouvrir la voie `renfort`. Une reprise avec `--etat` remplace l’état initial. La commande refuse de réécrire un fichier. Code 0 si le nombre demandé est atteint, 1 si le réservoir est insuffisant, 2 pour une erreur. Ne jamais combler une place vide par un simple changement de noms.

## Écrire ses propres possibilités

- **Monde.** Dans `etats`, séparer `faits`, `liens` entre −3 et 3, `stock` en quantités entières et `memoire` des épisodes résolus. Inscrire dans `exclusifs` les faits qui ne peuvent coexister. Rendre explicites saison, routes, faune, usages locaux et passé des protagonistes. Limiter les données à ce qui infléchit vraiment une scène.
- **Approche.** Un phénomène observable donne un moyen coûteux d’obtenir du renfort. Définir `texte`, `aide`, `verbe`, `cout` comme clé d’une unité de stock et `effet`. Si le stock est épuisé, supprimer le détour exigeant cette ressource. Tester chaque combinaison dans son lieu et à l’heure annoncée.
- **Crise.** Pour chaque situation, écrire un `titre`, une `accroche` perceptible, un `geste`, son `verbe` et la tension concrète dans `delai`. Ce dernier décrit l’enjeu sans lancer de minuteur caché. Nommer `lieu`, `ton`, `famille` et `approches` compatibles. Pour les deux types de modules, `si` exige tous les faits, `sauf` les exclut et `minimum` demande une relation déjà atteinte.
- **Décision.** Donner au moins deux options directes et une voie `renfort`. Chacune comporte `action`, `verbe`, `consequence`, un `fait` distinct et éventuellement les changements de `liens`. Un bénéfice concret peut avoir une contrepartie sans que chaque choix se transforme en tragédie.
- **Diversité.** Écarter les épisodes joués, les effets déjà produits, les contradictions, les lieux ou gestes absents, les contacts indisponibles et les prérequis manquants. Comparer les quatre derniers épisodes et les offres du lot. Pénaliser dans l’ordre les ressemblances de famille, de verbe et d’approche, en donnant davantage de poids au récent. La graine départage les candidats également pertinents.
- **Raccord.** `generer(banque, profil, etat, graine, nombre)` expose aussi les causes des exclusions. `appliquer(etat, contrat, issue, aider=False)` retourne un nouvel état. Régénérer les offres à chaque modification. Les contrats et sauvegardes sont des données de travail locales, sans validation réseau ou autorité multijoueur. En moteur, conserver le monde et la sélection du contrat côté autorité et vérifier les commandes reçues.

Avant de promouvoir une intrigue, jouer le détour, son refus et la réponse tardive de l’autre faction. Si les trois chemins donnent le même souvenir malgré des noms différents, réécrire le geste ou retirer la variante.
