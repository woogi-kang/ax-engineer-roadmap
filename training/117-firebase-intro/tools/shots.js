// Browser pictures for 117. Each scene drives the real app on BASE (next dev) or the Emulator UI on UI and writes PNG
// files (960 css px wide for the app, 1280 for the Emulator UI, device scale 2) and a JSON of the texts it read into OUT.
// Usage: BASE=http://localhost:3117 UI=http://127.0.0.1:4000 OUT=captures node tools/shots.js <scene> [...]
// The Next dev mark (N) and the TanStack Query devtools button are hidden with CSS so they do not cover the page.
const path = require("path");
const fs = require("fs");
const PW = process.env.PW || "/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright";
const { chromium } = require(PW);

const BASE = process.env.BASE || "http://localhost:3117";
const UI = process.env.UI || "http://127.0.0.1:4000";
const OUT = process.env.OUT || "captures";
fs.mkdirSync(path.join(OUT, "shots"), { recursive: true });
const TEXT = path.join(OUT, "texts.json");
const texts = fs.existsSync(TEXT) ? JSON.parse(fs.readFileSync(TEXT, "utf8")) : {};
const HIDE = "nextjs-portal, .tsqd-open-btn-container, .tsqd-parent-container { display: none !important; }";
const LONG = "가".repeat(101);

async function ctx(browser, width = 960, height = 640) {
  const c = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, locale: "ko-KR", timezoneId: "Asia/Seoul" });
  await c.addInitScript((css) => {
    const put = () => {
      const s = document.createElement("style");
      s.textContent = css;
      document.documentElement.appendChild(s);
    };
    if (document.documentElement) put();
    else document.addEventListener("DOMContentLoaded", put);
  }, HIDE);
  return c;
}

async function shot(page, name, opt = {}) {
  await page.waitForTimeout(opt.wait ?? 700);
  await page.screenshot({ path: path.join(OUT, "shots", name + ".png"), fullPage: !!opt.full });
  texts[name] = { url: page.url().replace(BASE, "").replace(UI, "UI"), main: (await page.locator("body").innerText()).trim() };
  console.log("shot", name, texts[name].url);
  fs.writeFileSync(TEXT, JSON.stringify(texts, null, 2));
}

function logConsole(page, key) {
  texts[key] = [];
  page.on("console", (m) => texts[key].push(m.type() + ": " + m.text()));
  page.on("pageerror", (err) => texts[key].push("pageerror: " + err.message));
}

async function addToCart(page, items) {
  await page.goto(BASE + "/menu");
  await page.waitForLoadState("networkidle");
  for (const [name, qty] of items) {
    const card = page.locator("div.rounded-xl", { has: page.getByRole("link", { name, exact: true }) });
    for (let i = 0; i < qty; i++) await card.getByRole("button", { name: "+" }).click();
  }
}

async function about(page) {
  await page.goto(BASE + "/about");
  await page.waitForLoadState("load");
  await page.waitForTimeout(2500);
  await page.getByRole("heading", { name: "손님 한마디" }).scrollIntoViewIfNeeded();
}

async function review(page, text) {
  await page.getByPlaceholder("한마디 남겨 주세요").fill(text);
  await page.getByRole("button", { name: "남기기" }).click();
  await page.waitForTimeout(2000);
}

const scenes = {
  // f112: an order goes into data/orders.json; /about has nowhere to leave a word
  async why(b) {
    const p = await (await ctx(b)).newPage();
    await addToCart(p, [["아메리카노", 2]]);
    await p.goto(BASE + "/cart");
    await p.waitForLoadState("networkidle");
    await p.getByPlaceholder("주문하는 분 이름").fill("민수");
    await p.getByRole("button", { name: "주문하기" }).click();
    await p.waitForTimeout(1500);
    await p.goto(BASE + "/orders");
    await p.waitForTimeout(2500);
    await shot(p, "why-orders");
    await p.goto(BASE + "/about");
    await p.waitForLoadState("networkidle");
    await shot(p, "why-about", { full: true });
  },
  // f117 with the emulator running: reviews already written by scripts/hello-firestore.mjs, then one from the form
  async reviews(b) {
    const p = await (await ctx(b, 960, 900)).newPage();
    logConsole(p, "console_reviews");
    await about(p);
    await shot(p, "about-before", { full: true });
    await review(p, "창가 자리가 따뜻해요");
    await shot(p, "about-added", { full: true });
    await review(p, LONG);
    texts.long_len = LONG.length;
    await shot(p, "about-101", { full: true });
  },
  // only the page load, for the rule variants and the stopped emulator
  async load(b) {
    const name = process.env.NAME || "load";
    const p = await (await ctx(b, 960, 900)).newPage();
    logConsole(p, "console_" + name);
    await about(p);
    await p.waitForTimeout(Number(process.env.WAIT || 1500));
    await shot(p, name, { full: true });
    if (process.env.TRY) {
      await review(p, process.env.TRY);
      await p.waitForTimeout(Number(process.env.WAIT || 1500));
      await shot(p, name + "-write", { full: true });
    }
  },
  // the Emulator UI: the reviews collection and one document
  async ui(b) {
    const p = await (await ctx(b, 1280, 760)).newPage();
    await p.goto(UI + "/");
    await p.waitForTimeout(2500);
    await shot(p, "ui-home");
    await p.goto(UI + "/firestore/default/data/reviews");
    await p.waitForTimeout(3000);
    await shot(p, "ui-reviews");
  },
};

(async () => {
  const browser = await chromium.launch();
  for (const s of process.argv.slice(2)) await scenes[s](browser);
  await browser.close();
  fs.writeFileSync(TEXT, JSON.stringify(texts, null, 2));
})();
