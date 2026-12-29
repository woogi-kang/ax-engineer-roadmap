"use client";

import { Fragment, useEffect, useId, useRef, useState, type ReactNode } from "react";
import Fold from "../ax/Fold";
import styles from "./SimOrderCount.module.css";
import { Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import {
  BASE, BUNDLE, CALL_LIMIT, CALL_MINUTES, CHECK, FIELDS, FORM, HIDDEN, OPENING, PRACTICE, START, SWITCHES, WHEN, WRONG_LIMIT,
  byHour, checksOf, clock, closing, effect, grade, handoff, itemText, ordersOf, pieces, promptLines, review, samePrompt, tooLate, trouble, visits,
  type Field, type Form, type Grade, type Line, type Message, type Prompt, type Row, type Talk, type Tone, type When,
} from "@/lib/sim/order-count";

const STEPS = ["대화 보기", "지시 고치기", "채점", "픽업하는 날", "가져가기"] as const;
const SHORT = ["대화", "지시", "채점", "픽업", "가져가기"] as const;
const opening = grade(OPENING, START);
const base = grade(HIDDEN, START);
const ALL_FIELDS = Object.keys(FIELDS) as Field[];
type Graded = { g: Grade; prompt: Prompt };
type Touched = { line: Line; before: Prompt; after: Prompt };

// ───────── 표와 대화 ─────────
/** 가게에서 말하듯 적은 시각: 15:00 → 3시 */
const say = (t: number) => `${((Math.floor(t / 60) + 11) % 12) + 1}시${t % 60 === 30 ? " 반" : t % 60 ? ` ${t % 60}분` : ""}`;

/** AI가 돌려준 표. 어느 말에서 왔는지는 적혀 있지 않아요. */
function OrderTable({ g, prompt, fresh }: { g: Grade; prompt: Prompt; fresh?: ReadonlySet<number> }) {
  const line = (r: Row) => {
    const more = r.kind === "check" ? `모름: ${r.missing.map((f) => FIELDS[f]).join(", ")}` : [r.pack, ...r.notes].filter(Boolean).join(", ");
    return (
      <tr key={`${r.from[0]}${r.who}`} data-new={r.from.some((n) => fresh?.has(n)) ? "" : undefined}>
        <td>{r.who}</td>
        <td>{r.items.map((i) => i.name).join(", ") || "빈칸"}{more && <small>{more}</small>}</td>
        <td>{r.items.map((i) => i.qty ?? "빈칸").join(", ") || "빈칸"}</td>
        <td>{r.day} {r.time === null ? "빈칸" : say(r.time)}</td>
      </tr>
    );
  };
  const checks = checksOf(g.sheet);
  return (
    <>
      <div className={styles.sheet} role="region" aria-label="AI가 만든 표" tabIndex={0}>
        <table>
          <thead><tr><th>누가</th><th>무엇을</th><th>개수</th><th>언제</th></tr></thead>
          <tbody>{ordersOf(g.sheet).map(line)}</tbody>
          {checks.length > 0 && <tbody><tr><th colSpan={4}>확인 필요</th></tr>{checks.map(line)}</tbody>}
        </table>
      </div>
      <p className={styles.closing}>AI가 덧붙인 말: {closing(g.sheet, prompt)}</p>
    </>
  );
}

/** 표와 대화를 견주는 자리. 좁은 화면에서는 표가 위에 붙어 있고 대화만 움직여요. */
function Pair({ table, children }: { table: ReactNode; children: ReactNode }) {
  return (
    <div className={styles.pair}>
      <div className={styles.pin} data-pin=""><h3>AI가 만든 표</h3>{table}</div>
      <div className={styles.talk}><h3>카톡 대화</h3><ol className={styles.chat}>{children}</ol></div>
    </div>
  );
}

function Look({ picks, setPicks, checked, onCheck, onDone }: {
  picks: readonly number[]; setPicks: (p: number[]) => void; checked: boolean; onCheck: () => void; onDone: () => void;
}) {
  const id = useId();
  const { hit, missed, other } = review(OPENING, opening, picks);
  const lost = new Set([...hit, ...missed].flatMap((m) => m.truth.from));
  const said = (from: readonly number[]) => OPENING.messages.filter((m) => from.includes(m.n)).map((m) => m.text).join(" ");
  const shaky = opening.marks.filter((m) => m.tone === "wrong" && !m.truth.from.some((n) => picks.includes(n)));
  const toggle = (n: number) => setPicks(picks.includes(n) ? picks.filter((p) => p !== n) : [...picks, n]);
  return (
    <>
      <div className={styles.look}>
        <section className={styles.talk} aria-labelledby={`${id}-talk`}>
          <h3 id={`${id}-talk`}>카톡 {OPENING.messages.length}개</h3>
          <ol className={styles.chat}>
            {OPENING.messages.map((m) => {
              const gone = checked && lost.has(m.n);
              return (
                <li key={m.n} data-lost={gone ? "" : undefined}>
                  <label>
                    <b>{m.who}</b>
                    <input type="checkbox" className="sr-only" checked={picks.includes(m.n)} disabled={checked} onChange={() => toggle(m.n)} />
                    <span>{m.text}</span>
                  </label>
                  {gone && <em>표에 없어요</em>}
                </li>
              );
            })}
          </ol>
        </section>
        <section className={styles.made} aria-labelledby={`${id}-made`}>
          <h3 id={`${id}-made`}>AI가 만든 표 {opening.orders}줄</h3>
          <OrderTable g={opening} prompt={START} />
          <p className={styles.stat} role="status"><span>{checked ? `없어진 주문 가운데 ${hit.length}건을 찾았어요` : "없어진 주문"}</span><b>{opening.lost}건</b></p>
        </section>
      </div>
      <div className={kit.foot}>
        {checked
          ? <button type="button" className="btn pri" onClick={onDone}>지시 고치러 가기</button>
          : <button type="button" className="btn pri" onClick={onCheck}>{picks.length ? `${picks.length}개 골랐어요. 맞춰 보기` : "모르겠어요. 답 보기"}</button>}
      </div>
      <div className="ax-folds">
        {checked && (
          <Fold title="왜 빠졌나요?" open>
            {missed.map((m) => <p key={m.truth.id}><b>놓친 {m.truth.who}</b> “{said(m.truth.from)}” {m.truth.note}</p>)}
            {hit.map((m) => <p key={m.truth.id}><b>찾은 {m.truth.who}</b> “{said(m.truth.from)}” {m.truth.note}</p>)}
            {other.map((o) => <p key={o.m.n}><b>{o.m.who}</b> “{o.m.text}” {o.why}</p>)}
            <p>AI가 말한 {opening.orders}건은 자기가 만든 줄을 센 숫자예요. 넘긴 말이 있다는 이야기는 표 어디에도 없어요. 어제 하루로 넓히면 주문 40건이 37줄이 됐어요. <Tag level="가정" /></p>
            {shaky.map((m) => <p key={m.truth.id}>표에 있는 줄도 틀릴 수 있어요. {m.truth.who} 줄을 다시 보세요. {m.truth.note}</p>)}
          </Fold>
        )}
        <Fold title="어떤 가게인가요?">
          <p>G디저트는 사장 혼자 굽고 파는 가게예요. 주문은 하루 40건쯤이에요. <Tag level="가정" /> 어제 온 카톡을 AI가 표로 옮겨 줬어요. 위는 아침 한 시간 치예요. 표에 없는 주문을 대화에서 눌러 보세요.</p>
          <p>가게와 손님, 대화는 모두 지어낸 거예요. 여러 손님의 말을 온 순서대로 놓았어요.</p>
        </Fold>
      </div>
    </>
  );
}

// ───────── 말과 줄 이어 보기 ─────────
function RowCard({ row, name }: { row: Row; name: string }) {
  const made = (f: "qty" | "time") => row.made.includes(f) && <em>{f === "qty" ? "수량은 " : ""}지어낸 값</em>;
  return (
    <div className={styles.row} data-kind={row.kind}>
      <b>{name}</b>
      <ul>
        <li><small>물건</small>{row.items.map(itemText).join(", ") || "빈칸"}{made("qty")}</li>
        <li><small>받는 때</small>{row.day} {row.time === null ? "빈칸" : clock(row.time)}{made("time")}</li>
        {(row.pack || row.notes.length > 0) && <li><small>요청</small>{[row.pack, ...row.notes].filter(Boolean).join(", ")}</li>}
      </ul>
    </div>
  );
}

/** 말마다 어느 줄이 됐는지 바로 옆에 이어서 보여 줘요. */
function Joined({ talk, g, only, fresh }: { talk: Talk; g: Grade; only?: readonly number[]; fresh?: ReadonlySet<number> }) {
  const { rows, matched } = g.sheet, orders = ordersOf(g.sheet);
  const name = (r: Row) => r.kind === "order" ? `표 ${orders.indexOf(r) + 1}번째 줄` : r.kind === "cancel" ? "취소로 적음" : `확인 필요: ${r.missing.map((f) => FIELDS[f]).join(", ")}`;
  return (
    <ol className={styles.joined}>
      {talk.messages.filter((m) => !only || only.includes(m.n)).map((m) => {
        const mine = rows.filter((r) => r.from.includes(m.n)), starts = mine.filter((r) => r.from[0] === m.n);
        const marks = g.marks.filter((x) => x.truth.from[0] === m.n), order = g.marks.some((x) => x.truth.from.includes(m.n));
        return (
          <li key={m.n} data-new={fresh?.has(m.n) ? "" : undefined}>
            <div className={styles.bubble} data-used={mine.length ? "" : undefined}>
              <small>{m.n}번 {clock(m.at)} <b>{m.who}</b></small>
              {mine.length ? pieces(m.text).map((p, i) => p.field ? <mark key={i}>{p.text}</mark> : <Fragment key={i}>{p.text}</Fragment>) : m.text}
            </div>
            <div className={styles.fate} data-gone={mine.length ? undefined : ""}>
              {starts.map((r) => <RowCard key={r.who} row={r} name={name(r)} />)}
              {!starts.length && mine.length > 0 && <p>위의 ‘{name(mine[0])}’에 이어 붙었어요.</p>}
              {!mine.length && <p>{matched ? `남은 번호 ${m.n}번. 사장이 직접 읽어요.` : "표에 없어요."}{!order && " 주문이 아닌 말이에요."}</p>}
              {marks.map((k) => (
                <p key={k.truth.id}><Verdict tone={k.tone} /> {marks.length > 1 && <b>{k.truth.who} </b>}{(k.tone !== "ok" || k.asked || k.call) && k.why}</p>
              ))}
              {g.ghosts.filter((r) => r.from[0] === m.n).map((r) => <p key={r.who}><Verdict tone="wrong" /> 없던 주문이에요. 새 주문이 아닌 말이 한 줄이 됐어요.</p>)}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

// ───────── 지시문 ─────────
/** 하나만 고르거나(`many` 없음) 여러 개를 고르는 짧은 단추 묶음 */
function Seg<T extends string>({ legend, options, picked, many, onPick }: {
  legend: string; options: Partial<Record<T, string>>; picked: readonly T[]; many?: boolean; onPick: (v: T) => void;
}) {
  const id = useId();
  return (
    <fieldset className={styles.seg}>
      <legend>{legend}</legend>
      <div>
        {(Object.keys(options) as T[]).map((k) => (
          <label key={k}>
            <input type={many ? "checkbox" : "radio"} className="sr-only" name={id} checked={picked.includes(k)} onChange={() => onPick(k)} />
            <span>{options[k]}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

/** 지시를 한 줄씩 바꾸는 칸. 방금 바꾼 줄 바로 아래에 달라진 말을 보여 줘요. */
function PromptEditor({ prompt, messages, touched, onChange }: {
  prompt: Prompt; messages: readonly Message[]; touched: Touched | null; onChange: (t: Touched) => void;
}) {
  const seen = touched && effect(messages, touched.before, touched.after, touched.line);
  const put = (line: Line, change: Partial<Prompt>) => onChange({ line, before: prompt, after: { ...prompt, ...change } });
  const after = (line: Line) => touched?.line === line && seen && (
    <div className={styles.effect}>
      <b>{seen.say}</b>
      {seen.changes.slice(0, 3).map((c) => (
        <dl key={c.n}><dt>{c.who} “{c.text}”</dt><dd><small>전</small>{c.before}</dd><dd><small>뒤</small>{c.after}</dd></dl>
      ))}
      {seen.changes.length > 3 && <span>나머지 {seen.changes.length - 3}개는 대화에 표시했어요.</span>}
    </div>
  );
  const confirm = (f: Field) => put("confirm", { confirm: prompt.confirm.includes(f) ? prompt.confirm.filter((x) => x !== f) : [...prompt.confirm, f] });
  return (
    <section className={styles.prompt} aria-label="AI에게 보내는 지시">
      <p className="sr-only" role="status">{seen?.say}</p>
      <p className={styles.base}><b>AI에게</b> {BASE}</p>
      <ul>
        {SWITCHES.map((s) => (
          <li key={s.id}>
            <label className={styles.line}><input type="checkbox" checked={prompt[s.id]} onChange={() => put(s.id, { [s.id]: !prompt[s.id] })} /><span>{s.text}</span></label>
            {after(s.id)}
          </li>
        ))}
        <li><Seg legend="같은 사람이 나눠 보낸 말" options={BUNDLE} picked={[prompt.bundle]} onPick={(bundle) => put("bundle", { bundle })} />{after("bundle")}</li>
        <li><Seg legend="알 수 없으면 ‘확인 필요’에 따로 적을 칸" options={FIELDS} picked={prompt.confirm} many onPick={confirm} />{after("confirm")}</li>
        <li><Seg legend="마지막에 빠진 것 맞추기" options={CHECK} picked={[prompt.check]} onPick={(check) => put("check", { check })} />{after("check")}</li>
      </ul>
    </section>
  );
}

/** 왼쪽은 지시, 오른쪽은 대화. 지시를 바꾸면 오른쪽이 달라진 말로 움직여요. */
function Bench({ touched, left, children }: { touched: Touched | null; left: ReactNode; children: ReactNode }) {
  const view = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const box = view.current, hit = box?.querySelector("li[data-new]");
    if (!touched || !box || !hit || box.scrollHeight <= box.clientHeight) return;
    const pin = box.querySelector("[data-pin]")?.clientHeight ?? 0; // 위에 붙은 표가 가리는 높이
    box.scrollTo({ top: box.scrollTop + hit.getBoundingClientRect().top - box.getBoundingClientRect().top - pin - 16, behavior: calm() ? "auto" : "smooth" });
  }, [touched]);
  return (
    <div className={styles.bench}>
      <div>{left}</div>
      <div ref={view} className={styles.view} role="region" aria-label="대화와 표" tabIndex={0}>{children}</div>
    </div>
  );
}
const freshOf = (messages: readonly Message[], t: Touched | null) => new Set(t ? effect(messages, t.before, t.after, t.line).changes.map((c) => c.n) : []);

function Practice({ prompt, setPrompt, onDone }: { prompt: Prompt; setPrompt: (p: Prompt) => void; onDone: () => void }) {
  const [touched, setTouched] = useState<Touched | null>(null);
  const g = grade(PRACTICE, prompt), fresh = freshOf(PRACTICE.messages, touched);
  return (
    <>
      <p className={kit.lede}>지난주 대화에서 까다로운 말만 모았어요. 지시를 한 줄 켜면 표가 바로 다시 만들어져요. 주문이 사라지지 않게 고쳐 보세요.</p>
      <Bench touched={touched} left={
        <>
          <p className={styles.tally}>
            <span>표 <b>{g.orders}줄</b></span><span>확인 필요 <b>{checksOf(g.sheet).length}줄</b></span>
            <span data-bad={g.lost ? "" : undefined}>사라진 주문 <b>{g.lost}건</b></span><span>틀린 줄 <b>{g.wrong}개</b></span><span>확인 전화 <b>{g.calls}통</b></span>
          </p>
          <PromptEditor prompt={prompt} messages={PRACTICE.messages} touched={touched} onChange={(t) => { setTouched(t); setPrompt(t.after); }} />
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>숨긴 하루로 채점하러 가기</button></div>
        </>
      }>
        {prompt.numbers ? (
          <>
            <h4>말과 줄 이어 보기</h4>
            <p className={styles.hint}>밑줄은 AI가 읽은 말이에요.</p>
            <Joined talk={PRACTICE} g={g} fresh={fresh} />
          </>
        ) : (
          <Pair table={<OrderTable g={g} prompt={prompt} fresh={fresh} />}>
            {PRACTICE.messages.map((m) => (
              <li key={m.n} data-new={fresh.has(m.n) ? "" : undefined}><div className={styles.bubble}><small>{clock(m.at)} <b>{m.who}</b></small>{m.text}</div></li>
            ))}
          </Pair>
        )}
      </Bench>
      <p className={kit.small}>여기 나오는 AI는 실제 모델이 아니에요. 애매한 말을 만나면 말없이 넘어가도록 규칙으로 흉내 냈어요. 실제 AI는 같은 지시를 줘도 돌릴 때마다 결과가 다를 수 있어요.</p>
    </>
  );
}

// ───────── 채점 ─────────
function Report({ g }: { g: Grade }) {
  const quiet = g.marks.filter((m) => m.tone === "never" && m.truth.allergy).length;
  const found = g.marks.filter((m) => m.call).length, wasted = g.marks.filter((m) => m.asked && !m.truth.unclear.length).length;
  return (
    <ul className={kit.facts}>
      <li>주문 {g.marks.length}건이 표 {g.orders}줄, ‘확인 필요’ {checksOf(g.sheet).length}줄이 됐어요.</li>
      {quiet > 0 && <li>사라진 {g.lost}건 가운데 {quiet}건은 주문은 남고 알레르기 이야기만 빠졌어요.</li>}
      {g.ghosts.length > 0 && <li>틀린 줄에는 없던 주문 {g.ghosts.length}줄이 들어 있어요.{g.lost > 0 && " 없던 주문이 빈자리를 채워서, 줄 수만 봐서는 몇 건이 사라졌는지 알 수 없어요."}</li>}
      {g.calls > 0 && <li>확인 전화 {g.calls}통은 ‘확인 필요’ {checksOf(g.sheet).length}줄과 남은 번호에서 찾은 주문 {found}건이에요. 한 통에 {CALL_MINUTES}분씩 {g.calls * CALL_MINUTES}분이 걸려요.</li>}
      {g.calls > CALL_LIMIT && wasted > 0 && <li>전화한 주문 가운데 {wasted}건은 답이 대화에 이미 있었어요.</li>}
      {g.sheet.matched && <li>‘확인 필요’와는 따로, 남은 번호 {g.reads}개를 사장이 직접 읽었어요.</li>}
    </ul>
  );
}

function Score({ prompt, setPrompt, first, last, attempts, onGrade, onBack, onDone }: {
  prompt: Prompt; setPrompt: (p: Prompt) => void; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.truths.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const [touched, setTouched] = useState<Touched | null>(null);
  const rule = (
    <>
      <p className={kit.lede}>오늘 하루 치 대화예요. 말 {HIDDEN.messages.length}개에 주문 {HIDDEN.truths.length}건이 들어 있어요. 내 지시로 표를 만들고 한 건씩 견줘요.</p>
      <h3>통과하려면</h3>
      <ul className={kit.facts}>
        <li>말없이 사라진 주문이나 알레르기 이야기가 한 건도 없어야 해요.</li>
        <li>틀린 줄은 {WRONG_LIMIT}개까지, 확인 전화는 {CALL_LIMIT}통까지예요. 이 연습의 기준이에요. <Tag level="가정" /></li>
      </ul>
    </>
  );
  if (!last || !first) {
    return (
      <>
        {rule}
        <h3 className={kit.sub}>내 지시</h3>
        <ol className={styles.mine}>{promptLines(prompt).map((l) => <li key={l}>{l}</li>)}</ol>
        <div className={kit.foot}>
          <button type="button" className="btn pri" onClick={onGrade}>채점하기</button>
          <button type="button" className="btn" onClick={onBack}>지시 더 고치기</button>
        </div>
      </>
    );
  }
  const { g } = last;
  const same = samePrompt(last.prompt, prompt), editing = !g.pass || !same;
  const picked = done ? g.marks.find((m) => m.truth.id === open) : undefined;
  const fix = trouble(g);
  const compare: readonly (readonly [string, Grade])[] = [
    ["처음 지시 그대로", base],
    ["‘빠짐없이 꼼꼼하게’만 더하기", grade(HIDDEN, { ...START, careful: true })],
    ["‘빠짐없이 꼼꼼하게’와 10분 묶기만", grade(HIDDEN, { ...START, careful: true, bundle: "near" })],
    ["내 지시에서 AI가 센 건수만 믿기", grade(HIDDEN, { ...last.prompt, check: "count" })],
    ["내 지시에서 모든 칸을 ‘확인 필요’로", grade(HIDDEN, { ...last.prompt, blank: true, confirm: ALL_FIELDS })],
    ["내 지시, 첫 채점", first],
    ...(attempts > 1 ? [[`내 지시, ${attempts}번째 채점`, g] as const] : []),
  ];
  const forty = compare[2][1];
  const next = <button type="button" className={editing ? "btn" : "btn pri"} onClick={onDone}>{g.pass ? "픽업하는 날 보기" : "미달인 채로 픽업하는 날 보기"}</button>;
  return (
    <>
      {rule}
      <section className={kit.result} aria-label="채점 결과">
        <div role="status">
          {done && (
            <>
              <h3>사라진 주문 {g.lost}건, 틀린 줄 {g.wrong}개, 확인 전화 {g.calls}통 <PassBadge pass={g.pass} /></h3>
              {!same && <p>채점한 뒤에 지시를 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
              {attempts > 1 && <p>이제는 한 번 본 대화로 다시 푸는 중이에요. 처음 보는 하루에서는 첫 채점(사라진 주문 {first.lost}건, 틀린 줄 {first.wrong}개, 확인 전화 {first.calls}통)에 더 가까울 거예요.</p>}
            </>
          )}
        </div>
        <ScoreGrid label="주문별 채점 결과" shown={shown} open={open} onOpen={setOpen} rows={g.marks.map((m) => ({ id: m.truth.id, title: m.truth.title, tone: m.tone }))} />
        <div role="status">
          {picked && (
            <div className={styles.detail}>
              <h4>{picked.truth.id}번 {picked.truth.title}</h4>
              <Joined talk={HIDDEN} g={g} only={picked.truth.from} />
              <p>{picked.truth.note}</p>
            </div>
          )}
        </div>
        {done && <Report g={g} />}
      </section>
      {done && !editing && <div className={kit.foot}>{next}</div>}
      {done && editing && (
        <section aria-label="지시 고치기">
          <h3 className={kit.sub}>지시 고치기</h3>
          <Bench touched={touched} left={
            <>
              <PromptEditor prompt={prompt} messages={HIDDEN.messages} touched={touched} onChange={(t) => { setTouched(t); setPrompt(t.after); }} />
              <div className={kit.foot}>
                <button type="button" className="btn pri" disabled={same} onClick={() => { setOpen(null); setTouched(null); onGrade(); }}>{same ? "지시를 고치면 다시 채점해요" : "고친 지시로 다시 채점하기"}</button>
                {next}
              </div>
            </>
          }>
            <h4>방금 채점에서 다시 볼 말</h4>
            {fix.length ? <Joined talk={HIDDEN} g={grade(HIDDEN, prompt)} only={fix} fresh={freshOf(HIDDEN.messages, touched)} /> : <p className={styles.hint}>다시 볼 말이 없어요. 지난 채점은 통과였어요.</p>}
          </Bench>
        </section>
      )}
      {done && (
        <>
          <h3 className={kit.sub}>다른 지시와 견주기</h3>
          <p>세 번째 지시로 만든 표는 {forty.orders}줄이에요. 주문 수와 줄 수가 같은데도 {forty.lost}건이 사라졌어요.</p>
          <div className="table-wrap">
            <table className={styles.compare}>
              <thead><tr><th>지시</th><th>표</th><th>사라진 주문</th><th>틀린 줄</th><th>확인 전화</th><th>결과</th></tr></thead>
              <tbody>{compare.map(([name, c]) => <tr key={name}><td>{name}</td><td>{c.orders}줄</td><td>{c.lost}건</td><td>{c.wrong}개</td><td>{c.calls}통</td><td>{c.pass ? "통과" : "미달"}</td></tr>)}</tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}

// ───────── 픽업하는 날 ─────────
const SIGN: Record<Tone, string> = { ok: "", wrong: "틀", never: "빠" };
const FEW = 6;

function Pickup({ first, last, attempts, onDone }: { first: Grade; last: Grade; attempts: number; onDone: () => void }) {
  const runs = { base: ["처음 지시", base], first: ["내 첫 채점", first], last: ["내 마지막 채점", last] } as const;
  const names = { base: runs.base[0], first: runs.first[0], ...(attempts > 1 && { last: runs.last[0] }) };
  const [pick, setPick] = useState<keyof typeof runs>(attempts > 1 ? "last" : "first");
  const [all, setAll] = useState(false);
  const g = runs[pick][1], list = visits(g), hours = byHour(g);
  return (
    <>
      <p className={kit.lede}>표만 보고 케이크를 구웠어요. 이제 손님이 찾으러 와요. 빠진 주문은 손님이 문을 열고 들어온 뒤에야 드러나요.</p>
      <Seg legend="어느 지시로 만든 표인가요?" options={names} picked={[pick]} onPick={(k) => { setPick(k); setAll(false); }} />
      <div className={styles.hours} aria-hidden="true">
        {hours.map((h) => (
          <div key={h.hour}>
            <ul>{h.tones.map((t, i) => <li key={i} data-tone={t}>{SIGN[t]}</li>)}</ul>
            <small>{h.hour}시</small>
          </div>
        ))}
      </div>
      <p className={styles.hint}>네모 하나가 주문 한 건이고, 찾으러 오는 시각에 놓았어요. ‘빠’는 사라진 주문이나 알레르기 이야기, ‘틀’은 틀린 줄이에요.</p>
      <div role="status">
        <h3 className={kit.sub}>{list.length ? `문제 ${list.length}건이 이렇게 드러나요` : "빈손으로 돌아간 손님이 없어요"}</h3>
        <p>확인 전화는 {g.calls}통, {g.calls * CALL_MINUTES}분이었어요. <Tag level="가정" /> 문제가 없던 주문은 {g.marks.filter((m) => m.tone === "ok").length}건이에요.</p>
      </div>
      <ol className={styles.day}>
        {(all ? list : list.slice(0, FEW)).map((v) => (
          <li key={v.key} data-tone={v.tone}><b>{v.day} {clock(v.time)}</b><span><strong>{v.who}</strong> <Verdict tone={v.tone} /><br />{v.text}</span></li>
        ))}
      </ol>
      {!all && list.length > FEW && <button type="button" className={kit.text} onClick={() => setAll(true)}>나머지 {list.length - FEW}건 더 보기</button>}
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>지시문 가져가기</button></div>
    </>
  );
}

// ───────── 가져가기 ─────────
const WHEN_AFTER: Record<When, string> = {
  now: "대신 주문이 올 때마다 굽던 손을 멈춰야 해요.",
  twice: "대신 표를 하루에 두 번 만들어야 해요.",
  close: "일은 한 번에 끝나지만 그날 찾아가는 주문에는 늦어요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};
const FORM_AFTER: Record<Form, string> = {
  form: "손님이 채운 칸은 AI가 지어낼 일이 없어요. 양식을 쓰지 않는 손님도 있으니 ‘확인 필요’는 그대로 둬요.",
  ask: "손님은 편해요. 대신 애매한 말이 올 때마다 전화를 걸어야 해요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function OrderCase() {
  return (
    <RealCase>
      <p>강원내일뉴스가 AI로 카톡 주문을 정리해 본 실험에서 가져왔어요. 이 신문이 직접 낸 내용이고, 실제 가게에서 잰 값이 아니에요.</p>
      <ol>
        <li>지어낸 카톡 메시지 40건을 표로 옮기게 하자, 뜻이 모호한 손님 두 명이 세 번 모두 표에서 빠졌어요. 빠진 까닭을 표 아래에 적기도 했지만, 한 번은 주문이 없다고 단정했어요. ‘확인 필요’를 따로 적게 하자 두 명 모두 표에 남았어요. <a href="https://gwfuture.co.kr/news/gw-467">강원내일뉴스 2026-11-12</a></li>
      </ol>
      <h4>이 시뮬레이션과 다른 점</h4>
      <p>실험에서 가져온 숫자는 40건뿐이에요. 실험의 40건은 메시지 수이고, 이 연습의 40건은 주문 수예요. 서른일곱 건은 우리가 정한 가정이에요. 가게와 대화, 통과 기준도 새로 지었어요.</p>
      <h4>아직 모르는 것</h4>
      <p>실험에서는 사람마다 근거가 된 메시지 시각을 적게 했어요. 이 연습처럼 대화 번호로 빠진 말을 맞추는 방법은 시험하지 않았어요. 실제 손님의 대화나 다른 AI로 해도 같은 결과가 나오는지는 직접 해 봐야 알아요.</p>
    </RealCase>
  );
}

function TakeAway({ first, last, attempts, found, when, setWhen, form, setForm, onRestart }: {
  first: Grade; last: Graded; attempts: number; found: number; when: When | null; setWhen: (v: When) => void; form: Form | null; setForm: (v: Form) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>지시만으로 정하지 못한 일이 두 가지 남았어요. 둘 다 고르면 지시문과 점검표, 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="빠진 주문은 언제 맞춰 볼까요?" name={`${id}-when`} options={WHEN} value={when} onPick={setWhen} />
          {when && <p role="status">{when !== "undecided" && `채점한 하루에서 손님이 온 뒤에야 확인하는 주문은 ${tooLate(HIDDEN, last.g, when)}건이에요. `}{WHEN_AFTER[when]}</p>}
        </div>
        <div>
          <Choice legend="애매한 말은 어떻게 줄일까요?" name={`${id}-form`} options={FORM} value={form} onPick={setForm} />
          {form && <p role="status">{FORM_AFTER[form]}</p>}
        </div>
      </div>
      {when && form && (
        <>
          <h3 className={kit.sub}>내가 만든 지시문과 점검표</h3>
          <SaveDoc doc={handoff({ prompt: last.prompt, first, last: last.g, attempts, found, when, form })} file="order-count-prompt.md" label="주문 정리 지시문과 마감 점검표" />
          <OrderCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimOrderCount() {
  const steps = useSteps();
  const { step, go } = steps;
  const [picks, setPicks] = useState<number[]>([]);
  const [checked, setChecked] = useState(false);
  const [prompt, setPrompt] = useState<Prompt>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [when, setWhen] = useState<When | null>(null);
  const [form, setForm] = useState<Form | null>(null);
  const score = () => {
    const g = grade(HIDDEN, prompt);
    setLast({ g, prompt });
    setFirst((f) => f ?? g);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setPicks([]); setChecked(false); setPrompt(START); setFirst(null); setLast(null); setAttempts(0); setWhen(null); setForm(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} short={SHORT} steps={steps}>
      {step === 0 && <Look picks={picks} setPicks={setPicks} checked={checked} onCheck={() => setChecked(true)} onDone={() => go(1)} />}
      {step === 1 && <Practice prompt={prompt} setPrompt={setPrompt} onDone={() => go(2)} />}
      {step === 2 && <Score prompt={prompt} setPrompt={setPrompt} first={first} last={last} attempts={attempts} onGrade={score} onBack={() => go(1)} onDone={() => go(3)} />}
      {step === 3 && first && last && <Pickup first={first} last={last.g} attempts={attempts} onDone={() => go(4)} />}
      {step === 4 && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} found={review(OPENING, opening, picks).hit.length} when={when} setWhen={setWhen} form={form} setForm={setForm} onRestart={restart} />
      )}
    </SimFrame>
  );
}
