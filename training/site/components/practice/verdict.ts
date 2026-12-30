// 실행한 결과를 한마디로 알려 주는 말을 정해요. 화면 없이 셈만 해서 따로 시험할 수 있어요.
import { norm, results } from "../../engines/compare.mjs";
import type { Kind } from "./engine";
import { isErr } from "./Lines";

export type Verdict = { tone: "ok" | "warn" | "err" | ""; text: string; /** 결과에서 표시할 줄(0부터) */ marks: number[] };

const COUNT = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉", "열"];
const ORDER = ["첫", "둘째", "셋째", "넷째", "다섯째", "여섯째", "일곱째", "여덟째", "아홉째", "열째"];
const nth = (i: number) => ORDER[i] ?? `${i + 1}번째`;

export function verdict(kind: Kind, cell: { expect: string[]; err?: boolean }, out: string[]): Verdict {
  // SQL은 내가 친 문장이 결과에 같이 나와서, 문장 줄은 빼고 견줘요. 자리는 화면에 보이는 줄로 세요.
  const pick = (lines: string[]) => norm(lines).map((text, at) => ({ text, at })).filter((l) => kind !== "sql" || results([l.text]).length > 0);
  const mine = pick(out);
  const goal = pick(cell.expect);
  const failed = (lines: { text: string }[]) => lines.some((l) => isErr(l.text, kind));
  const wrong: number[] = [];
  for (let i = 0; i < Math.max(mine.length, goal.length); i++) if (mine[i]?.text !== goal[i]?.text) wrong.push(i);

  if (!norm(cell.expect).length) return failed(mine) ? { tone: "err", text: "오류가 났어요", marks: [] } : { tone: "", text: "오류 없이 끝났어요", marks: [] };
  if (!wrong.length) {
    if (cell.err) return { tone: "ok", text: "수업과 같은 오류가 났어요", marks: [] };
    const n = goal.filter((l) => l.text.trim()).length;
    return { tone: "ok", text: n < 2 ? "맞았어요" : `${COUNT[n] ? COUNT[n] + " " : n}줄 모두 맞았어요`, marks: [] };
  }
  if (failed(mine) && !failed(goal)) return { tone: "err", text: "오류가 났어요", marks: [] };
  if (cell.err && !failed(mine)) return { tone: "", text: "오류 없이 끝났어요", marks: [] };
  if (!mine.length) return { tone: "warn", text: "아직 찍힌 값이 없어요", marks: [] };
  const i = wrong[0];
  const marks = wrong.filter((w) => mine[w]).map((w) => mine[w].at);
  if (i >= mine.length) return { tone: "warn", text: `${nth(mine[mine.length - 1].at + 1)} 줄부터 빠졌어요`, marks };
  const line = nth(mine[i].at);
  if (i >= goal.length) return { tone: "warn", text: `${line} 줄부터 더 나왔어요`, marks };
  return { tone: "warn", text: `${line} 줄${wrong.length > 1 ? "부터" : "이"} 달라요`, marks };
}
