// 120 화면과 출력을 실제로 받는 스크립트. node tools120/capture/cap.mjs <단계>
// 작업 폴더 r120에서 돌려요. Next 개발 서버(3120)와 에뮬레이터(8380, 9399)가 켜져 있어야 해요.
// 화면은 폭 1000 css px, 2배 해상도로 /home/claude/w/cap120/shots/에, 글자와 시각은 /home/claude/w/cap120/t/에 남겨요.
// 테스트 계정 비밀번호는 저장소에 두지 않고 실행할 때 TEST_PW로 넘겨요.
import { createRequire } from "node:module";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import fs from "node:fs";
const require = createRequire(import.meta.url);
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
const run = promisify(execFile);

const BASE = "http://localhost:3120";
const CAP = "/home/claude/w/cap120/";
const OUT = CAP + "shots/";
const T = CAP + "t/";
const PW = process.env.TEST_PW;
fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(T, { recursive: true });
const HIDE = "nextjs-portal, .tsqd-open-btn-container, button[aria-label='Open Tanstack query devtools'] { display: none !important; }";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (...a) => { console.log(...a); fs.appendFileSync(T + "log.txt", a.join(" ") + "\n"); };
const save = (name, v) => fs.writeFileSync(T + name, typeof v === "string" ? v : JSON.stringify(v, null, 1));

async function open(ctx, path) {
  const p = await ctx.newPage();
  const r = await p.goto(BASE + path, { waitUntil: "load" });
  await p.addStyleTag({ content: HIDE }).catch(() => {});
  p.__status = r ? r.status() : 0;
  await sleep(800);
  return p;
}
async function shot(p, name, full = false) {
  await p.addStyleTag({ content: HIDE }).catch(() => {});
  await sleep(400);
  await p.screenshot({ path: OUT + name + ".png", fullPage: full });
  log("shot", name, p.url());
}
async function signup(ctx, email) {
  const p = await open(ctx, "/login");
  await p.fill("input[type=email]", email);
  await p.fill("input[type=password]", PW);
  await Promise.all([p.waitForURL(/my-orders/, { timeout: 20000 }), p.click("button:has-text('가입하기')")]);
  log("signup", email, p.url());
  await p.close();
}
async function login(ctx, email) {
  const p = await open(ctx, "/login");
  await p.fill("input[type=email]", email);
  await p.fill("input[type=password]", PW);
  await Promise.all([p.waitForURL(/my-orders/, { timeout: 20000 }), p.click("button:has-text('로그인')")]);
  await p.waitForLoadState("load"); await sleep(800);
  log("login", email, p.url());
  return p;
}
async function logout(p) {
  await Promise.all([p.waitForURL((u) => u.pathname === "/", { timeout: 15000 }), p.click("nav button:has-text('로그아웃')")]);
  await p.waitForLoadState("load"); await sleep(800);
  log("logout", p.url());
}
// 손님이 /menu에서 담고 /cart에서 주문해요. 받은 주문 번호와 그때 시각을 돌려줘요.
async function order(ctx, lines) {
  const p = await open(ctx, "/menu");
  for (const [name, qty] of lines) {
    const card = p.locator("div.rounded-xl", { has: p.locator(`h2:has-text("${name}")`) }).first();
    for (let i = 0; i < qty; i++) await card.locator("button:has-text('+')").click();
  }
  await p.goto(BASE + "/cart", { waitUntil: "load" });
  const t = Date.now();
  await p.click("button:has-text('주문하기')");
  const msg = await p.locator("p:has-text('주문을 받았어요')").first().innerText({ timeout: 15000 });
  const tDone = Date.now();
  log("order", JSON.stringify(lines), msg, tDone - t + "ms");
  await p.close();
  return { id: parseInt(msg), msg, t, tDone };
}
// 한 화면에서 글자가 나타날 때까지 기다린 시각(새로고침 없이)
async function seen(p, fn, arg, timeout = 15000) {
  await p.waitForFunction(fn, arg, { polling: "raf", timeout });
  return Date.now();
}
const hasText = (s) => document.body.innerText.includes(s);
const rowStatus = ([id, st]) => [...document.querySelectorAll("main li")].some((li) => li.innerText.startsWith(id + "번") && li.innerText.includes(st));
async function makeAdmin(email) {
  const r = await run("node", ["--env-file=.env.local", "scripts/make-admin.mjs", email], { encoding: "utf8" });
  log("make-admin", r.stdout);
  return { out: r.stdout.trim(), err: r.stderr.trim() };
}

const steps = {
  async signups(b) {
    for (const e of ["owner@example.com", "a@example.com"]) {
      const ctx = await b.newContext();
      await signup(ctx, e);
      await ctx.close();
    }
  },

  // 119 끝: 관리자가 완료로 바꿔도 손님 화면은 그대로, 새 주문도 관리자 화면에 안 나와요
  async why119(b) {
    const ca = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    const co = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    await (await login(ca, "a@example.com")).close();
    await (await login(co, "owner@example.com")).close();
    const o1 = await order(ca, [["아메리카노", 2]]);
    const pa = await open(ca, "/my-orders");
    await pa.waitForSelector("main li");
    const po = await open(co, "/admin/orders");
    await po.waitForSelector("main li");
    await shot(pa, "f119-my-before");
    await shot(po, "f119-admin-before");
    const tClick = Date.now();
    await po.click("main li:has-text('" + o1.id + "번') button");
    const tAdmin = await seen(po, rowStatus, [o1.id, "완료"]);
    await shot(po, "f119-admin-after");
    await sleep(10000);
    const still = await pa.locator("main li").first().innerText();
    await shot(pa, "f119-my-after10s");
    await pa.reload({ waitUntil: "load" });
    await pa.waitForSelector("main li");
    const after = await pa.locator("main li").first().innerText();
    await shot(pa, "f119-my-reload");
    // 새 주문: 관리자 화면은 새로고침 전까지 그대로
    const o2 = await order(ca, [["모카", 1]]);
    await sleep(10000);
    const adminRows = await po.locator("main li").allInnerTexts();
    await shot(po, "f119-admin-noneworder");
    await po.reload({ waitUntil: "load" });
    await po.waitForSelector("main li");
    const adminRows2 = await po.locator("main li").allInnerTexts();
    await shot(po, "f119-admin-reload");
    save("why119.json", { o1, o2, adminMs: tAdmin - tClick, still, after, adminRows, adminRows2 });
  },

  // 119에 110의 refetchInterval 5000을 더한 실험: 1분 동안 요청 수, 새 주문이 보이기까지 걸린 시간
  async poll119(b) {
    const ca = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    const co = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    await (await login(ca, "a@example.com")).close();
    await (await login(co, "owner@example.com")).close();
    const po = await open(co, "/admin/orders");
    await po.waitForSelector("main li");
    const reqs = [];
    const t0 = Date.now();
    po.on("request", (r) => { if (r.url().endsWith("/api/orders") && r.method() === "GET") reqs.push(Date.now() - t0); });
    const devStart = fs.statSync(CAP + "dev.log").size;
    await sleep(60000);
    const devEnd = fs.statSync(CAP + "dev.log").size;
    const inMinute = reqs.filter((x) => x <= 60000).length;
    const delays = [];
    for (const [k, wait] of [[0, 1300], [1, 3100], [2, 2200]]) {
      await sleep(wait);
      const o = await order(ca, [["녹차", 1]]);
      const t = await seen(po, (id) => [...document.querySelectorAll("main li")].some((li) => li.innerText.startsWith(id + "번")), o.id, 20000);
      delays.push({ id: o.id, ms: t - o.tDone });
      log("poll delay", o.id, t - o.tDone);
    }
    await shot(po, "f119-poll-admin");
    const fd = fs.openSync(CAP + "dev.log", "r");
    const buf = Buffer.alloc(devEnd - devStart);
    fs.readSync(fd, buf, 0, buf.length, devStart);
    save("poll119.json", { reqs, inMinute, delays });
    save("poll119-dev.txt", buf.toString());
  },

  // 119에서는 GET /api/orders가 누구에게나 열려 있어요
  async get119() {
    const r = await fetch(BASE + "/api/orders");
    save("f119-get-orders.txt", r.status + "\n" + (await r.text()));
  },

  // 120: 관리자 표시 전후, 다시 로그인 전후의 /admin/orders
  async f120(b) {
    const V = { viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" };
    const R = {};
    const co = await b.newContext(V);
    const lo = await login(co, "owner@example.com");
    await lo.close();
    let p = await open(co, "/admin/orders");
    R.before = { status: p.__status, text: (await p.innerText("body")).trim() };
    await shot(p, "f120-admin-403");
    R.makeAdmin = await makeAdmin("owner@example.com");
    await p.reload({ waitUntil: "load" });
    const r2 = await p.goto(BASE + "/admin/orders", { waitUntil: "load" });
    R.again = { status: r2.status(), text: (await p.innerText("body")).trim() };
    await shot(p, "f120-admin-403-again");
    await p.goto(BASE + "/my-orders", { waitUntil: "load" });
    await logout(p);
    await p.close();
    const p2 = await login(co, "owner@example.com");
    const r3 = await p2.goto(BASE + "/admin/orders", { waitUntil: "load" });
    R.relogin = { status: r3.status() };
    await p2.waitForSelector("main h1");
    await shot(p2, "f120-admin-200");
    await p2.close();

    // 손님 a와 관리자 owner의 화면을 나란히 열고 새로고침 없이 바뀌는지 봐요
    const ca = await b.newContext(V);
    await (await login(ca, "a@example.com")).close();
    const pa = await open(ca, "/my-orders");
    await pa.waitForSelector("text=아직 주문이 없어요");
    const po = await open(co, "/admin/orders");
    await sleep(1500);
    await shot(po, "f120-admin-empty");
    const o1 = await order(ca, [["아메리카노", 2]]);
    R.o1 = { ...o1, adminSeenMs: (await seen(po, (id) => [...document.querySelectorAll("main li")].some((li) => li.innerText.startsWith(id + "번")), o1.id)) - o1.tDone };
    await shot(po, "f120-admin-neworder");
    const o2 = await order(ca, [["모카", 1]]);
    R.o2 = { ...o2, adminSeenMs: (await seen(po, (id) => [...document.querySelectorAll("main li")].some((li) => li.innerText.startsWith(id + "번")), o2.id)) - o2.tDone };
    await pa.waitForFunction(() => document.querySelectorAll("main li").length === 2);
    await shot(pa, "f120-my-before");
    await shot(po, "f120-admin-before");
    const tClick = Date.now();
    await po.click("main li:has-text('" + o1.id + "번') button");
    const tA = await seen(po, rowStatus, [o1.id, "완료"]);
    const tC = await seen(pa, rowStatus, [o1.id, "완료"]);
    R.done = { adminMs: tA - tClick, customerMs: tC - tClick };
    await shot(po, "f120-admin-after");
    await shot(pa, "f120-my-after");
    R.myRows = await pa.locator("main li").allInnerTexts();
    R.adminRows = await po.locator("main li").allInnerTexts();

    // 관리자가 아닌 a: /admin은 403, PATCH도 403
    const pa2 = await open(ca, "/admin");
    R.aAdmin = { status: pa2.__status, text: (await pa2.innerText("body")).trim() };
    await shot(pa2, "f120-a-admin-403");
    R.aPatch = await pa.evaluate(async (id) => {
      const r = await fetch(`/api/orders/${id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: "완료" }) });
      return { status: r.status, body: await r.text() };
    }, o2.id);
    const nr = await fetch(BASE + "/api/orders/" + o2.id, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: "완료" }) });
    R.anonPatch = { status: nr.status, body: await nr.text() };
    const g = await fetch(BASE + "/api/orders");
    R.get = { status: g.status, body: await g.text() };
    const ad = await fetch(BASE + "/admin", { redirect: "manual" });
    R.anonAdmin = { status: ad.status, location: ad.headers.get("location") };

    // 메뉴 사진 고르기: public/images 안의 사진만
    const pm = await open(co, "/admin");
    await pm.fill("input[name=name]", "바닐라 라떼");
    await pm.fill("input[name=price]", "5500");
    await pm.selectOption("select[name=image]", "/images/latte.jpg");
    await shot(pm, "f120-admin-image-filled");
    R.options = await pm.locator("select[name=image] option").evaluateAll((os) => os.map((o) => [o.value, o.textContent]));
    await pm.click("button:has-text('메뉴 추가')");
    await pm.waitForSelector("text=메뉴를 추가했어요", { timeout: 15000 });
    R.added = await pm.locator("form p").allInnerTexts();
    await shot(pm, "f120-admin-image-added");
    const mn = await open(co, "/menu");
    await mn.locator("text=바닐라 라떼").scrollIntoViewIfNeeded();
    await shot(mn, "f120-menu", true);
    // 목록에 없는 경로를 보내면 zod가 막아요
    await pm.fill("input[name=name]", "유령 메뉴");
    await pm.fill("input[name=price]", "3000");
    await pm.evaluate(() => { const s = document.querySelector("select[name=image]"); const o = document.createElement("option"); o.value = "/images/ghost.jpg"; o.textContent = "ghost"; s.appendChild(o); s.value = "/images/ghost.jpg"; });
    await pm.click("button:has-text('메뉴 추가')");
    await pm.waitForSelector("text=사진을 골라 주세요", { timeout: 15000 });
    R.bad = await pm.locator("form p").allInnerTexts();
    await shot(pm, "f120-admin-image-bad");
    save("f120.json", R);
  },

  // 구독을 끊는지 세기: 메뉴와 내 주문을 다섯 번 오간 뒤 주문 하나를 바꾸면 알림이 몇 번 오나
  async count(b, name) {
    const ca = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    const p = await login(ca, "a@example.com");
    const msgs = [];
    const t0 = Date.now();
    p.on("console", (m) => { if (m.text().includes("주문 알림")) msgs.push(Date.now() - t0); });
    await p.goto(BASE + "/my-orders", { waitUntil: "load" });
    await p.waitForSelector("main li");
    for (let i = 0; i < 5; i++) {
      await p.click("nav a:has-text('메뉴')");
      await p.waitForURL(/\/menu$/);
      await sleep(700);
      await p.click("nav a:has-text('내 주문')");
      await p.waitForURL(/my-orders/);
      await p.waitForSelector("main li");
      await sleep(700);
    }
    await sleep(1500);
    const before = msgs.length;
    const r = await run("node", ["--env-file=.env.local", "tools120/capture/touch-order.mjs"], { encoding: "utf8" });
    await sleep(3000);
    const after = msgs.length - before;
    await shot(p, "count-" + name);
    save("count-" + name + ".json", { before, after, touch: r.stdout.trim(), msgs });
    log("count", name, before, after);
  },

  // 보안 규칙은 거르개가 아니에요: where 없이 모든 주문을 지켜보면 오류 콜백이 불려요
  async nofilter(b) {
    const ca = await b.newContext({ viewport: { width: 1000, height: 640 }, deviceScaleFactor: 2, locale: "ko-KR" });
    const p = await login(ca, "a@example.com");
    await p.goto(BASE + "/my-orders", { waitUntil: "load" });
    await p.waitForSelector("main p.text-red-700", { timeout: 15000 });
    const t = await p.locator("main p.text-red-700").innerText();
    await shot(p, "nofilter");
    save("nofilter.txt", t);
  },

  // 에뮬레이터 UI의 Authentication 화면(사용자 목록)
  async emuui(b) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2, locale: "ko-KR" });
    const p = await ctx.newPage();
    await p.goto("http://127.0.0.1:4300/auth", { waitUntil: "load" });
    await sleep(1500);
    await shot(p, "emu-auth");
  },
};

const [step, ...args] = process.argv.slice(2);
const b = await chromium.launch();
try {
  await steps[step](b, ...args);
} finally {
  await b.close();
}
