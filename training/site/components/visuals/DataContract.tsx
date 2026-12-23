"use client";

import { useState } from "react";
import { CheckCircle2, Circle, FileSpreadsheet, OctagonX, ShieldCheck } from "lucide-react";
import s from "./DataContract.module.css";

type Row = { date: string; order_id: string; status: string; amount: string };
type RuleId = "schema" | "conflict" | "fresh";
type Rules = Record<RuleId, boolean>;

const DAY = "2026-12-01";
const CUTOFF = "2026-12-02 09:07";
const TRUTH = 46000;

// orders.csv와 같은 일곱 줄이에요.
const base: Row[] = [
  { date: "2026-12-01", order_id: "A101", status: "PAID", amount: "12000" },
  { date: "2026-12-01", order_id: "A102", status: "CANCELLED", amount: "9000" },
  { date: "2026-12-01", order_id: "A103", status: "PAID", amount: "7000" },
  { date: "2026-12-01", order_id: "A103", status: "PAID", amount: "7000" },
  { date: "2026-12-01", order_id: "A104", status: "PAID", amount: "20000" },
  { date: "2026-12-01", order_id: "A105", status: "PAID", amount: "7000" },
  { date: "2026-12-02", order_id: "A106", status: "PAID", amount: "5000" },
];

const edit = (index: number, patch: Partial<Row>) =>
  base.map((row, i) => (i === index ? { ...row, ...patch } : row));

type Case = {
  label: string;
  exportedAt: string;
  rows: Row[];
  changed?: { index: number; field: keyof Row };
  missing?: string;
  reportPy: string;
  note?: string;
};

const cases: Case[] = [
  {
    label: "원본 그대로",
    exportedAt: "2026-12-02 09:12",
    rows: base,
    reportPy: "report.py도 결제 4건 · 합계 46,000원을 내요.",
  },
  {
    label: "날짜 형식이 달라요",
    exportedAt: "2026-12-02 09:12",
    rows: edit(4, { date: "2026/12/01" }),
    changed: { index: 4, field: "date" },
    reportPy: "실제 report.py는 이 입력에서 ‘6행의 날짜를 YYYY-MM-DD 형식으로 확인해 주세요.’로 멈춰요.",
  },
  {
    label: "금액이 음수예요",
    exportedAt: "2026-12-02 09:12",
    rows: edit(5, { amount: "-7000" }),
    changed: { index: 5, field: "amount" },
    reportPy: "실제 report.py는 이 입력에서 ‘7행의 금액은 원 단위의 양의 정수여야 해요.’로 멈춰요.",
  },
  {
    label: "같은 주문, 다른 금액",
    exportedAt: "2026-12-02 09:12",
    rows: edit(3, { amount: "8000" }),
    changed: { index: 3, field: "amount" },
    reportPy: "실제 report.py는 이 입력에서 ‘5행의 A103 주문이 앞선 기록과 달라요.’로 멈춰요.",
    note: "검사 없이 첫 줄을 골랐어요. 원천에서 8,000원이 맞다면 합계는 47,000원이에요.",
  },
  {
    label: "마감 전에 받은 파일",
    exportedAt: "2026-12-02 09:00",
    rows: base.filter((row) => row.order_id !== "A104" && row.order_id !== "A105"),
    missing: "A104와 A105가 아직 들어오지 않았어요(가상 예시).",
    reportPy: "report.py에는 추출 시각 검사가 없어요. 이 파일로도 보고서를 만들어요.",
  },
];

const ruleList: { id: RuleId; name: string; desc: string }[] = [
  { id: "schema", name: "스키마", desc: "날짜 YYYY-MM-DD · 상태 PAID/CANCELLED · 금액 양의 정수" },
  { id: "conflict", name: "키와 중복", desc: "같은 주문 번호는 날짜·상태·금액이 모두 같아야 해요" },
  { id: "fresh", name: "신선도", desc: `마감(${CUTOFF.slice(11)}) 뒤에 받은 파일만 써요` },
];

type Result =
  | { ok: false; rule: string; reason: string }
  | { ok: true; paid: number; cancelled: number; duplicates: number; total: number };

function isIsoDate(value: string) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(`${value}T00:00:00Z`);
  return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === value;
}

function validate(c: Case, rules: Rules): Result {
  if (rules.fresh && c.exportedAt < CUTOFF) {
    return {
      ok: false,
      rule: "신선도",
      reason: `파일을 ${c.exportedAt.slice(11)}에 받았어요. 마감 ${CUTOFF.slice(11)} 전이라 보류해요.`,
    };
  }

  const seen = new Map<string, string>();
  for (const [i, row] of c.rows.entries()) {
    const line = i + 2; // 머리글이 1행이에요.
    if (rules.schema) {
      if (!isIsoDate(row.date)) {
        return { ok: false, rule: "스키마", reason: `${line}행의 날짜를 YYYY-MM-DD 형식으로 확인해 주세요.` };
      }
      if (!row.order_id || !["PAID", "CANCELLED"].includes(row.status)) {
        return { ok: false, rule: "스키마", reason: `${line}행의 주문 번호와 상태를 확인해 주세요.` };
      }
      if (!/^\d+$/.test(row.amount) || Number(row.amount) <= 0) {
        return { ok: false, rule: "스키마", reason: `${line}행의 금액은 원 단위의 양의 정수여야 해요.` };
      }
    }
    if (rules.conflict) {
      const signature = `${row.date}|${row.status}|${row.amount}`;
      const before = seen.get(row.order_id);
      if (before !== undefined && before !== signature) {
        return { ok: false, rule: "키와 중복", reason: `${line}행의 ${row.order_id} 주문이 앞선 기록과 달라요.` };
      }
      if (before === undefined) seen.set(row.order_id, signature);
    }
  }

  // 검사를 통과하면 report.py와 같은 방식으로 집계해요. 같은 주문 번호는 첫 줄만 세요.
  const first = new Map<string, Row>();
  let duplicates = 0;
  for (const row of c.rows) {
    if (first.has(row.order_id)) {
      if (row.date === DAY) duplicates += 1;
      continue;
    }
    first.set(row.order_id, row);
  }
  const today = [...first.values()].filter((row) => row.date === DAY);
  const paidRows = today.filter((row) => row.status === "PAID");
  const cancelled = today.filter((row) => row.status === "CANCELLED").length;
  if (paidRows.length + cancelled === 0) {
    return { ok: false, rule: "결측", reason: `${DAY} 주문이 없어요. 원본 날짜와 수집 상태를 확인해 주세요.` };
  }
  const total = paidRows.reduce((sum, row) => sum + Number(row.amount), 0);
  return { ok: true, paid: paidRows.length, cancelled, duplicates, total };
}

const won = (value: number) => `${value.toLocaleString("ko-KR")}원`;

export default function DataContract() {
  const [pick, setPick] = useState(0);
  const [rules, setRules] = useState<Rules>({ schema: true, conflict: true, fresh: true });
  const current = cases[pick];
  const result = validate(current, rules);
  const gap = result.ok ? result.total - TRUTH : 0;
  const showNote = result.ok && Boolean(current.note);
  const tone = !result.ok ? "stop" : gap !== 0 || showNote ? "warn" : "ok";

  return (
    <div className={s.demo}>
      <div className={s.prompt} id="dc-input"><FileSpreadsheet size={19} aria-hidden="true" /> 들어온 orders.csv를 골라 보세요</div>
      <div className={s.cases} role="group" aria-labelledby="dc-input">
        {cases.map(({ label }, i) => (
          <button type="button" key={label} aria-pressed={i === pick} onClick={() => setPick(i)}>
            {i === pick ? <CheckCircle2 size={17} aria-hidden="true" /> : <Circle size={17} aria-hidden="true" />}
            <span>{label}</span>
          </button>
        ))}
      </div>

      <div className={s.file}>
        <div className={s.meta}>
          <span>추출 시각 <strong data-bad={current.exportedAt < CUTOFF}>{current.exportedAt}</strong></span>
          <span>마감 {CUTOFF}</span>
        </div>
        <div className={s.scroll}>
          <table className={s.table}>
            <thead>
              <tr><th scope="col">행</th><th scope="col">date</th><th scope="col">order_id</th><th scope="col">status</th><th scope="col">amount</th></tr>
            </thead>
            <tbody>
              {current.rows.map((row, i) => (
                <tr key={`${row.order_id}-${i}`}>
                  <td>{i + 2}</td>
                  {(["date", "order_id", "status", "amount"] as const).map((field) => (
                    <td key={field} data-changed={current.changed?.index === i && current.changed.field === field}>
                      {row[field]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {current.missing && <p className={s.missing}>{current.missing}</p>}
      </div>

      <div className={s.prompt} id="dc-rules"><ShieldCheck size={19} aria-hidden="true" /> 계약 규칙을 켜고 꺼 보세요</div>
      <div className={s.rules} role="group" aria-labelledby="dc-rules">
        {ruleList.map(({ id, name, desc }) => (
          <button type="button" key={id} aria-pressed={rules[id]}
            onClick={() => setRules((prev) => ({ ...prev, [id]: !prev[id] }))}>
            <strong>{name} <span>{rules[id] ? "켬" : "끔"}</span></strong>
            <span>{desc}</span>
          </button>
        ))}
      </div>

      <div role="status" aria-atomic="true" className={s.result} data-tone={tone}>
        {result.ok ? (
          <>
            <strong><CheckCircle2 size={18} aria-hidden="true" /> 통과 · 보고서 발행</strong>
            <p>결제 {result.paid}건 · 합계 {won(result.total)} · 취소 {result.cancelled}건 · 중복 {result.duplicates}행 제외</p>
            {gap !== 0 && <p className={s.gap}>마감 뒤 원본 기준 {won(TRUTH)}과 {won(Math.abs(gap))} 차이 나요. 오류 없이 틀린 값이 나갔어요.</p>}
            {showNote && <p className={s.gap}>{current.note}</p>}
          </>
        ) : (
          <>
            <strong><OctagonX size={18} aria-hidden="true" /> 집계 중단 · {result.rule} 위반</strong>
            <p>{result.reason}</p>
          </>
        )}
        <p className={s.foot}>{current.reportPy}</p>
      </div>
      <span className={s.note}>행 번호는 머리글을 1행으로 센 값이에요. 추출 시각은 가상 값이고, 마감 9시 7분은 「업무 자동화」의 마감 시각이에요.</span>
    </div>
  );
}
