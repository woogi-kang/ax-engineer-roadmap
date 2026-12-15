"use client";

import { useState } from "react";
import policies from "../../public/ax/intranet/policies.json";
import s from "./Knowledge.module.css";

const questions = ["출장 식비 한도", "정산 예외 처리", "택시비 마감일"];
const days = ["2026-05-31", "2026-07-01", "2027-01-01"];
const stages = ["전체", "열람 가능", "질문 일치", "기간 적용"];
type Policy = (typeof policies)[number];

function narrow(question: string, role: string, day: string) {
  const visible = policies.filter(doc => doc.readers.includes(role));
  const relevant = visible.filter(doc => doc.question === question);
  const latest = relevant.map(doc => doc.effective).filter(date => date <= day).sort().at(-1);
  const current = relevant.filter(doc => doc.effective === latest && day <= doc.through);
  return [policies, visible, relevant, current];
}

// 한 선은 규정 한 건이에요. 각 열에서 남은 문서만 가운데로 모아요.
function Flow({ rows }: { rows: Policy[][] }) {
  const y = (list: Policy[], doc: Policy) => 50 + (list.indexOf(doc) - (list.length - 1) / 2) * 14;
  return (
    <svg className={s.flow} viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true">
      {rows.map((list, i) => {
        const x = 50 + i * 100;
        const next = rows[i + 1];
        return list.map(doc => {
          const from = y(list, doc);
          const kept = next?.includes(doc);
          const path = kept
            ? `M${x} ${from} C${x + 48} ${from},${x + 52} ${y(next, doc)},${x + 100} ${y(next, doc)}`
            : `M${x} ${from} h40`;
          return (
            <g key={i + doc.id}>
              {next && <path className={kept ? s.kept : s.stopped} d={path} />}
              <path className={s.dot} d={`M${x} ${from} h0.01`} />
            </g>
          );
        });
      })}
    </svg>
  );
}

export default function Knowledge() {
  const [question, setQuestion] = useState(questions[0]);
  const [day, setDay] = useState(days[1]);
  const [finance, setFinance] = useState(false);
  const byRole = question === questions[1];
  const role = byRole && finance ? "finance" : "staff";
  const date = byRole ? days[1] : day;
  const rows = narrow(question, role, date);
  const [, , candidates, result] = rows;
  const match = result.length === 1 ? result[0] : null;
  const reason = !candidates.length ? "열람 범위 안에 일치하는 문서가 없어요."
    : !result.length ? "이 날짜에 적용할 규정이 없어요."
    : "같은 시행일에 마감일이 두 가지예요. 담당자 확인이 필요해요.";

  return (
    <div className={s.lab}>
      <div className={s.options} role="group" aria-label="검색할 질문">
        {questions.map(q => (
          <button key={q} type="button" aria-pressed={q === question} onClick={() => setQuestion(q)}>{q}</button>
        ))}
      </div>
      <div className={s.setting}>
        <span>{byRole ? "2026.07.01" : "일반 직원"}</span>
        {byRole ? (
          <div role="group" aria-label="열람 역할">
            <button type="button" aria-pressed={!finance} onClick={() => setFinance(false)}>일반 직원</button>
            <button type="button" aria-pressed={finance} onClick={() => setFinance(true)}>재무팀</button>
          </div>
        ) : (
          <div role="group" aria-label="적용 기준일">
            {days.map(d => (
              <button key={d} type="button" aria-pressed={day === d} onClick={() => setDay(d)}>{d.replaceAll("-", ".")}</button>
            ))}
          </div>
        )}
      </div>
      <div role="status" aria-atomic="true">
        <div className={s.stages}>
          {stages.map((label, i) => <div key={label}>{label}<b>{rows[i].length}건</b></div>)}
        </div>
        <Flow key={question + date + role} rows={rows}/>
        {candidates.length > 0 && (
          <div className={s.candidates}>
            {candidates.map(doc => (
              <span key={doc.id} className={result.includes(doc) ? s.active : undefined}>
                {doc.id} {doc.effective > date ? "시행 전" : doc.through < date ? "만료" : result.length > 1 ? "충돌" : "적용"}
              </span>
            ))}
          </div>
        )}
        <div className={s.answer}>
          <strong>{match ? match.text : "답변 보류"}</strong>
          <span>{match ? `근거 ${match.id} · ${match.effective} 시행` : reason}</span>
        </div>
      </div>
    </div>
  );
}
