// node tools/shot.cjs <url> <out.png> [width] : 한 장 찍기(확인용)
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
(async () => {
  const [url, out, w] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(w || 900), height: 700 }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: "networkidle" });
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
})();
