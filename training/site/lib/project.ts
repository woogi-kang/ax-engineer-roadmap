// 미니 프로젝트 README(training/projects/<dir>/README.md)를 사이트 화면의 칸으로 나눠요.
// README는 GitHub에서도 그대로 읽히게 두고, 사이트는 "## 제목"마다 잘라 칸을 따로 그려요.
import fs from "node:fs";
import path from "node:path";
import { ROOT } from "./content";
import { publicImageSize } from "./image-size";
import { mapRepoLink, renderMarkdown, zipName } from "./markdown";
import { renderInline } from "./inline";
import displayData from "@/content/project-display.json";

/** README에 이 순서로 있어야 하는 절이에요. 없거나 순서가 다르면 빌드를 멈춰요. */
export const PROJECT_SECTIONS = ["완성하면", "준비", "단계", "마무리 체크리스트", "더 해 보기", "예시 답안"] as const;

/** 단계 하나. README에 굵은 라벨(**목표**: / **할 일** / **꼭 지킬 것** / **완료 기준**)이 있으면 칸으로 나눠요. */
export type ProjectStep = {
  title: string;
  goal: string;
  intro: string;
  todo: string;
  must: string;
  done: string;
  figs: string[];
  hint: string;
  review: string;
};
export type ProjectFig = { html: string; alt: string };
export type ProjectText = {
  lede: string;
  hero: ProjectFig | null;
  doneIntro: string;
  expect: string;
  outputs: string;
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
  // 점으로 시작하는 파일은 하나씩 받게 복사하지 않고 zip에만 담아요(scripts/copy-assets.mjs).
  // 나머지는 내려받기 주소에 그대로 들어가니 영문, 숫자, 점, 밑줄, 붙임표로 된 이름만 받아요
  return fs
    .readdirSync(base, { recursive: true, encoding: "utf8" })
    .filter((f) => !f.split(path.sep).some((part) => part.startsWith(".") || part === "__pycache__") && fs.statSync(path.join(base, f)).isFile())
    .map((name) => {
      const f = name.split(path.sep).join("/");
      if (!/^[A-Za-z0-9][A-Za-z0-9._-]*(?:\/[A-Za-z0-9][A-Za-z0-9._-]*)*$/.test(f)) throw new Error(`projects/${dir}/${kind}/${f}: 파일 이름은 영문, 숫자, ., _, -만 써요`);
      return f;
    })
    .sort();
}

/** "시작 파일 받기"가 주는 것. 파일이 둘 이상이면 starter 폴더 zip, 하나면 그 파일이에요. */
export function starterDownload(dir: string) {
  const files = projectFiles(dir, "starter");
  const zip = `/projects/${dir}/starter.zip`;
  if (fs.existsSync(path.join(ROOT, "site/public", zip))) return { href: zip, name: zipName(zip), zip: true };
  if (files.length > 1) throw new Error(`projects/${dir}/starter의 zip이 없어요. node scripts/copy-assets.mjs를 다시 돌려요`);
  return files.length ? { href: `/projects/${dir}/starter/${files[0]}`, name: files[0].split("/").at(-1)!, zip: false } : null;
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

const escAttr = (t: string) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

const sizeAttr = (src: string) => {
  const size = publicImageSize(src);
  return size ? ` width="${size.width}" height="${size.height}"` : "";
};

/** README의 그림 줄(![설명](./img/이름.png))을 그림 칸으로 바꿔요. 칸이 좁아 글자가 작게 보이니 누르면 새 창에 원본을 열어요. 파일이 아직 없으면 점선 자리로 보여 줘요. */
function figures(dir: string, md: string) {
  let fence = false;
  return md
    .split("\n")
    .map((line) => {
      if (/^\s*(```|~~~)/.test(line)) fence = !fence;
      const m = !fence && line.match(/^!\[([^\]]*)\]\(\.\/img\/([a-z0-9-]+)\.(png|jpg|webp)\)\s*$/);
      if (!m) return line;
      const [, alt, name, ext] = m;
      const file = path.join(ROOT, "projects", dir, "img", `${name}.${ext}`);
      const src = `/projects/${dir}/img/${name}.${ext}`;
      const cap = `<figcaption>${escAttr(alt)}</figcaption>`;
      if (fs.existsSync(file))
        return `<figure class="proj-fig" data-alt="${escAttr(alt)}"><a class="proj-fig-open" href="${src}" target="_blank" rel="noopener"><img src="${src}" alt="${escAttr(alt)}"${sizeAttr(src)} loading="lazy" /><span>새 창으로 크게 보기</span></a>${cap}</figure>`;
      return `<figure class="proj-fig proj-slot" data-alt="${escAttr(alt)}"><div class="proj-slot-box" role="img" aria-label="${escAttr(alt)} (그림 준비 중)"><b>그림 준비 중</b><code>${name}.${ext}</code></div>${cap}</figure>`;
    })
    .join("\n");
}

/** 굵은 라벨 줄에서 글을 나눠요. 라벨이 없는 앞부분은 ""에 담겨요. */
function splitLabels(md: string, labels: string[]) {
  const out = new Map<string, string>([["", ""]]);
  let cur = "";
  let fence = false;
  for (const line of md.split("\n")) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence;
    const m = !fence && line.match(/^\*\*([^*]+)\*\*:?\s*(.*)$/);
    if (m && labels.includes(m[1].trim())) {
      cur = m[1].trim();
      out.set(cur, (out.get(cur) ?? "") + (m[2] ? m[2] + "\n" : ""));
      continue;
    }
    out.set(cur, (out.get(cur) ?? "") + line + "\n");
  }
  return out;
}

/** 단계 글에서 그림, 힌트, 다시 볼 강의 줄을 따로 꺼내요. */
function pullStepParts(md: string) {
  const figs: string[] = [];
  const hints: string[] = [];
  let review = "";
  let rest = md;
  rest = rest.replace(/^<figure class="proj-fig[^\n]*<\/figure>$/gm, (f) => (figs.push(f), ""));
  rest = rest.replace(/^<details><summary>힌트<\/summary>[\s\S]*?^<\/details>\s*$/gm, (h) => (hints.push(h), ""));
  rest = rest.replace(/^다시 볼 강의:.*$/gm, (r) => ((review = r.replace(/^다시 볼 강의:\s*/, "")), ""));
  return { rest, figs, hints, review };
}

export async function projectText(dir: string): Promise<ProjectText> {
  const rel = `projects/${dir}`;
  let md = fs.readFileSync(path.join(ROOT, rel, "README.md"), "utf8");
  md = md.replace(/<!-- curriculum:(\w+) -->[\s\S]*?<!-- \/curriculum:\1 -->\n?/g, "").replace(/^# .+\n+/m, "");
  md = md.trimEnd().replace(/(?:\n---\s*)+$/, "");
  md = figures(dir, md);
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

  const steps: ProjectStep[] = await Promise.all(
    splitAt(get("단계"), "### ")
      .slice(1)
      .map(async (s) => {
        const nl = s.indexOf("\n");
        const title = s.slice(0, nl).trim().replace(/^\d+\.\s*/, "");
        const { rest, figs, hints, review } = pullStepParts(s.slice(nl + 1));
        const parts = splitLabels(rest, ["목표", "할 일", "꼭 지킬 것", "완료 기준"]);
        const part = async (k: string) => ((parts.get(k) ?? "").trim() ? render((parts.get(k) ?? "").trim()) : "");
        const goal = (parts.get("목표") ?? "").trim().split("\n")[0] ?? "";
        return {
          title,
          goal: goal ? renderInline(goal.replace(/\*\*/g, "")) : "",
          intro: await part(""),
          todo: await part("할 일"),
          must: await part("꼭 지킬 것"),
          done: await part("완료 기준"),
          figs,
          hint: hints.length ? await render(hints.join("\n\n")) : "",
          review: review ? await render(review) : "",
        };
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

  // 완성하면: 첫 그림은 화면 머리로, 기대 결과와 결과물은 따로 칸으로 그려요
  let doneMd = get("완성하면");
  let hero = null as ProjectFig | null;
  doneMd = doneMd.replace(/^<figure class="proj-fig[^\n]*<\/figure>$/m, (f) => {
    hero = { html: f, alt: f.match(/data-alt="([^"]*)"/)?.[1] ?? "" };
    return "";
  });
  const dp = splitLabels(doneMd, ["기대 결과", "결과물"]);
  const expectMd = (dp.get("기대 결과") ?? "").trim();
  return {
    lede: await render(lede),
    hero,
    doneIntro: (dp.get("") ?? "").trim() ? await render((dp.get("") ?? "").trim()) : "",
    expect: expectMd ? await render(expectMd) : "",
    outputs: (dp.get("결과물") ?? "").trim() ? await render((dp.get("결과물") ?? "").trim()) : "",
    prep: await render(get("준비")),
    steps,
    checklist,
    more: await render(get("더 해 보기")),
    answer: await render(get("예시 답안")),
  };
}

/** 화면에 접힌 채로 보이는 글(content/project-display.json). README와 어긋나면 빌드를 멈춰요. */
export type ProjectFile = { name: string; role: "받아요" | "채워요" | "새로 써요" | "고쳐요" };
export type ProjectRun = { label?: string; cmd: string; outLabel?: string; out: string };
export type ProjectDisplay = { lede: string; run: ProjectRun | null; steps: string[]; files: ProjectFile[]; more: boolean };
type RawDisplay = { lede: string; run: ProjectRun | null; steps: string[]; files: (string | string[])[]; more?: boolean };
const displays = displayData as Record<string, RawDisplay>;

/** 시작 파일과 예시 답안을 견줘 파일이 할 일을 정해요. */
function fileRole(dir: string, name: string): ProjectFile["role"] | null {
  const find = (kind: "starter" | "solution") => projectFiles(dir, kind).filter((f) => name.endsWith("/") ? f.startsWith(name) : f === name || f.endsWith("/" + name));
  const read = (kind: string, f: string) => fs.readFileSync(path.join(ROOT, "projects", dir, kind, f));
  const [given, answer] = [find("starter"), find("solution")];
  if (!given.length) return answer.length ? "새로 써요" : null;
  return answer.length && !read("starter", given[0]).equals(read("solution", answer[0])) ? "채워요" : "받아요";
}

export function projectDisplay(dir: string, stepCount: number): ProjectDisplay {
  const d = displays[dir];
  const fail = (why: string): never => { throw new Error(`content/project-display.json의 ${dir}: ${why}`); };
  if (!d) return fail("항목이 없어요");
  for (const key of Object.keys(displays)) if (!fs.existsSync(path.join(ROOT, "projects", key, "README.md"))) throw new Error(`content/project-display.json: 없는 미니 프로젝트 ${key}`);
  if (d.steps.length !== stepCount) fail(`steps가 ${d.steps.length}개인데 README의 단계는 ${stepCount}개예요`);
  // 결과 글은 README나 예시 답안에 있는 글만 써요. 지어낸 출력이 들어가지 않게 해요
  const plain = (t: string) => t.replace(/`/g, "").replace(/\s+/g, " ").trim();
  const readme = fs.readFileSync(path.join(ROOT, "projects", dir, "README.md"), "utf8");
  const answers = projectFiles(dir, "solution").filter((f) => !/\.(png|jpg|webp|ipynb|csv)$/.test(f)).map((f) => fs.readFileSync(path.join(ROOT, "projects", dir, "solution", f), "utf8"));
  const source = plain([readme, ...answers].join("\n"));
  for (const t of [...d.steps, ...(d.run?.out.split("\n") ?? [])]) if (!source.includes(plain(t))) fail(`README와 예시 답안에 없는 글이에요: ${t}`);
  for (const line of d.run?.cmd.split("\n") ?? []) if (!source.includes(plain(line))) fail(`README와 예시 답안에 없는 명령이에요: ${line}`);
  const files = d.files.map((f): ProjectFile => {
    if (typeof f === "string") return { name: f, role: fileRole(dir, f) ?? fail(`시작 파일과 예시 답안에 ${f}가 없어요`) };
    if (!readme.includes(f[0])) fail(`README에 ${f[0]}가 없어요`);
    return { name: f[0], role: f[1] as ProjectFile["role"] };
  });
  return { lede: d.lede, run: d.run, steps: d.steps, files, more: d.more ?? false };
}
