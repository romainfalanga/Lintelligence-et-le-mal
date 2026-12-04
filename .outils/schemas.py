# Génère les schémas fixes (SVG) et les insère dans index.html.
import math, os, random, re, sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')

def n(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)

def T(x, y, s, cls='', a='start'):
    anch = {'start': '', 'middle': ' text-anchor="middle"', 'end': ' text-anchor="end"'}[a]
    c = f' class="{cls}"' if cls else ''
    return f'<text x="{n(x)}" y="{n(y)}"{c}{anch}>{s}</text>'

def C(x, y, r, cls):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" class="{cls}"/>'

def L(x1, y1, x2, y2, cls='ln'):
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" class="{cls}"/>'

def P(d, cls='ln'):
    return f'<path d="{d}" class="{cls}"/>'

def arrow(x, y, ang, size=7.5, cls='f-ink'):
    """Pointe de flèche dont le sommet est en (x, y), orientée selon ang (0 = droite, 90 = bas)."""
    a = math.radians(ang); w = size * 0.42
    bx, by = x - size * math.cos(a), y - size * math.sin(a)
    p1 = (bx - w * math.sin(a), by + w * math.cos(a))
    p2 = (bx + w * math.sin(a), by - w * math.cos(a))
    return f'<polygon points="{n(x)},{n(y)} {n(p1[0])},{n(p1[1])} {n(p2[0])},{n(p2[1])}" class="{cls}"/>'

def bad(x, y, r, extra=''):
    """Variable ou idée fausse : disque rouge barré d'une croix (la couleur n'est jamais seule)."""
    k = r * 0.42
    return (f'<g{extra}>{C(x, y, r, "f-mal halo")}'
            f'<path d="M{n(x-k)} {n(y-k)}L{n(x+k)} {n(y+k)}M{n(x+k)} {n(y-k)}L{n(x-k)} {n(y+k)}" class="cross"/></g>')

def figure(fid, H, label, parts, caption=None):   # caption : plus affichée, le texte explique déjà le schéma
    svg = '\n        '.join(parts)
    return (f'    <figure class="fig" id="{fid}">\n'
            f'      <svg viewBox="0 0 340 {H}" role="img" aria-label="{label}">\n'
            f'        {svg}\n'
            f'      </svg>\n'
            f'    </figure>\n')

# ───────────────────────── 1. Les deux éléments ─────────────────────────
def fig_variables():
    ys = [60, 92, 124, 156]
    def pyr(c):
        return [[c - 45 + 30 * i for i in range(4)], [c - 30 + 30 * i for i in range(3)], [c - 15, c + 15], [c]]
    parts = []
    # à gauche : une variable fausse, des liens bien faits ; à droite : des variables justes, des liens mal faits
    for c, fausses, bien_relie in ((120, {3}, True), (266, set(), False)):
        xs = pyr(c)
        # une idée est fausse dès qu'elle part d'une variable fausse ou d'un lien mal fait
        faux = {(0, i) for i in fausses}
        for r in range(1, 4):
            for i in range(len(xs[r])):
                if not bien_relie or (r - 1, i) in faux or (r - 1, i + 1) in faux:
                    faux.add((r, i))
        for r in range(1, 4):
            for i, x in enumerate(xs[r]):
                for pi in (i, i + 1):
                    parts.append(L(xs[r - 1][pi], ys[r - 1], x, ys[r], 'ln ln-bien' if bien_relie else 'ln ln-mal w2'))
        for r in range(4):
            for i, x in enumerate(xs[r]):
                rad = 6.5 if r == 0 else 5.5
                parts.append(bad(x, ys[r], rad) if (r, i) in faux else C(x, ys[r], rad, 'f-bien halo'))
    yl = 207
    parts += [
        T(120, 16, 'Une variable fausse,', 't-b', 'middle'), T(120, 31, 'bien reliée', 't-b', 'middle'),
        T(266, 16, 'Variables justes,', 't-b', 'middle'), T(266, 31, 'mal reliées', 't-b', 'middle'),
        T(58, 64, 'variables', 't-s', 'end'), T(58, 112, 'idées', 't-s', 'end'),
        T(120, 181, 'conclusion fausse', a='middle'), T(266, 181, 'conclusion fausse', a='middle'),
        # légende
        C(40, yl, 5, 'f-bien'), T(50, yl + 4, 'juste', 't-s'),
        bad(98, yl, 5), T(108, yl + 4, 'faux', 't-s'),
        L(148, yl, 168, yl, 'ln ln-bien'), T(175, yl + 4, 'bien relié', 't-s'),
        L(244, yl, 264, yl, 'ln ln-mal w2'), T(271, yl + 4, 'mal relié', 't-s'),
    ]
    return figure('fig-variables', 218,
        "Deux cas. À gauche, quatre variables dont une fausse, reliées par des liens bien faits, en vert. Toutes "
        "les idées qui dépendent de la variable fausse sont fausses, en rouge, jusqu'à la conclusion. À droite, "
        "quatre variables justes, en vert, reliées par des liens mal faits, en rouge. Toutes les idées sont "
        "fausses, jusqu'à la conclusion.",
        parts,
        "Relier des variables donne des idées nouvelles, qui peuvent être reliées à leur tour. Le vert indique "
        "ce qui est juste, le rouge ce qui est faux. À gauche, les liens sont bien faits, mais une seule "
        "variable fausse suffit à fausser toutes les idées qui en dépendent, jusqu'à la conclusion. À droite, "
        "les variables sont justes, mais elles sont mal reliées, et toutes les idées qui en sortent sont "
        "fausses.")

# ───────────────────────── 3. Vue étroite, vue large ─────────────────────────
def half_points():
    """Semis de points dans un demi-disque, identique pour les deux cercles (tirage reproductible)."""
    for seed in range(1, 20000):
        rnd = random.Random(seed); pts = []; tries = 0
        while len(pts) < 18 and tries < 4000:
            tries += 1
            x, y = rnd.uniform(-58, 58), rnd.uniform(7, 58)
            d = math.hypot(x, y)
            if d > 58 or d < 10: continue
            if all(math.hypot(x - a, y - b) >= 11 for a, b in pts): pts.append((x, y))
        if len(pts) < 18: continue
        inner = sum(1 for p in pts if math.hypot(*p) < 21)
        outer = sum(1 for p in pts if math.hypot(*p) > 52)
        edge = min(min(abs(math.hypot(*p) - 21), abs(math.hypot(*p) - 52)) for p in pts)
        if inner in (2, 3) and outer in (2, 3) and edge > 3.4:
            return pts
    raise SystemExit('pas de semis de points satisfaisant')

def fig_portee():
    pts = half_points(); cy = 92
    parts = [L(6, cy, 334, cy, 'ln ln-soft')]
    for cx, r in ((74, 21), (266, 52)):
        parts.append(P(f'M{cx-r} {cy} A{r} {r} 0 0 1 {cx+r} {cy} Z', 'tint-bien'))
        parts.append(P(f'M{cx-r} {cy} A{r} {r} 0 0 0 {cx+r} {cy} Z', 'tint-mal'))
        parts.append(P(f'M{cx-r} {cy} A{r} {r} 0 0 1 {cx+r} {cy}', 'ln ln-bien'))
        parts.append(P(f'M{cx-r} {cy} A{r} {r} 0 0 0 {cx+r} {cy}', 'ln ln-mal'))
        for dx, dy in pts:
            inside = math.hypot(dx, dy) < r
            parts.append(C(cx + dx, cy - dy, 3 if inside else 2.6, 'f-bien' if inside else 'ln ln-soft off'))
            parts.append(C(cx + dx, cy + dy, 3 if inside else 2.6, 'f-mal' if inside else 'ln ln-soft off'))
        parts.append(C(cx, cy, 4.2, 'f-ink halo'))
    parts += [
        T(170, 85, 'peut aider', a='middle'), T(170, 107, 'peut nuire', a='middle'),
        T(74, 184, 'Vue étroite', 't-b', 'middle'), T(266, 184, 'Vue large', 't-b', 'middle'),
    ]
    return figure('fig-portee', 194,
        "Deux cercles représentent ce qu'une personne comprend. Dans le petit cercle, peu de points, autant "
        "au-dessus de la ligne, où ils servent à aider, qu'en dessous, où ils servent à nuire. Dans le grand "
        "cercle, beaucoup plus de points, toujours en nombre égal des deux côtés.",
        parts,
        "Chaque point est une chose à comprendre. Ce que la personne comprend se trouve à l'intérieur du "
        "cercle, et peut lui servir à aider (en haut) comme à nuire (en bas). Plus elle voit large, plus les "
        "deux capacités grandissent, autant l'une que l'autre.")

# ───────────────────────── 8. La bifurcation de l'enfance ─────────────────────────
def fig_enfance():
    x = 255
    parts = [
        L(x, 30, x, 172, 'ln ln-bien w2'), arrow(x, 181, 90, 8.5, 'f-bien'),
        P(f'M{x} 104 C {x} 152 85 118 85 172', 'ln ln-mal w2'), arrow(85, 181, 90, 8.5, 'f-mal'),
        C(x, 26, 7, 'f-bien halo'), C(x, 84, 5, 'f-panel ln'),
        T(240, 24, "L'enfant", 't-b', 'end'), T(240, 38, "s'attend à un monde juste", 't-s', 'end'),
        T(240, 82, 'Il constate que le monde', 't-s', 'end'), T(240, 96, "n'est pas juste.", 't-s', 'end'),
        T(85, 204, 'Intelligence autocentrée', 't-b t-mal', 'middle'),
        T(85, 220, "penser d'abord à soi", 't-s', 'middle'), T(85, 234, 'paraît le plus logique', 't-s', 'middle'),
        T(x, 204, 'Intelligence harmonieuse', 't-b t-bien', 'middle'),
        T(x, 220, 'ne pas baisser les bras,', 't-s', 'middle'), T(x, 234, 'agir pour un monde juste', 't-s', 'middle'),
    ]
    return figure('fig-enfance', 244,
        "Un enfant s'attend à un monde juste. Lorsqu'il constate que le monde n'est pas juste, "
        "deux trajectoires se séparent. L'une continue tout droit vers l'intelligence harmonieuse, "
        "l'autre s'en écarte vers l'intelligence autocentrée.",
        parts,
        "Selon moi, un enfant part d'une intelligence harmonieuse. La trajectoire s'en écarte lorsqu'il décide "
        "de penser d'abord à lui pour se protéger.")

# ───────────────────────── 9. D'un désir à l'autre ─────────────────────────
def fig_chaine():
    x = 124; ys = [24, 75, 126, 177, 228]
    noms = ['Le football', 'La tactique', "Un jeu vidéo d'entraîneur", 'Les jeux de stratégie', 'Les échecs']
    liens = ['nécessaire pour progresser', "le placement, l'anticipation",
             "le plan que l'on voit réussir", 'la réflexion, sans hasard']
    rad = [7.5, 5.5, 5.5, 5.5, 7.5]
    parts = [P(f'M{x-9} 31 C 22 58 22 194 {x-9} 221', 'ln ln-soft dash')]
    for i in range(4):
        parts.append(L(x, ys[i], x, ys[i + 1] - rad[i + 1] - 9, 'ln'))
        parts.append(arrow(x, ys[i + 1] - rad[i + 1] - 3, 90, 7.5, 'f-ink'))
    for i, y in enumerate(ys):
        parts.append(C(x, y, rad[i], 'f-ink halo'))
        parts.append(T(x + 17, y + 4.5, noms[i], 't-b'))
    for i, t in enumerate(liens):
        parts.append(T(x + 17, ys[i] + 30, t, 't-s'))
    parts += [T(80, 123, 'aucun lien', 't-s', 'middle'), T(80, 137, 'direct', 't-s', 'middle')]
    return figure('fig-chaine', 248,
        "Une chaîne de cinq étapes mène du football aux échecs, en passant par la tactique, un jeu vidéo "
        "d'entraîneur et les jeux de stratégie. Entre deux étapes figure ce qu'elles ont en commun. Aucun lien "
        "direct ne relie le football aux échecs.",
        parts,
        "Au départ, rien ne relie le football aux échecs. Chaque étape a pourtant un schéma en commun avec la "
        "suivante, indiqué entre les deux, et c'est lui qui fait aimer l'étape suivante.")

# ───────────────────────── 10. Le champ des possibles ─────────────────────────
def fig_champ():
    def cible(x, y):
        return C(x, y, 7, 'f-panel ln') + C(x, y, 2.6, 'f-ink')
    dy = 128
    pleins = [(70, 70), (86, 84), (92, 62), (108, 76)]
    futur = (146, 66)                      # déjà relié aujourd'hui, devient un désir ensuite
    creux = [(136, 92), (52, 88), (60, 58), (112, 100)]
    etapes = [(146, 66 + dy), (186, 208), (228, 196)]
    creux_b = [(206, 224), (250, 220), (214, 176), (170, 180)]
    parts = [
        T(14, 18, "Aujourd'hui", 't-b'),
        '<ellipse cx="96" cy="76" rx="74" ry="38" class="tint-ink"/>',
        '<ellipse cx="96" cy="76" rx="74" ry="38" class="ln ln-soft dash"/>',
    ]
    parts += [C(x, y, 4, 'f-panel ln') for x, y in creux + [futur]]
    parts += [C(x, y, 4.6, 'f-ink') for x, y in pleins]
    parts += [
        cible(284, 72),
        T(326, 52, "ce qu'elle voudrait aimer", a='end'),
        T(326, 96, 'hors de portée', 't-s', 'end'),
        T(96, 130, 'champ des possibles', 't-s', 'middle'),
        T(14, 154, 'Quelques étapes plus tard', 't-b'),
        f'<ellipse cx="172" cy="{76 + dy}" rx="142" ry="40" class="tint-ink"/>',
        f'<ellipse cx="172" cy="{76 + dy}" rx="142" ry="40" class="ln ln-soft dash"/>',
        P(f'M108 {76 + dy} L146 {66 + dy} L186 208 L228 196', 'ln'),
        L(228, 196, 277, 199.5, 'ln dash'),
    ]
    parts += [C(x, y + dy, 4, 'f-panel ln') for x, y in creux] + [C(x, y, 4, 'f-panel ln') for x, y in creux_b]
    parts += [C(x, y + dy, 4.6, 'f-ink') for x, y in pleins] + [C(x, y, 4.6, 'f-ink') for x, y in etapes]
    parts += [
        cible(284, 72 + dy),
        T(326, 160, 'à sa portée', 't-s', 'end'),
        C(20, 262, 4.6, 'f-ink'), T(30, 266, 'désir actuel', 't-s'),
        C(118, 262, 4, 'f-panel ln'), T(128, 266, 'déjà relié, pas encore découvert', 't-s'),
    ]
    return figure('fig-champ', 276,
        "En haut, aujourd'hui : autour des désirs actuels, le champ des possibles contient ce à quoi la "
        "personne est déjà reliée sans l'avoir découvert. Ce qu'elle voudrait aimer se trouve en dehors, hors "
        "de portée. En bas, quelques étapes plus tard : de nouveaux désirs ont étendu le champ, qui contient "
        "maintenant ce qu'elle voudrait aimer.",
        parts,
        "Le champ des possibles dépend des désirs actuels. Il contient ce à quoi la personne est déjà reliée, "
        "sans l'avoir encore découvert. Chaque nouveau désir le fait évoluer et, étape par étape, il peut "
        "finir par contenir ce qu'elle voudrait aimer.")

# ───────────────────────── 11. Un désir tient par ses liens ─────────────────────────
def fig_liens():
    xs, xd = 46, 128                          # les autres désirs à gauche, le désir qui en dépend à droite
    ys = [50, 102, 154, 206]
    etats = [  # (nombre de désirs encore reliés, ce qu'il en reste, état du désir, remplissage)
        (3, 'relié à trois désirs', 'il est intense', 'f-ink halo'),
        (2, 'relié à deux désirs', 'il est moins intense', 'f-ink op-2 ln ln-soft'),
        (1, 'relié à un seul désir', 'il est faible', 'f-ink op-3 ln ln-soft'),
        (0, 'relié à aucun désir', 'il disparaît', 'f-blanc ln ln-soft dash-s'),
    ]
    parts = [T(xs, 16, "d'autres désirs", 't-s', 'middle'), T(xd, 16, 'ce désir', 't-b', 'middle')]
    for i, (reste, t1, t2, cls) in enumerate(etats):
        y = ys[i]
        srcs = [y - 17, y, y + 17]
        for k, oy in enumerate(srcs):
            vivant = k < reste
            d = math.hypot(xd - xs, y - oy); k2 = (d - 8) / d
            parts.append(L(xs, oy, xs + (xd - xs) * k2, oy + (y - oy) * k2, 'ln' if vivant else 'ln ln-soft dash-s off'))
        for k, oy in enumerate(srcs):
            parts.append(C(xs, oy, 4.5, 'f-ink halo' if k < reste else 'f-panel ln ln-soft dash-s'))
        parts.append(C(xd, y, 8, cls))
        parts += [T(xd + 24, y - 3, t1), T(xd + 24, y + 12, t2, 't-b')]
        if i < 3:
            parts += [L(xd, y + 14, xd, ys[i + 1] - 19, 'ln ln-soft'), arrow(xd, ys[i + 1] - 13, 90, 6.5, 'f-soft')]
    return figure('fig-liens', 234,
        "Quatre étapes, de haut en bas. Un désir relié à trois autres désirs est intense. Lorsqu'il n'est plus "
        "relié qu'à deux, puis à un seul, il s'affaiblit. Lorsque plus aucun désir n'est relié à lui, il "
        "disparaît.",
        parts,
        "Selon moi, un désir existe parce qu'il est relié à d'autres désirs. À mesure que ceux-ci s'estompent, "
        "il perd de son intensité. Lorsqu'il n'en reste aucun, plus aucun chemin émotionnel ne mène à lui, et "
        "il disparaît à son tour.")

# ───────────────────────── Insertion dans la page ─────────────────────────
PLACES = [  # (repère de fin de paragraphe, figure)
    ("mais elle n'en tire pas d'idées justes.", fig_variables),
    ("nuire aux autres ou à son environnement.", fig_portee),
    ("ce sont ceux qui ne baissent pas les bras qui gardent une intelligence harmonieuse.", fig_enfance),
    ("devenue capable d'aimer une activité à laquelle rien ne la reliait au départ.", fig_chaine),
    ("des éléments qui lui plaisent et qu'elle a envie de l'essayer.", fig_champ),
    ("et il finit par disparaître à son tour.", fig_liens),
]

def main():
    s = open(SRC, encoding='utf-8').read()
    s = re.sub(r'\n[ \t]*<figure class="fig".*?</figure>\n', '\n', s, flags=re.S)
    s = re.sub(r'(</p>\n)\n+(\n    <p>|\n    <h3|\n  </section>)', r'\1\2', s)
    for marker, fn in PLACES:
        pat = re.compile(r'\s+'.join(map(re.escape, marker.split())) + r'\s*</p>\n')
        ms = list(pat.finditer(s))
        assert len(ms) == 1, (len(ms), marker)
        e = ms[0].end()
        s = s[:e] + '\n' + fn() + s[e:]
    open(SRC, 'w', encoding='utf-8').write(s)
    print('figures insérées :', s.count('<figure class="fig"'))

if __name__ == '__main__':
    main()
