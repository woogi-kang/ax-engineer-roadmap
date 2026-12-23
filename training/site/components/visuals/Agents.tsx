"use client";

import { useState } from "react";
import { BookOpen, CalendarDays, ClipboardList, MessageCircle, UserRound } from "lucide-react";
import styles from "./Agents.module.css";

const cases = [
  {
    label: "포장 방법",
    question: "택배로 반품할 때 어떻게 포장하나요?",
    title: "고정 규칙 · 조회 0회",
    result: "포장 방법 버튼에 연결된 안내문을 보여 줘요. 주문 기록은 필요 없어요.",
  },
  {
    label: "수거 일정",
    question: "반품 A는 언제 수거하나요?",
    title: "조회 도구 2회",
    result: "반품 목록에서 A를 찾고 수거 일정을 조회해요. A는 7월 3일 오전 9시~12시에 가져가요.",
  },
  {
    label: "중복 취소",
    question: "같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요.",
    title: "조회 도구 1회 · 담당자 확인",
    result: "목록에 같은 셔츠가 A와 B 두 건 있어요. 담당자가 고객에게 취소할 건을 물어봐요. 취소한 건은 없어요.",
  },
] as const;

const destinations = [
  { icon: MessageCircle, label: "자동 안내" },
  { icon: CalendarDays, label: "수거 조회" },
  { icon: UserRound, label: "담당자 확인" },
];

function Branch({ paths, active }: { paths: string[]; active: number }) {
  return (
    <svg className={styles.branch} viewBox="0 0 300 36" preserveAspectRatio="none" aria-hidden="true">
      {paths.map((path) => <path key={path} d={path} vectorEffect="non-scaling-stroke" />)}
      <path key={active} className={styles.trace} d={paths[active]} vectorEffect="non-scaling-stroke" pathLength={1} />
    </svg>
  );
}

export default function Agents() {
  const [choice, setChoice] = useState(1);
  const example = cases[choice];
  return (
    <div className={styles.visual}>
      <div role="group" aria-label="문의 선택" className={styles.options}>
        {cases.map(({ label }, i) => (
          <button type="button" key={label} aria-pressed={choice === i} onClick={() => setChoice(i)}>{label}</button>
        ))}
      </div>
      <div role="status" aria-atomic="true">
        <div className={styles.question}>“{example.question}”</div>
        <div aria-hidden="true">
          <Branch paths={["M150 0 C150 20 50 16 50 36", "M150 0 C150 20 200 16 200 36"]} active={choice ? 1 : 0} />
          <div className={styles.steps}>
            <span data-active={choice === 0}><BookOpen />안내문</span>
            <span data-active={choice !== 0} className={styles.list}><ClipboardList />반품 목록 조회</span>
          </div>
          <Branch paths={["M50 0 V36", "M200 0 C200 20 150 16 150 36", "M200 0 C200 20 250 16 250 36"]} active={choice} />
          <div className={styles.steps}>
            {destinations.map(({ icon: Icon, label }, i) => (
              <span key={label} data-active={choice === i}><Icon />{label}</span>
            ))}
          </div>
        </div>
        <div className={styles.result}>
          <strong>{example.title}</strong>
          {example.result}
        </div>
      </div>
    </div>
  );
}
