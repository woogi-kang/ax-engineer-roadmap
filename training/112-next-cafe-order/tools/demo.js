// Runs everything deck 112 (미니 프로젝트, 카페 주문 앱) shows on a real next-cafe and saves it to tools/out/res.json and
// tools/out/shots/.
// 1. PROJ is the project 95 made (create-next-app 16.5.1, recommended defaults) with zod, zustand and
//    @tanstack/react-query installed, next.config.ts from tools/root and .env.local (102). Its app/, components/, data/,
//    stores/, lib/ are replaced by ../111-next-query-mutation/tools/start (the start) or tools/start (this chapter's end).
// 2. 92's python server must already answer on localhost:8000 (the notice); this script does not start or stop it.
// 3. Steps: 111's /cart with a full cart (no order button); then 112 under `next dev`: the customer's whole flow in a
//    real Chromium (search, + buttons, empty name, the order, the pending button, /orders, /admin/orders), the hidden
//    field changed the way DevTools would (a price, a value that is not JSON), mocha sold out while it sits in the cart,
//    placeOrder called with curl (tools/action.sh), POST /api/orders for the comparison; then the traps as builds
//    (no "use server", a sync export, the array in the hidden field) and String(array) under dev; then the last build.
// Usage (chapter folder): PROJ=~/next-cafe PORT=3112 node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || path.join(process.env.HOME, 'next-cafe');
const PORT = process.env.PORT || '3000';
const BASE = `http://localhost:${PORT}`;
const START = path.join(__dirname, 'start');
const START111 = path.join(__dirname, '..', '..', '111-next-query-mutation', 'tools', 'start');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;?]*[A-Za-z]/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' };
const res = { steps: {}, files: {}, actions: {}, builds: {} };
const DIRS = ['app', 'components', 'data', 'stores', 'lib'];

function applyStart(dir) {
  const css = fs.readFileSync(path.join(PROJ, 'app/globals.css'));
  for (const d of DIRS) fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
  for (const d of DIRS) if (fs.existsSync(path.join(dir, d))) fs.cpSync(path.join(dir, d), path.join(PROJ, d), { recursive: true });
  fs.writeFileSync(path.join(PROJ, 'app/globals.css'), css);
}
const rd = (f) => fs.readFileSync(path.join(PROJ, f), 'utf8');
const wr = (f, s) => fs.writeFileSync(path.join(PROJ, f), s);
function edit(f, from, to) {
  const s = rd(f);
  if (!s.includes(from)) throw new Error(`${f}: not found: ${from}`);
  wr(f, s.replace(from, to));
  return rd(f);
}

// ---------- processes (only the ones this script starts) ----------
async function dev() {
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const p = spawn('npx', ['next', 'dev', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '' };
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 400 && !strip(box.log).includes('Ready'); i++) await sleep(150);
  await sleep(500);
  return box;
}
async function stop(box) { try { process.kill(-box.p.pid, 'SIGTERM'); } catch (e) {} await sleep(1500); }
function build(name) {
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const t0 = Date.now();
  const r = spawnSync('npx', ['next', 'build'], { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 900000 });
  res.builds[name] = { code: r.status, out: strip((r.stdout || '') + (r.stderr || '')), ms: Date.now() - t0 };
  console.log('build', name, r.status, Date.now() - t0 + 'ms');
}
function action(name, ...args) {
  const r = spawnSync('bash', [path.join(__dirname, 'action.sh'), ...args], { env: { ...ENV, PORT, PROJ }, encoding: 'utf8' });
  res.actions[name] = { args, out: strip(r.stdout + r.stderr) };
  console.log('action', name, res.actions[name].out.trim().slice(0, 160));
}
async function curl(name, args) {
  const r = spawnSync('curl', ['-s', ...args], { encoding: 'utf8' });
  res.actions[name] = { args, out: r.stdout };
}

// ---------- browser ----------
function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: (n.innerText || n.value || n.placeholder || '').trim().slice(0, 60), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), button: pick('button'), a: pick('a'), input: pick('input'), li: pick('li'), span: pick('span'), body: document.body.scrollHeight };
}
async function snap(page, name, extra = {}) {
  await sleep(extra.wait ?? 600);
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: true });
  const rec = { url: page.url(), dom: await page.evaluate(rects), text: await page.evaluate(() => document.querySelector('main')?.innerText ?? ''),
                nav: await page.evaluate(() => document.querySelector('nav')?.innerText ?? ''),
                cart: await page.evaluate(() => localStorage.getItem('cart')),
                hidden: await page.evaluate(() => document.querySelector('input[name="items"]')?.value ?? null), ...extra };
  delete rec.wait;
  res.steps[name] = rec;
  console.log('shot', name, rec.url, JSON.stringify(rec.text).slice(0, 120));
}
async function plus(page, menu, n) {
  const card = page.locator('div.rounded-xl', { has: page.locator('h2', { hasText: menu }) });
  for (let i = 0; i < n; i++) { await card.getByRole('button', { name: '+' }).click(); await sleep(250); }
}
async function newPage(browser) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', timezoneId: 'Asia/Seoul' });
  const page = await ctx.newPage();
  page.on('response', async (r) => {
    if (r.request().method() === 'POST' && r.url().startsWith(BASE + '/cart')) {
      try { (res.cartPosts ||= []).push({ status: r.status(), headers: r.request().headers()['next-action'] ? 'Next-Action' : '', body: await r.text() }); } catch (e) {}
    }
  });
  return { ctx, page };
}
async function order(page, name) {
  await page.getByPlaceholder('주문하는 분 이름').fill(name);
  await page.getByRole('button', { name: '주문하기' }).click();
}
const devAt = (box) => strip(box.log).length;

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: process.version, next: pkg('next'), react: pkg('react'), zod: pkg('zod'), zustand: pkg('zustand'), query: pkg('@tanstack/react-query'), typescript: pkg('typescript') });
  const browser = await chromium.launch();
  let box = null;
  try {
    // ---- 111: the cart has coffee in it and no way to order ----
    applyStart(START111);
    box = await dev();
    {
      const { ctx, page } = await newPage(browser);
      await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
      await plus(page, '아메리카노', 2); await plus(page, '모카', 1);
      await page.getByRole('link', { name: /장바구니/ }).click();
      await page.waitForURL('**/cart'); await page.getByText('합계').waitFor();
      await snap(page, 'cart111', { wait: 1200 });
      await ctx.close();
    }
    await stop(box);

    // ---- 112 under next dev ----
    applyStart(START);
    for (const f of ['app/cart/actions.ts', 'components/OrderForm.tsx', 'app/cart/page.tsx', 'data/orders.ts', 'data/menus.ts', 'app/api/orders/route.ts',
                     'components/QtyButton.tsx', 'components/CartCount.tsx', 'components/CartList.tsx', 'components/MenuFilter.tsx', 'components/OrderBoard.tsx',
                     'components/OrderAdmin.tsx', 'lib/order-api.ts', 'stores/cart-store.ts', 'app/menu/page.tsx', 'app/admin/actions.ts', 'components/SoldOutToggle.tsx', 'app/api/orders/[id]/route.ts'])
      res.files[f] = rd(f);
    box = await dev();
    const { ctx, page } = await newPage(browser);
    await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
    await snap(page, 'menu', { wait: 1200 });
    await page.getByPlaceholder('메뉴 이름으로 찾기').fill('카');
    await page.waitForURL(/q=/); await sleep(800);
    await snap(page, 'menu_q', { wait: 800 });
    await plus(page, '아메리카노', 2); await plus(page, '모카', 1);
    await snap(page, 'menu_q3');
    await page.getByRole('link', { name: /장바구니/ }).click();
    await page.waitForURL('**/cart'); await page.getByText('합계').waitFor();
    await snap(page, 'cart3', { wait: 1000, hiddenHtml: await page.evaluate(() => document.querySelector('input[name="items"]').outerHTML) });
    await page.getByRole('button', { name: '주문하기' }).click();
    await page.getByText('주문하는 분 이름을 적어 주세요').waitFor();
    await snap(page, 'cart_noname');
    // the pending button: the action's request is held back 1.5 s (a slow network), the page is not touched
    await page.route('**/cart', async (route) => { if (route.request().method() === 'POST') await sleep(1500); await route.continue(); });
    let at = devAt(box);
    await order(page, '하늘');
    await sleep(500);
    await snap(page, 'cart_pending', { wait: 0 });
    await page.getByText('1번 주문을 받았어요').waitFor();
    await page.unroute('**/cart');
    await snap(page, 'cart_done', { wait: 1200 });
    res.devOrder = strip(box.log).slice(at);
    res.ordersAfter1 = rd('data/orders.json');
    await curl('get1', [BASE + '/api/orders']);
    await page.getByRole('link', { name: '주문 현황 보기' }).click();
    await page.waitForURL('**/orders'); await page.getByText('1번', { exact: true }).waitFor();
    await snap(page, 'orders1', { wait: 800 });

    // the shop marks order 1 done; the customer's /orders follows within 5 s
    const adm = await newPage(browser);
    await adm.page.goto(BASE + '/admin/orders', { waitUntil: 'networkidle' });
    await snap(adm.page, 'admin1', { wait: 800 });
    at = devAt(box);
    const t0 = Date.now();
    await adm.page.getByRole('button', { name: '완료로 바꾸기' }).click();
    await adm.page.locator('span', { hasText: /^완료$/ }).waitFor();
    await snap(adm.page, 'admin2', { wait: 500 });
    await page.locator('li span', { hasText: /^완료$/ }).waitFor({ timeout: 8000 });
    res.followMs = Date.now() - t0;
    await snap(page, 'orders2', { wait: 300 });
    res.devPatch = strip(box.log).slice(at);

    // a price changed in the hidden field (what DevTools' Elements panel would do), sent from the page
    await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
    await plus(page, '아메리카노', 2);
    await page.goto(BASE + '/cart', { waitUntil: 'networkidle' }); await page.getByText('합계').waitFor();
    res.tamperBefore = await page.evaluate(() => document.querySelector('input[name="items"]').value);
    const fake = JSON.stringify([{ menuId: 1, qty: 2, name: '아메리카노', price: 100 }]);
    await page.evaluate((v) => { document.querySelector('input[name="items"]').value = v; }, fake);
    res.tamperSent = fake;
    await snap(page, 'cart_tamper', { wait: 300 });
    await order(page, '바다');
    await page.getByText('2번 주문을 받았어요').waitFor();
    await snap(page, 'cart_tamper_done', { wait: 800 });
    res.ordersAfter2 = rd('data/orders.json');

    // a value that is not JSON in the hidden field
    await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
    await plus(page, '녹차', 1);
    await page.goto(BASE + '/cart', { waitUntil: 'networkidle' }); await page.getByText('합계').waitFor();
    await page.evaluate(() => { document.querySelector('input[name="items"]').value = 'abc'; });
    await order(page, '하늘');
    await page.getByText('장바구니 내용을 읽지 못했어요').waitFor();
    await snap(page, 'cart_bad', { wait: 600 });
    await page.getByRole('button', { name: '비우기' }).click();

    // mocha is sold out while it sits in the cart
    await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
    await plus(page, '모카', 1);
    await adm.page.goto(BASE + '/admin', { waitUntil: 'networkidle' });
    const mochaBtn = adm.page.locator('li', { hasText: '모카' }).getByRole('button');
    await mochaBtn.click();
    await adm.page.getByText('저장하는 중').waitFor({ state: 'detached', timeout: 10000 }).catch(() => {});
    await sleep(1500);
    await snap(adm.page, 'admin_mocha', { wait: 300 });
    res.menusSoldMocha = rd('data/menus.json');
    await page.goto(BASE + '/cart', { waitUntil: 'networkidle' }); await page.getByText('합계').waitFor();
    await snap(page, 'cart_mocha', { wait: 500 });
    await order(page, '하늘');
    await page.getByText('모카는 지금 품절이에요').waitFor();
    await snap(page, 'cart_mocha_err', { wait: 600 });
    await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
    await snap(page, 'menu_mocha', { wait: 800 });
    await adm.page.reload({ waitUntil: 'networkidle' });
    await adm.page.locator('li', { hasText: '모카' }).getByRole('button').click();
    await sleep(2000);
    await adm.ctx.close();
    await ctx.close();

    // placeOrder called the way the page's JS calls it (Next-Action), the results the page receives as state
    action('empty', 'place', '[]', '하늘');
    action('noname', 'place', '[{"menuId":1,"qty":2}]', '');
    action('space', 'place', '[{"menuId":1,"qty":2}]', '   ');
    action('bad', 'place', 'abc', '하늘');
    action('objobj', 'place', '[object Object]', '하늘');
    action('latte', 'place', '[{"menuId":2,"qty":1},{"menuId":3,"qty":1}]', '바다');
    // the Route Handler 107 made, the same addOrder
    await curl('post_ok', ['-i', '-X', 'POST', BASE + '/api/orders', '-H', 'Content-Type: application/json', '-d', '{"customer":"바다","items":[{"menuId":4,"qty":1}]}']);
    await curl('post_bad', ['-i', '-X', 'POST', BASE + '/api/orders', '-H', 'Content-Type: application/json', '-d', '{"customer":"바다","items":[]}']);
    await curl('getAll', [BASE + '/api/orders']);
    res.ordersEnd = rd('data/orders.json');
    res.devLog = strip(box.log);
    await stop(box); box = null;

    // ---- the traps ----
    const AC = 'app/cart/actions.ts', OF = 'components/OrderForm.tsx';
    res.trapNoUseServer = edit(AC, '"use server";\n\n', '');
    build('noUseServer');
    applyStart(START);
    res.trapSync = edit(AC, 'function readItems(', 'export function emptyState(): OrderFormState {\n  return { message: "" };\n}\n\nfunction readItems(');
    res.trapSyncForm = edit(OF, 'import { placeOrder, type OrderFormState } from "@/app/cart/actions";', 'import { emptyState, placeOrder } from "@/app/cart/actions";');
    edit(OF, 'const initialState: OrderFormState = { message: "" };\n\n', '');
    res.trapSyncForm = edit(OF, 'useActionState(placeOrder, initialState)', 'useActionState(placeOrder, emptyState())');
    build('syncExport');
    applyStart(START);
    const STR = 'value={JSON.stringify(\n          items.map((i) => ({ menuId: i.menuId, qty: i.qty })),\n        )}';
    res.trapArray = edit(OF, STR, 'value={items.map((i) => ({ menuId: i.menuId, qty: i.qty }))}');
    build('array');
    applyStart(START);
    res.trapString = edit(OF, STR, 'value={String(items.map((i) => ({ menuId: i.menuId, qty: i.qty })))}');
    box = await dev();
    {
      const { ctx, page } = await newPage(browser);
      await page.goto(BASE + '/menu', { waitUntil: 'networkidle' });
      await plus(page, '아메리카노', 1);
      await page.goto(BASE + '/cart', { waitUntil: 'networkidle' }); await page.getByText('합계').waitFor();
      await order(page, '하늘');
      await page.getByText('장바구니 내용을 읽지 못했어요').waitFor();
      await snap(page, 'cart_objobj', { wait: 600 });
      await ctx.close();
    }
    res.devString = strip(box.log);
    await stop(box); box = null;

    // ---- the end: build ----
    applyStart(START);
    build('final');
  } finally {
    if (box) await stop(box);
    await browser.close();
    applyStart(START);
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
