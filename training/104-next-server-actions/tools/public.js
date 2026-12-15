// Part 6 of deck 104: the Server Action is a public POST address. On a fresh `next dev` of the 104 end (tools/pages/start)
// it runs, one by one, the curl lines the slides show (another site's Origin, then a written Origin with -4500 and an
// empty name), keeps each line's output and the dev server's lines, then opens /admin in Chromium (640 css px, 2x).
// Saves tools/out/public.json and tools/out/shots/public_admin.png. data/menus.json goes back to the four menus at the end.
// Usage (chapter folder, after tools/demo.js): PROJ=~/next-cafe node tools/public.js
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || path.join(process.env.HOME, 'next-cafe');
const PORT = process.env.PORT || '3104';
const OUT = path.join(__dirname, 'out');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' };
if (process.env.FONTMOCK) ENV.NEXT_FONT_GOOGLE_MOCKED_RESPONSES = process.env.FONTMOCK;
const START = path.join(__dirname, 'pages', 'start');

const U = `http://localhost:${PORT}`;
const POST = (origin, name, price) => `curl -s -o /dev/null -w "%{http_code}\\n" ${U}/admin -H "Origin: ${origin}" --form-string "$ID=" --form-string "name=${name}" --form-string "price=${price}"`;
const CMDS = [
  `ID=$(curl -s ${U}/admin | grep -o '\\$ACTION_ID_[0-9a-f]*'); echo $ID`,
  POST('http://other-site.example', '공짜커피', '-4500'),
  POST(U, '공짜커피', '-4500'),
  POST(U, '', 'abc'),
  'tail -15 data/menus.json',
];

(async () => {
  fs.copyFileSync(path.join(START, 'data/menus.json'), path.join(PROJ, 'data/menus.json'));
  for (const f of ['app/admin/actions.ts', 'app/admin/page.tsx', 'data/menus.ts'])
    fs.copyFileSync(path.join(START, f), path.join(PROJ, f));
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  let fontsrv = null;
  if (process.env.FONTDIR) fontsrv = spawn('python3', ['-m', 'http.server', '31104', '--bind', '127.0.0.1'], { cwd: process.env.FONTDIR, detached: true, stdio: 'ignore' });
  const dev = spawn(path.join(PROJ, 'node_modules/.bin/next'), ['dev', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  let log = '';
  dev.stdout.on('data', (d) => { log += d; });
  dev.stderr.on('data', (d) => { log += d; });
  const res = { steps: [] };
  try {
    for (let i = 0; i < 400 && !strip(log).includes('Ready'); i++) await sleep(150);
    await fetch(U + '/admin');   // first compile, so the lines below belong to the curls
    await sleep(1500);
    let id = '';
    for (const c of CMDS) {
      const at = log.length;
      const r = spawnSync('bash', ['-c', c.startsWith('ID=') ? c : `ID='${id}'; ${c}`], { cwd: PROJ, encoding: 'utf8', timeout: 120000 });
      if (c.startsWith('ID=')) id = r.stdout.trim();
      await sleep(1500);
      res.steps.push({ cmd: c, out: r.stdout, log: strip(log.slice(at)) });
    }
    const browser = await chromium.launch();
    const ctx = await browser.newContext({ viewport: { width: 640, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const page = await ctx.newPage();
    await page.goto(U + '/admin', { waitUntil: 'load', timeout: 90000 });
    await sleep(2500);
    await page.screenshot({ path: path.join(OUT, 'shots', 'public_admin.png') });
    res.admin = await page.evaluate(() => [...document.querySelectorAll('li')].map((n) => {
      const b = n.getBoundingClientRect();
      return { text: n.textContent.trim(), rect: [b.x, b.y, b.width, b.height] };
    }));
    await browser.close();
  } finally {
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    if (fontsrv) { try { process.kill(-fontsrv.pid, 'SIGTERM'); } catch (e) {} }
    await sleep(1500);
    fs.copyFileSync(path.join(START, 'data/menus.json'), path.join(PROJ, 'data/menus.json'));
    res.devlog = strip(log);
    fs.writeFileSync(path.join(OUT, 'public.json'), JSON.stringify(res, null, 1).split(PROJ).join('~/next-cafe'));
  }
})();
