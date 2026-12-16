// Runs everything deck 103 (빌드와 배포) shows on a real next-cafe and saves it to tools/out/res.json and tools/out/shots/.
// 1. PROJ (/Users/haneul/next-cafe) is the project 95 made with `npx create-next-app@latest next-cafe` and the
//    recommended defaults (Next.js 16.5.1, Cache Components on). tools/start/ holds its app/, components/, data/ as
//    100 left them (getMenus and Notice with "use cache"), with the menu server's address moved to MENU_API_URL in
//    .env.local (102). tools/cafe-server/api (menus.json, notice.json) is copied to API first.
// 2. API (/Users/haneul/cafe-server) is 92's folder; `python3 -m http.server 8000` serves api/menus.json.
// 3. Steps, in order: `npm run dev` (first load, the dev badge, the dev error overlay), `npm run build` (the whole log),
//    `npm start` (log, screens, timings, bytes; edits that do not show; the menu server off; MENU_API_URL missing; a
//    public address), `npm start` with no .next, a build that stops on a type error, `vercel build` (Vercel CLI, the
//    same build Vercel runs, offline with a stand-in .vercel/project.json), git status and check-ignore, and the
//    browser's error page for a localhost with nothing on it.
// Every saved code file goes through Prettier 3.8.1 first. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/Users/haneul/next-cafe';
const API = process.env.API || '/Users/haneul/cafe-server';
const TPL = process.env.TPL || '/tmp/w/tpl';
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';
const PUB_PHONE = '02-123-4567';
const VURL = 'next-cafe-haneul.vercel.app';   // the example address the slides show
const PUBLIC_API = process.env.PUBLIC_API || 'https://raw.githubusercontent.com/woogi-kang/fullstack-ax-ai-engineer/claude/project-thread-khr37e/103-next-deploy/tools/cafe-server';
const PUB = { MENU_API_URL: PUBLIC_API, NEXT_PUBLIC_SHOP_PHONE: PUB_PHONE };
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, PATH: NODEBIN + ':' + process.env.PATH, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0', NODE_USE_ENV_PROXY: '1' };
delete ENV.MENU_API_URL; delete ENV.NEXT_PUBLIC_SHOP_PHONE;
const res = { steps: {} };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { tag: n.tagName.toLowerCase(), text: n.textContent.trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), p: pick('p'), button: pick('button'), a: pick('a'), body: document.body.scrollHeight };
}

// ---------- the project files ----------
const KEEP = new Set(['app/globals.css']);   // 101 replaced favicon.ico with icon.png
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir);
  const have = ['app', 'components', 'data'].flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  for (const k of KEEP) fs.copyFileSync(path.join(TPL, path.basename(k)), path.join(PROJ, k));
  const files = {};
  for (const f of want) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    if (/\.(tsx?|json)$/.test(f)) execFileSync('prettier', ['--write', to], { stdio: 'ignore' });
    files[f] = fs.readFileSync(to, 'utf8');
  }
  return files;
}

// ---------- processes ----------
let py = null, pyLog = '';
async function server(on) {
  if (py) { try { process.kill(-py.pid, 'SIGTERM'); } catch (e) {} py = null; await sleep(600); }
  if (!on) return;
  py = spawn('python3', ['-u', '-m', 'http.server', '8000'], { cwd: API, detached: true });
  py.stdout.on('data', (d) => { pyLog += d; });
  py.stderr.on('data', (d) => { pyLog += d; });
  await sleep(800);
}

function npm(args, env = {}) {
  const t0 = Date.now();
  const r = spawnSync('npm', args, { cwd: PROJ, env: { ...ENV, ...env }, encoding: 'utf8', timeout: 600000 });
  return { code: r.status, out: strip((r.stdout || '') + (r.stderr || '')), ms: Date.now() - t0 };
}

async function bg(args, env = {}, ready = 'Ready') {
  spawnSync('fuser', ['-k', '3000/tcp']); await sleep(500);
  const p = spawn('npm', args, { cwd: PROJ, detached: true, env: { ...ENV, ...env } });
  const box = { p, log: '' };
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 200 && !strip(box.log).includes(ready); i++) await sleep(150);
  await sleep(300);
  return box;
}
function kill(box) { try { process.kill(-box.p.pid, 'SIGTERM'); } catch (e) {} spawnSync('fuser', ['-k', '3000/tcp']); }

async function shot(browser, name, url, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const page = await ctx.newPage();
  const msgs = [];
  let bytes = 0, reqs = 0;
  page.on('console', (m) => msgs.push({ type: m.type(), text: m.text() }));
  page.on('pageerror', (e) => msgs.push({ type: 'pageerror', text: e.message }));
  page.on('requestfinished', async (r) => {
    reqs++;
    try { const s = await r.sizes(); bytes += s.responseBodySize + s.responseHeadersSize; } catch (e) {}
  });
  const pyAt = pyLog.length;
  const t0 = Date.now();
  const rec = { url };
  try {
    await page.goto(url, { waitUntil: opts.until || 'load', timeout: 60000 });
  } catch (e) { rec.gotoError = e.message.split('\n')[0]; }
  rec.loadMs = Date.now() - t0;
  await sleep(opts.wait || 2500);
  if (opts.before) await opts.before(page);
  await page.screenshot({ path: path.join(SHOTS, name + '.png') });
  rec.dom = await page.evaluate(rects).catch(() => null);
  rec.title = await page.title().catch(() => '');
  rec.bodyText = await page.evaluate(() => document.body ? document.body.innerText.slice(0, 600) : '').catch(() => '');
  if (opts.badge) {
    rec.hasBadge = await page.locator('nextjs-portal').count();
  }
  if (opts.overlay) {
    const b = page.locator('button[data-issues]').first();
    if (await b.count()) {
      await b.click(); await sleep(1200);
      await page.screenshot({ path: path.join(SHOTS, name + '-overlay.png') });
    }
  }
  await sleep(500);
  rec.console = msgs; rec.bytes = bytes; rec.requests = reqs;
  rec.py = pyLog.slice(pyAt);
  res.steps[name] = rec;
  await ctx.close();
  console.log(name, rec.loadMs + 'ms', bytes + 'B', reqs + 'req', rec.gotoError || '');
  return rec;
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                       next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                       python: execFileSync('python3', ['--version']).toString().trim() });
  fs.rmSync(path.join(API, 'api'), { recursive: true, force: true });
  fs.cpSync(path.join(__dirname, 'cafe-server', 'api'), path.join(API, 'api'), { recursive: true });
  const MENUS = path.join(API, 'api/menus.json');
  const menusSrc = fs.readFileSync(MENUS, 'utf8');
  res.files = applyState('start');
  // 102's end: next.config.ts (images), .env.example, .gitignore (!.env.example), public/images, two env names
  for (const f of ['next.config.ts', '.env.example', '.gitignore']) fs.copyFileSync(path.join(__dirname, 'root', f), path.join(PROJ, f));
  if (!fs.existsSync(path.join(PROJ, 'public/images/latte.jpg'))) execFileSync('python3', [path.join(__dirname, 'make_images.py'), path.join(PROJ, 'public/images')], { stdio: 'ignore' });
  fs.writeFileSync(path.join(PROJ, '.env.local'), 'MENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\n');
  res.envExample = fs.readFileSync(path.join(PROJ, '.env.example'), 'utf8');
  res.envLocal = fs.readFileSync(path.join(PROJ, '.env.local'), 'utf8');
  res.gitignore = fs.readFileSync(path.join(PROJ, '.gitignore'), 'utf8');
  res.packageJson = fs.readFileSync(path.join(PROJ, 'package.json'), 'utf8');
  const browser = await chromium.launch();
  try {
    // ---- dev: first load, then (a fresh dev server) the menu server off ----
    await server(true);
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    let dev = await bg(['run', 'dev']);
    await shot(browser, 'dev_menu', 'http://localhost:3000/menu', { wait: 3000, badge: true });
    await shot(browser, 'dev_menu2', 'http://localhost:3000/menu', { wait: 3000 });
    res.devLog = strip(dev.log);
    kill(dev); await sleep(1500);
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    await server(false);
    dev = await bg(['run', 'dev']);
    await shot(browser, 'dev_off', 'http://localhost:3000/menu', { wait: 4000, overlay: true });
    res.devOffLog = strip(dev.log);
    kill(dev); await sleep(1500);
    await server(true);

    // ---- build (asks the menu server once) ----
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    let pyAt = pyLog.length;
    res.build = npm(['run', 'build']);
    res.buildPy = pyLog.slice(pyAt);
    res.nextSize = execFileSync('du', ['-sh', '.next'], { cwd: PROJ }).toString().trim();
    res.nextLs = fs.readdirSync(path.join(PROJ, '.next')).sort();
    const shell = path.join(PROJ, '.next/server/app/menu.html');
    res.menuHtml = fs.existsSync(shell) ? fs.readFileSync(shell, 'utf8') : '';
    console.log('build', res.build.code, res.build.ms + 'ms', res.nextSize);

    // ---- start ----
    let st = await bg(['start']);
    await shot(browser, 'start_menu', 'http://localhost:3000/menu', { wait: 2500, badge: true });
    await shot(browser, 'start_menu2', 'http://localhost:3000/menu', { wait: 2500 });
    await shot(browser, 'start_home', 'http://localhost:3000/', { wait: 1500 });
    // a price changes in menus.json: the cached page keeps the old one until /api/revalidate/menus
    fs.writeFileSync(MENUS, menusSrc.replace('4500', '4300'));
    res.menusEdited = fs.readFileSync(MENUS, 'utf8');
    await shot(browser, 'start_price_old', 'http://localhost:3000/menu', { wait: 1500 });
    pyAt = pyLog.length;
    const rv = await (await fetch('http://localhost:3000/api/revalidate/menus')).text();
    res.revalidateBody = rv;
    await sleep(500);
    await shot(browser, 'start_price_new', 'http://localhost:3000/menu', { wait: 2500 });
    await shot(browser, 'start_price_new2', 'http://localhost:3000/menu', { wait: 2500 });
    res.revalidatePy = pyLog.slice(pyAt);
    fs.writeFileSync(MENUS, menusSrc);
    // an edit while start runs does not show
    const home = path.join(PROJ, 'app/page.tsx');
    const homeSrc = fs.readFileSync(home, 'utf8');
    fs.writeFileSync(home, homeSrc.replace('매일 9시부터 21시까지 열어요', '매일 8시부터 22시까지 열어요'));
    execFileSync('prettier', ['--write', home], { stdio: 'ignore' });
    res.homeEdited = fs.readFileSync(home, 'utf8');
    await sleep(1500);
    await shot(browser, 'start_home_edit', 'http://localhost:3000/', { wait: 1500 });
    res.startLog = strip(st.log);
    kill(st); await sleep(1200);

    // rebuild with the edit to show it after build + start
    res.build2 = npm(['run', 'build']);
    st = await bg(['start']);
    await shot(browser, 'start_home_rebuilt', 'http://localhost:3000/', { wait: 1500 });
    kill(st); await sleep(1200);
    fs.writeFileSync(home, homeSrc);

    // the menu server off during build: what Vercel's build meets at localhost:8000
    await server(false);
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    res.buildOff = npm(['run', 'build']);
    await server(true);
    // MENU_API_URL missing (.env.local stays on my computer)
    fs.renameSync(path.join(PROJ, '.env.local'), path.join(PROJ, '.env.keep'));
    res.buildNoEnv = npm(['run', 'build']);
    // a public address in MENU_API_URL (what we register on Vercel), the menu server off
    await server(false);
    // 101's siteUrl set to the deployed address: the one line that moves metadataBase, sitemap and robots
    const siteTs = path.join(PROJ, 'data/site.ts');
    const siteSrc = fs.readFileSync(siteTs, 'utf8');
    fs.writeFileSync(siteTs, siteSrc.replace('http://localhost:3000', 'https://' + VURL));
    res.siteEdited = fs.readFileSync(siteTs, 'utf8');
    res.buildPublic = npm(['run', 'build'], PUB);
    st = await bg(['start'], PUB);
    for (const u of ['robots.txt', 'sitemap.xml']) res['public_' + u] = await (await fetch('http://localhost:3000/' + u)).text();
    res.public_head = ((await (await fetch('http://localhost:3000/about')).text()).match(/<meta[^>]+(og:image|og:url|canonical)[^>]*>/g) || []);
    await shot(browser, 'start_public', 'http://localhost:3000/menu', { wait: 3000 });
    await shot(browser, 'start_public_home', 'http://localhost:3000/', { wait: 1500 });
    kill(st); await sleep(1200);
    fs.writeFileSync(siteTs, siteSrc);
    await server(true);

    // Vercel's builder: the same npm run build, offline, with a stand-in project link, no .env.local
    const vercel = (env) => {
      fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
      fs.rmSync(path.join(PROJ, '.vercel'), { recursive: true, force: true });
      fs.mkdirSync(path.join(PROJ, '.vercel'), { recursive: true });
      fs.writeFileSync(path.join(PROJ, '.vercel/project.json'), JSON.stringify({ projectId: 'prj_demo', orgId: 'team_demo', settings: { framework: 'nextjs', installCommand: null, buildCommand: null, outputDirectory: null, rootDirectory: null } }));
      const vb = spawnSync('npx', ['-y', 'vercel@69.1.0', 'build', '--yes'], { cwd: PROJ, env: { ...ENV, ...env }, encoding: 'utf8', timeout: 600000 });
      const r = { code: vb.status, out: strip((vb.stdout || '') + (vb.stderr || '')) };
      r.outLs = fs.existsSync(path.join(PROJ, '.vercel/output')) ? fs.readdirSync(path.join(PROJ, '.vercel/output')) : [];
      fs.rmSync(path.join(PROJ, '.vercel'), { recursive: true, force: true });
      return r;
    };
    res.vercelFail = vercel({});
    res.vercelBuild = vercel(PUB);
    fs.renameSync(path.join(PROJ, '.env.keep'), path.join(PROJ, '.env.local'));

    // npm start with no build
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    res.startNoBuild = npm(['start']);

    // a type error stops the build
    applyState('typeerr');
    res.buildTypeErr = npm(['run', 'build']);
    res.typeErrFiles = applyState('typeerr');
    applyState('start');

    // git: what goes up and what stays
    const git = (args) => { const r = spawnSync('git', args, { cwd: PROJ, encoding: 'utf8', env: { ...ENV, GIT_AUTHOR_NAME: 'haneul', GIT_COMMITTER_NAME: 'haneul', GIT_AUTHOR_EMAIL: 'haneul@example.com', GIT_COMMITTER_EMAIL: 'haneul@example.com' } }); return strip((r.stdout || '') + (r.stderr || '')); };
    res.gitStatus = git(['status', '--short']);
    res.gitIgnored = git(['check-ignore', '-v', '.env.local', '.next', 'node_modules']);
    res.gitExample = git(['check-ignore', '-v', '--no-index', '.env.example']);
  } finally {
    await browser.close();
    await server(false);
    fs.writeFileSync(MENUS, menusSrc);
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
