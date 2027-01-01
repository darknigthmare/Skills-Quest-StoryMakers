# Relire une campagne comme une équipe

Une piste de travail donne à chacun une objection défendable et un moyen de la vérifier. Le résultat attendu est une version jouable de la scène, y compris si la meilleure décision consiste à la couper.

## La table de lecture

Depuis le dossier du skill, lire [six propositions de travail](../assets/lecture.json) et essayer le [lecteur](../scripts/comite.py).

```sh
python scripts/comite.py
python scripts/comite.py assets/lecture.json --seuil 80 --strict
```

Le mode strict sort avec le code 1 si un geste suspect ou une paire de gestes trop proches subsiste. Le lot fourni contient volontairement des défauts. Une donnée invalide donne le code 2. Sans `--strict` le rapport sert à préparer la discussion.

**Le sabre et la mallette.** Récupérer l’arme du guet et aller chercher des ordonnances semblent raconter deux métiers. Une fois les noms masqués, les deux missions suivent exactement les mêmes gestes. Le joueur se rend sur place, prend, revient et remet. Fusionner les deux visites. Par exemple, la responsable du dépôt refuse l’ouverture du coffre tant que le guet la regarde. Dégager son angle mort en orientant son propre bouclier. Si le joueur possède déjà la mallette, laisser le coffre fermé et passer à la réaction du guet.

**La cage.** Même schéma de voyage, mais la bête passe d’un bord à l’autre à chaque virage. Tirer sur le gouvernail au bon instant permet de la faire contrebalancer une vague. Le plaisir peut être purement mécanique. Vérifier si l’on a envie de reprendre la barre sans la récompense. Refuser de la classer automatiquement comme doublon sur la seule foi de la structure.

**Le comptage.** Le nombre de manteaux accrochés à un mur peut être calculé par le jeu. Un battement manquant dans une sonnerie, en revanche, permet de repérer une cloche reliée à une barque. Tester la personne qui devine le bon câble sans compter. Accepter le bon geste et offrir une traduction visuelle de l’indice sonore.

### Les neuf lectures

| Lecture | Question décisive | Opération de réécriture |
| --- | --- | --- |
| Scénario | Si le héros refuse, qui poursuit son propre plan ? | Jouer les premières minutes du tiers, déplacer la rencontre là où les trajectoires se croisent. |
| Conception du jeu | Que tenterait-on si la prime disparaissait ? | Éliminer la manipulation qui ne modifie ni les risques ni le plaisir. |
| Conception du niveau | Pourquoi cet endroit précis ? | Exploiter sa pente, sa visibilité, son activité ou sa circulation. |
| Continuité | D’où vient ce pouvoir, qui sait quoi ? | Citer le passage local ou rétablir l’ignorance du personnage. |
| Personnages | Que reconnaît-on de l’autre sans lire son nom ? | Faire d’une habitude une possibilité d’action. |
| Joueur pressé | Comment aller droit au but ? | Commencer avec l’objet en poche ou en arrivant de l’autre côté du verrou. |
| Exploratrice | Que change le détour ? | Montrer l’autre approche depuis le lieu de la première tentative. |
| Complétionniste | Que puis-je encore retrouver au retour ? | Rendre une perte lisible avant le point de non-retour et montrer la trace après. |
| Opportuniste | Quel système extérieur détourner ? | Essayer la monture, l’outil de construction ou le changement d’alliance déjà disponible. |

Demander à chaque lecture pertinente de citer une preuve, une objection et une réécriture concrète. Arbitrer d’abord les contradictions établies et les impasses, puis le sentiment de corvée, puis la qualité du texte. Garder les désaccords utiles. Une marche silencieuse peut être le meilleur moment pour une conversation facultative. Tester aussi le passage en courant et en revenant plus tard. Ces perspectives ne constituent pas des témoignages humains.

### Préparer ses données

Le fichier contient une liste de missions. Chaque mission fournit `id`, `titre` et `etapes`. Renseigner par geste `verbe` et `objet`. Les champs facultatifs `repetition` et `secondes` décrivent une répétition ou une durée de phase, `changement` précise ce qui évolue, `deduction` ce que la personne peut déduire et `mecanique` une interaction reconnue dans le projet. Employer le même vocabulaire mécanique d’une mission à l’autre. Les `reponses` documentent les neuf questions de l’exemple avec une source locale si nécessaire.

Le lecteur compare deux séquences. Il ramène les verbes à un lexique commun, supprime les répétitions contiguës et conserve l’ordre. La deuxième séquence remplace chaque verbe par sa mécanique déclarée quand elle existe. Le score associe pour 70 % une ressemblance d’ordre symétrisée et pour 30 % la part commune des gestes avec leur multiplicité. La valeur de 72 % signale une proximité à examiner. Aucun taux de plaisir ou de réussite ne s’en déduit. Les réponses trop courtes, longues attentes, répétitions identiques et remises sans changement sont des signaux à vérifier. Les éléments manquants de la fiche ne prouvent pas qu’un jeu en est dépourvu.

### Approfondir les références

Lire les [neuf analyses croisées](../assets/etudes.json) avec les fiches du [corpus](corpus.md). Le tableau ci-dessous propose des expériences de conception originales.

| Cas | Question à transporter dans son propre jeu |
| --- | --- |
| M01 · The Witcher 3 | La façon de protéger traduit-elle le choix précédent ? |
| M04 · Cyberpunk 2077 | Le paiement engage-t-il une alliance avant le premier coup ? |
| M07 · Baldur’s Gate 3 | Puis-je ouvrir ce qu’on me demande de garder fermé ? |
| M08 · Fallout New Vegas | L’approvisionnement conduit-il à un moment collectif observable ? |
| M35 · Red Dead Redemption 2 | La plaisanterie reste-t-elle drôle aux commandes ? |
| M47 · Outer Wilds | Celui qui a compris plus tôt peut-il déjà réussir ? |
| M166 · Prey | La procédure technique révèle-t-elle la personne qui en subira les effets ? |
| M506 · Disco Elysium | Ratera-t-on une prestation ou perdra-t-on la scène entière ? |
| M1379 · Kingdom Come: Deliverance | La compétence nouvellement acquise change-t-elle une situation déjà rencontrée ? |

## Capitaliser les essais de plusieurs jeux

Le [registre de dix principes](../assets/lecons.json) associe chaque leçon à ses domaines, sa condition d’application, un essai à faire et une limite. Le [lecteur](../scripts/retours.py) agit hors ligne. Depuis le dossier du skill, ces commandes créent une synthèse dans un fichier neuf puis la relisent dans le contexte d’une autre mission.

```sh
python scripts/retours.py --domaine livraison
python scripts/retours.py --local assets/retour-exemple.json --ecrire synthese.json
python scripts/retours.py synthese.json --domaine infiltration
```

1. **Observer localement.** Conserver dans le projet sa version, le trajet précis et ce qui a été constaté. Le [fichier d’exemple](../assets/retour-exemple.json) désigne des contrôles du modèle du Troisième Rappel. Remplacer les exemples par ses observations réelles. Indiquer `modele` pour un graphe, `prototype` pour une exécution et `observation` pour une personne observée. La source et le niveau de preuve doivent rester séparés.
2. **Réduire.** Donner à chaque événement un identifiant `session` local, un code `lecon` reconnu, une `note` privée et le `resultat` parmi `confirme`, `contredit` et `incertain`. Une même session, leçon et preuve ne compte qu’une fois par export. Un conflit à cette échelle impose de reprendre les notes. Ne pas transmettre de noms, captures ou contenu narratif à un autre projet.
3. **Vérifier.** Le fichier exporté ne contient que la révision du registre, les codes autorisés et des effectifs par niveau de preuve et résultat. Lire ce fichier avant tout partage. Les compteurs de petits groupes peuvent encore être sensibles. Utiliser uniquement des synthèses autorisées et sans chevauchement de sessions. Le lecteur ne peut pas retrouver les doublons entre fichiers privés.
4. **Comparer.** Donner plusieurs fichiers à `retours.py`. Aucun vote majoritaire ne masque un contre-exemple. Une contradiction rend le code 1. Une révision divergente ou un format invalide donne le code 2. Un résultat incertain doit être reproduit avant toute généralisation.
5. **Promouvoir.** Pour une amélioration validée, mettre à jour le principe et son contre-exemple dans le dépôt central, écrire le test de non-régression et réviser la version si le sens des codes change. Vérifier le résultat avant publication. Le relais lit ensuite cette évolution au prochain appel connecté. Aucune collecte automatique ni publication de données de jeu n’a lieu.

**Exemple de transfert.** Une charge renversée peut laisser une tache alors que son porteur peut immédiatement recommencer le service. Dans une exploration sous-marine, la même idée devient une poche de colorant percée qui révèle le courant et laisse une traînée visible. Tester ce qui reste après l’incident et ce que le joueur peut encore décider. Aucun nom, objet ou personnage du premier univers n’est nécessaire.
