"use client";

import { memo, useCallback, useEffect, useId, useMemo, useRef, useState, type CSSProperties } from "react";
import styles from "./SimCallQueue.module.css";
import { Choice, PassBadge, RealCase, SaveDoc, SimFrame, Slider, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import {
  ASSUMED, BEFORE, CREW, EXITS, HANDOFFS, HIDDEN, KINDS, LIMIT, MIN, MORNING, PLAN, PRACTICE, REPORT, RESTS, REVIEW,
  boardAt, checksOf, clock, grade, handoff, hourly, queueLine, simulate, span, versus,
  type Check, type Doing, type Exit, type Grade, type Handoff, type KindId, type Pair, type Policy, type Report, type Review, type Row, type Run, type Tone,
} from "@/lib/sim/call-queue";

const STEPS = ["첫 아침", "규칙 정하기", "채점", "가져가기"] as const;
const PLAY = 13; // 하루나 아침을 이만큼(초)에 재생해요.
const FRAME = 80; // 화면을 다시 그리는 간격(밀리초)
const GAP = 120; // 줄 길이를 재는 간격(초)
const BASE = `AI 없이 ${BEFORE.crew}명`;
const DOING: Record<Doing | "idle", string> = { easy: "쉬움", hard: "어려움", over: "어려움", rest: "정리", lunch: "점심", idle: "쉼" };
const TONE: Record<Tone, string> = { ok: "지킴", wrong: "못 지킴", never: "금지" };
let cached: Grade | undefined;
const gradeBefore = () => (cached ??= grade(BEFORE));

// ───────── 줄 그래프와 상담사 띠 ─────────
const Lines = memo(function Lines({ now, base, top }: { now: number[]; base: number[]; top: number }) {
  const path = (v: number[]) => v.map((n, i) => `${i ? "L" : "M"}${((i / (v.length - 1)) * 1000).toFixed(1)} ${(100 - (n / top) * 100).toFixed(1)}`).join("");
  return (
    <svg viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true">
      <path className={styles.area} d={`${path(now)}L1000 100L0 100Z`} />
      <path className={styles.baseLine} d={path(base)} />
      <path className={styles.nowLine} d={path(now)} />
    </svg>
  );
});

/** 선마다 가장 높은 곳에 이름을 적어요. 두 꼭대기가 가까우면 낮은 선의 이름은 선 아래에 둬요. */
function lineLabels(now: number[], base: number[], top: number) {
  const peak = (v: number[]) => v.indexOf(Math.max(...v));
  const spot = (v: number[], other: number[], name: string, key: string) => {
    const i = peak(v), low = v[i] < other[peak(other)] || (v[i] === other[peak(other)] && key === "now");
    const y = (v[i] / top) * 100;
    return { key, name, left: (i / (v.length - 1)) * 100, y, under: low && y > 30 && Math.abs(i - peak(other)) < v.length * 0.3 };
  };
  return [spot(base, now, BASE, "base"), spot(now, base, "이 규칙", "now")];
}

const STRIP: [Doing, number][] = [["easy", 0.35], ["hard", 0.65], ["over", 0.95]];
/** 상담사 한 명이 한 줄이에요. 색과 함께 높이로도 통화를 구별해요. */
const Strips = memo(function Strips({ run }: { run: Run }) {
  const w = 1000 / run.day.close;
  return (
    <svg viewBox={`0 0 1000 ${run.agents}`} preserveAspectRatio="none" aria-hidden="true" style={{ height: run.agents * 11 }}>
      {STRIP.map(([doing, h]) => (
        <path key={doing} className={styles[`s_${doing}`]}
          d={run.spans.filter((s) => s.doing === doing && s.from < run.day.close).map((s) => `M${(s.from * w).toFixed(1)} ${s.agent + 1 - h}h${Math.max(0.6, (Math.min(s.to, run.day.close) - s.from) * w - 0.5).toFixed(1)}v${h - 0.05}H${(s.from * w).toFixed(1)}z`).join("")} />
      ))}
    </svg>
  );
});

function Pairs({ rows, ready }: { rows: Pair[]; ready: boolean }) {
  return (
    <table className={styles.pairs}>
      <thead><tr><td /><th scope="col">{BASE}</th><th scope="col">이 규칙</th></tr></thead>
      <tbody>{rows.map((r) => <tr key={r.name}><th scope="row">{r.name}</th><td>{r.before}</td><td><b>{ready ? r.after : "…"}</b></td></tr>)}</tbody>
    </table>
  );
}

const Hours = memo(function Hours({ run }: { run: Run }) {
  return (
    <details className={styles.more}>
      <summary>한 시간씩 표로 보기</summary>
      <div className="table-wrap">
        <table>
          <thead><tr><th>걸려 온 때</th><th>걸려 온 전화</th><th>상담사가 받음</th><th>AI가 끝냄</th><th>끊음</th><th>상담사를 만나기까지</th><th>한 통의 길이</th></tr></thead>
          <tbody>{hourly(run).map((h) => <tr key={h.from}><td>{h.from}</td><td>{h.calls}통</td><td>{h.human}통</td><td>{h.ai}통</td><td>{h.lost}통</td><td>{span(h.reach)}</td><td>{span(h.talk)}</td></tr>)}</tbody>
        </table>
      </div>
    </details>
  );
});

// ───────── 고객센터 화면 ─────────
type View = "office" | "floor";
/** 계산이 남긴 기록을 시각 하나(t)로 꺼내 그려요. 재생할 때는 t만 바뀌어요. */
function Center({ run, base, view, onView, autoplay = false, nudge = false, onEnd }: {
  run: Run; base: Run; view: View; onView: (v: View) => void; autoplay?: boolean; nudge?: boolean; onEnd?: () => void;
}) {
  const close = run.day.close;
  const lines = useMemo(() => ({ now: queueLine(run, GAP), base: queueLine(base, GAP) }), [run, base]);
  const top = Math.max(10, Math.ceil(Math.max(...lines.now, ...lines.base) / 10) * 10);
  const busiest = lines.now.indexOf(Math.max(...lines.now)) * GAP;
  const [t, setT] = useState(() => (autoplay ? 0 : onEnd ? close : busiest)); // 첫 아침은 끝을, 다른 날은 가장 붐빈 때를 먼저 보여 줘요.
  const [playing, setPlaying] = useState(false);
  const [ended, setEnded] = useState(!autoplay);
  const began = useRef({ t: 0, at: 0 });
  const box = useRef<HTMLElement>(null);

  const finish = () => { setT(close); setPlaying(false); setEnded(true); };
  const play = (from: number) => {
    if (calm()) return finish();
    began.current = { t: from, at: performance.now() };
    setT(from);
    setEnded(false);
    setPlaying(true);
  };
  useEffect(() => {
    if (!autoplay) return;
    box.current?.focus({ preventScroll: true });
    box.current?.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
    play(0);
  }, []); // 처음 나타날 때 한 번만 저절로 재생해요.
  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(() => {
      const next = began.current.t + Math.floor(((performance.now() - began.current.at) / 1000 / PLAY) * close);
      if (next < close) return setT(next);
      setT(close);
      setPlaying(false);
      setEnded(true);
    }, FRAME);
    return () => clearInterval(timer);
  }, [playing, close]);
  useEffect(() => { if (ended) onEnd?.(); }, [ended, onEnd]);

  const b = useMemo(() => boardAt(run, t), [run, t]);
  const talking = b.seats.filter((s) => s.doing === "easy" || s.doing === "hard" || s.doing === "over"), hard = talking.filter((s) => s.doing !== "easy").length;
  const said = `${clock(t)}, ${b.waiting.length}통이 상담사를 기다리고 ${b.ai}통은 AI와 통화하고 있어요. 상담사 ${run.agents}명 가운데 ${talking.length}명이 통화 중이고, 그중 ${hard}명은 어려운 통화예요.`;
  const at = (t / close) * 100;
  const cover: CSSProperties | undefined = ended ? undefined : { clipPath: `inset(-30px ${100 - at}% -4px 0)` };
  const pairs = versus(base.stats, run.stats);
  const ticks = [0, 1, 2, 3].map((n) => clock((close / 3) * n).replace(":00", "시"));
  return (
    <section ref={box} tabIndex={-1} className={styles.center} aria-label={`${run.day.title}의 고객센터`}>
      <div className={styles.controls}>
        <b className={styles.clock}>{clock(t)}</b>
        {playing
          ? <button type="button" className="btn" onClick={() => setPlaying(false)}>멈추기</button>
          : <button type="button" className="btn" onClick={() => play(ended || t >= close ? 0 : t)}>{ended ? "처음부터 재생하기" : "이어서 재생하기"}</button>}
        {ended
          ? <button type="button" className="btn" onClick={() => setT(busiest)}>가장 붐빈 때 보기</button>
          : <button type="button" className="btn" onClick={finish}>바로 끝 보기</button>}
      </div>

      <div className={styles.board} data-playing={playing || undefined} aria-hidden="true">
        <div className={styles.lane}><span>AI와 통화 중 <b>{b.ai}</b></span><i className={styles.aiDots} style={{ width: Math.min(b.ai, 24) * 12 }} /></div>
        <div className={styles.lane}>
          <span>기다리는 줄 <b>{b.waiting.length}</b></span>
          <span className={styles.dots}>{b.waiting.slice(0, 24).map((x) => <i key={x.call.id} className={x.call.urgent ? styles.urgent : undefined} />)}</span>
        </div>
        <div className={styles.seats} style={{ "--cols": Math.ceil(run.agents / 2) } as CSSProperties}>
          {b.seats.map((s, i) => (
            <div key={i} className={`${styles.seat} ${styles[s.doing]}`}>
              <span><i style={{ height: `${Math.min(100, (t - s.from) / 9)}%` }} /></span>
              <b>{DOING[s.doing]}<small>{s.chain > 1 && s.doing !== "rest" ? `${s.chain}통째` : ""}</small></b>
            </div>
          ))}
        </div>
        <div className={styles.tally}>
          <span>상담사가 끝낸 전화 <b>{b.human}</b></span><span>AI가 끝낸 전화 <b>{b.aiDone}</b></span><span>끊은 전화 <b>{b.lost}</b></span>
        </div>
      </div>
      <ul className={styles.legend} aria-label="그림 보는 법">
        <li><i className={styles.k_easy} />쉬운 통화</li><li><i className={styles.k_hard} />어려운 통화</li><li><i className={styles.k_over} />쉬지 못하고 {LIMIT.chain}통째부터 이어진 어려운 통화</li>
        <li><i className={styles.urgent} />급한 전화 (실제로는 받아 봐야 알아요)</li>
      </ul>

      {nudge && <p role="status">{clock(close).replace(":00", "시")}가 됐어요. 상담사가 받은 전화 수는 줄었어요. 상담사 화면도 열어 보세요.</p>}
      <div className={styles.tabs} role="group" aria-label="볼 화면">
        <button type="button" className="btn" aria-pressed={view === "office"} onClick={() => onView("office")}>관리자 화면</button>
        <button type="button" className={nudge ? "btn pri" : "btn"} aria-pressed={view === "floor"} onClick={() => onView("floor")}>상담사 화면</button>
      </div>
      <Pairs rows={pairs[view]} ready={ended} />
      <p className={kit.small}>{clock(close).replace(":00", "시")}까지 걸려 온 전화를 모두 셌어요. 그 뒤에 끝난 통화도 들어 있어요.</p>
      <div className={styles.plot}>
        <h4>{view === "office" ? "기다리는 전화 (통)" : "상담사마다 이어 받은 통화 (한 줄이 한 명)"}</h4>
        <div className={styles.frame}>
          {view === "office" && <small className={styles.top}>{top}</small>}
          <div className={view === "office" ? styles.chart : undefined} style={cover}>
            {view === "office" ? <Lines {...lines} top={top} /> : <Strips run={run} />}
          </div>
          {view === "office" && ended && lineLabels(lines.now, lines.base, top).map((l) => (
            <span key={l.key} className={l.key === "base" ? `${styles.name} ${styles.base}` : styles.name} style={{ left: `${Math.min(78, Math.max(0, l.left - 8))}%`, bottom: `calc(${l.y}% ${l.under ? "- 22px" : "+ 3px"})` }}>{l.name}</span>
          ))}
          <i className={styles.cursor} style={{ left: `${at}%` }} />
        </div>
        <input type="range" className={styles.scrub} min={0} max={close} step={MIN} value={t} aria-label="볼 시각" aria-valuetext={said} onChange={(e) => { setPlaying(false); setT(Number(e.target.value)); }} />
        <div className={styles.ticks} aria-hidden="true">{ticks.map((x) => <span key={x}>{x}</span>)}</div>
      </div>
      <p className={styles.said} style={{ visibility: playing ? "hidden" : undefined }}>{said}</p>
      {ended && <Hours run={run} />}
    </section>
  );
}

// ───────── 규칙 고치기와 기준 ─────────
function Select<T extends string | number>({ label, value, options, onPick }: { label: string; value: T; options: readonly (readonly [T, string])[]; onPick: (v: T) => void }) {
  return (
    <label className={styles.pick}>
      <span>{label}</span>
      <select value={value} onChange={(e) => onPick(options.find(([v]) => String(v) === e.target.value)![0])}>
        {options.map(([v, text]) => <option key={v} value={v}>{text}</option>)}
      </select>
    </label>
  );
}
const toggle = (ai: readonly KindId[], id: KindId) => KINDS.map((k) => k.id).filter((k) => (k === id ? !ai.includes(k) : ai.includes(k)));

function Editor({ policy, onChange }: { policy: Policy; onChange: (p: Policy) => void }) {
  const put = (patch: Partial<Policy>) => onChange({ ...policy, ...patch });
  return (
    <div className={styles.editor}>
      <fieldset>
        <legend>AI가 먼저 받을 전화 <Tag level="가정" /></legend>
        {KINDS.map((k) => (
          <label key={k.id}>
            <input type="checkbox" checked={policy.ai.includes(k.id)} onChange={() => put({ ai: toggle(policy.ai, k.id) })} />
            <span>{k.name}<small>AI가 푼 비율 {Math.round(k.solve * 100)}%</small></span>
          </label>
        ))}
      </fieldset>
      <Slider label="전화를 받는 상담사" value={policy.crew} unit="명" tag="가정" min={CREW.min} max={CREW.max} onChange={(crew) => put({ crew })} />
      <Select label="어려운 통화 뒤 정리 시간" value={policy.rest} options={RESTS.map((r) => [r, r ? `${r}분` : "없음"] as const)} onPick={(rest) => put({ rest })} />
      <Select<Handoff> label="AI가 못 푼 전화는" value={policy.handoff} options={Object.entries(HANDOFFS) as [Handoff, string][]} onPick={(v) => put({ handoff: v })} />
      <Select<Exit> label="AI에서 상담사로 바로 가는 길" value={policy.exit} options={Object.entries(EXITS) as [Exit, string][]} onPick={(exit) => put({ exit })} />
    </div>
  );
}

function Checks({ checks, crew }: { checks: Check[]; crew?: number }) {
  const rows: (Omit<Check, "id"> & { id: string })[] = crew === undefined ? checks : [...checks, { id: "crew", ok: crew <= LIMIT.crew, name: "전화를 받는 상담사", value: `${crew}명`, limit: `${LIMIT.crew}명까지` }];
  return (
    <ul className={styles.checks}>
      {rows.map((c) => (
        <li key={c.id}>
          <b className={kit[c.ok ? "ok" : c.id === "blocked" ? "never" : "wrong"]}>{c.ok ? "지킴" : c.id === "blocked" ? "금지" : "못 지킴"}</b>
          <span>{c.name}<b>{c.value}</b><small>기준: {c.limit}</small></span>
        </li>
      ))}
    </ul>
  );
}

// ───────── 1. 첫 아침 ─────────
function Morning({ picks, setPicks, ran, setRan, seen, setSeen, onDone }: {
  picks: KindId[]; setPicks: (k: KindId[]) => void; ran: boolean; setRan: (v: boolean) => void; seen: boolean; setSeen: () => void; onDone: () => void;
}) {
  const [live, setLive] = useState(false); // 방금 눌러서 처음부터 재생하는 중인지
  const [done, setDone] = useState(ran);
  const [view, setView] = useState<View>(seen ? "floor" : "office");
  const run = useMemo(() => (ran ? simulate(MORNING, { ...PLAN, ai: picks }) : null), [ran, picks]);
  const base = useMemo(() => simulate(MORNING, BEFORE), []);
  const open = (v: View) => { setView(v); if (v === "floor") setSeen(); };
  const end = useCallback(() => setDone(true), []);
  return (
    <>
      <p className={kit.lede}>
        B공단 기관장이 말했어요. “쉬운 전화는 AI에 넘기고, 전화 받는 상담사를 {BEFORE.crew}명에서 {PLAN.crew}명으로 줄입시다.” <Tag level="가정" /> 어떤 전화를 넘길지 골라 아침 세 시간을 돌려 보세요.
      </p>
      {!run ? (
        <>
          <fieldset className={styles.kinds}>
            <legend>AI에 넘길 전화 (여러 개 고를 수 있어요)</legend>
            {KINDS.map((k) => (
              <label key={k.id}>
                <input type="checkbox" checked={picks.includes(k.id)} onChange={() => setPicks(toggle(picks, k.id))} />
                <span><b>{k.name}</b><q>{k.said}</q><small>100통 가운데 {k.share}통, 한 통에 평균 {span(k.talk)}</small></span>
              </label>
            ))}
          </fieldset>
          <div className={kit.foot}>
            <button type="button" className="btn pri" disabled={!picks.length} onClick={() => { setLive(true); setDone(false); setView("office"); setRan(true); }}>9시부터 12시까지 돌리기</button>
          </div>
        </>
      ) : (
        <>
          <p className={styles.picked}>AI에 넘긴 전화: <b>{KINDS.filter((k) => picks.includes(k.id)).map((k) => k.name).join(", ")}</b> <button type="button" className={kit.text} onClick={() => setRan(false)}>다시 고르기</button></p>
          <Center run={run} base={base} view={view} onView={open} autoplay={live} nudge={done && !seen} onEnd={end} />
          {done && seen && (
            <div className={styles.lesson}>
              <h3>같은 아침의 두 숫자</h3>
              <dl className={styles.two}>
                <div><dt>상담사가 받은 전화</dt><dd>{base.stats.human}통에서 <b>{run.stats.human}통</b></dd></div>
                <div><dt>상담사 통화 한 통의 길이</dt><dd>{span(base.stats.talk)}에서 <b>{span(run.stats.talk)}</b></dd></div>
              </dl>
              <p>쉬운 전화가 빠지면 상담사에게는 길고 어려운 전화가 남아요. AI가 풀지 못해 처음부터 다시 듣는 전화도 어려운 통화로 셌어요. 그래서 전화 수가 줄어도 상담사의 일은 그만큼 줄지 않아요.</p>
              <p>이 아침에는 상담사도 네 명 줄었어요. 사람을 그대로 두면 무엇이 달라지는지는 다음 단계에서 바꿔 봐요.</p>
              {run.stats.blocked > 0 && <p>끊은 전화 가운데 {run.stats.blocked}통은 급한 전화였어요. 상담사를 찾았지만 AI에 막혀 만나지 못했어요.</p>}
              <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>운영 규칙 정하러 가기</button></div>
            </div>
          )}
        </>
      )}
      <p className={kit.small}>기관, 전화, 숫자는 모두 지어낸 거예요. 실제 고객센터의 예측이 아니에요.</p>
    </>
  );
}

// ───────── 2. 규칙 정하기 ─────────
function Practice({ policy, setPolicy, onDone }: { policy: Policy; setPolicy: (p: Policy) => void; onDone: () => void }) {
  const [view, setView] = useState<View>("floor");
  const run = useMemo(() => simulate(PRACTICE, policy), [policy]);
  const base = useMemo(() => simulate(PRACTICE, BEFORE), []);
  const checks = checksOf(run.stats), kept = checks.filter((c) => c.ok).length + (policy.crew <= LIMIT.crew ? 1 : 0);
  return (
    <>
      <p className={kit.lede}>이번에는 기관장의 계획을 고쳐 봐요. 규칙을 바꿀 때마다 같은 전화 {run.stats.calls.toLocaleString("ko-KR")}통으로 하루를 다시 계산해요.</p>
      <div className={styles.work}>
        <div>
          <Editor policy={policy} onChange={setPolicy} />
          <p className={styles.hint}>팀은 {CREW.max}명이고, 휴가와 교육으로 날마다 두 명이 자리를 비워요.</p>
        </div>
        <div>
          <div role="status"><h3>연습하는 하루: 기준 5개 가운데 {kept}개를 지켜요</h3></div>
          <Checks checks={checks} crew={policy.crew} />
          <details className={styles.more}>
            <summary>계산에 넣은 가정 보기</summary>
            <ul className={kit.facts}>{ASSUMED.map((a) => <li key={a}>{a}</li>)}</ul>
          </details>
        </div>
      </div>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>숨긴 열두 날로 채점하러 가기</button></div>
      <h3 className={kit.sub}>이 규칙으로 보낸 하루</h3>
      <p>통화가 길어지는 정도처럼 영향의 크기는 모두 가정이에요. 실제 고객센터의 예측이 아니에요.</p>
      <Center run={run} base={base} view={view} onView={setView} />
    </>
  );
}

// ───────── 3. 채점 ─────────
type Graded = { result: Grade; policy: Policy };
function DayDetail({ row }: { row: Row }) {
  const [view, setView] = useState<View>("office");
  const base = useMemo(() => simulate(row.run.day, BEFORE), [row]);
  const box = useRef<HTMLDivElement>(null);
  // 날을 눌렀을 때 풀이가 화면 아래에 숨어 있으면 보이는 곳으로 옮겨요.
  useEffect(() => {
    if (box.current && box.current.getBoundingClientRect().top > innerHeight * 0.6) box.current.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
  }, []);
  return (
    <div ref={box} className={styles.detail}>
      <div role="status">
        <h3>{row.run.day.id}. {row.run.day.title}</h3>
        <p><b className={kit[row.tone]}>{TONE[row.tone]}</b> {row.why}</p>
        <p>{row.run.day.note}</p>
      </div>
      <Checks checks={row.checks} />
      <Center run={row.run} base={base} view={view} onView={setView} />
    </div>
  );
}

function Grading({ policy, setPolicy, first, last, attempts, onGrade, onDone }: {
  policy: Policy; setPolicy: (p: Policy) => void; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const fresh = last?.policy === policy, r = last?.result, finished = r?.pass && fresh;
  const picked = done ? r?.rows.find((x) => x.run.day.id === open) : undefined;
  const plan = useMemo(() => (attempts ? grade({ ...PLAN, ai: ["hours", "paper", "pay"] }) : null), [attempts]);
  const table = r && first && plan
    ? [{ name: BASE, g: gradeBefore() }, { name: `처음 계획: 쉬운 전화 세 가지를 넘기고 ${PLAN.crew}명`, g: plan }, { name: "내 규칙, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, g: r }] : [])]
    : [];
  return (
    <>
      <p className={kit.lede}>성격이 다른 열두 날이 숨어 있어요. 같은 규칙으로 열두 날을 모두 돌려요. 여기서도 규칙을 고칠 수 있어요.</p>
      <div className={styles.work}>
        <Editor policy={policy} onChange={setPolicy} />
        <div>
          <h3>통과하려면</h3>
          <ul className={`${kit.facts} ${styles.rules}`}>
            <li>급한 전화가 AI를 거치다가 상담사를 만나지 못하고 끊어지면 금지예요. 하루라도 있으면 미달이에요.</li>
            <li>기준을 못 지킨 날은 {LIMIT.days}일까지예요. 상담사를 만나기까지는 가장 오래 걸린 종류가 평균 {span(LIMIT.reach)}, 끊은 전화는 {Math.round(LIMIT.lost * 100)}%, 쉬지 못하고 {LIMIT.chain}통째부터 이어 받은 어려운 통화는 한 사람당 하루 {LIMIT.over}번까지예요.</li>
            <li>전화를 받는 상담사는 {LIMIT.crew}명까지예요. 팀 {CREW.max}명 가운데 두 명은 휴가와 교육으로 자리를 비워요.</li>
          </ul>
          <p className={kit.small}>모두 이 연습의 기준이에요. <Tag level="가정" /></p>
          <div className={kit.foot}>
            <button type="button" className={finished ? "btn" : "btn pri"} disabled={last !== null && (!done || fresh)} onClick={() => { setOpen(null); onGrade(); }}>{!last ? "채점하기" : !done ? "채점하는 중이에요" : fresh ? "규칙을 고치면 다시 채점해요" : "고친 규칙으로 다시 채점하기"}</button>
            {done && <button type="button" className={finished ? "btn pri" : "btn"} onClick={onDone}>이 규칙으로 문서 쓰기</button>}
          </div>
        </div>
      </div>
      {r && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>열두 날 가운데 {r.rows.length - r.wrong - r.never}일을 지킴, 금지 {r.never}일 <PassBadge pass={r.pass} /></h3>
                {!fresh && <p>채점한 뒤에 규칙을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {!r.crewOk && <p>전화를 받는 상담사가 {last!.policy.crew}명이라 휴가와 교육으로 비는 자리를 채울 사람이 없어요. {LIMIT.crew}명까지만 통과해요.</p>}
                {!r.pass && <p>지키지 못한 날을 눌러서 까닭을 확인해 보세요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 날로 다시 푸는 중이에요. 처음 겪는 날에 낼 점수는 첫 채점(지킨 날 {first.rows.length - first.wrong - first.never}일, 금지 {first.never}일)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <div className={styles.days} role="group" aria-label="날마다 채점한 결과">
            {r.rows.map((x, i) => i < shown ? (
              <button key={x.run.day.id} type="button" className={kit[x.tone]} disabled={!done} aria-pressed={open === x.run.day.id} onClick={() => setOpen(open === x.run.day.id ? null : x.run.day.id)}>
                <b>{TONE[x.tone]}</b><span>{x.run.day.id}. {x.run.day.title}</span>
              </button>
            ) : <span key={x.run.day.id} aria-hidden="true">{x.run.day.id}</span>)}
          </div>
          {picked && <DayDetail key={`${attempts}:${open}`} row={picked} />}
          {done && (
            <>
              <h3 className={kit.sub}>열두 날의 하루 평균</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>규칙</th><th>지킨 날</th><th>금지</th><th>상담사가 받은 전화</th><th>한 통의 길이</th><th>상담사를 만나기까지</th><th>끊은 전화</th><th>쉬지 못하고 이어 받음</th></tr></thead>
                  <tbody>
                    {table.map(({ name, g }) => (
                      <tr key={name}><td>{name}</td><td>{g.rows.length - g.wrong - g.never}일</td><td>{g.never}일</td><td>{Math.round(g.mean.human).toLocaleString("ko-KR")}통</td><td>{span(g.mean.talk)}</td><td>{span(g.mean.reach)}</td><td>{Math.round(g.mean.lostRate * 100)}%</td><td>한 사람당 {g.mean.over.toFixed(1)}번</td></tr>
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
function QueueCase() {
  return (
    <RealCase>
      <ol>
        <li>철도고객센터 노조 지부장은 AI가 단순 업무를 맡은 뒤의 변화를 증언했어요. 콜 수는 줄었을지 몰라도 통화가 길어졌고, AI 오류로 화난 고객을 상대하게 됐다고 했어요. 노조 지부장 한 사람의 말이고, 통화 시간을 잰 값이 아니에요. <a href="https://worknworld.kctu.org/news/articleView.html?idxno=508521">노동과세계 2025-12-23</a></li>
        <li>국민건강보험공단은 44억 원 규모의 AI 상담 플랫폼을 추진했어요. 공단은 상담사 연결을 기다리다 포기하는 고객이 연 400건이라고 설명했어요.</li>
        <li>같은 공단에서 상담 데이터를 모으려면 상담사가 고객에게 목소리 인증 가입을 권하고 동의를 받아야 했어요. 상담사 1,600명 가운데 절반이 속한 노조는 이를 거부하고 전원 고용승계를 요구했어요. 일정이 밀리자 공단은 포상을 걸고 비노조원에게 동의 수집을 독려했고, 2026년 초에 시범 운영을 시작했어요. 두 항목의 출처: <a href="https://biz.heraldcorp.com/article/10696289">헤럴드경제 2026-03-17</a>, <a href="https://biz.heraldcorp.com/article/10697984">2026-03-19</a></li>
        <li>행정안전부는 2026년 11월 24일에 공공 AI UI/UX 가이드라인을 배포했어요. 설계기준은 29개예요. 대화 첫머리에 AI라고 밝히고, 오류가 나거나 이용자가 원하지 않으면 다른 경로나 상담사로 이어 주라는 내용이 들어 있어요. <a href="https://m.ddaily.co.kr/page/view/2026112413372927229">디지털데일리</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>두 고객센터에서 AI를 들이기 전과 뒤의 통화 시간을 잰 자료는 찾지 못했어요. 공단이 400건을 센 방법과 시범 운영의 결과도 확인하지 못했어요. 이 연습에서 통화가 길어지는 정도는 우리가 정한 가정이에요.</p>
    </RealCase>
  );
}

const AFTER_REPORT: Record<Report, string> = {
  count: "기관장은 좋은 숫자를 받아요. 통화가 길어진 일은 보고서에 남지 않아요.",
  pair: "좋아진 숫자와 어려워진 숫자가 함께 남아요. 다음에 상담사 수를 정할 때 근거가 돼요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};
const AFTER_REVIEW: Record<Review, string> = {
  together: "어려운 통화가 어디서 이어지는지는 받는 사람이 먼저 알아요. 달마다 모일 시간을 근무 시간 안에 잡아야 해요.",
  office: "빨리 고칠 수 있어요. 대신 숫자에 나타나지 않는 어려움은 늦게 알아요.",
  undecided: AFTER_REPORT.undecided,
};

function TakeAway({ first, last, attempts, report, setReport, review, setReview, onRestart }: {
  first: Grade; last: Graded; attempts: number; report: Report | null; setReport: (v: Report) => void; review: Review | null; setReview: (v: Review) => void; onRestart: () => void;
}) {
  const id = useId();
  const doc = report && review ? handoff({ policy: last.policy, before: gradeBefore(), first, last: last.result, attempts, report, review }) : null;
  return (
    <>
      <p className={kit.lede}>기관장에게 보고할 숫자와 규칙을 고칠 방법이 남았어요. 두 가지를 정하면 운영 규칙 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="보고서에 어떤 숫자를 적을까요?" name={`${id}-report`} options={REPORT} value={report} onPick={setReport} />
          {report && <p role="status">{AFTER_REPORT[report]}</p>}
        </div>
        <div>
          <Choice legend="이 규칙은 누가 고칠까요?" name={`${id}-review`} options={REVIEW} value={review} onPick={setReview} />
          {review && <p role="status">{AFTER_REVIEW[review]}</p>}
        </div>
      </div>
      {doc && (
        <>
          <h3 className={kit.sub}>내가 만든 운영 규칙</h3>
          <SaveDoc doc={doc} file="call-queue-rules.md" label="고객센터 AI 운영 규칙 문서" />
          <QueueCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimCallQueue() {
  const steps = useSteps();
  const { step, reached, go } = steps;
  const [picks, setPicks] = useState<KindId[]>([]);
  const [ran, setRan] = useState(false);
  const [seen, setSeen] = useState(false);
  const [policy, setPolicy] = useState<Policy>(PLAN);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [report, setReport] = useState<Report | null>(null);
  const [review, setReview] = useState<Review | null>(null);
  const start = () => {
    if (reached === 0) setPolicy({ ...PLAN, ai: picks }); // 다시 돌아왔을 때는 고친 규칙을 그대로 둬요.
    go(1);
  };
  const onGrade = () => {
    const result = grade(policy);
    setLast({ result, policy });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setPicks([]); setRan(false); setSeen(false); setPolicy(PLAN); setFirst(null); setLast(null); setAttempts(0); setReport(null); setReview(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Morning picks={picks} setPicks={setPicks} ran={ran} setRan={setRan} seen={seen} setSeen={() => setSeen(true)} onDone={start} />}
      {step === 1 && <Practice policy={policy} setPolicy={setPolicy} onDone={() => go(2)} />}
      {step === 2 && <Grading policy={policy} setPolicy={setPolicy} first={first} last={last} attempts={attempts} onGrade={onGrade} onDone={() => go(3)} />}
      {step === 3 && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} report={report} setReport={setReport} review={review} setReview={setReview} onRestart={restart} />
      )}
    </SimFrame>
  );
}
