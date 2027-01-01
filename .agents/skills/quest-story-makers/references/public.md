# Concevoir une mission pour un projet inconnu

**Point de départ.** Que peut essayer la personne qui joue avant qu’un personnage lui explique quoi faire ? Où trouve-t-elle cette possibilité dans le monde ? Comment découvre-t-elle les conséquences de son geste ? Répondre par une situation jouable. Adapter la longueur au besoin, du détour de quinze secondes jusqu’à une campagne complète.

## En cinq minutes

Les exemples de ce guide se lancent depuis le dossier contenant le guide principal. Utiliser Python 3.9 ou plus récent. Aucune clé d’API, aucun compte de jeu, aucune installation dans le projet à lire. Donner le chemin de son jeu uniquement aux commandes qui le demandent. Garder les profils, les rapports et les scènes de travail dans un dossier privé séparé.

```sh
python scripts/projets.py --manifeste assets/banc-essai.json
python scripts/singularite.py assets/corvee.json
python scripts/singularite.py assets/scene-oreille.json --profil assets/profil-oreille.json --acquis salle_ouverte --acquis corde --acquis diapason --essais
python scripts/acteurs.py --jouer
python scripts/atlas.py Atelier.html
```

Le [banc de démonstration](../assets/banc-essai.json) exécute neuf vérifications sur trois univers fictifs. L’Atlas donne accès aux mêmes trois scènes dans **Tester une scène**, aux repères spécialisés dans **Genres et références** et à une histoire jouable dans **La dernière mue**. Les onglets de la V6 restent disponibles.

### Selon les matériaux dont tu disposes

| Ce qui existe | Par où commencer | Ce qu’on peut affirmer |
| --- | --- | --- |
| Une phrase, une intention | Écrire un geste et ce qui lui résiste. Proposer une conséquence qui donne envie de revenir. | Une piste de création |
| Une bible sans code | Distinguer lois du monde, croyances et intentions de production. Proposer le minimum de nouvelles commandes. | Une compatibilité narrative sous hypothèses |
| Du code sans bible | Observer les entrées, les états, les données de carte, le début et la fin d’une partie | Une compatibilité statique pour les éléments identifiés |
| Un jeu en production | Croiser règles, architecture, commandes, variante, sauvegarde et inventaire à la date de la scène | Une proposition intégrable après test dans le moteur |
| Un format propriétaire, des niveaux binaires ou un jeu de table | Fournir un profil local et des exemples de partie. Décrire régions, portes et gestes avec des identifiants stables. | Une simulation des hypothèses fournies |

Pour un projet tiers, conserver les noms, pronoms, variantes de langue et conventions de l’équipe. Les clés des fichiers d’échange restent stables. Les valeurs sont du texte UTF-8. Le repérage lexical reconnaît surtout du français et de l’anglais. Dans une autre langue, préférer les sources désignées, le vocabulaire local et les identifiants explicites. Le lecteur ne traduit pas automatiquement une bible entière.

## Une seule commande pour rapprocher les sources

Le [conseiller](../scripts/conseiller.py) appelle les lecteurs du projet, recherche des familles et des cas proches puis vérifie, si elles sont fournies, les scènes proposées. Les chemins de `--source` sont relatifs au dossier du jeu. Adapter ces chemins aux fichiers réellement présents.

```sh
python scripts/conseiller.py ../jeu
python scripts/conseiller.py ../jeu --source README.md --source docs/monde.md --source src/interaction.ts --genre enquete
python scripts/conseiller.py ../jeu --profil ../prive/profil.json --scene ../prive/scene.json --acquis crochet --acquis crue
```

1. **Lire les preuves.** Ouvrir les passages recensés par le [lecteur d’univers](univers.md). Une occurrence, une fonction d’affichage ou un test trouvé sur disque ne rend pas une action disponible. Les fonctions de code détectées restent des candidats tant qu’une entrée correspondante ou une confirmation explicite ne les étaye. Un fichier absent ou une contradiction ne doit pas être compensé par un exemple du corpus.
2. **Choisir un rapprochement.** Les [vingt orientations](../assets/empreintes.json) ne constituent ni une taxonomie exhaustive ni des règles de licence. Le conseiller rapproche des principes et leurs essais. Il laisse les personnages, décors et coutumes à leur univers d’origine. Un filtre explicite `--genre` prend le dessus sur une orientation. Ajouter `--mode` ou `--role` pour restreindre le contexte. Employer [un complément local](reperes.md) si l’activité manque.
3. **Écrire une scène.** Composer avec des gestes possibles dans ce jeu. Le conseiller ne prétend pas écrire un récit fini à partir de mots-clés. L’auteur ou l’agent rédige les propositions, le script élimine les voies impossibles et peut produire une version sans révélations pour le joueur. Relire le geste, l’incident et la réaction à voix haute. Couper les phrases qui expliquent ce que l’action vient déjà de montrer.
4. **Rendre les réactions spécifiques.** Pour chaque personnage important, noter ce qu’il veut aujourd’hui, ce qu’il perçoit, ce qu’il croit à tort et ce qu’il ne sait pas. Utiliser [les acteurs et les récompenses](acteurs.md) si plusieurs intentions se croisent. Séparer coutume du groupe, choix individuel et règle de mission.
5. **Tester l’exception.** Retirer l’outil facultatif. Déplacer la scène après l’événement qui la rend caduque. Fermer une entrée. Revenir après échec. Modifier une récompense pour qu’elle contredise la culture locale. Faire jouer le résultat sans citer les sources d’inspiration.

### Contrat de scène et de profil

Les fichiers de démonstration correspondent à trois problèmes différents.

| Exemple | Ce qu’il faut faire varier |
| --- | --- |
| [Profil du théâtre](../assets/profil-oreille.json) et [scène du piano](../assets/scene-oreille.json) | Sans corde, la poulie ne sert plus. Sans diapason, la résonance ne peut pas couvrir le verrou. Après le bal, la scène disparaît. |
| [Profil de course](../assets/profil-course.json) et [scène du relais](../assets/scene-course.json) | Une coéquipière absente retire la passe de main. Un raccourci interdit reste interdit. |
| [Profil de cuisine](../assets/profil-cuisine.json) et [scène du banquet](../assets/scene-cuisine.json) | Le service froid consomme la seule réserve de glace. Demander de faire l’aller-retour par le même moyen rend la proposition impossible. |

Le profil de référence s’utilise avec `--profil`. Déclarer `confirme` uniquement pour les gestes que l’équipe reconnaît comme disponibles. Un JSON lu par hasard pendant l’inventaire ne gagne pas ce privilège. Utiliser `--acquis` à chaque fois qu’une capacité, une ressource ou un événement passé s’applique. Le statut « proposable » reste limité à ces données.

| Champs de la scène | Sens |
| --- | --- |
| `id`, `titre`, `role`, `lieu` | Identité, personne incarnée et point de départ. Employer l’identifiant exact du lieu pour un trajet. |
| `amorce`, `obstacle`, `absence` | Ce que le joueur découvre, ce qui résiste, ce qui arrive sans lui |
| `indices`, `noms` | Signes dans le monde et noms particuliers à masquer lors de la comparaison |
| `regles`, `apres`, `avant` | Lois indispensables et bornes chronologiques facultatives |
| `voies` | Liste d’actions. Chaque entrée donne `id`, `geste`, `texte`, `effet` et `retour`. Le retour est une conséquence différée. |
| `vers`, `retour_requis`, `requiert`, `regles` d’une voie | Destination, vérification du trajet retour, conditions et lois propres à cette solution |
| `deduction` et `perte` d’une voie | Quand un nombre sert au jeu, quelle décision en dépend et que perd-on en supprimant ce nombre ? |

La réponse `scene` ne contient que l’amorce, les indications et les choix retenus. Les conséquences sont dans `voies`. En cas de doute, consulter `ecartees` et `a_revoir`. Une scène sans issue admissible, une contradiction ou une incertitude sur les preuves peut suspendre la sortie destinée au joueur. Une voie facultative indisponible peut disparaître tandis que l’autre demeure.

### Détecter le remplissage et les fausses variantes

```sh
python scripts/singularite.py assets/corvee.json
python scripts/singularite.py assets/scene-course.json --autre assets/scene-cuisine.json
```

Le [contrôle éditorial](../scripts/singularite.py) compare les actions, leurs effets et les retours après avoir masqué le rôle, le lieu et les noms fournis. Le signal `permutation` concerne des formulations très proches malgré le changement de décor. Le rapport relève aussi le comptage sans explication, la prime comme seule conséquence, l’absence d’indice, la convergence identique et l’inaction équivalente. Un texte reformulé peut échapper à la détection. Le test décisif consiste à enlever une loi ou une capacité et à se demander si la solution, l’émotion ou la lecture du lieu change vraiment.

Compter les dalles d’une cour pour dix pièces laisse peu de raisons de s’impliquer. Compter les coups qui séparent deux engrenages pendant que la passerelle tourne peut révéler lequel est cassé. Garder le nombre quand sa lecture permet une décision jouable. Un seul geste remarquable peut suffire.

### Refaire les contrôles à chaque évolution

Le [lanceur multi-projets](../scripts/projets.py) accepte plusieurs racines ou un manifeste local. Dupliquer le banc fourni hors du dépôt central. Les dossiers du manifeste sont résolus depuis le fichier. Chaque projet peut préciser ses `sources`, un `profil` en objet JSON, une `limite`, des compteurs `attendus`, des `sondes` avec `besoin` et `attendu`, et des `scenes` avec `scene`, `acquis`, `attendu` et `nombre_voies`. Conserver chaque entrée en dehors des dossiers de preuve. Un manifeste contient des chemins, le lire avant de l’utiliser.

```sh
python scripts/projets.py ../jeu-a ../jeu-b
python scripts/projets.py --manifeste ../prive/essais.json
python scripts/projets.py --manifeste ../prive/essais.json --details-locaux
```

Par défaut, le rapport de lot indique des numéros, des compteurs et des statuts. Il n’exporte ni titres de projets, ni chemins, ni extraits. Les rapports du conseiller et les détails locaux peuvent contenir des informations privées. Les conserver dans l’équipe. La commande de lot renvoie 0 si aucun écart ni problème de lecture n’est détecté, 1 si un cas diverge ou doit être revu, 2 pour les erreurs de saisie. « Inventaire seul » ne prouve aucune capacité.

### Utilisation publique et confidentialité

Les lecteurs travaillent localement sans démarrer le moteur ni exécuter le code parcouru. Une copie du dépôt suffit. Le relais d’agent lit le guide central depuis GitHub et fige sa révision pendant une tâche. Les exemples publics, noms inventés et données simulées servent de démonstration. Ne pas recopier une bible, une partie privée ou une trace nominative dans le dépôt commun. Garder les profils de jeu distincts, même pendant une série d’essais. Indiquer les tests réellement faits et ce qui reste à observer avec une personne aux commandes.

## Quick start in English

Start with the player’s next decision. Use the local project as the authority for verbs, culture, constraints and access. Run `python scripts/conseiller.py /path/to/game` from the guide folder. Review the referenced lines, then pass a local `--profil` and one or more `--scene` files. For games that use another language or proprietary assets, provide the confirmed facts in UTF-8 JSON. Keep the field names from the samples. Do not copy fictional rules from one project to another.

Run `python scripts/atlas.py Studio.html` for an offline example. The example UI and CLI diagnostics are in French. Ask the writing agent for the language and format your team uses. Source links open external sites only when selected. The batch command `python scripts/projets.py --manifeste assets/banc-essai.json` checks three fictional projects. No player telemetry is needed.
