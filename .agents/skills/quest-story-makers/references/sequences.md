# Raconter par le lieu et mettre en scène une séquence jouable

## Construire la trace à partir de la cause

Reconstituer la dernière minute normale du lieu, le premier dérèglement, la réaction des habitants et ce qui a changé depuis. Placer ensuite chaque objet depuis le geste qui l’a laissé. Vérifier ce que permettent la visibilité, les matériaux, le vent, la pente, les accès, l’éclairage et la chronologie. Un meuble lourd déplacé doit avoir un trajet plausible. Un panneau de verre brisé doit être lisible depuis le bon côté.

| Dans Les Amarres | Ce que le joueur peut comprendre | Initiative à accueillir | Variante après l’événement |
| --- | --- | --- | --- |
| Les défenses du quai rebondissent avant l’arrivée de la vague. L’écume remonte sous le pont. | Une veine d’eau revient vers la ville. | S’y engager sans consulter la radio. | Le dépôt d’algues sur la pile garde la hauteur de la vague. |
| Des matelas sont sanglés au plafond. Des draps pendent du toit. | L’équipe a préparé un transfert par le haut. | Placer le canot sous les draps avant l’ordre officiel. | Un drap reste pris dans la rambarde du refuge. Personne n’a à le ramasser. |
| Le palan du Râle est à bout de course. L’hélice tire de travers. | Il reste peu de marge pour tourner. | Couper la traction depuis l’angle mort ou offrir le palan du joueur. | Une marque sur l’axe raconte la réparation. Mara ne connaît le sauveteur que si elle l’a vu. |
| Dans la cabine, les clés pendent toutes sauf une. Sur le frein, un bonnet sèche. | Plusieurs personnes circulent ici. L’identité de la dernière reste incertaine. | Douter du veilleur et vérifier les alibis. | La commission remet le bonnet sous scellé si le joueur l’évoque. |

Ce tableau prépare la production visuelle. Seuls les choix explicitement présents dans le scénario textuel sont simulés. Pour chaque indice essentiel, offrir un second moyen de le percevoir depuis une autre route. Une trace purement émotionnelle peut rester discrète. Distinguer une information indispensable d’une récompense de curiosité.

### Test sans exposition

Masquer successivement journal, doublage puis marqueur dans une copie de travail. Entrer par l’accès normal et par le raccourci. Observer ce que la personne identifie spontanément, sa première décision et l’interprétation fausse la plus plausible. Rétablir les aides d’accessibilité. Corriger l’axe de vue, la réaction ou le contraste avant d’ajouter une ligne d’explication. Ne jamais bloquer une déduction juste parce qu’un objet n’a pas reçu de clic.

## Concevoir un moment spectaculaire

Nommer une règle déjà comprise par le joueur. Donner à voir son fonctionnement normal puis transformer une seule hypothèse pendant l’action. Garder la silhouette du but, un repère spatial fixe et un moyen de reprendre la main. Le spectacle peut modifier route, prise, son, rythme ou possibilité d’entraide. Chaque changement doit faire évoluer ce que le joueur tente.

### Exemple de découpage · La lame sous le viaduc

| Temps indicatif | Indice et geste | Incident ou solution de repli | Essai moteur à produire |
| --- | --- | --- | --- |
| Avant la vague | Orienter le remorqueur par rapport à la pile et au reflet du courant. | Si le joueur y est déjà, créditer la bonne position. | Départ depuis les deux rives, rotation libre, premier plan non occultant. |
| 0 à 8 s | Les flotteurs claquent, l’écume repart vers la ville. Inverser la poussée. | Une dérive lente donne encore accès au toit. | Vérifier le temps de retournement sur le véhicule chargé. |
| 5 à 15 s | La sangle sort par la baie, l’infirmière désigne le point d’ancrage. | En coopération, le second pilote la tend pendant le virage. En solo, stabiliser le cap avant le geste. | Comparer manette, clavier, maintien simplifié, perte du partenaire et reprise solo. |
| 12 à 21 s | Passer dans le sillage. Le viaduc disparaît, le feu de rive reste visible. | Après rupture, placer le canot sous les draps. | Entrée trop tôt, caméra tournée vers la poupe, géométrie chargée tardivement. |
| Après 24 s | Laisser entendre les sirènes puis les appels. Rendre au joueur la vitesse de croisière. | Montrer le sort de la coque et la destination des patients. | Recharger au changement de zone. Une seule attribution de l’issue et des souvenirs. |

`python scripts/sequence.py assets/lame.json` examine la [fiche temporelle](../assets/lame.json). Pour chaque rôle, les gestes consécutifs doivent tenir dans les fenêtres prévues. Deux rôles différents peuvent agir simultanément. Le signal est supposé perceptible pendant toute la durée déclarée. `rythme` représente le délai de perception choisi pour l’essai. À la reprise, seul un indice acquis ou encore perceptible peut justifier le geste. Le calcul est repris sans son puis sans image. Une marge négative invite à déplacer le signal, raccourcir l’action, réduire la pression ou proposer une solution de repli.

Les secondes sont des objectifs de maquette. La latence, les mouvements de caméra, le masquage, les collisions, la lisibilité réelle, l’équivalence d’une vibration et le comportement réseau restent à mesurer. Sous-titrer un vacarme ne suffit pas à le localiser. Donner sa direction, son rythme ou son origine. Tester aussi des combinaisons de contraintes sur la version jouable.

## Sept variations originales à adapter au projet

| Genre | Préparation discrète | Bascule jouable | Ce qui reste |
| --- | --- | --- | --- |
| Course | Le premier virage est équipé d’une voie de dégagement pour les commissaires. | La crue soulève la chaussée. Prendre la voie de dégagement ou garder assez d’élan pour franchir la partie submergée. | Les rivaux bloqués rejoignent la course suivante depuis les stands. |
| Infiltration | Le musée trie les caisses sur un rail traversant les salles. | L’alarme inverse le convoyeur et rend les sorties d’hier accessibles depuis les réserves. | Les œuvres sorties à temps manquent à la visite du lendemain. |
| Horreur | Les outils flottent brièvement chaque fois que le plafond gémit. | La gravité cède. Freiner avec le tuyau de secours ou se laisser attirer vers la bouche d’aspiration. | Les objets en suspension trahissent le prochain secteur sous pression. |
| Diplomatie | Deux délégations partagent le même interprète et se disputent déjà la disposition des places. | Une inondation interrompt la signature. Qui embarque avec l’interprète peut encore négocier durant la traversée. | Les rescapés rédigent des versions concurrentes du traité. |
| Gestion de colonie | Le réseau de chaleur traverse la pépinière et les dortoirs. | La conduite rompt. Ouvrir les ateliers aux familles, déplacer les semis ou interrompre la production. | Le quartier reconverti conserve son usage jusqu’à la réparation. |
| Survie | Une horde évite les serres dont les ventilateurs masquent les bruits de pas. | Le vent tombe. Relancer les turbines à la main ou s’engager sous les tables de culture. | Une turbine sacrifiée compromet la prochaine récolte. |
| Espace | Deux épaves tournent l’une autour de l’autre. À chaque passage leurs antennes se frôlent. | S’accrocher à la bonne rotation, lancer la capsule ou passer par les structures extérieures. | La route choisie détermine quelles sections restent alimentées. |

Pour chaque proposition, décrire la solution la moins coûteuse à produire. Par exemple, simuler une crue par trois états de collision, une surface et un courant local. Si le projet ne possède aucun moyen de rendre cette transformation jouable, proposer un autre événement utilisant ses systèmes réels.
