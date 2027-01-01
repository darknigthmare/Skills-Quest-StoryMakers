# À qui profite l’alerte ?

La jeune Lio se balance sous une mue abandonnée. Le vent donne à cette enveloppe la silhouette d’un rapace. Le projecteur de ta nacelle te montre le nœud qui retient Lio. Vu d’en face, il projette aussi une ombre énorme sur la falaise. Odran sonne l’alarme. Sa sœur, qui garde le filet de réception, rabat un toit de planches entre Lio et le filet pour protéger les petits restés dessous. Comment faire passer Lio ?

Cette situation originale, [La dernière mue](../assets/acteurs-exemple.json), met en scène un malentendu. Odran veut gagner une course et protéger sa famille. En tendant ta longe bleue, tu lui offres la première place. Il accepte si rien ne semble le menacer. S’il croit encore au rapace, son propre sillage te chasse de la ligne.

## Essayer la scène

Lancer les commandes depuis le dossier contenant le guide et ses scripts. Python 3.9 ou plus récent suffit.

```sh
python scripts/acteurs.py --jouer
python scripts/acteurs.py sonder decrocher rebondir
python scripts/acteurs.py eclairer decrocher
python scripts/acteurs.py eclairer decrocher temporiser rebondir
python scripts/acteurs.py longer tendre partager
python scripts/acteurs.py eclairer tendre
python scripts/acteurs.py --audit
```

| Geste initial | Ce que sait Sève après ce geste | Ce que sait Odran | Effet à éprouver |
| --- | --- | --- | --- |
| Appuyer le patin contre le rail | Elle reconnaît les chocs du petit pied | Aucun signe ne lui arrive | Le filet se tend avant la réception |
| Braquer le projecteur | Elle n’a encore rien perçu | L’ombre ressemble à un rapace | L’appel d’Odran parvient à Sève au tour suivant |
| Raser la paroi | Elle perçoit une vibration sans en connaître la cause | Il ignore ta présence | Par prudence elle couvre les petits |

Dans la variante éclairée, fendre la mue révèle à Odran son erreur. Sa correction met un tour à parvenir à Sève. Choisir `temporiser` permet d’attendre le filet. Couper le câble pendant ce délai sauve Lio et coûte la nacelle. Les effets des décisions sont simultanés à l’échelle d’un tour. Le joueur choisit donc son action avant de voir la réaction du tour en cours.

Le mode interactif montre les signes observables. Une lecture directe fournit le journal d’auteur, les autres décisions envisagées, les réserves, les preuves reçues et les versements. Réserver ces informations à la relecture afin de préserver la surprise.

## Adapter à un autre monde

Écrire une copie locale du [modèle de scène](../assets/acteurs-exemple.json). La commande `python scripts/acteurs.py --scene mon-episode.json --audit` vérifie ce fichier. Le [simulateur](../scripts/acteurs.py) prend toutes les décisions à partir des données. Une espèce, un lieu ou un nom ne déclenchent aucun comportement à eux seuls.

### Écrire des personnes, des institutions et des témoins

1. **Individu.** Nommer le rôle actuel, le but, ce qui ferait changer de priorité et la personne qui en paierait le prix. Faire exister le personnage avant la proposition du joueur. Préciser le sens d’un geste de refus aussi soigneusement que celui d’un accord.
2. **Usage.** Dans `cultures`, rattacher `origine` à une scène, une source du projet ou une invention explicitement locale. Résumer `usage`, puis décrire dans `interpretation` ce que l’individu en retient ou en conteste. Les `interdits` concernent les dotations de cette institution. Les `refus` d’un personnage peuvent restreindre encore ce qu’il offre.
3. **Perception.** Définir les canaux par la situation réelle. Un émetteur derrière la vitre peut être vu et rester inaudible. Une sonde dépend de ses capteurs actifs. Un animal réagit à un mouvement accessible. Un esprit peut percevoir un serment seulement si le monde lui donne ce pouvoir. Vérifier la distance, le lieu, les obstacles et le canal avec les règles du jeu.
4. **Désaccord.** Donner à deux membres du même groupe des intérêts différents. Dans l’exemple, changer uniquement `espece` laisse la partie intacte. Porter la prudence de Sève à 8 fait primer la protection de la couvée sur le sauvetage immédiat, même après `sonder`. Porter l’audace d’Odran à 9 le pousse à accepter l’attelage malgré l’ombre.
5. **Épreuve.** Rejouer la scène en coupant un canal, en épuisant une réserve, en changeant le témoin puis en retirant l’intervention du joueur. Si les conséquences attendues restent les mêmes dans tous les cas, revoir ce que l’information permet réellement de décider.

### Contrat de données

| Bloc | Contenu et limites |
| --- | --- |
| `titre`, `ouverture`, `limite` | Texte d’entrée et nombre maximal de tours, entre 1 et 100 |
| `faits`, `debut`, `materiel` | Faits possibles du monde, sous-ensemble initial et quantités non négatives du joueur |
| `indices`, `canaux` | Dictionnaires de libellés. Un indice peut être faux. Ses identifiants sont distincts des faits |
| `cultures` | Dictionnaire des institutions, avec `nom`, `origine`, `usage` et `interdits` |
| `acteurs` | Chaque fiche contient `nom`, `espece`, `role`, `culture`, `interpretation`, `but`, `sens`, `reserve`, `valeurs` et `actions`. Les listes `savoir` et `refus` sont facultatives |
| `gestes` | Actions du joueur avec `titre`, `texte`, conditions, effets et coût matériel facultatif sous forme de dictionnaire |
| `fins` | Un texte et des conditions. Avec `terme` vrai, l’issue ne peut survenir qu’au dernier tour |
| `economie`, `recompenses` | Tarifs, plafonds, acquis, dotations, budget de scène et promesses conditionnelles |

Les listes `si` et `sauf` imposent respectivement la présence de tous les éléments et l’absence de chacun. Pour les gestes, les fins et les récompenses, elles portent sur les faits réels. Pour les réactions des acteurs, elles portent exclusivement sur leur mémoire. Les effets `ajoute` et `retire` modifient les faits. Deux acteurs ne peuvent imposer simultanément des effets contraires sur le même fait. Donner une suite explicite à leur conflit si ce cas est nécessaire.

Un signal comporte `indice`, `canal`, éventuellement `pour` et `duree`. Filtrer par destinataires ne dispense jamais du canal. Par défaut, l’émetteur ne reçoit pas sa propre émission. Ajouter explicitement son identifiant à `pour` pour représenter un retour perceptible. Chaque reçu conserve source, canal, tour d’émission, tour de réception et expiration. La durée inclut le tour de réception. Un indice demeure jusqu’au dernier tour si la durée est omise. À répétition du même indice, le reçu le plus récent fait foi. Pour deux témoignages contradictoires, utiliser deux identifiants différents. Les réserves de connaissances initiales figurent dans `savoir`.

### Décider avec une information limitée

À chaque tour, le geste consomme son coût et produit ses effets. Les acteurs reçoivent les signaux du joueur et ceux des autres acteurs émis au tour précédent. Chacun filtre ses actions d’après sa mémoire, sa réserve et ses usages antérieurs. Chaque action comporte un titre, un texte observable, une raison d’auteur et des `poids` associés à des `valeurs` individuelles. Un `cout` entier facultatif consomme la réserve de l’acteur.

Additionner la `priorite` et les produits de chaque poids par sa valeur personnelle donne le score. Seuls les scores positifs sont candidats. Les égalités suivent l’ordre des identifiants. Sans candidat, le personnage garde ses moyens. Par défaut, chaque action est unique. Une `recharge` de 2 autorise une nouvelle exécution au troisième tour après une première exécution au premier tour. Le journal conserve les preuves demandées et les alternatives admissibles.

Ces règles modélisent des décisions écrites. Pour rendre l’adversaire dangereux, lui fournir une riposte qui a un coût, un indice lisible avant que le piège se referme et une possibilité de se tromper. Les capteurs et les collisions du moteur de jeu doivent être testés séparément.

## Récompenser ce qui a vraiment eu lieu

Le [règlement](../scripts/recompenses.py) intervient à la fin. Une récompense nomme `par`, `fins`, `nature`, `motif`, `texte`, une liste non vide de `preuves` requises chez le donateur et un `lot` de quantités positives. Compléter `si` et `sauf` pour vérifier les faits réels, par exemple la présence de la personne sauvée et l’absence d’une rupture de serment. Une rumeur peut expliquer l’avis d’un témoin, elle ne valide pas toute seule les conditions réelles.

- Le donateur doit encore disposer des preuves au moment du règlement. Un message émis par un autre personnage pendant le dernier tour est encore en transit.
- Si la nature figure parmi les interdits de l’institution ou les refus individuels, le don est écarté. Une clé ou un droit de passage peut exister avec une valeur comptable nulle et un plafond d’une unité.
- La somme des quantités multipliées par leurs valeurs doit tenir dans le budget restant. Le donateur doit posséder le lot entier et le joueur pouvoir le détenir. En cas d’échec, aucun prélèvement. Le script renvoie le motif du refus.
- Un `groupe` facultatif rend plusieurs attributions exclusives. La `priorite` la plus haute passe en premier, puis l’identifiant en cas d’égalité. Un refus ne consomme ni le budget ni le groupe.
- Enregistrer ensemble `verses` et les soldes de sortie de `economie`. Fournir les soldes à la prochaine scène et les identifiants déjà versés à `jouer(d, gestes, deja)` ou `--deja`. Utiliser des identifiants stables de la même banque. Lors d’un changement de banque, convertir explicitement les identifiants et les groupes. La persistance relève du jeu hôte.

## Vérifier et intégrer

```python
from acteurs import lire, jouer, audit, atlas

scene = lire()
rapport = audit(scene)
if not rapport["valide"]:
    raise ValueError(rapport["erreurs"])
exemple = jouer(scene, rapport["fins"]["quai"])
arbre = atlas(scene)
```

Le contrôle explore tous les choix atteignables jusqu’à une fin, dans une limite initiale de 12 000 états. Une exploration interrompue, une impasse, plusieurs fins simultanées, un geste, une récompense ou une fin inaccessible rendent le résultat invalide. Les réactions inactives sont signalées à part pour distinguer une intention obsolète d’une variante réservée à une autre personnalité. Chaque fin et chaque attribution accessible reçoit un parcours reproductible. L’export du lecteur conserve un nœud par historique, avec choix, issue et décisions abrégées. Afficher ces décisions après le passage pour examiner la causalité.

Les essais de [cette suite](../../../../tests/test_acteurs.py) couvrent entre autres le changement de priorités, le délai de transmission, le refus d’alliance, l’épuisement des moyens et l’absence de double versement. Les chiffres de l’économie sont ceux d’un exemple. Les rôles, les préférences et la valeur d’un droit gagné restent à confronter à la bible et à des séances de jeu.
