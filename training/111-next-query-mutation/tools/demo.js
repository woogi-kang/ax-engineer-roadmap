// Runs what deck 111 (TanStack Query 2: 쓰기와 서버에서 미리 받기) shows on a real next-cafe under `next dev` and saves it
// to tools/out/res.json and tools/out/shots/.
// PROJ is the next-cafe 110 left (Next.js 16.5.1, React 19.3.1, @tanstack/react-query 5.108.7). tools/start/ is copied
// over it, then each state of tools/pages/ (python3 tools/pages.py) on top. `next dev` must already run on PORT with
// its output going to DEVLOG; the dev server reloads each state by itself. data/orders.json is reset to the three
// orders of tools/out/orders.three.json (하늘, 바다, 구름, all 준비 중) before every scene.
// Browser scenes run in Playwright's Chromium at 560 x 900 css px, scale 2. An init script records, with
// performance.now(), every fetch the page makes (start and response) and every change of the order rows, so the
// timelines are what the browser did. Where a still picture of a short moment is needed, page.route() holds one
// request back for a while; res.json says which scene did that.
// Usage (chapter folder): python3 tools/pages.py && PROJ=... PORT=3111 DEVLOG=... node tools/demo.js
const { chromium } = require('playwright');
const fs = require('fs');
const { spawnSync } = require('child_process');
const path = require('path');
const PROJ = process.env.PROJ || '/home/claude/w/d111';
const PORT = process.env.PORT || '3111';
const DEVLOG = process.env.DEVLOG || '/home/claude/w/r111tools/dev.log';
const B = `http://localhost:${PORT}`;
const HERE = __dirname;
const PAGES = path.join(HERE, 'pages');
const START = path.join(HERE, 'start');
const OUT = path.join(HERE, 'out');
const SHOTS = path.join(OUT, 'shots');
const THREE = fs.readFileSync(path.join(OUT, 'orders.three.json'));
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const res = { scenes: {}, timelines: {}, html: {}, dev: {}, files: {}, rects: {} };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

let current = null;
async function state(name) {
  if (current === name) return;
  // tools/start first, then the state's files; .delete lists files to remove
  for (const f of walk(START)) {
    if (f === 'data/orders.json') continue;
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    if (!fs.existsSync(to) || !fs.readFileSync(to).equals(fs.readFileSync(path.join(START, f)))) fs.copyFileSync(path.join(START, f), to);
  }
  const dir = path.join(PAGES, name);
  for (const f of walk(dir)) {
    if (f === '.delete') {
      for (const g of fs.readFileSync(path.join(dir, f), 'utf8').split('\n').filter(Boolean)) fs.rmSync(path.join(PROJ, g), { force: true });
      continue;
    }
    fs.copyFileSync(path.join(dir, f), path.join(PROJ, f));
  }
  current = name;
  await sleep(1500);
  for (let i = 0; i < 3; i++) { try { await fetch(B + '/admin/orders'); } catch (e) {} await sleep(500); }
}

function reset() { fs.writeFileSync(path.join(PROJ, 'data', 'orders.json'), THREE); }
async function serverOrders() { return (await (await fetch(B + '/api/orders')).json()).map((o) => `${o.id}번 ${o.status}`); }
const devAt = () => fs.readFileSync(DEVLOG, 'utf8').length;
const devSince = (at) => strip(fs.readFileSync(DEVLOG, 'utf8').slice(at));

const INIT = () => {
  window.__log = [];
  const T = () => performance.now();
  const of = window.fetch;
  window.fetch = (u, i) => {
    const m = (i && i.method) || 'GET';
    window.__log.push([T(), 'send', `${m} ${u}`]);
    return of(u, i).then((r) => { window.__log.push([T(), 'recv', `${m} ${u} ${r.status}`]); return r; });
  };
  const rows = () => [...document.querySelectorAll('main li')].map((li) => {
    const id = (li.querySelector('.text-2xl') || {}).textContent;
    const b = li.querySelector('button');
    return { id, text: b ? b.textContent.trim() : li.textContent.replace(id || '', '').replace(/.*원/, '').trim(), button: !!b, disabled: b ? b.disabled : null };
  });
  let last = '';
  const look = () => { const r = rows(); const s = JSON.stringify(r); if (s !== last) { last = s; window.__log.push([T(), 'dom', r]); } };
  new MutationObserver(look).observe(document, { subtree: true, childList: true, characterData: true, attributes: true });
  document.addEventListener('click', () => window.__log.push([T(), 'click', '']), true);
};

let browser;
async function open(url, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: opts.h || 900 }, deviceScaleFactor: 2, locale: 'ko-KR', javaScriptEnabled: opts.js !== false });
  const page = await ctx.newPage();
  if (opts.js !== false) await page.addInitScript(INIT);
  const reqs = [];
  page.on('request', (r) => { if (r.url().includes('/api/')) reqs.push(`${r.method()} ${new URL(r.url()).pathname}`); });
  await page.goto(B + url, { waitUntil: 'load', timeout: 60000 });
  await sleep(opts.wait || 2000);
  return { ctx, page, reqs };
}
async function shot(page, name) {
  // the picture, and where its rows, buttons and status words sit (css px) so the slides can mark them
  await page.screenshot({ path: path.join(SHOTS, name + '.png') });
  res.rects[name] = await page.evaluate(() => {
    const r = (n) => { const b = n.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; };
    return {
      li: [...document.querySelectorAll('main li')].map((n) => ({ text: n.textContent.replace(/\s+/g, ' ').trim(), rect: r(n) })),
      button: [...document.querySelectorAll('main li button')].map((n) => ({ text: n.textContent.trim(), rect: r(n) })),
      status: [...document.querySelectorAll('main li span:last-child')].map((n) => ({ text: n.textContent.trim(), rect: r(n) })),
      h1: [...document.querySelectorAll('h1, main > p')].map((n) => ({ text: n.textContent.trim(), rect: r(n) })),
      body: document.body.scrollHeight,
    };
  });
}
const btn = (page, n) => page.locator('main li', { hasText: `${n}번` }).getByRole('button');

function hold(page, pattern, method, ms) {
  // holds the browser's request back for ms before sending it on (to photograph a short moment)
  return page.route(pattern, async (route) => {
    if (route.request().method() === method) await sleep(ms);
    await route.continue();
  });
}

async function timeline(name, n = 3) {
  // click 1번 and log what the page does; n runs, the first after a warm-up click
  await state(name);
  const runs = [];
  for (let k = -1; k < n; k++) {
    reset();
    const { ctx, page } = await open('/admin/orders');
    await page.evaluate(() => { window.__log = []; });
    const at = devAt();
    await btn(page, 1).click();
    await sleep(1500);
    const log = await page.evaluate(() => window.__log);
    const t0 = log.find((l) => l[1] === 'click')[0];
    if (k >= 0) runs.push({ log: log.map(([t, kind, v]) => [Math.round((t - t0) * 10) / 10, kind, v]), dev: devSince(at), server: await serverOrders() });
    await ctx.close();
  }
  res.timelines[name] = runs;
}

async function htmlOf(name) {
  await state(name);
  reset();
  const at = devAt();
  const h = await (await fetch(B + '/admin/orders')).text();
  await sleep(800);
  const count = (s) => h.split(s).length - 1;
  res.html[name] = {
    bytes: Buffer.byteLength(h), done: count('완료로 바꾸기'), haneul: count('하늘'), adminKey: count('admin-orders'),
    spans: h.match(/<span class="flex-1">[^/]*/g) || [], ul: (h.match(/<ul class="mt-6 space-y-3">(<\/ul>)?/) || [''])[0],
    order: (h.match(/주문을 불러오는 중이에요|완료로 바꾸기/g) || []), dev: devSince(at),
  };
  // the same questions asked with real curl and grep, as the slides show them (README writes port 3000)
  const U = `${B}/admin/orders`;
  const cmds = [
    `curl -s ${U} | grep -o "완료로 바꾸기" | wc -l`,
    `curl -s ${U} | grep -o "하늘" | wc -l`,
    `curl -s ${U} | grep -o "<span class=\\"flex-1\\">[^/]*"`,
    `curl -s ${U} | grep -o '<ul class="mt-6 space-y-3"></ul>'`,
    `curl -s ${U} | grep -o "admin-orders" | wc -l`,
    `curl -s ${U} | grep -o "주문을 불러오는 중이에요\\|완료로 바꾸기"`,
  ];
  res.html[name].curl = cmds.map((c) => {
    const r = spawnSync('bash', ['-c', c], { encoding: 'utf8' });
    return { cmd: c.replace(B, 'http://localhost:3000'), out: r.stdout };
  });
}

(async () => {
  browser = await chromium.launch();
  res.files['components/OrderAdmin.tsx'] = fs.readFileSync(path.join(START, 'components/OrderAdmin.tsx'), 'utf8');
  res.files['app/admin/orders/page.tsx'] = fs.readFileSync(path.join(START, 'app/admin/orders/page.tsx'), 'utf8');
  res.files['lib/order-api.ts'] = fs.readFileSync(path.join(START, 'lib/order-api.ts'), 'utf8');
  for (const s of fs.readdirSync(PAGES)) for (const f of walk(path.join(PAGES, s))) if (f !== '.delete') res.files[`${s}:${f}`] = fs.readFileSync(path.join(PAGES, s, f), 'utf8');

  // ---- part 1: the read-only board of 110 and a button that only calls the API
  await state('start');
  reset();
  { const { ctx, page } = await open('/orders'); await shot(page, 'orders_before'); await ctx.close(); }
  await state('plain');
  reset();
  {
    const { ctx, page, reqs } = await open('/admin/orders');
    await shot(page, 'plain_before');
    const at = devAt(); reqs.length = 0;
    await btn(page, 1).click();
    await sleep(2000);
    await shot(page, 'plain_after');
    res.scenes.plain = { reqs: [...reqs], dev: devSince(at), server: await serverOrders(), log: await page.evaluate(() => window.__log.filter((l) => l[1] !== 'dom' || true).map((l) => [Math.round(l[0]), l[1], l[2]])) };
    await ctx.close();
  }

  // ---- part 2: useMutation alone, then with onSuccess
  await state('noinv');
  reset();
  {
    const { ctx, page, reqs } = await open('/admin/orders');
    await hold(page, '**/api/orders/1', 'PATCH', 1500);
    reqs.length = 0;
    await btn(page, 1).click();
    await sleep(600);
    await shot(page, 'noinv_pending');
    await sleep(2400);
    await shot(page, 'noinv_after');
    res.scenes.noinv = { held: 'PATCH 1500ms', reqs: [...reqs], server: await serverOrders() };
    await ctx.close();
  }
  await state('start');
  reset();
  {
    const { ctx, page, reqs } = await open('/admin/orders');
    await shot(page, 'admin_start');
    await hold(page, '**/api/orders/1', 'PATCH', 1500);
    reqs.length = 0;
    await btn(page, 1).click();
    await sleep(600);
    await shot(page, 'fixed_pending');
    await sleep(2400);
    await shot(page, 'fixed_after');
    res.scenes.fixed = { held: 'PATCH 1500ms', reqs: [...reqs], server: await serverOrders() };
    // the same tab moves to /orders by the nav link
    reqs.length = 0;
    await page.getByRole('link', { name: '주문 현황' }).click();
    await sleep(1500);
    await shot(page, 'orders_after');
    res.scenes.navOrders = { reqs: [...reqs], url: page.url().replace(B, '') };
    await ctx.close();
  }
  await timeline('start');

  // ---- the old shape: onSuccess with a block body
  await timeline('block');
  for (const name of ['block', 'start']) {
    await state(name);
    reset();
    const { ctx, page } = await open('/admin/orders');
    await hold(page, '**/api/orders', 'GET', 1500);
    await page.evaluate(() => { window.__log = []; });
    await btn(page, 1).click();
    await sleep(500);
    await shot(page, `gap_${name}`);
    await sleep(2500);
    const log = await page.evaluate(() => window.__log);
    const t0 = log.find((l) => l[1] === 'click')[0];
    res.scenes[`gap_${name}`] = { held: 'GET 1500ms', log: log.map(([t, k, v]) => [Math.round(t - t0), k, v]) };
    await ctx.close();
  }

  // ---- a key typo
  await timeline('wrongkey', 1);
  await state('wrongkey');
  reset();
  { const { ctx, page } = await open('/admin/orders'); await btn(page, 1).click(); await sleep(2000); await shot(page, 'wrongkey_after'); await ctx.close(); }

  // ---- the order was deleted from another screen, then the button is pressed
  await state('iserror');
  reset();
  {
    const { ctx, page } = await open('/admin/orders');
    const del = await fetch(B + '/api/orders/2', { method: 'DELETE' });
    const at = devAt();
    await btn(page, 2).click();
    await sleep(2000);
    await shot(page, 'iserror_after');
    res.scenes.iserror = { del: del.status, dev: devSince(at), log: await page.evaluate(() => window.__log.map((l) => [Math.round(l[0]), l[1], l[2]])) };
    await ctx.close();
  }

  // ---- does the browser fetch again right after the server's prefetch?
  for (const name of ['start', 'stale0', 'noprefetch']) {
    await state(name);
    reset();
    const { ctx, reqs } = await open('/admin/orders', { wait: 3000 });
    res.scenes[`load_${name}`] = { reqs: [...reqs] };
    await ctx.close();
  }

  // ---- the first HTML (curl-like counts), and the first screen while the browser's own GET /api/orders is held 3 s
  for (const name of ['start', 'noprefetch', 'fetchorders', 'keymismatch']) {
    await htmlOf(name);
    const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    const reqs = [];
    page.on('request', (r) => { if (r.url().includes('/api/')) reqs.push(`${r.method()} ${new URL(r.url()).pathname}`); });
    await hold(page, '**/api/orders', 'GET', 3000);
    await page.goto(B + '/admin/orders', { waitUntil: 'load', timeout: 60000 });
    await sleep(1000);
    await shot(page, `first_${name}`);
    await sleep(2500);
    res.scenes[`first_${name}`] = { held: 'GET 3000ms', reqs: [...reqs] };
    await ctx.close();
  }
  await htmlOf('noloading');

  // ---- two screens: the kitchen tablet presses the button, the counter shows /orders
  await state('start');
  reset();
  {
    const k = await open('/admin/orders');
    const c = await open('/orders');
    await shot(c.page, 'counter_before');
    const t0 = Date.now();
    await btn(k.page, 1).click();
    let seen = null;
    for (let i = 0; i < 80 && seen === null; i++) {
      await sleep(100);
      const s = await c.page.locator('main li', { hasText: '1번' }).textContent();
      if (s.includes('완료')) seen = Date.now() - t0;
    }
    await sleep(300);
    await shot(k.page, 'kitchen_after');
    await shot(c.page, 'counter_after');
    res.scenes.tablets = { counterMs: seen };
    await k.ctx.close(); await c.ctx.close();
  }

  await state('start');
  reset();
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  console.log('done', Object.keys(res.scenes).length, 'scenes');
})().catch(async (e) => { console.error(e); try { await state('start'); reset(); } catch (_) {} process.exit(1); });
