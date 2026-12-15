// Runs everything deck 106 (useOptimistic와 useTransition) shows on a real next-cafe and saves it to tools/out/res.json
// and tools/out/shots/.
// 1. PROJ is a next-cafe made by create-next-app 16.5.1 (recommended defaults, Cache Components on) with 105's end in it.
//    Each scene copies tools/start/ (106's end, or 105's end for the first scene) over app/, components/, data/ and then
//    one state of tools/pages/ (python3 tools/pages.py writes them) on top. data/menus.json goes back to its first value.
// 2. Each state gets a fresh `next dev -p PORT`; Chromium (Playwright) opens /admin at 760 x 620 css px, scale 2.
//    A click is a real click on the button. A MutationObserver in the page writes down when the row's text changes,
//    measured from the click (performance.now()); the POST /admin request is timed from the same click.
//    Screenshots are taken at fixed times after the click (written next to each shot in res.json as `at`).
// 3. The 2 s wait lives in the Server Action itself (tools/pages: naive, transition, slow, wrongflip, fail, msg), the
//    same line the lecture types. The network slow-down of the last scene (latency 600 ms via the Chrome DevTools
//    Protocol) exists only in this script.
// 4. The production scene runs `next build` and `next start -p PORT` on the msg state.
// Usage (chapter folder): python3 tools/pages.py && PROJ=~/next-cafe node tools/demo.js
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/home/claude/w/d106';
const PORT = process.env.PORT || '3106';
const BASE = 'http://localhost:' + PORT;
const START = path.join(__dirname, 'start');
const START105 = path.join(__dirname, '..', '..', '105-next-action-state', 'tools', 'start');
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
const VW = 760, VH = 620;
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0', NODE_USE_ENV_PROXY: '1' };
if (fs.existsSync('/root/.ccr/ca-bundle.crt')) ENV.NODE_EXTRA_CA_CERTS = '/root/.ccr/ca-bundle.crt';
const res = { scenes: {}, files: {} };
const MENUS0 = fs.readFileSync(path.join(START, 'data/menus.json'), 'utf8');

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

const KEEP = new Set(['app/globals.css']);
function applyState(name) {
  const base = name === 's105' ? START105 : START;
  const top = path.join(PAGES, name);
  const want = new Set([...walk(base), ...walk(top)]);
  const have = ['app', 'components', 'data'].flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.has(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  for (const f of walk(base)) {
    if (KEEP.has(f)) continue;
    fs.mkdirSync(path.dirname(path.join(PROJ, f)), { recursive: true });
    fs.copyFileSync(path.join(base, f), path.join(PROJ, f));
  }
  for (const f of walk(top)) fs.copyFileSync(path.join(top, f), path.join(PROJ, f));
  fs.writeFileSync(path.join(PROJ, 'data/menus.json'), MENUS0);
}
const menusNow = () => JSON.parse(fs.readFileSync(path.join(PROJ, 'data/menus.json'), 'utf8')).map((m) => [m.id, m.soldOut]);

// ---------- the server (only the process group this script started) ----------
let srv = null;
async function up(args, ready = 'Ready') {
  await down();
  const p = spawn('npx', ['next', ...args, '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '' };
  srv = box;
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 400 && !strip(srv.log).includes(ready); i++) await sleep(150);
  await sleep(400);
}
async function down() {
  if (!srv) return;
  try { process.kill(-srv.p.pid, 'SIGTERM'); } catch (e) {}
  srv = null;
  await sleep(1200);
}
const logAt = () => (srv ? srv.log.length : 0);
const logFrom = (at) => strip(srv.log.slice(at));

async function revalidate() {
  try { await (await fetch(BASE + '/api/revalidate/menus')).text(); } catch (e) {}
}

// ---------- the page ----------
// writes down, from the first click, each time a row of the list changes its text
async function watch(page) {
  await page.evaluate(() => {
    window.__clicks = []; window.__ev = [];
    const ul = document.querySelector('main ul');
    const snap = () => [...ul.querySelectorAll('li')].map((li) => li.innerText.replace(/\s*\n\s*/g, ' ').trim());
    let last = JSON.stringify(snap());
    new MutationObserver(() => {
      const s = JSON.stringify(snap());
      if (s !== last) { last = s; window.__ev.push({ t: performance.now() - window.__clicks[0], rows: JSON.parse(s) }); }
    }).observe(ul, { subtree: true, childList: true, characterData: true, attributes: true });
    document.addEventListener('pointerdown', () => window.__clicks.push(performance.now()), true);
  });
}
async function openAdmin(browser, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: VW, height: opts.h || VH }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const page = await ctx.newPage();
  const net = { reqs: [] };
  page.on('request', (r) => {
    if (r.method() === 'POST') net.reqs.push({ url: r.url(), start: Date.now(), headers: r.headers(), body: r.postData() });
  });
  page.on('requestfinished', async (r) => {
    if (r.method() !== 'POST') return;
    const it = net.reqs.find((x) => x.url === r.url() && !x.end);
    if (!it) return;
    it.end = Date.now();
    try { const resp = await r.response(); it.status = resp.status(); it.respHeaders = resp.headers(); it.resp = await resp.text(); } catch (e) {}
  });
  const msgs = [];
  page.on('console', (m) => msgs.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', (e) => msgs.push({ type: 'pageerror', text: e.message }));
  if (opts.latency) {
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: opts.latency, downloadThroughput: -1, uploadThroughput: -1 });
  }
  await page.goto(BASE + (opts.path || '/admin'), { waitUntil: 'load', timeout: 120000 });
  await sleep(opts.wait || 2500);
  if (!opts.raw) await watch(page);
  return { ctx, page, net, msgs };
}
async function rows(page) {
  return page.evaluate(() => [...document.querySelectorAll('main ul li')].map((li) => li.innerText.replace(/\s*\n\s*/g, ' ').trim()));
}
function btn(page, name) {
  return page.locator('main ul li', { hasText: name }).getByRole('button');
}
// clicks `name` at each time of `clickAt` (ms) and takes a screenshot at each time of `shots` ({name: ms}); all from the first click
async function play(sc, page, name, clickAt, shots, net) {
  const plan = [...clickAt.map((t) => ({ t, kind: 'click' })), ...Object.entries(shots).map(([n, t]) => ({ t, kind: 'shot', n }))].sort((a, b) => a.t - b.t);
  let t0 = null;
  sc.shots = {};
  for (const step of plan) {
    if (t0 !== null) { const wait = t0 + step.t - Date.now(); if (wait > 0) await sleep(wait); }
    if (step.kind === 'click') {
      if (t0 === null) t0 = Date.now();
      await btn(page, name).click();
    } else {
      const at = Date.now() - t0;
      await page.screenshot({ path: path.join(SHOTS, step.n + '.png') });
      sc.shots[step.n] = { at, rows: await rows(page) };
    }
  }
  sc.events = (await page.evaluate(() => window.__ev)).map((e) => ({ t: Math.round(e.t), rows: e.rows }));
  sc.requests = net.reqs.map((r) => ({ start: r.start - t0, end: r.end ? r.end - t0 : null, status: r.status, headers: r.headers, body: r.body, respHeaders: r.respHeaders, resp: r.resp }));
}

async function scene(browser, name, state, fn, opts = {}) {
  console.log('scene', name, state);
  if (state) { applyState(state); await up(['dev']); }
  else { fs.writeFileSync(path.join(PROJ, 'data/menus.json'), MENUS0); await revalidate(); }
  if (opts.menus) { fs.writeFileSync(path.join(PROJ, 'data/menus.json'), JSON.stringify(opts.menus, null, 2)); await revalidate(); }
  const at = logAt();
  const sc = { state };
  const w = await openAdmin(browser, opts);
  try { await fn(sc, w); } catch (e) { sc.error = String(e); console.log('  error', e.message); }
  await sleep(800);
  sc.console = w.msgs;
  await w.ctx.close();
  sc.dev = logFrom(at);
  sc.json = menusNow();
  res.scenes[name] = sc;
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: process.version, next: pkg('next'), react: pkg('react'), playwright: require('playwright/package.json').version });
  for (const f of ['components/SoldOutToggle.tsx', 'app/admin/actions.ts', 'app/admin/page.tsx', 'data/menus.ts', 'components/MenuForm.tsx', 'components/SubmitButton.tsx', 'data/menus.json'])
    res.files[f] = fs.readFileSync(path.join(START, f), 'utf8');
  res.files['105:app/admin/page.tsx'] = fs.readFileSync(path.join(START105, 'app/admin/page.tsx'), 'utf8');
  res.files['105:app/admin/actions.ts'] = fs.readFileSync(path.join(START105, 'app/admin/actions.ts'), 'utf8');
  for (const st of fs.readdirSync(PAGES)) for (const f of walk(path.join(PAGES, st))) res.files[st + ':' + f] = fs.readFileSync(path.join(PAGES, st, f), 'utf8');
  const browser = await chromium.launch();
  try {
    // 105's end: the list only says 품절
    await scene(browser, 's105', 's105', async (sc, { page }) => {
      await page.screenshot({ path: path.join(SHOTS, 's105.png') });
      sc.rows = await rows(page);
    }, { raw: true });

    // props only: nothing moves for 2 s
    await scene(browser, 'naive', 'naive', async (sc, { page, net }) => {
      await page.screenshot({ path: path.join(SHOTS, 'naive_0.png') });
      await play(sc, page, '라떼', [0], { naive_1: 1000, naive_2: 2600 }, net);
    });
    // clicked again because nothing moved: the second request leaves when the first answer is back
    await scene(browser, 'naive2', null, async (sc, { page, net }) => {
      await play(sc, page, '라떼', [0, 700], { naive2_1: 1200, naive2_2: 3200, naive2_3: 5200 }, net);
    });

    // useTransition: 저장하는 중 for 2 s, the button still waits
    await scene(browser, 'trans', 'transition', async (sc, { page, net }) => {
      await page.screenshot({ path: path.join(SHOTS, 'trans_0.png') });
      await play(sc, page, '라떼', [0], { trans_1: 1000, trans_2: 2600 }, net);
    });
    await scene(browser, 'trans2', null, async (sc, { page, net }) => {
      await play(sc, page, '라떼', [0, 700], { trans2_1: 1200, trans2_2: 3200, trans2_3: 5200 }, net);
    });

    // useOptimistic: the button moves at the click
    await scene(browser, 'opt', 'slow', async (sc, { page, net }) => {
      await page.screenshot({ path: path.join(SHOTS, 'opt_0.png') });
      await play(sc, page, '라떼', [0], { opt_1: 300, opt_2: 2600 }, net);
    });
    await scene(browser, 'opt2', null, async (sc, { page, net }) => {
      await play(sc, page, '라떼', [0, 700], { opt2_1: 400, opt2_2: 1200, opt2_3: 3200, opt2_4: 5200 }, net);
    });
    // the same two clicks when the code flips the props (!soldOut)
    await scene(browser, 'wrong2', 'wrongflip', async (sc, { page, net }) => {
      await play(sc, page, '라떼', [0, 700], { wrong2_1: 400, wrong2_2: 1200, wrong2_3: 3200, wrong2_4: 5200 }, net);
    });

    // the save fails: back to the old value and the message
    await scene(browser, 'fail', 'fail', async (sc, { page, net }) => {
      await page.screenshot({ path: path.join(SHOTS, 'fail_0.png') });
      await play(sc, page, '라떼', [0], { fail_1: 1000, fail_2: 3200 }, net);
    });

    // part 7: "use client" missing, the data file imported into the button
    for (const [nm, st] of [['noclient', 'noclient'], ['direct', 'direct']]) {
      await scene(browser, nm, st, async (sc, { page }) => {
        await sleep(1500);
        await page.screenshot({ path: path.join(SHOTS, nm + '.png') });
        sc.body = await page.evaluate(() => document.body.innerText.slice(0, 2000));
      }, { raw: true, h: 900, wait: 4000 });
    }
    // the trap: showing e.message (dev)
    await scene(browser, 'msgdev', 'msg', async (sc, { page, net }) => {
      await play(sc, page, '라떼', [0], { msgdev_1: 3200 }, net);
    });

    // part 8 on the final code (no wait)
    const SEASON = { id: 99, name: '시즌 메뉴', price: 6000, soldOut: false, image: '/images/new.jpg' };
    await scene(browser, 'gone', 'final', async (sc, { page, net }) => {
      await page.screenshot({ path: path.join(SHOTS, 'gone_0.png') });
      fs.writeFileSync(path.join(PROJ, 'data/menus.json'), MENUS0);   // someone else removed it meanwhile
      sc.removed = 99;
      await play(sc, page, '시즌 메뉴', [0], { gone_1: 1500 }, net);
    }, { menus: [...JSON.parse(MENUS0), SEASON], h: 700 });
    await scene(browser, 'mocha', null, async (sc, { page, net }) => {
      await play(sc, page, '모카', [0], { mocha_1: 1200 }, net);
      const ctx2 = await browser.newContext({ viewport: { width: VW, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
      const p2 = await ctx2.newPage();
      await p2.goto(BASE + '/menu', { waitUntil: 'load' }); await sleep(2500);
      const card = p2.locator('main div.rounded-xl', { hasText: '모카' });
      await card.screenshot({ path: path.join(SHOTS, 'mocha_menu.png') });
      sc.menuCard = await card.innerText();
      await ctx2.close();
    });
    // a slow network (latency 600 ms, set in this script only): the final toggle still moves at the click
    await scene(browser, 'slownet', null, async (sc, { page, net }) => {
      await play(sc, page, '아메리카노', [0], { slownet_1: 300, slownet_2: 2400 }, net);
    }, { latency: 600 });
    // the HTML the server sends: the form's hidden fields and the plain button
    res.adminHtml = await (await fetch(BASE + '/admin')).text();
    await down();

    // production: the same e.message trap after next build
    applyState('msg');
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    const b = spawnSync('npx', ['next', 'build'], { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 900000 });
    res.build = { code: b.status, out: strip((b.stdout || '') + (b.stderr || '')) };
    console.log('build', b.status);
    if (b.status === 0) {
      await up(['start']);
      const at = logAt();
      const sc = { state: 'msg' };
      const w = await openAdmin(browser);
      await play(sc, w.page, '라떼', [0], { msgprod_1: 3200 }, w.net);
      await sleep(800);
      sc.console = w.msgs;
      await w.ctx.close();
      sc.start = logFrom(0);
      sc.dev = logFrom(at);
      sc.json = menusNow();
      res.scenes.msgprod = sc;
      await down();
    }
  } finally {
    await browser.close();
    await down();
    applyState('final');
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    fs.mkdirSync(OUT, { recursive: true });
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
