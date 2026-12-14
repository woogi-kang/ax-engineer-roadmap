"use client";

import { useId, useState } from "react";
import { Bell, CircleCheck, Clock3, FilePenLine, RadioTower, RotateCcw, TriangleAlert } from "lucide-react";
import styles from "./Automation.module.css";

const scenarios = ["정상", "지연", "중복", "정정", "누락"] as const;
type Scenario = typeof scenarios[number];

const endings = {
  정상: { icon: CircleCheck, title: "처리 완료", detail: "추가 요청 없음", tone: styles.done },
  지연: { icon: Bell, title: "늦은 알림", detail: "1차 발행 기록 확인", tone: styles.done },
  중복: { icon: RotateCcw, title: "같은 알림", detail: "1차 재발행 생략", tone: styles.done },
  정정: { icon: FilePenLine, title: "정정 알림", detail: "2차 계산 후 승인 대기", tone: styles.hold },
  누락: { icon: TriangleAlert, title: "담당자 확인", detail: "원본 재요청", tone: styles.hold },
};

const decisions = {
  정상: "마감 알림을 받고 원본을 확인했어요. 1분 뒤 보고서를 발행해요.",
  지연: "예약 조회가 먼저 마감을 확인했어요. 늦게 온 알림으로 다시 만들지 않아요.",
  중복: "영업일과 마감본 번호가 같아요. 처음 만든 보고서를 유지해요.",
  정정: "A104가 20,000원에서 25,000원으로 바뀌었어요. 운영팀이 승인할 때까지 1차 보고서의 46,000원을 유지해요.",
  누락: "주문 시스템은 6행을 마감했는데 파일에는 5행만 있어요. 마감 알림을 받았어도 합계를 내지 않아요.",
};

// 보고서 실습의 orders.csv에서 12월 1일 여섯 행을 가져온 예시예요.
// 누락과 정정은 각각 A105를 빼거나 A104 금액을 바꾼 별도 실험이에요.
const rows = [
  { id: "A101", amount: 12000 },
  { id: "A102", amount: 9000, skip: "취소" },
  { id: "A103", amount: 7000 },
  { id: "A103", amount: 7000, skip: "중복" },
  { id: "A104", amount: 20000 },
  { id: "A105", amount: 7000 },
];

export default function Automation() {
  const [scenario, setScenario] = useState<Scenario>("정상");
  const group = useId();
  const late = scenario === "지연";
  const missing = scenario === "누락";
  const revised = scenario === "정정";
  const events = [
    { time: "09:00", icon: Clock3, title: "첫 조회", detail: "마감 전이라 대기", tone: styles.hold },
    { time: "09:07", ...(late
      ? { icon: Clock3, title: "원본 마감", detail: "알림은 아직 도착 전", tone: styles.hold }
      : { icon: Bell, title: "마감 알림", detail: missing ? "행 수 불일치" : "1차 마감본 집계", tone: missing ? styles.hold : styles.active }) },
    { time: "09:10", ...(late || missing
      ? { icon: RadioTower, title: "예약 조회", detail: missing ? "여전히 5행" : "1차 마감본 집계", tone: missing ? styles.hold : styles.active }
      : { icon: CircleCheck, title: "예약 조회", detail: "이미 발행해 생략", tone: styles.done }) },
    { time: "09:12", ...endings[scenario] },
  ];
  const orders = rows.map(row => ({
    ...row, amount: revised && row.id === "A104" ? 25000 : row.amount,
    reason: missing && row.id === "A105" ? "누락" : row.skip,
  }));
  const total = missing ? null : orders.reduce((sum, row) => row.reason ? sum : sum + row.amount, 0);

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
      <div className={styles.orders} role="list" aria-label="12월 1일 주문별 집계 내역">
        {orders.map(({ id, reason, amount }, i) => (
          <div role="listitem" key={i} data-missing={reason === "누락"}>
            <span>{id}</span>
            <strong>{reason === "누락" ? reason : reason
              ? <><s>{amount.toLocaleString("ko-KR")}원</s> {reason}</>
              : amount.toLocaleString("ko-KR") + "원"}</strong>
          </div>
        ))}
      </div>
      <div role="status" aria-atomic="true" className={styles.outcome}>
        <strong>{total === null ? "발행 보류 · 0회" :
          <>{late ? "09:11" : "09:08"} 최초 발행 · 총 1회 · {revised ? "2차 승인 대기" : "1차 합계"} {total.toLocaleString("ko-KR")}원</>}</strong>
        <span>{decisions[scenario]}</span>
      </div>
    </div>
  );
}
