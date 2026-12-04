// Captures de sections entières (mobile) pour juger l'enchaînement texte / schémas.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const OUT = path.join(__dirname, 'captures'); fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 900 }, deviceScaleFactor: 1 });
  await p.goto('file://' + require('path').resolve(__dirname, '..', 'index.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  for (const id of process.argv.slice(2)) {
    const el = p.locator('#' + id);
    const box = await el.boundingBox();
    console.log(id, Math.round(box.height));
    await el.screenshot({ path: path.join(OUT, `flow-${id}.png`) });
  }
  await b.close();
})();
