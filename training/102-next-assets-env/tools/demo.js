// Runs every next-cafe state of the deck (102) in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made: `npx create-next-app@latest next-cafe` with the
//    recommended defaults (Next.js 16.5.1). public/images holds the four menu pictures from tools/make_images.py.
// 2. For each state in tools/pages/ the files under app/, components/ and data/ plus next.config.ts, .gitignore,
//    .env.local and .env.example are replaced by the state's files. A file named `app/globals.css+` is added to the end
//    of create-next-app's globals.css. Prettier 3.8.1 saves .ts/.tsx/.json the way VS Code does, `npx tsc --noEmit`
//    reports what VS Code underlines, and the w_img state also runs `npx eslint` (create-next-app's ESLint setup).
// 3. One `npm run dev` (Turbopack) serves http://localhost:3000. ~/cafe-server is served by `python3 -m http.server`
//    on port 8000 (or 8001 when a shot says `port`). Chromium (Playwright, Korean locale, 560 css px, 2x) opens each
//    shot fresh. `slow` holds image or font responses back 2.5 seconds so the moment before they arrive can be shot.
//    Saved per shot: console, requests with sizes, layout shift total (CLS), <img> tags, head preloads, the dev
//    server's and Python server's new lines, the dev overlay when asked, JS chunks that contain a string, git output.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js [STATE,...]
const { chromium } = require('playwright');
const { execFileSync, execSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const API = process.env.API || '/Users/haneul/cafe-server';
const TPL = process.env.TPL || '/tmp/w/tpl';
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';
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
const FRESH = new Set(['e_client', 'e_public', 't_hydra']);
const ROOT = ['next.config.ts', '.gitignore', '.env.local', '.env.example'];
const MENUS_PLAIN = fs.readFileSync(path.join(API, 'api/menus.json'), 'utf8');
const PICS = { 1: 'americano', 2: 'latte', 3: 'mocha', 4: 'greentea' };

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
  const font = (sel) => { const n = document.querySelector(sel); return n ? getComputedStyle(n).fontFamily : null; };
  return { h1: pick('h1'), p: pick('p'), button: pick('button'), img: pick('img'), a: pick('a'), card: pick('div.rounded-2xl'),
           body: document.body.scrollHeight, h1Font: font('h1'), bodyFont: font('body'),
           h1TextW: (() => { const h = document.querySelector('h1'); if (!h) return null; const r = document.createRange(); r.selectNodeContents(h); return r.getBoundingClientRect().width; })(),
           fontsLoaded: [...new Set([...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family))] };
}

// ---------- the Python server ----------
let py = null, pyLog = '';
async function server(port) {
  if (py && py.port === port) return;
  if (py) { try { process.kill(-py.p.pid, 'SIGTERM'); } catch (e) {} py = null; await sleep(600); }
  if (!port) return;
  const p = spawn('python3', ['-u', '-m', 'http.server', String(port)], { cwd: API, detached: true });
  p.stdout.on('data', (d) => { pyLog += d; });
  p.stderr.on('data', (d) => { pyLog += d; });
  py = { p, port };
  await sleep(800);
}
function menusJson(kind) {
  let s = MENUS_PLAIN;
  if (kind === 'img') s = s.replace(/"id": (\d), (.*?)\}/g, (m, id, rest) => `"id": ${id}, ${rest}, "image": "/images/${PICS[id]}.jpg"}`);
  fs.writeFileSync(path.join(API, 'api/menus.json'), s);
}

// ---------- the project files ----------
const KEEP = new Set(['app/globals.css', 'app/favicon.ico']);
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir).sort((a, b) => (a.startsWith('app/') ? 1 : 0) - (b.startsWith('app/') ? 1 : 0) || a.localeCompare(b));
  const have = ['app', 'components', 'data'].flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  for (const f of ROOT) if (!want.includes(f)) fs.rmSync(path.join(PROJ, f), { force: true });
  for (const d of ['app', 'components', 'data']) {
    const clean = (p) => { if (!fs.existsSync(p)) return; for (const c of fs.readdirSync(p)) { const q = path.join(p, c); if (fs.statSync(q).isDirectory()) { clean(q); if (!fs.readdirSync(q).length) fs.rmdirSync(q); } } };
    clean(path.join(PROJ, d));
  }
  for (const k of KEEP) fs.copyFileSync(path.join(TPL, path.basename(k)), path.join(PROJ, k));
  const files = {};
  for (const f of want) {
    if (f.endsWith('+')) {
      const to = path.join(PROJ, f.slice(0, -1));
      fs.appendFileSync(to, fs.readFileSync(path.join(dir, f), 'utf8'));
      files[f.slice(0, -1)] = fs.readFileSync(to, 'utf8');
      continue;
    }
    const to = path.join(PROJ, f);
    const before = fs.existsSync(to) ? fs.readFileSync(to, 'utf8') : null;
    fs.mkdirSync(path.dirname(to), { recursive: true });
    const src = fs.readFileSync(path.join(dir, f), 'utf8');
    // keep the file untouched when nothing changed so the dev server does not restart for next.config.ts
    if (before !== null && f === 'next.config.ts') {
      fs.writeFileSync('/tmp/w/cfg.ts', src);
      execFileSync('prettier', ['--write', '/tmp/w/cfg.ts'], { stdio: 'ignore' });
      const pretty = fs.readFileSync('/tmp/w/cfg.ts', 'utf8');
      if (pretty !== before) fs.writeFileSync(to, pretty);
    } else {
      fs.writeFileSync(to, src);
      if (/\.(tsx?|json)$/.test(f)) execFileSync('prettier', ['--write', to], { stdio: 'ignore' });
    }
    files[f] = fs.readFileSync(to, 'utf8');
  }
  let tsc = '';
  try { execFileSync('npx', ['tsc', '--noEmit'], { cwd: PROJ, env: ENV, stdio: 'pipe' }); } catch (e) { tsc = strip(e.stdout.toString()); }
  let eslint = null;
  if (name === 'w_img') {
    try { eslint = execFileSync('npx', ['eslint', 'app/page.tsx'], { cwd: PROJ, env: ENV, stdio: 'pipe' }).toString(); } catch (e) { eslint = strip(e.stdout.toString()); }
  }
  return { files, tsc, eslint };
}

function startDev() {
  const dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env: ENV });
  dev.log = '';
  dev.stdout.on('data', (d) => { dev.log += d; });
  dev.stderr.on('data', (d) => { dev.log += d; });
  return dev;
}
async function ready(dev, from = 0) {
  for (let i = 0; i < 150 && !strip(dev.log.slice(from)).includes('Ready'); i++) await sleep(200);
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                python: execFileSync('python3', ['--version']).toString().trim(), states: {} };
  const old = fs.existsSync(path.join(OUT, 'res.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'))) : null;
  if (ONLY && old) { Object.assign(res.states, old.states); res.devBanner = old.devBanner; res.devBannerEnv = old.devBannerEnv; }
  fs.mkdirSync('/tmp/w', { recursive: true });
  applyState('s0');
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  let dev = startDev();
  await ready(dev);
  if (!ONLY) res.devBanner = strip(dev.log);
  const browser = await chromium.launch({ proxy: { server: process.env.HTTPS_PROXY || 'direct://', bypass: 'localhost,127.0.0.1' } });
  try {
    for (const [state, shots] of Object.entries(SC)) {
      if (ONLY && !ONLY.includes(state)) continue;
      if (FRESH.has(state)) {   // a new client component swapped in under a running dev server leaves a stale module; start clean
        try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
        await sleep(1500);
      }
      const stAt0 = dev.log.length;
      const stAt = FRESH.has(state) ? 0 : stAt0;
      const { files, tsc, eslint } = applyState(state);
      const out = { files, tsc, eslint, shots: {} };
      if (FRESH.has(state)) { fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true }); dev = startDev(); await ready(dev); }
      await sleep(2500);
      if (strip(dev.log.slice(stAt)).includes('Restarting')) await ready(dev, stAt);
      await server(8000);
      menusJson(Object.values(shots)[0].json);
      try { await fetch('http://localhost:3000' + Object.values(shots)[0].url); } catch (e) {}
      await sleep(1500);
      out.devState = strip(dev.log.slice(stAt));
      for (const [shot, sc] of Object.entries(shots)) {
        await server(sc.port || 8000);
        menusJson(sc.json);
        const devAt = dev.log.length, pyAt = pyLog.length;
        const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', ignoreHTTPSErrors: true });
        const page = await ctx.newPage();
        const consoleMsgs = [], requests = [];
        page.on('console', (m) => consoleMsgs.push({ type: m.type(), text: m.text() }));
        page.on('pageerror', (e) => consoleMsgs.push({ type: 'pageerror', text: e.message }));
        page.on('response', async (r) => {
          const u = r.url();
          if (u.includes('__nextjs') || u.includes('webpack-hmr')) return;
          let size = Number(r.headers()['content-length'] || 0);
          try { if (/image|font|css/.test(r.headers()['content-type'] || '')) size = (await r.body()).length; } catch (e) {}
          requests.push({ url: u, status: r.status(), type: r.headers()['content-type'] || '', size });
        });
        if (sc.slow) {
          const hit = sc.slow === 'images' ? (u) => /\.(jpe?g|png|webp)(\?|$)|\/_next\/image/.test(u)
                                           : (u) => /fonts\.(googleapis|gstatic)\.com|\.woff2(\?|$)/.test(u);
          await page.route((u) => hit(u.toString()), async (route) => { await sleep(2500); await route.continue(); });
        }
        await page.addInitScript(() => {
          window.__cls = 0;
          new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
        });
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
          await sleep(800);
        } else {
          await page.goto('http://localhost:3000' + sc.url, { waitUntil: 'load' }).catch((e) => { rec.gotoError = e.message; });
          await sleep(sc.wait || 2500);
          await page.screenshot({ path: path.join(SHOTS, shot + '.png') });
          rec.dom = await page.evaluate(rects).catch(() => null);
          if (sc.click) {
            await page.click(`text=${sc.click}`).catch((e) => { rec.clickError = e.message; });
            await sleep(1200);
            await page.screenshot({ path: path.join(SHOTS, shot + '_click.png') });
            rec.clickDom = await page.evaluate(rects).catch(() => null);
          }
          if (sc.issue) {
            const badge = page.locator('button[data-issues]').first();
            const open = () => page.evaluate(() => { const r = document.querySelector('nextjs-portal')?.shadowRoot; const d = r && r.querySelector('[data-nextjs-dialog]'); return !!(d && d.getBoundingClientRect().height > 80); });
            if (await badge.count()) {
              rec.badge = (await badge.innerText()).replace(/\s+/g, ' ').trim();
              await sleep(800);
              if (!(await open())) { await badge.click(); await sleep(1200); }
            }
            rec.pages = [];
            for (let k = 0; k < 3; k++) {
              rec.pages.push(await page.evaluate(() => { const d = document.querySelector('nextjs-portal')?.shadowRoot?.querySelector('[data-nextjs-dialog]'); return d ? d.innerText : ''; }));
              await page.screenshot({ path: path.join(SHOTS, shot + '-overlay' + (k ? '-' + (k + 1) : '') + '.png') });
              const next = page.locator('nextjs-portal [data-nextjs-dialog-error-next]').first();
              if (k === 2 || !(await next.count()) || await next.isDisabled().catch(() => true)) break;
              await next.click(); await sleep(800);
            }
          }
        }
        if (sc.fontw) {
          rec.fontw = {};
          for (const fam of sc.fontw) {
            rec.fontw[fam] = await page.evaluate((fam) => {
              const h = document.querySelector('h1'); h.style.fontFamily = fam; const r = document.createRange(); r.selectNodeContents(h);
              const b = r.getBoundingClientRect(); return [b.width, b.height];
            }, fam);
            await sleep(300);
            await page.screenshot({ path: path.join(SHOTS, `${shot}_fw_${fam.replace(/[^A-Za-z]/g, '')}.png`), clip: { x: 0, y: 60, width: 560, height: 110 } });
          }
        }
        if (sc.cls) rec.cls = await page.evaluate(() => window.__cls).catch(() => null);
        if (sc.imgs) rec.imgs = await page.evaluate(() => [...document.querySelectorAll('img')].map((i) => ({ html: i.outerHTML, natural: [i.naturalWidth, i.naturalHeight], current: i.currentSrc, shown: [i.width, i.height] })));
        if (sc.head) rec.head = await page.evaluate(() => [...document.head.querySelectorAll('link[rel=preload], link[rel=stylesheet]')].map((l) => l.outerHTML));
        if (sc.head || sc.imgs) rec.source = await (await fetch('http://localhost:3000' + sc.url)).text();
        if (sc.grep) {
          rec.grep = [];
          for (const r of requests.filter((r) => /\/_next\/static\/chunks\/.*\.js/.test(r.url))) {
            const t = await (await fetch(r.url)).text();
            const i = t.indexOf(sc.grep);
            if (i >= 0) rec.grep.push({ url: r.url, around: t.slice(Math.max(0, i - 160), i + 60) });
          }
          const src = await (await fetch('http://localhost:3000' + sc.url)).text();
          rec.grepHtml = src.includes(sc.grep);
        }
        if (sc.git) {
          rec.git = sc.git.map((c) => {
            let o;
            try { o = execSync(c, { cwd: PROJ, stdio: 'pipe' }).toString(); } catch (e) { o = e.stdout.toString() + e.stderr.toString(); }
            return { cmd: c, out: o };
          });
        }
        await sleep(400);
        rec.console = consoleMsgs;
        if (sc.net) rec.net = requests;
        rec.requests = requests.filter((r) => !r.url.includes('/_next/static/')).map((r) => r.url);
        rec.dev = strip(dev.log.slice(devAt));
        rec.py = pyLog.slice(pyAt);
        out.shots[shot] = rec;
        await ctx.close();
        console.log(state, shot, 'console', consoleMsgs.length, rec.badge || '', 'cls', rec.cls ?? '', 'req', requests.length);
      }
      res.states[state] = out;
    }
    // the dev banner once .env.local exists (final state's files are in place)
    if (!ONLY || ONLY.includes('final')) {
      try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
      await sleep(1500);
      dev = startDev();
      await ready(dev);
      res.devBannerEnv = strip(dev.log);
    }
  } finally {
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    await server(0);
    menusJson(null);
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
