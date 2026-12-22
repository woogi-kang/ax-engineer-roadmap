"use client";

import { useState } from "react";
import { Clock3, UsersRound } from "lucide-react";
import ChoiceDemo, { type ChoiceItem } from "./ChoiceDemo";
import s from "./OrgModel.module.css";

// 운영 모델 세 가지는 roadmap/role-model.md 3절, 허브 범위는 delivery-lifecycle/08-standardization-and-scale.md의 공통 하네스 최소 범위 기준이에요.
// 병목 신호는 role-model.md 7절, 08-standardization-and-scale.md의 통과 기준·중단 신호, competency-map.md 3절 기준이에요.
const models: ChoiceItem[] = [
  {
    label: "상담팀 안에 AX 엔지니어를 둬요 (현업 내장)",
    verdict: "현업 내장(임베디드) · 사용자와 가장 가까워요",
    note: "R09 같은 오안내나 쓰지 않는 이유를 바로 들어요. 대신 주문 보고서 팀이 같은 기능을 따로 만들기 쉬워요. 팀 사이에서 무엇을 같이 쓸지 정하는 사람이 없으면 규칙이 두 벌이 돼요.",
    facts: [
      ["강점", "실제 병목과 사용자 피드백에 가까워요"],
      ["주의", "팀별 고립과 중복 구현"],
      ["먼저 정할 것", "다른 팀과 공유할 규칙과 그 담당자"],
    ],
  },
  {
    label: "전사 AX 팀이 모든 업무를 맡아요 (중앙 AX 팀)",
    verdict: "중앙 AX 팀 · 공통 기반을 만들기 쉬워요",
    note: "권한, 평가, 실행 기록을 한 곳에서 맞추기 쉬워요. 대신 상담팀의 안내서 수정과 자동 발송 중단까지 AX 팀을 거치면 병목이 돼요. 플랫폼 구축이 현업 문제보다 앞서는지도 살펴요.",
    facts: [
      ["강점", "데이터·권한·평가·실행 기반 공통화"],
      ["주의", "현업 문제보다 플랫폼 구축이 앞설 위험"],
      ["먼저 정할 것", "현업이 직접 고칠 범위(수정 권한 표)"],
    ],
  },
  {
    label: "공통 기반은 중앙이, 업무별 구현은 현업 빌더가 맡아요 (허브 앤드 스포크)",
    verdict: "허브 앤드 스포크 · 통제와 속도를 나눠요",
    note: "허브는 승인 지점, 권한 정책, 버전 기록 같은 공통 하네스를 맡아요. 스포크는 기준선, 정답 판정, 업무별 예외를 맡아요. 경계를 적지 않으면 장애가 났을 때 서로 상대 몫이라고 생각해요.",
    facts: [
      ["강점", "공통 통제를 지키면서 현업 실행 속도 향상"],
      ["주의", "책임과 지원 경계가 흐려질 위험"],
      ["먼저 정할 것", "허브와 스포크의 책임 표, 장애 때 연락 순서"],
    ],
  },
];

const signals: ChoiceItem[] = [
  {
    label: "상담원 안내서 문장 수정 요청 3건이 AX 팀 대기열에 있어요",
    verdict: "병목 신호 · 현업이 고칠 수 있는 일이에요",
    ok: false,
    note: "코드와 모델이 바뀌지 않는 수정이에요. AX 팀이 모든 수정의 영구 담당자가 되는 장면이라 역할 모델이 위험 신호로 꼽아요.",
    facts: [["먼저 할 일", "수정 권한 표를 넘기고 안내서 버전 기록 양식을 같이 줘요"], ["근거", "역할 모델 7절, 표준화와 확장 통과 기준"]],
  },
  {
    label: "오안내를 발견했는데 AX 엔지니어 회의가 끝날 때까지 자동 발송을 못 멈췄어요",
    verdict: "병목 신호 · 기다리면 안 되는 일이에요",
    ok: false,
    note: "멈추는 조치는 운영자가 구현자 없이 할 수 있어야 해요. 기다리는 동안 대기 중인 문의가 계속 잘못 나가요.",
    facts: [["먼저 할 일", "운영자에게 중단 권한과 런북을 줘요. 재개 조건은 그대로 둬요"], ["근거", "「AX 서비스 운영」 10분 런북"]],
  },
  {
    label: "교환 문의를 붙이려고 AX 팀이 반품 문의 코드를 통째로 복사했어요",
    verdict: "병목 신호 · 새 업무마다 손으로 복제해요",
    ok: false,
    note: "업무가 늘 때마다 같은 규칙이 한 벌씩 늘어요. 한쪽을 고칠 때 다른 쪽은 잊혀요.",
    facts: [["먼저 할 일", "재사용할 것, 설정만 바꿀 것, 새로 만들 것을 나눠요"], ["근거", "표준화와 확장 통과 기준"]],
  },
  {
    label: "기준점을 90점에서 95점으로 바꾸는 요청이 회귀 평가를 기다려요",
    verdict: "정상 대기 · 일부러 둔 통제예요",
    ok: true,
    note: "자동 안내를 받는 고객이 바뀌는 엔지니어 변경이에요. 회귀 평가와 업무 책임자 승인을 거치는 게 맞아요.",
    facts: [["지킬 것", "따로 모은 문의로 회귀 평가, 승인자 기록"], ["근거", "「사용자 정착과 구 프로세스 폐기」 수정 권한 표"]],
  },
  {
    label: "사내전용 채팅도 외부 모델로 보내 달라는 요청이 보안 승인을 기다려요",
    verdict: "정상 대기 · AX 팀이 대신 승인하지 않아요",
    ok: true,
    note: "보안 예외 승인은 보안·법무 책임자의 몫이에요. 이 대기를 줄이려고 AX 팀이 승인을 대신하면 역할 경계를 넘어요.",
    facts: [["지킬 것", "예외 사유와 기한이 담긴 승인"], ["근거", "역할 모델 5절"]],
  },
  {
    label: "아직 시작하지 않은 교환 문의 확장 요청을 ‘결정 전’으로 적어 뒀어요",
    verdict: "정상 대기 · 근거를 모으는 중이에요",
    ok: true,
    note: "가치가 커 보여도 기준선이 없으면 확장할 근거가 없어요. 아직 쓰지 않는 업무라 중단할 것도 없으니 ‘결정 전’으로 적어요. 이유와 다음 검토일을 함께 남겨요.",
    facts: [["지킬 것", "기준선 측정 담당과 다음 검토일"], ["근거", "역량 체계 2절, 표준화와 확장 주요 작업 7"]],
  },
];

const modes = [
  { id: "model", name: "운영 모델", icon: UsersRound, prompt: "같은 반품 문의 시스템을 어떻게 배치할까요? 하나를 골라 트레이드오프를 보세요.", items: models },
  { id: "signal", name: "병목 신호", icon: Clock3, prompt: "AX 팀 대기열에서 본 장면이에요. 병목일까요, 지켜야 할 대기일까요?", items: signals },
] as const;

export default function OrgModel() {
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
        id={`org-model-${current.id}`}
        prompt={current.prompt}
        items={[...current.items]}
        footnote="가상 예시예요. 반품 문의 실습과 「AX 서비스 운영」의 값만 썼고, 실제 조직의 결과가 아니에요."
      />
    </div>
  );
}
