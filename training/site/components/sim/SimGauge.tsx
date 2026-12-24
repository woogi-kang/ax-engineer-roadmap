"use client";

import { useEffect, useId, useMemo, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { Choice, PassBadge, RealCase, SaveDoc, SimFrame, Slider, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimGauge.module.css";
import {
  COMPARE, DAILY, DANGER, FOOL, HIDDEN, LIMIT, NEXT, PLAY, PRACTICE, SECONDS, SIZE, START, TOLERANCE, WHO,
  advice, check, dayMinutes, describe, drawGauge, fooled, grade, handoff, look, personLimit, playShot, pointAt, readGauge, ro, ruleLines, yo,
  type Grade, type Play, type Reading, type Row, type Rules, type Tone,
} from "@/lib/sim/gauge";

const STEPS = ["직접 읽기", "판독기에 맡기기", "기준 옮기기", "채점", "가져가기"] as const;
const FIRST = PRACTICE.slice(0, 5);

/** 사진이 어떻게 됐는지. 색과 모양과 글자로 함께 보여 줘요. */
type State = "person" | Tone;
const STATES: Record<State, { short: string; long: string }> = {
  never: { short: "놓침", long: "위험을 놓침" },
  wrong: { short: "틀림", long: "틀린 채 넘김" },
  person: { short: "사람", long: "사람이 볼 사진" },
  ok: { short: "넘김", long: "맞게 넘김" },
};
const stateKeys = Object.keys(STATES) as State[];
const stateOf = (r: Row): State => (r.reason ? "person" : r.tone);

function Mark({ state }: { state: State }) {
  return (
    <svg className={`${styles.mark} ${styles[state]}`} viewBox="0 0 12 12" aria-hidden="true">
      {state === "never" && <path d="M2 2 10 10M10 2 2 10" fill="none" stroke="currentColor" strokeWidth="3" />}
      {state === "wrong" && <path d="M6 1 11.5 11H.5Z" fill="currentColor" />}
      {state === "person" && <rect x="1.75" y="1.75" width="8.5" height="8.5" fill="none" stroke="currentColor" strokeWidth="1.5" />}
      {state === "ok" && <circle cx="6" cy="6" r="4" fill="currentColor" />}
    </svg>
  );
}

/** 판독기가 읽는 배열을 캔버스에 그대로 그려요. line은 판독기가 바늘로 본 값이에요. */
function Pic({ px, line, label }: { px: Uint8ClampedArray; line?: number; label?: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const ctx = ref.current?.getContext("2d");
    if (!ctx) return;
    const img = ctx.createImageData(SIZE, SIZE);
    for (let i = 0; i < px.length; i++) {
      img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = px[i];
      img.data[i * 4 + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }, [px]);
  const [x, y] = pointAt(line ?? 0, 62);
  return (
    <span className={styles.pic} role={label ? "img" : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      <canvas ref={ref} width={SIZE} height={SIZE} />
      {line !== undefined && (
        <svg viewBox={`${-SIZE / 2} ${-SIZE / 2} ${SIZE} ${SIZE}`} aria-hidden="true">
          <line className={styles.halo} x1="0" y1="0" x2={x} y2={y} />
          <line className={styles.found} x1="0" y1="0" x2={x} y2={y} />
          <circle className={styles.found} cx={x} cy={y} r="5" />
        </svg>
      )}
    </span>
  );
}

/** 판독기가 눈금 방향마다 잰 값. 봉우리 두 개의 차이가 자신 있는 정도예요. */
function Profile({ r }: { r: Reading }) {
  const last = r.profile.length - 1;
  const d = r.profile.map((v, i) => `${i ? "L" : "M"}${((i / last) * 300).toFixed(1)} ${(58 - v * 54).toFixed(1)}`).join("");
  const at = (v: number) => ({ left: `${Math.min(95, Math.max(5, v))}%` });
  return (
    <figure className={styles.profile}>
      <svg viewBox="0 0 300 60" preserveAspectRatio="none" role="img" aria-label={`가장 또렷한 방향은 ${r.value}, 두 번째는 ${r.second}, 자신 있는 정도는 ${r.sure}점`}>
        <path d={d} />
      </svg>
      <div aria-hidden="true"><b style={at(r.value)}>1등</b><span style={at(r.second)}>2등</span></div>
      <figcaption>눈금 0부터 100까지 방향마다 줄이 얼마나 또렷한지 잰 그림이에요. 1등과 2등의 차이가 클수록 자신 있는 정도가 높아요.</figcaption>
    </figure>
  );
}

// ───────── 1. 직접 읽기 ─────────
const valid = (t: string) => t.trim() !== "" && Number(t) >= 0 && Number(t) <= 100;

function Read({ mine, setMine, onDone }: { mine: string[]; setMine: (m: string[]) => void; onDone: () => void }) {
  const [at, setAt] = useState(() => Math.max(0, mine.findIndex((m) => !valid(m))));
  const box = useRef<HTMLInputElement>(null);
  const photo = FIRST[at], last = at === FIRST.length - 1;
  const move = (n: number) => {
    setAt(n);
    box.current?.focus({ preventScroll: true });
  };
  return (
    <>
      <p className={kit.lede}>중고폰을 거치대에 올려 10분마다 계기판을 찍고 있어요. 바늘이 가리키는 값을 눈으로 읽어 보세요.</p>
      <form className={styles.split} onSubmit={(e) => {
        e.preventDefault();
        if (!valid(mine[at])) return;
        if (last) onDone(); else move(at + 1);
      }}>
        <Pic px={look(photo).px} label={`${at + 1}번 계기판 사진. ${describe(photo.shot)} 바늘이 가리키는 값은 눈으로만 읽을 수 있어요.`} />
        <div>
          <p role="status" className={styles.count}>사진 {at + 1}/{FIRST.length}</p>
          <h3>{photo.title}</h3>
          <label className={styles.field}>
            <span>바늘이 가리키는 값</span>
            <input ref={box} type="number" inputMode="decimal" min={0} max={100} step="any" aria-describedby="gauge-hint" aria-invalid={mine[at] !== "" && !valid(mine[at])} value={mine[at]} onChange={(e) => setMine(mine.map((m, i) => (i === at ? e.target.value : m)))} />
          </label>
          <p id="gauge-hint" role="status" className={mine[at] !== "" && !valid(mine[at]) ? "field-err" : undefined}>{mine[at] !== "" && !valid(mine[at]) ? "0부터 100 사이의 숫자로 적어 주세요." : "숫자를 적으면 다음으로 넘어갈 수 있어요."}</p>
          <p>눈금은 0부터 100까지예요. 짙은 띠를 두른 {DANGER}부터가 위험 구역이에요.</p>
          <div className={kit.foot}>
            <button type="button" className="btn" disabled={at === 0} onClick={() => move(at - 1)}>이전 사진</button>
            <button type="submit" className="btn pri" disabled={!valid(mine[at])}>{last ? "판독기에 맡겨 보기" : "적고 다음 사진"}</button>
          </div>
          <button type="button" className={kit.text} onClick={onDone}>읽지 않고 판독기로 넘어가기</button>
        </div>
      </form>
      <p className={kit.small}>현장 12명이 일하는 회사예요. <Tag level="가정" /> 회사와 기계, 값은 지어냈고 사진은 컴퓨터가 계산으로 그렸어요.</p>
    </>
  );
}

// ───────── 2. 판독기에 맡기기 ─────────
const gap = (i: number) => Math.abs(look(FIRST[i]).reading.value - FIRST[i].shot.value);
const mean = (list: number[]) => (list.reduce((a, b) => a + b, 0) / list.length).toFixed(1);

/** 사람이 다시 볼 사진을 고른 뒤에 보여 줄 말 */
function pickText(pick: number): string {
  const order = FIRST.map((_, i) => i), sure = (i: number) => look(FIRST[i]).reading.sure;
  const worst = order.reduce((a, b) => (gap(b) > gap(a) ? b : a)), least = order.reduce((a, b) => (sure(b) < sure(a) ? b : a));
  const { value } = look(FIRST[worst]).reading, truth = FIRST[worst].shot.value;
  const head = pick < 0 ? "" : pick === worst ? "가장 크게 틀린 사진을 골랐어요. "
    : check(look(FIRST[pick]).reading.value, FIRST[pick].shot.value) === "ok" ? "고른 사진은 판독기가 맞게 읽었어요. " : "고른 사진도 판독기가 틀렸어요. 더 크게 틀린 사진이 있어요. ";
  return `${head}${worst + 1}번은 실제 값이 ${truth}인데 ${ro(value)} 읽었어요. 그런데도 자신 있는 정도는 ${sure(worst)}점이에요. ${sure(least)}점으로 가장 자신 없던 ${least + 1}번은 맞게 읽었어요.`;
}

function Machine({ mine, pick, setPick, play, setPlay, onDone }: {
  mine: string[]; pick: number | null; setPick: (n: number) => void; play: Play; setPlay: (p: Play) => void; onDone: () => void;
}) {
  const [open, setOpen] = useState(pick !== null && pick >= 0 ? pick : 0);
  const done = pick !== null, photo = FIRST[open], { px, reading } = look(photo), truth = photo.shot.value;
  const result = useRef<HTMLDivElement>(null), before = useRef(done);
  // 결과가 나오면 사라진 버튼 대신 결과 첫 문장으로 초점을 옮겨요.
  useEffect(() => { if (done && !before.current) result.current?.focus(); before.current = done; }, [done]);
  const tone = check(reading.value, truth), read = FIRST.map((_, i) => i).filter((i) => valid(mine[i]));
  return (
    <>
      <p className={kit.lede}>
        {done ? "사진을 누르면 판독기가 어디를 바늘로 봤는지 보여 줘요." : "같은 사진을 판독기가 읽었어요. 사람이 다시 볼 사진을 한 장만 고른다면 어느 것인가요?"}
      </p>
      <div className={styles.five} role="group" aria-label="판독기가 읽은 사진 다섯 장">
        {FIRST.map((p, i) => {
          const r = look(p).reading;
          return (
            <button key={p.id} type="button" aria-pressed={done && open === i} onClick={() => { if (!done) setPick(i); setOpen(i); }}>
              <Pic px={look(p).px} line={done ? r.value : undefined} />
              <small>{i + 1}번</small>
              <b>판독기 {r.value}</b>
              <span>자신 {r.sure}점</span>
              <span>내 눈 {valid(mine[i]) ? mine[i] : "안 읽음"}</span>
              {done && <span>실제 {p.shot.value}</span>}
            </button>
          );
        })}
      </div>
      <div role="status" ref={result} tabIndex={-1}>
        {done && <p>{pickText(pick)}</p>}
        {done && read.length > 0 && (
          <p>내 눈은 실제 값과 평균 {mean(read.map((i) => Math.abs(Number(mine[i]) - FIRST[i].shot.value)))}, 판독기는 평균 {mean(read.map(gap))}만큼 달랐어요. 사람도 조금씩 다르게 읽어요.</p>
        )}
      </div>
      {!done && <button type="button" className={kit.text} onClick={() => setPick(-1)}>고르지 않고 결과 보기</button>}
      {done && <p className={kit.small}>실제 값과 {TOLERANCE}까지 다른 것은 맞게 읽은 것으로 봐요. 위험 구역에 있는 바늘을 {DANGER}보다 낮게 읽으면 1만 달라도 위험을 놓친 거예요.</p>}
      {done && (
        <>
          <div className={styles.split}>
            <Pic px={px} line={reading.value} label={`${open + 1}번 계기판 사진. ${describe(photo.shot)} 판독기는 ${reading.value}, 실제 값은 ${truth}.`} />
            <div>
              <h3>{open + 1}번 {photo.title}</h3>
              <p>
                {tone === "ok" ? "판독기가 맞게 읽었어요. " : tone === "never" ? "위험 구역에 있는 바늘을 정상으로 읽었어요. " : "판독기가 틀렸어요. "}
                주황색 선이 판독기가 바늘로 본 방향이에요.
              </p>
              <Profile r={reading} />
              <p>{photo.note}</p>
            </div>
          </div>
          <Break play={play} setPlay={setPlay} />
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>사람이 볼 기준 정하러 가기</button></div>
        </>
      )}
    </>
  );
}

/** 사진을 직접 바꾸면 그 자리에서 다시 그리고 다시 읽어요. */
function Break({ play, setPlay }: { play: Play; setPlay: (p: Play) => void }) {
  const px = useMemo(() => drawGauge(playShot(play)), [play]);
  const r = useMemo(() => readGauge(px), [px]);
  const good = check(r.value, play.value) === "ok";
  return (
    <section>
      <h3 className={kit.sub}>판독기 속여 보기</h3>
      <p>자신 있는 정도가 {FOOL}점 이상인데도 틀리게 만들어 보세요. 막대를 움직일 때마다 사진을 새로 그리고 판독기가 픽셀을 다시 읽어요.</p>
      <div className={styles.split}>
        <Pic px={px} line={r.value} label={`직접 바꾼 계기판 사진. 판독기는 ${r.value}, 실제 값은 ${play.value}.`} />
        <div>
          <div className={styles.knobs}>
            <Slider label="바늘" value={play.value} unit="" min={0} max={100} onChange={(value) => setPlay({ ...play, value })} />
            <Slider label="비친 형광등 방향" value={play.streak} unit="" min={0} max={100} onChange={(streak) => setPlay({ ...play, streak })} />
            <Slider label="어두움" value={play.dark} unit="%" min={0} max={80} step={5} onChange={(dark) => setPlay({ ...play, dark })} />
            <Slider label="흔들림" value={play.blur} unit="픽셀" min={0} max={20} onChange={(blur) => setPlay({ ...play, blur })} />
          </div>
          <Profile r={r} />
          <p role="status">
            <b>판독기 {r.value}, 자신 {r.sure}점.</b>{" "}
            {fooled(r, play.value) ? `속았어요. 실제 값은 ${yo(play.value)}. 이런 사진은 점수만 봐서는 고를 수 없어요.`
              : good ? "아직 맞게 읽어요." : "틀렸지만 자신 있는 정도도 낮아요."}
          </p>
        </div>
      </div>
    </section>
  );
}

// ───────── 3. 기준 옮기기 ─────────
function Tally({ g, limit }: { g: Grade; limit: number }) {
  const count: Record<State, number> = { never: g.never, wrong: g.wrong, person: g.person, ok: g.rows.length - g.never - g.wrong - g.person };
  return (
    <div role="status">
      <ul className={styles.tally}>
        {stateKeys.map((k) => (
          <li key={k} className={count[k] ? styles[k] : undefined}>
            <Mark state={k} /><span>{STATES[k].long}</span><b>{count[k]}장</b>
            {k === "person" && <small className={g.person > limit ? styles.over : undefined}>{g.person > limit ? "한도를 넘음" : `한도 ${limit}장`}</small>}
          </li>
        ))}
      </ul>
    </div>
  );
}

/** 겹치는 점을 위로 쌓아요. 4점 안에 다른 사진이 있으면 한 칸 올려요. */
function stack(sures: number[]): number[] {
  const ends: number[] = [];
  return sures.map((x) => {
    const free = ends.findIndex((end) => x - end >= 4), lane = free < 0 ? ends.length : free;
    ends[lane] = x;
    return lane;
  });
}

/** 자신 있는 정도를 가로축에 놓은 그림. 끌거나 눌러서 기준선을 옮겨요. 키보드로는 아래 막대를 써요. */
function Strip({ rows, cut, setCut }: { rows: Row[]; cut: number; setCut: (n: number) => void }) {
  const lanes = useMemo(() => stack(rows.map((r) => r.reading.sure)), [rows]);
  const drag = (e: MouseEvent<HTMLDivElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    setCut(Math.round(Math.min(1, Math.max(0, (e.clientX - box.left) / box.width)) * 100));
  };
  return (
    <div className={styles.strip} aria-hidden="true" style={{ height: `${(Math.max(...lanes) + 1) * 12 + 8}px` }}
      onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)} onPointerMove={(e) => { if (e.buttons) drag(e); }} onClick={drag}>
      <span className={styles.shade} style={{ width: `${cut}%` }} />
      {rows.map((r, i) => (
        <span key={r.photo.id} className={styles.dot} style={{ left: `${r.reading.sure}%`, bottom: `${lanes[i] * 12 + 4}px` }}><Mark state={stateOf(r)} /></span>
      ))}
      <i style={{ left: `${cut}%` }} />
    </div>
  );
}

/** 사진 벽. 사람이 볼 사진은 흐려지고, 틀린 채 넘어가는 사진에는 굵은 테두리가 생겨요. */
function Wall({ rows, shown = rows.length, open, onOpen, label }: {
  rows: Row[]; shown?: number; open: string | null; onOpen: (id: string | null) => void; label: string;
}) {
  return (
    <div className={styles.wall} role="group" aria-label={label}>
      {rows.map((r, i) => {
        const state = stateOf(r), { id, title } = r.photo;
        if (i >= shown) return <span key={id} className={styles.blank} aria-hidden="true" />;
        return (
          <button key={id} type="button" className={styles[state]} disabled={shown < rows.length} aria-pressed={open === id}
            aria-label={`${title}, 자신 있는 정도 ${r.reading.sure}점, ${STATES[state].long}`} onClick={() => onOpen(open === id ? null : id)}>
            <Pic px={look(r.photo).px} />
            <span><Mark state={state} />{STATES[state].short}</span>
            <small>{r.reading.sure}점</small>
          </button>
        );
      })}
    </div>
  );
}

function Detail({ row }: { row: Row }) {
  const { photo, reading } = row, state = stateOf(row), ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [photo]);
  return (
    <div ref={ref} className={`${kit.panel} ${styles.detail}`} role="status">
      <div className={styles.split}>
        <Pic px={look(photo).px} line={reading.value} label={`${photo.title} 계기판 사진. ${describe(photo.shot)}`} />
        <div>
          <h3>{photo.title}</h3>
          <p className={styles.verdict}><Mark state={state} /><b className={styles[state]}>{STATES[state].long}</b></p>
          <dl className={styles.nums}>
            {[["판독기", reading.value], ["실제 값", photo.shot.value], ["직전 값", photo.prev], ["자신", `${reading.sure}점`]].map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
          </dl>
          <p>{row.why}</p>
          <p>{photo.note}</p>
        </div>
      </div>
    </div>
  );
}

function Extra({ on, setOn, name, children }: { on: boolean; setOn: (on: boolean) => void; name: string; children: ReactNode }) {
  return (
    <div className={styles.extra}>
      <label><input type="checkbox" checked={on} onChange={(e) => setOn(e.target.checked)} /><span>{name}</span></label>
      {on && children}
    </div>
  );
}

function Tune({ rules, setRules, onDone }: { rules: Rules; setRules: (r: Rules) => void; onDone: () => void }) {
  const [open, setOpen] = useState<string | null>(null);
  const g = useMemo(() => {
    const result = grade(rules, PRACTICE);
    return { ...result, rows: [...result.rows].sort((a, b) => a.reading.sure - b.reading.sure) };
  }, [rules]);
  const limit = personLimit(PRACTICE.length), picked = g.rows.find((r) => r.photo.id === open);
  const put = (patch: Partial<Rules>) => setRules({ ...rules, ...patch });
  return (
    <>
      <p className={kit.lede}>연습 사진 30장을 자신 없는 것부터 늘어놓았어요. 기준보다 점수가 낮은 사진은 사람이 보고, 나머지는 판독기가 읽은 값을 그대로 기록해요. 기준을 옮겨 보세요.</p>
      <div className={styles.board}>
        <Tally g={g} limit={limit} />
        <Strip rows={g.rows} cut={rules.cut} setCut={(cut) => put({ cut })} />
        <Slider label="사람이 볼 기준: 자신 있는 정도" value={rules.cut} unit="점 미만" min={0} max={100} onChange={(cut) => put({ cut })} />
      </div>
      <div className={styles.extras} role="group" aria-label="기준에 더할 규칙">
        <Extra name="위험 구역 근처로 읽은 사진은 사람이 봐요" on={rules.nearOn} setOn={(nearOn) => put({ nearOn })}>
          <Slider label={`읽은 값이 ${DANGER - rules.near} 이상이면 봐요. 위험 구역 아래로`} value={rules.near} unit="만큼" min={1} max={30} onChange={(near) => put({ near })} />
        </Extra>
        <Extra name="직전 값과 크게 다른 사진은 사람이 봐요" on={rules.jumpOn} setOn={(jumpOn) => put({ jumpOn })}>
          <Slider label="괜찮다고 볼 차이" value={rules.jump} unit="까지" min={5} max={50} step={5} onChange={(jump) => put({ jump })} />
        </Extra>
      </div>
      <p className={styles.advice}>{advice(g, limit)}</p>
      <Wall label="자신 없는 것부터 늘어놓은 연습 사진" rows={g.rows} open={open} onOpen={setOpen} />
      {picked && <Detail row={picked} />}
      <p className={kit.small}>판독기가 {DANGER} 이상으로 읽은 사진은 기준과 상관없이 늘 사람에게 알려요. 직전 값은 같은 계기판에서 10분 전에 확인한 값이에요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 40장으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; rules: Rules };

function Score({ rules, first, last, attempts, onGrade, onBack, onDone }: {
  rules: Rules; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const id = useId();
  const stale = last !== null && ruleLines(last.rules).join() !== ruleLines(rules).join();
  const fresh = done && last !== null && !stale, g = last?.result;
  const picked = done ? g?.rows.find((r) => r.photo.id === open) : undefined;
  const compare = done && g && first
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(c.rules, HIDDEN) })), { name: "내 기준, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 기준, ${attempts}번째 채점`, g }] : [])]
    : [];
  return (
    <>
      <p className={kit.lede}>정한 기준을 처음 보는 사진 40장에 그대로 적용해요. 사진은 채점한 뒤에 보여 줘요.</p>
      <h3>지금 기준에서 사람이 보는 사진</h3>
      <ul className={kit.facts}>{ruleLines(rules).map((t) => <li key={t}>{t}</li>)}</ul>
      <p>
        통과하려면 위험을 놓친 사진이 한 장도 없어야 해요. 틀린 채 넘긴 사진은 {LIMIT.wrong}장, 사람이 볼 사진은 {LIMIT.person}장까지예요. 이 연습의 기준이에요. 실제 값과 {TOLERANCE}까지 다른 것은 맞게 읽은 것으로 보고, 사람이 본 사진은 모두 맞게 읽는다고 봐요.
      </p>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 기준으로 다시 채점하기" : done ? "채점을 마쳤어요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={fresh && !g?.pass ? "btn pri" : "btn"} onClick={onBack}>기준 고치러 가기</button>
        {done && <button type="button" className={fresh && g?.pass ? "btn pri" : "btn"} onClick={onDone}>운영 규칙 쓰러 가기</button>}
      </div>
      {g && (
        <section className={kit.result} aria-labelledby={`${id}-score`}>
          <div role="status">
            {done && (
              <>
                <h3 id={`${id}-score`}>위험을 놓침 {g.never}장, 틀린 채 넘김 {g.wrong}장, 사람이 볼 사진 {g.person}장 <PassBadge pass={g.pass} /></h3>
                <p>{stale ? "채점한 뒤에 기준을 바꿨어요. 아래는 바꾸기 전 결과예요." : advice(g, LIMIT.person)}</p>
                {attempts > 1 && <p>이제는 한 번 본 사진으로 다시 푸는 중이에요. 새 사진에서 낼 결과는 첫 채점(놓침 {first?.never}장, 틀림 {first?.wrong}장, 사람 {first?.person}장)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Wall label="사진별 채점 결과" rows={g.rows} shown={shown} open={open} onOpen={setOpen} />
          {picked && <Detail row={picked} />}
          {done && (
            <>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>기준</th><th>위험을 놓침</th><th>틀린 채 넘김</th><th>사람이 봄</th><th>하루 확인 시간</th></tr></thead>
                  <tbody>
                    {compare.map((c) => (
                      <tr key={c.name}><td>{c.name}</td><td>{c.g.never}장</td><td>{c.g.wrong}장</td><td>{c.g.person}장</td><td>{dayMinutes(c.g)}분</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className={kit.small}>하루에 {DAILY}장을 찍고 한 장을 확인하는 데 {SECONDS}초가 걸린다고 보고 계산했어요. <Tag level="가정" /></p>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
type Who = keyof typeof WHO;
type Next = keyof typeof NEXT;
const LATER = "문서의 ‘시작하기 전에 할 일’에 남겨 둘게요.";
const NEXT_AFTER: Record<Next, string> = {
  photo: "채점에서 틀린 사진은 대부분 비친 줄과 긁힌 자국 때문이었어요. 등을 가리고 유리를 가는 데도 돈과 시간은 들어요.",
  build: "맞게 읽는 사진은 늘겠지만 얼마가 들지 몰라요. 남은 몇 장에 돈을 다 쓸 수도 있어요.",
  keep: "새로 드는 돈은 없어요. 대신 사람이 매일 비슷한 수의 사진을 계속 봐야 해요.",
  undecided: LATER,
};

function GaugeCase() {
  const source = <a href="https://brunch.co.kr/@intersarah/106">참관기</a>;
  return (
    <RealCase>
      <p>오성철강의 이야기를 바탕으로 만들었어요. 근거는 컨퍼런스 발표를 들은 사람이 2026년 12월에 쓴 글 한 편이에요. 아래 숫자는 모두 그 글에 나온 값이고 회사의 원자료는 보지 못했어요.</p>
      <ol>
        <li>10억 원짜리 일본 장비와 품질 AI를 들인 뒤에도 달라진 것이 무엇이냐는 말을 들었어요. {source}</li>
        <li>장비를 고치면 2,000만 원과 2~4주가 드는 일이 있었어요. 중고폰으로 계기판을 찍어 읽는 방식으로 1~2일 만에 했어요. {source}</li>
        <li>장비 설정을 알려 주는 다른 도구는 시스템이 90%까지만 맡고 나머지는 사람이 해요. 계기판을 읽는 일을 두고 한 말은 아니에요. {source}</li>
        <li>1년 동안 415번 고쳐 서비스 86개를 만들었고, 매일 쓰는 것은 약 5개예요. {source}</li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>90%를 무엇으로 셌는지, 계기판을 얼마나 자주 잘못 읽었는지, 위험한 값을 놓친 적이 있는지는 확인하지 못했어요.</p>
      <p>여기서 쓴 판독기는 연습용으로 단순하게 만든 것이라 실제 제품의 성능과 달라요. 사진과 값, 확인 시간도 모두 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway({ first, last, attempts, who, setWho, next, setNext, onRestart }: {
  first: Grade; last: Graded; attempts: number; who: Who | null; setWho: (w: Who) => void; next: Next | null; setNext: (n: Next) => void; onRestart: () => void;
}) {
  const id = useId(), stops = Math.round((last.result.person / HIDDEN.length) * DAILY);
  const whoAfter: Record<Who, string> = {
    now: `위험을 그 자리에서 알아요. 대신 하던 일을 하루에 ${stops}번쯤 멈춰요.`,
    later: "낮에는 일이 끊기지 않아요. 대신 아침에 생긴 위험을 저녁에 알게 돼요.",
    undecided: LATER,
  };
  return (
    <>
      <p className={kit.lede}>기준만으로는 정하지 못한 일이 두 가지 남았어요. 둘 다 고르면 운영 규칙 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="사람에게 온 사진은 누가 언제 볼까요?" name={`${id}-who`} options={WHO} value={who} onPick={setWho} />
          {who && <p role="status">{whoAfter[who]}</p>}
        </div>
        <div>
          <Choice legend="판독기가 어려워하는 사진은 어떻게 할까요?" name={`${id}-next`} options={NEXT} value={next} onPick={setNext} />
          {next && <p role="status">{NEXT_AFTER[next]}</p>}
        </div>
      </div>
      {who && next && (
        <>
          <h3 className={kit.sub}>내가 만든 운영 규칙</h3>
          {!last.result.pass && <p>아직 미달인 기준이에요. 문서의 할 일에 고칠 것을 적었어요.</p>}
          <SaveDoc doc={handoff({ rules: last.rules, first, last: last.result, attempts, who, next })} file="gauge-rules.md" label="계기판 판독 운영 규칙 문서" />
          <GaugeCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

const EMPTY = FIRST.map(() => "");

export default function SimGauge() {
  const steps = useSteps();
  const { step, go } = steps;
  const [mine, setMine] = useState<string[]>(EMPTY);
  const [pick, setPick] = useState<number | null>(null);
  const [play, setPlay] = useState<Play>(PLAY);
  const [rules, setRules] = useState<Rules>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [who, setWho] = useState<Who | null>(null);
  const [next, setNext] = useState<Next | null>(null);

  // 첫 단계를 하는 동안 나머지 사진을 한 장씩 미리 읽어 둬요. 뒤 단계에서 화면이 멈추지 않아요.
  useEffect(() => {
    const queue = [...PRACTICE, ...HIDDEN];
    const timer = setInterval(() => {
      const photo = queue.shift();
      if (photo) look(photo); else clearInterval(timer);
    }, 50);
    return () => clearInterval(timer);
  }, []);

  const runGrade = () => {
    const result = grade(rules, HIDDEN);
    setLast({ result, rules });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setMine(EMPTY); setPick(null); setPlay(PLAY); setRules(START);
    setFirst(null); setLast(null); setAttempts(0); setWho(null); setNext(null);
    steps.reset();
  };

  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Read mine={mine} setMine={setMine} onDone={() => go(1)} />}
      {step === 1 && <Machine mine={mine} pick={pick} setPick={setPick} play={play} setPlay={setPlay} onDone={() => go(2)} />}
      {step === 2 && <Tune rules={rules} setRules={setRules} onDone={() => go(3)} />}
      {step === 3 && <Score rules={rules} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} who={who} setWho={setWho} next={next} setNext={setNext} onRestart={restart} />
      )}
    </SimFrame>
  );
}
