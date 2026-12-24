"use client";
import { tabKeys } from "@/lib/tab-keys";
import { useState } from "react";
import PracticeCell, { type ViewCell } from "./PracticeCell";
import ReplayCell, { type ReplayView } from "./ReplayCell";
import HtmlCell, { type HtmlView } from "./HtmlCell";
import DomCell, { type DomView } from "./DomCell";
import ReactCell, { type ReactView } from "./ReactCell";
import type { Kind } from "./engine";
import { renderInline } from "@/lib/inline";

export type AnyCell =
  | ({ kind: Kind; size: string } & ViewCell)
  | ({ kind: "replay" } & ReplayView)
  | ({ kind: "html" } & HtmlView)
  | ({ kind: "dom" } & DomView)
  | ({ kind: "react" } & ReactView);
export type PartView = { name: string; cells: AnyCell[] };

/** 파트 고르기 버튼과 그 파트의 실습 칸들 */
export default function PracticeBox({ dir, parts }: { dir: string; parts: PartView[] }) {
  const [pick, setPick] = useState(0);
  const [all, setAll] = useState(false);
  const part = parts[pick];
  const FIRST = 4; // 처음에는 몇 칸만 보여 주고 나머지는 더 보기로
  const list = all ? part.cells : part.cells.slice(0, FIRST);
  return (
    <>
      {parts.length > 1 && (
        <div className="fchips pc-parts" role="tablist" onKeyDown={tabKeys} aria-label="파트 고르기">
          {parts.map((p, i) => (
            <button key={p.name} type="button" role="tab" aria-selected={i === pick} aria-pressed={i === pick} onClick={() => {
                setPick(i);
                setAll(false);
              }}
            >
              <span dangerouslySetInnerHTML={{ __html: renderInline(p.name) }} />
              <span className="muted"> {p.cells.length}</span>
            </button>
          ))}
        </div>
      )}
      <div className="pc-list" role="tabpanel">
        {list.map((c) =>
          c.kind === "html" ? (
            <HtmlCell key={c.id} cell={c} />
          ) : c.kind === "dom" ? (
            <DomCell key={c.id} cell={c} />
          ) : c.kind === "react" ? (
            <ReactCell key={c.id} cell={c} />
          ) : c.kind === "replay" ? (
            <ReplayCell key={c.id} cell={c} />
          ) : (
            <PracticeCell key={c.id} dir={dir} kind={c.kind} cell={c} size={c.size} />
          )
        )}
      </div>
      {part.cells.length > list.length && (
        <button type="button" className="btn pc-more" onClick={() => setAll(true)}>
          실습 칸 {part.cells.length - list.length}개 더 보기
        </button>
      )}
    </>
  );
}
