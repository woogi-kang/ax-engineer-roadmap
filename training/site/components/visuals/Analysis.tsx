"use client";

import { useState } from "react";
import styles from "./Analysis.module.css";

const original = { work: 25, wait: 15, machine: 0 };
const before = original.work + original.wait;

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
          <span key={label} className={color} style={{ width: `${minutes / before * 100}%` }} />
        ))}
      </div>
      <div className={styles.legend}>
        {parts.map(({ label, minutes, color }) => (
          <span key={label}><i aria-hidden="true" className={color} />{label} {minutes}분</span>
        ))}
      </div>
    </div>
  );
}

export default function Analysis() {
  const [wait, setWait] = useState(original.wait);
  const after = { machine: 2, work: 10, wait };
  const maxWait = before - after.machine - after.work;
  const earlier = maxWait - wait;

  return (
    <div className={styles.visual}>
      <label className={styles.control} style={{ maxWidth: `${maxWait / before * 100}%` }}>
        <span className={styles.heading}>자동화 후 승인 대기 <strong>{wait}분</strong></span>
        <input type="range" min={0} max={maxWait} value={wait}
          aria-label="자동화 후 승인 대기 시간" aria-valuetext={`${wait}분`}
          onChange={(event) => setWait(event.target.valueAsNumber)} />
        <span className={styles.limits} aria-hidden="true"><span>바로 승인</span><span>{maxWait}분 대기</span></span>
      </label>
      <TimeBar {...original} />
      <TimeBar {...after} />
      <div role="status" aria-atomic="true" className={styles.outcome}>
        <span>담당자 작업 <strong>{original.work - after.work}분 절약</strong></span>
        <span>승인 완료 <strong>{earlier ? `${earlier}분 단축` : "변화 없음"}</strong></span>
      </div>
    </div>
  );
}
