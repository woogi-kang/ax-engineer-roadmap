// Browser captures of deck 113, saved to tools/out/shots/*.png. tools/terminal.py runs both modes; each can run alone.
//   node tools/demo.js app     next-cafe as 112 left it (tag s112), served by `npm run dev -- -p 3113`:
//                              an order placed from /menu and /cart, then /orders and /admin
//   node tools/demo.js studio  the local Supabase Studio of the stack in /home/claude/sb113 (Studio port 55323):
//                              home, Table Editor, SQL Editor running one query, Authentication, Storage,
//                              the Connect sheet (Framework and Direct tabs) and Settings > API Keys
// The class uses a cloud project. These Studio screens are the local Studio (CLI 3.6.0, studio 2026.12.07), so the
// project name reads "Supabase Studio (CLI)" and the project URL is http://127.0.0.1:55321. Keys are masked in the
// page before every screenshot: the sb_publishable_ and sb_secret_ prefixes stay, the rest becomes dots.
// Chromium is Playwright's (PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers), Korean locale, 1440x900 css px at 2x.
const { chromium } = require(process.env.PW || '/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const MODE = process.argv[2] || 'studio';
const APP = process.env.APP || 'http://localhost:3113';
const STUDIO = process.env.STUDIO || 'http://127.0.0.1:55323';
const OUT = path.join(__dirname, 'out', 'shots');

function mask() {
  const re = /(sb_(publishable|secret)_)[A-Za-z0-9_\-•.…]+/g;
  const walk = (n) => {
    if (n.nodeType === 3) n.nodeValue = n.nodeValue.replace(re, (m, a) => a + '••••••••••••');
    else n.childNodes.forEach(walk);
  };
  walk(document.body);
}

async function snap(page, name) {
  await page.evaluate(mask);
  await page.waitForTimeout(300);
  const txt = await page.evaluate(() => document.body.innerText);
  if (/sb_(publishable|secret)_[A-Za-z0-9]{4}/.test(txt)) throw new Error('a key is still visible in ' + name);
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  console.log('saved', name);
}

async function app(ctx) {
  const page = await ctx.newPage();
  await page.goto(APP + '/menu', { waitUntil: 'networkidle' });
  const card = page.locator('div.rounded-xl', { has: page.getByRole('heading', { name: '아메리카노' }) }).first();
  await card.getByRole('button', { name: '+' }).click();
  await card.getByRole('button', { name: '+' }).click();
  await page.goto(APP + '/cart', { waitUntil: 'networkidle' });
  await page.getByPlaceholder('주문하는 분 이름').fill('하늘');
  await page.getByRole('button', { name: '주문하기' }).click();
  await page.getByText('번 주문을 받았어요').waitFor({ timeout: 20000 });
  await snap(page, 'app-cart-done');
  await page.goto(APP + '/orders', { waitUntil: 'networkidle' });
  await page.getByText('하늘').first().waitFor({ timeout: 20000 });
  await page.waitForTimeout(800);
  await snap(page, 'app-orders');
  await page.goto(APP + '/admin', { waitUntil: 'networkidle' });
  await page.waitForTimeout(800);
  await snap(page, 'app-admin');
}

async function studio(ctx) {
  const page = await ctx.newPage();
  const go = async (u, wait) => {
    await page.goto(STUDIO + u, { waitUntil: 'networkidle', timeout: 60000 });
    if (wait) await page.getByText(wait, { exact: false }).locator('visible=true').first().waitFor({ timeout: 30000 });
    await page.waitForTimeout(1500);
  };
  await go('/project/default', 'Get connected');
  await snap(page, 'studio-home');
  await go('/project/default/editor', 'Table Editor');
  await snap(page, 'studio-table-editor');
  await go('/project/default/sql/new', 'SQL Editor');
  await page.locator('.monaco-editor').first().click();
  await page.keyboard.type('select current_user, version();');
  await page.getByRole('button', { name: /^Run/ }).first().click();
  await page.getByText('PostgreSQL 17', { exact: false }).first().waitFor({ timeout: 30000 });
  await page.waitForTimeout(1000);
  await snap(page, 'studio-sql-editor');
  await go('/project/default/auth/users', 'Users');
  await snap(page, 'studio-auth-users');
  await go('/project/default/storage/files', 'Files');
  await snap(page, 'studio-storage');
  await go('/project/default/settings/api-keys', 'Publishable key');
  await snap(page, 'studio-api-keys');
  await go('/project/default', 'Get connected');
  await page.getByRole('button', { name: 'Connect' }).first().click();
  await page.locator('[role=dialog]').getByText('Follow these steps').waitFor({ timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 'studio-connect-framework');
  await page.locator('[role=dialog]').getByText('Direct', { exact: true }).click();
  await page.locator('[role=dialog]').getByText('Connection parameters').waitFor({ timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 'studio-connect-direct');
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', colorScheme: 'light' });
  try {
    if (MODE === 'app') await app(ctx);
    else await studio(ctx);
  } finally {
    await browser.close();
  }
})().catch((e) => { console.error(e); process.exit(1); });
