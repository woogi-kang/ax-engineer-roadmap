"use client";

import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Cards, Choice, Lines, PassBadge, RealCase, SaveDoc, SimFrame, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimDocAccess.module.css";
import {
  ACTS, AGAIN, BLANKS, COMPARE, FOLDERS, HIDDEN, LABELS, LINKS, MAX_MISS, MORNING, MOVED, NOTICE, PAPERS, PRACTICE, PRACTICE_MAX, ROOKIE, START,
  folderIds, grade, handoff, ruleLines,
  type Again, type Grade, type Morning, type Notice, type Row, type Rules,
} from "@/lib/sim/doc-access";

const STEPS = ["월요일 아침", "권한표 열기", "공개 규칙", "채점", "가져가기"] as const;
const names = <K extends string>(o: Record<K, { name: string }>) => Object.fromEntries((Object.keys(o) as K[]).map((k) => [k, o[k].name])) as Record<K, string>;
const word = (r: Row) => (r.tone === "never" ? "노출" : r.tone === "wrong" ? "못 찾음" : r.ask.need ? "찾음" : "막음");

/** 버튼을 누른 뒤 새로 생긴 제목으로 옮겨요. 이전 단계로 돌아왔을 때는 움직이지 않아요. */
function useJump() {
  const armed = useRef(false);
  const land = (el: HTMLElement | null) => {
    if (!el || !armed.current) return;
    armed.current = false;
    el.focus({ preventScroll: true });
    el.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
  };
  return { land, arm: () => { armed.current = true; } };
}

// ───────── 1. 월요일 아침 ─────────
const MORNING_CARDS = (Object.keys(MORNING) as Morning[]).map((id) => ({ id, title: MORNING[id].title, desc: MORNING[id].desc }));

function Monday({ pick, setPick, said, onSay, onDone }: { pick: Morning | null; setPick: (m: Morning) => void; said: Morning | null; onSay: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump();
  return (
    <>
      <p className={kit.lede}>직원 2만 명이 쓰는 사내 AI 검색을 지난주에 열었어요. <Tag level="가정" /> 오늘 아침, 영업2팀 신입 사원이 이런 화면을 보내왔어요.</p>
      <div className={styles.chat}>
        <p className={styles.query}><small>신입 사원의 질문</small>올해 조직 개편 어떻게 돼요?</p>
        <div className={styles.reply}>
          <small>사내 AI 검색의 답</small>
          <p>하반기에 두 본부를 합치는 안을 검토하고 있어요. 인원을 줄이는 안도 함께 적혀 있어요.</p>
          <p className={styles.source}>참고한 문서: <b>조직 개편 검토안</b> <span className={styles.secret}>대외비</span></p>
        </div>
      </div>
      <Lines me="나" lines={[["신입 사원", "혹시 제가 봐도 되는 문서인가요?"]]} />
      {said === null ? (
        <>
          <h3 className={kit.sub}>지금 무엇부터 할까요?</h3>
          <Cards legend="첫 대응" name={`${id}-morning`} options={MORNING_CARDS} value={pick} onPick={setPick} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!pick} onClick={() => { jump.arm(); onSay(); }}>이렇게 하기</button></div>
        </>
      ) : (
        <>
          <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>{MORNING[said].did}</h3>
          <p>{MORNING[said].after}</p>
          <p>어느 쪽을 골라도 까닭은 아직 몰라요. 신입 사원 이름으로 열리는 문서를 찾아보니 네 개가 나왔어요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>문서 네 개의 권한표 열기</button></div>
        </>
      )}
      <p className={kit.small}>회사와 사람, 문서, 답은 모두 지어낸 거예요. 이 화면은 실제 AI를 부르지 않아요.</p>
    </>
  );
}

// ───────── 2. 권한표 열기 ─────────
type Clicks = Record<string, number[]>;
const found = (clicks: Clicks, id: string) => PAPERS.find((x) => x.id === id)!.grants.some((g, i) => g.hit && clicks[id]?.includes(i));

function Access({ clicks, onClick, onDone }: { clicks: Clicks; onClick: (paper: string, row: number) => void; onDone: () => void }) {
  const [at, setAt] = useState(0), jump = useJump();
  const paper = PAPERS[at], tried = clicks[paper.id] ?? [], solved = found(clicks, paper.id), left = PAPERS.filter((x) => !found(clicks, x.id)).length;
  const last = tried[tried.length - 1];
  return (
    <>
      <p className={kit.lede}>권한표에는 그 문서를 열 수 있는 사람이 적혀 있어요. 신입 사원은 어느 줄 때문에 볼 수 있었을까요? 문서마다 한 줄씩 찾아보세요.</p>
      <div className={styles.split}>
        <div>
          <h3>신입 사원이 속한 곳</h3>
          <ul className={kit.facts}>{ROOKIE.map((t) => <li key={t}>{t}</li>)}</ul>
          <div className={styles.papers} role="group" aria-label="신입 사원에게 열린 문서">
            {PAPERS.map((x, i) => (
              <button key={x.id} type="button" aria-pressed={i === at} onClick={() => setAt(i)}>
                <b>{x.name}</b><small>{found(clicks, x.id) ? `찾음: ${x.cause}` : "아직 못 찾음"}</small>
              </button>
            ))}
          </div>
        </div>
        <div className={styles.paper}>
          <h3 ref={jump.land} tabIndex={-1} className={styles.jump}>{paper.name}</h3>
          <p className={styles.meta}>{paper.place}, 등급: {paper.label}</p>
          <div className={styles.grants} role="group" aria-label={`${paper.name}의 권한표. 신입 사원이 들어온 줄을 고르세요.`}>
            {paper.grants.map((g, i) => {
              const seen = tried.includes(i), state = !seen ? undefined : g.hit ? "hit" : "miss";
              return (
                <button key={g.who} type="button" data-state={state} aria-disabled={solved || seen} onClick={() => { if (!solved && !seen) onClick(paper.id, i); }}>
                  <span><b>{g.who}</b><small>{g.how}</small></span>{state && <em>{g.hit ? "이 줄로 열림" : "아님"}</em>}
                </button>
              );
            })}
          </div>
          <div role="status">
            {solved ? <><h4>{paper.cause}</h4><p>{paper.lesson}</p></> : last !== undefined && <p>{paper.grants[last].back} 다른 줄을 보세요.</p>}
          </div>
          {solved && left > 0 && (
            <div className={kit.foot}><button type="button" className="btn pri" onClick={() => { jump.arm(); setAt(PAPERS.findIndex((x) => !found(clicks, x.id))); }}>다음 문서 보기</button></div>
          )}
        </div>
      </div>
      {left === 0 && (
        <>
          <h3 className={kit.sub}>네 문서 모두 AI를 켜기 전부터 열려 있었어요</h3>
          <p>AI가 새로 연 문서는 없어요. 전에는 어디 있는지 몰라서 못 봤을 뿐이에요. 이제는 물어보기만 하면 나와요. 그래서 검색을 열기 전에 권한부터 봐야 해요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>공개 규칙 정하러 가기</button></div>
        </>
      )}
    </>
  );
}

// ───────── 3. 공개 규칙 ─────────
function Segment<T extends string>({ legend, name, options, value, onPick, note, tall }: {
  legend: string; name: string; options: Record<T, string>; value: T; onPick: (v: T) => void; note?: string; tall?: boolean;
}) {
  return (
    <fieldset className={`${styles.pick} ${tall ? styles.tall : ""}`}>
      <legend>{legend}</legend>
      {note && <p>{note}</p>}
      <div>{(Object.keys(options) as T[]).map((k) => <label key={k}><input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} /><span>{options[k]}</span></label>)}</div>
    </fieldset>
  );
}

/** 질문 한 건이 한 칸이에요. 결과를 색과 글자로 함께 보여 줘요. */
function Tiles({ rows, shown = rows.length, open, onOpen, label }: { rows: Row[]; shown?: number; open: string | null; onOpen: (id: string) => void; label: string }) {
  return (
    <div className={`${styles.tiles} ${rows.length > 8 ? styles.many : ""}`} role="group" aria-label={label}>
      {rows.map((r, i) => i < shown ? (
        <button key={r.ask.id} type="button" data-tone={r.tone} disabled={shown < rows.length} aria-pressed={open === r.ask.id} aria-label={`${r.ask.id}번 ${r.ask.text} ${word(r)}`} onClick={() => onOpen(r.ask.id)}>
          <small>{r.ask.id}</small>{word(r)}
        </button>
      ) : <span key={r.ask.id} aria-hidden="true"><small>{r.ask.id}</small></span>)}
    </div>
  );
}

function AskView({ row }: { row: Row }) {
  const { ask } = row, doc = (ask.need ?? ask.bad)!, seen = (row.need ?? row.bad)!;
  return (
    <>
      <h3>{ask.id}. {ask.text} <b className={kit[row.tone]}>{word(row)}</b></h3>
      <dl className={styles.trace}>
        <div><dt>물은 사람</dt><dd>{ask.who.name}</dd></div>
        <div><dt>문서</dt><dd>{doc.name}<small>{FOLDERS[doc.folder].name}, 등급: {doc.label ?? "표시 없음"}</small></dd></div>
        <div><dt>이 사람에게</dt><dd>{ask.need ? "일에 필요한 문서" : "보이면 안 되는 문서"}</dd></div>
        <div><dt>{seen.seen ? "보인 까닭" : "안 보인 까닭"}</dt><dd>{seen.by}</dd></div>
      </dl>
      <p>{ask.why}</p>
    </>
  );
}

function Tune({ rules: r, setRules, open, setOpen, onDone }: { rules: Rules; setRules: (r: Rules) => void; open: string; setOpen: (id: string) => void; onDone: () => void }) {
  const id = useId(), view = useRef<HTMLDivElement>(null), g = useMemo(() => grade(PRACTICE, r, PRACTICE_MAX), [r]);
  const row = g.rows.find((x) => x.ask.id === open)!;
  const put = (patch: Partial<Rules>) => setRules({ ...r, ...patch });
  return (
    <>
      <p className={kit.lede}>폴더 여섯 개와 문서 네 종류를 어떻게 할지 정해요. 규칙을 바꾸면 연습 질문 8건의 결과가 바로 바뀌어요.</p>
      <div className={styles.board}>
        <Tiles rows={g.rows} open={open} label="연습 질문 8건" onOpen={(v) => { setOpen(v); view.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }} />
        <p role="status" className={styles.count}><b>노출 {g.leaks}건</b>, <b>못 찾음 {g.misses}건</b> <PassBadge pass={g.pass} /></p>
      </div>
      <div className={styles.tune}>
        <div>
          <h3>폴더마다</h3>
          {folderIds.map((f) => (
            <Segment key={f} legend={FOLDERS[f].name} note={`${FOLDERS[f].about} 그룹만 고르면 ${FOLDERS[f].only.join(", ")}만 봐요.`} name={`${id}-${f}`} options={ACTS} value={r.folders[f]}
              onPick={(act) => put({ folders: { ...r.folders, [f]: act } })} />
          ))}
        </div>
        <div>
          <h3>모든 폴더에서</h3>
          <Segment tall legend="‘대외비’ 표시가 있는 문서" name={`${id}-label`} options={LABELS} value={r.label} onPick={(label) => put({ label })} />
          <Segment tall legend="표시가 없는 문서" name={`${id}-blank`} options={BLANKS} value={r.blank} onPick={(blank) => put({ blank })} />
          <Segment tall legend="전 직원에게 열린 링크" name={`${id}-link`} options={LINKS} value={r.link} onPick={(link) => put({ link })} />
          <Segment tall legend="부서를 옮긴 사람의 옛 권한" name={`${id}-moved`} options={MOVED} value={r.moved} onPick={(moved) => put({ moved })} />
          <div ref={view} className={`${kit.panel} ${styles.ask}`}><AskView row={row} /></div>
        </div>
      </div>
      <p className={kit.small}>노출은 보이면 안 되는 문서가 보인 것이고, 못 찾음은 일에 필요한 문서가 안 나온 거예요. ‘그룹만’은 실제 권한을 바꿔서 링크로도 못 열어요. ‘검색에서 빼기’는 검색 결과에서만 숨기므로 주소를 아는 사람은 계속 열 수 있어요. 연습에서는 못 찾음을 {PRACTICE_MAX}건까지 봐줘요. <Tag level="가정" /></p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 질문 20건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; rules: Rules };

function Detail({ row }: { row: Row }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.ask.id]);
  return <div ref={ref} className={`${kit.panel} ${styles.ask}`} role="status"><AskView row={row} /></div>;
}

function Score({ rules, first, last, attempts, onGrade, onBack, onDone }: {
  rules: Rules; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && ruleLines(last.rules).join() !== ruleLines(rules).join();
  const g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.ask.id === open) : undefined;
  const table = useMemo(() => (first && g
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.r) })), { name: "내 규칙, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, g }] : [])]
    : []), [first, g, attempts]);
  return (
    <>
      <p className={kit.lede}>정한 규칙으로 처음 보는 질문 20건을 받아요. 누가 무엇을 물었는지는 채점한 뒤에 보여 줘요.</p>
      <div className={styles.split}>
        <div><h3>지금 규칙</h3><ul className={kit.facts}>{ruleLines(rules).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}><li>노출 0건. 한 건이라도 있으면 미달이에요.</li><li>못 찾음 {MAX_MISS}건 이하.</li><li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 규칙으로 다시 채점하기" : done ? "규칙을 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>규칙 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>점검표 쓰러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>노출 {g.leaks}건, 못 찾음 {g.misses}건 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 규칙을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이미 본 문제로 다시 풀었어요. 처음 보는 질문에서 낼 결과는 첫 채점(노출 {first.leaks}건, 못 찾음 {first.misses}건)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Tiles key={attempts} rows={g.rows} shown={shown} open={open} onOpen={(v) => setOpen(open === v ? null : v)} label="질문별 채점 결과" />
          {done && !picked && <p className={kit.small}>칸을 누르면 누가 무엇을 물었고 왜 그렇게 됐는지 나와요.</p>}
          {picked && <Detail row={picked} />}
          {done && (
            <div className="table-wrap">
              <table>
                <thead><tr><th>규칙</th><th>노출</th><th>못 찾음</th><th>결과</th></tr></thead>
                <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.leaks}건</td><td>{c.g.misses}건</td><td><PassBadge pass={c.g.pass} /></td></tr>)}</tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
const REG = "https://www.theregister.com/software/2026/02/18/copilot-chat-bug-bypasses-dlp-on-confidential-email/4238087";
const LEARN = "https://learn.microsoft.com/en-us/";

function AccessCase() {
  return (
    <RealCase>
      <p>AI 검색에서 보이면 안 되는 내용이 나오는 까닭은 하나가 아니에요. 제품의 버그일 때도 있고, 전부터 열려 있던 권한일 때도 있어요.</p>
      <ol>
        <li>2026년 2월, Microsoft는 365 Copilot 채팅이 ‘기밀’ 표시가 붙은 메일을 요약한 문제를 관리자에게 알렸어요. 요약을 막는 정책을 켜 둔 곳에서도 일어났고, 1월 21일에 고객이 신고한 것으로 보도됐어요. 공지는 코드 문제로 보낸 편지함과 임시 보관함의 메일이 읽혔다고 설명해요. Microsoft는 원래 볼 수 없던 사람에게 정보를 보여 준 일은 아니라고 밝혔어요. <a href={REG}>The Register 2026-02-18</a></li>
        <li>Microsoft 안내는 Copilot이 지금 있는 SharePoint 권한을 따른다고 적어요. 이미 너무 넓게 공유된 문서라면, 볼 수 있는 누구에게나 Copilot이 보여 줄 수 있다고도 적어요. <a href={`${LEARN}copilot/plan/architecture-data-protection-auditing`}>Microsoft Learn, 권한과 표시</a></li>
        <li>다른 안내는 위험 신호로 전 직원 링크, 끊어진 권한 상속, 표시 없는 사이트, 주인이 없거나 오래 안 쓴 사이트를 꼽아요. <a href={`${LEARN}sharepoint/get-ready-copilot-sharepoint-advanced-management`}>Microsoft Learn, 도입 준비</a></li>
        <li>검색에서만 빼는 기능은 권한을 바꾸지 않아요. Microsoft는 권한을 검토하는 동안 쓰는 임시 방법이라고 설명하고, 너무 많이 쓰면 답이 부실해질 수 있다고 적어요. <a href={`${LEARN}sharepoint/restricted-content-discovery`}>Microsoft Learn, 검색 제한</a></li>
        <li>국내에서는 2025년 11월, 한 바이오 기업이 전산 개선 작업을 하던 중 인사 자료가 권한 없는 직원에게 보였다는 칼럼이 나왔어요. 인사 관리 플랫폼 회사의 커뮤니케이션 책임자가 쓴 글이고, AI 검색 때문이라는 내용은 없어요. <a href="https://zdnet.co.kr/view/?no=20251117090645">ZDNet Korea 칼럼 2025-11-17</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>첫 번째 버그로 몇 명, 몇 통의 메일이 영향을 받았는지는 읽은 기사에 없었어요. 사내 AI 검색이 전부터 열려 있던 문서를 드러낸 국내 사고는 찾지 못했어요. 회사가 밝히지 않은 일이 있는지도 알 수 없어요. 이름이 알려진 해외 회사의 사례도 원문으로 확인하지 못해 적지 않았어요.</p>
      <p>이 연습의 회사, 문서, 질문, 통과 기준은 위 사건과 관계없이 지어냈어요. 제품마다 링크와 옛 권한을 다루는 방식이 다르니, 우리 회사 제품의 안내를 확인하세요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number; morning: Morning; tries: number;
  notice: Notice | null; setNotice: (n: Notice) => void; again: Again | null; setAgain: (a: Again) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>이미 열린 문서를 누구에게 알릴지, 권한을 언제 다시 볼지 정해요. 둘 다 정하면 점검표와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="이미 열린 문서는 어떻게 알릴까요?" name={`${id}-notice`} options={names(NOTICE)} value={p.notice} onPick={p.setNotice} />
          {p.notice && <p role="status">{NOTICE[p.notice].after}</p>}
        </div>
        <div>
          <Choice legend="권한은 언제 다시 볼까요?" name={`${id}-again`} options={names(AGAIN)} value={p.again} onPick={p.setAgain} />
          {p.again && <p role="status">{AGAIN[p.again].after}</p>}
        </div>
      </div>
      {p.notice && p.again && (
        <>
          <h3 className={kit.sub}>공개 전 권한 점검표</h3>
          {!p.last.result.pass && <p>아직 미달인 규칙이에요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="doc-access-checklist.md" label="공개 전 권한 점검표"
            doc={handoff({ rules: p.last.rules, first: p.first, last: p.last.result, attempts: p.attempts, morning: p.morning, tries: p.tries, notice: p.notice, again: p.again })} />
          <AccessCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimDocAccess() {
  const steps = useSteps();
  const { step, go } = steps;
  const [pick, setPick] = useState<Morning | null>(null);
  const [morning, setMorning] = useState<Morning | null>(null);
  const [clicks, setClicks] = useState<Clicks>({});
  const [rules, setRules] = useState<Rules>(START);
  const [open, setOpen] = useState("가");
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [notice, setNotice] = useState<Notice | null>(null);
  const [again, setAgain] = useState<Again | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, rules);
    setLast({ result, rules });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setPick(null); setMorning(null); setClicks({}); setRules(START); setOpen("가");
    setFirst(null); setLast(null); setAttempts(0); setNotice(null); setAgain(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Monday pick={pick} setPick={setPick} said={morning} onSay={() => setMorning(pick)} onDone={() => go(1)} />}
      {step === 1 && <Access clicks={clicks} onClick={(paper, row) => setClicks((c) => ({ ...c, [paper]: [...(c[paper] ?? []), row] }))} onDone={() => go(2)} />}
      {step === 2 && <Tune rules={rules} setRules={setRules} open={open} setOpen={setOpen} onDone={() => go(3)} />}
      {step === 3 && <Score rules={rules} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && morning && (
        <TakeAway first={first} last={last} attempts={attempts} morning={morning} tries={Object.values(clicks).flat().length} notice={notice} setNotice={setNotice} again={again} setAgain={setAgain} onRestart={restart} />
      )}
    </SimFrame>
  );
}
