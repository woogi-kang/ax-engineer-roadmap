// 로컬 Studio에서 버킷 두 개를 만들며 화면을 찍어요. node tools/studio.cjs <단계>
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
const OUT = __dirname + "/../captures/shots/";
const ST = "http://127.0.0.1:58323/project/default/storage/buckets";
(async () => {
  const step = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 800 }, deviceScaleFactor: 2 });
  await p.goto(ST, { waitUntil: "networkidle" });
  if (step === "probe") {
    await p.click("text=New bucket");
    await p.waitForTimeout(1500);
    await p.screenshot({ path: OUT + "studio-new-bucket-empty.png" });
    console.log(await p.locator("[role=dialog]").innerText());
    console.log((await p.locator("[role=dialog] input, [role=dialog] button[role=switch], [role=dialog] [role=checkbox]").evaluateAll(es => es.map(e => e.outerHTML.slice(0, 200)))).join("\n"));
  }
  if (step === "create") {
    for (const [name, pub] of [["menu-images", true], ["receipts", false]]) {
      await p.click("text=New bucket");
      await p.waitForTimeout(1200);
      const d = p.locator("[role=dialog]");
      await d.locator("input").first().fill(name);
      if (pub) await d.locator("button[role=switch]").first().click();
      await p.waitForTimeout(500);
      await p.screenshot({ path: OUT + `studio-new-bucket-${name}.png` });
      await d.locator("button:has-text('Create')").last().click();
      await p.waitForTimeout(2500);
      await p.goto(ST, { waitUntil: "networkidle" });
    }
    await p.waitForTimeout(1000);
    await p.screenshot({ path: OUT + "studio-buckets.png" });
  }
  await b.close();
})();
