"use client";

import { useState } from "react";
import policies from "../public/ax/intranet/policies.json";
import styles from "./AxIntranetLab.module.css";

// 아래 질문은 모든 실습 참여자에게 공개하는 테스트 입력입니다.
const questions = ["출장 식비 한도", "정산 예외 처리", "숙박비 한도", "택시비 마감일", "식대 얼마예요?"];
const days = ["2026-05-31", "2026-06-01", "2026-07-01", "2027-01-01"];

function retrieve(role: string, question: string, day: string) {
  // intranet.py와 같은 순서로 권한, 시행일, 만료일, 근거의 유일성을 확인해요.
  const visible = policies.filter((doc) => doc.readers.includes(role));
  const candidates = visible.filter((doc) => doc.question === question && doc.effective <= day);
  const latest = candidates.map((doc) => doc.effective).sort().at(-1);
  const matches = candidates.filter((doc) => doc.effective === latest && day <= doc.through);
  return matches.length === 1 ? matches[0] : null;
}

export default function AxIntranetLab() {
  const [question, setQuestion] = useState(questions[0]);
  const [role, setRole] = useState("staff");
  const [day, setDay] = useState("2026-07-01");
  const evidence = retrieve(role, question, day);

  return (
    <div className={styles.lab}>
      <h3>같은 질문에 답이 달라질까요?</h3>
      <p>출장 식비는 5월 31일과 6월 1일을, 정산 예외 처리는 직원과 재무팀을 비교해 보세요.</p>
      <div className={styles.fields}>
        <label>
          질문
          <select value={question} onChange={(event) => setQuestion(event.target.value)}>
            {questions.map((q) => <option key={q}>{q}</option>)}
          </select>
        </label>
        <label>
          역할
          <select value={role} onChange={(event) => setRole(event.target.value)}>
            <option value="staff">직원</option>
            <option value="finance">재무팀</option>
          </select>
        </label>
        <label>
          적용 기준일
          <select value={day} onChange={(event) => setDay(event.target.value)}>
            {days.map((date) => <option key={date}>{date}</option>)}
          </select>
        </label>
      </div>
      <div className={styles.result} role="status" aria-atomic="true">
        {evidence ? (
          <>
            <strong>{evidence.text}</strong>
            <span>근거 {evidence.id} · {evidence.effective} 시행</span>
          </>
        ) : (
          <>
            <strong>답변 보류 · 담당자에게 문의하세요.</strong>
            <span>이 조건에서는 근거를 한 건으로 확정할 수 없어요.</span>
          </>
        )}
      </div>
      <small>모두에게 공개된 가상 자료로 연습해요. 역할 선택은 실제 접근 권한을 제한하지 않아요.</small>
    </div>
  );
}
