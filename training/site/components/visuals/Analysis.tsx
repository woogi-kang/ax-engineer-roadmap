"use client";

import { useState } from "react";
import { ChevronRight } from "lucide-react";
import styles from "./Analysis.module.css";

const original = { work: 5 + 12 + 8, wait: 15, machine: 0 };
const automated = { work: 10, machine: 2 };
const before = original.work + original.wait;
const maxWait = 45;
const scale = automated.machine + automated.work + maxWait;
const saved = original.work - automated.work;

function TimeBar({ work, wait, machine }: typeof original) {
  const elapsed = work + wait + machine;
  const parts = [
    ...(machine ? [{ label: "계산", minutes: machine, color: styles.machine }] : []),
    { label: "담당자", minutes: work, color: styles.work },
    { label: "대기", minutes: wait, color: styles.wait },
  ];

  return (
    <div className={styles.row}>
      <div className={styles.heading}>
        <strong>{machine ? "자동화 후" : "자동화 전"}</strong>
        <span>09:{elapsed} 완료 · {elapsed}분</span>
      </div>
      <div className={styles.track} aria-hidden="true">
        {parts.map(({ label, minutes, color }) => (
          <span key={label} className={color} style={{ width: `${minutes / scale * 100}%` }} />
        ))}
        <span className={styles.deadline} style={{ left: `${before / scale * 100}%` }} />
      </div>
      <div className={styles.legend}>
        {parts.map(({ label, minutes, color }) => (
          <span key={label}><i aria-hidden="true" className={color} />{label} {minutes}분</span>
        ))}
      </div>
    </div>
  );
}

function Payback() {
  const [maintenance, setMaintenance] = useState(1);
  // 비용 단위는 만 원. 점검 시간은 매달 확보하는 시간에서 한 번만 빼요.
  const hours = saved * 20 / 60 - maintenance;
  const setup = 12 * 3;
  const tools = 2;
  const monthly = hours * 3 - tools;
  const profit = monthly * 6 - setup;
  const roi = profit / (setup + tools * 6) * 100;
  return (
    <details className="more">
      <summary><ChevronRight aria-hidden />월 점검 시간을 바꿔 개발비 회수 기간 계산하기</summary>
      <div>
        <p>월 20일 가동 · 시간당 3만 원 · 개발 12시간 · 도구 월 2만 원</p>
        <label className={styles.control}>
          <span className={styles.heading}>매달 점검에 드는 시간 <strong>{maintenance}시간</strong></span>
          <input type="range" min={0} max={5} value={maintenance} aria-label="월 점검 시간"
            aria-valuetext={`${maintenance}시간`} onChange={e => setMaintenance(e.target.valueAsNumber)} />
        </label>
        <div className={styles.results} role="status" aria-atomic="true">
          <span>월 확보 시간 <strong>{hours}시간</strong></span>
          <span>월 순편익 <strong>{monthly}만 원</strong></span>
          <span>개발비 회수 <strong>{monthly > 0 ? `약 ${(setup / monthly).toFixed(1)}개월` : "불가"}</strong></span>
          <span>6개월 투자수익률 <strong>{roi}%</strong></span>
        </div>
      </div>
    </details>
  );
}

export default function Analysis() {
  const [wait, setWait] = useState(original.wait);
  const earlier = before - automated.machine - automated.work - wait;
  return (
    <div className={styles.visual}>
      <label className={styles.control}>
        <span className={styles.heading}>자동화 후 승인 대기 <strong>{wait}분</strong></span>
        <input type="range" min={0} max={maxWait} value={wait}
          aria-label="자동화 후 승인 대기 시간" aria-valuetext={`${wait}분`}
          onChange={(event) => setWait(event.target.valueAsNumber)} />
        <span className={styles.limits} aria-hidden="true"><span>바로 승인</span><span>{maxWait}분 대기</span></span>
      </label>
      <TimeBar {...original} />
      <TimeBar {...automated} wait={wait} />
      <div role="status" aria-atomic="true" className={styles.outcome}>
        <span>담당자 작업 <strong>{saved}분 절약</strong></span>
        <span>승인 완료 <strong>{earlier > 0 ? `${earlier}분 단축` : earlier < 0 ? `${-earlier}분 지연` : "변화 없음"}</strong></span>
      </div>
      <Payback />
    </div>
  );
}
