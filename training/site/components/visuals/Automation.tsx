"use client";

import { useId, useState } from "react";
import { Bell, CircleCheck, Clock3, FilePenLine, RadioTower, RotateCcw } from "lucide-react";
import styles from "./Automation.module.css";

const scenarios = ["정상", "지연", "중복", "정정"] as const;
type Scenario = typeof scenarios[number];

const endings = {
  정상: { icon: CircleCheck, title: "처리 완료", detail: "추가 요청 없음", tone: styles.done },
  지연: { icon: Bell, title: "늦은 알림", detail: "1차 발행 기록 확인", tone: styles.done },
  중복: { icon: RotateCcw, title: "같은 알림", detail: "1차 재발행 생략", tone: styles.done },
  정정: { icon: FilePenLine, title: "정정 알림", detail: "검증 통과하면 2차 발행", tone: styles.active },
};

const decisions = {
  정상: "마감이 확인돼 첫 알림으로 보고서를 만들었어요.",
  지연: "예약 조회가 먼저 마감을 확인했어요. 늦게 온 알림으로 다시 만들지 않아요.",
  중복: "영업일과 마감본 번호가 같아서 처음 만든 보고서를 유지해요.",
  정정: "마감본 번호가 달라서 새로 집계해요. 건수와 원장 합계가 맞으면 2차 보고서로 바꾸고, 어긋나면 1차 보고서를 그대로 둬요.",
};

export default function Automation() {
  const [scenario, setScenario] = useState<Scenario>("정상");
  const group = useId();
  const late = scenario === "지연";
  const events = [
    { time: "09:00", icon: Clock3, title: "첫 조회", detail: "마감 전이라 대기", tone: styles.hold },
    { time: "09:07", ...(late
      ? { icon: Clock3, title: "원본 마감", detail: "알림은 아직 도착 전", tone: styles.hold }
      : { icon: Bell, title: "마감 알림", detail: "1차 마감본 집계", tone: styles.active }) },
    { time: "09:10", ...(late
      ? { icon: RadioTower, title: "예약 조회", detail: "1차 마감본 집계", tone: styles.active }
      : { icon: CircleCheck, title: "예약 조회", detail: "이미 발행해 생략", tone: styles.done }) },
    { time: "09:12", ...endings[scenario] },
  ];

  return (
    <div className={styles.visual}>
      <div role="radiogroup" aria-label="마감 알림 상황" className={styles.choices}>
        {scenarios.map((name) => (
          <label key={name}>
            <input type="radio" name={group} checked={scenario === name}
              onChange={() => setScenario(name)} />
            <span>{name}</span>
          </label>
        ))}
      </div>
      <div role="list" className={styles.timeline} key={scenario}>
        {events.map(({ time, title, detail, icon: Icon, tone }) => (
          <div role="listitem" className={styles.event} key={time}>
            <time dateTime={time}>{time}</time>
            <span className={styles.point}><Icon className={tone} size={20} aria-hidden="true" /></span>
            <div><strong>{title}</strong><span className={styles.detail}>{detail}</span></div>
          </div>
        ))}
      </div>
      <div role="status" aria-atomic="true" className={styles.outcome}>
        <strong>{late ? "09:11" : "09:08"} 최초 발행 · 총 1회</strong>
        <span>{decisions[scenario]}</span>
      </div>
    </div>
  );
}
