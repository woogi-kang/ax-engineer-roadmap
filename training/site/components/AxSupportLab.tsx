"use client";

import { useEffect, useState } from "react";
import styles from "./AxSupportLab.module.css";

const modes = ["규칙만 사용", "외부 모델 추가", "사내 모델 추가"] as const;
type Mode = (typeof modes)[number];
type Ticket = {
  id: string; channel: string; scope: string; message: string;
  label: string; score: string; expected: string; reason: string;
};

// 실습 CSV는 문의 한 건이 한 줄이에요. 따옴표로 감싼 문장 속 쉼표는 남겨요.
async function readCsv(name: string, header: string, signal: AbortSignal) {
  const response = await fetch(`/ax/support/${name}.csv`, { signal });
  if (!response.ok) throw new Error(name);
  const [first, ...lines] = (await response.text()).trim().split(/\r?\n/);
  if (first !== header || !lines.length) throw new Error(name);
  const rows = lines.map((line) => {
    const fields = line.split(/,(?=(?:[^"]*"[^"]*")*[^"]*$)/)
      .map((value) => value.replace(/^"(.*)"$/, "$1").replaceAll('""', '"'));
    if (!fields[0] || fields.length !== header.split(",").length) throw new Error(name);
    return fields;
  });
  if (new Set(rows.map(([id]) => id)).size !== rows.length) throw new Error(name);
  return rows;
}

async function loadTickets(signal: AbortSignal): Promise<Ticket[]> {
  const [tickets, answers] = await Promise.all([
    readCsv("tickets", "id,channel,scope,message,mock_label,mock_score", signal),
    readCsv("answers", "id,expected,reason", signal),
  ]);
  const key = new Map(answers.map(([id, expected, reason]) => [id, { expected, reason }]));
  if (key.size !== tickets.length) throw new Error("answers");
  return tickets.map(([id, channel, scope, message, label, score]) => {
    const answer = key.get(id);
    if (!answer || !["안내", "검토"].includes(answer.expected)) throw new Error(id);
    return { id, channel, scope, message, label, score, ...answer };
  });
}

function evaluate(tickets: Ticket[], mode: Mode, threshold: number) {
  let modelCases = 0;
  let automatic = 0;
  const errors: Ticket[] = [];
  for (const ticket of tickets) {
    const { channel, scope, label, score } = ticket;
    const allowed = scope === "외부허용" || (mode === "사내 모델 추가" && scope === "사내전용");
    const useModel = channel === "채팅" && mode !== "규칙만 사용" && allowed;
    if (useModel) modelCases++;
    const suggest = useModel && label === "안내" && /^[0-9]{1,3}$/.test(score)
      && Number(score) >= threshold && Number(score) <= 100;
    if (channel === "도움말" || suggest) {
      automatic++;
      if (ticket.expected === "검토") errors.push(ticket);
    }
  }
  const reviews = tickets.length - automatic;
  const minutes = reviews * 3 + errors.length * 6;
  return { automatic, modelCases, reviews, minutes, errors };
}

export default function AxSupportLab() {
  const [tickets, setTickets] = useState<Ticket[] | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [failed, setFailed] = useState(false);
  const [mode, setMode] = useState<Mode>("사내 모델 추가");
  const [threshold, setThreshold] = useState(90);
  const rulesOnly = mode === "규칙만 사용";

  useEffect(() => {
    const controller = new AbortController();
    loadTickets(controller.signal)
      .then((data) => { if (!controller.signal.aborted) setTickets(data); })
      .catch(() => { if (!controller.signal.aborted) setFailed(true); });
    return () => controller.abort();
  }, [attempt]);

  if (failed) {
    return (
      <div className={styles.lab} role="alert">
        실습 자료를 읽지 못했어요.{" "}
        <button className={styles.retry} type="button" onClick={() => {
          setFailed(false);
          setAttempt((n) => n + 1);
        }}>다시 불러오기</button>
      </div>
    );
  }
  if (!tickets) return <div className={styles.lab} role="status">문의 자료를 불러오고 있어요.</div>;

  const { automatic, modelCases, reviews, minutes, errors } = evaluate(tickets, mode, threshold);
  const success = !errors.length && minutes <= 40;

  return (
    <section className={styles.lab} aria-label="반품 문의 분류 실습">
      <h3>오안내 없이 40분 안에 끝낼 수 있을까요?</h3>
      <div className={styles.controls}>
        <label>
          처리 방식
          <select value={mode} onChange={(event) => setMode(event.target.value as Mode)}>
            {modes.map((name) => <option key={name}>{name}</option>)}
          </select>
        </label>
        <div className={styles.threshold}>
          자동 안내 기준 <b>{rulesOnly ? "적용 안 함" : `${threshold}점 이상`}</b>
          <div className={styles.slider}>
            <button type="button" disabled={rulesOnly || threshold === 0} aria-label="기준 1점 낮추기"
              onClick={() => setThreshold(threshold - 1)}>−</button>
            <input type="range" min="0" max="100" disabled={rulesOnly}
              aria-label="자동 안내 기준" aria-valuetext={`${threshold}점 이상`}
              value={threshold} onChange={(event) => setThreshold(Number(event.target.value))} />
            <button type="button" disabled={rulesOnly || threshold === 100} aria-label="기준 1점 올리기"
              onClick={() => setThreshold(threshold + 1)}>+</button>
          </div>
        </div>
      </div>
      <div className={styles.result} role="status" aria-atomic="true">
        <div className={styles.summary}>
          <strong>{minutes}분 · 오안내 {errors.length}건</strong>
          <b className={success ? styles.success : undefined}>{success ? "목표 달성" : "목표 미달"}</b>
        </div>
        <p>가상 문의 {tickets.length}건 중 모델 대상 {modelCases}건 · 자동 안내 {automatic}건</p>
        <p>담당자 검토 {reviews}건 × 3분 + 정정 {errors.length}건 × 6분</p>
      </div>
      {errors.map((ticket) => (
        <div key={ticket.id} className={styles.error}>
          <b>{ticket.id} · {ticket.score}점</b> {ticket.message}
          <p>{ticket.reason}</p>
        </div>
      ))}
    </section>
  );
}
