// Runs the real Vite react-ts template the way the class does and saves what the student sees (deck 82).
// 1. The project is /Users/haneul/my-cafe, made with `npm create vite@latest my-cafe -- --template react-ts`
//    and `npm install` (create-vite 9.4.0, Vite 8, React 19). A pristine copy without node_modules sits in PRISTINE.
// 2. Each scenario resets the project files to the pristine copy, writes the files of tools/files/NAME/
//    (formatted by Prettier 3.8.1 the way VS Code saves; a file Prettier cannot read stays as typed),
//    starts `npm run dev` in a real terminal (script), opens http://localhost:5173/ in Chromium (Playwright)
//    and saves a 2x screenshot, console messages, the raw HTML the server sent, the DOM inside #root,
//    and the Vite error overlay text when there is one.
// 3. Terminal runs: npm run dev, an HMR edit, npm run build, npm run dev outside the project, a changed port.
// Saves tools/out/res.json and tools/out/shots/*.png.
// Usage (chapter folder): node tools/demo.js   (PRISTINE=/tmp/vite/pristine by default)
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = '/Users/haneul/my-cafe';
const PRISTINE = process.env.PRISTINE || '/tmp/vite/pristine';
const FILES = path.join(__dirname, 'files');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const clean = s => s.replace(/\r/g, '').replace(/\x1b\[1G\x1b\[0K[\\|/-]?/g, '').replace(/\x1b\[2K/g, '').replace(/\x1b\[\d*G/g, '');

function reset(name) {
  for (const f of fs.readdirSync(PROJ)) if (f !== 'node_modules') fs.rmSync(path.join(PROJ, f), { recursive: true, force: true });
  fs.rmSync(path.join(PROJ, 'dist'), { recursive: true, force: true });
  fs.cpSync(PRISTINE, PROJ, { recursive: true });
  const written = {};
  if (name && fs.existsSync(path.join(FILES, name))) {
    for (const f of fs.readdirSync(path.join(FILES, name))) {
      const dest = path.join(PROJ, f.endsWith('.tsx') || f.endsWith('.css') ? 'src' : '', f);
      fs.copyFileSync(path.join(FILES, name, f), dest);
      const r = spawnSync('prettier', ['--write', dest], { encoding: 'utf8' });
      written[f] = { text: fs.readFileSync(dest, 'utf8'), prettier: r.status === 0 ? 'ok' : (r.stderr || '').split('\n')[0] };
    }
  }
  return written;
}

function run(cmd, cwd, ms = 20000) {
  const r = spawnSync('script', ['-qc', cmd, '/dev/null'], { cwd, encoding: 'utf8', timeout: ms, env: { ...process.env, HOME: '/Users/haneul', FORCE_COLOR: '1' } });
  return clean(r.stdout || '');
}

function startDev(cwd = PROJ) {
  fs.rmSync(path.join(PROJ, 'node_modules/.vite/lock'), { recursive: true, force: true });
  const p = spawn('script', ['-qfc', 'npm run dev', '/dev/null'], { cwd, detached: true, env: { ...process.env, HOME: '/Users/haneul', FORCE_COLOR: '1' } });
  let log = '';
  p.stdout.on('data', d => { log += d.toString(); });
  return { p, log: () => clean(log), stop: () => { spawnSync('pkill', ['-INT', '-f', 'vite/bin/vite']); spawnSync('sleep', ['1']); spawnSync('pkill', ['-9', '-f', 'vite/bin/vite|npm run dev']); try { process.kill(-p.pid, 'SIGKILL'); } catch (e) {} fs.rmSync(path.join(PROJ, 'node_modules/.vite/lock'), { recursive: true, force: true }); for (let i = 0; i < 50 && spawnSync('curl', ['-s', '-o', '/dev/null', 'http://localhost:5173/']).status === 0; i++) spawnSync('sleep', ['0.2']); } };
}

async function waitFor(fn, ms = 15000) {
  const t = Date.now();
  while (Date.now() - t < ms) { if (fn()) return true; await sleep(150); }
  return false;
}

async function capture(browser, name, url, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: opts.w || 1200, height: opts.h || 760 }, deviceScaleFactor: 2, locale: 'ko-KR', colorScheme: 'light', javaScriptEnabled: opts.js !== false });
  const page = await ctx.newPage();
  const logs = [];
  page.on('console', m => logs.push({ kind: m.type(), text: m.text(), loc: m.location() }));
  page.on('pageerror', e => logs.push({ kind: 'pageerror', name: e && e.name, text: String(e && e.message || e) }));
  page.on('requestfailed', r => logs.push({ kind: 'requestfailed', text: r.failure() && r.failure().errorText, url: r.url() }));
  await page.goto(url, { waitUntil: 'load' }).catch(e => logs.push({ kind: 'goto', text: String(e.message) }));
  await sleep(opts.wait || 1500);
  const out = { url, logs };
  out.title = await page.title().catch(() => '');
  out.root = await page.evaluate(() => { const r = document.getElementById('root') || document.getElementById('app'); return r ? r.outerHTML : null; }).catch(() => null);
  out.body = await page.evaluate(() => document.body ? document.body.innerHTML : null).catch(() => null);
  out.overlay = await page.evaluate(() => {
    const o = document.querySelector('vite-error-overlay');
    if (!o || !o.shadowRoot) return null;
    const q = s => { const el = o.shadowRoot.querySelector(s); return el ? el.textContent : null; };
    return { message: q('.message'), file: q('.file'), frame: q('.frame'), plugin: q('.plugin') };
  }).catch(() => null);
  out.rects = await page.evaluate(() => [...document.querySelectorAll('h1, p, ul, li, button, #root, main')].map(el => ({ tag: el.tagName.toLowerCase(), text: el.textContent.trim().slice(0, 40), r: (b => [b.x, b.y, b.width, b.height])(el.getBoundingClientRect()) }))).catch(() => []);
  const f = `${name}.png`;
  await page.screenshot({ path: path.join(SHOTS, f) });
  out.shot = f;
  await ctx.close();
  return out;
}

(async () => {
  const res = { node: process.version, prettier: execFileSync('prettier', ['--version']).toString().trim(), scen: {}, term: {} };
  res.vite = JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/vite/package.json'))).version;
  res.react = JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/react/package.json'))).version;
  res.ts = JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules/typescript/package.json'))).version;
  const browser = await chromium.launch();
  res.chromium = browser.version();

  // base: the template as created, plus the HMR edit while the server runs
  reset(null);
  res.tree = execFileSync('find', ['.', '-path', './node_modules', '-prune', '-o', '-print'], { cwd: PROJ }).toString().split('\n').filter(Boolean).sort();
  res.files = {};
  for (const f of ['index.html', 'package.json', 'vite.config.ts', 'tsconfig.json', 'tsconfig.app.json', 'tsconfig.node.json', '.gitignore', '.oxlintrc.json', 'src/main.tsx', 'src/App.tsx', 'src/index.css', 'src/App.css'])
    res.files[f] = fs.readFileSync(path.join(PROJ, f), 'utf8');
  let dev = startDev();
  await waitFor(() => /Local:/.test(dev.log()));
  res.term.dev = dev.log();
  res.raw = execFileSync('curl', ['-s', 'http://localhost:5173/']).toString();
  res.mainjs = execFileSync('curl', ['-s', 'http://localhost:5173/src/main.tsx']).toString();
  res.appjs = execFileSync('curl', ['-s', 'http://localhost:5173/src/App.tsx']).toString();
  res.scen.base = await capture(browser, 'base', 'http://localhost:5173/');
  res.scen.nojs = await capture(browser, 'nojs', 'http://localhost:5173/', { js: false, wait: 500 });
  // HMR: open the page, then save App.tsx
  {
    const ctx = await browser.newContext({ viewport: { width: 1200, height: 760 }, deviceScaleFactor: 2, colorScheme: 'light' });
    const page = await ctx.newPage();
    await page.goto('http://localhost:5173/');
    await sleep(1200);
    await page.evaluate(() => { window.__mark = 'same page'; });
    const before = dev.log().length;
    const dest = path.join(PROJ, 'src/App.tsx');
    fs.copyFileSync(path.join(FILES, 'hello/App.tsx'), '/tmp/vite/App.tsx');
    spawnSync('prettier', ['--write', '/tmp/vite/App.tsx']);
    fs.copyFileSync('/tmp/vite/App.tsx', dest);
    res.hello = fs.readFileSync(dest, 'utf8');
    await sleep(2500);
    res.term.hmr = dev.log().slice(before);
    res.hmrSamePage = await page.evaluate(() => window.__mark === 'same page');
    await page.screenshot({ path: path.join(SHOTS, 'hello.png') });
    res.scen.hello = { shot: 'hello.png', rects: await page.evaluate(() => [...document.querySelectorAll('h1')].map(el => (b => [b.x, b.y, b.width, b.height])(el.getBoundingClientRect()))) };
    await ctx.close();
  }
  dev.stop();
  await sleep(800);

  {
    reset(null);
    dev = startDev();
    await waitFor(() => /Local:/.test(dev.log()));
    const ctx = await browser.newContext({ viewport: { width: 1200, height: 760 }, deviceScaleFactor: 2, colorScheme: 'light' });
    const page = await ctx.newPage();
    await page.goto('http://localhost:5173/');
    await sleep(1500);
    const before = dev.log().length;
    fs.copyFileSync(path.join(FILES, 'twoparents/App.tsx'), path.join(PROJ, 'src/App.tsx'));
    await sleep(3000);
    res.term.overlay = dev.log().slice(before);
    res.overlayHmr = await page.evaluate(() => {
      const o = document.querySelector('vite-error-overlay');
      if (!o || !o.shadowRoot) return null;
      const q = s => { const el = o.shadowRoot.querySelector(s); return el ? el.textContent : null; };
      return { message: q('.message'), file: q('.file'), frame: q('.frame'), plugin: q('.plugin'), tip: q('.tip') };
    });
    await page.screenshot({ path: path.join(SHOTS, 'overlay.png') });
    await ctx.close();
    dev.stop();
    await sleep(800);
  }
  for (const name of ['inroot', 'noroot', 'noexport', 'twoparents', 'cafe']) {
    const w = reset(name);
    dev = startDev();
    await waitFor(() => /Local:/.test(dev.log()));
    res.scen[name] = await capture(browser, name, 'http://localhost:5173/', { wait: 2500 });
    res.scen[name].files = w;
    if (name === 'inroot') res.scen.inrootNojs = await capture(browser, 'inroot-nojs', 'http://localhost:5173/', { js: false, wait: 500 });
    await sleep(500);
    res.scen[name].term = dev.log();
    dev.stop();
    await sleep(800);
  }

  // open index.html by double-click (file://)
  reset(null);
  res.scen.file = await capture(browser, 'file', 'file:///Users/haneul/my-cafe/index.html', { wait: 1000 });

  // terminal runs
  reset(null);
  res.term.build = run('npm run build', PROJ, 60000);
  res.dist = execFileSync('find', ['dist', '-type', 'f'], { cwd: PROJ }).toString().split('\n').filter(Boolean).sort();
  res.distIndex = fs.readFileSync(path.join(PROJ, 'dist/index.html'), 'utf8');
  fs.rmSync(path.join(PROJ, 'dist'), { recursive: true, force: true });
  res.term.wrongdir = run('npm run dev', '/Users/haneul', 20000);
  const wp = reset('port');
  res.port = wp;
  dev = startDev();
  await waitFor(() => /Local:/.test(dev.log()));
  res.term.port = dev.log();
  dev.stop();
  reset(null);
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 2));
  console.log('saved', Object.keys(res.scen));
  process.exit(0);
})();
