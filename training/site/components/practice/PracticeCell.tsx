"use client";
import { useState } from "react";
import { Play, RotateCcw, Square, GitCompareArrows, LoaderCircle, Check, TriangleAlert, Presentation } from "lucide-react";
import Editor from "./Editor";
import Lines, { lcsMarks } from "./Lines";
import { renderInline } from "@/lib/inline";
import type { Kind } from "./engine";
import { STATUS, usePractice, type ViewCell } from "./use-practice";

export type { ViewCell };

export default function PracticeCell({ dir, kind, cell, size }: { dir: string; kind: Kind; cell: ViewCell; size: string }) {
  const { code, version, out, state, note, status, available, mine, cls, same, busy, warm, run, stop, edit, reset: restart } = usePractice(dir, kind, cell);
  const [cmp, setCmp] = useState(false);
  const reset = () => {
    restart();
    setCmp(false);
  };

  const lm = mine && cmp && state === "done" ? lcsMarks(mine, cls) : null;
  const marksMine = lm?.ma;
  const marksCls = lm?.mb;
  const label = cell.title ? `${cell.page}쪽 ${cell.title}` : "실습 코드";

  return (
    <article className="pc" id={`p-${cell.id}`} data-state={state}>
      <header className="pc-h">
        {cell.page ? (
          <button type="button" className="pc-pg" onClick={() => dispatchEvent(new CustomEvent("deck-go", { detail: cell.page }))} aria-label={`${cell.page}쪽 슬라이드 열기`}>
            <Presentation aria-hidden="true" />
            {cell.page}쪽
          </button>
        ) : null}
        <h3>{cell.title}</h3>
        {cell.err && <span className="pc-tag">오류 예시</span>}
      </header>
      <Editor value={code} lang={kind} label={`${label} 코드 칸`} onChange={edit} readOnly={busy} onRun={run} onFocus={warm} version={version} />
      <div className="pc-bar">
        {busy ? (
          <button type="button" className="btn" onClick={() => stop()}>
            <Square aria-hidden="true" />
            멈추기
          </button>
        ) : (
          <button type="button" className="btn pri" onClick={run} disabled={!available} onPointerEnter={warm} onFocus={warm}>
            <Play aria-hidden="true" />
            실행
          </button>
        )}
        <button type="button" className="btn" onClick={reset} disabled={busy || (code === cell.code && out === null && !note && !cmp)}>
          <RotateCcw aria-hidden="true" />
          처음으로
        </button>
        <button type="button" className="btn" aria-pressed={cmp} onClick={() => setCmp((v) => !v)}>
          <GitCompareArrows aria-hidden="true" />
          <span className="wide">수업 출력과 </span>비교
        </button>
        <span className="pc-st" aria-live="polite">
          {busy && (
            <>
              <LoaderCircle className="spin" aria-hidden="true" />
              {STATUS[status] ?? STATUS.running}
              {status === "loading" && size ? ` (처음 한 번, 약 ${size})` : ""}
            </>
          )}
          {same === true && (
            <span className="ok">
              <Check aria-hidden="true" />
              수업 출력과 같아요
            </span>
          )}
          {same === false && (
            <span className="warn">
              <TriangleAlert aria-hidden="true" />
              수업 출력과 달라요
            </span>
          )}
        </span>
      </div>
      {cell.diff && <p className="pc-diff" dangerouslySetInnerHTML={{ __html: renderInline(cell.diff) }} />}
      {note && <p className="pc-note" role="status">{note}</p>}
      {(out !== null || cmp) && (
        <div className={`pc-res${cmp ? " two" : ""}`}>
          {out !== null && (
            <div>
              {cmp && <small>내 출력</small>}
              {out.length || busy ? <Lines lines={out} kind={kind} marks={marksMine} label="내 출력" /> : <pre className="pc-out empty">(출력 없음)</pre>}
            </div>
          )}
          {cmp && (
            <div>
              <small>수업 출력{cell.cut ? ` (앞 ${cell.expect.length.toLocaleString()}줄)` : ""}</small>
              {cls.length ? <Lines lines={cell.expect} kind={kind} marks={marksCls} label="수업 출력" /> : <pre className="pc-out empty">(출력 없음)</pre>}
            </div>
          )}
        </div>
      )}
    </article>
  );
}
