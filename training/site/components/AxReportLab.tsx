"use client";

import { useState } from "react";
import styles from "./AxReportLab.module.css";

type Order = { date: string; order: string; status: string; amount: number };

const day = "2026-12-01";
const won = (value: number) => `${value.toLocaleString("ko-KR")}원`;

export default function AxReportLab({ rows }: { rows: Order[] }) {
  const [onlyDay, setOnlyDay] = useState(false);
  const [skipCancelled, setSkipCancelled] = useState(false);
  const [countOnce, setCountOnce] = useState(false);
  const [changeAmount, setChangeAmount] = useState(false);
  const seen = new Map<string, Order>();
  const included: Order[] = [];
  let duplicate: Order | undefined;
  let conflict = "";

  // report.py처럼 파일 전체를 읽으며 번호를 대조하고, 더할 행만 골라 담아요.
  for (const row of rows) {
    const first = seen.get(row.order);
    if (first) {
      const amount = changeAmount && !duplicate ? row.amount + 1000 : row.amount;
      if (row.status !== first.status || amount !== first.amount) conflict = row.order;
      if (row.status === first.status && row.amount === first.amount) duplicate ??= row;
      if (countOnce) continue;
    } else {
      seen.set(row.order, row);
    }
    if (onlyDay && row.date !== day) continue;
    if (!skipCancelled || row.status === "PAID") included.push(row);
  }

  const total = included.reduce((sum, item) => sum + item.amount, 0);
  const left = [
    !onlyDay && "다음 날 주문 A106",
    !skipCancelled && "취소한 A102",
    !countOnce && "두 번 들어온 A103",
  ].filter(Boolean);
  const complete = !left.length;
  let note = `아직 남은 행: ${left.join(", ")}`;
  if (complete) note = "A103은 한 번만 세고, 금액이 같은 A105도 별도 주문으로 더했어요.";
  else if (left.length === 3) note = "파일의 모든 행을 더했어요. 12월 1일 결제가 아닌 행을 하나씩 빼 보세요.";

  return (
    <section className={styles.lab} aria-label="12월 1일 결제 보고서 검산">
      <h3>어떤 행을 빼야 할까요?</h3>
      <div className={styles.options}>
        <label>
          <input type="checkbox" checked={onlyDay}
            onChange={(event) => setOnlyDay(event.target.checked)} />
          12월 1일 주문만 계산
        </label>
        <label>
          <input type="checkbox" checked={skipCancelled}
            onChange={(event) => setSkipCancelled(event.target.checked)} />
          취소 건 제외
        </label>
        <label>
          <input type="checkbox" checked={countOnce}
            onChange={(event) => setCountOnce(event.target.checked)} />
          같은 주문 번호는 한 번만 계산
        </label>
        {duplicate && (
          <label>
            <input type="checkbox" checked={changeAmount}
              onChange={(event) => setChangeAmount(event.target.checked)} />
            두 번째 {duplicate.order} 금액을 {won(duplicate.amount + 1000)}으로 바꿔 보기
          </label>
        )}
      </div>
      <div className={styles.result} data-blocked={Boolean(conflict)} role="status" aria-atomic="true">
        {conflict ? (
          <>
            <strong>집계 중단 · {conflict} 확인 필요</strong>
            <span>같은 주문 번호에 서로 다른 값이 있어요. 원본을 확인할 때까지 보고서를 보류해요.</span>
          </>
        ) : (
          <>
            <strong>{complete ? `결제 ${included.length}건` : `${included.length}행 합계`} · {won(total)}</strong>
            <span>{note}</span>
          </>
        )}
      </div>
    </section>
  );
}
