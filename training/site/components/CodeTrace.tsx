"use client";
import { useState } from "react";
import "./code-trace.css";

// 첫 화면의 그림이에요. 파이썬 첫 강의처럼 한 줄씩 넘기며 변수에 든 값이 언제 바뀌는지 봐요.
type Step = { code: string; a: number; b?: number; old?: "a" | "b"; now: "a" | "b" | "out"; note: string };
const STEPS: Step[] = [
  { code: "americano = 4500", a: 4500, now: "a", note: "americano에 4500이 들어가요." },
  { code: "total = americano * 2 + 5000", a: 4500, b: 14000, now: "b", note: "4500으로 계산한 14000이 total에 들어가요." },
  { code: "americano = 4800", a: 4800, b: 14000, old: "a", now: "a", note: "americano만 바뀌고 total은 그대로예요." },
  { code: "print(total)", a: 4800, b: 14000, now: "out", note: "total에 든 14000이 찍혀요." },
  { code: "total = americano * 2 + 5000", a: 4800, b: 14600, old: "b", now: "b", note: "4800으로 다시 계산한 14600이 들어가요." },
  { code: "print(total)", a: 4800, b: 14600, now: "out", note: "이제 14600이 찍혀요." },
];
const START = 2;

const paint = (code: string) => code.split(/(\d+|print)/).map((t, i) =>
  /^\d/.test(t) ? <i key={i} className="n">{t}</i> : t === "print" ? <i key={i} className="f">{t}</i> : t);

function Box({ name, value, old, on }: { name: string; value?: number; old?: number; on: boolean }) {
  return (
    <div className={on ? "ct-var on" : "ct-var"}>
      <span>{name}</span>
      <b>{old !== undefined && <s>{old}</s>}{value ?? <small>비어 있음</small>}</b>
    </div>
  );
}

/** wide: 강의 본문처럼 넓은 자리에 놓을 때 */
export default function CodeTrace({ wide }: { wide?: boolean }) {
  const [at, setAt] = useState(START);
  const s = STEPS[at];
  const before = STEPS[at - 1];
  const printed = STEPS.slice(0, at + 1).filter((x) => x.now === "out").map((x) => x.b);
  return (
    <figure className={wide ? "ct ct-wide" : "ct"} aria-label="코드를 한 줄씩 실행하며 변수에 든 값을 보는 그림">
      <div className="ct-body">
      <div className="ct-code">
        <ol>
          {STEPS.map((x, i) => (
            <li key={i} aria-current={i === at ? "step" : undefined}><code>{paint(x.code)}</code></li>
          ))}
        </ol>
        <div className="ct-out">
          <span>실행 결과</span>
          <pre>{printed.join("\n")}</pre>
        </div>
      </div>
      <div className="ct-vars">
        <Box name="americano" value={s.a} old={s.old === "a" ? before.a : undefined} on={s.now === "a"} />
        <Box name="total" value={s.b} old={s.old === "b" ? before.b : undefined} on={s.now === "b"} />
        <p aria-live="polite">{s.note}</p>
      </div>
      </div>
      <figcaption>
        <span>{at + 1} / {STEPS.length}줄</span>
        <button type="button" className="btn" disabled={at === 0} onClick={() => setAt(at - 1)}>이전 줄</button>
        <button type="button" className="btn pri" onClick={() => setAt((at + 1) % STEPS.length)}>{at === STEPS.length - 1 ? "처음으로" : "다음 줄"}</button>
      </figcaption>
    </figure>
  );
}
