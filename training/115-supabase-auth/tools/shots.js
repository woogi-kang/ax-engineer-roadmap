// Browser pictures for 115. Each scene drives the real app on BASE and writes PNG files (960 css px, scale 2) and a
// JSON of the texts it read into OUT. Usage: BASE=http://localhost:3115 OUT=captures node tools/shots.js <scene> [...]
// The Next dev mark (N) and the TanStack Query devtools button are hidden with CSS so they do not cover the page.
const path = require("path");
const fs = require("fs");
const PW = process.env.PW || "/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright";
const { chromium } = require(PW);

const BASE = process.env.BASE || "http://localhost:3115";
const OUT = process.env.OUT || "captures";
fs.mkdirSync(path.join(OUT, "shots"), { recursive: true });
const TEXT = path.join(OUT, "texts.json");
const texts = fs.existsSync(TEXT) ? JSON.parse(fs.readFileSync(TEXT, "utf8")) : {};
const PW_A = "secret123";

const HIDE = process.env.NOHIDE ? "" : "nextjs-portal, .tsqd-open-btn-container, .tsqd-parent-container { display: none !important; }";

async function ctx(browser) {
  const c = await browser.newContext({ viewport: { width: 960, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR", timezoneId: "Asia/Seoul" });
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
  texts[name] = { url: page.url().replace(BASE, ""), main: (await page.locator("body").innerText()).trim() };
  console.log("shot", name, texts[name].url);
  fs.writeFileSync(TEXT, JSON.stringify(texts, null, 2));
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

async function order(page, customer, name) {
  await page.goto(BASE + "/cart");
  await page.waitForLoadState("networkidle");
  await page.getByPlaceholder("주문하는 분 이름").fill(customer);
  if (name) await shot(page, name + "-before");
  await page.getByRole("button", { name: "주문하기" }).click();
  await page.waitForTimeout(1500);
  if (name) await shot(page, name);
}

async function login(page, email, password, button = "로그인", name) {
  await page.goto(BASE + "/login");
  await page.waitForLoadState("networkidle");
  await page.getByPlaceholder("이메일").fill(email);
  await page.getByPlaceholder("비밀번호 (6자 이상)").fill(password);
  if (name) await shot(page, name + "-before");
  await page.getByRole("button", { name: button, exact: true }).click();
  await page.waitForTimeout(2000);
  if (name) await shot(page, name);
}

const scenes = {
  // 114 end: the cart only asks for a name, and orders go to data/orders.json
  async why(b) {
    const one = await (await ctx(b)).newPage();
    await addToCart(one, [["아메리카노", 2]]);
    await order(one, "민수", "why-cart");
    const two = await (await ctx(b)).newPage();
    await addToCart(two, [["모카", 1]]);
    await order(two, "민수");
    await one.goto(BASE + "/orders");
    await one.waitForTimeout(2500);
    await shot(one, "why-orders");
  },
  // 115: not signed in, then a and b
  async login(b) {
    const anon = await (await ctx(b)).newPage();
    await anon.goto(BASE + "/login");
    await shot(anon, "login-page");
    await addToCart(anon, [["아메리카노", 1]]);
    await order(anon, "민수", "cart-anon");
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A, "가입하기", "signup-a");
    const cookies = await a.cookies();
    texts.cookies_a = cookies.map((c) => ({ name: c.name, httpOnly: c.httpOnly, sameSite: c.sameSite, len: c.value.length, value: c.value }));
  },
  async orders(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    await addToCart(pa, [["아메리카노", 2]]);
    await order(pa, "민수", "cart-a");
    await pa.goto(BASE + "/my-orders");
    await shot(pa, "my-a");
    const bb = await ctx(b);
    const pb = await bb.newPage();
    await login(pb, "b@example.com", "secret456", "가입하기");
    await addToCart(pb, [["모카", 1]]);
    await order(pb, "민수", "cart-b");
    await pb.goto(BASE + "/my-orders");
    await shot(pb, "my-b");
    await pb.goto(BASE + "/orders");
    await pb.waitForTimeout(2500);
    await shot(pb, "orders-all");
    await pb.getByRole("button", { name: "로그아웃" }).click();
    await pb.waitForTimeout(1500);
    await shot(pb, "after-logout");
  },
  async errors(b) {
    const p = await (await ctx(b)).newPage();
    await login(p, "a@example.com", "wrongpass", "로그인", "err-wrongpw");
    await login(p, "a@example.com", PW_A, "가입하기", "err-exists");
    await login(p, "c@example.com", "123", "가입하기", "err-short");
  },
  // variant e_form_user_id: the form carries user_id; a rewrites it to b's id in devtools
  async formuid(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    await addToCart(pa, [["녹차", 3]]);
    await pa.goto(BASE + "/cart");
    await pa.waitForLoadState("networkidle");
    await pa.getByPlaceholder("주문하는 분 이름").fill("민수");
    const bid = process.env.B_ID;
    await pa.evaluate((id) => { document.querySelector('input[name="user_id"]').value = id; }, bid);
    texts.formuid_hidden = await pa.evaluate(() => document.querySelector('input[name="user_id"]').outerHTML);
    await pa.getByRole("button", { name: "주문하기" }).click();
    await pa.waitForTimeout(1500);
    await shot(pa, "formuid-a");
    const bb = await ctx(b);
    const pb = await bb.newPage();
    await login(pb, "b@example.com", "secret456");
    await pb.goto(BASE + "/my-orders");
    await shot(pb, "formuid-b");
  },
  // a cookie whose user part says b@example.com while it holds a's token (the signature no longer matches)
  async forge(b) {
    const a = await ctx(b);
    const pa = await a.newPage();
    await login(pa, "a@example.com", PW_A);
    const c = (await a.cookies()).find((x) => x.name.endsWith("-auth-token"));
    const sess = JSON.parse(Buffer.from(c.value.slice(7), "base64url").toString());
    const [h, pl, sig] = sess.access_token.split(".");
    const claims = JSON.parse(Buffer.from(pl, "base64url").toString());
    claims.email = "b@example.com";
    sess.access_token = [h, Buffer.from(JSON.stringify(claims)).toString("base64url"), sig].join(".");
    sess.user.email = "b@example.com";
    const forged = { ...c, value: "base64-" + Buffer.from(JSON.stringify(sess)).toString("base64url") };
    const x = await ctx(b);
    await x.addCookies([forged]);
    const px = await x.newPage();
    await px.goto(BASE + "/menu");
    await shot(px, process.env.NAME || "forge");
  },
  // the stack with enable_confirmations on: sign up, try to sign in, open the mail in Mailpit, click the link
  async confirm(b) {
    const p = await (await ctx(b)).newPage();
    await login(p, "c@example.com", "secret789", "가입하기", "confirm-signup");
    await login(p, "c@example.com", "secret789", "로그인", "confirm-early");
    const mp = process.env.MAILPIT || "http://127.0.0.1:57324";
    const m = await (await ctx(b)).newPage();
    await m.goto(mp);
    await m.waitForTimeout(1500);
    await m.getByText("Confirm your email address").first().click();
    await m.waitForTimeout(1500);
    await m.screenshot({ path: path.join(OUT, "shots", "confirm-mail.png") });
    const frame = m.frameLocator("iframe").first();
    const href = await frame.getByRole("link").first().getAttribute("href");
    texts.confirm_link = href.replace(/token=[^&]+/, "token=...");
    await p.goto(href);
    await p.waitForTimeout(1500);
    texts.confirm_landed = p.url();
    await login(p, "c@example.com", "secret789", "로그인", "confirm-after");
  },
  // any page in a signed-in browser, for the warning and error variants
  async signedin(b) {
    const p = await (await ctx(b)).newPage();
    await login(p, "a@example.com", PW_A);
    await p.goto(BASE + "/my-orders");
    await shot(p, process.env.NAME || "signedin");
  },
};

(async () => {
  const browser = await chromium.launch();
  for (const s of process.argv.slice(2)) {
    await scenes[s](browser);
  }
  await browser.close();
  fs.writeFileSync(TEXT, JSON.stringify(texts, null, 2));
})();
