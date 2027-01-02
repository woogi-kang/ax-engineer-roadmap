// Takes a picture of FastAPI's /docs with every group open. Usage: node docs.cjs http://localhost:8000/docs out.png
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 900, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto(process.argv[2]);
  await p.waitForSelector('.opblock', { timeout: 60000 });
  await p.waitForTimeout(800);
  await p.screenshot({ path: process.argv[3] });
  await b.close();
})();
