// Local Supabase Studio: open the SQL editor, paste db/menus.sql, Run, screenshot.
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
const fs = require("fs");
(async () => {
  const [mode, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1440, height: 860 }, deviceScaleFactor: 2 });
  if (mode === "sql") {
    await pg.goto("http://127.0.0.1:56323/project/default/sql/new", { waitUntil: "networkidle" });
    await pg.waitForTimeout(3000);
    await pg.screenshot({ path: out.replace(".png", "-0.png") });
    const ed = pg.locator(".monaco-editor").first();
    await ed.click();
    const sql = fs.readFileSync(process.argv[4] || "/tmp/menus114.sql", "utf8");
    await pg.evaluate((t) => window.monaco.editor.getModels().forEach((m) => m.setValue(t)), sql);
    await ed.click();
    await pg.waitForTimeout(800);
    await pg.screenshot({ path: out.replace(".png", "-1.png") });
    await pg.keyboard.press("Control+Enter");
    await pg.waitForTimeout(4000);
    await pg.screenshot({ path: out });
  } else {
    await pg.goto("http://127.0.0.1:56323/project/default/editor", { waitUntil: "networkidle" });
    await pg.waitForTimeout(2500);
    await pg.click("text=menus").catch(() => {});
    await pg.waitForTimeout(3000);
    await pg.screenshot({ path: out });
  }
  console.log(await pg.innerText("body").then((t) => t.slice(0, 1500)));
  await b.close();
})();
