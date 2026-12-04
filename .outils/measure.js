// Mesure la largeur réelle de libellés dans les schémas (police de la page).
const { chromium } = require('playwright');
(async () => {
  const items = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
  await p.goto('file://' + require('path').resolve(__dirname, '..', 'index.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const out = await p.evaluate((items) => {
    const svg = document.querySelector('.fig svg');
    return items.map(([cls, s]) => {
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      if (cls) t.setAttribute('class', cls);
      t.textContent = s; svg.appendChild(t);
      const w = t.getComputedTextLength(); t.remove();
      return [cls, s, Math.round(w * 10) / 10];
    });
  }, items);
  for (const [c, s, w] of out) console.log(String(w).padStart(6), (c || '-').padEnd(12), s);
  await b.close();
})();
