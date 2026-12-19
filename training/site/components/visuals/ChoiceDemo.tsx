"use client";

import { useState } from "react";
import { CheckCircle2, Circle, MousePointerClick } from "lucide-react";
import s from "./ChoiceDemo.module.css";

export type ChoiceItem = {
  /** 버튼에 보일 짧은 상황 */
  label: string;
  /** 고른 뒤 보여 줄 판정 한 줄 */
  verdict: string;
  /** true면 강조색, false면 경고색, 없으면 중립 */
  ok?: boolean;
  /** 판정 이유 */
  note: string;
  /** 판정 근거 칸 (이름, 값) */
  facts?: [string, string][];
};

/** 상황을 골라 판정과 근거를 비교하는 강의 도해예요. 새 강의 도해가 같이 써요. */
export default function ChoiceDemo({id, prompt, items, footnote}: {id: string; prompt: string; items: ChoiceItem[]; footnote?: string}) {
  const [choice, pick] = useState<number>();
  const current = choice === undefined ? undefined : items[choice];
  const tone = current?.ok === undefined ? "neutral" : current.ok ? "ok" : "warn";
  return (
    <div className={s.demo}>
      <div className={s.prompt} id={`${id}-prompt`}><MousePointerClick size={19} aria-hidden /> {prompt}</div>
      <div className={s.options} role="group" aria-labelledby={`${id}-prompt`}>
        {items.map((item, i) => (
          <button type="button" key={item.label} aria-pressed={i === choice} onClick={() => pick(i)}>
            {choice === i ? <CheckCircle2 size={18} aria-hidden /> : <Circle size={18} aria-hidden />}
            <span>{item.label}</span>
          </button>
        ))}
      </div>
      <div className={s.result} data-tone={tone} role="status" aria-atomic="true">
        <strong>{current ? current.verdict : "먼저 예상해 보고 하나를 골라 보세요"}</strong>
        <p>{current ? current.note : "고르면 판정과 근거가 여기에 나와요."}</p>
        {current?.facts && (
          <dl>
            {current.facts.map(([name, value]) => (
              <div key={name}><dt>{name}</dt><dd>{value}</dd></div>
            ))}
          </dl>
        )}
      </div>
      {footnote && <small className={s.foot}>{footnote}</small>}
    </div>
  );
}
