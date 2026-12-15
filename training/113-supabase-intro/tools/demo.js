// Takes the Supabase Studio screens of deck 113 from a local Supabase stack and saves them to tools/out/shots/*.png.
// The deck's other captures (sign-in, New project, Connect, a paused project) come from the student's own cloud
// account and are taken by hand; gen.py shows a gray "캡처 예정" frame for every shot that is still missing.
// 1. A local stack must be running: `npx supabase start` in an empty folder with `npx supabase init` done (CLI 3.6.0).
//    Studio is then at http://localhost:54323. Nothing is written to the stack: the script only opens pages.
// 2. Chromium (Playwright, Korean locale) opens each page at 1440x900 css px and takes a 2x screenshot after the page
//    has stopped loading. Studio's left menu stays in the picture, because the slides point at it.
// 3. URLs and the text to wait for are Studio 2026-12 guesses (not checked yet: no browser in the machine that wrote
//    this). If a page moved, fix SHOTS below and run again; the script prints which shot timed out.
// Usage (chapter folder): node tools/demo.js [name,name]   then   python3 tools/gen.py slides
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const STUDIO = process.env.STUDIO || 'http://localhost:54323';
const OUT = path.join(__dirname, 'out', 'shots');
const ONLY = process.argv[2] ? process.argv[2].split(',') : null;

const SHOTS = [
  { name: 'studio-table-editor', url: '/project/default/editor', wait: 'Table Editor' },
  { name: 'studio-sql-editor', url: '/project/default/sql/new', wait: 'SQL Editor' },
  { name: 'studio-auth-users', url: '/project/default/auth/users', wait: 'Users' },
  { name: 'studio-storage', url: '/project/default/storage/buckets', wait: 'Storage' },
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR', colorScheme: 'light' });
  const res = [];
  for (const s of SHOTS) {
    if (ONLY && !ONLY.includes(s.name)) continue;
    const page = await ctx.newPage();
    const row = { name: s.name, url: STUDIO + s.url };
    try {
      await page.goto(row.url, { waitUntil: 'networkidle', timeout: 30000 });
      await page.getByText(s.wait, { exact: false }).first().waitFor({ timeout: 15000 });
      await page.waitForTimeout(800);
      await page.screenshot({ path: path.join(OUT, s.name + '.png') });
      row.ok = true;
    } catch (err) {
      row.ok = false;
      row.error = String(err.message || err).split('\n')[0];
    }
    console.log((row.ok ? 'saved  ' : 'FAILED ') + s.name + (row.error ? '  ' + row.error : ''));
    res.push(row);
    await page.close();
  }
  fs.writeFileSync(path.join(__dirname, 'out', 'demo.json'), JSON.stringify({ at: new Date().toISOString(), shots: res }, null, 2) + '\n');
  await browser.close();
})();
