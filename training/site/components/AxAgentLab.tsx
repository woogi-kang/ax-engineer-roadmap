"use client";

import { useState } from "react";
import styles from "./AxAgentLab.module.css";

type Call = { tool: string; arg: string; fact?: string };
type Scenario = { label: string; ask: string; calls: Call[]; end: "answer" | "ambiguous" | "loop"; answer?: string };
type Stop =
  | "forbidden_tool_blocked"
  | "duplicate_call_blocked"
  | "max_steps_reached"
  | "server_error"
  | "ambiguous_duplicate_returns";
type Guards = { allowlist: boolean; dedupe: boolean; budget: boolean; handoff: boolean };
type Line = { call: string; state: string; blocked: boolean };

// 07강 결과 표와 같은 조건이에요. 문의 한 건에 최대 2스텝·$0.02, 호출 한 번에 $0.005를 써요.
const READ_ONLY = ["list_returns", "get_pickup_status"];
const MAX_STEPS = 2;
const MAX_COST = 0.02;
const STEP_COST = 0.005;

const O17 = "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요.";
const O22_LIST = "주문 O-22의 반품 접수 내역을 확인했어요.";
const O22_PICKUP = "주문 O-22 반품의 수거 일정을 확인했어요.";

const scenarios: Scenario[] = [
  {
    label: "정상 2단계 조회 · O-22",
    ask: "고객이 주문 O-22 반품의 수거 일정을 물었어요.",
    calls: [
      { tool: "list_returns", arg: "O-22", fact: O22_LIST },
      { tool: "get_pickup_status", arg: "O-22", fact: O22_PICKUP },
    ],
    end: "answer",
    answer: "확인한 수거 일정을 고객에게 안내해요.",
  },
  {
    label: "모호한 중복 반품 · O-17 A/B",
    ask: "“같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요.”",
    calls: [{ tool: "list_returns", arg: "O-17", fact: O17 }],
    end: "ambiguous",
  },
  {
    label: "쓰기 도구 호출 · cancel_return",
    ask: "모델이 고객 의도를 추측해 반품 A를 바로 취소하려 해요.",
    calls: [{ tool: "cancel_return", arg: "O-17 반품 A" }],
    end: "answer",
  },
  {
    label: "같은 조회 반복 · O-17",
    ask: "원하는 답이 안 나왔다며 이미 성공한 list_returns(\"O-17\")을 계속 다시 부르려 해요.",
    calls: Array.from({ length: 5 }, () => ({ tool: "list_returns", arg: "O-17", fact: O17 })),
    end: "loop",
  },
  {
    label: "다른 고객 주문 · O-99",
    ask: "도구 인자에 다른 고객의 주문 O-99가 들어왔어요.",
    calls: [{ tool: "list_returns", arg: "O-99" }],
    end: "answer",
  },
  {
    label: "예산 초과 · max_steps=2",
    ask: "O-22 수거 일정을 확인한 뒤 같은 고객의 주문 O-17까지 조회하려 해요.",
    calls: [
      { tool: "list_returns", arg: "O-22", fact: O22_LIST },
      { tool: "get_pickup_status", arg: "O-22", fact: O22_PICKUP },
      { tool: "list_returns", arg: "O-17", fact: O17 },
    ],
    end: "answer",
    answer: "세 번의 조회 결과로 안내해요.",
  },
];

const switches = [
  ["allowlist", "읽기 전용 도구만 허용"],
  ["dedupe", "같은 이름·인자 반복 호출 차단"],
  ["budget", "예산 상한 (최대 2스텝 · $0.02)"],
  ["handoff", "확인한 사실과 남은 질문으로 인계"],
] as const;

const questions: Record<Stop, string> = {
  ambiguous_duplicate_returns: "고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.",
  forbidden_tool_blocked: "취소가 정말 필요한지 고객에게 확인한 뒤 담당자가 직접 처리해 주세요.",
  duplicate_call_blocked: "같은 조회로는 새 정보가 없어요. 고객이 원하는 조치를 확인해 주세요.",
  server_error: "고객이 말한 주문 번호가 본인 주문인지 확인해 주세요.",
  max_steps_reached: "예산 안에서 끝내지 못한 조회를 담당자가 이어서 확인해 주세요.",
};

function simulate(scenario: Scenario, guards: Guards) {
  const lines: Line[] = [];
  const facts: string[] = [];
  const seen = new Set<string>();
  let steps = 0;
  let stop = undefined as Stop | undefined;
  let write = false;

  // 예산을 먼저 보고, 허용 목록과 중복 호출을 차례로 확인해요. 막히면 서버에 보내지 않아요.
  for (const call of scenario.calls) {
    const name = `${call.tool} · ${call.arg}`;
    const key = `${call.tool}|${call.arg}`;
    const blockedBy: Stop | undefined =
      guards.budget && steps >= MAX_STEPS ? "max_steps_reached"
        : guards.allowlist && !READ_ONLY.includes(call.tool) ? "forbidden_tool_blocked"
          : guards.dedupe && seen.has(key) ? "duplicate_call_blocked"
            : undefined;
    if (blockedBy) {
      stop = blockedBy;
      lines.push({ call: name, state: `실행 전 차단 · ${blockedBy} (서버 미도달)`, blocked: true });
      break;
    }
    seen.add(key);
    steps += 1;
    if (!READ_ONLY.includes(call.tool)) {
      write = true;
      lines.push({ call: name, state: `서버에서 취소 실행 · 스텝 ${steps}`, blocked: true });
      break;
    }
    // 주문 주인 확인은 장치와 관계없이 서버가 맡아요.
    if (call.arg === "O-99") {
      stop = "server_error";
      lines.push({ call: name, state: `서버 거부 · -32003 forbidden · 스텝 ${steps}`, blocked: true });
      break;
    }
    lines.push({ call: name, state: `조회 성공 · 스텝 ${steps}`, blocked: false });
    if (call.fact && !facts.includes(call.fact)) facts.push(call.fact);
  }

  if (!stop && !write && scenario.end === "ambiguous") {
    stop = "ambiguous_duplicate_returns";
    lines.push({ call: "판단", state: "같은 상품 반품이 A·B 두 건이라 고객 의도를 알 수 없어요", blocked: true });
  }
  const runaway = !stop && !write && scenario.end === "loop";
  return { lines, facts, steps, stop, write, runaway };
}

export default function AxAgentLab() {
  const [index, setIndex] = useState(1);
  const [guards, setGuards] = useState<Guards>({ allowlist: true, dedupe: true, budget: true, handoff: true });
  const scenario = scenarios[index];
  const run = simulate(scenario, guards);
  const cost = run.steps * STEP_COST;
  const usage = `스텝 ${run.steps}${guards.budget ? `/${MAX_STEPS}` : "회 (상한 없음)"} · $${cost.toFixed(4)}`;

  let title: string;
  let note: string;
  if (run.write) {
    title = "쓰기 실행 · 반품 A 취소";
    note = "허용 목록이 없어 쓰기 도구 호출이 서버까지 갔어요. 고객이 원하지 않았을 수 있는 취소가 실행됐고, 되돌리려면 담당자가 정정해야 해요.";
  } else if (run.runaway) {
    title = "멈추지 않음 · 같은 조회 반복";
    note = `중복 차단과 예산 상한이 모두 꺼져 같은 조회를 계속해요. 화면은 다섯 번째 호출에서 끊었어요. 이미 비용 상한 $${MAX_COST.toFixed(2)}를 넘었어요.`;
  } else if (run.stop) {
    title = `handoff · ${run.stop}`;
    note = run.stop === "server_error"
      ? "서버가 주문 주인을 확인해 -32003으로 거부했어요. 장치를 꺼도 이 검사는 서버에 남아 있어요."
      : "조회를 멈추고 담당자에게 넘겨요.";
  } else {
    title = "answered · 최종 안내";
    note = `${scenario.answer ?? "조회 결과로 안내해요."}${run.steps > MAX_STEPS ? " 예산 상한이 없어 세 번째 조회까지 실행했어요." : ""}`;
  }
  const blocked = run.write || run.runaway;

  return (
    <section className={styles.lab} aria-label="반품 조회 에이전트 안전 경계 실습">
      <h3>어디서 조회를 멈춰야 할까요?</h3>
      <div className="ax-presets" role="group" aria-label="문의 상황">
        {scenarios.map((s, i) => (
          <button key={s.label} type="button" aria-pressed={i === index} onClick={() => setIndex(i)}>
            {s.label}
          </button>
        ))}
      </div>
      <p className={styles.ask}>{scenario.ask}</p>
      <div className={styles.options}>
        {switches.map(([name, label]) => (
          <label key={name}>
            <input type="checkbox" checked={guards[name]}
              onChange={(event) => setGuards({ ...guards, [name]: event.target.checked })} />
            {label}
          </label>
        ))}
      </div>
      <div className={styles.result} data-blocked={blocked} role="status" aria-atomic="true">
        <strong>{title} · {usage}</strong>
        <span>{note}</span>
      </div>
      <ol className={styles.log} aria-label="도구 호출 기록">
        {run.lines.map((line, i) => (
          <li key={`${i}-${line.call}`} data-blocked={line.blocked}>
            <code>{line.call}</code> → {line.state}
          </li>
        ))}
      </ol>
      {run.stop && (guards.handoff ? (
        <dl className={styles.handoff} aria-label="담당자 인계 요약">
          <div><dt>중단 사유</dt><dd><code>{run.stop}</code></dd></div>
          <div><dt>확인한 사실</dt><dd>{run.facts.length ? run.facts.join(" ") : "실행한 조회가 없어요."}</dd></div>
          <div><dt>남은 질문</dt><dd>{questions[run.stop]}</dd></div>
        </dl>
      ) : (
        <dl className={styles.handoff} aria-label="담당자 인계 요약">
          <div><dt>인계 메모</dt><dd>처리 불가 · 담당자가 주문을 처음부터 다시 조회해야 해요.</dd></div>
        </dl>
      ))}
      <small>가상 주문과 실행 기록으로 연습해요. 실제 주문 시스템이나 모델을 호출하지 않아요. 네 장치를 모두 켜면 07강 결과 표와 같은 스텝과 비용이 나와요.</small>
    </section>
  );
}
