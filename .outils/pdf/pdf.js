// Écrit le PDF à partir de print.html. Par défaut à côté du dépôt ; PDF_SORTIE=/chemin/fichier.pdf pour changer.
const { chromium } = require('playwright');
const SORTIE = process.env.PDF_SORTIE || require('path').resolve(__dirname, '..', '..', '..', 'L-intelligence-et-le-mal.pdf');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + __dirname + '/print.html', { waitUntil: 'networkidle' });
await p.evaluate(() => document.fonts.ready);
console.log('police chargée:', await p.evaluate(() => document.fonts.check('12px Newsreader')));
await p.pdf({ path: SORTIE, format: 'A4', printBackground: true, preferCSSPageSize: true,
  displayHeaderFooter: true, headerTemplate: '<span></span>',
  footerTemplate: '<div style="width:100%;font-family:Georgia,serif;font-size:10pt;color:#5d564b;padding:0 20mm;display:flex;justify-content:space-between;"><span>L’intelligence et le mal · White Cadae</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>' });
console.log('PDF écrit :', SORTIE);
await b.close(); })();
