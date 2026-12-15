// Takes the browser shots of deck 115 (Supabase 3: Auth). Not run yet: this machine had no Chromium when the deck was made.
// Every terminal line, HTTP status, cookie name, error string and table in the deck came from runs without a browser
// (tools/capture.py, tools/rls_probe.mjs, psql; saved in tools/out/res.json). This script adds the pictures only.
//
// Before you run it (chapter folder):
// 1. PROJ is the next-cafe project of 95 (`npx create-next-app@latest next-cafe`, recommended defaults) with
//    `npm install @supabase/supabase-js @supabase/ssr` and .env.local holding NEXT_PUBLIC_SUPABASE_URL and
//    NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY of a LOCAL stack (`npx supabase start`). Never a cloud key.
// 2. Run tools/sql/114_menus.sql and tools/sql/115_orders.sql on that stack, and keep orders empty and the test users
//    a@example.com and b@example.com absent (they are made here).
// 3. `npx playwright install chromium` once.
// Usage: PROJ=~/next-cafe node tools/demo.js            (all shots)
//        PROJ=~/next-cafe node tools/demo.js login,orders_a   (only these)
// Saves tools/out/shots/<shot>.png (1120 px wide = 560 css px at 2x, the size the deck expects). gen.py uses a shot when
// its file exists and otherwise draws a labelled "캡처 대기" frame.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const PROJ = (process.env.PROJ || path.join(os.homedir(), 'next-cafe')).replace(/^~/, os.homedir());
const PORT = process.env.PORT || '3000';
const BASE = `http://localhost:${PORT}`;
const PAGES = path.join(__dirname, 'pages');
const SHOTS = path.join(__dirname, 'out', 'shots');
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const ONLY = process.argv[2] ? process.argv[2].split(',') : null;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync(SHOTS, { recursive: true });

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

// Puts a state's files into the project (a variant goes over its base; files in "remove" are deleted).
function applyState(name) {
  const st = SC.states[name];
  if (st.base) applyState(st.base);
  else {
    // a fresh base: drop what an earlier state added
    for (const f of ['proxy.ts', 'app/proxy.ts', 'lib/supabase/client.ts', 'lib/supabase/proxy.ts']) fs.rmSync(path.join(PROJ, f), { force: true });
    for (const d of ['app/login', 'app/orders']) fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
  }
  const dir = path.join(PAGES, st.files);
  for (const f of walk(dir)) {
    fs.mkdirSync(path.dirname(path.join(PROJ, f)), { recursive: true });
    fs.copyFileSync(path.join(dir, f), path.join(PROJ, f));
  }
  for (const f of st.remove || []) fs.rmSync(path.join(PROJ, f), { force: true });
  execFileSync('npx', ['prettier', '--write', '.'], { cwd: PROJ, stdio: 'ignore' });
}

let dev = null;
async function startDev() {
  dev = spawn('npx', ['next', 'dev', '-p', PORT], { cwd: PROJ, detached: true, env: { ...process.env, NEXT_TELEMETRY_DISABLED: '1' } });
  for (let i = 0; i < 120; i++) {
    try { if ((await fetch(BASE + '/menu')).ok) return; } catch (e) {}
    await sleep(500);
  }
  throw new Error('next dev did not start');
}
function stopDev() { if (dev) { try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {} dev = null; } }

async function shoot(page, shot) {
  if (ONLY && !ONLY.includes(shot)) return;
  await sleep(400);
  await page.screenshot({ path: path.join(SHOTS, shot + '.png'), fullPage: true });
  console.log('shot', shot);
}

async function fill(page, email, password, button) {
  await page.fill('input[name=email]', email);
  await page.fill('input[name=password]', password);
  await page.getByRole('button', { name: button, exact: true }).click();
}

(async () => {
  applyState('final');
  await startDev();
  const browser = await chromium.launch();
  const ctx = (await browser.newContext({ viewport: { width: 560, height: 700 }, deviceScaleFactor: 2, locale: 'ko-KR' }));
  const page = await ctx.newPage();
  try {
    // signed out: /orders sends you to /login
    await page.goto(BASE + '/orders');
    await shoot(page, 'login');                                    // the empty form after the redirect
    await fill(page, 'a@example.com', 'wrong-pass', '로그인');
    await page.getByText('Invalid login credentials').waitFor();
    await shoot(page, 'login_error');
    // A signs up and lands on /orders
    await fill(page, 'a@example.com', 'secret123', '가입하기');
    await page.waitForURL('**/orders');
    await shoot(page, 'orders_empty');
    await page.selectOption('select[name=menu_id]', { label: '아메리카노' });
    await page.fill('input[name=qty]', '2');
    await page.getByRole('button', { name: '주문 넣기' }).click();
    await page.getByText('아메리카노 2잔').waitFor();
    await shoot(page, 'orders_a');
    await page.goto(BASE + '/menu');
    await shoot(page, 'menu_header');                              // email and 로그아웃 in the header
    await page.getByRole('button', { name: '로그아웃' }).click();
    await page.waitForURL('**/login');
    // B signs up and orders a mocha
    await fill(page, 'b@example.com', 'secret456', '가입하기');
    await page.waitForURL('**/orders');
    await page.selectOption('select[name=menu_id]', { label: '모카' });
    await page.getByRole('button', { name: '주문 넣기' }).click();
    await page.getByText('모카 1잔').waitFor();
    await shoot(page, 'orders_b');
    await page.getByRole('button', { name: '로그아웃' }).click();
    await page.waitForURL('**/login');
    // addOrder without user_id: the RLS message under the form
    stopDev(); applyState('e_no_user_id'); await startDev();
    await page.goto(BASE + '/login');
    await fill(page, 'a@example.com', 'secret123', '로그인');
    await page.waitForURL('**/orders');
    await page.selectOption('select[name=menu_id]', { label: '녹차' });
    await page.getByRole('button', { name: '주문 넣기' }).click();
    await page.getByText('row-level security').waitFor();
    await shoot(page, 'e_no_user_id');
    await page.getByRole('button', { name: '로그아웃' }).click();
    await page.waitForURL('**/login');
    // the dev overlay of the Date.now() error (server.ts without await connection())
    stopDev(); applyState('e_datenow'); await startDev();
    await page.goto(BASE + '/login');
    await fill(page, 'a@example.com', 'secret123', '로그인');
    await page.waitForURL('**/orders');
    await page.goto(BASE + '/menu');
    await page.getByText('Issue').first().click().catch(() => {});
    await shoot(page, 'e_datenow-overlay');
  } finally {
    await browser.close();
    stopDev();
    applyState('final');
  }
})();
