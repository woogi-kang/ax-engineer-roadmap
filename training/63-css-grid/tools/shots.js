// Opens the chapter's pages in Chromium the way Live Preview serves them (http://127.0.0.1:3000/...) and saves what the
// deck shows: a screenshot per CSS stage or sample, the boxes of the elements the slides point at, and (for some shots)
// DevTools' own grid overlay with line numbers, turned on through the DevTools protocol like the grid badge in F12.
// The overlay only paints in a real (headed) window, so run it under xvfb:
//   xvfb-run -a node tools/shots.js tools/out      (in the chapter folder, needs python3 for the little web server)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const out = process.argv[2] || 'tools/out';
fs.mkdirSync(out, { recursive: true });
const ROOT = path.resolve(__dirname, '..');
const PURPLE = { r: 90, g: 59, b: 184, a: 1 };

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', '3000', '--bind', '127.0.0.1', '-d', ROOT], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const browser = await chromium.launch({ headless: false, args: ['--force-device-scale-factor=2'] });
  const ctx = await browser.newContext({ viewport: { width: 900, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('DOM.enable');
  await cdp.send('Overlay.enable');
  const boxes = {};
  const log = [];
  page.on('console', m => log.push('console: ' + m.text()));
  const url = p => 'http://127.0.0.1:3000/' + p;
  const PROF = { header: 'body > header', nav: 'nav', main: 'main', section: 'main > section', cards: '.cards', article: 'article', aside: 'aside', footer: 'body > footer', h2: 'h2', intro: '.intro', body: 'body' };
  const SAMP = { wrap: '.wrap', item: '.wrap > div' };
  const CAFE = { header: 'body > header', main: 'main', list: '.menu-list', article: 'article', aside: 'aside', footer: 'body > footer', body: 'body' };

  async function shot(name, p, o = {}) {
    await page.unrouteAll({ behavior: 'ignoreErrors' });
    if (o.css) {
      const css = fs.readFileSync(path.join(ROOT, 'tools/stages', o.css + '.css'), 'utf8');
      await page.route('**/style.css', r => r.fulfill({ contentType: 'text/css', body: css }));
    }
    if (o.html) {
      const h = fs.readFileSync(path.join(ROOT, 'tools/stages', o.html + '.html'), 'utf8');
      await page.route('**/index.html', r => r.fulfill({ contentType: 'text/html', body: h }));
    }
    const w = o.width || 900;
    await page.setViewportSize({ width: w, height: 700 });
    await page.goto(url(p));
    await page.evaluate(() => document.fonts.ready);
    const hgt = await page.evaluate(() => document.documentElement.scrollHeight);
    await page.setViewportSize({ width: w, height: o.height || hgt });
    await cdp.send('Overlay.setShowGridOverlays', { gridNodeHighlightConfigs: [] });
    if (o.grid) {
      const { root } = await cdp.send('DOM.getDocument');
      const cfgs = [];
      for (const sel of [].concat(o.grid)) {
        const { nodeId } = await cdp.send('DOM.querySelector', { nodeId: root.nodeId, selector: sel });
        cfgs.push({ nodeId, gridHighlightConfig: { showGridExtensionLines: false, showPositiveLineNumbers: true, showNegativeLineNumbers: !!o.neg, showAreaNames: !!o.areas, gridBorderColor: PURPLE, cellBorderColor: PURPLE, cellBorderDash: true, rowGapColor: { r: 15, g: 124, b: 134, a: 0.18 }, columnGapColor: { r: 15, g: 124, b: 134, a: 0.18 }, areaBorderColor: { r: 90, g: 59, b: 184, a: 1 } } });
      }
      await cdp.send('Overlay.setShowGridOverlays', { gridNodeHighlightConfigs: cfgs });
      await new Promise(r => setTimeout(r, 300));
    }
    await new Promise(r => setTimeout(r, 150));
    const shotData = await cdp.send('Page.captureScreenshot', { fromSurface: true });
    fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(shotData.data, 'base64'));
    const b = { size: [w, hgt] };
    for (const [key, sel] of Object.entries(o.sels || {})) {
      b[key] = await page.$$eval(sel, els => els.map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, r.height].map(v => Math.round(v * 10) / 10); }));
    }
    // what the browser actually uses (F12's Computed tab)
    b.computed = await page.evaluate(sel => {
      const el = document.querySelector(sel); if (!el) return null;
      const c = getComputedStyle(el);
      return { display: c.display, cols: c.gridTemplateColumns, rows: c.gridTemplateRows, areas: c.gridTemplateAreas, gap: c.gap };
    }, o.main || 'body');
    b.scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    boxes[name] = b;
    log.push(name + ' ' + JSON.stringify(b.computed) + ' scrollWidth=' + b.scrollWidth);
  }

  const S = n => 'tools/samples/' + n + '.html';
  for (const n of ['g-block', 'g-grid', 'g-px', 'g-fr', 'g-2fr', 'g-mix', 'g-pct', 'g-frgap', 'g-repeat', 'g-gap2', 'g-rows', 'e-child', 'fx-wrap', 'fx-grid'])
    await shot(n, S(n), { sels: SAMP, main: '.wrap' });
  await shot('g-grid-ov', S('g-grid'), { sels: SAMP, main: '.wrap', grid: '.wrap' });
  await shot('g-flow-ov', S('g-flow'), { sels: SAMP, main: '.wrap', grid: '.wrap' });
  await shot('g-flow', S('g-flow'), { sels: SAMP, main: '.wrap' });
  await shot('g-span-ov', S('g-span'), { sels: SAMP, main: '.wrap', grid: '.wrap' });
  await shot('g-line-ov', S('g-line'), { sels: SAMP, main: '.wrap', grid: '.wrap', neg: true });
  await shot('g-frgap-ov', S('g-frgap'), { sels: SAMP, main: '.wrap', grid: '.wrap' });
  for (const n of ['g-areas', 'g-dot', 'e-count', 'e-lshape', 'e-typo']) {
    await shot(n, S(n), { sels: SAMP, main: '.wrap' });
    await shot(n + '-ov', S(n), { sels: SAMP, main: '.wrap', grid: '.wrap', areas: true });
  }

  const P = 'examples/profile/index.html';
  await shot('p-s0', P, { css: 's0', html: 'p62', sels: PROF, width: 1200, main: '.cards' });
  await shot('p-s0b', P, { css: 's0', html: 'p5', sels: PROF, width: 1200, main: '.cards' });
  await shot('p-s1', P, { css: 's1', html: 'p5', sels: PROF, width: 1200, main: '.cards' });
  await shot('p-s2', P, { css: 's2', html: 'p5', sels: PROF, width: 1200, main: '.cards' });
  await shot('p-s2-ov', P, { css: 's2', html: 'p5', sels: PROF, width: 1200, main: '.cards', grid: '.cards' });
  await shot('p-s3in', P, { css: 's3', html: 'p5', sels: PROF, width: 1200 });
  await shot('p-s3in-ov', P, { css: 's3', html: 'p5', sels: PROF, width: 1200, grid: 'body', areas: true });
  await shot('p-s3', P, { css: 's3', sels: PROF, width: 1200 });
  await shot('p-s4', P, { css: 's4', sels: PROF, width: 1200 });
  await shot('p-s4-ov', P, { css: 's4', sels: PROF, width: 1200, grid: 'body', areas: true });
  await shot('p-final', P, { sels: PROF, width: 1200 });

  const C = 'examples/cafe-site/index.html';
  await shot('c-s0', C, { css: 'c0', sels: CAFE, width: 1200, main: '.menu-list' });
  await shot('c-s1', C, { css: 'c1', sels: CAFE, width: 1200, main: '.menu-list' });
  await shot('c-s2', C, { css: 'c2', sels: CAFE, width: 1200, main: '.menu-list' });
  await shot('c-s2-ov', C, { css: 'c2', sels: CAFE, width: 1200, main: '.menu-list', grid: '.menu-list' });
  await shot('c-final', C, { sels: CAFE, width: 1200, main: '.menu-list' });
  await shot('c-final-ov', C, { sels: CAFE, width: 1200, main: '.menu-list', grid: '.menu-list' });

  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes, null, 1));
  fs.writeFileSync(path.join(out, 'shots.log'), log.join('\n') + '\n');
  await browser.close();
  srv.kill();
  console.log('saved to', out);
})();
