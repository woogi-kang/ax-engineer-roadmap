// 정적 빌드 결과(out/)를 기반으로 기술 SEO 점수와 키워드별 검색 노출 준비도(0~100점)를 계산해요.
import fs from "node:fs";
import path from "node:path";
import { parse } from "parse5";

const SITE = path.resolve(import.meta.dirname, "..");
const OUT = path.join(SITE, "out");
const ORIGIN = "https://axroadmap.com";

function attr(node, name) {
  return node.attrs?.find((a) => a.name === name)?.value ?? "";
}

function collectText(node, skipTags = new Set(["script", "style"])) {
  if (!node) return "";
  if (node.nodeName === "#text") return node.value ?? "";
  if (node.tagName && skipTags.has(node.tagName)) return "";
  let out = "";
  for (const child of node.childNodes ?? []) {
    const part = collectText(child, skipTags);
    if (part) out += (out ? " " : "") + part;
  }
  return out;
}

function walk(node, visit) {
  visit(node);
  for (const child of node.childNodes ?? []) walk(child, visit);
}

function loadPages() {
  const files = fs
    .readdirSync(OUT, { recursive: true, withFileTypes: true })
    .filter((e) => e.isFile() && e.name === "index.html")
    .map((e) => path.relative(OUT, path.join(e.parentPath, e.name)).split(path.sep).join("/"));

  const pages = [];
  for (const rel of files) {
    const seg = rel.split("/")[0];
    if (seg === "404" || seg === "_not-found" || seg === "decks") continue;
    const route = rel === "index.html" ? "/" : `/${rel.replace(/\/index\.html$/, "/")}`;
    if (route === "/tips/harness/") continue;

    const doc = parse(fs.readFileSync(path.join(OUT, rel), "utf8"));
    let title = "";
    let description = "";
    let keywords = "";
    let canonical = "";
    let ogTitle = "";
    let ogImage = "";
    let twitterCard = "";
    let mainNode = null;
    const jsonLdTypes = [];

    walk(doc, (node) => {
      if (node.tagName === "title" && !title) {
        title = collectText(node, new Set()).trim();
      } else if (node.tagName === "meta") {
        const name = attr(node, "name").toLowerCase();
        const prop = attr(node, "property").toLowerCase();
        const content = attr(node, "content");
        if (name === "description") description = content;
        else if (name === "keywords") keywords = content;
        else if (name === "twitter:card") twitterCard = content;
        else if (prop === "og:title") ogTitle = content;
        else if (prop === "og:image") ogImage = content;
      } else if (node.tagName === "link" && attr(node, "rel").toLowerCase() === "canonical") {
        canonical = attr(node, "href");
      } else if (node.tagName === "main" && !mainNode) {
        mainNode = node;
      } else if (node.tagName === "script" && attr(node, "type").toLowerCase() === "application/ld+json") {
        const raw = collectText(node, new Set());
        try {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed["@graph"])) {
            for (const item of parsed["@graph"]) if (item["@type"]) jsonLdTypes.push(item["@type"]);
          } else if (parsed["@type"]) {
            jsonLdTypes.push(parsed["@type"]);
          }
        } catch {}
      }
    });

    let h1 = "";
    if (mainNode) {
      walk(mainNode, (node) => {
        if (node.tagName === "h1" && !h1) {
          h1 = collectText(node).replace(/\s+/g, " ").trim();
        }
      });
    }
    const body = mainNode ? collectText(mainNode).replace(/\s+/g, " ").trim() : "";

    pages.push({
      route,
      title,
      description,
      keywords,
      canonical,
      ogTitle,
      ogImage,
      twitterCard,
      h1,
      body,
      jsonLdTypes,
    });
  }
  return pages;
}

const KEYWORDS = [
  // 1. 핵심 직무 · 로드맵
  { group: "핵심 직무·로드맵", query: "AX 엔지니어 로드맵", tokens: ["AX", "엔지니어", "로드맵"], target: "/roadmap/" },
  { group: "핵심 직무·로드맵", query: "AI 엔지니어 로드맵", tokens: ["AI", "엔지니어", "로드맵"], target: "/" },
  { group: "핵심 직무·로드맵", query: "AX 엔지니어 역할", tokens: ["AX", "엔지니어", "역할"], target: "/roadmap/role-model/" },
  { group: "핵심 직무·로드맵", query: "AX 엔지니어란", tokens: ["AX", "엔지니어란"], target: "/ax-engineer/" },
  { group: "핵심 직무·로드맵", query: "AX 엔지니어 시작하기", tokens: ["AX", "엔지니어", "시작"], target: "/start/" },

  // 2. AX 엔지니어링 · 아키텍처
  { group: "AX 엔지니어링·실무", query: "AI 업무 자동화", tokens: ["AI", "업무", "자동화"], target: "/ax/automation/" },
  { group: "AX 엔지니어링·실무", query: "사내 지식 검색 RAG", tokens: ["지식", "검색", "RAG"], target: "/ax/knowledge/" },
  { group: "AX 엔지니어링·실무", query: "AI 에이전트 MCP", tokens: ["에이전트", "MCP"], target: "/ax/agents/" },
  { group: "AX 엔지니어링·실무", query: "LLM 평가 Eval", tokens: ["LLM", "평가", "Eval"], target: "/ax/models/" },
  { group: "AX 엔지니어링·실무", query: "로컬 LLM 기업 도입", tokens: ["로컬", "LLM", "기업"], target: "/ax/local/" },
  { group: "AX 엔지니어링·실무", query: "AI 에이전트 하네스", tokens: ["에이전트", "하네스"], target: "/tips/" },
  { group: "AX 엔지니어링·실무", query: "기업 AI 아키텍처 설계", tokens: ["AI", "설계", "GPU"], target: "/ax/lab/" },

  // 3. 사례 · 리스크 · 템플릿
  { group: "사례·리스크·템플릿", query: "기업 AI 도입 사례", tokens: ["공개", "AX", "사례"], target: "/library/public/" },
  { group: "사례·리스크·템플릿", query: "AI 도입 실패 사례", tokens: ["AI", "실패", "사례"], target: "/library/failures/" },
  { group: "사례·리스크·템플릿", query: "AX 업무 설계 사례", tokens: ["업무", "설계", "사례"], target: "/library/" },
  { group: "사례·리스크·템플릿", query: "AX 실무 템플릿", tokens: ["AX", "실무", "템플릿"], target: "/library/templates/" },

  // 4. 채용 · 용어 사전
  { group: "채용·용어", query: "AX 엔지니어 채용 현황", tokens: ["AX", "채용", "현황"], target: "/library/jobs/" },
  { group: "채용·용어", query: "AX 용어 사전", tokens: ["AX", "용어", "사전"], target: "/glossary/" },

  // 5. 개발 기초 무료 강의 (롱테일 유입)
  { group: "개발 기초(롱테일)", query: "개발 기초 무료 강의", tokens: ["개발", "기초", "강의"], target: "/lectures/" },
  { group: "개발 기초(롱테일)", query: "파이썬 기초 강의", tokens: ["파이썬", "기초", "강의"], target: "/lectures/python/" },
  { group: "개발 기초(롱테일)", query: "SQL 기초 강의", tokens: ["SQL", "기초", "강의"], target: "/lectures/sql/" },
  { group: "개발 기초(롱테일)", query: "Docker 강의", tokens: ["Docker", "강의"], target: "/lectures/docker-database/" },
  { group: "개발 기초(롱테일)", query: "React 기초 강의", tokens: ["React", "기초", "강의"], target: "/lectures/react/" },
  { group: "개발 기초(롱테일)", query: "Next.js 강의", tokens: ["Next.js", "강의"], target: "/lectures/nextjs/" },
  { group: "개발 기초(롱테일)", query: "Git 강의", tokens: ["Git", "강의"], target: "/lectures/terminal-git/" },
  { group: "개발 기초(롱테일)", query: "프롬프트 엔지니어링 강의", tokens: ["프롬프트", "엔지니어링", "강의"], target: "/lectures/llm-prompting/" },
  { group: "개발 기초(롱테일)", query: "RAG 강의", tokens: ["RAG", "강의"], target: "/lectures/rag/" },
  { group: "개발 기초(롱테일)", query: "MCP 강의", tokens: ["MCP", "강의"], target: "/lectures/mcp/" },
  { group: "개발 기초(롱테일)", query: "로컬 LLM 강의", tokens: ["로컬", "LLM", "강의"], target: "/lectures/local-llm/" },
  { group: "개발 기초(롱테일)", query: "React 컴포넌트 강의", tokens: ["React", "컴포넌트"], target: "/chapters/85-react-components/" },
];

function tokenMatchRatio(text, tokens) {
  const hay = text.toLowerCase();
  const hit = tokens.filter((t) => hay.includes(t.toLowerCase())).length;
  return hit / tokens.length;
}

const pages = loadPages();
const byRoute = new Map(pages.map((p) => [p.route, p]));

const hasSitemap = fs.existsSync(path.join(OUT, "sitemap.xml"));
const hasFeed = fs.existsSync(path.join(OUT, "feed.xml"));
const hasHeaders = fs.existsSync(path.join(OUT, "_headers"));
const hasOgDefault = fs.existsSync(path.join(OUT, "og-default.png"));
const robotsTxt = fs.readFileSync(path.join(OUT, "robots.txt"), "utf8");
const hasSitemapInRobots = robotsTxt.includes("Sitemap: https://axroadmap.com/sitemap.xml");

const uniqueTitles = new Set(pages.map((p) => p.title)).size;
const uniqueDescs = new Set(pages.map((p) => p.description)).size;
const validCanonicals = pages.filter((p) => p.canonical === `${ORIGIN}${p.route}`).length;
const validOg = pages.filter((p) => p.ogTitle && p.ogImage && p.twitterCard === "summary_large_image").length;
const withJsonLd = pages.filter((p) => p.jsonLdTypes.length >= 2).length;
const withH1 = pages.filter((p) => p.h1.length > 0).length;

const techBreakdown = [
  { name: "크롤링·색인 인프라 (sitemap/robots/RSS/_headers)", score: (hasSitemap ? 6 : 0) + (hasSitemapInRobots ? 4 : 0) + (hasFeed ? 5 : 0) + (hasHeaders ? 5 : 0), max: 20 },
  { name: "고유 Title & Meta Description 품질", score: Math.round((uniqueTitles / pages.length) * 10 + (uniqueDescs / pages.length) * 10), max: 20 },
  { name: "Canonical URL 정합성 (전 페이지)", score: Math.round((validCanonicals / pages.length) * 15), max: 15 },
  { name: "Open Graph · Twitter Card · 기본 OG 이미지", score: Math.round((validOg / pages.length) * 12) + (hasOgDefault ? 3 : 0), max: 15 },
  { name: "구조화 데이터 (JSON-LD 다중 스키마)", score: Math.round((withJsonLd / pages.length) * 20), max: 20 },
  { name: "시맨틱 H1 & 본문 구조", score: Math.round((withH1 / pages.length) * 10), max: 10 },
];
const techTotal = techBreakdown.reduce((s, x) => s + x.score, 0);

console.log("=== 1. 기술 SEO 종합 점수 ===");
for (const b of techBreakdown) {
  console.log(`- ${b.name}: ${b.score} / ${b.max}`);
}
console.log(`총점: ${techTotal} / 100 (대상 페이지 ${pages.length}개, 고유 title ${uniqueTitles}개, 고유 description ${uniqueDescs}개)\n`);

console.log("=== 2. 키워드별 검색 노출 준비도 (0~100점) ===");
const results = [];
for (const kw of KEYWORDS) {
  const page = byRoute.get(kw.target);
  if (!page) {
    results.push({ ...kw, score: 0, missing: ["target page missing"], clusterCount: 0 });
    continue;
  }
  const titleRatio = tokenMatchRatio(page.title, kw.tokens);
  const h1Ratio = tokenMatchRatio(page.h1, kw.tokens);
  const descRatio = tokenMatchRatio(`${page.description} ${page.keywords}`, kw.tokens);
  const bodyRatio = tokenMatchRatio(page.body, kw.tokens);
  const clusterCount = pages.filter((p) => tokenMatchRatio(`${p.title} ${p.description} ${p.h1}`, kw.tokens) >= 0.66).length;

  const sPage = 20;
  const sTitle = Math.round(titleRatio * 20);
  const sH1 = Math.round(h1Ratio * 15);
  const sDesc = Math.round(descRatio * 15);
  const sAuthority = Math.min(15, Math.round(bodyRatio * 8 + Math.min(clusterCount, 7)));
  const sTech = (page.canonical === `${ORIGIN}${page.route}` ? 5 : 0) + (page.ogImage ? 5 : 0) + (page.jsonLdTypes.length >= 2 ? 5 : 0);
  const score = sPage + sTitle + sH1 + sDesc + sAuthority + sTech;

  const gaps = [];
  if (titleRatio < 1) gaps.push(`title(${Math.round(titleRatio * 100)}%)`);
  if (h1Ratio < 1) gaps.push(`h1(${Math.round(h1Ratio * 100)}%)`);
  if (descRatio < 1) gaps.push(`desc/kw(${Math.round(descRatio * 100)}%)`);
  results.push({ ...kw, score, clusterCount, gaps, title: page.title, h1: page.h1 });
}

for (const r of results) {
  const gapText = r.gaps?.length ? ` | 보완 여지: ${r.gaps.join(", ")}` : "";
  console.log(`[${String(r.score).padStart(3, " ")}점] (${r.group}) "${r.query}" → ${r.target} (클러스터 ${r.clusterCount}p)${gapText}`);
}

const avgKw = Math.round(results.reduce((s, r) => s + r.score, 0) / results.length);
console.log(`\n키워드 평균 준비도: ${avgKw} / 100 (${results.length}개 키워드)`);
