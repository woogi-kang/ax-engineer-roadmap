"use client";

import { useState } from "react";
import { RotateCcw } from "lucide-react";
import s from "./Operations.module.css";

// 고객 문의 프로젝트에서 모의 사내 모델을 같은 20건에 적용한 값이에요.
const comparisons = [
  {label:"모두 수동", reviews:20, errors:0},
  {label:"90점 이상", reviews:10, errors:1},
  {label:"95점 이상", reviews:12, errors:0},
];

// labs/10-llmops-operations/solution/run_ops_demo.py의 replay()와 같은 규칙이에요.
const DAILY = 200;
const STABLE_P95 = 200;
const CANARY_P95 = 210;
type OpenedAt = "error_rate" | "review" | null;

function replay(percent: number, errors: number, falseGuides: number) {
  const requests = DAILY * percent / 100;
  const auto = requests / 2;
  const errorRate = errors / requests;
  const openedAt: OpenedAt = errorRate > 0.1 ? "error_rate" : falseGuides > 0 ? "review" : null;
  const reasons: string[] = [];
  if (requests < 20) reasons.push("canary_sample_too_small");
  if (auto < 10) reasons.push("canary_unverified");
  if (falseGuides > 0) reasons.push("canary_fagr_breach");
  if ((auto - falseGuides) / auto < 0.9) reasons.push("canary_slo_breach");
  if (errorRate > 0.05) reasons.push("canary_slo_breach");
  if (CANARY_P95 > STABLE_P95 * 1.2) reasons.push("p95_latency_regression");
  return {
    requests,
    auto,
    errorRate,
    openedAt,
    affected: openedAt === "error_rate" ? errors : openedAt === "review" ? auto : 0,
    promote: openedAt === null && reasons.length === 0,
    reasons,
  };
}

const reasonText: Record<string, string> = {
  canary_sample_too_small: "카나리 요청 20건 미만",
  canary_unverified: "검수한 자동 안내 10건 미만",
  canary_slo_breach: "오류율이 목표 5% 초과",
};
const guesses = [
  { id: "error_rate", label: "오류율을 잴 때" },
  { id: "review", label: "검수를 마쳤을 때" },
  { id: "none", label: "열리지 않아요" },
];
const LAST = 4;

function CanaryReplay() {
  const [percent, setPercent] = useState(10);
  const [errors, setErrors] = useState(0);
  const [falseGuides, setFalseGuides] = useState(1);
  const [guess, setGuess] = useState<string | null>(null);
  const [step, setStep] = useState(0);
  const [validated, setValidated] = useState(false);
  const [approved, setApproved] = useState(false);
  const [resume, setResume] = useState<"validation" | "approver" | "ok" | null>(null);
  const r = replay(percent, errors, falseGuides);
  const restart = () => { setStep(0); setGuess(null); setValidated(false); setApproved(false); setResume(null); };
  const change = (apply: () => void) => { apply(); restart(); };

  const openStep = r.openedAt === "error_rate" ? 1 : r.openedAt === "review" ? 2 : Infinity;
  const open = step >= openStep && resume !== "ok";
  const rate = `오류 ${errors}건 ÷ 요청 ${r.requests}건 = ${(r.errorRate * 100).toFixed(1)}%`;
  const steps = [
    { title: "카나리 내보내기", text: `하루 문의 ${DAILY}건 중 ${r.requests}건(${percent}%)만 새 버전 v1.1-canary가 받아요. 그중 ${r.auto}건에 자동 안내가 나가요.` },
    { title: "오류율 재기 (시스템)", text: r.openedAt === "error_rate" ? `${rate}예요. 기준 10%를 넘어 킬스위치가 열렸어요.` : `${rate}예요. 기준 10%를 넘지 않아 스위치는 닫혀 있어요. 오안내는 아직 아무도 몰라요.` },
    { title: "자동 안내 검수 (사람)", text: r.openedAt === "error_rate" ? `스위치는 이미 열려 있어요. 이미 나간 자동 안내 ${r.auto}건을 검수해 오안내 ${falseGuides}건을 찾고 정정해요.` : falseGuides > 0 ? `자동 안내 ${r.auto}건을 검수해 오안내 ${falseGuides}건을 찾았어요. 한 건이라도 나오면 킬스위치가 열려요.` : `자동 안내 ${r.auto}건을 검수했고 오안내는 없었어요.` },
    { title: "되돌리기 또는 승격", text: r.openedAt ? `v1.0-stable로 되돌렸어요. 대기 중이던 문의와 새 문의는 사람이 검토해요. 먼저 확인할 대상은 ${r.affected}건이에요.` : r.promote ? "승격 조건을 모두 채웠어요. 모든 문의를 v1.1-canary로 보내요." : `승격하지 않아요. 까닭: ${[...new Set(r.reasons)].map((x) => reasonText[x]).join(", ")}.` },
    { title: "다시 켜기", text: r.openedAt ? "회귀 검증 결과와 승인자가 모두 있어야 다시 켤 수 있어요. 하나만 켜고 눌러 보세요." : "스위치가 열린 적이 없어 다시 켤 것도 없어요." },
  ];
  const route = open ? "사람 검토 (human_review)"
    : resume === "ok" ? "자동 안내 (v1.0-stable)"
    : step >= 3 ? `자동 안내 (모두 ${r.promote ? "v1.1-canary" : "v1.0-stable"})`
    : `자동 안내 (카나리 ${percent}%)`;
  const answer = r.openedAt ?? "none";

  return (
    <div className={s.replay}>
      <b className={s.heading}>새 버전을 일부에만 내보낸 하루</b>
      <div className={s.inputs}>
        <div role="group" aria-label="카나리 비율">
          <span>카나리 비율</span>
          {[5, 10, 20].map((n) => <button type="button" key={n} aria-pressed={percent === n} onClick={() => change(() => setPercent(n))}>{n}%</button>)}
        </div>
        <div role="group" aria-label="카나리에서 난 오류">
          <span>오류</span>
          {[0, 1, 2, 3, 5].map((n) => <button type="button" key={n} aria-pressed={errors === n} onClick={() => change(() => setErrors(n))}>{n}건</button>)}
        </div>
        <div role="group" aria-label="검수에서 찾을 오안내">
          <span>숨은 오안내</span>
          {[0, 1, 2].map((n) => <button type="button" key={n} aria-pressed={falseGuides === n} onClick={() => change(() => setFalseGuides(n))}>{n}건</button>)}
        </div>
        <div role="group" aria-label="킬스위치가 열리는 때 예상">
          <span>킬스위치는 언제 열릴까요?</span>
          {guesses.map((g) => <button type="button" key={g.id} aria-pressed={guess === g.id} disabled={step > 0} onClick={() => setGuess(g.id)}>{g.label}</button>)}
        </div>
      </div>
      <ol className={s.steps}>
        {steps.map((x, i) => (
          <li key={x.title} data-now={i === step} data-open={i === openStep && step >= i} aria-current={i === step ? "step" : undefined}>
            <b>{i + 1}. {x.title}</b>
            {i <= step && <span>{x.text}</span>}
          </li>
        ))}
      </ol>
      {step === LAST && r.openedAt && (
        <div className={s.resume}>
          <label><input type="checkbox" checked={validated} disabled={resume === "ok"} onChange={(e) => { setValidated(e.target.checked); setResume(null); }} />회귀 검증 통과</label>
          <label><input type="checkbox" checked={approved} disabled={resume === "ok"} onChange={(e) => { setApproved(e.target.checked); setResume(null); }} />승인자 이름 적음</label>
          <button type="button" disabled={resume === "ok"} onClick={() => setResume(!validated ? "validation" : !approved ? "approver" : "ok")}>자동 안내 다시 켜기</button>
        </div>
      )}
      <div className={s.state} data-open={open} role="status" aria-atomic="true">
        <b>킬스위치 {open ? "열림" : "닫힘"}</b>
        <span>다음 문의가 가는 곳: {route}</span>
        {resume === "validation" && <span>거절됐어요. 검증을 통과하기 전에는 다시 켤 수 없어요.</span>}
        {resume === "approver" && <span>거절됐어요. 검증을 통과했어도 승인자가 없으면 다시 켤 수 없어요.</span>}
        {resume === "ok" && <span>다시 켰어요. 이전 버전으로 소량부터 시작해요.</span>}
        {step >= 3 && guess && <span>{guess === answer ? "예상이 맞았어요." : `예상과 달랐어요. 정답: ${guesses.find((g) => g.id === answer)!.label}`}</span>}
      </div>
      <div className={s.nav}>
        <button type="button" disabled={step === 0} onClick={() => { setStep(step - 1); setResume(null); }}>이전 단계</button>
        <button type="button" disabled={guess === null || step === LAST} onClick={() => setStep(step + 1)}>다음 단계</button>
        <button type="button" disabled={step === 0 && guess === null} onClick={restart}>처음부터</button>
        {guess === null && <small>예상을 고르면 다음 단계로 넘어갈 수 있어요.</small>}
      </div>
      <small>랩 10의 규칙으로 계산한 가상 예시예요. 카나리의 자동 안내는 모두 검수하고, p95 지연은 200ms에서 210ms로 바뀐다고 정했어요.</small>
    </div>
  );
}

export default function Operations() {
  const [minutes, setMinutes] = useState(6);
  const difference = minutes - 6;
  return (
    <div className={s.compare}>
      <div className={s.legend}><b>문의 20건 처리 시간</b><span>담당자 검토</span><span>오안내 정정</span></div>
      {comparisons.map(({label, reviews, errors}) => {
        const review = reviews * 3;
        const fix = errors * minutes;
        return (
          <div key={label} className={s.row}>
            <div className={s.title}>{label}<strong>{review + fix}분</strong></div>
            <div className={s.bar} aria-hidden="true">
              <span style={{width: review / 60 * 100+"%"}}/>
              <span style={{width: fix / 60 * 100+"%"}}/>
            </div>
            <div className={s.note}>검토 {reviews}건 · {review}분{errors > 0 && <b>정정 {errors}건 · {fix}분</b>}</div>
          </div>
        );
      })}
      <div className={s.control}>
        <label htmlFor="fix-minutes">오안내 1건을 바로잡는 시간</label>
        <output htmlFor="fix-minutes">{minutes}분</output>
        <input id="fix-minutes" type="range" min="3" max="18" step="1" value={minutes}
          aria-valuetext={minutes+"분"} onChange={e=>setMinutes(Number(e.target.value))}/>
        <button type="button" aria-label="정정 시간 6분으로 초기화" onClick={()=>setMinutes(6)}><RotateCcw size={16}/></button>
      </div>
      <p role="status">
        {difference === 0 ? "둘 다 36분이지만 90점 기준에서는 한 고객이 잘못된 안내를 받았어요."
          : difference > 0 ? `정정까지 합치면 90점 기준이 ${difference}분 더 걸려요.`
          : `90점 기준이 ${-difference}분 빠르지만 오안내가 한 건 남아요.`}
      </p>
      <CanaryReplay />
    </div>
  );
}
