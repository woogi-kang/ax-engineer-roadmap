// Opens each page of a shot list in a real Chromium (Playwright, Korean UI) and saves a 2x screenshot at 560 css px
// wide, the console, every request with its status and timing, and the result of an eval run in the page.
//   LANGUAGE=ko xvfb-run -a node tools/shoot.js list.json OUTDIR
// A shot: { name, url, height?, js? (false turns JavaScript off), click? [selector, times], headed?, eval? }
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const list = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const out = process.argv[3];
  fs.mkdirSync(out, { recursive: true });
  const headed = await chromium.launch({ headless: false, args: ['--lang=ko-KR'] });
  const headless = await chromium.launch({ args: ['--lang=ko-KR'] });
  for (const s of list) {
    const ctx = await (s.headed ? headed : headless).newContext({ viewport: { width: 560, height: s.height || 560 }, deviceScaleFactor: 2,
                                                                  locale: 'ko-KR', javaScriptEnabled: s.js !== false });
    const page = await ctx.newPage();
    const res = { name: s.name, url: s.url, console: [], requests: [], error: null };
    page.on('console', (m) => res.console.push({ type: m.type(), text: m.text() }));
    page.on('pageerror', (e) => res.console.push({ type: 'pageerror', text: e.message }));
    page.on('requestfinished', async (r) => {
      const rs = await r.response();
      res.requests.push({ url: r.url(), status: rs ? rs.status() : null, type: r.resourceType() });
    });
    page.on('requestfailed', (r) => res.requests.push({ url: r.url(), status: null, failed: r.failure().errorText, type: r.resourceType() }));
    try {
      await page.goto(s.url, { waitUntil: 'load', timeout: 15000 });
    } catch (e) {
      res.error = e.message.split('\n')[0];
    }
    await page.waitForTimeout(s.wait || 1200);
    if (s.click) {
      for (let i = 0; i < s.click[1]; i++) await page.click(s.click[0]);
      await page.waitForTimeout(300);
    }
    if (s.eval) {
      try { res.eval = await page.evaluate(s.eval); } catch (e) { res.eval = 'ERR ' + e.message; }
    }
    try { res.title = await page.title(); } catch (e) {}
    await page.screenshot({ path: path.join(out, s.name + '.png') });
    fs.writeFileSync(path.join(out, s.name + '.json'), JSON.stringify(res, null, 1));
    console.log(s.name, res.title, res.error || '', res.console.length, 'console', res.requests.length, 'requests');
    await ctx.close();
  }
  await headed.close();
  await headless.close();
})();
