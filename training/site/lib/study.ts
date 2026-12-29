import { readFile } from "node:fs/promises";
import path from "node:path";
import { rehypeLesson } from "./lesson";
import { renderMarkdown } from "./markdown";
import { rehypeCmdOut } from "./study-out";

export async function pageText(area: "harness", slug: string) {
  return renderMarkdown(await readFile(path.join(process.cwd(), "content", area, slug + ".md"), "utf8"));
}

/** 큰 제목(##) 하나와 그 아래 글이에요. title은 글 속 코드가 들어간 HTML이에요. fold면 접힌 줄로 보여 줘요. */
export type StudySection = { id: string; title: string; html: string; fold: boolean };

const FOLD = "<!-- 접기 -->";

/** 교안을 큰 제목마다 나눠요. 제목 바로 위에 접기 표시(FOLD)가 있으면 그 절은 접어 둬요. */
function sections(html: string): StudySection[] {
  const parts = `\n${html}`.split(/(?=<h2 id=")/);
  if (parts[0].split("<!--").some((s, i) => (i ? s.slice(s.indexOf("-->") + 3) : s).trim())) throw new Error("교안은 ## 제목으로 시작해요.");
  return parts.slice(1).map((part, i) => {
    const m = /^<h2 id="([^"]*)">([\s\S]*?)<\/h2>/.exec(part)!;
    const body = part.slice(m[0].length).replaceAll(FOLD, "").replace(/<hr>/g, "").trim();
    return { id: m[1], title: m[2], html: body, fold: parts[i].trimEnd().endsWith(FOLD) };
  });
}

const render = (md: string) => renderMarkdown(md, undefined, [rehypeLesson, rehypeCmdOut]);

export async function projectText(slug: string) {
  const md = await readFile(path.join(process.cwd(), "public", "ax", slug, "lesson.md"), "utf8");
  const parts = md.split("<!-- practice -->");
  if (parts.length !== 2) throw new Error(`${slug} 교안에 실습 위치를 한 곳 표시해 주세요.`);
  const [before, after] = await Promise.all(parts.map(render));
  return { before: sections(before), after: sections(after) };
}

/**
 * AX 강의 글을 화면 순서대로 나눠요.
 * intro는 도해 앞의 첫 절, bridge는 도해 바로 뒤에 이어지는 글, main은 펼쳐 두는 절,
 * more는 접어 두는 절, practice는 접어 두는 실습(Tier)이에요.
 */
export async function lessonText(slug: string) {
  const md = await readFile(path.join(process.cwd(), "content", "ax", slug + ".md"), "utf8");
  const parts = md.split("<!-- visual -->");
  if (parts.length !== 2) throw new Error(`${slug} 수업의 도해 위치를 확인하세요.`);
  const [introHtml, restHtml] = await Promise.all(parts.map(render));
  const [intro] = sections(introHtml);
  const at = restHtml.search(/<h2 id="/);
  const bridge = (at < 0 ? restHtml : restHtml.slice(0, at)).replaceAll(FOLD, "").replace(/<hr>/g, "").trim();
  const rest = sections(at < 0 ? "" : `${restHtml.slice(0, at).includes(FOLD) ? FOLD : ""}${restHtml.slice(at)}`);
  const tier = rest.findIndex((s) => /^Tier 1\b/.test(s.title));
  const theory = tier < 0 ? rest : rest.slice(0, tier);
  const later = tier < 0 ? [] : rest.slice(tier);
  // 공식 문서 같은 참고 절은 실습이 아니라 이론 쪽에 붙여요
  const practice = later.filter((s) => /^Tier /.test(s.title));
  const refs = later.filter((s) => !/^Tier /.test(s.title));
  return { intro, bridge, main: theory.slice(0, 1), more: [...theory.slice(1), ...refs], practice };
}
