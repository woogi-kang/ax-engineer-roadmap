// Browser pictures for 118. Each scene drives the real app on BASE (and the Emulator UI on UI) and writes PNG files
// (960 css px wide, scale 2) and a JSON of the texts it read into OUT.
// Usage: BASE=http://localhost:3118 UI=http://127.0.0.1:4100 OUT=captures node tools/shots.js <scene> [...]
// The Next dev mark (N) and the TanStack Query devtools button are hidden with CSS so they do not cover the page.
const path = require("path");
const fs = require("fs");
const PW = process.env.PW || "/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright";
const { chromium } = require(PW);

const BASE = process.env.BASE || "http://localhost:3118";
const UI = process.env.UI || "http://127.0.0.1:4100";
const OUT = process.env.OUT || "captures";
fs.mkdirSync(path.join(OUT, "shots"), { recursive: true });
const TEXT = path.join(OUT, "texts.json");
const texts = fs.existsSync(TEXT) ? JSON.parse(fs.readFileSync(TEXT, "utf8")) : {};
const HIDE = process.env.NOHIDE ? "" : "nextjs-portal, .tsqd-open-btn-container, .tsqd-parent-container { display: none !important; }";

async function ctx(browser, w = 960, h = 640) {
  const c = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, locale: "ko-KR", timezoneId: "Asia/Seoul" });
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

async function addMenu(page, name, price) {
  await page.goto(BASE + "/admin");
  await page.waitForLoadState("networkidle");
  await page.getByPlaceholder("메뉴 이름").fill(name);
  await page.getByPlaceholder("가격").fill(String(price));
  await page.locator("form button[type=submit], form button").first().click();
  await page.waitForTimeout(2500);
}

function row(page, name) {
  return page.locator("li", { hasText: name });
}

const scenes = {
  // 117 end: /admin writes data/menus.json
  async why(b) {
    const pg = await (await ctx(b)).newPage();
    await addMenu(pg, "바닐라라떼", 6000);
    await shot(pg, "why-admin");
  },
  // 118: the menu page reads Firestore
  async menu(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + "/menu");
    await pg.waitForLoadState("networkidle");
    await shot(pg, "menu", { full: true });
  },
  async admin(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + "/admin");
    await pg.waitForLoadState("networkidle");
    await shot(pg, "admin-before");
    await addMenu(pg, "바닐라라떼", 6000);
    await shot(pg, "admin-add");
  },
  async toggle(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + "/admin");
    await pg.waitForLoadState("networkidle");
    await row(pg, "모카").getByRole("button", { name: "판매 중" }).click();
    await pg.waitForTimeout(2500);
    await pg.reload();
    await pg.waitForLoadState("networkidle");
    await shot(pg, "admin-toggle");
  },
  async del(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + "/admin");
    await pg.waitForLoadState("networkidle");
    await row(pg, "바닐라라떼").getByRole("button", { name: "삭제" }).click();
    await pg.waitForTimeout(2500);
    await pg.reload();
    await pg.waitForLoadState("networkidle");
    await shot(pg, "admin-del");
  },
  // Emulator UI, Firestore data tab: the menus collection with one document open
  async emu(b) {
    const doc = process.env.DOC || "2";
    const name = process.env.NAME || "emu-menus";
    const pg = await (await ctx(b, 1280, 720)).newPage();
    await pg.goto(`${UI}/firestore/default/data/menus/${doc}`);
    await pg.waitForTimeout(4000);
    await shot(pg, name, { wait: 500 });
  },
  // variant e_browser_write: the web SDK in the browser reads menus, then tries to write
  async tryw(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + "/try-write");
    await pg.waitForLoadState("networkidle");
    await pg.getByRole("button", { name: "메뉴 읽기" }).click();
    await pg.waitForTimeout(1500);
    await shot(pg, "tryw-read");
    await pg.getByRole("button", { name: "아메리카노 100원으로" }).click();
    await pg.waitForTimeout(2500);
    await shot(pg, "tryw-write");
  },
  // any page as it is (error screens)
  async page(b) {
    const pg = await (await ctx(b)).newPage();
    await pg.goto(BASE + (process.env.URLPATH || "/menu"));
    await pg.waitForTimeout(5000);
    await shot(pg, process.env.NAME || "page");
  },
};

(async () => {
  const b = await chromium.launch();
  try {
    for (const s of process.argv.slice(2)) await scenes[s](b);
  } finally {
    await b.close();
  }
})();
