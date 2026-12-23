"use client";

import { useState } from "react";
import styles from "./MultiAgent.module.css";

// 질문과 판정은 Anthropic 「멀티 에이전트 리서치 시스템」 글, LangChain 멀티 에이전트 문서,
// OpenAI 「에이전트 만들기 실무 가이드」(확인일 2026-12-19)에 나온 기준을 이 과정 말로 옮긴 거예요.
const questions = [
  { id: "parallel", text: "하위 작업을 서로의 결과를 기다리지 않고 나눠서 할 수 있나요?" },
  { id: "shared", text: "모든 단계가 앞 단계의 맥락 전체를 계속 봐야 하나요?" },
  { id: "tools", text: "도구가 많아서 한 에이전트가 도구 고르기를 자주 틀리나요?" },
  { id: "direct", text: "사용자가 단계마다 다른 담당 영역과 직접 대화를 이어 가나요?" },
  { id: "budget", text: "토큰 비용이 몇 배로 늘어도 그만큼 결과가 나아지면 괜찮나요?" },
] as const;
type Q = (typeof questions)[number]["id"];
type Answers = Record<Q, boolean>;

const presets: { label: string; answers: Answers }[] = [
  { label: "주문 O-22 반품 수거 일정 안내", answers: { parallel: false, shared: true, tools: false, direct: false, budget: false } },
  { label: "경쟁사 다섯 곳의 반품 정책 조사해 비교표 만들기", answers: { parallel: true, shared: false, tools: false, direct: false, budget: true } },
  { label: "반품 문의 중 환불 금액 이의가 나오면 정산 영역으로 넘기기", answers: { parallel: false, shared: false, tools: true, direct: true, budget: false } },
];

type Verdict = { pattern: string; why: string; pass: string[] };

function decide(a: Answers): Verdict {
  if (a.shared) return {
    pattern: "단일 에이전트 (또는 고정 워크플로)",
    why: "단계마다 앞 맥락이 모두 필요하면 나눌 때마다 요약하면서 정보가 빠져요. Anthropic은 모든 에이전트가 같은 맥락을 공유해야 하는 일을 멀티 에이전트가 맞지 않는 경우로 들어요.",
    pass: ["도구 허용 목록과 스텝 상한", "멈출 때 넘길 확인한 사실과 남은 질문"],
  };
  if (a.direct) return {
    pattern: "핸드오프",
    why: "사용자와의 대화 자체를 다른 영역 담당 에이전트가 넘겨받아요. OpenAI Agents SDK 문서는 핸드오프를 받은 에이전트가 대화를 맡고 자동으로 돌아오지 않는다고 설명해요.",
    pass: ["넘기는 이유와 확인한 사실", "맡긴 사람과 승인이 허락한 범위(그대로 두거나 줄이기만)", "받는 쪽의 도구 목록(넘긴 쪽과 달라도 돼요)", "다시 돌려보낼 조건(고객이 다른 영역을 새로 물었을 때)"],
  };
  if (a.parallel && a.budget) return {
    pattern: "서브에이전트 (오케스트레이터와 워커)",
    why: "주 에이전트가 하위 작업을 나눠 맡기고 결과를 모아요. 최종 답은 주 에이전트가 책임져요. Anthropic은 넓게 나눠 조사하는 일에서 이 방식으로 단일 에이전트보다 나은 결과를 얻었지만 토큰을 약 15배 썼다고 적어요.",
    pass: ["목표와 출력 형식", "쓸 도구와 출처 범위", "예산과 멈출 조건", "다른 서브에이전트와 겹치지 않는 경계"],
  };
  if (a.parallel) return {
    pattern: "코드가 나누는 병렬 실행",
    why: "나눌 수는 있지만 비용을 몇 배로 늘리기 어려워요. 무엇을 나눌지 코드가 정하고 모델 호출만 나란히 돌리면, 에이전트가 계획하는 비용 없이 시간을 줄일 수 있어요. Anthropic이 워크플로 패턴으로 소개하는 병렬화(parallelization)예요.",
    pass: ["나눌 단위와 합치는 규칙(코드)", "실패한 조각을 다시 돌릴지 정하는 기준"],
  };
  if (a.tools) return {
    pattern: "라우터 (먼저 도구 줄이기)",
    why: "입력을 분류해 맞는 전문 에이전트로 보내요. LangChain 문서는 한 에이전트에 도구가 너무 많아 고르기를 틀릴 때를 멀티 에이전트를 검토할 신호로 들어요. 그 전에 도구 설명을 고치고 겹치는 도구를 합쳐 봐요.",
    pass: ["분류 기준과 애매할 때 보낼 곳", "전문 에이전트마다의 도구 범위"],
  };
  return {
    pattern: "단일 에이전트",
    why: "나눌 이유가 없어요. OpenAI 가이드는 단일 에이전트의 능력을 먼저 최대한 끌어올리라고 권해요.",
    pass: ["도구 허용 목록과 스텝 상한", "멈출 때 넘길 확인한 사실과 남은 질문"],
  };
}

export default function MultiAgent() {
  const [answers, setAnswers] = useState<Answers>(presets[0].answers);
  const [preset, setPreset] = useState<number | null>(0);
  const v = decide(answers);
  const set = (id: Q, value: boolean) => { setAnswers({ ...answers, [id]: value }); setPreset(null); };

  return (
    <div className={styles.visual}>
      <span className={styles.caption} id="ma-task">업무 예시</span>
      <div className={styles.buttons} role="group" aria-labelledby="ma-task">
        {presets.map((p, i) => (
          <button type="button" key={p.label} aria-pressed={preset === i} onClick={() => { setAnswers(p.answers); setPreset(i); }}>{p.label}</button>
        ))}
      </div>

      <ol className={styles.questions} aria-label="나눌지 정하는 질문 다섯 개">
        {questions.map((q) => (
          <li key={q.id}>
            <span>{q.text}</span>
            <span className={styles.yesno} role="group" aria-label={q.text}>
              <button type="button" aria-pressed={answers[q.id]} onClick={() => set(q.id, true)}>예</button>
              <button type="button" aria-pressed={!answers[q.id]} onClick={() => set(q.id, false)}>아니요</button>
            </span>
          </li>
        ))}
      </ol>

      <div className={styles.outcome} data-split={v.pattern.startsWith("서브") || v.pattern === "핸드오프" || v.pattern.startsWith("라우터")} role="status" aria-atomic="true">
        <strong>{v.pattern}</strong>
        <p>{v.why}</p>
        <p className={styles.passTitle}>나누든 안 나누든 정해 둘 것</p>
        <ul>{v.pass.map((x) => <li key={x}>{x}</li>)}</ul>
      </div>

      <small className={styles.foot}>
        질문은 공식 문서의 기준을 줄여 옮긴 거예요. 판정은 출발점이고, 실제로 나눌지는 같은 평가셋으로 단일 에이전트와 비교해 정해요. 15배는 Anthropic이 자사 리서치 기능에서 잰 값으로, 다른 업무에 그대로 맞는다는 뜻이 아니에요.
      </small>
    </div>
  );
}
