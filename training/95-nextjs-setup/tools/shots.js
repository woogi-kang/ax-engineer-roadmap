// Real browser shots for deck 95 (Playwright Chromium, Korean locale, light, 1200x760 window).
// node tools/shots.js NAME URL [edit FILE FROM TO]
//   NAME.png  : the page as it loads (waits for network idle and 2.5 s so Next's dev overlay settles)
//   NAME.json : console lines, the h1 text, whether the HTML the server sent already holds the h1 text,
//               and the text of Next's error overlay if one is open
//   with "edit": takes NAME.png first, then replaces FROM with TO in FILE, waits until the page shows TO
//               without a reload, and saves NAME-after.png (Fast Refresh)
// node tools/shots.js NAME view-source:URL -> NAME.png of Chromium's page-source view
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const [name, url, mode, file, from, to] = process.argv.slice(2);
const OUT = path.join(__dirname, 'out', 'shots');
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 760 }, deviceScaleFactor: 2, locale: 'ko-KR', colorScheme: 'light' });
  const logs = [];
  let loads = 0;
  page.on('console', m => logs.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', e => logs.push({ type: 'pageerror', text: String(e.message) }));
  page.on('load', () => loads++);
  let status = null, raw = '';
  try {
    const res = await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
    if (res && !url.startsWith('view-source:')) { status = res.status(); raw = await res.text(); }
  } catch (e) { logs.push({ type: 'goto', text: String(e.message).split('\n')[0] }); }
  await page.waitForTimeout(2500);
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  const info = async () => page.evaluate(() => {
    const h1 = document.querySelector('h1');
    const portal = document.querySelector('nextjs-portal');
    let overlay = '';
    if (portal && portal.shadowRoot) overlay = portal.shadowRoot.textContent.replace(/\s+/g, ' ').trim();
    const rects = [...document.querySelectorAll('h1, h2, p, img, main, header, footer, button, a, code')].map(el => {
      const b = el.getBoundingClientRect();
      return { tag: el.tagName.toLowerCase(), text: (el.textContent || el.getAttribute('alt') || '').trim().slice(0, 40), r: [b.x, b.y, b.width, b.height] };
    });
    return { h1: h1 ? h1.textContent : null, title: document.title, lang: document.documentElement.lang, overlay: overlay.slice(-1500), rects };
  }).catch(() => ({}));
  const r = { status, logs, ...(await info()) };
  r.rawHasH1 = !!(r.h1 && raw.includes(r.h1.slice(0, 6)));
  r.rawBytes = raw.length;
  if (mode === 'edit') {
    const src = fs.readFileSync(file, 'utf8');
    fs.writeFileSync(file, src.replace(from, to));
    const expectedText = await page.evaluate(markup =>
      new DOMParser().parseFromString(markup, 'text/html').body.textContent.trim(), to);
    if (!expectedText) throw new Error('Expected some visible text after the edit');
    await page.waitForFunction(t => document.body.innerText.includes(t), expectedText, { timeout: 30000 });
    await page.waitForTimeout(1500);
    await page.screenshot({ path: path.join(OUT, name + '-after.png') });
    r.after = await info();
    r.loads = loads;
  }
  fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(r, null, 1));
  await browser.close();
})();
