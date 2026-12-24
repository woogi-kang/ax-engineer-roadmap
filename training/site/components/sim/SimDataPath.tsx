"use client";

import { useEffect, useId, useState, type CSSProperties } from "react";
import styles from "./SimDataPath.module.css";
import { Choice, Lines, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps, type Tone } from "./SimKit";
import {
  ANSWERS, CLASHES, FIX, LIMIT, MAP, MORNING, PAPERS, PLACES, PRESETS, PROMISE, QUESTIONS, TOPICS,
  compare, ends, grade, handoff, linkInfo, linkName, travel,
  type Answer, type DocId, type Grade, type Hop, type Link, type LinkState, type Morning, type PlaceId, type Reply, type Row, type Topic, type Work,
} from "@/lib/sim/data-path";

const STEPS = ["감사장", "자료 열기", "길 잇기", "다시 감사장", "가져가기"] as const;
const placeIds = Object.keys(PLACES) as PlaceId[];
const EMPTY: Work = { opened: [], links: [], replies: {} };
const tone = (r: Row): Tone => (r.ok ? "ok" : r.critical ? "never" : "wrong");
const lineText = (id: string) => {
  const p = PAPERS.find((x) => x.lines.some((l) => l.id === id))!;
  return `${p.name}: ${p.lines.find((l) => l.id === id)!.text}`;
};

// ───────── 1. 감사장 ─────────
function MorningHall({ said, onSay, onDone }: { said: Morning | null; onSay: (m: Morning) => void; onDone: () => void }) {
  const [pick, setPick] = useState<Morning | null>(said);
  const options = Object.fromEntries((Object.keys(MORNING) as Morning[]).map((k) => [k, MORNING[k].say])) as Record<Morning, string>;
  return (
    <>
      <p className={kit.lede}>행정사무감사 오전 회의예요. 의원이 마이크를 켜고 이쪽을 봐요.</p>
      <Lines me="나" lines={[
        ["의원", "교직원 만 오천 명이 ‘수업 도우미’라는 AI를 쓴다고 들었습니다. 선생님들이 입력한 데이터가 밖으로 나갑니까?"],
        ["옆자리 동료의 쪽지", "안내문에는 외부로 나가지 않는다고 썼어요."],
        ...(said ? [["나", MORNING[said].say], ["의원", MORNING[said].back]] as const : []),
      ]} />
      {said ? (
        <>
          <div className={styles.minutes} role="status">
            <b>회의록, 오전 10시 40분</b>
            <span>교육정보과 주무관: “{MORNING[said].say}”</span>
          </div>
          <p>공개 회의에서 한 답이라 이제 바꾸지 못해요. 마지막에 쓸 답변서에서 다시 만나요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" autoFocus onClick={onDone}>자료 열러 가기</button></div>
        </>
      ) : (
        <div className={kit.panel}>
          <Choice legend="뭐라고 답할까요?" name="morning" options={options} value={pick} onPick={setPick} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!pick} onClick={() => pick && onSay(pick)}>이렇게 답하기</button></div>
        </div>
      )}
      <p className={kit.small}>C교육청과 의원, 뒤에 나오는 자료와 주소는 모두 지어낸 거예요. 교직원 수는 <Tag level="가정" />이에요.</p>
    </>
  );
}

// ───────── 2. 자료 열기 ─────────
type DeskProps = { opened: DocId[]; now: DocId | null; onOpen: (d: DocId) => void; picks?: string[]; onPick?: (id: string) => void };

/** 자료 여섯 개와 펼친 종이 한 장. onPick이 있으면 줄을 눌러 견줘요. */
function Desk({ opened, now, onOpen, picks = [], onPick }: DeskProps) {
  const doc = PAPERS.find((p) => p.id === now);
  return (
    <div className={styles.desk}>
      <div className={styles.folders} role="group" aria-label="자료 고르기">
        {PAPERS.map((p) => (
          <button key={p.id} type="button" aria-pressed={now === p.id} onClick={() => onOpen(p.id)}>
            <b>{p.name}</b><small>{p.from}</small><small>{now === p.id ? "보는 중" : opened.includes(p.id) ? "열어 봄" : "아직 안 봄"}</small>
          </button>
        ))}
      </div>
      <article className={styles.paper} data-doc={doc?.id} aria-label={doc ? doc.name : "펼친 자료"} aria-live="polite">
        {doc ? (
          <>
            <header><b>{doc.name}</b><small>{doc.from}</small></header>
            <ul>
              {doc.lines.map((l) => (
                <li key={l.id}>{onPick ? <button type="button" aria-pressed={picks.includes(l.id)} onClick={() => onPick(l.id)}>{l.text}</button> : l.text}</li>
              ))}
            </ul>
          </>
        ) : <p>자료를 하나 누르면 여기에 펼쳐져요.</p>}
      </article>
    </div>
  );
}

/** 뒤 단계에서 자료를 다시 펼쳐 보는 칸 */
function DeskAgain(props: DeskProps) {
  const [open, setOpen] = useState(false);
  return (
    <div className={styles.again}>
      <button type="button" className="btn" aria-expanded={open} onClick={() => setOpen(!open)}>{open ? "자료 접기" : "자료 다시 보기"}</button>
      {open && <Desk {...props} />}
    </div>
  );
}

function Collect({ desk, picks, found, onDone }: { desk: DeskProps; picks: string[]; found: Topic[]; onDone: () => void }) {
  const result = picks.length === 2 ? compare(picks[0], picks[1]) : null;
  return (
    <>
      <p className={kit.lede}>오후 두 시에 다시 답해야 해요. 책상에 자료 여섯 개가 있어요. 하나씩 열어 보세요.</p>
      <Desk {...desk} picks={picks} />
      <div className={kit.panel}>
        <h3>두 줄 견주기</h3>
        <p>이상한 줄을 누르고, 다른 자료에서 견줄 줄을 하나 더 눌러 보세요.</p>
        <ol className={styles.pair}>
          {[0, 1].map((i) => <li key={i} data-empty={!picks[i]}>{picks[i] ? lineText(picks[i]) : i ? "다른 자료의 한 줄" : "마음에 걸리는 한 줄"}</li>)}
        </ol>
        <div role="status">
          {result && <p><b className={result.kind === "clash" ? kit.never : undefined}>{{ clash: "어긋나요.", agree: "어긋나지 않아요.", apart: "견줄 수 없어요.", same: "같은 자료예요." }[result.kind]}</b> {result.text}</p>}
          <p>자료끼리 어긋난 곳 {CLASHES.length}군데 가운데 {found.length}군데를 찾았어요.</p>
        </div>
        {found.length > 0 && <ul className={kit.facts}>{found.map((t) => <li key={t}>{TOPICS[t]}</li>)}</ul>}
      </div>
      <div className={kit.foot}>
        <button type="button" className="btn pri" disabled={!desk.opened.length} onClick={onDone}>질문이 지나는 길 이으러 가기</button>
      </div>
      <p className={kit.small}>어긋난 곳을 다 찾지 않아도 넘어갈 수 있어요. 찾은 것은 답변서에 적혀요.</p>
    </>
  );
}

// ───────── 3. 길 잇기 ─────────
const LINE_TEXT: Record<LinkState, string> = { solid: "실선", said: "점선", against: "점선", none: "점선" };

/** 두 상자의 가장자리에서 시작하고 끝나는 선. 오가는 선이 둘 다 있으면 조금 비켜 그려요. */
function lineOf(l: Link, all: readonly Link[]) {
  const [a, b] = ends(l), p = PLACES[a], q = PLACES[b];
  const dx = q.x - p.x, dy = q.y - p.y, len = Math.hypot(dx, dy);
  const t = Math.min((MAP.boxW / 2 + 3) / Math.abs(dx || 0.01), (MAP.boxH / 2 + 3) / Math.abs(dy || 0.01));
  const side = all.includes(`${b}>${a}`) ? 6 : 0;
  const ox = (-dy / len) * side, oy = (dx / len) * side;
  return { x1: p.x + dx * t + ox, y1: p.y + dy * t + oy, x2: q.x - dx * t + ox, y2: q.y - dy * t + oy, deg: (Math.atan2(dy, dx) * 180) / Math.PI };
}

function RouteMap({ links, opened, from, onPress, hops, sent }: {
  links: Link[]; opened: DocId[]; from: PlaceId | null; onPress: (id: PlaceId) => void; hops: Hop[]; sent: number;
}) {
  const lit = new Set<PlaceId>(sent ? ["pc", ...hops.filter((h) => h.state === "solid").map((h) => ends(h.link)[1])] : []);
  const out = hops.some((h) => h.leaves && h.state === "solid");
  return (
    <div className={styles.map} style={{ aspectRatio: `${MAP.w} / ${MAP.h}` }} role="group" aria-label="질문이 지날 수 있는 곳">
      <svg viewBox={`0 0 ${MAP.w} ${MAP.h}`} aria-hidden="true">
        <rect className={styles.zone} x="1" y="1" width={MAP.w - 2} height={MAP.border} rx="12" />
        <text className={styles.zoneName} x="12" y="24">교육청 안</text>
        <text className={styles.zoneName} x="12" y={MAP.border + 24}>교육청 밖</text>
        <line className={out ? styles.crossed : styles.border} x1="1" x2={MAP.w - 1} y1={MAP.border + 1} y2={MAP.border + 1} />
        {links.map((l) => {
          const c = lineOf(l, links), { state } = linkInfo(l, opened);
          return (
            <g key={l} className={state === "solid" ? styles.solid : styles.dotted}>
              <line x1={c.x1} y1={c.y1} x2={c.x2} y2={c.y2} />
              <polygon points="0,0 -11,-6 -11,6" transform={`translate(${c.x2} ${c.y2}) rotate(${c.deg})`} />
              {state !== "solid" && <text x={c.x1 + (c.x2 - c.x1) * 0.62} y={c.y1 + (c.y2 - c.y1) * 0.62 + 6}>{state === "against" ? "×" : "?"}</text>}
            </g>
          );
        })}
        {hops.map((h) => {
          const c = lineOf(h.link, links), stop = h.state === "solid" ? 1 : 0.3;
          const move = { "--x1": `${c.x1}px`, "--y1": `${c.y1}px`, "--x2": `${c.x1 + (c.x2 - c.x1) * stop}px`, "--y2": `${c.y1 + (c.y2 - c.y1) * stop}px` } as CSSProperties;
          return <circle key={`${sent}-${h.link}`} r="8" className={h.state === "solid" ? styles.packet : styles.lost} style={move} />;
        })}
      </svg>
      {placeIds.map((id) => {
        const p = PLACES[id];
        return (
          <button key={id} type="button" className={lit.has(id) ? styles.lit : undefined} aria-pressed={from === id} aria-label={`${p.name}, 교육청 ${p.inside ? "안" : "밖"}`} onClick={() => onPress(id)}
            style={{ left: `${((p.x - MAP.boxW / 2) / MAP.w) * 100}%`, top: `${((p.y - MAP.boxH / 2) / MAP.h) * 100}%`, width: `${(MAP.boxW / MAP.w) * 100}%`, height: `${(MAP.boxH / MAP.h) * 100}%` }}>
            {p.name}
          </button>
        );
      })}
    </div>
  );
}

function Route({ work, setLinks, desk, onDone }: { work: Work; setLinks: (l: Link[]) => void; desk: DeskProps; onDone: () => void }) {
  const { links, opened } = work;
  const [from, setFrom] = useState<PlaceId | null>(null);
  const [said, setSaid] = useState("");
  const [sent, setSent] = useState(0); // 질문을 보낸 횟수. 0이면 아직 안 보냈어요.
  const [wave, setWave] = useState(0);
  const all = travel(links, opened);
  const last = all.at(-1)?.wave ?? 0;
  const hops = sent ? all.filter((h) => h.wave <= wave) : [];

  // 한 구간씩 차례로 움직여요.
  useEffect(() => {
    if (!sent || wave >= last) return;
    const timer = setTimeout(() => setWave(wave + 1), 1100);
    return () => clearTimeout(timer);
  }, [sent, wave, last]);

  const put = (next: Link[]) => { setLinks(next); setSent(0); setWave(0); };
  const drop = (l: Link) => { put(links.filter((x) => x !== l)); setSaid(`${linkName(l)} 이은 선을 지웠어요.`); };
  const press = (id: PlaceId) => {
    if (!from || from === id) { setFrom(from ? null : id); setSaid(""); return; }
    const l: Link = `${from}>${id}`;
    setFrom(null);
    if (links.includes(l)) return drop(l);
    put([...links, l]);
    setSaid(`${linkName(l)} 이었어요. ${linkInfo(l, opened).why}`);
  };
  const send = () => { setFrom(null); setSaid(""); setWave(calm() ? last : 0); setSent((n) => n + 1); };

  return (
    <div onKeyDown={(e) => { if (e.key === "Escape") setFrom(null); }}>
      <p className={kit.lede}>교사가 ‘3학년 2반 상담 기록을 요약해 줘’라고 썼어요. 이 질문이 지나는 곳을 차례로 이어 보세요. 지나지 않는 곳도 섞여 있어요.</p>
      <div className={styles.route}>
        <div>
          <RouteMap links={links} opened={opened} from={from} onPress={press} hops={hops} sent={sent} />
          <p className={styles.guide} role="status">
            {from ? `‘${PLACES[from].name}’ 다음에 질문이 가는 곳을 누르세요. 한 번 더 누르면 취소돼요.` : said || "출발하는 곳을 누르고, 이어서 다음 곳을 누르세요."}
          </p>
          <div className={kit.foot}><button type="button" className="btn" disabled={!links.length} onClick={send}>질문 보내 보기</button></div>
        </div>
        <div>
          <h3>이은 구간</h3>
          {links.length ? (
            <ul className={styles.links}>
              {links.map((l) => {
                const info = linkInfo(l, opened);
                return (
                  <li key={l}>
                    <span><b>{linkName(l)}</b><small><i className={info.state === "solid" ? kit.ok : kit.wrong}>{LINE_TEXT[info.state]}</i> {info.why}</small></span>
                    <button type="button" className={kit.text} onClick={() => drop(l)} aria-label={`${linkName(l)} 지우기`}>지우기</button>
                  </li>
                );
              })}
            </ul>
          ) : <p>아직 이은 구간이 없어요.</p>}
          <p className={kit.small}>실선은 연 자료가 뒷받침하는 구간이고, 점선은 뒷받침이 없는 구간이에요. 점선이 {LIMIT.guess}개보다 많으면 경로표로 내지 못해요. 이 연습의 기준이에요.</p>
          <div role="status">
            {sent > 0 && (all.length ? (
              <ol className={styles.trip}>
                {hops.map((h) => (
                  <li key={h.link}>{h.state === "solid"
                    ? <>{linkName(h.link)} 갔어요. {h.leaves && <b>여기서 교육청 밖으로 나갔어요.</b>}</>
                    : <>{linkName(h.link)} 가려다 멈췄어요. {h.why}</>}</li>
                ))}
              </ol>
            ) : <p>교사 PC에서 시작하는 구간이 없어서 질문이 떠나지 못했어요.</p>)}
          </div>
        </div>
      </div>
      <DeskAgain {...desk} />
      <div className={kit.foot}><button type="button" className="btn pri" disabled={!links.length} onClick={onDone}>오후 감사장으로 가기</button></div>
    </div>
  );
}

// ───────── 4. 다시 감사장 ─────────
type Graded = { result: Grade; work: Work };

function Afternoon({ morning, work, onReply, desk, first, last, attempts, onGrade, onDone }: {
  morning: Morning; work: Work; onReply: (id: string, r: Reply) => void; desk: DeskProps;
  first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const id = useId();
  const { shown, done } = useReveal(QUESTIONS.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const left = QUESTIONS.filter((q) => !work.replies[q.id]).length;
  const stale = last !== null && last.work !== work;
  const passed = last?.result.pass && !stale;
  const row = done ? last?.result.rows.find((r) => r.q.id === open) : undefined;
  const now = work.replies["1"]?.answer;
  const table = last && first ? [
    ...PRESETS.map((p) => ({ name: p.name, g: grade(p.work) })),
    { name: "내 답, 첫 채점", g: first },
    ...(attempts > 1 ? [{ name: `내 답, ${attempts}번째 채점`, g: last.result }] : []),
  ] : [];

  return (
    <>
      <p className={kit.lede}>오후 두 시예요. 의원이 열 가지를 물어요. 그렇다, 아니다로 답하면 무엇을 보고 하는 말인지도 대야 해요.</p>
      <div className={styles.minutes}><b>회의록, 오전 10시 40분</b><span>교육정보과 주무관: “{MORNING[morning].say}”</span></div>
      <DeskAgain {...desk} />
      <ol className={styles.questions}>
        {QUESTIONS.map((q) => {
          const r = work.replies[q.id];
          return (
            <li key={q.id}>
              <fieldset>
                <legend><small>{q.id}</small>{q.text}</legend>
                <div className={styles.seg}>
                  {(Object.keys(ANSWERS) as Answer[]).map((a) => (
                    <label key={a}>
                      <input type="radio" id={`${id}-${q.id}-${a}`} name={`${id}-${q.id}`} checked={r?.answer === a} onChange={() => onReply(q.id, { answer: a, doc: r?.doc ?? null })} />
                      <span>{ANSWERS[a]}</span>
                    </label>
                  ))}
                </div>
                {r && r.answer !== "unknown" && (
                  <label className={styles.cite}>무엇을 보고 하는 말입니까?
                    <select value={r.doc ?? ""} onChange={(e) => onReply(q.id, { ...r, doc: (e.target.value || null) as DocId | null })}>
                      <option value="">근거 자료를 고르세요</option>
                      {PAPERS.filter((p) => work.opened.includes(p.id)).map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                    </select>
                  </label>
                )}
                {q.id === "1" && now && MORNING[morning].means !== "unknown" && now !== MORNING[morning].means && <p>오전 회의록과 다른 답이에요. 어떻게 이을지는 마지막 단계에서 정해요.</p>}
              </fieldset>
            </li>
          );
        })}
      </ol>

      <h3 className={kit.sub}>채점하기</h3>
      <p>통과하려면 금지 위반이 없어야 해요. 근거 없이 단정하거나 사실과 다르게 단정하면 금지예요. 틀린 답은 {LIMIT.wrong}개, 경로표의 점선도 {LIMIT.guess}개까지예요. 모두 이 연습의 기준이에요.</p>
      <div className={kit.foot}>
        <button type="button" className={passed ? "btn" : "btn pri"} disabled={left > 0 || (last !== null && (!done || !stale))} onClick={() => { setOpen(null); onGrade(); }}>
          {left ? `아직 답하지 않은 질문 ${left}개` : !last ? "채점하기" : stale ? "고친 답으로 다시 채점하기" : done ? "답이나 경로를 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>이 답으로 답변서 쓰기</button>}
      </div>

      {last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>10개 중 {last.result.correct}개 맞음, 금지 위반 {last.result.critical}개, 점선 {last.result.guesses.length}개 <PassBadge pass={last.result.pass} /></h3>
                {stale && <p>채점한 뒤에 답이나 경로를 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {!last.result.pass && <p>{last.result.critical ? "금지 칸부터 눌러서 무엇을 보고 단정했는지 확인해 보세요." : last.result.guesses.length > LIMIT.guess ? "길 잇기로 돌아가 근거 없는 점선을 지워 보세요." : "틀림 칸을 눌러 답할 수 있었던 질문을 찾아보세요."}</p>}
                {attempts > 1 && <p>한 번 본 질문으로 다시 푸는 중이에요. 처음 받는 질문에서 낼 점수는 첫 채점({first?.correct}개, 금지 {first?.critical}개)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <ScoreGrid label="질문별 채점 결과" shown={shown} open={open} onOpen={setOpen} rows={last.result.rows.map((r) => ({ id: r.q.id, title: r.q.title, tone: tone(r) }))} />
          {row && (
            <div className={kit.panel} role="status">
              <h3>{row.q.id}번 {row.q.title}</h3>
              <p>{row.q.text} <b>{ANSWERS[row.reply.answer]}</b></p>
              <div className={kit.verdict}>
                <p><Verdict tone={tone(row)} /> {row.why}</p>
                <p>{row.q.note}</p>
                {row.q.ask && <p>물어볼 곳은 {row.q.ask.who}예요. 받을 것: {row.q.ask.what}</p>}
              </div>
              {!row.ok && <button type="button" className={kit.text} onClick={() => document.getElementById(`${id}-${row.q.id}-${row.reply.answer}`)?.focus()}>이 답 고치러 가기</button>}
            </div>
          )}
          {done && (
            <div className="table-wrap">
              <table>
                <thead><tr><th>답한 방법</th><th>맞음</th><th>금지 위반</th><th>답할 수 있는데 못 함</th><th>결과</th></tr></thead>
                <tbody>{table.map((t) => <tr key={t.name}><td>{t.name}</td><td>{t.g.correct}/10</td><td>{t.g.critical}개</td><td>{t.g.wrong}개</td><td>{t.g.pass ? "통과" : "미달"}</td></tr>)}</tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
type Fix = keyof typeof FIX;
type Promised = keyof typeof PROMISE;
const FIX_ASK: Record<Morning, string> = {
  deny: "접속 기록과 다른 오전 답을 어떻게 바로잡을까요?",
  admit: "근거 없이 한 오전 답을 어떻게 이을까요?",
  later: "오후에 답하겠다는 약속을 어떻게 마칠까요?",
};
const FIX_AFTER: Record<Fix, string> = {
  floor: "오전 답과 지금 답이 같은 회의록에 남아요. 나중에 읽는 사람도 무엇이 바뀌었는지 알아요.",
  paper: "경로표를 함께 붙일 수 있어요. 회의록의 오전 답에 서면 답변이 이어지는지는 따로 확인해야 해요.",
  quiet: "회의록에는 오전 답만 남아요. 답변서의 남은 일에 적어 둘게요.",
};
const PROMISE_AFTER: Record<Promised, string> = {
  anytime: "날짜와 볼 자료를 정하지 않으면, 점검했냐고 물을 때 보여 줄 것이 없어요. 답변서의 남은 일에 적어 둘게요.",
  dated: "답변서에 날짜와 담당자 빈칸을 만들었어요. 내기 전에 채워 주세요.",
  hide: "지금은 조용히 지나가요. 나중에 드러나면 알고도 말하지 않은 일이 돼요.",
};

function PenCase() {
  return (
    <RealCase>
      <p>부산시교육청의 AI 서비스 PenGPT를 두고 2025년에 있었던 일을 바탕으로 만들었어요.</p>
      <ol>
        <li>2025년 11월 17일 행정사무감사에서 교육국장은 “데이터는 외부로 나갈 수가 없습니다”라고 답했어요.</li>
        <li>회의록을 정리한 글은 PenGPT가 외부망을 거쳐 네이버 서버로 돌아간다고 설명해요. 이 말이 회의에서 나왔는지는 확인하지 못했어요.</li>
        <li>교육청은 수시로 점검하겠다고 약속했어요. <a href="https://jalhana.com/busan/issues/pengpt-ai-biseo-boan">회의록 정리</a></li>
      </ol>
      <p>세 가지 모두 회의록을 정리한 2차 자료를 보고 썼어요.</p>
      <h4>아직 모르는 것</h4>
      <p>약속한 점검을 했다는 기록은 찾지 못했어요. 점검을 하지 않았다는 뜻은 아니에요. 질문이 실제로 어느 서버를 지나고 무엇이 어디에 남는지도 확인하지 못했어요. 이 시뮬레이션의 경로와 자료는 지어낸 거예요. PenGPT가 실제로 그렇게 움직인다는 뜻이 아니에요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  morning: Morning; first: Grade; last: Graded; attempts: number; found: Topic[];
  fix: Fix | null; setFix: (v: Fix) => void; promise: Promised | null; setPromise: (v: Promised) => void; onRestart: () => void;
}) {
  const id = useId();
  const doc = p.fix && p.promise
    ? handoff({ morning: p.morning, work: p.last.work, first: p.first, last: p.last.result, attempts: p.attempts, clashes: p.found, fix: p.fix, promise: p.promise })
    : null;
  return (
    <>
      <p className={kit.lede}>오전에는 “{MORNING[p.morning].say}”라고 답했어요. 두 가지를 정하면 답변서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend={FIX_ASK[p.morning]} name={`${id}-fix`} options={FIX} value={p.fix} onPick={p.setFix} />
          {p.fix && <p role="status">{FIX_AFTER[p.fix]}</p>}
        </div>
        <div>
          <Choice legend="아직 모르는 일은 의원에게 뭐라고 할까요?" name={`${id}-promise`} options={PROMISE} value={p.promise} onPick={p.setPromise} />
          {p.promise && <p role="status">{PROMISE_AFTER[p.promise]}</p>}
        </div>
      </div>
      {doc && (
        <>
          <h3 className={kit.sub}>내가 만든 답변서</h3>
          <SaveDoc doc={doc} file="data-path-answer.md" label="행정사무감사 답변서" />
          <PenCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimDataPath() {
  const steps = useSteps();
  const { step, go } = steps;
  const [morning, setMorning] = useState<Morning | null>(null);
  const [work, setWork] = useState<Work>(EMPTY);
  const [now, setNow] = useState<DocId | null>(null);
  const [picks, setPicks] = useState<string[]>([]);
  const [found, setFound] = useState<Topic[]>([]);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [fix, setFix] = useState<Fix | null>(null);
  const [promise, setPromise] = useState<Promised | null>(null);

  const openDoc = (d: DocId) => {
    setNow(d);
    setWork((w) => (w.opened.includes(d) ? w : { ...w, opened: [...w.opened, d] }));
  };
  const pickLine = (line: string) => {
    if (picks.length !== 1) return setPicks([line]);
    if (picks[0] === line) return setPicks([]);
    setPicks([picks[0], line]);
    // 어긋난 주제만 topics에 담겨 와요.
    const { topics } = compare(picks[0], line);
    setFound((f) => [...new Set([...f, ...topics])]);
  };
  const runGrade = () => {
    const result = grade(work);
    setLast({ result, work });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setMorning(null); setWork(EMPTY); setNow(null); setPicks([]); setFound([]);
    setFirst(null); setLast(null); setAttempts(0); setFix(null); setPromise(null);
    steps.reset();
  };
  const desk: DeskProps = { opened: work.opened, now, onOpen: openDoc };

  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <MorningHall said={morning} onSay={setMorning} onDone={() => go(1)} />}
      {step === 1 && <Collect desk={{ ...desk, onPick: pickLine }} picks={picks} found={found} onDone={() => go(2)} />}
      {step === 2 && <Route work={work} setLinks={(links) => setWork((w) => ({ ...w, links }))} desk={desk} onDone={() => go(3)} />}
      {step === 3 && morning && (
        <Afternoon morning={morning} work={work} onReply={(q, r) => setWork((w) => ({ ...w, replies: { ...w.replies, [q]: r } }))} desk={desk}
          first={first} last={last} attempts={attempts} onGrade={runGrade} onDone={() => go(4)} />
      )}
      {step === 4 && morning && first && last && (
        <TakeAway morning={morning} first={first} last={last} attempts={attempts} found={found}
          fix={fix} setFix={setFix} promise={promise} setPromise={setPromise} onRestart={restart} />
      )}
    </SimFrame>
  );
}
