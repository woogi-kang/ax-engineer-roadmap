"use client";

import { useRef, useState, type ReactNode } from "react";
import { ChevronRight } from "lucide-react";
import { days, prompts, staff, teams, type Interview } from "./week";
import styles from "./week.module.css";

function Options({ label, options, value, onSelect }: {
  label: string;
  options: { title: string; detail?: string }[];
  value: number;
  onSelect: (i: number) => void;
}) {
  return (
    <div className="rows" role="radiogroup" aria-label={label}>
      {options.map(({ title, detail }, i) => (
        <label className={`row ${styles.option}`} key={title}>
          <input type="radio" name="choice" checked={i === value} onChange={() => onSelect(i)} />
          <span className="tx"><strong>{title}</strong>{detail && <span>{detail}</span>}</span>
        </label>
      ))}
    </div>
  );
}

function Interviews({ records, read, onRead }: {
  records: Interview[];
  read: string[];
  onRead: (who: string) => void;
}) {
  return (
    <div className="rows">
      {records.map(({ who, question, answer }) => (
        <details className={styles.interview} key={who} onToggle={event => {
          if (event.currentTarget.open) onRead(who);
        }}>
          <summary className="row">
            <span className="tx"><strong>{who}</strong><span>{question}</span></span>
            {read.includes(who) && <span className="badge ok">확인</span>}
            <ChevronRight className="go" aria-hidden />
          </summary>
          <p>{answer}</p>
        </details>
      ))}
    </div>
  );
}

function download(markdown: string) {
  const url = URL.createObjectURL(new Blob([markdown], { type: "text/markdown;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "ax-first-week.md";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export default function Workshop({ headings }: { headings: ReactNode[] }) {
  const [day, setDay] = useState(0);
  const [first, setFirst] = useState(-1);
  const [read, setRead] = useState<string[]>([]);
  const [project, setProject] = useState(-1);
  const [approach, setApproach] = useState(-1);
  const [drafts, setDrafts] = useState<Record<string, string[]>>({});
  const heading = useRef<HTMLDivElement>(null);
  const team = teams[project];
  const choice = team?.choices[approach];
  const draftKey = `${project}-${approach}`;
  const answers = drafts[draftKey] ?? prompts.map(() => "");
  const interviews = [...teams.map(t => t.interview), ...staff];
  if (first >= 0) interviews.unshift(...interviews.splice(first, 1));

  function go(next: number) {
    setDay(next);
    requestAnimationFrame(() => {
      heading.current?.focus({ preventScroll: true });
      heading.current?.scrollIntoView({ block: "start" });
    });
  }

  const canContinue = [
    first >= 0,
    read.length === interviews.length,
    !!team,
    !!choice && !choice.blocked,
    answers.every(answer => answer.trim().length > 0),
  ][day];

  function submit() {
    if (!canContinue) return;
    if (day < days.length - 1) return go(day + 1);
    download([
      `# 첫 실험 제안서 | ${team.name}`,
      "AX 엔지니어의 첫 출근 · 가상 생활용품 회사 실습",
      `- 첫 면담 팀: ${teams[first].name}\n- 처음 계획: ${team.plan}\n- 변경 사항: ${team.update}\n- 최종 제안: ${choice.title}`,
      ...prompts.map((prompt, i) => `## ${prompt}\n\n${answers[i].trim()}`),
      "## 면담 기록",
      ...interviews.map(({ who, answer }) => `**${who}**\n\n${answer}`),
    ].join("\n\n") + "\n");
  }

  return (
    <section className={styles.workshop} aria-label="입사 첫 주 실습">
      <div ref={heading} tabIndex={-1} className={styles.heading}>
        <p className="eyebrow">{days[day].day} · {day + 1} / {days.length}</p>
        {headings[day]}
      </div>

      {day === 0 && (
        <Options label="첫 면담 팀" options={teams.map(t => ({ title: t.name, detail: t.request }))}
          value={first} onSelect={setFirst} />
      )}

      {day === 1 && (
        <>
          <p className={styles.note}>질문을 펼쳐서 여섯 명의 답을 모두 확인해요. 첫 면담 팀과 실제로 실험할 팀은 달라도 돼요.</p>
          <Interviews records={interviews} read={read}
            onRead={who => setRead(prev => prev.includes(who) ? prev : [...prev, who])} />
          <p className={styles.hint} role="status">면담 {read.length} / {interviews.length} 완료</p>
        </>
      )}

      {day === 2 && (
        <>
          <p className={styles.note}>첫 면담은 {teams[first].name}과 했어요. 지금 걸리는 시간과 실험 후 줄어들 시간을 구분해 보세요.</p>
          <Options label="실험할 팀과 과제" options={teams.map(t => ({ title: t.name + " · " + t.plan, detail: t.baseline }))}
            value={project} onSelect={i => {
              if (project !== i) setApproach(-1);
              setProject(i);
            }} />
        </>
      )}

      {day === 3 && (
        <>
          <p className={`callout ${styles.note}`}><strong>{team.name}의 새 소식</strong><br />{team.update}</p>
          <Options label="수정한 실험 방법" options={team.choices} value={approach} onSelect={setApproach} />
          <p role="status" className={styles.feedback}>
            {choice?.blocked && <strong>이 방법은 보류해요. </strong>}{choice?.feedback}
          </p>
        </>
      )}

      {day === 4 && (
        <>
          <p className={`callout ${styles.note}`}><strong>{team.name}</strong><br />{team.update}<br />{choice.title}</p>
          {prompts.map((prompt, i) => (
            <label className={styles.field} key={prompt}>
              {prompt}
              <textarea required rows={3} value={answers[i]}
                onChange={event => {
                  const next = [...answers];
                  next[i] = event.target.value;
                  setDrafts({ ...drafts, [draftKey]: next });
                }} />
            </label>
          ))}
          <p className={styles.hint}>{team.metric}</p>
          <p className={styles.hint}>세 칸을 채우면 제안서와 면담 기록을 함께 내려받을 수 있어요. 입력한 글은 이 화면을 떠나면 사라져요.</p>
        </>
      )}

      <div className={`acts ${styles.actions}`}>
        {day > 0 && <button type="button" className="btn" onClick={() => go(day - 1)}>이전</button>}
        <button type="button" className="btn pri" disabled={!canContinue} onClick={submit}>{days[day].next}</button>
      </div>
      {day >= 2 && (
        <details className={`more ${styles.notes}`}>
          <summary><ChevronRight aria-hidden />면담 기록 다시 보기</summary>
          <div>{interviews.map(({ who, answer }) => <p key={who}><strong>{who}</strong> · {answer}</p>)}</div>
        </details>
      )}
    </section>
  );
}
