# Enquêter sans suivre une flèche

Un arbitre a tourné le fanal d’un rallye sur glace. Les premières voitures ont foncé dans une carrière interdite. Quelqu’un dit avoir reconnu une parka rouge. La neige tombe sur le négatif que tu tiens à la main. Lequel des deux crois-tu ?

[Le virage des fantômes](../assets/dossier-021.json) développe la fiche Q021 du [répertoire des enquêtes](../assets/missions-03.json). Le prototype se joue au clavier, en français. Il calcule les alibis. Il laisse au joueur le choix de qui accuser et de ce qu’il fera de la preuve.

## Jouer à l’aveugle

Depuis le dossier qui contient SKILL.md, lancer [instruction.py](../scripts/instruction.py) avec Python 3.10+.

```console
python scripts/instruction.py --jouer --sauver rallye-1.json
python scripts/instruction.py --reprendre rallye-1.json --jouer --sauver rallye-2.json
```

- Entrer un geste exactement tel qu’il apparaît. `voir parka` interroge le témoin. `aller garage` coûte le temps de piste affiché. `attendre` avance d’une minute.
- Ouvrir `carnet` sans avancer le temps. Comparer les sources et les durées. Une parole contredite peut avoir une explication innocente.
- Accuser à tout moment. Une accusation sans preuve coûte une minute et laisse une trace. L’enquête continue. Quand une seule personne reste possible, son accusation ouvre les issues. On peut encore enquêter.
- Entrer `quitter` pour suspendre la partie. Avec `--sauver`, choisir un nouveau nom de fichier à chaque sortie. Une sauvegarde mémorise uniquement le dossier, sa version et la suite des gestes. La reprise les rejoue et refuse un état incompatible.

Sans `--jouer`, le programme renvoie la vue du joueur en JSON. Les commandes acceptées figurent dans `gestes`. La réponse contient le carnet et le dernier événement. Aucune trajectoire secrète ne s’affiche. Pour changer d’affaire, ajouter `--dossier mon-affaire.json`.

## Atelier de conception — révélations sur Q021

### Écrire une hypothèse que le joueur peut démolir

La parka est bien celle d’Ivo. Le témoin se trompe sur la personne qui la porte. Au garage, une pellicule montre Ivo au septième top. Le levier a tourné au sixième. Il faudrait quatre minutes pour revenir du fanal. Une minute lui reste. L’alibi tient.

La feuille de service, elle, est fabriquée. Sa marque en relief trahit la presse du refuge. La confronter au poêle établit l’origine du billet. Cela ne situe personne devant le levier. Une déclaration honnête sur l’entraînement du pilote d’Ivo donne aussi un motif plausible sans localiser l’arbitre. Garder ces distinctions au moment d’écrire le dialogue de confrontation.

| Essai à rejouer | Observation attendue |
| --- | --- |
| Examiner les deux pièces du fanal dans l’ordre inverse, avant l’appel de Mina | Le joueur peut conclure avant la minute 13. L’appel ne se rejoue pas. |
| Accuser sur la foi de la parka, rejoindre le garage, revenir au fanal | La contradiction apparaît dans le carnet. Une place reste vide au banquet. |
| Laisser fondre le négatif, passer par le lac et le refuge | Le caisson et le visiophone suffisent encore pour écarter les deux autres arbitres. |
| Éclairer la glace avant de choisir une issue | Le danger devient défendable devant la direction, même si l’identité a été établie plus tôt. |

```console
python scripts/instruction.py "voir miroir" "voir givre" "accuser Lise" "fin publier"
python scripts/instruction.py "voir parka" "accuser Ivo" "aller garage" "voir treuil" "aller fanal" "voir miroir" "accuser Lise" "fin secourir"
python scripts/instruction.py "aller lac" "voir plongee" "voir fissure" "aller fanal" "aller abri" "voir cire" "accuser Lise" "fin publier"
python scripts/instruction.py --auteur
```

### Construire un autre dossier

Dupliquer le JSON de Q021, changer `id` et incrémenter `version` à chaque évolution qui modifierait le sens des gestes. Utiliser des identifiants sans espaces pour les lieux, personnes, pièces et issues.

1. **Poser la règle du monde.** Expliquer dans `regle` pourquoi un seul auteur parmi les suspects doit se trouver physiquement sur `scene` à la minute indiquée. Donner au joueur de quoi vérifier cette règle. Si un automate, un complice inconnu ou un passage instantané reste possible, revoir le modèle avant de proposer un verdict.
2. **Tracer les trajets.** Chaque entrée de `pistes` vaut `[origine, arrivée, minutes]`, dans les deux sens. Les coûts sont entiers et positifs. Pour chaque suspect, écrire un `mobile`, sa réponse `conteste` et un `trajet` chronologique de paires `[minute, lieu]`. Inscrire l’auteur au bon endroit au moment du fait et faire concorder la `chronologie` privée avec ces positions. Une personne peut attendre entre deux observations.
3. **Placer les sources.** Donner à chaque indice un `lieu`, une `source`, un `geste` visible avant l’examen, un `texte` obtenu ensuite et un `cout` en minutes. Une `presence` prend la forme `["Ivo", 7, "garage"]`. Pour un `constat`, la position doit figurer dans le trajet privé. Seuls ces constats de présence peuvent établir un alibi. Un `constat` sans présence peut réfuter une pièce nommée dans `refute` ou modifier le dénouement par `epilogue`.
4. **Écrire les témoignages.** Une `declaration` indique `temoin` et `verite` parmi `sincere`, `erreur`, `falsification`. Ce dernier champ sert au contrôle de l’auteur. Si la déclaration allègue une présence, la confronter à une position confirmée suffit à signaler une incompatibilité de trajet. Le joueur doit encore interpréter la raison du désaccord.
5. **Décider ce qui se perd.** `exige` désigne la pièce à avoir déjà recueillie. Avec `avant` et `perte`, l’examen doit finir strictement avant l’échéance. Un constat acquis reste au carnet. Donner au joueur un avertissement visible dans la scène et une autre source hors de danger.
6. **Préparer le retour.** Placer `depart` et `debut` après ou au moment du fait. L’`ordre` du `briefing` est une relance. La `conclusion` n’apparaît qu’une fois le verdict justifié. Pour chaque entrée de `sorties`, écrire l’`action`, l’`effet` immédiat et le `retour` perceptible plus tard. `sequelles` s’ajoute après toute accusation prématurée.

### Lire le contrôle auteur

Le calcul des plus courts trajets tient compte des détours plus rapides. Une personne observée à la minute *h* ne peut pas avoir rejoint la scène à la minute *t* si le trajet minimal dépasse la valeur absolue de *h − t*. À égalité, elle reste possible. L’élimination ne consulte ni la réponse privée ni les trajets privés.

Le contrôle explore les positions et les ensembles de pièces atteignables par durée croissante. Il conserve les ensembles suffisants minimaux par inclusion. Chaque exemple dans `minimum` donne un parcours rejouable et sa minute de fin d’enquête, avant l’accusation. `avant_briefing` compte aussi la minute d’accusation. `independantes` signale deux ensembles de sources disjoints. Donner exactement le même libellé aux pièces provenant d’un même appareil pour éviter de les compter comme indépendantes.

Sur Q021, six ensembles minimaux existent au départ. Quatre survivent à la perte du négatif. Deux parcours sans source commune existent dans chaque situation. Rejouer les parcours sur le terrain, notamment si les sources ont des vulnérabilités communes que le JSON ne décrit pas.

- Sortie 0 quand le dossier est soluble au départ et après les pertes. Vérifier également l’indépendance dans le rapport.
- Sortie 1 quand au moins une des deux périodes est insoluble.
- Sortie 2 en cas de donnée invalide, de geste impossible, d’erreur de fichier ou d’interruption au seuil d’exploration.

Le prototype accepte 2 à 12 suspects, 2 à 60 lieux, 1 à 32 pièces et 500 gestes par sauvegarde. La recherche se borne à 12 000 états par période. Elle suppose une carte fixe et des pièces qui peuvent disparaître mais jamais apparaître à heure fixe. Le texte des témoignages et la qualité des indices restent à vérifier à la lecture et en jeu. Le contrôle ne simule ni la physique du véhicule ni les réactions de vrais joueurs.
