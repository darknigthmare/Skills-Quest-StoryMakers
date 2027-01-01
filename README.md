# Quest & StoryMakers · V7

**Qu’est-ce que le joueur aura envie d’essayer ?** Une quête peut respecter le lore, avoir des dialogues soignés et rester une corvée. Ce skill pour Codex et Claude Code part de ce que le joueur peut faire, puis construit les personnages, la progression et les conséquences autour de cette expérience.

[Guide principal](.agents/skills/quest-story-makers/SKILL.md) · [Corpus de 5 070 cas](.agents/skills/quest-story-makers/references/corpus.md) · [Test du joueur](.agents/skills/quest-story-makers/references/selection.md) · [Relais GitHub](distribution/quest-story-makers/SKILL.md)

## V7 · Partir de n’importe quel projet

**Une alerte arrive trop tard.** Au-dessus d’une falaise, une nacelle de course passe sous une immense aile. Un enfant est pris dans les fils. Ton projecteur te permet de voir où couper. Pour le pilote d’en face, il projette l’ombre d’un rapace sur toute la paroi. Son signal d’alerte atteindra la gardienne du filet au prochain tour. Est-ce encore une bonne idée d’éclairer la scène ?

[Premiers pas et formats, avec résumé en anglais](.agents/skills/quest-story-makers/references/public.md) · [Lire un univers](.agents/skills/quest-story-makers/references/univers.md) · [Acteurs et récompenses](.agents/skills/quest-story-makers/references/acteurs.md) · [Genres et sources](.agents/skills/quest-story-makers/references/reperes.md)

### Essayer sans importer un jeu

Depuis la racine d’une copie du dépôt, utiliser Python 3.9 ou plus récent avec la bibliothèque standard. Ouvrir le fichier HTML créé. Les vérifications facultatives dans un navigateur demandent aussi Playwright et Chromium ou Chrome.

```sh
python .agents/skills/quest-story-makers/scripts/atlas.py Quest-StoryMakers-Atlas-V7.html
python .agents/skills/quest-story-makers/scripts/projets.py --manifeste .agents/skills/quest-story-makers/assets/banc-essai.json
```

- **La dernière mue** met en scène deux décisions différentes devant le même incident. Déplier les perceptions pour comprendre les réactions. Le modèle propose 27 parcours et quatre issues.
- **Tester une scène** permet de retirer une ressource ou de modifier l’heure, de constater les voies perdues et d’exporter les profils et les scènes. Trois jeux fictifs couvrent 20 configurations.
- **Genres et références** ajoute 48 études sur 39 jeux, 45 adresses de référence et 27 axes croisés, du raid au métier simulé. Les titres peuvent également figurer dans le corpus général.

### Travailler avec un jeu existant

Remplacer `../mon-jeu` par une racine locale. Les lecteurs traitent du texte et du code comme des données. Ils n’installent rien dans le jeu.

```sh
python .agents/skills/quest-story-makers/scripts/conseiller.py ../mon-jeu
python .agents/skills/quest-story-makers/scripts/univers.py ../mon-jeu --synthese
python .agents/skills/quest-story-makers/scripts/reperes.py --genre traque
python install.py --user --dry-run
```

Le dernier appel prévisualise l’installation pour le compte local. Lancer `python install.py --user` pour poser les relais Codex et Claude Code une seule fois. À chaque nouvelle tâche, ils consultent la version centrale, en gardant la même révision pour toute la tâche. Dans une copie hors ligne, mettre à jour le dépôt puis régénérer les exports quand on souhaite la nouvelle version. Un projet utilisant un relais existant ne demande aucune recopie.

| Besoin | Fonctionnement |
| --- | --- |
| 1. Lore et continuité | Distinguer une règle déclarée, une proposition, un témoignage et une contradiction chronologique. |
| 2. Capacités | Rapprocher entrée et implémentation ou utiliser une confirmation explicite. Une fonction interne seule reste à vérifier. |
| 3. Géographie | Vérifier les liaisons, verrouillages, ressources consommées et retours avant de proposer un détour. |
| 4. Culture | Individualiser valeurs, responsabilités, intérêts et exceptions, même à rang identique. |
| 5. Références | Comparer des décisions de jeu avec leurs sources, limites et pistes de transposition. |
| 6. Remplissage | Masquer les noms, comparer les effets et examiner ce qui reste après suppression de la prime. |
| 7. Adversaires | Suivre leurs observations, délais, souvenirs et décisions sans connaissance omnisciente. |
| 8. Récompenses | Contrôler légitimité, preuves, stocks, plafonds et versements antérieurs. |
| 9. Genres | Ajouter une famille ou des cas locaux sans modifier les références des autres équipes. |
| 10. Essais | Tester un ensemble de jeux ou de variantes avec un manifeste local et des attentes explicites. |

Une orientation est une hypothèse. Si un projet n’entre dans aucune des vingt orientations, utiliser les gestes confirmés et le genre indiqué par l’équipe. Les profils et tests privés restent locaux. Le code de lecture statique ne remplace ni l’intégration moteur ni un essai avec des joueurs.

**English.** Start with [the practical guide](.agents/skills/quest-story-makers/references/public.md). The reader works locally with project folders, source files and explicit JSON profiles. Use your own project terms, genre and language. The bundled user interface is in French.

### Vérifier une révision

```sh
python -B -m unittest discover -s tests
python .agents/skills/quest-story-makers/scripts/essai_pupitre.py Quest-StoryMakers-Atlas-V7.html
python .agents/skills/quest-story-makers/scripts/essai_studio.py Quest-StoryMakers-Atlas-V7.html
python .agents/skills/quest-story-makers/scripts/essai_regie.py --atlas Quest-StoryMakers-Atlas-V7.html
```

## V6 · Les Détroits de verre

Dans l’Atlas actuel, sélectionner **Les Détroits de verre** ou **100 originales** pour ouvrir les scènes de la V6.

**Une seule charge de chaleur.** Au sommet du phare, les ailes du dernier planeur sont couvertes de givre. Sous tes pieds, des ouvriers frappent sur un treuil bloqué dans la glace. Tu peux éclairer l’un ou l’autre. Quand le convoi reviendra dans la baie, il aura une carte des récifs ou une brèche dans la digue.

```sh
python .agents/skills/quest-story-makers/scripts/atlas.py Detroits.html
```

Ouvrir le fichier généré dans un navigateur. Les trois épisodes se jouent hors ligne, au clavier, à la souris ou au toucher. **100 originales** donne accès aux lectures interactives. **Corpus** ouvre les analyses de jeux publiés. Python 3.9 ou plus récent suffit pour créer le fichier. Les vérifications automatiques dans un navigateur demandent aussi Playwright.

| Besoin | Ressource et essai |
| --- | --- |
| 1. Partir de l’identité d’un jeu | [Huit orientations et provenance des indices](.agents/skills/quest-story-makers/references/studio.md). Lire la bible et le code avant de proposer un angle. |
| 2. Guider sans marqueur | [Répertoire](.agents/skills/quest-story-makers/scripts/repertoire.py). Masquer chacun des deux signes et comparer ce que le joueur essaie. |
| 3. Laisser enquêter dans le désordre | [Le virage des fantômes](.agents/skills/quest-story-makers/references/instruction.md). Une preuve peut disparaître et une fausse accusation se corriger. |
| 4. Tester la géographie | [Échange avec Level Design Master](.agents/skills/quest-story-makers/references/passerelle.md). La digue intacte ou ouverte reprend la carte du jeu. |
| 5. Faire naître une histoire d’un geste libre | [La cloche des grèves](.agents/skills/quest-story-makers/references/initiatives.md). Déplacer la cloche déclenche une suite de réactions. |
| 6. Confier une mission à des alliés | [Équipes, ordres, secours et retours](.agents/skills/quest-story-makers/scripts/initiatives.py). Comparer deux équipes sur la même urgence. |
| 7. Composer une progression émotionnelle | [Palette de 64 nuances](.agents/skills/quest-story-makers/references/finale.md). Relire plusieurs fiches dans l’ordre prévu. |
| 8. Vérifier les acquis de la finale | [Les ailes de sel](.agents/skills/quest-story-makers/scripts/finale.py). Cinq fins, y compris des parcours sans les aides facultatives. |
| 9. Observer une séance locale avec accord | [Observatoire](.agents/skills/quest-story-makers/scripts/observatoire.py). Accord explicite, export manuel, purge et résultats automatiques séparés. |
| 10. Chercher une mission par son geste | [100 fiches, dix familles](.agents/skills/quest-story-makers/references/studio.md). Deux voies, un revers, l’inaction, les besoins et les essais de chaque fiche. |

### Essayer les trois scénarios en Python

```sh
python .agents/skills/quest-story-makers/scripts/instruction.py --jouer
python .agents/skills/quest-story-makers/scripts/initiatives.py --jouer
python .agents/skills/quest-story-makers/scripts/finale.py --profil direct --jouer
```

### Contrôler la V6

```sh
python -B -m unittest discover -s tests
python .agents/skills/quest-story-makers/scripts/essai_studio.py Detroits.html
```

La vérification hors ligne rejoue dix traversées, les deux retours des cent fiches et le cas où l’on poursuit sa route. Le [protocole de test](.agents/skills/quest-story-makers/references/studio.md) précise les limites de ces essais et la façon de recueillir les observations de vrais joueurs. L’Atlas exporté est un instantané. Le relais GitHub continue de lire la dernière révision centrale à chaque nouvelle activation.

## V5 · Le troisième rappel

Dans l’Atlas actuel, sélectionner **Le troisième rappel** pour retrouver la campagne du théâtre.

Alma doit mourir sur scène. Le préfet a fait réserver la première rangée pour l’arrêter au salut. Tu règles les chutes du spectacle. À la répétition, elle te demande de la lâcher après deux pressions dans ta main. Au-dessus du canal, quand le lustre cède, le geste ne fait plus rire personne.

Depuis la racine du dépôt, avec Python 3.9 ou plus récent, lancer la première commande et ouvrir le fichier HTML créé. Les trois autres commandes servent à inspecter la campagne, à revoir un lot ou à consulter les leçons utilisables pour un autre jeu.

```sh
python .agents/skills/quest-story-makers/scripts/atlas.py Theatre.html
python .agents/skills/quest-story-makers/scripts/feuilleton.py
python .agents/skills/quest-story-makers/scripts/comite.py
python .agents/skills/quest-story-makers/scripts/retours.py --domaine livraison
```

**Trois essais pour commencer.** Refuser le travail dès le prologue. Recommencer en détournant le roi de carton, puis rater la fuite. Rejouer enfin en apprenant le signe d’Alma et en retrouvant sa fille vingt ans plus tard. Le menu de régie permet de comparer le rythme de ces parcours.

| Amélioration | Essai ou ressource |
| --- | --- |
| 1 · Relire à plusieurs voix | [Neuf perspectives guidées](.agents/skills/quest-story-makers/references/comite.md) pour défendre le geste, le lieu, les personnages et les différents styles de jeu. |
| 2 · Détecter les répétitions | [Comparer les séquences](.agents/skills/quest-story-makers/scripts/comite.py) avant et après prise en compte des mécaniques. Examiner le sabre, la mallette et la cage. |
| 3 · Faire vivre le monde | [Les machinistes et la patrouille](.agents/skills/quest-story-makers/assets/rappel.json) agissent lorsque le héros refuse ou tarde. |
| 4 · Assurer la continuité | [Du prologue à l’extension](.agents/skills/quest-story-makers/references/rappel.md), avec un départ séparé sans histoire inventée. |
| 5 · Éprouver les détours | [Explorer le graphe](.agents/skills/quest-story-makers/scripts/feuilleton.py) et rejouer les dix-sept parcours ciblés, dont la clef déjà volée, le décor détruit et le capitaine allié. |
| 6 · Rebondir après un échec | [Douze reprises](.agents/skills/quest-story-makers/assets/echecs.json) et trois revers joués dans la campagne. |
| 7 · Écrire l’attachement | [Cinquante propositions](.agents/skills/quest-story-makers/references/formes-revers.md), dont les complicités, la mémoire d’un geste et les effets d’une perte. |
| 8 · Diriger le rythme | [Régie interactive](.agents/skills/quest-story-makers/scripts/regard.py) avec huit axes, durées par scène et superposition de deux chemins. |
| 9 · Approfondir les références | [5 070 situations, 511 jeux et 442 cas FedEx](.agents/skills/quest-story-makers/references/corpus.md), [250 archétypes](.agents/skills/quest-story-makers/references/archetypes.md) et [neuf analyses croisées](.agents/skills/quest-story-makers/assets/etudes.json). |
| 10 · Réutiliser les apprentissages | [Registre central et synthèses locales](.agents/skills/quest-story-makers/scripts/retours.py) limités à des codes et des effectifs. Les notes de chaque jeu restent privées. |

Les 348 parcours depuis le prologue et les trois parcours propres à l’entrée directe dans l’extension aboutissent à deux scènes finales avec des variations. L’Atlas est une maquette narrative à choix. Les temps et intensités des courbes sont des hypothèses d’écriture. Le comité propose des objections et essais guidés, sans prétendre avoir recueilli l’avis de joueurs.

### Adapter ou vérifier l’édition

```sh
python .agents/skills/quest-story-makers/scripts/atlas.py Atelier.html --serie ma-campagne.json --lot missions.json
python -B -m unittest discover -s tests
python .agents/skills/quest-story-makers/scripts/essai_regie.py --atlas Theatre.html --rapport bilan-atlas.json
```

La première commande suppose les fichiers de son propre jeu et conserve leur contenu dans le HTML local. Elle est facultative. Les tests unitaires emploient la bibliothèque standard. Le [banc d’interface](.agents/skills/quest-story-makers/scripts/essai_regie.py) utilise Playwright et Chromium pour jouer l’édition de démonstration. La mise à jour passe toujours par le [relais unique](distribution/quest-story-makers/SKILL.md) et ne nécessite aucune nouvelle copie dans les jeux déjà reliés.

## La V4 en jeu · Contrepoids

**Deux cabines, une seule voie libre.** La cabine orange évacue les derniers voyageurs. Le fret bleu fait contrepoids. Pour dégeler l’aiguillage à la vapeur, il faut puiser dans la cuve qui maintient le câble en équilibre. Après le sauvetage, il reste un accumulateur. Aux Serres, les premiers arbres sont en fleurs. Aux Quais, les équipes de relève attendent de remonter.

### Lancer la maquette

Depuis la racine du dépôt, avec Python 3.9 ou plus récent, créer un fichier neuf puis l’ouvrir dans un navigateur moderne. Tout le nécessaire à l’édition autonome tient dans ce fichier.

```sh
python .agents/skills/quest-story-makers/scripts/contrepoids.py Contrepoids.html
```

Jouer seul ou se passer les commandes à deux. Pour séparer les postes dans deux fenêtres sur la même machine, lancer `python .agents/skills/quest-story-makers/scripts/equipage.py` et ouvrir les deux liens indiqués. [Le guide de jeu](.agents/skills/quest-story-makers/references/contrepoids.md) détaille les sauvegardes, la coopération, les parcours d’essai et les limites de chaque mode.

Au deuxième voyage, la décision du premier ouvre une autre manœuvre. Les carnets permettent aussi de suivre le sort de celles et ceux qui sont restés dans la vallée. À la graine 42, six histoires courtes proposent 43 parcours de décision cumulés. Deux décisions précises peuvent chacune déclencher un nouvel épisode. Dans le générateur, les offres dépendent des lieux accessibles, des relations, des ressources et des faits déjà accomplis.

### Les dix ajouts

| Pour le projet | Ce que permet la V4 |
| --- | --- |
| 1 · Identifier le jeu | [Repérer dans la bible et le code](.agents/skills/quest-story-makers/references/identite.md) les métiers, gestes et interdits. Confronter la mission au profil établi. |
| 2 · Faire naître une suite | [Assembler des situations écrites](.agents/skills/quest-story-makers/scripts/histoires.py) à partir du monde. La [banque de démonstration](.agents/skills/quest-story-makers/assets/histoires.json) contient dix situations et cinq approches. |
| 3 · Écrire des voix distinctes | [Réagir aux interruptions](.agents/skills/quest-story-makers/scripts/dialogues.py), aux absences et aux informations effectivement entendues. |
| 4 · Laisser les factions agir | [Arbitrer des projets concurrents](.agents/skills/quest-story-makers/scripts/factions.py), consommer des ressources et changer de dirigeant. |
| 5 · Faire jouer une récompense | [Débloquer un véritable geste](.agents/skills/quest-story-makers/scripts/heritage.py) et éprouver le trajet sans l’avoir obtenu. |
| 6 · Construire une énigme dans le décor | [Tester les commandes, les erreurs et les issues](.agents/skills/quest-story-makers/scripts/mecanismes.py) à partir des règles du lieu. |
| 7 · Coopérer avec des rôles différents | [Séparer les informations et les actions](.agents/skills/quest-story-makers/scripts/equipage.py), reprendre une place libre et résoudre un désaccord. |
| 8 · Faire durer une décision | [Rejouer les échéances et confronter les témoignages](.agents/skills/quest-story-makers/references/heritage.md) jusqu’à cinq ans après le sauvetage. |
| 9 · Préparer la réalisation | [Découper les scènes](.agents/skills/quest-story-makers/references/regie.md) et exporter les caméras en JSON ou en code pour Three.js, Godot, Unity et Unreal. |
| 10 · Vérifier l’interface jouable | [Jouer les parcours dans Chromium](.agents/skills/quest-story-makers/scripts/essai_web.py) avec Playwright, tester la reprise, l’import tactile et la déconnexion. |

L’édition HTML joue la descente, les dialogues sous-titrés et les carnets. Les outils de campagne et de réalisation restent utilisables séparément. Les exports de caméra demandent une intégration dans le moteur cible. Les parcours automatisés vérifient des comportements observables. Seuls des essais avec des personnes permettront de juger de l’intérêt du jeu.

### Reproduire les essais

```sh
python -B -m unittest discover -s tests
python .agents/skills/quest-story-makers/scripts/essai_web.py --duo --journal --rapport bilan.json
```

La seconde commande est facultative et demande Playwright ainsi qu’un navigateur Chromium compatible. Elle joue quatre parcours de l’édition autonome, un essai tactile et une partie à deux fenêtres. [Installer le banc ou l’adapter à un autre prototype](.agents/skills/quest-story-makers/references/contrepoids.md).

## La V3 en pratique

**Les Amarres.** Une clinique flottante dérive vers un viaduc. La rivale qui pourrait t’aider a coincé une aussière dans son hélice. Tu peux lui donner ton seul palan, passer dans son étrave ou la dégager sans qu’elle voie ton visage. Six semaines plus tard, la personne qui t’attend au quai ne te traite pas de la même façon.

[Écrire une campagne](.agents/skills/quest-story-makers/references/direction.md) · [Jouer ou adapter Les Amarres](.agents/skills/quest-story-makers/references/terrain.md) · [Construire une séquence jouable](.agents/skills/quest-story-makers/references/sequences.md)

| Besoin | Ressource de travail |
| --- | --- |
| 1 · Coordonner prologue, quêtes, campagne et DLC | [Carnet de campagne](.agents/skills/quest-story-makers/assets/amarres.campagne.json) et [parcours de direction](.agents/skills/quest-story-makers/scripts/direction.py) |
| 2 · Anticiper avec les moyens et les informations d’un antagoniste | [Adversaire](.agents/skills/quest-story-makers/scripts/adversaire.py) |
| 3 · Arbitrer entre solutions, outils perdus et alliances | [Simulation des Amarres](.agents/skills/quest-story-makers/scripts/terrain.py) |
| 4 · Laisser comprendre un lieu sans commentaire | [Traces et déductions](.agents/skills/quest-story-makers/references/sequences.md) |
| 5 · Donner au joueur le contrôle d’une séquence spectaculaire | [Fenêtres de réaction](.agents/skills/quest-story-makers/scripts/sequence.py) |
| 6 · Faire durer un lien, une rupture ou une promesse | [Sol et la clé plate](.agents/skills/quest-story-makers/references/terrain.md) |
| 7 · Distinguer preuves, rumeurs et convictions | [Déductions minimales](.agents/skills/quest-story-makers/scripts/enquete.py) |
| 8 · Faire revenir une rivale à partir de ce qu’elle a vu | [Mara et le Râle](.agents/skills/quest-story-makers/assets/terrain.json) |
| 9 · Comparer missions, niveaux et gestes de jeu | [5 070 situations dans 511 jeux](.agents/skills/quest-story-makers/references/corpus.md) et [13 diagnostics et contre-exemples](.agents/skills/quest-story-makers/assets/critiques.json) |
| 10 · Vérifier une implémentation sans la modifier | [Audit de dépôt](.agents/skills/quest-story-makers/scripts/depot.py) et [contrat adaptable](.agents/skills/quest-story-makers/assets/controle.json) |

Depuis la racine du dépôt, entrer dans le dossier du skill puis choisir une des commandes Python.

```sh
cd .agents/skills/quest-story-makers
python scripts/terrain.py assets/terrain.json assets/affaire.json --jouer
python scripts/enquete.py assets/affaire.json --auteur
python scripts/adversaire.py assets/convois.json
python scripts/sequence.py assets/lame.json
python scripts/direction.py assets/amarres.campagne.json
python scripts/depot.py . --contrat assets/controle.json
python scripts/corpus.py --critiques
```

Le lecteur de dépôt fonctionne en local. Pour un autre jeu, fournir le chemin de sa racine à la place du point et un contrat adapté à ses fichiers. Un inventaire seul ne permet pas de déclarer une campagne fonctionnelle. Les scènes de la V3 sont des maquettes textuelles. Ces commandes ne lancent ni moteur ni service externe.

## Outils complémentaires

| Pour travailler sur… | Ouvrir |
| --- | --- |
| Les mécaniques de 511 jeux, avec 645 liens sources distincts | [5 070 situations](.agents/skills/quest-story-makers/references/corpus.md) |
| Les familles de missions et les idées de variantes | [250 archétypes](.agents/skills/quest-story-makers/references/archetypes.md) |
| Une tâche répétitive à couper, fusionner ou transformer | [Diagnostic en dix axes](.agents/skills/quest-story-makers/references/laboratoire.md) |
| Une histoire complète, du premier geste à la dernière image | [Les Voleurs de foudre](.agents/skills/quest-story-makers/references/orage.md) |
| Les arcs de compagnon, de faction et les activités courtes | [Sept formats de détours](.agents/skills/quest-story-makers/references/secondaires.md) |
| Les quêtes qui apparaissent et expirent selon le monde | [Offres et chronologie](.agents/skills/quest-story-makers/references/memoire.md) |
| Les croyances, témoins, loyautés et limites des PNJ | [Écriture et mémoire](.agents/skills/quest-story-makers/references/memoire.md) |
| Les répercussions jusqu’à la saison suivante | [Simulation de campagne](.agents/skills/quest-story-makers/scripts/saison.py) |
| Les passages obligatoires et références techniques | [Level Design Master et outils associés](.agents/skills/quest-story-makers/references/liaisons.md) |
| Les raccourcis et les découvertes de douze profils | [Profils et essais](.agents/skills/quest-story-makers/references/laboratoire.md) |

## Ouvrir le lecteur hors ligne

Dans une copie du dépôt, depuis sa racine, générer un fichier HTML autonome. Cette commande nécessite uniquement Python 3.9 ou plus récent et refuse d’écraser un fichier existant.

```sh
python .agents/skills/quest-story-makers/scripts/atlas.py atelier.html
```

Ouvrir ensuite `atelier.html` dans le navigateur. Chercher par jeu, statut ou mécanique. Sélectionner jusqu’à trois cas à comparer, passer d’un archétype à sa référence ou jouer à la campagne, à l’enquête et à la finale textuelle. Les données restent locales, seuls les liens vers les guides nécessitent Internet. Relancer l’export sous un nouveau nom après une mise à jour si l’on veut une nouvelle copie hors ligne.

## Une installation, des mises à jour centralisées

Ce dépôt est la source de référence. Un petit relais consulte la branche `main` à chaque activation, puis lit le guide et ses ressources à la même révision pendant toute la tâche. La prochaine activation prend les évolutions du guide, des exemples, du corpus et des outils. Les projets reliés n’ont pas à recevoir une nouvelle copie du contenu.

Avec Python 3.9 ou plus récent, depuis la racine d’une copie du dépôt, ces commandes prévisualisent puis installent le relais une fois pour le compte local. Elles ne modifient aucun jeu.

```sh
python install.py --user --dry-run
python install.py --user
```

| Utilisation | Codex | Claude Code |
| --- | --- | --- |
| Tous les projets du compte local | `~/.agents/skills/quest-story-makers/` | `~/.claude/skills/quest-story-makers/` |
| Projet partagé avec l’équipe | `.agents/skills/quest-story-makers/` | `.claude/skills/quest-story-makers/` |
| Appel explicite | `$quest-story-makers` | `/quest-story-makers` |

Pour une équipe ou un environnement de travail isolé, installer à la place le relais dans un projet existant avec `python install.py "../mon-jeu"`. Utiliser `--agent codex` ou `--agent claude` pour un seul outil. L’installateur refuse d’écraser une installation différente. Éviter les installations en double. Une ancienne copie autonome doit être comparée et ses adaptations conservées avant de la remplacer.

### Vérifier la révision utilisée

Demander au skill de préciser la révision lue. Le relais utilise le connecteur GitHub ou le [lecteur Python](distribution/quest-story-makers/resolve.py), qui récupère exclusivement les ressources publiques du dépôt. Depuis le répertoire du relais, `python resolve.py` affiche le guide et sa révision. Utiliser ensuite `python resolve.py --rev SHA_COMPLET references/corpus.md` en remplaçant le paramètre par cette révision. Ce lecteur n’envoie aucun fichier de jeu, n’écrit aucun fichier et n’exécute aucun script téléchargé.

Un accès GitHub est nécessaire pour recevoir les nouveautés. Le relais contient des consignes de secours hors ligne. Il n’installe ni service en arrière-plan ni dépendance dans le moteur. Son nom, sa description de déclenchement et les chemins de lecture restent locaux. Changer ces éléments demanderait de renouveler le relais. Les entrées de ce dépôt central servent au développement du guide. Celles à distribuer se trouvent dans [distribution](distribution/quest-story-makers/).

[Documentation Codex](https://developers.openai.com/codex/skills/) · [Documentation Claude Code](https://code.claude.com/docs/en/skills)

## Ce que le corpus change

Les [5 070 situations tirées de 511 jeux](.agents/skills/quest-story-makers/references/corpus.md) distinguent la place dans le récit des gestes demandés. Elles comprennent 442 cas de récupération ou de livraison dits « FedEx ». Les 510 premières entrées ont leur propre analyse. Les 4 560 situations complémentaires partagent une source et une lecture de conception par groupe, avec des gestes individuels. Certains liens ouvrent le sommaire d’une solution. Le corpus contient des révélations sur les missions.

- Comparer une simple commission de *Skyrim*, la poêle de *The Witcher 3* et la livraison de pizzas de *Death Stranding*. Le temps de trajet se justifie différemment selon la découverte, la charge et la route.
- Comparer la cueillette quotidienne de *World of Warcraft*, la production de *Factorio* et les constellations de *Breath of the Wild*. Confier le décompte au jeu quand il n’y a rien à déduire, organiser ou maîtriser.
- Comparer les rôles alternés d’un braquage de *GTA V* et la coordination d’un raid de *Destiny 2*. Vérifier que chacun joue au lieu d’attendre le partenaire qui tient le bouton.

## Exemples originaux

**[La sirène](.agents/skills/quest-story-makers/references/sirene.md)** · Pour guider un bac dans la brume, tu dois allumer une balise. Sa fréquence attire aussi une bête. Si tu comprends à quel moment elle ne peut plus virer, tu peux lui faire ouvrir un passage dans le hangar.

**[Cinq contrats](.agents/skills/quest-story-makers/references/contrats.md)** · Retourner une course truquée contre son organisateur, piéger une escroquerie à la table de jeu, apprendre à battre un champion, démasquer les doubles d’un convoi ou utiliser le bond d’une bête pour remonter un ravin.

Les guides couvrent aussi [la campagne](.agents/skills/quest-story-makers/references/campagne.md), [les dialogues](.agents/skills/quest-story-makers/references/scenes.md), [la génération de missions](.agents/skills/quest-story-makers/references/genres.md), [les essais](.agents/skills/quest-story-makers/references/essais.md) et [les conférences de conception](.agents/skills/quest-story-makers/references/atelier.md).

## Essayer les outils dans ce dépôt

Depuis sa racine, sans paquet supplémentaire, filtrer le corpus, jouer la maquette textuelle, contrôler les embranchements ou lancer les tests.

```sh
python .agents/skills/quest-story-makers/scripts/corpus.py --tag fedex
python .agents/skills/quest-story-makers/scripts/corpus.py --id M03 M11 M24
python .agents/skills/quest-story-makers/scripts/parcours.py .agents/skills/quest-story-makers/assets/sirene.json --jouer
python .agents/skills/quest-story-makers/scripts/parcours.py .agents/skills/quest-story-makers/assets/sirene.json --json
python -B -m unittest discover -s tests -v
```

Le [simulateur](.agents/skills/quest-story-makers/references/etats.md) vérifie les états, les impasses et les conditions du récit. Il ne teste pas le pilotage, l’IA, les sensations de jeu ou le plaisir des joueurs.

## Reproduire les essais de la V2

Depuis le **dossier du skill** `.agents/skills/quest-story-makers`, utiliser les commandes suivantes.

```sh
python scripts/corpus.py --bilan
python scripts/atelier.py --famille chasser
python scripts/parcours.py assets/orage.json --jouer
python scripts/profils.py assets/orage.json assets/lectures.json --fin libres
python scripts/chronique.py assets/ville.json podium +3 --offres assets/offres.json
python scripts/chronique.py assets/ville.json podium +3 treuil +10
python scripts/saison.py assets/orage.json assets/lectures.json assets/ville.json assets/saison.json --toutes
python scripts/liaisons.py assets/plan.json assets/passages.json
python scripts/transmission.py assets/orage.json assets/transmission.json --trace assets/trace-exemple.json
```

La [transmission aux cinq outils](.agents/skills/quest-story-makers/references/liaisons.md) prépare les données de travail et compare les actions d’un prototype aux états prévus. La trace fournie est synthétique.

Pour voir le contrôle anti-corvée, lancer séparément `python scripts/atelier.py --audit assets/avant-apres.json`. La première version impose six scans malgré une récupération anticipée. Le code de sortie 1 est voulu. La version réécrite propose de se hisser avec une bête en plein bond et accepte l’œuf déjà trouvé.

Le scénario de référence propose trois dénouements. Douze profils et trente états finaux distincts produisent 66 parcours de contrôle, avec six points de reprise chacun. Les actions supplémentaires, les chemins sans intervention et les délais sont testés séparément. Ce sont des modèles textuels et topologiques, sans prétention de validation physique ni d’étude de joueurs. Les autres outils restent facultatifs.
