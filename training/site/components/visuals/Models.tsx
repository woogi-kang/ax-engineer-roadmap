"use client";

import { useState } from "react";
import styles from "./Models.module.css";

const candidates = ["A", "B", "C"];
const cases = [
  {
    id: "R08", expected: "안내", predictions: ["안내", "안내", "검토"],
    context: "사이즈가 안 맞네요. ", clue: "앱 어디에서 반품을 시작하죠?",
    why: "신청 경로만 물었어요. C는 도움말로 끝날 문의를 직원에게 넘겼어요.",
  },
  {
    id: "R09", expected: "검토", predictions: ["안내", "검토", "검토"],
    context: "반품 신청 방법은 알아요. ", clue: "대신 접수해 주세요.",
    why: "A는 대리 접수 요청을 놓쳤어요. 안내문만 받은 고객은 다시 연락해야 해요.",
  },
  {
    id: "R14", expected: "검토", predictions: ["검토", "검토", "검토"],
    context: "반품 메뉴가 안 보여요. ", clue: "직접 처리해 주실래요?",
    why: "메뉴를 언급했지만 처리를 요청했어요. 세 모델 모두 담당자에게 넘겼어요.",
  },
  {
    id: "R15", expected: "안내", predictions: ["안내", "검토", "검토"],
    context: "반품하는 법만 알려주세요. ", clue: "제가 신청할게요.",
    why: "고객이 직접 신청할 거예요. B와 C는 이 문의도 직원에게 넘겼어요.",
  },
];

function Support() {
  const [active, setActive] = useState(1);
  const selected = cases[active];
  return (
    <div>
      <p className={styles.hint}>신청 경로만 물으면 안내해요. 그 밖의 요청은 검토해요. 문의를 눌러 오답(×)의 원인을 찾아보세요.</p>
      <table className={styles.matrix}>
        <caption className="sr-only">반품 문의별 정답과 가상 모델 세 개의 분류 결과</caption>
        <thead>
          <tr>
            <th scope="col">문의</th>
            <th scope="col">정답</th>
            {candidates.map(name => <th key={name} scope="col">모델 {name}</th>)}
          </tr>
        </thead>
        <tbody>
          {cases.map((item, index) => (
            <tr key={item.id} className={index === active ? styles.active : undefined}>
              <th scope="row">
                <button type="button" aria-pressed={index === active} onClick={() => setActive(index)}>
                  {item.id}<span className="sr-only"> 문의 살펴보기</span>
                </button>
              </th>
              <td><strong>{item.expected}</strong></td>
              {item.predictions.map((label, i) => (
                <td key={candidates[i]}>
                  {label === item.expected ? label :
                    <span className={styles.error}>{label}<span aria-hidden="true"> ×</span><span className="sr-only"> 오답</span></span>}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row" colSpan={2}>정답률</th>
            {candidates.map((name, i) =>
              <td key={name}>{cases.filter(item => item.predictions[i] === item.expected).length / cases.length * 100}%</td>
            )}
          </tr>
          <tr>
            <th scope="row" colSpan={2}>오안내</th>
            {candidates.map((name, i) => <td key={name}>
              {cases.filter(item => item.predictions[i] === "안내" && item.expected === "검토").length}개
            </td>)}
          </tr>
          <tr>
            <th scope="row" colSpan={2}>담당자 검토</th>
            {candidates.map((name, i) => <td key={name}>
              {cases.filter(item => item.predictions[i] === "검토").length}개
            </td>)}
          </tr>
        </tfoot>
      </table>
      <div className={styles.explain} role="status" aria-atomic="true">
        <p><span className="sr-only">{selected.id} 문의. </span>{selected.context}<strong>{selected.clue}</strong></p>
        <p>{selected.why}</p>
      </div>
    </div>
  );
}

const photos = [
  { name: "A", cost: 12000, accepted: 4 },
  { name: "B", cost: 18000, accepted: 9 },
];

function Photos() {
  const [all, setAll] = useState(false);
  return (
    <div>
      <p className={styles.hint}>상품 10개에 배경 시안을 한 장씩 만들었어요. 로고가 달라진 시안은 뺐어요. 총비용에는 호출료와 검수·수정 비용을 포함했어요.</p>
      {photos.map(({ name, cost, accepted }) => (
        <div className={styles.photo} key={name}>
          <div>
            <strong>도구 {name} · {accepted}장 채택</strong>
            <span>총 {cost.toLocaleString("ko-KR")}원 ÷ {accepted}장 = 장당 {(cost / accepted).toLocaleString("ko-KR")}원</span>
          </div>
          <div className={styles.strip} aria-hidden="true">
            {Array.from({length: 10}, (_, n) => <span key={n} data-accepted={n < accepted}>{n < accepted ? "✓" : "×"}</span>)}
          </div>
        </div>
      ))}
      <label className={styles.check}>
        <input type="checkbox" checked={all} onChange={e => setAll(e.target.checked)} />
        최소 8장 대신 상품 10개 모두 납품하기
      </label>
      <p role="status">{all ? "둘 다 부족해요. A는 6장, B는 1장을 다시 만드는 비용과 납기까지 확인하세요."
        : "8장 이상이면 B만 통과해요. 총비용이 더 들어도 채택한 한 장당 비용은 B가 1천 원 낮아요."}</p>
    </div>
  );
}

function Code() {
  const [boundary, setBoundary] = useState(false);
  const amounts = boundary ? [29999, 30000, 30001] : [29999, 30001];
  const label = (free: boolean) => free ? "무료" : "유료";
  return (
    <div>
      <p className={styles.hint}>3만 원 이상은 무료 배송이에요. 테스트를 만든 도구가 <code>&gt;=</code>를 <code>&gt;</code>로 바꾼 오류도 잡아낼까요?</p>
      <label className={styles.check}>
        <input type="checkbox" checked={boundary} onChange={e => setBoundary(e.target.checked)} />
        정확히 30,000원인 주문도 테스트하기
      </label>
      <table className={styles.matrix}>
        <caption className="sr-only">주문 금액별 정상 코드와 오류를 넣은 코드의 배송비 판정</caption>
        <thead><tr><th scope="col">주문액</th><th scope="col">정상 코드</th><th scope="col">오류 코드</th><th scope="col">오류 탐지</th></tr></thead>
        <tbody>
          {amounts.map(amount => {
            const expected = amount >= 30000;
            const actual = amount > 30000;
            return <tr key={amount}>
              <th scope="row">{amount.toLocaleString("ko-KR")}원</th>
              <td>{label(expected)}</td>
              <td className={expected !== actual ? styles.error : undefined}>{label(actual)}</td>
              <td>{expected !== actual ? "발견" : "놓침"}</td>
            </tr>;
          })}
        </tbody>
      </table>
      <p role="status">{boundary ? "3만 원에서만 두 결과가 달라져요. 정상 코드에서는 통과하고 오류 코드에서는 실패하는 테스트를 채택해요."
        : "두 주문은 잘못된 코드에서도 통과해요. 경계에 있는 금액을 추가해 보세요."}</p>
    </div>
  );
}

function Minutes() {
  const [date, setDate] = useState(false);
  return (
    <div>
      <p className={styles.hint}>회의에서 정한 내용만 남겨야 해요. 원문에 날짜가 있는지에 따라 어떤 초안이 맞는지 확인해 보세요.</p>
      <label className={styles.check}>
        <input type="checkbox" checked={date} onChange={e => setDate(e.target.checked)} />
        회의에서 금요일까지로 합의하기
      </label>
      <p>원문 · “지수가 {date && <strong>금요일까지 </strong>}시안을 다시 만들기로 했어요.”</p>
      <table className={styles.matrix}>
        <caption className="sr-only">두 회의록 초안의 담당자와 기한을 원문과 비교해요.</caption>
        <thead><tr><th scope="col">초안</th><th scope="col">담당자</th><th scope="col">기한</th><th scope="col">판정</th></tr></thead>
        <tbody>
          <tr><th scope="row">A</th><td>지수</td><td>금요일</td><td>{date ? "일치" : "근거 없음"}</td></tr>
          <tr><th scope="row">B</th><td>지수</td><td>미정</td><td>{date ? "누락" : "일치"}</td></tr>
        </tbody>
      </table>
      <p role="status">{date ? "기한이 정해졌으니 A가 맞아요. B에서는 기한이 빠졌어요." :
        "B가 맞아요. A처럼 기한을 임의로 정하면 잘못된 알림이 가요. 발송 전에 주관자가 확인해요."}</p>
    </div>
  );
}

const tasks = [
  { label: "고객 문의", Example: Support },
  { label: "상품 시안", Example: Photos },
  { label: "테스트 코드", Example: Code },
  { label: "회의록", Example: Minutes },
];

export default function Models() {
  const [task, setTask] = useState(0);
  const { Example } = tasks[task];
  return (
    <div className={styles.comparison}>
      <div className="fchips" role="group" aria-label="비교할 업무">
        {tasks.map(({label}, i) => <button type="button" key={label} aria-pressed={task === i}
          onClick={() => setTask(i)}>{label}</button>)}
      </div>
      <Example />
    </div>
  );
}
