// 모든 덱: 쪽 넘기기(nextPage, 해시)로 간 장에 숨은 요소가 남는지, 방향키로는 하나씩 나오는지 봐요
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const decks = []; (function w(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); if (f.isDirectory()) w(p); else if (/-slides\.html$/.test(f.name)) decks.push(path.relative("out", p)); } })("out/decks");
(async () => { const b = await chromium.launch(); const out = []; const q = decks.slice();
  await Promise.all([0, 1, 2, 3].map(async () => { const ctx = await b.newContext({ viewport: { width: 960, height: 540 } }); const pg = await ctx.newPage(); const errs = []; pg.on("pageerror", (e) => errs.push(e.message));
    for (let u; (u = q.shift());) { errs.length = 0; await pg.goto("http://localhost:8766/" + u, { waitUntil: "domcontentloaded" });
      const r = await pg.evaluate(() => { const on = () => document.querySelector("#pl-stage>section.on"); const hid = () => on().querySelectorAll(".pending").length; const has = () => on().querySelectorAll("[data-build-in]").length; const n = slides.length; let bad = 0, builds = 0;
        for (let i = 1; i < n; i++) { document.getElementById("pl-hr").click(); if (has()) builds++; if (hid()) bad++; }
        return { n, builds, bad, at: cur + 1 }; });
      // 새로 열어 방향키로
      await pg.goto("about:blank"); await pg.goto("http://localhost:8766/" + u, { waitUntil: "domcontentloaded" });
      const k = await pg.evaluate(() => { const key = (x) => dispatchEvent(new KeyboardEvent("keydown", { key: x, bubbles: true })); let steppy = 0, total = 0, pages = 1, left = 0, guard = 0; const c0 = () => cur; let first = true;
        while (cur < slides.length - 1 && guard++ < 3000) { const was = cur, st = step; key("ArrowRight"); if (cur !== was) { pages++; if (steps[cur].length) { total++; if (step === 0) steppy++; } } }
        while (step < steps[cur].length && guard++ < 3000) key("ArrowRight"); left = document.querySelectorAll("#pl-stage>section.on .pending").length; return { pages, total, steppy, left }; });
      await pg.goto("about:blank"); await pg.goto("http://localhost:8766/" + u + "#3", { waitUntil: "domcontentloaded" });
      const h = await pg.evaluate(async () => { const hid = () => document.querySelectorAll("#pl-stage>section.on .pending").length; const a = hid(), p = cur + 1; location.hash = "#5"; await new Promise((r) => setTimeout(r, 60)); return { open: a, p, jump: hid(), q: cur + 1 }; });
      out.push([u, r, k, h, errs.slice(0, 2)]); } }));
  fs.writeFileSync("/tmp/o/decks.json", JSON.stringify(out.sort())); console.log("decks", out.length); await b.close(); })();
