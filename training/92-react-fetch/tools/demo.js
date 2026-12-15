// Runs every my-cafe state of the deck (92) against a real Python server, a real Vite dev server and Chromium.
// 1. PROJ (default /tmp/work/my-cafe): the project 81 made, with Tailwind (84). SERVER (default /tmp/work/cafe-server): the folder
//    with api/menus.json, served by `uv run python -m http.server 8000`.
// 2. Each state in tools/pages/ is copied into PROJ (src files and, for "@vite.config.ts", the config), Prettier 3.8.1 saves
//    them the way VS Code does, `tsc -p tsconfig.app.json` reports what VS Code underlines in red.
// 3. `npm run dev` serves PROJ; Chromium (Korean locale, 560 css px wide) opens each shot, presses the steps, keeps the console,
//    the rects of the page's parts, the Python server's request lines and the dev server's log lines.
//    Steps: [selector, n] click; ["type", selector, text]; ["@json", name] swaps api/menus.json first; ["@url", url] opens that
//    address instead; ["@server", "off"] stops the Python server for that shot.
// 4. Node scripts (tools/pages/scenarios.json "node") run with `node main.js` against the same server.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage: python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/tmp/work/my-cafe';
const SERVER = process.env.SERVER || '/tmp/work/cafe-server';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const JSONS = {
  default: [
    { id: 1, name: '아메리카노', price: 4500, soldOut: false },
    { id: 2, name: '라떼', price: 5000, soldOut: true },
    { id: 3, name: '모카', price: 5500, soldOut: false },
    { id: 4, name: '녹차', price: 4800, soldOut: false },
  ],
};
JSONS.price = JSONS.default.map((m) => (m.id === 1 ? { ...m, price: 4300 } : m));
JSONS.new = [...JSONS.default, { id: 5, name: '딸기라떼', price: 6000, soldOut: false }];
const writeJson = (name) => {
  fs.mkdirSync(path.join(SERVER, 'api'), { recursive: true });
  const p = path.join(SERVER, 'api/menus.json');
  fs.writeFileSync(p, '[\n' + JSONS[name].map((m) => '  ' + JSON.stringify(m)).join(',\n') + '\n]\n');
  spawnSync('prettier', ['--write', p]);
};

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), header: pick('header'), section: pick('section'), card: pick('div.rounded-2xl'), button: pick('button'),
           p: pick('p'), h2: pick('h2'), li: pick('li'), input: pick('input'), main: pick('main'), body: document.body.scrollHeight,
           unknown: [...document.querySelectorAll('*')].filter((n) => n instanceof HTMLUnknownElement).map((n) => n.outerHTML.slice(0, 80)) };
}

let py = null, pyLog = '';
async function startPy() {
  py = spawn('uv', ['run', 'python', '-m', 'http.server', '8000'], { cwd: SERVER, detached: true, env: (() => { const e = { ...process.env, PYTHONUNBUFFERED: '1' }; delete e.UV_NATIVE_TLS; return e; })() });
  py.stdout.on('data', (d) => { pyLog += d; });
  py.stderr.on('data', (d) => { pyLog += d; });
  for (let i = 0; i < 50 && !pyLog.includes('Serving HTTP'); i++) await sleep(200);
}
async function stopPy() { try { process.kill(-py.pid, 'SIGTERM'); } catch (e) {} await sleep(500); }
const pyLines = (from) => pyLog.slice(from).split('\n').filter((l) => l.trim() && !l.startsWith('warning:'));

(async () => {
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: process.version,
                vite: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/vite/package.json'))).version,
                react: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/react/package.json'))).version,
                typescript: strip(execFileSync('npx', ['tsc', '-v'], { cwd: PROJ }).toString().trim()),
                tailwind: JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/tailwindcss/package.json'))).version,
                python: execFileSync('python3', ['--version']).toString().trim(), uv: execFileSync('uv', ['--version']).toString().trim(), states: {}, node_runs: {} };
  writeJson('default');
  await startPy();
  res.pyStart = pyLines(0);
  // ---- plain Node scripts (no browser, so no CORS) ----
  const nd = '/tmp/work/nodejs';
  fs.mkdirSync(nd, { recursive: true });
  for (const [name, code] of Object.entries(SC.node)) {
    fs.writeFileSync(path.join(nd, 'main.js'), code);
    spawnSync('prettier', ['--write', path.join(nd, 'main.js')]);
    const from = pyLog.length;
    const r = spawnSync('node', ['main.js'], { cwd: nd, env: { ...process.env, FORCE_COLOR: '0' } });
    await sleep(300);
    res.node_runs[name] = { code: fs.readFileSync(path.join(nd, 'main.js'), 'utf8'), out: strip(r.stdout.toString() + r.stderr.toString()).trim(), server: pyLines(from) };
    console.log('node', name, JSON.stringify(res.node_runs[name].out).slice(0, 80));
  }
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
  for (const [name, files] of Object.entries(SC.states)) {
    const src = path.join(PROJ, 'src');
    fs.rmSync(path.join(src, 'components'), { recursive: true, force: true });
    fs.rmSync(path.join(src, 'data'), { recursive: true, force: true });
    const st = { files: {}, prettierError: {} };
    for (const f of files.files) {
      const to = f.startsWith('@') ? path.join(PROJ, f.slice(1)) : path.join(src, f);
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
    if (!res.devStart) res.devStart = strip(dv.out());
    st.shots = {};
    for (const [shot, steps0] of Object.entries(files.shots)) {
      writeJson('default');
      let steps = steps0, url = 'http://localhost:5173/', off = false;
      for (const s of steps0) {
        if (s[0] === '@json') writeJson(s[1]);
        if (s[0] === '@url') url = s[1];
        if (s[0] === '@server') off = true;
      }
      steps = steps0.filter((s) => !String(s[0]).startsWith('@'));
      if (off) await stopPy();
      const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
      const page = await ctx.newPage();
      const sh = { console: [] };
      page.on('console', (m) => sh.console.push({ type: m.type(), text: m.text() }));
      page.on('pageerror', (e) => sh.console.push({ type: 'pageerror', text: String(e.message) }));
      const pyFrom = pyLog.length, devFrom = dv.out().length;
      await page.goto(url, { waitUntil: 'load' });
      await sleep(1800);
      sh.loadConsole = sh.console.length;
      for (const st_ of steps) {
        if (st_[0] === 'type') await page.locator(st_[1]).first().pressSequentially(st_[2], { delay: 60 });
        else await page.locator(st_[0]).nth(st_[1]).click();
        await sleep(250);
      }
      await page.mouse.move(2, 2);
      await sleep(400);
      sh.dom = await page.evaluate(rects);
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
      sh.console = sh.console.slice(0, 40);
      const lines = pyLines(pyFrom);
      sh.serverTotal = lines.length;
      sh.server = lines.slice(0, 8);
      sh.dev = strip(dv.out().slice(devFrom)).split('\n').filter((l) => l.trim()).slice(0, 8);
      st.shots[shot] = sh;
      await ctx.close();
      if (off) await startPy();
      console.log(' ', shot, ov ? 'overlay' : '', sh.console.filter((c) => c.type !== 'debug').length, 'console', lines.length, 'server');
    }
    res[`dev_${name}`] = undefined;
    res.states[name] = st;
    await stop(dv);
    console.log(name, st.tsc ? 'tsc✗' : '');
  }
  await browser.close();
  await stopPy();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
})();
