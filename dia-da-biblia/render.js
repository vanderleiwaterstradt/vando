// Uso: node render.js [escala]  -> gera PNG a partir do HTML
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const scale = Number(process.argv[2] || 1);
  const out = process.argv[3] || (scale === 1 ? 'DIA_DA_BIBLIA_1080x1350.png' : `DIA_DA_BIBLIA_${1080*scale}x${1350*scale}.png`);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  await p.goto('file://' + path.resolve(__dirname, 'arte-dia-da-biblia.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.locator('#art').screenshot({ path: path.resolve(__dirname, out) });
  await b.close();
  console.log(out);
})();
