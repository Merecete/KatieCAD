# KatieCAD – Manuel (français)

> Version allemande : [ANLEITUNG.md](ANLEITUNG.md) · Version anglaise originale : [USER_GUIDE.md](USER_GUIDE.md) · Versión en español : [USER_GUIDE.es.md](USER_GUIDE.es.md)

Ce manuel vous explique pas à pas comment travailler avec KatieCAD. Vous pouvez le lire depuis le début ou ouvrir un chapitre lorsque vous cherchez une fonction précise. Dans le programme, vous le trouvez sous **Aide › Guide de l'utilisateur** ; vous pouvez aussi y rechercher des termes.

## Sommaire

1. [Bienvenue dans KatieCAD](#1-bienvenue-dans-katiecad)
2. [Démarrage rapide : votre premier dessin](#2-démarrage-rapide-votre-premier-dessin)
3. [La fenêtre du programme](#3-la-fenêtre-du-programme)
4. [Affichage, accrochage et ligne de saisie](#4-affichage-accrochage-et-ligne-de-saisie)
5. [Dessiner](#5-dessiner)
6. [Sélectionner et modifier](#6-sélectionner-et-modifier)
7. [Calques, couleurs, lignes et polices](#7-calques-couleurs-lignes-et-polices)
8. [Fichiers : enregistrer, importer et exporter](#8-fichiers-enregistrer-importer-et-exporter)
9. [Projets et feuilles](#9-projets-et-feuilles)
10. [Présentation, cartouche et impression](#10-présentation-cartouche-et-impression)
11. [Blocs, attributs et références externes](#11-blocs-attributs-et-références-externes)
12. [Électrique : dessiner des schémas](#12-électrique-dessiner-des-schémas)
13. [Créer des listes et la documentation](#13-créer-des-listes-et-la-documentation)
14. [Planifier des bâtiments](#14-planifier-des-bâtiments)
15. [Vue 3D et armoire électrique](#15-vue-3d-et-armoire-électrique)
16. [Touches, actions de la souris et commandes](#16-touches-actions-de-la-souris-et-commandes)
17. [Résoudre des problèmes et questions fréquentes](#17-résoudre-des-problèmes-et-questions-fréquentes)

---

## 1. Bienvenue dans KatieCAD

KatieCAD est un programme de CAO pour dessiner des plans techniques. Vous pouvez par exemple y dessiner :

- des dessins 2D généraux avec des lignes, des cercles, des textes et des cotations,
- des schémas électriques avec fils automatiques, plans de bornes, listes d'appareils et nomenclatures,
- des plans de bâtiments avec murs, portes, fenêtres, locaux, toit et escaliers,
- des modèles 3D, par exemple une armoire électrique avec plaque de montage et barres omnibus.

### Les termes les plus importants

- **Dessin :** Un fichier avec l'extension `.kdraw`. Il contient tout ce que vous avez dessiné.
- **Modèle :** La zone de dessin dans laquelle vous dessinez en grandeur réelle (1 unité = 1 millimètre, sauf réglage contraire).
- **Présentation (layout) :** La feuille de papier (par exemple DIN A4 paysage). Sur la présentation se trouvent le cadre du dessin, le cartouche et les fenêtres de vue.
- **Fenêtre de vue (viewport) :** Une fenêtre sur la présentation qui montre une partie du modèle à une certaine échelle.
- **Projet :** Un ensemble de plusieurs feuilles de dessin qui vont ensemble (par exemple toutes les pages d'un schéma). Le fichier de projet a l'extension `.kproj`.
- **Feuille :** Un dessin individuel dans un projet.
- **Bloc :** Un groupe réutilisable d'objets, par exemple un symbole électrique. Vous le créez une fois et l'insérez aussi souvent que vous le voulez.
- **Calque :** Un « film transparent » sur lequel se trouvent des objets. Vous pouvez afficher et masquer des calques et donner une couleur à chacun.

### Langue et aide

- Vous réglez la langue sous **Paramètres › Langue** (Deutsch, English, Español, Français). Elle est enregistrée.
- **Aide › Guide de l'utilisateur** ouvre ce manuel.
- **Aide › Raccourcis clavier et commandes** (touche F1) affiche toutes les touches, actions de la souris et commandes dans une liste avec recherche.
- **Aide › À propos** affiche la version et la licence et ouvre au besoin le fichier journal (voir chapitre 17).

## 2. Démarrage rapide : votre premier dessin

En dix étapes, vous dessinez un petit exemple et l'enregistrez. Toutes les fonctions sont expliquées plus en détail dans les chapitres suivants.

1. **Démarrez le programme.** Un dessin vide s'ouvre.
2. **Dessinez un rectangle.** Choisissez l'outil **Rectangle** (icône de la barre d'outils ou menu **Insertion › Rectangle**). Cliquez sur deux coins opposés de la zone de dessin.
3. **Dessinez une ligne.** Choisissez l'outil **Ligne**, cliquez sur le point de départ puis sur le point d'arrivée. **Échap** termine l'outil.
4. **Dessinez avec précision.** Activez l'**accrochage aux objets** (touche **F3**). Si vous cliquez maintenant près d'un coin, le point s'y accroche. Vous pouvez aussi saisir des coordonnées sous la forme `x,y` dans la ligne de saisie sous la zone de dessin et valider avec Entrée.
5. **Écrivez un texte.** Choisissez l'outil **Texte**, cliquez à l'endroit voulu du dessin et saisissez le texte dans la boîte de dialogue.
6. **Cotez.** Choisissez l'outil **Cotation**, cliquez sur deux points puis à l'endroit de la ligne de cote.
7. **Modifiez quelque chose.** Choisissez l'outil **Sélection**, cliquez sur un objet et déplacez-le avec **Édition › Déplacer (point de base)**. Avec les poignées jaunes d'un objet sélectionné, vous modifiez directement sa taille et sa forme.
8. **Annuler.** **Ctrl+Z** annule la dernière étape, **Ctrl+Y** la rétablit.
9. **Enregistrer.** Appuyez sur **Ctrl+S**. La première fois, vous choisissez le dossier et le nom dans la boîte de dialogue de fichiers. Le fichier reçoit l'extension `.kdraw`.
10. **Sortie en PDF.** Choisissez **Fichier › Imprimer…** (Ctrl+P), puis **Enregistrer en PDF…**.

Sur Mac, utilisez la touche **Cmd** au lieu de **Ctrl**.

## 3. La fenêtre du programme

De haut en bas, la fenêtre se compose de ces zones :

- **Barre de menus :** Fichier, Projet, Édition, Insertion, Affichage, Blocs, Électrique, 3D, Paramètres, Aide.
- **Barres d'outils :** Des icônes pour les fonctions les plus importantes. Il y a une barre pour les outils de dessin (violette), une pour les outils électriques (rouge), une pour la 3D, ainsi qu'une pour la construction et une pour l'armoire. Si vous laissez un instant la souris sur une icône, son nom apparaît. L'outil actif a un arrière-plan plus clair.
- **Réglages pour les nouveaux objets :** Dans la barre, vous choisissez calque, couleur, type de ligne, épaisseur de ligne, unité et échelle. Ils valent pour tout ce que vous dessinez ensuite.
- **Barre latérale** (à gauche) : Dans un projet, elle affiche la liste des feuilles. **F4** la masque et l'affiche.
- **Zone de dessin :** C'est ici que vous dessinez. Si plusieurs dessins sont ouverts, chacun a son propre onglet.
- **Ligne de saisie** (sous la zone de dessin) : C'est ici que vous saisissez coordonnées et commandes.
- **Barre d'état** (tout en bas) : Affiche les coordonnées de la souris, le zoom, le calque et la sélection ainsi qu'une indication de ce que l'outil actif attend ensuite. Vous y activez et désactivez aussi l'accrochage aux objets, la grille et l'ortho.

### Disposer les barres d'outils

- Faites glisser une barre par la poignée ⋮⋮ de son début vers le bord supérieur, inférieur, droit ou gauche de la fenêtre. Elle s'y enclenche.
- Un clic droit sur une barre la masque. Le même menu réaffiche les barres masquées et rétablit la disposition par défaut.
- Vous trouvez aussi tous les réglages sous **Affichage › Placer les barres d'outils (symboles)**.

### Régler l'apparence

- **Paramètres › Schéma de couleurs :** Violet (par défaut), Noir ou Clair. Le changement est immédiat.
- **Paramètres › Fond du modèle… / Fond de la présentation… :** Couleur de fond de la zone de dessin. Elle vaut pour votre programme, pas pour le fichier de dessin.
- **Paramètres › Couleur de la grille… :** Couleur de la grille.
- **Paramètres › Taille de l'interface :** Si tout paraît trop petit sur un écran haute résolution (4K), choisissez ici 150 % ou 200 %. Le changement prend effet après un redémarrage.
- **Affichage › Plein écran** (touche F11) : Masque la barre de titre et la barre des tâches.

### Connecter un assistant (MCP)

Un assistant IA comme Claude peut travailler dans votre dessin ouvert : vous voyez en direct comment il dessine, déplace ou supprime, crée un projet avec plusieurs feuilles, insère des symboles de la bibliothèque et construit des schémas. Il peut aussi contrôler lui-même le schéma (contrôle du projet, raccordements ouverts, listes de connexions, d'appareils et de bornes). Chaque modification peut être annulée avec **Ctrl+Z**.

1. Cochez **Paramètres › Interface MCP**. KatieCAD vous affiche ensuite les données de connexion.
2. Connectez votre assistant. Pour Claude Code, la commande toute prête se trouve dans le presse-papiers. Pour Claude Desktop, vous indiquez le pont `tools/katiecad_mcp_bridge.py` (le chemin figure dans les données de connexion).
3. Vous pouvez rouvrir les données de connexion à tout moment sous **Paramètres › Données de connexion MCP…**.

L'interface n'est accessible que depuis votre propre ordinateur et protégée par un jeton secret. Ne partagez pas le jeton, car quiconque le connaît peut modifier votre dessin. Si la case est décochée, rien ne fonctionne.

## 4. Affichage, accrochage et ligne de saisie

### Naviguer avec la souris

- **Molette de la souris :** Zoome vers le pointeur.
- **Maintenir le bouton droit enfoncé et faire glisser :** Déplace la vue. Un bref clic droit ouvre le menu contextuel.
- **Double-clic avec le bouton central ou droit** (ou touche **G**) : Affiche tout le dessin (zoom étendu).

### Dessiner avec précision : accrochage, grille et ortho

Vous activez et désactivez ces aides dans la barre d'état ou avec une touche :

- **Accrochage aux objets (F3) :** Le pointeur s'accroche aux extrémités, milieux, centres de cercles, intersections, points de quadrant, points perpendiculaires et au point le plus proche d'un objet. En 3D, cela vaut pour les coins des corps, les milieux d'arêtes et les centres.
- **Afficher la grille (F7) :** Affiche une grille de points ou de lignes.
- **Accrochage à la grille (F9) :** Le pointeur s'accroche aux points de la grille.
- **Ortho (F8) :** Limite les lignes et les chemins de câbles à l'horizontale et à la verticale, aussi dans la vue 3D.

### La ligne de saisie

La ligne de saisie se trouve sous la zone de dessin. Elle est toujours prête à recevoir du texte tant qu'aucun autre champ de saisie n'est actif.

- **Coordonnées :** Saisissez `x,y` (par exemple `100,50`) et validez avec Entrée. Avec `@dx,dy`, vous indiquez un point relatif au dernier point.
- **Commandes :** Saisissez la commande courte et validez avec Entrée. Commandes fréquentes :
  - `L` ligne, `CIRCLE` cercle, `REC` rectangle, `T` texte
  - `M` déplacer, `CO` copier, `RO` pivoter, `AR` réseau, `STR` étirer
  - `TR` ajuster, `BR` scinder, `O` décalage, `F` arrondir
  - `ZG` zoom étendu, `U` annuler
  - `B` créer un bloc, `I` insérer un bloc, `X` décomposer un bloc

Vous voyez toutes les commandes avec leurs formes courtes sous **Aide › Raccourcis clavier et commandes**. Les commandes existent aussi en allemand.

### Annuler et terminer

- **Échap** annule l'opération en cours et revient à l'outil **Sélection**. Pour mur, local, sol/plafond, toit et chemin de câbles, le premier Échap abandonne seulement la saisie commencée. Seul le deuxième Échap revient à Sélection.
- **Entrée** dans la ligne de saisie vide ou un **clic droit** termine un outil comme polyligne, mur ou local.

## 5. Dessiner

Choisissez un outil dans la barre d'outils ou dans le menu **Insertion**. Ensuite, vous cliquez sur des points du dessin ou saisissez des coordonnées dans la ligne de saisie. L'indication de la barre d'état vous dit ce que l'outil attend ensuite.

### Ligne, polyligne, cercle, arc

- **Ligne :** Cliquez sur le point de départ et sur le point d'arrivée. L'outil reste actif, vous pouvez donc dessiner tout de suite la ligne suivante. Échap le termine.
- **Polyligne :** Cliquez sur plusieurs points l'un après l'autre. Entrée ou clic droit la termine. Un clic sur le point de départ la ferme.
- **Cercle :** Cliquez sur le centre, puis cliquez sur le rayon ou saisissez-le dans la ligne de saisie.
- **Arc :** Dans la barre d'outils, vous choisissez le type. Avec **Centre-Début-Fin** (par défaut), vous cliquez sur le centre, le point de départ (il détermine le rayon) et le point final ; le sens suit la souris. Avec **3 points**, vous cliquez sur le point de départ, un point de l'arc et le point final.

### Rectangle, ellipse, spline

- **Rectangle :** Cliquez sur deux coins opposés.
- **Ellipse :** Indiquez le centre, l'extrémité du premier axe puis la longueur du second demi-axe.
- **Spline :** Placez des points de contrôle l'un après l'autre. La courbe passe en douceur par tous les points. Entrée ou clic droit la termine, un clic sur le point de départ la ferme.

### Texte

Choisissez l'outil **Texte**, cliquez à l'endroit voulu et saisissez le texte dans la boîte de dialogue. Vous y réglez aussi la hauteur du texte, l'angle et la police. Un double-clic sur un texte existant rouvre la boîte de dialogue.

### Coter

Le menu **Insertion › Cotation** contient :

- **Cotation linéaire :** Cliquez sur deux points, puis sur la position de la ligne de cote.
- **Cotation de rayon** et **Cotation de diamètre :** Cliquez sur un cercle ou un arc, puis sur la position du texte de cote.
- **Cotation en chaîne :** Comme la cotation linéaire. Ensuite, un clic par point supplémentaire suffit, et chaque nouvelle cote part du dernier point.
- **Cotation angulaire (3 points) :** Sommet, point du premier côté, point du second côté, puis position de l'arc de cote.
- **Cotation angulaire (2 lignes) :** Cliquez sur les deux lignes, puis placez l'arc de cote.

Avec un double-clic sur une cotation, vous modifiez le texte affiché, la hauteur du texte, la police, la forme de la flèche et les décimales. Dans le champ *Texte affiché*, vous pouvez écrire un texte personnalisé. Le caractère `<>` y représente la valeur mesurée. *Rétablir la valeur mesurée* affiche de nouveau la valeur réelle.

### Hachures

Choisissez **Insertion › Hachurer la sélection**, puis motif, espacement et angle. Cliquez ensuite à l'intérieur d'une zone fermée : KatieCAD trouve la plus petite surface autour du point cliqué et la hachure. Vous pouvez cliquer successivement sur plusieurs zones. Échap ou clic droit termine. Si un contour fermé est déjà sélectionné, c'est lui qui est hachuré.

### Insérer des images et des logos

- **Image :** Avec **Fichier › Importer…**, vous insérez une photo ou un graphique (PNG, JPG, BMP, GIF, TIFF). L'image est enregistrée dans le dessin ; vous n'avez plus besoin du fichier d'origine. Vous modifiez la taille avec la poignée jaune du coin. Déplacer, pivoter et symétriser fonctionnent comme pour les autres objets.
- **Champ de logo :** Avec **Insertion › Champ de logo**, vous dessinez un cadre avec deux points de coin. Un double-clic sur le cadre ouvre une boîte de dialogue de fichiers ; l'image choisie est ajustée, les proportions sont conservées. Vous modifiez taille et position comme pour un rectangle. À l'écran, le cadre est très fin, et il n'est pas imprimé.

## 6. Sélectionner et modifier

### Sélectionner des objets

Avec l'outil **Sélection**, vous marquez des objets :

- **Un clic** sur un objet le sélectionne. D'autres clics ajoutent des objets à la sélection.
- **Tracer une fenêtre :** Si vous tracez de gauche à droite, seuls les objets entièrement à l'intérieur de la fenêtre sont sélectionnés. Si vous tracez de droite à gauche, tous les objets touchés par la fenêtre sont sélectionnés.
- **Ctrl+A** sélectionne tout. **Échap** annule la sélection.
- **Édition › Sélection rapide** (commande `QSELECT`) sélectionne tous les objets d'un type, d'un calque, d'une couleur ou d'un type de ligne donnés. Plusieurs conditions valent ensemble.

Les objets sélectionnés affichent des poignées jaunes. Si vous faites glisser une poignée, vous modifiez directement l'objet. Pour les lignes, l'accrochage aux objets et l'ortho fonctionnent alors. Un double-clic sur un objet ouvre sa boîte de dialogue de modification.

### Déplacer, copier, pivoter

Sélectionnez d'abord les objets. Vous trouvez ensuite tout dans le menu **Édition** et dans le menu du clic droit :

- **Déplacer (point de base) :** Cliquez sur un point de base de l'objet puis sur le point cible. Vous pouvez aussi saisir une distance.
- **Copier :** Comme déplacer, mais l'original reste. **Copier avec point de base** et **Copier précisément** placent plusieurs copies de suite ; Échap termine.
- **Dupliquer** (Ctrl+D) : Crée une copie avec un petit décalage.
- **Rotation… :** Cliquez sur un point de base, puis indiquez l'angle.
- **Échelle** (commande `SCALE` ou `SC`) : Cliquez sur un point de base, saisissez le facteur (par exemple `2` ou `0,5`). Les blocs sont mis à l'échelle avec leur taille. Les éléments électriques de taille fixe (jonctions, renvois, masques, bornes) conservent leur taille et ne font que se déplacer vers la nouvelle position.
- **Symétrie** (commande `MIRROR` ou `MI`) : Cliquez sur deux points de l'axe de symétrie, puis décidez si les originaux sont supprimés. Les textes restent lisibles.
- **Réseau… :** Crée de nombreuses copies selon un motif régulier.
- **Couper, copier, coller :** Ctrl+X, Ctrl+C, Ctrl+V. Le presse-papiers fonctionne aussi entre les feuilles.

Le **manipulateur** (Édition › Manipulateur activé/désactivé, commande `MANIP`) affiche un repère d'axes sur la sélection. Cliquez sur la flèche rouge X ou la flèche verte Y et l'objet ne se déplace que sur cet axe. Vous pouvez aussi saisir la distance. Le carré jaune déplace librement.

### Modifier des formes

- **Étirer** (commande `STR`) : Tracez une fenêtre de droite à gauche sur les points à déplacer. Cliquez ensuite sur le point de base et le point cible. Si vous avez déjà sélectionné les objets avec une telle fenêtre, on passe directement au point de base.
- **Ajuster** (commande `TR`) : Les objets sélectionnés avant sont les arêtes de coupe, sans sélection ce sont tous les objets visibles. Cliquez ensuite sur la partie à supprimer. Entrée, clic droit ou Échap termine.
- **Scinder** (commande `BR`) : Cliquez sur l'objet au premier point de coupure, puis sur le second point de coupure. La partie intermédiaire disparaît.
- **Décalage** (commandes `OFFSET` ou `O`) : Saisissez la distance, cliquez sur l'objet puis sur le côté où la copie parallèle doit être créée. Cela fonctionne avec lignes, cercles, arcs, rectangles et polylignes.
- **Modifier la longueur** (commande `LENGTHEN`) : Cliquez sur la ligne près de l'extrémité à modifier. Cliquez ensuite sur la nouvelle extrémité ou saisissez `+5` (allonger de 5), `-5` (raccourcir de 5) ou `=50` (fixer la longueur à 50).
- **Arrondir** (commande `FILLET` ou `F`) et **Chanfrein** (commande `CHAMFER`) : Saisissez le rayon ou la distance, puis cliquez sur deux lignes. Vous pouvez aussi cliquer sur un rectangle ou une polyligne : un clic sur un coin ne traite que ce coin, un clic sur un côté traite tous les coins. Si l'arrondi est impossible (par exemple avec des lignes parallèles), KatieCAD vous le signale.
- **Aligner :** Sous **Édition › Aligner**, il y a **Aligner sur deux points** (comme dans AutoCAD) ainsi que l'alignement de plusieurs objets sur le bord gauche, droit, supérieur ou inférieur ou sur le milieu.

### Modifier les propriétés

- **Propriétés** (Ctrl+1 ou **Édition › Propriétés…**) : Ouvre une fenêtre pour la sélection actuelle avec calque, couleur, type de ligne et épaisseur de ligne, et pour les textes aussi hauteur du texte, angle et police. Les valeurs différentes apparaissent comme *VARIE*. Une modification vaut immédiatement pour tous les objets sélectionnés.
- **Reproduire les propriétés** (commande `MA`) : Cliquez d'abord sur l'objet source, puis successivement sur les objets cibles. Calque, couleur, type de ligne et épaisseur de ligne sont transférés, pour les textes aussi hauteur et police.
- **Ordre d'affichage :** Ce qui se trouve au-dessus de quoi, vous le réglez sous **Édition › Ordre d'affichage** (Premier plan, Avancer d'un niveau, Reculer d'un niveau, Arrière-plan).

### Rechercher, remplacer et mesurer

- **Rechercher et remplacer** (Ctrl+F) : Saisissez le texte recherché et le nouveau texte, puis choisissez la portée : *Feuille actuelle*, *Projet entier* ou *Sélection uniquement*. KatieCAD liste toutes les occurrences avec feuille, type d'objet et champ. Un double-clic sur une occurrence saute à l'objet. Sont recherchés les textes, textes de cote, renvois, masques, bornes, câbles, broches et attributs de bloc. *Remplacer la sélection* ne modifie que les lignes marquées, *Tout remplacer* modifie toutes les lignes. Les modifications de la feuille ouverte peuvent être annulées avec Ctrl+Z ; celles des autres feuilles sont enregistrées immédiatement (KatieCAD demande d'abord).
- **Mesurer** (commandes `MEASURE` ou `DI`) : Cliquez sur deux points. La barre d'état affiche distance, dX, dY et angle. Échap termine.

### Annuler et rétablir

**Ctrl+Z** annule la dernière étape, **Ctrl+Y** la rétablit. Dans un projet, cela vaut pour chaque feuille séparément.

## 7. Calques, couleurs, lignes et polices

### Calques

Un calque est un niveau sur lequel se trouvent des objets. Les calques vous aident à garder une vue d'ensemble : vous pouvez masquer des calques et donner à chacun une couleur et une épaisseur de ligne.

- **Gérer les calques :** Le bouton **Calques…** de la barre d'outils ouvre la fenêtre des calques. Vous y créez des calques, les renommez et réglez couleur et épaisseur.
- **Changer le calque d'un objet :** Sélectionnez des objets et choisissez un autre calque dans la liste des calques de la barre d'outils. Le calque actuel pour les nouveaux objets reste inchangé.
- **Purger :** Le bouton *Purger* de la fenêtre des calques supprime tous les calques qu'aucun objet n'utilise. Le calque 0 et le calque actuel restent. KatieCAD demande d'abord et affiche une liste.
- **Reprendre des calques :** *Reprendre depuis un fichier…* copie les calques avec couleur et épaisseur d'un autre dessin ou d'un projet.
- **Modèle :** *Enregistrer comme modèle* mémorise tous les calques du dessin actuel pour les nouveaux dessins. *Réinitialiser le modèle* rétablit les calques standard. Les fichiers existants ne sont jamais modifiés par cela.

### Couleur et épaisseur de ligne

- Dans la barre d'outils, vous réglez couleur, type de ligne et épaisseur de ligne pour les nouveaux objets.
- **Par calque :** Si la couleur ou l'épaisseur est sur *Par calque*, les nouveaux objets prennent la valeur du calque. Si la couleur du calque change, tous les objets qui s'y trouvent changent avec elle. C'est le réglage par défaut.
- **Sélecteur de couleur :** Partout où vous choisissez une couleur, le sélecteur de couleur de KatieCAD s'ouvre. Il a trois onglets : **RAL** (palette RAL Classic, saisie du numéro RAL à quatre chiffres), **Nuancier** (teinte, saturation, luminosité, valeur hexadécimale ou rouge/vert/bleu) et **ACI** (indice de couleur AutoCAD de 1 à 255). Les valeurs RAL sont des approximations à l'écran.

### Polices

- Par défaut, les polices usuelles de votre ordinateur sont disponibles.
- **Écriture normalisée :** Les polices **ISO** et **ISO italique** sont intégrées à KatieCAD (écriture à traits d'après ISO 3098). Elles ont le même aspect sur tous les ordinateurs et dans le PDF et n'ont besoin d'être installées nulle part.
- **Vos propres polices :** Sous **Paramètres › Gérer les polices…**, vous choisissez des polices supplémentaires installées sur votre ordinateur. Elles apparaissent ensuite dans la liste des polices. Dans le PDF, elles sont incorporées.
- **Export DXF de la police ISO** (Paramètres) : *En texte* écrit du texte DXF normal avec le style de texte ISO, qui reste modifiable dans d'autres programmes. *En lignes* a le même aspect partout, mais ce n'est plus du texte.

## 8. Fichiers : enregistrer, importer et exporter

### La boîte de dialogue de fichiers

KatieCAD a sa propre boîte de dialogue de fichiers, qui a le même aspect sur tous les systèmes. À gauche se trouvent les emplacements (Dossier personnel, Bureau, lecteurs), au milieu la liste des dossiers. Un double-clic ouvre un dossier ou un fichier. En haut se trouve la ligne du chemin : vous pouvez y saisir un chemin et y sauter avec Entrée. La flèche ↑ remonte au dossier parent. En bas, vous choisissez nom et type de fichier. *Nouveau dossier* crée un dossier. Si un fichier de ce nom existe déjà à l'enregistrement, KatieCAD demande avant de le remplacer.

### Ouvrir et enregistrer

- **Fichier › Nouveau :** Ouvre un dessin vide dans un nouvel onglet. Si un projet est ouvert, KatieCAD le ferme après avoir demandé.
- **Fichier › Ouvrir… :** Ouvre `.kdraw`, mais aussi `.dwg` et `.dxf` comme dessin à part entière. Vous pouvez aussi ouvrir un fichier par double-clic dans l'explorateur de fichiers.
- **Fichier › Enregistrer** (Ctrl+S) : Enregistre. Si le dessin n'a pas encore de fichier, le nom vous est demandé. Dans un projet, Ctrl+S enregistre tout le projet.
- **Fichier › Enregistrer sous…** (Ctrl+Maj+S) : Enregistre sous un nouveau nom. Vous pouvez choisir `.kdraw`, `.dxf` ou `.dwg`. Ensuite, Ctrl+S continue d'enregistrer dans ce format.

Remarque sur DXF et DWG : Ces formats ne connaissent ni les définitions de bloc KatieCAD avec attributs ni les présentations au sens de KatieCAD. Ce qu'ils ne peuvent pas contenir est perdu à l'enregistrement dans ce format. KatieCAD vous montre ce qui était concerné. Enregistrez donc en plus le dessin complet en `.kdraw`.

### Sauvegardes

- **Fichier › Créer un fichier de sauvegarde (.bak)** (activé par défaut) : À l'enregistrement, la version précédente reste à côté du fichier sous le nom `<nom du fichier>.bak`. Pour la récupérer, copiez le fichier `.bak` et supprimez l'extension `.bak`.
- **Fichier › Enregistrement automatique… :** Dépose une sauvegarde à intervalle réglable (10 minutes par défaut, 0 = désactivé) lorsqu'il y a des modifications non enregistrées. Le fichier d'origine n'est jamais touché. Après un plantage, KatieCAD demande au prochain démarrage s'il faut restaurer la sauvegarde. Enregistrez-la ensuite sous un nom.

### Importer

**Fichier › Importer…** insère du contenu dans le dessin **actuel** :

- **DWG et DXF :** KatieCAD demande si le fichier doit être ouvert comme nouveau dessin ou inséré dans le dessin actuel. Ensuite, la vue zoome sur le dessin. L'espace objet va dans la zone du modèle, chaque présentation (espace papier) est reprise comme présentation propre avec format de papier et fenêtres ; un fichier ne contenant que des présentations est aussi ouvert. Les faces 3D (3DFACE, MESH) deviennent des corps 3D, les faces connexes un seul corps. L'import DWG fonctionne sans programme supplémentaire. Si un fichier DWG n'est pas lu proprement, enregistrez-le dans le programme source en DXF ou en DWG plus récent (R2013 ou R2018).
- **.kdraw :** Objets, calques et définitions de bloc avec leurs attributs sont repris. Les noms de bloc déjà existants restent inchangés.
- **PDF :** Une page du PDF est lue comme géométrie vectorielle, pas comme image. Vous choisissez la page et un facteur d'échelle (1 = taille du papier ; pour un tracé au 1:50, saisissez 50). Les calques du PDF deviennent des calques KatieCAD. Les images numérisées, motifs de hachures et types de ligne en tirets ne sont pas repris.
- **Images :** Voir chapitre 5.

### Exporter

- **Fichier › Exporter… :** Écrit le dessin en DXF, DWG ou `.kdraw`. Le dessin ouvert garde son propre fichier. Pour DXF et DWG, une boîte de dialogue demande ce qui est exporté : la **zone du modèle**, une ou plusieurs **présentations**, ou les deux. Les présentations sont écrites comme vraies présentations de l'espace papier (format, cadre, textes ; les fenêtres de présentation sont enregistrées comme géométrie, comme à l'impression), les corps 3D comme MESH (DXF) ou 3DFACE (DWG).
- **Export DWG :** Fonctionne sans programme supplémentaire. Si le dessin contient des corps 3D ou des présentations, KatieCAD écrit le format R2000 (AC1015), car seul celui-ci contient des faces 3D et un espace papier ; sinon R2018. Un DWG peut porter une présentation dans l'espace papier ; KatieCAD place les autres comme feuilles à côté du modèle et vous l'indique après l'export. Le module d'écriture ne connaît pas tous les types d'éléments : ellipses, splines et polylignes d'arc sont reprises comme lignes et arcs, les hachures seulement comme contour. Après l'export, KatieCAD montre ce qui était concerné. Pour les remises importantes, exportez aussi en DXF et vérifiez dans le programme cible.
- **Exporter le projet en DWG / DXF…** (menu Projet) : Place toutes les feuilles côte à côte dans un fichier, comme à l'impression.
- **PDF et sortie papier :** Voir chapitre 10.
- **Listes :** Voir chapitre 13.

## 9. Projets et feuilles

Un **projet** rassemble plusieurs feuilles de dessin. Il se compose d'un dossier avec un fichier de projet (`.kproj`), un fichier par feuille et un dossier `Bloecke` pour les fichiers de blocs. Les fichiers de feuille s'appellent toujours `<numéro de feuille>_<nom de la feuille>.kdraw`. Si vous renommez, déplacez, supprimez ou dupliquez une feuille, KatieCAD renomme automatiquement les fichiers et adapte les références (XREF) entre les feuilles.

### Créer et ouvrir un projet

Tout se trouve dans le menu **Projet** :

- **Créer un projet… :** Choisissez nom et emplacement. La première feuille est créée.
- **Ouvrir un projet… / Enregistrer le projet / Fermer le projet / Renommer le projet… / Supprimer le projet…**
- **Propriétés du projet… :** Vous y saisissez installation, client, numéro de commande, numéro de plan, société, dessiné/vérifié par, date, révision et le tableau des révisions. Vous y choisissez aussi le **logo de l'entreprise**. Ces données apparaissent automatiquement dans les cartouches de toutes les feuilles.
- **Ajuster les noms de fichiers du projet :** Renomme les fichiers d'anciens projets selon le schéma `<numéro de feuille>_<nom de la feuille>.kdraw`.

### Travailler avec les feuilles

- Dans la **barre latérale**, vous changez de feuille d'un clic. La feuille actuelle est enregistrée automatiquement.
- **Nouvelle feuille** et **Dupliquer la feuille…** se trouvent dans le menu Projet.
- **Propriétés de la feuille** (touche F2, double-clic sur une feuille ou clic droit › *Propriétés de la feuille…*) : Vous y indiquez le nom de la feuille, le **lieu d'implantation** (par exemple « Tableau UV1 »), le **type de feuille** (schéma, vue de châssis, vue d'ensemble, présentation ou texte libre) et une description. Lieu d'implantation, type et description apparaissent dans le cartouche et dans la table des matières.
- Avec **Ctrl** ou **Maj** + clic, vous sélectionnez plusieurs feuilles. Vous les déplacez avec les touches fléchées ou les supprimez avec « − ».
- Sous la liste des feuilles, vous réglez ce qui apparaît au changement de feuille : *Dernier utilisé*, toujours la *zone du modèle* ou toujours la *zone de présentation*.

### Travailler sans projet

Vous pouvez aussi utiliser un dessin individuel sans projet (menu **Fichier**). Tout ce qui figure dans ce manuel y vaut aussi ; seules les fonctions de projet comme la liste des feuilles, la documentation et le contrôle du projet n'existent pas.

## 10. Présentation, cartouche et impression

### Modèle et présentation

Dans le **modèle** (menu **Affichage › Modèle**), vous dessinez en grandeur réelle. La **présentation** (**Affichage › Présentation**) est la feuille de papier sur laquelle vous composez le dessin pour l'impression.

- **Placer une fenêtre de vue** (**Insertion › Placer une fenêtre de vue**) : Crée sur la présentation une fenêtre qui montre une partie du modèle à sa propre échelle. Un double-clic sur la fenêtre de vue l'active ; vous pouvez alors zoomer et déplacer à l'intérieur. Un double-clic à l'extérieur la quitte.
- Une feuille peut avoir **plusieurs présentations** (par exemple A0 et A1).
- Une fenêtre de vue peut aussi montrer une **vue 3D** (voir chapitre 15).

### Cadre et cartouche

**Insertion › Cadre + cartouche…** place sur la présentation le cadre de la feuille et le cartouche à partir d'un modèle. Les champs du cartouche (page, nombre de pages, nom de la feuille, nom du projet, date, échelle, format, client, dessiné par, révisions …) se remplissent automatiquement.

**Dans un projet :**

- Les données proviennent de **Projet › Propriétés du projet…** et des propriétés de la feuille.
- Le format de la feuille suit le format de présentation choisi.

**Sans projet :**

- Vous pouvez remplir tous les champs à la main. Faites un double-clic sur le cartouche ou choisissez clic droit › *Modifier les attributs*. Seuls le format de feuille et l'échelle restent automatiques.
- À l'insertion, date et page reçoivent une seule fois une valeur de départ. Vous pouvez modifier les deux.
- Si vous ouvrez plus tard la même feuille via un projet, les champs du projet sont de nouveau remplacés par les valeurs du projet. Les champs qui ne viennent pas du projet restent.

### Logo de l'entreprise

Les cartouches fournis ont dans le champ *Société* un cadre pour votre logo.

- **Dessin individuel :** Double-cliquez sur le cadre, puis choisissez l'image dans la boîte de dialogue de fichiers. Un clic droit sur le cartouche propose *Choisir le logo* et *Supprimer le logo*. Vous pouvez aussi régler le logo dans la boîte de dialogue **Attributs** du cartouche (double-clic sur le cartouche), ligne *Logo de l'entreprise*, avec *Choisir l'image …* ou *Supprimer*. Dans un projet, cette ligne indique seulement que le logo provient des propriétés du projet.
- **Projet :** Choisissez le logo une fois sous **Projet › Propriétés du projet… › Logo de l'entreprise**. Il vaut alors automatiquement pour toutes les feuilles et pages de rapport avec un tel cartouche. Dans un projet, un double-clic sur le cadre ouvre les propriétés du projet.

Les cartouches que vous avez insérés avant cette fonction n'ont pas encore de cadre de logo. Dans ce cas, insérez de nouveau le cartouche avec **Cadre + cartouche…**.

### Vos propres modèles de cartouche

Les cartouches sont des dessins normaux (`.kdraw`) dans le dossier `title_blocks`. Avec **Insertion › Enregistrer le dessin comme modèle de cartouche…**, vous créez un nouveau modèle à partir d'un dessin. Le point zéro du modèle est le coin inférieur droit du cadre de la feuille. Les noms des champs figurent dans `title_blocks/README.md`. **Aide › Vérifier les champs du cartouche…** montre quels champs un cartouche connaît.

### Imprimer et PDF

- **Fichier › Imprimer…** (Ctrl+P) imprime la feuille actuelle, **Projet › Imprimer le projet…** plusieurs feuilles dans un fichier. Dans la boîte de dialogue, vous choisissez :
  - **Présentation** (feuille, échelle comme dans les fenêtres de vue) ou **Modèle** (ajusté à la feuille).
  - Le **format de feuille**.
  - **Noir et blanc** (recommandé) ou **Couleur** (avec les couleurs des calques).
  - Si les **cadres des fenêtres de vue** sont aussi imprimés.
- Cliquez ensuite sur **Aperçu**, **Enregistrer en PDF…** ou **Imprimer**.
- Si une feuille a plusieurs présentations, chaque présentation va sur une page distincte. Les présentations vides sont omises.
- Dans le PDF, les calques de KatieCAD sont des calques PDF. Dans un programme PDF, vous pouvez les afficher et les masquer.

## 11. Blocs, attributs et références externes

### Blocs

Un **bloc** est un groupe d'objets que vous insérez plusieurs fois comme une unité. Tout ce qui le concerne se trouve dans le menu **Blocs**.

- **Créer un bloc** (commande `B`) : Sélectionnez des objets, saisissez `B`, cliquez sur le point de base, choisissez nom et emplacement. Le point de base est ensuite le point d'insertion.
- **Insérer un bloc/appareil** (commande `I`, Ctrl+B) : Ouvre le navigateur de blocs. Avec un double-clic sur un bloc, vous le placez dans le dessin.
- **Décomposer le bloc** (commande `X`) : Décompose de nouveau un bloc en ses éléments.
- **Enregistrer le bloc/l'appareil dans un fichier / Charger un bloc/un appareil depuis un fichier :** Les blocs sont des fichiers `.kdraw` normaux.

Avec **Affichage › Barre du navigateur de blocs** (ou le bouton *Ancrer comme barre*), vous ancrez le navigateur de blocs à gauche ou à droite de la zone de dessin. Le navigateur montre aussi la bibliothèque de symboles fournie avec les symboles de base pour schémas (contacts, boutons-poussoirs, fusibles, disjoncteurs, bobines, moteurs, appareils de mesure …) et le dossier `Bloecke` de votre projet.

Avec *Ajouter un dossier…*, vous ajoutez d'autres dossiers au navigateur de blocs. Avec *Retirer le dossier* (bouton de la fenêtre ou clic droit sur le dossier, aussi dans la barre), vous les retirez de la liste. Les fichiers sur le disque sont conservés. Cela vaut pour les dossiers entiers que vous avez ajoutés ; la bibliothèque de symboles, vos blocs et les blocs du projet restent toujours dans la liste. Si vous enregistrez plus tard un bloc dans un dossier retiré, celui-ci réapparaît.

Vous pouvez aussi ouvrir un bloc comme dessin et le modifier (Fichier › Ouvrir). Le point zéro du dessin est alors le point d'insertion du bloc. Enregistrer réécrit le fichier de bloc.

Les textes dans les blocs ne sont jamais à l'envers. Si un bloc est pivoté de telle sorte qu'un texte serait retourné, KatieCAD le retourne de nouveau et le garde lisible.

### Attributs

Un **attribut** est un champ de texte dans le bloc dont la valeur peut être différente pour chaque bloc inséré (par exemple la désignation de l'appareil).

1. Dessinez le symbole et ajoutez les attributs avec **Blocs › Définir un attribut…** (commande `ATTDEF`).
2. Sélectionnez ensemble symbole et attributs et créez le bloc.
3. À l'insertion, KatieCAD demande les valeurs.
4. Plus tard, vous les modifiez avec **Blocs › Modifier les attributs…** (commande `ATTEDIT`) ou par double-clic sur le bloc.

### Variantes

Un bloc peut avoir plusieurs **variantes**, par exemple une prise dans quatre orientations.

1. Créez le bloc avec la première variante.
2. Dessinez l'autre variante et sélectionnez-la.
3. Choisissez **Blocs › Ajouter une variante au bloc…**, cliquez sur le point de base, choisissez le fichier de bloc et saisissez un nom de variante.

À l'insertion et plus tard dans la boîte de dialogue de modification, vous choisissez la variante dans le champ **Variante** en haut. Les valeurs d'attribut sont conservées lors du changement.

### Références externes (XREF)

Avec une **référence**, vous placez un autre dessin sous le dessin actuel, par exemple un plan de bâtiment sous un plan d'installation, sans le copier. Si le fichier source change, la référence se met à jour d'elle-même.

Ouvrez **Blocs › Références externes (XREF)…**. Vous y trouvez :

- **Ajouter… :** Choisissez un fichier (`.kdraw`, `.dxf` ou `.dwg`) et cliquez sur le point d'insertion.
- **Activer / Désactiver :** Active ou désactive la référence (aussi par double-clic sur la ligne).
- **Actualiser :** Relit le fichier.
- **Modifier le chemin… :** Pointe vers un autre fichier, par exemple après un déplacement. Si le fichier manque, la fenêtre indique « Fichier manquant ».
- **Supprimer :** Supprime la référence.

La référence est seulement affichée et non modifiée, mais l'accrochage aux objets s'y accroche. Elle apparaît aussi dans DXF, DWG et PDF. Si le fichier source contient des corps 3D, ils apparaissent dans la vue 3D à l'emplacement de la référence. Le menu **3D › Référence externe (XREF3D)…** insère une référence directement dans la vue 3D.

## 12. Électrique : dessiner des schémas

Tous les outils électriques se trouvent dans le menu **Électrique** et dans la barre d'outils rouge. Les objets électriques vont automatiquement sur des calques propres : **E_DEVICES** (appareils), **E_LINES** (fils, jonctions, renvois), **E_CABLE** (câbles), **E_CLAMPS** (bornes) et **E_PIN** (broches isolées).

### Les éléments de base

- **Broche** (`PIN`) : Un point de raccordement avec désignation (par exemple `1`, `2`, `A1`). Les fils se terminent ici.
- **Masque d'appareil** (`MASKE`) : Le champ d'inscription d'un appareil avec les champs **IND** (repère de l'appareil, par exemple `K1`), **MAN** (fabricant), **TYP** (type) et **PER** (désignation). Le champ **REF** se remplit tout seul.
- **Jonction** (`VERBINDUNG`) : Un coin, une dérivation en T ou un croisement. Dans la boîte de dialogue, vous cochez les directions (nord, ouest, est, sud) dans lesquelles un fil est raccordé (au moins deux). Avec « Avec point », la jonction est reliée électriquement. Un croisement sans point n'est qu'un franchissement.
- **Renvoi** (`QV`) : Une flèche qui poursuit un trajet de courant sur une autre feuille. Le même texte signifie : va ensemble.
- **Borne** (`KLEMME`) : Une borne de domino avec deux raccordements (haut et bas) et les champs IND (barrette de bornes), MAN, TYP, PER et NUM (numéro).
- **Câble** (`KABEL`) : Une ligne horizontale avec inscription. Là où un fil vertical la croise, un repère de conducteur (L1, L2, L3, N, PE …) apparaît automatiquement.
- **Grille de coordonnées** (`FELD`) : Une grille de colonnes et de lignes de la feuille pour pouvoir indiquer les renvois sous la forme « feuille/colonne/ligne ». Dans la boîte de dialogue, vous choisissez DIN A4, DIN A3 ou vos propres valeurs.
- **Texte de fonction** (`FTEXT`) : Un texte sur plusieurs lignes qui décrit à quoi servent les appareils et bornes situés derrière son point d'insertion. Un appareil ou une borne appartient au texte de fonction le plus proche de la même feuille qui se trouve à sa gauche ou directement au-dessus. Le texte apparaît dans la liste des appareils et dans le plan de bornes dans la colonne *Fonction*.

Dans les boîtes de dialogue des appareils, bornes et câbles, vous pouvez décocher **afficher** pour chaque champ de texte. Le texte n'apparaît alors pas dans le dessin, mais reste conservé pour les listes. Vous pouvez déplacer librement les inscriptions avec la poignée jaune. *Réinitialiser les positions de texte* dans le menu du clic droit rétablit la position par défaut.

### Utiliser des symboles prêts à l'emploi

Dans le navigateur de blocs (**Blocs › Insérer un bloc/appareil…**, commande `I`), vous trouvez la bibliothèque de symboles. Un double-clic insère un symbole. Masque et broches sont déjà préparés. À l'insertion, KatieCAD demande repère (IND), fabricant (MAN), type (TYP), désignation (PER) et les noms des broches.

### Créer votre propre appareil

1. Dessinez le symbole avec des lignes, rectangles et autres et placez les **broches** dessus.
2. Placez un **masque d'appareil** à côté. Choisissez le genre : **appareil principal** (par exemple une bobine) ou **appareil auxiliaire** (par exemple un contact auxiliaire).
3. Sélectionnez **ensemble** symbole, broches et masque. La fenêtre de sélection doit aussi contenir entièrement le texte du masque.
4. Choisissez **Électrique › Créer un appareil depuis la sélection…**, cliquez sur le point de base et donnez un nom.
5. Insérez l'appareil avec **Insérer un bloc/appareil** (commande `I`) ou **Charger un bloc/un appareil depuis un fichier…**.

Les appareils ayant le **même repère (IND)** vont ensemble : L'appareil principal affiche dans REF les feuilles de tous les appareils auxiliaires, un appareil auxiliaire affiche l'appareil principal. Vous avez ainsi par exemple une bobine `K1` sur la feuille 3 et ses contacts `K1` sur les feuilles 5 et 6. Chaque appareil ne peut contenir qu'un seul masque. Pour les appareils à plusieurs contacts, vous créez chaque contact comme appareil auxiliaire distinct.

### Fils

- **Automatiques :** Si deux points de raccordement (broches, jonctions, bornes, renvois) se trouvent exactement sur une ligne horizontale ou verticale et que leurs directions concordent, le fil rouge se crée tout seul. Il disparaît quand vous retirez l'un des points.
- **À la main :** Choisissez l'outil **Fil** (`LEITUNG`) et cliquez successivement sur deux raccordements.
- **Interrompre un fil :** Si vous placez une broche, un appareil, une borne ou une jonction sur un fil existant, le fil est interrompu à cet endroit et raccordé.
- **Conducteur de protection :** Si un point d'un réseau de fils connectés est inscrit **PE** ou **PEN**, tous les fils automatiques de ce réseau sont dessinés : en tirets pour PE, en trait mixte pour PEN.
- Un double-clic sur une jonction modifie directions et point.

Si un fil ne se crée pas, vérifiez que les points de raccordement se trouvent exactement l'un sous l'autre ou l'un à côté de l'autre. Avec l'accrochage aux objets (F3) activé, vous visez avec précision.

### Renvois sur plusieurs feuilles

À l'extrémité d'un fil, placez un **renvoi** (genre *sortant* ou *entrant*, direction, texte par exemple `L1`) et, sur l'autre feuille, un renvoi avec le même texte. La cible (feuille/colonne/ligne) apparaît automatiquement.

- **Chaîne sur plusieurs feuilles :** Avec le même nom, une flèche sortante pointe vers la flèche entrante de la feuille suivante et une entrante vers la sortante de la feuille précédente. Ainsi `L1` va de la feuille 1 à la feuille 4 en passant par 2 et 3, sans que vous ayez à écrire `L1.1`, `L1.2` ….
- **Transfert / externe :** Les renvois qui restent volontairement sans vis-à-vis (par exemple une alimentation), vous les marquez dans la boîte de dialogue du renvoi avec *Transfert / externe*. Ils n'apparaissent pas dans le contrôle du projet.
- **Textes :** Désignation et cible ont des hauteurs réglables séparément et peuvent être déplacées avec la poignée jaune.

### Placer des bornes et des câbles

- **Bornes :** Placez les bornes côte à côte. **NUM** compte tout seul vers le haut la fois suivante. La barrette de bornes (IND) n'est à saisir que sur la première borne d'une rangée ; les bornes à sa droite la reprennent. Sous *Représentation*, vous choisissez un cercle ou un rectangle avec numéro. Des rectangles espacés de 5 mm forment une barrette de bornes à fleur.
- **Câbles :** Placez le câble avec deux clics (début, fin) en travers des fils verticaux. CAB est l'identifiant du câble (par exemple `W1`). L'extrémité peut être prolongée avec la poignée.

### Représentation unipolaire

Si vous dessinez le même appareil une fois en multipolaire (schéma développé) et une fois en unipolaire (par exemple schéma de distribution), cochez **Représentation unipolaire** dans la boîte de dialogue du symbole unipolaire. Un symbole ainsi marqué n'est pas compté dans les listes, le réseau, les renvois et le contrôle du projet. Donnez au symbole unipolaire le même repère (IND) qu'au multipolaire. Dans le champ **Nombre de pôles**, vous saisissez par exemple `3` ou `3+N` ; il apparaît au-dessus du repère.

Un appareil dessiné uniquement en unipolaire n'apparaît dans aucune liste, sauf si vous cochez dans la boîte de dialogue de documentation **Évaluer la représentation unipolaire**. Si vous dessinez le même appareil en multipolaire et en unipolaire, laissez cette case décochée, sinon il apparaîtrait deux fois.

### Miroir des contacts

Dans la boîte de dialogue de l'appareil, vous choisissez sous *Représentation* : liste de références, miroir des contacts à droite du symbole ou (pour les relais) en dessous. KatieCAD détermine les contacts à partir des parties auxiliaires de même repère. Il reconnaît contacts à fermeture, à ouverture et inverseurs d'après les désignations des broches (13/14, 21/22, 11/12/14 …). Vous déplacez le miroir des contacts avec la poignée jaune.

### Contrôler le projet

**Projet › Contrôler le projet…** examine toutes les feuilles à la recherche d'erreurs courantes : appareils principaux et câbles en double, parties auxiliaires sans appareil principal, bornes en double, renvois sans vis-à-vis, avec plus de deux occurrences ou le même type de flèche, et raccordements de bornes ouverts. Un double-clic sur un résultat saute à l'endroit concerné.

## 13. Créer des listes et la documentation

### Créer la documentation

**Projet › Créer / mettre à jour la documentation…** crée automatiquement des feuilles dans le projet à partir de vos schémas, en DIN A4 ou DIN A3 :

- **Page de garde** et **table des matières** (avant les feuilles de dessin).
- **Liste des appareils**, **plan de bornes** et **plan de câbles** (après).
- **Liste API :** La liste E/S de tous les modules API. Tout bloc ayant l'attribut `SPS` = `DI`, `DO`, `AI` ou `AO` compte comme module API (les symboles de « 10 PLC » l'ont).
- D'autres listes que vous activez dans la boîte de dialogue : **liste des connexions**, **nomenclature**, **liste des renvois**, **aperçu des potentiels**, **aperçu des connecteurs**, **liste d'étiquettes** et **aperçu des révisions**.

Dans la boîte de dialogue, vous choisissez les feuilles souhaitées, le modèle de cartouche, la police des documents (Arial par défaut, ISO par exemple au choix) et le format de feuille. Les feuilles de rapport sont recréées entièrement à chaque exécution. Les modifications que vous y faites à la main sont perdues. Vos propres feuilles de dessin restent inchangées. Les données du projet (installation, client, société …) se modifient uniquement sous **Projet › Propriétés du projet…** ; la boîte de dialogue les utilise pour la feuille de garde et les cartouches.

### D'où viennent les données ?

Les listes sont créées à partir des masques (IND, MAN, TYP, PER), des bornes, des câbles et des fils qui les relient. Les emplacements sont indiqués sous la forme feuille/colonne/ligne. Dans les listes, les colonnes s'appellent : *ID* (IND), *Fabricant* (MAN), *Désignation de type* (TYP) et *Puissance* (PER).

- **Fabricant (MAN) :** Apparaît dans la liste des appareils, le plan de bornes, le plan de câbles et la nomenclature. Dans la nomenclature, le champ MAN de l'appareil prime ; s'il manque, le fabricant du catalogue de pièces.
- **Catalogue de pièces** (**Projet › Catalogue de pièces…**) : Vous y associez à chaque TYP fabricant, référence de commande et description. *Reprendre les types du dessin* saisit toutes les valeurs TYP trouvées ; vous n'avez plus qu'à compléter les indications. La nomenclature les reprend automatiquement.
- **Lieu d'implantation :** La colonne *Lieu d'implantation* apparaît dans les listes d'appareils, de bornes et de câbles dès qu'au moins une feuille a un lieu d'implantation. Les mêmes repères à des lieux d'implantation différents comptent comme des appareils différents.
- **Fonction :** La colonne *Fonction* vient des textes de fonction.

### Numéroter automatiquement les appareils

**Projet › Numéroter les appareils automatiquement** (commande `AUTONUM`) attribue des repères aux appareils qui n'ont qu'un préfixe (`-K` ou `K?`) : `-K1`, `-K2` … Les numéros continuent après le plus élevé déjà attribué. Les numéros déjà attribués ne changent jamais. Vous choisissez si tout le projet ou seulement la feuille actuelle est numéroté.

### Le plan de bornes

- Chaque barrette de bornes (par lieu d'implantation) commence sur une feuille distincte. Les longues barrettes se poursuivent sur les feuilles suivantes.
- Les colonnes sont : barrette de bornes, lieu d'implantation, type, raccordement haut, borne (NUM), pont, raccordement bas et feuille/colonne/ligne.
- Les bornes de la même barrette que vous reliez directement en haut ou en bas comptent comme **pont**. La colonne *Pont* n'apparaît que s'il y a au moins un pont.
- Si une borne est reliée à une barre de potentiel (par exemple PE ou N), seul le nom du potentiel apparaît sous « Raccordement ».

### Exporter des listes

**Projet › Exporter les listes…** enregistre des listes en dehors de KatieCAD. Vous choisissez les listes souhaitées (le nombre entre parenthèses est le nombre de lignes) et, dans la fenêtre d'enregistrement, le format de fichier :

- **Excel** (`.xlsx`) : Une feuille de calcul par liste.
- **Tableur OpenDocument** (`.ods`) : Pour LibreOffice, une feuille par liste.
- **Texte OpenDocument** (`.odt`) : Un document texte avec titre et tableau par liste.
- **CSV :** Un fichier par liste, séparé par des points-virgules, UTF-8.

Vous n'avez besoin ni d'Excel ni d'une bibliothèque supplémentaire.

### Adapter les colonnes des listes

Copiez `report_templates/geraete.example.json` et renommez la copie en `geraete.json`, `klemmen.json`, `kabel.json` ou `inhalt.json`. Vous pouvez ensuite modifier les colonnes. Vous en saurez plus dans `report_templates/README.md`.

## 14. Planifier des bâtiments

Les outils de construction se trouvent dans le menu **Insertion** et dans la barre d'outils **Construction**. Ils fonctionnent dans le plan 2D et en partie aussi directement dans la vue 3D.

### Murs

1. Choisissez **Insertion › Mur (bâtiment)…**.
2. Indiquez l'**épaisseur du mur** et la **position de la ligne dessinée** (axe du mur, bord gauche ou droit) ainsi que la **hauteur du mur** (2500 mm par défaut).
3. Cliquez successivement sur les points d'angle. Vous pouvez aussi saisir des coordonnées ou longueur et angle.
4. Entrée ou clic droit termine le mur. Un clic sur le point de départ (ou la saisie de `S`) ferme un local.

Les murs se trouvent sur un niveau propre appelé « Wände » (murs). Un double-clic sur un mur ouvre ses propriétés : épaisseur, position de la ligne, hauteur et **hachures** (aucune, oblique à 45°, croisées ou pleines).

- **Joindre les murs :** Choisissez **Joindre les murs**, puis cliquez successivement sur deux murs. Ils sont joints à leurs extrémités les plus proches en un seul mur avec un angle d'onglet propre. Vous pouvez aussi sélectionner deux murs et choisir clic droit › *Joindre les murs*.
- **Fermer le mur :** Cliquez une seconde fois sur le même mur (ou clic droit › *Fermer le mur*).
- **Raccord en T :** Si un mur se termine contre un autre, il est prolongé ou raccourci jusqu'à son axe.
- Si des murs se touchent ou se chevauchent, ils forment automatiquement un contour commun.
- Avec **Échap**, vous abandonnez le mur commencé.

### Portes, fenêtres et ouvertures

- **Porte dans le mur / Fenêtre dans le mur :** Une fenêtre de propriétés apparaît d'abord, ses valeurs valent pour tous les clics suivants. Vous cliquez ensuite sur le mur. L'objet s'oriente selon la direction et l'épaisseur du mur, et une porte découpe l'ouverture dans le mur.
- **Modèles de porte :** Un vantail, double porte, double porte avec grand vantail, rideau roulant et porte coulissante.
- **Ouverture dans le mur :** Comme une fenêtre, mais sans vitrage.
- Portes et fenêtres peuvent être sélectionnées, déplacées, copiées, symétrisées, pivotées et supprimées comme tous les objets. Avec les poignées d'extrémité, vous modifiez la largeur.
- Un double-clic ouvre les propriétés : largeur, hauteur, pour les fenêtres la hauteur d'allège, pour les portes les cases *Charnière de l'autre côté* et *La porte s'ouvre vers l'autre côté du mur*.

### Locaux

Choisissez **Insertion › Local** et cliquez successivement sur les angles du local (aussi en L ou en U, de préférence avec l'accrochage aux objets sur les angles intérieurs des murs). Un clic sur le premier point ou Entrée ferme le local. Vous saisissez ensuite numéro et nom du local. KatieCAD calcule automatiquement la **surface en m²**. Seule l'inscription est visible. Un clic sur l'inscription affiche le cadre avec des poignées d'angle qui permettent de modifier la taille du local.

### Étages

Murs, portes, fenêtres, ouvertures, sol et plafond ont dans leur boîte de dialogue le champ **Étage** (0 = rez-de-chaussée). L'étage 1 commence sur la face supérieure du plafond au-dessus de l'étage 0, l'étage 2 sur le plafond au-dessus de l'étage 1, et ainsi de suite.

**Affichage › Étage…** ouvre une fenêtre : *Tous* affiche tous les étages. Avec *Étage n*, vous ne voyez que les éléments de cet étage, et les nouveaux éléments sont créés sur lui. Le plafond au-dessus de l'étage est masqué pour que vous voyiez l'intérieur. Avec **Ancrer**, vous transformez la sélection en barre à côté de la zone de dessin. Dans la présentation, le choix vaut pour la fenêtre de vue active.

### Sol, plafond, toit et escalier

- **Sol / plafond** (**Insertion › Sol / plafond…**) : Indiquez genre, épaisseur et hauteur, et cliquez sur les points d'angle comme pour un local.
- **Toit** (**Insertion › Toit…**) : Indiquez pente du toit, hauteur d'égout et étage. Avec *Toit pointu*, le toit monte jusqu'au faîte ; sinon vous indiquez une hauteur de toit. Cliquez ensuite sur les points d'angle du contour du toit. Un rectangle devient un toit à quatre pans. Avec les **arêtes de pignon** (numéros d'arêtes, par exemple « 2, 4 »), vous créez un toit à deux pans. Dans la vue 3D, le toit coupe les murs situés en dessous. Ne sont pas encore inclus : débord de toit, lucarnes et fenêtres de toit.
- **Escalier** (**Insertion › Escalier…**) : Choisissez le genre (droit, en L, en U ou hélicoïdal) et indiquez largeur de l'escalier, hauteur d'étage, nombre de contremarches, giron et construction. Cliquez ensuite sur le point de départ et la direction de la volée. En option : garde-corps, limons, ligne de coupe et trémie automatique dans le plafond.

Un double-clic sur sol, plafond, toit ou escalier modifie toutes les valeurs.

### Chemins de câbles

- **Chemin de câbles** (**Insertion › Chemin de câbles…**) : Indiquez largeur (en 3D aussi hauteur) et position de la ligne dessinée et cliquez successivement sur les points. Les chemins de câbles se trouvent sur le calque « CD ». En 2D, un chemin plat est créé, dans la vue 3D un corps.
- **Hachures du chemin de câbles :** Dans le dialogue du chemin, vous choisissez *Aucune*, *Oblique*, *Hachures croisées*, *Remplissage plein* ou *Semi-transparent*. Les hachures semi-transparentes remplissent le chemin très légèrement dans la couleur de son calque, en 2D, dans la vue 3D, dans la mise en page et dans le PDF. En 3D, seules ces hachures ont un effet. Pour les chemins 3D existants, activez-les ou désactivez-les par clic droit › *Chemin de câbles : hachures semi-transparentes*. Elles ne sont pas écrites en DXF ni en DWG.
- **Relier des chemins avec l'accrochage aux objets (2D et 3D) :** Si l'accrochage aux objets (F3) et le mode *Milieu* sont activés, le point s'accroche au milieu de l'extrémité d'un autre chemin dès que la souris est sur cette extrémité. Si le nouveau tronçon manque le milieu de peu, il reste droit et s'accroche à l'axe. Avec le mode *Perpendiculaire*, vous placez des dérivations droites sur l'axe. Si vous accrochez le début du tracé en cours, le cadre se ferme avec des angles alignés. Les autres objets proches de la souris sont prioritaires.
- **Joindre les chemins de câbles :** Cliquez successivement sur deux chemins. KatieCAD crée la pièce de liaison adaptée : raccord, coude ou pièce en T.
- **Chemin de câbles d'armoire :** Le même outil dans la barre *Armoire* dessine les angles et dérivations sans chevauchement, en 2D et dans la vue 3D. Aux angles, le chemin horizontal est continu et le vertical s'arrête à son bord.

## 15. Vue 3D et armoire électrique

La vue 3D montre votre dessin en fil de fer. Vous l'activez et la désactivez avec l'icône du cube, avec **3D › Vue 3D activée/désactivée** ou avec la commande `3D`. Votre dessin 2D repose à plat sur le plan de base. Les outils 2D comme arc, ellipse, spline, ajuster, scinder, décalage et les outils électriques sont verrouillés en 3D.

### Déplacer la vue

- **Faire glisser avec le bouton central de la souris :** Fait tourner la vue.
- **Faire glisser avec le bouton droit de la souris :** Déplace la vue.
- **Molette de la souris :** Zoome.
- **Double-clic avec le bouton central :** Affiche tout.
- **Cube de vues** (en haut à droite) : Un clic sur une face règle la vue standard (Dessus, Face, Gauche …). Le cube montre toujours l'orientation réelle de la vue (dans une vue de face exacte, seulement la face avant) ; les faces non visibles s'atteignent par le menu du clic droit ou les billes. La vue est alignée exactement sur cette direction. Un **clic droit** sur le cube ouvre un menu avec toutes les vues (Dessus, Dessous, Droite, Gauche, Avant, Arrière) et les quatre vues à 45° (isométriques) ; le choix saute exactement à cette vue. Chaque anneau porte une **bille** en haut, en bas, à gauche et à droite : un clic dessus mène exactement à la vue Dessus, Dessous, Gauche ou Droite ; les noms sont imprimés sur les faces.
- **Anneaux du cube de vues** : Les deux anneaux autour du cube font tourner la vue : faites glisser l'**anneau horizontal** pour tourner autour de l'axe vertical et l'**anneau vertical** pour incliner la vue ; l'anneau suit le pointeur. Un simple clic sur un anneau fait tourner par étapes (90° ou 45°).
- Les icônes en haut de la zone 3D activent et désactivent cube de vues, perspective et grille et règlent la vue isométrique.

### Créer des corps

Choisissez un corps (boîte, cylindre, cône, pyramide, sphère) dans la barre ou dans le menu **3D**. Cliquez d'abord sur la face sur laquelle le corps doit se tenir. Saisissez ensuite les dimensions dans la ligne de saisie et validez avec Entrée :

- Boîte : `longueur,largeur,hauteur` (par exemple `600,400,200`)
- Cylindre et cône : `rayon,hauteur`
- Pyramide : `coins,largeur,profondeur,hauteur`
- Sphère : `rayon`

Vous pouvez aussi dessiner une forme en 2D (rectangle, cercle, polyligne fermée), la sélectionner en 3D et faire glisser la flèche bleue Z vers le haut ou vers le bas. Un corps est alors créé (« tirer vers le haut »). Avec l'outil **Trou / perçage**, vous découpez des trous dans des corps.

Avec les outils de dessin normaux, vous dessinez en 3D directement sur des faces : Passez la souris sur un corps, la face sous le curseur est mise en évidence en bleu, et le premier clic dessine sur cette face.

### Modifier des corps

- **Manipulateur :** Si vous sélectionnez un corps, les flèches X (rouge), Y (verte) et Z (bleue) apparaissent. Faites glisser une flèche pour déplacer le corps sur cet axe. Pour une distance exacte, saisissez le nombre pendant que vous maintenez la flèche et validez avec Entrée.
- **Modifier la taille** (commande `3DMASS`, ou double-clic sur le corps) : Modifie largeur, profondeur, hauteur ou rayon.
- **Pivoter autour d'un axe…** (commande `3DROTATE`) et **Arrondir les arêtes…** (commande `3DFILLET`) se trouvent dans le menu **3D**.
- **Étirer, déplacer et copier** fonctionnent aussi en 3D. Déplacer et copier demandent point de base et point cible ; les deux s'accrochent avec l'accrochage aux objets aux coins, milieux d'arêtes et centres.
- **Bloc 3D :** Sélectionnez plusieurs corps et choisissez **3D › Créer un bloc 3D**. Le bloc est sélectionné et déplacé comme une unité. *Décomposer le bloc 3D* le sépare de nouveau.
- **Bloc 3D depuis le navigateur de blocs :** Un bloc composé uniquement de corps 3D est inséré comme bloc 3D. Dans la vue 3D, il s'aligne sur la face sous le pointeur. Les bornes, modules d'API et autres appareils sur rail se fixent d'eux-mêmes sur un rail DIN proche : centrés, à la verticale et juste à côté de l'appareil voisin. Cela fonctionne aussi en faisant glisser des blocs existants vers le rail avec la souris ou en collant des copies. Les appareils hauts, comme les réglettes interrupteurs-fusibles NH, se placent bord à bord avec l'appareil voisin. Désactivez l'accrochage aux objets (`F3`) pour les placer librement.
- **Fusionner les corps 3D :** Réunit au moins deux corps en un seul. Ensuite, les parties ne peuvent plus être modifiées séparément (Ctrl+Z les rétablit).
- **Cotation 3D :** Cliquez sur deux points (les coins du corps s'accrochent), puis sur la position de la ligne de cote.
- **Masquer les arêtes cachées :** Le bouton de la barre 3D montre les corps comme un modèle plein.

### Armoire électrique, plaque de montage et barre omnibus

Dans la barre *Armoire* et dans le menu **3D**, vous trouvez des composants prêts à l'emploi :

- **Armoire électrique** (commande `CABINET`) : Cliquez sur la face sur laquelle elle doit se tenir. Dans la boîte de dialogue, vous choisissez une taille standard ou des dimensions libres et décidez si plaque de montage, paroi arrière, porte (avec poignée à gauche ou à droite), parois latérales et socle en font partie. La face avant est orientée vers l'avant. Avec un double-clic, vous modifiez l'armoire plus tard.
- **Plaque de montage** (commande `MOUNTINGPLATE`) : Une plaque sans armoire. Taille dans la liste ou libre. Avec un double clic dans la vue 3D, vous la rouvrez plus tard et modifiez taille, épaisseur et position. Le bord gauche, le bord inférieur et la face arrière restent en place, les trous de fixation passent aux nouveaux angles, vos propres perçages sont conservés.
- **Barre omnibus** (commande `BUSBAR`) : Un jeu de une à cinq barres plates en cuivre (L1, L2, L3, N, PE) avec profil, entraxe des pôles et tracé réglables.
- **Rail DIN** (commande `DINRAIL`) : Cliquez sur le chemin de câbles supérieur et sur l'inférieur, et KatieCAD place le rail DIN centré entre eux.

Vous placez plaque de montage et barre omnibus en deux étapes : D'abord vous cliquez sur la position (le point d'insertion s'accroche avec l'accrochage aux objets), puis une seconde fenêtre demande profondeur et hauteur par rapport au point cliqué.

### 3D dans la présentation

Dans la présentation, cliquez sur une fenêtre de vue et activez-y la vue 3D. La fenêtre de vue montre le modèle en fil de fer et est imprimée à l'échelle. Activez la fenêtre de vue par un double-clic, puis faites-la tourner avec le bouton central de la souris. Avec clic droit › *Vue 3D dans cette fenêtre de vue*, vous choisissez une vue standard et activez **Masquer les arêtes cachées** et **Masquer les portes d'armoire** pour cette fenêtre de vue. Vous montrez ainsi la même armoire avec et sans porte sans la dessiner deux fois. Chaque fenêtre de vue a en outre son propre champ **Étage**.

Si vous cotez dans la présentation des points à l'intérieur d'une fenêtre de vue, la cote affiche la valeur du modèle (et non la mesure sur le papier). La valeur n'est la longueur réelle que si la vue est alignée exactement sur un axe. En tournant, la vue s'accroche donc exactement à une direction standard jusqu'à 4° d'écart.

## 16. Touches, actions de la souris et commandes

Sur Mac, utilisez **Cmd** au lieu de **Ctrl**. La touche **F1** (**Aide › Raccourcis clavier et commandes**) ouvre une liste complète avec recherche de toutes les touches, actions de la souris et commandes.

### Touches

| Touche | Fonction |
|---|---|
| Ctrl+S | Enregistrer |
| Ctrl+Maj+S | Enregistrer sous |
| Ctrl+P | Imprimer |
| Ctrl+Z / Ctrl+Y | Annuler / Rétablir |
| Ctrl+C / Ctrl+X / Ctrl+V | Copier / Couper / Coller |
| Ctrl+Maj+C | Copier avec point de base |
| Ctrl+D | Dupliquer (avec décalage) |
| Ctrl+A | Tout sélectionner |
| Ctrl+F | Rechercher et remplacer |
| Ctrl+B | Insérer un bloc/appareil |
| Ctrl+1 | Propriétés |
| Suppr | Supprimer la sélection |
| Échap | Annuler / désélectionner |
| F1 | Raccourcis clavier et commandes |
| F2 | Propriétés de la feuille |
| F3 | Accrochage aux objets activé/désactivé |
| F4 | Afficher/masquer la barre latérale |
| F7 | Afficher la grille activé/désactivé |
| F8 | Ortho activé/désactivé |
| F9 | Accrochage à la grille activé/désactivé |
| F11 | Plein écran activé/désactivé |
| G | Tout afficher (zoom étendu) |

### Souris

| Action | Effet |
|---|---|
| Clic gauche | Sélectionner ou fixer un point |
| Glisser avec le gauche | Fenêtre de sélection (gauche→droite : entièrement à l'intérieur, droite→gauche : en contact) |
| Double-clic gauche | Propriétés de l'objet |
| Molette de la souris | Zoom |
| Glisser avec le bouton droit ou central | Déplacer la vue |
| Clic droit | Menu contextuel ; pendant le dessin : terminer l'outil |
| Double-clic central ou droit | Tout afficher |

### Commandes importantes pour la ligne de saisie

| Commande | Fonction |
|---|---|
| `L`, `CIRCLE`, `REC`, `T` | Ligne, cercle, rectangle, texte |
| `M`, `CO`, `RO`, `SC`, `MI` | Déplacer, copier, pivoter, échelle, symétrie |
| `AR`, `STR`, `TR`, `BR` | Réseau, étirer, ajuster, scinder |
| `O`, `F`, `CHAMFER`, `LENGTHEN` | Décalage, arrondir, chanfrein, modifier la longueur |
| `MEASURE`, `DI` | Mesurer une distance |
| `FIND`, `QSELECT`, `MA` | Rechercher et remplacer, sélection rapide, reproduire les propriétés |
| `B`, `I`, `X` | Créer, insérer, décomposer un bloc |
| `ATTDEF`, `ATTEDIT` | Définir, modifier un attribut |
| `XREF` | Références externes |
| `ZG`, `G` | Tout afficher |
| `U` | Annuler |
| `WALL`, `DOOR`, `WINDOW`, `ROOM` | Outils de construction |
| `PIN`, `MASKE`, `KLEMME`, `KABEL`, `QV`, `LEITUNG` | Outils électriques |
| `3D`, `CABINET`, `BOX` | Vue 3D, armoire électrique, boîte |

## 17. Résoudre des problèmes et questions fréquentes

### Dessiner et modifier

- **Un point ne tombe pas exactement :** Activez l'accrochage aux objets (F3). Vous pouvez aussi saisir les coordonnées dans la ligne de saisie.
- **Un objet ne peut pas être sélectionné :** Vérifiez si son calque est masqué et si l'outil *Sélection* est actif.
- **J'ai fait une erreur :** Appuyez sur Ctrl+Z. Dans un projet, annuler vaut pour chaque feuille séparément.

### Électrique

- **« Créer un appareil depuis la sélection » indique que le masque manque :** Le masque doit aussi être sélectionné. Tracez la fenêtre de gauche à droite assez grande pour que le texte du masque soit entièrement à l'intérieur. Si le masque fait déjà partie d'un bloc inséré, décomposez d'abord le bloc (commande `X`).
- **Un fil ne se crée pas :** Les points de raccordement doivent se trouver exactement l'un sous l'autre ou l'un à côté de l'autre et leurs directions doivent concorder.
- **Les listes affichent « → L1 » ou similaire :** Le trajet de courant se termine à un renvoi sans vis-à-vis clair ou à un potentiel comme L1. C'est voulu.
- **Des bornes apparaissent sans barrette de bornes :** Saisissez IND sur la première borne de la rangée. Les bornes à sa droite la reprennent.

### Enregistrer et fichiers

- **Les feuilles de dessin sont enregistrées automatiquement au changement de feuille.** Avec Ctrl+S, vous pouvez enregistrer le projet à tout moment.
- **Un fichier est endommagé ou mal enregistré :** Cherchez à côté du fichier la sauvegarde `<nom du fichier>.bak`.
- **Anciens fichiers :** Les fichiers dans l'ancien format (`.cadjson`, `.katieblock`, `.katieprj`) peuvent toujours être ouverts et modifiés. À l'enregistrement, ils sont écrits dans le nouveau format ; l'ancien fichier reste comme `.bak`.

### Affichage

- **Tout est trop petit (écran 4K) :** Sous **Paramètres › Taille de l'interface**, choisissez 150 % ou 200 % et redémarrez.
- **Sur Mac, l'affichage est incorrect :** Décochez **Paramètres › Affichage net (Retina)** et redémarrez.
- **La fenêtre pose problème (taille, position, plein écran) :** Par défaut, KatieCAD dessine son propre cadre de fenêtre. Décochez **Paramètres › Cadre de fenêtre propre à KatieCAD** et redémarrez ; KatieCAD utilise alors le cadre normal de votre système. Recochez pour revenir à tout moment.
- **La vue 3D saccade ou affiche des erreurs :** KatieCAD dessine la 3D avec la carte graphique. En cas d'erreur, il passe de lui-même à un affichage classique. Vous pouvez aussi désactiver le dessin par la carte graphique en démarrant KatieCAD avec la variable d'environnement `KATIECAD_GPU3D=0`.
- **Sous Linux, la barre de menus a un autre aspect :** KatieCAD la dessine lui-même. Si vous souhaitez les menus standard de Tk, démarrez avec `KATIECAD_NATIVE_MENU=1`.
- **Le plein écran ne peut pas être quitté :** Appuyez sur F11 ou choisissez **Affichage › Plein écran**.

### Aide en cas d'erreurs

- **Aide › À propos › Journal** ouvre le fichier journal `katiecad-log.txt` dans l'éditeur par défaut. Il aide pour les messages d'erreur. Le fichier de la session précédente est conservé sous `katiecad-log.txt.old`.
- Signalez les erreurs sur GitHub (`Merecete/KatieCAD`) et joignez le fichier journal.
