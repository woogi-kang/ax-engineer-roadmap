// Screens for the deck: tools/out/*.png. Run after tools/demo.py, which leaves my-shop (start, end) and the failed runs' reports in WORK.
// Usage: SHOP_API=~/shop-api node tools/shots.js   (NODE_PATH has playwright; 8000 and 5181~5183 must be free; shop_e2e exists)
const { chromium } = require("playwright");
const { spawn, execSync } = require("child_process");
const fs = require("fs"),
  path = require("path");
const WORK = process.env.WORK || "/tmp/fullstack",
  OUT = path.join(__dirname, "out");
const API = process.env.SHOP_API || path.join(process.env.HOME, "shop-api");
process.loadEnvFile(path.join(API, ".env"));
const env = {
  ...process.env,
  NODE_OPTIONS: "",
  DSN: process.env.DSN.replace("shop_demo", "shop_e2e"),
  REDIS_URL: "redis://localhost:6379/2",
};
const kids = [];
const start = (cmd, args, cwd) => {
  const k = spawn(cmd, args, { cwd, stdio: "ignore", detached: true, env });
  kids.push(k);
};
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
const reset = () => execSync("uv run e2e_reset.py", { cwd: API, env });
const FONT = {
  content: "body{font-family:'Noto Sans KR',sans-serif!important}",
};

(async () => {
  try {
    reset();
    start("uv", ["run", "fastapi", "run"], API);
    start("npx", ["vite", "--port", "5181"], path.join(WORK, "start"));
    start("npx", ["vite", "--port", "5182"], path.join(WORK, "end"));
    start(
      "python3",
      ["-m", "http.server", "5183"],
      path.join(WORK, "report-header"),
    );
    for (const p of [8000, 5181, 5182, 5183]) await up(`http://localhost:${p}`);
    const b = await chromium.launch();
    const open = async (url, w = 760, h = 900) => {
      const p = await b.newPage({
        viewport: { width: w, height: h },
        deviceScaleFactor: 2,
      });
      await p.goto(url);
      await p.addStyleTag(FONT);
      await p.waitForTimeout(400);
      return p;
    };
    const shot = (p, n) => p.screenshot({ path: path.join(OUT, n + ".png") });
    const card = (p, name) =>
      p
        .locator("div.rounded-2xl")
        .filter({ has: p.getByRole("heading", { name }) })
        .last();
    const login = async (p) => {
      await p.getByLabel("이름").fill("haneul");
      await p.getByLabel("비밀번호").fill("shop-pass-1");
      await p.getByRole("button", { name: "로그인" }).click();
      await p.getByText("어서 오세요").waitFor();
    };
    // as FastAPI 9강 left it: the order is refused, and the 문구 button leaves nothing
    const old = await open("http://localhost:5181");
    await card(old, "스프링노트").getByRole("button").click();
    await old.getByText("Not authenticated").waitFor();
    await card(old, "스프링노트").screenshot({
      path: path.join(OUT, "refused.png"),
    });
    await old.getByRole("button", { name: "문구" }).click();
    await old.getByText("찾는 상품이 없어요").waitFor();
    await old.evaluate(() => scrollTo(0, 0));
    await old.setViewportSize({ width: 760, height: 620 });
    await shot(old, "note");
    // today: log in, order, see it in the packing
    const packing = await open("http://localhost:8000/packing", 760, 420);
    await packing.getByPlaceholder("비밀번호").fill("shop-pass-1");
    await packing.getByRole("button", { name: "로그인" }).click();
    await packing.getByText("새 주문을 기다려요").waitFor();
    const p = await open("http://localhost:5182");
    await p.setViewportSize({ width: 760, height: 700 });
    await shot(p, "login");
    await login(p);
    await card(p, "필통").getByRole("button").click();
    await p.getByText("1번 주문을 받았어요").waitFor();
    await card(p, "필통").screenshot({ path: path.join(OUT, "ordered.png") });
    await packing.getByText("1번 주문 · 상품 3번 1개").waitFor();
    await shot(packing, "packing");
    await packing.getByRole("button", { name: "완료" }).click();
    await packing.getByText("1번 주문").waitFor({ state: "detached" });
    await shot(packing, "packing_done");
    // sold out while the customer is looking
    const form = new URLSearchParams({
      username: "boss",
      password: "shop-pass-1",
    });
    const { access_token } = await (
      await fetch("http://localhost:8000/token", { method: "POST", body: form })
    ).json();
    await fetch("http://localhost:8000/products/1", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${access_token}`,
      },
      body: JSON.stringify({ name: "스프링노트", price: 4500, soldOut: true }),
    });
    await card(p, "스프링노트").getByRole("button").click();
    await p.getByText("스프링노트 상품은 품절이에요").waitFor();
    await card(p, "스프링노트").screenshot({
      path: path.join(OUT, "soldout.png"),
    });
    // the trace of the run whose order had no token: the Network tab
    const data = path.join(WORK, "report-header", "data");
    const zips = fs
      .readdirSync(data)
      .filter((f) => f.endsWith(".zip"))
      .map((f) => [fs.statSync(path.join(data, f)).size, f])
      .sort((a, c) => c[0] - a[0]);
    const t = await b.newPage({
      viewport: { width: 1500, height: 860 },
      deviceScaleFactor: 2,
    });
    for (const [, zip] of zips) {
      await t.goto(
        `http://localhost:5183/trace/index.html?trace=http://localhost:5183/data/${zip}`,
      );
      await t.getByRole("tab", { name: /Network/ }).waitFor();
      await t.waitForTimeout(1500);
      if (await t.getByText("필통").count()) break;
    }
    await t.getByRole("tab", { name: /Network/ }).click();
    await t.getByText("Fetch", { exact: true }).click();
    await t.waitForTimeout(800);
    await shot(t, "trace");
    await b.close();
    reset();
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
