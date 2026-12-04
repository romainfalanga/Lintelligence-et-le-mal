// Vérifie chaque schéma : texte hors cadre, textes qui se chevauchent, texte posé sur un trait, puis capture d'écran.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const OUT = path.join(__dirname, 'captures'); fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch();
  for (const [name, w, dsf] of [['mob', 390, 2], ['desk', 1100, 1.5]]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: dsf });
    const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.goto('file://' + require('path').resolve(__dirname, '..', 'index.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
    const rep = await p.evaluate(() => [...document.querySelectorAll('figure.fig')].map(f => {
      const svg = f.querySelector('svg'), sr = svg.getBoundingClientRect(), out = [], hit = [], trait = [];
      const k = sr.width / 340;
      const ts = [...svg.querySelectorAll('text')].map(t => ({ t: t.textContent, r: t.getBoundingClientRect() }));
      for (const a of ts) if (a.r.left < sr.left - 0.5 || a.r.right > sr.right + 0.5 || a.r.top < sr.top - 0.5 || a.r.bottom > sr.bottom + 0.5) out.push(a.t);
      for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
        const a = ts[i].r, c = ts[j].r;
        if (Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 3) hit.push(ts[i].t + ' / ' + ts[j].t);
      }
      // points échantillonnés le long de chaque trait (les aplats teintés sont voulus sous le texte)
      const pts = [];
      for (const g of svg.querySelectorAll('line, path, circle, ellipse, polygon')) {
        const cls = g.getAttribute('class') || '';
        if (/tint/.test(cls)) continue;
        const len = g.getTotalLength(), m = g.getScreenCTM();
        for (let d = 0; d <= len; d += 1.2) { const q = g.getPointAtLength(d); pts.push([q.x * m.a + q.y * m.c + m.e, q.x * m.b + q.y * m.d + m.f, g.tagName + '.' + cls.replace(/ /g, '.')]); }
      }
      for (const a of ts) {
        const r = a.r, seen = new Set();
        // la boîte du texte inclut l'interligne : on la resserre sur les lettres
        for (const [x, y, id] of pts) if (x > r.left + 0.5 && x < r.right - 0.5 && y > r.top + 3.2 * k && y < r.bottom - 3.2 * k) seen.add(id);
        if (seen.size) trait.push(a.t + ' ← ' + [...seen].join(', '));
      }
      const fs = parseFloat(getComputedStyle(svg.querySelector('text')).fontSize) * k;
      return { id: f.id, w: Math.round(sr.width), h: Math.round(f.getBoundingClientRect().height), px: fs.toFixed(1), out, hit, trait };
    }));
    console.log(name, 'erreurs', errs.length, '| débordement page', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth));
    for (const r of rep) console.log('  ', r.id, 'largeur', r.w, 'hauteur', r.h, 'texte', r.px + 'px',
      r.out.length ? '\n      HORS CADRE: ' + r.out.join(' | ') : '', r.hit.length ? '\n      CHEVAUCHEMENT: ' + r.hit.join(' | ') : '', r.trait.length ? '\n      TEXTE SUR TRAIT: ' + r.trait.join(' | ') : '');
    for (const f of await p.locator('figure.fig').all()) await f.screenshot({ path: path.join(OUT, `${name}-${await f.getAttribute('id')}.png`) });
    await p.close();
  }
  await b.close();
})();
