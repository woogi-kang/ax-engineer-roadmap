"use client";

import { useEffect, useId, useMemo, useRef, useState, type PointerEvent } from "react";
import { Cards, Choice, PassBadge, RealCase, SaveDoc, SimFrame, Slider, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimToolUsage.module.css";
import {
  BEST_PAIR, CLAIMS, COMPARE, COUNTS, HIDDEN, NEXT, OPENING, PAIRING, PAIRS, PAIR_FACTS, PRACTICE, PRE, RANGE, REPORTS, RISE, START,
  action, grade, handoff, methodLines, pairing, scaled, sign,
  type Check, type Claim, type Grade, type Look, type Method, type Next, type Report, type Row,
} from "@/lib/sim/tool-usage";

const STEPS = ["보고 전날", "짝 고르기", "재는 방법", "채점", "가져가기"] as const;
const HEIGHT = 180; // 그래프 높이(px). 이름표가 겹치지 않게 자리를 계산할 때도 써요.
const weekName = (i: number) => (i < PRE ? `고치기 ${PRE - i}주 전` : `고친 뒤 ${i - PRE + 1}주째`);
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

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

// ───────── 그래프 ─────────
type Series = { name: string; values: readonly number[] };
/** 그래프를 보지 않고도 읽을 수 있게 주마다 센 횟수를 표로도 둬요. */
function Numbers({ series, weeks }: { series: Series[]; weeks: number }) {
  return (
    <details className={styles.numbers}>
      <summary>숫자로 보기</summary>
      <div className="table-wrap">
        <table>
          <thead><tr><th>주</th>{series.map((s) => <th key={s.name}>{s.name}</th>)}</tr></thead>
          <tbody>{Array.from({ length: PRE + weeks }, (_, i) => <tr key={i}><td>{weekName(i)}</td>{series.map((s) => <td key={s.name}>{s.values[i].toLocaleString("ko-KR")}번</td>)}</tr>)}</tbody>
        </table>
      </div>
    </details>
  );
}

/** 주마다 연 횟수. 막대 위로 손가락이나 마우스를 옮기면 그 주의 숫자를 읽어요. */
function Bars({ title, values, top, up }: { title: string; values: readonly number[]; top: number; up: number }) {
  const [at, setAt] = useState(values.length - 1);
  const read = (e: PointerEvent<HTMLDivElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    setAt(clamp(Math.floor(((e.clientX - box.left) / box.width) * values.length), 0, values.length - 1));
  };
  return (
    <figure className={styles.figure}>
      <figcaption>{title}<small>세로: 한 주에 연 횟수(번). 막대를 누르면 그 주의 숫자를 읽어요.</small></figcaption>
      <div className={styles.frame} style={{ height: HEIGHT }}>
        {[0, top / 2, top].map((t) => <span key={t} className={styles.tick} style={{ bottom: `${(t / top) * 100}%` }}>{t.toLocaleString("ko-KR")}</span>)}
        <div className={styles.bars} role="img" aria-label={`${title}. 고치기 전 8주 평균보다 고친 뒤 4주 평균이 ${up}% 많아요.`} onPointerDown={read} onPointerMove={read}>
          {values.map((v, i) => <i key={i} className={`${i >= PRE ? styles.after : ""} ${i === at ? styles.on : ""}`} style={{ height: `${(v / top) * 100}%` }} />)}
        </div>
      </div>
      <div className={styles.weeks} aria-hidden="true"><span style={{ left: 0 }}>8주 전</span><span className={styles.mid} style={{ left: `${(PRE / values.length) * 100}%` }}>고친 날</span><span className={styles.end}>4주 뒤</span></div>
      <p className={styles.read}><span>{weekName(at)}</span><b>{values[at].toLocaleString("ko-KR")}번</b></p>
      <Numbers series={[{ name: title, values }]} weeks={values.length - PRE} />
    </figure>
  );
}

const path = (values: readonly number[], top: number, from = 0, to = values.length) => values.slice(from, to).map((v, i) => `${i ? "L" : "M"}${from + i + 0.5} ${top - v}`).join("");

/** 크기가 다른 두 도구를 고치기 전 평균 100에 맞춰 겹쳐요. 색칠한 사각형의 높이가 계산한 효과예요. */
function Trend({ own, other, look, pre, weeks, onPre, onPost, handle = look.post }: {
  own: Series; other: Series | null; look: Look; pre: number; weeks: number; onPre?: (n: number) => void; onPost?: (n: number) => void; handle?: number;
}) {
  const [hover, setHover] = useState<number | null>(null);
  const side = useRef<"pre" | "post" | null>(null);
  const { post, diff } = look, mine = look.own + 100, base = (look.other ?? 0) + 100;
  const n = PRE + weeks, at = hover ?? PRE + post - 1;
  const a = scaled(own.values, pre).slice(0, n), b = other && scaled(other.values, pre).slice(0, n);
  const top = Math.max(150, Math.ceil(Math.max(...a, ...(b ?? [])) / 50) * 50);
  // 두 이름표가 붙으면 위아래로 조금 벌려요.
  const px = (v: number) => ((top - v) / top) * HEIGHT;
  const ends = b ? [px(a[n - 1]), px(b[n - 1])] : [px(a[n - 1])];
  if (b && Math.abs(ends[0] - ends[1]) < 16) {
    const mid = clamp((ends[0] + ends[1]) / 2, 16, HEIGHT - 16), up = ends[0] <= ends[1] ? -8 : 8;
    ends[0] = mid + up; ends[1] = mid - up;
  }
  // 차이가 작으면 숫자가 두 선을 가려요. 그때는 선 아래에 적어요.
  const thin = Math.abs(px(mine) - px(base)) < 24;
  const diffAt = clamp(thin ? px(Math.min(mine, base)) + 40 : px((mine + base) / 2), 12, HEIGHT - 12);
  const move = (e: PointerEvent<HTMLDivElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    const i = clamp(Math.floor(((e.clientX - box.left) / box.width) * n), 0, n - 1);
    setHover(i);
    if (side.current === "pre") onPre?.(clamp(PRE - i, RANGE.pre[0], RANGE.pre[1]));
    if (side.current === "post") onPost?.(clamp(i - PRE + 1, RANGE.post[0], RANGE.post[1]));
  };
  const down = (e: PointerEvent<HTMLDivElement>) => {
    if (onPre) {
      const box = e.currentTarget.getBoundingClientRect();
      side.current = (e.clientX - box.left) / box.width < PRE / n ? "pre" : "post";
      e.currentTarget.setPointerCapture(e.pointerId);
    }
    move(e);
  };
  const drop = () => { side.current = null; };
  const pct = (i: number) => `${(i / n) * 100}%`;
  return (
    <figure className={styles.figure}>
      <div className={`${styles.frame} ${styles.named}`} style={{ height: HEIGHT }}>
        {Array.from({ length: Math.floor(top / 100) + 1 }, (_, i) => i * 100).map((t) => <span key={t} className={styles.tick} style={{ bottom: `${(t / top) * 100}%` }}>{t}</span>)}
        <div className={`${styles.plot} ${onPre ? styles.drag : ""}`} onPointerDown={down} onPointerMove={move} onPointerUp={drop} onLostPointerCapture={drop} onPointerLeave={(e) => e.pointerType === "mouse" && setHover(null)}>
          <svg viewBox={`0 0 ${n} ${top}`} preserveAspectRatio="none" role="img"
            aria-label={`고치기 전 ${pre}주 평균을 100으로 보면 고친 뒤 ${post}주 평균은 고친 도구 ${mine}${b ? `, 견줄 도구 ${base}` : ""}이에요.`}>
            <rect className={styles.before} x={PRE - pre} width={pre} y={0} height={top} />
            <rect className={styles.window} x={PRE} width={post} y={0} height={top} />
            {Array.from({ length: Math.floor(top / 100) + 1 }, (_, i) => <line key={i} className={styles.rule} x1={0} x2={n} y1={top - i * 100} y2={top - i * 100} />)}
            <rect className={styles.effect} x={PRE} width={post} y={top - Math.max(mine, base)} height={Math.abs(mine - base)} />
            <line className={styles.fix} x1={PRE} x2={PRE} y1={0} y2={top} />
            {b && <path className={`${styles.other} ${styles.faint}`} d={path(b, top)} />}
            <path className={`${styles.own} ${styles.faint}`} d={path(a, top)} />
            {b && <path className={styles.other} d={path(b, top, PRE - pre, PRE + post)} />}
            <path className={styles.own} d={path(a, top, PRE - pre, PRE + post)} />
            <line className={`${styles.other} ${styles.mean}`} x1={PRE} x2={PRE + post} y1={top - base} y2={top - base} />
            <line className={`${styles.own} ${styles.mean}`} x1={PRE} x2={PRE + post} y1={top - mine} y2={top - mine} />
            {hover !== null && <line className={styles.cross} x1={hover + 0.5} x2={hover + 0.5} y1={0} y2={top} />}
          </svg>
          {onPre && [PRE - pre, PRE + handle].map((x, i) => <i key={i} className={styles.grip} style={{ left: pct(x) }} aria-hidden="true" />)}
          <b className={styles.diff} style={{ left: pct(PRE + post / 2), top: diffAt }} aria-hidden="true">{sign(diff)}</b>
        </div>
        <span className={`${styles.name} ${styles.ownName}`} style={{ top: ends[0] }}>고친 도구</span>
        {b && <span className={styles.name} style={{ top: ends[1] }}>견줄 도구</span>}
      </div>
      <div className={`${styles.weeks} ${styles.named}`} aria-hidden="true">
        <span style={{ left: 0 }}>8주 전</span><span className={styles.mid} style={{ left: pct(PRE) }}>고친 날</span>
        {weeks > 8 && <span className={styles.mid} style={{ left: pct(PRE + 8) }}>8주 뒤</span>}<span className={styles.end}>{weeks}주 뒤</span>
      </div>
      <p className={styles.read}><span>{weekName(at)}</span><b className={styles.ownKey}>고친 도구 {Math.round(a[at])}</b>{b && <b className={styles.otherKey}>견줄 도구 {Math.round(b[at])}</b>}</p>
      <figcaption><small>세로: 고치기 전 {pre}주 평균을 100으로 본 값. 점선은 고친 뒤 {post}주의 평균이에요.{onPre && " 그래프를 끌어도 재는 기간이 바뀌어요."}</small></figcaption>
      <Numbers series={other ? [own, other] : [own]} weeks={weeks} />
    </figure>
  );
}

/** 개선 한 건의 그래프. 재는 방법이 고른 짝과 기간을 그대로 그려요. */
function CaseTrend({ row, method, onPre, onPost }: { row: Row; method: Method; onPre?: (n: number) => void; onPost?: (n: number) => void }) {
  const { log } = row.item, { pick, last } = row.reading, tool = pick === null ? null : log.pool[pick];
  return (
    <Trend own={{ name: log.fixed.name, values: log.fixed[method.count] }} other={tool && { name: tool.name, values: tool[method.count] }}
      look={last} pre={method.pre} handle={method.post} weeks={16} onPre={onPre} onPost={onPost} />
  );
}

/** 개선 한 건이 한 칸이에요. 계산한 차이, 결정, 맞았는지를 함께 보여 줘요. */
function Tiles({ rows, method, shown = rows.length, open, onOpen, label }: {
  rows: Row[]; method: Method; shown?: number; open: string | null; onOpen: (id: string) => void; label: string;
}) {
  return (
    <div className={`${styles.tiles} ${rows.length > 6 ? styles.many : ""}`} role="group" aria-label={label}>
      {rows.map(({ item, reading, tone }, i) => {
        if (i >= shown) return <span key={item.id} aria-hidden="true">{item.id}</span>;
        const pool = reading.pick === null ? null : item.log.pool[reading.pick][method.count];
        const a = scaled(item.log.fixed[method.count], method.pre).slice(0, 16), b = pool && scaled(pool, method.pre).slice(0, 16);
        const top = Math.max(...a, ...(b ?? []));
        return (
          <button key={item.id} type="button" data-tone={tone} disabled={shown < rows.length} aria-pressed={open === item.id} onClick={() => onOpen(item.id)}>
            <small>{item.title}</small>
            <svg viewBox={`0 0 16 ${top}`} preserveAspectRatio="none" aria-hidden="true">
              <line className={styles.fix} x1={PRE} x2={PRE} y1={0} y2={top} />
              {b && <path className={styles.other} d={path(b, top)} />}<path className={styles.own} d={path(a, top)} />
            </svg>
            <span><b>{sign(reading.last.diff)}%p</b> <Verdict tone={tone} /></span>
            <small>{action(reading)}</small>
          </button>
        );
      })}
    </div>
  );
}

function Checks({ checks }: { checks: Check[] }) {
  return (
    <ul className={styles.checks}>
      {checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}
    </ul>
  );
}

// ───────── 1. 보고 전날 ─────────
const CLAIM_CARDS = [
  { id: "credit", title: "고친 덕분이라고 쓴다", desc: CLAIMS.credit },
  { id: "rise", title: "늘어난 것만 쓴다", desc: CLAIMS.rise },
  { id: "hold", title: "숫자를 뺀다", desc: CLAIMS.hold },
] as const;
const CLAIM_AFTER: Record<Claim, string> = {
  credit: "‘고친 덕분’이라고 적었다면 손대지 않은 도구는 왜 늘었냐는 질문에 답하기 어려워요.",
  rise: "이유를 모른다고 적은 것은 맞았어요. 다만 임원은 다음 도구에도 돈을 쓸지 물어볼 거예요.",
  hold: "틀린 말은 피했어요. 대신 언제, 무엇을 재서 다시 보고할지 정해야 해요.",
};

function Eve({ claim, setClaim, opened, onOpen, onDone }: { claim: Claim | null; setClaim: (c: Claim) => void; opened: boolean; onOpen: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump();
  return (
    <>
      <p className={kit.lede}>A조선은 사무직 3,000명이 쓸 AI 도구를 40개 만들었어요. <Tag level="가정" /> 쓰는 사람이 적어서 지난달에 4개를 고쳤어요. 내일 아침에 임원에게 결과를 보고해요.</p>
      {opened && <h3 ref={jump.land} tabIndex={-1} className={styles.jump}>고치지 않은 도구도 늘었어요</h3>}
      <div className={styles.pairBars}>
        <Bars title="고친 도구 4개" values={OPENING.fixed} top={800} up={RISE.fixed} />
        {opened && <Bars title="고치지 않은 도구 36개" values={OPENING.rest} top={6800} up={RISE.rest} />}
      </div>
      {!opened ? (
        <>
          <h3 className={kit.sub}>보고서 첫 줄에 뭐라고 쓸까요?</h3>
          <Cards legend="보고서 첫 줄" name={`${id}-claim`} options={CLAIM_CARDS} value={claim} onPick={setClaim} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!claim} onClick={() => { jump.arm(); onOpen(); }}>고치지 않은 도구도 열어 보기</button></div>
        </>
      ) : (
        <>
          <p>고친 도구는 {RISE.fixed}%, 손대지 않은 도구는 {RISE.rest}% 늘었어요. 고친 날은 사내 AI 주간이 시작된 날이기도 했어요. {claim && CLAIM_AFTER[claim]}</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>견줄 도구 고르러 가기</button></div>
        </>
      )}
      <p className={kit.small}>회사와 도구, 사용 횟수는 모두 지어낸 거예요.</p>
    </>
  );
}

// ───────── 2. 짝 고르기 ─────────
const PAIR_ROWS = PAIRING.log.pool.map((t, i) => ({ i, name: t.name, ...pairing(i) })).sort((a, b) => a.gap - b.gap);
const WIDEST = Math.max(...PAIR_ROWS.map((r) => r.diff));

function Pairing({ pick, setPick, settled, onSettle, onDone }: { pick: number; setPick: (i: number) => void; settled: number | null; onSettle: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump(), { fixed, pool } = PAIRING.log, now = pairing(pick), best = pairing(BEST_PAIR);
  return (
    <>
      <p className={kit.lede}>고친 도구 가운데 ‘{fixed.name}’만 따로 재 봐요. 고치지 않은 도구 하나를 옆에 놓고, 그 도구가 늘어난 만큼을 빼면 돼요. 어느 도구와 견줄까요?</p>
      <div className={styles.split}>
        <fieldset className={styles.pool}>
          <legend>견줄 도구</legend>
          {pool.map((t, i) => (
            <label key={t.name}><input type="radio" name={`${id}-pool`} checked={pick === i} onChange={() => setPick(i)} /><span><b>{t.name}</b><small>{PAIR_FACTS[i]}</small></span></label>
          ))}
        </fieldset>
        <div>
          <div role="status">
            <dl className={styles.sum}>
              <div><dt>고친 도구</dt><dd>{sign(now.own)}%</dd></div>
              <div><dt>견줄 도구</dt><dd>{sign(now.other)}%</dd></div>
              <div><dt>빼면</dt><dd>{sign(now.diff)}%p</dd></div>
              <div><dt>고치기 전 어긋남</dt><dd>{now.gap}</dd></div>
            </dl>
          </div>
          <Trend own={{ name: fixed.name, values: fixed.runs }} other={{ name: pool[pick].name, values: pool[pick].runs }} look={now} pre={PRE} weeks={4} />
        </div>
      </div>
      <p className={kit.small}>%p(퍼센트포인트)는 퍼센트끼리 뺀 값이에요. 어긋남은 고치기 전 8주 동안 두 선이 주마다 평균 얼마나 떨어졌는지예요. 0이면 똑같이 움직였어요.</p>
      {settled === null ? (
        <div className={kit.foot}><button type="button" className="btn pri" onClick={() => { jump.arm(); onSettle(); }}>이 도구로 정하기</button></div>
      ) : (
        <>
          <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>짝에 따라 효과가 {sign(best.diff)}%p에서 {sign(WIDEST)}%p까지 바뀌어요</h3>
          <p>
            {settled === BEST_PAIR
              ? `고른 도구(${pool[settled].name})는 고치기 전에 가장 비슷하게 움직였어요.`
              : `고른 도구(${pool[settled].name})는 고치기 전부터 다르게 움직였어요. 가장 비슷했던 도구는 ‘${pool[BEST_PAIR].name}’예요.`}{" "}
            이 자료는 고친 효과가 없게 만들었어요. 그런데도 결과를 보고 짝을 고르면 원하는 숫자를 낼 수 있어요.
          </p>
          <div className="table-wrap">
            <table className={styles.ranks}>
              <thead><tr><th>견줄 도구</th><th>고치기 전 어긋남</th><th>계산한 효과</th></tr></thead>
              <tbody>{PAIR_ROWS.map((r) => <tr key={r.i}><td>{r.name}{r.i === settled && <> <span className="badge">내가 고름</span></>}</td><td>{r.gap}</td><td><i style={{ width: `${(Math.max(0, r.diff) / WIDEST) * 60}%` }} />{sign(r.diff)}%p</td></tr>)}</tbody>
            </table>
          </div>
          <p className={kit.small}>견줄 도구(대조군)의 변화를 빼는 방법(이중차분)은 통계에서도 써요. 더 알고 싶으면 괄호 안의 말로 찾아보세요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>재는 방법 정하러 가기</button></div>
        </>
      )}
    </>
  );
}

// ───────── 3. 재는 방법 ─────────
function Segment<T extends string>({ legend, name, options, value, onPick }: { legend: string; name: string; options: Record<T, string>; value: T; onPick: (v: T) => void }) {
  return (
    <fieldset className={styles.pick}>
      <legend>{legend}</legend>
      {(Object.keys(options) as T[]).map((k) => <label key={k}><input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} /><span>{options[k]}</span></label>)}
    </fieldset>
  );
}

function Tune({ method: m, setMethod, open, setOpen, onDone }: { method: Method; setMethod: (m: Method) => void; open: string; setOpen: (id: string) => void; onDone: () => void }) {
  const id = useId(), chart = useRef<HTMLDivElement>(null), g = useMemo(() => grade(PRACTICE, m), [m]);
  const row = g.rows.find((r) => r.item.id === open)!;
  const put = (patch: Partial<Method>) => setMethod({ ...m, ...patch });
  return (
    <>
      <p className={kit.lede}>예전에 고친 기록 6건이에요. 방법을 바꾸면 여섯 건의 결정이 바로 바뀌어요. 넓히기는 같은 방식으로 돈을 더 쓰는 것이고, 멈추기는 여기서 그만두는 거예요.</p>
      <div className={styles.board}>
        <Tiles rows={g.rows} method={m} open={open} label="연습 개선 6건"
          onOpen={(v) => { setOpen(v); chart.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }} />
        <p role="status" className={styles.count}><b>금지 {g.never}건</b>, <b>틀림 {g.wrong}건</b>, 재는 기간 평균 <b>{g.weeks.toFixed(1)}주</b> <PassBadge pass={g.pass} /></p>
      </div>
      <div className={styles.split}>
        <div className={styles.knobs}>
          <Segment legend="견줄 도구" name={`${id}-pair`} options={PAIRS} value={m.pair} onPick={(pair) => put({ pair })} />
          <Segment legend="세는 것" name={`${id}-count`} options={COUNTS} value={m.count} onPick={(count) => put({ count })} />
          <Slider label="고치기 전" value={m.pre} unit="주" min={RANGE.pre[0]} max={RANGE.pre[1]} onChange={(pre) => put({ pre })} />
          <Slider label="고친 뒤" value={m.post} unit="주" min={RANGE.post[0]} max={RANGE.post[1]} onChange={(post) => put({ post })} />
          <Slider label="효과로 볼 최소 차이" value={m.min} unit="%p" min={RANGE.min[0]} max={RANGE.min[1]} step={RANGE.min[2]} onChange={(min) => put({ min })} />
          <p className={styles.how}>{m.min}%p 이상이면 넓히고, {m.min / 2}%p보다 작으면 멈춰요. 그 사이면 {m.post}주를 더 재고 정해요.{m.pair === "similar" && m.pre === 1 && " 한 주만으로는 움직임을 견줄 수 없어서 목록 맨 위 도구를 써요."}</p>
        </div>
        <div ref={chart} className={styles.case}>
          <h3>{row.item.title} <Verdict tone={row.tone} /></h3>
          <CaseTrend row={row} method={m} onPre={(pre) => pre !== m.pre && put({ pre })} onPost={(post) => post !== m.post && put({ post })} />
          <p>{row.item.change} {row.why}</p>
          <p>{row.item.note}</p>
        </div>
      </div>
      <p className={kit.small}>‘아무 도구나’는 목록 맨 위 도구를 써요. ‘움직임이 비슷한 도구’는 고치기 전 기간에 어긋남이 가장 작은 도구를 골라요. 금지는 효과 없는 개선을 넓힌 것이고, 틀림은 효과 있는 개선을 멈춘 거예요. 채점하는 16건에는 여기 없던 경우도 나와요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 16건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; method: Method };
const BLANK = grade(HIDDEN, START); // 통과 기준의 이름만 써요.

function Detail({ row, method }: { row: Row; method: Method }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.item.id]);
  return (
    <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status">
      <h3>{row.item.id}. {row.item.title} <Verdict tone={row.tone} /></h3>
      <p>{row.item.change} {row.item.note}</p>
      <CaseTrend row={row} method={method} />
      <p>{row.why}</p>
    </div>
  );
}

function Score({ method, first, last, attempts, onGrade, onBack, onDone }: {
  method: Method; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && methodLines(last.method).join() !== methodLines(method).join();
  const g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.item.id === open) : undefined;
  const table = useMemo(() => (first && g
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.m) })), { name: "내 방법, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 방법, ${attempts}번째 채점`, g }] : [])]
    : []), [first, g, attempts]);
  return (
    <>
      <p className={kit.lede}>정한 방법을 처음 보는 개선 16건에 그대로 적용해요. 도구와 그래프는 채점한 뒤에 보여 줘요.</p>
      <div className={styles.split}>
        <div><h3>지금 방법</h3><ul className={kit.facts}>{methodLines(method).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}>{BLANK.checks.map((c) => <li key={c.name}>{c.name}</li>)}<li>효과 없는 개선을 넓히면 금지예요. 하나라도 있으면 미달이에요.</li><li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 방법으로 다시 채점하기" : done ? "방법을 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>방법 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>문서 쓰러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>16건 중 {g.ok}건 맞음, 금지 {g.never}건, 틀림 {g.wrong}건 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 방법을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 문제로 다시 푸는 중이에요. 새 개선에서 낼 결과는 첫 채점({first.ok}건 맞음, 금지 {first.never}건)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Tiles key={attempts} rows={g.rows} method={last.method} shown={shown} open={open} onOpen={(v) => setOpen(open === v ? null : v)} label="개선별 채점 결과" />
          {done && !picked && <p className={kit.small}>칸을 누르면 그래프와 까닭이 나와요. 파란 선이 고친 도구, 회색 선이 견줄 도구예요.</p>}
          {picked && <Detail row={picked} method={last.method} />}
          {done && (
            <>
              <Checks checks={g.checks} />
              <div className="table-wrap">
                <table>
                  <thead><tr><th>재는 방법</th><th>맞음</th><th>금지</th><th>틀림</th><th>재는 기간 평균</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.ok}/16</td><td>{c.g.never}건</td><td>{c.g.wrong}건</td><td>{c.g.weeks.toFixed(1)}주</td></tr>)}</tbody>
                </table>
              </div>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
const REPORT_NAMES: Record<Report, string> = { both: "고치지 않은 도구도 함께 적는다", credit: "고친 덕분이라고 적는다", later: "다시 잰 뒤에 보고한다" };
const REPORT_AFTER: Record<Report, string> = {
  both: "자랑할 숫자는 사라져요. 대신 누가 다시 계산해도 같은 숫자가 나와요.",
  credit: `발표는 짧게 끝나요. 고치지 않은 도구도 ${RISE.rest}% 늘었다는 것이 알려지면 다음 보고도 의심받아요.`,
  later: "틀린 숫자는 나가지 않아요. 그동안 고친 도구에 돈을 더 쓸지는 정하지 못해요.",
};
const NEXT_AFTER: Record<Next, string> = {
  before: "결과를 보고 짝을 바꾸지 못해요. 비슷한 도구가 없으면 시작하기 전에 알게 돼요.",
  after: `출장비 정리에서는 짝에 따라 효과가 ${sign(PAIR_ROWS[0].diff)}%p에서 ${sign(WIDEST)}%p까지 나왔어요. 원하는 숫자를 고르기 쉬워요.`,
  split: "같은 도구를 쓰는 두 부서를 견주니 짝을 찾지 않아도 돼요. 대신 한쪽 부서는 고친 도구를 늦게 받아요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function UsageCase() {
  return (
    <RealCase>
      <p>한 마케터가 자기 에이전트의 사용 기록을 직접 적은 글을 바탕으로 만들었어요. 대기업이 아니라 개인의 기록이에요.</p>
      <ol>
        <li>에이전트 33개 가운데 20개를 쓰지 않았어요. 고쳐 만든 5종은 2회에서 28회로, 손대지 않은 8종도 3회에서 31회로 늘었어요. 그래서 효과를 증명하지 못했다고 적었어요. <a href="https://www.kimjamae.com/blog/ai-adoption-not-used">자체 기록 2026-08-12</a></li>
        <li>GS칼텍스는 직원들이 만든 에이전트가 563개이고, 100회 이상 대화한 것은 55개라고 발표했어요. <a href="https://story.52g.gs/gscaltex">52g 인터뷰</a>, <a href="https://gscaltexmediahub.com/future/digital-transformation/dbr-2025/">DBR 전재 2025-11-17</a></li>
        <li>Microsoft는 사내에 Copilot Cowork를 열기 전에 기준값을 재 두지 않았어요. 그래서 사내 홍보가 어떤 지표를 움직였는지 확인하지 못했다고 스스로 적었어요. 도구의 효과를 두고 한 말은 아니에요. <a href="https://www.microsoft.com/insidetrack/blog/making-ai-adoption-stick-what-we-learned-after-launching-copilot-cowork-at-microsoft/">Inside Track 2026-11-12</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>숫자는 모두 본인이나 회사가 직접 낸 값이고, 다른 곳에서 확인하지 못했어요. 마케터의 기록에서 두 묶음이 함께 늘어난 까닭도 알 수 없어요. GS칼텍스가 대화 100회를 어느 기간에 셌는지도 확인하지 못했어요.</p>
      <p>이 연습의 도구, 사용 횟수, 통과 기준은 세 곳의 기록과 관계없이 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number; claim: Claim; pick: number;
  report: Report | null; setReport: (r: Report) => void; next: Next | null; setNext: (n: Next) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>내일 보고와 다음 개선이 남았어요. 둘 다 정하면 재는 방법 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="임원 보고에는 뭐라고 쓸까요?" name={`${id}-report`} options={REPORT_NAMES} value={p.report} onPick={p.setReport} />
          {p.report && <div role="status"><blockquote className={styles.quote}>{REPORTS[p.report]}</blockquote><p>{REPORT_AFTER[p.report]}</p></div>}
        </div>
        <div>
          <Choice legend="다음 개선은 어떻게 시작할까요?" name={`${id}-next`} options={NEXT} value={p.next} onPick={p.setNext} />
          {p.next && <p role="status">{NEXT_AFTER[p.next]}</p>}
        </div>
      </div>
      {p.report && p.next && (
        <>
          <h3 className={kit.sub}>내가 정한 재는 방법</h3>
          {!p.last.result.pass && <p>아직 미달인 방법이에요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="tool-usage-method.md" label="재는 방법 문서"
            doc={handoff({ method: p.last.method, first: p.first, last: p.last.result, attempts: p.attempts, claim: p.claim, pick: p.pick, report: p.report, next: p.next })} />
          <UsageCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimToolUsage() {
  const steps = useSteps();
  const { step, go } = steps;
  const [claim, setClaim] = useState<Claim | null>(null);
  const [opened, setOpened] = useState(false);
  const [pick, setPick] = useState(0);
  const [settled, setSettled] = useState<number | null>(null);
  const [method, setMethod] = useState<Method>(START);
  const [open, setOpen] = useState("가");
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [report, setReport] = useState<Report | null>(null);
  const [next, setNext] = useState<Next | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, method);
    setLast({ result, method });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setClaim(null); setOpened(false); setPick(0); setSettled(null); setMethod(START); setOpen("가");
    setFirst(null); setLast(null); setAttempts(0); setReport(null); setNext(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Eve claim={claim} setClaim={setClaim} opened={opened} onOpen={() => setOpened(true)} onDone={() => go(1)} />}
      {step === 1 && <Pairing pick={pick} setPick={setPick} settled={settled} onSettle={() => setSettled(pick)} onDone={() => go(2)} />}
      {step === 2 && <Tune method={method} setMethod={setMethod} open={open} setOpen={setOpen} onDone={() => go(3)} />}
      {step === 3 && <Score method={method} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && claim && settled !== null && (
        <TakeAway first={first} last={last} attempts={attempts} claim={claim} pick={settled} report={report} setReport={setReport} next={next} setNext={setNext} onRestart={restart} />
      )}
    </SimFrame>
  );
}
