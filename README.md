# Quest & StoryMakers · V2

**Qu’est-ce que le joueur aura envie d’essayer ?** Une quête peut respecter le lore, avoir des dialogues soignés et rester une corvée. Ce skill pour Codex et Claude Code part de ce que le joueur peut faire, puis construit les personnages, la progression et les conséquences autour de cette expérience.

[Guide principal](.agents/skills/quest-story-makers/SKILL.md) · [Corpus de 510 cas](.agents/skills/quest-story-makers/references/corpus.md) · [Test du joueur](.agents/skills/quest-story-makers/references/selection.md) · [Relais GitHub](distribution/quest-story-makers/SKILL.md)

## Ce que contient la V2

| Pour travailler sur… | Ouvrir |
| --- | --- |
| Les mécaniques de 115 jeux, avec 252 liens sources distincts | [510 études de cas](.agents/skills/quest-story-makers/references/corpus.md) |
| Les familles de missions et les idées de variantes | [100 archétypes](.agents/skills/quest-story-makers/references/archetypes.md) |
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

Ouvrir ensuite `atelier.html` dans le navigateur. Chercher par jeu, statut ou mécanique. Sélectionner jusqu’à trois cas à comparer, passer d’un archétype à sa référence ou jouer la finale textuelle. Les données restent locales, seuls les liens vers les guides nécessitent Internet. Relancer l’export sous un nouveau nom après une mise à jour si l’on veut une nouvelle copie hors ligne.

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

Les [510 études de cas tirées de 115 jeux](.agents/skills/quest-story-makers/references/corpus.md) distinguent la place dans le récit des gestes demandés. Elles comprennent 88 cas de récupération ou de livraison dits « FedEx ». Chaque ligne relie le déroulement à une source et propose une lecture critique. Le corpus contient des révélations sur les missions.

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
