# Les Amarres · enquête et décisions systémiques

Un remorqueur. Une clinique qui dérive. La seule personne qui puisse tenir l’autre câble est une rivale que le joueur peut avoir laissée sur la grève.

## Essayer la mission

Depuis le dossier du skill, le premier essai joue le scénario. Le deuxième décrit les routes et les échecs. Le troisième supprime une capacité. Le dernier reprend un chemin à une audience. Les scripts ne dépendent que de Python.

```sh
python scripts/terrain.py assets/terrain.json assets/affaire.json --jouer
python scripts/terrain.py assets/terrain.json assets/affaire.json
python scripts/terrain.py assets/terrain.json assets/affaire.json --sans tracter
python scripts/terrain.py assets/terrain.json assets/affaire.json --faire couper filmer derive brassard prouver
```

Avec `--jouer`, saisir l’identifiant du geste. Utiliser `?` pour les observations. Ajouter `--sauver partie.json` pour écrire un nouveau journal, puis `--reprendre partie.json` pour le relire. Le journal conserve titre, version, capacités absentes et actions. Incrémenter la version quand une règle change. La reprise recalcule chaque résultat. Aucune valeur de confiance n’est acceptée directement depuis la sauvegarde.

## Concevoir par situation

Faire une passe sans journal ni PNJ explicatif. Ici l’amarre est déjà coincée, l’eau remonte sous le pont et il reste de la place pour une seule coque. Les commandes du jeu décident du reste. Rendre un choix impossible si le joueur a consommé son moyen d’agir, puis proposer une voie de terrain.

| Situation | Geste tenté | Ce qui persiste |
| --- | --- | --- |
| Le Râle tourne sur lui-même | Offrir le palan, passer dans son étrave ou casser la tension depuis l’arrière | Le premier secours consomme l’outil mais laisse une dette. Le dernier ne révèle aucune identité. |
| Le ponton va céder | Ramener une vidéo sous le projecteur, plonger, aider Sol ou partir immédiatement | S’exposer fournit une preuve mais renseigne le capitaine. Attendre la confidence de Sol ouvre une solution à deux. |
| L’hôpital ferme la passe | Tendre le câble, joindre les coques, négocier un tandem, lire le contre-courant ou laisser passer le pétrolier | Le barrage n’interdit que la voie qu’il couvre réellement. |
| La vague s’abat | Utiliser le sillage, transférer les patients, céder la barre, plonger pour sauver une preuve ou s’abriter | Le sort des malades, la survie du bâtiment et le dossier restent indépendants. |
| La commission se rassemble | Accuser, démontrer les positions ou déposer les pièces sans nom | Une piste juste sans preuve ne suffit pas à suspendre le capitaine. |
| Les remorquages reprennent | Affronter une rivale, réparer, partir au large, partager un chantier, accepter le marché ou repartir seul | Les autres personnages proposent ce qu’ils ont encore intérêt à faire. |

### Lire les règles

Le [scénario](../assets/terrain.json) contient `lieux`, `personnages`, `verbes`, `faits`, `acquis`, `exigences` et `reactions`. Déclarer les indices dans [l’affaire](../assets/affaire.json). Ils sont déjà reconnus comme faits. Une scène terminale porte `fin`. Une autre scène porte un dictionnaire `actions`.

- Pour chaque action, donner une commande `verbe`, une intention lisible dans `texte`, un retour dans `effet` et une destination `vers`. Utiliser `si` pour les faits exigés et `sauf` pour ceux qui ferment la voie. `minimum` demande une relation déjà établie. `deduction` teste si un seul suspect demeure compatible.
- Retirer les ressources dans `retire` et établir le résultat dans `ajoute`. Nommer les témoins directs dans `temoins`, avec les seuls faits qu’ils peuvent percevoir. Le fait doit exister au moment où il entre en mémoire. Un souvenir subsiste après la disparition de son objet. Employer `lien` pour une variation entre −3 et 3, avec saturation. Une blessure, une promesse ou une rupture mérite un fait distinct.
- Une réaction exige un `acteur`, un `lieu` d’arrivée et un souvenir `sait`. Résoudre dans l’ordre indiqué. Un acteur prend au maximum une initiative par arrivée. Une première réaction peut transmettre une information à un autre témoin. Pour un délai ou un trajet en plusieurs jours, passer aussi par [la chronologie du monde](memoire.md).
- Une conclusion exigée inaccessible, un cul-de-sac ou une boucle sans aucune sortie donne un code 1. Un format invalide ou un dépassement de capacité donne 2. Examiner aussi `actions_absentes` et `reactions_absentes`. Désactiver une commande peut retirer volontairement des fins. Le nombre d’états désigne des situations distinctes dans ce modèle fini.

## Écrire une enquête à rebours

Placer d’abord la minute, le moyen, le mobile, les conditions physiques et les personnes réellement présentes. Simuler ensuite les observations accessibles depuis chaque poste. Contrôler que la piste trompeuse possède une origine ordinaire. Le bonnet de Mara séchait sur place. Un témoin sincère peut se tromper sur sa propriétaire.

```sh
python scripts/enquete.py assets/affaire.json bonnet ordre
python scripts/enquete.py assets/affaire.json plomb miroir
python scripts/enquete.py assets/affaire.json --auteur
```

Les pièces `constat` peuvent exclure des personnes incompatibles. Les `témoignage` et `rumeur` orientent les recherches. Pour transformer une déposition en preuve, prévoir un recoupement observable. Une confession forcée ou l’avis d’un compagnon n’établit rien à lui seul. Si la liste des suspects peut être ouverte, ajouter une hypothèse « tiers inconnu » et traiter la preuve qu’aucun tiers n’a pu intervenir.

Le calcul cherche tous les ensembles minimaux suffisants, jusqu’à 18 pièces pour une déduction. Il contrôle les sources disjointes et les indices dont la perte bloquerait toute conclusion. Le parcours vérifie ensuite que les pièces peuvent vraiment coexister. Une hypothèse déjà déduite par le joueur doit pouvoir être formulée sans lui imposer les autres pistes. Le lecteur montre les observations et masque les exclusions calculées.

**Point de rupture trouvé en essai.** La caméra et la photo disculpaient toutes deux Mara. Filmer interdisait donc d’établir l’alibi de Sol. Le brassard peut désormais être récupéré plus tard, pendant l’évacuation. Le joueur doit abandonner la coque et Sol s’en souvient. La version sans secret à trouver reste viable.

## Faire vivre un antagoniste entre deux missions

1. Écrire son objectif immédiat, son moyen le plus rare, la preuve qu’il peut obtenir et le prix d’une erreur. Var protège l’approvisionnement des pompes avec une seule vedette. Son barrage est visible. Après sa suspension, le marché qu’il proposait disparaît.
2. Choisir la réponse **avant** de lire la prochaine action du joueur. Conserver une trace du renseignement. Une patrouille qui n’a rien vu n’improvise pas une contre-mesure parfaite. Laisser une stratégie devenir obsolète.
3. Distinguer survivre, reconnaître et attribuer. Une pale tordue ou une cicatrice est visible même si le responsable reste inconnu. Une accusation publique crée une hostilité différente d’un dommage accidentel.
4. Redonner la main. Le joueur peut exploiter l’habitude qu’il a lui-même créée, réparer la relation, proposer une trêve sur un danger commun ou laisser partir l’autre personnage. Après une mort établie, faire hériter un autre personnage uniquement d’informations vraiment transmises.

`python scripts/adversaire.py assets/convois.json` rejoue une [série indépendante de sorties](../assets/convois.json). Deux passages observés peuvent justifier un contrôle du tunnel. Le troisième passage emprunte les toits. La mauvaise anticipation consomme tout de même les moyens engagés. Un appel de détresse public peut conduire à une coopération temporaire.

Les paramètres `fenetre` et `seuil` règlent la mémoire et le nombre minimal d’observations. Pondérer les routes par récence puis par `pression`. Le coût doit tenir dans la réserve. `repos` rend des moyens entre deux missions. Pour une blessure anonyme, `vu` est faux et `incident` vaut `blessure`. La séquelle demeure sans rancune ciblée. Le journal calcule une conduite déterministe, sans prédire les intentions d’une personne réelle.

## Attachement sur la durée

Donner un usage à l’habitude avant de la charger de sens. Sol cogne dans la clé quand son poignet tremble. La première fois on croit qu’elle donne le rythme. En lui tenant la main on comprend son geste. Laisser ensuite le joueur lui céder une vraie responsabilité. Après l’audience, la même clé peut rester sur le siège si on l’a accusée. Si les deux ont tenu la barre ensemble, elle peut transformer cet outil pour les apprentis.

Au chapitre suivant, montrer d’abord ce qui manque. Un siège réglé pour l’absent, un doublage qu’il faut exécuter seul, une recrue qui reproduit son geste de travers. Laisser le joueur intervenir ou passer sans dialogue imposé. Prévoir une variante sobre pour qui n’a jamais rencontré cette personne. Une relation devient crédible quand le personnage conserve un but indépendant et peut refuser l’aide du héros.
