// node shot.js <url> <out.png> [actions json]  : 560px wide, DPR 2
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
(async () => {
  const [url, out, acts] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 560, height: Number(process.env.VH || 900) }, deviceScaleFactor: 2 });
  const logs = [];
  pg.on("console", (m) => logs.push(m.type() + ": " + m.text()));
  await pg.goto(url, { waitUntil: "networkidle" });
  for (const a of JSON.parse(acts || "[]")) {
    if (a.fill) await pg.fill(a.fill, a.value);
    if (a.click) await pg.click(a.click);
    if (a.wait) await pg.waitForTimeout(a.wait);
    if (a.text) await pg.waitForSelector(`text=${a.text}`, { timeout: 15000 });
  }
  await pg.waitForTimeout(600);
  await pg.screenshot({ path: out, fullPage: true });
  console.log(JSON.stringify({ text: (await pg.innerText("body")).slice(0, 1500), logs }));
  await b.close();
})();
