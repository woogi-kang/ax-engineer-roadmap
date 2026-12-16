// Runs everything deck 107 (HTTP 요청 다시 보기와 쓰기 API) shows on a real next-cafe and saves it to tools/out/res.json
// and tools/out/shots/.
// 1. PROJ is a copy of the next-cafe the course builds (create-next-app 16.5.1, recommended defaults, Cache Components on).
//    USE (use.sh STATE PROJ) puts the code of a chapter's end state into it: 106 for the first scene (no orders API yet),
//    107 (this chapter's tools/start) for the rest. data/*.json go back to their first values each time.
// 2. The notice comes from 92's Python server on 127.0.0.1:8000 (left running, not started here).
// 3. Steps: 106 under `next dev` (POST to /api/menus and /api/orders), 107 under `next dev` (curl -i and curl -v, the
//    Console code run in real Chromium through the DevTools protocol the way the Console runs it (replMode), the traps,
//    the sold-out button clicked in Chromium with its request recorded, the same request sent by curl with Next-Action,
//    the admin form sent with JavaScript off, a POST with its return left out, request.json() without .catch, a broken
//    orders.json, axios), then `next build` twice (with and without connection()) and `next start` (the sold-out flow and
//    a hand-edited menus.json).
// The server runs on PORT (3107); every saved command and output says localhost:3000, the address students use.
// Usage (chapter folder): node tools/demo.js   (env: PROJ, USE, PORT, FONTMOCK, AXIOS_DIR)
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const PROJ = process.env.PROJ || '/home/claude/w/d107';
const USE = process.env.USE || '/home/claude/w/spine/tools/use.sh';
const PORT = process.env.PORT || '3107';
const FONTMOCK = process.env.FONTMOCK || '';          // NEXT_FONT_GOOGLE_MOCKED_RESPONSES file (the sandbox cannot reach Google Fonts)
const AXIOS_DIR = process.env.AXIOS_DIR || '';        // a folder with axios installed (npm install axios)
const ROOT = path.join(__dirname, 'root');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const NEXT = path.join(PROJ, 'node_modules', 'next', 'dist', 'bin', 'next');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[\?25[hl]/g, '').replace(/\x1b\[[0-9;]*[A-Za-z]/g, '').replace(/\r/g, '');
const shown = (s) => s.split(`localhost:${PORT}`).join('localhost:3000').split(`127.0.0.1:${PORT}`).join('127.0.0.1:3000').split(`:${PORT}`).join(':3000').split(`port ${PORT}`).join('port 3000');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' };
if (FONTMOCK) ENV.NEXT_FONT_GOOGLE_MOCKED_RESPONSES = FONTMOCK;
const res = { curl: {}, console: {}, log: {}, files: {}, shots: {} };
const NOPROXY = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/_proxy$/i.test(k)));   // curl as on a student's computer

function reset(stage) {
  spawnSync('bash', [USE, String(stage), PROJ], { stdio: 'ignore' });
  fs.copyFileSync(path.join(ROOT, 'next.config.ts'), path.join(PROJ, 'next.config.ts'));
}
const file = (f) => path.join(PROJ, f);
const read = (f) => fs.readFileSync(file(f), 'utf8');
const write = (f, s) => fs.writeFileSync(file(f), s);

// a shell command as the student types it (localhost:3000); runs against PORT, output saved with 3000
function sh(name, cmd) {
  // --no-progress-meter only stands in for the terminal (curl shows no meter when it prints to a terminal)
  const run = cmd.split('localhost:3000').join(`localhost:${PORT}`).replace(/^curl /, 'curl --no-progress-meter ');
  const r = spawnSync('bash', ['-c', run], { encoding: 'utf8', timeout: 60000, env: NOPROXY });
  const out = shown(strip(r.stdout || ''));
  const err = shown(strip(r.stderr || '')).split('\n').filter((l) => !/bytes data\]$/.test(l)).join('\n');
  if (name) res.curl[name] = { cmd, out, err };
  console.log('$', cmd.slice(0, 110), '\n  ', out.split('\n')[0]);
  return out;
}

// ---------- the Next server ----------
let srv = null;
async function up(mode) {
  const args = mode === 'dev' ? [NEXT, 'dev', '-p', PORT] : [NEXT, 'start', '-p', PORT];
  srv = { p: spawn('node', args, { cwd: PROJ, env: ENV, detached: true }), log: '' };
  srv.p.stdout.on('data', (d) => { srv.log += d; });
  srv.p.stderr.on('data', (d) => { srv.log += d; });
  for (let i = 0; i < 300 && !strip(srv.log).includes('Ready'); i++) await sleep(200);
  await sleep(500);
  return srv;
}
async function down() {
  if (!srv) return;
  try { process.kill(-srv.p.pid, 'SIGTERM'); } catch (e) {}
  for (let i = 0; i < 40; i++) {
    try { process.kill(srv.p.pid, 0); await sleep(150); } catch (e) { break; }
  }
  srv = null;
  await sleep(800);
}
const mark = () => srv.log.length;
async function logFrom(name, at, wait = 700) {
  await sleep(wait);
  const s = shown(strip(srv.log.slice(at)));
  res.log[name] = s;
  return s;
}

function build(name) {
  const r = spawnSync('node', [NEXT, 'build'], { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 900000 });
  res[name] = { code: r.status, out: shown(strip((r.stdout || '') + (r.stderr || ''))) };
  console.log(name, r.status);
}

function actionId(dev, exportName) {
  const m = JSON.parse(fs.readFileSync(path.join(PROJ, '.next', ...(dev ? ['dev'] : []), 'server', 'app', 'admin', 'page', 'server-reference-manifest.json'), 'utf8'));
  for (const [id, v] of Object.entries(m.node || {})) {
    if (v.exportedName === exportName || (v.filename || '').includes('actions') && v.exportedName === exportName) return id;
  }
  // older manifest shapes: search the text
  const txt = JSON.stringify(m);
  throw new Error('no action id for ' + exportName + ' in ' + txt.slice(0, 400));
}

// ---------- Chromium ----------
let browser;
async function newPage(opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', javaScriptEnabled: opts.js !== false });
  const page = await ctx.newPage();
  return { ctx, page };
}
async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOTS, name + '.png') });
  res.shots[name] = await page.evaluate(() => {
    const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
      const b = n.getBoundingClientRect();
      return { text: n.textContent.trim().slice(0, 60), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
    });
    return { url: location.href, h1: pick('h1'), li: pick('li'), button: pick('button'), p: pick('p'), input: pick('input'), pre: pick('pre'), body: document.body.innerText.slice(0, 1500), height: document.body.scrollHeight };
  });
  res.shots[name].url = shown(res.shots[name].url);
}

// Chrome's own short preview of a logged value ({id: 1, customer: '하늘', items: Array(2), …})
function prop(q) {
  if (q.type === 'string') return `'${q.value}'`;
  if (q.type === 'object') {
    if (q.subtype === 'null') return 'null';
    if (q.subtype === 'array') return q.value;
    return q.valuePreview ? fmtPrev(q.valuePreview) : '{…}';
  }
  return String(q.value);
}
function fmtPrev(p) {
  const arr = p.subtype === 'array';
  const parts = p.properties.map((q) => (arr ? '' : q.name + ': ') + prop(q));
  if (p.overflow) parts.push('…');
  if (arr) return `(${(p.description || '').replace(/\D/g, '')}) [${parts.join(', ')}]`;
  return `{${parts.join(', ')}}`;
}
function fmtArg(o) {
  if (o.type === 'string') return o.value;
  if (o.type === 'number' || o.type === 'boolean') return String(o.value);
  if (o.type === 'undefined') return 'undefined';
  if (o.subtype === 'null') return 'null';
  if (o.preview) return fmtPrev(o.preview);
  return o.description;
}

// run code the way the DevTools Console runs what you type (top-level await, replMode); record what the Console shows
async function consoleRun(name, page, code) {
  const cdp = await page.context().newCDPSession(page);
  const rows = [];
  cdp.on('Runtime.consoleAPICalled', (ev) => rows.push({ kind: ev.type === 'error' ? 'error' : 'log', text: ev.args.map(fmtArg).join(' ') }));
  cdp.on('Log.entryAdded', (ev) => {
    const m = ev.entry.text.match(/status of (\d+) \(([^)]*)\)/);
    rows.push({ kind: 'net', text: ev.entry.text, url: shown(ev.entry.url || ''), status: m ? +m[1] : null, statusText: m ? m[2] : '' });
  });
  const reqs = [];
  const onReq = (r) => { if (r.url().includes('/api/')) reqs.push({ method: r.method(), url: shown(r.url()), headers: JSON.parse(shown(JSON.stringify(r.headers()))), body: r.postData() }); };
  page.on('request', onReq);
  await cdp.send('Runtime.enable');
  await cdp.send('Log.enable');
  await sleep(300);
  rows.length = 0;
  const at = mark();
  const r = await cdp.send('Runtime.evaluate', { expression: code, replMode: true, awaitPromise: true, generatePreview: true, includeCommandLineAPI: true });
  await sleep(800);
  if (r.exceptionDetails) {
    const d = r.exceptionDetails.exception ? r.exceptionDetails.exception.description : r.exceptionDetails.text;
    rows.push({ kind: 'uncaught', text: 'Uncaught ' + d.split('\n')[0] });
  }
  page.off('request', onReq);
  res.console[name] = { code, rows, requests: reqs, log: await logFrom('console_' + name, at, 300) };
  console.log('console', name, rows.map((x) => x.text).join(' | ').slice(0, 300));
  await cdp.detach();
}

const PRACTICE = `const res = await fetch("/api/orders", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    customer: "하늘",
    items: [
      { menuId: 1, qty: 2 },
      { menuId: 3, qty: 1 },
    ],
  }),
});
const order = await res.json();
console.log(res.status, res.ok, order);

const patched = await fetch("/api/orders/1", {
  method: "PATCH",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ status: "완료" }),
});
console.log(patched.status, (await patched.json()).status);

const deleted = await fetch("/api/orders/1", { method: "DELETE" });
console.log(deleted.status, deleted.ok);

const bad = await fetch("/api/orders", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ customer: "하늘", items: [{ menuId: 1, qty: 0 }] }),
});
console.log(bad.status, bad.ok, await bad.json());`;

const ORDER = `{ customer: "바다", items: [{ menuId: 1, qty: 1 }] }`;
const TRAPS = {
  nostringify: `const res = await fetch("/api/orders", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: ${ORDER},
});
console.log(res.status, await res.json());`,
  nomethod: `const res = await fetch("/api/orders", {
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(${ORDER}),
});`,
  noheaders: `const res = await fetch("/api/orders", {
  method: "POST",
  body: JSON.stringify(${ORDER}),
});
console.log(res.status, (await res.json()).id);`,
  json204: `const res = await fetch("/api/orders/1", { method: "DELETE" });
console.log(res.status);
const data = await res.json();`,
  notfound: `const res = await fetch("/api/orders/99", { method: "DELETE" });
console.log(res.status, res.ok, await res.json());`,
  okcheck: `const res = await fetch("/api/orders/99", { method: "DELETE" });
if (!res.ok) {
  const { error } = await res.json();
  console.error(res.status, error);
}`,
};

const POST = (who, items) => `curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"${who}","items":${items}}'`;

(async () => {
  browser = await chromium.launch();
  let pg;

  // ===== 1. the app as 106 left it: no orders API =====
  reset(106);
  await up('dev');
  let at = mark();
  sh('before_menus', POST('하늘', '[{"menuId":1,"qty":2}]').replace('/api/orders', '/api/menus'));
  sh('before_orders', POST('하늘', '[{"menuId":1,"qty":2}]'));
  await logFrom('before', at, 1500);
  pg = await newPage();
  await pg.page.goto(`http://localhost:${PORT}/api/orders`, { waitUntil: 'load' });
  await sleep(1500);
  await shot(pg.page, 'before_404');
  await pg.ctx.close();
  await down();

  // ===== 2. this chapter's code under next dev =====
  reset(107);
  for (const f of ['data/orders.ts', 'app/api/orders/route.ts', 'app/api/orders/[id]/route.ts', 'app/admin/actions.ts', 'components/SoldOutToggle.tsx', 'components/MenuForm.tsx', 'data/menus.json', 'data/menus.ts'])
    res.files[f] = read(f);
  const MENUS = read('data/menus.json');
  await up('dev');
  res.devStart = shown(strip(srv.log));
  at = mark();
  sh('get_empty', 'curl -i http://localhost:3000/api/orders');
  await logFrom('get_empty', at);

  // Console practice (README order), in the tab that has localhost:3000 open
  pg = await newPage();
  await pg.page.goto(`http://localhost:${PORT}/`, { waitUntil: 'load' });
  await sleep(2500);
  await consoleRun('practice', pg.page, PRACTICE);
  sh('get_after_practice', 'curl -s http://localhost:3000/api/orders');

  // curl: the request and the response written out (-v), then the README's curl lines
  at = mark();
  sh('post_v', POST('하늘', '[{"menuId":1,"qty":2},{"menuId":3,"qty":1}]').replace('curl -i', 'curl -v'));
  sh('post_soldout', POST('바다', '[{"menuId":2,"qty":1}]'));
  sh('post_nomenu', POST('바다', '[{"menuId":9,"qty":1}]'));
  sh('post_zod', `curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{"customer":"","items":[]}'`);
  sh('patch_200', `curl -i -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"완료"}'`);
  sh('patch_400', `curl -i -X PATCH http://localhost:3000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"배달 중"}'`);
  sh('patch_404', `curl -i -X PATCH http://localhost:3000/api/orders/99 -H "Content-Type: application/json" -d '{"status":"완료"}'`);
  sh('post_price', POST('바다', '[{"menuId":4,"qty":1,"price":100}]'));
  sh('delete_204', 'curl -i -X DELETE http://localhost:3000/api/orders/2');
  sh('delete_404', 'curl -i -X DELETE http://localhost:3000/api/orders/2');
  sh('put_405', `curl -i -X PUT http://localhost:3000/api/orders -H "Content-Type: application/json" -d '{}'`);
  sh('get_id_405', 'curl -i http://localhost:3000/api/orders/1');
  sh('get_list', 'curl -i http://localhost:3000/api/orders');
  await logFrom('curl', at);
  write('data/orders.json', '[]');

  // traps in the Console (orders start from [] again)
  for (const [k, code] of Object.entries(TRAPS)) await consoleRun(k, pg.page, code);
  await pg.ctx.close();
  write('data/orders.json', '[]');

  // the sold-out button of 106, clicked in Chromium: the request it sends
  pg = await newPage();
  await pg.page.goto(`http://localhost:${PORT}/admin`, { waitUntil: 'load' });
  await sleep(2500);
  await shot(pg.page, 'admin_before');
  const actReqs = [];
  pg.page.on('request', (r) => { if (r.method() === 'POST') actReqs.push({ method: r.method(), url: shown(r.url()), headers: JSON.parse(shown(JSON.stringify(r.headers()))), body: r.postData() }); });
  const actRes = [];
  pg.page.on('response', async (r) => { if (r.request().method() === 'POST') actRes.push({ status: r.status(), headers: await r.allHeaders() }); });
  const mocha = pg.page.locator('li', { hasText: '모카' }).locator('button');
  at = mark();
  await mocha.click();
  await sleep(2500);
  await logFrom('click', at, 500);
  await shot(pg.page, 'admin_clicked');
  res.click = { requests: actReqs, responses: actRes, menus: JSON.parse(read('data/menus.json')).find((m) => m.id === 3) };
  await mocha.click();   // back to 판매 중
  await sleep(2500);
  await pg.ctx.close();
  write('data/menus.json', MENUS);

  // the same request from curl
  const devId = actionId(true, 'toggleSoldOut');
  res.devActionId = devId;
  const ACT = `curl -i -X POST http://localhost:3000/admin -H 'Origin: http://localhost:3000' -H "Next-Action: ${devId}" -H "Accept: text/x-component" -H "Content-Type: text/plain;charset=UTF-8" -d '[3]'`;
  at = mark();
  const actOut = sh(null, ACT);
  res.curl.action = { cmd: ACT, out: actOut.split('\n\n')[0], bodyHead: actOut.split('\n\n').slice(1).join('\n\n').slice(0, 300) };
  await logFrom('action_curl', at, 1000);
  res.actionMenus = JSON.parse(read('data/menus.json')).find((m) => m.id === 3);
  pg = await newPage();
  await pg.page.goto(`http://localhost:${PORT}/admin`, { waitUntil: 'load' });
  await sleep(2000);
  await shot(pg.page, 'admin_curl');
  await pg.ctx.close();
  sh(null, ACT);   // back to 판매 중
  write('data/menus.json', MENUS);
  await sleep(1000);

  // the admin form with JavaScript off: the browser's own POST
  pg = await newPage({ js: false });
  await pg.page.goto(`http://localhost:${PORT}/admin`, { waitUntil: 'load' });
  await sleep(1500);
  const formReqs = [];
  pg.page.on('request', (r) => { if (r.method() === 'POST') formReqs.push({ method: r.method(), url: shown(r.url()), headers: JSON.parse(shown(JSON.stringify(r.headers()))), body: (r.postData() || '').slice(0, 1500) }); });
  const formRes = [];
  pg.page.on('response', async (r) => { if (r.request().method() === 'POST') formRes.push({ status: r.status(), headers: await r.allHeaders() }); });
  await pg.page.fill('input[name=name]', '바닐라라떼');
  await pg.page.fill('input[name=price]', '5800');
  at = mark();
  await Promise.all([pg.page.waitForNavigation({ timeout: 30000 }).catch(() => null), pg.page.locator('form button[type=submit], form button').first().click()]);
  await sleep(2000);
  await logFrom('nojs', at, 500);
  await shot(pg.page, 'admin_nojs');
  res.nojs = { requests: formReqs, responses: formRes, menus: JSON.parse(read('data/menus.json')).map((m) => m.name) };
  await pg.ctx.close();
  write('data/menus.json', MENUS);

  // errors on the server side: return left out, request.json() without .catch, a broken orders.json
  const ROUTE = read('app/api/orders/route.ts');
  write('data/orders.json', '[]');
  write('app/api/orders/route.ts', ROUTE.replace('return Response.json(order, { status: 201 });', 'Response.json(order, { status: 201 });'));
  res.files.noreturn = read('app/api/orders/route.ts');
  await sleep(2500);
  at = mark();
  sh('noreturn', POST('하늘', '[{"menuId":1,"qty":1}]'));
  await logFrom('noreturn', at, 1200);
  sh('noreturn_get', 'curl -s http://localhost:3000/api/orders');
  write('app/api/orders/route.ts', ROUTE);
  write('data/orders.json', '[]');
  await sleep(2500);

  write('app/api/orders/route.ts', ROUTE.replace('await request.json().catch(() => null)', 'await request.json()'));
  await sleep(2500);
  at = mark();
  sh('nocatch', `curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '[object Object]'`);
  await logFrom('nocatch', at, 1200);
  write('app/api/orders/route.ts', ROUTE);
  await sleep(2500);
  sh('catch400', `curl -i -X POST http://localhost:3000/api/orders -H "Content-Type: application/json" -d '[object Object]'`);

  const BROKEN = '[\n  { "id": 1, "customer": "하늘", "items": [], "total": 0, "status": "완료", "createdAt": "2026-12-15T04:00:00.000Z" },\n]\n';
  write('data/orders.json', BROKEN);
  res.files.broken = BROKEN;
  at = mark();
  sh('broken', 'curl -i http://localhost:3000/api/orders');
  await logFrom('broken', at, 1200);
  write('data/orders.json', '[]');
  sh('fixed', 'curl -s http://localhost:3000/api/orders');

  if (AXIOS_DIR) {
    const ax = path.join(AXIOS_DIR, 'axios-run.mjs');
    fs.writeFileSync(ax, fs.readFileSync(path.join(__dirname, 'axios-run.mjs'), 'utf8'));
    const r = spawnSync('node', [ax], { cwd: AXIOS_DIR, env: { ...ENV, BASE: `http://localhost:${PORT}` }, encoding: 'utf8' });
    res.axios = { code: fs.readFileSync(path.join(__dirname, 'axios-run.mjs'), 'utf8'), out: strip(r.stdout + r.stderr), version: JSON.parse(fs.readFileSync(path.join(AXIOS_DIR, 'node_modules', 'axios', 'package.json'), 'utf8')).version };
    console.log('axios', res.axios.out);
  }
  write('data/orders.json', '[]');
  await down();

  // ===== 3. build and start =====
  reset(107);
  const R2 = read('app/api/orders/route.ts');
  write('app/api/orders/route.ts', R2.replace('import { connection } from "next/server";\n', '').replace('  await connection();\n', ''));
  build('buildNoConnection');
  write('app/api/orders/route.ts', R2);
  build('build');
  await up('start');
  res.startLog = shown(strip(srv.log));
  const buildId = actionId(false, 'toggleSoldOut');
  res.buildActionId = buildId;
  const ACT4 = `curl -i -X POST http://localhost:3000/admin -H 'Origin: http://localhost:3000' -H "Next-Action: ${buildId}" -H "Accept: text/x-component" -H "Content-Type: text/plain;charset=UTF-8" -d '[4]'`;
  at = mark();
  sh('s_post1', POST('하늘', '[{"menuId":4,"qty":1}]'));
  pg = await newPage();
  await pg.page.goto(`http://localhost:${PORT}/admin`, { waitUntil: 'load' });
  await sleep(1500);
  await shot(pg.page, 'start_admin_before');
  const mt = pg.page.locator('li', { hasText: '녹차' }).locator('button');
  await mt.click();
  await sleep(2500);
  await shot(pg.page, 'start_admin_soldout');
  await pg.ctx.close();
  res.startMenus = JSON.parse(read('data/menus.json')).find((m) => m.id === 4);
  sh('s_post2', POST('하늘', '[{"menuId":4,"qty":1}]'));
  // hand edit: soldOut back to false in the file, not through the button
  const m1 = read('data/menus.json');
  write('data/menus.json', m1.replace(/("name": "녹차",[^}]*"soldOut": )true/, '$1false'));
  res.files.handEdited = read('data/menus.json');
  sh('s_post3', POST('하늘', '[{"menuId":4,"qty":1}]'));
  sh('s_reval', 'curl -i http://localhost:3000/api/revalidate/menus');
  sh('s_post4', POST('하늘', '[{"menuId":4,"qty":1}]'));
  sh('s_action', ACT4);  // the same toggle by curl in start (build's own action id)
  await logFrom('start', at, 800);
  await down();
  reset(107);

  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  console.log('done');
})().catch(async (e) => { console.error(e); await down(); process.exit(1); });
