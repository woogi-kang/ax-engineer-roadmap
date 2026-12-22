"use client";

import { useState } from "react";
import styles from "./Local.module.css";

const capacities = [8, 12, 24];
const contexts = [2048, 4096, 8192, 16384];
const bitsPerWeight = [16, 8, 4];
const guesses = [4, 5, 6, 8];
const MAX_USERS = 40;

// labs/05-local-llm-serving/solution/planner.py의 plan_vram()과 같은 식이에요. 단위는 10억 바이트(GB)예요.
const HEADROOM = 1.5;
const toGb = (gib: number) => gib * 1024 ** 3 / 1e9;
const weightsGb = (bits: number) => 8 * (bits / 8) * 1.1;
const kvGb = (tokens: number, users: number) => 2 * 32 * 8 * 128 * tokens * users * 2 / 1e9;
const fmt = (gb: number) => gb.toFixed(2);

// 눈금: GPU 한도를 막대 길이의 60% 자리에 둬요.
const LIMIT_AT = 60;

export default function Local() {
  const [capacity, setCapacity] = useState(8);
  const [tokens, setTokens] = useState(4096);
  const [users, setUsers] = useState(1);
  const [guess, setGuess] = useState<number | null>(null);
  const usable = toGb(capacity);
  const kv = kvGb(tokens, users);
  const width = (gb: number) => `${gb / usable * LIMIT_AT}%`;

  return (
    <div className={styles.memory}>
      <div className={styles.controls}>
        <div className={styles.capacity} role="group" aria-label="GPU 메모리 용량">
          <strong>GPU</strong>
          {capacities.map(gb =>
            <button type="button" key={gb} aria-pressed={capacity === gb} onClick={() => setCapacity(gb)}>{gb}GB</button>
          )}
        </div>
        <div className={styles.capacity} role="group" aria-label="한 사람이 쓰는 문맥 길이(토큰)">
          <strong>문맥(토큰)</strong>
          {contexts.map(n =>
            <button type="button" key={n} aria-pressed={tokens === n} onClick={() => setTokens(n)}>{n.toLocaleString("ko-KR")}</button>
          )}
        </div>
      </div>
      <div className={styles.capacity} role="group" aria-label="8GB GPU, 문맥 4,096토큰에서 4비트 모델이 한도를 넘는 인원 예상">
        <span>4비트 모델을 8GB GPU에 올리고 문맥을 4,096토큰으로 두면, 동시 몇 명부터 한도를 넘을까요? 먼저 골라요.</span>
        {guesses.map(n =>
          <button type="button" key={n} aria-pressed={guess === n} onClick={() => setGuess(n)}>{n}명</button>
        )}
      </div>
      <label className={styles.slider}>
        <span>동시 요청 <strong>{users}명</strong></span>
        <input type="range" min={1} max={MAX_USERS} value={users} aria-valuetext={`${users}명`} onChange={e => setUsers(Number(e.target.value))} />
      </label>
      <div className={styles.legend} aria-hidden="true">
        <span>가중치</span>
        <span className={styles.kvKey}>KV 캐시</span>
        <span className={styles.runtime}>계산 여유 1.5GB</span>
        <span className={styles.limit}>GPU 한도 {fmt(usable)}GB</span>
      </div>
      <div role="status" aria-atomic="true">
        <span className="sr-only">GPU {capacity}GB(실제 용량 {fmt(usable)}GB), 동시 {users}명, KV 캐시 {fmt(kv)}GB.</span>
        {bitsPerWeight.map(bits => {
          const weights = weightsGb(bits);
          const total = weights + kv + HEADROOM;
          const percent = total / usable * 100;
          const verdict = total > usable ? "OOM" : percent > 85 ? "TIGHT" : "FIT";
          return (
            <div key={bits} className={styles.row}>
              <div className={styles.values}>
                <strong>{bits}비트</strong>
                <span>{fmt(weights)} + {fmt(kv)} + 1.5 = {fmt(total)}GB</span>
                <strong className={verdict === "OOM" ? styles.over : undefined}>
                  {verdict} {percent.toFixed(1)}%
                </strong>
              </div>
              <div className={styles.track} aria-hidden="true">
                <div className={styles.weights} style={{ width: width(weights) }} />
                <div className={styles.kv} style={{ width: width(kv) }} />
                <div className={styles.extra} style={{ width: width(HEADROOM) }} />
                <div className={styles.marker} style={{ left: `${LIMIT_AT}%` }} />
              </div>
            </div>
          );
        })}
      </div>
      <p className={styles.note}>
        {guess === null
          ? "인원을 먼저 예상한 다음, 동시 요청을 한 명씩 늘려 4비트 줄이 언제 OOM으로 바뀌는지 확인해요."
          : `${guess}명부터 넘는다고 예상했어요. GPU 8GB, 문맥 4,096토큰으로 두고 동시 요청을 한 명씩 늘려 4비트 줄이 OOM으로 바뀌는 인원과 비교해요.`}
        {" "}8B 모델(층 32개, KV 헤드 8개)을 넣어 랩 05의 식으로 계산한 값이에요.
      </p>
    </div>
  );
}
