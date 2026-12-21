// Browser captures for the deck: tools/pages/* are copied to ~/js-web, served by `python3 -m http.server 3000`
// and opened in Playwright Chromium (Korean locale). Console lines, uncaught errors and click timings are what
// Chromium reported; screenshots go to out/shots. Usage: node tools/demo.js
const { chromium } = require("playwright");
const { spawn, execSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const here = __dirname;
const WEB = "/Users/haneul/js-web";
const shots = path.join(here, "out", "shots");
fs.mkdirSync(shots, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const res = {};
  const browser = await chromium.launch();
  for (const name of ["block", "reject"]) {
    execSync(`rm -rf ${WEB} && mkdir -p ${WEB} && cp -r ${path.join(here, "pages", name)}/. ${WEB}/`);
    const srv = spawn("python3", ["-m", "http.server", "3000", "--bind", "127.0.0.1"], { cwd: WEB, stdio: "ignore" });
    await sleep(800);
    const ctx = await browser.newContext({ locale: "ko-KR", viewport: { width: 560, height: 260 }, deviceScaleFactor: 2 });
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send("Runtime.enable");
    const log = [];
    const t0 = Date.now();
    cdp.on("Runtime.consoleAPICalled", (m) => log.push({ t: Date.now() - t0, type: m.type, text: m.args.map((a) => a.value ?? a.description).join(" ") }));
    cdp.on("Runtime.exceptionThrown", (m) => {
      const d = m.exceptionDetails;
      log.push({ t: Date.now() - t0, type: "uncaught", text: d.text, desc: d.exception && d.exception.description, url: d.url, line: d.lineNumber + 1, col: d.columnNumber + 1 });
    });
    await page.goto("http://127.0.0.1:3000/index.html");
    await sleep(name === "reject" ? 1500 : 500);
    if (name === "block") {
      await page.screenshot({ path: path.join(shots, "block-0.png") });
      const box = async (sel) => { const b = await page.locator(sel).boundingBox(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; };
      const h = await box("#heavy"), p = await box("#plus");
      const click = (pt) => {
        cdp.send("Input.dispatchMouseEvent", { type: "mousePressed", x: pt.x, y: pt.y, button: "left", clickCount: 1 });
        cdp.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: pt.x, y: pt.y, button: "left", clickCount: 1 });
      };
      const tc = Date.now();
      click(h);
      const marks = [];
      for (const ms of [300, 600, 900]) { await sleep(ms - (Date.now() - tc)); marks.push(Date.now() - tc); click(p); }
      // a screenshot asked for in the middle of the busy loop
      const mid = Date.now();
      let midOk = true;
      try { await page.screenshot({ path: path.join(shots, "block-mid.png"), timeout: 4000 }); } catch (e) { midOk = String(e).slice(0, 120); }
      res.blockMid = { askedAt: mid - tc, gotAt: Date.now() - tc, ok: midOk };
      await sleep(2500);
      await page.screenshot({ path: path.join(shots, "block-1.png") });
      res.blockClicks = marks;
    } else {
      await page.screenshot({ path: path.join(shots, "reject.png") });
    }
    res[name] = log;
    await ctx.close();
    srv.kill();
  }
  res.chromium = browser.version();
  await browser.close();
  fs.writeFileSync(path.join(here, "out", "browser.json"), JSON.stringify(res, null, 1));
  console.log(JSON.stringify(res, null, 1));
})();
