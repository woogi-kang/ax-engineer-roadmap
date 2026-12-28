// Takes the two /docs pictures of the deck (the Authorize button, the filled login box) from a running server.
// Usage: node tools/docs_shot.js PORT OUTDIR   (demo.py calls it while the finished server is on)
const { chromium } = require('playwright');
const [port, out] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 760 }, deviceScaleFactor: 1.5, colorScheme: 'light' });
  await page.goto(`http://localhost:${port}/docs`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.btn.authorize');
  await page.screenshot({ path: `${out}/docs.png` });
  await page.click('.btn.authorize');
  await page.waitForSelector('.modal-ux input');
  const inputs = page.locator('.modal-ux input[type=text]');
  await inputs.nth(0).fill('haneul');
  await page.locator('.modal-ux input[type=password]').first().fill('cafe-pass-1');
  await page.screenshot({ path: `${out}/authorize.png` });
  await page.locator('.modal-ux button.authorize').click();
  await page.waitForSelector('.modal-ux button:has-text("Logout")');
  await page.locator('.modal-ux .btn-done').click();
  await page.locator('#operations-로그인-read_me_users_me_get').scrollIntoViewIfNeeded().catch(() => {});
  await page.screenshot({ path: `${out}/logged.png` });
  await browser.close();
})();
