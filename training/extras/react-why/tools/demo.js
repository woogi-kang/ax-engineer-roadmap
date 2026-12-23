// Captures the real browser pictures of the deck "왜 React인가".
// pages/cart and pages/search are plain HTML + JS (74, 75 style); pages/react-search is built with Vite (React 19).
// Usage: tools/build_react.sh, then node tools/demo.js   (writes tools/out/shots/*.png and tools/out/res.json)
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const HERE = __dirname;
const ROOTS = { "/cart/": path.join(HERE, "pages/cart"), "/search/": path.join(HERE, "pages/search"),
  "/react/": "/tmp/work/react-search/dist", "/rcart/": "/tmp/work/react-cart/dist" };
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css" };

const server = http.createServer((req, res) => {
  const url = decodeURI(req.url.split("?")[0]);
  for (const [pre, dir] of Object.entries(ROOTS)) {
    if (!url.startsWith(pre)) continue;
    const f = path.normalize(path.join(dir, url.slice(pre.length) || "index.html"));
    if (fs.existsSync(f)) {
      res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "text/plain" });
      return res.end(fs.readFileSync(f));
    }
  }
  res.writeHead(404); res.end("not found " + url);
});

(async () => {
  await new Promise((r) => server.listen(3000, "127.0.0.1", r));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 560, height: 420 }, deviceScaleFactor: 2, locale: "ko-KR" });
  const page = await ctx.newPage();
  const logs = [];
  page.on("console", (m) => logs.push(m.text()));
  page.on("pageerror", (e) => logs.push("pageerror " + e.message));
  const res = { shots: {} };
  const rects = async (sel) => page.$$eval(sel, (els) => els.map((el) => { const r = el.getBoundingClientRect(); return { text: el.textContent.trim(), rect: [r.x, r.y, r.width, r.height] }; }));
  async function shot(name, extra = {}) {
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(HERE, "out/shots", name + ".png"), fullPage: true });
    res.shots[name] = { url: page.url(), dom: { badge: await rects("#badge"), li: await rects("li"), total: await rects("#total"), input: await rects("input"), button: await rects("button") },
      active: await page.evaluate(() => document.activeElement.tagName.toLowerCase()), value: await page.evaluate(() => (document.querySelector("input") || {}).value ?? null), ...extra };
  }

  await page.goto("http://127.0.0.1:3000/cart/index.html");
  await shot("cart-0");
  await page.click("text=아메리카노 담기");
  await page.click("text=라떼 담기");
  await page.click("text=모카 담기");
  await shot("cart-3");
  await page.click("#remove");
  await shot("cart-bug");

  await page.goto("http://127.0.0.1:3000/search/index.html");
  await shot("search-0");
  await page.click("input");
  await page.keyboard.type("모");
  await shot("search-1");
  await page.keyboard.type("카");
  await shot("search-2");

  await page.goto("http://127.0.0.1:3000/react/index.html");
  await shot("react-0");
  await page.click("input");
  await page.keyboard.type("모");
  await shot("react-1");
  await page.keyboard.type("카");
  await shot("react-2");

  await page.goto("http://127.0.0.1:3000/rcart/index.html");
  await shot("rcart-0");
  await page.click("text=아메리카노 담기");
  await page.click("text=라떼 담기");
  await page.click("text=모카 담기");
  await shot("rcart-3");
  await page.click("#remove");
  await shot("rcart-fix");

  const zlib = require("zlib");
  const size = (f) => { const b = fs.readFileSync(f); return { bytes: b.length, gzip: zlib.gzipSync(b, { level: 9 }).length }; };
  const asset = (d) => path.join(d, "assets", fs.readdirSync(path.join(d, "assets")).find((x) => x.endsWith(".js")));
  res.sizes = { cart: size(path.join(HERE, "pages/cart/main.js")), rcart: size(asset(ROOTS["/rcart/"])) };
  res.logs = logs;
  res.versions = { chromium: browser.version(), node: process.version };
  fs.writeFileSync(path.join(HERE, "out/res.json"), JSON.stringify(res, null, 1));
  await browser.close();
  server.close();
  for (const [k, v] of Object.entries(res.shots)) console.log(k, "active=" + v.active, "value=" + JSON.stringify(v.value), v.dom.badge.map((x) => x.text), v.dom.li.map((x) => x.text), v.dom.total.map((x) => x.text));
  console.log(logs);
})();
