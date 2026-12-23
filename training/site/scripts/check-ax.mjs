// 정적 내보내기 결과만 읽어요. 외부 사이트에는 요청하지 않아요.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { parse, serialize } from "parse5";

const { lessons, projects, advanced } = createRequire(import.meta.url)("../lib/ax.ts");
const out = path.resolve(import.meta.dirname, "../out");
const pages = new Set(["/cases/", "/roadmap/", "/tips/", "/ax/", "/ax/lab/", "/ax/workbench/"]);
const errors = new Set();
const origin = "https://site.invalid";
let links = 0;

for (const [items, minimum, prefix] of [
  [lessons, 10, "/ax/"],
  [projects, 3, "/ax/projects/"],
  [advanced, 4, "/tips/harness/"],
]) {
  const slugs = new Set(items.map(item => item.slug));
  if (slugs.size < minimum || slugs.size !== items.length) errors.add(`${prefix} 목록 누락 또는 중복`);
  for (const slug of slugs) pages.add(`${prefix}${slug}/`);
}
const search = JSON.parse(fs.readFileSync(path.join(out, "search.json"), "utf8"));
const indexed = new Set(search.map(item => item.h));
for (const page of pages) {
  if (!indexed.has(page)) errors.add(page + " 검색 색인 누락");
}
for (const folder of ["ax", "tips/harness"]) {
  const dir = path.join(out, folder);
  if (!fs.existsSync(dir)) continue;
  for (const file of fs.readdirSync(dir, { recursive: true })) {
    if (file.endsWith(".html")) pages.add(`/${folder}/${file.split(path.sep).join("/")}`.replace(/\/index\.html$/, "/"));
  }
}

function target(urlPath) {
  const file = path.resolve(out, "." + urlPath);
  if (file !== out && !file.startsWith(out + path.sep)) return;
  const stat = fs.statSync(file, { throwIfNoEntry: false });
  if (stat?.isFile() && stat.size) return file;
  const index = path.join(file, "index.html");
  if (stat?.isDirectory() && fs.statSync(index, { throwIfNoEntry: false })?.size) return index;
}

// Next의 직렬화 데이터에 같은 문자열이 있어도 화면에 실제로 그린 요소만 확인해요.
const cache = new Map();
function stripNonRendered(node) {
  if (!node.childNodes) return;
  node.childNodes = node.childNodes.filter(
    (child) => child.nodeName !== "script" && child.nodeName !== "#comment"
  );
  for (const child of node.childNodes) stripNonRendered(child);
}
function html(file) {
  if (!cache.has(file)) {
    const doc = parse(fs.readFileSync(file, "utf8"));
    stripNonRendered(doc);
    cache.set(file, serialize(doc));
  }
  return cache.get(file);
}

for (const page of pages) {
  const file = target(page);
  if (!file) {
    errors.add(`${page} 페이지 누락`);
    continue;
  }
  const body = html(file);
  const lesson = lessons.find(item => page === `/ax/${item.slug}/`);
  if (lesson) {
    if (!/<figure\b[^>]*class="ax-graphic"/.test(body)) errors.add(page + " 도해 누락");
    const quiz = body.match(/<section\b[^>]*aria-labelledby="check"[^>]*>([\s\S]*?)<\/section>/)?.[1] ?? "";
    const options = lesson.quizzes.reduce((sum, q) => sum + q.options.length, 0);
    const text = quiz.replaceAll("&#x27;", "'").replaceAll("&quot;", '"').replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&amp;", "&");
    if (lesson.quizzes.some(q => !text.includes(q.question)) || (quiz.match(/<button\b/g) ?? []).length !== options)
      errors.add(`${page} 확인 문제 또는 선택지 누락`);
    if (lesson.quizzes.some(q => q.correct < 0 || q.correct >= q.options.length || new Set(q.options).size !== q.options.length))
      errors.add(`${page} 확인 문제 정답 번호 또는 선택지 중복`);
  }
  const paths = new Set();
  for (const [, href] of body.matchAll(/<a\b[^>]*?\shref=["']([^"']*)["']/gi)) {
    try {
      const url = new URL(href.replaceAll("&amp;", "&"), origin + page);
      if (url.origin !== origin) continue;
      links++;
      const pathname = decodeURIComponent(url.pathname);
      paths.add(pathname);
      const dest = target(pathname);
      if (!dest) errors.add(`${page} 링크 대상 누락 → ${href}`);
      else if (url.hash && dest.endsWith(".html") && !pathname.startsWith("/chapters/")) {
        const id = decodeURIComponent(url.hash.slice(1));
        if (!html(dest).includes(` id="${id}"`) && !html(dest).includes(` id='${id}'`))
          errors.add(`${page} 본문 위치 누락 → ${href}`);
      }
    } catch {
      errors.add(`${page} 잘못된 링크 → ${href}`);
    }
  }
  const project = projects.find(item => page === `/ax/projects/${item.slug}/`);
  for (const name of project?.files ?? []) {
    if (!paths.has(`/ax/${project.slug}/${name}`)) errors.add(`${page} 실습 파일 링크 누락 → ${name}`);
  }
}

if (errors.size) throw new Error(`check-ax: ${errors.size}개 오류\n${[...errors].join("\n")}`);
console.log(`check-ax: 페이지 ${pages.size}개, 내부 링크 ${links}개, 확인 문제 ${lessons.reduce((n, l) => n + l.quizzes.length, 0)}개를 검증했어요.`);
