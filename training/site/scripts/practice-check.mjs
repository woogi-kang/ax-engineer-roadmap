// 모든 실습 칸을 실제로 실행해서 수업 출력과 같은지 봐요(파이썬은 Pyodide, SQL은 PGlite).
//   node scripts/practice-check.mjs            모든 챕터
//   node scripts/practice-check.mjs 13 36      고른 챕터만(번외는 extras/react-why처럼 폴더 이름으로)
//   node scripts/practice-check.mjs --accept   다른 칸에 diff 메모를 적어 둬요(사람이 먼저 차이를 읽고 써요)
// 다른 칸은 practice.json에 "diff" 메모가 있어야 해요. 메모 없이 다르면 실패로 끝나요.
import fs from "node:fs";
import path from "node:path";
import { loadPyodide } from "pyodide";
import { PGlite } from "@electric-sql/pglite";
import { transform as sucraseTransform } from "sucrase";
import { makePython } from "../engines/python-core.mjs";
import { makeSql } from "../engines/sql-core.mjs";
import { makeJs } from "../engines/js-core.mjs";
import { jobOf } from "../engines/practice.mjs";
import { compare } from "../engines/compare.mjs";
import { missingClasses } from "./practice/tailwind.mjs";

const ROOT = path.resolve(import.meta.dirname, "..", "..");
const args = process.argv.slice(2);
const accept = args.includes("--accept");
const verbose = args.includes("-v");
const pick = args.filter((a) => /^\d{2,}$|^extras\//.test(a));
const dirs = fs
  .readdirSync(ROOT).concat(fs.readdirSync(path.join(ROOT, "extras")).map((e) => "extras/" + e))
  .filter((d) => /^\d{2,}-|^extras\//.test(d) && fs.existsSync(path.join(ROOT, d, "practice.json")))
  .filter((d) => !pick.length || pick.includes(d) || pick.includes(d.split("-")[0]))
  .sort();

let py = null;
let sql = null;
let js = null;
let total = 0;
let same = 0;
let noted = 0;
const bad = [];
const t0 = Date.now();

// 받아 두지 못한 패키지(CDN이 막힌 환경)를 쓰는 챕터는 건너뛰어요. Cloudflare 빌드와 CI에서는 copy-engines가 먼저 멈춰요.
const pkgCache = path.join(import.meta.dirname, "..", ".pyodide-packages");
const pyLock = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, "..", "node_modules/pyodide/pyodide-lock.json"), "utf8"));
const hasPackages = (names) => {
  const seen = new Set();
  const stack = [...names];
  while (stack.length) {
    const n = stack.pop().replaceAll("_", "-"); // pydantic은 pydantic_core에 기댄다고 적혀 있는데 표에는 pydantic-core로 있어요.
    if (seen.has(n)) continue;
    seen.add(n);
    const p = pyLock.packages[n];
    if (!p || !fs.existsSync(path.join(pkgCache, p.file_name))) return false;
    stack.push(...p.depends);
  }
  return true;
};
const skipped = [];

for (const d of dirs) {
  const file = path.join(ROOT, d, "practice.json");
  const data = JSON.parse(fs.readFileSync(file, "utf8"));
  if (data.kind === "replay" || data.kind === "html" || data.kind === "dom") continue;
  if (data.kind === "react") {
    for (const cell of data.cells) {
      if (cell.hidden || !cell.code) continue;
      total++;
      try {
        const cleaned = cell.code
          .replace(/^\s*import\s+[\s\S]*?from\s+["'][^"']+["'];?\s*$/gm, "")
          .replace(/^\s*import\s+["'][^"']+["'];?\s*$/gm, "")
          .replace(/^\s*export\s+default\s+/gm, "")
          .replace(/^\s*export\s+(?=(?:async\s+)?(?:function|const|let|var|class|interface|type)\b)/gm, "");
        sucraseTransform(cleaned, { transforms: ["typescript", "jsx"], jsxRuntime: "classic" });
        same++;
      } catch (err) {
        bad.push({ d, cell, c: { a: [String(err?.message ?? err)], b: ["(TSX/JSX 변환 성공)"] } });
      }
    }
    console.log(`${d}: ${data.cells.filter((c) => !c.hidden).length}칸 (react)`);
    continue;
  }
  if (!["python", "sql", "js"].includes(data.kind)) throw new Error(`${d}: unknown exercise kind ${data.kind}`);
  if (data.packages && !hasPackages(data.packages)) {
    skipped.push(d);
    continue;
  }
  let changed = false;
  for (const cell of data.cells) {
    if (cell.hidden || !cell.expect) continue;
    const kind = cell.kind ?? data.kind; // 한 강의에 여러 종류를 섞은 칸(178)
    if (!["python", "sql", "js"].includes(kind)) throw new Error(`${d} ${cell.id}: expect를 견줄 수 없는 종류예요 ${kind}`);
    total++;
    const job = jobOf(data, cell);
    let r;
    if (kind === "python") {
      // numpy, pandas 같은 패키지: .pyodide-packages에 받아 둔 파일이 있으면 그걸 쓰고, 없으면 Pyodide 공식 CDN에서 받아요.
      const cache = path.join(import.meta.dirname, "..", ".pyodide-packages");
      py ??= await makePython(loadPyodide, fs.existsSync(cache) ? { packageCacheDir: cache } : {});
      if (data.packages) await py.loadPackages(data.packages);
      r = await py.run(job);
    } else if (kind === "js") {
      js ??= makeJs();
      r = await js.run(job);
    } else {
      sql ??= makeSql(PGlite);
      r = await sql.run(job);
    }
    const c = compare(r.out, cell.expect);
    if (c.same) {
      same++;
      if (cell.diff && accept) {
        delete cell.diff;
        changed = true;
      }
      continue;
    }
    if (cell.diff) {
      noted++;
      continue;
    }
    bad.push({ d, cell, c });
    if (accept) {
      cell.diff = "수업 화면과 다를 수 있어요";
      changed = true;
    }
  }
  if (changed) fs.writeFileSync(file, JSON.stringify(data, null, 1) + "\n");
  console.log(`${d}: ${data.cells.filter((c) => !c.hidden).length}칸`);
}
await sql?.close();

for (const { d, cell, c } of bad) {
  console.log(`\n--- ${d} ${cell.id} (${cell.page ?? "-"}쪽) ${cell.title ?? ""}`);
  if (verbose) console.log(cell.code);
  const n = Math.max(c.a.length, c.b.length);
  let shown = 0;
  for (let i = 0; i < n; i++) {
    if (c.a[i] === c.b[i]) continue;
    if (++shown > 4) {
      console.log(`  … 줄 수 수업 ${c.b.length}, 여기 ${c.a.length}`);
      break;
    }
    console.log(`  수업 | ${c.b[i] ?? "(없음)"}`);
    console.log(`  여기 | ${c.a[i] ?? "(없음)"}`);
  }
}
console.log(`\n실습 칸 ${total}개: 같음 ${same}, 다름(메모 있음) ${noted}, 다름(메모 없음) ${bad.length}  ${((Date.now() - t0) / 1000).toFixed(1)}초`);
if (skipped.length) console.warn(`경고: 파이썬 패키지를 받아 두지 못해서 건너뛴 챕터: ${skipped.join(", ")}`);
const missing = missingClasses();
if (missing.length) {
  console.error(`\nReact 실습 칸의 CSS에 없는 클래스 ${missing.length}개\n  ${missing.join("\n  ")}
고치는 법
  Tailwind 이름이면: node scripts/practice/tailwind.mjs <Tailwind가 깔린 앱 폴더>로 engines/practice-tailwind.css를 다시 만들어요.
  직접 만든 CSS의 이름이거나 일부러 틀리게 적은 이름이면: scripts/practice/tailwind.mjs의 NOT_TAILWIND에 더해요.`);
}
if ((bad.length || missing.length) && !accept) process.exit(1);
