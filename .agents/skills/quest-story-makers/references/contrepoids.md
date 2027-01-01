# Contrepoids · conduire, coopérer et vérifier

L’avalanche vient de passer. Derrière la vitre du funiculaire, un enfant fait signe à la cabine bleue qui monte en sens inverse. L’aiguille est prise dans le gel. Les deux cabines se dirigent vers la même voie.

**Le joueur sait pourquoi il doit intervenir.** Il peut dépenser une partie de l’eau qui fait contrepoids pour libérer la voie. Le même geste qui débloque la situation dérègle la traction. C’est le déplacement de l’aiguille sur le cadran qui explique le problème suivant.

## Essayer la descente

Depuis le dossier du skill, lancer les commandes choisies avec Python 3.9 ou plus récent. La première crée un fichier neuf, sans dépendance de jeu. Ouvrir ce fichier dans un navigateur moderne avec JavaScript activé.

```sh
python scripts/contrepoids.py Contrepoids.html
python scripts/contrepoids.py autre-vallee.html --graine 81
```

- **Solo.** Les commandes de la cuve et de la cabine sont réunies. Essayer de trop alléger le fret et observer ce qui change. Les indices restent facultatifs.
- **À deux sur le même écran.** Prendre le poste de pilote. Transmettre la lecture du cadran par radio, passer la main à l’aiguilleur, comparer la cuve et le signal. Une fois les passagers au chaud, les deux personnes doivent s’accorder. Chaque personne peut réviser son vote.
- **Reprise.** Exporter le journal avant de changer de machine. Le navigateur tente aussi une sauvegarde locale. La disponibilité du stockage peut varier selon le navigateur et l’adresse du fichier. Le jeu rejoue les choix et refuse une action impossible, un carnet sans voyage ou une autre édition. Garder la même graine et augmenter la version des données si les règles ou la banque changent. Les votes provisoires et derniers messages de radio sont transitoires.
- **Retour.** Explorer le devenir de la vallée ou recommencer la descente avec l’avantage acquis. Ce dernier mode rejoue la situation initiale en modifiant les outils disponibles. Chaque carnet explore une hypothèse distincte. Les carnets ne fusionnent pas leurs dénouements. Pour faire avancer une seule chronologie de contrats, utiliser [les états de campagne](identite.md).

## Deux fenêtres sur la même machine

```sh
python scripts/equipage.py --sauver partie.json
python scripts/equipage.py --reprendre partie.json --sauver partie-suite.json
```

Utiliser la première commande, ouvrir chacun des deux liens imprimés dans une fenêtre distincte, puis arrêter le serveur avec Ctrl+C pour sauvegarder dans un nouveau fichier. La seconde commande sert lors de la reprise. Le serveur écoute uniquement sur `127.0.0.1`. Les liens privés attribuent les commandes à un poste pour cette session. Cette table sert aux essais locaux. Ne pas l’exposer à Internet.

Le [serveur](../scripts/equipage.py) garde la position et contrôle la révision reçue. Le pilote voit la tension du câble. L’aiguilleur a la jauge de la cuve et la commande du dégivrage. Le message radio se périme au prochain geste. La table refuse les gestes joués deux fois ou depuis le mauvais poste. Le départ explicite libère immédiatement un poste. Une fenêtre fermée sans prévenir devient absente au bout de douze secondes sans contact. La relève réalise un geste utile à la fois sur demande. Le retour de l’autre personne lui rend ses commandes et annule les votes en attente.

Le journal du serveur contient les descentes et les décisions communes. Les carnets de fin sont explorés indépendamment dans chaque fenêtre et restent en mémoire le temps de la page. Pour conserver leur lecture utiliser l’édition autonome. Le pilote relance la descente suivante.

## Donner une forme jouable à une conséquence

| Après le sauvetage | Nouvelle action | Test du chemin le plus court | États et transitions accessibles |
| --- | --- | --- | --- |
| Premier départ | Dégivrer à la vapeur puis refaire l’équilibre | 11 gestes avec la décision finale | 25 et 47 |
| Chauffer les Serres | Activer le relais thermique sans dépenser l’eau du fret | 10 gestes | 25 et 52 |
| Relancer les Quais | Envoyer le fret dans la galerie de service | 9 gestes | 43 et 81 |

Le bénéfice se voit en cabine. Le trajet d’origine reste disponible pour les deux variantes. Comparer [les conflits de la vallée](heritage.md) aux récits en gare avant de présenter une interprétation comme certaine. Les textes à une semaine, un an et cinq ans sont calculés à l’export selon le don de l’accumulateur. Les carnets situés après le sauvetage présentent des suites possibles indépendantes de cette projection.

À la graine 42, les [situations écrites](../assets/histoires.json) produisent trois carnets par destination avec 43 parcours de décision au total. Deux issues ouvrent un épisode supplémentaire.

- Aux Quais, libérer de la place dans le fret pour un réparateur peut laisser les patins dans un filet au-dessus du torrent. Leur récupération conditionne la reprise du trafic dans cette suite. Une autre solution garde le matériel mais change ce que demandent les habitants.
- Aux Serres, interrompre le chauffage pour secourir un enfant fait geler des plants. Quand le débit revient, le premier sillon irrigué détermine qui sera servi en premier. Vérifier si une intervention préalable a déjà consommé la ressource qui permettrait d’obtenir du renfort.

Le [générateur HTML](../scripts/contrepoids.py) assemble les [instruments et les commandes](../scripts/console_jeu.py), le [paysage](../scripts/paysage.py), les voies, les répliques et les épisodes. Le jeu affiche les répliques en sous-titres, sans piste de voix. Les [exports de caméras](regie.md) sont indépendants de cette vue latérale.

## Écrire une autre énigme

Relever ce que le joueur peut percevoir, le geste qu’il aura naturellement envie de tenter et le changement qui permettra de comprendre son erreur. Couper la formalité qui n’a aucune prise sur la situation.

- **Enquête.** Un train disparu a franchi un aiguillage condamné. Rejouer le mouvement à vide depuis un autre poste révèle que le voyant du quai suit le levier de la cabine voisine. Permettre l’accusation anticipée si le joueur a déjà vu le défaut. La preuve utile est le changement de voie observé.
- **Exploration.** Le souffle d’une bouche d’aération repousse une voile vers les rochers. Replier la voile permet de franchir le passage et de dériver sous une ancienne jetée. Une personne à terre peut aussi détourner le vent en ouvrant la cale. Prévoir le trajet de retour si la cale se referme.
- **Infiltration.** Une troupe se prépare à entrer en scène. Le joueur peut profiter du changement de décor pour passer derrière un châssis, ou prendre la place d’un musicien absent et avancer avec les figurants. Conserver le rythme de la répétition après une erreur. La lecture des gestes du régisseur doit suffire pour réessayer.

Adapter [le modèle de la ligne](../assets/funiculaire.json). Le [compilateur](../scripts/mecanismes.py) traite des variables finies et des gestes discrets. Les instruments, les textures, le déplacement physique et les rôles propres au nouveau jeu demandent une intégration dans son interface.

1. Déclarer `titre`, `version`, `roles`, les domaines finis de `variables` et toutes les valeurs de `depart`. Une variable prend une chaîne non vide ou un entier parmi les valeurs déclarées. Une entrée de `variantes` modifie le départ.
2. Chaque action porte `role`, `titre`, `geste`, `indice`, `effet` et des `cas` disjoints. Un cas exige les égalités de `si`. Il change les valeurs par `poser` ou une variation entière `ajouter` sur des variables distinctes. Une transition qui sortirait du domaine reste indisponible.
3. Décrire chaque conclusion de `fins` avec les valeurs à atteindre. Chercher les conclusions concurrentes, les gestes jamais accessibles et les états sans sortie. L’exploration s’arrête au-delà de 12 000 états par défaut. Une limite atteinte ne valide rien.
4. Supprimer une action à la fois. Si une panne bloque tout le monde, décider entre une solution de fortune et une fin assumée. Le moteur parcourt aussi le graphe à rebours. Il repère les gestes qui rapprochent d’une issue et permet d’associer un indice au contexte.

```sh
python scripts/mecanismes.py assets/funiculaire.json
python scripts/mecanismes.py assets/funiculaire.json --variante quais
python scripts/mecanismes.py assets/funiculaire.json --faire embarquer vider vider descendre
python scripts/mecanismes.py assets/funiculaire.json --sans remplir
```

La dernière commande est un essai négatif volontaire. Sans eau supplémentaire, la voie d’origine ne permet plus d’atteindre le point d’équilibre après le pont. Le code de sortie est 1 pour une impasse ou une conclusion inaccessible, 2 pour des données ou un trajet invalides et 0 pour un contrôle réussi.

## Tester le prototype dans Chromium

Les tests unitaires du dépôt n’ont pas besoin de navigateur. Pour les essais visuels automatisés, utiliser un environnement Python avec Playwright et Chromium, Chrome ou Edge. Si nécessaire, installer Playwright et son navigateur dans un environnement de développement. Un exécutable existant peut être indiqué avec `--navigateur`.

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/essai_web.py --duo --journal --rapport bilan.json
```

Sans fichier de jeu, le [banc](../scripts/essai_web.py) crée une édition temporaire. Le [plan fourni](../assets/parcours-web.json) joue quatre parcours de 114 étapes cumulées, dont des observations. L’option `--journal` ajoute l’export, un import invalide et la reprise tactile des Serres sur une fenêtre de 390 × 844. Elle suppose Contrepoids à la graine 42. L’option `--duo` teste le serveur de Contrepoids dans deux fenêtres, y compris si un autre fichier autonome est donné en entrée. Le rapport est un fichier JSON neuf. Code 1 pour un parcours en échec, 2 pour une erreur de lancement ou de plan.

Pour une autre maquette HTML **locale et de confiance**, utiliser sa propre liste de gestes et d’observations.

```sh
python scripts/essai_web.py --jeu Maquette.html --plan passages.json --rapport essais.json
```

```json
{
  "nom": "Passage en coulisses",
  "essais": {
    "Profiter du changement de décor": [
      {"op":"visible","cible":"#rideau-ouvert"},
      {"op":"maintenir","cible":"ArrowRight","ms":600,"type":"trajet"},
      {"op":"touche","cible":"Space","type":"action"},
      {"op":"texte","cible":"#lieu","valeur":"Coulisses"},
      {"op":"recharger","type":"reprise"},
      {"op":"absent","cible":"#garde-en-alerte"},
      {"op":"visible","cible":"#sortie-de-scene"}
    ]
  }
}
```

Le fichier doit fonctionner depuis une adresse locale de fichier, sans serveur ni ressource distante. Chaque parcours part d’un contexte vierge. Pour un canevas sans contrôles HTML, exposer des observations de test en lecture seule ou employer les essais natifs du jeu. Viser un changement d’état que le joueur peut lui aussi percevoir.

`clic` utilise un sélecteur. `touche` et `maintenir` utilisent le nom d’une touche. `pause` et `maintenir` prennent une durée en millisecondes. `visible`, `absent` et `texte` vérifient l’interface. `absent` accepte aussi un élément caché. Associer une observation positive à toute preuve par absence. Préférer une observation au temps d’attente arbitraire. Les catégories `trajet`, `action`, `attente`, `lecture`, `reprise` et `controle` regroupent les durées des commandes, y compris le coût de l’automatisation. Elles ne mesurent ni la vitesse de lecture humaine ni l’envie de rejouer.

Pour conclure sur l’intérêt d’une mission, observer ensuite une personne qui ne connaît pas la solution. Noter le premier geste spontané, ce qu’elle croit avoir changé et l’instant où elle a voulu abandonner. Comparer avec sa deuxième tentative et raccourcir ce qu’elle répète sans nouvelle décision.
