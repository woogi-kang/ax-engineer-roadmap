"use client";

import { useState } from "react";
import { ClipboardList, RotateCcw } from "lucide-react";
import s from "./Discovery.module.css";

type Key = "value" | "freq" | "data" | "risk" | "recover";

const criteria: { key: Key; label: string; weight: number; low: string; high: string; gate?: boolean }[] = [
  { key: "value", label: "업무 가치", weight: 3, low: "편의 개선", high: "핵심 비용·매출·위험" },
  { key: "freq", label: "빈도", weight: 2, low: "드물어요", high: "매일·상시" },
  { key: "data", label: "데이터 준비", weight: 3, low: "접근 경로·정의 불명확", high: "소유자·접근 확인", gate: true },
  { key: "risk", label: "위험(낮을수록 높은 점수)", weight: 2, low: "금전·개인정보 피해", high: "내부 참고용", gate: true },
  { key: "recover", label: "복구 가능성", weight: 3, low: "되돌리기 어려움", high: "즉시 중단·복구", gate: true },
];

const MAX = criteria.reduce((sum, c) => sum + c.weight * 5, 0);
const GATE_LIMIT = 2;

type Scores = Record<Key, number>;

const candidates: { id: string; name: string; note: string; start: Scores }[] = [
  {
    id: "A", name: "반품 문의 1차 분류",
    note: "표본 20건, 한 건 3분. 사내전용 채팅 4건은 외부 모델로 보낼 수 없어요.",
    start: { value: 4, freq: 5, data: 3, risk: 3, recover: 4 },
  },
  {
    id: "B", name: "일일 결제 보고서",
    note: "매일 9시 시작, 담당자 작업 25분, 승인까지 40분. 집계 기준을 합의했어요.",
    start: { value: 3, freq: 5, data: 4, risk: 4, recover: 5 },
  },
  {
    id: "C", name: "출장 규정 문의",
    note: "같은 질문에 규정 세 건. 택시비 마감일 공지 두 건이 충돌해요. 문의 건수는 세어 본 적 없어요.",
    start: { value: 2, freq: 2, data: 2, risk: 3, recover: 4 },
  },
];

const initial = () => Object.fromEntries(candidates.map((c) => [c.id, { ...c.start }])) as Record<string, Scores>;

function total(sc: Scores) {
  return criteria.reduce((sum, c) => sum + sc[c.key] * c.weight, 0);
}

function failed(sc: Scores) {
  return criteria.filter((c) => c.gate && sc[c.key] <= GATE_LIMIT).map((c) => c.label.replace(/\(.*\)/, ""));
}

export default function Discovery() {
  const [scores, setScores] = useState(initial);
  const [active, setActive] = useState("A");
  const current = candidates.find((c) => c.id === active)!;
  const sc = scores[active];

  const rows = candidates.map((c) => ({ ...c, sum: total(scores[c.id]), held: failed(scores[c.id]) }));
  const eligible = rows.filter((r) => r.held.length === 0);
  const best = eligible.length ? Math.max(...eligible.map((r) => r.sum)) : null;
  const winners = best === null ? [] : eligible.filter((r) => r.sum === best);

  const set = (key: Key, v: number) =>
    setScores((prev) => ({ ...prev, [active]: { ...prev[active], [key]: v } }));

  let verdict: string;
  if (!winners.length) verdict = "세 후보가 모두 보류예요. 데이터·위험·복구 조건부터 다시 확인해요.";
  else if (winners.length > 2) verdict = `${winners.map((w) => w.id).join(", ")}가 모두 ${best}점으로 같아요. 점수만으로 정하지 말고 업무 책임자와 다시 비교해요.`;
  else if (winners.length > 1) verdict = `${winners[0].id}와 ${winners[1].id}가 ${best}점으로 같아요. 점수만으로 정하지 말고 업무 책임자와 다시 비교해요.`;
  else verdict = `${winners[0].id} ${winners[0].name}부터 분석해요. ${best}점 / ${MAX}점이에요.`;

  return (
    <div className={s.demo}>
      <div className={s.prompt} id="discovery-prompt"><ClipboardList size={19} /> 후보를 고르고 점수를 바꿔 보세요</div>
      <div className={s.tabs} role="group" aria-labelledby="discovery-prompt">
        {candidates.map((c) => (
          <button type="button" key={c.id} aria-pressed={c.id === active} onClick={() => setActive(c.id)}>
            <strong>{c.id}</strong> {c.name}
          </button>
        ))}
      </div>
      <p className={s.note}><span className="sr-only">가상 인터뷰 메모. </span>{current.note}</p>

      <div className={s.criteria}>
        {criteria.map((c) => (
          <div key={c.key} className={s.row} role="group" aria-label={`${current.id} ${c.label} 점수`}>
            <div className={s.label}>
              <span>{c.label} <em>×{c.weight}</em></span>
              <small>1 {c.low} · 5 {c.high}</small>
            </div>
            <div className={s.picks}>
              {[1, 2, 3, 4, 5].map((v) => (
                <button type="button" key={v} aria-pressed={sc[c.key] === v}
                  data-low={c.gate && v <= GATE_LIMIT ? true : undefined}
                  aria-label={`${v}점`} onClick={() => set(c.key, v)}>{v}</button>
              ))}
            </div>
            <span className={s.sub} aria-hidden="true">{sc[c.key] * c.weight}</span>
          </div>
        ))}
      </div>

      <table className={s.table}>
        <caption className="sr-only">후보별 가중 합계와 보류 여부</caption>
        <thead><tr><th scope="col">후보</th><th scope="col">가중 합계</th><th scope="col">판정</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} data-win={winners.some((w) => w.id === r.id) || undefined}>
              <th scope="row">{r.id} {r.name}</th>
              <td>{r.sum} / {MAX}</td>
              <td>{r.held.length ? `보류 · ${r.held.join(", ")} 2점 이하` : "비교 대상"}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className={s.foot}>
        <p role="status" aria-atomic="true" className={s.outcome}>{verdict}</p>
        <button type="button" className={s.reset} onClick={() => setScores(initial())}>
          <RotateCcw size={15} /> 처음 점수로
        </button>
      </div>
    </div>
  );
}
