// 디자인 시스템(DESIGN.md) 규칙에서 벗어난 CSS 값을 찾아요.
// 기본은 보고만 하고, --strict를 붙이면 하나라도 있을 때 실패해요.
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const strict = process.argv.includes("--strict");
// 도식(visuals)과 실습 화면(ax/projects, ax/lab)의 그림 모듈은 규칙에서 빼요.
const skip = [/^components\/visuals\//, /^app\/tokens\.css$/, /\.module\.css$/];

function walk(dir, out = []) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (name === "node_modules" || name.startsWith(".")) continue;
    if (statSync(p).isDirectory()) walk(p, out);
    else if (p.endsWith(".css")) out.push(p);
  }
  return out;
}

const rules = [
  ["글자 크기", /font-size:\s*(\d+(?:\.\d+)?px)/g],
  ["모서리", /border-radius:\s*(\d+(?:\.\d+)?px)/g],
  ["최대 폭", /max-width:\s*(\d{3,}px)/g],
  ["색 값", /(?<![\w-])(#[0-9a-fA-F]{3,8})\b/g],
  ["그림자", /box-shadow:\s*(?!none)([^;]+)/g],
  ["그라데이션", /(linear-gradient|radial-gradient)\(/g],
];

const files = [...walk(join(root, "app")), ...walk(join(root, "components"))]
  .map((p) => relative(root, p))
  .filter((p) => !skip.some((r) => r.test(p)));

const total = Object.fromEntries(rules.map(([n]) => [n, 0]));
const rows = [];
for (const f of files) {
  const src = readFileSync(join(root, f), "utf8").replace(/\/\*[\s\S]*?\*\//g, "").replace(/@media[^{]*\{/g, "@media{");
  const hit = {};
  for (const [n, re] of rules) {
    const m = [...src.matchAll(re)].length;
    if (m) { hit[n] = m; total[n] += m; }
  }
  if (Object.keys(hit).length) rows.push([f, hit]);
}

rows.sort((a, b) => Object.values(b[1]).reduce((x, y) => x + y) - Object.values(a[1]).reduce((x, y) => x + y));
for (const [f, hit] of rows) console.log(`${f}  ${Object.entries(hit).map(([n, c]) => `${n} ${c}`).join(", ")}`);
console.log("\n합계  " + Object.entries(total).map(([n, c]) => `${n} ${c}`).join(", "));

const sum = Object.values(total).reduce((x, y) => x + y, 0);
if (strict && sum) { console.error(`\n토큰 밖 값 ${sum}개`); process.exit(1); }
