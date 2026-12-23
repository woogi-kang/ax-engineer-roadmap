// 브라우저에서만 보이는 것(document.cookie, 다른 사이트에서 온 폼)을 크로미엄으로 실제로 눌러 tools/out/browser.json에 남겨요.
//   node tools/browser.mjs 작업폴더   (tools/demo.mjs가 끝난 작업 폴더. 끝 모양의 파일과 .env가 있어야 해요)
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import path from "node:path";

const { chromium } = createRequire(path.join(import.meta.dirname, "../../site/package.json"))("playwright");
const DIR = path.resolve(process.argv[2]);
const URL_ = "http://localhost:4100";
const auth = path.join(DIR, "auth.mjs");
const FINAL = readFileSync(auth, "utf8");
const SERVER = readFileSync(path.join(DIR, "server.mjs"), "utf8");
const hide = (t) => (t ?? "").replace(/\d{10}\.[\w-]{43}/, "만료.서명");
let server = null;
let got = [];

// 배우는 서버에 주문 넣기 하나를 더하고, 쿠키가 실려 왔는지 서버가 직접 적게 해요
writeFileSync(path.join(DIR, "server-log.mjs"), SERVER
  .replace("const route = `${req.method} ${path}`;", "const route = `${req.method} ${path}`;\n  console.log(route + ' cookie=' + (req.headers.cookie ?? '없음'));")
  .replace('  if (route === "GET /my-orders") {', `  if (route === "POST /orders") {
    const form = new URLSearchParams(await text(req));
    const order = { id: orders.length + 1, userId: user, menu: form.get("menu"), price: 5500 };
    orders.push(order);
    return send(res, 201, order);
  }

  if (route === "GET /my-orders") {`));

async function up(attrs) {
  if (server) server.kill(), await new Promise((r) => server.once("exit", r));
  writeFileSync(auth, FINAL.replace("Path=/; Max-Age=${LIFE}; HttpOnly; SameSite=Lax", attrs));
  server = spawn(process.execPath, ["--env-file=.env", "server-log.mjs"], { cwd: DIR, stdio: ["ignore", "pipe", "inherit"] });
  server.stdout.on("data", (d) => got.push(...String(d).trim().split("\n")));
  await new Promise((r) => server.stdout.once("data", r));
}

// 다른 사이트 노릇을 하는 페이지. 127.0.0.1과 localhost는 서로 다른 사이트예요
const other = createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
  res.end(`<meta charset="utf-8"><form method="post" action="${URL_}/orders"><input type="hidden" name="menu" value="모카"><button>경품 받기</button></form><a href="${URL_}/my-orders">링크</a>`);
}).listen(4101, "127.0.0.1");

const browser = await chromium.launch();
const out = { chromium: browser.version(), node: process.version };
try {
  for (const [name, attrs] of Object.entries({ plain: "Path=/", http: "Path=/; HttpOnly", lax: "Path=/; HttpOnly; SameSite=Lax", none: "Path=/; HttpOnly; SameSite=None; Secure", strict: "Path=/; HttpOnly; SameSite=Strict" })) {
    await up(attrs);
    const page = await (await browser.newContext()).newPage();
    await page.goto(URL_);
    await page.fill("[name=user]", "a");
    await page.fill("[name=password]", "pw-a");
    await page.click("text=로그인");
    await page.waitForURL("**/my-orders");
    const r = { attrs, screen: (await page.innerText("body")).trim(), documentCookie: hide(await page.evaluate(() => document.cookie)) };
    const c = (await page.context().cookies())[0];
    r.jar = c && { httpOnly: c.httpOnly, secure: c.secure, sameSite: c.sameSite };
    await page.goto("http://127.0.0.1:4101/");
    got = [];
    await page.click("text=링크");
    await page.waitForLoadState();
    r.link = hide(got.find((t) => t.startsWith("GET /my-orders")));
    await page.goto("http://127.0.0.1:4101/");
    got = [];
    await page.click("text=경품 받기");
    await page.waitForLoadState();
    r.post = hide(got.find((t) => t.startsWith("POST /orders")));
    r.answer = (await page.innerText("body")).trim();
    out[name] = r;
    await page.context().close();
  }
} finally {
  await browser.close();
  other.close();
  server.kill();
  writeFileSync(auth, FINAL);
}
writeFileSync(path.join(import.meta.dirname, "out", "browser.json"), JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
