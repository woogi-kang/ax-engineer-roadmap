"use client";

import { useState } from "react";
import { Switch } from "./ax/controls";
import styles from "./AxReportLab.module.css";

type Order = { date: string; order: string; status: string; amount: number };

const day = "2026-12-01";
const won = (value: number) => `${value.toLocaleString("ko-KR")}원`;

/** 주문 표를 report.py와 같은 순서로 걸러요. toggles를 켜면 조건을 하나씩 꺼 보고, 잘못 더한 줄이 표에 드러나요. */
export default function AxReportLab({ rows, toggles }: { rows: Order[]; toggles?: boolean }) {
  const [onlyDay, setOnlyDay] = useState(true);
  const [skipCancelled, setSkipCancelled] = useState(true);
  const [countOnce, setCountOnce] = useState(true);
  const [changeAmount, setChangeAmount] = useState(false);
  const seen = new Map<string, Order>();
  const lines: { row: Order; amount: number; add: boolean; why: string; kind: "" | "add" | "odd" }[] = [];
  let duplicate: Order | undefined;
  let conflict = "";

  // report.py처럼 파일 전체를 읽으며 번호를 대조하고, 더할 행만 골라 담아요.
  for (const row of rows) {
    const first = seen.get(row.order);
    let amount = row.amount;
    let add = true, why = "", kind: "" | "add" | "odd" = "";
    if (first) {
      if (changeAmount && !duplicate) amount += 1000;
      if (row.status !== first.status || amount !== first.amount) conflict = row.order;
      if (row.status === first.status && row.amount === first.amount) duplicate ??= row;
      if (conflict === row.order) [add, why] = [false, "앞줄과 금액이 달라요"];
      else if (countOnce) [add, why] = [false, "같은 줄이라 빼요"];
      else [why, kind] = ["같은 줄을 두 번 더했어요", "odd"];
    } else {
      // 금액이 같아도 번호가 다르면 다른 주문이에요
      if (row.status === "PAID" && [...seen.values()].some((o) => o.status === "PAID" && o.date === row.date && o.amount === row.amount)) [why, kind] = ["번호가 달라 더해요", "add"];
      seen.set(row.order, row);
    }
    if (row.date !== day) {
      if (onlyDay) continue;
      [why, kind] = ["다음 날 주문을 더했어요", "odd"];
    } else if (row.status !== "PAID") {
      if (skipCancelled) [add, why, kind] = [false, "취소라서 빼요", ""];
      else [why, kind] = ["취소인데 더했어요", "odd"];
    }
    lines.push({ row, amount, add, why, kind });
  }
  const included = lines.filter((l) => l.add);
  const total = included.reduce((sum, l) => sum + l.amount, 0);
  const complete = onlyDay && skipCancelled && countOnce;

  const table = (
    <div className={styles.box}>
      <table>
        <thead><tr><th scope="col">주문</th><th scope="col">상태</th><th scope="col">금액</th><th scope="col"><span className="sr-only">더하는지</span></th></tr></thead>
        <tbody>
          {lines.map(({ row, amount, add, why, kind }, i) => (
            <tr key={i} className={add ? (kind ? styles[kind] : undefined) : styles.out}>
              <td>{row.order}</td>
              <td>{row.status === "PAID" ? "결제" : "취소"}</td>
              <td>{won(amount)}</td>
              <td>{why}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className={styles.sum} data-stop={!!conflict} role={toggles ? "status" : undefined} aria-atomic={toggles || undefined}>
        {conflict
          ? <span>집계 중단<small>{conflict} 원본을 확인할 때까지 보고서를 보류해요.</small></span>
          : <><span>{complete ? `결제 ${included.length}건` : `${included.length}줄을 더했어요`}</span><b>{won(total)}</b></>}
      </div>
    </div>
  );
  if (!toggles) return table;
  return (
    <div className={styles.try}>
      <div>
        <Switch label="12월 1일 주문만 계산해요" on={onlyDay} onChange={setOnlyDay} />
        <Switch label="취소한 주문은 빼요" on={skipCancelled} onChange={setSkipCancelled} />
        <Switch label="같은 주문 번호는 한 번만 세요" on={countOnce} onChange={setCountOnce} />
        <Switch label={`두 번째 A103 금액을 ${won(8000)}으로 바꿔요`} on={changeAmount} onChange={setChangeAmount} />
      </div>
      {table}
    </div>
  );
}
