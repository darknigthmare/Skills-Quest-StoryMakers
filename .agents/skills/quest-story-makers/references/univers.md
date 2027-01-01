# Situer une mission dans un jeu

Une passeuse a un seul jeton. L’aller direct jusqu’au bac le consomme. Or le bac ne repartira qu’avec l’amarre gardée à l’écluse. Une quête qui lui ordonne de ramener les verriers doit donc vérifier le retour **avant** de l’envoyer à bord. Le [profil fictif du dernier bac de Brume](../assets/univers-exemple.json) permet de reproduire ce cas.

## Trois lectures, trois usages

Depuis le dossier du guide, donner au [lecteur](../scripts/univers.py) la racine locale du projet. Les options `--source` sont relatives à cette racine et se répètent. Le profil de contrôle et le besoin sont des fichiers locaux fournis explicitement. Les chemins de ces deux fichiers sont relatifs au dossier courant ou absolus. La commande exclut le fichier de besoin des preuves. Dans un script Python, donner son chemin à `analyser(..., exclure=[chemin])` ou conserver le besoin en dehors du dépôt.

```sh
python scripts/univers.py ../jeu --synthese
python scripts/univers.py ../jeu --source docs/monde.md --source jeu/commandes.gd --source jeu/carte.json
python scripts/univers.py ../jeu --profil mon-univers.json --besoin scene.json
```

- **Repérage.** Sans profil, commencer par localiser les contraintes et la provenance des éléments candidats. Les documents, commandes, fonctions et tests sont lus en texte. Le programme ne lance ni le jeu, ni les tests du projet.
- **Consolidation.** Ouvrir les passages retenus, choisir la version, le lieu et la période qui régissent la scène. Si des lois appartiennent à deux groupes différents, préciser leur portée dans la clé, par exemple « entrée des verriers » et « entrée des bateliers ». Une croyance de PNJ, une proposition ou une ancienne branche doit rester identifiée comme telle.
- **Vérification.** Tester le besoin avec et sans l’acquis facultatif, après le départ d’un personnage, puis au retour. Pour les verbes exigeant de la précision, régler l’entrée réelle, constater ce qu’elle fait dans le jeu et garder ce résultat avec la version testée.

Le rapport détaillé contient des informations de projet, notamment des noms, des règles, des chemins et des dates. Le garder dans le projet. `--synthese` produit uniquement des compteurs et des statuts. Vérifier que même ces chiffres peuvent être divulgués avant de les partager. Le lecteur travaille localement sans accès réseau.

## Lire la bible et le temps du monde

Un document Markdown peut affirmer une règle ou dater un événement sans format de fichier supplémentaire. Exemple à adapter dans un dossier de jeu.

```text
Règle marée = descendante
Canon accès du port : ouvert
2041-05-08 — crue
2041-05-09 — arrivée des verriers
Action : fixer_cable
```

Une loi explicite est sourcée par fichier et numéro de ligne. Pour le JSON, le champ `pointeur` situe exactement l’élément et `ligne` vaut `null`. Une phrase libre portant sur une interdiction, une coutume, la perception ou un passage alimente les repères à relire. Le lecteur distingue les marqueurs de proposition les plus courants. Il ne comprend pas seul l’ironie, les variantes locales ni toutes les formulations narratives.

Les règles JSON sont des couples clé-valeur sous `regles` ou `canon`. Les comparaisons de règles normalisent accents et casse. Les identifiants de lieux, d’actions et d’événements gardent leur orthographe exacte. Deux valeurs différentes d’une même règle ou deux dates différentes pour le même événement sont signalées. Trancher la divergence dans les sources ou restreindre le périmètre à la continuité retenue.

Dans `chronologie`, décrire chaque événement par `id`, une `date` éventuelle et une liste `apres` d’événements antérieurs. On peut employer des années entières fictives, des dates calendaires AAAA-MM-JJ ou un ordre sans calendrier. Le lecteur signale une inversion d’ordre, un cycle et l’absence d’un événement cité. Deux événements de la même année peuvent avoir un ordre explicite sans date plus fine. Les documents de texte reconnaissent des années positives et dates en tête de ligne. Pour une année négative ou un ordre sans date, utiliser le JSON.

## Distinguer une action du joueur d’un nom dans le dépôt

| Niveau de l’indice | Ce qu’on peut en déduire |
| --- | --- |
| Test | Le symbole est appelé dans une source de test. L’issue du test et la jouabilité restent à établir. |
| Déclaré | La documentation, un fichier de données ou une signature nomme cette capacité. |
| Entrée | Une liaison de commande a été repérée pour cet identifiant. |
| Implémentation | Un corps de fonction paraît présent. Ce peut être un utilitaire ou une action de PNJ. |
| Confirmé | L’auteur du profil fourni séparément indique `confirme: true`. Réserver cette mention à un constat effectué sur la bonne version. |
| Interdit | Le profil exclut l’action. L’interdiction prime sur la présence d’une commande. |

Le niveau dominant résume les indices conservés. Une fonction isolée, un simple appel de test ou une liaison seule donnent **à vérifier**. Le contrôle accepte une entrée et un corps d’implémentation associés au même identifiant, ou une confirmation explicite. L’homonymie reste possible. Lire les deux passages et contrôler la plateforme, le personnage, les prérequis, le coût et le résultat. Un `confirme` placé dans un fichier de jeu découvert automatiquement n’a pas valeur de confirmation.

Les fichiers sont analysés par des heuristiques sur des formes fréquentes de fonctions JS, TS, Python, GDScript, Lua, C# et autres langages. Quelques entrées nommées sont reconnues, notamment `Input.is_action_pressed`, `GetButtonDown` et `BindAction`. Un fichier binaire, une macro, un gestionnaire dynamique ou une méthode générée peuvent exiger un profil explicite. Le nombre de symboles repérés ne mesure pas le nombre de commandes utilisables.

## Éprouver le trajet entier

Le [calcul de parcours](../scripts/cartographie.py) conserve le lieu, les moyens encore disponibles, les jalons visités et le passage éventuel par la destination. Il minimise le nombre de franchissements. Pour vérifier le temps du trajet, poursuivre avec [les mesures de niveau](passerelle.md).

- Une carte déclare des `lieux` et des `liaisons` orientées, chacune de `de` vers `vers`. Décrire le retour séparément s’il est possible.
- `requiert` liste les acquis à posséder. `consomme` retire des acquis obligatoirement présents. `donne` ajoute ceux reçus après passage. `interdit` empêche le passage quand un de ces faits est actif. Les acquis sont des drapeaux distincts. Pour deux tickets, nommer deux droits différents ou écrire un adaptateur de stock.
- `jalons` exige d’avoir visité les lieux indiqués. L’import `nodes/edges` traite `needs` de la même façon que Level Design Master. Un acquis portant le même nom qu’un lieu ne prouve pas sa visite.
- Les objets de connexions JS/TS simples, avec `from` et `to` littéraux, sont admis dans les données de carte. `gate: null` laisse le passage libre. Un identifiant de porte exige l’acquis correspondant. Vérifier dans le code quelle capacité ouvre réellement cette porte. Les connexions calculées ou trop complexes peuvent échapper au lecteur. Une condition non comprise sur un lien repéré laisse le trajet inconnu.
- Des fichiers de cartes aux lieux communs peuvent créer de faux raccourcis. Le lecteur demande alors une sélection de sources ou une carte consolidée. Une `carte` de profil remplace le graphe détecté. Les autres preuves demeurent séparées. La carte décrit une topologie, sans garantie sur les collisions ni sur la distance de saut.

Une destination atteinte avec retour bloqué apparaît par `atteinte: true` et `statut: bloqué`. Les `manquants` regroupent les obstacles observés dans la partie inaccessible du trajet. Ils peuvent concerner plusieurs chemins alternatifs. Ne jamais en faire une liste de collecte. Après 25 000 états, le résultat reste inconnu et il faut isoler la séquence utile.

## Reproduire le test de la passeuse

Enregistrer le besoin suivant dans un fichier de travail `scene.json`. `acquis` décrit l’état au départ. Les noms employés dans `apres` doivent déjà y figurer et ceux de `avant` doivent en être absents. Seuls les prérequis déclarés dans le besoin sont contrôlés.

```json
{
  "regles": {"entrée des verriers": "en silence"},
  "actions": ["fixer_cable"],
  "apres": ["arrivée des verriers"],
  "avant": ["départ du bac"],
  "depart": "quai",
  "arrivee": "bac",
  "retour": true,
  "acquis": ["crue", "arrivée des verriers", "jeton", "crochet"]
}
```

```sh
python scripts/univers.py . --source assets/univers-exemple.json --profil assets/univers-exemple.json --besoin scene.json
```

Le profil explicite est chargé une seule fois. Avec le crochet, le trajet passe par l’atelier et l’écluse, récupère l’amarre puis permet le retour. Enlever le crochet laisse l’aller direct au bac accessible mais interdit le retour. Si le départ du bac est déjà enregistré, la mission arrive trop tard. Le bon changement d’écriture est alors de préparer une scène à l’autre rive ou de fermer la proposition.

## Comprendre les limites

Le statut du périmètre vaut `lu`, `vide`, `partiel` ou `conflit`. Un besoin reçoit `compatible`, `à vérifier` ou `incompatible`. Un besoin vide ou un périmètre incomplet ne permettent jamais un feu vert automatique. En présence de contradictions, reprendre les preuves, la portée et l’état de partie avant la rédaction.

La recherche automatique donne la priorité aux bibles, aux missions, aux cartes et aux commandes. Limite initiale de 128 fichiers, ajustable avec `--limite`. Chaque fichier texte doit être lisible en UTF-8 et ne pas dépasser 2 000 000 octets. Les dépendances courantes, les dossiers cachés, les liens symboliques et certains noms sensibles sont exclus. Ces filtres ne garantissent pas la confidentialité du reste du contenu. Sur un grand projet, préférer une sélection resserrée de fichiers autorisés.
