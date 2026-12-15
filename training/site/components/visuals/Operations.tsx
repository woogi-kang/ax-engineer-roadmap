"use client";

import { useState } from "react";
import { RotateCcw } from "lucide-react";
import s from "./Operations.module.css";

// 고객 문의 프로젝트에서 모의 사내 모델을 같은 20건에 적용한 값이에요.
const comparisons = [
  {label:"모두 수동", reviews:20, errors:0},
  {label:"90점 이상", reviews:10, errors:1},
  {label:"95점 이상", reviews:12, errors:0},
];

export default function Operations() {
  const [minutes, setMinutes] = useState(6);
  const difference = minutes - 6;
  return (
    <div className={s.compare}>
      <div className={s.legend}><b>문의 20건 처리 시간</b><span>담당자 검토</span><span>오안내 정정</span></div>
      {comparisons.map(({label, reviews, errors}) => {
        const review = reviews * 3;
        const fix = errors * minutes;
        return (
          <div key={label} className={s.row}>
            <div className={s.title}>{label}<strong>{review + fix}분</strong></div>
            <div className={s.bar} aria-hidden="true">
              <span style={{width: review / 60 * 100+"%"}}/>
              <span style={{width: fix / 60 * 100+"%"}}/>
            </div>
            <div className={s.note}>검토 {reviews}건 · {review}분{errors > 0 && <b>정정 {errors}건 · {fix}분</b>}</div>
          </div>
        );
      })}
      <div className={s.control}>
        <label htmlFor="fix-minutes">오안내 1건을 바로잡는 시간</label>
        <output htmlFor="fix-minutes">{minutes}분</output>
        <input id="fix-minutes" type="range" min="3" max="18" step="1" value={minutes}
          aria-valuetext={minutes+"분"} onChange={e=>setMinutes(Number(e.target.value))}/>
        <button type="button" aria-label="정정 시간 6분으로 초기화" onClick={()=>setMinutes(6)}><RotateCcw size={16}/></button>
      </div>
      <p role="status">
        {difference === 0 ? "둘 다 36분이지만 90점 기준에서는 한 고객이 잘못된 안내를 받았어요."
          : difference > 0 ? `정정까지 합치면 90점 기준이 ${difference}분 더 걸려요.`
          : `90점 기준이 ${-difference}분 빠르지만 오안내가 한 건 남아요.`}
      </p>
    </div>
  );
}
