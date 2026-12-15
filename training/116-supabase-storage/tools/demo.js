// Takes the browser screenshots of deck 116 (Supabase 4: Storage). NOT RUN YET: there was no Chromium where the deck
// was made, so every picture below is a dashed "촬영 전" frame in the slides until this script has run once.
// 1. PROJ is next-cafe at the end of 115 (tools/pages/s115 copied over a `npx create-next-app@16.5.1 next-cafe --yes`
//    project, with @supabase/supabase-js and @supabase/ssr installed and .env.local pointing at SB). Copying
//    tools/pages/final over it gives the 116 end state.
// 2. SB is a running local Supabase stack standing in for the class's cloud project (CLI 3.6.0, `npx supabase start`),
//    with tools/sql/start_114_115.sql, tools/sql/buckets_local.sql and tools/sql/116.sql applied, and the two test
//    accounts a@example.com and b@example.com (password123) that exist only in that local stack. DB is its database
//    container (default supabase_db_w116), used through `docker exec … psql`.
// 3. Local-only change: Next 16 does not optimize images from a private address (127.0.0.1), so while shooting, the
//    script adds `dangerouslyAllowLocalIP: true` to images in next.config.ts and puts the student's file back at the end.
//    The class's cloud project needs no such line. The slides show the student's file.
// 4. IMG holds the pictures made by tools/capture/images.py (Pillow drawings, no downloaded photos): 1.png to 4.png,
//    receipt.png and two-mb.png (2 MB of random bytes).
// 5. One `npm run dev` serves the project. Chromium (Playwright, Korean locale) opens each shot at 560 css px wide and
//    takes 2x screenshots into tools/out/shots/<name>.png, the names the slides wait for:
//    admin_done.png, menu_photos.png, orders_receipts.png, receipt_expired.png, e_host-overlay.png.
// Cloud-only pictures (dash_bucket.png: Storage › New bucket, and the policy editor) are not taken here.
// Usage (chapter folder): node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const PROJ = process.env.PROJ || '/home/claude/w116/next-cafe';
const IMG = process.env.IMG || '/home/claude/w116/img';
const DB = process.env.DB || 'supabase_db_w116';
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';   // Node.js 26.14.0, the class version
const PAGES = path.join(__dirname, 'pages');
const SHOTS = path.join(__dirname, 'out', 'shots');
const BASE = 'http://localhost:3000';
const ENV = { ...process.env, PATH: NODEBIN + ':' + process.env.PATH, NEXT_TELEMETRY_DISABLED: '1' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync(SHOTS, { recursive: true });

function copyState(state) {
  const from = path.join(PAGES, state);
  for (const f of walk(from)) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(from, f), to);
  }
}

function walk(dir, base = dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function psql(sql) {
  return execFileSync('docker', ['exec', '-i', DB, 'psql', '-U', 'postgres', '-v', 'ON_ERROR_STOP=1'], { input: sql }).toString();
}

function localImages(on) {
  const f = path.join(PROJ, 'next.config.ts');
  let s = fs.readFileSync(f, 'utf8').replace('    dangerouslyAllowLocalIP: true, // local stack only\n', '');
  if (on) s = s.replace('  images: {\n', '  images: {\n    dangerouslyAllowLocalIP: true, // local stack only\n');
  fs.writeFileSync(f, s);
}

async function shoot(page, name) {
  await page.waitForLoadState('networkidle');
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: true });
}

async function login(page, email) {
  await page.goto(BASE + '/login');
  await page.fill('input[name=email]', email);
  await page.fill('input[name=password]', 'password123');
  await page.click('button:has-text("로그인")');
  await page.waitForURL('**/orders');
}

(async () => {
  copyState('final');
  localImages(true);
  execFileSync('npx', ['prettier', '--write', 'app', 'components', 'data', 'lib', 'proxy.ts', 'next.config.ts'], { cwd: PROJ, env: ENV });
  // start from menus without photos, so the admin screen shows four empty frames
  psql('update menus set image_path = null;');
  const dev = spawn('npm', ['run', 'dev'], { cwd: PROJ, env: ENV, detached: true });
  let devLog = '';
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  await sleep(6000);

  const browser = await chromium.launch();
  const ctx = await browser.newContext({ locale: 'ko-KR', viewport: { width: 560, height: 900 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  try {
    await login(page, 'a@example.com');

    // the admin screen: four uploads, one per menu
    await page.goto(BASE + '/admin/menus');
    const forms = page.locator('main form');
    for (let i = 0; i < 4; i++) {
      await forms.nth(i).locator('input[type=file]').setInputFiles(path.join(IMG, `${i + 1}.png`));
      await forms.nth(i).locator('button').click();
      await page.waitForLoadState('networkidle');
    }
    await shoot(page, 'admin_done');

    // the menu as a guest sees it
    const guest = await browser.newContext({ locale: 'ko-KR', viewport: { width: 560, height: 900 }, deviceScaleFactor: 2 });
    const gp = await guest.newPage();
    await gp.goto(BASE + '/menu');
    await shoot(gp, 'menu_photos');

    // receipts on /orders, then the same link after 61 seconds
    await page.goto(BASE + '/orders');
    await page.locator('input[name=receipt]').setInputFiles(path.join(IMG, 'receipt.png'));
    await page.click('button:has-text("영수증 올리기")');
    await page.waitForLoadState('networkidle');
    await shoot(page, 'orders_receipts');
    const href = await page.locator('main a.underline').first().getAttribute('href');
    await sleep(61000);
    await page.goto(href);
    await shoot(page, 'receipt_expired');

    // next/image without images in next.config.ts: the dev overlay
    fs.copyFileSync(path.join(PAGES, 'e_host', 'next.config.ts'), path.join(PROJ, 'next.config.ts'));
    await sleep(6000);
    await gp.goto(BASE + '/menu');
    await sleep(2000);
    await shoot(gp, 'e_host-overlay');
  } finally {
    copyState('final');
    localImages(false);
    await browser.close();
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    fs.writeFileSync(path.join(__dirname, 'out', 'demo-dev.log'), devLog);
  }
})();
