// Runs every my-cafe state of the deck (91) in a real Vite + React + Tailwind project and saves what the student sees.
// 1. PROJ (default /tmp/work/my-cafe) is the project 81 made with `npm create vite@latest my-cafe -- --template react-ts`
//    and 84 set up with Tailwind (`npm install tailwindcss @tailwindcss/vite`, tailwindcss() in vite.config.ts,
//    src/index.css = @import "tailwindcss";). demo.sh makes it.
// 2. For each state in tools/pages/ the files go into PROJ/src, Prettier 3.8.1 saves them the way VS Code does, and
//    `tsc -p tsconfig.app.json` reports what VS Code underlines in red.
// 3. `npm run dev` serves the project; Chromium (Playwright, Korean locale) opens http://localhost:5173/ fresh for each
//    shot at 560 css px wide, presses the buttons the shot lists (real mouse clicks, real typing), takes a 2x screenshot,
//    keeps console messages and uncaught errors, the rects of the page's parts, and, when Vite shows its red error
//    screen, that screen's text and a screenshot of it.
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
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), header: pick('header'), section: pick('section'), card: pick('div.rounded-2xl'), button: pick('button'),
           p: pick('p'), h2: pick('h2'), li: pick('li'), input: pick('input'), main: pick('main'), body: document.body.scrollHeight,
           unknown: [...document.querySelectorAll('*')].filter((n) => n instanceof HTMLUnknownElement).map((n) => n.outerHTML.slice(0, 80)) };
}

(async () => {
  const prev = process.env.ONLY && fs.existsSync(path.join(OUT, 'res.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'))) : null;
  const res = prev || { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: process.version,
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
    if (process.env.ONLY && !process.env.ONLY.split(',').includes(name)) continue;
    const src = path.join(PROJ, 'src');
    fs.rmSync(path.join(src, 'components'), { recursive: true, force: true });
    fs.rmSync(path.join(src, 'data'), { recursive: true, force: true });
    const st = { files: {}, prettierError: {} };
    for (const f of files.files) {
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
    st.shots = {};
    for (const [shot, steps] of Object.entries(SC[name].shots)) {
      const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
      const page = await ctx.newPage();
      const sh = { console: [] };
      page.on('console', (m) => sh.console.push({ type: m.type(), text: m.text() }));
      page.on('pageerror', (e) => sh.console.push({ type: 'pageerror', text: String(e.message) }));
      await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });
      await sleep(800);
      sh.loadConsole = sh.console.length;
      for (const st_ of steps) {
        if (st_[0] === 'type') await page.locator(st_[1]).first().pressSequentially(st_[2], { delay: 60 });
        else if (st_[0] === 'reload') { sh.console.push({ type: 'reload', text: '' }); await page.reload({ waitUntil: 'networkidle' }); await sleep(800); }
        else if (st_[0] === 'eval') { const r = await page.evaluate(st_[1]); (sh.evals = sh.evals || []).push({ code: st_[1], result: r === undefined ? '__undefined__' : r }); }
        else await page.locator(st_[0]).nth(st_[1]).click();
        await sleep(250);
        (sh.lsSteps = sh.lsSteps || []).push(await page.evaluate(() => Object.fromEntries(Object.entries(localStorage))));
      }
      await page.mouse.move(2, 2);
      await sleep(400);
      sh.dom = await page.evaluate(rects);
      sh.ls = await page.evaluate(() => Object.fromEntries(Object.entries(localStorage)));
      const ov = await page.$('vite-error-overlay');
      if (ov) {
        sh.overlay = await page.evaluate(() => {
          const r = document.querySelector('vite-error-overlay').shadowRoot;
          const g = (s) => (r.querySelector(s) ? r.querySelector(s).textContent : '');
          return { plugin: g('.plugin'), message: g('.message-body'), file: g('.file'), frame: g('.frame'), tip: g('.tip') };
        });
        await page.setViewportSize({ width: 1100, height: 700 });
        await sleep(300);
        await page.screenshot({ path: path.join(SHOTS, shot + '-overlay.png') });
        await page.setViewportSize({ width: 560, height: 900 });
      }
      await page.screenshot({ path: path.join(SHOTS, shot + '.png'), fullPage: true });
      sh.consoleTotal = sh.console.length;
      sh.console = sh.console.slice(0, 80);
      st.shots[shot] = sh;
      await ctx.close();
      console.log(' ', shot, ov ? 'overlay' : '', sh.console.filter((c) => c.type !== 'debug').length, 'console');
    }
    res.states[name] = st;
    st.devLog = dv.out();
    await stop(dv);
    console.log(name, st.tsc ? 'tsc✗' : '');
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
})();
