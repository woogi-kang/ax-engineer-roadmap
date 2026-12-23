// Opens the chapter's example pages in Chromium the way Live Preview serves them (http://127.0.0.1:3000/...)
// and saves what the deck shows: screenshots of each CSS stage, element boxes, and computed values.
// Usage (in the chapter folder): node tools/shots.js tools/out   (needs python3 for the little web server)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const out = process.argv[2] || 'tools/out';
fs.mkdirSync(out, { recursive: true });
const ROOT = path.resolve(__dirname, '..');
const W = 900;

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', '3000', '--bind', '127.0.0.1', '-d', ROOT], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const log = [];
  const boxes = {};
  const url = p => 'http://127.0.0.1:3000/' + p;
  const SEL = { header: 'body > header', nav: 'nav', navul: 'nav ul', li: 'nav li', main: 'main', section: 'main > section', intro: '.intro', cards: '.cards', article: 'article',
    menulist: '.menu-list', aside: 'aside', footer: 'body > footer', h1: 'h1', h2: 'h2', h3: 'h3', p: 'p', img: 'img', wrap: '.wrap', box: '.box, .wrap > li, .wrap > input, .wrap > button', cap: '.cap' };

  async function shot(name, p, stage, folder = 'profile') {
    // a CSS stage replaces examples/<folder>/style.css for this load only (the deck shows the stage a slide is about)
    await page.unrouteAll().catch(() => {});
    if (stage) {
      const css = fs.readFileSync(path.join(ROOT, 'tools/stages', stage + '.css'), 'utf8');
      await page.route(`**/examples/${folder}/style.css`, r => r.fulfill({ contentType: 'text/css', body: css }));
    }
    await page.goto(url(p));
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(out, name + '.png'), fullPage: true });
    const size = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.scrollHeight]);
    const b = { size };
    for (const [key, sel] of Object.entries(SEL)) {
      b[key] = await page.$$eval(sel, els => els.map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, r.height].map(v => Math.round(v * 10) / 10); }));
    }
    boxes[name] = b;
  }
  for (const s of ['s0', 'sw', 's1', 's2', 's3', 's4', 's5']) await shot('profile-' + s, 'examples/profile/index.html', s);
  await shot('profile', 'examples/profile/index.html');
  await shot('cafe-c0', 'examples/cafe-site/index.html', 'c0', 'cafe-site');
  await shot('cafe', 'examples/cafe-site/index.html');
  for (const n of fs.readdirSync(path.join(ROOT, 'tools/samples')).filter(f => f.endsWith('.html')).map(f => f.replace('.html', '')).sort())
    await shot(n, `tools/samples/${n}.html`);

  // computed values the deck quotes (display of list items, ul padding, how wide nowrap squeezed the cards)
  await page.unrouteAll().catch(() => {});
  await page.route('**/examples/profile/style.css', r => r.fulfill({ contentType: 'text/css', body: fs.readFileSync(path.join(ROOT, 'tools/stages/s1.css'), 'utf8') }));
  await page.goto(url('examples/profile/index.html'));
  const s1 = await page.evaluate(() => { const ul = getComputedStyle(document.querySelector('nav ul')); const li = getComputedStyle(document.querySelector('nav li'));
    return { ulDisplay: ul.display, ulPaddingLeft: ul.paddingLeft, ulMarginTop: ul.marginTop, liDisplay: li.display, liListStyle: li.listStyleType }; });
  log.push('### s1 nav\n' + JSON.stringify(s1));
  await page.unrouteAll().catch(() => {});
  await page.goto(url('tools/samples/wrap.html'));
  const wr = await page.evaluate(() => [...document.querySelectorAll('.n .box')].map(e => Math.round(e.getBoundingClientRect().width * 10) / 10));
  log.push('### nowrap widths\n' + JSON.stringify(wr));
  await page.goto(url('tools/samples/err-typo.html'));
  const ty = await page.evaluate(() => { const s = [...document.styleSheets[0].cssRules].find(r => r.selectorText === '.a'); return { cssText: s.cssText, jc: getComputedStyle(document.querySelector('.a')).justifyContent }; });
  log.push('### typo\n' + JSON.stringify(ty));
  await page.goto(url('examples/profile/index.html'));
  const fin = await page.evaluate(() => [...document.querySelectorAll('.cards article')].map(e => Math.round(e.getBoundingClientRect().width * 10) / 10));
  log.push('### card widths\n' + JSON.stringify(fin));
  log.push('### chromium\n' + browser.version());
  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes, null, 1));
  fs.writeFileSync(path.join(out, 'shots.log'), log.join('\n') + '\n');
  await browser.close();
  srv.kill();
  console.log('saved to', out);
})();
