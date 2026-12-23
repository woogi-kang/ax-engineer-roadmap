// Opens chapter 64's pages in Chromium the way Live Preview serves them (http://127.0.0.1:3000/...) at the window
// widths the deck talks about, and saves screenshots plus the numbers the slides quote (window width, page width,
// grid columns, element boxes) in tools/out/boxes.json and tools/out/shots.log.
// Phone shots use Chromium's phone mode (isMobile, 390 x 844) like F12's device toolbar: without the viewport line the
// phone lays the page out 980px wide and shrinks it, exactly as a real phone browser does.
// Usage (in the chapter folder): node tools/shots.js tools/out   (needs python3 for the little web server)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const out = path.resolve(process.argv[2] || 'tools/out');
fs.mkdirSync(out, { recursive: true });
const ROOT = path.resolve(__dirname, '..');
const VP = '\n    <meta name="viewport" content="width=device-width, initial-scale=1.0" />';
const PHONE = { w: 390, h: 844, mobile: true };

const PROFILE = 'examples/profile/index.html', CAFE = 'examples/cafe-site/index.html';
const SEL = { body: 'body', header: 'body > header', main: 'main', aside: 'aside', footer: 'body > footer', cards: '.cards', article: '.cards article', intro: '.intro', img: 'img', h1: 'h1', h2: 'h2', table: 'table', menu: '.menu-list', mart: '.menu-list article', pick: '.pick', hero: '.hero', box: '.box', li: 'li', p: 'p' };

// name, page, css stage (null = the page's own style.css), size, options
const JOBS = [];
const job = (name, page, css, size, o = {}) => JOBS.push({ name, page, css, ...size, vp: true, full: false, ...o });
const W = (w, h = 800) => ({ w, h, mobile: false });
// part 1: why
job('why-pc', PROFILE, 's0', W(1280), { vp: false });
job('why-phone', PROFILE, 's0', PHONE, { vp: false });
job('why-phone-vp', PROFILE, 's0', PHONE);
job('why-phone-vp-full', PROFILE, 's0', PHONE, { full: true });
// smallest example
job('small-599', 'tools/samples/smallest.html', null, W(599, 300));
job('small-600', 'tools/samples/smallest.html', null, W(600, 300));
// units
job('img-fixed', 'tools/samples/img-fixed.html', null, PHONE);
job('img-fit', 'tools/samples/img-fit.html', null, PHONE);
job('pct-900', 'tools/samples/percent.html', null, W(900, 260));
job('pct-390', 'tools/samples/percent.html', null, PHONE);
job('rem-16', 'tools/samples/rem.html', null, W(700, 320));
job('rem-20', 'tools/samples/rem.html', null, W(700, 320), { fontSize: 20 });
job('em', 'tools/samples/em.html', null, W(700, 360));
job('rem-li', 'tools/samples/rem-li.html', null, W(700, 360));
job('vh-pc', 'tools/samples/vh.html', null, W(1280, 800));
job('vh-phone', 'tools/samples/vh.html', null, PHONE);
// profile stages
for (const s of ['s1', 's2', 's3', 's4', 's5']) job(`${s}-phone`, PROFILE, s, PHONE, { full: true });
for (const s of ['s3', 's4', 's5']) { job(`${s}-700`, PROFILE, s, W(700, 900)); job(`${s}-1280`, PROFILE, s, W(1280, 900), { full: s === 's3' }); }
job('s5-1280-full', PROFILE, 's5', W(1280, 900), { full: true });
job('s5-700-full', PROFILE, 's5', W(700, 900), { full: true });
job('s0-1280-full', PROFILE, 's0', W(1280, 900), { full: true });
job('s2-1280', PROFILE, 's2', W(1280, 900));
job('s2-1280-rem', PROFILE, 's2', W(1280, 900), { fontSize: 20 });
// mistakes
job('err-novp', PROFILE, 's5', PHONE, { vp: false });
job('err-order-1280', PROFILE, 'err-order', W(1280, 900), { full: true });
job('err-unit-1280', PROFILE, 'err-unit', W(1280, 900), { full: true });
job('err-reverse-1280', PROFILE, 'err-reverse', W(1280, 900), { full: true });
job('err-reverse-700', PROFILE, 'err-reverse', W(700, 900), { full: true });
// cafe
job('cafe0-phone', CAFE, 'cafe-s0', PHONE, { full: true });
job('cafe-trap-phone', CAFE, 'cafe-trap', PHONE, { full: true });
for (const [n, sz] of [['phone', PHONE], ['700', W(700, 900)], ['1280', W(1280, 900)]]) {
  job(`cafe-${n}`, CAFE, 'cafe-s1', sz, { full: true });
  job(`fit-${n}`, CAFE, 'cafe-autofit', sz, { full: true });
}

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', '3000', '--bind', '127.0.0.1', '-d', ROOT], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const browser = await chromium.launch();
  const boxes = {}, log = [];
  for (const j of JOBS) {
    const ctx = await browser.newContext({ viewport: { width: j.w, height: j.h }, isMobile: !!j.mobile, hasTouch: !!j.mobile, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    if (j.fontSize) {
      // the browser's own font size setting (Chrome: Settings > Appearance > Font size), set the way Chrome stores it
      const cdp = await ctx.newCDPSession(page);
      await cdp.send('Page.enable');
      await cdp.send('Page.setFontSizes', { fontSizes: { standard: j.fontSize } });
    }
    await page.route('**/*.html', async r => {
      const res = await r.fetch(); let t = await res.text();
      if (!j.vp) t = t.replace(VP, '');
      await r.fulfill({ response: res, body: t, headers: { ...res.headers(), 'content-type': 'text/html; charset=utf-8' } });
    });
    if (j.css) {
      const css = fs.readFileSync(path.join(ROOT, 'tools/stages', j.css + '.css'), 'utf8');
      await page.route('**/style.css', r => r.fulfill({ contentType: 'text/css', body: css }));
    }
    await page.goto('http://127.0.0.1:3000/' + j.page);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(out, j.name + '.png'), fullPage: j.full });
    const info = await page.evaluate((SEL) => {
      const r = { inner: innerWidth, innerH: innerHeight, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight, rootFont: getComputedStyle(document.documentElement).fontSize };
      for (const [k, sel] of Object.entries(SEL)) {
        const els = [...document.querySelectorAll(sel)];
        if (!els.length) continue;
        r[k] = els.map(e => { const b = e.getBoundingClientRect(); return [b.x + scrollX, b.y + scrollY, b.width, b.height].map(v => Math.round(v * 10) / 10); });
      }
      const g = s => { const e = document.querySelector(s); return e ? getComputedStyle(e) : null; };
      r.css = {};
      for (const s of ['body', '.cards', '.menu-list', '.intro']) { const c = g(s); if (c) r.css[s] = { cols: c.gridTemplateColumns, dir: c.flexDirection }; }
      for (const s of ['h1', 'h2', 'p', '.a', '.b', '.c', 'li']) { const all = [...document.querySelectorAll(s)]; if (all.length) r.css[s] = all.map(e => getComputedStyle(e).fontSize); }
      return r;
    }, SEL);
    boxes[j.name] = info;
    log.push(`${j.name}: window ${info.inner}x${info.innerH}, page ${info.scrollW} wide, html font ${info.rootFont}, ${JSON.stringify(info.css)}`);
    await ctx.close();
  }
  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes, null, 1));
  fs.writeFileSync(path.join(out, 'shots.log'), log.join('\n') + '\n');
  await browser.close();
  srv.kill();
  console.log('saved', JOBS.length, 'shots to', out);
})();
