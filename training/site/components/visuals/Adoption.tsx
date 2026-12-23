"use client";

import { useState } from "react";
import { UserX, Wrench } from "lucide-react";
import ChoiceDemo, { type ChoiceItem } from "./ChoiceDemo";
import s from "./Adoption.module.css";

// 원인 네 가지는 roadmap/competency-map.md 8절, 역할 구분은 delivery-lifecycle/07-adoption-and-change.md와 role-model.md 5절 기준이에요.
// 수치는 support 실습(tickets.csv, answers.csv, evaluate.py)과 「AX 서비스 운영」의 값만 써요.
const causes: ChoiceItem[] = [
  {
    label: "90점으로 시범 운영할 때 R09가 오안내된 뒤로 상담원이 자동 안내 결과를 전부 다시 읽어요",
    verdict: "신뢰 · 결과를 믿고 판단할 근거가 없어요",
    note: "기능은 동작하고 상담원도 쓸 줄 알아요. 어떤 건이 왜 자동으로 나갔는지 보이지 않아서 직접 확인하는 쪽을 골랐어요. 교육을 더 해도 이 행동은 바뀌지 않아요.",
    facts: [
      ["다음 조치", "자동 안내 건마다 분류와 점수를 보여 주고, 95점 기준의 오안내 0건 결과를 분모와 함께 공유"],
      ["누가 맡나", "화면 표시는 엔지니어, 결과 공유는 상담 책임자"],
      ["볼 지표", "수정 부담 · 신뢰"],
    ],
  },
  {
    label: "야간 교대 상담원 계정으로는 검토 큐가 열리지 않아요",
    verdict: "접근성 · 쓰고 싶어도 쓸 수 없어요",
    note: "필요한 사람이 실제로 쓸 수 없는 상태예요. 이것을 교육 부족이나 저항으로 읽으면 처방이 어긋나요.",
    facts: [
      ["다음 조치", "교대조 계정에 검토 큐 권한을 주고, 권한 회수 절차도 같이 적기"],
      ["누가 맡나", "권한 설정은 엔지니어·시스템 운영자, 대상자 명단은 상담 책임자"],
      ["볼 지표", "접근"],
    ],
  },
  {
    label: "대리 접수 요청을 어디서 승인하는지 몰라 메일함으로 처리해요",
    verdict: "교육 · 권한과 화면은 있는데 절차를 몰라요",
    note: "구현자가 옆에서 알려 주면 바로 해내요. 하지만 그건 수용 테스트를 통과한 게 아니에요. 설명 없이 해낼 수 있게 자료와 연습 문의를 줘요.",
    facts: [
      ["다음 조치", "검토 큐에서 승인까지 가는 한 쪽 안내와 R09 연습 문의"],
      ["누가 맡나", "상담 책임자 · 현업 확산 담당자(챔피언)"],
      ["볼 지표", "완료"],
    ],
  },
  {
    label: "표준 작업 절차서(SOP)에는 아직 ‘모든 문의는 메일함에서 처리’라고 적혀 있어요",
    verdict: "절차 충돌 · 공식 절차가 옛 방식을 요구해요",
    note: "상담원은 SOP를 따랐을 뿐이에요. 공식 절차는 그대로 두고 새 도구만 권하는 상황은 「현업 적용과 역할 전환」 문서가 중단 신호로 꼽아요.",
    facts: [
      ["다음 조치", "SOP 개정안과 이중 운영 기간을 상담 책임자가 승인"],
      ["누가 맡나", "상담 책임자"],
      ["볼 지표", "반복 사용 · 업무 영향"],
    ],
  },
  {
    label: "팀장 보고서에는 ‘자동 안내 건수 증가’만 있어요",
    verdict: "분류 전 단계 · 사용 지표만 봤어요",
    ok: false,
    note: "건수는 쓰였다는 신호일 뿐이에요. 업무 결과까지 갔는지는 말해 주지 않아요. 원인을 나누기 전에 완료, 수정 부담, 담당자 시간을 따로 모아요.",
    facts: [
      ["다음 조치", "사용 현황과 업무 결과(담당자 시간, 오안내)를 나눠 보고"],
      ["볼 지표", "완료 · 업무 영향"],
    ],
  },
];

const owners: ChoiceItem[] = [
  {
    label: "새로 온 상담원용 검토 큐 안내서를 고쳐요",
    verdict: "현업 수정",
    note: "코드와 모델이 바뀌지 않아요. 상담 책임자가 고치고 고친 날짜만 남기면 돼요.",
    facts: [["바꾸는 것", "교육·지원 자료"], ["다시 확인", "안내서 버전 기록"]],
  },
  {
    label: "새로 모은 문의 10건의 정답(안내·검토)을 정해요",
    verdict: "현업 수정 · 평가 자료 판정",
    note: "정답은 업무를 아는 사람이 정해요. 엔지니어는 그 정답으로 평가를 돌리고 결과를 보여 줘요.",
    facts: [["바꾸는 것", "평가 자료의 정답 칸(answers.csv와 같은 형식)"], ["다시 확인", "판정한 사람과 날짜 기록"]],
  },
  {
    label: "오안내를 발견해서 자동 발송을 멈춰요",
    verdict: "현업 운영자가 직접 해요 · 재개는 따로",
    note: "멈추는 일은 기다릴 수 없어서 운영자가 구현자 없이 할 수 있어야 해요. 다시 켜는 일은 회귀 평가 통과와 승인자 기록이 있어야 해요.",
    facts: [["바꾸는 것", "자동 발송 중단(킬스위치)"], ["재개 조건", "회귀 평가 통과 + 승인자 기록"], ["근거", "「AX 서비스 운영」 10분 런북"]],
  },
  {
    label: "자동 안내 기준점을 90점에서 95점으로 올려요",
    verdict: "엔지니어 변경 · 상담 책임자 승인",
    note: "숫자 하나지만 어떤 고객이 사람 검토를 받는지가 바뀌어요. 20건 기준으로 자동 안내가 10건에서 8건으로, 오안내가 1건에서 0건으로 바뀌는 변경이에요.",
    facts: [["바꾸는 것", "evaluate.py의 --threshold 같은 운영 기준"], ["다시 확인", "따로 모은 문의로 회귀 평가(전에 맞던 문의도 여전히 맞히는지 다시 돌려 보기) + 영향받는 역할 재검수"]],
  },
  {
    label: "‘대신 처리해 달라는 요청은 검토’ 규칙을 넣어요",
    verdict: "엔지니어 변경 · 규칙 문장은 현업이 제안",
    note: "R09와 R14가 이 규칙에 걸려요. 뜻은 상담팀이 가장 잘 알아요. 하지만 분류 지침이 바뀌면 다른 문의 결과도 바뀔 수 있어서 엔지니어가 넣고 다시 평가해요.",
    facts: [["바꾸는 것", "분류 지침"], ["다시 확인", "기존 20건과 새 문의로 회귀 평가"]],
  },
  {
    label: "사내전용 채팅도 외부 모델로 보내 달래요",
    verdict: "엔지니어 변경 · 보안 승인이 먼저예요",
    ok: false,
    note: "전송 범위는 route 함수의 scope 검사가 막고 있어요. 현업 요청만으로 풀지 않아요. 보안·법무 책임자가 예외를 승인해야 하고, AX 엔지니어도 대신 승인하지 않아요.",
    facts: [["바꾸는 것", "route()의 scope 규칙"], ["먼저 받을 것", "보안·법무 책임자의 예외 승인(사유·기한)"]],
  },
];

const modes = [
  { id: "cause", name: "쓰지 않는 이유", icon: UserX, prompt: "상담팀이 새 흐름을 쓰지 않는 장면이에요. 원인은 무엇일까요?", items: causes },
  { id: "owner", name: "누가 고칠까", icon: Wrench, prompt: "인수 뒤 들어온 요청이에요. 현업이 고칠까요, 엔지니어가 바꿔야 할까요?", items: owners },
] as const;

export default function Adoption() {
  const [mode, setMode] = useState(0);
  const current = modes[mode];
  return (
    <div className={s.wrap}>
      <div className={s.modes} role="group" aria-label="도해 보기 방식">
        {modes.map(({ id, name, icon: Icon }, i) => (
          <button type="button" key={id} aria-pressed={i === mode} onClick={() => setMode(i)}>
            <Icon size={16} aria-hidden /> {name}
          </button>
        ))}
      </div>
      <ChoiceDemo
        key={current.id}
        id={`adoption-${current.id}`}
        prompt={current.prompt}
        items={[...current.items]}
        footnote="가상 예시예요. 반품 문의 20건 실습의 값만 썼고, 실제 상담팀의 결과가 아니에요."
      />
    </div>
  );
}
