"use client";

import { useState } from "react";
import policies from "../public/ax/intranet/policies.json";
import { Field, labStyles as styles } from "./ax/controls";

// 아래 질문은 모든 실습 참여자에게 공개하는 테스트 입력이에요.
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
      <div className={styles.form}>
        <Field label="질문" value={question} options={questions.map((q) => [q, q] as const)} onChange={setQuestion} wide />
        <Field label="묻는 사람" value={role} options={[["staff", "직원"], ["finance", "재무팀"]]} onChange={setRole} wide />
        <Field label="출장일" value={day} options={days.map((d) => [d, d] as const)} onChange={setDay} wide />
      </div>
      <div className={styles.card} data-tone={evidence ? "ok" : "bad"} role="status" aria-atomic="true">
        {evidence ? (
          <>
            <div className={styles.top}><strong>{evidence.text}</strong></div>
            <p>근거 {evidence.id}, {evidence.effective} 시행</p>
          </>
        ) : (
          <>
            <div className={styles.top}><strong>답변 보류</strong><span>담당자에게 문의하세요</span></div>
            <p>이 조건에서는 근거를 한 건으로 확정할 수 없어요.</p>
          </>
        )}
      </div>
      <p className={styles.note}>모두에게 공개된 가상 자료로 연습해요. 역할 선택은 실제 접근 권한을 제한하지 않아요.</p>
    </div>
  );
}
