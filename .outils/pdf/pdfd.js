// Rendu PDF en continu pour le réglage : un seul navigateur, une ligne lue = un PDF écrit (chemin donné sur la ligne).
const { chromium } = require('playwright');
const readline = require('readline');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const rl = readline.createInterface({ input: process.stdin });
  for await (const line of rl) {
    const out = line.trim(); if (!out) continue;
    await p.goto('file://' + __dirname + '/print.html', { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true,
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: '<div style="width:100%;font-family:Georgia,serif;font-size:10pt;color:#5d564b;padding:0 20mm;display:flex;justify-content:space-between;"><span>L’intelligence et le mal · White Cadae</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>' });
    console.log('ok ' + await p.evaluate(() => document.fonts.check('12px Newsreader')));
  }
  await b.close();
})();
