# Passer de la mission au niveau et revenir

Deux dépôts suffisent. Le [générateur et lecteur](../scripts/passerelle.py) produit des fichiers compatibles avec [Level Design Master](https://github.com/darknigthmare/Skills-LevelDesignMaster). L’autre dépôt peut être utilisé tel quel. Les scripts ne téléchargent ni n’exécutent de code distant.

## Une décision qui change la carte

La [grille du jeu](../assets/detroits.json) alimente le navigateur et l’export Q003. Chaque identifiant à deux chiffres donne la colonne puis la ligne à partir de zéro. Le départ est en 02 et la tour en 72. Le chemin nord couvre onze cases. Le sauvetage des ouvriers ouvre la case 22 et ramène la distance minimale à sept déplacements. Le planeur cartographie les récifs tout en laissant la digue intacte. Récupérer Saël influence le repérage par le patrouilleur, alors que l’optique influence le champ visible. Ces effets sensoriels se testent dans l’Atlas.

Depuis la racine du guide, avec une copie de Level Design Master à côté de celle de Quest & StoryMakers, adapter la variable LD au chemin local de ses scripts. Utiliser un dossier de travail neuf pour les résultats. Les exemples ci-dessous utilisent un shell POSIX.

```sh
LD=../../../../Skills-LevelDesignMaster/.agents/skills/level-design-master/scripts
python scripts/passerelle.py --detroit ferme --sortie ferme.json
python scripts/passerelle.py --detroit ouvert --sortie ouvert.json
python "$LD/audit.py" ouvert.json --json > mesures.json
python scripts/passerelle.py --plan ouvert.json --audit mesures.json
python scripts/passerelle.py --plan ouvert.json --audit mesures.json --objectifs --sortie positions.json
python "$LD/objectives.py" positions.json --json
python scripts/passerelle.py --plan ferme.json --fermer 00 10
python scripts/passerelle.py --plan ouvert.json --fermer 00 10
```

Pour PowerShell 7 et Python en UTF-8, les mêmes essais d’aller-retour commencent ainsi.

```powershell
$env:PYTHONUTF8='1'
$ld='../../../../Skills-LevelDesignMaster/.agents/skills/level-design-master/scripts'
python scripts/passerelle.py --detroit ouvert --sortie passe.json
python "$ld/audit.py" passe.json --json | Set-Content -Encoding utf8 -LiteralPath audit-passe.json
python scripts/passerelle.py --plan passe.json --audit audit-passe.json --objectifs --sortie sites-passe.json
python "$ld/objectives.py" sites-passe.json --json
```

Le contrôle de la fermeture 00 → 10 donne **sortie impossible** avec la digue intacte et **sortie possible** après le sauvetage. La fermeture est une simulation à sens unique. Répéter `--fermer` en sens inverse si nécessaire. Pour garder la campagne terminable même si le joueur a choisi le planeur, maintenir le passage nord ou introduire une vraie manœuvre de secours. La version jouable conserve le passage nord.

## Adapter une autre mission

```sh
python scripts/passerelle.py --mission Q091 --sortie esquisse.json
python scripts/passerelle.py --plan esquisse.json --fermer haut choix
python scripts/passerelle.py --plan esquisse.json --fermer haut choix --fermer bas choix
python scripts/passerelle.py --plan "$LD/../assets/after.json"
```

Le premier export propose six lieux, deux voies, un seuil commun et un retour. Les désignations haut et bas distinguent les deux voies. Les textes viennent de la fiche. Les distances, temps actifs, vitesses et cibles sont des **hypothèses partagées** à ajuster aux déplacements et aux animations réels. Changer les lieux et les connexions dans l’éditeur du projet ou directement dans le plan JSON. Conserver la voie haute et la voie basse seulement si elles expriment deux façons intéressantes de jouer.

Le paramètre `--mesures fichier.json` accepte par exemple le document suivant.

```json
{"distances":[18,12,24,16,14,30],"vitesse":3,"rapide":6,"temps":[24,48,30,36,32,12]}
```

Les six valeurs suivent l’ordre entrée → indice, indice → haut, haut → choix, indice → bas, bas → choix et choix → retour. Le modèle initial utilise mètres, secondes et mètres par seconde. Ajuster ensuite les temps rapides, les attentes et les cibles directement dans le plan. Les grilles Q003 ont pour unité la case. Les temps de traversée et de réflexion restent indicatifs.

## Ce que vaut une relecture

- **Sortie, pièges, contournements.** Chaque état combine le lieu et les objectifs ou prérequis déjà rencontrés. Le parcours inverse depuis toutes les fins retrouve les états qui pourraient rester coincés. Un lieu peut être sûr dans un état et risqué dans un autre. Une solution fournie minimise le nombre de connexions. L’audit externe calcule la durée rapide.
- **Détours.** Le lecteur ne propose un détour jouable que s’il peut rejoindre une fin. Sur le plan portuaire de référence, lire les embranchements vers le toit et les archives. Donner au détour un effet concret au retour. Une archive peut libérer le pilote et modifier la prochaine traversée.
- **Rapport.** Le lecteur contrôle nom, unité, parcours de référence, prérequis, distances et temps actifs. Il distingue le rapport initial des fermetures simulées. Il ne garantit pas que deux fichiers aux mêmes mesures ont le même texte ou le même contenu hors itinéraire. Régénérer l’audit après toute modification. Le contrôle de format complet se fait avec le script du dépôt de niveaux.
- **Position des objectifs.** La première arrivée sur un lieu donne un temps estimé en millisecondes. Les supports candidats sont communs aux parcours retenus. Un jalon manquant ou placé à une extrémité exige une révision. La fenêtre initiale est de 10 à 100 secondes pour une esquisse en mètres et de 2 à 100 secondes pour la mini-carte. Modifier les bornes selon le jeu avant toute décision.

Compatibilité contrôlée sur la [révision de référence](https://github.com/darknigthmare/Skills-LevelDesignMaster/tree/10eeed02355b00aeb6ab9f89afc2367a3abc646f/.agents/skills/level-design-master). Pour refaire le contrôle sur une version plus récente, conserver le SHA utilisé pour les deux commandes. Aucune modification du dépôt de niveaux n’est nécessaire.
