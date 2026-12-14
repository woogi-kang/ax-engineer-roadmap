// 정적 내보내기 결과만 읽어요. 외부 사이트에는 요청하지 않아요.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { lessons, projects, advanced } = require("../lib/ax.ts");
const { scenarios } = require("../lib/ax-scenarios.ts");
const out = path.resolve(import.meta.dirname, "../out");
const pages = new Set(["/cases/", "/roadmap/", "/tips/", "/ax/", "/ax/lab/", "/ax/first-week/", "/ax/scenarios/", "/library/templates/company-environment/"]);
const errors = new Set();
const origin = "https://site.invalid";
let links = 0;

for (const [items, minimum, prefix] of [
  [lessons, 15, "/ax/"],
  [scenarios, 8, "/ax/scenarios/"],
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
function html(file) {
  if (!cache.has(file)) cache.set(file, fs.readFileSync(file, "utf8").replace(/<script\b[^>]*>[\s\S]*?<\/script>|<!--[\s\S]*?-->/gi, ""));
  return cache.get(file);
}

for (const page of pages) {
  const file = target(page);
  if (!file) {
    errors.add(`${page} 페이지 누락`);
    continue;
  }
  const body = html(file);
  // 옆 목차에 있는 링크가 본문 누락을 가리지 않게 목록은 main 안에서만 검사해요.
  const main = body.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1] ?? "";
  const lesson = lessons.find(item => page === `/ax/${item.slug}/`);
  if (lesson) {
    if (!main.includes(`/research/hiring-signals.md#${lesson.jobId.toLowerCase()}`) ||
        !main.includes(`/library/${lesson.caseId.startsWith("F") ? "failures" : "public"}/${lesson.caseId}/`))
      errors.add(page + " 사례 또는 채용공고 기록 누락");
    const article = main.match(/<article\b[^>]*class="ax-reading"[^>]*>([\s\S]*?)<\/article>/)?.[1] ?? "";
    if (!article.includes("ax-graphic") || !article.includes('class="prose"') ||
        !/<(?:input|button|select)\b/.test(article)) errors.add(page + " 실습 도해 또는 교안 누락");
    const prose = article.replace(/<(pre|code)\b[^>]*>[\s\S]*?<\/\1>/g, "");
    if (prose.includes("**")) errors.add(page + " 강조 표시가 글자로 남았어요.");
    if (!main.includes(lesson.practice) || !main.includes('/ax/projects/' + lesson.project + '/'))
      errors.add(page + " 강의별 프로젝트 안내 누락");
    const quiz = main.match(/<section\b[^>]*aria-labelledby="check"[^>]*>([\s\S]*?)<\/section>/)?.[1] ?? "";
    const { question, table, options, correct, feedback } = lesson.quiz;
    if (!quiz.includes(question) || (quiz.match(/<button\b/g) ?? []).length !== options.length ||
        !options.every(option => quiz.includes(option)) || (table && !table.flat().every(cell => quiz.includes(cell))))
      errors.add(`${page} 확인 문제, 자료 또는 선택지 누락`);
    if (!options[correct] || new Set(options).size !== options.length ||
        feedback.length !== options.length || new Set(feedback).size !== options.length ||
        feedback.some(text => !text.trim()))
      errors.add(page + " 확인 문제의 정답과 선택지별 해설을 확인하세요.");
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
  if (page === "/ax/" || page === "/ax/scenarios/") {
    const required = page === "/ax/"
      ? ["/ax/first-week/", "/ax/scenarios/", "/ax/lab/", "/library/templates/company-environment/", ...lessons.map(l => `/ax/${l.slug}/`)]
      : scenarios.map(s => `/ax/scenarios/${s.slug}/`);
    for (const href of required) if (!main.includes(`href="${href}"`)) errors.add(`${page} 목록 누락 → ${href}`);
  }
  const scenario = scenarios.find(item => page === `/ax/scenarios/${item.slug}/`);
  if (scenario) {
    for (const href of [`/ax/${scenario.lesson}/`, `/ax/projects/${scenario.project}/`]) {
      if (!main.includes(`href="${href}"`)) errors.add(`${page} 실습 연결 누락 → ${href}`);
    }
  }
  const project = projects.find(item => page === `/ax/projects/${item.slug}/`);
  for (const name of project?.files ?? []) {
    if (!paths.has(`/ax/${project.slug}/${name}`)) errors.add(`${page} 실습 파일 링크 누락 → ${name}`);
  }
}

if (errors.size) throw new Error(`check-ax: ${errors.size}개 오류\n${[...errors].join("\n")}`);
console.log(`check-ax: 페이지 ${pages.size}개, 내부 링크 ${links}개, 확인 문제 ${lessons.length}개를 검증했어요.`);
