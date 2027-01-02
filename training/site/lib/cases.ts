// 문제 해결 사례(training/cases/<dir>/README.md). 목록은 cases/cases.json에 있어요.
// 앱을 직접 실행해 문제를 고치는 글이라 업무 사례(/library/cases/)와 따로 관리해요.
import fs from "node:fs";
import path from "node:path";
import { load, ROOT } from "./content";

export type ProblemCase = {
  dir: string;
  title: string;
  summary: string;
  /** 백엔드, 프론트엔드 */
  area: string;
  level: string;
  /** 혼자 할 때 걸리는 시간. 예: "2~3" */
  hours: string;
  stack: string[];
  /** 함께 보면 좋은 강의 폴더. 이 강의들의 "이어서 볼 것"에도 사례가 나와요 */
  lectures: string[];
  keywords: string[];
  slides: string;
};

let cache: ProblemCase[] | null = null;

export function problemCases(): ProblemCase[] {
  if (cache) return cache;
  const list = JSON.parse(fs.readFileSync(path.join(ROOT, "cases/cases.json"), "utf8")) as ProblemCase[];
  const known = new Set(load().chapters.map((c) => c.dir));
  for (const c of list) {
    if (!fs.existsSync(path.join(ROOT, "cases", c.dir, "README.md"))) throw new Error(`파일이 없어요: cases/${c.dir}/README.md`);
    const unknown = c.lectures.filter((d) => !known.has(d));
    if (unknown.length) throw new Error(`cases/cases.json의 ${c.dir}: 없는 강의 ${unknown.join(", ")}`);
  }
  return (cache = list);
}

/** 이 강의에서 이어지는 사례 */
export const casesFor = (dir: string) => problemCases().filter((c) => c.lectures.includes(dir));
