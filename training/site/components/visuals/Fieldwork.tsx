"use client";

import { useId, useState, type ReactNode } from "react";
import s from "./Fieldwork.module.css";

function Choices({ question, options, value, onChange, stacked = false, timeline = false }: {
  question: string;
  options: ReactNode[];
  value: number | null;
  onChange: (index: number) => void;
  stacked?: boolean;
  timeline?: boolean;
}) {
  const group = useId();
  return (
    <fieldset className={s.field}>
      <legend>{question}</legend>
      <div className={s.options} data-timeline={timeline} data-columns={stacked ? 1 : options.length}>
        {options.map((option, i) => (
          <label key={i}>
            <input type="radio" name={group} checked={value === i} onChange={() => onChange(i)} />
            <span>{option}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

function Finding({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className={s.finding} role="status" aria-atomic="true">
      <strong>{title}</strong>
      <p>{children}</p>
    </div>
  );
}

// 막대가 나타내는 값은 바로 옆에 숫자로도 적어요.
function Bar({ value, max, second = 0 }: { value: number; max: number; second?: number }) {
  return (
    <span className={s.track} aria-hidden="true">
      <span style={{width: value / max * 100 + "%"}} />
      {second > 0 && <span style={{width: second / max * 100 + "%"}} />}
    </span>
  );
}

function Range({ label, unit, min, max, value, onChange }: {
  label: string; unit: string; min: number; max: number; value: number; onChange: (n: number) => void;
}) {
  const id = useId();
  return (
    <div className={s.range}>
      <label htmlFor={id}>{label} <b>{value}{unit}</b></label>
      <div>
        <small>{min}{unit}</small>
        <input id={id} type="range" min={min} max={max} value={value}
          aria-label={label} aria-valuetext={value + unit} onChange={e => onChange(e.target.valueAsNumber)} />
        <small>{max}{unit}</small>
      </div>
    </div>
  );
}

const records = [
  { source: "담당자 계산표", time: "08:40", amount: 134, reason: "취소 반영 전",
    note: "계산표에는 취소한 주문이 남아 있어요. 주문 번호로 취소 목록과 대조한 뒤 6만 원을 빼요." },
  { source: "ERP 마감 내역", time: "09:00", amount: 128, reason: "마감 기준액",
    note: "운영팀장이 확정한 금액이에요. 보고서에 마감일과 원본 링크를 남겨요." },
  { source: "메신저 보고", time: "09:10", amount: 130, reason: "반올림",
    note: "담당자가 메신저에는 10만 원 단위로 반올림해 올렸어요. 정확한 매출은 ERP 마감 내역에서 확인해요." },
];

export function Environment() {
  const [choice, pick] = useState<number | null>(null);
  const selected = choice === null ? null : records[choice];
  const delta = selected ? selected.amount - records[1].amount : 0;
  return (
    <div className={s.visual}>
      <p>운영팀장은 매일 오전 9시에 ERP에서 전날 매출을 확정해요.</p>
      <Choices timeline question="정확한 마감액은 어느 자료에서 확인할까요?" value={choice} onChange={pick}
        options={records.map(row => (
          <span key={row.source} className={s.record}>
            <small>{row.time}</small>
            <b>{row.source}</b>
            <strong>{row.amount}만 원</strong>
            {selected && <small className={s.diff}>
              {row.reason}{row.amount !== records[1].amount && ` · +${row.amount - records[1].amount}만 원`}
            </small>}
          </span>
        ))} />
      <Finding title={!selected ? "확인할 점" : delta ? `마감액보다 ${delta}만 원 많아요` : "마감액과 일치해요"}>
        {selected?.note ?? "세 자료는 같은 날짜의 매출이에요. 가장 늦게 올라온 숫자와 마감액은 왜 다를까요?"}
      </Finding>
    </div>
  );
}

const teams = [
  { name: "영업팀", seats: 20, users: 4, reviewed: 20, accepted: 18,
    answers: [
      "16명은 회사 계정을 쓰지 않았어요. 초안을 쓸 일이 없었는지, 권한이 없어 시작하지 못했는지 물어보세요.",
      "수정이 필요했던 초안은 검수자에게 물어보세요. 20개 중 18개를 채택했지만 나머지 16명이 회사 계정을 쓰지 않은 이유는 따로 물어봐야 해요.",
      "4명의 작업 시간만 비교할 수 있어요. 팀 전체로 확대하기 전에 나머지 16명이 무슨 일을 하는지 확인해요.",
    ] },
  { name: "상담팀", seats: 20, users: 18, reviewed: 100, accepted: 20,
    answers: [
      "회사 계정을 쓰지 않은 두 명에게 물어볼 질문이에요. 이미 써 본 18명에게는 초안 80개를 왜 채택하지 않았는지 물어보세요.",
      "초안 100개 중 80개를 채택하지 않았어요. 상담사와 함께 반려한 초안을 읽고 이유를 분류해요.",
      "채택한 20개만 보면 시간을 과소평가할 수 있어요. 반려한 80개를 검수하고 새로 쓰는 시간까지 합쳐요.",
    ] },
  { name: "기획팀", seats: 10, users: 10, reviewed: 50, accepted: 45,
    answers: [
      "10명이 모두 도구를 썼어요. 한 번 써 보고 멈춘 사람도 있을 수 있으니 최근에 언제 다시 썼는지 물어보세요.",
      "채택하지 않은 5개가 어떤 업무였는지 확인해요. 채택한 45개도 어느 정도 고쳐야 했는지 물어보세요.",
      "모두 도구를 썼고 초안 50개 중 45개를 채택했어요. 직접 썼을 때와 AI 초안을 검수해 완성했을 때의 시간을 비교해요.",
    ] },
];

function Rate({ count, total, unit }: { count: number; total: number; unit: string }) {
  const percent = count / total * 100;
  return (
    <td>
      <span className={s.rate}><span>{count} / {total}{unit}</span><b>{percent}%</b></span>
      <Bar value={count} max={total} />
    </td>
  );
}

export function Adoption() {
  const [team, select] = useState(1);
  const [choice, pick] = useState<number | null>(null);
  const row = teams[team];
  return (
    <div className={s.visual}>
      <div className={`table-wrap ${s.report}`}>
        <table>
          <caption className="sr-only">팀별 실사용률과 초안 채택률</caption>
          <thead><tr><th scope="col">팀</th><th scope="col">실사용 / 지급</th><th scope="col">채택 / 검수</th></tr></thead>
          <tbody>{teams.map((t, i) => (
            <tr key={t.name} data-active={i === team}>
              <th scope="row">
                <button type="button" aria-pressed={i === team}
                  onClick={() => { if (i !== team) { select(i); pick(null); } }}>{t.name}</button>
              </th>
              <Rate count={t.users} total={t.seats} unit="명" />
              <Rate count={t.accepted} total={t.reviewed} unit="개" />
            </tr>
          ))}</tbody>
        </table>
      </div>
      <Choices question={`${row.name}에 무엇부터 물어볼까요?`} value={choice} onChange={pick}
        options={["계정을 받고도 쓰지 않은 이유가 있나요?", "어떤 초안을 다시 써야 했나요?", "검수까지 마치는 시간이 줄었나요?"]} />
      <Finding title={`${row.name} · 실사용률 ${row.users / row.seats * 100}% · 초안 채택률 ${row.accepted / row.reviewed * 100}%`}>
        {choice === null ? "실사용률은 계정을 받은 사람 중 업무에 쓴 비율이에요. 채택률은 검수한 초안 중 실제로 쓴 비율이에요."
          : row.answers[choice]}
      </Finding>
    </div>
  );
}

const tasks = [
  { label: "마케팅팀 · 배경 시안", minutes: 300, basis: "미출시 사진 10장 × 30분", condition: "미출시 사진은 외부 전송 금지",
    decision: "외부 도구 실험은 보류해요", next: "지금 가진 도구는 사진을 외부로 보내요. 외부 사용을 승인받은 기존 상품 사진으로 연습할 수 있는지 확인해요." },
  { label: "운영팀 · 매출 정리", minutes: 150, basis: "주 5일 × 30분", condition: "자사몰의 취소·중복 처리 기준 확정, 시험용 CSV와 검수자 확보",
    decision: "이번 주에 비교할 수 있어요", next: "자사몰 주문만 사내에서 집계해요. 운영팀장과 매일 ERP 마감액을 대조하고 검산까지 걸린 시간을 재요." },
  { label: "개발팀 · 리뷰어 배정 대기", minutes: 480, basis: "리뷰 4회 × 120분", condition: "배정 전 대기, 실제 작업 시간 미확인",
    decision: "배정 방식부터 점검해요", next: "기다리는 동안 다른 일을 했다면 480분 전부를 절약하진 못해요. 담당자를 미리 정하고 배정까지 걸린 시간과 실제 작업 시간을 따로 재요." },
];

function Savings() {
  const [photos, setPhotos] = useState(4);
  const report = (30 - 10) * 5;
  const design = (30 - 15) * photos;
  const difference = Math.abs(report - design);
  return (
    <section className={s.compare}>
      <h3>다음 주에는 몇 분을 아낄 수 있을까요?</h3>
      <p>지난 시즌 사진 중 승인받은 것만 외부에서 편집해요. 서식 점검 시간은 뺐어요.</p>
      <Range label="승인받은 사진 수" unit="장" min={0} max={10} value={photos} onChange={setPhotos} />
      <div className={s.metric}>
        <span><b>운영팀</b> 하루 20분 × 5일</span><strong>{report}분</strong>
        <Bar value={report} max={150} />
      </div>
      <div className={s.metric}>
        <span><b>마케팅팀</b> 장당 15분 × {photos}장</span><strong>{design}분</strong>
        <Bar value={design} max={150} />
      </div>
      <strong aria-live="polite" aria-atomic="true">{photos === 0 ? "사진이 없으면 시안 실험은 보류해요."
        : `${design > report ? "마케팅팀" : "운영팀"}이 일주일에 ${difference}분 더 아껴요.`}</strong>
    </section>
  );
}

export function Priority() {
  const [choice, pick] = useState<number | null>(null);
  const task = choice === null ? null : tasks[choice];
  const longest = Math.max(...tasks.map(t => t.minutes));
  return (
    <div className={s.visual}>
      <Choices question="이번 주에 실험할 일 하나를 골라 보세요." value={choice} onChange={pick} stacked
        options={tasks.map(t => (
          <span key={t.label} className={s.task}>
            <span><b>{t.label}</b><span>{t.basis} = {t.minutes}분</span></span>
            <Bar value={t.minutes} max={longest} />
            <small>{t.condition}</small>
          </span>
        ))} />
      <Finding title={task?.decision ?? "이번 주 목표"}>
        {task?.next ?? "담당자가 직접 일하는 시간을 줄이고 싶어요. 지금 쓸 수 있는 자료로 결과를 검증할 수 있는지도 확인해요."}
      </Finding>
      <Savings />
    </div>
  );
}

const methods = ["기존 설정", "외부 구매", "자체 개발", "보류"];
const situations = [
  { label: "회의 후 알림", context: "회의에서 정한 일을 담당자에게 메일로 알리고 싶어요. 쓰고 있는 업무 도구에서 관리자가 알림을 켤 수 있어요.",
    advice: [
      "시험용 요청 하나로 알림을 켜고 수신자와 중복 발송 여부를 확인해요.",
      "기존 도구에서도 알림을 보낼 수 있어요. 필요한 수신 조건을 설정할 수 없는지 먼저 시험해요.",
      "직접 만들면 발송 실패도 직접 관리해야 해요. 기존 알림으로 빠지는 요청이 있는지 먼저 확인해요.",
      "관리자가 시험할 수 있어요. 실제 고객에게 발송하지 않고 테스트 계정으로 확인해요.",
    ] },
  { label: "영수증 인식", context: "양식이 자주 바뀌는 영수증을 읽어야 해요. 기존 도구에는 이 기능이 없어요. 보안 검토를 마친 유료 서비스가 표본 검수와 예산 기준을 통과했어요.",
    advice: [
      "현재 도구는 이미지 속 글자를 읽지 못해요. 시험을 마친 서비스의 결과를 기존 도구로 옮길 수 있는지 확인해요.",
      "소수 계정부터 계약하고 양식이 바뀌었을 때 수정에 드는 시간까지 재요.",
      "양식이 바뀔 때마다 인식기를 손봐야 해요. 그 비용이 확인된 서비스 요금보다 낮은지 계산해요.",
      "품질과 비용을 확인했고 보안 검토도 마쳤어요. 현업과 중단 조건을 합의한 뒤 작은 범위부터 써 봐요.",
    ] },
  { label: "사내 정산", context: "사내 ERP에 거래처마다 다른 수수료 규칙을 적용해요. 기존 설정으로는 적용할 수 없고 외부 전송도 금지예요. 내부 개발자와 운영 담당자가 있고 시험 자료도 확보했어요.",
    advice: [
      "기존 설정으로는 정산 예외를 처리할 수 없어요. 예외만 사내 코드로 계산할지 검토해요.",
      "외부 서비스에 정산 자료를 보낼 수 없어요. 사내에서 실행할 수 있는지도 따로 검토해야 해요.",
      "사내에서 정산 규칙을 코드로 옮겨요. 시험 자료로 합계를 대조하고 ERP에 직접 쓰는 기능은 제외해요.",
      "사내 시험에 필요한 자료와 담당자가 있어요. 읽기 전용으로 합계를 검증하는 범위부터 시작해요.",
    ] },
  { label: "고객 녹취", context: "상담 녹취 원본으로 요약 품질을 시험해 달라는 요청이 왔어요. 자료 사용을 누가 승인하는지, 어느 환경에서 다뤄도 되는지 아직 몰라요.",
    advice: [
      "기존 도구에도 녹취를 올리기 전 자료 사용 승인이 필요해요. 상담 책임자에게 승인 절차를 물어보세요.",
      "사용 범위를 모르면 계약 조건도 정하기 어려워요. 가상 대화로 필요한 기능부터 정리해요.",
      "사내 코드도 녹취를 읽어야 해요. 원본을 개발에 써도 되는지 확인하기 전에는 가상 대화를 사용해요.",
      "원본 실험은 미뤄요. 자료 관리자가 승인 범위와 처리 장소를 확인하면 다시 검토해요.",
    ] },
];

const purchase = (months: number) => 30 + 25 * months;
const build = (months: number) => 150 + 10 * months;
const monthPosition = (months: number) => (months - 1) / 11 * 100 + "%";
const costPosition = (cost: number) => cost / 350 * 100 + "%";

function CostComparison() {
  const [months, setMonths] = useState(6);
  const buyCost = purchase(months);
  const buildCost = build(months);
  const gap = Math.abs(buyCost - buildCost);
  return (
    <section className={s.compare}>
      <h3>사용 기간에 따른 누적 비용(만 원)</h3>
      <p>별도 예시예요. 두 방법 모두 품질과 보안 기준을 통과했고 처리량과 검수 시간도 같아요.</p>
      <Range label="사용 기간" unit="개월" min={1} max={12} value={months} onChange={setMonths} />
      <div className={s.legend}>
        <span><b>서비스 구매</b> {buyCost}만 원</span>
        <span><b>자체 개발</b> {buildCost}만 원</span>
      </div>
      <div className={s.plot} aria-hidden="true">
        {[0, 100, 200, 300].map(cost => (
          <div className={s.tick} key={cost} style={{bottom: costPosition(cost)}}><small>{cost}</small></div>
        ))}
        <svg viewBox="0 0 11 350" preserveAspectRatio="none">
          <line x1="0" y1={350 - purchase(1)} x2="11" y2={350 - purchase(12)} />
          <line x1="0" y1={350 - build(1)} x2="11" y2={350 - build(12)} />
        </svg>
        {[1, 6, 8, 12].map(m => <small key={m} style={{left: monthPosition(m)}}>{m}개월</small>)}
        <div className={s.cursor} style={{left: monthPosition(months)}}>
          <span style={{bottom: costPosition(buyCost)}} />
          <span style={{bottom: costPosition(buildCost)}} />
        </div>
      </div>
      <strong aria-live="polite" aria-atomic="true">
        {gap ? `${months}개월이면 ${buyCost < buildCost ? "구매가" : "자체 개발이"} ${gap}만 원 더 저렴해요.`
          : `${months}개월이면 두 방법 모두 ${buyCost}만 원이에요.`}
      </strong>
    </section>
  );
}

export function Sourcing() {
  const [situation, select] = useState(0);
  const [choice, pick] = useState<number | null>(null);
  const current = situations[situation];
  return (
    <div className={s.visual}>
      <div className="fchips" role="group" aria-label="업무 상황">
        {situations.map((item, i) => (
          <button type="button" key={item.label} aria-pressed={i === situation}
            onClick={() => select(i)}>{item.label}</button>
        ))}
      </div>
      <p>{current.context}</p>
      <Choices question="지금 어떤 방법을 제안할까요?" options={methods} value={choice} onChange={pick} />
      <Finding title={choice === null ? "비교 방법" : `${current.label} · ${methods[choice]}`}>
        {choice === null ? "방법 하나를 고른 뒤 위에서 업무를 바꿔 보세요. 같은 방법을 적용하면 어떤 차이가 생길까요?" : current.advice[choice]}
      </Finding>
      <CostComparison />
    </div>
  );
}

const checks = [
  { title: "자료 권한", done: "새 팀의 자료 열람 범위를 확인했어요.", pending: "자료 관리자와 새 팀 계정으로 허용된 문서만 열리는지 확인해요." },
  { title: "검수자", done: "새 팀에서 결과를 검토할 담당자를 정했어요.", pending: "새 팀에서 예외를 검토하고 승인할 사람을 정해요." },
  { title: "복귀 절차", done: "기존 방식으로 돌아가는 연습을 마쳤어요.", pending: "오류가 났을 때 담당자가 자동화를 끄고 기존 방식으로 처리할 수 있는지 시험해요." },
];

const times = [
  { name: "기존 방식", draft: 10, review: 2 },
  { name: "시범 적용", draft: 3, review: 11 },
];

export function Rollout() {
  const [checked, setChecked] = useState(checks.map(() => false));
  const pending = checks.filter((_, i) => !checked[i]);
  return (
    <div className={s.visual}>
      <fieldset className={s.field}>
        <legend>새 팀에서 확인을 마친 항목을 표시해 보세요.</legend>
        <div className={s.checks}>
          {checks.map((step, i) => (
            <label key={step.title}>
              <input type="checkbox" checked={checked[i]}
                onChange={() => setChecked(prev => prev.map((on, j) => i === j ? !on : on))} />
              <b>{step.title}</b>
              <span>{step.done}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <Finding title={pending.length ? `확대 보류 · ${pending.map(step => step.title).join(", ")} 확인 필요` : "새 팀에서 작은 실험을 시작해요"}>
        {pending[0]?.pending ?? "처음에는 기존 방식과 나란히 시험해요. 새 팀 담당자가 오류와 검수 시간을 비교한 뒤 적용 범위를 정해요."}
      </Finding>
      <section className={s.compare}>
        <h3>첫 주 기록 · 반품 문의 하나를 처리한 시간</h3>
        {times.map(({ name, draft, review }) => (
          <div className={s.metric} key={name}>
            <b>{name}</b><strong>{draft + review}분</strong>
            <Bar value={draft} second={review} max={14} />
            <span className={s.breakdown}>
              <span>초안 {draft}분</span>
              <span>계약 검토와 재입력 {review}분</span>
            </span>
          </div>
        ))}
        <p>초안에서 7분을 아꼈지만 검토와 재입력에 9분이 더 들었어요. 이 문의는 기존 방식보다 총 2분 더 걸렸어요.</p>
      </section>
    </div>
  );
}
