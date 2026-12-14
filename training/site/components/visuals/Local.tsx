"use client";

import { useState } from "react";
import styles from "./Local.module.css";

const capacities = [8, 12, 24];
const bitsPerWeight = [16, 8, 4];
const width = (gb: number) => `${gb / 24 * 100}%`;

export default function Local() {
  const [capacity, setCapacity] = useState(8);
  const [requests, setRequests] = useState(1);
  const [includeRuntime, setIncludeRuntime] = useState(true);
  // 가상 조건. 가중치는 한 번만 적재하고 동시 요청마다 별도 캐시를 둬요.
  const extra = includeRuntime ? 1 + requests : 0;

  return (
    <div className={styles.memory}>
      <div className={styles.controls}>
        <div className={styles.capacity} role="group" aria-label="GPU 메모리 용량">
          <strong>GPU</strong>
          {capacities.map(gb =>
            <button type="button" key={gb} aria-pressed={capacity === gb} onClick={() => setCapacity(gb)}>{gb}GB</button>
          )}
        </div>
        <div className={styles.capacity} role="group" aria-label="동시 요청 수">
          <strong>동시 요청</strong>
          {[1, 2, 4].map(n =>
            <button type="button" key={n} disabled={!includeRuntime} aria-pressed={requests === n}
              onClick={() => setRequests(n)}>{n}개</button>
          )}
        </div>
        <label>
          <input type="checkbox" checked={includeRuntime} onChange={e => setIncludeRuntime(e.target.checked)} />
          실행 공간 포함
        </label>
      </div>
      <div className={styles.legend} aria-hidden="true">
        <span>가중치</span>
        {includeRuntime && <span className={styles.runtime}>실행 공간</span>}
        <span className={styles.limit}>GPU 한도</span>
      </div>
      <div role="status" aria-atomic="true">
        <span className="sr-only">GPU {capacity}GB.</span>
        {bitsPerWeight.map(bits => {
          // 매개변수 80억 개, 십진 GB 기준. 실제 모델별 저장 부가 정보는 제외해요.
          const weights = 8 * bits / 8;
          const remaining = capacity - weights - extra;
          return (
            <div key={bits} className={styles.row}>
              <div className={styles.values}>
                <strong>{bits}비트</strong>
                <span>{weights}GB{includeRuntime && ` + ${extra}GB`}</span>
                <strong className={remaining < 0 ? styles.over : undefined}>
                  {remaining < 0 ? `${-remaining}GB 부족` : `여유 ${remaining}GB`}
                </strong>
              </div>
              <div className={styles.track} aria-hidden="true">
                <div className={styles.weights} style={{ width: width(weights) }} />
                <div className={styles.extra} style={{ width: width(extra) }} />
                <div className={styles.marker} style={{ left: width(capacity) }} />
              </div>
            </div>
          );
        })}
        <div className={styles.scale} aria-hidden="true"><span>0</span><span>24GB</span></div>
        <p className={styles.note}>
          {includeRuntime
            ? `실행 공간 예시 · 공통 1GB + 요청 ${requests}개 × 캐시 1GB = ${extra}GB`
            : "가중치만 계산했어요. 여유가 0GB라면 모델이 계산할 공간이 없어요."}
        </p>
      </div>
    </div>
  );
}
