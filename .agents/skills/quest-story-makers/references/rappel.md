# Le troisième rappel · jouer les conséquences

La troupe prépare une mort en scène pour faire disparaître Alma avant son arrestation. Tu règles les chutes. Une pression dans la paume sert de signal pendant la répétition. Quand le lustre cède, le geste n’a plus la même légèreté.

Le [lecteur](../scripts/atlas.py) présente un récit à choix, ses conséquences et la courbe de chaque parcours. Depuis le dossier du skill, créer un fichier neuf avec Python 3.9 ou plus récent puis l’ouvrir dans un navigateur moderne.

```sh
python scripts/atlas.py Atlas.html
python scripts/feuilleton.py
python scripts/feuilleton.py --chemin soir main saut remonter --sauver fosse.json
python scripts/feuilleton.py --reprendre fosse.json --suite soulever taire soin
python scripts/feuilleton.py --chemin iles archives ecouter
```

Ne pas montrer la régie à la personne que l’on observe avant son premier essai. Dans l’Atlas, le menu de comparaison et les essais contiennent des révélations. L’option **Geste précédent** remonte d’une décision. Le journal permet de revenir à une autre scène. Les boutons d’entrée recommencent le parcours et remplacent la sauvegarde locale. Le navigateur stocke le chemin si son stockage est disponible. Les sauvegardes Python se font dans des fichiers distincts. Aucune commande ne remplace un fichier existant.

## Douze scènes, deux entrées

La [campagne](../assets/rappel.json) couvre un prologue, deux actes et une extension vingt ans plus tard. Il existe deux scènes finales. Les gestes antérieurs déterminent les témoins, les détails de lieu, les options et la signification du salut. Les 348 parcours complets depuis le prologue et les trois parcours depuis l’extension ne sont pas 351 dénouements différents.

| Situation à éprouver | Parcours après `--chemin` | Indice à retrouver |
| --- | --- | --- |
| Refus dès le début | `soir attendre` | Les machinistes ont organisé la fuite avec leur barque. |
| Objet acquis avant son usage | `soir seul clef ponton` | Une sortie qui ne dépend plus de la fausse mort. |
| Adversaire neutralisé | `soir main filer ombre` | Le capitaine est suspendu. Personne à la place du souffleur. |
| Destruction d’un accès | `soir seul couper plongeon lacher taire` | Une voile au lieu du ponton. Un jardin vingt ans plus tard. |
| Détournement du décor | `soir seul saut retenir rouler` | Le roi de carton arrête les chevaux. |
| Alliance adverse | `soir main connivence uniforme taire casque ecouter` | Le fils du capitaine rejoue la fuite. |
| Geste transmis | `soir main filer chute lacher afficher signe` | Noée reconnaît une habitude familiale. |
| Échec et blessure | `soir main saut remonter soulever taire soin` | La main blessée change la manière de jouer la chute. |
| Perte définitive | `soir main saut remonter sortir taire vide` | La place vide et les médaillons remplacent les retrouvailles. |
| Poursuite abandonnée | `soir seul filer forcer attente temoin taire citer ecouter` | Le témoignage survit au départ du fourgon. |
| Arrivée sans passé importé | `iles archives jouer` | Les billets des spectateurs remplacent les souvenirs personnels. |

Le [compilateur](../scripts/feuilleton.py) teste également les autres parcours déclarés dans `sondes`. Il explore les états accessibles, remonte des fins vers les scènes précédentes et conserve un chemin témoin pour chaque impasse détectée. Une boucle avec sortie n’est pas un blocage. L’exploration connaît les règles rédigées. Pour découvrir une tactique non modélisée, regarder les capacités des autres systèmes du jeu et reproduire le geste dans le prototype. Ajouter ensuite la règle au modèle si nécessaire.

## Construire une série pour un autre jeu

```sh
python scripts/feuilleton.py --serie ma-campagne.json
python scripts/atlas.py Atelier-prive.html --serie ma-campagne.json --lot missions.json
```

Le lot est facultatif et suit le [format de lecture](comite.md). Le HTML produit contient les textes et chemins de la série ainsi que les fiches du lot. Conserver cette copie dans le projet si ces données sont privées. L’Atlas de démonstration public ne contient que les exemples fournis.

1. Déclarer `titre` et une `version` propre à la campagne. Chaque entrée indique son `titre`, sa `scene`, son `temps` et les `faits` initiaux. Pour une extension achetée séparément, ne pas inventer une décision de la campagne principale. Donner une entrée crédible à quelqu’un qui ignore cette histoire.
2. Chaque scène contient un `chapitre`, un `titre`, un `texte`, une durée estimée en `minutes` et le vecteur `rythme` décrit ci-dessous. Ajouter des `details` conditionnels pour un lieu, un geste ou une relation. Chaque détail est un objet portant `texte` et éventuellement `si` et `sauf`.
3. Donner à chaque scène une liste d’`actions` ou un texte de `fin`. Une action a un `id` unique dans sa scène, un `texte` jouable, une cible `vers` et un `effet` visible. Les listes `si` et `sauf` exigent la présence de tous les faits indiqués ou l’absence de chacun. L’action `retire` puis `ajoute` des faits. Les ensembles de `exclusifs` empêchent de représenter simultanément des situations incompatibles.
4. Le champ `duree` fait avancer l’horloge fictionnelle d’un nombre entier de temps, un par défaut. La règle s’applique au départ du geste, puis le `calendrier` résout dans l’ordre chaque échéance `a` strictement après l’ancien temps et jusqu’au nouveau inclus. Deux événements à la même échéance se lisent dans l’ordre du fichier. Montrer les signes annonciateurs. Une entrée tardive déclare directement son état, sans rejouer les événements antérieurs. Après la dernière échéance utile, l’horloge cesse de créer des états identiques.
5. Pour une action marquée `echec`, donner une cause, une prise immédiate et une trace ultérieure. Le rapport signale la transition directe vers une fin si elle prétend offrir un rebond. Garder les morts définitives explicites lorsque l’enjeu les justifie. Voir [douze exemples de reprises](../assets/echecs.json).
6. Déclarer des `sondes` avec `nom`, `entree`, `gestes`, `scene` attendue, et éventuellement `si` et `sauf`. Couvrir les événements ignorés, les retours maladroits, le raccourci le plus efficace et le scénario où le personnage supposé présent a disparu. Le code de sortie est 1 pour un diagnostic et 2 pour une erreur de lecture ou de trajectoire. Au-delà de 18 000 états par défaut, l’exploration s’interrompt sans déclarer la mission valide.
7. Chaque sauvegarde porte sa version et le chemin complet. À la restauration, rejouer les actions depuis l’entrée et refuser le premier geste incompatible. Pour modifier un fait, une règle ou une identité, réviser la version et prévoir une migration propre au projet. Ne pas traiter une sauvegarde cliente comme autorité réseau.

## Mesurer un rythme que le joueur a vraiment suivi

Les huit valeurs de 0 à 5 représentent, dans l’ordre, **action, exploration, dialogue, émotion, suspense, spectacle, trajet, difficulté**. Les minutes de la courbe sont des estimations de temps de jeu. Elles sont indépendantes de la durée fictionnelle. Un silence peut représenter quelques secondes de jeu et une ellipse de vingt ans.

- La ligne bordeaux montre la partie courante. Sélectionner une trajectoire en pointillés pour comparer les courbes sur la même échelle de temps. Modifier l’axe, développer le détail et repérer le premier écart. Désactiver la comparaison pour ne voir que son trajet.
- L’alerte s’affiche à partir de huit minutes consécutives à 4 ou 5 en déplacement ou dialogue, seize sur les autres axes. Ces repères sont réglés pour cet exemple. Une course intense ou une longue conversation réussie peuvent les dépasser. Les moyennes Python sont pondérées par durée.
- Vérifier d’abord la fatigue supposée en jeu. Après une longue pression, tester un silence actif où l’on garde le contrôle, par exemple le couvert de trop. Si une émotion est déjà lisible dans un objet, essayer de supprimer sa réplique explicative. Rejouer le même passage sans le compagnon.
- Pour une observation, relever la durée effective par scène, l’endroit du premier détour spontané et le premier retour. Ne jamais présenter le temps d’une commande automatique comme un temps humain.

## Reproduire les essais d’interface

Avec [le banc Playwright et Chromium](contrepoids.md) installé et l’édition d’exemple générée, exécuter la commande suivante.

```sh
python scripts/essai_regie.py --atlas Atlas.html --rapport bilan-atlas.json
```

Le [banc de la régie](../scripts/essai_regie.py) rejoue les dix-sept parcours de contrôle, les recharge et revient au geste précédent. Il ouvre les dix rubriques et teste aussi la comparaison et les filtres avec une fenêtre tactile simulée. Il est lié aux exemples fournis. Pour un autre jeu, adapter le plan et ses éléments d’interface. Les tests de graphe et les essais d’interface sont complémentaires. Aucune de ces mesures ne vaut le compte rendu d’une personne qui découvre la scène.
