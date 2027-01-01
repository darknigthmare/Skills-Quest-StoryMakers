# La sirène

Mission originale de survie et d’extraction. Le contrat paraît simple. Transporter une balise acoustique du phare au quai pour guider le dernier bac dans le brouillard. Une fois la balise en marche, quelque chose d’énorme la suit sous le plancher.

## L’accroche

Le bac vient de rater la passe. Depuis la jetée, on entend la coque racler les pieux. Un faisceau blanc balaie le brouillard et repart vers le large.

> — J’ai vos feux juste en face.  
> — T’es dos au port, Sam. C’est la raffinerie.

Le pilote sait rejoindre chaque signal du réseau acoustique. La crue a arraché celui du quai. L’équipe de maintenance, jouée, dispose d’une balise portable dans le phare. Les gens qui attendent le bac sont sur le quai. Si le joueur possède déjà ce matériel, partir directement avec lui.

En décrochant la balise de son support, on entend une brève impulsion de test. Une traînée de boue fend l’eau droit vers le phare. Les garde-corps vibrent. La bête percute le socle sous tes pieds. Le voyant s’éteint, la traînée se perd au large.

## La règle à comprendre en jouant

La bête chasse la fréquence des balises. Au premier appel, un sillage se dirige vers la source. Quand la crête dorsale sort de l’eau, elle ne peut plus virer avant l’impact. Le son aigu cesse au même instant. Une balise tenue en main, déposée ou fixée à un support émet le même signal. L’éteindre avant que la crête n’apparaisse annule l’approche. L’éteindre ensuite ne détourne plus la charge.

Le phare a déjà encaissé un choc. Les tôles rouillées du hangar céderont. La voie haute est intacte. Des traces de morsure et une tôle ondulée pliée vers l’intérieur annoncent la différence. Montrer le sillage, la crête et la déformation des structures. Fournir un signal visuel et une option haptique ou sonore distincte pour le moment d’engagement.

### Les trente secondes à prototyper en premier

Le joueur arrive devant le hangar fermé. À gauche, la passerelle grimpe sur les toits. À droite, un chariot de cale repose sur ses rails, orienté vers la mer. Entre les deux, une tôle déchirée laisse voir le quai à quelques mètres.

Le joueur peut avancer contre la tôle avec la balise allumée. Le sillage fonce vers lui. Dès que la crête apparaît, il coupe le son et se jette côté terre. Le hangar s’ouvre sous le choc. Le monstre vient de lui créer un raccourci.

Autre possibilité, fixer la balise au chariot, le laisser dévaler jusqu’à sa butée contre le hangar et s’écarter. Le chariot est renversé, la poignée flottante de la balise ressort dans l’écume. On récupère l’appareil au passage. Si le joueur préfère traverser les toits en gardant le silence, laisser la tôle intacte. Il arrive par le haut et voit immédiatement le vieux cornet de brume du bassin sec.

## Faire payer la découverte

Au quai, Sam a besoin d’un signal continu pour franchir la passe. Le bateau avance tant que le signal tient et se met en attente à chaque coupure. Conserver la distance gagnée. Au dernier coude, la bête revient. On entend le même son qu’au phare.

- **La feinte.** Le vieux cornet de secours du bassin sec émet la même fréquence. Une démonstration automatique au passage du bac fait pivoter le sillage. Le bac reste calé sur le canal codé de la balise portable. Déclencher le cornet avant l’engagement de la charge, laisser la bête entrer puis fermer la porte du bassin. En solo le levier au quai commande les deux mécanismes successivement. Un partenaire peut aussi fermer depuis le poste haut. La bête reste prisonnière et le quai fonctionne.
- **Le dernier mètre.** Sans diversion, garder le signal jusqu’à l’engagement de la bête, puis sauter sur le bac au moment où il entre à portée. Le choc emporte le ponton. Les passagers ont embarqué par la rampe fixe côté terre pendant l’approche finale. Le prochain ravitaillement se fera par la route des falaises.
- **La retraite.** Prévenir Sam de renoncer avant le dernier coude. Les gens du quai gagnent le refuge du phare. La prochaine sortie commence par terre avec eux. Le ferry reste disponible au large. Une simple pause de signal ne vaut jamais décision de retrait.

### Continuité et production

Faire arriver le bac au contact de la rampe fixe avant la ruée vers le ponton extérieur. Montrer les passagers déjà en sécurité et la trajectoire probable de l’impact avant le saut. En cas de raté, reprendre au dernier coude avec les dégâts antérieurs, le signal coupé et les positions cohérentes. Sauvegarder l’issue du quai et l’état du hangar. Un hangar ouvert donne un accès traversant à la marée suivante. Une bête captive ne réapparaît pas libre sans événement de libération.

En coopération, laisser un joueur déplacer le leurre tandis que l’autre avertit de l’engagement. En solo, conserver vue sur la crête et commandes à portée. Ne créer aucune obligation de coéquipier. Une balise lâchée flotte et dérive vers le rebord accessible. Sans simulation aquatique, utiliser trois trajectoires de sillage, une tôle à deux états, une animation d’impact et deux positions du bac. Supprimer le chariot si le jeu ne possède pas de fixation d’objet.

**Essai décisif.** Un joueur qui ne connaît que l’impact du phare tentera-t-il de retourner la charge contre le décor ? S’il pense que la tôle n’est qu’une texture, renforcer sa réaction à la vague avant de donner une consigne. S’il comprend et préfère les toits, accepter sa solution.

Le [modèle texte](../assets/sirene.json) simule l’apprentissage du signal, le choix du passage, l’engagement, la reprise et les trois issues. Les positions physiques, le chariot et l’embarquement détaillé restent à prototyper.
