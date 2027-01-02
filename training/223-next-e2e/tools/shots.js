// Screens for the deck: tools/out/*.png. Run after tools/demo.py, which leaves the built scenes in WORK (/tmp/e2e-scenes).
// Usage: node tools/shots.js   (NODE_PATH has playwright; the python notice server is started here when 8000 is free)
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs"),
  path = require("path");
const WORK = process.env.WORK || "/tmp/e2e-scenes",
  OUT = path.join(__dirname, "out");
const CAFE = process.env.CAFE || path.join(process.env.HOME, "cafe-server");
const kids = [];
const up = async (url) => {
  for (let i = 0; i < 80; i++) {
    try {
      await fetch(url);
      return;
    } catch {
      await new Promise((r) => setTimeout(r, 250));
    }
  }
  throw new Error("no answer " + url);
};
const start = (cmd, args, cwd, env = {}) => {
  const k = spawn(cmd, args, {
    cwd,
    stdio: "ignore",
    detached: true,
    env: { ...process.env, NODE_OPTIONS: "", ...env },
  });
  kids.push(k);
};
const FONT = {
  content: "body,nav{font-family:'Noto Sans KR',sans-serif!important}",
};
(async () => {
  try {
    start("python3", ["-m", "http.server", "8000"], CAFE);
    for (const [name, port] of [
      ["bug_items", 3121],
      ["all", 3122],
    ]) {
      const app = path.join(WORK, name, "next-cafe");
      fs.writeFileSync(path.join(app, "data/orders.e2e.json"), "[]");
      start("npx", ["next", "start", "-p", String(port)], app, {
        ORDERS_FILE: "orders.e2e.json",
      });
    }
    // the notice server is off for this copy: its .env.local points at a port where nothing listens
    const off = path.join(WORK, "no_notice", "next-cafe");
    fs.writeFileSync(path.join(off, "data/orders.e2e.json"), "[]");
    start("npx", ["next", "start", "-p", "3124"], off, {
      ORDERS_FILE: "orders.e2e.json",
      MENU_API_URL: "http://localhost:8999",
    });
    await up("http://localhost:3124");
    await up("http://localhost:3121");
    await up("http://localhost:3122");
    const b = await chromium.launch();
    const open = async (url, w = 900, h = 640) => {
      const p = await b.newPage({
        viewport: { width: w, height: h },
        deviceScaleFactor: 2,
      });
      await p.goto(url);
      await p.addStyleTag(FONT);
      return p;
    };
    const shot = (p, n) => p.screenshot({ path: path.join(OUT, n + ".png") });
    const order = async (port, tag) => {
      const p = await open(
        `http://localhost:${port}/menu?q=아메리카노`,
        900,
        820,
      );
      const plus = p.getByRole("button", { name: "+" });
      await plus.click();
      await plus.click();
      if (tag === "good") {
        await p.evaluate(() => scrollTo(0, 0));
        await shot(p, "menu");
      }
      await p.setViewportSize({ width: 900, height: 640 });
      await p.getByRole("link", { name: "장바구니 2잔" }).click();
      await p.getByText("합계 9000원").waitFor();
      await p.getByPlaceholder("주문하는 분 이름").fill("하늘");
      await p.waitForTimeout(300);
      if (tag === "good") await shot(p, "cart");
      await p.getByRole("button", { name: "주문하기" }).click();
      await p.waitForTimeout(1200);
      await shot(p, "ordered_" + tag);
      return p;
    };
    const latte = await open("http://localhost:3122/menu?q=라떼", 700, 900);
    await latte.getByText("오늘은 품절이에요").waitFor();
    await latte.waitForTimeout(800);
    await shot(latte, "soldout");
    const down = await open("http://localhost:3124/menu");
    await down.getByText("메뉴를 불러오지 못했어요").waitFor();
    await shot(down, "notice_off");
    await order(3121, "bad");
    const sky = await order(3122, "good");
    await sky.getByRole("link", { name: "주문 현황 보기" }).click();
    await sky.getByText("준비 중").waitFor();
    await shot(sky, "orders");
    // the fourth test: an order by API, then two browsers
    fs.writeFileSync(
      path.join(WORK, "all", "next-cafe", "data/orders.e2e.json"),
      "[]",
    );
    await fetch("http://localhost:3122/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        customer: "바다",
        items: [{ menuId: 3, qty: 1 }],
      }),
    });
    const guest = await open("http://localhost:3122/orders");
    await guest.getByText("준비 중").waitFor();
    await shot(guest, "guest_before");
    const owner = await open("http://localhost:3122/admin/orders");
    await owner.getByRole("button", { name: "완료로 바꾸기" }).waitFor();
    await shot(owner, "owner");
    await owner.getByRole("button", { name: "완료로 바꾸기" }).click();
    await guest.getByText("완료", { exact: true }).waitFor();
    await shot(guest, "guest_after");
    // the HTML report carries the trace viewer: serve the report folder and open the failed test's trace in it
    const rep = path.join(WORK, "bug_items/next-cafe/playwright-report");
    start("python3", ["-m", "http.server", "3123"], rep);
    await up("http://localhost:3123");
    const zip = fs
      .readdirSync(path.join(rep, "data"))
      .find((f) => f.endsWith(".zip"));
    const t = await b.newPage({
      viewport: { width: 1500, height: 860 },
      deviceScaleFactor: 2,
    });
    await t.goto(
      `http://localhost:3123/trace/index.html?trace=http://localhost:3123/data/${zip}`,
    );
    await t.getByText("주문하기").first().waitFor();
    await t.waitForTimeout(1500);
    await shot(t, "trace");
    await b.close();
  } finally {
    for (const k of kids)
      try {
        process.kill(-k.pid);
      } catch {}
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
