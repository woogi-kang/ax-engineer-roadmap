"use client";

import { useState } from "react";
import { RotateCcw } from "lucide-react";
import s from "./Operations.module.css";

const sampleSize = 20;
const reviewMinutes = 3;
const limit = 40;
const baseline = sampleSize * reviewMinutes;
const width = (minutes: number) => `${100 * minutes / baseline}%`;

// support/tickets.csv의 사내 모델 예시. 두 기준에서 경로가 달라지는 R09와 R13만 따로 계산해요.
// 공통 안내는 도움말 R01~04와 채팅 R08, R15, R17, R19예요.
function time(label: string, automatic: number, errors: number, minutes: number) {
  const reviews = sampleSize - automatic;
  const review = reviews * reviewMinutes;
  const fix = errors * minutes;
  return { label, automatic, errors, reviews, review, fix, total: review + fix };
}

function compare(threshold: 90 | 95, score: number, minutes: number) {
  const errors = Number(score >= threshold); // 대리 접수를 요청한 R09
  const automatic = 8 + Number(90 >= threshold) + errors; // R13은 메뉴 위치를 물어봐요.
  return time(`${threshold}점 이상`, automatic, errors, minutes);
}

export default function Operations() {
  const [minutes, setMinutes] = useState(6);
  const [score, setScore] = useState(94);
  const rows = [
    time("모두 수동", 0, 0, 0),
    compare(90, score, minutes),
    compare(95, score, minutes),
  ];

  return (
    <div className={s.compare}>
      <div className={s.legend}>
        <b>문의 {sampleSize}개 처리 시간</b>
        <span>담당자 검토</span><span>오안내 정정</span><span>목표 {limit}분</span>
      </div>
      {rows.map(({ label, automatic, errors, reviews, review, fix, total }) => {
        const reason = [total > limit && "시간 초과", errors && "오안내"].filter(Boolean).join(" · ");
        return (
          <div key={label} className={s.row}>
            <div className={s.title}>
              <span>{label}</span>
              <span className={reason ? "badge err" : "badge ok"}>{reason || "목표 달성"}</span>
              <strong>{total}분</strong>
            </div>
            <div className={s.bar} aria-hidden="true">
              <span style={{ width: width(review) }} />
              <span style={{ width: width(fix) }} />
              <i style={{ left: width(limit) }} />
            </div>
            <div className={s.note}>
              <span>검토 {reviews}개 × {reviewMinutes}분</span>
              {automatic > 0 && <span>자동 안내 {automatic}개</span>}
              {errors > 0 && <b>정정 {errors}개 × {minutes}분</b>}
            </div>
          </div>
        );
      })}
      <div className={s.control}>
        <label htmlFor="fix-minutes">오안내 한 번을 바로잡는 시간</label>
        <output htmlFor="fix-minutes">{minutes}분</output>
        <input id="fix-minutes" type="range" min="3" max="18" step="1" value={minutes}
          aria-valuetext={minutes+"분"} onChange={e => setMinutes(Number(e.target.value))} />
        <button type="button" onClick={() => { setMinutes(6); setScore(94); }}>
          <RotateCcw size={15} aria-hidden="true" /> 초기화
        </button>
      </div>
      <label className={s.counter}>
        <input type="checkbox" checked={score === 99} onChange={e => setScore(e.target.checked ? 99 : 94)} />
        대리 접수 요청(R09)의 안내 점수를 94점에서 99점으로 변경
      </label>
      <p role="status" aria-atomic="true">
        90점 기준은 {rows[1].total}분, 95점 기준은 {rows[2].total}분이에요.{" "}
        {score === 99
          ? "두 기준 모두 대리 접수 요청에 도움말만 보내요. 자동 발송을 멈추고 담당자에게 넘겨요."
          : "95점 기준에서만 오안내가 없어요. 새 문의로 다시 검증해요."}
      </p>
    </div>
  );
}
