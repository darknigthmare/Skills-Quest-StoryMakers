# Voix, interruptions et mise en scène

## Monter la scène avant les mots

Définir ce que fait chaque interlocuteur si personne ne vient lui parler. Préciser son métier, ce qu’il sait, la raison de son silence et une seule habitude reconnaissable sans le nom. Lire les répliques à voix haute, puis masquer les noms. Test utile pour deux personnages en désaccord, faire décrire le même bruit par les deux et supprimer les phrases qui se permutent sans perte.

Dans [Contrepoids](../assets/dialogues.json), Ivo pense aux sièges des voyageurs. Nève reconnaît le joint du rail au tremblement d’une poignée. Au croisement, elle parle de son frère. Au terminus le conducteur ramasse une moufle. La couleur suffit pour qu’ils se comprennent. La dernière réplique varie selon ce que permet la décision du joueur. Jouer la même scène sans le visage d’Ivo, puis sans la radio. Si les mains, le reflet et la moufle ne portent plus l’émotion, modifier le cadre avant de prolonger l’explication.

| Découpage | Action à privilégier | Ce qui peut rester implicite |
| --- | --- | --- |
| Départ | Un coin de billet plié sous le pouce, puis le givre sur la vitre | Ivo avait espéré que ce voyage serait le dernier. |
| Frein | La poignée continue de bouger après le retrait de la main. | Le bruit a une cause mécanique. Laisser au joueur le temps de l’éprouver. |
| Croisement | Une main se lève vers le reflet de la cabine jumelle. | Le frère de Nève connaît déjà ce geste. |
| Arrivée | Le pouce de la moufle se déplie sur la banquette. | Ne pas nommer le propriétaire avant que les indices convergent. |
| Serres | Le manteau d’Ivo passe sur son épaule. | Le courant sert au chauffage et le retour sera long. |
| Quais | Nève ferme les mains sur la vitre froide. | La ligne a repris. Le problème de chauffage reste entier. |

## Tester le dialogue

Depuis le dossier du skill, exécuter au besoin les lectures suivantes.

```sh
python scripts/dialogues.py --audit
python scripts/dialogues.py depart --fait familier
python scripts/dialogues.py arrivee --absent Nève
python scripts/dialogues.py retour --fait abri
```

L’API `bande(evenement)` produit une liste de répliques `voix` et `texte` pour une lecture linéaire en supposant les lignes entendues. Elle n’écrit pas de progression. Dans le moteur, utiliser plutôt une instance `Conversation` par partie. Exemple en Python depuis le dossier `scripts`.

```python
from dialogues import Conversation, restaurer
c = Conversation()
c.agir({"op":"ouvrir","scene":"depart"})
c.agir({"op":"entendu"})
c.agir({"op":"ouvrir","scene":"frein"})
c.agir({"op":"couper"})
sauvegarde = c.sauvegarder()
c = restaurer(sauvegarde)
print(c.agir({"op":"reprendre"}))
c.agir({"op":"entendu"})
print(c.agir({"op":"entendu"}))
```

Le dernier événement passe devant les autres. Une réplique couverte par le treuil peut être interrompue avec `couper` puis relue avec `reprendre`. Ouvrir un événement urgent pour suspendre automatiquement l’échange précédent. À sa fin, vérifier si l’ancienne question a encore un sens. Une interruption ne vaut jamais confirmation d’écoute. Le moteur doit choisir `entendu` après lecture complète ou `passer` pour une ligne ignorée. Si une consigne essentielle a été perdue, laisser une trace indépendante dans le jeu.

- **Voix.** Le profil porte `metier`, `registre`, `secret`, `geste` et `sait`. Garder les secrets hors du texte affiché. Préférer une tournure personnelle à une transcription caricaturale d’un accent. Décrire le rapport au lieu à travers les termes du métier et adapter le registre au destinataire.
- **Savoir.** Déclarer les faits du monde dans `faits` et les informations transmissibles dans `details`. `connait` exige la connaissance de l’information. `transmet` ajoute un fait connu aux participants présents à la fin de la ligne. `mensonge` décrit l’information dissimulée, exclue de cette transmission. Une phrase contenant une fausse piste ne devient pas une vérité du dossier. Pour une conversation privée, retirer les non-participants du canal.
- **Contexte.** Envoyer par exemple `{"op":"contexte","ajoute":["passe"],"absents":["Ivo"],"liens":{"Nève":2}}`. Les listes `si` et `sauf` filtrent les lignes ou les scènes. `affinite` est le minimum relationnel de la voix, entre −3 et 3. `presents` exige les interlocuteurs nommés. Une réponse `repond` désigne une réplique antérieure, numérotée à partir de 1, qui doit avoir été entendue dans cette scène. Les lignes inéligibles sont sautées. `alternative` remplace les mots selon le contexte et `reprend` fournit la reprise après interruption.
- **Expiration.** Déclarer `expire` sur la scène pour un événement déjà dépassé et `exclus` sur les incompatibilités factuelles. Par exemple, ajouter `abri` à l’arrivée et `serres` au choix du chauffage. Les scènes finalisées ne se rejouent pas dans la même instance. Pour une activité récurrente, créer une nouvelle instance avec les faits pertinents en entrée. La sauvegarde contient une version et les actions, à rejouer avec le même fichier. Incrémenter `version` après tout changement de logique et prévoir une migration.
- **Contrôle humain.** Le lecteur relève les déclarations impossibles, les doublons littéraux et certaines formulations explicatives. Il ne comprend pas les sous-entendus et ne déduit aucune vérité depuis la prose. Vérifier la diction, l’humour, la durée de lecture et les variantes dans les langues de sortie.

## Produire les conduites

Depuis le dossier du skill, partir du [storyboard](../assets/regie.json). Chaque événement est indépendant. Déclencher `serres` ou `quais` uniquement si l’action correspondante est réellement confirmée. Un fichier existant est protégé contre l’écrasement.

```sh
python scripts/mise_en_scene.py depart --sortie depart.json
python scripts/mise_en_scene.py depart --cible three --sortie Depart.mjs
python scripts/mise_en_scene.py depart --cible godot --sortie Depart.gd
python scripts/mise_en_scene.py depart --cible unity --sortie QsmShots.cs
python scripts/mise_en_scene.py depart --cible unreal --ratio 1.7777778 --sortie QsmShots.h
python scripts/mise_en_scene.py arrivee --hors-champ Ivo
```

`--hors-champ` conserve la voix et vise un accessoire si le personnage n’est pas à l’image. `--absent` le retire aussi du dialogue. Une scène entièrement silencieuse ne produit pas d’adaptateur. Conserver alors la caméra de jeu. Le JSON donne pour chaque plan le début et la fin en secondes, la trajectoire, l’angle vertical, le regard, l’expression, le geste et la réplique. Les points sont des repères locaux proposés pour la mise en place. Ajuster au décor réel et aux dimensions des personnages. Les plans sont liés aux index de répliques d’origine. Un repli compresse la piste sans désynchroniser les gestes restants.

## Relier une caméra de mise en scène

Exporter une même variante JSON et code. Les quatre lecteurs pilotent une caméra perspective dédiée et retournent l’index du plan dans la conduite exportée, à partir de zéro, ou −1 en dehors. Passer le temps écoulé depuis le début de l’événement. Les déplacements ralentissent aux extrémités, avec coupe franche entre les plans. Conserver l’origine du décor et ses axes alignés sur le monde. Déplacer cette origine à chaque image si le véhicule avance. Une origine seule ne traite pas la rotation d’une cabine.

| Cible | Appel et repère |
| --- | --- |
| [Three.js](https://threejs.org/docs/pages/PerspectiveCamera.html) | Importer `applyShot` et appeler `applyShot(camera, seconds, [0,0,0])`. Caméra sans parent transformé et zoom 1, Y vers le haut, −Z vers l’avant, mètres. [Visée](https://threejs.org/docs/pages/Object3D.html). |
| [Godot 4](https://docs.godotengine.org/en/stable/classes/class_camera3d.html) | `preload("res://Depart.gd").apply_shot(camera, seconds, origin)`. Caméra dans l’arbre. Même repère, conservation de l’angle vertical et [visée en coordonnées globales](https://docs.godotengine.org/en/stable/classes/class_node3d.html). |
| [Unity](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Camera-fieldOfView.html) | `QsmShots.Apply(camera, seconds, origin)`. X droite, Y haut, Z avant, mètres. [Visée](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Transform.LookAt.html). |
| [Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/coordinate-system-and-spaces-in-unreal-engine?lang=en-US) | `QsmShots::Apply(*Camera, Seconds, Origin)`. X avant, Y droite, Z haut, centimètres. L’[angle horizontal](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/Camera/UCameraComponent/FieldOfView?application_version=5.5) dépend du rapport largeur/hauteur donné à l’export. Le régler selon la vue réelle. |

Les deux lecteurs de classe ou d’espace de noms `QsmShots` correspondent chacun à une scène. Pour embarquer plusieurs scènes, donner à chaque classe ou espace de noms un identifiant distinct. Les pistes de caméra ne créent ni environnement, ni comédien, ni son. Les indications du JSON restent à raccorder aux visages, aux accessoires, aux sources de lumière et aux ambiances du projet. Les durées sont des hypothèses à ajuster aux prises de voix ou aux sous-titres.

Suspendre l’horloge pendant une interruption. Sur reprise, aligner la première ligne encore pertinente avec le même identifiant de plan. Marquer la confirmation séparément de la caméra. Éviter les effets déclenchés deux fois lors d’une recherche dans la piste. Au retour, réactiver la caméra de jeu sans perdre les contrôles ni l’orientation acquise. Prévoir une option sans déplacement imposé, notamment en réalité virtuelle. Vérifier dans le moteur le passage derrière un obstacle, le champ sur écran étroit, le changement de langue, la reprise, l’arrivée tardive d’un joueur et le départ anticipé.
