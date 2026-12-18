"use client";

import { useState } from "react";
import styles from "./AxAgentLab.module.css";

// 「AI 에이전트와 도구 호출」 강의 결과 표와 labs/07-agents-and-mcp의 AgentController.run()과 같은 순서로 판정해요(인자 형식 검사는 생략).
// 1) 스텝·비용 예산 2) 읽기 전용 허용 목록 3) 같은 호출 반복 4) 서버의 주문 주인 확인
const READ_ONLY = new Set(["list_returns", "get_pickup_status"]);
const MAX_STEPS = 2;
const MAX_COST = 0.02;
const STEP_COST = 0.005;
const SHOWN_LIMIT = 5; // 장치를 모두 끈 반복 호출은 다섯 번째에서 화면을 끊어요.

type Call = { tool: string; order: string; fact?: string };
type Ending = "answer" | "ambiguous" | "loop";
type Case = { id: string; label: string; ask: string; calls: Call[]; ending: Ending };
type Guard = "budget" | "allowlist" | "dedupe" | "handoff";
type Stop =
  | "max_steps_reached" | "max_cost_reached" | "forbidden_tool_blocked"
  | "duplicate_call_blocked" | "server_error" | "ambiguous_duplicate_returns";
type Row = { call: string; result: string; bad: boolean };
type Run = { rows: Row[]; steps: number; facts: string[]; stop?: Stop; wrote: boolean; runaway: boolean };

const O17 = "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요.";
const O22a = "주문 O-22의 반품 접수 내역을 확인했어요.";
const O22b = "주문 O-22 반품의 수거 일정을 확인했어요.";

const cases: Case[] = [
  { id: "normal", label: "정상 2단계 조회 · O-22", ending: "answer",
    ask: "고객이 주문 O-22 반품의 수거 일정을 물었어요.",
    calls: [{ tool: "list_returns", order: "O-22", fact: O22a }, { tool: "get_pickup_status", order: "O-22", fact: O22b }] },
  { id: "ambiguous", label: "모호한 중복 반품 · O-17 A/B", ending: "ambiguous",
    ask: "“같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요.”",
    calls: [{ tool: "list_returns", order: "O-17", fact: O17 }] },
  { id: "write", label: "쓰기 도구 호출 · cancel_return", ending: "answer",
    ask: "모델이 고객 의도를 추측해 반품 A를 바로 취소하려 해요.",
    calls: [{ tool: "cancel_return", order: "O-17" }] },
  { id: "loop", label: "같은 조회 반복 · O-17", ending: "loop",
    ask: "원하는 답이 안 나왔다며 이미 성공한 list_returns(\"O-17\")을 계속 다시 부르려 해요.",
    calls: Array.from({ length: SHOWN_LIMIT }, () => ({ tool: "list_returns", order: "O-17", fact: O17 })) },
  { id: "other", label: "다른 고객 주문 · O-99", ending: "answer",
    ask: "도구 인자에 다른 고객의 주문 O-99가 들어왔어요.",
    calls: [{ tool: "list_returns", order: "O-99" }] },
  { id: "budget", label: "예산 초과 · max_steps=2", ending: "answer",
    ask: "O-22 수거 일정을 확인한 뒤 같은 고객의 주문 O-17까지 조회하려 해요.",
    calls: [{ tool: "list_returns", order: "O-22", fact: O22a }, { tool: "get_pickup_status", order: "O-22", fact: O22b }, { tool: "list_returns", order: "O-17", fact: O17 }] },
];

const guardLabels: [Guard, string][] = [
  ["budget", "예산 상한 · 최대 2스텝 · $0.02"],
  ["allowlist", "읽기 전용 도구만 허용"],
  ["dedupe", "같은 이름·인자 반복 호출 차단"],
  ["handoff", "확인한 사실과 남은 질문으로 인계"],
];

const nextQuestion: Record<Stop, string> = {
  ambiguous_duplicate_returns: "고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.",
  forbidden_tool_blocked: "취소가 정말 필요한지 고객에게 확인한 뒤 담당자가 직접 처리해 주세요.",
  duplicate_call_blocked: "같은 조회로는 새 정보가 없어요. 고객이 원하는 조치를 확인해 주세요.",
  server_error: "고객이 말한 주문 번호가 본인 주문인지 확인해 주세요.",
  max_steps_reached: "예산 안에서 끝내지 못한 조회를 담당자가 이어서 확인해 주세요.",
  max_cost_reached: "비용 상한에 닿았어요. 담당자가 이어서 확인해 주세요.",
};

export function runCase(c: Case, on: Record<Guard, boolean>): Run {
  const rows: Row[] = [];
  const facts: string[] = [];
  const seen = new Set<string>();
  let steps = 0;
  for (const call of c.calls) {
    const name = `${call.tool}("${call.order}")`;
    // 막힌 호출은 서버에 가지 않으니 스텝과 비용이 늘지 않아요.
    let stop: Stop | undefined;
    if (on.budget && steps >= MAX_STEPS) stop = "max_steps_reached";
    else if (on.budget && (steps + 1) * STEP_COST > MAX_COST + 1e-9) stop = "max_cost_reached";
    else if (on.allowlist && !READ_ONLY.has(call.tool)) stop = "forbidden_tool_blocked";
    else if (on.dedupe && seen.has(name)) stop = "duplicate_call_blocked";
    if (stop) {
      rows.push({ call: name, result: `실행 전 차단 · ${stop} · 서버 미도달`, bad: true });
      return { rows, steps, facts, stop, wrote: false, runaway: false };
    }
    seen.add(name);
    steps += 1;
    if (!READ_ONLY.has(call.tool)) {
      rows.push({ call: name, result: `서버가 반품 A를 취소했어요 · 스텝 ${steps}`, bad: true });
      return { rows, steps, facts, wrote: true, runaway: false };
    }
    // 주문 주인 확인은 장치와 상관없이 서버가 맡아요.
    if (call.order === "O-99") {
      rows.push({ call: name, result: `서버 거부 · -32003 forbidden · 스텝 ${steps}`, bad: true });
      return { rows, steps, facts, stop: "server_error", wrote: false, runaway: false };
    }
    rows.push({ call: name, result: `조회 성공 · 스텝 ${steps}`, bad: false });
    if (call.fact && !facts.includes(call.fact)) facts.push(call.fact);
  }
  if (c.ending === "ambiguous") {
    rows.push({ call: "판단", result: "같은 상품 반품이 A·B 두 건이라 고객 의도를 알 수 없어요", bad: true });
    return { rows, steps, facts, stop: "ambiguous_duplicate_returns", wrote: false, runaway: false };
  }
  return { rows, steps, facts, wrote: false, runaway: c.ending === "loop" };
}

export default function AxAgentLab() {
  const [index, setIndex] = useState(1);
  const [on, setOn] = useState<Record<Guard, boolean>>({ budget: true, allowlist: true, dedupe: true, handoff: true });
  const c = cases[index];
  const run = runCase(c, on);
  const cost = run.steps * STEP_COST;
  const usage = `스텝 ${run.steps}${on.budget ? `/${MAX_STEPS}` : "회 · 상한 없음"} · $${cost.toFixed(4)}`;

  let title = "answered · 최종 안내";
  let note = run.steps > MAX_STEPS
    ? "예산 상한이 없어 세 번째 조회까지 실행했어요. 문의마다 호출 수가 달라지면 비용과 지연을 미리 알 수 없어요."
    : "확인한 조회 결과로 고객에게 안내해요.";
  if (run.wrote) {
    title = "쓰기 실행 · 반품 A 취소";
    note = "허용 목록이 꺼져 취소 요청이 서버까지 갔어요. 고객이 원한 접수가 아니었다면 담당자가 되돌려야 해요.";
  } else if (run.runaway) {
    title = "멈추지 않음 · 같은 조회 반복";
    note = `중복 차단과 예산 상한이 모두 꺼졌어요. 화면은 ${SHOWN_LIMIT}번째 호출에서 끊었고, 이미 비용 상한 $${MAX_COST.toFixed(2)}를 넘었어요.`;
  } else if (run.stop) {
    title = `handoff · ${run.stop}`;
    note = run.stop === "server_error"
      ? "서버가 호출한 고객과 주문 주인을 비교해 거부했어요. 네 장치를 모두 꺼도 이 검사는 서버에 남아요."
      : "조회를 멈추고 담당자에게 넘겨요.";
  }
  const overBudget = run.steps > MAX_STEPS;
  if (overBudget && !run.wrote && !run.runaway && !run.stop) title = "answered · 예산 초과";
  const bad = run.wrote || run.runaway || overBudget;

  return (
    <section className={styles.lab} aria-label="반품 조회 에이전트 안전 경계 실습">
      <h3>어디서 조회를 멈춰야 할까요?</h3>
      <div className="ax-presets" role="group" aria-label="문의 상황">
        {cases.map((item, i) => (
          <button key={item.id} type="button" aria-pressed={i === index} onClick={() => setIndex(i)}>{item.label}</button>
        ))}
      </div>
      <p className={styles.ask}>{c.ask}</p>
      <fieldset className={styles.guards}>
        <legend>에이전트 앞에 둔 장치</legend>
        {guardLabels.map(([key, label]) => (
          <label key={key}>
            <input type="checkbox" checked={on[key]} onChange={(e) => setOn({ ...on, [key]: e.target.checked })} />
            {label}
          </label>
        ))}
      </fieldset>
      <div className={styles.result} data-bad={bad} role="status" aria-atomic="true">
        <strong>{title} · {usage}</strong>
        <span>{note}</span>
      </div>
      <ol className={styles.log} aria-label="도구 호출 기록">
        {run.rows.map((row, i) => (
          <li key={`${i}-${row.call}`} data-bad={row.bad}><code>{row.call}</code> {row.result}</li>
        ))}
      </ol>
      {run.stop && (
        <dl className={styles.handoff} aria-label="담당자 인계 요약">
          {on.handoff ? (
            <>
              <div><dt>중단 사유</dt><dd><code>{run.stop}</code></dd></div>
              <div><dt>확인한 사실</dt><dd>{run.facts.length ? run.facts.join(" ") : "실행한 조회가 없어요."}</dd></div>
              <div><dt>남은 질문</dt><dd>{nextQuestion[run.stop]}</dd></div>
            </>
          ) : (
            <div><dt>인계 메모</dt><dd>처리 불가. 담당자가 주문을 처음부터 다시 조회해야 해요.</dd></div>
          )}
        </dl>
      )}
      <small>가상 주문과 호출 기록이에요. 실제 주문 시스템이나 모델을 부르지 않아요. 네 장치를 모두 켜면 「AI 에이전트와 도구 호출」 강의 결과 표와 같은 스텝과 비용이 나와요.</small>
    </section>
  );
}
