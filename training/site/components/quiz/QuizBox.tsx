"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { Check, X, RotateCcw, Presentation, ArrowRight, ArrowLeft } from "lucide-react";
import { plainInline, renderInline } from "@/lib/inline";

export type ViewQ = { id: string; q: string; code?: string; codeHtml?: string; choices: string[]; answer: number; notes?: string[]; explain: string; page: number };
export type ViewPart = { name: string; range: string; questions: ViewQ[] };

const go = (page: number) => dispatchEvent(new CustomEvent("deck-go", { detail: page }));
/** 보기 길이를 잴 때만 써요(화면에 넣지 않아요). 태그와 문자 참조를 한 글자로 세요. */
function textLength(html: string): number {
  let n = 0;
  let tag = false;
  let ent = false;
  for (const ch of html) {
    if (tag) tag = ch !== ">";
    else if (ch === "<") tag = true;
    else if (ent) ent = ch !== ";";
    else {
      if (ch === "&") ent = true;
      n++;
    }
  }
  return n;
}

/** 문제 코드와 보기. 코드와 보기가 짧으면 나란히 놓아요. */
export function Choices({ q, pick, onPick }: { q: ViewQ; pick?: number; onPick: (k: number) => void }) {
  const answered = pick !== undefined;
  return (
    <div className={q.code && q.choices.every((c) => textLength(c) <= 22) ? "qz-body pair" : "qz-body"}>
      {q.code && (
        <pre className="qz-code">
          {q.codeHtml ? <code className="hl" dangerouslySetInnerHTML={{ __html: q.codeHtml }} /> : <code>{q.code}</code>}
        </pre>
      )}
      <div className="qz-choices" role="group" aria-label="보기">
        {q.choices.map((c, k) => {
          const state = !answered ? "" : k === q.answer ? "ok" : k === pick ? "no" : "dim";
          return (
            <button key={k} type="button" className={`qz-c ${state}`} aria-pressed={pick === k} aria-disabled={answered} onClick={() => !answered && onPick(k)}>
              <span className="qz-t" dangerouslySetInnerHTML={{ __html: c }} />
              {state === "ok" && <span className="qz-r">{pick === k ? "맞았어요" : "정답"}<Check aria-hidden="true" /></span>}
              {state === "no" && <span className="qz-r">다시 볼까요<X aria-hidden="true" /></span>}
            </button>
          );
        })}
      </div>
    </div>
  );
}

/** 고른 보기의 설명과 해설 */
export function Feedback({ q, pick }: { q: ViewQ; pick: number }) {
  return (
    <div className={`qz-fb ${pick === q.answer ? "ok" : "no"}`} role="status">
      <span className="sr-only">{pick === q.answer ? "맞았어요" : `정답은 ${q.answer + 1}번이에요`}</span>
      {pick !== q.answer && q.notes?.[pick] && (
        <p className="qz-why"><span>고른 {pick + 1}번</span> <span dangerouslySetInnerHTML={{ __html: q.notes[pick] }} /></p>
      )}
      <p dangerouslySetInnerHTML={{ __html: q.explain }} />
    </div>
  );
}

type Item = { q: ViewQ; part: number };

/**
 * 확인 문제를 한 문제씩 풀어요. 고르면 바로 맞았는지와 해설이 나오고, 다음 문제로 넘어가요.
 * 다 풀면 틀린 문제만 모아 다시 풀 수 있어요. 고른 답은 이 화면에만 있고 어디에도 저장하지 않아요.
 * 키보드: 1~4로 고르고 Enter로 다음 문제. 문제가 화면에 보이면 초점이 어디에 있어도 들어요(글자를 치는 칸은 빼고).
 */
export default function QuizBox({ parts }: { parts: ViewPart[] }) {
  const all = useMemo<Item[]>(() => parts.flatMap((p, part) => p.questions.map((q) => ({ q, part }))), [parts]);
  const [queue, setQueue] = useState<number[]>(() => all.map((_, i) => i));
  const [pos, setPos] = useState(0);
  const [picks, setPicks] = useState<Record<string, number>>({});
  const [round, setRound] = useState(1);
  const card = useRef<HTMLDivElement>(null);
  const next = useRef<HTMLButtonElement>(null);
  const moved = useRef(false);

  const finished = pos >= queue.length;
  const item = finished ? null : all[queue[pos]];
  const pick = item ? picks[item.q.id] : undefined;
  const answered = pick !== undefined;

  useEffect(() => {
    if (!moved.current) return;
    const el = card.current;
    if (!el) return;
    el.focus({ preventScroll: true });
    const r = el.getBoundingClientRect();
    if (r.top < 60 || r.top > innerHeight * 0.6) el.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [pos, round]);
  useEffect(() => {
    if (!answered || !next.current) return;
    next.current.focus({ preventScroll: true });
    next.current.scrollIntoView({ block: "nearest" });
  }, [answered]);

  const digit = useRef<(e: KeyboardEvent) => void>(() => {});
  useEffect(() => {
    digit.current = (e) => {
      const t = e.target instanceof HTMLElement ? e.target : null;
      if (!item || answered || document.querySelector("dialog[open]") || e.altKey || e.ctrlKey || e.metaKey || t?.isContentEditable || t?.closest("input, textarea, select")) return;
      const r = card.current?.getBoundingClientRect();
      if (!r?.height || r.bottom < 0 || r.top > innerHeight || !/^[1-9]$/.test(e.key) || Number(e.key) > item.q.choices.length) return;
      e.preventDefault();
      choose(Number(e.key) - 1);
    };
  });
  useEffect(() => {
    const on = (e: KeyboardEvent) => digit.current(e);
    addEventListener("keydown", on);
    return () => removeEventListener("keydown", on);
  }, []);

  const move = (to: number) => {
    moved.current = true;
    setPos(to);
  };
  const choose = (k: number) => {
    if (!item || answered) return;
    setPicks((p) => ({ ...p, [item.q.id]: k }));
  };
  const restart = (only?: number[]) => {
    moved.current = true;
    const list = only ?? all.map((_, i) => i);
    setPicks((p) => {
      const n = { ...p };
      list.forEach((i) => delete n[all[i].q.id]);
      return n;
    });
    setQueue(list);
    setPos(0);
    setRound((r) => r + 1);
  };

  const wrong = queue.filter((i) => picks[all[i].q.id] !== all[i].q.answer);
  const right = queue.length - wrong.length;
  const doneCount = queue.filter((i) => picks[all[i].q.id] !== undefined).length;
  const partStart = (k: number) => queue.findIndex((i) => all[i].part === k);

  return (
    <div className="qz">
      <div className="qz-top">
        <div className="qz-prog" aria-hidden="true">
          <i style={{ width: `${(Math.min(doneCount, queue.length) / queue.length) * 100}%` }} />
        </div>
        <span className="qz-count" aria-live="polite">
          {finished ? `${queue.length}문제 다 풀었어요` : `${pos + 1} / ${queue.length}`}
          {round > 1 && !finished && <small> · 다시 풀기</small>}
        </span>
        {parts.length > 1 && round === 1 && (
          <label className="qz-jump">
            <span className="sr-only">다른 파트의 확인 문제로 건너뛰기</span>
            <select
              value={item ? item.part : ""}
              onChange={(e) => {
                const k = partStart(Number(e.target.value));
                if (k >= 0) move(k);
              }}
            >
              {finished && <option value="">파트 고르기</option>}
              {parts.map((p, k) => (
                <option key={p.name} value={k}>
                  {plainInline(p.name)}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>

      {item ? (
        <div className="qz-card" ref={card} tabIndex={-1} aria-label={`${pos + 1}번 문제`}>
          <p className="qz-meta">
            <span dangerouslySetInnerHTML={{ __html: renderInline(parts[item.part].name) }} />
            <span aria-hidden="true"> · </span>
            <button type="button" className="qz-pg" onClick={() => go(item.q.page)}>
              <Presentation aria-hidden="true" />
              {item.q.page}쪽
            </button>
          </p>
          <p className="qz-ask" dangerouslySetInnerHTML={{ __html: item.q.q }} />
          <Choices q={item.q} pick={pick} onPick={choose} />
          {answered ? (
            <Feedback q={item.q} pick={pick} />
          ) : (
            <p className="qz-tip">숫자 키 1~{item.q.choices.length}로도 고를 수 있어요.</p>
          )}
          <div className="qz-nav">
            <button type="button" className="qz-back" onClick={() => move(pos - 1)} disabled={pos === 0}>
              <ArrowLeft aria-hidden="true" />
              이전
            </button>
            {answered && pick !== item.q.answer && (
              <button type="button" onClick={() => go(item.q.page)}>
                <Presentation aria-hidden="true" />
                {item.q.page}쪽 다시 보기
              </button>
            )}
            <button type="button" ref={next} className="pri" onClick={() => move(pos + 1)} disabled={!answered}>
              {pos === queue.length - 1 ? "결과 보기" : "다음 문제"}
              <ArrowRight aria-hidden="true" />
            </button>
          </div>
        </div>
      ) : (
        <div className="qz-card qz-end" ref={card} tabIndex={-1} aria-label="결과">
          <p className="qz-score">
            {queue.length}문제 중 <b>{right}개</b> 맞혔어요.
          </p>
          {wrong.length ? (
            <>
              <p className="qz-sub">틀린 문제는 슬라이드의 그 쪽을 다시 보고 풀어 보세요.</p>
              <ol className="qz-wrong">
                {wrong.map((i) => (
                  <li key={all[i].q.id}>
                    <span className="qz-wq" dangerouslySetInnerHTML={{ __html: all[i].q.q }} />
                    <button type="button" className="qz-pg" onClick={() => go(all[i].q.page)}>
                      <Presentation aria-hidden="true" />
                      {all[i].q.page}쪽
                    </button>
                  </li>
                ))}
              </ol>
            </>
          ) : (
            <p className="qz-sub">다 맞혔어요. 이 강의 내용은 잘 잡혀 있어요.</p>
          )}
          <div className="qz-nav">
            <button type="button" onClick={() => restart()}>
              <RotateCcw aria-hidden="true" />
              처음부터 다시
            </button>
            {wrong.length > 0 && (
              <button type="button" className="pri" onClick={() => restart(wrong)}>
                틀린 {wrong.length}문제만 다시
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
