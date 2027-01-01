# Rythme émotionnel et finales jouables

Dans [Les ailes de sel, Q091](../assets/missions-10.json), la crête s’effondre sous un char immobile. Le joueur sait déjà sangler une charge, tenir une dérive et délester une roue. Pour rallumer le phare, il doit faire tenir ces gestes dans un seul virage. Un détour antérieur peut lui valoir l’aide d’un passeur. Un équipage pressé peut tout de même atteindre le feu principal.

Le [simulateur](../scripts/finale.py) lit [les scènes et la palette](../assets/finale.json). Lancer les exemples depuis le répertoire contenant `SKILL.md`. Toutes les commandes rendent du JSON.

## 1. Composer le rythme avant d’écrire les scènes

```sh
python scripts/finale.py --missions Q011 Q012 Q091
python scripts/finale.py --analyser suspense suspense horreur
python scripts/finale.py --composer 5 --debut curiosité --cible 2 4 1 5 2 --exclure horreur
```

- `--missions` conserve l’ordre et les répétitions. Chaque ligne associe la cible déclarée de la mission à une piste générique de mise en scène. Les exemples de la palette sont à adapter au lieu et aux personnages. Ils ne décrivent aucune action supplémentaire du catalogue.
- `--analyser` accepte les noms des nuances. Il signale une même cible deux fois de suite, un troisième moment consécutif dans le même registre ou un troisième moment à intensité élevée (4 ou 5). Les positions commencent à 1. Un long siège peut justifier une tension continue. Modifier la trajectoire seulement si le joueur répète aussi la même expérience.
- `--composer` cherche de 1 à 12 intentions distinctes parmi les 64 nuances. Le départ, la liste d’exclusions et la cible sont facultatifs. Sans courbe demandée, il répète 2, 4, 2, 5, 3. Il conserve les 128 meilleurs débuts à chaque étape et paie trois points par cran d’écart, cinq pour deux registres voisins identiques et quatre pour chaque fenêtre de trois moments intenses. Une solution moins coûteuse peut exister. Le coût sert à comparer des propositions pour une même demande.

**Passer d’une nuance à une scène.** Pour une respiration entre la course et le phare, laisser le joueur choisir son point de vue dans la baie sans faire avancer la marée. Les voiles des bateaux se déploient à mesure qu’il gagne la falaise. S’il repart tout de suite, la première voile donne déjà le cap. Pour une émotion plus vive, montrer une voile qui se rabat et laisser le joueur lui envoyer un signal depuis la crête. Vérifier en essai quelle action il a réellement tentée.

Les intensités sont des intentions d’écriture. Chaque entrée précise un registre, un levier de jeu, un signe perceptible et un risque à surveiller. Interroger les joueurs sans donner le nom de l’émotion visée. Leur demander à quel moment ils ont changé de plan, ce qui a attiré leur attention et ce qu’ils feraient à la reprise.

## 2. Essayer le dernier virage

```sh
python scripts/finale.py --profil direct --jouer
python scripts/finale.py --profil direct --jouer arrimer deriver
python scripts/finale.py --profil direct --jouer arrimer deriver alleger hisser
python scripts/finale.py --profil allie --jouer arrimer deriver remorquer galerie
python scripts/finale.py --profil explorateur --jouer arrimer deriver alleger refleter
python scripts/finale.py --profil complet --jouer arrimer deriver remorquer baliser
python scripts/finale.py --profil direct --jouer arrimer deriver virer securiser guider
```

`--jouer` sans action ouvre la première scène. Lire `texte` et `choix`, puis reprendre la commande en ajoutant l’action choisie. Le simulateur rejoue le chemin depuis le début. Pour un essai à l’aveugle, masquer les chemins ci-dessus et la rubrique `bloques`, qui indique au concepteur les prérequis manquants.

| Parcours | Acquisition utile | Décision au phare | Trace après le convoi |
|---|---|---|---|
| Direct | Les trois gestes de pilotage | Délester la roue et hisser au sec | La crête devient praticable de nuit |
| Allié | Passeur sauvé et arche reconnue | Remorquer par la galerie | Les apprentis y apprennent la passe |
| Explorateur | Arche reconnue et prisme récupéré | Dévier une partie du feu | Deux routes s’éclairent |
| Complet | Passeur, arche et prisme | Confier le prisme au passeur | La voile guide les novices |
| Virage manqué | Arrimage et dérive | Tendre les miroirs et guider le convoi | Le phare attend une lentille neuve |

Le cinquième parcours reste accessible à tous. Le joueur a perdu la lentille, il lui reste la responsabilité du convoi. Éviter la coupure immédiate sur un écran de résultat. Laisser conduire le sauvetage et revenir voir ce que la première traversée a changé.

## 3. Chercher ce qui casse

```sh
python scripts/finale.py --audit
python scripts/finale.py --profil brouille --jouer arrimer deriver
python scripts/finale.py --profil complet --sans passeur --jouer arrimer deriver
python scripts/finale.py --profil direct --sans lagune --jouer
```

Dans le profil `brouille`, avoir sauvé le passeur ne suffit plus. Le pilote a détourné son mât depuis cette rencontre. Retirer `passeur` du profil complet ferme la galerie et conserve les deux feux. Retirer l’entraînement de la lagune prive le pilote d’une seconde pratique de l’arrimage et de la dérive. La dernière commande reproduit volontairement un début bloqué.

Pour chaque historique déclaré, l’audit explore les couples scène et ensemble de faits. Il garde un chemin court vers chaque fin et remonte les chemins depuis les sorties pour déceler aussi les boucles closes. Il rejoue chaque profil sans aucun détour, puis en retirant séparément chaque épisode facultatif. `retraits` indique les fins perdues et ouvertes. Conserver un chemin de preuve avec chaque anomalie pour pouvoir la reproduire.

**Corrections à essayer dans une copie du JSON**

- Si `arrimer` exige `alliance`, le joueur pressé est bloqué au départ. Donner au passeur un rôle au croisement et rendre l’arrimage au pilote.
- Si `virer` va directement à `secours`, le sauvetage est raconté à la place du joueur. Rétablir les miroirs à fixer puis la courbe à tenir.
- Si `guider` renvoie à `brouillard` sans sortie, les actions affichées cachent une impasse. Rendre la baie accessible et vérifier le devenir de la lentille.
- Si une visite ajoute uniquement une ligne de dialogue, la liste des fins peut rester identique. Vérifier le sens de cette visite en relisant ses effets dans les scènes. Une fin supplémentaire ne justifie pas à elle seule une quête.

Un résultat valide couvre les historiques fournis, la suppression de tout le facultatif et les retraits isolés. Déclarer explicitement les autres combinaisons critiques. Le simulateur contrôle les portes d’accès écrites dans les données. Les gestes physiques, la possibilité de les enchaîner à temps et la compréhension des indices se testent dans le jeu.

## 4. Adapter la finale à sa campagne

Copier [finale.json](../assets/finale.json) dans le projet et indiquer son chemin avec `--source`. Le catalogue utilisé par `--missions` reste celui du skill.

1. Définir `mission`, `depart` et les faits possibles dans `faits`. Chaque clé de `maitrise` fixe un minimum de deux à cinquante leçons distinctes.
2. Inscrire dans `lecons` les situations jouées. Chaque entrée décrit son `texte`, les `gestes` pratiqués et les faits qu’elle `ajoute` ou `retire`. Marquer `optionnelle` à vrai pour un détour. Un tutoriel seulement regardé ne prouve aucun geste. Si un joueur évite une manœuvre dans une scène, prévoir une variante de la leçon qui omet ce geste.
3. Écrire dans `profils` des listes ordonnées d’identifiants de leçons sans doublon. Couvrir un joueur pressé, un explorateur, un allié qui tient parole et un ancien allié qui a changé de camp. Inscrire seulement les actes réellement effectués dans chaque historique.
4. Donner à chaque entrée de `scenes` un `texte` et soit une `fin` nommée, soit des `actions`. Une action contient `id`, `texte`, `resultat` et `vers`. Les listes facultatives `gestes` et `si` exigent tous leurs acquis et faits respectifs. `sauf` écarte l’action dès qu’un de ses faits est présent. Appliquer `retire` et `ajoute` après le geste. Marquer `revers` à vrai pour exiger que le joueur conserve une action de reprise menant à une sortie.
5. Conserver ou adapter `palette`. Chaque nuance comporte `registre`, `intensite` de 1 à 5, `levier`, `signe` et `vigilance`. Relancer la composition et l’audit après toute modification des acquis.

L’audit échoue si un scénario testé contient une impasse, si un revers termine immédiatement la partie, si une commande est inaccessible à tous les profils déclarés ou si aucune commande atteignable ne mobilise une maîtrise donnée. Il interrompt l’examen au-delà de 12 000 états par exploration. Le code de sortie vaut 0 en cas de succès, 1 pour un audit négatif et 2 pour une donnée, une commande ou une exploration invalide.
