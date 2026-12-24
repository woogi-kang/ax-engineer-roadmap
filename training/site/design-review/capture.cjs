// 디자인 평가용 캡처: 화면 종류마다 하나씩 1440·390 폭으로 찍고, 눈으로 세기 어려운 값을 metrics.json에 적어요.
// 먼저 npm run build. 그다음 node design-review/capture.cjs <저장 폴더> [주소 일부]
// 긴 화면은 앞 3판만 찍어요(파일 이름 끝 -1, -2, -3). THEME=dark 를 주면 어두운 화면으로 찍어요.
const { chromium } = require("playwright");
const http = require("node:http"), fs = require("node:fs"), path = require("node:path");
const OUT = path.resolve(__dirname, "..", "out");
const DIR = path.resolve(process.argv[2] || "design-review/shots"), only = process.argv[3], dark = process.env.THEME === "dark";
const first = (d, n = 0) => fs.readdirSync(path.join(OUT, d), { withFileTypes: true }).filter((x) => x.isDirectory() && fs.existsSync(path.join(OUT, d, x.name, "index.html"))).map((x) => `/${d}/${x.name}/`).sort()[n];
const pages = ["/", "/start/", "/roadmap/", first("roadmap", 3), "/lectures/", "/lectures/projects/", first("lectures/projects"), "/chapters/12-python-variables/", first("extras"),
  "/ax/", first("ax", 3), first("ax/projects"), "/ax/lab/", "/ax/sim/", "/ax/sim/ai-call/", "/ax/sim/gauge/", "/ax/workbench/",
  "/cases/", "/library/", first("library/cases"), "/library/public/", first("library/public"), "/library/failures/", first("library/failures"),
  "/library/templates/", first("library/templates"), "/library/jobs/", "/glossary/", "/legal/", "/tips/", first("tips/harness"), "/updates/", first("updates", 1)]
  .map((p) => (fs.existsSync(path.join(OUT, p)) ? p : first(p.split("/")[1], 11))).filter((p) => p && (!only || p.includes(only)));
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".wasm": "application/wasm" };
// out/ 안의 파일만 내보내요. ../가 든 주소는 404로 막아요.
const server = http.createServer((q, s) => {
  const miss = () => { s.writeHead(404); s.end(); };
  let name;
  try { name = decodeURIComponent(q.url.split("?")[0]); } catch { return miss(); }
  const file = path.resolve(OUT, `.${name.endsWith("/") ? `${name}index.html` : name}`);
  if (!file.startsWith(OUT + path.sep)) return miss();
  fs.readFile(file, (err, body) => {
    if (err) return miss();
    s.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" });
    s.end(body);
  });
});
const measure = () => {
  const main = document.querySelector("main") || document.body, seen = [...main.querySelectorAll("*")].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
  const own = (e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()), cs = new Map(seen.map((e) => [e, getComputedStyle(e)])), px = (v) => parseFloat(v) || 0;
  const text = main.innerText, sizes = {};
  for (const e of seen) if (own(e)) { const k = cs.get(e).fontSize; sizes[k] = (sizes[k] || 0) + 1; }
  const boxed = seen.filter((e) => { const c = cs.get(e), r = e.getBoundingClientRect(); return r.width > 120 && r.height > 60 && px(c.borderTopLeftRadius) >= 8 && px(c.borderTopWidth) + px(c.borderLeftWidth) > 1; });
  return { height: document.documentElement.scrollHeight, overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth, chars: text.replace(/\s+/g, "").length, fontSizes: Object.keys(sizes).length, tinyText: Object.entries(sizes).filter(([k]) => px(k) < 12).reduce((a, [, n]) => a + n, 0),
    roundedBoxes: boxed.length, nestedBoxes: boxed.filter((e) => boxed.some((p) => p !== e && p.contains(e))).length, pills: seen.filter((e) => own(e) && px(cs.get(e).borderTopLeftRadius) >= 99).length, svgIcons: main.querySelectorAll("svg.lucide").length, gradients: seen.filter((e) => cs.get(e).backgroundImage.includes("gradient")).length, shadows: seen.filter((e) => cs.get(e).boxShadow !== "none").length, uppercase: (text.match(/\b[A-Z][A-Z ]{5,}\b/g) || []).slice(0, 6),
    smallTargets: innerWidth < 500 ? seen.filter((e) => e.matches("button,select,input:not([type=hidden]),nav a,.btn") && e.getBoundingClientRect().height < 32).length : undefined };
};
(async () => {
  fs.mkdirSync(DIR, { recursive: true }); await new Promise((r) => server.listen(0, "127.0.0.1", r)); const base = `http://127.0.0.1:${server.address().port}`, b = await chromium.launch(), metrics = {}, errors = [];
  const jobs = pages.flatMap((p) => [[p, 1440], [p, 390]]);
  await Promise.all(Array.from({ length: 4 }, async () => { for (let j; (j = jobs.shift());) { const [p, w] = j, h = w > 500 ? 1000 : 844, name = p.replace(/^\/|\/$/g, "").replaceAll("/", "_") || "home";
    const ctx = await b.newContext({ viewport: { width: w, height: h }, reducedMotion: "reduce" }); if (dark) await ctx.addInitScript(() => localStorage.setItem("theme", "dark"));
    const pg = await ctx.newPage(); await pg.route((u) => u.hostname !== "127.0.0.1", (r) => r.abort()); pg.on("pageerror", (e) => errors.push(`${p} ${w}: ${e.message}`));
    await pg.goto(base + p, { waitUntil: "load" }); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(350);
    const m = await pg.evaluate(measure); (metrics[p] ??= {})[w] = m; const step = w > 500 ? 1600 : 1700;
    for (let i = 0; i < 3 && i * step < m.height; i++) await pg.screenshot({ path: path.join(DIR, `${name}-${w}${dark ? "-dark" : ""}-${i + 1}.png`), fullPage: true, clip: { x: 0, y: i * step, width: w, height: Math.min(step, m.height - i * step) } });
    await ctx.close(); } }));
  fs.writeFileSync(path.join(DIR, "metrics.json"), JSON.stringify(metrics, null, 1)); await b.close(); server.close();
  console.log(`화면 ${pages.length}개, 오류 ${errors.length}건`); errors.slice(0, 10).forEach((e) => console.log("  " + e));
  for (const [p, m] of Object.entries(metrics)) { const d = m[1440], s = m[390]; console.log(p.slice(0, 44).padEnd(45), `h${d.height}/${s.height} 글${d.chars} 상자${d.roundedBoxes}(겹${d.nestedBoxes}) 알약${d.pills} 아이콘${d.svgIcons} 그라${d.gradients} 그림자${d.shadows} 크기${d.fontSizes} 작은글${d.tinyText} 넘침${d.overflowX}/${s.overflowX} 작은버튼${s.smallTargets} ${d.uppercase.join("|")}`); }
})();
