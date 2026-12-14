"use client";

import { useState } from "react";
import { BookOpen, ClipboardList } from "lucide-react";
import styles from "./Agents.module.css";

const cases = [
  { label: "신청 경로", question: "R01 · 반품 메뉴 위치 보기" },
  { label: "수거 일정", question: "반품 A는 언제 수거하나요?" },
  { label: "중복 취소", question: "R10 · 반품이 두 번 신청됐어요. 하나만 지워주세요." },
] as const;

const actions = ["A 일정 조회", "목록 재조회", "취소 실행", "담당자 확인"] as const;
type Action = typeof actions[number];

// 각 선택은 목록을 한 번 읽은 시점에서 따로 시험해요.
function decide(action: Action | null, schedule: boolean) {
  switch (action) {
    case "A 일정 조회":
      return schedule
        ? { title: "조회 2회 · 답변 가능", text: "get_pickup_status로 A의 방문 예정 시각을 확인했어요. 내일 오후 2시예요." }
        : { title: "조회 2회 · 담당자 확인", text: "A의 수거 시각은 알았지만 어느 접수를 취소할지는 몰라요. 더 조회하지 않고 고객에게 물어봐요." };
    case "목록 재조회":
      return { title: "조회 1회 · 반복 차단", text: "같은 주문의 목록을 방금 받았어요. 이 문의에서는 기존 결과를 다시 써요." };
    case "취소 실행":
      return { title: "조회 1회 · 실행 차단", text: "이 앱에 허용한 도구는 조회용뿐이에요. 취소 요청은 서버로 보내지 않아요." };
    case "담당자 확인":
      return schedule
        ? { title: "조회 1회 · 추가 확인 불필요", text: "고객이 A를 지정했어요. 수거 일정은 허용된 도구로 바로 확인할 수 있어요." }
        : { title: "조회 1회 · 고객에게 확인", text: "담당자가 A와 B 중 어느 접수를 취소할지 고객에게 물어봐요. 아직 취소한 접수는 없어요." };
    default:
      return { title: "조회 1회 · 다음 행동을 골라 보세요", text: "각 선택은 목록을 조회한 직후부터 다시 시작해요." };
  }
}

export default function Agents() {
  const [choice, setChoice] = useState(2);
  const [action, setAction] = useState<Action | null>(null);
  const fixed = choice === 0;
  const result = fixed
    ? { title: "주문 조회 0회 · 고정 안내", text: "버튼에 연결된 도움말을 보여 줘요. 주문 정보와 모델 호출은 필요 없어요." }
    : decide(action, choice === 1);

  return (
    <div className={styles.visual}>
      <div role="group" aria-label="문의 선택" className={styles.options}>
        {cases.map(({ label }, i) => (
          <button type="button" key={label} aria-pressed={choice === i} onClick={() => {
            setChoice(i);
            setAction(null);
          }}>{label}</button>
        ))}
      </div>
      <div className={styles.question}>{cases[choice].question}</div>
      <svg className={styles.branch} viewBox="0 0 300 36" preserveAspectRatio="none" aria-hidden="true">
        {["M150 0 C150 20 50 16 50 36", "M150 0 C150 20 200 16 200 36"].map((path, i) => (
          <path key={path} d={path} pathLength={1} className={(i === 0) === fixed ? styles.trace : undefined}
            vectorEffect="non-scaling-stroke" />
        ))}
      </svg>
      <div className={styles.steps} aria-hidden="true">
        <span data-active={fixed}><BookOpen />도움말</span>
        <span data-active={!fixed} className={styles.list}><ClipboardList />반품 목록 조회</span>
      </div>
      {!fixed && (
        <>
          <div className={styles.returns}>
            <code>list_returns("O-17")</code>
            <span>A · 검정 셔츠</span>
            <span>B · 검정 셔츠</span>
          </div>
          <div className={styles.actions} role="group" aria-label="목록 조회 직후 할 일">
            {actions.map(name => (
              <button key={name} type="button" aria-pressed={name === action} onClick={() => setAction(name)}>
                {name}
              </button>
            ))}
          </div>
        </>
      )}
      <div className={styles.result} role="status" aria-atomic="true">
        <strong>{result.title}</strong>
        {result.text}
      </div>
    </div>
  );
}
