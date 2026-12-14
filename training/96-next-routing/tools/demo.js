// Runs every project state of the deck (96) for real and keeps what the slides show.
// NEXT (default /tmp/work/next-cafe): the project 95 made (create-next-app 16.5.1, recommended defaults).
// VITE (default /tmp/work/my-cafe): the Vite + React + Tailwind project of 81-93, for part 1.
// For each state in tools/pages/: the project's app/ (or src/App.tsx) is reset, the state's files are copied in and saved
// with Prettier 3.8.1 (as VS Code does on save), `next typegen` + `tsc --noEmit` report what VS Code underlines, the dev
// server starts (next dev on 3000, vite on 5173), and Chromium (Korean locale, 560 css px wide, deviceScaleFactor 2) opens
// each shot, runs its steps (fill, click, reload, back, net = start counting requests) and keeps the screenshot, Console,
// requests, the page's element rects and the dev server's terminal lines. Saves tools/out/res.json and tools/out/shots/.
// Usage: PATH=/tmp/n26/node_modules/node/bin:$PATH python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const NEXT = process.env.NEXT || '/tmp/work/next-cafe';
const VITE = process.env.VITE || '/tmp/work/my-cafe';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const ONLY = process.argv[2] ? process.argv[2].split(',') : null;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const ver = (proj, pkg) => JSON.parse(fs.readFileSync(path.join(proj, 'node_modules', pkg, 'package.json'))).version;

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + scrollX, b.y + scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), p: pick('p'), li: pick('li'), a: pick('a'), nav: pick('nav'), input: pick('input'), main: pick('main'), button: pick('button'),
           navHtml: document.querySelector('nav') ? document.querySelector('nav').outerHTML : '', text: document.body.innerText.slice(0, 400), title: document.title };
}

function resetNext(files) {
  for (const f of fs.readdirSync(path.join(NEXT, 'app'))) if (!['favicon.ico', 'globals.css'].includes(f)) fs.rmSync(path.join(NEXT, 'app', f), { recursive: true, force: true });
  fs.rmSync(path.join(NEXT, 'data'), { recursive: true, force: true });
}

(async () => {
  const resPath = path.join(OUT, 'res.json');
  const res = ONLY && fs.existsSync(resPath) ? JSON.parse(fs.readFileSync(resPath)) : { states: {} };
  Object.assign(res, { node: process.version, prettier: execFileSync('prettier', ['--version']).toString().trim(), next: ver(NEXT, 'next'),
    react: ver(NEXT, 'react'), typescript: ver(NEXT, 'typescript'), tailwind: ver(NEXT, 'tailwindcss'), vite: ver(VITE, 'vite') });
  const browser = await chromium.launch();
  res.chromium = browser.version();
  for (const [name, st0] of Object.entries(SC)) {
    if (ONLY && !ONLY.includes(name)) continue;
    const proj = st0.proj === 'next' ? NEXT : VITE;
    if (st0.proj === 'next') resetNext();
    const st = { proj: st0.proj, files: {}, prettierError: {} };
    for (const f of st0.files) {
      const to = path.join(proj, f);
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(path.join(PAGES, name, f), to);
      const r = spawnSync('prettier', ['--write', to]);
      if (r.status !== 0) st.prettierError[f] = strip(r.stderr.toString());
      st.files[f] = fs.readFileSync(to, 'utf8');
    }
    if (st0.proj === 'next') {
      spawnSync('npx', ['next', 'typegen'], { cwd: proj });
      const t = spawnSync('npx', ['tsc', '--noEmit', '--pretty', 'false'], { cwd: proj });
      st.tsc = strip(t.stdout.toString() + t.stderr.toString()).trim();
    } else {
      const t = spawnSync('npx', ['tsc', '-p', 'tsconfig.app.json', '--noEmit', '--pretty', 'false'], { cwd: proj });
      st.tsc = strip(t.stdout.toString() + t.stderr.toString()).trim();
    }
    const port = st0.proj === 'next' ? 3000 : 5173;
    const args = st0.proj === 'next' ? ['next', 'dev', '-p', '3000'] : ['vite', '--port', '5173', '--strictPort'];
    spawnSync('pkill', ['-f', 'next dev']); spawnSync('pkill', ['-f', 'next-server']); spawnSync('pkill', ['-f', 'vite --port']);
    await sleep(800);
    fs.rmSync(path.join(proj, '.next'), { recursive: true, force: true });
    const dev = spawn('npx', args, { cwd: proj, detached: true, env: { ...process.env, FORCE_COLOR: '0', NEXT_TELEMETRY_DISABLED: '1' } });
    let devOut = '';
    dev.stdout.on('data', (d) => { devOut += d; });
    dev.stderr.on('data', (d) => { devOut += d; });
    for (let i = 0; i < 150 && !/Ready in|Local:/.test(strip(devOut)); i++) await sleep(200);
    if (!new RegExp(':' + port).test(strip(devOut))) console.log('DEV START PROBLEM', strip(devOut));
    await sleep(500);
    st.devStart = strip(devOut);
    st.shots = {};
    for (const [shot, sh0] of Object.entries(st0.shots)) {
      const base = `http://localhost:${port}`;
      try { execFileSync('curl', ['-s', '-o', '/dev/null', base + sh0.url], { timeout: 60000 }); } catch (e) {}
      await sleep(400);
      const ctx = await browser.newContext({ viewport: { width: 560, height: sh0.vh || 900 }, deviceScaleFactor: 2, locale: 'ko-KR', colorScheme: 'light' });
      const page = await ctx.newPage();
      const sh = { console: [], requests: [] };
      let rec = false;
      page.on('console', (m) => sh.console.push({ type: m.type(), text: m.text() }));
      page.on('pageerror', (e) => sh.console.push({ type: 'pageerror', text: String(e.message) }));
      page.on('request', (r) => { if (rec) sh.requests.push({ type: r.resourceType(), url: r.url().replace(base, '') }); });
      const devFrom = devOut.length;
      await page.goto(base + sh0.url, { waitUntil: 'load' });
      await sleep(2500);
      sh.urlBefore = page.url().replace(base, '');
      for (const s of sh0.steps || []) {
        if (s[0] === 'fill') await page.fill(s[1], s[2]);
        else if (s[0] === 'click') { try { await page.locator(s[1]).first().click({ timeout: 8000 }); } catch (e) { sh.clickFail = s[1]; } await sleep(1500); }
        else if (s[0] === 'reload') { await page.reload({ waitUntil: 'load' }); await sleep(2000); }
        else if (s[0] === 'back') { await page.goBack(); await sleep(1500); }
        else if (s[0] === 'badge') {
          try { await page.locator('button[data-issues]').first().click({ timeout: 8000 }); sh.badgeClick = true; } catch (e) { sh.badgeClick = String(e).slice(0, 120); }
          await sleep(1500);
        }
        else if (s[0] === 'net') { rec = true; sh.requests = []; }
        await sleep(200);
      }
      await page.mouse.move(280, 10);
      await sleep(400);
      sh.url = page.url().replace(base, '');
      sh.dom = await page.evaluate(rects);
      sh.inputValue = (await page.$('input')) ? await page.inputValue('input') : null;
      await page.screenshot({ path: path.join(SHOTS, shot + '.png') });
      if (sh0.overlay) {
        await page.setViewportSize({ width: 1100, height: 760 });
        await sleep(800);
        await page.screenshot({ path: path.join(SHOTS, shot + '-overlay.png') });
        sh.overlayText = await page.evaluate(() => {
          const portal = document.querySelector('nextjs-portal');
          return portal && portal.shadowRoot ? portal.shadowRoot.textContent.slice(0, 1500) : '';
        });
      }
      sh.dev = strip(devOut.slice(devFrom)).split('\n').filter((l) => l.trim());
      st.shots[shot] = sh;
      await ctx.close();
      console.log(' ', shot, sh.url, sh.console.filter((c) => c.type === 'error').length, 'err', sh.requests.length, 'req');
    }
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    await sleep(1200);
    res.states[name] = st;
    console.log(name, st.tsc ? 'tsc: ' + st.tsc.slice(0, 120) : '');
  }
  await browser.close();
  fs.writeFileSync(resPath, JSON.stringify(res, null, 1));
})();
