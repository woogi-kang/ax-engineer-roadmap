import type { Kind } from "./engine";

const MAX_SHOW = 400;

/** 두 출력에서 서로 짝이 없는 줄을 표시해요(가장 긴 공통 줄 순서, LCS). */
export function lcsMarks(a: string[], b: string[]) {
  const A = a.slice(0, MAX_SHOW);
  const B = b.slice(0, MAX_SHOW);
  const n = A.length;
  const m = B.length;
  const t: number[][] = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) t[i][j] = A[i] === B[j] ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
  const ma = new Array(n).fill(true);
  const mb = new Array(m).fill(true);
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (A[i] === B[j]) {
      ma[i++] = false;
      mb[j++] = false;
    } else if (t[i + 1][j] >= t[i][j + 1]) i++;
    else j++;
  }
  return { ma, mb };
}

export const isErr = (l: string, kind: Kind) => (kind === "sql" ? /^(ERROR|DETAIL|HINT|LINE \d+|\s+\^$)/.test(l) : /^(?:[A-Z]\w*)?(Error|Exception|Interrupt)\b/.test(l));

export default function Lines({ lines, kind, marks, label }: { lines: string[]; kind: Kind; marks?: boolean[]; label: string }) {
  const shown = lines.slice(0, MAX_SHOW);
  return (
    <pre className="pc-out" tabIndex={0} aria-label={label}>
      {shown.map((l, i) => (
        <span key={i} className={`${isErr(l, kind) ? "e" : ""}${marks?.[i] ? " d" : ""}`}>
          {l}
          {"\n"}
        </span>
      ))}
      {lines.length > MAX_SHOW && <span className="more-lines">… {(lines.length - MAX_SHOW).toLocaleString()}줄 더</span>}
    </pre>
  );
}
