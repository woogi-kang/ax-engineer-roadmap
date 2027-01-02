"use client";
// 화면을 다 쓰는 "실습"이에요. 왼쪽에 문제, 오른쪽에 코드와 실행 결과를 두고, 좁은 화면에서는 문제와 코드를 탭으로 오가요.
// 실행 방식은 교안 안의 실습 칸과 같아요(use-practice.ts, engine.ts). 주소 끝이 #practice일 때 열려요(open.ts).
import { useEffect, useRef, useState } from "react";
import { Check, ChevronDown, ListChecks, LoaderCircle } from "lucide-react";
import { inertBehind } from "@/lib/inert-behind";
import { renderInline } from "@/lib/inline";
import { tabKeys } from "@/lib/tab-keys";
import Editor from "./Editor";
import Lines, { lcsMarks } from "./Lines";
import type { Kind } from "./engine";
import { closePractice, forgetPractice, practiceOpened, PRACTICE_EVENT } from "./open";
import type { AnyCell, PartView } from "./PracticeBox";
import ReplayCell from "./ReplayCell";
import { SCENES, type Scene } from "./scenes";
import { STATUS, usePractice } from "./use-practice";
import { verdict } from "./verdict";
import "./practice.css";
import "./practice-screen.css";

type RunCell = Extract<AnyCell, { kind: Kind }>;
type ReplayCellView = Extract<AnyCell, { kind: "replay" }>;
type Item = { part: string; cell: RunCell | ReplayCellView };
type Tab = "problem" | "code";

const FILE: Record<Kind, string> = { python: "main.py", sql: "query.sql", js: "main.js" };
const LEAD: Record<Kind | "replay", string> = {
  python: "코드를 고쳐서 바로 실행해 봐요. 브라우저 안에서 파이썬 3.14가 돌아가요.",
  sql: "SQL을 고쳐서 바로 실행해 봐요. 브라우저 안에서 PostgreSQL 19가 돌아가요. 수업은 PostgreSQL 18이라서 화면이 조금 다를 수 있어요.",
  js: "코드를 고쳐서 바로 실행해 봐요. 브라우저 안의 자바스크립트 엔진으로 바로 돌아가요.",
  replay: "실행하지 않는 칸이에요. 수업에서 친 명령을 똑같이 치면 그때 나온 화면이 나와요.",
};

const Html = ({ text }: { text: string }) => <span dangerouslySetInnerHTML={{ __html: renderInline(text) }} />;
const toSlide = (page: number) => {
  closePractice(true);
  dispatchEvent(new CustomEvent("deck-go", { detail: page }));
};

function Problem({ cell, scene }: { cell: Item["cell"]; scene?: Scene }) {
  const err = cell.kind !== "replay" && cell.err;
  return (
    <section className="ps-problem" id="ps-problem" role="tabpanel" aria-labelledby="ps-tab-problem">
      <h2 tabIndex={-1}><Html text={scene?.title ?? cell.title ?? "실습"} /></h2>
      {scene ? (
        <>
          {scene.picture}
          <p><Html text={scene.text} /></p>
        </>
      ) : (
        <>
          {err && <p>일부러 오류를 내는 코드예요. 실행해서 어떤 오류가 나는지 읽어 보세요.</p>}
          {cell.diff && <p><Html text={cell.diff} /></p>}
          <p>{LEAD[cell.kind]}</p>
          {cell.page && <button type="button" className="ps-slide" onClick={() => toSlide(cell.page!)}>슬라이드 {cell.page}쪽 다시 보기</button>}
        </>
      )}
    </section>
  );
}

function RunExercise({ dir, cell, scene, drafts, go }: { dir: string; cell: RunCell; scene?: Scene; drafts: Map<string, string>; go: (tab: Tab) => void }) {
  const from = scene?.start ?? cell.code;
  const p = usePractice(dir, cell.kind, cell, drafts.get(cell.id) ?? from, from);
  const [answer, setAnswer] = useState(false);
  const done = p.state === "done";
  const said = done && !p.note && p.out ? verdict(cell.kind, cell, p.out) : null;
  const pair = answer && done && p.mine && said?.tone !== "ok" ? lcsMarks(p.mine, p.cls) : null;
  const marks = pair?.ma ?? p.out?.map((_, i) => !!said?.marks.includes(i));
  const name = scene?.title ?? cell.title ?? "실습";
  const edit = (code: string) => {
    drafts.set(cell.id, code);
    p.edit(code);
  };
  return (
    <>
      <div className="ps-main">
        <Problem cell={cell} scene={scene} />
        <section className="ps-code" id="ps-code" role="tabpanel" aria-labelledby="ps-tab-code">
          <p className="ps-file">{scene?.file ?? FILE[cell.kind]}</p>
          <Editor value={p.code} lang={cell.kind} label={`${name} 코드 칸, Esc를 누르면 실행 단추로 나가요`} onChange={edit} readOnly={p.busy} onRun={p.run} onFocus={p.warm} version={p.version} />
          <div className="ps-said">
            <h3>실행 결과</h3>
            <p role="status" data-tone={said?.tone}>
              {p.busy && <><LoaderCircle className="spin" aria-hidden="true" />{STATUS[p.status] ?? STATUS.running}{p.status === "loading" && cell.size ? ` (약 ${cell.size})` : ""}</>}
              {said?.tone === "ok" && <Check aria-hidden="true" strokeWidth={2.6} />}
              {said?.text}
            </p>
          </div>
          <div className={`ps-out${answer ? " two" : ""}`}>
            <div>
              {answer && <small>내 결과</small>}
              {p.note && <p role="status">{p.note}</p>}
              {p.out?.length ? <Lines lines={p.out} kind={cell.kind} marks={marks} label="실행 결과" />
                : !p.note && <p>{done ? "찍은 값이 없어요." : p.busy ? "" : "실행하면 여기에 결과가 나와요"}</p>}
              {/* 좁은 화면에는 아래 단추 줄에 답 보기가 없어서, 맞지 않았을 때 여기에 둬요 */}
              {(answer || (done && said?.tone !== "ok")) && <button type="button" className="btn ps-peek" onClick={() => setAnswer(!answer)}>{answer ? "답 숨기기" : "답 보기"}</button>}
            </div>
            {answer && (
              <div>
                <small>수업 결과{cell.cut ? ` (앞 ${cell.expect.length.toLocaleString()}줄)` : ""}</small>
                {p.cls.length ? <Lines lines={cell.expect} kind={cell.kind} marks={pair?.mb} label="수업 결과" /> : <p>찍히는 값이 없어요.</p>}
              </div>
            )}
          </div>
        </section>
      </div>
      <div className="ps-foot">
        <button type="button" className="btn ps-answer" aria-pressed={answer} onClick={() => setAnswer(!answer)}>답 보기</button>
        <button type="button" className="btn ps-reset" disabled={p.busy} onClick={() => { drafts.delete(cell.id); setAnswer(false); p.reset(); }}>처음 코드로</button>
        <button type="button" className={`btn ps-run${p.busy ? "" : " pri"}`} disabled={!p.busy && !p.available} onClick={p.busy ? p.stop : p.run} onPointerEnter={p.warm} onFocus={p.warm}>{p.busy ? "멈추기" : "실행하기"}</button>
        <button type="button" className="btn pri ps-write" onClick={() => go("code")}>코드 쓰기</button>
      </div>
    </>
  );
}

/** 터미널 칸은 실행하지 않고 따라 쳐요. 파이썬과 터미널이 섞인 강의에만 나와요. */
function ReplayExercise({ cell, go }: { cell: ReplayCellView; go: (tab: Tab) => void }) {
  return (
    <>
      <div className="ps-main">
        <Problem cell={cell} />
        <section className="ps-code ps-replay" id="ps-code" role="tabpanel" aria-labelledby="ps-tab-code"><ReplayCell cell={{ ...cell, diff: undefined }} /></section>
      </div>
      <div className="ps-foot ps-foot-replay"><button type="button" className="btn pri ps-write" onClick={() => go("code")}>명령 치기</button></div>
    </>
  );
}

function Screen({ dir, level, bar, items, at, setAt, drafts }: { dir: string; level?: string; bar: React.ReactNode; items: Item[]; at: number; setAt: (n: number) => void; drafts: Map<string, string> }) {
  const box = useRef<HTMLDialogElement>(null);
  const pick = useRef<HTMLButtonElement>(null);
  const [tab, setTab] = useState<Tab>("problem");
  const [list, setList] = useState(false);
  const { cell } = items[at];
  const scene = SCENES[dir]?.[cell.id];

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const from = document.activeElement;
    const overflow = document.body.style.overflow;
    el.showModal();
    const unlock = inertBehind(el);
    document.body.style.overflow = "hidden";
    return () => {
      unlock();
      el.close();
      document.body.style.overflow = overflow;
      // 주소로 바로 들어왔으면 돌아갈 단추가 없어서, 보고 있던 탭에 초점을 둬요
      const to = from instanceof HTMLElement && from !== document.body && from.isConnected ? from : document.querySelector<HTMLElement>('.lesson-links [aria-selected="true"]');
      to?.focus({ preventScroll: true });
    };
  }, []);

  // 처음 열 때와 문제를 바꿀 때 제목부터 읽게 해요
  useEffect(() => {
    box.current?.querySelector<HTMLElement>(".ps-problem h2")?.focus({ preventScroll: true });
  }, [at]);
  useEffect(() => {
    if (!list) return;
    const now = box.current?.querySelector<HTMLElement>('.ps-list [aria-current="true"]');
    now?.scrollIntoView({ block: "center" });
    now?.focus({ preventScroll: true });
  }, [list]);

  const show = (n: number) => {
    setAt(n);
    setTab("problem");
    setList(false);
  };
  const go = (to: Tab) => {
    setTab(to);
    box.current?.querySelector<HTMLElement>(`#ps-tab-${to}`)?.focus();
  };
  const keys = (e: React.KeyboardEvent) => {
    // 뒤에 있는 확인 문제의 숫자 키와 슬라이드의 F 키가 같이 눌리지 않게 해요. 찾기(/, Ctrl+K)는 그대로 둬요
    if (e.key !== "/" && !e.ctrlKey && !e.metaKey) e.stopPropagation();
    if (e.key !== "Escape" || e.nativeEvent.isComposing) return;
    const handled = e.defaultPrevented;
    e.preventDefault();
    if (handled) return;
    if (list) {
      setList(false);
      pick.current?.focus();
    } else if ((e.target as HTMLElement).closest(".cm-editor")) box.current?.querySelector<HTMLElement>(".ps-run")?.focus();
    else closePractice();
  };

  return (
    <dialog ref={box} className="ps on-dark" aria-label="실습" data-tab={tab} onKeyDown={keys}
      onCancel={(e) => {
        e.preventDefault();
        closePractice();
      }}
      onClose={() => { if (!box.current?.open) closePractice(); }}
      onClick={(e) => {
        const el = e.target as HTMLElement;
        if (list && !el.closest(".ps-list, .ps-pick")) setList(false);
        if (e.ctrlKey || e.metaKey || e.shiftKey || !el.closest("[data-practice-close]")) return;
        e.preventDefault();
        closePractice();
      }}>
      {bar}
      <div className="ps-head">
        <button ref={pick} type="button" className="ps-pick" aria-expanded={list} aria-controls="ps-list" onClick={() => setList(!list)}>
          <span>실습</span>
          <span className="sr-only">, 문제 고르기</span>
          <ChevronDown aria-hidden="true" className="wide" />
          <ListChecks aria-hidden="true" className="narrow" />
        </button>
        <div className="ps-tabs" role="tablist" aria-label="문제와 코드" onKeyDown={tabKeys}>
          {([["problem", "문제"], ["code", "코드"]] as const).map(([id, name]) => (
            <button key={id} type="button" role="tab" id={`ps-tab-${id}`} aria-controls={`ps-${id}`} aria-selected={tab === id} tabIndex={tab === id ? 0 : -1} onClick={() => setTab(id)}>{name}</button>
          ))}
        </div>
        {level && <span className="lv" data-lv={level}>{level}</span>}
      </div>
      {list && (
        <div className="ps-list" id="ps-list">
          <div className="ps-step">
            <button type="button" className="btn" disabled={at === 0} onClick={() => show(at - 1)}>이전 문제</button>
            <span>{at + 1} / {items.length}</span>
            <button type="button" className="btn" disabled={at === items.length - 1} onClick={() => show(at + 1)}>다음 문제</button>
          </div>
          <ol>
            {items.map((x, i) => (
              <li key={x.cell.id}>
                {x.part !== items[i - 1]?.part && <h3><Html text={x.part} /></h3>}
                <button type="button" aria-current={i === at} onClick={() => show(i)}>
                  <span>{i + 1}</span>
                  <b><Html text={x.cell.title ?? "실습"} /></b>
                  {x.cell.page && <small>{x.cell.page}쪽</small>}
                </button>
              </li>
            ))}
          </ol>
          {scene && cell.page && <button type="button" className="ps-slide" onClick={() => toSlide(cell.page!)}>지금 문제가 나온 슬라이드 {cell.page}쪽 보기</button>}
        </div>
      )}
      {cell.kind === "replay" ? <ReplayExercise key={cell.id} cell={cell} go={go} /> : <RunExercise key={cell.id} dir={dir} cell={cell} scene={scene} drafts={drafts} go={go} />}
    </dialog>
  );
}

export default function PracticeScreen({ dir, level, parts, bar }: {
  /** 강의 폴더 이름 */
  dir: string;
  /** 난이도(입문, 기초, 응용) */
  level?: string;
  /** practiceParts(dir) */
  parts: PartView[];
  /** 위에 놓을 강의 띠. data-practice-close가 붙은 링크를 누르면 읽던 강의로 돌아가요 */
  bar: React.ReactNode;
}) {
  const items = parts.flatMap((part) => part.cells.flatMap((cell): Item[] => (cell.kind === "html" || cell.kind === "dom" || cell.kind === "react" ? [] : [{ part: part.name, cell }])));
  const find = (id?: string) => items.findIndex((x) => x.cell.id === id);
  const [open, setOpen] = useState(false);
  const [at, setAt] = useState(() => Math.max(0, find(Object.keys(SCENES[dir] ?? {})[0])));
  const [drafts] = useState(() => new Map<string, string>()); // 닫았다 열거나 다른 문제에 다녀와도 고치던 코드가 남아요

  useEffect(() => {
    const sync = (e?: Event) => {
      const on = practiceOpened();
      if (!on) forgetPractice();
      const to = find((e as CustomEvent<string> | undefined)?.detail);
      if (to >= 0) setAt(to);
      setOpen(on);
    };
    sync();
    const names = ["hashchange", "popstate", PRACTICE_EVENT];
    names.forEach((n) => addEventListener(n, sync));
    return () => {
      names.forEach((n) => removeEventListener(n, sync));
      forgetPractice();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (!open || !items.length) return null;
  return <Screen dir={dir} level={level} bar={bar} items={items} at={at} setAt={setAt} drafts={drafts} />;
}
