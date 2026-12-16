// 기본 Open Graph 이미지(public/og-default.png, 1200x630)를 생성해요.
// 문구나 색을 바꿀 때 이 스크립트를 수정하고 실행해요: node scripts/generate-og.mjs
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const SITE = path.resolve(import.meta.dirname, "..");
const OUT = path.join(SITE, "public", "og-default.png");

const PRETENDARD_CSS = `file://${path.join(SITE, "node_modules/pretendard/dist/web/variable/pretendardvariable.css")}`;
const JB_MONO_WOFF2 = `file://${path.join(SITE, "node_modules/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2")}`;

const LOGO_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 11 64 42" fill="none" aria-hidden="true">
  <path fill="#2563EB" d="M11.75 11H64L56 53H0Z"/>
  <path fill="#FFFFFF" d="M5.5 46L20.9 18H27.7L35.7 32.8L32.1 39.2L24.15 25.25L19.58 33.55H31.8L28 39.75H16.16L12.72 46Z"/>
  <path fill="#FFFFFF" d="M32 46L40.9 32.45L36.3 24.15L40.4 18L44.8 26.2L50.2 18H57.7L48.08 32.3L53.99 46H46.94L44.15 38.85L39.5 46Z"/>
  <path fill="#A5C8FF" d="M22.1 46L40.1 18H47.7L29.7 46Z"/>
</svg>`;

const html = `<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <link rel="stylesheet" href="${PRETENDARD_CSS}" />
  <style>
    @font-face {
      font-family: "JetBrains Mono";
      src: url("${JB_MONO_WOFF2}") format("woff2");
      font-weight: 100 900;
      font-style: normal;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 1200px;
      height: 630px;
      overflow: hidden;
      font-family: "Pretendard Variable", "Pretendard", -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    body {
      background: #0C1322;
      color: #FFFFFF;
      position: relative;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 54px 72px 52px;
    }
    .slash-1 {
      position: absolute;
      right: 72px;
      top: -80px;
      width: 150px;
      height: 820px;
      background: linear-gradient(180deg, #3B82F6 0%, #1D4ED8 60%, #10B981 100%);
      transform: skewX(-24deg);
      opacity: 0.92;
      box-shadow: -20px 0 80px rgba(59, 130, 246, 0.35);
    }
    .slash-2 {
      position: absolute;
      right: -56px;
      top: -80px;
      width: 92px;
      height: 820px;
      background: rgba(147, 197, 253, 0.14);
      transform: skewX(-24deg);
    }
    .glow {
      position: absolute;
      left: -100px;
      top: -120px;
      width: 720px;
      height: 720px;
      background: radial-gradient(circle, rgba(37, 99, 235, 0.24) 0%, transparent 70%);
    }
    .top {
      position: relative;
      z-index: 2;
      display: flex;
      align-items: center;
      gap: 20px;
    }
    .top svg {
      width: 82px;
      height: 54px;
    }
    .audience {
      display: inline-flex;
      align-items: center;
      padding: 9px 22px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.2);
      border: 1.5px solid rgba(147, 197, 253, 0.45);
      color: #DBEAFE;
      font-size: 27px;
      font-weight: 700;
      letter-spacing: -0.015em;
    }
    .main {
      position: relative;
      z-index: 2;
      max-width: 900px;
    }
    h1 {
      font-size: 96px;
      font-weight: 900;
      line-height: 1.1;
      letter-spacing: -0.04em;
      color: #FFFFFF;
    }
    h1 .hl {
      display: block;
      background: linear-gradient(90deg, #93C5FD 0%, #60A5FA 50%, #6EE7B7 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .sub {
      margin-top: 24px;
      font-size: 34px;
      font-weight: 500;
      letter-spacing: -0.02em;
      color: #CBD5E1;
    }
    .bottom {
      position: relative;
      z-index: 2;
      display: flex;
      align-items: center;
      gap: 20px;
    }
    .domain {
      font-family: "JetBrains Mono", monospace;
      font-size: 34px;
      font-weight: 800;
      color: #FFFFFF;
    }
    .sep {
      color: #475569;
      font-size: 30px;
    }
    .meta {
      font-size: 28px;
      font-weight: 700;
      color: #6EE7B7;
    }
  </style>
</head>
<body>
  <div class="glow"></div>
  <div class="slash-1"></div>
  <div class="slash-2"></div>
  <div class="top">
    ${LOGO_SVG}
    <span class="audience">개발자 · 비개발자 모두를 위한</span>
  </div>
  <div class="main">
    <h1>AX 자동화 엔지니어<span class="hl">무료 실무 로드맵</span></h1>
    <p class="sub">AI 업무 자동화 · 개발 기초 · 브라우저 즉시 실습</p>
  </div>
  <div class="bottom">
    <span class="domain">axroadmap.com</span>
    <span class="sep">·</span>
    <span class="meta">무료 공개 · 로그인 없음</span>
  </div>
</body>
</html>
`;

const tmpFile = path.join(os.tmpdir(), `axroadmap-og-${process.pid}.html`);
fs.writeFileSync(tmpFile, html, "utf8");

const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 1200, height: 630 },
    deviceScaleFactor: 1,
  });
  await page.goto(`file://${tmpFile}`, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(150);
  await page.screenshot({ path: OUT, type: "png" });
  console.log("generated", path.relative(SITE, OUT));
} finally {
  await browser.close();
  fs.rmSync(tmpFile, { force: true });
}
