"use client";

import { useState } from "react";
import { FileText, Search } from "lucide-react";
import styles from "./CostControl.module.css";

// 모두 가상 예시예요. 실제 공급사 가격이 아니에요.
const REVIEW_MIN = 3; // 초안 1건 검토
const CORRECT_RATE = 0.1; // 초안 10건 중 1건 정정
const CORRECT_MIN = 6; // 정정 1건
const FALLBACK_MIN = 5; // 원문 검색 결과를 읽고 담당자가 직접 작성
const WON_PER_MIN = 500; // 인건비 환산 단가(시간당 3만 원)
const WORK_START = 9 * 60; // 09:00
const WORK_MINUTES = 9 * 60; // 09:00–18:00
const TABLE_ROWS = [300, 500, 1000, 2000, 3000];

const initial = { daily: 1000, unit: 10, cap: 5000, capOn: true };

const fmt = (n: number) => n.toLocaleString("ko-KR", { maximumFractionDigits: 1 });

function clock(minutes: number) {
  const m = Math.floor(minutes);
  return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
}

function calc(daily: number, unit: number, cap: number, capOn: boolean) {
  const capacity = capOn ? Math.floor(cap / unit) : Infinity;
  const drafts = Math.min(daily, capacity);
  const fallback = daily - drafts;
  const model = drafts * unit;
  const corrections = drafts * CORRECT_RATE;
  const draftMinutes = drafts * REVIEW_MIN + corrections * CORRECT_MIN;
  const fallbackMinutes = fallback * FALLBACK_MIN;
  const minutes = draftMinutes + fallbackMinutes;
  const labor = minutes * WON_PER_MIN;
  const total = model + labor;
  return {
    capacity, drafts, fallback, model, corrections, draftMinutes, fallbackMinutes,
    minutes, labor, total, perTask: total / daily, modelOnly: model / daily,
  };
}

export default function CostControl() {
  const [input, setInput] = useState(initial);
  const unit = Math.max(1, Math.floor(input.unit) || 1);
  const cap = Math.max(0, Math.floor(input.cap) || 0);
  const r = calc(input.daily, unit, cap, input.capOn);
  const hit = r.fallback > 0;
  const hitAt = clock(WORK_START + (WORK_MINUTES * r.drafts) / input.daily);

  return (
    <div className={styles.visual}>
      <div className={styles.fields}>
        <label className={styles.slider}>
          <span>하루 요청 <strong>{fmt(input.daily)}건</strong></span>
          <input type="range" min={100} max={3000} step={100} value={input.daily}
            onChange={(e) => setInput({ ...input, daily: Number(e.target.value) })} />
        </label>
        <label>
          초안 1건 모델 비용(원)
          <input type="number" min={1} max={1000} step={1} value={input.unit}
            onChange={(e) => setInput({ ...input, unit: Number(e.target.value) })} />
        </label>
        <label>
          초안 기능 일 한도(원)
          <input type="number" min={0} step={500} value={input.cap} disabled={!input.capOn}
            onChange={(e) => setInput({ ...input, cap: Number(e.target.value) })} />
        </label>
      </div>
      <div className={styles.switch} role="group" aria-label="일 한도 적용 여부">
        <button type="button" aria-pressed={input.capOn} onClick={() => setInput({ ...input, capOn: true })}>일 한도 적용</button>
        <button type="button" aria-pressed={!input.capOn} onClick={() => setInput({ ...input, capOn: false })}>한도 없이 비교</button>
        <button type="button" onClick={() => setInput(initial)}>처음 값으로</button>
      </div>

      <div className={styles.status} role="status" aria-atomic="true">
        {!input.capOn ? (
          <p>한도가 없어서 {fmt(input.daily)}건 모두 초안을 만들어요. 모델 비용은 하루 {fmt(r.model)}원이에요.</p>
        ) : hit ? (
          <p>
            일 한도 {fmt(cap)}원 ÷ 건당 {fmt(unit)}원 = <strong>{fmt(r.capacity)}건</strong>까지 초안을 만들어요.
            요청이 09:00–18:00에 고르게 들어오면 약 <strong>{hitAt}</strong>에 한도에 닿아요.
            나머지 <strong>{fmt(r.fallback)}건</strong>은 원문 검색 전용으로 가요.
          </p>
        ) : (
          <p>
            일 한도 {fmt(cap)}원 ÷ 건당 {fmt(unit)}원 = {fmt(r.capacity)}건이라서 {fmt(input.daily)}건 모두 한도 안이에요.
            폴백은 0건이에요.
          </p>
        )}
      </div>

      <div className={styles.paths}>
        <div>
          <FileText size={18} aria-hidden="true" />
          <span>초안 경로</span>
          <strong>{fmt(r.drafts)}건</strong>
        </div>
        <div className={hit ? styles.fallback : undefined}>
          <Search size={18} aria-hidden="true" />
          <span>원문 검색 전용</span>
          <strong>{fmt(r.fallback)}건</strong>
        </div>
      </div>

      <dl className={styles.calc}>
        <div>
          <dt>모델 비용</dt>
          <dd>{fmt(r.drafts)}건 × {fmt(unit)}원 = <strong>{fmt(r.model)}원</strong></dd>
        </div>
        <div>
          <dt>초안 검토·정정</dt>
          <dd>
            {fmt(r.drafts)}건 × {REVIEW_MIN}분 + 정정 {fmt(r.corrections)}건 × {CORRECT_MIN}분 = {fmt(r.draftMinutes)}분
          </dd>
        </div>
        <div>
          <dt>폴백 직접 작성</dt>
          <dd>{fmt(r.fallback)}건 × {FALLBACK_MIN}분 = {fmt(r.fallbackMinutes)}분</dd>
        </div>
        <div>
          <dt>사람 비용</dt>
          <dd>{fmt(r.minutes)}분 × {WON_PER_MIN}원 = <strong>{fmt(r.labor)}원</strong></dd>
        </div>
        <div className={styles.total}>
          <dt>완료 업무 1건당</dt>
          <dd>
            ({fmt(r.model)}원 + {fmt(r.labor)}원) ÷ {fmt(input.daily)}건 = <strong>{fmt(r.perTask)}원</strong>
          </dd>
        </div>
        <div>
          <dt>모델 비용만 나누면</dt>
          <dd>{fmt(r.model)}원 ÷ {fmt(input.daily)}건 = {fmt(r.modelOnly)}원</dd>
        </div>
      </dl>

      <table className={styles.table}>
        <caption>하루 요청량별 경로와 건당 비용 (건당 {fmt(unit)}원, {input.capOn ? `일 한도 ${fmt(cap)}원` : "한도 없음"})</caption>
        <thead>
          <tr>
            <th scope="col">하루 요청</th>
            <th scope="col">초안</th>
            <th scope="col">폴백</th>
            <th scope="col">모델 비용</th>
            <th scope="col">건당 총비용</th>
          </tr>
        </thead>
        <tbody>
          {TABLE_ROWS.map((daily) => {
            const row = calc(daily, unit, cap, input.capOn);
            return (
              <tr key={daily} className={daily === input.daily ? styles.current : undefined}>
                <th scope="row">{fmt(daily)}건</th>
                <td>{fmt(row.drafts)}</td>
                <td>{fmt(row.fallback)}</td>
                <td>{fmt(row.model)}원</td>
                <td>{fmt(row.perTask)}원</td>
              </tr>
            );
          })}
        </tbody>
      </table>

      <details className={styles.assumptions}>
        <summary>계산에 쓴 가정은 모두 가상 예시예요</summary>
        <p>
          초안 1건은 담당자가 {REVIEW_MIN}분 검토하고, 10건 중 1건은 {CORRECT_MIN}분을 더 들여 정정해요.
          한도를 넘은 요청은 원문 검색 결과만 받고 담당자가 {FALLBACK_MIN}분 동안 직접 답을 써요.
          사람 시간은 분당 {WON_PER_MIN}원(시간당 3만 원)으로 환산했어요.
        </p>
        <p>
          요청 1건이 완료 업무 1건이 된다고 봤어요. 검색 시스템 같은 고정비는 배분하지 않고 뺐어요.
          폴백 경로의 정정은 0건으로 뒀어요. 실제 계산에서는 뺀 항목을 따로 적어요.
        </p>
      </details>
    </div>
  );
}
