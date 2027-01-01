# Relier scénario, niveau et production

## Partir du projet ouvert

Vérifier ses instructions et les entrées réellement installées. Si une référence centrale est utile, résoudre sa branche une fois et garder la même révision pour ses documents pendant la tâche. Ne pas supposer qu’un outil externe est présent ou a déjà créé une scène. Ne pas publier de documents, images ou données du projet vers un service tiers.

| Besoin | Ressource de référence | Échange attendu |
| --- | --- | --- |
| Déterminer ce qui est spatialement jouable | [Level Design Master](https://github.com/darknigthmare/Skills-LevelDesignMaster/blob/main/.agents/skills/level-design-master/SKILL.md) | Fournir salles, portes, actions, rythmes et échappatoires. Récupérer tracé court, alternatives et résultats des tests moteur. |
| Préserver une référence précise | [Fidelity Followers](https://github.com/darknigthmare/Skills-FidelityFollowers/blob/main/.agents/skills/fidelity-followers/SKILL.md) | Si une fidélité est demandée, identifier document, version, détail attesté et liberté laissée. Ne pas transformer une proposition en canon. |
| Gérer les contraintes techniques | [NextGen Contextual Tech](https://github.com/darknigthmare/Skills-NextGenContextualTech/blob/main/nextgen-contextual-tech/SKILL.md) | Indiquer cible, scène sensible et continuité de mission. Relever les mesures et les limites sur la version réellement testée. |
| Préparer un prototype si le projet utilise cette chaîne | [GameFactory-3A](https://github.com/OpenDCAI/GameFactory-3A/blob/main/agent_skills/setting_overview.md) | Décrire la boucle, les entrées, la règle de réussite, les systèmes disponibles et la scène minimale. Vérifier les moteurs et moyens admis dans la révision actuelle. |
| Produire un objet éditable dans un projet Three.js | [img2threejs](https://github.com/img2threejs/img2threejs) | Si une image exploitable est fournie, transmettre localement échelle, axes, pièces manipulables et points d’attache. Vérifier le résultat en jeu, y compris les collisions. |

## Contrôler les chemins promis

Depuis le dossier du skill, `python scripts/liaisons.py assets/plan.json assets/passages.json` teste une maquette minimale. Il s’agit du sous-ensemble topologique, pas d’un niveau complet à rendre. Le lecteur accepte aussi le [plan Écluse 07](https://github.com/darknigthmare/Skills-LevelDesignMaster/blob/3087f4eb9cd5193cf8efa94c4496c57b3f3e3c0e/.agents/skills/level-design-master/assets/blockout.json) avec `assets/ecluse.json`. Fournir en premier argument le fichier local du plan.

Pour chaque passage donner un nom de scène, une salle, les objectifs déjà acquis dans `avec` et ceux qui ne doivent pas encore l’être dans `sans`. Déclarer `obligatoire` si toutes les routes de sortie doivent traverser cet état. `acquis` à la racine du contrat permet de rejouer le niveau avec des mécanismes déjà activés. Un événement déjà résolu peut rendre une scène d’introduction inutile. Dans ce cas, tester un contrat de reprise distinct.

Le lecteur part de `start`, franchit les liens bidirectionnels `a` et `b` si leurs `needs` sont obtenus, permet de prendre les `goals` à leur salle et s’arrête à `exit` avec `required`. Il cherche ensuite à éviter chaque passage obligatoire. Un contournement produit un trajet témoin. Corriger la scène pour que l’initiative du joueur soit accueillie avant d’envisager de fermer le raccourci.

Les ressources restent acquises. Les transitions à sens unique, obstacles physiques, champs de vision, objets consommables et temps de déplacement réels ne sont pas simulés. Pour ces aspects, utiliser le plan détaillé et un essai du moteur. Les plans qui demandent des règles de liaison inconnues doivent être adaptés explicitement.

## Exemple de transmission pour Les Voleurs de foudre

1. **Niveau.** Prévoir deux lignes de conduite, une ouverture sous les gradins, une sortie du banc vers le stade. On doit voir les lampes du port s’éteindre depuis la piste et le banc. Tester la trappe avant le dialogue avec Ise.
2. **Continuité.** Ne pas décharger le fait `bobine` avec le décor de l’atelier. L’annonce de disqualification demande un témoin de la collision. Après reprise, ne pas rejouer le déclencheur du premier tour.
3. **Prototypage.** Une seule boucle de rail, une navette, une caméra et un portique capable d’absorber ou de rendre la charge. Mesurer l’instant où le joueur perçoit le changement. Valider le demi-tour sans foule ni effets supplémentaires.
4. **Accessoires.** La bobine doit pouvoir quitter le logement de la navette et entrer dans le lecteur du stade. Garder la même poignée, la même échelle, un repère tactile et une forme identifiable à distance. Définir pivot, collision, états vide et occupé.
5. **Retour de test.** Relever plateforme, révision, trajet, geste voulu, réponse observée, coût d’image ou chargement si mesuré, défaut de continuité et correction. Si seul le graphe a été essayé, le préciser.

## Préparer un trajet et comparer un retour de jeu

Depuis le dossier du skill, exécuter la commande suivante pour la finale.

```sh
python scripts/transmission.py assets/orage.json assets/transmission.json --trace assets/trace-exemple.json
```

Le [brief de départ](../assets/transmission.json) choisit une suite d’actions. Le script la rejoue depuis la grille et calcule les gestes possibles à chaque embranchement. Il produit sur la sortie standard une fiche JSON par besoin déclaré dans un même rapport. Supprimer les rubriques inutiles. Une demande de niveau peut être traitée seule. Les noms de scènes sont des points de repère à relier au plan, pas des salles supposées exister.

- **Niveau.** Tester le décrochage vers la trappe avec les deux mains sur les commandes. Vérifier la lisibilité et la distance, puis les passages obligatoires avec le plan.
- **Fidélité.** Joindre la source et distinguer le détail imposé de la marge de création.
- **Technique.** Identifier le matériel, le risque et le moment où mesurer. Reporter uniquement les résultats réellement observés.
- **Prototype.** Transmettre commandes, moteur, boucle, direction artistique, périmètre et critère de réussite. Reprendre le trajet et ses alternatives dans le moteur choisi.
- **Accessoire.** En Three.js, attendre une image exploitable quand il en faut une. La présence d’un chemin de fichier ne prouve ni le contenu ni les droits d’usage.

Le [registre](../assets/outils.json) indique les versions consultées pour écrire ces fiches. Pour une nouvelle mission, suivre les versions du projet ou résoudre les guides à jour. Le script prépare les données pour l’agent qui pilote la production. Il n’appelle aucun service à distance, ne lit aucune image, n’installe rien et ne lance pas de moteur. Les fiches sont un format local de travail, sans supposer que ces cinq outils possèdent une API commune.

Sans `--trace`, le rapport donne les attentes avant le test. Pour comparer une session, enregistrer après chaque action son identifiant `action`, la `scene` atteinte et tous les `faits` narratifs alors actifs, y compris ceux acquis plus tôt. Fournir ce tableau JSON à `--trace`. L’[exemple inclus](../assets/trace-exemple.json) est synthétique. Supprimer `bobine` du deuxième relevé dans une copie permet de reproduire une perte de sauvegarde. Le rapport indique l’écart à l’étape 2. Un autre choix légitime demande un autre trajet de référence. Les codes de sortie sont 0 pour un rapport sans écart, 1 pour une divergence observée et 2 pour une entrée invalide.
