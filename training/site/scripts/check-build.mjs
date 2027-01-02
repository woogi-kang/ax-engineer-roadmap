// 빌드가 끝나면 페이지가 빠짐없이 생겼는지 세요. 하나라도 없으면 실패로 끝나요.
import fs from "node:fs";
import path from "node:path";
import { parse, serialize } from "parse5";
import { readPosts } from "../lib/blog-files.mjs";

const SITE = path.resolve(import.meta.dirname, "..");
const OUT = path.join(SITE, "out");
const cur = JSON.parse(fs.readFileSync(path.join(SITE, "..", "curriculum.json"), "utf8"));
const published = JSON.parse(fs.readFileSync(path.join(SITE, "..", "course-source.json"), "utf8")).published;
const pdfs = JSON.parse(fs.readFileSync(path.join(SITE, "..", "pdf-manifest.json"), "utf8"));
const cases = JSON.parse(fs.readFileSync(path.join(SITE, "..", "cases/cases.json"), "utf8"));
const posts = readPosts(path.join(SITE, ".."));
const names = new Set(cur.chapters.map(c => c.dir));
const intros = JSON.parse(fs.readFileSync(path.join(SITE, "content/course-intro.json"), "utf8"));
const courses = cur.stages.map((s) => `lectures/${intros[s.title].slug}`);
const foldersOnDisk = fs.readdirSync(path.join(SITE, ".."), {withFileTypes:true})
  .filter(dir => dir.isDirectory() && /^\d{2,}-/.test(dir.name)).map(dir => dir.name);
if (names.size !== cur.chapters.length || foldersOnDisk.length !== names.size ||
    foldersOnDisk.some(name => !names.has(name)) || Object.keys(published).length !== names.size ||
    [...names].some(name => !/^\d{4}-\d{2}-\d{2}$/.test(published[name]))) {
  throw new Error("강의 폴더, curriculum.json, course-source.json의 강의 목록과 공개일을 확인하세요.");
}
const need = [
  "index.html", "_routes.json", "robots.txt", "legal/index.html",
  "favicon.svg", "site.webmanifest", "favicon.ico", "brand/logo.svg", "brand/logo-dark.svg", "brand/header-bar.svg",
  "apple-touch-icon.png", "brand/icon-192.png", "brand/icon-512.png",
  "decks/fonts/noto-sans-kr.css", "decks/fonts/jetbrains-mono.css",
  "404.html",
  "updates/index.html",
  "legal/index.html",
  "search.json",
  ...["cases", "roadmap", "start", "glossary", "lectures", "tips", "library", "library/public", "library/failures", "library/templates", "library/jobs"].map((d) => `${d}/index.html`),
  ...cur.chapters.map((c) => `img/covers/${c.dir.split("-")[0]}.jpg`),
  ...cur.chapters.map((c) => `chapters/${c.dir}/index.html`),
  ...cur.chapters.map((c) => `decks/${c.dir}/${c.slides}`),
  ...cur.extras.map((e) => `extras/${e.dir}/index.html`),
  ...cur.extras.map((e) => `decks/extras/${e.dir}/${e.slides}`),
  ...cur.updates.map((u) => `updates/${u.dir}/index.html`),
  ...cur.projects.map((p) => `lectures/projects/${p.dir}/index.html`),
  "lectures/cases/index.html",
  ...cases.flatMap((c) => [`lectures/cases/${c.dir}/index.html`, `decks/cases/${c.dir}/start.zip`, `decks/cases/${c.dir}/solution.zip`, `decks/cases/${c.dir}/${c.slides}`]),
  ...courses.map((d) => `${d}/index.html`),
  "ax-engineer/index.html",
  "blog/index.html",
  "blog/feed.xml",
  ...posts.map((p) => `blog/${p.slug}/index.html`),
];
const missing = need.filter((p) => !fs.existsSync(path.join(OUT, p)));
if (missing.length) {
  console.error(`check-build: 없는 파일 ${missing.length}개\n` + missing.map((m) => "  " + m).join("\n"));
  process.exit(1);
}
// 목록에서 누락되거나 중복된 링크도 검사해요. Next 직렬화 데이터는 제외해요.
const pages = new Map();
function content(route) {
  if (pages.has(route)) return pages.get(route);
  const doc = parse(fs.readFileSync(path.join(OUT, route, "index.html"), "utf8"));
  const findMain = node => {
    if (node.tagName === "main") return node;
    for (const child of node.childNodes ?? []) {
      const main = findMain(child);
      if (main) return main;
    }
  };
  const main = findMain(doc);
  if (!main) throw new Error("본문이 없어요. " + route);
  const body = serialize(main);
  pages.set(route, body);
  return body;
}
const listing = content("lectures");
if (!content("").includes("home-paths") || !listing.includes("catalog-topics")) {
  throw new Error("Expected the learning paths and subject catalog");
}
// 첫 화면과 자료실을 개편해도 학습 경로와 자료 묶음을 모두 열 수 있어야 해요.
// 채용 현황은 머리글 메뉴에만 두고 사례·자료 탭과 목록에는 넣지 않아요.
const collections = ["library", "library/public", "library/failures", "library/templates"];
for (const route of ["cases", ...collections]) {
  const html = content(route);
  const nav = route === "cases" ? html : html.match(/<nav class="tabs"[^>]*>.*?<\/nav>/s)?.[0];
  if (!nav || collections.some(dest => !nav.includes(`href="/${dest}/"`)) || nav.includes('href="/library/jobs/"')) {
    throw new Error(`/${route}/에서 자료 묶음으로 가는 링크를 확인하세요.`);
  }
}
if (/<nav class="tabs"/.test(content("library/jobs"))) throw new Error("/library/jobs/에는 사례·자료 탭을 두지 않아요.");
if ((content("roadmap").match(/id="personas"[^>]*>(.*?)<\/div>/s)?.[1].match(/<button/g) ?? []).length !== 4 ||
    !fs.readFileSync(path.join(OUT, "index.html"), "utf8").includes('href="/cases/"')) {
  throw new Error("로드맵의 내 상황 고르기와 머리글의 사례·자료 링크를 확인하세요.");
}
if (!content("legal").includes('id="terms"')) throw new Error("Missing /legal/#terms");
const links = Array.from(listing.matchAll(/href="\/(chapters|extras)\/([^"/]+)\/"/g), m => m[1] + "/" + m[2]);
const slidesByRoute = [
  ...cur.chapters.map(item => [`chapters/${item.dir}`, item.slides]),
  ...cur.extras.map(item => [`extras/${item.dir}`, item.slides]),
];
const routes = slidesByRoute.map(([route]) => route);
if (links.length !== routes.length || routes.some(route => !links.includes(route))) {
  throw new Error("개발 기초 목록과 커리큘럼의 주소가 다르거나 중복됐어요.");
}
// 강의는 과목 화면 한 곳에만 있어야 하고, 목록에서 모든 과목으로 갈 수 있어야 해요.
const inCourses = courses.flatMap((d) => Array.from(content(d).matchAll(/class="ch-row"[^>]*href="\/chapters\/([^"/]+)\/"/g), (m) => m[1]));
if (inCourses.length !== cur.chapters.length || cur.chapters.some((c) => !inCourses.includes(c.dir))) {
  throw new Error("과목 화면에 빠지거나 겹친 강의가 있어요.");
}
const away = courses.filter((d) => !listing.includes(`href="/${d}/"`));
if (away.length) throw new Error("개발 기초 목록에서 갈 수 없는 과목: " + away.join(", "));
// 미니 프로젝트는 단계와 마무리를 접어 두니, 예전 주소(#prep, #step-2, #answer 등)가 모두 남아 있는지 봐요.
for (const p of cur.projects) {
  const html = content(`lectures/projects/${p.dir}`);
  const steps = fs.readFileSync(path.join(SITE, "..", "projects", p.dir, "README.md"), "utf8").match(/^### \d+\. /gm).length;
  const ids = ["steps", "prep", "done", "check", "more", "answer", "review", ...Array.from({ length: steps }, (_, i) => `step-${i + 1}`)];
  const lost = ids.filter((id) => html.split(`id="${id}"`).length !== 2);
  if (lost.length) throw new Error(`/lectures/projects/${p.dir}/에 한 번씩 있어야 하는 자리: ${lost.join(", ")}`);
}
// 문제 해결 사례마다 목록과 관련 강의에 링크가 있고, 여섯 단계가 모두 있는지 확인해요.
for (const c of cases) {
  const html = content(`lectures/cases/${c.dir}`);
  if (!content("lectures/cases").includes(`href="/lectures/cases/${c.dir}/"`)) throw new Error(`/lectures/cases/ 목록에 ${c.dir}가 없어요`);
  const steps = ["1-상황", "2-증상", "3-추측", "4-원인", "5-고치기", "6-다시-만든다면"];
  const lost = steps.filter((id) => html.split(`id="${id}"`).length !== 2 || !html.includes(`href="#${id}"`));
  if (lost.length) throw new Error(`/lectures/cases/${c.dir}/에 없는 단계: ${lost.join(", ")}`);
  const away = c.lectures.filter((d) => !content(`chapters/${d}`).includes(`href="/lectures/cases/${c.dir}/"`));
  if (away.length) throw new Error(`${c.dir} 사례로 가는 링크가 없는 강의: ${away.join(", ")}`);
}
// 로드맵의 접힌 절도 원문에서 연결한 제목 주소로 열려야 해요.
for (const name of fs.readdirSync(OUT, { recursive: true })) {
  if (!name.endsWith("index.html") || name.startsWith("decks/") || name.startsWith("projects/")) continue;
  const html = fs.readFileSync(path.join(OUT, name), "utf8").split("<script>self.__next_f")[0];
  if (name.startsWith("roadmap/")) {
    const ids = Array.from(html.matchAll(/\sid="([^"]+)"/g), m => m[1]);
    if (new Set(ids).size !== ids.length) throw new Error("Duplicate roadmap anchor: " + name);
  }
  for (const [, target, id] of html.matchAll(/href="\/roadmap\/([a-z0-9-]+)\/#([^"]+)"/g)) {
    if (!content("roadmap/" + target).includes(`id="${decodeURIComponent(id)}"`)) {
      throw new Error(`${name} → ${target}/#${id}`);
    }
  }
}
const news = content("updates");
const indexed = new Set(JSON.parse(fs.readFileSync(path.join(OUT, "search.json"), "utf8")).map(item => item.h));
for (const route of [...routes, ...collections, ...courses, "ax-engineer", "lectures", "start", "glossary", "updates", "legal"]) {
  if (!indexed.has("/" + route + "/")) throw new Error(route + " 검색 색인 누락");
}
for (const { dir } of cur.chapters) {
  if (!news.includes(`href="/chapters/${dir}/"`)) throw new Error(dir + " 새 소식 누락");
}
const blog = content("blog");
const blogFeed = fs.readFileSync(path.join(OUT, "blog/feed.xml"), "utf8");
for (const { slug } of posts) {
  if (!blog.includes(`href="/blog/${slug}/"`)) throw new Error(slug + " 블로그 목록 누락");
  if (!blogFeed.includes(`/blog/${slug}/</link>`)) throw new Error(slug + " 블로그 RSS 누락");
  if (!indexed.has(`/blog/${slug}/`)) throw new Error(slug + " 검색 색인 누락");
}
const experiments = JSON.parse(fs.readFileSync(path.join(SITE, "content/experiments.json"), "utf8"));
// 새 장면으로 옮긴 수업은 content/experiments/<폴더>.json에 따로 있어요. 슬라이드 쪽 번호는 slide에 적어요.
const tryDir = path.join(SITE, "content/experiments");
for (const file of fs.existsSync(tryDir) ? fs.readdirSync(tryDir, { recursive: true }) : []) { // 번외는 extras/주제.json이에요.
  if (!file.endsWith(".json") || file.startsWith("recorded" + path.sep)) continue;
  const data = JSON.parse(fs.readFileSync(path.join(tryDir, file), "utf8"));
  experiments[file.replace(/\.json$/, "")] = { page: (data.scenes?.[0] ?? data).slide };
}
const folders = new Set(routes.map(route => route.replace(/^chapters\//, "")));
for (const dir of Object.keys(experiments)) {
  if (!folders.has(dir)) throw new Error("연결된 교안이 없는 실험 → " + dir);
}
if (Object.keys(pdfs).length !== routes.length) throw new Error("PDF manifest count mismatch");
for (const [route, slides] of slidesByRoute) {
  const html = content(route);
  // Practice activities may have their own tabs below the article.
  const player = html.indexOf("slide-box");
  const lesson = html.indexOf('id="lesson"');
  if (!html.includes("chapter-reading") || player < 0 || player >= lesson) {
    throw new Error(route + " must show the slide player before the lesson");
  }
  const dir = route.replace(/^chapters\//, "");
  const pdf = slides.replace(/\.html$/, ".pdf");
  const name = dir + "/" + pdf;
  if (!Object.hasOwn(pdfs, name) || !html.includes(`href="/decks/${name}"`)) {
    throw new Error(route + " PDF 링크를 확인하세요.");
  }
  const deck = fs.readFileSync(path.join(OUT, "decks", dir, slides), "utf8");
  if (!deck.includes("const PDF_NAME=" + JSON.stringify(pdf))) throw new Error(route + " 플레이어 PDF 이름이 달라요.");
  const experiment = experiments[dir];
  if (!experiment || !html.includes('id="interactive"') || !html.includes(`href="#slide-${experiment.page}"`)) {
    throw new Error(route + " 실험 또는 연결된 슬라이드가 없어요.");
  }
  if (!html.includes("<article") || !html.includes("<iframe")) throw new Error(route + " 교안 또는 슬라이드가 없어요.");
  for (const [, href] of html.matchAll(/(?:href|src)="(\/decks\/[^"#?]+)/g)) {
    if (href === "/decks/" + name) continue;
    const asset = path.resolve(OUT, "." + decodeURIComponent(href));
    if (!asset.startsWith(OUT + path.sep) || !fs.statSync(asset, { throwIfNoEntry: false })?.isFile()) {
      throw new Error(route + " 자료 누락 → " + href);
    }
  }
}
// 강의에서 여는 예제 내부의 로컬 링크·그림·스타일시트까지 확인해요.
const decks = path.join(OUT, "decks");
for (const name of fs.readdirSync(decks, { recursive: true })) {
  if (!name.endsWith(".html") || name.endsWith("-slides.html")) continue;
  const file = path.join(decks, name);
  const page = fs.readFileSync(file, "utf8");
  for (const [, href] of page.matchAll(/(?:href|src)=["']([^"'#?]+)/gi)) {
    if (/^(?:[a-z]+:|\/\/)/i.test(href)) continue;
    const asset = path.resolve(path.dirname(file), decodeURIComponent(href));
    if (!asset.startsWith(decks + path.sep) || !fs.statSync(asset, { throwIfNoEntry: false })?.isFile()) {
      throw new Error(name + " 예제의 참조 파일 누락 → " + href);
    }
  }
}
console.log(`check-build: 챕터 ${cur.chapters.length}개, 번외 ${cur.extras.length}개, 릴리스 노트 ${cur.updates.length}개, 블로그 글 ${posts.length}개, 파일 ${need.length}개가 모두 있어요`);

// `코드`를 그대로 내보낸 칸을 찾아요. 코드 칸 밖의 글에 백틱이 보이면 그 칸이 components/lesson/Inline을 안 쓴 거예요.
const ticks = [];
// 한 페이지에 같은 id가 둘이면 차례와 주소 끝의 #이 엉뚱한 곳으로 가요. 글을 나눠 그릴 때는 lib/markdown.ts의 uniqueIds를 써요.
const twice = [];
for (const file of fs.readdirSync(OUT, { recursive: true })) {
  if (!file.endsWith("index.html") || /^(?:decks|projects)[\\/]/.test(file)) continue;
  const ids = new Set();
  const idOf = (node) => {
    const id = node.attrs?.find((a) => a.name === "id")?.value;
    if (id && ids.has(id)) twice.push(`${file} #${id}`);
    if (id) ids.add(id);
    (node.childNodes ?? []).forEach(idOf);
  };
  const page = parse(fs.readFileSync(path.join(OUT, file), "utf8"));
  idOf(page);
  if (/^(?:updates|blog)[\\/]/.test(file)) continue;
  const scan = (node) => {
    if (["script", "style", "pre", "code", "kbd", "textarea", "template"].includes(node.tagName)) return;
    if (node.attrs?.some((a) => a.name === "data-mermaid")) return;
    if (node.nodeName === "#text" && /`[^`\s][^`]*`/.test(node.value)) ticks.push(`${file} ${node.value.trim().slice(0, 70)}`);
    (node.childNodes ?? []).forEach(scan);
  };
  scan(page);
}
if (twice.length) throw new Error(`같은 id가 두 번 나오는 곳 ${twice.length}개\n  ${twice.slice(0, 40).join("\n  ")}`);
if (ticks.length) throw new Error(`백틱이 글자로 보이는 곳 ${ticks.length}개\n  ${ticks.slice(0, 40).join("\n  ")}`);

// 배포 파일만 집계해요. Git 이력과 빌드 캐시는 포함하지 않아요.
const files = fs.readdirSync(OUT, { recursive: true, withFileTypes: true }).filter(file => file.isFile());
const pdfBytes = Object.values(pdfs).reduce((sum, item) => sum + (item.bytes ?? 0), 0);
let total = 0, largest = 0, largestPath = "";
for (const file of files) {
  const fullPath = path.join(file.parentPath, file.name);
  const bytes = fs.statSync(fullPath).size;
  total += bytes;
  if (file.name.endsWith("-slides.pdf")) throw new Error("PDF duplicated in Pages export: " + fullPath);
  if (bytes > largest) {
    largest = bytes;
    largestPath = path.relative(OUT, fullPath);
  }
}
const mib = bytes => (bytes / 2 ** 20).toFixed(2) + " MiB";
console.log(`out/ · ${files.length}개 · 전체 ${mib(total)} · 최대 ${mib(largest)} (${largestPath}) · 별도 보관 PDF ${mib(pdfBytes)}`);
if (files.length >= 16_000 || largest >= 20 * 2 ** 20) {
  console.warn("Cloudflare Pages 무료 플랜의 파일 수 또는 개별 파일 크기 한도에 80% 이상 도달했어요. 배포 전에 확인하세요.");
}
