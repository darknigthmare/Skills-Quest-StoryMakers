# Repères spécialisés pour transposer une mission

Le [complément V7](../assets/reperes.json) rassemble 48 situations tirées de 39 jeux, 45 adresses de référence et 27 axes croisés. Les axes décrivent un genre, un mode de jeu ou une famille de décisions. Une même scène peut concerner à la fois la chasse, l’infiltration et le JcJ asymétrique. Plusieurs jeux figurent aussi dans le [corpus général](corpus.md). Additionner les totaux de jeux compterait certains titres deux fois.

Les identifiants R désignent des études de situation. Les noms de jeu servent à retrouver les sources. Les textes de transposition sont originaux. Les catégories et les principes sont des lectures de conception. Les modes indiquent le cadre étudié et les rôles décrivent des fonctions, parfois assumées tour à tour par la même personne. Une fiche ne prétend pas inventorier toutes les fonctionnalités d’un titre.

## Lire avant de transposer

1. **Observation.** Lire la situation et ouvrir sa source pour vérifier la version, le rôle et la règle concernés. Certaines références décrivent une bêta, un manuel historique ou une mise à jour précise. R016 s’appuie sur deux guides de joueurs. Les autres cas renvoient à des manuels, documents d’éditeurs, billets de développement ou fiches de présentation.
2. **Principe.** Décrire la décision qui reste intéressante après avoir retiré noms propres, objets de licence, récompenses et marqueurs.
3. **Transposition.** Remplacer l’exemple proposé par le métier du protagoniste, un effet que ce monde autorise et une capacité confirmée dans le projet. Si l’un des trois manque, noter le besoin de production ou choisir une autre piste.
4. **Risque.** Décrire comment un joueur contournerait, ignorerait ou subirait cette proposition. Le raccourci peut être une réussite ingénieuse.
5. **Essai.** Rejouer avec un élément indisponible, un ordre différent ou un autre rôle. Noter le premier signe observé, le geste tenté et la conséquence retrouvée. Les critères de lecture ne constituent pas une mesure de plaisir.

### Une même piste, trois jeux différents

Prenons un risque commun à R003 et R005. La meilleure source de renseignements peut cesser de suffire au mauvais moment.

- **Jeu de traque.** Une créature qui vole entre les terrasses cesse de marquer le sol. La courbure des feuilles révèle son prochain point de chute. L’expert peut y arriver avant elle sans examiner chaque empreinte.
- **Simulation d’équipage.** Pour écouter les vibrations d’un câble sous tension, l’opératrice doit arrêter son treuil. L’autre poste continue de voir le chargement osciller. Sans liaison vocale, une brève détente du câble sert de signal de reprise.
- **Jeu d’enquête sociale.** Un registre des entrées n’indique que les personnes venues à pied. Un passeur peut témoigner des arrivées par bateau, mais il dépend du propriétaire du débarcadère. Confronter les deux versions peut faire manquer la dernière traversée.

Aucun de ces projets n’a besoin d’adopter la vision, l’équipement ou le code d’un autre univers. Relire la [méthode d’ancrage](studio.md) et contrôler les routes avec la [passerelle de niveaux](passerelle.md) si le détour est spatial.

## Trouver une comparaison utile

Les commandes s’exécutent depuis la racine du guide avec Python 3.9 ou plus récent. La recherche lit le fichier local sans télécharger les pages liées.

```sh
python scripts/reperes.py --bilan
python scripts/reperes.py --genres
python scripts/reperes.py Predator --genre traque
python scripts/reperes.py Alien --mode solo --verbe sonder
python scripts/reperes.py --genre raid --mode MMO --role soigneur
python scripts/reperes.py --genre extraction --mode "JcJ et environnement"
python scripts/reperes.py --genre simulation --role pilote
python scripts/reperes.py R040
```

Les filtres se cumulent. La recherche libre accepte plusieurs mots et ignore la casse, les accents et la ponctuation. Le filtre de genre accepte un identifiant, le libellé complet ou un mot non ambigu du libellé. Les autres filtres comparent un nom de facette entier. Pour ouvrir l’analyse, omettre un filtre.

| Besoin | Repères à confronter | Question de mise en scène |
| --- | --- | --- |
| Chasse et différence de perception | R001 à R004, R010 à R013 | Comment une cible qui comprend le pisteur peut-elle faire mentir le meilleur instrument ? |
| Horreur et commandement sous pression | R005 à R009 | À quoi faut-il renoncer pour écouter, ravitailler ou ouvrir une voie de retour ? |
| Extraction | R014, R015, R039 | Quelle bonne raison de partir avant la fin existe même quand la récompense manque ? |
| Raid et alliance | R016, R017 | Comment enseigner les rôles et permettre une relève sans immobiliser les autres groupes ? |
| Événement collectif et contribution différée | R018 à R021, R040 | Que trouve une personne arrivant après le changement du monde ? |
| Front, territoire et logistique | R022 à R024 | Comment vérifier qu’un poste, une livraison ou une capture sont encore utiles ? |
| Pilotage et métier | R025 à R028 | Que doit-on apprendre à prévoir, et par quel signe ? |
| Coopération et postes distincts | R029 à R032 | Quelle information ou action change de mains pendant la manœuvre ? |
| Déduction et enquête | R033 à R036 | Quel fait pourrait renverser la première hypothèse ? |
| Manipulation et réalité virtuelle | R037, R038 | Le raisonnement reste-t-il valable si l’amplitude d’un geste est réduite ? |
| Gestion et relations | R041, R042 | Quel changement concret retrouver après avoir quitté les menus ? |
| Cartes, rythme, duel et mouvement urbain | R043 à R046 | Que permet la maîtrise du geste qui était inaccessible au départ ? |
| Rejeu et création | R047, R048 | Que devient le défi après un changement d’ordre, de météo ou de version ? |

## Recommander avec les données du projet

Enregistrer par exemple ce petit profil en dehors du dépôt public sous le nom `comparaison.json`. Les verbes et les modes doivent correspondre à ce qui est disponible au moment de la scène. Déclarer seulement les contraintes établies.

```json
{
  "genres": ["traque"],
  "modes": ["solo"],
  "verbes": ["pister", "anticiper", "observer"],
  "interdits": ["courir"]
}
```

```sh
python scripts/reperes.py --profil comparaison.json --nombre 4
```

Ce profil fait remonter R010, R011 et R012, puis une comparaison temporelle avec R036. R011 suppose aussi un compagnon. Si le jeu n’en propose aucun, garder la piste sensorielle et remplacer le compagnon par une capacité locale, ou écarter cette idée.

- Le profil doit contenir au moins un genre, un rôle ou un geste. Les champs restants du [profil d’identité](identite.md) sont tolérés. Le canon et les lieux se vérifient ensuite avec l’outil d’identité.
- Un mode fourni doit correspondre. Si des verbes sont fournis, au moins un doit être partagé. Les interdits portent sur les termes explicites des facettes, sans interpréter les phrases de lore. Un terme non reconnu peut produire une recherche vide.
- Les domaines demandés passent en tête. L’outil varie ensuite les jeux, compare les verbes et les rôles, puis privilégie les nouveaux axes. Un rapprochement transversal exige au moins un point d’appui. Le résultat indique les correspondances, les gestes à vérifier et les motifs d’exclusion.
- Le nombre demandé est un plafond. Un manque est signalé, sans combler la sélection avec une référence arbitraire.

## Ajouter ses propres situations sans modifier la base

Un fichier local peut introduire des genres, utiliser les identifiants existants ou faire les deux. Partir d’un cas réel et citer sa source publique. Pour essayer l’extension sur la première fiche, le script suivant crée un fichier pédagogique dans un répertoire de travail neuf et conserve la source d’origine. Ce doublon sert seulement à tester le filtre.

```sh
python -c "import json,pathlib; d=json.loads(pathlib.Path('assets/reperes.json').read_text('utf-8')); c=d['cas'][0]; c.update(id='LOCAL-1', situation='Exercice de lecture verticale', genres=['verticalite','traque']); f=pathlib.Path('ajout.json').open('x',encoding='utf-8'); json.dump(dict(version=1, genres=[dict(id='verticalite',nom='Relief vertical',question='Qui observe le sol depuis les hauteurs ?')], cas=[c]),f,ensure_ascii=False,indent=2); f.close()"
python scripts/reperes.py --ajout ajout.json --genre verticalite
```

Dans une extension durable, écrire une observation distincte, un principe, une transposition, un risque et un essai originaux. Utiliser `genres: []` si aucun nouvel axe n’est nécessaire. Les identifiants de genre commencent par une lettre minuscule et acceptent chiffres et tirets. Les identifiants de cas commencent par une majuscule et finissent par un chiffre. Les modes, rôles et verbes restent des listes ouvertes.

Le [lecteur](../scripts/reperes.py) refuse les identifiants en conflit, genres absents, clés JSON répétées et sources sans URL HTTPS lisible. Cette validation ne garantit ni la disponibilité future d’une page ni la fiabilité d’une extension reçue. Lire les liens avant de les ouvrir. Le complément reste en mémoire pendant la commande. Il n’est envoyé à aucun service ni ajouté au corpus commun. Garder les documents privés du projet dans l’espace de travail du projet.
