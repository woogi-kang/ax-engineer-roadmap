// 챕터 화면의 "바로 쳐 보기" 자리예요. 챕터 폴더의 practice.json을 읽어 실습 칸을 그려요.
// 챕터 화면(app/chapters/[dir]/page.tsx)은 교안 절 바로 위에서 <ChapterPractice dir no /> 를 불러요.
// 실습이 없는 챕터는 null을 돌려줘서 화면에 아무것도 나오지 않아요.
// practice.json 형식과 만드는 법은 site/scripts/practice/README.md에 있어요.
import fs from "node:fs";
import path from "node:path";
import { cache } from "react";
import { ROOT } from "@/lib/content";
import { SecHead } from "@/components/ui";
import PracticeBox, { type PartView } from "./PracticeBox";
import "./practice.css";

type AnyKind = "python" | "sql" | "js" | "replay" | "html" | "dom" | "react";
type Cell = {
  id: string;
  kind?: AnyKind; // 한 강의에 여러 종류를 섞을 때만 적어요. 없으면 파일의 kind예요
  code?: string;
  expect?: string[];
  page?: number;
  title?: string;
  part?: string;
  goal?: string;
  hidden?: boolean;
  diff?: string;
  err?: boolean;
  cut?: number;
  steps?: { cmd: string; out: string[]; cwd?: string; note?: string }[];
  nb?: boolean; // 재생형 칸이 터미널이 아니라 노트북 셀일 때 true
};
type Data = { kind: AnyKind; cells: Cell[]; prompt?: string; source?: string };

const MAX = 400; // 화면에 넣는 수업 출력 줄 수
const SIZE = { python: "13MB", sql: "16MB", js: "" };
const LEAD = {
  html: "HTML과 CSS를 고쳐서 아래 미리보기를 확인하세요. 외부 리소스와 스크립트는 실행하지 않아요.",
  dom: "HTML과 자바스크립트를 고쳐서 바로 실행해 봐요. 격리된 미리보기 안에서 DOM과 이벤트가 동작해요.",
  react: "TypeScript와 React 코드를 고쳐서 바로 실행해 봐요. 격리된 미리보기 안에서 React 19가 돌아가요.",
  js: "코드를 고쳐서 바로 실행해 봐요. 브라우저 안의 자바스크립트 엔진으로 바로 돌아가요.",
  python: "코드를 고쳐서 바로 실행해 봐요. 브라우저 안에서 파이썬 3.14가 돌아가요.",
  sql: "SQL을 고쳐서 바로 실행해 봐요. 브라우저 안에서 PostgreSQL 19가 돌아가요. 수업은 PostgreSQL 18이라서 화면이 조금 다를 수 있어요.",
  replay: "수업에서 친 명령을 똑같이 쳐 봐요. 맞으면 수업에서 실제로 나온 화면이 나와요.",
};
const mixed = (nb: boolean) => `코드 칸은 고쳐서 바로 실행해요. ${nb ? "노트북 칸은 실행하지 않고, 수업에서 친 코드를" : "터미널 칸은 실행하지 않고, 수업에서 친 명령을"} 똑같이 치면 그때 나온 화면이 나와요.`;

export function practiceOf(dir: string): Data | null {
  const p = path.join(ROOT, dir, "practice.json");
  if (!fs.existsSync(p)) return null;
  return JSON.parse(fs.readFileSync(p, "utf8"));
}

/** 화면에 보일 실습 칸을 파트로 묶어요. 교안 안의 칸과 전체 화면이 같은 값을 받아서 페이지에 한 번만 실려요. */
export const practiceParts = cache((dir: string): PartView[] => {
  const data = practiceOf(dir);
  const parts: PartView[] = [];
  if (!data) return parts;
  for (const c of data.cells) {
    if (c.hidden) continue;
    const name = (c.part || "실습").replace(/^\d+\.\s*/, "");
    let pt = parts.find((p) => p.name === name);
    if (!pt) parts.push((pt = { name, cells: [] }));
    const kind = c.kind ?? data.kind;
    if (kind === "html" || kind === "dom" || kind === "react") {
      pt.cells.push({ kind, id: c.id, code: c.code ?? "", page: c.page, title: c.title, goal: c.goal });
    } else if (kind === "replay") {
      pt.cells.push({ kind, id: c.id, page: c.page, title: c.title, steps: c.steps ?? [], diff: c.diff, nb: c.nb });
    } else {
      const expect = c.expect ?? [];
      pt.cells.push({
        kind,
        size: SIZE[kind],
        id: c.id,
        code: c.code ?? "",
        expect: expect.slice(0, MAX),
        cut: c.cut ?? (expect.length > MAX ? expect.length : undefined),
        page: c.page,
        title: c.title,
        diff: c.diff,
        err: c.err,
      });
    }
  }
  // 데이터 순서(실행 흐름)와 상관없이 화면은 덱 쪽 순서로 보여 줘요.
  const first = (pt: PartView) => Math.min(...pt.cells.map((c) => c.page ?? 9999));
  for (const pt of parts) pt.cells.sort((a, b) => (a.page ?? 9999) - (b.page ?? 9999));
  parts.sort((a, b) => first(a) - first(b));
  return parts;
});

/** 브라우저에서 돌리는 코드 칸(파이썬, SQL, 자바스크립트)이 있으면 전체 화면으로도 열 수 있어요. */
export function hasPracticeScreen(dir: string) {
  return practiceParts(dir).some((part) => part.cells.some((c) => c.kind === "python" || c.kind === "sql" || c.kind === "js"));
}

export default function ChapterPractice({ dir, no }: { dir: string; no?: string }) {
  void no;
  const data = practiceOf(dir);
  const parts = practiceParts(dir);
  if (!data || !parts.length) return null;
  const kinds = new Set<AnyKind>(parts.flatMap((part) => part.cells.map((c) => c.kind)));
  const count = parts.reduce((n, pt) => n + pt.cells.length, 0);
  return (
    <section className="sec practice" id="practice" aria-labelledby="practice-h">
      <SecHead title={<span id="practice-h">바로 쳐 보기</span>} right={<span className="cnt">실습 칸 {count}개</span>} />
      <p className="pc-lead">{kinds.size > 1 ? mixed(data.cells.some((c) => c.nb)) : LEAD[[...kinds][0]]}</p>
      <PracticeBox dir={dir} parts={parts} />
    </section>
  );
}
