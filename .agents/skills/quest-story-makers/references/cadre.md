# Dans le cadre

Mission facultative originale pour un jeu de kart. Le circuit, le photomaton, la pilote et le mode de jeu décrits ici sont fictifs.

## Première version à couper

« Fais trois tours, ramasse les photos du club et rapporte-les à la photographe. » Les objets sont éparpillés sans raison. Une fois les photos récupérées, le joueur n’aura rien fait de photogénique.

## Version jouée

Au mur du club, les portraits des habitués portent tous la même petite signature, **Jo**. Le cadre à son nom contient une photo du tabouret où elle pose son sac. Ce soir le club essaie son premier appareil automatique. Quand les deux premiers karts rentrent, une bande de papier sort du boîtier. On n’y voit qu’un pilote et le bout du nez du second.

Jo enfile son casque à l’envers, s’en aperçoit et guette ta réaction.

> — Pas un mot.  
> Elle montre le tirage du doigt.  
> — Ça prend le premier qui passe. Essaie de me laisser deux centimètres.

Elle a déjà loué son kart. C’est le tour libre des habitués, avant la reprise des manches classées. Jo veut enfin sa photo sur le mur et tient à devancer le joueur, son ancien élève. Il peut rouler avec elle, viser sa propre performance ou rejoindre directement la manche suivante. Jo roule dans tous les cas.

**Carnet facultatif** — « Tour libre avec Jo. L’appareil se déclenche au passage du premier kart. » Le boîtier et le rectangle peint au sol donnent la même information. Garder un repère de position latérale et une alternative visuelle au bruit moteur. Aucun compteur de photos.

### Les trente secondes qui font la scène

- À l’épingle, Jo freine tôt, prend la corde et ressort plus vite. Le joueur peut la suivre, ouvrir sa trajectoire pour préparer la ligne droite ou attaquer son temps. Le moteur de Jo et le rétroviseur renseignent sur sa position.
- À la sortie, le cadre peint traverse la piste. Lors du tour de démonstration le flash a figé le premier passage. La largeur laisse deux voies praticables. On peut doser l’accélérateur pour se maintenir à sa hauteur sans la bloquer.
- Au passage du premier essieu avant, l’appareil garde un seul cliché. Au stand, la bande imprimée révèle la distance réelle. Laisser d’abord au joueur le temps de voir le résultat.

### À la manche suivante

| Ce qui était visible lors du flash | Au club | Ce que Jo dit ou fait |
| --- | --- | --- |
| Les deux casques dans le cadre | Le même tirage déborde sur les deux emplacements. | Elle décale la photo d’un doigt. « Là. Maintenant je suis devant. » |
| Jo seule | Son tirage remplace le tabouret. | Elle signe au dos pour une fois. « Je vais en tirer une pour ma mère. » |
| Le joueur seul | Un nouveau portrait rejoint sa série. Le tabouret reste chez Jo. | Elle examine l’espace vide derrière le kart. « Pour une fois que je te demandais de lever le pied. » |
| Le joueur a décliné | Jo a fait son tour seule. Sa photo remplace le tabouret. | Elle a posé le casque à l’envers sur le tabouret pour la prochaine photo. Aucun reproche. |

Les résultats sportifs restent ceux de la course. Aucun malus de campagne pour avoir joué la vitesse. Les habitués qui n’ont pas parlé à Jo peuvent obtenir le duo par hasard. Le rappel découle de la photo, sans attribuer d’intention au joueur.

## Contrat de réalisation

- Les trois issues avec deux pilotes découlent de leur position au flash. Ne pas proposer une boîte de dialogue « choisir la photo ». En cas d’arrivée serrée, vérifier la présence des deux casques dans le cadre, indépendamment du classement. Si le photomaton est hors champ de la caméra du joueur, calculer depuis sa propre caméra fixe. Tester les deux voies et les différentes tailles de kart.
- Donner à Jo une ligne propre, un point faible et un avantage stables. Ne jamais la téléporter pour rattraper le joueur. Calibrer trajectoire et fenêtre de prise de vue avec les vitesses mesurées en jeu. Préserver la possibilité de finir à deux sans contact ni conduite à contresens.
- Si l’on quitte avant le flash, reprendre au départ du tour libre ou laisser filer la séance en rejoignant la prochaine manche. Après le flash, sauvegarder ensemble résultat et séance. Au retour, reconstruire le mur à partir de cette seule valeur. Ignorer un second déclenchement dans la même séance.
- Si l’on n’a pas entendu Jo, remplacer le reproche éventuel par « Bon, la prochaine, je la prends moi-même. » Si l’on arrive après son tour solitaire, montrer directement sa photo. Les dialogues restent facultatifs.
- Budget léger possible avec trois illustrations de résultat et une pose de casque réutilisées, à condition de respecter qui était dans le cadre. Le circuit doit permettre un roulage à deux. Sans rival pilotable par le jeu, réserver cette variante à la coopération ou revoir le concept.
- Le [modèle de lecture](../assets/cadre.json) permet d’essayer les états avant de coder. Ses commandes décrivent des événements de piste et des ellipses. Il ne simule ni pilotage, ni caméra, ni persistance disque du moteur.
