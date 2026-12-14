// Runs every my-cafe state of the deck (88) in a real Vite + React + Tailwind project and saves what the student sees.
// 1. PROJ (default /Users/haneul/my-cafe) is the project 81 made with `npm create vite@latest my-cafe -- --template react-ts`
//    and 84 set up with Tailwind (`npm install tailwindcss @tailwindcss/vite`, tailwindcss() in vite.config.ts,
//    src/index.css = @import "tailwindcss";). main.tsx keeps <StrictMode> the way Vite made it.
// 2. For each state in tools/pages/ the files go into PROJ/src, Prettier 3.8.1 saves them the way VS Code does, and
//    `tsc -p tsconfig.app.json` reports what VS Code underlines in red.
// 3. `npm run dev` serves the project; Chromium (Playwright, Korean locale) opens http://localhost:5173/ fresh for each
//    state at 560 css px wide. Then each step does what the student does (press a button on card k, type in the input,
//    wait) and takes a 2x screenshot. Console messages are kept with the step they came in, and document.title too.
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
const ONLY = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x, b.y, b.width, b.height] };
  });
  return { h1: pick('h1'), card: pick('div.rounded-2xl, p.rounded-2xl'), button: pick('button'), input: pick('input'), span: pick('span'),
           p: pick('p'), h2: pick('h2'), main: pick('main'), body: document.body.scrollHeight, title: document.title,
           inputValue: document.querySelector('input') ? document.querySelector('input').value : null };
}

(async () => {
  const resPath = path.join(OUT, 'res.json');
  const res = ONLY.length && fs.existsSync(resPath) ? JSON.parse(fs.readFileSync(resPath, 'utf8')) : { states: {} };
  Object.assign(res, { prettier: execFileSync('prettier', ['--version']).toString().trim(),
    node: execFileSync('node', ['-v'], { env: process.env }).toString().trim(),
    vite: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/vite/package.json'))).version,
    react: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/react/package.json'))).version,
    typescript: strip(execFileSync('npx', ['tsc', '-v'], { cwd: PROJ }).toString().trim()),
    tailwind: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/tailwindcss/package.json'))).version });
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
  for (const [name, sc] of Object.entries(SC)) {
    if (ONLY.length && !ONLY.includes(name)) continue;
    const src = path.join(PROJ, 'src');
    for (const d of ['components', 'data']) fs.rmSync(path.join(src, d), { recursive: true, force: true });
    const st = { files: {}, prettierError: {}, steps: [] };
    for (const f of sc.files) {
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
    const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    let log = [];
    const t0 = Date.now();
    page.on('console', (m) => log.push({ type: m.type(), text: m.text(), t: Date.now() - t0 }));
    page.on('pageerror', (e) => log.push({ type: 'pageerror', text: String(e.message), t: Date.now() - t0 }));
    await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });
    await sleep(800);
    for (const step of sc.steps) {
      for (const a of step.act || []) {
        if (a[0] === 'click') {
          const btn = page.locator('div.rounded-2xl').nth(a[1]).getByRole('button', { name: a[2], exact: true });
          for (let i = 0; i < a[3]; i++) { await btn.click(); await sleep(250); }
        } else if (a[0] === 'clickText') {
          const btn = page.getByRole('button', { name: a[1], exact: true }).first();
          for (let i = 0; i < a[2]; i++) { await btn.click(); await sleep(250); }
        } else if (a[0] === 'type') {
          await page.locator('input').first().pressSequentially(a[1], { delay: 120 });
          await sleep(300);
        } else if (a[0] === 'fill') {
          await page.locator('input').first().fill(a[1]);
          await sleep(300);
        } else if (a[0] === 'wait') {
          await sleep(a[1]);
        }
      }
      await page.mouse.move(2, 2);
      await sleep(250);
      const s = { shot: step.shot, console: log, dom: await page.evaluate(rects) };
      log = [];
      const ov = await page.$('vite-error-overlay');
      if (ov) {
        s.overlay = await page.evaluate(() => {
          const r = document.querySelector('vite-error-overlay').shadowRoot;
          const g = (q) => (r.querySelector(q) ? r.querySelector(q).textContent : '');
          return { plugin: g('.plugin'), message: g('.message-body'), file: g('.file'), frame: g('.frame'), tip: g('.tip') };
        });
      }
      await page.screenshot({ path: path.join(SHOTS, step.shot + '.png'), fullPage: true });
      st.steps.push(s);
    }
    st.devLog = strip(dv.out());
    res.states[name] = st;
    await ctx.close();
    await stop(dv);
    console.log(name, st.tsc ? 'tsc✗' : '', st.steps.map((s) => s.shot + ':' + s.console.length).join(' '));
  }
  await browser.close();
  fs.writeFileSync(resPath, JSON.stringify(res, null, 1));
})();
