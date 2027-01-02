// 모든 화면을 훑어 320px 넘침, 잘린 코드, 겹친 ID, 대비, 누르는 크기를 봐요
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const axe = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const OUT = path.resolve("out"), pages = [];
(function walk(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); if (f.isDirectory()) { if (!/^(decks|img|_next|projects)$/.test(f.name) || d !== OUT && f.name === "projects") walk(p); } else if (f.name === "index.html") pages.push("/" + path.relative(OUT, d) + (d === OUT ? "" : "/")); } })(OUT);
const mode = process.argv[2];
const cfg = { w320: [320, "light"], w390: [390, "light"], pc: [1440, "light"], dark: [1440, "dark"], mdark: [390, "dark"] }[mode];
(async () => {
  const b = await chromium.launch(); const out = []; const q = pages.slice().sort();
  const ctx = await b.newContext({ viewport: { width: cfg[0], height: 900 }, deviceScaleFactor: 1, bypassCSP: true });
  await ctx.addInitScript((t) => { try { localStorage.setItem("theme", t); sessionStorage.setItem("slides-fs-tip", "1"); } catch {} }, cfg[1]);
  await ctx.route(/\/decks\/.*-slides\.html/, (r) => r.fulfill({ body: "<html></html>", contentType: "text/html" }));
  await Promise.all([0, 1, 2, 3].map(async () => {
    const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", (e) => errs.push(e.message)); pg.on("console", (m) => m.type() === "error" && errs.push(m.text()));
    for (let u; (u = q.shift());) { errs.length = 0; try {
      await pg.goto("http://localhost:8766" + u, { waitUntil: "load" }); await pg.waitForTimeout(250);
      const r = await pg.evaluate(() => {
        const de = document.documentElement, over = de.scrollWidth - de.clientWidth;
        const wide = over > 0 ? [...document.querySelectorAll("body *")].filter((e) => e.getBoundingClientRect().right > de.clientWidth + 1).filter((e) => { let p = e.parentElement; while (p && p !== document.body) { if (/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX)) return false; p = p.parentElement; } return true; }).slice(0, 6).map((e) => e.tagName + "." + e.className + "|" + (e.textContent || "").slice(0, 40)) : [];
        const ids = {}; document.querySelectorAll("[id]").forEach((e) => ids[e.id] = (ids[e.id] || 0) + 1);
        document.querySelectorAll("details").forEach((d) => d.open = true); document.querySelectorAll("[role=tabpanel]").forEach((p) => p.hidden = false);
        const over2 = de.scrollWidth - de.clientWidth;
        const cut = [...document.querySelectorAll("main *")].filter((e) => { const s = getComputedStyle(e); return /hidden|clip/.test(s.overflowX) && s.textOverflow !== "ellipsis" && e.scrollWidth > e.clientWidth + 2 && e.clientWidth > 60; }).slice(0, 12).map((e) => [e.tagName + "." + (e.className.baseVal ?? e.className), e.scrollWidth - e.clientWidth, (e.textContent || "").trim().slice(0, 50)]);
        const pre = [...document.querySelectorAll("pre, .cb")].filter((e) => !/auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 2).map((e) => [e.tagName + "." + e.className, e.scrollWidth - e.clientWidth]).slice(0, 8);
        const small = [...document.querySelectorAll("a[href],button,summary,[role=tab],select,input")].filter((e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (!r.width || s.visibility === "hidden" || (s.position === "absolute" && r.width < 3) || e.closest(".sr-only")) return false; if (s.display === "inline") return false; return r.height < 24 || r.width < 24; }).map((e) => { const r = e.getBoundingClientRect(); return [e.tagName + "." + (e.className.baseVal ?? e.className) + " < " + (e.parentElement.className || e.parentElement.tagName), +r.width.toFixed(1), +r.height.toFixed(1), (e.getAttribute("aria-label") || e.textContent || "").trim().slice(0, 30)]; }).slice(0, 15);
        return { over, over2, wide, dup: Object.entries(ids).filter(([, n]) => n > 1), cut, pre, small };
      });
      if (mode !== "w320") { await pg.evaluate(axe); r.axe = await pg.evaluate(async () => { const x = await axe.run(document, { runOnly: ["color-contrast", "target-size", "aria-hidden-focus", "duplicate-id-aria", "scrollable-region-focusable"], resultTypes: ["violations"] }); return x.violations.flatMap((v) => v.nodes.slice(0, 12).map((n) => [v.id, n.target.join(" "), n.html.slice(0, 120), v.id === "color-contrast" ? n.any[0]?.data && [n.any[0].data.fgColor, n.any[0].data.bgColor, n.any[0].data.contrastRatio] : ""])); }); }
      if (errs.length) r.errs = [...new Set(errs)].slice(0, 3);
      out.push([u, r]); } catch (e) { out.push([u, { fail: e.message.slice(0, 200) }]); } }
  }));
  fs.writeFileSync(`/tmp/o/all-${mode}.json`, JSON.stringify(out.sort((a, b) => a[0] < b[0] ? -1 : 1))); await b.close(); console.log(mode, out.length);
})();
