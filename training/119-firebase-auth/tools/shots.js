// Browser pictures for 119. Each scene drives the real app on BASE (Firebase emulators behind it) and writes PNG files
// (960 css px, scale 2) and a JSON of the texts it read into OUT.
// Usage: BASE=http://localhost:3119 OUT=captures node tools/shots.js <scene> [...]
// The Next dev mark (N) and the TanStack Query devtools button are hidden with CSS so they do not cover the page.
const path = require("path");
const fs = require("fs");
const { execFileSync } = require("child_process");
const PW = process.env.PW || "/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright";
const { chromium } = require(PW);

const BASE = process.env.BASE || "http://localhost:3119";
const UIBASE = process.env.UIBASE || "http://127.0.0.1:4200";
const OUT = process.env.OUT || "captures";
fs.mkdirSync(path.join(OUT, "shots"), { recursive: true });
const TEXT = path.join(OUT, "texts.json");
const texts = fs.existsSync(TEXT) ? JSON.parse(fs.readFileSync(TEXT, "utf8")) : {};
const PW_A = "secret123";
const PW_B = "secret456";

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

function save() {
  fs.writeFileSync(TEXT, JSON.stringify(texts, null, 2));
}

async function shot(page, name, opt = {}) {
  await page.waitForTimeout(opt.wait ?? 800);
  await page.screenshot({ path: path.join(OUT, "shots", name + ".png"), fullPage: !!opt.full });
  texts[name] = { url: page.url().replace(BASE, ""), main: (await page.locator("body").innerText()).trim() };
  console.log("shot", name, texts[name].url);
  save();
}

async function addToCart(page, items) {
  await page.goto(BASE + "/menu");
  await page.waitForLoadState("networkidle");
  for (const [name, qty] of items) {
    const card = page.locator("div.rounded-xl", { has: page.getByRole("link", { name, exact: true }) });
    for (let i = 0; i < qty; i++) {
      await card.getByRole("button", { name: "+" }).click();
    }
  }
}

async function order(page, name, customer) {
  await page.goto(BASE + "/cart");
  await page.waitForLoadState("networkidle");
  if (customer) await page.getByPlaceholder("주문하는 분 이름").fill(customer);
  await page.waitForTimeout(800);
  if (name) await shot(page, name + "-before");
  await page.getByRole("button", { name: "주문하기" }).click();
  await page.waitForTimeout(2000);
  if (name) await shot(page, name);
}

async function login(page, email, password, button = "로그인", name) {
  await page.goto(BASE + "/login");
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(800);
  await page.getByPlaceholder("이메일").fill(email);
  await page.getByPlaceholder("비밀번호 (6자 이상)").fill(password);
  if (name) await shot(page, name + "-before");
  await page.getByRole("button", { name: button, exact: true }).click();
  await Promise.race([page.waitForURL("**/my-orders", { timeout: 6000 }).catch(() => {}), page.waitForTimeout(6000)]);
  await page.waitForTimeout(1500);
  if (name) await shot(page, name);
}

async function cookieInfo(c) {
  return (await c.cookies()).map((k) => ({ name: k.name, httpOnly: k.httpOnly, secure: k.secure, sameSite: k.sameSite, path: k.path,
    expires: k.expires, len: k.value.length, value: k.value }));
}

const scenes = {
  // 118 end: the cart asks for a name, anyone can see every order
  async why(b) {
    const one = await (await ctx(b)).newPage();
    await addToCart(one, [["아메리카노", 2]]);
    await order(one, "why-cart", "민수");
    const two = await (await ctx(b)).newPage();
    await addToCart(two, [["모카", 1]]);
    await order(two, null, "민수");
    const three = await (await ctx(b)).newPage();
    await three.goto(BASE + "/orders");
    await three.waitForTimeout(2500);
    await shot(three, "why-orders");
  },
  // 119: not signed in, then a signs up
  async login(b) {
    const anon = await (await ctx(b)).newPage();
    await anon.goto(BASE + "/login");
    await anon.waitForLoadState("networkidle");
    await shot(anon, "login-page");
    await addToCart(anon, [["아메리카노", 1]]);
    await order(anon, "cart-anon");
    const a = await ctx(b);
    const pa = await a.newPage();
    const calls = [];
    pa.on("response", (r) => { if (r.url().includes("/api/session") || r.url().includes("identitytoolkit")) calls.push(`${r.request().method()} ${r.url().replace(BASE, "").replace(/\?.*/, "")} ${r.status()}`); });
    await login(pa, "a@example.com", PW_A, "가입하기", "signup-a");
    texts.signup_calls = calls;
    const ck = await cookieInfo(a);
    texts.cookies_a = ck.map(({ value, ...rest }) => rest);
    texts.session_a = (ck.find((k) => k.name === "__session") || {}).value;
    texts.doc_cookie = await pa.evaluate(() => document.cookie);
    texts.idb = await pa.evaluate(() => new Promise((res) => {
      const r = indexedDB.open("firebaseLocalStorageDb");
      r.onsuccess = () => {
        const db = r.result;
        const tx = db.transaction("firebaseLocalStorage", "readonly");
        const all = tx.objectStore("firebaseLocalStorage").getAll();
        all.onsuccess = () => res(all.result.map((x) => ({ key: x.fbase_key, fields: Object.keys(x.value || {}),
          uid: x.value && x.value.uid, email: x.value && x.value.email, tokenFields: x.value && x.value.stsTokenManager ? Object.keys(x.value.stsTokenManager) : [] })));
      };
      r.onerror = () => res(null);
    }));
    save();
  },
  async orders(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    await addToCart(pa, [["아메리카노", 2]]);
    await order(pa, "cart-a");
    await pa.goto(BASE + "/my-orders");
    await pa.waitForTimeout(2500);
    await shot(pa, "my-a");
    const bb = await ctx(b);
    const pb = await bb.newPage();
    await login(pb, "b@example.com", PW_B, "가입하기");
    await addToCart(pb, [["모카", 1]]);
    await order(pb, "cart-b");
    await pb.goto(BASE + "/my-orders");
    await pb.waitForTimeout(2500);
    await shot(pb, "my-b");
  },
  // the Emulator UI: Authentication users and the orders collection
  async emu(b) {
    const p = await (await ctx(b, 1280, 720)).newPage();
    await p.goto(UIBASE + "/auth");
    await p.waitForTimeout(3500);
    await p.screenshot({ path: path.join(OUT, "shots", "emu-auth.png") });
    texts["emu-auth"] = { main: (await p.locator("body").innerText()).trim() };
    await p.goto(UIBASE + "/firestore/default/data/orders/1");
    await p.waitForTimeout(3500);
    await p.screenshot({ path: path.join(OUT, "shots", "emu-orders.png") });
    texts["emu-orders"] = { main: (await p.locator("body").innerText()).trim() };
    save();
  },
  async errors(b) {
    const p = await (await ctx(b)).newPage();
    await login(p, "a@example.com", "wrongpass", "로그인", "err-wrongpw");
    await login(p, "nobody@example.com", "secret123", "로그인", "err-nouser");
    await login(p, "a@example.com", PW_A, "가입하기", "err-exists");
    await login(p, "c@example.com", "123", "가입하기", "err-weak");
    await login(p, "c-example.com", "secret123", "가입하기", "err-email");
  },
  // variant e_raw_message: the same four mistakes without the message table
  async raw(b) {
    const p = await (await ctx(b)).newPage();
    await login(p, "a@example.com", "wrongpass", "로그인", "raw-wrongpw");
    await login(p, "a@example.com", PW_A, "가입하기", "raw-exists");
    await login(p, "c@example.com", "123", "가입하기", "raw-weak");
    await login(p, "c-example.com", "secret123", "가입하기", "raw-email");
  },
  // variant e_no_where: MyOrders asks for the whole collection
  async nowhere(b) {
    const p = await (await ctx(b)).newPage();
    const logs = [];
    p.on("console", (m) => logs.push(`${m.type()}: ${m.text()}`));
    await login(p, "a@example.com", PW_A);
    await p.goto(BASE + "/my-orders");
    await p.waitForTimeout(3000);
    await shot(p, "nowhere");
    texts.nowhere_console = logs.filter((l) => /permission/i.test(l)).slice(0, 4);
    save();
  },
  // variant e_form_uid: a rewrites the hidden userId to b's uid before ordering
  async formuid(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    await addToCart(pa, [["녹차", 3]]);
    await pa.goto(BASE + "/cart");
    await pa.waitForLoadState("networkidle");
    await pa.waitForTimeout(1500);
    texts.formuid_before = await pa.evaluate(() => document.querySelector('input[name="userId"]').outerHTML);
    await pa.evaluate((id) => { document.querySelector('input[name="userId"]').value = id; }, process.env.B_ID);
    texts.formuid_hidden = await pa.evaluate(() => document.querySelector('input[name="userId"]').outerHTML);
    await pa.getByRole("button", { name: "주문하기" }).click();
    await pa.waitForTimeout(2000);
    await shot(pa, "formuid-a");
    const bb = await ctx(b);
    const pb = await bb.newPage();
    await login(pb, "b@example.com", PW_B);
    await pb.goto(BASE + "/my-orders");
    await pb.waitForTimeout(2500);
    await shot(pb, "formuid-b");
  },
  // the session cookie is gone (5 days later) while the web SDK still remembers the login
  async desync(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    await a.clearCookies({ name: "__session" });
    await pa.goto(BASE + "/my-orders");
    await pa.waitForTimeout(2500);
    await shot(pa, "desync");
  },
  async logout(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    const calls = [];
    pa.on("response", (r) => { if (r.url().includes("/api/session")) calls.push(`${r.request().method()} /api/session ${r.status()}`); });
    await pa.getByRole("button", { name: "로그아웃" }).click();
    await pa.waitForTimeout(2500);
    await shot(pa, "after-logout");
    texts.logout_calls = calls;
    texts.logout_cookies = (await a.cookies()).map((k) => k.name);
    save();
  },
  // a fresh login for the revoke test (curl uses its cookie)
  async fresh(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    texts.session_fresh = (await a.cookies()).find((k) => k.name === "__session").value;
    save();
  },
  // after revokeRefreshTokens: the browser still holds its old cookie, the server says no
  async revoked(b) {
    const a = await ctx(b);
    await a.addCookies([{ name: "__session", value: texts.session_fresh, url: BASE, httpOnly: true, secure: true, sameSite: "Lax" }]);
    const pa = await a.newPage();
    await addToCart(pa, [["모카", 1]]);
    await order(pa, "revoked");
  },
};

(async () => {
  const browser = await chromium.launch();
  for (const s of process.argv.slice(2)) {
    await scenes[s](browser);
  }
  await browser.close();
  save();
})();
