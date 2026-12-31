// The Locust web page for the deck: tools/out/ui.png. Needs shop_e2e, a shop-api folder that has .env.load, and locust in it.
// Runs the s224 login code (slow) with the locustfile of the lesson. Usage: SHOP_API=~/shop-api node tools/shots.js   (8000 and 8089 must be free)
const { chromium } = require("playwright");
const { spawn, execSync } = require("child_process");
const path = require("path");
const API = process.env.SHOP_API || path.join(process.env.HOME, "shop-api");
const env = { ...process.env, NODE_OPTIONS: "" };
const kids = [];
const start = (cmd) => kids.push(spawn("bash", ["-c", cmd], { cwd: API, stdio: "ignore", detached: true, env }));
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

(async () => {
  try {
    execSync("uv run --env-file .env.load e2e_reset.py", { cwd: API, env });
    start("exec uv run --env-file .env.load fastapi run --host 127.0.0.1");
    start("exec uv run locust --web-host 127.0.0.1");
    await up("http://127.0.0.1:8000/health");
    await up("http://127.0.0.1:8089/");
    const b = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined, args: ["--no-sandbox"] });
    const p = await b.newPage({ viewport: { width: 1700, height: 900 }, deviceScaleFactor: 1.5, colorScheme: "light" });
    await p.goto("http://127.0.0.1:8089/");
    await p.fill('input[name="userCount"]', "50");
    await p.fill('input[name="spawnRate"]', "50");
    await p.getByRole("button", { name: /start/i }).click();
    await p.waitForTimeout(3000);
    await p.getByRole("tab", { name: /charts/i }).click();
    await p.waitForTimeout(32000);
    await p.screenshot({ path: path.join(__dirname, "out", "ui.png"), fullPage: true });
    await b.close();
  } finally {
    for (const k of kids) {
      try {
        process.kill(-k.pid, "SIGINT");
      } catch {}
    }
  }
})();
