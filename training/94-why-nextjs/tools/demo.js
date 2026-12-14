// Runs the two projects of the deck (94) for real and saves what the student would see.
// Before: tools/setup.sh (Node 26 first in PATH) makes /tmp/work/my-cafe (Vite), /tmp/work/next-cafe (Next.js) and
// /tmp/work/cafe-server (api/menus.json for the Vite app, python3 -m http.server 8000 as in 92).
// 1. dev servers: `npm run dev` in both. For each: the raw HTML the server sends (what Ctrl+U shows), the title it sends for
//    /about, a 2x Chromium screenshot at 560 css px, and the same page with JavaScript turned off.
// 2. production builds: `npm run build` in both (its terminal output kept), `vite preview` and `next start`, then each page
//    is opened with a slow network and a 4x slower CPU (Chrome DevTools throttling) while the screen is recorded; the time
//    when the first menu name is on screen is measured inside the page.
// 3. errors: `next dev` under Node 18, a page that uses useState (88), a page that reads localStorage (91).
// Saves tools/out/res.json and tools/out/shots/*.png. Usage: node tools/demo.js   (PATH must start with Node 26)
const { chromium } = require('playwright');
const { spawn, spawnSync, execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');
const W = '/tmp/work';
const VITE = path.join(W, 'my-cafe'), NEXT = path.join(W, 'next-cafe'), API = path.join(W, 'cafe-server');
const OUT = path.join(__dirname, 'out'), SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*[A-Za-z]/g, '');
const N18 = process.env.N18 || '/tmp/n18/node_modules/node/bin';

function get(url) {
  return new Promise((ok, bad) => http.get(url, (r) => { let b = ''; r.setEncoding('utf8'); r.on('data', (d) => (b += d)); r.on('end', () => ok({ status: r.statusCode, body: b })); }).on('error', bad));
}

function start(cmd, args, cwd, ready, env = {}) {
  const p = spawn(cmd, args, { cwd, detached: true, env: { ...process.env, ...env } });
  const s = { p, out: '' };
  p.stdout.on('data', (d) => (s.out += d));
  p.stderr.on('data', (d) => (s.out += d));
  s.ready = (async () => { for (let i = 0; i < 300 && !strip(s.out).includes(ready); i++) await sleep(200); await sleep(500); })();
  return s;
}
function stop(s) { try { process.kill(-s.p.pid, 'SIGTERM'); } catch (e) {} }

async function shot(browser, url, name, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: opts.h || 760 }, deviceScaleFactor: 2, locale: 'ko-KR', javaScriptEnabled: opts.js !== false });
  const page = await ctx.newPage();
  const cons = [];
  page.on('console', (m) => cons.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', (e) => cons.push({ type: 'pageerror', text: e.message }));
  await page.goto(url, { waitUntil: 'load' });
  await sleep(opts.wait || 1500);
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: !!opts.full });
  const text = await page.evaluate(() => document.body ? document.body.innerText : '');
  const title = await page.title();
  await ctx.close();
  return { console: cons, text, title };
}

// a slow phone: Chrome's "Fast 4G"-like network made slower, and a 4x slower CPU
const NET = { offline: false, latency: 300, downloadThroughput: (700 * 1024) / 8, uploadThroughput: (700 * 1024) / 8 };
async function film(browser, url, name) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: 760 }, deviceScaleFactor: 1, locale: 'ko-KR' });
  await ctx.addInitScript(() => {
    window.__seen = null;
    const t0 = performance.now();
    const tick = () => {
      if (!window.__seen && document.body && document.body.innerText.includes('아메리카노')) window.__seen = performance.now();
      if (!window.__seen) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp.send('Network.emulateNetworkConditions', NET);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  const reqs = [];
  page.on('requestfinished', async (r) => { const t = r.timing(); reqs.push({ url: r.url().replace(/^https?:\/\/[^/]+/, ''), type: r.resourceType(), start: t.startTime, end: t.responseEnd }); });
  const frames = [];
  cdp.on('Page.screencastFrame', async (f) => { frames.push({ t: f.metadata.timestamp, data: f.data }); try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {} });
  await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1 });
  await sleep(300);
  const t0 = Date.now() / 1000;
  await page.goto(url, { waitUntil: 'load' });
  for (let i = 0; i < 100; i++) { if (await page.evaluate(() => window.__seen)) break; await sleep(100); }
  await sleep(1200);
  await cdp.send('Page.stopScreencast');
  const perf = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    return { seen: window.__seen, fcp: fcp ? fcp.startTime : null, load: nav.loadEventEnd, ttfb: nav.responseStart,
             res: performance.getEntriesByType('resource').map((r) => ({ name: r.name.replace(/^https?:\/\/[^/]+/, ''), start: r.startTime, end: r.responseEnd, size: r.transferSize })) };
  });
  const dir = path.join(SHOTS, name);
  fs.mkdirSync(dir, { recursive: true });
  const kept = [];
  frames.forEach((f, i) => { const ms = Math.round((f.t - t0) * 1000); const fn = `f${String(i).padStart(3, '0')}_${ms}.png`; fs.writeFileSync(path.join(dir, fn), Buffer.from(f.data, 'base64')); kept.push({ fn, ms }); });
  await ctx.close();
  return { perf, frames: kept };
}

(async () => {
  const pkg = (d, n) => JSON.parse(fs.readFileSync(path.join(d, 'node_modules', n, 'package.json'))).version;
  const res = { node: process.version, npm: execFileSync('npm', ['-v']).toString().trim(), next: pkg(NEXT, 'next'), react: pkg(NEXT, 'react'), vite: pkg(VITE, 'vite'),
                viteReact: pkg(VITE, 'react'), tailwindVite: pkg(VITE, 'tailwindcss'), tailwindNext: pkg(NEXT, 'tailwindcss'), files: {}, dev: {}, prod: {}, errors: {} };
  for (const f of ['app/page.tsx', 'app/about/page.tsx', 'app/layout.tsx', 'components/MenuCard.tsx', 'data/menu.ts', 'package.json', 'next.config.ts']) res.files['next/' + f] = fs.readFileSync(path.join(NEXT, f), 'utf8');
  for (const f of ['index.html', 'src/main.tsx', 'src/App.tsx', 'src/components/MenuList.tsx', 'package.json', 'vite.config.ts']) res.files['vite/' + f] = fs.readFileSync(path.join(VITE, f), 'utf8');
  res.lsVite = execFileSync('ls', ['-a', VITE]).toString().split('\n').filter(Boolean);
  res.lsNext = execFileSync('ls', ['-a', NEXT]).toString().split('\n').filter(Boolean);
  const browser = await chromium.launch();
  const py = start('python3', ['-m', 'http.server', '8000'], API, 'Serving HTTP');
  await py.ready;

  // 1. dev servers
  const vd = start('npm', ['run', 'dev', '--', '--port', '5173', '--strictPort'], VITE, 'Local:');
  const nd = start('npm', ['run', 'dev'], NEXT, 'Ready in');
  await vd.ready; await nd.ready;
  res.dev.viteLog = strip(vd.out); res.dev.nextLog = strip(nd.out);
  await get('http://localhost:3000/'); await get('http://localhost:3000/about');   // first compile
  res.dev.viteHtml = (await get('http://localhost:5173/')).body;
  res.dev.viteAbout = (await get('http://localhost:5173/about')).body;
  res.dev.nextHtml = (await get('http://localhost:3000/')).body;
  res.dev.nextAbout = (await get('http://localhost:3000/about')).body;
  res.dev.vite = await shot(browser, 'http://localhost:5173/', 'vite_dev', { wait: 2000 });
  res.dev.viteNoJs = await shot(browser, 'http://localhost:5173/', 'vite_nojs', { js: false });
  res.dev.next = await shot(browser, 'http://localhost:3000/', 'next_dev', { wait: 2500 });
  res.dev.nextNoJs = await shot(browser, 'http://localhost:3000/', 'next_nojs', { js: false });
  res.dev.nextAboutShot = await shot(browser, 'http://localhost:3000/about', 'next_about', { wait: 2000 });
  res.dev.nextLog2 = strip(nd.out);

  // 3b, 3c. errors in a running next dev: swap app/page.tsx, open the page, keep the terminal and the overlay
  const page0 = fs.readFileSync(path.join(NEXT, 'app/page.tsx'), 'utf8');
  for (const name of ['e_usestate', 'e_storage']) {
    const before = nd.out.length;
    fs.copyFileSync(path.join(__dirname, 'errors', name + '.tsx'), path.join(NEXT, 'app/page.tsx'));
    await sleep(2500);
    const ctx = await browser.newContext({ viewport: { width: 1100, height: 760 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    const cons = [];
    page.on('console', (m) => cons.push({ type: m.type(), text: m.text() }));
    page.on('pageerror', (e) => cons.push({ type: 'pageerror', text: e.message }));
    await page.goto('http://localhost:3000/', { waitUntil: 'load' }).catch(() => {});
    await sleep(4000);
    await page.screenshot({ path: path.join(SHOTS, name + '.png') });
    // the overlay lives in a shadow root (nextjs-portal); read its text
    const overlay = await page.evaluate(() => { const h = document.querySelector('nextjs-portal'); return h && h.shadowRoot ? h.shadowRoot.textContent : null; });
    res.errors[name] = { file: fs.readFileSync(path.join(NEXT, 'app/page.tsx'), 'utf8'), terminal: strip(nd.out.slice(before)), console: cons, overlay };
    await ctx.close();
  }
  fs.writeFileSync(path.join(NEXT, 'app/page.tsx'), page0);
  await sleep(2000);
  stop(vd); stop(nd);
  await sleep(1500);

  // 3a. Node 18
  const r18 = spawnSync('npm', ['run', 'dev'], { cwd: NEXT, env: { ...process.env, PATH: N18 + ':' + process.env.PATH }, timeout: 60000 });
  res.errors.node18 = { node: spawnSync(N18 + '/node', ['-v']).stdout.toString().trim(), out: strip(r18.stdout.toString() + r18.stderr.toString()) };

  // 2. production builds
  const vb = spawnSync('npm', ['run', 'build'], { cwd: VITE, env: process.env });
  res.prod.viteBuild = strip(vb.stdout.toString() + vb.stderr.toString());
  const nb = spawnSync('npm', ['run', 'build'], { cwd: NEXT, env: { ...process.env, NEXT_TELEMETRY_DISABLED: '1' } });
  res.prod.nextBuild = strip(nb.stdout.toString() + nb.stderr.toString());
  res.prod.lsDist = execFileSync('ls', ['-a', path.join(VITE, 'dist')]).toString().split('\n').filter(Boolean);
  res.prod.lsDotNext = execFileSync('ls', ['-a', path.join(NEXT, '.next')]).toString().split('\n').filter(Boolean);
  const vp = start('npx', ['vite', 'preview', '--port', '4173', '--strictPort'], VITE, 'Local:');
  const ns = start('npm', ['start'], NEXT, 'Ready in');
  await vp.ready; await ns.ready;
  res.prod.nextStartLog = strip(ns.out);
  res.prod.viteProdHtml = (await get('http://localhost:4173/')).body;
  res.prod.nextProdHtml = (await get('http://localhost:3000/')).body;
  res.prod.runs = [];
  for (let k = 0; k < 3; k++) {
    const v = await film(browser, 'http://localhost:4173/', 'film_vite_' + k);
    const n = await film(browser, 'http://localhost:3000/', 'film_next_' + k);
    res.prod.runs.push({ vite: v, next: n });
  }
  stop(vp); stop(ns); stop(py);
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  console.log('saved', Object.keys(res));
  process.exit(0);
})();
