// Takes the browser pictures of the deck (114). tools/run.js has already saved everything that needs no browser; this
// script replays the same steps (same SQL, same supabase-js scripts, same file states, same `npm run dev`) and, at each
// step named in the "shots" part of tools/pages/scenarios.json, opens Chromium (Playwright, Korean locale) fresh at
// 560 css px wide and takes a 2x screenshot. The /menu error screen, the not-found screen and the dev overlay are drawn
// in the browser (they come in the RSC payload, not in the HTML), so only these pictures show them.
// 1. PROJ, SB, DBC, PORT and NODEBIN as in tools/run.js. The stack in SB must be running (`npx supabase start`).
// 2. A shot with "issue": true also opens the Next.js dev overlay (the red "1 Issue" badge) and saves <shot>_overlay.png.
// Saves tools/out/shots/<shot>.png and tools/out/shots.json (page errors, console, the rectangles of h1/p/a/input).
// gen.py uses a picture as soon as it exists; until then the slide shows a dashed frame named after the file.
// Usage (chapter folder): python3 tools/pages.py && node tools/run.js && node tools/demo.js [shot,shot]
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const PROJ = process.env.PROJ || path.join(os.homedir(), 'next-cafe');
const SB = process.env.SB || path.join(os.homedir(), 'sb');
const DBC = process.env.DBC || 'supabase_db_' + path.basename(SB);
const PORT = process.env.PORT || '3000';
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const SQL = JSON.parse(fs.readFileSync(path.join(PAGES, 'sql.json'), 'utf8'));
const JS = JSON.parse(fs.readFileSync(path.join(PAGES, 'scripts.json'), 'utf8'));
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

function sql(key) {
  spawnSync('docker', ['exec', '-i', DBC, 'psql', '-U', 'postgres', '-d', 'postgres'], { input: SQL[key] + '\n', encoding: 'utf8' });
}

function script(key) {
  const file = path.join(PROJ, 'try.mjs');
  fs.writeFileSync(file, JS[key]);
  spawnSync(path.join(NODEBIN, 'node'), ['--env-file=.env.local', 'try.mjs'], { cwd: PROJ, encoding: 'utf8', env: ENV });
  fs.rmSync(file);
}

const DIRS = ['app', 'components', 'data', 'lib'];
const KEEP = new Set(['app/globals.css', 'app/favicon.ico']);
let current = null;
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir);
  const have = DIRS.flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  const clean = (p) => { if (!fs.existsSync(p)) return; for (const c of fs.readdirSync(p)) { const q = path.join(p, c); if (fs.statSync(q).isDirectory()) { clean(q); if (!fs.readdirSync(q).length) fs.rmdirSync(q); } } };
  for (const d of DIRS) clean(path.join(PROJ, d));
  for (const f of want) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    if (/\.(tsx?|json)$/.test(f)) execFileSync('prettier', ['--write', to], { stdio: 'ignore' });
  }
  current = name;
}

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: (n.textContent || n.getAttribute('placeholder') || '').trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), p: pick('p'), a: pick('a'), button: pick('button'), input: pick('input'), body: document.body.scrollHeight };
}

(async () => {
  const st = execFileSync('npx', ['supabase', 'status', '-o', 'env'], { cwd: SB, env: ENV }).toString();
  const v = (k) => (st.match(new RegExp('^' + k + '="?([^"\\n]*)"?', 'm')) || [])[1];
  fs.writeFileSync(path.join(PROJ, '.env.local'), `NEXT_PUBLIC_SUPABASE_URL=${v('API_URL')}\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=${v('PUBLISHABLE_KEY')}\n`);
  applyState('s99');
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const dev = spawn('npm', ['run', 'dev', '--', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  let devLog = '';
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  for (let i = 0; i < 150 && !strip(devLog).includes('Ready'); i++) await sleep(200);
  const browser = await chromium.launch();
  const rec = fs.existsSync(path.join(OUT, 'shots.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'shots.json'))) : {};
  try {
    for (const step of SC.run) {
      for (const k of step.db || []) sql(k);
      for (const k of step.js || []) script(k);
      if (step.state && current !== step.state) {
        applyState(step.state);
        await sleep(2500);
        try { await fetch(`http://localhost:${PORT}/menu`); } catch (e) {}   // let Turbopack compile the new files
        await sleep(1500);
      }
      for (const [shot, sc] of Object.entries(SC.shots[step.id] || {})) {
        if (ONLY && !ONLY.includes(shot)) continue;
        const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
        const page = await ctx.newPage();
        const r = { url: sc.url, step: step.id, console: [] };
        page.on('console', (m) => r.console.push({ type: m.type(), text: m.text() }));
        page.on('pageerror', (e) => r.console.push({ type: 'pageerror', text: e.message }));
        const devAt = devLog.length;
        await page.goto(`http://localhost:${PORT}${encodeURI(sc.url)}`, { waitUntil: 'load' }).catch((e) => { r.gotoError = e.message; });
        await sleep(sc.wait || 2500);
        await page.screenshot({ path: path.join(SHOTS, shot + '.png') });
        r.dom = await page.evaluate(rects).catch(() => null);
        if (sc.issue) {
          const badge = page.locator('button[data-issues]').first();
          if (await badge.count()) {
            r.badge = (await badge.innerText()).replace(/\s+/g, ' ').trim();
            await badge.click();
            await sleep(1200);
            await page.screenshot({ path: path.join(SHOTS, shot + '_overlay.png') });
          }
        }
        r.dev = strip(devLog.slice(devAt));
        rec[shot] = r;
        await ctx.close();
        console.log(shot, sc.url, r.gotoError || 'ok');
      }
      for (const k of step.db_after || []) sql(k);
    }
  } finally {
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    fs.writeFileSync(path.join(OUT, 'shots.json'), JSON.stringify(rec, null, 1));
  }
})();
