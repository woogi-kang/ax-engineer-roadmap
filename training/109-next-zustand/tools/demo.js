// Runs the browser scenes of deck 109 (Context에서 Zustand로) on a real next-cafe and saves tools/out/res.json and tools/out/shots/.
// PROJ is a copy of the project 95 made (Next.js 16.5.1, React 19.3.1, Zustand 5.1.0 installed) with 102's root files.
// For each state in tools/pages/ (python3 tools/pages.py) it swaps app/, components/, data/, stores/, starts `next dev` on PORT,
// and drives Chromium: clicks the + of 아메리카노, reads the menu bar, the cup counts, localStorage "cart" and the Console lines.
// The 92 menu-notice server (python3 -m http.server 8000 in cafe-server) must be on.
// Terminal-only scenes (npm install, next build and next start, tsc, the server errors) come from the session that wrote the
// README and are copied into res.json from CAPS as they were printed.
// Usage (chapter folder): python3 tools/pages.py && PROJ=~/next-cafe node tools/demo.js
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/home/claude/w/d109';
const PORT = +(process.env.PORT || 3109);
const CAPS = process.env.CAPS || '/home/claude/w/r109/captures';
const BASE = `http://localhost:${PORT}`;
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
const only = process.argv.slice(2);
fs.mkdirSync(SHOTS, { recursive: true });
const RESF = path.join(OUT, 'res.json');
const res = fs.existsSync(RESF) ? JSON.parse(fs.readFileSync(RESF, 'utf8')) : {};
res.steps = res.steps || {};
res.files = res.files || {};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function applyState(name) {
  for (const d of ['app', 'components', 'data', 'stores']) fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
  const dir = path.join(PAGES, name);
  const files = {};
  for (const f of walk(dir)) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    if (/\.(tsx?)$/.test(f)) files[f] = fs.readFileSync(to, 'utf8');
  }
  res.files[name] = files;
}

let dev = null;
async function startDev() {
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const p = spawn('node', ['node_modules/.bin/next', 'dev', '-p', String(PORT)], { cwd: PROJ, detached: true, env: { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' } });
  dev = { p, log: '' };
  p.stdout.on('data', (d) => { dev.log += d; });
  p.stderr.on('data', (d) => { dev.log += d; });
  for (let i = 0; i < 400 && !strip(dev.log).includes('Ready'); i++) await sleep(150);
  // compile /menu once before the browser opens it
  try { await fetch(BASE + '/menu', { signal: AbortSignal.timeout(240000) }); } catch (e) {}
  await sleep(500);
}
async function stopDev() {
  if (!dev) return;
  try { process.kill(-dev.p.pid, 'SIGTERM'); } catch (e) {}
  await sleep(1500);
  dev = null;
}

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { text: n.textContent.trim().slice(0, 60), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { nav: pick('nav'), a: pick('nav a'), card: pick('main div.rounded-xl'), span: pick('main span'), button: pick('main button'),
           h1: pick('h1'), h2: pick('main h2'), li: pick('main li'), p: pick('main p'), body: document.body.scrollHeight };
}

async function open(browser) {
  const ctx = await browser.newContext({ viewport: { width: 640, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const page = await ctx.newPage();
  const box = { ctx, page, msgs: [] };
  page.on('console', (m) => box.msgs.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', (e) => box.msgs.push({ type: 'pageerror', text: e.message }));
  return box;
}

async function read(page) {
  return page.evaluate(() => ({
    nav: document.querySelector('nav') ? [...document.querySelectorAll('nav a')].map((a) => a.textContent.trim()) : [],
    qty: [...document.querySelectorAll('main span')].map((s) => s.textContent.trim()).filter((t) => /잔$/.test(t)),
    main: [...document.querySelectorAll('main')].map((m) => m.innerText).join(' | ').slice(0, 400),
    ls: localStorage.getItem('cart'),
  })).catch((e) => ({ error: e.message }));
}

async function snap(box, name, extra = {}) {
  const { page } = box;
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: !!extra.full });
  const rec = { ...(await read(page)), dom: await page.evaluate(rects).catch(() => null), url: page.url(), ...extra };
  delete rec.full;
  res.steps[name] = rec;
  console.log(name, JSON.stringify({ nav: rec.nav, qty: rec.qty, ls: rec.ls }));
  return rec;
}

const consoleText = (msgs) => msgs.map((m) => ({ type: m.type, text: m.text.replace(/%c%s%c /, '').replace(/ background: #e6e6e6.*$/s, '').trim() }))
  .filter((m) => !/\[HMR\]|Download the React DevTools|\[Fast Refresh\]/.test(m.text));

async function plus(page, n, which = 0) {
  for (let i = 0; i < n; i++) {
    await page.locator('main button', { hasText: '+' }).nth(which).click();
    await sleep(400);
  }
}

async function load(page, url = BASE + '/menu') {
  await page.goto(url, { waitUntil: 'load', timeout: 240000 });
  await page.waitForFunction(() => document.querySelector('main'), null, { timeout: 120000 }).catch(() => {});
  await sleep(2500);
}

const SCENES = {
  async s108(browser) {
    const b = await open(browser);
    await load(b.page);
    await plus(b.page, 2);
    await snap(b, 's108_click2');
    await b.ctx.close();
  },
  async ctx(browser) {
    await logClick(browser, 'ctx');
  },
  async global(browser) {
    await logClick(browser, 'global');
  },
  async whole(browser) {
    await logClick(browser, 'whole');
  },
  async persist(browser) {
    const b = await open(browser);
    await load(b.page);
    await plus(b.page, 3);
    await snap(b, 'persist_click3');
    b.msgs.length = 0;
    await b.page.reload({ waitUntil: 'load' });
    await sleep(2500);
    await snap(b, 'persist_f5', { console: consoleText(b.msgs) });
    await b.ctx.close();
  },
  async final(browser) {
    let b = await open(browser);
    await load(b.page);
    b.msgs.length = 0;
    await plus(b.page, 3);
    await snap(b, 'final_click3', { console: consoleText(b.msgs) });
    b.msgs.length = 0;
    await b.page.reload({ waitUntil: 'load' });
    await sleep(3000);
    await snap(b, 'final_f5', { console: consoleText(b.msgs) });
    // a second menu: 모카 one cup, then /cart
    await plus(b.page, 1, 1);
    await load(b.page, BASE + '/cart');
    await snap(b, 'cart_full');
    await b.page.locator('main button', { hasText: '비우기' }).click();
    await sleep(800);
    await snap(b, 'cart_cleared');
    await b.ctx.close();
    // menu bar link to /cart without a reload
    b = await open(browser);
    await load(b.page);
    await plus(b.page, 2);
    await snap(b, 'nav_menu2');
    await b.page.evaluate(() => { window.__same = 'same page'; });
    await b.page.locator('nav a', { hasText: '장바구니' }).click();
    await b.page.waitForURL('**/cart');
    await sleep(1500);
    await snap(b, 'nav_cart', { samePage: await b.page.evaluate(() => window.__same || null) });
    await b.ctx.close();
    // the HTML the server sends, with 3 cups saved in the browser
    const html = await (await fetch(BASE + '/menu')).text();
    res.serverHtml = (html.match(/장바구니 <!-- -->[0-9]*<!-- -->잔/g) || []);
    console.log('server html', res.serverHtml);
  },
  async ctxls(browser) {
    const b = await open(browser);
    await load(b.page);
    await b.page.evaluate(() => localStorage.setItem('cart', JSON.stringify([{ menuId: 1, name: '아메리카노', price: 4500, qty: 3 }])));
    b.msgs.length = 0;
    await b.page.reload({ waitUntil: 'load' });
    await sleep(4000);
    await snap(b, 'ctxls_f5', { console: consoleText(b.msgs) });
    const badge = b.page.locator('nextjs-portal');
    try {
      await b.page.locator('button[data-issues]').first().click({ timeout: 5000 });
      await sleep(1500);
      await b.page.screenshot({ path: path.join(SHOTS, 'ctxls_f5-overlay.png') });
    } catch (e) { console.log('no overlay button', e.message.split('\n')[0]); }
    await b.ctx.close();
  },
  async norehy(browser) {
    const b = await open(browser);
    await load(b.page);
    await b.page.evaluate(() => localStorage.setItem('cart', JSON.stringify({ state: { items: [{ menuId: 1, name: '아메리카노', price: 4500, qty: 3 }] }, version: 0 })));
    b.msgs.length = 0;
    await b.page.reload({ waitUntil: 'load' });
    await sleep(3000);
    await snap(b, 'norehy_f5', { console: consoleText(b.msgs) });
    b.msgs.length = 0;
    await plus(b.page, 1);
    await snap(b, 'norehy_plus1', { console: consoleText(b.msgs) });
    await b.ctx.close();
  },
  async objsel(browser) {
    const b = await open(browser);
    await load(b.page);
    await sleep(2000);
    await snap(b, 'objsel', { console: consoleText(b.msgs) });
    await b.ctx.close();
  },
  async shallow(browser) {
    const b = await open(browser);
    await load(b.page);
    await plus(b.page, 1);
    await snap(b, 'shallow_click1', { console: consoleText(b.msgs) });
    await b.ctx.close();
  },
  async outside(browser) {
    const b = await open(browser);
    await load(b.page);
    await sleep(2000);
    await snap(b, 'outside', { console: consoleText(b.msgs) });
    await b.ctx.close();
  },
};

async function logClick(browser, name) {
  const b = await open(browser);
  await load(b.page);
  const first = consoleText(b.msgs);
  b.msgs.length = 0;
  await plus(b.page, 1);
  await sleep(500);
  await snap(b, name + '_click1', { console: consoleText(b.msgs), firstConsole: first });
  await b.ctx.close();
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: process.version, next: pkg('next'), react: pkg('react'), zustand: pkg('zustand') });
  const browser = await chromium.launch();
  res.chromium = browser.version();
  try {
    for (const name of Object.keys(SCENES)) {
      if (only.length && !only.includes(name)) continue;
      applyState(name);
      await startDev();
      try { await SCENES[name](browser); } catch (e) { console.log('scene failed', name, e.message.split('\n')[0]); }
      res.steps['dev_' + name] = { log: strip(dev.log).slice(-6000) };
      await stopDev();
    }
  } finally {
    await stopDev();
    await browser.close();
    applyState('final');
  }
  // terminal lines the README session printed (real runs, see INDEX.txt there)
  const cap = (f) => (fs.existsSync(path.join(CAPS, f)) ? strip(fs.readFileSync(path.join(CAPS, f), 'utf8')) : '');
  res.caps = {};
  for (const f of ['npm-install-zustand.txt', 'B-layout-usestate-dev.txt', 'B-layout-count-tsc.txt', 'F-start.log', 'F-start-curl.txt', 'G-start.log',
    'K-ctx-ls-noguard-dev.txt', 'T1-outside-dev.txt', 'T2-server-hook-dev.txt', 'final-build.log', 'final-cart-html.txt', 'G-build.log']) res.caps[f] = cap(f);
  fs.writeFileSync(RESF, JSON.stringify(res, null, 1));
  console.log('saved', RESF);
})();
