# Outils

Ce dossier ne fait pas partie du site : Netlify ne publie pas les dossiers dont le nom
commence par un point. Il sert à régénérer les schémas de la page et la version PDF du
texte, qui doit toujours avoir le même contenu que le site.

Prérequis : Python 3 avec numpy et Pillow, Node avec Playwright et Chromium, `pdftoppm`
(poppler).

## Schémas

Les schémas sont des SVG fixes, écrits dans `index.html` par `schemas.py`. Chaque schéma
est une fonction `fig_…` ; la liste `PLACES`, en bas du fichier, indique après quel
paragraphe il s'insère. Leurs styles sont dans `style.css`, entre les repères
« Schémas » et « Fin des schémas ».

    python3 .outils/schemas.py        # réécrit les <figure class="fig"> de index.html
    node .outils/check.js             # contrôle chaque schéma et le capture (mobile et ordinateur)
    node .outils/flow.js portee       # capture une partie entière sur mobile, par son identifiant
    node .outils/measure.js '[["t-b","Un libellé"]]'    # largeur réelle d'un libellé, en unités du dessin

`check.js` signale un texte hors cadre, deux textes qui se chevauchent ou un texte posé
sur un trait. Les captures vont dans `.outils/captures/` : il faut les regarder, le
contrôle ne juge pas la lisibilité.

Conventions : dessin sur 340 unités de large ; le vert et le rouge sont toujours doublés
d'un autre signe (croix, trait plein ou pointillé, position, libellé), parce qu'ils se
distinguent mal pour une partie des lecteurs ; les pointillés désignent ce qui n'est pas
réel, pas pris en compte ou en train de s'effacer ; pas de phrase dans le dessin ni de
légende dessous, le texte voisin explique le schéma (la description complète est dans
`aria-label`) ; libellés en romain, l'italique se lit mal à cette taille.

## PDF

    python3 .outils/pdf/tune.py       # met en page et écrit L-intelligence-et-le-mal.pdf à côté du dépôt

`build.py` fabrique une version imprimable de la page (même texte, mêmes schémas, corps en 16 pt) et `pdf.js` en tire le PDF. Un schéma ne se
coupe pas entre deux pages : quand il ne tient pas en bas d'une page, il laisse un
blanc. `tune.py` compare donc plusieurs mises en page et garde celle qui laisse le moins
de blanc. Il peut réduire un peu un schéma, ou le placer un paragraphe plus haut ou plus
bas, mais seulement aux endroits listés dans `PLACES_ADMISES`, là où le texte voisin
parle encore de ce que montre le schéma. Cette liste est à revoir quand un schéma est
ajouté ou que le texte autour d'un schéma change.

À relancer après chaque modification du texte ou des schémas, puis feuilleter le PDF.
