// Runs every next-cafe state of the deck (100) in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made: `npx create-next-app@latest next-cafe` with the
//    recommended defaults (Next.js 16.5.1: TypeScript, ESLint, Tailwind CSS, App Router, Cache Components on).
// 2. For each state in tools/pages/ the files under app/, components/ and data/ are replaced by the state's files,
//    Prettier 3.8.1 saves them the way VS Code does, and `npx tsc --noEmit` reports what VS Code underlines in red.
// 3. Every state gets a fresh `npm run dev` (Turbopack, .next removed first, so no cache is left from the state before)
//    at http://localhost:3000. ~/cafe-server (tools/cafe-server: api/menus.json, api/notice.json) is served on port 8000
//    by `python3 -m http.server 8000` (92) or by tools/slow_server.py (the same server answering three seconds late).
//    The page is compiled once with the Python server off, so compiling never counts as waiting for the server.
// 4. The steps of tools/pages/scenarios.json run in order: open a page in a fresh Chromium context (Playwright, Korean
//    locale, 560 css px wide, 2x screenshots), change a value in a JSON file the way the owner would, open a Route
//    Handler's address, wait. Every opened page keeps its screenshot(s), the time until the first menu card showed,
//    console messages, the dev server's and the Python server's new lines and the seconds since the state started.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js [state,...]
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const API = process.env.API || '/Users/haneul/cafe-server';
const TPL = process.env.TPL || '/tmp/w/tpl';       // globals.css and favicon.ico as create-next-app wrote them
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';   // Node.js 26.14.0, the class version
const PAGES = path.join(__dirname, 'pages');
const SERVER_SRC = path.join(__dirname, 'cafe-server');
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
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 60), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), button: pick('button'), li: pick('li'), a: pick('a'), span: pick('span'),
           card: pick('div.rounded-xl'), pre: pick('pre'), body: document.body.scrollHeight, text: document.body.innerText.slice(0, 600) };
}

// ---------- the Python server on port 8000 ----------
let py = null, pyLog = '';
async function server(mode) {
  if (py && py.mode === mode) return;
  if (py) {
    try { process.kill(-py.p.pid, 'SIGTERM'); } catch (e) {}
    py = null;
    await sleep(700);
  }
  if (mode === 'off') return;
  const args = mode === 'slow' ? [path.join(__dirname, 'slow_server.py'), '8000'] : ['-m', 'http.server', '8000'];
  const p = spawn('python3', ['-u', ...args], { cwd: API, detached: true, env: { ...process.env, DELAY: '3' } });
  p.stdout.on('data', (d) => { pyLog += d; });
  p.stderr.on('data', (d) => { pyLog += d; });
  py = { p, mode };
  await sleep(900);
}
function resetServerFiles() {
  fs.mkdirSync(path.join(API, 'api'), { recursive: true });
  for (const f of walk(SERVER_SRC)) fs.copyFileSync(path.join(SERVER_SRC, f), path.join(API, f));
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

let dev = null, devLog = '';
async function startDev() {
  if (dev) { try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {} await sleep(1200); }
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  devLog = '';
  dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env: ENV });
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  for (let i = 0; i < 150 && !strip(devLog).includes('Ready'); i++) await sleep(200);
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                python: execFileSync('python3', ['--version']).toString().trim(), states: {} };
  const old = fs.existsSync(path.join(OUT, 'res.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'))) : null;
  if (ONLY && old) Object.assign(res.states, old.states);
  const browser = await chromium.launch();
  try {
    for (const [state, steps] of Object.entries(SC)) {
      if (ONLY && !ONLY.includes(state)) continue;
      resetServerFiles();
      const { files, tsc } = applyState(state);
      const out = { files, tsc, shots: {}, steps: [] };
      if (!steps.length) { res.states[state] = out; console.log(state, 'files only'); continue; }
      await startDev();
      out.devBanner = strip(devLog);
      await server('off');                                        // compile every page this state opens, server off
      for (const u of [...new Set(steps.filter((s) => s.go).map((s) => s.go))]) { try { await fetch('http://localhost:3000' + u); } catch (e) {} }
      await sleep(1500);
      let mode = 'on';
      await server(mode);
      let devAt = devLog.length, pyAt = pyLog.length;
      const t0 = Date.now();
      for (const s of steps) {
        if (s.server) { mode = s.server; await server(mode); devAt = devLog.length; pyAt = pyLog.length; continue; }
        if (s.sleep) { await sleep(s.sleep); continue; }
        if (s.edit) {
          const f = path.join(API, 'api', s.edit + '.json');
          fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(s.from, s.to));
          out.steps.push({ edit: s.edit, from: s.from, to: s.to, t: (Date.now() - t0) / 1000 });
          continue;
        }
        const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', extraHTTPHeaders: s.headers || {} });
        const page = await ctx.newPage();
        const consoleMsgs = [];
        page.on('console', (m) => consoleMsgs.push({ type: m.type(), text: m.text() }));
        page.on('pageerror', (e) => consoleMsgs.push({ type: 'pageerror', text: e.message }));
        const rec = { url: s.go, t: (Date.now() - t0) / 1000 };
        const start = Date.now();
        let firstCard = null;
        const watch = (async () => {
          for (let i = 0; i < 120 && firstCard === null; i++) {
            try { if (await page.locator('div.rounded-xl h2').count()) { firstCard = Date.now() - start; break; } } catch (e) {}
            await sleep(50);
          }
        })();
        if (s.at) {
          page.goto('http://localhost:3000' + s.go).catch(() => {});
          rec.at = {};
          for (const ms of s.at) {
            await sleep(Math.max(0, ms - (Date.now() - start)));
            await page.screenshot({ path: path.join(SHOTS, `${s.shot}_${ms}.png`) });
            rec.at[ms] = await page.evaluate(rects).catch(() => null);
          }
          await watch;
          await sleep(400);
          await page.screenshot({ path: path.join(SHOTS, `${s.shot}_end.png`) });
          rec.dom = await page.evaluate(rects).catch(() => null);
        } else {
          await page.goto('http://localhost:3000' + s.go, { waitUntil: 'load' }).catch((e) => { rec.gotoError = e.message; });
          await sleep(s.wait || 2000);
          await page.screenshot({ path: path.join(SHOTS, s.shot + '.png') });
          rec.dom = await page.evaluate(rects).catch(() => null);
          if (s.issue) {
            const badge = page.locator('button[data-issues]').first();
            if (await badge.count()) {
              rec.badge = (await badge.innerText()).replace(/\s+/g, ' ').trim();
              await badge.click();
              await sleep(1200);
              await page.screenshot({ path: path.join(SHOTS, s.shot + '-overlay.png') });
              rec.overlay = await page.evaluate(() => {
                const portal = document.querySelector('nextjs-portal');
                return portal && portal.shadowRoot ? portal.shadowRoot.textContent.replace(/\s+/g, ' ').trim().slice(0, 1500) : '';
              });
            }
          }
        }
        await watch;
        rec.firstCard = firstCard;
        await sleep(500);
        rec.console = consoleMsgs;
        rec.dev = strip(devLog.slice(devAt));
        rec.py = pyLog.slice(pyAt);
        devAt = devLog.length; pyAt = pyLog.length;
        out.shots[s.shot] = rec;
        out.steps.push({ shot: s.shot, url: s.go, t: rec.t });
        await ctx.close();
        console.log(state, s.shot, 't', rec.t.toFixed(1), 'card', firstCard, 'py', (rec.py.match(/GET/g) || []).length, rec.badge || '');
      }
      res.states[state] = out;
    }
  } finally {
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    await server('off');
    resetServerFiles();
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
