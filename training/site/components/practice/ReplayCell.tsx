"use client";
import { Fragment, useEffect, useRef, useState, type ReactNode } from "react";
import { RotateCcw, Presentation, Lightbulb, ListChecks } from "lucide-react";
import { renderInline } from "@/lib/inline";

export type Step = { cmd: string; out: string[]; cwd?: string; note?: string; ps?: string };
export type ReplayView = { id: string; page?: number; title?: string; steps: Step[]; diff?: string; nb?: boolean }; // nb면 노트북 셀이에요

// 띄어쓰기 수와 앞뒤 빈칸은 보지 않아요.
const same = (a: string, b: string) => a.trim().replace(/\s+/g, " ") === b.trim().replace(/\s+/g, " ");

const SQL_KW = /^(SELECT|INSERT|INTO|VALUES|UPDATE|SET|DELETE|FROM|WHERE|AND|OR|NOT|NULL|IS|IN|AS|ON|JOIN|LEFT|RIGHT|INNER|OUTER|GROUP|BY|ORDER|HAVING|LIMIT|OFFSET|CREATE|TABLE|DATABASE|DROP|ALTER|ADD|PRIMARY|KEY|REFERENCES|FOREIGN|UNIQUE|DEFAULT|BEGIN|COMMIT|ROLLBACK|SHOW|USE|DESCRIBE|INDEX|VIEW|DISTINCT|COUNT|SUM|AVG|MIN|MAX|CASE|WHEN|THEN|ELSE|END|UNION|ALL|EXISTS|GRANT|EXPLAIN|ANALYZE|TRUNCATE|SERIAL|INT|INTEGER|TEXT|VARCHAR|BOOLEAN|DATE|TIMESTAMP|NUMERIC)$/i;

const PY_KW = /^(?:and|as|break|class|continue|def|elif|else|except|False|finally|for|from|if|import|in|is|lambda|None|not|or|pass|raise|return|True|try|while|with|yield)$/;

const PY_TOKEN = /(?<cm>#.*)|(?<str>[fr]?"""[\s\S]*?"""|[fr]?"(?:[^"\\\n]|\\.)*"|[fr]?'(?:[^'\\\n]|\\.)*')|(?<num>\b\d[\d_.]*)|(?<name>[A-Za-z_]\w*)(?=(?<call>\()?)/g;

/** 노트북 셀의 파이썬 코드를 칠해요. */
function paintPy(code: string): ReactNode {
  const out: ReactNode[] = [];
  let at = 0;
  for (const m of code.matchAll(PY_TOKEN)) {
    const g = m.groups!;
    const c = g.cm ? "cm" : g.str ? "str" : g.num ? "num" : PY_KW.test(g.name) ? "kw" : g.call ? "fn" : "";
    if (!c) continue;
    out.push(code.slice(at, m.index), <span key={m.index} className={`t-${c}`}>{m[0]}</span>);
    at = m.index + m[0].length;
  }
  out.push(code.slice(at));
  return out;
}

/** 명령 한 줄을 VS Code처럼 칠해요. 셸이면 명령 이름, 옵션, 값, 설명을, SQL 프롬프트면 예약어와 값을 나눠요. */
function paint(cmd: string, sql: boolean): ReactNode {
  const parts = cmd.split(/("(?:[^"\\]|\\.)*"|'[^']*'|\s+#.*$|\s+--\s.*$|\s+|[|;&<>]+)/).filter((x) => x !== "");
  let first = true;
  return parts.map((p, i) => {
    let c = "";
    if (/^\s+$/.test(p)) return p;
    if (/^\s*(#|--\s)/.test(p)) c = "cm";
    else if (/^["']/.test(p)) c = "str";
    else if (/^[|;&<>]+$/.test(p)) {
      c = "pn";
      first = true;
    } else if (sql) c = SQL_KW.test(p.replace(/[(),;]/g, "")) ? "kw" : /^\d+(\.\d+)?[,);]*$/.test(p) ? "num" : p.startsWith("\\") ? "fn" : "";
    else if (first) {
      c = /^\w+=/.test(p) ? "var" : "fn";
      if (c === "fn") first = false;
    } else if (/^-{1,2}[\w-]/.test(p)) c = "kw";
    else if (/^\$/.test(p)) c = "var";
    else c = "str";
    return c ? <span key={i} className={`t-${c}`}>{p}</span> : <Fragment key={i}>{p}</Fragment>;
  });
}

/**
 * 재생형 칸. 수강생이 친 명령이 수업 명령과 같으면, 수업에서 실제로 실행해 옮겨 둔 출력을 보여 줘요.
 * 실제로 실행하지는 않아요(터미널, Git, Docker는 브라우저에서 돌릴 수 없어서요).
 * 화면은 터미널 창 하나예요. 프롬프트 바로 뒤에 치고 Enter로 실행해요.
 */
export default function ReplayCell({ cell }: { cell: ReplayView }) {
  const steps = cell.steps;
  const [n, setN] = useState(0); // 지나간 명령 수
  const [text, setText] = useState("");
  const [miss, setMiss] = useState(false);
  const [touched, setTouched] = useState(false);
  const field = useRef<HTMLInputElement & HTMLTextAreaElement>(null);
  const screen = useRef<HTMLDivElement>(null);
  // 명령 없이 출력만 있는 단계(cmd가 빈 것)는 저절로 지나가요.
  useEffect(() => {
    if (n < steps.length && !steps[n].cmd) setN(n + 1);
  }, [n, steps]);
  useEffect(() => {
    const el = screen.current;
    if (el && touched) el.scrollTop = el.scrollHeight;
  }, [n, miss, touched]);
  const cur = steps[n];
  const done = n >= steps.length;
  const last = steps[Math.min(n, steps.length - 1)] ?? steps[0];
  // ps는 mysql>, cafe=#처럼 클라이언트 프롬프트를 그대로 보여 줄 때 써요.
  const nb = !!cell.nb;
  const word = nb ? "코드" : "명령";
  const prompt = (s: Step) => (nb ? `[${steps.indexOf(s) + 1}] ` : s.ps ? `${s.ps} ` : `${s.cwd ? s.cwd + " " : ""}$ `);
  const multi = !!cur && cur.cmd.includes("\n");
  const where = nb ? "노트북 · Python" : last?.ps ? last.ps.replace(/[=>#*!\s-]+$/, "") || "client" : `bash — ${last?.cwd ?? "~"}`;
  const count = steps.filter((s) => s.cmd).length;
  const passed = steps.slice(0, n).filter((s) => s.cmd).length;

  const enter = () => {
    if (!cur) return;
    setTouched(true);
    if (same(text, cur.cmd)) {
      setN(n + 1);
      setText("");
      setMiss(false);
    } else setMiss(true);
  };
  const reset = () => {
    setN(0);
    setText("");
    setMiss(false);
  };

  return (
    <article className="pc rp" id={`p-${cell.id}`}>
      <header className="pc-h">
        {cell.page ? (
          <button type="button" className="pc-pg" onClick={() => dispatchEvent(new CustomEvent("deck-go", { detail: cell.page }))} aria-label={`${cell.page}쪽 슬라이드 열기`}>
            <Presentation aria-hidden="true" />
            {cell.page}쪽
          </button>
        ) : null}
        <h3>{cell.title}</h3>
      </header>
      <div className="rp-win">
        <div className="rp-top">
          <span className="rp-dots" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          <span className="rp-where">{where}</span>
          <span className="rp-n" aria-label={`${word} ${count}개 중 ${passed}개 쳤어요`}>
            {passed}/{count}
          </span>
        </div>
        <div className="rp-body" ref={screen} onClick={() => field.current?.focus()} aria-live="polite">
          {steps.slice(0, n).map((s, i) => (
            <Fragment key={i}>
              {s.cmd && (
                <div className={nb ? "rp-l rp-nb" : "rp-l"}>
                  <span className="rp-p">{prompt(s)}</span>
                  {nb ? <span>{paintPy(s.cmd)}</span> : paint(s.cmd, !!s.ps)}
                </div>
              )}
              {s.out.map((l, j) => (
                <div key={j} className={/^#( |$)/.test(l) ? "rp-l rp-m" : "rp-l"}>
                  {l || " "}
                </div>
              ))}
              {s.note && <div className="rp-l rp-m">{`# ${s.note}`}</div>}
            </Fragment>
          ))}
          {done ? (
            <div className="rp-l rp-ok">끝까지 따라 쳤어요. 처음으로를 누르면 다시 해 볼 수 있어요.</div>
          ) : (
            <form
              className="rp-l rp-in"
              onSubmit={(e) => {
                e.preventDefault();
                enter();
              }}
            >
              <span className="rp-p" aria-hidden="true">
                {prompt(cur)}
              </span>
              {multi ? (
                <textarea
                  ref={field}
                  value={text}
                  rows={Math.min(8, cur.cmd.split("\n").length)}
                  onChange={(e) => {
                    setText(e.target.value);
                    setMiss(false);
                  }}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
                      e.preventDefault();
                      enter();
                    }
                  }}
                  aria-label={`${word} ${passed + 1} 입력, 여러 줄이라 Ctrl+Enter로 실행`}
                  autoCapitalize="off"
                  autoCorrect="off"
                  autoComplete="off"
                  spellCheck={false}
                />
              ) : (
                <input
                  ref={field}
                  value={text}
                  onChange={(e) => {
                    setText(e.target.value);
                    setMiss(false);
                  }}
                  placeholder={`여기에 ${nb ? "코드를" : "명령을"} 치고 Enter`}
                  aria-label={`${word} ${passed + 1} 입력, Enter로 실행`}
                  autoCapitalize="off"
                  autoCorrect="off"
                  autoComplete="off"
                  spellCheck={false}
                  enterKeyHint="send"
                />
              )}
            </form>
          )}
          {miss && cur && (
            <div className="rp-l rp-err" role="status">
              수업에서 친 {nb ? "코드와" : "명령과"} 달라요. 철자와 띄어쓰기를 확인해 봐요.
            </div>
          )}
        </div>
        <div className="rp-foot">
          <span className="rp-hint">{done ? "" : multi ? `여러 줄 ${nb ? "코드예요" : "명령이에요"}. Ctrl+Enter(Mac은 Cmd+Enter)로 실행해요.` : nb ? "코드를 쳐 보고 Enter를 눌러요." : "프롬프트 뒤에 쳐 보고 Enter를 눌러요."}</span>
          <span className="rp-acts">
            {!done && (
              <button
                type="button"
                onClick={() => {
                  setText(cur.cmd);
                  setMiss(false);
                  field.current?.focus();
                }}
              >
                <Lightbulb aria-hidden="true" />
                {word} 보기
              </button>
            )}
            {!done && (
              <button
                type="button"
                onClick={() => {
                  setTouched(true);
                  setN(steps.length);
                  setMiss(false);
                }}
              >
                <ListChecks aria-hidden="true" />
                끝까지
              </button>
            )}
            <button type="button" onClick={reset} disabled={n === 0 && !text && !miss}>
              <RotateCcw aria-hidden="true" />
              처음으로
            </button>
          </span>
        </div>
      </div>
      {cell.diff && <p className="pc-diff" dangerouslySetInnerHTML={{ __html: renderInline(cell.diff) }} />}
    </article>
  );
}
