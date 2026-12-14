// Runs every next-cafe state of the deck (97) in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made with `npx create-next-app@latest next-cafe --yes`
//    (Next.js 16.5.1, React 19.3.1, TypeScript, Tailwind, ESLint, App Router, Cache Components on).
// 2. For each state in tools/pages/ the files go into PROJ/app and PROJ/data, Prettier 3.8.1 saves them the way VS Code
//    does, `next typegen` and `tsc --noEmit` report what VS Code underlines in red.
// 3. `npm run dev` serves the project on port 3000; Chromium (Playwright, Korean locale) opens each address fresh at
//    560 css px wide, clicks and types what the shot lists, takes a 2x screenshot and keeps the console messages, the
//    rects of the page's parts and the text of Next.js's dev overlay when it is open.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder):
//   python3 tools/pages.py && PATH=/path/to/node26/bin:$PATH node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const ver = (p) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', p, 'package.json'))).version;

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 50), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), header: pick('header'), nav: pick('nav'), a: pick('a'), p: pick('p'), li: pick('li'),
           button: pick('button'), input: pick('input'), main: pick('main'), body: document.body ? document.body.scrollHeight : 0,
           text: document.body ? document.body.innerText : '' };
}

function overlayText() {
  const portal = document.querySelector('nextjs-portal');
  if (!portal || !portal.shadowRoot) return null;
  const dlg = portal.shadowRoot.querySelector('[data-nextjs-dialog], [role="dialog"]');
  return { dialog: dlg ? dlg.innerText : null, all: portal.shadowRoot.textContent.slice(0, 3000) };
}

function clean() {
  const app = path.join(PROJ, 'app');
  for (const f of fs.readdirSync(app)) {
    if (f === 'globals.css' || f === 'favicon.ico') continue;
    fs.rmSync(path.join(app, f), { recursive: true, force: true });
  }
  fs.rmSync(path.join(PROJ, 'data'), { recursive: true, force: true });
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
}

(async () => {
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: process.version,
                next: ver('next'), react: ver('react'), typescript: ver('typescript'), tailwind: ver('tailwindcss'), states: {} };
  const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
  if (ONLY && fs.existsSync(path.join(OUT, 'res.json'))) res.states = JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'), 'utf8')).states;
  const browser = await chromium.launch();
  res.chromium = browser.version();
  for (const [name, spec] of Object.entries(SC)) {
    if (ONLY && !ONLY.includes(name)) continue;
    clean();
    const st = { files: {}, prettierError: {} };
    for (const f of spec.files) {
      const to = path.join(PROJ, f);
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(path.join(PAGES, name, f), to);
      const r = spawnSync('prettier', ['--write', to]);
      if (r.status !== 0) st.prettierError[f] = strip(r.stderr.toString()).replace(to, f);
      st.files[f] = fs.readFileSync(to, 'utf8');
    }
    for (const d of spec.dirs) fs.mkdirSync(path.join(PROJ, d), { recursive: true });
    spawnSync('npx', ['next', 'typegen'], { cwd: PROJ });
    const t = spawnSync('npx', ['tsc', '--noEmit', '--pretty', 'false'], { cwd: PROJ });
    st.tsc = strip(t.stdout.toString() + t.stderr.toString()).trim();
    const dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env: { ...process.env, NEXT_TELEMETRY_DISABLED: '1' } });
    let log = '';
    dev.stdout.on('data', (d) => { log += d; });
    dev.stderr.on('data', (d) => { log += d; });
    for (let i = 0; i < 100 && !strip(log).includes('Ready'); i++) await sleep(200);
    await sleep(500);
    // warm up every address once so the first shot does not measure compile time
    const warm = await browser.newContext();
    for (const sh of Object.values(spec.shots)) {
      const pg = await warm.newPage();
      try { await pg.goto('http://localhost:3000' + sh.url, { waitUntil: 'load', timeout: 30000 }); await sleep(2600); } catch (e) {}
      await pg.close();
    }
    await warm.close();
    st.shots = {};
    for (const [shot, s] of Object.entries(spec.shots)) {
      const menusFile = path.join(PROJ, 'data/menus.ts');
      const saved = fs.existsSync(menusFile) ? fs.readFileSync(menusFile, 'utf8') : null;
      const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
      const page = await ctx.newPage();
      const sh = { console: [], t0: Date.now() };
      page.on('console', (m) => sh.console.push({ type: m.type(), text: m.text(), t: Date.now() - sh.t0 }));
      page.on('pageerror', (e) => sh.console.push({ type: 'pageerror', text: String(e.message), t: Date.now() - sh.t0 }));
      if (s.early) {
        await page.goto('http://localhost:3000' + s.url, { waitUntil: 'commit' });
        await sleep(s.early);
      } else {
        const r = await page.goto('http://localhost:3000' + s.url, { waitUntil: 'load' });
        sh.status = r ? r.status() : null;
        await sleep(3000);
      }
      for (const step of s.steps || []) {
        if (step[0] === 'type') await page.locator(step[1]).first().pressSequentially(step[2], { delay: 60 });
        else if (step[0] === 'click') await page.locator(step[1]).nth(step[2]).click();
        else if (step[0] === 'wait') await sleep(step[1]);
        else if (step[0] === 'serveron') { fs.writeFileSync(menusFile, saved.replace('serverOn = false', 'serverOn = true')); await sleep(1500); }
        if (step[0] === 'type' || step[0] === 'serveron') await sleep(400);
      }
      if (s.overlay) {
        let ov = await page.evaluate(overlayText);
        if (!ov || !ov.dialog) {
          await page.evaluate(() => {
            const r = document.querySelector('nextjs-portal');
            if (!r || !r.shadowRoot) return;
            const b = [...r.shadowRoot.querySelectorAll('button, [role="button"], [data-issues]')].find((n) => /Issues?$/.test(n.textContent.trim()));
            if (b) b.click();
          });
          await sleep(1200);
        }
      }
      if (s.pill) { await page.locator('nextjs-portal >> [data-issues-open]').click(); await sleep(1500); }
      if (!s.noidle && !s.early) await page.mouse.move(2, 2);
      sh.overlay = await page.evaluate(overlayText);
      if (s.hide_overlay) { await page.evaluate(() => { const p = document.querySelector('nextjs-portal'); if (p) p.remove(); }); await sleep(200); }
      sh.dom = await page.evaluate(rects);
      sh.input = await page.evaluate(() => { const i = document.querySelector('input'); return i ? i.value : null; });
      await page.screenshot({ path: path.join(SHOTS, shot + '.png'), fullPage: !s.overlay });
      sh.console = sh.console.slice(0, 40);
      st.shots[shot] = sh;
      await ctx.close();
      if (saved !== null) fs.writeFileSync(menusFile, saved);
      console.log(' ', shot, sh.status || '', JSON.stringify(sh.dom.text.slice(0, 80)), sh.overlay && sh.overlay.dialog ? 'overlay' : '');
    }
    st.devLog = strip(log);
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    await sleep(800);
    res.states[name] = st;
    console.log(name, st.tsc ? 'tsc: ' + st.tsc.slice(0, 120) : '');
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
})();
