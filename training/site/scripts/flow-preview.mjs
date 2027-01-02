// 흐름도를 사이트와 같은 모양으로 한 화면에 모아 봐요. dev에 넣기 전에 넓은 화면, 좁은 화면, 어두운 화면을 보는 용도예요.
// 색, 글꼴, 칸 폭은 app과 components의 CSS와 MermaidRenderer.tsx에서 그대로 읽어요. GitHub가 그린 그림은 글꼴과 폭이 달라 확인이 안 돼요.
// 쓰는 법: node scripts/flow-preview.mjs [문서 ...] → design-review/flow-preview.html (커밋하지 않아요)
//   주소 뒤에 ?w=350(칸 폭), t=dark(어두운 화면), a=0&b=12(몇 번째부터 몇 번째까지), c=2(몇 줄로 나란히)를 붙여요. 맨 아래에 넘치거나 못 그린 도해가 적혀요.
import fs from "node:fs";
import path from "node:path";

const SITE = path.resolve(import.meta.dirname, "..");
const TRAINING = path.resolve(SITE, "..");
const ROOT = path.resolve(TRAINING, "..");
const read = (file) => fs.readFileSync(file, "utf8");
const dirs = (at) => fs.readdirSync(at, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => path.join(at, d.name, "README.md"));
const mds = (at) => fs.readdirSync(at).filter((f) => f.endsWith(".md")).map((f) => path.join(at, f));

const args = process.argv.slice(2).map((f) => path.resolve(f));
const files = args.length ? args : [
  ...dirs(TRAINING).filter((f) => /^\d+-/.test(path.basename(path.dirname(f)))),
  ...dirs(path.join(TRAINING, "extras")), ...dirs(path.join(TRAINING, "projects")), ...dirs(path.join(TRAINING, "cases")),
  ...mds(path.join(SITE, "content/ax")),
  ...["technical-foundations", "roadmap", "tracks", "learning-paths", "research"].flatMap((d) => mds(path.join(ROOT, d))),
  ...["start-here", "delivery-lifecycle", "projects", "organization-maturity"].map((d) => path.join(ROOT, d, "README.md")),
].filter((f) => fs.existsSync(f));
const items = files.sort((a, b) => a.localeCompare(b, "en", { numeric: true })).flatMap((f) =>
  [...read(f).matchAll(/^```mermaid\n([\s\S]*?)^```/gm)].map((m) => [path.relative(ROOT, f).replace(/^training\/|\/README\.md$/g, ""), m[1].trim()]));

const tsx = read(path.join(SITE, "components/MermaidRenderer.tsx"));
const theme = /function themeVariables\(\) \{[\s\S]*?\n\}\n/.exec(tsx)?.[0].replace("(name: string)", "(name)");
const init = /mermaid\.initialize\(\{[\s\S]*?\n {6}\}\);/.exec(tsx)?.[0];
const stand = /function upright\(source: string\) \{[\s\S]*?\n\}\n/.exec(tsx)?.[0].replace("(source: string)", "(source)");
if (!theme || !init || !stand) throw new Error("flow-preview: MermaidRenderer.tsx에서 설정을 찾지 못했어요.");
const lock = JSON.parse(read(path.join(SITE, "package-lock.json"))).packages;
const version = (name) => lock[`node_modules/${name}`].version;
const css = ["app/tokens.css", "app/globals.css", "components/lesson.css", "components/chapter-reading.css", "components/lesson/lesson-body.css", "components/reading-frame.css", "components/mermaid.css"];

const html = `<!doctype html><html lang="ko" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>흐름도 모아 보기</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@${version("pretendard")}/dist/web/variable/pretendardvariable-dynamic-subset.css">
${css.map((f) => `<link rel="stylesheet" href="../${f}">`).join("\n")}
<style>.pv{margin:26px 0 0!important;font-size:14px!important;color:var(--mute)!important}.main{padding:12px 0!important;margin:0 12px!important;max-width:none!important}#msg{margin:20px;font-size:13px;overflow-wrap:anywhere}</style></head><body>
<main class="main" id="main"><div class="chapter-reading"><div id="panel-lesson" role="tabpanel"><article class="lesson lesson-body"><div class="prose" id="all"></div></article></div></div></main><p id="msg">그리는 중</p>
<script type="module">
const items = ${JSON.stringify(items).replaceAll("</", "<\\/")};
const q = new URLSearchParams(location.search), num = (k, d) => Number(q.get(k) ?? d);
document.documentElement.dataset.theme = q.get("t") === "dark" ? "dark" : "light";
const cols = num("c", 1), w = num("w", 882);
document.getElementById("main").style.width = w * cols + 40 * (cols - 1) + "px";
const { default: mermaid } = await import("https://cdn.jsdelivr.net/npm/mermaid@${version("mermaid")}/dist/mermaid.esm.min.mjs");
${theme}${stand}
const wide = (d) => Number(/viewBox="[-\\d.]+ [-\\d.]+ ([\\d.]+)/.exec(d)?.[1] ?? 0);
const all = document.getElementById("all"), figures = [];
all.style.columns = cols; all.style.columnGap = "40px";
items.slice(num("a", 0), num("b", items.length)).forEach(([name, source], i) => {
  const box = document.createElement("section"), h = document.createElement("h3"), f = document.createElement("figure");
  h.className = "pv"; h.textContent = num("a", 0) + i + " " + name; f.className = "ax-mermaid"; f.dataset.mermaid = source;
  box.style.breakInside = "avoid"; box.append(h, f); all.append(box); figures.push([h.textContent, f]);
});
await document.fonts.load("15px 'Pretendard Variable'", "가나다 abc"); await document.fonts.ready;
${init}
const bad = [], sizes = [];
for (const [i, [name, f]] of figures.entries()) {
  try {
    let { svg } = await mermaid.render("flow-" + i, f.dataset.mermaid);
    const room = f.clientWidth - 28, up = upright(f.dataset.mermaid);
    if (wide(svg) * 0.75 > room && up !== f.dataset.mermaid) {
      const stood = await mermaid.render("flow-" + i + "-v", up);
      if (wide(stood.svg) < wide(svg)) svg = stood.svg;
    }
    f.innerHTML = svg; f.dataset.rendered = "true";
    const s = f.querySelector("svg"); s.style.setProperty("--natural", Math.round(s.viewBox.baseVal.width) + "px");
  } catch (e) { f.dataset.failed = "true"; bad.push(name + " 못 그림 " + e.message); }
}
await new Promise((r) => setTimeout(r, 300));
for (const [name, f] of figures) {
  const s = f.querySelector("svg"); if (!s || !f.dataset.rendered) continue;
  const box = s.getBoundingClientRect(), scale = box.width / s.viewBox.baseVal.width, why = [];
  const over = [];
  for (const label of s.querySelectorAll("foreignObject")) {
    const r = document.createRange(); r.selectNodeContents(label);
    const t = r.getBoundingClientRect(), b = label.getBoundingClientRect();
    if (label.textContent.trim() && (t.width > b.width + 2 || t.height > b.height + 3)) over.push(label.textContent.trim().slice(0, 30));
  }
  if (over.length) why.push("글자 넘침 " + over.join(", "));
  if (f.scrollWidth > f.clientWidth + 1) why.push("칸보다 넓음 " + f.scrollWidth + "/" + f.clientWidth);
  else if (scale < 0.85) why.push("글자 " + Math.round(scale * 100) + "%");
  sizes.push(Math.round(s.viewBox.baseVal.width));
  if (why.length) bad.push(name + " " + why.join(", "));
}
document.getElementById("msg").textContent = "끝 " + figures.length + "개, 볼 것 " + bad.length + "개 | " + bad.join(" | ") + (q.has("sizes") ? " | 폭 " + sizes.join(",") : "");
</script></body></html>
`;
const out = path.join(SITE, "design-review/flow-preview.html");
fs.writeFileSync(out, html);
console.log(`flow-preview: 도해 ${items.length}개 → ${path.relative(process.cwd(), out)}`);
