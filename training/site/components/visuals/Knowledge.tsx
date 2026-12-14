"use client";

import { useState } from "react";
import policies from "../../public/ax/intranet/policies.json";
import s from "./Knowledge.module.css";

const questions = ["출장 식비 한도", "정산 예외 처리", "택시비 마감일", "숙박비 한도"];
const terms = ["기본 검색어", "출장 밥값", "출장 밥값 + 사전"];
const days = ["2026-05-31", "2026-06-01", "2026-07-01", "2027-01-01"];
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
  const [day, setDay] = useState("2026-07-01");
  const [term, setTerm] = useState(terms[0]);
  const [finance, setFinance] = useState(false);
  const role = finance ? "finance" : "staff";
  const meal = question === questions[0];
  // 이 예시 사전은 '출장 밥값' 한 표현만 표준 질문으로 바꿔요.
  const query = meal && term === terms[1] ? term : question;
  const rows = narrow(query, role, day);
  const [, , candidates, result] = rows;
  const match = result.length === 1 ? result[0] : null;
  const reason = query !== question ? "‘출장 밥값’과 일치하는 질문이 없어요. 사전을 적용해 보세요."
    : !candidates.length ? "열람 범위 안에 일치하는 문서가 없어요."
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
        <div role="group" aria-label="열람 역할">
          <button type="button" aria-pressed={!finance} onClick={() => setFinance(false)}>일반 직원</button>
          <button type="button" aria-pressed={finance} onClick={() => setFinance(true)}>재무팀</button>
        </div>
        <div role="group" aria-label="적용 기준일">
          {days.map(d => (
            <button key={d} type="button" aria-pressed={day === d} onClick={() => setDay(d)}>{d.replaceAll("-", ".")}</button>
          ))}
        </div>
      </div>
      {meal && (
        <div className={s.terms} role="group" aria-label="식비 검색어">
          {terms.map(t => (
            <button key={t} type="button" aria-pressed={term === t} onClick={() => setTerm(t)}>{t}</button>
          ))}
        </div>
      )}
      <div role="status" aria-atomic="true">
        <div className={s.stages}>
          {stages.map((label, i) => <div key={label}>{label}<b>{rows[i].length}건</b></div>)}
        </div>
        <Flow key={query + day + role} rows={rows}/>
        {candidates.length > 0 && (
          <div className={s.candidates}>
            {candidates.map(doc => (
              <span key={doc.id} className={result.includes(doc) ? s.active : undefined}>
                {doc.id} {doc.effective > day ? "시행 전" : doc.through < day ? "만료" : !result.includes(doc) ? "구판" : result.length > 1 ? "충돌" : "적용"}
              </span>
            ))}
          </div>
        )}
        <div className={s.answer}>
          <strong>{match ? match.text : "답변 보류"}</strong>
          {meal && term === terms[2] && <span>검색어 변환 · 출장 밥값 → 출장 식비 한도</span>}
          <span>{match ? `근거 ${match.id} · ${match.effective} 시행` : reason}</span>
        </div>
      </div>
    </div>
  );
}
