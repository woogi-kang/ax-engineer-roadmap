// Runs every next-cafe state of the deck (101) in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made: `npx create-next-app@latest next-cafe` with the
//    recommended defaults (Next.js 16.5.1: TypeScript, ESLint, Tailwind CSS, App Router, Cache Components on).
// 2. For each state in tools/pages/ the files under app/, components/ and data/ are replaced by the state's files,
//    Prettier 3.8.1 saves the code the way VS Code does, and `npx tsc --noEmit` reports what VS Code underlines in red.
// 3. One `npm run dev` (Turbopack) serves the project at http://localhost:3000; ~/cafe-server is served on port 8000 by
//    `python3 -m http.server 8000` (92). For each state:
//    - tabs: the urls open as tabs of a real (headed) Chromium window on a virtual screen (run under xvfb-run) and the
//      screen is grabbed with ImageMagick `import`, so the tab strip shows the real titles and icons
//    - src: the raw HTML the server sends to a browser (Chrome user agent) and to a link-preview bot
//      (facebookexternalhit, one of the bots Next.js answers with the metadata inside <head>)
//    - page: a 560 css px Chromium screenshot; overlay: the dev error overlay; text: plain routes (sitemap.xml ...)
//    - py: how many requests the Python server got for one load of a url
// Saves tools/out/res.json and tools/out/shots/*.png.
// Usage (chapter folder): python3 tools/pages.py && xvfb-run -s "-screen 0 3200x1000x24" node tools/demo.js [STATE,...]
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const API = process.env.API || '/Users/haneul/cafe-server';
const TPL = process.env.TPL || '/tmp/w/tpl';       // globals.css as create-next-app wrote it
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
const UA_CHROME = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36';
const UA_BOT = 'facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)';

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

// ---------- the Python server on port 8000 ----------
let py = null, pyLog = '';
function pyStart() {
  const p = spawn('python3', ['-u', '-m', 'http.server', '8000'], { cwd: API, detached: true });
  p.stdout.on('data', (d) => { pyLog += d; });
  p.stderr.on('data', (d) => { pyLog += d; });
  py = p;
}

// ---------- the project files ----------
const KEEP = new Set(['app/globals.css']);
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
    if (/\.(tsx?|json)$/.test(f)) {
      try { execFileSync('prettier', ['--write', to], { stdio: 'pipe' }); } catch (e) { files['prettier:' + f] = strip(e.stderr.toString()); }
    }
    if (/\.(tsx?|txt|json)$/.test(f)) files[f] = fs.readFileSync(to, 'utf8');
  }
  let tsc = '';
  try { execFileSync('npx', ['tsc', '--noEmit'], { cwd: PROJ, env: ENV, stdio: 'pipe' }); } catch (e) { tsc = strip(e.stdout.toString()); }
  return { files, tsc };
}

async function raw(url, ua) {
  const r = await fetch('http://localhost:3000' + url, { headers: { 'user-agent': ua } });
  return { status: r.status, body: await r.text() };
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                python: execFileSync('python3', ['--version']).toString().trim(), states: {} };
  const old = fs.existsSync(path.join(OUT, 'res.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'))) : null;
  if (ONLY && old) Object.assign(res.states, old.states);
  pyStart();
  applyState('s0');
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env: ENV });
  let devLog = '';
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  for (let i = 0; i < 150 && !strip(devLog).includes('Ready'); i++) await sleep(200);
  res.devBanner = strip(devLog);
  const browser = await chromium.launch();
  try {
    for (const [state, sc] of Object.entries(SC)) {
      if (ONLY && !ONLY.includes(state)) continue;
      const { files, tsc } = applyState(state);
      const out = { files, tsc, src: {}, text: {} };
      await sleep(3000);
      const devAt = devLog.length;
      for (const u of ['/', '/menu', '/menu/3']) { try { await raw(u, UA_CHROME); } catch (e) {} }   // let Turbopack compile
      await sleep(1500);
      if (sc.src) for (const u of sc.src) {
        out.src[u] = { chrome: await raw(u, UA_CHROME), bot: await raw(u, UA_BOT) };
      }
      if (sc.text) for (const u of sc.text) {
        const r = await fetch('http://localhost:3000' + u);
        out.text[u] = { status: r.status, type: r.headers.get('content-type'), body: u.endsWith('.png') ? '' : await r.text() };
      }
      if (sc.py) {
        await raw(sc.py, UA_CHROME);   // warm up
        await sleep(800);
        const at = pyLog.length, dAt = devLog.length;
        await raw(sc.py, UA_CHROME);
        await sleep(1200);
        out.py = { url: sc.py, log: pyLog.slice(at), dev: strip(devLog.slice(dAt)) };
      }
      if (sc.page) for (const u of sc.page) {
        const ctx = await browser.newContext({ viewport: { width: 560, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR' });
        const page = await ctx.newPage();
        await page.goto('http://localhost:3000' + u, { waitUntil: 'load' });
        await sleep(2500);
        await page.screenshot({ path: path.join(SHOTS, `${state}_page_${u.replace(/\//g, '_')}.png`) });
        await ctx.close();
      }
      if (sc.overlay) {
        const ctx = await browser.newContext({ viewport: { width: 1100, height: 760 }, deviceScaleFactor: 2, locale: 'ko-KR' });
        const page = await ctx.newPage();
        await page.goto('http://localhost:3000' + sc.overlay, { waitUntil: 'load' }).catch(() => {});
        await sleep(3500);
        await page.screenshot({ path: path.join(SHOTS, `${state}_overlay.png`) });
        out.overlay = await page.evaluate(() => {
          const portal = document.querySelector('nextjs-portal');
          return portal && portal.shadowRoot ? portal.shadowRoot.textContent.replace(/\s+/g, ' ').trim().slice(0, 1500) : '';
        }).catch(() => '');
        await ctx.close();
      }
      if (sc.tabs) {
        // a real Chrome window (tab strip, address bar) on the virtual screen; translate bubble and first-run UI off
        const hb = await chromium.launch({ headless: false, args: ['--window-size=1500,420', '--window-position=0,0', '--force-device-scale-factor=2', '--lang=ko-KR', '--disable-features=Translate,TranslateUI', '--no-first-run'] });
        const ctx = await hb.newContext({ viewport: null, locale: 'ko-KR' });
        out.titles = [];
        for (const u of sc.tabs) {
          const pg = await ctx.newPage();
          await pg.goto('http://localhost:3000' + u, { waitUntil: 'load' }).catch(() => {});
        }
        await sleep(3500);
        for (const pg of ctx.pages()) out.titles.push([pg.url().replace('http://localhost:3000', ''), await pg.title()]);
        await ctx.pages()[0].bringToFront();
        await sleep(800);
        execFileSync('import', ['-window', 'root', '-crop', '3000x840+0+0', path.join(SHOTS, `${state}_tabs.png`)]);
        await hb.close();
      }
      await sleep(400);
      out.dev = strip(devLog.slice(devAt));
      res.states[state] = out;
      console.log(state, 'src', Object.keys(out.src).length, 'tabs', (out.titles || []).map((t) => t[1]).join(' / '), out.tsc ? 'TSC' : '');
    }
  } finally {
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    try { process.kill(-py.pid, 'SIGTERM'); } catch (e) {}
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
