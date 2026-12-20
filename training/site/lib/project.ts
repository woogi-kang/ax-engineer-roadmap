// 미니 프로젝트 README(training/projects/<dir>/README.md)를 사이트 화면의 칸으로 나눠요.
// README는 GitHub에서도 그대로 읽히게 두고, 사이트는 "## 제목"마다 잘라 칸을 따로 그려요.
import fs from "node:fs";
import path from "node:path";
import { ROOT } from "./content";
import { mapRepoLink, renderMarkdown } from "./markdown";
import { renderInline } from "./inline";

/** README에 이 순서로 있어야 하는 절이에요. 없거나 순서가 다르면 빌드를 멈춰요. */
export const PROJECT_SECTIONS = ["완성하면", "준비", "단계", "마무리 체크리스트", "더 해 보기", "예시 답안"] as const;

export type ProjectStep = { title: string; html: string };
export type ProjectText = {
  lede: string;
  done: string;
  prep: string;
  steps: ProjectStep[];
  checklist: string[];
  more: string;
  answer: string;
};

/** 시작 파일과 예시 답안 파일 이름. 사이트는 public/projects/<dir>/에 복사한 것을 내려받게 해요. */
export function projectFiles(dir: string, kind: "starter" | "solution") {
  const base = path.join(ROOT, "projects", dir, kind);
  if (!fs.existsSync(base)) return [];
  // 내려받기 주소에 그대로 들어가니 영문, 숫자, 점, 밑줄, 붙임표로 된 이름만 받아요
  return fs
    .readdirSync(base)
    .filter((f) => fs.statSync(path.join(base, f)).isFile())
    .map((f) => {
      if (!/^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(f)) throw new Error(`projects/${dir}/${kind}/${f}: 파일 이름은 영문, 숫자, ., _, -만 써요`);
      return f;
    })
    .sort();
}

/** "## " 같은 제목 줄에서 글을 나눠요. 코드 블록(```) 안의 줄은 제목으로 보지 않아요. */
function splitAt(md: string, mark: string) {
  const parts: string[] = [""];
  let fence = false;
  for (const line of md.split("\n")) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence;
    if (!fence && line.startsWith(mark)) parts.push(line.slice(mark.length));
    else parts[parts.length - 1] += (parts[parts.length - 1] ? "\n" : "") + line;
  }
  return parts;
}

export async function projectText(dir: string): Promise<ProjectText> {
  const rel = `projects/${dir}`;
  let md = fs.readFileSync(path.join(ROOT, rel, "README.md"), "utf8");
  md = md.replace(/<!-- curriculum:(\w+) -->[\s\S]*?<!-- \/curriculum:\1 -->\n?/g, "").replace(/^# .+\n+/m, "");
  md = md.trimEnd().replace(/(?:\n---\s*)+$/, "");
  const [head, ...rest] = splitAt(md, "## ");
  const sections = new Map<string, string>();
  for (const part of rest) {
    const nl = part.indexOf("\n");
    sections.set(part.slice(0, nl).trim(), part.slice(nl + 1).trim());
  }
  const names = [...sections.keys()];
  if (names.join("|") !== PROJECT_SECTIONS.join("|"))
    throw new Error(`${rel}/README.md의 절이 ${PROJECT_SECTIONS.join(", ")} 순서여야 해요(지금: ${names.join(", ")})`);

  const render = (s: string) => renderMarkdown(s, (h) => mapRepoLink(rel, h));
  const get = (name: (typeof PROJECT_SECTIONS)[number]) => sections.get(name) ?? "";

  const steps = await Promise.all(
    splitAt(get("단계"), "### ")
      .slice(1)
      .map(async (s) => {
        const nl = s.indexOf("\n");
        return { title: s.slice(0, nl).trim().replace(/^\d+\.\s*/, ""), html: await render(s.slice(nl + 1)) };
      }),
  );
  if (!steps.length) throw new Error(`${rel}/README.md: 단계에 "### 1. 제목"이 없어요`);

  const checklist = get("마무리 체크리스트")
    .split("\n")
    .map((l) => l.match(/^- \[ \] (.+)$/)?.[1])
    .filter((x): x is string => !!x)
    .map(renderInline);
  if (!checklist.length) throw new Error(`${rel}/README.md: 마무리 체크리스트는 "- [ ] 항목"으로 적어요`);

  // 맨 위 인용(>)은 화면 머리의 한 줄 설명으로 써요
  const lede = head.trim().replace(/^>\s?/gm, "").trim();
  return {
    lede: await render(lede),
    done: await render(get("완성하면")),
    prep: await render(get("준비")),
    steps,
    checklist,
    more: await render(get("더 해 보기")),
    answer: await render(get("예시 답안")),
  };
}
