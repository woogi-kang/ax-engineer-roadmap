// 정적 빌드 결과(out/)의 SEO 필수 요소(sitemap, feed, robots, headers, canonical, OG, JSON-LD)를 검증해요.
import fs from "node:fs";
import path from "node:path";

const SITE = path.resolve(import.meta.dirname, "..");
const OUT = path.join(SITE, "out");
const ORIGIN = "https://axroadmap.com";
// 도입 시뮬레이션은 학습자가 써 보기 전이라 모두 noindex예요.
const SIMS = [
  "ai-call", "review-reply", "silent-job", "gauge", "data-path", "consent", "report-number",
  "tool-usage", "call-queue", "budget-year", "coa-check", "acceptance", "log-request", "order-count",
  "doc-access", "ai-interview", "fake-ruling", "auto-order", "work-order", "restore-drill", "ad-face",
];
const NOINDEX_ROUTES = new Set(["/tips/harness/", "/ax/sim/", ...SIMS.map((s) => `/ax/sim/${s}/`)]);
const SKIP_DIRS = new Set(["404", "_not-found", "decks", "projects"]);

const errors = [];

for (const reqFile of ["sitemap.xml", "feed.xml", "robots.txt", "_headers", "og-default.png"]) {
  const full = path.join(OUT, reqFile);
  if (!fs.existsSync(full) || fs.statSync(full).size === 0) {
    errors.push(`필수 SEO 파일 누락: ${reqFile}`);
  }
}

const robots = fs.existsSync(path.join(OUT, "robots.txt"))
  ? fs.readFileSync(path.join(OUT, "robots.txt"), "utf8")
  : "";
if (!robots.includes(`Sitemap: ${ORIGIN}/sitemap.xml`)) {
  errors.push("robots.txt에 Sitemap 지시문이 없어요.");
}

const sitemapXml = fs.existsSync(path.join(OUT, "sitemap.xml"))
  ? fs.readFileSync(path.join(OUT, "sitemap.xml"), "utf8")
  : "";
const sitemapUrls = new Set(Array.from(sitemapXml.matchAll(/<loc>([^<]+)<\/loc>/g), (m) => m[1]));
if (sitemapUrls.size < 200) {
  errors.push(`sitemap.xml URL 수가 너무 적어요 (${sitemapUrls.size}개).`);
}

const feedXml = fs.existsSync(path.join(OUT, "feed.xml"))
  ? fs.readFileSync(path.join(OUT, "feed.xml"), "utf8")
  : "";
if (!feedXml.includes("<rss version=\"2.0\"") || !feedXml.includes("<item>")) {
  errors.push("feed.xml이 유효한 RSS 2.0 형식이 아니에요.");
}

const htmlFiles = fs
  .readdirSync(OUT, { recursive: true, withFileTypes: true })
  .filter((entry) => entry.isFile() && entry.name === "index.html")
  .map((entry) => path.relative(OUT, path.join(entry.parentPath, entry.name)).split(path.sep).join("/"));

let checked = 0;
let jsonLdCount = 0;

for (const rel of htmlFiles) {
  const firstSeg = rel.split("/")[0];
  if (SKIP_DIRS.has(firstSeg)) continue;

  const route = rel === "index.html" ? "/" : `/${rel.replace(/\/index\.html$/, "/")}`;
  const expectedUrl = `${ORIGIN}${route}`;
  const html = fs.readFileSync(path.join(OUT, rel), "utf8");

  if (NOINDEX_ROUTES.has(route)) {
    if (sitemapUrls.has(expectedUrl)) {
      errors.push(`noindex 페이지가 sitemap.xml에 포함됐어요: ${route}`);
    }
    if (!/<meta\s+name="robots"\s+content="[^"]*noindex/i.test(html)) {
      errors.push(`noindex 메타 태그 누락: ${route}`);
    }
    continue;
  }

  checked++;
  if (!sitemapUrls.has(expectedUrl)) {
    errors.push(`sitemap.xml 누락: ${expectedUrl}`);
  }

  if (!/<title>[^<]+<\/title>/i.test(html)) {
    errors.push(`<title> 누락: ${route}`);
  }

  const desc = /<meta\s+name="description"\s+content="([^"]*)"/i.exec(html)?.[1]?.trim();
  if (!desc) {
    errors.push(`meta description 누락: ${route}`);
  }

  const canonical = /<link\s+rel="canonical"\s+href="([^"]+)"/i.exec(html)?.[1];
  if (canonical !== expectedUrl) {
    errors.push(`canonical 불일치 (${route}): 기대=${expectedUrl}, 실제=${canonical ?? "없음"}`);
  }

  for (const prop of ["og:title", "og:description", "og:url", "og:image"]) {
    if (!new RegExp(`<meta\\s+property="${prop}"\\s+content="[^"]+"`, "i").test(html)) {
      errors.push(`${prop} 누락: ${route}`);
    }
  }

  const ogImage = /<meta\s+property="og:image"\s+content="([^"]+)"/i.exec(html)?.[1];
  if (ogImage?.startsWith(ORIGIN + "/")) {
    const imgRel = decodeURIComponent(ogImage.slice(ORIGIN.length + 1));
    if (!fs.existsSync(path.join(OUT, imgRel))) {
      errors.push(`og:image 파일 누락 (${route}): ${imgRel}`);
    }
  }

  if (!/<meta\s+name="twitter:card"\s+content="summary_large_image"/i.test(html)) {
    errors.push(`twitter:card 누락: ${route}`);
  }

  const ldBlocks = Array.from(
    html.matchAll(/<script\s+type="application\/ld\+json">([\s\S]*?)<\/script>/gi),
    (m) => m[1],
  );
  if (ldBlocks.length === 0) {
    errors.push(`JSON-LD 누락: ${route}`);
  } else {
    for (const raw of ldBlocks) {
      try {
        JSON.parse(raw);
        jsonLdCount++;
      } catch (err) {
        errors.push(`JSON-LD 파싱 오류 (${route}): ${err.message}`);
      }
    }
  }
}

for (const url of sitemapUrls) {
  if (!url.startsWith(ORIGIN + "/")) {
    errors.push(`sitemap.xml 도메인 불일치: ${url}`);
    continue;
  }
  const rel = url.slice(ORIGIN.length + 1);
  const target = rel === "" ? path.join(OUT, "index.html") : path.join(OUT, rel, "index.html");
  if (!fs.existsSync(target)) {
    errors.push(`sitemap.xml에 존재하지 않는 페이지 포함: ${url}`);
  }
}

if (errors.length) {
  console.error(`check-seo: ${errors.length}개 오류\n` + errors.slice(0, 40).map((e) => `  - ${e}`).join("\n"));
  process.exit(1);
}

console.log(`check-seo: 색인 페이지 ${checked}개, sitemap ${sitemapUrls.size}개, JSON-LD ${jsonLdCount}개, RSS/robots/_headers/OG 이미지 모두 검증했어요.`);
