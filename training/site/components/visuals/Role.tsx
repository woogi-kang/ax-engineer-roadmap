"use client";

import { useState } from "react";
import { BookOpenText, CheckCircle2, Circle, Headset, MessagesSquare } from "lucide-react";
import s from "./Role.module.css";

const requests = [
  {
    quote: "사이즈가 안 맞네요. 앱 ", key: "어디에서 반품을 시작하죠?",
    intent: "신청 방법이 궁금해요", route: "자동 안내", icon: BookOpenText,
    answer: "앱에서 ‘내 주문’을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요.",
  },
  {
    quote: "반품 신청 방법은 알아요. ", key: "대신 접수해 주세요.",
    intent: "대신 처리해 주세요", route: "담당자 확인", icon: Headset,
    answer: "담당자가 주문을 확인하고 접수를 승인해요. 이 고객에게는 메뉴 위치만 알려 줘도 문제가 남아요.",
  },
];

export default function Role() {
  const [choice, pick] = useState(0);
  const current = requests[choice];
  return (
    <div className={s.demo}>
      <div className={s.prompt} id="role-prompt"><MessagesSquare size={19} /> 고객 문의를 골라 보세요</div>
      <div className={s.options} role="group" aria-labelledby="role-prompt">
        {requests.map(({quote, key}, i) => (
          <button type="button" key={key} aria-pressed={i === choice} onClick={() => pick(i)}>
            {choice === i ? <CheckCircle2 size={18}/> : <Circle size={18}/>}
            <span>{quote}<strong>{key}</strong></span>
          </button>
        ))}
      </div>
      <div className={s.intent}>고객이 원하는 일 <strong>{current.intent}</strong></div>
      <svg aria-hidden="true" className={s.fork} viewBox="0 0 400 55" preserveAspectRatio="none">
        {requests.map(({route}, i) => (
          <g key={route} transform={i === 1 ? "translate(400) scale(-1 1)" : undefined}>
            <path pathLength="1" data-active={choice === i} d="M200 1 V9 C200 36 100 13 100 42 V52"/>
          </g>
        ))}
      </svg>
      <div className={s.ends} aria-hidden="true">
        {requests.map(({route, icon: Icon},i) => <div key={route} data-active={choice === i}>
          <span><Icon size={27} strokeWidth={1.75}/></span>{route}
        </div>)}
      </div>
      <div role="status" aria-atomic="true" className={s.outcome}>
        <strong>{choice ? "처리 절차" : "안내 문구"}</strong>
        <span><span className="sr-only">{current.route}. </span>{current.answer}</span>
      </div>
    </div>
  );
}
