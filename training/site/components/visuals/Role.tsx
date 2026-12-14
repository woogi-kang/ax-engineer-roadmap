"use client";

import { useState } from "react";
import { BookOpenText, CheckCircle2, Circle, Headset, MessagesSquare } from "lucide-react";
import s from "./Role.module.css";

// 반품 프로젝트의 tickets.csv와 answers.csv에 있는 두 문의를 비교해요.
const requests = [
  {
    id: "R08", quote: "사이즈가 안 맞네요. 앱 ", key: "어디에서 반품을 시작하죠?",
    score: 98, expected: "안내",
    intent: "직접 신청할 메뉴를 찾고 있어요",
    answer: "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요.",
  },
  {
    id: "R09", quote: "반품 신청 방법은 알아요. ", key: "대신 접수해 주세요.",
    score: 94, expected: "검토",
    intent: "대신 접수해 달라고 해요",
    answer: "상담사가 고객의 신원과 주문 내역을 대조해요. 접수를 승인했다면 접수 번호가 나왔는지 확인해요.",
  },
];
const routes = [
  { label: "안내", name: "자동 안내", icon: BookOpenText },
  { label: "검토", name: "담당자 확인", icon: Headset },
];

export default function Role() {
  const [choice, pick] = useState(1);
  const [model, showModel] = useState(false);
  const current = requests[choice];
  // 예시 모델은 두 문의 모두 '안내'로 분류했어요.
  const modelRoute = current.score >= 90 ? "안내" : "검토";
  const route = model ? modelRoute : current.expected;
  const missed = route !== current.expected;

  return (
    <div className={s.demo}>
      <div className={s.prompt} id="role-prompt"><MessagesSquare aria-hidden size={19} /> 고객 문의를 골라 보세요</div>
      <div className={s.options} role="group" aria-labelledby="role-prompt">
        {requests.map(({id, quote, key}, i) => (
          <button type="button" key={id} aria-pressed={i === choice} onClick={() => pick(i)}>
            {choice === i ? <CheckCircle2 aria-hidden size={18}/> : <Circle aria-hidden size={18}/>}
            <span>{id} · {quote}<strong>{key}</strong></span>
          </button>
        ))}
      </div>
      <div className={s.intent}>
        <div className="fchips" role="group" aria-label="처리 기준">
          <button type="button" aria-pressed={!model} onClick={() => showModel(false)}>상담사 판단</button>
          <button type="button" aria-pressed={model} onClick={() => showModel(true)}>모델 분류</button>
        </div>
        <strong>{model ? `안내 · ${current.score}점` : current.intent}</strong>
      </div>
      <svg aria-hidden="true" className={s.fork} viewBox="0 0 400 55" preserveAspectRatio="none">
        {routes.map(({label}, i) => (
          <g key={label} transform={i === 1 ? "translate(400) scale(-1 1)" : undefined}>
            <path pathLength="1" data-active={route === label} d="M200 1 V9 C200 36 100 13 100 42 V52"/>
          </g>
        ))}
      </svg>
      <div className={s.ends} aria-hidden="true">
        {routes.map(({label, name, icon: Icon}) => <div key={label} data-active={route === label}>
          <span><Icon size={27} strokeWidth={1.75}/></span>{name}
        </div>)}
      </div>
      <div role="status" aria-atomic="true" className={s.outcome}>
        <strong>{missed ? "오안내" : route === "검토" ? "담당자 확인" : "자동 안내"}</strong>
        <span>
          <span className="sr-only">{current.id} · {model ? `모델 분류 안내 ${current.score}점` : current.intent}. </span>
          {missed ? "메뉴 위치만 보내면 반품은 접수되지 않아요. ‘대신 접수’ 요청을 상담사에게 넘겨요." : current.answer}
        </span>
      </div>
    </div>
  );
}
