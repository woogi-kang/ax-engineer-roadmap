"use client";

import { useState } from "react";
import { CheckCircle2, Copy, PencilLine, Ban, XCircle } from "lucide-react";
import s from "./Reuse.module.css";

// 구성 요소 분류(실행 규칙·도메인 규칙·평가 자료)는 projects/05-second-workflow-reuse.md의 ‘해야 할 일’ 1~2,
// 판정 근거는 같은 문서의 통과 기준과 delivery-lifecycle/08-standardization-and-scale.md 기준이에요.
// 값은 support 실습(tickets.csv, answers.csv, evaluate.py)에서만 가져왔어요. 교환 문의는 가상 업무예요.

type Verdict = "reuse" | "adapt" | "skip";

type Part = {
  name: string;
  kind: string;
  answer: Verdict;
  reason: string;
  change: string;
};

const verdicts: { id: Verdict; name: string; icon: typeof Copy }[] = [
  { id: "reuse", name: "재사용", icon: Copy },
  { id: "adapt", name: "수정 재사용", icon: PencilLine },
  { id: "skip", name: "재사용 안 함", icon: Ban },
];

const verdictName: Record<Verdict, string> = {
  reuse: "재사용",
  adapt: "수정 재사용",
  skip: "재사용 안 함",
};

const parts: Part[] = [
  {
    name: "route()의 경로(channel)·전송 범위(scope) 검사",
    kind: "실행 규칙",
    answer: "reuse",
    reason: "어떤 문의를 모델에 보낼 수 있는지는 반품이든 교환이든 같아요. 처리요청 경로로 온 교환 문의도 그대로 담당자에게 가요.",
    change: "바뀐 파일 없음 · 교환 문의로 돌려 본 뒤 ‘시험함’으로 기록",
  },
  {
    name: "인계 양식의 공통 필드(확인한 사실, 남은 질문 등)",
    kind: "실행 규칙",
    answer: "reuse",
    reason: "확인한 사실과 남은 질문을 나눠 넘기는 구조는 업무와 상관없어요. 교환에만 필요한 칸은 공통 필드를 고치지 않고 확장 필드로 붙여요.",
    change: "공통 양식 1.0.0 그대로 · 교환용 확장 필드 2개(바꿀 옵션, 재고 확인 결과)",
  },
  {
    name: "evaluate.py의 채점 흐름과 시간 계산식",
    kind: "실행 규칙",
    answer: "reuse",
    reason: "정답과 비교해 오안내를 세고 담당자 시간을 계산하는 방식은 같아요. 읽을 파일 이름은 실행할 때 옵션으로 넘겨요. 시간 값은 업무마다 달라서 아래에서 따로 봐요.",
    change: "바뀐 파일 없음 · 정답은 ‘안내’, ‘검토’ 두 개를 그대로 써서 반품 쪽 검사를 깨지 않아요",
  },
  {
    name: "자동 안내 문구(‘반품 신청’을 눌러 주세요)",
    kind: "도메인 규칙",
    answer: "adapt",
    reason: "‘앱에서 내 주문을 열고 상품을 선택한 뒤 버튼을 누른다’는 구조는 같아요. 누를 메뉴 이름이 달라요. 앱에 교환 메뉴가 실제로 있는지 먼저 확인해요.",
    change: "안내 문구 설정 · 확인 전이면 ‘가정’으로 기록",
  },
  {
    name: "‘대신 처리해 달라면 검토’ 분류 지침",
    kind: "도메인 규칙",
    answer: "adapt",
    reason: "R09처럼 대리 처리를 요청하면 검토라는 원칙은 교환에도 맞아요. 교환에는 바꿀 옵션과 재고 확인이라는 검토 조건이 더 생겨요. 이 조건을 공통 지침에 넣으면 반품 결과까지 바뀔 수 있어서 교환 지침에만 더해요.",
    change: "교환용 지침 문장 1개 · 반품 지침은 그대로",
  },
  {
    name: "검토 3분 · 정정 6분 (REVIEW_MINUTES, CORRECTION_MINUTES)",
    kind: "도메인 값",
    answer: "adapt",
    reason: "계산식 자리는 그대로 쓰지만 값은 evaluate.py에 상수로 정해 둔 가정이에요. 교환 문의는 재고 확인 때문에 더 걸릴 수도 있어요. 직접 재기 전까지는 ‘미측정’이에요.",
    change: "시간 값 · 재기 전에는 ‘가정’으로 기록",
  },
  {
    name: "자동 안내 기준점 95점",
    kind: "도메인 값",
    answer: "skip",
    reason: "반품 문의 20건에서 R09(94점)가 검토로 넘어가도록 고른 값이에요. 대신 맞게 안내되던 R13(90점)도 검토로 넘어가요. 교환 문의로 평가하기 전에는 근거가 없어요. 평가 전까지 자동 안내 없이 전부 검토로 시작해요.",
    change: "교환 평가 전까지 자동 안내 0건",
  },
  {
    name: "tickets.csv 문의 20건과 answers.csv 정답",
    kind: "평가 자료",
    answer: "skip",
    reason: "문의도 정답도 반품 업무의 것이에요. 열 구성(id, channel, scope, message 등)만 그대로 쓰고, 교환 문의의 정답은 상담 책임자가 새로 정해요.",
    change: "교환용 CSV 두 개 새로 · 정답 판정자와 날짜 기록",
  },
  {
    name: "반품 흐름의 수용 테스트 통과 기록",
    kind: "검수 기록",
    answer: "skip",
    reason: "P5 문서는 첫 업무의 통과 기록을 두 번째 업무의 검수로 대신하지 말라고 해요. 교환 문의로 승인 대기, 권한 회수, 중단과 복구를 다시 확인해요.",
    change: "교환용 수용 테스트를 따로 해요",
  },
];

export default function Reuse() {
  const [picks, setPicks] = useState<(Verdict | undefined)[]>(() => parts.map(() => undefined));
  const answered = picks.filter((p) => p !== undefined).length;
  const matched = picks.filter((p, i) => p !== undefined && p === parts[i].answer).length;
  const counts = verdicts.map((v) => ({ ...v, count: picks.filter((p) => p === v.id).length }));

  const choose = (row: number, v: Verdict) => {
    setPicks((prev) => prev.map((p, i) => (i === row ? v : p)));
  };

  return (
    <div className={s.wrap}>
      <p className={s.prompt} id="reuse-prompt">
        반품 문의 흐름을 교환 문의에 넓혀요. 구성 요소마다 어떻게 할지 골라 보세요.
      </p>
      <ol className={s.list} aria-labelledby="reuse-prompt">
        {parts.map((part, i) => {
          const pick = picks[i];
          const ok = pick !== undefined && pick === part.answer;
          return (
            <li key={part.name} className={s.row} data-state={pick === undefined ? "open" : ok ? "ok" : "warn"}>
              <div className={s.head}>
                <span className={s.kind}>{part.kind}</span>
                <span className={s.name}>{part.name}</span>
              </div>
              <div className={s.choices} role="group" aria-label={`${part.name} 판정`}>
                {verdicts.map(({ id, name, icon: Icon }) => (
                  <button type="button" key={id} aria-pressed={pick === id} onClick={() => choose(i, id)}>
                    <Icon size={15} aria-hidden /> {name}
                  </button>
                ))}
              </div>
              <div className={s.result} role="status" aria-atomic="true">
                {pick === undefined ? null : (
                  <>
                    <strong>
                      {ok ? <CheckCircle2 size={16} aria-hidden /> : <XCircle size={16} aria-hidden />}
                      {ok ? `판정과 같아요 · ${verdictName[part.answer]}` : `이 강의의 판정은 ‘${verdictName[part.answer]}’이에요`}
                    </strong>
                    <p>{part.reason}</p>
                    <p className={s.change}>바뀌는 것 · {part.change}</p>
                  </>
                )}
              </div>
            </li>
          );
        })}
      </ol>
      <div className={s.summary} role="status" aria-atomic="true">
        <strong>
          고른 항목 {answered}/{parts.length} · 판정과 같은 것 {matched}
        </strong>
        <ul>
          {counts.map(({ id, name, count }) => (
            <li key={id}>
              {name} {count}개
            </li>
          ))}
        </ul>
        <p>
          {answered < parts.length
            ? "모두 고르면 재사용 기록표의 ‘결정’ 칸이 채워져요."
            : "재사용으로 고른 항목도 교환 문의로 돌려 보기 전에는 ‘가정’이에요. 기록표의 시험 여부와 공통화 칸을 따로 채워요."}
        </p>
      </div>
      <small className={s.foot}>
        교환 문의는 가상 업무예요. 판정은 P5 두 번째 업무 재사용 문서의 기준을 반품 문의 실습에 옮긴 예시예요.
      </small>
    </div>
  );
}
