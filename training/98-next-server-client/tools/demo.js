// Runs every next-cafe state of deck 98 in a real Next.js project and saves what the student sees.
// 1. PROJ (default /Users/haneul/next-cafe) is the project 95 made: `npx create-next-app@latest next-cafe`, recommended
//    defaults (Next.js 16.5.1, React 19.3.1, TypeScript, Tailwind 4, App Router, Cache Components). Node.js v26.14.0.
// 2. For each state in tools/pages/ the files go into PROJ (app/, components/, data/), Prettier 3.8.1 saves them the way
//    VS Code does, and the running `npm run dev` (Turbopack, http://localhost:3000) picks them up.
// 3. Chromium (Playwright, Korean locale) opens the page fresh for each shot at 560 css px wide (2x), presses the buttons
//    the shot lists, keeps console messages, the page's HTML source (Ctrl+U) and the rects of its parts. When Next.js
//    shows its error dialog, a 1100 x 760 screenshot of it is saved too. The terminal lines `npm run dev` printed while the
//    state ran are kept.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const NODE_BIN = process.env.NODE_BIN || '/tmp/node-v26.14.0-linux-x64/bin';
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)).map((x) => path.join(e.name, x)) : [e.name]);

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), button: pick('button'), span: pick('span'), card: pick('div.rounded-2xl'),
           li: pick('li'), input: pick('input'), nav: pick('nav'), a: pick('a'), body: document.body.scrollHeight };
}

(async () => {
  const env = { ...process.env, PATH: NODE_BIN + ':' + process.env.PATH, HOME: '/Users/haneul', NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '1' };
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(NODE_BIN + '/node', ['-v']).toString().trim(),
                next: pkg('next'), react: pkg('react'), tailwind: pkg('tailwindcss'), typescript: pkg('typescript'), states: {} };
  const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
  if (ONLY && fs.existsSync(path.join(OUT, 'res.json'))) res.states = JSON.parse(fs.readFileSync(path.join(OUT, 'res.json'), 'utf8')).states;
  let dev = null, log = '';
  async function startDev() {
    dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, detached: true, env });
    log = '';
    dev.stdout.on('data', (d) => { log += d; });
    dev.stderr.on('data', (d) => { log += d; });
    for (let i = 0; i < 100 && !strip(log).includes('Ready'); i++) await sleep(200);
    await sleep(500);
  }
  const stopDev = async () => { try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {} await sleep(800); };
  const browser = await chromium.launch();
  res.chromium = browser.version();
  for (const [name, sc] of Object.entries(SC)) {
    if (ONLY && !ONLY.includes(name)) continue;
    for (const d of ['components', 'data', path.join('app', 'menu')]) fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
    const st = { files: {}, prettierError: {}, shots: {} };
    const dir = path.join(PAGES, name);
    for (const f of walk(dir)) {
      const to = path.join(PROJ, f);
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(path.join(dir, f), to);
      if (/\.(tsx?|css)$/.test(f)) {
        const r = spawnSync('prettier', ['--write', to]);
        if (r.status !== 0) st.prettierError[f] = strip(r.stderr.toString()).replace(to, f);
      }
      st.files[f] = fs.readFileSync(to, 'utf8');
    }
    await startDev();
    if (!res.devStart) res.devStart = strip(log);
    const mark = log.length;
    for (const shot of sc.shots) {
      for (const wide of [false, true]) {
        const ctx = await browser.newContext({ viewport: wide ? { width: 1100, height: 760 } : { width: 560, height: 900 }, deviceScaleFactor: 2,
                                               locale: 'ko-KR', javaScriptEnabled: shot.js !== false });
        const pg = await ctx.newPage();
        const cons = [];
        pg.on('console', (m) => cons.push({ type: m.type(), text: m.text() }));
        pg.on('pageerror', (e) => cons.push({ type: 'pageerror', text: e.message }));
        let status = 0;
        try { const r = await pg.goto('http://localhost:3000' + shot.path, { waitUntil: 'networkidle', timeout: 30000 }); status = r.status(); } catch (e) { cons.push({ type: 'goto', text: String(e) }); }
        await sleep(3200);
        for (const a of shot.actions || []) try {
          if (a[0] === 'click') await pg.getByRole('button', { name: a[1], exact: true }).nth(a[2]).click({ timeout: 8000 });
          if (a[0] === 'type') await pg.locator(a[1]).pressSequentially(a[2], { delay: 120 });
          if (a[0] === 'next') await pg.locator('nextjs-portal').getByRole('button', { name: /next/i }).first().click({ timeout: 8000 });
          if (a[0] === 'issues') await pg.locator('nextjs-portal').getByText(/Issues?$/).first().click({ timeout: 8000 });
          await sleep(500);
        } catch (e) { cons.push({ type: 'action', text: String(e).slice(0, 200) }); }
        await sleep(600);
        const overlay = await pg.locator('nextjs-portal [data-nextjs-dialog]').count().catch(() => 0);
        const dlgText = overlay ? await pg.locator('nextjs-portal [data-nextjs-dialog]').first().innerText().catch(() => '') : '';
        if (!wide) {
          await pg.screenshot({ path: path.join(SHOTS, shot.name + '.png'), fullPage: true });
          const s = { status, console: cons, dom: shot.js === false ? null : await pg.evaluate(rects), overlay: !!overlay, dialog: dlgText };
          if (shot.js === false) s.dom = await (async () => { const c2 = await browser.newContext({ viewport: { width: 560, height: 900 }, locale: 'ko-KR' }); const p2 = await c2.newPage(); await p2.route('**/*.js', (r) => r.abort()); await p2.goto('http://localhost:3000' + shot.path, { waitUntil: 'load' }); const d = await p2.evaluate(rects); await c2.close(); return d; })();
          if (shot.source) s.source = await (await pg.request.get('http://localhost:3000' + shot.path)).text();
          st.shots[shot.name] = s;
        } else if (overlay) {
          await pg.screenshot({ path: path.join(SHOTS, shot.name + '-overlay.png') });
          st.shots[shot.name].overlayShot = true;
        }
        await ctx.close();
      }
    }
    await sleep(800);
    st.terminal = strip(log.slice(mark));
    await stopDev();
    res.states[name] = st;
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
    console.log(name, Object.keys(st.shots).map((k) => k + (st.shots[k].overlay ? '[overlay]' : '')).join(' '));
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
})();
