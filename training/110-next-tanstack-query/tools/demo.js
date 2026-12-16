// Runs everything deck 110 (TanStack Query 1, 읽기와 캐시) shows on a real next-cafe and saves it to tools/out/res.json
// and tools/out/shots/.
// 1. PROJ is next-cafe as 109 left it (create-next-app 16.5.1, recommended defaults, Cache Components on) with
//    @tanstack/react-query and @tanstack/react-query-devtools 5.108.7 installed. tools/start/ holds 110's end
//    (app/providers.tsx, app/orders/page.tsx, components/OrderBoard.tsx, lib/order-api.ts); tools/variants/NAME/ holds
//    the files one experiment changes on top of it (the useEffect boards, a typo in the address, the traps).
// 2. 92's cafe-server (python3 -m http.server 8000) must already run: Notice reads it.
// 3. Steps: useEffect that fetches once (a new order stays hidden until F5), the lesson's useQuery board (screens,
//    curl, the 5 s refetch in the dev log), Devtools, a counter tablet, two components on one key (useEffect vs useQuery),
//    staleTime 60 s and 0 without refetchInterval, a wrong address (three retries, then isError), the error traps (no
//    provider, no 'use client', fetchOrders in a server component), tsc on two type traps, then build and start.
// Every variant file went through Prettier 3.8.1. Usage (chapter folder): node tools/demo.js
// The dev and start servers run on PORT (3110 on the shared machine); the slides print 3000 instead.
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/home/claude/w/d110';
const PORT = process.env.PORT || '3110';
const BASE = `http://localhost:${PORT}`;
const START = path.join(__dirname, 'start');
const VARS = path.join(__dirname, 'variants');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
const ONLY = process.env.ONLY || '';   // ONLY=traps reruns step 6 on top of the saved res.json
if (!ONLY) fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0', TZ: 'Asia/Seoul' };
const res = { port: PORT, steps: {}, files: {}, variants: {} };
const ORDERS = path.join(PROJ, 'data/orders.json');

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

// ---------- the project files ----------
function apply(...names) {
  for (const d of ['app', 'components', 'lib']) {
    fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
    fs.cpSync(path.join(START, d), path.join(PROJ, d), { recursive: true });
  }
  for (const n of names) {
    for (const f of walk(path.join(VARS, n))) {
      fs.mkdirSync(path.dirname(path.join(PROJ, f)), { recursive: true });
      fs.copyFileSync(path.join(VARS, n, f), path.join(PROJ, f));
      res.variants[n + ':' + f] = fs.readFileSync(path.join(PROJ, f), 'utf8');
    }
  }
}
const setOrders = (list) => fs.writeFileSync(ORDERS, JSON.stringify(list, null, 2));

// ---------- the server, its log with times ----------
let srv = null;
async function up(cmd, fresh = true) {
  await down();
  if (fresh) fs.rmSync(path.join(PROJ, '.next', 'dev'), { recursive: true, force: true });
  const p = spawn(path.join(PROJ, 'node_modules/.bin/next'), [cmd, '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '', lines: [], t0: Date.now() };
  const take = (d) => {
    box.log += d;
    for (const l of strip(String(d)).split('\n')) if (l.trim()) box.lines.push({ t: (Date.now() - T0) / 1000, l });
  };
  p.stdout.on('data', take);
  p.stderr.on('data', take);
  for (let i = 0; i < 300 && !strip(box.log).includes('Ready'); i++) await sleep(100);
  await sleep(300);
  srv = box;
  return box;
}
async function down() {
  if (!srv) return;
  try { process.kill(-srv.p.pid, 'SIGTERM'); } catch (e) {}
  for (let i = 0; i < 50; i++) { try { process.kill(-srv.p.pid, 0); await sleep(100); } catch (e) { break; } }
  srv = null;
  await sleep(500);
}
const mark = () => srv.lines.length;
const since = (m) => srv.lines.slice(m);
let T0 = Date.now();

function curl(args) {
  const r = spawnSync('curl', ['-s', ...args], { encoding: 'utf8' });
  return r.stdout;
}
const post = (body) => curl(['-X', 'POST', `localhost:${PORT}/api/orders`, '-H', 'Content-Type: application/json', '-d', body]);
const patch = (id, body) => curl(['-X', 'PATCH', `localhost:${PORT}/api/orders/${id}`, '-H', 'Content-Type: application/json', '-d', body]);

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 60), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), p: pick('main p'), li: pick('main li'), a: pick('nav a'), body: document.body.scrollHeight };
}

async function snap(page, name) {
  await page.screenshot({ path: path.join(SHOTS, name + '.png') });
  const rec = { t: (Date.now() - T0) / 1000, dom: await page.evaluate(rects).catch(() => null), text: await page.evaluate(() => document.querySelector('main') ? document.querySelector('main').innerText : document.body.innerText.slice(0, 400)).catch(() => '') };
  res.steps[name] = rec;
  console.log(name, rec.t.toFixed(1) + 's', JSON.stringify(rec.text.slice(0, 70)));
  return rec;
}

async function waitText(page, text, ms = 20000) {
  const t = Date.now();
  while (Date.now() - t < ms) {
    if ((await page.evaluate(() => document.body.innerText).catch(() => '')).includes(text)) return true;
    await sleep(100);
  }
  return false;
}
async function waitLine(m, needle, ms = 12000) {
  const t = Date.now();
  while (Date.now() - t < ms) {
    const hit = srv.lines.slice(m).find((x) => x.l.includes(needle));
    if (hit) return hit;
    await sleep(50);
  }
  return null;
}

async function errShots(browser, name) {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR', timezoneId: 'Asia/Seoul' });
  const page = await ctx.newPage();
  const msgs = [];
  page.on('console', (m) => msgs.push({ type: m.type(), text: m.text() }));
  const m = mark();
  T0 = Date.now();
  await page.goto(BASE + '/orders').catch(() => {});
  await sleep(5000);
  // the dev overlay opens by itself on a runtime error, so this one shot holds the error dialog
  await page.screenshot({ path: path.join(SHOTS, name + '.png') });
  res.steps[name] = { console: msgs, log: since(m), text: await page.evaluate(() => document.body.innerText.slice(0, 1500)).catch(() => '') };
  console.log(name, res.steps[name].log.length, 'log lines');
  await ctx.close();
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: process.version, next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'),
                       query: pkg('@tanstack/react-query'), devtools: pkg('@tanstack/react-query-devtools'), zustand: pkg('zustand'),
                       prettier: execFileSync('prettier', ['--version']).toString().trim() });
  for (const f of walk(START)) if (/\.(tsx?|css)$/.test(f)) res.files[f] = fs.readFileSync(path.join(START, f), 'utf8');
  res.packageJson = fs.readFileSync(path.join(PROJ, 'package.json'), 'utf8');
  const capNpm = '/home/claude/w/r110/captures/npm-install.txt';   // npm install output from the README session
  if (fs.existsSync(capNpm)) fs.copyFileSync(capNpm, path.join(OUT, 'npm-install.txt'));
  const browser = await chromium.launch();
  const ctxOpts = { viewport: { width: 560, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR', timezoneId: 'Asia/Seoul' };
  try {
    if (ONLY === 'traps') {
      Object.assign(res, JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'), 'utf8')), { port: PORT });
      for (const v of ['no-provider', 'no-use-client', 'server-fetch']) {
        apply(v); setOrders([]);
        await up('dev');
        await errShots(browser, v);
      }
      return;
    }
    // ---- 1. why: a useEffect that fetches once ----
    apply('why'); setOrders([]);
    await up('dev');
    res.devStart = strip(srv.log);
    let ctx = await browser.newContext(ctxOpts);
    let page = await ctx.newPage();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await sleep(2500);
    await snap(page, 'why_empty');
    res.whyPost = post('{"customer":"하늘","items":[{"menuId":1,"qty":2}]}');
    await sleep(10000);
    await snap(page, 'why_after');
    await page.reload(); await sleep(2500);
    await snap(page, 'why_reload');
    await ctx.close();

    // ---- 2. the lesson's board ----
    apply(); setOrders([]);
    await up('dev');
    ctx = await browser.newContext(ctxOpts);
    page = await ctx.newPage();
    let m = mark();
    T0 = Date.now();
    await page.goto(BASE + '/orders');
    await waitText(page, '받아 왔어요');
    res.firstGet = await waitLine(m, 'GET /api/orders');
    await sleep(1500);
    await snap(page, 'orders_empty');
    res.devHtmlScripts = (curl([BASE + '/orders']).match(/[\w./-]*query-devtools[\w./-]*/g) || []);
    res.curlEmpty = curl([`localhost:${PORT}/api/orders`]);
    // POST just after a refetch: the screen keeps the old list until the next one
    const refetch = () => page.waitForResponse((r) => r.url().endsWith('/api/orders'), { timeout: 12000 });
    await refetch();
    await sleep(600);
    res.postHaneulAt = (Date.now() - T0) / 1000;
    res.postHaneul = post('{"customer":"하늘","items":[{"menuId":1,"qty":2}]}');
    await sleep(1200);
    await snap(page, 'poll_before');
    await refetch();
    res.pollHitAt = (Date.now() - T0) / 1000;
    await sleep(800);
    await snap(page, 'poll_after');
    res.curlOne = curl([`localhost:${PORT}/api/orders`]);
    res.postBada = post('{"customer":"바다","items":[{"menuId":3,"qty":1},{"menuId":4,"qty":1}]}');
    res.patchOne = patch(1, '{"status":"완료"}');
    await refetch();
    await sleep(800);
    await snap(page, 'orders_two');
    res.curlTwo = curl([`localhost:${PORT}/api/orders`]);
    m = mark();
    await sleep(16000);
    res.pollLog = since(m);
    res.curlGrep = (curl([`localhost:${PORT}/orders`]).match(/주문을 불러오는 중이에요/g) || []);
    res.devLesson = srv.lines;
    await ctx.close();

    // Devtools: the panel opened by its button, then the ["orders"] row
    ctx = await browser.newContext({ ...ctxOpts, viewport: { width: 1000, height: 720 } });
    page = await ctx.newPage();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요'); await sleep(1000);
    await snap(page, 'dt_closed');
    await page.click('button[aria-label="Open Tanstack query devtools"]');
    await sleep(1500);
    await snap(page, 'dt_open');
    const row = page.locator('[aria-label*="orders"], button:has-text("orders")').first();
    if (await row.count()) { await row.click(); await sleep(1200); }
    await snap(page, 'dt_detail');
    res.dtButtons = await page.evaluate(() => [...document.querySelectorAll('button')].map((b) => (b.getAttribute('aria-label') || b.textContent).slice(0, 50)));
    await ctx.close();


    // ---- 3. two components on the same data ----
    setOrders(JSON.parse(res.curlTwo));
    for (const v of ['twice-effect', 'twice-query']) {
      apply(v);
      await up('dev');
      ctx = await browser.newContext(ctxOpts);
      page = await ctx.newPage();
      T0 = Date.now();
      m = mark();
      await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요');
      await sleep(16000);
      await snap(page, v);
      res[v] = since(m);
      await ctx.close();
    }

    // ---- 4. staleTime without refetchInterval: 60 s, then 0 ----
    apply('no-interval'); setOrders([]);
    await up('dev');
    ctx = await browser.newContext(ctxOpts);
    page = await ctx.newPage();
    m = mark();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요');
    res.niFirst = await waitLine(m, 'GET /api/orders');
    await sleep(1500);
    await snap(page, 'ni_0');
    res.niPostAt = (Date.now() - T0) / 1000;
    res.niPost = post('{"customer":"하늘","items":[{"menuId":1,"qty":2}]}');
    await sleep(6000);
    await snap(page, 'ni_wait');
    await page.click('nav >> text=메뉴'); await sleep(3000);
    res.niAwayAt = (Date.now() - T0) / 1000;
    await page.click('nav >> text=주문 현황'); await sleep(800);
    await snap(page, 'ni_back');
    while ((Date.now() - T0) / 1000 < res.niFirst.t + 57.5) await sleep(200);
    await page.click('nav >> text=메뉴'); await sleep(3500);
    res.niAway2At = (Date.now() - T0) / 1000;
    await page.click('nav >> text=주문 현황'); await sleep(250);
    await snap(page, 'ni_back60_now');
    await sleep(1500);
    await snap(page, 'ni_back60');
    res.niLog = since(m);
    await ctx.close();

    apply('no-interval', 'stale-zero'); setOrders([]);
    await up('dev');
    ctx = await browser.newContext(ctxOpts);
    page = await ctx.newPage();
    m = mark();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요'); await sleep(1500);
    post('{"customer":"하늘","items":[{"menuId":1,"qty":2}]}');
    await page.click('nav >> text=메뉴'); await sleep(3000);
    await page.click('nav >> text=주문 현황'); await sleep(250);
    await snap(page, 'z_back_now');
    await sleep(1500);
    await snap(page, 'z_back');
    res.zLog = since(m);
    await ctx.close();

    // ---- 5. a wrong address: three more tries, then isError ----
    apply('typo'); setOrders([]);
    await up('dev');
    ctx = await browser.newContext(ctxOpts);
    page = await ctx.newPage();
    m = mark();
    T0 = Date.now();
    await page.goto(BASE + '/orders');
    await sleep(1500);
    await snap(page, 'typo_wait');
    await waitText(page, '불러오지 못했어요', 20000);
    res.typoErrAt = (Date.now() - T0) / 1000;
    await sleep(300);
    await snap(page, 'typo_err');
    res.typoLog = since(m);
    await ctx.close();

    // ---- 6. traps that stop the page ----
    for (const v of ['no-provider', 'no-use-client', 'server-fetch']) {
      apply(v); setOrders([]);
      await up('dev');
      await errShots(browser, v);
    }
    await down();

    // ---- 7. type traps (tsc) ----
    for (const v of [null, 'string-key', 'no-pending']) {
      v ? apply(v) : apply();
      const r = spawnSync(path.join(PROJ, 'node_modules/.bin/tsc'), ['--noEmit', '-p', '.'], { cwd: PROJ, encoding: 'utf8', env: ENV });
      res['tsc_' + (v || 'lesson')] = { code: r.status, out: strip(r.stdout + r.stderr) };
      console.log('tsc', v, r.status);
    }

    // ---- 8. build and start ----
    apply();
    setOrders(JSON.parse(res.curlTwo));
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    const b0 = Date.now();
    const br = spawnSync(path.join(PROJ, 'node_modules/.bin/next'), ['build'], { cwd: PROJ, encoding: 'utf8', env: ENV, timeout: 900000 });
    res.build = { code: br.status, out: strip(br.stdout + br.stderr), ms: Date.now() - b0 };
    console.log('build', br.status, res.build.ms + 'ms');
    const grepStatic = (dir, needle) => walk(path.join(PROJ, dir)).filter((f) => /\.(js|css|html)$/.test(f) && fs.readFileSync(path.join(PROJ, dir, f), 'utf8').includes(needle)).length;
    res.staticTsqd = grepStatic('.next/static', 'tsqd');
    await up('start', false);
    res.startLog = strip(srv.log);
    ctx = await browser.newContext(ctxOpts);
    page = await ctx.newPage();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요'); await sleep(1500);
    await snap(page, 'start_orders');
    res.startDtButton = await page.locator('button[aria-label="Open Tanstack query devtools"]').count();
    res.startHtmlDevtools = (curl([BASE + '/orders']).match(/query-devtools/g) || []).length;
    res.startGrep = (curl([`localhost:${PORT}/orders`]).match(/주문을 불러오는 중이에요/g) || []);
    await ctx.close();
    // the counter tablet: a landscape screen left open on npm start, orders coming in
    ctx = await browser.newContext({ ...ctxOpts, viewport: { width: 1024, height: 640 }, deviceScaleFactor: 1.5 });
    page = await ctx.newPage();
    T0 = Date.now();
    await page.goto(BASE + '/orders'); await waitText(page, '받아 왔어요'); await sleep(1000);
    await snap(page, 'tablet_before');
    patch(2, '{"status":"완료"}');
    for (const [c, it] of [['구름', '{"menuId":1,"qty":1}'], ['별', '{"menuId":1,"qty":1},{"menuId":4,"qty":2}'], ['나무', '{"menuId":3,"qty":3}']])
      post(`{"customer":"${c}","items":[${it}]}`);
    await page.waitForResponse((r) => r.url().endsWith('/api/orders'), { timeout: 12000 });
    await sleep(800);
    await snap(page, 'tablet');
    res.tabletOrders = curl([`localhost:${PORT}/api/orders`]);
    res.startTabletLog = strip(srv.log);
    await ctx.close();
    await down();
  } finally {
    await down();
    await browser.close();
    apply();
    setOrders([]);
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
