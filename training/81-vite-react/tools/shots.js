// Real browser shots for deck 81 (Playwright Chromium, Korean locale, 1200x760 window).
// node tools/shots.js hmr URL APP_TSX  -> out/vite.png (first screen), out/count.png (counter pressed 3 times),
//                                         out/hmr.png (after App.tsx is saved, same page), out/hmr.json (what happened)
// node tools/shots.js why URL          -> out/why.png, out/why.json (index.html loading App.tsx without a tool)
// node tools/shots.js down URL         -> out/down.json (the error when the dev server is stopped)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const [mode, url, app] = process.argv.slice(2);
const OUT = path.join(__dirname, 'out');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 760 }, locale: 'ko-KR', colorScheme: 'light' });
  const logs = [];
  let loads = 0;
  page.on('console', m => logs.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', e => logs.push({ type: 'pageerror', text: String(e.message) }));
  page.on('load', () => loads++);
  if (mode === 'down') {
    let err = '';
    try { await page.goto(url); } catch (e) { err = String(e.message).split('\n')[0]; }
    fs.writeFileSync(path.join(OUT, 'down.json'), JSON.stringify({ err }, null, 1));
    await browser.close();
    return;
  }
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  if (mode === 'hmr') {
    await page.screenshot({ path: path.join(OUT, 'vite.png') });
    for (let i = 0; i < 3; i++) { await page.click('button.counter'); await page.waitForTimeout(200); }
    await page.screenshot({ path: path.join(OUT, 'count.png') });
    const src = fs.readFileSync(app, 'utf8');
    fs.writeFileSync(app, src.replace('<h1>Get started</h1>', '<h1>우리 카페</h1>'));
    await page.waitForFunction(() => document.querySelector('h1').textContent === '우리 카페', null, { timeout: 15000 });
    await page.waitForTimeout(800);
    await page.screenshot({ path: path.join(OUT, 'hmr.png') });
    const count = await page.textContent('button.counter');
    fs.writeFileSync(path.join(OUT, 'hmr.json'), JSON.stringify({ loads, count, logs }, null, 1));
  } else {
    await page.screenshot({ path: path.join(OUT, mode + '.png') });
    fs.writeFileSync(path.join(OUT, mode + '.json'), JSON.stringify({ logs }, null, 1));
  }
  await browser.close();
})();
