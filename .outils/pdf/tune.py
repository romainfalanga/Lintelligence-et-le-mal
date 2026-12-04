# Règle la mise en page des schémas dans le PDF pour éviter les grands blancs en bas de page,
# puis écrit le PDF final. À relancer après chaque modification du texte ou des schémas :
#     python3 tune.py            (environ cinq minutes ; python3 tune.py 138 132 compare plusieurs largeurs de schéma, en mm)
#
# Un schéma ne se coupe pas : s'il ne tient pas en bas d'une page, il passe en haut de la suivante et laisse un
# blanc. Pour chaque schéma, on peut donc, comme le ferait un metteur en page :
#   - le réduire juste assez pour qu'il tienne (jamais en dessous de W_MIN) ;
#   - le placer un paragraphe plus bas ou plus haut, uniquement aux endroits listés dans PLACES_ADMISES,
#     c'est-à-dire là où le texte voisin parle encore de ce que montre le schéma.
# La recherche garde à chaque schéma les quelques meilleures mises en page (recherche en faisceau), parce que
# déplacer un schéma décale tout ce qui suit.
import json, math, os, subprocess, glob, sys
import numpy as np
from PIL import Image
import build

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, 'essai.pdf')
DPI = 50; MM = 25.4 / DPI
W_MIN = 114          # largeur minimale d'un schéma, en mm
LIBRE = 25           # blanc en bas de page qui ne compte pas, en mm
SEUIL = 38           # blanc signalé dans le compte rendu, en mm
FAISCEAU = int(os.environ.get("FAISCEAU", 12))   # nombre de mises en page gardées à chaque schéma (plus = plus lent, mais meilleur)

# Décalages admis par schéma (en paragraphes ; + = plus bas, − = plus haut) et ce que chacun « coûte ».
PLACES_ADMISES = {
    'fig-variables':     {1: 3},
    'fig-innee-acquise': {1: 3},
    'fig-portee':        {1: 3, 2: 3},
    'fig-croire':        {1: 3, -1: 3},
    'fig-cercles':       {-1: 5},
    'fig-retour':        {},
    'fig-courbes':       {-1: 3},
    'fig-enfance':       {-1: 8},
    'fig-chaine':        {1: 3, -1: 3},
    'fig-champ':         {1: 3},
    'fig-liens':         {},
    'fig-direction':     {1: 3},
}

DAEMON = subprocess.Popen(['node', os.path.join(HERE, 'pdfd.js')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
CACHE = {}; N = 0

def render(widths, moves):
    global N
    cle = (build.W_MAX, tuple(sorted(widths.items())), tuple(sorted(moves.items())))
    if cle in CACHE: return CACHE[cle]
    N += 1
    build.make(widths, moves)
    DAEMON.stdin.write(TMP + '\n'); DAEMON.stdin.flush()
    assert DAEMON.stdout.readline().strip() == 'ok true'
    for f in glob.glob(os.path.join(HERE, 'tp-*.png')): os.remove(f)
    subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-png', TMP, os.path.join(HERE, 'tp')], check=True)
    pages = []
    for f in sorted(glob.glob(os.path.join(HERE, 'tp-*.png'))):
        a = np.asarray(Image.open(f).convert('L')).astype(int)
        h, w = a.shape
        top, bot = round(22 / MM), h - round(22 / MM)
        x0, x1 = round(20 / MM) + 2, w - round(20 / MM) - 2
        zone = a[top:bot, x0:x1]
        rows = np.where((zone < 250).any(axis=1))[0]
        last = rows.max() if len(rows) else 0
        gap = (zone.shape[0] - 1 - last) * MM
        # un schéma : bande teintée sur toute la largeur (bord gauche, centre de la première ligne, bord droit)
        tint = (np.abs(zone[:, 1] - 233) < 6) & (np.abs(zone[:, -2] - 233) < 6)
        blocks = []; y = 0
        while y < len(tint):
            if tint[y]:
                y2 = y
                while y2 + 1 < len(tint) and tint[y2 + 1]: y2 += 1
                if abs(zone[min(y + 2, y2), zone.shape[1] // 2] - 233) < 6 and (y2 - y) * MM > 25:
                    blocks.append((y, y2))
                y = y2 + 1
            else:
                y += 1
        pages.append({'gap': gap, 'blocks': blocks})
    CACHE[cle] = pages
    return pages

def cout_blanc(g): return max(0.0, g - LIBRE) ** 2 / 40

def recherche(figs):
    ids = [f for f, _ in figs]; H = dict(figs)
    assert set(ids) == set(PLACES_ADMISES), set(ids) ^ set(PLACES_ADMISES)

    def etat(widths, moves):
        pages = render(widths, moves)
        placed = [(pi, y0, y1) for pi, p in enumerate(pages) for (y0, y1) in p['blocks']]
        assert len(placed) == len(ids), (len(placed), len(ids), moves)
        return pages, dict(zip(ids, placed))

    def gene(widths, moves):
        return (sum(PLACES_ADMISES[f][k] for f, k in moves.items())
                + sum(0.15 * (build.W_MAX - w) for w in widths.values()))

    def cout(pages, pos, i):
        """Blancs déjà joués une fois le schéma i placé (ceux qui précèdent le schéma suivant)."""
        if i + 1 < len(ids):
            pn, y0n, _ = pos[ids[i + 1]]
            lim = pn if y0n > 3 else pn - 1        # le blanc juste avant un schéma rejeté en haut de page dépend de lui
            return sum(cout_blanc(p['gap']) for p in pages[:max(lim, 0)])
        fin = 253 - pages[-1]['gap']               # le blanc de la dernière page est normal, sauf si elle ne porte que quelques lignes
        return sum(cout_blanc(p['gap']) for p in pages[:-1]) + (60 if fin < 45 else 0)

    faisceau = [({}, {})]
    for i, fid in enumerate(ids):
        cands = {}
        def ajoute(widths, moves, pages, pos):
            cle = (tuple(sorted(widths.items())), tuple(sorted(moves.items())))
            cands[cle] = (cout(pages, pos, i) + gene(widths, moves), widths, moves)
        for widths, moves in faisceau:
            for k in [0] + list(PLACES_ADMISES[fid]):
                mv = dict(moves)
                if k: mv[fid] = k
                pages, pos = etat(widths, mv)
                ajoute(widths, mv, pages, pos)
                pi, y0, y1 = pos[fid]
                if pi > 0 and y0 <= 3 and pages[pi - 1]['gap'] > LIBRE:     # rejeté en haut de page : le réduire ?
                    b = H[fid] / 340; a = (y1 - y0 + 1) * MM - b * build.W_MAX
                    wn = math.floor((pages[pi - 1]['gap'] - 5 - 2.5 - a) / b)
                    if wn >= W_MIN:
                        w2 = dict(widths); w2[fid] = wn
                        pages2, pos2 = etat(w2, mv)
                        if pos2[fid][0] == pi - 1: ajoute(w2, mv, pages2, pos2)
        faisceau = [(w, m) for _, w, m in sorted(cands.values(), key=lambda c: c[0])[:FAISCEAU]]
        meilleur = min(c[0] for c in cands.values())
        print(f'  {fid:<18} {len(cands):>2} mises en page comparées, meilleure : {meilleur:5.1f}', flush=True)
    widths, moves = faisceau[0]
    pages, pos = etat(widths, moves)
    return cout(pages, pos, len(ids) - 1) + gene(widths, moves), widths, moves, pages

def main():
    figs = build.figures()
    cands = [int(x) for x in sys.argv[1:]] or [build.W_MAX]
    best = None
    for wmax in cands:
        build.W_MAX = wmax
        print(f'Largeur des schémas {wmax} mm')
        score, widths, moves, pages = recherche(figs)
        gros = sorted((round(p['gap']) for p in pages[:-1] if p['gap'] > SEUIL), reverse=True)
        print(f'  → {len(pages)} pages, score {score:.1f}, blancs de plus de {SEUIL} mm : {gros}, '
              f'largeurs {widths}, déplacements {moves}', flush=True)
        if best is None or (round(score), len(pages), -wmax) < best[0]:
            best = ((round(score), len(pages), -wmax), wmax, widths, moves)
    _, wmax, widths, moves = best
    build.W_MAX = wmax
    json.dump({'W_MAX': wmax, 'widths': widths, 'moves': moves}, open(os.path.join(HERE, 'widths.json'), 'w'))
    pages = render(widths, moves)
    DAEMON.stdin.close(); DAEMON.wait()
    build.make(widths, moves)
    subprocess.run(['node', os.path.join(HERE, 'pdf.js')], check=True)     # PDF final, par la voie habituelle
    print('RETENU : largeur', wmax, 'mm |', len(pages), 'pages |', N, 'rendus')
    print('blancs en bas de page (mm) :', ' '.join(f'{p["gap"]:.0f}' for p in pages))
    print('largeurs réglées :', widths, '| déplacements :', moves)

if __name__ == '__main__':
    main()
