# Fabrique print.html (version imprimable du site) ; pdf.js en tire ensuite le PDF.
# Utilisation normale : python3 tune.py  (met en page les schémas pour éviter les grands blancs, puis écrit le PDF)
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, '..', '..'))
W_MAX = 138          # largeur d'un schéma dans le PDF, en mm (les libellés font alors environ 14 pt)

CSS = '''
@page { size: A4; margin: 22mm 20mm 22mm; }
:root { --ink:#1d1a16; --ink-2:#5d564b; --rule:#cfc6b4; --panel:#efe9dc; --bien:#2f5d4e; --mal:#a8381f;
  --serif:"Newsreader","Iowan Old Style",Georgia,serif; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin:0; color:var(--ink); font-family:"Newsreader","Iowan Old Style",Georgia,serif; font-size:16pt; line-height:1.5; font-optical-sizing:auto; }
.masthead { padding-bottom: 9mm; margin-bottom: 9mm; border-bottom: 0.4pt solid var(--ink); }
h1 { text-align:center; margin:0; font-weight:400; font-size:38pt; line-height:1.05; letter-spacing:-0.02em; }
h1 em { color:var(--mal); }
.byline { text-align:center; margin:3mm 0 0; font-size:15pt; font-style:italic; color:var(--ink-2); }
.lede { margin:6mm 0 0; font-size:17.5pt; line-height:1.45; }
section { margin-top: 10mm; }
section:first-child { margin-top: 0; }
h2 { margin:0 0 3.5mm; font-size:23.5pt; font-weight:600; line-height:1.15; letter-spacing:-0.01em; break-after:avoid; }
h2 .n { color:var(--mal); font-weight:400; margin-right:0.15em; }
h3.sub { margin:6.5mm 0 2mm; font-size:18.5pt; font-weight:600; line-height:1.2; break-after:avoid; }
.bien-t { color:var(--bien); } .mal-t { color:var(--mal); }
p { margin:0 0 2.8mm; orphans:3; widows:3; text-align: left; hyphens: manual; }
strong { font-weight:600; }
.pair { list-style:none; margin:4.5mm 0; padding:0; display:grid; grid-template-columns:1fr 1fr; gap:4mm; break-inside:avoid; }
.pair li { background:var(--panel); border-radius:1.5mm; padding:3.5mm 4mm 4mm; }
.pair h3 { margin:0 0 1mm; font-size:16pt; font-weight:600; }
.pair p { margin:0; font-size:14.5pt; line-height:1.45; }
.closing { break-inside: auto; }
.sources { margin-top: 12mm; font-size: 13pt; line-height: 1.4; break-inside: avoid; }
.sources h2 { margin: 0 0 2.5mm; font-size: 13pt; font-weight: 600; letter-spacing: 0; }
.sources p { margin: 0 0 1.8mm; }
.sources .nb { white-space: nowrap; }
'''

PRINT_FIG = '''
/* Schémas : réglages propres à l'impression */
.fig { margin: 5mm 0 6mm; padding: 5mm 5mm 4.5mm; border-radius: 1.5mm; break-inside: avoid; }
.fig svg { max-width: %smm; }
figcaption { margin-top: 3.5mm; font-size: 14.5pt; line-height: 1.4; }
'''

def figures():
    """Identifiants et hauteurs (viewBox) des schémas, dans l'ordre du texte."""
    s = open(SITE + '/index.html', encoding='utf-8').read()
    return [(m.group(1), float(m.group(2))) for m in
            re.finditer(r'<figure class="fig" id="([^"]+)">\s*<svg viewBox="0 0 340 ([\d.]+)"', s)]

FIG_RE = r'\n[ \t]*<figure class="fig" id="%s">.*?</figure>\n'
P_RE = r'\s*<p>.*?</p>\n'

def suivants(body, fid, maxi=2):
    """Nombre de paragraphes ordinaires qui suivent directement le schéma (sans titre ni autre schéma entre eux)."""
    m = re.search(FIG_RE % re.escape(fid), body, flags=re.S)
    rest = body[m.end():]; k = 0; pos = 0
    while k < maxi:
        mm = re.match(P_RE, rest[pos:], flags=re.S)
        if not mm: break
        pos += mm.end(); k += 1
    return k

def fin_de_section(body, fid, k):
    """Vrai si, après les k paragraphes qui suivent le schéma, la partie se termine."""
    m = re.search(FIG_RE % re.escape(fid), body, flags=re.S)
    rest = body[m.end():]; pos = 0
    for _ in range(k):
        pos += re.match(P_RE, rest[pos:], flags=re.S).end()
    return bool(re.match(r'\s*</section>', rest[pos:]))

def reporter(body, fid, k):
    """Place le schéma après les k paragraphes qui le suivent (usage d'imprimeur, pour éviter un blanc en bas de page)."""
    m = re.search(FIG_RE % re.escape(fid), body, flags=re.S)
    rest = body[m.end():]; pos = 0
    for _ in range(k):
        mm = re.match(P_RE, rest[pos:], flags=re.S)
        assert mm, fid
        pos += mm.end()
    return body[:m.start()] + rest[:pos] + m.group(0) + rest[pos:]

def avancer(body, fid):
    """Place le schéma avant le paragraphe qui le précède (seulement là où le texte s'y prête, voir tune.py)."""
    m = re.search(FIG_RE % re.escape(fid), body, flags=re.S)
    avant = body[:m.start()]
    assert avant.endswith('</p>\n'), fid
    i = avant.rfind('<p>'); debut = avant.rfind('\n', 0, i) + 1
    para = avant[debut:]
    assert para.count('<p>') == 1 and '<figure' not in para and '<h' not in para and '<li' not in para, fid
    return avant[:debut] + m.group(0)[1:] + '\n' + para + body[m.end():]

def corps():
    s = open(SITE + '/index.html', encoding='utf-8').read()
    return s[s.index('<header class="masthead">'):s.index('<footer>')]

def make(widths=None, moves=None):
    body = corps()
    for fid, k in (moves or {}).items():
        if k > 0: body = reporter(body, fid, k)
        if k < 0: body = avancer(body, fid)
    # Les schémas reprennent exactement les styles du site (bloc délimité dans style.css).
    site_css = open(SITE + '/style.css', encoding='utf-8').read()
    fig_css = site_css[site_css.index('/* ── Schémas ── */'):site_css.index('/* ── Fin des schémas ── */')]
    css = CSS + fig_css + PRINT_FIG % W_MAX
    for fid, w in (widths or {}).items():
        css += '#%s svg { max-width: %smm; }\n' % (fid, w)
    html = ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>L\'intelligence et le mal</title>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300..700;1,6..72,300..700&display=swap" rel="stylesheet">\n'
            '<style>' + css + '</style></head><body>\n' + body + '</body></html>')
    assert 'class="byline"' in html and '<footer>' not in html
    open(os.path.join(HERE, 'print.html'), 'w', encoding='utf-8').write(html)
    return html

if __name__ == '__main__':
    wf = os.path.join(HERE, 'widths.json')
    conf = json.load(open(wf)) if os.path.exists(wf) else {}
    W_MAX = conf.get('W_MAX', W_MAX)
    ids = {f for f, _ in figures()}
    widths = {k: v for k, v in conf.get('widths', {}).items() if k in ids}
    moves = {k: v for k, v in conf.get('moves', {}).items() if k in ids}
    html = make(widths, moves)
    print('schémas:', html.count('<figure class="fig"'), '| sections:', html.count('<section'), '| largeur', W_MAX,
          '| réglages:', widths, '| reports:', moves)
