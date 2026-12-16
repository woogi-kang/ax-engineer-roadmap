// Renders a hand-made mock screen (tools/mock/*.html in a chapter) to a 2x PNG.
// usage: node tools/mockshot.js <in.html> <out.png> <width> <height>
// The mock is a drawing of a dashboard screen, not a capture: each mock carries its own "다시 그린 화면" line.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [src, out, w, h] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.resolve(src));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out });
  await browser.close();
  console.log(out);
})();
