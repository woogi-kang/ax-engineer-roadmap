// 배포본에는 슬라이드 HTML과 정적 자료를 넣어요. PDF는 개발 서버에서만 복사해요.
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { siOllama, siModelcontextprotocol, siLangchain } from "simple-icons";
import { readPosts } from "../lib/blog-files.mjs";
import { lessonThumbs } from "./lesson-thumbs.mjs";
import { turnDeck } from "./deck-turn.mjs";
import { caseZip, folderZip, linkedFolders, zip, zipPath } from "./folder-zip.mjs";

const SITE = path.resolve(import.meta.dirname, "..");
const ROOT = path.resolve(SITE, "..");
const PUB = path.join(SITE, "public");
const cur = JSON.parse(fs.readFileSync(path.join(ROOT, "curriculum.json"), "utf8"));

for (const d of ["decks", "updates", "blog", "img", "projects"]) fs.rmSync(path.join(PUB, d), { recursive: true, force: true });

// 별도 탭에서 여는 슬라이드에도 사이트 파비콘을 표시해요. 원본 덱은 그대로 둬요.
const favicon = '<link rel="icon" type="image/svg+xml" sizes="any" href="/favicon.svg">';

// 수강생이 외부 폰트 서버에 접속할 수 없는 환경에서도 덱의 글꼴을 유지해요.
const fontDir = path.join(PUB, "decks", "fonts");
fs.mkdirSync(fontDir, {recursive: true});
for (const name of ["noto-sans-kr", "jetbrains-mono"]) {
  const src = path.join(SITE, "node_modules", "@fontsource-variable", name);
  const css = fs.readFileSync(path.join(src, "index.css"), "utf8").replaceAll(" Variable'", "'");
  fs.writeFileSync(path.join(fontDir, name + ".css"), css);
  fs.cpSync(path.join(src, "files"), path.join(fontDir, "files"), { recursive: true });
  fs.copyFileSync(path.join(src, "LICENSE"), path.join(fontDir, name + "-LICENSE.txt"));
}
const localFonts = ["noto-sans-kr", "jetbrains-mono"]
  .map(name => `<link rel="stylesheet" href="/decks/fonts/${name}.css">`).join("");

let files = 0;
function copy(from, to) {
  if (!fs.existsSync(from)) throw new Error(`없는 파일: ${path.relative(ROOT, from)}`);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  if (to.endsWith("-slides.html")) {
    const html = turnDeck(fs.readFileSync(from, "utf8"), path.relative(ROOT, from));
    const output = html.replace("</title>", "</title>" + favicon);
    fs.writeFileSync(to, output.replace(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com\/css2\?family=Noto\+Sans\+KR:[^"]*family=JetBrains\+Mono:[^"]*">/g, localFonts));
  } else {
    fs.copyFileSync(from, to);
  }
  files++;
}
function deck(srcDir, destDir, slides) {
  copy(path.join(srcDir, slides), path.join(destDir, slides));
  const pdf = slides.replace(/\.html$/, ".pdf");
  if (process.env.npm_lifecycle_event === "predev" && fs.existsSync(path.join(srcDir, pdf))) {
    copy(path.join(srcDir, pdf), path.join(destDir, pdf));
  }
  // 예제끼리 참조하는 CSS·그림·스크립트도 같은 상대 경로로 옮겨요.
  const dir = path.basename(srcDir);
  const materials = ["example", "examples", "datasets", "data", "sports.sql"];
  if (dir === "35-docker-cli") materials.push("tools/shop_demo.sql");
  if (dir === "61-css-box-model") materials.push("tools/stages");
  if (["62-css-flex", "63-css-grid", "64-css-responsive", "65-css-finish"].includes(dir)) materials.push("tools/stages");
  if (["62-css-flex", "63-css-grid"].includes(dir)) materials.push("tools/samples");
  if (dir === "130-http-rest") materials.push("shop_server.py", "products.json");
  if (dir === "136-fastapi-postgres") materials.push("shop.sql");
  if (dir === "191-fastapi-auth") materials.push("shop.sql", "test_auth.py");
  if (dir === "204-fastapi-orm") materials.push("orm.sql", "products.sql", "tables.py", "auth.py", "conftest.py", "test_auth.py", "try_orm.py", "env.py");
  if (dir === "205-fastapi-concurrency") materials.push("ask.py", "fee_server.py", "compare.py", "test_delivery.py", "test_report.py");
  if (dir === "206-fastapi-realtime") materials.push("packing.html", "chat.html", "conftest.py", "test_packing.py", "test_chat.py");
  if (dir === "207-fastapi-redis") materials.push("count.py", "race.py", "two_rooms.py", "conftest.py", "test_cache.py");
  if (dir === "208-fastapi-job-queue") materials.push("mail_server.py", "crash.py", "conftest.py", "test_jobs.py", "test_report.py");
  if (dir === "209-fastapi-deploy-ready") materials.push("load.py", "conftest.py", "test_delivery.py", "test_health.py");
  if (dir === "214-fastapi-slow-query") materials.push("many_orders.sql", "load.py", "test_order_pages.py");
  if (dir === "215-fastapi-upload") materials.push("make_photos.py", "photos.sql", "sweep.py", "test_photos.py", "conftest.py", "nginx.conf");
  if (dir === "216-fastapi-bulk-upload") materials.push("make_photos.py", "send_photos.py", "compare_shrink.py", "upload.html", "photos_status.sql", "sweep.py", "test_photos.py", "conftest.py");
  if (dir === "217-fastapi-ci") materials.push("Dockerfile", "dockerignore.txt", "compose.yml", "test.yml");
  if (dir === "219-fastapi-layers") materials.push("test_layers.py");
  if (dir === "68-js-loops") materials.push("tools/samples");
  for (const name of materials) {
    const from = path.join(srcDir, name);
    const stat = fs.statSync(from, { throwIfNoEntry: false });
    if (!stat) continue;
    if (stat.isFile()) copy(from, path.join(destDir, name));
    else {
      for (const file of fs.readdirSync(from, { recursive: true })) {
        const launch = file.split(path.sep).join("/") === "profile/.vscode/launch.json";
        // tools/stages의 HTML은 캡처용 틀이라 style.css와 그림이 없어요. CSS 단계 파일만 옮겨요.
        if (name === "tools/stages" && file.endsWith(".html")) continue;
        if ((launch || !file.split(path.sep).some(part => part.startsWith("."))) && fs.statSync(path.join(from, file)).isFile()) {
          copy(path.join(from, file), path.join(destDir, name, file));
        }
      }
    }
  }
  // 59~65강에서는 56강과 같은 예제의 첫 화면만 고쳐요. 기존 하위 페이지 링크를 유지해요.
  // 프로필의 나머지 페이지(소개, 메시지 보내기, 블로그 글)는 그 강의의 시작 파일에서 먼저 채워요.
  if (["59-html-semantic", "60-css-basics", "61-css-box-model", "62-css-flex", "63-css-grid", "64-css-responsive", "65-css-finish"].includes(dir)) {
    for (const sub of ["cafe-site", "profile", "profile-start", "profile-div"]) {
      const project = path.join(destDir, "examples", sub);
      if (!fs.existsSync(path.join(project, "index.html"))) continue;
      const cafe = sub === "cafe-site";
      const start = path.join(srcDir, "start");
      if (sub === "profile" && fs.existsSync(start)) {
        for (const file of fs.readdirSync(start, { recursive: true })) {
          const from = path.join(start, file);
          const to = path.join(project, file);
          if (fs.statSync(from).isFile() && !fs.existsSync(to)) copy(from, to);
        }
      }
      for (const name of cafe ? ["menu.html", "location.html"] : ["about.html"]) {
        if (!fs.existsSync(path.join(project, name))) {
          copy(path.join(ROOT, "56-html-links-images", "example", cafe ? sub : "profile", name), path.join(project, name));
        }
      }
    }
  }
}

for (const c of cur.chapters) deck(path.join(ROOT, c.dir), path.join(PUB, "decks", c.dir), c.slides);
for (const e of cur.extras) deck(path.join(ROOT, "extras", e.dir), path.join(PUB, "decks", "extras", e.dir), e.slides);
// 교안이 가리키는 start, src, data, project 폴더와 미니 프로젝트의 starter 폴더는 zip 하나로 받게 해요(scripts/folder-zip.mjs).
const courses = [...cur.chapters.map((c) => c.dir), ...cur.extras.map((e) => `extras/${e.dir}`)];
for (const rel of linkedFolders(ROOT, [...courses, ...(cur.projects ?? []).map((p) => `projects/${p.dir}`)])) {
  const to = path.join(PUB, rel.startsWith("projects/") ? "" : "decks", zipPath(rel));
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.writeFileSync(to, folderZip(ROOT, rel));
  files++;
}
// AX 실무 과제의 실습 파일도 한 번에 받게 해요. 파일이 하나뿐인 과제는 그 파일을 바로 받아요
for (const { slug, files: names } of createRequire(import.meta.url)("../lib/ax.ts").projects) {
  if (names.length < 2) continue;
  fs.mkdirSync(path.join(PUB, "decks/ax"), { recursive: true });
  fs.writeFileSync(path.join(PUB, "decks/ax", `${slug}.zip`), zip(names.map((name) => ({ name, exec: false, data: fs.readFileSync(path.join(PUB, "ax", slug, name)) }))));
  files++;
}
for (const u of cur.updates) {
  const img = path.join(ROOT, "updates", u.dir, "img");
  if (!fs.existsSync(img)) continue;
  for (const f of fs.readdirSync(img)) copy(path.join(img, f), path.join(PUB, "updates", u.dir, "img", f));
}
for (const post of readPosts(ROOT)) {
  const img = path.join(ROOT, "blog", post.slug, "img");
  if (!fs.existsSync(img)) continue;
  for (const f of fs.readdirSync(img)) copy(path.join(img, f), path.join(PUB, "blog", post.slug, "img", f));
}
// 사이트 그림: assets/ (덱 표지, 도구 로고, 파트 그림)
function copyTree(from, to, skip = () => false) {
  if (!fs.existsSync(from)) return;
  for (const f of fs.readdirSync(from, { withFileTypes: true })) {
    if (skip(f.name)) continue;
    if (f.isDirectory()) copyTree(path.join(from, f.name), path.join(to, f.name), skip);
    else copy(path.join(from, f.name), path.join(to, f.name));
  }
}
copyTree(path.join(SITE, "assets"), path.join(PUB, "img"));
await lessonThumbs(cur.chapters.map((c) => c.dir), path.join(PUB, "img", "lesson-thumbs.svg"));
files++;
// 실행 가능한 업무 사례의 결과 대시보드 그림을 정적 파일로 복사해요(HTML에 base64로 넣지 않아요).
const RM = process.env.ROADMAP_DIR ? path.resolve(process.env.ROADMAP_DIR) : path.resolve(ROOT, "..");
const caseDir = path.join(RM, "case-studies");
if (fs.existsSync(caseDir)) {
  for (const entry of fs.readdirSync(caseDir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const png = path.join(caseDir, entry.name, "artifacts", "dashboard.png");
    if (fs.existsSync(png)) copy(png, path.join(PUB, "img", "cases", `${entry.name}-dashboard.png`));
  }
}
// Next.js와 AI 도구도 같은 크기의 컬러 로고로 표시해요.
for (const { slug, hex, path: shape } of [siOllama, siModelcontextprotocol, siLangchain]) {
  fs.writeFileSync(path.join(PUB, "img", "logos", slug + ".svg"),
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#${hex}" d="${shape}"/></svg>\n`);
  files++;
}
// 선으로 그린 과목 그림은 어두운 화면에서 밝은 강조색으로 바꿔 보여 줘요.
for (const name of ["compare", "rag", "ops", "agent", "cloud", "layers"]) {
  const svg = fs.readFileSync(path.join(SITE, "assets", "logos", name + ".svg"), "utf8");
  if (!svg.includes("#1D4FD7")) throw new Error(name + ".svg의 선 색이 달라요.");
  fs.writeFileSync(path.join(PUB, "img", "logos", name + "-dark.svg"), svg.replaceAll("#1D4FD7", "#A3C0FF"));
  files++;
}
// 새 챕터인데 표지가 없으면 알려 줘요(node scripts/shoot-covers.mjs 폴더)
for (const c of cur.chapters) if (!fs.existsSync(path.join(SITE, "assets", "covers", `${c.dir.split("-")[0]}.jpg`))) console.warn(`copy-assets: ${c.dir} 표지가 없어요. node scripts/shoot-covers.mjs ${c.dir}`);


// 미니 프로젝트의 시작 파일과 예시 답안을 내려받게 하고, README 그림(img/)도 함께 옮겨요(README와 제작 메모는 빼요).
for (const p of cur.projects ?? []) {
  for (const kind of ["starter", "solution", "img"]) {
    // 예시 답안의 images/ 같은 하위 폴더도 그대로 옮겨야 HTML의 그림 주소가 맞아요.
    copyTree(path.join(ROOT, "projects", p.dir, kind), path.join(PUB, "projects", p.dir, kind), (name) => name.startsWith(".") || name === "__pycache__");
  }
}

// 문제 해결 사례의 시작 코드와 고친 코드는 zip으로 묶고, 그림과 슬라이드는 그대로 복사해요.
for (const { dir, slides } of JSON.parse(fs.readFileSync(path.join(ROOT, "cases/cases.json"), "utf8"))) {
  const to = path.join(PUB, "decks/cases", dir);
  fs.mkdirSync(to, { recursive: true });
  for (const kind of ["start", "solution"]) {
    fs.writeFileSync(path.join(to, `${kind}.zip`), caseZip(ROOT, `cases/${dir}/${kind}`));
    files++;
  }
  copyTree(path.join(ROOT, "cases", dir, "img"), path.join(to, "img"), (name) => name.startsWith("."));
  copy(path.join(ROOT, "cases", dir, slides), path.join(to, slides));
  // 사례 슬라이드에는 PDF가 없어서 플레이어의 PDF 받기 버튼을 숨겨요.
  const deckFile = path.join(to, slides);
  fs.writeFileSync(deckFile, fs.readFileSync(deckFile, "utf8").replace("</title>", "</title><style>#pl-pdf{display:none!important}</style>"));
}

console.log(`copy-assets: ${files}개 파일을 public/으로 복사했어요`);
