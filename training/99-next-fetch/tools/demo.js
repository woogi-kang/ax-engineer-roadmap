// Runs every next-cafe state of the deck (99) in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made: `npx create-next-app@latest next-cafe` with the
//    recommended defaults (Next.js 16.5.1: TypeScript, ESLint, Tailwind CSS, App Router, Cache Components on).
// 2. For each state in tools/pages/ the files under app/, components/ and data/ are replaced by the state's files,
//    Prettier 3.8.1 saves them the way VS Code does, and `npx tsc --noEmit` reports what VS Code underlines in red.
// 3. One `npm run dev` (Turbopack) serves the project at http://localhost:3000. ~/cafe-server is served on port 8000
//    by `python3 -m http.server 8000` (92), by tools/slow_server.py (the same server answering three seconds late) or
//    not at all (server off). Chromium (Playwright, Korean locale) opens each shot fresh at 560 css px wide, takes 2x
//    screenshots, keeps console messages, page errors, requests, the dev server's and the Python server's new lines,
//    the page source the server sent, and, when a shot asks, opens the Next.js dev overlay ("1 Issue") and saves it.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const API = process.env.API || '/Users/haneul/cafe-server';
const TPL = process.env.TPL || '/tmp/w/tpl';       // globals.css and favicon.ico as create-next-app wrote them
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';   // Node.js 26.14.0, the class version
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
if (!process.argv[2]) fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const ONLY = process.argv[2] ? process.argv[2].split(',') : null;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const ENV = { ...process.env, PATH: NODEBIN + ':' + process.env.PATH, NEXT_TELEMETRY_DISABLED: '1' };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), button: pick('button'), input: pick('input'), li: pick('li'), a: pick('a'),
           card: pick('div.rounded-2xl'), body: document.body.scrollHeight };
}

// ---------- the Python server on port 8000 ----------
let py = null, pyLog = '';
async function server(mode) {
  if (py && py.mode === mode) return;
  if (py) {
    try { process.kill(-py.p.pid, 'SIGTERM'); } catch (e) {}
    py = null;
    await sleep(600);
  }
  if (mode === 'off') return;
  const args = mode === 'slow' ? [path.join(__dirname, 'slow_server.py'), '8000'] : ['-m', 'http.server', '8000'];
  const p = spawn('python3', ['-u', ...args], { cwd: API, detached: true, env: { ...process.env, DELAY: '3' } });
  p.stdout.on('data', (d) => { pyLog += d; });
  p.stderr.on('data', (d) => { pyLog += d; });
  py = { p, mode };
  await sleep(800);
}

// ---------- the project files ----------
const KEEP = new Set(['app/globals.css', 'app/favicon.ico']);
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir);
  const have = ['app', 'components', 'data'].flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  for (const d of ['app', 'components', 'data']) {   // drop folders left empty
    const clean = (p) => { if (!fs.existsSync(p)) return; for (const c of fs.readdirSync(p)) { const q = path.join(p, c); if (fs.statSync(q).isDirectory()) { clean(q); if (!fs.readdirSync(q).length) fs.rmdirSync(q); } } };
    clean(path.join(PROJ, d));
  }
  for (const k of KEEP) fs.copyFileSync(path.join(TPL, path.basename(k)), path.join(PROJ, k));
  const files = {};
  for (const f of want) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    if (/\.(tsx?|json)$/.test(f)) execFileSync('prettier', ['--write', to], { stdio: 'ignore' });
    files[f] = fs.readFileSync(to, 'utf8');
  }
  let tsc = '';
  try { execFileSync('npx', ['tsc', '--noEmit'], { cwd: PROJ, env: ENV, stdio: 'pipe' }); } catch (e) { tsc = strip(e.stdout.toString()); }
  return { files, tsc };
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                python: execFileSync('python3', ['--version']).toString().trim(), states: {} };
  const old = fs.existsSync(path.join(OUT, 'res.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'))) : null;
  if (ONLY && old) Object.assign(res.states, old.states);
  applyState('s97');
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env: ENV });
  let devLog = '';
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  for (let i = 0; i < 150 && !strip(devLog).includes('Ready'); i++) await sleep(200);
  res.devBanner = strip(devLog);
  const browser = await chromium.launch();
  try {
    for (const [state, shots] of Object.entries(SC)) {
      if (ONLY && !ONLY.includes(state)) continue;
      const { files, tsc } = applyState(state);
      const out = { files, tsc, shots: {} };
      await server('on');
      await sleep(2500);
      try { await fetch('http://localhost:3000/menu'); } catch (e) {}   // let Turbopack compile the new files
      await sleep(1500);
      for (const [shot, sc] of Object.entries(shots)) {
        await server(sc.server === 'slow' ? 'slow' : sc.server === 'off' ? 'off' : 'on');
        const json = path.join(API, 'api/menus.json');
        const orig = fs.readFileSync(json, 'utf8');
        if (sc.price) fs.writeFileSync(json, orig.replace('"price": 4500', `"price": ${sc.price}`));
        const devAt = devLog.length, pyAt = pyLog.length;
        const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
        const page = await ctx.newPage();
        const consoleMsgs = [], requests = [];
        page.on('console', (m) => consoleMsgs.push({ type: m.type(), text: m.text() }));
        page.on('pageerror', (e) => consoleMsgs.push({ type: 'pageerror', text: e.message }));
        page.on('request', (r) => requests.push(r.url()));
        const rec = { url: sc.url };
        const t0 = Date.now();
        if (sc.times) {
          page.goto('http://localhost:3000' + sc.url).catch(() => {});
          rec.times = {};
          for (const ms of sc.times) {
            await sleep(Math.max(0, ms - (Date.now() - t0)));
            await page.screenshot({ path: path.join(SHOTS, `${shot}_${ms}.png`) });
            rec.times[ms] = await page.evaluate(rects).catch(() => null);
          }
        } else {
          await page.goto('http://localhost:3000' + sc.url, { waitUntil: 'load' }).catch((e) => { rec.gotoError = e.message; });
          await sleep(sc.wait || 2500);
          if (sc.type) {
            await page.fill('input', sc.type);
            await sleep(600);
          }
          await page.screenshot({ path: path.join(SHOTS, shot + '.png') });
          rec.dom = await page.evaluate(rects).catch(() => null);
          if (sc.issue) {
            const badge = page.locator('button[data-issues]').first();
            if (await badge.count()) {
              rec.badge = (await badge.innerText()).replace(/\s+/g, ' ').trim();
              await badge.click();
              await sleep(1200);
              await page.screenshot({ path: path.join(SHOTS, shot + '-overlay.png') });
              rec.overlay = await page.evaluate(() => {
                const portal = document.querySelector('nextjs-portal');
                return portal && portal.shadowRoot ? portal.shadowRoot.textContent.replace(/\s+/g, ' ').trim().slice(0, 1500) : '';
              });
            }
          }
          if (sc.retry) {
            await server('on');
            await page.click('text=다시 시도');
            await sleep(3000);
            await page.screenshot({ path: path.join(SHOTS, shot + '_retry.png') });
            rec.retryDom = await page.evaluate(rects).catch(() => null);
          }
        }
        if (sc.source) {
          rec.source = await (await fetch('http://localhost:3000' + sc.url)).text();
          rec.sourceHits = (rec.source.match(/아메리카노/g) || []).length;
        }
        await sleep(400);
        rec.console = consoleMsgs;
        rec.requests = requests.filter((u) => !u.includes('/_next/') && !u.includes('__nextjs'));
        rec.dev = strip(devLog.slice(devAt));
        rec.py = pyLog.slice(pyAt);
        if (sc.price) fs.writeFileSync(json, orig);
        out.shots[shot] = rec;
        await ctx.close();
        console.log(state, shot, 'console', consoleMsgs.length, rec.badge || '', (rec.py.match(/GET/g) || []).length, 'py');
      }
      res.states[state] = out;
    }
  } finally {
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    await server('off');
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
