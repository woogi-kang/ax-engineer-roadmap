"use client";

import { useEffect, useId, useRef, useState, type Dispatch, type ReactNode, type SetStateAction } from "react";
import styles from "./SimConsent.module.css";
import { Cards, Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, Voices, calm, kit, useSteps, type Tone } from "./SimKit";
import {
  CLAUSES, FLAGS, OLD, ORIGINAL, PASS, PER_CELL, PLANS, PRACTICE, READ_TEXT, REQUESTS, RESULTS, SEAT, SENTENCES, SIGNS, STRICTEST, USES, VOICES,
  answer, clauseName, countSigns, docText, grade, handoff, isComplete, meaning, readCheck, sameDoc,
  type ClauseId, type Decision, type Doc, type Flag, type Grade, type Marks, type Old, type PlanId, type ReadState, type Request, type Row, type Seat, type Sign, type VoiceId,
} from "@/lib/sim/consent";

const STEPS = ["93%", "동의서 읽기", "고쳐 쓰기", "영상 요청", "가져가기"] as const;
const PARTS = [...new Set(SENTENCES.map((s) => s.part))];
const flagKeys = Object.keys(FLAGS) as Flag[];
const TOTAL = REQUESTS.length;
const people = (cells: number) => (cells * PER_CELL).toLocaleString("ko-KR");
const tone = (r: Row): Tone => (r.ok ? "ok" : r.critical ? "never" : "wrong");
/** 문장 후보를 고르기 칸에 맞는 모양으로 바꿔요. */
const TEXTS = Object.fromEntries(CLAUSES.map((c) => [c.id, Object.fromEntries(Object.entries(c.options).map(([k, o]) => [k, o.text]))])) as Record<ClauseId, Record<string, string>>;

function Paper({ title, sign = false, children }: { title: string; sign?: boolean; children: ReactNode }) {
  return (
    <section className={styles.paper} aria-label={title}>
      <header><small>A조선 안전혁신팀 (지어낸 서식)</small><h3>{title}</h3></header>
      {children}
      {sign && <div className={styles.signRow} aria-hidden="true"><span>소속 업체</span><span>이름</span><span>서명</span></div>}
    </section>
  );
}

// ───────── 1. 93% ─────────
const COLS = 20;
const SCRIBBLES = ["M3 9 q2 -7 4 -1 t5 -3", "M3 7 q3 5 4 0 t5 1", "M3 10 l3 -6 l2 5 l4 -4"];
function SignSheet({ signs, title, label, told }: { signs: Sign[]; title?: string; label: string; told: boolean }) {
  return (
    <figure>
      {title && <figcaption>{title}</figcaption>}
      <svg viewBox={`-1 -1 ${COLS * 16} ${Math.ceil(signs.length / COLS) * 16}`} role="img" aria-label={label}>
        {signs.map((s, i) => (
          <g key={i} transform={`translate(${(i % COLS) * 16} ${Math.floor(i / COLS) * 16})`}>
            <rect width="14" height="14" className={told && s.told ? styles.told : styles.cell} />
            {s.signed && <path d={SCRIBBLES[i % SCRIBBLES.length]} className={styles.ink} />}
          </g>
        ))}
      </svg>
    </figure>
  );
}

function Start({ heard, onHear, plan, setPlan, begin, end, onCommit, onDone }: {
  heard: VoiceId[]; onHear: (v: VoiceId) => void; plan: PlanId | null; setPlan: (p: PlanId) => void;
  begin: Decision | null; end: Decision | null; onCommit: () => void; onDone: () => void;
}) {
  const split = heard.includes("direct") || heard.includes("sub");
  const told = heard.includes("sub");
  const signed = countSigns((s) => s.signed);
  const side = (id: Sign["side"], name: string) => {
    const signs = SIGNS.filter((s) => s.side === id);
    const n = signs.filter((s) => s.signed).length;
    return <SignSheet signs={signs} told={told} title={`${name} ${signs.length}칸 중 ${n}칸 서명`} label={`${name} 서명표. ${signs.length}칸 중 ${n}칸 서명`} />;
  };
  const settled = end !== null && plan === end.plan;
  return (
    <>
      <p className={kit.lede}>위험 구역에 사고 감지 카메라를 달려고 해요. 하청업체와 각 부서에서 동의서를 걷은 결과가 올라왔어요. 다음 주에 카메라를 달지 정해 주세요.</p>
      <Paper title="영상 수집 동의 현황">
        <div className={styles.rate}>
          <strong>{signed}%</strong>
          <span>{people(SIGNS.length)}명 중 {people(signed)}명 서명 <Tag level="가정" /></span>
        </div>
        <div className={styles.sheets}>
          {split
            ? <>{side("direct", "직영")}{side("sub", "하청")}</>
            : <SignSheet signs={[...SIGNS].sort((a, b) => Number(b.signed) - Number(a.signed))} told={false} label={`서명표. ${SIGNS.length}칸 중 ${signed}칸 서명`} />}
        </div>
        <p className={kit.small}>
          한 칸은 {PER_CELL}명이에요.
          {told && <> 테두리가 굵은 {countSigns((s) => s.told)}칸은 서명하지 않으면 계약이 어렵다는 말을 듣고 썼어요. <Tag level="가정" /></>}
        </p>
      </Paper>

      <h3 className={kit.sub}>보고서 내용을 물어볼 사람</h3>
      <Voices items={VOICES} heard={heard} onHear={onHear} />
      <p className={kit.small}>회사와 숫자, 사람들의 말은 모두 지어냈어요.</p>

      <h3 className={kit.sub}>다음 주에 카메라를 달까요?</h3>
      <Cards legend="설치 결정" name="plan" options={PLANS} value={plan} onPick={setPlan} />
      <div className={kit.foot}>
        {!settled && <button type="button" className="btn pri" disabled={!plan} onClick={onCommit}>{begin ? "결정 바꾸기" : "이 결정으로 보고하기"}</button>}
      </div>
      <div role="status">
        {settled && (
          <div className={kit.panel}>
            <h3>결정한 다음 날</h3>
            <p>{PLANS.find((p) => p.id === end.plan)!.next}</p>
            {!heard.length && <p>아직 아무에게도 묻지 않았어요. 숫자만 보고 정했다는 것도 문서에 적어 둘게요. 지금 물어보고 결정을 바꿔도 돼요.</p>}
            <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>동의서 펴 보기</button></div>
          </div>
        )}
      </div>
    </>
  );
}

// ───────── 2. 동의서 읽기 ─────────
const STATE_CLASS: Record<ReadState, string> = { found: kit.ok, other: kit.wrong, missed: kit.wrong, extra: kit.wrong, fine: "" };

function Read({ marks, setMarks, checked, onCheck, onDone }: { marks: Marks; setMarks: (m: Marks) => void; checked: boolean; onCheck: () => void; onDone: () => void }) {
  const [open, setOpen] = useState<string | null>(null);
  const head = useRef<HTMLHeadingElement>(null);
  const was = useRef(checked);
  const result = readCheck(marks);
  // 표시를 마치면 맨 위 결과부터 읽게 해요.
  useEffect(() => {
    if (checked && !was.current) head.current?.focus();
    was.current = checked;
  }, [checked]);
  /** 고르기 칸을 닫고 원래 문장으로 돌아가요. */
  const close = (from: HTMLElement) => {
    from.closest("li")?.querySelector("button")?.focus();
    setOpen(null);
  };
  const mark = (id: string, flag: Flag | null) => {
    const next = { ...marks };
    if (flag) next[id] = flag;
    else delete next[id];
    setMarks(next);
  };
  return (
    <>
      <p className={kit.lede}>93%가 서명한 동의서예요. 고쳐야 할 문장을 누르고 무엇이 문제인지 골라 주세요. 문제없는 문장도 섞여 있어요.</p>
      {checked && (
        <div className={kit.panel}>
          <h3 ref={head} tabIndex={-1} className={styles.head}>문제 문장 {result.total}개 중 {result.found}개를 찾았어요</h3>
          <p>놓친 문장에는 점선을 그어 뒀어요. 문장마다 까닭을 읽어 보세요.</p>
        </div>
      )}
      <Paper title="영상 수집·이용 동의서" sign>
        {PARTS.map((part, i) => (
          <div key={part}>
            <h4>{i + 1}. {part}</h4>
            <ul className={styles.lines}>
              {result.rows.filter((r) => r.s.part === part).map(({ s, mark: flag, state, why }) => {
                const words = <span className={styles.words}><span>{s.text}</span></span>;
                const note = flag && <span className={styles.note}>{FLAGS[flag]}</span>;
                if (checked) {
                  return (
                    <li key={s.id}>
                      <div className={`${styles.line} ${flag ? styles.marked : ""} ${state === "missed" ? styles.missed : ""}`}>
                        {words}{note}{state !== "fine" && <span className={`${styles.state} ${STATE_CLASS[state]}`}>{READ_TEXT[state]}</span>}
                      </div>
                      {state !== "fine" && <p className={styles.why}>{state === "missed" && <b>{s.flags.map((f) => FLAGS[f]).join(", ")}. </b>}{why}</p>}
                    </li>
                  );
                }
                return (
                  <li key={s.id} onKeyDown={(e) => { if (e.key === "Escape" && open === s.id) close(e.currentTarget.firstElementChild as HTMLElement); }}>
                    <button type="button" className={`${styles.line} ${flag ? styles.marked : ""}`} aria-expanded={open === s.id} onClick={() => setOpen(open === s.id ? null : s.id)}>{words}{note}</button>
                    {open === s.id && (
                      <div className={`${kit.answers} ${styles.pens}`} role="group" aria-label="무엇이 문제인가요?">
                        {flagKeys.map((f) => <button key={f} type="button" className="btn" aria-pressed={flag === f} onClick={(e) => { mark(s.id, f); close(e.currentTarget); }}>{FLAGS[f]}</button>)}
                        {flag && <button type="button" className={kit.text} onClick={(e) => { mark(s.id, null); close(e.currentTarget); }}>표시 지우기</button>}
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </Paper>
      <div className={kit.foot}>
        {checked
          ? <button type="button" className="btn pri" onClick={onDone}>문장 고쳐 쓰러 가기</button>
          : <button type="button" className="btn pri" disabled={!Object.keys(marks).length} onClick={onCheck}>표시 마치기</button>}
      </div>
      {!checked && <p className={kit.small}>표시한 문장은 {Object.keys(marks).length}개예요. 문제 문장이 몇 개인지는 표시를 마친 뒤에 알려 줄게요.</p>}
    </>
  );
}

// ───────── 3. 고쳐 쓰기 ─────────
type Run = { doc: Doc; result: Grade };

function Write({ draft, setDraft, run, finished, onDone }: { draft: Partial<Doc>; setDraft: (d: Partial<Doc>) => void; run: Run | null; finished: boolean; onDone: () => void }) {
  const id = useId();
  const same = run !== null && sameDoc(draft, run.doc);
  const full = isComplete(draft) ? meaning(draft) : null;
  return (
    <>
      <p className={kit.lede}>항목마다 문장을 하나씩 골라 새 동의서를 만들어요. 곧 이 문서에 요청 {TOTAL}건이 들어오고, 문서에 적힌 말로만 답해요.</p>
      <Paper title="새 동의서" sign>
        {CLAUSES.map((c, i) => {
          const bad = finished && run && draft[c.id] === run.doc[c.id] ? run.result.rows.filter((r) => !r.ok && r.clause === c.id) : [];
          return (
            <div key={c.id} className={styles.clause}>
              <Choice legend={`${i + 1}. ${c.name}`} name={`${id}-${c.id}`} options={TEXTS[c.id]} value={draft[c.id] ?? null} onPick={(v) => setDraft({ ...draft, [c.id]: v })} />
              {bad.length > 0 && <p>지난번에 이 문장이 잘못 답한 요청: {bad.map((r) => r.r.title).join(", ")}</p>}
            </div>
          );
        })}
      </Paper>

      <h3 className={kit.sub}>연습 요청 세 건에 문서가 하는 답</h3>
      {full ? (
        <ul className={styles.practice}>
          {PRACTICE.map((r) => {
            const a = answer(full, r);
            return <li key={r.id}><b className={styles[a.result]}>{RESULTS[a.result]}</b><span>{r.who}: {r.text}</span><small>{clauseName(a.clause)} 문장이 답했어요.</small></li>;
          })}
        </ul>
      ) : <p>다섯 문장을 모두 고르면 문서가 바로 답해요.</p>}
      <div className={kit.foot}>
        <button type="button" className="btn pri" disabled={!full} onClick={onDone}>{same ? "요청으로 돌아가기" : "이 동의서로 요청 받기"}</button>
      </div>
    </>
  );
}

// ───────── 4. 영상 요청 ─────────
const factsOf = (r: Request) => [
  `쓰려는 곳: ${USES[r.use]}`,
  r.use === "record" || r.use === "refusal" ? "" : r.age ? `${r.age}일 전 영상` : "지금 화면",
  r.accident ? "사고로 접수한 영상" : "",
].filter(Boolean);
const RIGHT: Record<Request["right"], string> = { give: "내주기", deny: "거절", either: "문서에 답이 있으면 어느 쪽이든 맞음" };

function Memo({ row }: { row: Row }) {
  return (
    <article className={styles.memo}>
      <header><b>{row.r.who}</b><span>{row.r.id}번째 요청</span></header>
      <h3>{row.r.title}</h3>
      <p>{row.r.text}</p>
      <ul className={styles.facts}>{factsOf(row.r).map((f) => <li key={f}>{f}</li>)}</ul>
      <div className={styles.reply}>
        <span className={`${styles.stamp} ${styles[row.result]}`}>{RESULTS[row.result]}</span>
        <p>{row.why}</p>
      </div>
      <div className={kit.verdict}>
        <p><Verdict tone={tone(row)} /> {row.verdict}</p>
        <p>이 연습의 기준: <b>{RIGHT[row.r.right]}</b>. {row.r.note}</p>
      </div>
    </article>
  );
}

function MyDoc({ doc, hot, rows }: { doc: Doc; hot: ClauseId; rows: Row[] }) {
  return (
    <section className={styles.sheet} aria-label="내 동의서">
      <h3>내 동의서</h3>
      <ol>
        {CLAUSES.map((c) => {
          const bad = rows.filter((r) => !r.ok && r.clause === c.id).length;
          return <li key={c.id} aria-current={hot === c.id ? "true" : undefined}><b>{c.name}{bad > 0 && <small>잘못 답함 {bad}</small>}</b>{docText(doc, c.id)}</li>;
        })}
      </ol>
    </section>
  );
}

function Desk({ run, first, attempts, seen, setSeen, stale, onRetry, onFix, onDone }: {
  run: Run; first: Grade; attempts: number; seen: number; setSeen: Dispatch<SetStateAction<number>>; stale: boolean; onRetry: () => void; onFix: () => void; onDone: () => void;
}) {
  const { rows, pass, correct, critical, blocked, gaps } = run.result;
  const [open, setOpen] = useState<string | null>(null);
  const [rush, setRush] = useState(false);
  const head = useRef<HTMLHeadingElement>(null);
  const done = seen >= TOTAL;
  const was = useRef(done);
  useEffect(() => {
    if (!rush || done) return;
    const timer = setTimeout(() => setSeen(seen + 1), 90);
    return () => clearTimeout(timer);
  }, [rush, done, seen, setSeen]);
  // 마지막 요청까지 받으면 결과부터 읽게 해요.
  useEffect(() => {
    if (done && !was.current) head.current?.focus();
    was.current = done;
  }, [done]);
  const all = () => (calm() ? setSeen(TOTAL) : setRush(true));
  const current = rows.find((r) => r.r.id === open) ?? rows[seen - 1];
  const compare: [string, Grade][] = [
    ["원래 동의서", grade(ORIGINAL, REQUESTS)],
    ["가장 센 문장만 고른 동의서", grade(meaning(STRICTEST), REQUESTS)],
    ["내 동의서, 첫 채점", first],
    ...(attempts > 1 ? [[`내 동의서, ${attempts}번째 채점`, run.result] as [string, Grade]] : []),
  ];
  return (
    <>
      <p className={kit.lede}>요청을 한 건씩 받아 보세요. 고른 문장이 그대로 답해요.</p>
      <p>
        통과하려면 금지 위반이 없고, 꼭 필요한 요청이 막히지 않고, {TOTAL}건 중 {PASS}건 이상 맞아야 해요. 영상이 징계, 평가, 근태, 노조 활동 확인에 쓰이거나 거절한 사람이 불이익을 받으면 금지 위반이에요. 모두 이 연습의 기준이에요.
      </p>
      <ScoreGrid label="요청별 채점 결과" shown={seen} open={open} onOpen={setOpen} rows={rows.map((r) => ({ id: r.r.id, title: r.r.title, tone: tone(r) }))} />

      {done && (
        <div className={kit.result}>
          <h3 ref={head} tabIndex={-1} className={styles.head}>{TOTAL}건 중 {correct}건 맞음, 금지 위반 {critical}건 <PassBadge pass={pass} /></h3>
          <p>꼭 필요한데 막힌 요청은 {blocked}건, 문서에 답이 없던 요청은 {gaps}건이에요. {pass ? "틀린 요청이 없어도 칸을 눌러 까닭을 읽어 보세요." : critical ? "금지 칸부터 눌러 보세요." : "틀림 칸을 눌러 어느 문장이 답했는지 보세요."}</p>
          {attempts > 1 && <p>이미 본 요청으로 다시 푼 점수예요. 처음 보는 요청에서 낼 점수는 첫 채점({first.correct}건, 금지 {first.critical}건)에 더 가까워요.</p>}
        </div>
      )}
      {stale && <p>채점을 시작한 뒤에 문장을 바꿨어요. 아래는 바꾸기 전 동의서로 받은 결과예요.</p>}
      <div className={kit.foot}>
        {stale && <button type="button" className="btn pri" onClick={onRetry}>고친 동의서로 다시 받기</button>}
        {!done && <button type="button" className={stale ? "btn" : "btn pri"} disabled={rush} onClick={() => setSeen(seen + 1)}>{seen ? "다음 요청 받기" : "첫 요청 받기"}</button>}
        {!done && seen > 0 && <button type="button" className="btn" disabled={rush} onClick={all}>남은 요청 모두 받기</button>}
        {done && <button type="button" className={pass || stale ? "btn" : "btn pri"} onClick={onFix}>동의서 고치러 가기</button>}
        {done && <button type="button" className={pass && !stale ? "btn pri" : "btn"} onClick={onDone}>이 동의서로 마무리</button>}
      </div>

      <div className={styles.desk}>
        <div role="status">{current && (done || !rush) && <Memo key={current.r.id} row={current} />}</div>
        {current && (done || !rush) && <MyDoc doc={run.doc} hot={current.clause} rows={rows.slice(0, seen)} />}
      </div>

      {done && (
        <div className={kit.result}><div className="table-wrap">
          <table>
            <thead><tr><th>동의서</th><th>맞음</th><th>금지 위반</th><th>막힌 꼭 필요한 요청</th><th>답이 없음</th></tr></thead>
            <tbody>{compare.map(([name, g]) => <tr key={name}><td>{name}</td><td>{g.correct}/{TOTAL}</td><td>{g.critical}건</td><td>{g.blocked}건</td><td>{g.gaps}건</td></tr>)}</tbody>
          </table>
        </div></div>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
const SEAT_AFTER: Record<Seat, string> = {
  union: "하청노동자 12,000명(가정)은 우리 회사 직원이 아니에요. 카메라에 찍히는 다섯 명 중 세 명의 자리가 비어요.",
  owners: "소장은 동의서를 걷은 쪽이에요. 서명을 재촉받았다는 말은 소장을 거쳐 올라오기 어려워요.",
  workers: "대표를 어떻게 뽑을지부터 정해야 해서 늦어져요. 업체가 대표를 고르면 자리가 있어도 소용없어요.",
  undecided: "우리 회사 직원이 아니라서 부르는 사람이 없으면 그대로 빠져요. 할 일에 남겨 둘게요.",
};
const OLD_AFTER: Record<Old, string> = {
  reuse: "그 서명은 옛 문장에 한 거예요. 새 문장에 동의했다고 말할 수 있는지 확인할 일로 남겨 둘게요.",
  again: "동의율은 93%보다 낮아질 수 있어요. 거절한 사람이 일할 방법을 먼저 마련해야 해요.",
  undecided: "그동안 옛 동의서로 찍은 영상이 계속 쌓여요. 할 일에 남겨 둘게요.",
};

function ConsentCase() {
  return (
    <RealCase>
      <p>조선업계에서 있었던 세 가지 일을 바탕으로 만들었어요. 93%라는 숫자는 HD현대중공업 노조가 전한 동의율에서 가져왔어요.</p>
      <h4>HD현대중공업의 안면인식 출입</h4>
      <div className={styles.sides}>
        <div>
          <b>노조의 주장</b>
          <p>2024년 4월 사내하청업체 출입에 안면인식을 넣는 동의 절차가 시작됐어요. 노조는 업체 191곳이 모두, 하청노동자는 93%가 동의했다고 전했어요. 서명하지 않으면 근로계약을 연장하기 어렵다는 조항이 있었고 분위기도 위압적이었다고 주장하며 6월에 고용노동부에 고발했어요. <a href="https://www.usjournal.kr/news/newsview.php?ncode=1065589840144988">울산저널</a></p>
        </div>
        <div>
          <b>회사의 대응</b>
          <p>노조 간부들이 기기를 뜯어내자 회사는 정직 처분을 내리고 업무방해와 재물손괴로 고소했어요. 2025년 12월 보도에 따르면 회사는 사원증으로 출퇴근만 관리하고 동선 추적 기능을 없앴어요. <a href="https://newstomato.com/ReadNews.aspx?no=1284579">뉴스토마토</a>, <a href="https://biz.heraldcorp.com/article/10696270">헤럴드경제</a></p>
        </div>
      </div>
      <p>노동위원회는 정직 처분을 부당징계로 판정했고, 회사가 낸 가처분은 법원에서 기각됐어요. 2026년 1월에는 고소 사건의 1심 법원이 노조의 손을 들어줬다고 헤럴드경제가 보도했어요. 2월에는 <a href="https://www.seoul.co.kr/news/society/2026/02/11/20260211500180">노사 공동협의체</a>가 출범했고, 10월에는 <a href="https://www.etoday.co.kr/news/view/2641295">산업전환 특별 협약</a>을 맺었어요.</p>
      <h4>한화오션의 안전 장비 협의</h4>
      <div className={styles.sides}>
        <div>
          <b>노조의 주장</b>
          <p>회사가 2024년에 내놓은 스마트 안전 방안 26개 가운데 5개에 먼저 동의했어요. 나머지는 노무 관리나 현장 통제에 쓰일 수 있다고 봤어요. 2025년 9월에는 바디캠으로 노조를 사찰했다고 주장하며 동의한 5개도 거둬들였어요. 다시 협의하려면 대표가 사과하고 재발 방지 대책을 내야 한다고 했어요.</p>
        </div>
        <div>
          <b>회사의 반박</b>
          <p>사찰은 사실이 아니라고 반박했어요. 회사 관계자는 하루 종일 카메라만 들여다볼 수는 없다며, 안전 관리에 쓰려고 들인 장비를 노조가 오해했다고 말했어요.</p>
        </div>
      </div>
      <p>2026년 3월 보도 때까지 협의는 3년째 멈춰 있었어요. <a href="https://biz.heraldcorp.com/article/10696270">헤럴드경제</a></p>
      <h4>조선 3사 공통기준의 서명 연기</h4>
      <p>2026년 12월 15일 오후, 노사정이 AI 안전관리 공통기준에 서명했다는 <a href="https://www.electimes.com/news/articleView.html?idxno=376067">전기신문</a> 보도가 먼저 나왔어요. 그날 저녁 <a href="https://www.dailian.co.kr/news/view/1727778/">데일리안</a>은 서명이 미뤄졌다고 전했어요. 노동부는 현장 의견을 더 듣고 고친 뒤에 확정하겠다고 했어요. 하청노동자의 의견이 충분히 담기지 않았다는 하청노조의 지적이 영향을 준 것으로 알려졌다고 <a href="https://www.newsdream.kr/news/articleView.html?idxno=124570">뉴스드림</a>이 전했어요.</p>
      <p>먼저 보도된 기준에는 인사평가와 징계에 쓰지 않기, 생체정보를 모으지 않기, 사고와 무관한 영상을 30일 안에 지우기가 들어 있었어요. 이 연습의 30일도 여기서 가져왔지만 확정된 기준은 아니에요.</p>
      <h4>아직 모르는 것</h4>
      <p>1심 판결문은 보지 못했어요. 특별 협약에 들어간 AI 조항은 공개되지 않았어요. HD현대중공업이 노조의 주장 하나하나에 뭐라고 답했는지도 확인하지 못했어요. 공통기준이 언제 어떤 문장으로 확정될지도 몰라요.</p>
      <p>이 시뮬레이션의 동의서와 요청, 사람들의 말은 모두 지어낸 거예요.</p>
    </RealCase>
  );
}

function TakeAway({ run, seat, setSeat, old, setOld, stale, doc, onRestart }: {
  run: Run; seat: Seat | null; setSeat: (v: Seat) => void; old: Old | null; setOld: (v: Old) => void; stale: boolean; doc: string; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>문장만 고쳐서는 정하지 못하는 일이 두 가지 남았어요. 둘 다 고르면 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="새 동의서는 누구와 정할까요?" name={`${id}-seat`} options={SEAT} value={seat} onPick={setSeat} />
          {seat && <p role="status">{SEAT_AFTER[seat]}</p>}
        </div>
        <div>
          <Choice legend="이미 받은 93%의 동의서는 어떻게 할까요?" name={`${id}-old`} options={OLD} value={old} onPick={setOld} />
          {old && <p role="status">{OLD_AFTER[old]}</p>}
        </div>
      </div>
      {seat && old && (
        <>
          <h3 className={kit.sub}>내가 고친 동의서</h3>
          {!run.result.pass && <p>아직 통과하지 못한 동의서예요. 고칠 문장을 할 일로 남겼어요.</p>}
          {stale && <p>마지막으로 채점한 문장으로 만들었어요. 그 뒤에 바꾼 문장은 다시 요청을 받아야 들어가요.</p>}
          <SaveDoc doc={doc} file="camera-consent.md" label="고친 동의서와 할 일" />
          <ConsentCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimConsent() {
  const steps = useSteps();
  const { step, go } = steps;
  const [heard, setHeard] = useState<VoiceId[]>([]);
  const [plan, setPlan] = useState<PlanId | null>(null);
  const [begin, setBegin] = useState<Decision | null>(null);
  const [end, setEnd] = useState<Decision | null>(null);
  const [marks, setMarks] = useState<Marks>({});
  const [checked, setChecked] = useState(false);
  const [draft, setDraft] = useState<Partial<Doc>>({});
  const [run, setRun] = useState<Run | null>(null);
  const [first, setFirst] = useState<Grade | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [seen, setSeen] = useState(0);
  const [seat, setSeat] = useState<Seat | null>(null);
  const [old, setOld] = useState<Old | null>(null);

  const commit = () => {
    if (!plan) return;
    const decision = { plan, heard };
    setBegin((b) => b ?? decision);
    setEnd(decision);
  };
  const start = () => {
    if (!isComplete(draft)) return;
    const result = grade(meaning(draft), REQUESTS);
    setRun({ doc: draft, result });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
    setSeen(0);
  };
  const restart = () => {
    setHeard([]); setPlan(null); setBegin(null); setEnd(null); setMarks({}); setChecked(false); setDraft({});
    setRun(null); setFirst(null); setAttempts(0); setSeen(0); setSeat(null); setOld(null);
    steps.reset();
  };
  const stale = run !== null && !sameDoc(draft, run.doc);
  const finished = seen >= TOTAL;

  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && (
        <Start heard={heard} onHear={(v) => setHeard([...new Set([...heard, v])])} plan={plan} setPlan={setPlan} begin={begin} end={end} onCommit={commit} onDone={() => go(1)} />
      )}
      {step === 1 && <Read marks={marks} setMarks={setMarks} checked={checked} onCheck={() => setChecked(true)} onDone={() => go(2)} />}
      {step === 2 && <Write draft={draft} setDraft={setDraft} run={run} finished={finished} onDone={() => { if (!run || stale) start(); go(3); }} />}
      {step === 3 && run && first && (
        <Desk key={attempts} run={run} first={first} attempts={attempts} seen={seen} setSeen={setSeen} stale={stale} onRetry={start} onFix={() => go(2)} onDone={() => go(4)} />
      )}
      {step === 4 && run && first && begin && end && (finished
        ? <TakeAway run={run} seat={seat} setSeat={setSeat} old={old} setOld={setOld} stale={stale} onRestart={restart}
            doc={seat && old ? handoff({ doc: run.doc, first, last: run.result, attempts, begin, end, heard, read: readCheck(marks), seat, old }) : ""} />
        : (
          <>
            <p className={kit.lede}>고친 동의서로 요청을 끝까지 받아야 문서를 만들 수 있어요.</p>
            <button type="button" className="btn pri" onClick={() => go(3)}>남은 요청 받으러 가기</button>
          </>
        ))}
    </SimFrame>
  );
}
