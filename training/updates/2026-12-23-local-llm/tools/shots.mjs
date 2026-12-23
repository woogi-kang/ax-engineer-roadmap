// 릴리스 노트에 넣을 그림을 실제 사이트로 찍어요.
// 사용법 (training/site에서, npm run build 뒤): node ../updates/2026-12-23-local-llm/tools/shots.mjs
// 1) 강의 목록 2) 직접 해 보기 3) 미니 프로젝트 첫 화면
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import path from "node:path";

const site = process.cwd();
const { chromium } = createRequire(path.join(site, "package.json"))("playwright");
const root = path.join(site, "out");
const out = path.resolve(import.meta.dirname, "../img");
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };

const server = createServer(async (req, res) => {
  let file = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
  try {
    if ((await stat(file)).isDirectory()) file = path.join(file, "index.html");
    res.setHeader("content-type", types[path.extname(file)] ?? "application/octet-stream");
    res.end(await readFile(file));
  } catch {
    res.statusCode = 404;
    res.end();
  }
}).listen(0, "127.0.0.1");
await new Promise((ok) => server.once("listening", ok));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 1.5, colorScheme: "light", reducedMotion: "reduce" });
const open = async (url) => {
  await page.goto(base + url);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);
};
const top = (el, gap) => el.evaluate((e, g) => scrollTo(0, e.getBoundingClientRect().top + scrollY - g), gap);

await open("/lectures/");
await top(page.getByRole("heading", { name: "로컬 LLM 시작하기" }).first(), 120);
await page.waitForTimeout(400);
await page.screenshot({ path: path.join(out, "01-subject.png") });

await open("/chapters/186-compare-models/");
const tab = page.getByRole("tab", { name: "직접 해 보기" });
await tab.click();
await top(tab, 90);
await page.waitForTimeout(600);
await page.screenshot({ path: path.join(out, "02-compare.png") });

await open("/lectures/projects/offline-inbox/");
await page.waitForTimeout(400);
await page.screenshot({ path: path.join(out, "03-project.png") });

await browser.close();
server.close();
console.log("그림 3장 ->", out);
