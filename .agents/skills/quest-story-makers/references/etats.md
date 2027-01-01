# États du récit et contrôle du modèle

## En production

Utiliser les structures de mission et de sauvegarde existantes. Relever les identifiants, la scène de démarrage, les événements observables et les règles de migration du projet. Distinguer quatre choses qui peuvent arriver à des moments différents.

| Exemple de fait | Qui le conserve ? | Ce qu’il autorise |
| --- | --- | --- |
| La tôle a cédé | Monde | Traverser le hangar sans réactiver le leurre. |
| Le joueur a vu la charge | Savoir du joueur | Consigner le mouvement de la bête sans lui dévoiler la solution. |
| Le pilote a reçu le signal | Navigation du bac | Rejoindre la rampe et se mettre en attente si le signal cesse. |
| La bête est captive | État persistant du bassin | La conserver dans le bassin à la visite suivante. |

Valider le résultat que le monde permet déjà d’atteindre. Réconcilier la quête à l’entrée dans la zone, à la restauration d’une sauvegarde et après les événements importants. Ne pas dépendre exclusivement d’un déclencheur traversé dans le bon sens. Déclarer le propriétaire de chaque effet et appliquer ensemble changement d’état et attribution unique. Réconcilier les sauvegardes anciennes sans leur inventer une décision.

Tester l’interruption avant et après le moment irréversible, le retour en zone, l’ordre inversé, la répétition de l’événement final, la mort ou le départ d’un témoin, la progression parallèle et la reconnexion selon le jeu. Vérifier la réaction visible, les données persistées et la scène suivante. Raccorder le chemin réel utilisé par le joueur avant de déclarer l’intégration terminée.

## Maquette autonome

Pour une mission finie ou un fragment de campagne, partir de [sirene.json](../assets/sirene.json). Depuis le dossier complet du skill, exécuter avec Python 3.9 ou plus récent.

```sh
python scripts/parcours.py assets/sirene.json
python scripts/parcours.py assets/sirene.json --jouer
python scripts/parcours.py assets/sirene.json --json
```

Le mode interactif présente les événements sous forme de choix de lecture. Dans le jeu, la position du leurre et l’instant où le joueur coupe le signal déterminent le résultat. Les entrées chiffrées servent seulement à répéter une situation.

### Format JSON minimal

```json
{
  "depart": "quai",
  "faits": ["lu"],
  "scenes": {
    "quai": {
      "texte": "La craie est encore fraîche.",
      "actions": [
        {"id": "lire", "texte": "Lire le nom.", "vers": "quai", "sauf": ["lu"], "ajoute": ["lu"]},
        {"id": "appeler", "texte": "Appeler par son nom.", "vers": "reponse", "si": ["lu"]},
        {"id": "partir", "texte": "Prendre le bac.", "vers": "depart"}
      ]
    },
    "reponse": {"texte": "Une main se lève derrière les caisses.", "fin": true},
    "depart": {"texte": "Le quai s’éloigne.", "fin": true}
  },
  "regles": [
    {"scene": "reponse", "exige": ["lu"], "message": "Le nom doit être connu."}
  ]
}
```

- À la racine, déclarer `depart` et `scenes`. Lister les drapeaux booléens possibles dans `faits` et ceux déjà vrais dans `acquis`. Par défaut, les listes sont vides. Les clés des scènes sont uniques.
- Chaque scène contient un `texte` et soit des `actions`, soit `fin` à vrai. Chaque action porte un `id` unique dans cette scène, un `texte` et une destination `vers`. La rendre disponible si tous les faits de `si` sont présents et tous ceux de `sauf` absents. Appliquer `retire` et `ajoute` lors du passage. Les faits non modifiés persistent.
- Les `regles` vérifient les états visités. Cibler éventuellement une `scene` et filtrer par `si` ou `sauf`. Indiquer les faits qu’elle `exige` ou `interdit` et un `message`. Pour éviter un contrôle circulaire, ne pas conditionner une règle à la présence du fait qu’elle est censée garantir.
- Une sortie de mission, un refus définitif ou un échec assumé peuvent chacun constituer une fin. Pour une boucle sans fin par nature, borner la scène étudiée au prochain retour au camp ou changement de cycle.

### Lire les résultats

L’outil explore chaque paire distincte de scène et de faits depuis le départ. Il remonte ensuite les transitions depuis toutes les fins. Une scène accessible avec et sans un indice compte donc deux fois. Une boucle reste autorisée quand une sortie est possible. Le contrôle ne prouve pas qu’un joueur choisira cette sortie.

Le code de retour `0` signifie que le graphe contrôlé ne présente aucune erreur. Relire les alertes sur les effets identiques ou les règles jamais déclenchées. `1` indique une impasse, un état sans issue, un contenu inaccessible ou une règle violée. `2` indique des données invalides ou une exploration interrompue, notamment à la limite de 25 000 états, réglable via `--limite`. Corriger la cause et relancer. Un chemin de reproduction est donné si l’état est accessible.

Le modèle ignore les événements omis, la vraie géométrie, le temps continu, les performances, le réseau et la sauvegarde du moteur. Isoler les moments critiques et les vérifier en jeu. Ne pas convertir le résultat en note de qualité narrative.
