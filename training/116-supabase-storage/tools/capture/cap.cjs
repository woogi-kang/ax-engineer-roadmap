// 브라우저 화면을 찍는 단계들. node tools/cap.cjs <단계> [...]
// 화면은 폭 1000 css px, 2배 해상도로 captures/shots/에 남겨요.
// 개발 서버의 N 표시와 React Query 개발 도구 버튼은 화면을 가려서 찍을 때만 숨겨요.
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
const fs = require("fs");
const BASE = "http://localhost:3116";
const OUT = __dirname + "/../captures/shots/";
const FILES = __dirname + "/../captures/files/";
const PW = process.env.TEST_PW; // 테스트 계정 비밀번호는 실행할 때 넘겨요
fs.mkdirSync(OUT, { recursive: true });
const HIDE = (process.env.NOHIDE ? "" : "nextjs-portal, ") + ".tsqd-open-btn-container, button[aria-label='Open Tanstack query devtools'] { display: none !important; }";
const log = (...a) => { console.log(...a); fs.appendFileSync(OUT + "log.txt", a.join(" ") + "\n"); };

async function open(ctx, path) {
  const p = await ctx.newPage();
  await p.goto(BASE + path, { waitUntil: "networkidle" });
  await p.addStyleTag({ content: HIDE });
  return p;
}
async function shot(p, name, full = false) {
  await p.addStyleTag({ content: HIDE }).catch(() => {});
  await p.waitForTimeout(500);
  await p.screenshot({ path: OUT + name + ".png", fullPage: full });
  log("shot", name, p.url());
}
async function login(ctx, email) {
  const p = await open(ctx, "/login");
  await p.fill("input[name=email]", email);
  await p.fill("input[name=password]", PW);
  await Promise.all([p.waitForURL((u) => !u.pathname.startsWith("/login"), { timeout: 15000 }).catch(() => {}), p.click("button:has-text('로그인')")]);
  await p.waitForLoadState("networkidle");
  log("login", email, p.url());
  await p.close();
}
async function addMenu(ctx, name, price, file, shotName) {
  const p = await open(ctx, "/admin");
  await p.fill("input[name=name]", name);
  await p.fill("input[name=price]", String(price));
  if (file) await p.setInputFiles("input[name=photo]", FILES + file);
  await p.click("button:has-text('메뉴 추가')");
  await p.waitForTimeout(2500);
  await p.waitForLoadState("networkidle");
  const msg = await p.locator("form p").allInnerTexts();
  log("addMenu", name, file || "-", JSON.stringify(msg));
  if (shotName) await shot(p, shotName);
  return p;
}
const steps = {
  async admin115(ctx) {   // 115 끝: 사진 칸 없이 메뉴 추가
    await login(ctx, "a@example.com");
    const p = await addMenu(ctx, "바닐라 라떼", 6000, null, "s115-admin-added");
    const m = await open(ctx, "/menu");
    await m.locator("text=바닐라 라떼").scrollIntoViewIfNeeded();
    await shot(m, "s115-menu-new", true);
  },
  async page(ctx, path, name, email, full) {
    if (email && email !== "-") await login(ctx, email);
    const p = await open(ctx, path);
    await shot(p, name, full === "full");
  },
  async upload(ctx, email, name, price, file, shotName) {
    if (email !== "-") await login(ctx, email);
    await addMenu(ctx, name, +price, file, shotName);
  },
  async receipt(ctx, email, file, shotName) {
    await login(ctx, email);
    const p = await open(ctx, "/my-orders");
    await p.setInputFiles("input[name=receipt]", FILES + file);
    await p.click("button:has-text('영수증 올리기')");
    await p.waitForTimeout(2500);
    await p.waitForLoadState("networkidle");
    const links = await p.locator("main li a").evaluateAll((as) => as.map((a) => [a.textContent, a.href]));
    log("receipt", email, JSON.stringify(links));
    fs.writeFileSync(OUT + shotName + ".links.json", JSON.stringify(links, null, 1));
    await shot(p, shotName, true);
  },
  async openurl(ctx, url, shotName) {
    const p = await ctx.newPage();
    const r = await p.goto(url);
    log("openurl", r.status(), url.slice(0, 80));
    await shot(p, shotName);
  },
};
(async () => {
  const [step, ...args] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
  try { await steps[step](ctx, ...args); } finally { await b.close(); }
})();
// overlay: /menu를 열어 개발 서버 오류 창의 글자를 남겨요
steps.overlay = async (ctx, path, name) => {
  const p = await ctx.newPage();
  await p.goto(BASE + path, { waitUntil: "networkidle" });
  await p.waitForTimeout(3000);
  const t = await p.evaluate(() => { const h = document.querySelector("nextjs-portal"); return h && h.shadowRoot ? h.shadowRoot.textContent : ""; });
  fs.writeFileSync(OUT + name + ".txt", t);
  await p.screenshot({ path: OUT + name + ".png" });
  log("overlay", name, t.slice(0, 300));
};
steps.links = async (ctx, email, name) => {   // 로그인하고 /my-orders의 영수증 링크를 남겨요
  await login(ctx, email);
  const p = await open(ctx, "/my-orders");
  const links = await p.locator("main li a").evaluateAll((as) => as.map((a) => [a.textContent, a.href]));
  fs.writeFileSync(OUT + name + ".links.json", JSON.stringify(links, null, 1));
  log("links", email, links.length);
  await shot(p, name, true);
};
steps.fill = async (ctx, email, name, price, file, shotName) => {  // 보내기 직전 모습
  await login(ctx, email);
  const p = await open(ctx, "/admin");
  await p.fill("input[name=name]", name);
  await p.fill("input[name=price]", price);
  await p.setInputFiles("input[name=photo]", FILES + file);
  await shot(p, shotName);
};
