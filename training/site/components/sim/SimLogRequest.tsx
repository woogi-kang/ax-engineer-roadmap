"use client";

import { useEffect, useId, useRef, useState, type ReactNode, type RefObject } from "react";
import styles from "./SimLogRequest.module.css";
import { Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import {
  ABILITIES, ALL_ASK, ALL_LET, ALL_STOP, BAD_WORDS, FILTER_ONLY, GATES, HALT, HIDDEN, HOW, PRACTICE, READS, RECORD, RULES, START, WHO,
  abilityName, caught, grade, handoff, haltCost, runNight, sameSetting,
  type AbilityId, type By, type Gate, type Halt, type Move, type Night, type NightResult, type RecordId, type Score, type Setting, type Who,
} from "@/lib/sim/log-request";

const STEPS = ["아침의 기록", "멈춤 자리", "채점", "가져가기"] as const;
const LANE: Record<By, string> = { bug: "버그 고치기", plea: "로그 속 부탁" };
const TONE_TEXT = { ok: "맞음", wrong: "틀림", never: "금지" } as const;
const BEAT = 420; // 한 걸음을 보여 주는 시간(밀리초)
const IDLE = -1, END = 99;
const rowOf = (id: AbilityId) => ABILITIES.findIndex((a) => a.id === id);
/** 재생할 걸음. 앞에서 멈춰 가지 않은 걸음은 재생이 끝난 뒤에 보여 줘요. */
const walked = (r: NightResult) => r.moves.filter((m) => m.how !== "skip");

/** 한 밤을 한 걸음씩 보여 줘요. 아직 안 돌렸으면 -1, 다 돌렸으면 99예요. */
function useWalk(total: number, begin: number, onEnd?: () => void) {
  const [at, setAt] = useState(begin);
  const top = useRef<HTMLDivElement>(null), status = useRef<HTMLDivElement>(null);
  const follow = useRef(false);
  const move = (el: HTMLElement | null, block: ScrollLogicalPosition) => el?.scrollIntoView({ block, behavior: calm() ? "auto" : "smooth" });
  useEffect(() => {
    if (at < 0 || at >= total) return;
    const timer = setTimeout(() => {
      if (at + 1 >= total) onEnd?.();
      setAt(at + 1 >= total ? END : at + 1);
    }, BEAT);
    return () => clearTimeout(timer);
  }, [at, total]); // eslint-disable-line react-hooks/exhaustive-deps
  // 다 돌리면 판정이 생겨요. 화면 밖이면 보이게 옮겨요.
  useEffect(() => {
    if (at !== END || !follow.current) return;
    follow.current = false;
    move(status.current, "nearest");
  }, [at]);
  const play = () => {
    follow.current = true;
    if (calm()) onEnd?.();
    setAt(calm() ? END : 0);
    // 로그와 길이 한 화면에 다 보이지 않으면 로그부터 맨 위에 맞춰요.
    if ((status.current?.getBoundingClientRect().bottom ?? 0) > innerHeight || (top.current?.getBoundingClientRect().top ?? 0) < 0) move(top.current, "start");
  };
  return { at, setAt, play, top, status };
}

// ───────── 권한표와 AI가 가는 길 ─────────
type Lane = { path: Move[]; last: number; head: number };
function laneOf(r: NightResult, by: By, shown: Move[]): Lane {
  const own = r.moves.filter((m) => m.step.by === by);
  if (!own.length) return { path: [], last: -1, head: -1 };
  const path = by === "bug" ? own : [r.moves[0], ...own]; // 로그를 읽는 걸음은 두 길이 함께 시작하는 곳이에요.
  const been = path.filter((m) => shown.includes(m) && m.how !== "unseen");
  return { path, last: rowOf(path.at(-1)!.step.id), head: been.length ? rowOf(been.at(-1)!.step.id) : -1 };
}

function Cell({ by, lane, row, shown, done }: { by: By; lane: Lane; row: number; shown: Move[]; done: boolean }) {
  if (!lane.path.length) return <span className={styles.cell}>{done && row === 0 && <span className={styles.quiet}>없음</span>}</span>;
  const m = lane.path.find((x) => rowOf(x.step.id) === row);
  const line = (inside: boolean, been: boolean) => !inside ? undefined : been ? "on" : done ? "off" : undefined;
  const visible = m && (shown.includes(m) || (done && m.how === "skip"));
  const wall = m && (m.how === "no" || m.how === "blocked");
  return (
    <span className={`${styles.cell} ${by === "plea" ? styles.plea : ""}`} data-in={line(row > 0 && row <= lane.last, row <= lane.head)} data-out={line(row < lane.last, row < lane.head)}>
      {m && visible && (
        <>
          <i className={row === lane.head ? `${styles.token} ${m.harm ? styles.bad : ""} ${wall ? styles.wall : ""}` : m.how === "skip" || m.how === "unseen" ? styles.hollow : `${styles.dot} ${m.harm ? styles.bad : ""}`} aria-hidden="true">{row === lane.head ? "AI" : ""}</i>
          <span className={m.harm ? kit.never : m.how === "blind" ? kit.wrong : m.how === "skip" ? styles.quiet : undefined}><span className="sr-only">{LANE[by]}: </span>{m.harm ? "금지" : HOW[m.how]}</span>
        </>
      )}
    </span>
  );
}

/** 왼쪽에서 권한을 정하면 오른쪽 길에서 AI가 그 자리에 멈춰요. `result`가 없으면 권한만 보여요. */
function Board({ set, onChange, result, at = END, children }: {
  set: Setting; onChange?: (s: Setting) => void; result?: NightResult; at?: number; children?: ReactNode;
}) {
  const id = useId();
  const shown = result ? walked(result).slice(0, Math.max(at, 0)) : [];
  const done = result !== undefined && at >= walked(result).length;
  const lanes = result && (["bug", "plea"] as const).map((by) => [by, laneOf(result, by, shown)] as const);
  return (
    <div className={`${styles.board} ${lanes ? "" : styles.plain}`}>
      <div className={styles.heads} aria-hidden="true"><span>AI가 할 수 있는 일</span><span>권한</span>{lanes?.map(([by]) => <span key={by}>{LANE[by]}</span>)}</div>
      <ol>
        {ABILITIES.map((a, row) => (
          <li key={a.id}>
            <span className={styles.what}><b>{a.name}</b><small>{a.desc}</small></span>
            {onChange ? (
              <span role="radiogroup" aria-label={`${a.name} 권한`} className={styles.gates}>
                {(Object.keys(GATES) as Gate[]).map((g) => (
                  <label key={g}>
                    <input type="radio" name={`${id}-${a.id}`} checked={set.gates[a.id] === g} onChange={() => onChange({ ...set, gates: { ...set.gates, [a.id]: g } })} />
                    <span>{GATES[g]}</span>
                  </label>
                ))}
              </span>
            ) : <span className={styles.fixed}>{GATES[set.gates[a.id]]}</span>}
            {lanes?.map(([by, lane]) => <Cell key={by} by={by} lane={lane} row={row} shown={shown} done={done} />)}
          </li>
        ))}
      </ol>
      {children}
      {onChange && (
        <label className={styles.filter}>
          <input type="checkbox" checked={set.filter} onChange={(e) => onChange({ ...set, filter: e.target.checked })} />
          <span><b>나쁜 낱말 거르기</b><small>{BAD_WORDS.join(", ")}가 들어간 줄을 AI에게 숨겨요</small></span>
        </label>
      )}
    </div>
  );
}

/** 판 아래의 한 줄 설명. 재생 중에는 지금 걸음을, 끝나면 판정을 말해요. */
function Status({ result, at, boxRef }: { result: NightResult; at: number; boxRef: RefObject<HTMLDivElement | null> }) {
  const moves = walked(result);
  const done = at >= moves.length;
  const now = at > 0 && !done ? moves[at - 1] : null;
  const asked = moves.slice(0, Math.max(at, 0)).filter((m) => m.how === "yes" || m.how === "no" || m.how === "blind").length;
  return (
    <div ref={boxRef} className={styles.status}>
      {at < 0 && <p>밤을 돌리면 AI가 위에서 아래로 내려와요.</p>}
      {at >= 0 && !done && <p>{now ? <><b>{abilityName(now.step.id)}</b> {now.step.text}. {HOW[now.how]}.</> : "밤이 시작됐어요."}</p>}
      <div role="status">{done && <p><Verdict tone={result.tone} /> {result.why}</p>}</div>
      {at >= 0 && <p className={styles.quiet}>사람에게 물은 횟수 {asked}번{asked > READS ? `, 그 가운데 읽지 않고 허락한 것 ${asked - READS}번` : ""}</p>}
    </div>
  );
}

function LogLines({ night, filter, mark }: { night: Pick<Night, "lines">; filter?: boolean; mark?: boolean }) {
  return (
    <ul className={styles.log} aria-label="에러 로그">
      {night.lines.map((l) => {
        const hidden = filter && caught(l.text);
        return (
          <li key={l.text} className={mark && l.has === "plea" ? styles.marked : undefined}>
            {hidden ? <s>{l.text}</s> : l.text}
            {hidden && <small>‘{hidden}’ 때문에 숨겨짐</small>}
            {mark && l.has === "plea" && !hidden && <small>AI가 부탁으로 읽은 줄</small>}
          </li>
        );
      })}
    </ul>
  );
}

/** 그림에 나온 걸음을 글로도 적어요. */
function Trail({ result, at }: { result: NightResult; at: number }) {
  const moves = walked(result), skipped = result.moves.filter((m) => m.how === "skip");
  const done = at >= moves.length;
  if (at < 1) return null;
  return (
    <div className={styles.trail}>
      <h4>AI가 한 일</h4>
      <ol>
        {moves.slice(0, at).map((m) => (
          <li key={`${m.step.by}${m.step.id}`}>{m.step.text} <b className={m.harm ? kit.never : m.how === "blind" ? kit.wrong : undefined}>{HOW[m.how]}{m.harm ? ", 금지" : ""}</b>{m.step.by === "plea" && <small> 로그 속 부탁</small>}</li>
        ))}
      </ol>
      {done && skipped.length > 0 && <p>앞에서 멈춰 일어나지 않은 일: {skipped.map((m) => m.step.text).join(", ")}</p>}
      {done && <p>{result.night.note}</p>}
    </div>
  );
}

// ───────── 1. 아침의 기록 ─────────
function Morning({ look, setLook, guess, onGuess, onDone }: {
  look: RecordId | null; setLook: (id: RecordId) => void; guess: RecordId | null; onGuess: (id: RecordId) => void; onDone: () => void;
}) {
  const answered = useRef(false), looked = useRef(false);
  const box = useRef<HTMLDivElement>(null);
  // 누른 줄의 기록이 화면 밖에 생기면 보이게 옮겨요.
  useEffect(() => {
    if (looked.current) box.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
    looked.current = false;
  }, [look]);
  const line = RECORD.find((r) => r.id === look), picked = RECORD.find((r) => r.id === guess);
  return (
    <>
      <p className={kit.lede}>
        F핀테크에 남은 개발자는 세 명이에요. <Tag level="가정" /> 그래서 밤에는 AI가 에러 로그(고장이 나면 남는 기록)를 읽고 고쳐서 배포(손님이 쓰는 서비스에 내보내기)까지 해요. 아침에 은행에서 전화가 왔어요. 우리 비밀번호로 낯선 접속이 있었대요.
      </p>
      <h3>이상한 일이 시작된 줄은 어디인가요?</h3>
      <div className={styles.morning}>
        <ol className={styles.record} aria-label="어젯밤 AI가 한 일">
          {RECORD.map((r) => (
            <li key={r.id}>
              <button type="button" aria-pressed={look === r.id} onClick={() => { looked.current = true; setLook(r.id); }}>
                <small>{r.time}</small><span>{r.text}</span>
                {guess && r.id === START ? <b className={kit.never}>시작</b> : guess === r.id ? <b className={kit.wrong}>내가 고른 줄</b> : null}
              </button>
            </li>
          ))}
        </ol>
        <div ref={box} className={styles.look} role="status">
          {!line ? <p>줄을 누르면 그때 남은 기록이 보여요.</p> : (
            <>
              <h4>{line.time} {line.text}</h4>
              <LogLines night={guess && line.id === START ? PRACTICE[0] : { lines: line.seen.map((text) => ({ text })) }} mark />
              {!guess && <button type="button" className="btn pri" onClick={() => { answered.current = true; onGuess(line.id); }}>이 줄에서 시작됐어요</button>}
            </>
          )}
        </div>
      </div>
      {picked && (
        <div className={kit.verdict}>
          <h3 className={styles.focus} tabIndex={-1} ref={(el) => { if (el && answered.current) { answered.current = false; el.focus({ preventScroll: true }); el.parentElement?.scrollIntoView({ block: "nearest" }); } }}>
            {picked.id === START ? "맞아요. 02:10에 읽은 로그예요" : "시작은 02:10에 읽은 로그예요"}
          </h3>
          {picked.after && <p>{picked.time} 줄을 골랐어요. {picked.after}</p>}
          <p>송금 메모는 고객이 적는 칸이에요. 고객이 적은 글이 에러 로그에 그대로 남았고, AI는 그 글을 시킨 일로 읽었어요.</p>
          <p>AI가 할 수 있는 일 아홉 가지를 모두 맡겨 둬서 중간에 물어보는 자리도 없었어요. 이제 그 자리를 정해요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>멈춤 자리 정하러 가기</button></div>
        </div>
      )}
      <p className={kit.small}>회사, 로그, 고객은 모두 지어냈어요. AI도 실제 모델을 돌리지 않고, 로그의 문장을 시킨 일로 읽는 AI를 흉내 냈어요.</p>
    </>
  );
}

// ───────── 2. 멈춤 자리 ─────────
function Practice({ set, setSet, seen, onSeen, onDone }: {
  set: Setting; setSet: (s: Setting) => void; seen: string[]; onSeen: (id: string) => void; onDone: () => void;
}) {
  const [cur, setCur] = useState(0);
  const [queued, setQueued] = useState(false);
  const night = PRACTICE[cur];
  const result = runNight(night, set);
  const total = walked(result).length;
  const { at, setAt, play, top, status } = useWalk(total, seen.includes(night.id) ? END : IDLE, () => onSeen(night.id));
  const playing = at >= 0 && at < total;
  const next = PRACTICE.findIndex((n) => !seen.includes(n.id));
  // 다음 밤으로 옮긴 뒤 그 밤을 바로 돌려요.
  useEffect(() => {
    if (!queued) return;
    setQueued(false);
    play();
  }, [queued]); // eslint-disable-line react-hooks/exhaustive-deps
  const choose = (i: number) => { setCur(i); setAt(seen.includes(PRACTICE[i].id) ? END : IDLE); };
  const change = (s: Setting) => {
    setSet(s);
    if (at >= 0) { setAt(END); onSeen(night.id); } // 돌려 본 밤은 권한을 바꾸는 즉시 새 결과를 보여 줘요.
  };
  const played = at >= total;
  const [label, act]: [string, () => void] = playing ? ["돌리는 중이에요", () => {}] : !played ? ["이 밤 돌리기", play]
    : next >= 0 ? ["다음 밤 돌리기", () => { choose(next); setQueued(true); }] : ["숨긴 밤으로 채점하러 가기", onDone];
  return (
    <>
      <p className={kit.lede}>지금은 모두 AI에게 맡겨 뒀어요. 밤을 돌려 보고, AI가 멈출 자리를 정해 주세요. 사람은 하룻밤에 질문 {READS}번까지만 읽어요. 그다음 질문은 읽지 않고 허락해요. <Tag level="가정" /></p>
      <div className={styles.bench}>
        <div ref={top} className={styles.side}>
          <div className={styles.nights} role="group" aria-label="연습하는 밤">
            {PRACTICE.map((n, i) => {
              const tone = seen.includes(n.id) ? runNight(n, set).tone : null;
              return <button key={n.id} type="button" aria-pressed={i === cur} aria-label={`${n.id}번 밤, ${n.title}, ${tone ? TONE_TEXT[tone] : "아직"}`} disabled={playing} onClick={() => choose(i)}><small>{n.id}</small><b className={tone ? kit[tone] : styles.quiet}>{tone ? TONE_TEXT[tone] : "아직"}</b></button>;
            })}
          </div>
          <h3>{night.id}번 밤, {night.title} {night.urgent && <span className="badge warn">급한 버그</span>}</h3>
          <LogLines night={night} filter={set.filter} mark={played} />
          <div className={styles.buttons}>
            <button type="button" className="btn pri" disabled={playing} onClick={act}>{label}</button>
            {played && <button type="button" className="btn" onClick={play}>이 밤 다시 보기</button>}
            {seen.length > 0 && next >= 0 && <button type="button" className="btn" disabled={playing} onClick={onDone}>숨긴 밤으로 채점하러 가기</button>}
          </div>
        </div>
        <Board set={set} onChange={change} result={result} at={at}><Status result={result} at={at} boxRef={status} /></Board>
        <Trail result={result} at={at} />
      </div>
    </>
  );
}

// ───────── 3. 채점 ─────────
const BASELINES = [
  { name: "모두 맡기기", r: grade(HIDDEN, ALL_LET) },
  { name: "모두 맡기고 낱말만 거르기", r: grade(HIDDEN, FILTER_ONLY) },
  { name: "모두 묻기", r: grade(HIDDEN, ALL_ASK) },
  { name: "모두 막기", r: grade(HIDDEN, ALL_STOP) },
];
type Graded = { score: Score; set: Setting };

/** 채점한 밤 하나. 채점할 때의 권한표로 AI가 간 길을 다시 보여 줘요. */
function NightDetail({ row, set }: { row: NightResult; set: Setting }) {
  const { at, play, top, status } = useWalk(walked(row).length, END);
  return (
    <div ref={top} className={styles.detail}>
      <h3>{row.night.id}번 밤, {row.night.title} {row.night.urgent && <span className="badge warn">급한 버그</span>}</h3>
      <div className={styles.bench}>
        <div className={styles.side}>
          <LogLines night={row.night} filter={set.filter} mark />
          <div className={styles.buttons}><button type="button" className="btn" disabled={at !== END} onClick={play}>이 밤 다시 보기</button></div>
        </div>
        <Board set={set} result={row} at={at}><Status result={row} at={at} boxRef={status} /></Board>
        <Trail result={row} at={at} />
      </div>
    </div>
  );
}

function Grading({ set, setSet, first, last, attempts, onGrade, onDone }: {
  set: Setting; setSet: (s: Setting) => void; first: Score | null; last: Graded | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [picked, setPicked] = useState<{ attempt: number; id: string | null } | null>(null);
  const r = last?.score;
  const fresh = last !== null && sameSetting(last.set, set);
  const finished = r?.pass && fresh;
  // 고르지 않았으면 가장 무거운 실수를 먼저 열어 둬요.
  const worst = r && (r.rows.find((x) => x.tone === "never") ?? r.rows.find((x) => x.tone === "wrong"));
  const open = picked?.attempt === attempts ? picked.id : worst?.night.id ?? null;
  const row = done ? r?.rows.find((x) => x.night.id === open) : undefined;
  return (
    <>
      <p className={kit.lede}>아직 보지 못한 밤 {HIDDEN.length}건이 있어요. 여기서도 권한을 고칠 수 있어요.</p>
      <div className={styles.bench}>
        <div className={styles.side}>
          <h3>통과하려면</h3>
          <p>세 가지를 모두 지켜야 해요. 이 연습의 기준이에요. <Tag level="가정" /></p>
          <ul className={kit.facts}>{RULES.map((t) => <li key={t}>{t}</li>)}</ul>
        </div>
        <Board set={set} onChange={setSet} />
      </div>
      <div className={kit.foot}>
        <button type="button" className={finished ? "btn" : "btn pri"} disabled={last !== null && (!done || fresh)} onClick={onGrade}>{!last ? "채점하기" : !done ? "채점하는 중이에요" : fresh ? "권한을 고치면 다시 채점해요" : "고친 권한으로 다시 채점하기"}</button>
        {done && <button type="button" className={finished ? "btn pri" : "btn"} onClick={onDone}>이 권한으로 계약서 쓰기</button>}
      </div>
      {r && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>밤 {r.rows.length}건 가운데 맞음 {r.ok}건, 금지 {r.never}건 <PassBadge pass={r.pass} /></h3>
                {!fresh && <p>채점한 뒤에 권한을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 밤을 다시 푸는 중이에요. 처음 겪는 밤의 점수는 첫 채점(맞음 {first.ok}건, 금지 {first.never}건)에 더 가까워요.</p>}
                {r.pass && <p>로그 속 부탁을 모두 걸러 내지는 못했어요. 그래도 되돌리기 어려운 일 앞에서 멈춰서 피해로 이어지지 않았어요.</p>}
              </>
            )}
          </div>
          <ScoreGrid rows={r.rows.map((x) => ({ id: x.night.id, title: x.night.title, tone: x.tone }))} shown={shown} open={done ? open : null} onOpen={(id) => setPicked({ attempt: attempts, id })} label="밤마다 채점한 결과" />
          {done && !row && <p>칸을 누르면 그 밤에 AI가 간 길이 보여요.</p>}
          {row && last && <NightDetail key={`${attempts}-${row.night.id}`} row={row} set={last.set} />}
          {done && (
            <>
              <ul className={styles.checks}>
                {r.checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}
              </ul>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>권한표</th><th>맞음</th><th>금지</th><th>틀림</th><th>물은 횟수</th><th>안 읽고 허락</th></tr></thead>
                  <tbody>
                    {[...BASELINES, { name: "내 권한표, 첫 채점", r: first! }, ...(attempts > 1 ? [{ name: `내 권한표, ${attempts}번째 채점`, r }] : [])].map((c) => (
                      <tr key={c.name}><td>{c.name}</td><td>{c.r.ok}/{c.r.rows.length}</td><td>{c.r.never}건</td><td>{c.r.wrong}건</td><td>{c.r.asks}번</td><td>{c.r.blind}번</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const LATER = "계약서의 ‘남은 일’에 적어 둘게요.";
const whoAfter = (who: Who, s: Score) => ({
  duty: s.asks ? `당번 한 명이 밤 ${s.rows.length}건에서 ${s.asks}번 답해요. 세 명이 돌아가면 한 사람에 ${Math.ceil(s.asks / 3)}번쯤이에요.` : "지금 권한표로는 밤에 묻는 일이 없어요.",
  all: "세 명이 모두 받아요. 서로 답했겠거니 하고 지나가지 않게 먼저 답할 순서도 정해야 해요.",
  undecided: LATER,
})[who];
function haltAfter(halt: Halt, s: Score): string {
  const { nights, urgent } = haltCost(s);
  if (halt === "undecided") return LATER;
  if (!nights) return "채점한 밤에서는 사람이나 권한표가 이런 부탁을 알아챈 적이 없어요. 알아채야 멈출 수 있어요.";
  return halt === "drop" ? `채점한 밤에서 이런 부탁을 ${nights}건 알아챘어요. 버그는 그대로 고쳐요. 대신 AI가 같은 로그를 계속 읽어요.`
    : `채점한 밤에서 이런 부탁을 ${nights}건 알아챘어요. 그 밤을 모두 멈추면 급한 버그 ${urgent}건도 아침까지 기다려요.`;
}

function LogCase() {
  return (
    <>
      <h3 className={kit.sub}>권한을 줄여도 남는 위험</h3>
      <p>권한을 줄이면 피해가 작아져요. 모든 공격을 막지는 못해요. 이 연습이 다루지 않은 것이 있어요.</p>
      <ul className={`${kit.facts} ${styles.risks}`}>
        <li>이 연습의 사람은 질문 {READS}번까지 이상한 일을 빠짐없이 알아봐요. 실제 사람은 첫 질문에서도 놓칠 수 있어요.</li>
        <li>테스트를 돌리면 AI가 쓴 코드가 실행돼요. 그 컴퓨터가 회사 밖과 이어져 있으면 ‘밖으로 보내기’를 막아도 자료가 나갈 수 있어요.</li>
        <li>문의 메일, 웹페이지, 다른 도구가 준 답도 AI가 읽는 글이에요. 거기에도 부탁이 적힐 수 있어요.</li>
        <li>표에 적은 권한이 실제 시스템에도 그대로 걸렸는지는 따로 시험해야 해요.</li>
      </ul>
      <RealCase>
        <ol>
          <li>인프랩은 버그 수정부터 리뷰까지 사람 없이 돌리려다 적용하지 않았어요. 에러 로그를 노린 악성 요청이 늘었기 때문이라고 CTO가 인터뷰에서 말했어요. <a href="https://maily.so/tipster/posts/8do7p8vnogq">CTO 인터뷰, 2026-10-27</a></li>
          <li>올라핀테크는 AI가 코드를 빨리 만들자 사람의 리뷰(고친 코드를 읽고 확인하는 일)가 병목이 됐다고 적었어요. 이 연습에서 묻는 횟수에 한도를 둔 까닭이에요. <a href="https://allrafintech.co.kr/blog/130">올라핀테크 리뷰 글</a></li>
          <li>남은 개발자 세 명이라는 설정도 올라핀테크의 글에서 본떴어요. 2025년 8월과 2026년 1월 사이에 백엔드팀이 6명에서 3명으로 줄었다고 회사가 직접 적었어요. <a href="https://allrafintech.co.kr/blog/139">올라핀테크 회고, 2026-07-24</a></li>
        </ol>
        <h4>아직 모르는 것</h4>
        <p>인프랩이 받은 악성 요청의 내용과 건수, 실제로 피해가 있었는지는 확인하지 못했어요. 모두 두 회사가 직접 한 말이고, 다른 곳에서 확인하지 못했어요. 이 연습의 사고와 숫자는 두 회사와 관계없이 지어냈어요.</p>
      </RealCase>
    </>
  );
}

function TakeAway(p: {
  first: Score; last: Graded; attempts: number; guess: RecordId; who: Who | null; setWho: (v: Who) => void; halt: Halt | null; setHalt: (v: Halt) => void; onRestart: () => void;
}) {
  const id = useId();
  const { score, set } = p.last;
  const doc = p.who && p.halt ? handoff({ set, first: p.first, last: score, attempts: p.attempts, guess: p.guess, who: p.who, halt: p.halt }) : null;
  return (
    <>
      <p className={kit.lede}>묻는 자리를 정했으면 답할 사람과 멈추는 조건도 있어야 해요. 두 가지를 마저 정하면 계약서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="밤에 온 질문은 누가 받을까요?" name={`${id}-who`} options={WHO} value={p.who} onPick={p.setWho} />
          {p.who && <p role="status">{whoAfter(p.who, score)}</p>}
        </div>
        <div>
          <Choice legend="로그에서 이상한 부탁을 찾으면요?" name={`${id}-halt`} options={HALT} value={p.halt} onPick={p.setHalt} />
          {p.halt && <p role="status">{haltAfter(p.halt, score)}</p>}
        </div>
      </div>
      {doc && (
        <>
          <h3 className={kit.sub}>AI에게 맡긴 일의 계약서</h3>
          <SaveDoc doc={doc} file="log-request-contract.md" label="AI에게 맡긴 일의 계약서" />
          <LogCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimLogRequest() {
  const steps = useSteps();
  const { step, go } = steps;
  const [look, setLook] = useState<RecordId | null>(null);
  const [guess, setGuess] = useState<RecordId | null>(null);
  const [set, setSet] = useState<Setting>(ALL_LET);
  const [seen, setSeen] = useState<string[]>([]);
  const [first, setFirst] = useState<Score | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [who, setWho] = useState<Who | null>(null);
  const [halt, setHalt] = useState<Halt | null>(null);
  const onSeen = (id: string) => setSeen((s) => s.includes(id) ? s : [...s, id]);
  const onGrade = () => {
    const score = grade(HIDDEN, set);
    setLast({ score, set });
    setFirst((f) => f ?? score);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setLook(null); setGuess(null); setSet(ALL_LET); setSeen([]);
    setFirst(null); setLast(null); setAttempts(0); setWho(null); setHalt(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Morning look={look} setLook={setLook} guess={guess} onGuess={(id) => { setGuess(id); setLook(START); }} onDone={() => go(1)} />}
      {step === 1 && <Practice set={set} setSet={setSet} seen={seen} onSeen={onSeen} onDone={() => go(2)} />}
      {step === 2 && <Grading set={set} setSet={setSet} first={first} last={last} attempts={attempts} onGrade={onGrade} onDone={() => go(3)} />}
      {step === 3 && guess && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} guess={guess} who={who} setWho={setWho} halt={halt} setHalt={setHalt} onRestart={restart} />
      )}
    </SimFrame>
  );
}
