"use client";

// 직접 해 보기 새 틀: 예측 → 실행 → 확인.
// 예측하기 전에는 결과를 숨기고, 실행은 한 줄씩 직접 넘겨요(자동 재생 없음). 확인에서는 내 예측과 실제를 나란히 보여 줘요.
// 장면은 다섯 가지예요. 터미널 장면은 lib/term-sim.ts로 폴더 그림을, Git 장면은 lib/git-sim.ts로 세 칸과 커밋 그림을 계산해요.
// 코드 장면과 표 장면은 데이터에 적힌 값을 그대로 그리고, scripts/check-try.mjs가 실제 파이썬, PGlite(SQL), pandas로 돌려 맞춰 봐요.
// React 장면은 강의 코드를 실제 React로 돌려 기록한 값(content/experiments/recorded)을 단계별로 보여 줘요. 조건을 바꾸면 새 예측이 돼요.
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, Link2, RotateCcw, Unlink2 } from "lucide-react";
import { prompt, run, runAll, type TermExpect, type TermStart, type TermStep, type Tree } from "@/lib/term-sim";
import { runAllGit, runGit, type GitExpect, type GitStart, type GitState, type GitStep } from "@/lib/git-sim";
import GitView, { type GitPanel } from "./GitView";
import TableView, { type Tbl } from "./TableView";
import ReactView from "./ReactView";
import { caseKey, fill, josa, lineOf, stepsOf, type ReactData, type ReactFrame, type ReactStep, type Recorded } from "@/lib/react-scene";

type Question = { ask: string; options: string[]; answer: string; why: string };
type Row = { name: string; value: string };
type Pairs = string[][];
type Common = { slide: number; title: string; why: string; intro: string; predict: Question & { after: number } };
export type TermData = Common & {
  scene: "terminal";
  start: TermStart;
  steps: { run: string; note: string }[];
  predict: { expect: TermExpect };
  again: Question & { run: string; expect: TermExpect };
};
export type CodeData = Common & {
  scene: "code";
  lang: string;
  code: string[];
  steps: { line: number; note: string; rows: Row[]; share?: Pairs; apart?: Pairs; out?: string }[];
  again: Question & { code: string[]; rows: Row[]; share?: Pairs; apart?: Pairs; out?: string };
};
export type GitData = Common & {
  scene: "git";
  start: GitStart;
  /** 그림에 보일 칸. 없으면 세 칸과 커밋 줄(PR이 있으면 PR 표도) */
  view?: GitPanel[];
  steps: { run: string; note: string; error?: boolean }[];
  predict: { expect: GitExpect };
  again: Question & { run: string; expect: GitExpect };
};
type TableStep = { run: string; note: string; out?: string; result?: Tbl; tables?: Record<string, Tbl> };
export type TableData = Common & {
  scene: "table";
  lang: "sql" | "python";
  /** 화면에는 안 보이는 준비 문장. 검사 스크립트가 이걸 먼저 실행해요. */
  setup: string[];
  start: Record<string, Tbl>;
  steps: TableStep[];
  predict: { expr: string };
  again: Question & TableStep & { expr: string };
};
export type TryData = TermData | CodeData | GitData | TableData | ReactData;
/** 서버에서 미리 칠해 둔 코드 줄(HTML). 터미널 장면은 명령, 코드 장면은 코드 줄이에요. */
export type Painted = { main: string[]; again: string[]; cases?: Record<string, string[]> };
/** 장면 하나. React 장면만 기록과 조건별 코드가 붙어요. */
export type TryScene = { data: TryData; painted: Painted; recorded?: Recorded };

/** 화면 한 장. 코드 장면은 줄 목록이 바뀔 수 있어서(한 번 더) 프레임마다 들고 다녀요. */
type TableFrame = { tables: Record<string, Tbl>; prev?: Record<string, Tbl>; result?: Tbl };
type Frame = { label: string; note: string; prompt?: string; out?: string; term?: TermStep; termPrev?: TermStep; git?: GitStep; table?: TableFrame; react?: { now: ReactFrame; prev?: ReactFrame; lines: string[]; line: number }; code?: { lines: string[]; line: number; rows: Row[]; share: Pairs; apart: Pairs; out?: string } };

function termFrames(data: TermData): Frame[] {
  const steps = runAll(data.start, data.steps.map((s) => s.run));
  return steps.map((term, i) => ({
    label: i ? data.steps[i - 1].run : "시작",
    note: i ? data.steps[i - 1].note : data.intro,
    prompt: prompt(term.state.cwd),
    out: term.out,
    term,
    termPrev: steps[i - 1],
  }));
}

/** git 프롬프트처럼 폴더와 브랜치를 보여 줘요. 합치는 중이면 MERGING을 붙여요. */
const gitPrompt = (s: GitState) => `~/${s.repo} (${s.head}${s.merging ? "|MERGING" : ""})`;

function gitFrames(data: GitData): Frame[] {
  const steps = runAllGit(data.start, data.steps.map((s) => s.run));
  return steps.map((git, i) => ({
    label: i ? data.steps[i - 1].run : "시작",
    note: i ? data.steps[i - 1].note : data.intro,
    prompt: gitPrompt(git.state),
    out: git.out,
    git,
  }));
}

/** psql은 트랜잭션 안이면 =*#, 오류로 멈춘 트랜잭션이면 =!#를 보여 줘요. 명령 결과 글자로 따라가요. */
function sqlMode(mode: string, out: string) {
  if (/^(BEGIN|START TRANSACTION)$/.test(out)) return "*";
  if (/^(COMMIT|ROLLBACK)$/.test(out)) return "";
  if (out.startsWith("ERROR") && mode) return "!";
  return mode;
}

/** psql은 조회 결과 표 아래에 행 수를 적어요. 표는 오른쪽 그림에 그려요. */
function tableOut(lang: string, step: TableStep) {
  if (step.out !== undefined) return step.out;
  if (lang !== "sql" || !step.result) return "";
  const n = step.result.rows.length;
  return `(${n} ${n === 1 ? "row" : "rows"})`;
}

function tableFrames(data: TableData): Frame[] {
  const ps = (mode: string) => (data.lang === "sql" ? `shop_demo=${mode}#` : ">>>");
  const frames: Frame[] = [{ label: "시작", note: data.intro, prompt: ps(""), out: "", table: { tables: data.start } }];
  let mode = "";
  let tables = data.start;
  for (const step of data.steps) {
    const prev = tables;
    tables = { ...tables, ...(step.tables ?? {}) };
    mode = sqlMode(mode, step.out ?? "");
    frames.push({ label: step.run, note: step.note, prompt: ps(mode), out: tableOut(data.lang, step), table: { tables, prev, result: step.result } });
  }
  return frames;
}

function codeFrames(data: CodeData, painted: string[]): Frame[] {
  const start: Frame = { label: "시작", note: data.intro, code: { lines: painted, line: 0, rows: [], share: [], apart: [] } };
  return [start, ...data.steps.map((s) => ({
    label: data.code[s.line - 1],
    note: s.note,
    code: { lines: painted, line: s.line, rows: s.rows, share: s.share ?? [], apart: s.apart ?? [], out: s.out },
  }))];
}

/** 조건 하나의 단계들. 한 번 더(again)가 있으면 맨 끝에 붙어 나와요. */
function reactFrames(data: ReactData, set: Record<string, string>, recorded: ReactFrame[], lines: string[]): Frame[] {
  const steps: ReactStep[] = [...stepsOf(data, set), ...(data.again ? [data.again] : [])];
  const start: Frame = { label: "시작", note: data.intro, react: { now: recorded[0], lines, line: 0 } };
  return [start, ...steps.map((s, i) => {
    const now = recorded[i + 1];
    const prev = recorded[i];
    return { label: fill(s.label, set, now, prev), note: fill(s.note, set, now, prev), react: { now, prev, lines, line: lineOf(s, set) } };
  })];
}

/* ---------- 터미널 장면 ---------- */

type Node = { name: string; dir: boolean; path: string; mark?: "new" | "gone"; kids: Node[] };

/** 지금 폴더와 바로 앞 폴더를 합쳐요. 새로 생긴 것과 사라진 것을 그 자리에 표시하려고요. */
function merge(now: Tree, before: Tree | undefined, added: Set<string>, removed: Set<string>, base = ""): Node[] {
  const names = [...new Set([...Object.keys(now), ...Object.keys(before ?? {})])].sort();
  return names.map((name) => {
    const inNow = Object.hasOwn(now, name);
    const node = inNow ? now[name] : (before as Tree)[name];
    const dir = node !== null;
    const path = base + name + (dir ? "/" : "");
    const mark = added.has(path) ? "new" : removed.has(path) ? "gone" : undefined;
    const old = before && Object.hasOwn(before, name) ? before[name] : undefined;
    const kids = dir ? merge(inNow ? (node as Tree) : {}, old ?? (inNow ? undefined : (node as Tree)), added, removed, path) : [];
    return { name, dir, path, mark, kids };
  });
}

function TreeList({ nodes, cwd }: { nodes: Node[]; cwd: string }) {
  return (
    <ul>
      {nodes.map((n) => (
        <li key={n.path} className={n.mark}>
          <span className="tt-node">
            <span className={n.dir ? "tt-dir" : "tt-file"}>{n.name}{n.dir && "/"}</span>
            {n.mark === "new" && <em>새로 생김</em>}
            {n.mark === "gone" && <em>사라짐</em>}
            {n.dir && n.path === cwd && <b className="tt-here">현재 위치</b>}
          </span>
          {n.kids.length > 0 && <TreeList nodes={n.kids} cwd={cwd} />}
        </li>
      ))}
    </ul>
  );
}

function FolderPicture({ frame }: { frame: Frame }) {
  const { state, added, removed } = frame.term!;
  const cwd = state.cwd.length ? state.cwd.join("/") + "/" : "";
  const nodes = merge(state.tree, frame.termPrev?.state.tree, new Set(added), new Set(removed));
  const moved = frame.termPrev && frame.termPrev.state.cwd.join("/") !== state.cwd.join("/");
  return (
    <figure className="tt-pic" aria-label="폴더 그림">
      <figcaption>폴더</figcaption>
      <div className={"tt-tree" + (moved ? " moved" : "")}>
        <span className="tt-node">
          <span className="tt-dir">~</span>
          {!cwd && <b className="tt-here">현재 위치</b>}
        </span>
        <TreeList nodes={nodes} cwd={cwd} />
      </div>
    </figure>
  );
}

function Terminal({ frames, step, painted, hideFrom, title = "터미널" }: { frames: Frame[]; step: number; painted: string[]; hideFrom?: number; title?: string }) {
  const shown = frames.slice(1, step + 1);
  const next = frames[step + 1];
  return (
    <div className="tt-term" role="group" aria-label="터미널">
      <div className="tt-bar"><span className="tt-dots"><i /><i /><i /></span>{title}</div>
      <pre>
        {shown.map((f, i) => (
          <span key={i} className={"tt-line" + (i + 1 === step ? " now" : "")}>
            <span className="tt-cmd">
              <span className="tt-ps">{psLine(frames[i].prompt)}</span>
              <span dangerouslySetInnerHTML={{ __html: painted[i] ?? "" }} />
            </span>
            {f.out && <span className={"tt-out" + (/^(ERROR|error|fatal|CONFLICT| ! \[rejected\])/.test(f.out) ? " bad" : "")}>{f.out}</span>}
          </span>
        ))}
        <span className="tt-line">
          <span className="tt-cmd">
            <span className="tt-ps">{psLine(frames[step].prompt)}</span>
            <span className="tt-caret" aria-hidden="true" />
          </span>
        </span>
      </pre>
      {next && hideFrom === undefined && (
        <p className="tt-next">다음 명령 <code>{next.label}</code></p>
      )}
      {hideFrom !== undefined && (
        <ol className="tt-queue" aria-label="실행할 명령">
          {frames.slice(1).map((f, i) => (
            <li key={i} className={i + 1 === hideFrom ? "ask" : ""}>
              <code>{f.label}</code>
              {i + 1 === hideFrom && <small>여기까지 실행한 뒤를 물어요</small>}
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}

/** 셸은 끝에 $, psql과 파이썬은 프롬프트에 이미 표시가 있어요. */
const psLine = (p = "") => (/[#>]$/.test(p) ? p + " " : p + " $ ");

/* ---------- 코드 장면 ---------- */

const LANG_LABEL: Record<string, string> = { python: "Python", javascript: "JavaScript", typescript: "TypeScript", sql: "SQL", bash: "터미널" };

/** React 코드는 위에서 아래로 한 번에 돌지 않아서, 아직 안 온 줄을 흐리게 하지 않고 지금 줄만 칠해요. */
function CodePane({ frame, lang, askLine }: { frame: Frame; lang: string; askLine?: number }) {
  const rx = frame.react;
  const { lines, line } = rx ?? frame.code!;
  const out = rx ? rx.now.log.join("\n") || undefined : frame.code!.out;
  return (
    <div className="tt-term tt-code" role="group" aria-label="코드">
      <div className="tt-bar"><span className="tt-dots"><i /><i /><i /></span>{LANG_LABEL[lang] ?? lang}</div>
      <pre>
        {lines.map((html, i) => {
          const n = i + 1;
          const cls = askLine !== undefined ? (n === askLine ? " ask" : "") : n === line ? " now" : !rx && n > line ? " later" : "";
          return (
            <span key={i} className={"tt-row" + cls}>
              <span className="tt-no" aria-hidden="true">{n}</span>
              <span dangerouslySetInnerHTML={{ __html: html }} />
              {askLine === n && <small className="tt-mark">여기까지 실행한 뒤를 물어요</small>}
            </span>
          );
        })}
      </pre>
      {out !== undefined && askLine === undefined && (
        <div className="tt-print"><small>{rx ? "Console" : "출력"}</small><pre>{out}</pre></div>
      )}
    </div>
  );
}

const pairKey = (p: string[]) => p.join("|");

function VarPicture({ frame, prev }: { frame: Frame; prev?: Frame }) {
  const { rows, share, apart } = frame.code!;
  const before = new Map((prev?.code?.rows ?? []).map((r) => [r.name, r.value]));
  const oldShare = new Set((prev?.code?.share ?? []).map(pairKey));
  const oldApart = new Set((prev?.code?.apart ?? []).map(pairKey));
  return (
    <figure className="tt-pic" aria-label="변수 그림">
      <figcaption>이름과 값</figcaption>
      {rows.length ? (
        <table className="tt-vars">
          <thead><tr><th scope="col">이름</th><th scope="col">값</th></tr></thead>
          <tbody>
            {rows.map((r) => {
              const changed = before.get(r.name) !== r.value;
              return (
                <tr key={r.name} className={changed ? "chg" : ""}>
                  <th scope="row"><code>{r.name}</code></th>
                  <td>
                    <code>{r.value}</code>
                    {changed && before.has(r.name) && <small> 이전 <del>{before.get(r.name)}</del></small>}
                    {changed && !before.has(r.name) && <small> 새로 생김</small>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      ) : (
        <p className="tt-empty">아직 만든 이름이 없어요.</p>
      )}
      {(share.length > 0 || apart.length > 0) && (
        <ul className="tt-links">
          {share.map((p) => (
            <li key={"s" + pairKey(p)} className={"same" + (oldShare.has(pairKey(p)) ? "" : " chg")}>
              <Link2 size={15} aria-hidden="true" />
              <span><b>같은 리스트</b> <code>{p[0]}</code> <code>{p[1]}</code></span>
            </li>
          ))}
          {apart.map((p) => (
            <li key={"a" + pairKey(p)} className={"apart" + (oldApart.has(pairKey(p)) ? "" : " chg")}>
              <Unlink2 size={15} aria-hidden="true" />
              <span><b>따로</b> <code>{p[0]}</code> <code>{p[1]}</code></span>
            </li>
          ))}
        </ul>
      )}
    </figure>
  );
}

/* ---------- 질문 ---------- */

function Options({ q, pick, onPick }: { q: Question; pick: string; onPick: (v: string) => void }) {
  return (
    <div className="strip" role="group" aria-label="보기">
      {q.options.map((v) => (
        <button
          type="button"
          key={v}
          aria-pressed={pick === v}
          disabled={!!pick}
          className={pick ? (v === q.answer ? "right" : pick === v ? "wrong" : "") : ""}
          onClick={() => onPick(v)}
        >
          {v}
        </button>
      ))}
    </div>
  );
}

/* ---------- 틀 ---------- */

/** 수업 하나의 장면 묶음. 장면이 둘 이상이면 위에서 골라요. */
export default function TryIt({ scenes }: { scenes: TryScene[] }) {
  const [at, setAt] = useState(0);
  const [done, setDone] = useState<Record<number, string[]>>({}); // 장면마다 끝까지 본 조건
  const names = scenes.map((s) => (s.data.scene === "react" && s.data.name) || s.data.title);
  return (
    <section id="interactive" aria-labelledby="experiment-title" className="tt">
      {scenes.length > 1 && (
        <div className="strip rx-scenes" role="group" aria-label="장면 고르기">
          {names.map((n, i) => (
            <button type="button" key={n} aria-pressed={i === at} onClick={() => setAt(i)}>
              <span className="rx-no" aria-hidden="true">{i + 1}</span>
              {n}
            </button>
          ))}
        </div>
      )}
      <Scene key={at} {...scenes[at]} done={done[at] ?? []} onDone={(k) => setDone((d) => (d[at]?.includes(k) ? d : { ...d, [at]: [...(d[at] ?? []), k] }))} />
    </section>
  );
}

function Scene({ data, painted, recorded, done, onDone }: TryScene & { done: string[]; onDone: (key: string) => void }) {
  const rx = data.scene === "react" ? data : null;
  const [set, setSet] = useState<Record<string, string>>(rx?.cases[0].set ?? {});
  const kase = rx?.cases.find((c) => caseKey(rx, c.set) === caseKey(rx, set));
  const now = rx ? caseKey(rx, set) : "";
  const all = useMemo(() => (rx ? reactFrames(rx, set, recorded![now], painted.cases![now]) : []), [rx, set, now, recorded, painted]);
  const base = useMemo(
    () =>
      data.scene === "react" ? all.slice(0, stepsOf(data, set).length + 1) : data.scene === "terminal" ? termFrames(data) : data.scene === "git" ? gitFrames(data) : data.scene === "table" ? tableFrames(data) : codeFrames(data, painted.main),
    [all, data, painted, set],
  );
  const [phase, setPhase] = useState<"predict" | "run">("predict");
  const [guess, setGuess] = useState(""); // 비어 있으면 예측 없이 바로 봤어요
  const [step, setStep] = useState(0);
  const [seen, setSeen] = useState(0); // 가장 멀리 가 본 단계
  const [again, setAgain] = useState("");
  const knobs = useRef<HTMLDivElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const asking = useRef<HTMLHeadingElement>(null);
  const check = useRef<HTMLDivElement>(null);
  const jump = useRef(false);
  const predict: Question & { after: number } = data.scene === "react" ? { ...kase!, after: kase!.after ?? data.predict.after } : data.predict;
  const againQ: Question | undefined = data.scene === "react" ? kase!.again : data.again;

  // 한 번 더: 답을 고르면 마지막 화면 다음 장으로 결과를 붙여요.
  const extra: Frame | null = useMemo(() => {
    if (!again) return null;
    if (data.scene === "react") return all[all.length - 1];
    if (data.scene === "terminal") {
      const last = base[base.length - 1].term!;
      const term = run(last.state, data.again.run);
      return { label: data.again.run, note: data.again.why, prompt: prompt(term.state.cwd), out: term.out, term, termPrev: last };
    }
    if (data.scene === "git") {
      const git = runGit(base[base.length - 1].git!.state, data.again.run);
      return { label: data.again.run, note: data.again.why, prompt: gitPrompt(git.state), out: git.out, git };
    }
    if (data.scene === "table") {
      const last = base[base.length - 1];
      const a = data.again;
      const tables = { ...last.table!.tables, ...(a.tables ?? {}) };
      return { label: a.run, note: a.why, prompt: last.prompt, out: tableOut(data.lang, a), table: { tables, prev: last.table!.tables, result: a.result } };
    }
    const a = data.again;
    return { label: a.code[a.code.length - 1], note: a.why, code: { lines: painted.again, line: a.code.length, rows: a.rows, share: a.share ?? [], apart: a.apart ?? [], out: a.out } };
  }, [again, all, base, data, painted.again]);
  const frames = extra ? [...base, extra] : base;
  const frame = frames[step];
  const last = frames.length - 1;
  const reached = phase === "run" && seen >= predict.after;
  // 한 번 더 결과 장은 앞 장과 코드가 달라서(코드 장면) 비교 기준을 비워요.
  const prev = extra && step === last && data.scene === "code" ? undefined : frames[step - 1];
  const shown = phase === "run" ? frame : base[0];
  const finished = phase === "run" && seen >= base.length - 1;
  const left = rx ? rx.cases.filter((c) => caseKey(rx, c.set) !== now && !done.includes(caseKey(rx, c.set))) : [];
  const termTitle = data.scene === "table" ? (data.lang === "sql" ? "psql" : "Python") : "터미널";

  // 다음 조건으로 넘어가거나 처음으로 돌아가면 누른 버튼이 사라져요. 초점은 질문으로 옮기고, 화면은 바뀐 조건과 코드부터 보여 줘요.
  useEffect(() => {
    if (!jump.current) return;
    jump.current = false;
    asking.current?.focus({ preventScroll: Boolean(rx) });
    if (rx) (knobs.current ?? stage.current)?.scrollIntoView({ block: "start" });
  }, [set, phase, rx]);

  function go(i: number) {
    const to = Math.max(0, Math.min(last, i));
    setStep(to);
    setSeen((s) => Math.max(s, to));
    if (rx && to >= base.length - 1) onDone(now);
    if (to === 0) stage.current?.focus({ preventScroll: true }); // '이전' 버튼이 꺼지면 초점을 잃어요.
  }
  /** 화살표 키를 쓰게 초점을 옮겨요. React 장면은 길어서 그림의 맨 위가 고정 머리글 바로 아래에 오게 해요. */
  function toStage() {
    stage.current?.focus({ preventScroll: Boolean(rx) });
    if (rx) stage.current?.scrollIntoView({ block: "start" });
  }
  function toCheck() {
    check.current?.focus({ preventScroll: true });
    check.current?.scrollIntoView({ block: "start" });
  }
  function startRun(value: string) {
    setGuess(value);
    setPhase("run");
    setStep(0);
    setSeen(0);
    requestAnimationFrame(toStage);
  }
  function key(e: KeyboardEvent) {
    if (phase !== "run") return;
    if (e.key === "ArrowRight") { e.preventDefault(); go(step + 1); }
    if (e.key === "ArrowLeft") { e.preventDefault(); go(step - 1); }
  }
  function reset() {
    setPhase("predict");
    setGuess("");
    setStep(0);
    setSeen(0);
    setAgain("");
  }
  function restart() {
    jump.current = true;
    reset();
  }
  function change(to: Record<string, string>, move = false) {
    jump.current = move;
    reset();
    setSet(to);
  }
  function pickAgain(value: string) {
    setAgain(value);
    setStep(base.length);
    setSeen(base.length);
  }

  const askLine = data.scene === "code" ? data.steps[predict.after - 1].line : undefined;
  const summary = phase === "run" ? `${step === 0 ? "시작" : `${step}단계, ${frame.label}`}. ${frame.note}` : "";

  const caseHint: ReactNode = left.length > 0 && (
    <div className="tt-again">
      <h3>조건을 바꿔 보기</h3>
      <p>조건 {rx!.cases.length}가지 중 {rx!.cases.length - left.length}가지를 봤어요. 하나를 바꾸면 결과가 어떻게 달라질까요?</p>
      <div className="strip">
        <button type="button" className="primary" onClick={() => change(left[0].set, true)}>
          다음 조건 예상하기
          <ArrowRight size={15} aria-hidden="true" />
        </button>
      </div>
    </div>
  );

  return (
    <>
      <div className="split">
        <h2 id="experiment-title">{data.title}</h2>
        <a href={`#slide-${data.slide}`}>슬라이드 {data.slide}쪽</a>
      </div>
      <p>{data.why}</p>
      {rx && <p>{rx.intro}</p>}

      {rx && rx.knobs.length > 0 && (
        <div className="rx-knobs" ref={knobs}>
          {rx.knobs.map((k) => (
            <div key={k.id} role="group" aria-label={k.label}>
              <span className="rx-knob">{k.label}</span>
              <div className="strip">
                {k.options.map((o) => (
                  <button type="button" key={o.id} aria-pressed={set[k.id] === o.id} onClick={() => set[k.id] !== o.id && change({ ...set, [k.id]: o.id })}>
                    {/[()[\]{}]/.test(o.label) ? <code>{o.label}</code> : o.label}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      <ol className="tt-flow" aria-label="진행">
        <li aria-current={phase === "predict" ? "step" : undefined}>예측</li>
        <li aria-current={phase === "run" && !reached ? "step" : undefined}>실행</li>
        <li aria-current={reached ? "step" : undefined}>확인</li>
      </ol>

      {/* 화살표 키는 그림이나 아래 버튼 어디에 초점이 있어도 들어요 */}
      <div onKeyDown={key}>
      <div
        className={"tt-stage " + data.scene}
        ref={stage}
        tabIndex={phase === "run" ? 0 : -1}
        aria-label={phase === "run" ? "실행 화면. 왼쪽, 오른쪽 화살표로 단계를 넘겨요." : "시작 화면"}
      >
        <div className="tt-run">
          {data.scene !== "code" && data.scene !== "react" ? (
            <Terminal title={termTitle} frames={frames} step={phase === "run" ? step : 0} painted={[...painted.main, ...painted.again]} hideFrom={phase === "predict" ? predict.after : undefined} />
          ) : (
            <CodePane frame={phase === "run" ? frame : base[0]} lang={data.scene === "react" ? data.file : data.lang} askLine={phase === "predict" ? askLine : undefined} />
          )}
        </div>
        <div className="tt-view">
          {data.scene === "terminal" ? (
            <FolderPicture frame={shown} />
          ) : data.scene === "git" ? (
            <GitView now={shown.git!.state} prev={phase === "run" ? prev?.git?.state : undefined} panels={data.view ?? ["areas", "graph", "prs"]} />
          ) : data.scene === "table" ? (
            <TableView tables={shown.table!.tables} prev={phase === "run" ? shown.table!.prev : undefined} result={shown.table!.result} lang={data.lang} />
          ) : data.scene === "react" ? (
            <ReactView now={shown.react!.now} prev={phase === "run" ? shown.react!.prev : undefined} panels={data.view} />
          ) : (
            <VarPicture frame={phase === "run" ? frame : base[0]} prev={phase === "run" ? prev : undefined} />
          )}
        </div>
      </div>

      {phase === "predict" ? (
        <div className={rx ? "question rx-dock" : "question"}>
          {!rx && <p className="tt-lead">{data.intro}</p>}
          <h3 ref={asking} tabIndex={-1}>{predict.ask}</h3>
          <Options q={predict} pick="" onPick={startRun} />
          <button type="button" className="link tt-skip" onClick={() => startRun("")}>
            예측 없이 바로 볼게요
          </button>
        </div>
      ) : (
        <>
          <div className={rx ? "rx-dock" : undefined}>
          {rx && shown.react!.line > 0 && (
            <p className="rx-line" aria-hidden="true"><span className="tt-no">{shown.react!.line}</span><span dangerouslySetInnerHTML={{ __html: shown.react!.lines[shown.react!.line - 1].trimStart() }} /></p>
          )}
          <div className="tt-ctl">
            <div className="strip">
              <button type="button" disabled={step === 0} onClick={() => go(step - 1)}>
                <ArrowLeft size={15} aria-hidden="true" />
                이전
              </button>
              {rx && step === last ? (
                <button type="button" className="primary" onClick={toCheck}>
                  예측 확인하기
                  <ArrowDown size={15} aria-hidden="true" />
                </button>
              ) : (
                <button type="button" className="primary" disabled={step === last} onClick={() => go(step + 1)}>
                  {rx ? "다음 단계" : step === 0 ? "한 줄 실행" : "다음 줄"}
                  <ArrowRight size={15} aria-hidden="true" />
                </button>
              )}
              <span className="tt-count">{step} / {last}</span>
              <span className="tt-keys" aria-hidden="true">← → 키로도 넘겨요</span>
            </div>
            <button type="button" className="link" aria-label="처음부터" title="처음부터" onClick={restart}>
              <RotateCcw size={17} aria-hidden="true" />
            </button>
          </div>
          <p className="tt-note" aria-live="polite" aria-atomic="true">{summary}</p>
          </div>
          {rx?.foot && <p className="tt-hint">{rx.foot}</p>}

          {reached && (
            <div ref={check} tabIndex={-1} className="tt-check" role="region" aria-label="확인">
              <dl className="tt-vs">
                <div className={guess ? (guess === predict.answer ? "ok" : "no") : ""}>
                  <dt>내 예측</dt>
                  <dd>{guess || "고르지 않았어요"}</dd>
                </div>
                <div>
                  <dt>실제{rx && ` (${predict.after}단계)`}</dt>
                  <dd>{predict.answer}</dd>
                </div>
              </dl>
              <p>
                {guess === predict.answer ? "맞아요. " : guess ? "예측과 달라요. " : ""}
                {predict.why}
              </p>
              {guess && guess !== predict.answer && step !== predict.after && (
                <button type="button" className="link" onClick={() => { go(predict.after); toStage(); }}>
                  갈린 단계({predict.after}단계) 다시 보기
                </button>
              )}

              {!finished ? (
                (againQ || left.length > 0) && <p className="tt-hint">{rx ? "끝까지 넘기면" : "마지막 줄까지 실행하면"} 조건을 바꾼 문제가 하나 더 나와요.</p>
              ) : againQ ? (
                <div className="tt-again">
                  <h3>한 번 더</h3>
                  <p>{againQ.ask}</p>
                  {data.scene === "code" && (
                    <pre className="tt-snip"><code>{data.again.code.join("\n")}</code></pre>
                  )}
                  <Options q={againQ} pick={again} onPick={pickAgain} />
                  {again && (
                    <p role="status">
                      {again === againQ.answer ? "맞아요. " : `실제로는 "${againQ.answer}"${josa(againQ.answer, "이에요", "예요")}. `}
                      {againQ.why}
                    </p>
                  )}
                </div>
              ) : null}
              {finished && (!againQ || again) && caseHint}
            </div>
          )}
        </>
      )}
      </div>
    </>
  );
}
