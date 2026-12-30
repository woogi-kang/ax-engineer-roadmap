"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import CopyText from "../CopyText";
import kit from "./SimKit.module.css";

/** 도입 시뮬레이션이 함께 쓰는 틀. 한 편에서만 쓰는 화면은 그 편의 파일에 둬요. */

export type Tone = "ok" | "wrong" | "never";
const TONE_TEXT: Record<Tone, string> = { ok: "맞음", wrong: "틀림", never: "금지" };

/** 움직임을 줄여 달라고 한 화면인지. 브라우저에서만 불러요. */
export const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// ───────── 단계 ─────────
export type Steps = { step: number; reached: number; go: (n: number) => void; reset: () => void; title: React.RefObject<HTMLHeadingElement | null> };

/** 지금 단계와 가 본 단계를 기억해요. 단계를 옮기면 새 단계의 제목부터 읽게 해요. */
export function useSteps(): Steps {
  const [step, setStep] = useState(0);
  const [reached, setReached] = useState(0);
  const title = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);
  useEffect(() => {
    if (!moved.current) return;
    title.current?.focus();
    // 제목에 이미 초점이 있으면 focus만으로는 화면이 움직이지 않아요.
    title.current?.scrollIntoView({ block: "nearest" });
  }, [step]);
  const go = (n: number) => {
    moved.current = true;
    setStep(n);
    setReached((r) => Math.max(r, n));
  };
  const reset = () => {
    moved.current = true;
    setStep(0);
    setReached(0);
  };
  return { step, reached, go, reset, title };
}

/** `short`는 좁은 화면에서 쓰는 짧은 단계 이름이에요. */
export function SimFrame({ names, short, steps, children }: { names: readonly string[]; short?: readonly string[]; steps: Steps; children: ReactNode }) {
  const list = useRef<HTMLOListElement>(null);
  // 좁은 화면에서는 단계 줄이 옆으로 넘쳐서, 지금 단계가 보이게 옮겨요
  useEffect(() => {
    const now = list.current?.children[steps.step] as HTMLElement | undefined;
    if (now) list.current!.scrollLeft = now.offsetLeft - list.current!.offsetLeft - 40;
  }, [steps.step]);
  return (
    <div className={kit.sim}>
      <ol ref={list} className={kit.steps} aria-label="시뮬레이션 단계">
        {names.map((s, i) => (
          <li key={s}>
            <button type="button" aria-current={i === steps.step ? "step" : undefined} disabled={i > steps.reached} onClick={() => steps.go(i)}>{short && short[i] !== s ? <><span className={kit.long}>{s}</span><span className={kit.short}>{short[i]}</span></> : s}</button>
          </li>
        ))}
      </ol>
      <h2 ref={steps.title} tabIndex={-1}>{names[steps.step]}</h2>
      {children}
    </div>
  );
}

// ───────── 글과 고르기 ─────────
/** 숫자의 등급. 공개 수치, 조사 범위, 가정 가운데 하나를 적어요. */
export type Level = "공개 수치" | "조사 범위" | "가정";
export function Tag({ level }: { level: Level }) {
  return <i className={kit.tag}>{level}</i>;
}

/** 주고받은 말. `me`와 이름이 같은 쪽을 오른쪽에 둬요. */
export function Lines({ lines, me }: { lines: readonly (readonly [who: string, text: string])[]; me?: string }) {
  return (
    <ul className={kit.lines}>
      {lines.map(([who, text], i) => (
        <li key={i} className={who === me ? kit.me : undefined}><b>{who}</b><span>{text}</span></li>
      ))}
    </ul>
  );
}

/** 짧은 이름만 있는 고르기 */
export function Choice<T extends string>({ legend, name, options, value, onPick }: {
  legend: string; name: string; options: Record<T, string>; value: T | null; onPick: (v: T) => void;
}) {
  return (
    <fieldset className={kit.choice}>
      <legend>{legend}</legend>
      {(Object.keys(options) as T[]).map((k) => (
        <label key={k}>
          <input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} />
          <span>{options[k]}</span>
        </label>
      ))}
    </fieldset>
  );
}

/** 제목과 설명이 함께 있는 카드 고르기. 세 개를 나란히 놓아요. */
export function Cards<T extends string>({ legend, name, options, value, onPick }: {
  legend: string; name: string; options: readonly { id: T; title: string; desc: string }[]; value: T | null; onPick: (v: T) => void;
}) {
  return (
    <fieldset className={kit.cards}>
      <legend className="sr-only">{legend}</legend>
      {options.map((o) => (
        <label key={o.id}>
          <input type="radio" name={name} checked={value === o.id} onChange={() => onPick(o.id)} />
          <span><b>{o.title}</b>{o.desc}</span>
        </label>
      ))}
    </fieldset>
  );
}

/** 보고서와 현장의 말을 따로 여는 버튼. 누르지 않으면 신호를 놓쳐요. */
export function Voices<T extends string>({ items, heard, onHear }: {
  items: readonly { id: T; button: string; who: string; text: string }[]; heard: readonly T[]; onHear: (id: T) => void;
}) {
  return (
    <>
      <div className={kit.answers}>
        {items.map((v) => (
          <button key={v.id} type="button" className="btn" aria-expanded={heard.includes(v.id)} onClick={() => onHear(v.id)}>{v.button}</button>
        ))}
      </div>
      <div role="status" className={kit.voices}>
        {items.filter((v) => heard.includes(v.id)).map((v) => <blockquote key={v.id}><b>{v.who}</b>{v.text}</blockquote>)}
      </div>
    </>
  );
}

export function Slider({ label, value, unit, tag, min, max, step = 1, onChange }: {
  label: string; value: number; unit: string; tag?: Level; min: number; max: number; step?: number; onChange: (n: number) => void;
}) {
  return (
    <label className={kit.slider}>
      <span>{label} <b>{value}{unit}</b> {tag && <Tag level={tag} />}</span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </label>
  );
}

// ───────── 채점 ─────────
export type Mark = { id: string; title: string; tone: Tone };

/** 맞음, 틀림, 금지를 색과 글자로 함께 보여 줘요. */
export function Verdict({ tone }: { tone: Tone }) {
  return <b className={kit[tone]}>{TONE_TEXT[tone]}</b>;
}

/** 채점 결과가 위쪽 메뉴 뒤나 화면 아래로 밀렸으면 보이는 곳으로 옮겨요. */
function showResult() {
  const box = document.querySelector(`.${kit.result}`), top = box?.getBoundingClientRect().top ?? 0;
  if (box && (top < parseFloat(getComputedStyle(box).scrollMarginTop) || top > innerHeight / 2)) box.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
}

/** 채점할 때마다 칸을 하나씩 열어요. 움직임을 줄인 화면에서는 한 번에 보여 줘요. */
export function useReveal(total: number, attempts: number): { shown: number; done: boolean } {
  const [shown, setShown] = useState(attempts ? total : 0);
  const seen = useRef(attempts);
  const done = attempts > 0 && shown >= total;
  const was = useRef(done);
  // 결과 제목은 채점이 끝난 뒤에 나타나기도 해요. 그때 한 번 더 맞춰요.
  useEffect(() => {
    if (done && !was.current) showResult();
    was.current = done;
  }, [done]);
  useEffect(() => {
    if (seen.current === attempts) return;
    seen.current = attempts;
    if (attempts) showResult();
    if (calm()) { setShown(total); return; }
    setShown(0);
    const timer = setInterval(() => setShown((v) => {
      if (v + 1 >= total) clearInterval(timer);
      return Math.min(v + 1, total);
    }), 90);
    return () => clearInterval(timer);
  }, [attempts, total]);
  return { shown, done };
}

/** 채점 결과 칸. 누르면 그 문제의 풀이를 열어요. */
export function ScoreGrid({ rows, shown, open, onOpen, label }: {
  rows: readonly Mark[]; shown: number; open: string | null; onOpen: (id: string | null) => void; label: string;
}) {
  const done = shown >= rows.length;
  return (
    <div className={kit.grid} role="group" aria-label={label}>
      {rows.map((r, i) => i < shown ? (
        <button key={r.id} type="button" className={kit[r.tone]} disabled={!done} aria-pressed={open === r.id} aria-label={`${r.id}번 ${r.title}, ${TONE_TEXT[r.tone]}`} onClick={() => onOpen(open === r.id ? null : r.id)}>
          <small>{r.id}</small>{TONE_TEXT[r.tone]}
        </button>
      ) : <span key={r.id} aria-hidden="true"><small>{r.id}</small></span>)}
    </div>
  );
}

export function PassBadge({ pass }: { pass: boolean }) {
  return <span className={`badge ${pass ? "ok" : "err"}`}>{pass ? "통과" : "미달"}</span>;
}

// ───────── 가져가기 ─────────
/** 학습자의 결정으로 만든 문서를 보여 주고 내려받게 해요. */
export function SaveDoc({ doc, file, label }: { doc: string; file: string; label: string }) {
  const save = () => {
    const url = URL.createObjectURL(new Blob([doc], { type: "text/markdown;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = file;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <>
      <pre className={kit.doc} tabIndex={0} aria-label={label}>{doc}</pre>
      <div className={kit.foot}>
        <button type="button" className="btn pri" onClick={save}>문서 내려받기</button>
        <CopyText text={doc} label="문서 복사" />
      </div>
    </>
  );
}

/** 결정을 마친 뒤에만 보여 주는 실제 사건과 출처 */
export function RealCase({ children }: { children: ReactNode }) {
  return <section className={kit.real}><h3>실제로 있었던 일</h3>{children}</section>;
}

export { kit };
