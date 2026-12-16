// Runs the screens deck 104 (폼과 Server Action) shows on a real next-cafe and saves them to tools/out/res.json and
// tools/out/shots/.
// 1. PROJ is a next-cafe that 95 made (`npx create-next-app@latest next-cafe`, recommended defaults: Next.js 16.5.1,
//    Cache Components on) with 102's next.config.ts, public/images (make_images.py, new.jpg too) and .env.local
//    (MENU_API_URL=http://localhost:8000). tools/pages/NAME/ (python3 tools/pages.py) holds app/, components/, data/
//    for each state; the state's data/menus.json goes back to the four menus every time.
// 2. 92's python server must already serve the notice on port 8000 (`python3 -m http.server 8000` in cafe-server).
// 3. For each state: a fresh `next dev -p PORT` (.next removed first), screens in Chromium (640 css px wide, 2x),
//    forms filled and sent with JavaScript on and, once, off; what the browser sent and got back (the Next-Action
//    header, content type, body bytes) and the dev server's lines for each step.
// Google Fonts cannot be reached where this ran: FONTMOCK (NEXT_FONT_GOOGLE_MOCKED_RESPONSES) hands next/font a stand-in,
// so the Korean text falls back to the system font (NanumGothic on Linux).
// Usage (chapter folder): python3 tools/pages.py && PROJ=~/next-cafe node tools/demo.js
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || path.join(process.env.HOME, 'next-cafe');
const PORT = process.env.PORT || '3104';
const FONTMOCK = process.env.FONTMOCK || '';
const FONTDIR = process.env.FONTDIR || '';   // a folder with fake.woff2, served on 31104 for FONTMOCK's CSS
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const BASE = `http://localhost:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' };
if (FONTMOCK) ENV.NEXT_FONT_GOOGLE_MOCKED_RESPONSES = FONTMOCK;
const res = { port: PORT, steps: {}, logs: {} };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

const KEEP = new Set(['app/globals.css']);
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir);
  const have = ['app', 'components', 'data'].flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  const files = {};
  for (const f of want) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    files[f] = fs.readFileSync(to, 'utf8');
  }
  return files;
}

// ---------- the dev server ----------
let dev = null;
async function devOn(state) {
  await devOff();
  applyState(state);
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const p = spawn(path.join(PROJ, 'node_modules/.bin/next'), ['dev', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '', state };
  dev = box;
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 400 && !strip(box.log).includes('Ready'); i++) await sleep(150);
  await sleep(500);
}
async function devOff() {
  if (!dev) return;
  res.logs[dev.state] = strip(dev.log);
  try { process.kill(-dev.p.pid, 'SIGTERM'); } catch (e) {}
  dev = null;
  await sleep(1500);
}
const mark = () => (dev ? dev.log.length : 0);
const since = (at) => (dev ? strip(dev.log.slice(at)) : '');

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), li: pick('li'), input: pick('input'), button: pick('button'), a: pick('a'), img: pick('img'), body: document.body ? document.body.scrollHeight : 0 };
}

async function record(page, name, extra = {}, full = false) {
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: full });
  const rec = { url: page.url(), ...extra };
  rec.dom = await page.evaluate(rects).catch(() => null);
  rec.title = await page.title().catch(() => '');
  rec.bodyText = await page.evaluate(() => (document.body ? document.body.innerText.slice(0, 800) : '')).catch(() => '');
  res.steps[name] = rec;
  console.log(name, rec.url, rec.title);
  return rec;
}

async function newPage(browser, js = true) {
  const ctx = await browser.newContext({ viewport: { width: 640, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', javaScriptEnabled: js });
  return [ctx, await ctx.newPage()];
}

async function shot(browser, name, url, opts = {}) {
  const [ctx, page] = await newPage(browser);
  const at = mark();
  let status = null;
  try {
    const r = await page.goto(BASE + url, { waitUntil: 'load', timeout: 90000 });
    status = r ? r.status() : null;
  } catch (e) { console.log(name, e.message.split('\n')[0]); }
  await sleep(opts.wait || 2500);
  if (opts.overlay) {
    let b = page.locator('button[data-issues]').first();
    if (!(await b.count())) b = page.getByText(/\d+ Issues?/).first();
    if (await b.count()) { await b.click(); await sleep(3000); await page.screenshot({ path: path.join(SHOTS, name + '-overlay.png') }); }
  }
  const rec = await record(page, name, { status }, !!opts.full);
  rec.log = since(at);
  await ctx.close();
  return rec;
}

// Fill the /admin form and press 메뉴 추가 in a real browser. With JavaScript on React sends the POST itself
// (fetch with a Next-Action header); with it off the browser posts the form and opens the answer as a new page.
async function submit(browser, name, menu, price, js = true, from = '/admin', waitUrl = null) {
  const [ctx, page] = await newPage(browser, js);
  await page.goto(BASE + from, { waitUntil: 'load', timeout: 90000 });
  await sleep(2000);
  const posts = [];
  page.on('response', async (r) => {
    if (r.request().method() !== 'POST') return;
    const item = { url: r.url(), status: r.status(), headers: r.headers(), reqHeaders: r.request().headers() };
    try { item.bytes = (await r.body()).length; } catch (e) { item.bytes = null; }
    posts.push(item);
  });
  const at = mark();
  const inputs = page.locator('form input:not([type=hidden])');
  await inputs.nth(0).fill(menu);
  await inputs.nth(1).fill(String(price));
  const before = await record(page, name + '_filled');
  await page.locator('form button').click();
  if (waitUrl) { await page.waitForURL('**' + waitUrl, { timeout: 30000 }).catch(() => {}); await sleep(2500); }
  else await sleep(js ? 3000 : 3500);
  const rec = await record(page, name);
  rec.posts = posts.map((x) => ({ url: x.url, status: x.status, contentType: x.headers['content-type'], location: x.headers['location'] || null,
                                  nextAction: x.reqHeaders['next-action'] || null, reqContentType: x.reqHeaders['content-type'] || null, bytes: x.bytes }));
  rec.log = since(at);
  rec.menus = fs.readFileSync(path.join(PROJ, 'data/menus.json'), 'utf8');
  await ctx.close();
  return rec;
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: process.version, next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss') });
  let fontsrv = null;
  if (FONTDIR) fontsrv = spawn('python3', ['-m', 'http.server', '31104', '--bind', '127.0.0.1'], { cwd: FONTDIR, detached: true, stdio: 'ignore' });
  res.files = applyState('start');
  const browser = await chromium.launch();
  try {
    // ---- 104's end: the form, JavaScript on, the pages that share the menus tag, then JavaScript off ----
    await devOn('start');
    await shot(browser, 'menu_before', '/menu', { full: true });
    await shot(browser, 'admin_before', '/admin');
    await submit(browser, 'admin_js', '바닐라라떼', 5800, true);
    await shot(browser, 'admin_reload', '/admin');
    await shot(browser, 'menu_after', '/menu', { full: true });
    await shot(browser, 'menu5', '/menu/5');
    await shot(browser, 'kiosk', '/kiosk', { wait: 3500 });
    res.apiMenus = await (await fetch(BASE + '/api/menus')).text();
    res.adminHtml = await (await fetch(BASE + '/admin')).text();
    await submit(browser, 'admin_nojs', '흑임자라떼', 6000, false);
    res.menusAfter = fs.readFileSync(path.join(PROJ, 'data/menus.json'), 'utf8');

    // ---- what formData.get gives ----
    await devOn('formlog');
    await shot(browser, 'formlog_admin', '/admin');
    await submit(browser, 'formlog', '흑임자라떼', 6000, true);

    // ---- updateTag left out: the file has it, the list does not ----
    await devOn('noupdate');
    await shot(browser, 'noupdate_before', '/admin');
    await submit(browser, 'noupdate', '바닐라라떼', 5800, true);
    await shot(browser, 'noupdate_reload', '/admin');

    // ---- redirect after updateTag, then redirect first ----
    await devOn('redirect');
    await shot(browser, 'redirect_admin', '/admin');
    await submit(browser, 'redirect', '바닐라라떼', 5800, true, '/admin', '/menu/5');
    await devOn('redirorder');
    await shot(browser, 'redirorder_menu', '/menu');
    await shot(browser, 'redirorder_admin', '/admin');
    await submit(browser, 'redirorder', '바닐라라떼', 5800, true, '/admin', '/menu/5');

    // ---- errors ----
    await devOn('nouse');
    await shot(browser, 'nouse', '/admin', { wait: 4000, overlay: true });
    await devOn('noasync');
    await shot(browser, 'noasync', '/admin', { wait: 4000, overlay: true });
    await devOn('noname');
    await shot(browser, 'noname_before', '/admin');
    await submit(browser, 'noname', '바닐라라떼', 5800, true);
    await devOn('routeupd');
    await shot(browser, 'routeupd', '/api/revalidate/menus', { wait: 3000 });
  } finally {
    await devOff();
    await browser.close();
    if (fontsrv) { try { process.kill(-fontsrv.pid, 'SIGTERM'); } catch (e) {} }
    applyState('start');
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1).split(PROJ).join('~/next-cafe'));
  }
})();
