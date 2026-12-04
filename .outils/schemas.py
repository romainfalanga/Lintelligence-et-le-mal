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

def figure(fid, H, label, parts, caption):
    svg = '\n        '.join(parts)
    return (f'    <figure class="fig" id="{fid}">\n'
            f'      <svg viewBox="0 0 340 {H}" role="img" aria-label="{label}">\n'
            f'        {svg}\n'
            f'      </svg>\n'
            f'      <figcaption>{caption}</figcaption>\n'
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

# ───────────────────── 2. Intelligence innée, intelligence acquise ─────────────────────
def fig_innee():
    x0, yb = 112, 128
    parts = [
        L(x0, 207, x0, 16, 'ln ln-soft'), arrow(x0, 10, -90, 7, 'f-soft'),
        L(x0, 207, 328, 207, 'ln ln-soft'), arrow(334, 207, 0, 7, 'f-soft'),
        T(104, 22, 'intelligence', 't-ax', 'end'), T(104, 35, 'acquise', 't-ax', 'end'),
        T(330, 223, 'temps', 't-ax', 'end'),
        L(x0, yb, 330, yb, 'ln ln-soft dots'),
        T(104, 125, 'intelligence', a='end'), T(104, 139, 'innée', a='end'),
        P(f'M{x0} {yb} C 190 130 262 148 326 178', 'ln ln-mal w2 dash'),
        P(f'M{x0} {yb} C 180 106 256 80 326 44', 'ln ln-bien w2'),
        P('M196.5 99.3 C 215 92.7 235 88 262 88 L 326 88', 'ln w2'),
        C(326, 44, 3.5, 'f-bien'), C(326, 88, 3.5, 'f-ink'), C(326, 178, 3.5, 'f-mal'),
        C(x0, yb, 4, 'f-ink halo'),
        T(326, 15, 'Elle vérifie ses informations', a='end'),
        T(326, 29, 'et améliore ses schémas de pensée', a='end'),
        T(326, 105, 'Elle se repose', a='end'), T(326, 118, 'sur ses acquis', a='end'),
        T(326, 195, "Elle part d'informations fausses", a='end'),
    ]
    return figure('fig-innee-acquise', 229,
        "Trois personnes partent du même niveau d'intelligence innée. L'intelligence acquise de la première "
        "ne cesse de grandir. Celle de la deuxième grandit de la même façon, puis cesse de grandir. Celle de "
        "la troisième passe en dessous de son intelligence innée.",
        parts,
        "Trois personnes partent de la même intelligence innée. Selon ce qu'elles en font, leur intelligence "
        "acquise continue de grandir, cesse de grandir ou passe en dessous de leur intelligence innée.")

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

# ───────────────────────── 4. Croire bien faire ─────────────────────────
def fig_croire():
    y = 76
    ang_up = math.degrees(math.atan2(30 - y, 282 - 150)); ang_dn = math.degrees(math.atan2(122 - y, 282 - 150))
    parts = [
        L(38, y, 150, y, 'ln'),
        L(150, y, 276, 32.1, 'ln ln-bien w2 dash'), arrow(282, 30, ang_up, 8, 'f-bien'),
        L(150, y, 276, 119.9, 'ln ln-mal w2'), arrow(282, 122, ang_dn, 8, 'f-mal'),
        bad(30, y, 8), C(150, y, 5, 'f-ink halo'),
        T(94, 66, 'raisonnement correct', 't-s', 'middle'),
        T(30, 101, 'variable', a='middle'), T(30, 115, 'fausse', a='middle'),
        T(150, 101, 'elle agit', a='middle'),
        T(276, 16, "ce qu'elle croit faire", 't-s', 'end'), T(291, 35, 'aider', 't-b'),
        T(276, 146, "ce qu'elle fait réellement", 't-s', 'end'), T(291, 127, 'nuire', 't-b'),
    ]
    return figure('fig-croire', 152,
        "Une variable fausse, suivie d'un raisonnement correct, mène à une action. La personne croit aider, "
        "flèche en pointillés vers le haut, alors qu'elle nuit réellement, flèche pleine vers le bas.",
        parts,
        "À partir d'une variable fausse, un raisonnement correct mène à une action qui nuit, alors que la "
        "personne est convaincue d'aider.")

# ───────────────────────── 5. Ce que chaque trajectoire prend en compte ─────────────────────────
def fig_cercles():
    cy = 100; rr = (70, 46, 20); yt = 190
    lx, rx = 86, 254
    parts = [
        T(lx, 16, 'Intelligence autocentrée', 't-b t-mal', 'middle'),
        T(rx, 16, 'Intelligence harmonieuse', 't-b t-bien', 'middle'),
        # autocentrée : seul le centre est pris en compte
        C(lx, cy, rr[0], 'ln ln-soft dash off'), C(lx, cy, rr[1], 'ln ln-soft dash off'),
        C(lx, cy, rr[2], 'tint-mal'), C(lx, cy, rr[2], 'ln ln-mal'),
        T(lx, cy - 53, 'le monde', 't-s off', 'middle'), T(lx, cy - 28, 'les autres', 't-s off', 'middle'),
        T(lx, cy + 4, 'moi', 't-b', 'middle'),
        # harmonieuse : tout est pris en compte
        C(rx, cy, rr[0], 'tint-bien'), C(rx, cy, rr[1], 'tint-bien'), C(rx, cy, rr[2], 'tint-bien'),
        C(rx, cy, rr[0], 'ln ln-bien'), C(rx, cy, rr[1], 'ln ln-bien'), C(rx, cy, rr[2], 'ln ln-bien'),
        T(rx, cy - 53, 'le monde', a='middle'), T(rx, cy - 28, 'les autres', a='middle'),
        T(rx, cy + 4, 'moi', 't-b', 'middle'),
        # le temps : dans les deux cas, maintenant et plus tard ; ce qui change, c'est pour qui
        L(24, yt, 146, yt, 'ln'), arrow(153, yt, 0, 7, 'f-ink'), C(24, yt, 4, 'f-ink'),
        T(18, yt + 17, 'maintenant'), T(154, yt + 17, 'plus tard', a='end'),
        T(lx, yt + 37, 'pour moi', 't-b', 'middle'),
        L(192, yt, 314, yt, 'ln'), arrow(321, yt, 0, 7, 'f-ink'), C(192, yt, 4, 'f-ink'),
        T(186, yt + 17, 'maintenant'), T(322, yt + 17, 'plus tard', a='end'),
        T(rx, yt + 37, "pour moi et ce qui m'entoure", 't-b', 'middle'),
    ]
    return figure('fig-cercles', 236,
        "Deux séries de cercles concentriques, avec la personne au centre. Pour l'intelligence autocentrée, "
        "seul le centre est pris en compte. Pour l'intelligence harmonieuse, les autres et le monde le sont "
        "aussi. Dans les deux cas, une flèche va de maintenant à plus tard, pour la personne seule dans le "
        "premier, pour elle et ce qui l'entoure dans le second.",
        parts,
        "Dans les deux cas, la personne cherche son intérêt, pour maintenant comme pour plus tard. Ce qui "
        "change, c'est ce qu'elle prend en compte pour le trouver.")

# ───────────────────────── 6. Le tort qui revient ─────────────────────────
def fig_retour():
    cx, cy, R = 170, 110, 62
    def pt(deg, r=R):
        a = math.radians(deg)
        return cx + r * math.sin(a), cy - r * math.cos(a)
    parts = [C(cx, cy, R, 'tint-mal')]
    for i in range(6):                      # la personne est à gauche, le tort tourne dans le sens des aiguilles
        a0, a1 = 270 + 60 * i, 270 + 60 * (i + 1)
        s, e, tip = pt(a0 + 11), pt(a1 - 17), pt(a1 - 10)
        parts.append(P(f'M{n(s[0])} {n(s[1])} A{R} {R} 0 0 1 {n(e[0])} {n(e[1])}',
                       'ln ln-mal w2' + (' dash' if i == 5 else '')))
        parts.append(arrow(tip[0], tip[1], a1 - 13.5, 8, 'f-mal'))
    for i in range(1, 6):
        x, y = pt(270 + 60 * i)
        parts.append(C(x, y, 4.5, 'f-soft halo'))
    x, y = pt(270)
    parts += [
        C(x, y, 6.5, 'f-ink halo'),
        T(cx - R - 13, cy + 4.5, 'elle', 't-b', 'end'),
        T(118, 60, "le tort qu'elle cause", a='end'),
        T(246, cy - 10, 'il se répercute'), T(246, cy + 4, "d'individu"), T(246, cy + 18, 'en individu'),
        T(118, 170, 'et lui revient', a='end'),
        T(cx, cy - 2, 'un monde', 't-s', 'middle'), T(cx, cy + 12, 'moins bon', 't-s', 'middle'),
    ]
    return figure('fig-retour', 190,
        "Une personne et cinq autres sont disposées en cercle. Le tort qu'elle cause passe de l'une à l'autre "
        "tout autour du cercle, puis lui revient. À l'intérieur du cercle, le monde est devenu moins bon.",
        parts,
        "Selon moi, le tort qu'une personne cause ne s'arrête pas à ceux qu'il touche. Il se répercute "
        "d'individu en individu dans son environnement et finit par lui revenir.")

# ───────────────────────── 7. Le bien-être dans le temps ─────────────────────────
def fig_courbes():
    y0, yb, w = 118, 174, 86                 # niveau de départ, bas des axes, largeur d'un graphique
    cas = [  # (bord gauche, courbe du bien-être, courbe de l'harmonie de l'environnement), en écarts au départ
        (16,  [(12, -38), (28, -44), (44, -41), (66, -36), (w, -33)], [(30, 2), (58, 22), (w, 42)]),
        (128, [(30, 2), (60, 12), (w, 20)],                           [(30, 4), (58, 20), (w, 37)]),
        (240, [(34, -2), (58, -24), (w, -56)],                        [(34, -1), (60, -18), (w, -43)]),
    ]
    def courbe(xa, pts):
        d = f'M{xa} {y0}'
        if len(pts) == 5:                     # deux arcs enchaînés
            a, b, c, e, f = pts
            return d + (f' C {xa+a[0]} {y0+a[1]} {xa+b[0]} {y0+b[1]} {xa+c[0]} {y0+c[1]}'
                        f' S {xa+e[0]} {y0+e[1]} {xa+f[0]} {y0+f[1]}')
        a, b, c = pts
        return d + f' C {xa+a[0]} {y0+a[1]} {xa+b[0]} {y0+b[1]} {xa+c[0]} {y0+c[1]}'
    parts = []
    for xa, bien, env in cas:
        parts += [
            L(xa, yb, xa, 58, 'ln ln-soft'), arrow(xa, 52, -90, 6.5, 'f-soft'),
            L(xa, yb, xa + w + 1, yb, 'ln ln-soft'), arrow(xa + w + 7, yb, 0, 6.5, 'f-soft'),
            P(courbe(xa, env) + f' L {xa+w} {y0} Z', 'tint-env'),
            L(xa, y0, xa + w, y0, 'ln ln-soft dots'),
            P(courbe(xa, env), 'ln ln-soft'),
            P(courbe(xa, bien), 'ln w2'),
            C(xa + w, y0 + env[-1][1], 2.8, 'f-soft'),
            C(xa + w, y0 + bien[-1][1], 3.6, 'f-ink'),
            C(xa, y0, 3.6, 'f-ink halo'),
        ]
    yl = 205
    parts += [
        T(59, 14, 'Intelligence', 't-b t-mal', 'middle'), T(59, 28, 'autocentrée', 't-b t-mal', 'middle'),
        T(227, 14, 'Intelligence harmonieuse', 't-b t-bien', 'middle'),
        T(171, 29, 'si peu', 't-s', 'middle'), T(171, 42, 'font de même', 't-s', 'middle'),
        T(283, 29, 'si beaucoup', 't-s', 'middle'), T(283, 42, 'font de même', 't-s', 'middle'),
        T(134, y0 - 7, 'niveau de départ', 't-s'),
        T(333, yb + 15, 'temps', 't-ax', 'end'),
        # légende
        L(22, yl, 40, yl, 'ln w2'), C(40, yl, 3.6, 'f-ink'), T(49, yl + 4, 'son bien-être', 't-s'),
        P(f'M132 {yl-6} H152 V{yl+5} H132 Z', 'tint-env'), L(132, yl - 6, 152, yl - 6, 'ln ln-soft'),
        T(159, yl + 4, "l'harmonie de son environnement", 't-s'),
    ]
    return figure('fig-courbes', 216,
        "Trois graphiques côte à côte montrent, à partir d'un même niveau de départ, l'évolution dans le temps "
        "du bien-être d'une personne et de l'harmonie de son environnement. Avec l'intelligence autocentrée, "
        "son bien-être monte et l'harmonie de son environnement baisse. Avec l'intelligence harmonieuse, si peu "
        "de personnes font de même, les deux baissent, et son bien-être finit plus bas que celui de la personne "
        "autocentrée. Si beaucoup font de même, les deux montent, plus haut que dans les autres cas.",
        parts,
        "Avec une intelligence autocentrée, le bien-être de la personne monte pendant que l'harmonie de son "
        "environnement baisse. Avec une intelligence harmonieuse, tout dépend du nombre de personnes qui font "
        "de même. Si elles sont peu nombreuses, la personne se retrouve plus bas que si elle avait une "
        "intelligence autocentrée. Si elles sont nombreuses, son bien-être et l'harmonie de son environnement "
        "montent ensemble.")

# ───────────────────────── 8. La bifurcation de l'enfance ─────────────────────────
def fig_enfance():
    x = 255
    parts = [
        L(x, 30, x, 172, 'ln ln-bien w2'), arrow(x, 181, 90, 8.5, 'f-bien'),
        P(f'M{x} 104 C {x} 152 85 118 85 172', 'ln ln-mal w2'), arrow(85, 181, 90, 8.5, 'f-mal'),
        C(x, 26, 7, 'f-bien halo'), C(x, 84, 5, 'f-panel ln'),
        T(240, 24, "L'enfant", 't-b', 'end'), T(240, 38, 'croit en un monde juste', 't-s', 'end'),
        T(240, 82, "Le monde n'est pas juste,", 't-s', 'end'), T(240, 96, "et l'on peut y être blessé.", 't-s', 'end'),
        T(85, 204, 'Intelligence autocentrée', 't-b t-mal', 'middle'),
        T(85, 220, "penser d'abord à soi,", 't-s', 'middle'), T(85, 234, 'pour se protéger', 't-s', 'middle'),
        T(x, 204, 'Intelligence harmonieuse', 't-b t-bien', 'middle'),
        T(x, 220, 'ne pas baisser les bras,', 't-s', 'middle'), T(x, 234, 'agir pour un monde juste', 't-s', 'middle'),
    ]
    return figure('fig-enfance', 244,
        "Un enfant croit en un monde juste. Lorsqu'il constate que le monde n'est pas juste et qu'il peut y être "
        "blessé, deux trajectoires se séparent. L'une continue tout droit vers l'intelligence harmonieuse, "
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

# ───────────────────────── 12. Changer de direction ─────────────────────────
def fig_direction():
    anciens = [(154, 55), (172, 46), (188, 59)]
    possibles = [(82, 60), (106, 42), (100, 80), (238, 42), (260, 62), (242, 80), (170, 88)]
    sombres = [(126, 86), (100, 130), (80, 174)]
    neufs = [(214, 86), (240, 130), (260, 174)]
    ang = math.degrees(math.atan2(44, 20))
    parts = [
        '<ellipse cx="170" cy="64" rx="112" ry="38" class="tint-ink"/>',
        '<ellipse cx="170" cy="64" rx="112" ry="38" class="ln ln-soft dash"/>',
        P('M158 60 L126 86 L100 130 L80 174', 'ln ln-mal dash off'),
        P('M184 62 L214 86 L240 130 L260 174 L264.5 184', 'ln ln-bien w2'), arrow(268, 191.5, ang, 8.5, 'f-bien'),
    ]
    parts += [C(x, y, 4, 'f-panel ln') for x, y in possibles]
    parts += [C(x, y, 5.5, 'f-mal halo off') for x, y in sombres]
    parts += [C(x, y, 5.5, 'f-bien halo') for x, y in neufs]
    parts += [C(x, y, 5.5, 'f-ink halo') for x, y in anciens]
    parts += [
        T(170, 15, 'désirs plus anciens, qui étaient sains', a='middle'),
        T(170, 121, 'champ des possibles', 't-s', 'middle'),
        T(97, 114, 'ancien chemin', 't-s', 'end'), T(243, 114, 'nouveau chemin', 't-s'),
        T(80, 206, 'désirs sombres', 't-b', 'middle'),
        T(80, 221, 'moins entretenus,', 't-s', 'middle'), T(80, 235, "ils s'effaceraient", 't-s', 'middle'),
        T(262, 208, 'nouveaux désirs', 't-b', 'middle'), T(262, 223, 'plus sains', 't-s', 'middle'),
        C(84, 258, 4, 'f-panel ln'), T(94, 262, 'déjà relié, pas encore découvert', 't-s'),
    ]
    return figure('fig-direction', 272,
        "En haut, des désirs plus anciens, qui étaient sains, entourés de leur champ des possibles, où figurent "
        "des choses déjà reliées mais pas encore découvertes. Deux chemins en partent. L'ancien chemin, en "
        "pointillés et estompé, mène à des désirs sombres qui s'effacent. Le nouveau chemin, en trait plein, "
        "mène à de nouveaux désirs, plus sains.",
        parts,
        "Il ne s'agirait pas de revenir en arrière. Les désirs plus anciens, qui étaient sains, ouvrent "
        "un champ des possibles. L'ancien chemin en était parti et a mené à des désirs sombres. Un "
        "nouveau chemin en repartirait dans une autre direction, pendant que les désirs sombres, de moins en "
        "moins entretenus, s'effaceraient.")

# ───────────────────────── Insertion dans la page ─────────────────────────
PLACES = [  # (repère de fin de paragraphe, figure)
    ("mais elle n'en tire pas d'idées justes.", fig_variables),
    ("de ce qu'elle pourrait être.", fig_innee),
    ("nuire aux autres ou à son environnement.", fig_portee),
    ("en pensant protéger les autres.", fig_croire),
    ("et non de celui de son environnement.", fig_cercles),
    ("il lui est facile de ne pas en tenir compte.", fig_retour),
    ("plus le degré d'harmonie du monde sera élevé.", fig_courbes),
    ("ce sont ceux qui ne baissent pas les bras qui gardent une intelligence harmonieuse.", fig_enfance),
    ("devenue capable d'aimer une activité à laquelle rien ne la reliait au départ.", fig_chaine),
    ("des choses qui lui plaisent et qu'elle a envie d'essayer.", fig_champ),
    ("et il finit par disparaître à son tour.", fig_liens),
    ("Cela vaudrait pour la pornographie comme pour le reste de la vie.", fig_direction),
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
