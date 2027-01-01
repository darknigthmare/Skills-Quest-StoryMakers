# Skills-Quest&StoryMakers

Un skill en français pour écrire des quêtes, des missions et des campagnes que l’on a envie de jouer. Il part des règles du monde, du métier des personnages et de ce que le joueur peut réellement faire. Quand le meilleur choix consiste à couper une mission, il explique ce que le jeu y gagne et où replacer les éléments utiles.

**[Lire le skill](.agents/skills/quest-story-makers/SKILL.md)** · [Essayer une enquête](.agents/skills/quest-story-makers/references/banc.md) · [Jouer une mission sur papier](.agents/skills/quest-story-makers/references/cadre.md) · [Parcourir les références](.agents/skills/quest-story-makers/references/atelier.md)

## Ce qu’on veut éviter

> « Rapporte dix batteries à la mineuse. »

Le joueur a déjà remis la génératrice en marche. La mineuse n’a aucune raison de patienter dans le noir. À la lampisterie, la lumière révèle plutôt une anomalie dans les traits de taille au chambranle. Pourquoi Léonie était-elle plus grande à dix ans qu’à onze ? Le joueur déplace un petit banc. Au dos, son père a laissé une note au crayon. La suite dépend de ce que le joueur décide de lui montrer.

C’est [La taille du banc](.agents/skills/quest-story-makers/references/banc.md). Pour une autre façon de raconter par le jeu, [Dans le cadre](.agents/skills/quest-story-makers/references/cadre.md) fait d’une simple modulation de l’accélérateur un geste d’amitié. [La relève du dimanche](.agents/skills/quest-story-makers/references/campagne.md) montre comment faire évoluer une relation sur plusieurs chapitres en changeant le rôle du joueur.

## Utilisation

Le dossier [quest-story-makers](.agents/skills/quest-story-makers) contient la version complète, avec un seul fichier d’entrée et des ressources chargées à la demande. Pour un autre jeu, copier **le dossier complet** dans le répertoire souhaité du projet. Préserver les éventuelles adaptations locales déjà présentes.

| Environnement | Emplacement dans le jeu | Invocation |
| --- | --- | --- |
| Codex | `.agents/skills/quest-story-makers/` | `$quest-story-makers` |
| Claude Code | `.claude/skills/quest-story-makers/` | `/quest-story-makers` |

Dans ce dépôt, [l’entrée Claude Code](.claude/skills/quest-story-makers/SKILL.md) renvoie à la version complète. Pour un projet utilisant les deux agents, copier les deux arborescences en conservant leurs chemins. Pour Claude Code seul, copier la version complète directement à son emplacement. Aucune dépendance pour la partie rédactionnelle.

### Trois demandes à essayer

- « Audite les cinq quêtes de la première région. Repère la première étape où un joueur risque de décrocher. Réécris celle qui en a le plus besoin et conserve les lieux jouables. »
- « Construis une campagne où deux sœurs apprennent à se faire confiance en jouant. La fin est imposée. Fais-la tenir si je ne fais aucune quête secondaire. »
- « Écris une mission coopérative sans HUD dans laquelle chaque poste de l’équipage remarque quelque chose de différent. Prévois le retour d’un joueur en cours de partie. »

## Outils de conception

- [Fiche de mission](.agents/skills/quest-story-makers/assets/fiche.md) et [écriture des scènes](.agents/skills/quest-story-makers/references/scenes.md)
- [Genres et génération de missions](.agents/skills/quest-story-makers/references/genres.md) et [essais avec des joueurs](.agents/skills/quest-story-makers/references/essais.md)
- [Contrôle des embranchements](.agents/skills/quest-story-makers/references/etats.md) et [exemple de données](.agents/skills/quest-story-makers/assets/cadre.json)

Depuis la racine du dépôt, avec Python 3.9 ou plus récent et sans paquet à installer, lancer au choix le contrôle de l’exemple, sa lecture interactive ou les tests.

```sh
python .agents/skills/quest-story-makers/scripts/parcours.py .agents/skills/quest-story-makers/assets/cadre.json
python .agents/skills/quest-story-makers/scripts/parcours.py .agents/skills/quest-story-makers/assets/cadre.json --jouer
python -m unittest discover -s tests -v
```

Le simulateur explore les états déclarés, les impasses et les conditions de continuité. La lecture interactive est une maquette textuelle de l’histoire. Elle n’évalue ni les sensations de pilotage ni la qualité littéraire. Le dernier mot revient aux essais dans le jeu.
