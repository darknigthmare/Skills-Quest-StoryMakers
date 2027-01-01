# Quand le joueur prend les devants

À la Cale du Croissant, on a mouillé la cloche du chenal sur ta place habituelle. Tu peux t’amarrer ailleurs. Tu peux aussi détacher la cloche et la tirer contre les coques du chantier. Le bruit attire les marcheurs de vase. Le joueur vient de provoquer [La cloche des grèves, Q051](../assets/missions-06.json).

Le [simulateur](../scripts/initiatives.py) permet d’éprouver cette chaîne de causes, le temps de réaction des témoins et les limites d’un ordre à distance. Le [profil du Croissant](../assets/initiatives.json) décrit la situation, les moyens, les équipages et les suites. Les autres fiches de la banque restent des propositions à adapter.

## Prendre la barre

Depuis le dossier qui contient `SKILL.md`, lancer la partie et saisir les gestes ou leurs numéros. `q` quitte la partie. Seul `attendre N` avance le temps. Un tour représente ici une étape de la marée. Aucun délai ne court pendant qu’on lit.

```sh
python scripts/initiatives.py --jouer
```

Sans `--jouer`, on reçoit une vue JSON de conception avec les faits internes, les traces datées, les stocks, les offres et les commandes disponibles. Chaque ligne suivante ouvre une partie indépendante.

```sh
python scripts/initiatives.py "agir cloche" "agir regagner" "attendre 5"
python scripts/initiatives.py "agir cloche" "agir avertir" "attendre 2" "ordre Q051 bateliers remorquer" "attendre 3" "intervenir reouverture guetter"
python scripts/initiatives.py "agir cloche" "attendre 2" "ordre Q051 gabiers remorquer" "attendre 3" "intervenir passerelle arrimer"
```

- **Prévenir le danger.** Replacer la cloche avant le premier tour annule la réaction du troupeau. Le chantier reste paisible. Aucun PNJ ne vient réclamer une mission.
- **Dire la vérité.** Au tour 1, on sent les coques trembler. Au tour 2, Sila a besoin de renforts. Si le pilote lui a parlé, elle compte sur sa connaissance de la cloche. Sinon, elle cherche encore qui l’a déplacée. L’auteur connaît la cause dans les deux cas.
- **Laisser agir les gabiers.** Ils savent lever un mât et jugent la manœuvre de remorquage trop risquée. Le repli consomme la poulie et laisse l’amarre à disposition pour fixer le pont. Dans l’autre branche, le bac de Dom a besoin d’une toile pour rouvrir le chenal au drapeau.

## Confier le risque à quelqu’un

À partir du tour 2, `intervenir Q051 mat` couche aussitôt le mât en consommant une poulie. La résolution immédiate représente ici le geste du pilote sur place. Pour une délégation, comparer la durée du trajet, le niveau de l’équipe, le seuil de l’ordre et la ressource réellement engagée.

| Ordre | Ce que sait faire l’équipe | Décision et état du chantier |
| --- | --- | --- |
| `ordre Q051 bateliers mat` | Levage 1 sur 2 | Refus prudent. Les ressources et l’offre restent disponibles. |
| `ordre Q051 bateliers remorquer` | Barre 3 sur 3 | Départ avec l’amarre. Deux tours plus tard, la digue est libre. |
| `ordre Q051 gabiers remorquer` | Barre 2 sur 3, levage 2 sur 2 | Repli autonome vers le mât. Sans poulie, le départ est impossible. |
| `ordre Q051 fratrie remorquer` | Barre 1 sur 3 | Les sœurs tentent la manœuvre. Le câble se coince et elles appellent à l’aide. |

L’équipe reste indisponible pendant le trajet. L’ordre ne peut partir que si l’arrivée prévue respecte l’échéance, dernier tour inclus. Le stock est débité une seule fois au départ. Pour l’équipe en détresse, le délai de secours est distinct de la date de départ et sa borne finale est exclue.

Tester les deux issues à partir du même journal. Utiliser un nom de fichier libre. Le simulateur refuse d’écraser une sauvegarde.

```sh
python scripts/initiatives.py "agir cloche" "attendre 2" "ordre Q051 fratrie remorquer" "attendre 2" --sauver alarme.json
python scripts/initiatives.py --reprendre alarme.json "secourir Q051" "attendre 1"
python scripts/initiatives.py --reprendre alarme.json "attendre 3" "intervenir barque cueillir" "agir poste" "attendre 1"
```

Au tour 4, le pilote peut libérer le câble. Au tour 5, il est encore temps. Au tour 6, les sœurs sont perdues et l’amarre aussi. Au tour 7, un veilleur repère les apprentis à la dérive. Les recueillir et ouvrir l’abri permet de récupérer de la toile au tour suivant. Les sœurs ne reviennent pas avec eux.

**Si personne n’intervient**, l’offre initiale expire au tour 7. Le veilleur signale la chaloupe au tour 8. Faute de secours, les apprentis gagnent le phare au tour 13 et quittent le chantier pour la saison. La suite change avec le sort des gens, même si aucune récompense n’a été distribuée.

## Transposer la situation

Partir d’un geste déjà utile dans le jeu. Par exemple, un alpiniste fait sauter une corniche pour ouvrir une voie de descente. Un refuge voit passer la poudreuse mais ignore qui a déclenché la coulée. Si les guides ont rouvert le passage, les muletiers demandent une escorte. Si le col reste fermé, ils quittent la vallée par la mine et laissent les bêtes sur le versant. Le premier test consiste à renoncer à faire sauter la corniche et à vérifier que l’appel au secours n’arrive jamais.

1. Décrire le geste, son intérêt immédiat et sa trace physique. Créer une entrée de `libres` avec `titre` et `trace`. Une action libre ne se joue qu’une fois par partie. Séparer ce qui a eu lieu de ce qu’un PNJ peut savoir.
2. Initialiser `faits`, la `reserve` de ressources entières et les `equipes`. Chaque équipe porte un `nom`, des `talents` chiffrés et un `caractere` parmi `prudent`, `autonome` et `audacieux`. Utiliser des identifiants sans espaces dans les commandes.
3. Écrire les `reactions` dans l’ordre où elles doivent être examinées. Chaque `id` unique possède un délai positif `apres` et un `texte` perceptible. `si` exige tous les faits indiqués et `sauf` en interdit chacun. La disparition d’une condition avant échéance désarme la réaction. Son retour relance le délai complet. Une réaction consommée ne se répète jamais.
4. Mettre les conséquences dans `ajoute`, `retire` et `gagne`. Relier une réaction à une `offre` si un tiers a vraiment besoin d’aide. Deux témoins peuvent ouvrir la même offre selon des conditions exclusives. Une offre déjà apparue ne se rouvre pas. Une suite a son propre identifiant et réagit aux faits de l’issue précédente.
5. Pour chaque entrée de `offres`, préciser `titre`, `delai`, `absence` et `ordres`. Donner à chaque ordre un `titre`, un `talent`, un `niveau`, une `duree`, un éventuel `cout` et un éventuel `repli` vers un autre ordre de la même offre. Écrire quatre conséquences distinctes pour `reussite`, `alarme`, `secours` et `perte`. La perte applique aussi le devenir du lieu prévu par `absence`.
6. Changer `version` à chaque modification des règles ou de la chronologie. Charger avec `--monde autre.json`. Le journal conserve la version et les commandes. La reprise rejoue chaque geste, refuse une version incompatible et recalcule les ressources. Garder le profil avec le journal si l’on veut rejouer une ancienne version.

### Intégration dans un projet

Importer depuis le répertoire `scripts`. Le jeu reste responsable de détecter les actions réelles et de choisir quand un tour s’écoule. Le simulateur ne lit aucune scène du moteur de jeu.

```python
from initiatives import BASE, Region, lire, reprendre

profil = lire(BASE / "initiatives.json")
port = Region(profil)
port.agir("agir cloche")  # Après confirmation du déplacement dans le jeu.
traces = port.agir("attendre 1")
assert "troupeau" in port.faits
assert "intervenir Q051 mat" not in port.choix()
copie = reprendre(profil, port.journal())
assert copie.vue() == port.vue()
```

Rendre les `traces` aux endroits où les personnages peuvent les percevoir. Réserver `vue()` au diagnostic, car les faits incluent des secrets. `agir` renvoie uniquement les nouvelles traces et lève `ValueError` si la commande est impossible. Un refus de l’équipage est une réponse jouée. Dans la démo, les aptitudes, les réactions et le secours suivent des règles déterministes. Une véritable manœuvre de navigation ou de levage reste à prototyper dans le jeu.

Depuis la racine du dépôt, exécuter les tests avec `python -B -m unittest discover -s tests -p test_initiatives.py`.
