# Diriger la campagne et auditer le jeu livré

## Du projet au parcours

Commencer par le dépôt réellement ouvert et ses instructions. Repérer l’entrée du jeu, le journal, les déclencheurs, l’inventaire, les scènes, les textes localisés, les sauvegardes et les tests. Recouper ceux qui correspondent au même événement. Un objectif présent dans un document mais absent du moteur reste une hypothèse à vérifier. Garder la branche et la révision examinées. Si seul un extrait est disponible, donner les chemins couverts.

Pour une bible de jeu longue, tenir une table par acte avec une ligne par expérience distincte. Noter le premier geste, l’événement attendu, le personnage qui en paiera le prix et la dernière occasion d’en comprendre la cause. Relier prologue, missions secondaires et extensions par leurs **effets**. Un DLC doit expliciter ce qu’un joueur ayant sauté une extension précédente peut savoir. Prévoir une voie sans compagnon facultatif.

Dans le dossier du skill, exécuter au besoin les essais suivants.

```sh
python scripts/direction.py assets/amarres.campagne.json
python scripts/depot.py . --contrat assets/controle.json
python scripts/depot.py "../mon-jeu"
```

Le [carnet de bord](../assets/amarres.campagne.json) propose sept séquences pour une campagne, avec une fin de base et une entrée optionnelle vers une extension. Le [scénario jouable](../assets/terrain.json) approfondit un épisode sous la forme d’un modèle autonome. Le premier vérifie les raccords entre missions. Le second permet de jouer les manœuvres, de rater une déduction ou de provoquer une rivalité. Leurs granularités diffèrent. Comparer les intentions avant de transférer une condition d’un fichier à l’autre.

## Construire un carnet par acte

Copier la structure du carnet dans un fichier de travail propre au projet. Renseigner seulement des conditions réelles. Un oubli de champ facultatif laisse un aspect non évalué.

| Champ | Sens et piège à éviter |
| --- | --- |
| `titre`, `verbes`, `acquis` | Nom de l’arc, vocabulaire des gestes pris en charge, faits disponibles au départ. Tester l’équipement perdu après le prologue. |
| `canon`, `alias` | Attributs stables et correspondance du nom employé à l’identité canonique. Éviter les chaînes d’alias. |
| `missions` | Liste d’objets avec `id` unique, `strate`, `ton`, `tension` de 1 à 5, `enjeu` et `voies`. `fin` termine le parcours après la mission. |
| `apres`, `exclut`, `besoins` | Missions toutes achevées, missions incompatibles déjà jouées, faits requis. Les missions ne se répètent pas dans ce format. Pour les contrats récurrents, modéliser une occurrence représentative avec l’état du monde. |
| `annonce`, `paie` | Fils ouverts et résolus, par exemple « propriétaire du navire vide ». La résolution se fait avant les nouvelles annonces. Garder une accroche intentionnelle de suite hors des promesses à tenir dans cet acte. |
| `voies` | Objet par méthode avec `id` local, `gestes` dans l’ordre et éventuellement `si`, `sauf`, `retire` et `donne`. L’auteur doit déclarer quelles voies devraient être disponibles. |
| `savoir`, `dit` | Identité vers liste d’informations apprises puis mobilisées. Un mensonge conscient se modélise par la connaissance de ce qu’on cherche à cacher. Pour un échange où l’ordre des révélations compte, séparer les deux scènes. |
| `monde` | Attributs du monde à comparer au canon, jamais une opinion rapportée. |
| `choix`, `variante` | Présenter une conséquence annoncée et décrire sa marque concrète. Une réplique de couleur n’exige aucune bifurcation. |
| `trajet`, `evolution` | Secondes de déplacement et ce qui s’y joue. Au-delà de 90 secondes sans évolution documentée, une alerte invite à mesurer. La durée seule ne décide rien. |
| `recompense`, `plafond`, `sauvegarde` | Valeur, repère économique du projet dans la même unité et faits effectivement conservés. Comparer ensuite les données chargées en jeu. |

Le parcours commence sans mission terminée. Une mission devient possible dès que ses dépendances et une voie sont ouvertes. Toutes les permutations distinctes sont explorées, y compris les fins prises avant un détour. L’état conserve les missions passées, les faits actifs, la mémoire, les fils ouverts et les deux dernières séquences. Un exemple par anomalie suffit pour rejouer. Plusieurs parcours peuvent converger. La limite de 30 000 états interrompt le calcul, sans verdict partiel. Ajuster avec `--limite` ou tester les actes séparément, avec plusieurs états d’entrée. Un récit en boucle relève de [parcours.py](../scripts/parcours.py).

### Ce que décide la direction narrative

Trois fortes tensions consécutives peuvent être voulues. Comparer la fatigue demandée par les commandes, la pression fictionnelle et la durée sans point sûr. Un dialogue en pleine infiltration peut être plus tendu qu’un duel d’entraînement. Si deux missions partagent leurs gestes, masquer les noms et comparer les décisions. Transporter une sculpture qui dépasse du camion et transporter un passager qui refuse les tunnels imposent des lectures différentes de la même carte.

- **Rupture d’arc.** Essayer le joueur qui rejoint l’extension directement, celui qui a perdu son équipier et celui qui a résolu le mystère à l’avance. Distinguer une révélation absente d’un rappel volontairement discret.
- **Rythme.** Après une fuite, donner par exemple le contrôle de l’amarrage. Un équipier ouvre la cabine avec le geste appris au prologue. Si la menace n’a jamais cessé, l’arrivée au port peut rester nerveuse.
- **Fausse variation.** Remplacer une troisième poursuite par une interception qui exploite les habitudes apprises sur les deux premières. Laisser la poursuite comme issue de secours.
- **Reprise.** Recharger avant et après le choix, puis ouvrir le DLC. Observer le monde, le journal, les dialogues, l’économie et l’accès au contenu. Ajouter le trajet fautif aux tests de régression.

## Audit d’un dépôt

Le [lecteur](../scripts/depot.py) ne lance aucun code du projet et n’écrit aucun fichier. Il localise les candidats d’après leurs noms, ignore les dépendances usuelles et lit automatiquement les fichiers `*.campagne.json` et `*.quest.json` compatibles. Un fichier de jeu non reconnu reste à examiner. Un nom de fichier générique peut échapper à l’inventaire. Les fichiers texte doivent être en UTF-8 et ne pas dépasser 2 Mo chacun.

Pour inclure une autre structure, reprendre [le contrat local](../assets/controle.json). Les chemins des données sont relatifs à la racine analysée, même si le contrat reste en dehors. Les données explicites remplacent la sélection automatique. L’agent prépare les correspondances une fois à partir du format du jeu. Adapter le lecteur local au besoin sans imposer de dépendance au projet.

- `campagnes` contient les chemins des carnets d’actes. `missions` contient les chemins des graphes de [mission](etats.md).
- `attentes` associe un `motif` à un `fichier`. Utiliser `chemin` et `valeur` pour un pointeur JSON, par exemple `/missions/0/id`. Utiliser `contient` pour chercher un extrait littéral d’une ligne dans les autres formats. Les lignes commentées usuelles sont ignorées, les titres Markdown sont lus. Une occurrence est un indice à vérifier, un renommage peut provoquer une fausse alerte.
- `traces` réunit `fichier`, suite des `actions` et chemin de la `trace` observée. Le [format d’échange](liaisons.md) exige l’état après chaque geste. Un parcours d’essai synthétique vérifie le lecteur. Conserver séparément les captures moteur et les observations de joueurs.

### Réparer sans inventer

Une priorité 0 concerne l’accès, les états perdus ou un écart de trace. Une priorité 1 demande une correction de continuité ou une vérification de source. Une priorité 2 invite à rejouer le passage avant d’en changer le rythme ou la récompense. Les codes de sortie sont 0 sans priorité 0 ou 1 sur le périmètre lu, 1 avec diagnostic à traiter et 2 si une exécution est invalide ou si l’inventaire ne produit aucun élément contrôlable.

Dans le rapport final, donner pour chaque problème le chemin, la ligne ou l’identifiant, la route minimale ou un témoin concret, la différence observée, la correction et le test de reprise. Après accord pour modifier le jeu, corriger la condition ou la donnée responsable dans sa source d’autorité, régénérer les données dérivées par le procédé du projet et relancer les mêmes trajets. Préserver les anciennes sauvegardes. Une recherche de texte n’établit ni l’absence d’une fonctionnalité ni l’émotion ressentie.
