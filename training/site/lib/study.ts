import { readFile } from "node:fs/promises";
import path from "node:path";
import { renderMarkdown } from "./markdown";

export async function pageText(area: "harness", slug: string) {
  return renderMarkdown(await readFile(path.join(process.cwd(), "content", area, slug + ".md"), "utf8"));
}

export async function projectText(slug: string) {
  const md = await readFile(path.join(process.cwd(), "public", "ax", slug, "lesson.md"), "utf8");
  const parts = md.split("<!-- practice -->");
  if (parts.length !== 2) throw new Error(`${slug} 교안에 실습 위치를 한 곳 표시해 주세요.`);
  return Promise.all(parts.map(part => renderMarkdown(part)));
}

export async function lessonText(slug: string) {
  const md = await readFile(path.join(process.cwd(), "content", "ax", slug + ".md"), "utf8");
  const parts = md.split("<!-- visual -->");
  if (parts.length !== 2) throw new Error(`${slug} 수업의 도해 위치를 확인하세요.`);
  const [introMd, restMd] = parts;
  const practiceMarker = restMd.search(/^## Tier 1\b/m);
  const theoryMd = practiceMarker === -1 ? restMd : restMd.slice(0, practiceMarker);
  const practiceMd = practiceMarker === -1 ? "" : restMd.slice(practiceMarker);
  return Promise.all([renderMarkdown(introMd), renderMarkdown(theoryMd), renderMarkdown(practiceMd)]);
}
