// 글을 읽는 화면(로드맵 주제, 소식 글, 이용 안내)이 같이 쓰는 조각이에요. 서버에서 그려요.
import { Check, ChevronRight, UserRound, X } from "lucide-react";
import "./parts.css";

/** 이어지는 단계. 넓으면 가로로, 좁으면 세로로 이어요. human은 사람이 확인하는 단계예요. */
export function StepFlow({ steps }: { steps: { text: string; human?: boolean }[] }) {
  return (
    <>
      <ol className="sflow">
        {steps.map((s, i) => (
          <li key={s.text} className={s.human ? "is-human" : undefined}>
            <span>{s.human ? <UserRound aria-label="사람이 확인해요" /> : i + 1}</span>
            <b>{s.text}</b>
          </li>
        ))}
      </ol>
      {steps.some((s) => s.human) && (
        <p className="sflow-key"><UserRound aria-hidden="true" />사람이 확인하는 단계</p>
      )}
    </>
  );
}

/** 표시가 붙은 줄. stop은 하지 말아야 할 일, 멈출 때예요. */
export function Checks({ items, stop }: { items: string[]; stop?: boolean }) {
  const Icon = stop ? X : Check;
  return (
    <ul className={stop ? "checks is-stop" : "checks"}>
      {items.map((x) => (
        <li key={x}><Icon aria-hidden="true" /><span>{x}</span></li>
      ))}
    </ul>
  );
}

/** 모서리가 둥근 표. widths는 칸마다 폭이에요. */
export function PlainTable({ head, rows, widths, mobile = widths, className }: { head: string[]; rows: React.ReactNode[][]; widths: string[]; mobile?: string[]; className?: string }) {
  return (
    <div className={className ? `ptable ${className}` : "ptable"}>
      <table>
        <colgroup>{widths.map((w, i) => <col key={i} style={{ "--cw": w, "--cwm": mobile[i] } as React.CSSProperties} />)}</colgroup>
        <thead><tr>{head.map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}>{r.map((c, k) => <td key={k}>{c}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

/** 접어 둔 줄. 여러 개를 .folds 안에 쌓아요. id는 칸의 주소, anchor는 제목의 주소예요. */
export function Fold({ title, id, anchor, children }: { title: React.ReactNode; id?: string; anchor?: string; children: React.ReactNode }) {
  return (
    <details id={id}>
      <summary id={anchor}><span>{title}</span><ChevronRight aria-hidden="true" /></summary>
      <div className="in">{children}</div>
    </details>
  );
}
