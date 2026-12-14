// Runs every my-cafe state of the deck (85) in a real Vite + React + Tailwind project and saves what the student sees.
// 1. PROJ (default /tmp/work/my-cafe) is the project 81 made with `npm create vite@latest my-cafe -- --template react-ts`
//    and 84 set up with Tailwind (`npm install tailwindcss @tailwindcss/vite`, tailwindcss() in vite.config.ts,
//    src/index.css = @import "tailwindcss";). demo.sh makes it.
// 2. For each state in tools/pages/ the files go into PROJ/src, Prettier 3.8.1 saves them the way VS Code does, and
//    `tsc -p tsconfig.app.json` reports what VS Code underlines in red.
// 3. `npm run dev` serves the project; Chromium (Playwright, Korean locale) opens http://localhost:5173/ fresh for each
//    state at 560 css px wide, takes a 2x screenshot, keeps console messages and uncaught errors, the rects of the page's
//    parts, and, when Vite shows its red error screen, that screen's text and a screenshot of it.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/my-cafe';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x, b.y, b.width, b.height] };
  });
  return { h1: pick('h1'), header: pick('header'), section: pick('section'), card: pick('div.rounded-2xl'), button: pick('button'),
           footer: pick('footer'), p: pick('p'), h2: pick('h2'), main: pick('main'), body: document.body.scrollHeight,
           unknown: [...document.querySelectorAll('*')].filter((n) => n instanceof HTMLUnknownElement).map((n) => n.outerHTML.slice(0, 80)) };
}

(async () => {
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: process.version,
                vite: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/vite/package.json'))).version,
                react: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/react/package.json'))).version,
                typescript: strip(execFileSync('npx', ['tsc', '-v'], { cwd: PROJ }).toString().trim()),
                tailwind: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/tailwindcss/package.json'))).version, states: {} };
  async function startDev() {
    const dev = spawn('npm', ['run', 'dev', '--', '--port', '5173', '--strictPort'], { cwd: PROJ, detached: true, env: { ...process.env, FORCE_COLOR: '1' } });
    let out = '';
    dev.stdout.on('data', (d) => { out += d; });
    dev.stderr.on('data', (d) => { out += d; });
    for (let i = 0; i < 100 && !strip(out).includes('Local:'); i++) await sleep(200);
    await sleep(300);
    return { dev, out: () => out };
  }
  const stop = async (d) => { try { process.kill(-d.dev.pid, 'SIGTERM'); } catch (e) {} await sleep(500); };
  const browser = await chromium.launch();
  res.chromium = browser.version();
  for (const [name, files] of Object.entries(SC)) {
    const src = path.join(PROJ, 'src');
    fs.rmSync(path.join(src, 'components'), { recursive: true, force: true });
    const st = { files: {}, prettierError: {} };
    for (const f of files) {
      const to = path.join(src, f);
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(path.join(PAGES, name, f), to);
      const r = spawnSync('prettier', ['--write', to]);
      if (r.status !== 0) st.prettierError[f] = strip(r.stderr.toString()).replace(to, 'src/' + f);
      st.files[f] = fs.readFileSync(to, 'utf8');
    }
    fs.rmSync(path.join(PROJ, 'node_modules/.tmp'), { recursive: true, force: true });
    const t = spawnSync('npx', ['tsc', '-p', 'tsconfig.app.json', '--pretty', 'false'], { cwd: PROJ });
    st.tsc = strip(t.stdout.toString() + t.stderr.toString()).trim();
    const dv = await startDev();
    if (!res.devStart) res.devStart = dv.out();
    const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    st.console = [];
    page.on('console', (m) => st.console.push({ type: m.type(), text: m.text() }));
    page.on('pageerror', (e) => st.console.push({ type: 'pageerror', text: String(e.message) }));
    await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });
    await sleep(800);
    st.dom = await page.evaluate(rects);
    const ov = await page.$('vite-error-overlay');
    if (ov) {
      st.overlay = await page.evaluate(() => {
        const r = document.querySelector('vite-error-overlay').shadowRoot;
        const g = (s) => (r.querySelector(s) ? r.querySelector(s).textContent : '');
        return { plugin: g('.plugin'), message: g('.message-body'), file: g('.file'), frame: g('.frame'), tip: g('.tip') };
      });
      await page.setViewportSize({ width: 1100, height: 700 });
      await sleep(300);
      await page.screenshot({ path: path.join(SHOTS, name + '-overlay.png') });
      await page.setViewportSize({ width: 560, height: 900 });
    }
    await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: true });
    res.states[name] = st;
    await ctx.close();
    st.devLog = dv.out();
    await stop(dv);
    console.log(name, st.tsc ? 'tsc✗' : '', ov ? 'overlay' : '', st.console.filter((c) => c.type !== 'debug').length, 'console');
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
})();
