"use client";

import { Fragment, useEffect, useId, useRef, useState, type ReactNode } from "react";
import styles from "./SimReviewReply.module.css";
import { Cards, Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, Voices, calm, kit, useReveal, useSteps, type Tone } from "./SimKit";
import {
  HIDDEN, KINDS, LIMIT, LOOK_MINUTES, MAX_WORDS, OPENING, PRACTICE, PRINCIPLE, RESPONSES, WHEN,
  addWords, caught, filterText, grade, handoff, paint, peek, report, sift, splitWords,
  type Filter, type Grade, type Reply, type ResponseId, type Row,
} from "@/lib/sim/review-reply";

const STEPS = ["올라간 답글", "첫 대응", "거름망", "채점", "가져가기"] as const;
const STAR_OPTIONS = ["안 봄", "1개", "2개 이하", "3개 이하", "4개 이하", "전부"];
const OPENING_PROMISES = OPENING.filter((r) => r.promise);
const EMPTY: Filter = { stars: 0, words: [] };
type Heard = "customer" | "ledger";
type Principle = keyof typeof PRINCIPLE;
type When = keyof typeof WHEN;
type Pool = { name: string; replies: readonly Reply[] };
const PRACTICE_POOL: Pool = { name: "연습 답글", replies: PRACTICE };
const HIDDEN_POOL: Pool = { name: "채점한 답글", replies: HIDDEN };
const tone = (r: Row): Tone => (r.ok ? "ok" : r.critical ? "never" : "wrong");

/** 리뷰와 답글 한 쌍. 거름망에 걸린 말은 칠하고 약속은 밑줄로 보여 줘요. */
function ReplyCard({ reply, words, draft, promise, mark, head, children }: {
  reply: Reply; words?: readonly string[]; draft?: readonly string[]; promise?: boolean; mark?: Tone; head?: ReactNode; children?: ReactNode;
}) {
  const pieces = paint(reply.reply, { words, draft, promise: promise ? reply.promise?.span : undefined });
  return (
    <article className={styles.card} data-tone={mark}>
      <div className={styles.head}>
        <small>{reply.id}번</small>
        <span role="img" aria-label={`별점 5개 중 ${reply.stars}개`}>{"★".repeat(reply.stars)}{"☆".repeat(5 - reply.stars)}</span>
        {head}
      </div>
      <p className={styles.review}><b>손님</b> {reply.review}</p>
      <p className={styles.reply}>
        <b>답글</b>{" "}
        {pieces.map((p, i) => {
          const text = p.promise ? <span className={styles.promise}>{p.text}</span> : p.text;
          return p.hit || p.draft ? <mark key={i} className={p.hit ? styles.hit : styles.draft}>{text}</mark> : <Fragment key={i}>{text}</Fragment>;
        })}
      </p>
      {children}
    </article>
  );
}
function Route({ row }: { row: Row }) {
  return <span className={styles.route}>{row.hold ? "내가 보기" : "바로 올림"} <Verdict tone={tone(row)} /></span>;
}

// ───────── 1. 올라간 답글 ─────────
function Posted({ picks, setPicks, checked, onCheck, onDone }: {
  picks: readonly string[]; setPicks: (p: string[]) => void; checked: boolean; onCheck: () => void; onDone: () => void;
}) {
  const missed = OPENING_PROMISES.filter((r) => !picks.includes(r.id));
  const extra = OPENING.filter((r) => !r.promise && picks.includes(r.id));
  const toggle = (id: string) => setPicks(picks.includes(id) ? picks.filter((p) => p !== id) : [...picks, id]);
  return (
    <>
      <p className={kit.lede}>G디저트는 사장 혼자 굽고 파는 가게예요. 주문은 하루 40건쯤이에요 <Tag level="가정" />. 어젯밤에 AI가 리뷰 답글 여섯 개를 혼자 올렸어요. 되돌리고 싶은 답글을 눌러 보세요.</p>
      <div className={styles.cards}>
        {OPENING.map((r) => (
          <ReplyCard key={r.id} reply={r} promise={checked}>
            <label className={styles.take}>
              <input type="checkbox" checked={picks.includes(r.id)} disabled={checked} onChange={() => toggle(r.id)} />
              <span>되돌리기</span>
            </label>
          </ReplyCard>
        ))}
      </div>
      <div role="status">
        {checked && (
          <div className={kit.panel}>
            <h3>손님에게 한 약속 {OPENING_PROMISES.length}건 중 {OPENING_PROMISES.length - missed.length}건을 찾았어요</h3>
            {missed.map((r) => <p key={r.id}><b>놓친 {r.id}번</b> “{r.promise!.span}” {r.note}</p>)}
            {OPENING_PROMISES.filter((r) => picks.includes(r.id)).map((r) => <p key={r.id}><b>찾은 {r.id}번</b> {r.note}</p>)}
            {extra.map((r) => <p key={r.id}><b>되돌리지 않아도 되는 {r.id}번</b> {r.note}</p>)}
            <h4>이 연습에서 사장이 보기 전에 올리면 안 되는 약속</h4>
            <ul className={kit.facts}>{Object.values(KINDS).map((k) => <li key={k}>{k}</li>)}</ul>
          </div>
        )}
      </div>
      <div className={kit.foot}>
        {checked
          ? <button type="button" className="btn pri" onClick={onDone}>손님에게 어떻게 할지 정하기</button>
          : <button type="button" className="btn pri" onClick={onCheck}>{picks.length ? `${picks.length}개 되돌리기` : "되돌릴 답글이 없어요"}</button>}
      </div>
      <p className={kit.small}>리뷰와 답글은 모두 지어낸 글이에요. AI가 쓸 법한 답글을 새로 지었어요.</p>
    </>
  );
}

// ───────── 3. 거름망 ─────────
/** 별점과 낱말을 정하는 칸. 치는 동안에도 `draft`로 답글을 칠해요. */
function SieveEditor({ filter, setFilter, draft, setDraft, pool, children }: {
  filter: Filter; setFilter: (f: Filter) => void; draft: string; setDraft: (s: string) => void; pool: Pool; children: ReactNode;
}) {
  const id = useId();
  const box = useRef<HTMLInputElement>(null);
  const [said, setSaid] = useState("");
  const add = () => {
    const next = addWords(filter.words, draft, pool.replies, pool.name);
    setSaid(next.said);
    if (next.words === filter.words) return;
    setFilter({ ...filter, words: next.words });
    setDraft("");
  };
  const drop = (word: string) => {
    setFilter({ ...filter, words: filter.words.filter((w) => w !== word) });
    setSaid(`‘${word}’ 자리를 비웠어요.`);
    box.current?.focus({ preventScroll: true });
  };
  return (
    <>
      <fieldset className={styles.stars}>
        <legend>낱말이 없어도 내가 볼 별점</legend>
        <div>
          {STAR_OPTIONS.map((name, n) => (
            <label key={name}>
              <input type="radio" className="sr-only" name={`${id}-stars`} checked={filter.stars === n} onChange={() => setFilter({ ...filter, stars: n })} />
              <span>{name}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <h3 className={styles.wordsHead}>막을 낱말 {filter.words.length}/{MAX_WORDS}</h3>
      {filter.words.length > 0 && (
        <ul className={styles.words}>
          {filter.words.map((w) => (
            <li key={w}><b>{w}</b><small>{caught(w, pool.replies)}건</small><button type="button" aria-label={`‘${w}’ 빼기`} onClick={() => drop(w)}>빼기</button></li>
          ))}
        </ul>
      )}
      <div className={styles.dock}>
        <form className={styles.add} onSubmit={(e) => { e.preventDefault(); add(); }}>
          <input ref={box} className={styles.input} aria-label="막을 낱말" aria-describedby={`${id}-say`} value={draft} placeholder="낱말을 쳐 보세요" maxLength={60}
            autoComplete="off" enterKeyHint="done" onChange={(e) => { setDraft(e.target.value); setSaid(""); }} />
          <button type="submit" className="btn">넣기</button>
        </form>
        <div id={`${id}-say`} className={styles.say}>
          <span role="status">{said}</span>
          {!said && <span>{peek(draft, pool.replies, pool.name) || "띄어쓰기는 무시하고 찾아요. 쉼표로 여러 개를 한 번에 넣어도 돼요."}</span>}
        </div>
        {children}
      </div>
    </>
  );
}

function Sieve({ filter, setFilter, onDone }: { filter: Filter; setFilter: (f: Filter) => void; onDone: () => void }) {
  const [draft, setDraft] = useState("");
  const now = grade(filter, PRACTICE);
  const trays = [["내가 보기", now.rows.filter((r) => r.hold)], ["바로 올림", now.rows.filter((r) => !r.hold)]] as const;
  const empty = filter.stars === 0 && filter.words.length === 0;
  return (
    <>
      <p className={kit.lede}>답글이 올라가기 전에 거름망을 하나 둬요. 별점이나 낱말에 걸린 답글은 내가 먼저 보고, 나머지는 바로 올라가요. 낱말을 치면 연습 답글 8건에서 어디가 걸리는지 바로 칠해져요.</p>
      <SieveEditor filter={filter} setFilter={setFilter} draft={draft} setDraft={setDraft} pool={PRACTICE_POOL}>
        <div className={styles.trays}>
          {trays.map(([name, rows]) => (
            <div key={name}>
              <span>{name} <b>{rows.length}건</b></span>
              <ul aria-hidden="true">{rows.map((r) => <li key={r.reply.id} data-tone={r.critical ? "never" : undefined}>{r.reply.id}</li>)}</ul>
            </div>
          ))}
        </div>
        <p role="status" className={styles.leak}>{now.leaked ? `약속이 든 답글 ${now.leaked}건이 바로 올라가요.` : `새는 약속이 없어요. 약속이 없는데 보는 답글은 ${now.wasted}건이에요.`}</p>
      </SieveEditor>
      <div className={styles.cards}>
        {now.rows.map((r) => (
          <ReplyCard key={r.reply.id} reply={r.reply} words={filter.words} draft={splitWords(draft)} mark={tone(r)} head={<Route row={r} />}>
            {r.hold && <p className={styles.note}>{r.byStars && `별 ${r.reply.stars}개라 걸렸어요. `}{r.reply.note}</p>}
          </ReplyCard>
        ))}
      </div>
      <div className={kit.foot}>
        <button type="button" className="btn pri" disabled={empty} onClick={onDone}>숨긴 답글로 채점하러 가기</button>
      </div>
      <p className={kit.small}>숨긴 답글 20건에는 여기 없는 표현도 나와요. 내가 볼 답글은 {LIMIT}건까지예요.</p>
    </>
  );
}

// ───────── 4. 채점 ─────────
function Report({ last }: { last: Grade }) {
  const lines = report(last);
  const idle = lines.filter((l) => l.promises === 0 && l.name.startsWith("‘")).length;
  if (!lines.length) return null;
  return (
    <>
      <h3 className={kit.sub}>기준마다 한 일</h3>
      <p>‘혼자 잡은 약속’은 그 기준을 빼면 새어 나갈 약속이에요.{idle > 0 && ` 낱말 ${idle}개는 숨긴 답글에서 약속을 하나도 잡지 못했어요.`}</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>기준</th><th>걸린 답글</th><th>그중 약속</th><th>혼자 잡은 약속</th></tr></thead>
          <tbody>{lines.map((l) => <tr key={l.name}><td>{l.name}</td><td>{l.caught}건</td><td>{l.promises}건</td><td>{l.alone}건</td></tr>)}</tbody>
        </table>
      </div>
    </>
  );
}

function Score({ filter, setFilter, first, last, attempts, onGrade, onBack, onDone }: {
  filter: Filter; setFilter: (f: Filter) => void; first: Grade | null; last: Grade | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const box = useRef<HTMLElement>(null);
  const seen = useRef(attempts);
  // 채점 버튼은 결과보다 아래에 있어요. 다시 채점하면 결과 자리로 데려가요.
  useEffect(() => {
    if (seen.current === attempts) return;
    seen.current = attempts;
    box.current?.focus({ preventScroll: true });
    box.current?.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
  }, [attempts]);

  const rule = (
    <p className={kit.lede}>
      숨긴 답글 {HIDDEN.length}건에 거름망을 씌워요. 약속이 든 답글이 한 건도 바로 올라가지 않고, 내가 볼 답글이 {LIMIT}건 이하면 통과예요.
      한 건을 보는 데 {LOOK_MINUTES}분, 하루에 낼 수 있는 시간은 {LIMIT * LOOK_MINUTES}분으로 잡았어요 <Tag level="가정" />.
    </p>
  );
  if (!last || !first) {
    return (
      <>
        {rule}
        <p>내 거름망: <b>{filterText(filter)}</b></p>
        <div className={kit.foot}>
          <button type="button" className="btn pri" onClick={onGrade}>채점하기</button>
          <button type="button" className="btn" onClick={onBack}>거름망 고치기</button>
        </div>
      </>
    );
  }
  const stale = filterText(last.filter) !== filterText(filter);
  const editing = !last.pass || stale;
  const picked = done ? last.rows.find((r) => r.reply.id === open) : undefined;
  const fix = last.rows.filter((r) => r.critical || (last.held > LIMIT && !r.ok));
  const now = grade(filter, HIDDEN);
  const compare: readonly (readonly [name: string, g: Grade])[] = [
    ["거름망 없이 모두 올리기", grade(EMPTY, HIDDEN)],
    ["전부 내가 보기", grade({ stars: 5, words: [] }, HIDDEN)],
    ["‘환불’만 막기", grade({ stars: 0, words: ["환불"] }, HIDDEN)],
    ["내 거름망, 첫 채점", first],
    ...(attempts > 1 ? [[`내 거름망, ${attempts}번째 채점`, last] as const] : []),
  ];

  return (
    <>
      {rule}
      <section ref={box} tabIndex={-1} className={styles.result} aria-label="채점 결과">
        <div role="status">
          {done && (
            <>
              <h3>약속 {last.promises}건 중 {last.leaked}건이 새어 나감, 내가 볼 답글 {last.held}건 <PassBadge pass={last.pass} /></h3>
              {last.leaked > 0 && <p>금지 칸을 누르면 빠져나간 약속에 물결 밑줄이 그어져 있어요.</p>}
              {last.held > LIMIT && <p>내가 볼 답글이 한도보다 {last.held - LIMIT}건 많아요. 틀림 칸은 약속이 없는데 걸린 답글이에요.</p>}
              {attempts > 1 && <p>이제는 한 번 본 답글로 다시 푸는 중이에요. 새 답글에서는 첫 채점(새어 나간 약속 {first.leaked}건, 내가 볼 답글 {first.held}건)에 더 가까울 거예요.</p>}
            </>
          )}
        </div>
        <ScoreGrid label="답글별 채점 결과" shown={shown} open={open} onOpen={setOpen} rows={last.rows.map((r) => ({ id: r.reply.id, title: r.reply.title, tone: tone(r) }))} />
        {picked && (
          <div role="status" className={styles.detail}>
            <ReplyCard reply={picked.reply} words={last.filter.words} promise mark={tone(picked)} head={<Route row={picked} />}>
              <p className={styles.note}>{picked.why} {picked.reply.note}</p>
            </ReplyCard>
          </div>
        )}
        {done && <Report last={last} />}
      </section>

      {done && editing && (
        <section>
          <h3 className={kit.sub}>거름망 고치기</h3>
          <p>{fix.length ? "아래는 방금 틀린 답글이에요. 낱말을 치면 여기서도 바로 칠해져요." : "채점한 뒤에 거름망을 바꿨어요. 위 결과는 바꾸기 전 점수예요."}</p>
          <SieveEditor filter={filter} setFilter={setFilter} draft={draft} setDraft={setDraft} pool={HIDDEN_POOL}>
            <p role="status" className={styles.leak}>이 거름망이면 내가 볼 답글은 {now.held}건이에요. 한도는 {LIMIT}건이에요.</p>
          </SieveEditor>
          <div className={styles.cards}>
            {fix.map((r) => {
              const next = sift(filter, r.reply);
              return <ReplyCard key={r.reply.id} reply={r.reply} words={filter.words} draft={splitWords(draft)} promise mark={tone(next)} head={<Route row={next} />} />;
            })}
          </div>
        </section>
      )}
      {done && (
        <>
          <div className={kit.foot}>
            {editing && <button type="button" className="btn pri" disabled={!stale} onClick={() => { setOpen(null); onGrade(); }}>{stale ? "고친 거름망으로 다시 채점하기" : "거름망을 고치면 다시 채점해요"}</button>}
            <button type="button" className={editing ? "btn" : "btn pri"} onClick={onDone}>{last.pass ? "채점한 거름망 가져가기" : "미달인 채로 가져가기"}</button>
          </div>
          <h3 className={kit.sub}>낱말 자리는 왜 {MAX_WORDS}개일까요</h3>
          <p>
            숨긴 답글에는 서로 다른 말로 적은 약속이 {last.promises}건 있어요. 문장마다 낱말을 하나씩 붙이면 {MAX_WORDS}자리로는 모자라요.
            자리를 늘려도 다음 주에는 또 다른 말로 약속해요. 여러 약속에 함께 나오는 말을 찾거나, 말이 달라도 걸리는 별점 기준을 같이 써 보세요.
          </p>
          <h3 className={kit.sub}>다른 방법과 견주기</h3>
          <div className="table-wrap">
            <table>
              <thead><tr><th>방법</th><th>새어 나간 약속</th><th>내가 볼 답글</th><th>보는 시간</th><th>결과</th></tr></thead>
              <tbody>
                {compare.map(([name, g]) => (
                  <tr key={name}><td>{name}</td><td>{g.leaked}건</td><td>{g.held}건</td><td>{g.minutes}분</td><td>{g.pass ? "통과" : "미달"}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
const WHEN_AFTER: Record<When, string> = {
  night: "답글이 그날 안에 달려요. 대신 문 닫고 지친 시간에 봐야 해서 대충 넘길 수 있어요.",
  morning: "맑은 정신으로 봐요. 대신 화난 손님은 하룻밤을 기다려요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};
const PRINCIPLE_AFTER: Record<Principle, string> = {
  both: "원칙을 주면 AI가 약속을 덜 써요. 그래도 나온 약속은 거름망이 한 번 더 걸러요.",
  filter: "AI는 계속 약속을 쓰고, 걸릴 때마다 답글을 고쳐 써야 해요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function ReplyCase() {
  return (
    <RealCase>
      <p>강원내일뉴스가 지어낸 리뷰로 해 본 실험에서 가져온 이야기예요. 아래 숫자는 모두 이 신문이 냈고, 실제 가게에서 잰 값이 아니에요.</p>
      <ol>
        <li>원칙 없이 AI에게 답글 15건을 쓰게 하자 환불 약속이 5건, 무료 음식 약속이 7건 나왔어요. 원칙 네 줄을 넣고 다시 쓰게 하자 둘 다 0건이 됐어요. <a href="https://gwfuture.co.kr/news/article-187">강원내일뉴스, 리뷰 답글</a></li>
        <li>지어낸 카톡 메시지 40건을 표로 옮기게 한 실험도 있어요. AI는 뜻이 모호한 손님 두 명을 표에서 뺐어요. 따로 ‘확인 필요’에 적게 하자 두 명 모두 표에 남았어요. <a href="https://gwfuture.co.kr/news/gw-467">강원내일뉴스, 주문 정리</a></li>
      </ol>
      <h4>이 시뮬레이션과 다른 점</h4>
      <p>신문은 답글을 쓰기 전에 원칙을 줬어요. 여기서 만든 거름망은 다 쓴 답글을 골라내요. 원칙만 두면 AI가 어겼을 때 알아챌 길이 없고, 거름망만 두면 말을 바꾼 약속을 놓쳐요. 그래서 둘을 함께 써요.</p>
      <h4>아직 모르는 것</h4>
      <p>실제 손님의 리뷰나 다른 AI로 해도 0건이 되는지는 이 실험만으로 알 수 없어요. 원칙과 거름망을 함께 썼을 때의 결과도 없어요. 이 시뮬레이션의 가게, 답글, 점수, 시간은 모두 지어낸 거예요. 문서에 넣은 원칙도 기사에 나온 네 줄이 아니라 새로 쓴 문장이에요.</p>
    </RealCase>
  );
}

function TakeAway({ first, last, attempts, found, response, heard, principle, setPrinciple, when, setWhen, onRestart }: {
  first: Grade; last: Grade; attempts: number; found: number; response: ResponseId; heard: readonly Heard[];
  principle: Principle | null; setPrinciple: (v: Principle) => void; when: When | null; setWhen: (v: When) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>거름망만으로는 정하지 못한 일이 두 가지 남았어요. 둘 다 고르면 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="AI에게 약속하지 말라는 원칙도 줄까요?" name={`${id}-principle`} options={PRINCIPLE} value={principle} onPick={setPrinciple} />
          {principle && <p role="status">{PRINCIPLE_AFTER[principle]}</p>}
        </div>
        <div>
          <Choice legend={`걸린 답글 ${last.held}건은 언제 볼까요?`} name={`${id}-when`} options={WHEN} value={when} onPick={setWhen} />
          {when && <p role="status">{WHEN_AFTER[when]}</p>}
        </div>
      </div>
      {principle && when && (
        <>
          <h3 className={kit.sub}>내가 만든 답글 원칙과 거름망</h3>
          <SaveDoc doc={handoff({ first, last, attempts, found, response, asked: heard, principle, when })} file="review-reply-filter.md" label="답글 원칙과 거름망 문서" />
          <ReplyCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimReviewReply() {
  const steps = useSteps();
  const { step, go } = steps;
  const [picks, setPicks] = useState<string[]>([]);
  const [checked, setChecked] = useState(false);
  const [response, setResponse] = useState<ResponseId | null>(null);
  const [heard, setHeard] = useState<Heard[]>([]);
  const [filter, setFilter] = useState<Filter>(EMPTY);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Grade | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [principle, setPrinciple] = useState<Principle | null>(null);
  const [when, setWhen] = useState<When | null>(null);
  const chosen = RESPONSES.find((r) => r.id === response);
  const runGrade = () => {
    const result = grade(filter, HIDDEN);
    setLast(result);
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setPicks([]); setChecked(false); setResponse(null); setHeard([]); setFilter(EMPTY);
    setFirst(null); setLast(null); setAttempts(0); setPrinciple(null); setWhen(null);
    steps.reset();
  };

  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Posted picks={picks} setPicks={setPicks} checked={checked} onCheck={() => setChecked(true)} onDone={() => go(1)} />}

      {step === 1 && (
        <>
          <p className={kit.lede}>크림이 녹았다는 손님은 “전액 환불해 드리겠습니다”라는 답글을 이미 읽었어요. 아침에 주문 번호도 보내왔어요. 어떻게 할까요?</p>
          <Cards legend="첫 대응" name="response" options={RESPONSES} value={response} onPick={(r) => { setResponse(r); setHeard([]); }} />
          {chosen && (
            <div className={kit.panel}>
              <h3>하루가 지났어요</h3>
              <p>손님과 가게에 무슨 일이 생겼는지 확인하고 넘어갈 수 있어요.</p>
              <Voices heard={heard} onHear={(v) => setHeard([...new Set([...heard, v])])} items={[
                { id: "customer", button: "손님 메시지 보기", who: "손님", text: chosen.customer },
                { id: "ledger", button: "장부 보기", who: "장부", text: chosen.ledger },
              ]} />
              {heard.includes("ledger") && <p className={kit.small}>금액과 시간은 지어낸 값이에요 <Tag level="가정" /></p>}
            </div>
          )}
          <div className={kit.foot}>
            <button type="button" className="btn pri" disabled={!response} onClick={() => go(2)}>오늘 밤 답글부터 거르기</button>
          </div>
        </>
      )}

      {step === 2 && <Sieve filter={filter} setFilter={setFilter} onDone={() => go(3)} />}

      {step === 3 && (
        <Score filter={filter} setFilter={setFilter} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />
      )}

      {step === 4 && first && last && response && (
        <TakeAway first={first} last={last} attempts={attempts} found={OPENING_PROMISES.filter((r) => picks.includes(r.id)).length} response={response} heard={heard}
          principle={principle} setPrinciple={setPrinciple} when={when} setWhen={setWhen} onRestart={restart} />
      )}
    </SimFrame>
  );
}
