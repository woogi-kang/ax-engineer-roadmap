// 미니 프로젝트 그림을 찍어 projects/이름/img/에 넣어요.
//   node scripts/project-figures/shoot.mjs [그림 이름의 일부 ...]
// 플레이어와 같은 Chromium이 있어야 해요(require('playwright')).
// study-board와 reading-log 화면은 예시 답안을 실제로 켠 주소가 있을 때만 찍어요:
//   STUDY_BOARD_URL=http://localhost:3000 READING_LOG_URL=http://localhost:5173 node scripts/project-figures/shoot.mjs study-board reading-log
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import { diagrams } from "./diagrams.mjs";
import { screens } from "./screens.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const SITE = path.resolve(import.meta.dirname, "../..");
const PROJECTS = path.resolve(SITE, "../projects");
const only = process.argv.slice(2);
const css = ["node_modules/pretendard/dist/web/variable/pretendardvariable.css", "app/tokens.css", "scripts/project-figures/figure.css"].map((f) => `<link rel="stylesheet" href="${pathToFileURL(path.join(SITE, f))}">`).join("");
const mono = [400, 700].map((w) => `@font-face{font-family:D2Coding;font-weight:${w};src:url(${pathToFileURL(path.join(SITE, `app/fonts/d2coding-${w}.woff2`))})}`).join("");
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "figures-"));
const browser = await chromium.launch();
const problems = [];

async function draw(name, { w, h, html }) {
  const file = path.join(TMP, `${name}.html`);
  fs.writeFileSync(file, `<!doctype html><html lang="ko" data-theme="light"><meta charset="utf-8">${css}<style>${mono}</style><body>${html}</body></html>`);
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
  await page.goto(pathToFileURL(file).href);
  await page.evaluate(() => document.fonts.ready);
  // 글자가 상자를 넘치거나 그림 밖으로 나가면 알려요
  const bad = await page.evaluate(() => {
    const box = document.querySelector("#fig").getBoundingClientRect();
    return [...document.querySelectorAll(".n, .t, .l, .card li")].filter((e) => {
      const r = e.getBoundingClientRect();
      return e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1 || r.left < -1 || r.right > box.right + 1 || r.bottom > box.bottom + 1;
    }).map((e) => e.textContent.trim().slice(0, 40));
  });
  if (bad.length) problems.push(`${name}: ${bad.join(" | ")}`);
  const dir = Object.values(fs.readdirSync(PROJECTS)).filter((d) => name.startsWith(`${d}-`)).sort((a, b) => b.length - a.length)[0];
  const out = path.join(PROJECTS, dir, "img", `${name}.png`);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await page.locator("#fig").screenshot({ path: out });
  await page.close();
  console.log("figure", path.relative(PROJECTS, out));
}

const wanted = (name) => !only.length || only.some((o) => name.includes(o));
for (const [name, make] of Object.entries(diagrams)) if (wanted(name)) await draw(name, make());
for (const [name, make] of Object.entries(screens)) {
  if (!wanted(name)) continue;
  const figure = await make({ browser, tmp: TMP, projects: PROJECTS });
  if (figure) await draw(name, figure);
  else console.log("skip  ", name, "(예시 답안을 켠 주소가 없어요)");
}
await browser.close();
fs.rmSync(TMP, { recursive: true, force: true });
if (problems.length) {
  console.error(`글자가 넘친 그림\n  ${problems.join("\n  ")}`);
  process.exit(1);
}
