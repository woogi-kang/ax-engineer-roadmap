// 실습 칸 엔진과 데이터를 public/에 복사해요(빌드와 dev 전에 실행).
//  - engines/*.mjs              → public/engines/
//  - engines/practice-tailwind.css → public/engines/ (줄여서)
//  - Pyodide 코어(npm pyodide)   → public/engines/pyodide/
//  - PGlite(npm @electric-sql/pglite) → public/engines/pglite/
//  - 챕터 폴더의 practice.json   → public/practice/<폴더>.json
// 엔진은 CDN 대신 같은 사이트에서 내보내요. 학교나 회사 망에서 CDN이 막혀도 돌아가고, 버전이 이 레포의 package.json에 묶여요.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { build as esbuild, transform } from "esbuild";

const SITE = path.resolve(import.meta.dirname, "..");
const ROOT = path.resolve(SITE, "..");
const PUB = path.join(SITE, "public");
const nm = (p) => path.join(SITE, "node_modules", p);
const cur = JSON.parse(fs.readFileSync(path.join(ROOT, "curriculum.json"), "utf8"));
const dirs = [...cur.chapters.map(c => c.dir), ...cur.extras.map(e => "extras/" + e.dir)];
const practice = new Map();
for (const dir of dirs) {
  const file = path.join(ROOT, dir, "practice.json");
  if (fs.existsSync(file)) practice.set(dir, JSON.parse(fs.readFileSync(file, "utf8")));
}

function copy(from, to) {
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.copyFileSync(from, to);
}
for (const d of ["engines", "practice"]) fs.rmSync(path.join(PUB, d), { recursive: true, force: true });

for (const f of fs.readdirSync(path.join(SITE, "engines"))) if (f.endsWith(".mjs") && !f.endsWith(".test.mjs") && f !== "react-entry.mjs" && f !== "index.mjs") copy(path.join(SITE, "engines", f), path.join(PUB, "engines", f));

await esbuild({
  entryPoints: [path.join(SITE, "engines/react-entry.mjs")],
  bundle: true,
  minify: true,
  format: "iife",
  platform: "browser",
  define: { "process.env.NODE_ENV": '"production"' },
  outfile: path.join(PUB, "engines/react-runtime.js"),
});
// React 실습 칸의 Tailwind예요. 만드는 법은 scripts/practice/tailwind.mjs에 있어요.
const tailwind = await transform(fs.readFileSync(path.join(SITE, "engines/practice-tailwind.css"), "utf8"), { loader: "css", minify: true });
fs.writeFileSync(path.join(PUB, "engines/practice-tailwind.css"), tailwind.code);

const PY = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"];
for (const f of PY) copy(nm(`pyodide/${f}`), path.join(PUB, "engines/pyodide", f));
// 실습에서 쓰는 패키지(numpy, pandas 등)와 그 패키지가 기대는 패키지의 휠도 같은 사이트에 둬요.
// .pyodide-packages/에 없으면 Pyodide 공식 CDN에서 한 번 받아 두고, 잠금 파일의 sha256과 맞는지 봐요.
const lock = JSON.parse(fs.readFileSync(nm("pyodide/pyodide-lock.json"), "utf8"));
const pyVer = JSON.parse(fs.readFileSync(nm("pyodide/package.json"), "utf8")).version;
const want = new Set();
for (const { packages } of practice.values()) {
  const stack = [...(packages ?? [])];
  while (stack.length) {
    const n = stack.pop().replaceAll("_", "-"); // pydantic은 pydantic_core에 기댄다고 적혀 있는데 표에는 pydantic-core로 있어요.
    if (want.has(n)) continue;
    if (!lock.packages[n]) throw new Error(`Pyodide에 없는 패키지예요: ${n}`);
    want.add(n);
    stack.push(...lock.packages[n].depends);
  }
}
const cache = path.join(SITE, ".pyodide-packages");
// Cloudflare 빌드(CF_PAGES)와 CI에서는 패키지를 꼭 받아야 해요. 받지 못하면 빌드를 멈춰요.
// 그 밖(CDN이 막힌 클라우드 작업 환경 등)에서는 경고만 남기고 넘어가요. SKIP_PYODIDE_PACKAGES=1이면 받지 않아요.
const strict = Boolean(process.env.CF_PAGES || process.env.CI || process.env.GITHUB_ACTIONS);
const skipFetch = process.env.SKIP_PYODIDE_PACKAGES === "1" && !strict;
const missing = [];
for (const n of want) {
  const { file_name: f, sha256 } = lock.packages[n];
  const local = path.join(cache, f);
  let buf;
  const cached = fs.existsSync(local);
  if (cached) buf = fs.readFileSync(local);
  else {
    const url = `https://cdn.jsdelivr.net/pyodide/v${pyVer}/full/${f}`;
    if (!skipFetch) {
      try {
        const r = await fetch(url, { signal: AbortSignal.timeout(60_000) });
        if (!r.ok) throw new Error(`${r.status}`);
        buf = Buffer.from(await r.arrayBuffer());
      } catch (e) {
        if (strict) throw new Error(`${url} 받기 실패 ${e.cause?.code ?? e.message}`);
      }
    }
    if (!buf) {
      missing.push(n);
      continue;
    }
  }
  const got = crypto.createHash("sha256").update(buf).digest("hex");
  if (got !== sha256) throw new Error(`${f}의 sha256이 잠금 파일과 달라요`);
  if (!cached) {
    fs.mkdirSync(cache, { recursive: true });
    fs.writeFileSync(local, buf);
  }
  copy(local, path.join(PUB, "engines/pyodide", f));
}
if (missing.length) {
  console.warn(`copy-engines: 경고: 파이썬 패키지 ${missing.length}개를 받지 못해서 빼고 넘어가요(${missing.join(", ")}). 이 빌드에서는 그 패키지를 쓰는 실습 칸이 실행되지 않고, practice-check도 그 챕터를 건너뛰어요.`);
}

const PG = nm("@electric-sql/pglite/dist");
for (const f of fs.readdirSync(PG)) if (/\.(js|wasm|data)$/.test(f)) copy(path.join(PG, f), path.join(PUB, "engines/pglite", f));

copy(nm("@electric-sql/pglite/LICENSE"), path.join(PUB, "engines/pglite/LICENSE.txt"));

for (const [dir, data] of practice) {
  // 수업 출력은 이미 화면에 있어요. 실행기에 전달할 코드만 복사해요.
  const { kind, setup, packages, prompt } = data;
  const cells = data.cells.map(({ id, kind, chain, code, noseed }) => ({ id, kind, chain, code, noseed }));
  const dest = path.join(PUB, "practice", dir + ".json");
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, JSON.stringify({ kind, setup, packages, prompt, cells }));
}
console.log(`copy-engines: 엔진 복사, 파이썬 패키지 ${want.size - missing.length}개, 실습 데이터 ${practice.size}개`);
