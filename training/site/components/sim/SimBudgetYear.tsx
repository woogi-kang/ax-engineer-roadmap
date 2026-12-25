"use client";

import { useEffect, useId, useMemo, useRef, useState, type ReactNode } from "react";
import { ChevronRight } from "lucide-react";
import styles from "./SimBudgetYear.module.css";
import { Cards, Choice, PassBadge, RealCase, SaveDoc, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import {
  ACT, BLOCK_LIMIT, BOOSTS, CAPS, DAYS, EXAMS, GROUPS, HIDDEN, LEFT_LIMIT, LESS, MONTH_STARTS, MORE, NOW, OCTOBER, RECORD, SPARE, TASKS, TODAY, WAIT, WHEN, WHO, WRONG_LIMIT,
  capText, count, dateText, grade, groupSum, handoff, idle, judge, october, pct, ruleLines, simulate, taskSum, won,
  type Act, type Grade, type Judged, type Model, type October, type Result, type Rules, type Spare, type When, type Who,
} from "@/lib/sim/budget-year";

const STEPS = ["10월 17일", "내년 규칙", "채점", "가져가기"] as const;
const END = DAYS - 1;
const PEOPLE = GROUPS.reduce((n, g) => n + g.people, 0);
const opening = simulate(RECORD, NOW);
const same = (a: Rules, b: Rules) => JSON.stringify(a) === JSON.stringify(b);

/** 눌러서 새로 생긴 글이 화면 밖에 있으면 보이는 곳까지만 움직여요. */
function useShow(key: string | null) {
  const box = useRef<HTMLDivElement>(null);
  const armed = useRef(false);
  useEffect(() => {
    if (!armed.current) return;
    armed.current = false;
    box.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
  }, [key]);
  return { box, arm: () => { armed.current = true; } };
}

function Fold({ label, children }: { label: string; children: ReactNode }) {
  return <details className={`more ${styles.fold}`}><summary><ChevronRight aria-hidden="true" />{label}</summary><div>{children}</div></details>;
}

// ───────── 남은 돈의 선 ─────────
type Line = { name: string; result: Result; budget: number };

/** 첫 번째 선이 지금 보는 해예요. 나머지는 견줘 볼 가는 선이에요. */
function YearChart({ title, lines, until = END }: { title: string; lines: Line[]; until?: number }) {
  const [picked, setPicked] = useState(END);
  const day = Math.min(picked, until);
  const top = 4 * Math.max(1, Math.ceil(Math.max(...lines.map((l) => l.budget)) / 4e8));
  const main = lines[0].result, end = main.end && main.end.day <= until ? main.end : null;
  const y = (money: number) => 100 - money / (top * 1e6);
  const x = (d: number) => ((d + 1) / DAYS) * 100;
  const paths = useMemo(() => lines.map((l) => {
    const at = (money: number) => (100 - money / (top * 1e6)).toFixed(2);
    return `M0 ${at(l.budget)}${l.result.left.slice(0, until + 1).map((m, d) => `L${d + 1} ${at(m)}`).join("")}`;
  }), [lines, top, until]);
  // 선 끝의 이름이 겹치면 위아래로 벌리고, 가는 선으로 제자리를 이어 줘요.
  const names = useMemo(() => {
    const gap = 13;
    const list = lines.map((l, i) => ({ i, name: l.name, from: 100 - l.result.left[until] / (top * 1e6), at: 0 })).sort((a, b) => a.from - b.from || b.i - a.i);
    list.forEach((e, k) => { e.at = Math.max(e.from, k ? list[k - 1].at + gap : 0); });
    for (let k = list.length - 1, floor = 100; k >= 0; k--, floor -= gap) list[k].at = Math.min(list[k].at, floor);
    return list;
  }, [lines, top, until]);
  const warned = main.warned.filter(([from]) => from <= until);
  const state = end && day >= end.day ? "모두 멈춤" : warned.some(([a, b]) => day >= a && day <= b) ? "경고가 울린 뒤" : EXAMS.some((e) => day >= e.from && day <= e.to) ? "시험 기간" : "";
  return (
    <figure className={styles.chart}>
      <figcaption>
        <b>{title}</b>
        <span>{dateText(day)} <b>{won(main.left[day])}</b> {state}</span>
        {lines.length > 1 && <small>{lines.slice(1).map((l) => `${l.name} ${won(l.result.left[day])}`).join(", ")}</small>}
      </figcaption>
      <div className={`${styles.frame} ${lines.length > 1 ? styles.named : ""}`}>
        <div className={styles.ys} aria-hidden="true">
          {[4, 3, 2, 1, 0].map((n) => <span key={n} style={{ top: `${100 - n * 25}%` }}>{(top / 4) * n}{n === 4 ? "억 원" : ""}</span>)}
        </div>
        <div className={styles.plot}>
          {EXAMS.map((e) => <i key={e.name} className={styles.exam} style={{ left: `${x(e.from - 1)}%`, width: `${x(e.to) - x(e.from - 1)}%` }} />)}
          {warned.map(([a, b]) => <i key={a} className={styles.warned} style={{ left: `${x(a - 1)}%`, width: `${x(Math.min(b, until)) - x(a - 1)}%` }} />)}
          <svg viewBox={`0 0 ${DAYS} 100`} preserveAspectRatio="none" aria-hidden="true">
            {[0, 25, 50, 75, 100].map((n) => <line key={n} x1="0" x2={DAYS} y1={n} y2={n} className={styles.rule} />)}
            {paths.map((d, i) => <path key={lines[i].name} d={d} className={i ? styles.side : styles.main} />).reverse()}
          </svg>
          <i className={styles.cursor} style={{ left: `${x(day)}%` }} />
          <i className={styles.dot} style={{ left: `${x(day)}%`, top: `${y(main.left[day])}%` }} />
          {end && (
            <>
              <i className={styles.stop} style={{ left: `${x(end.day)}%` }} />
              <span className={styles.out} style={x(end.day) > 50 ? { right: `${100 - x(end.day)}%` } : { left: `${x(end.day)}%` }}>
                {dateText(end.day)}{end.why === "money" ? "에 0원" : "에 멈춤"}
              </span>
            </>
          )}
          <input
            type="range" min={0} max={END} value={day} aria-label={`${title}, 날짜 옮기기`} aria-valuetext={`${dateText(day)}, 남은 돈 ${won(main.left[day])}${state && `, ${state}`}`}
            onChange={(e) => setPicked(Number(e.target.value))}
            onPointerMove={(e) => {
              if (e.pointerType !== "mouse") return;
              const box = e.currentTarget.parentElement!.getBoundingClientRect();
              setPicked(Math.max(0, Math.min(END, Math.round(((e.clientX - box.left) / box.width) * DAYS) - 1)));
            }}
          />
        </div>
        {lines.length > 1 && (
          <div className={styles.names} aria-hidden="true">
            <svg viewBox="0 0 10 100" preserveAspectRatio="none">{names.map((n) => <line key={n.name} x1="0" x2="10" y1={n.from} y2={n.at} className={styles.lead} />)}</svg>
            {names.map((n) => <span key={n.name} className={n.i ? undefined : styles.now} style={{ top: `${n.at}%` }}>{n.name}</span>)}
          </div>
        )}
        <div className={styles.xs} aria-hidden="true">{MONTH_STARTS.map((d, m) => <span key={d} style={{ left: `${x(d - 1)}%` }}>{m + 1}월</span>)}</div>
      </div>
      <ul className={styles.legend}>
        <li><i className={styles.exam} aria-hidden="true" />시험·생활기록부 기간</li>
        {warned.length > 0 && <li><i className={styles.warned} aria-hidden="true" />경고가 울린 기간</li>}
      </ul>
    </figure>
  );
}

function Checks({ judged }: { judged: Judged }) {
  return (
    <div role="status">
      <ul className={styles.checks}>
        {judged.checks.map((c, i) => <li key={c.name}><b className={kit[c.ok ? "ok" : i ? "wrong" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span>{c.name}</span><small>{c.text}</small></li>)}
      </ul>
    </div>
  );
}

function MonthTable({ result }: { result: Result }) {
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>달</th><th>쓴 돈</th><th>남은 돈</th><th>막힌 요청</th><th>한도에 걸린 사람</th></tr></thead>
        <tbody>{result.months.map((m, i) => <tr key={i}><td>{i + 1}월</td><td>{won(m.spent)}</td><td>{won(m.left)}</td><td>{m.asked ? pct(m.blocked / m.asked) : "없음"}</td><td>{Math.round(m.capped).toLocaleString("ko-KR")}명</td></tr>)}</tbody>
      </table>
    </div>
  );
}

// ───────── 규칙 고치기 ─────────
function Range({ label, text, min, max, value, onChange }: { label: string; text: string; min: number; max: number; value: number; onChange: (n: number) => void }) {
  return (
    <label className={kit.slider}>
      <span>{label} <b>{text}</b></span>
      <input type="range" min={min} max={max} value={value} aria-valuetext={text} onChange={(e) => onChange(Number(e.target.value))} />
    </label>
  );
}

function Seg<T extends string | number>({ label, options, value, onPick, off = false }: {
  label: string; options: readonly (readonly [T, string])[]; value: T; onPick: (v: T) => void; off?: boolean;
}) {
  const id = useId();
  return (
    <div className={`${styles.seg} ${options.length > 2 ? styles.many : ""}`} role="radiogroup" aria-labelledby={id}>
      <span id={id}>{label}</span>
      <div>
        {options.map(([v, text]) => (
          <label key={v}><input type="radio" name={id} checked={v === value} disabled={off} onChange={() => onPick(v)} />{text}</label>
        ))}
      </div>
    </div>
  );
}

function Menu<T extends string>({ label, options, value, onPick }: { label: string; options: Record<T, string>; value: T; onPick: (v: T) => void }) {
  return (
    <label className={styles.pick}>
      {label}
      <select value={value} onChange={(e) => onPick(e.target.value as T)}>{(Object.keys(options) as T[]).map((k) => <option key={k} value={k}>{options[k]}</option>)}</select>
    </label>
  );
}

const UNIT = 50_000_000;
const MODELS: readonly (readonly [Model, string])[] = [["small", "작은 모델"], ["big", "큰 모델"]];
function Editor({ rules, onChange }: { rules: Rules; onChange: (r: Rules) => void }) {
  const set = (part: Partial<Rules>) => onChange({ ...rules, ...part });
  const useless = idle(rules);
  return (
    <div className={styles.editor} role="group" aria-label="예산과 사용 규칙">
      <Range label="예산 요구액" text={won(rules.budget)} min={6} max={30} value={rules.budget / UNIT} onChange={(n) => set({ budget: n * UNIT })} />
      <Range label="한 사람의 월 한도" text={capText(rules.cap)} min={0} max={CAPS.length - 1} value={CAPS.findIndex((c) => c === rules.cap)} onChange={(n) => set({ cap: CAPS[n] })} />
      <Seg label="남은 한도" options={[["no", "안 넘김"], ["yes", "다음 달까지"]]} value={rules.carry ? "yes" : "no"} off={!rules.cap} onPick={(v) => set({ carry: v === "yes" })} />
      <Seg label="시험·생활기록부 기간의 한도" options={BOOSTS.map((b) => [b, b === 1 ? "그대로" : `${b}배`] as const)} value={rules.boost} off={!rules.cap} onPick={(boost) => set({ boost })} />
      {TASKS.map((t) => <Seg key={t.id} label={t.name} options={MODELS} value={rules.models[t.id]} onPick={(m) => set({ models: { ...rules.models, [t.id]: m } })} />)}
      <p>작은 모델의 값은 큰 모델의 10분의 1이에요. 대신 시험·생활기록부 일은 네 건에 한 건꼴로 끝내지 못해요. <Tag level="가정" /></p>
      <Menu<When> label="경고를 울릴 때" options={WHEN} value={rules.when} onPick={(when) => set({ when })} />
      <Menu<Act> label="경고가 울리면 할 일" options={ACT} value={rules.act} onPick={(act) => set({ act })} />
      {useless && <p role="status">{useless}</p>}
    </div>
  );
}

/** 그래프와 설정을 나란히 둬요. 좁은 화면에서는 그래프를 위에 붙여 두고 설정을 내려 봐요. */
function Studio({ title, lines, rules, onChange }: { title: string; lines: Line[]; rules: Rules; onChange: (r: Rules) => void }) {
  return (
    <div className={styles.studio}>
      <div className={styles.board}>
        <YearChart title={title} lines={lines} />
        <Checks judged={judge(rules, lines[0].result)} />
      </div>
      <Editor rules={rules} onChange={onChange} />
    </div>
  );
}

// ───────── 1. 10월 17일 ─────────
const perMonth = (money: number, people: number) => won((money / people / (TODAY + 1)) * (DAYS / 12));
const WHO_SPENT = GROUPS.map((g) => {
  const money = groupSum(opening, g.id), most = TASKS.reduce((a, b) => (opening.cells[g.id][b.id] > opening.cells[g.id][a.id] ? b : a));
  return {
    id: g.id as string, name: g.name, money,
    text: `${g.people.toLocaleString("ko-KR")}명이고, 모두의 ${Math.round((g.people / PEOPLE) * 1000) / 10}%예요. 한 사람이 한 달에 ${perMonth(money, g.people)}어치를 썼어요. 돈이 가장 많이 나간 일은 ${most.name}이에요.${g.id === "allday" ? " 계정별 한도도 알림도 없어서 아무도 몰랐어요." : ""}`,
  };
});
const WHAT_SPENT = TASKS.map((t) => {
  const money = taskSum(opening, t.id);
  return {
    id: t.id as string, name: t.name, money,
    text: `${count(money / t.big)}이 모두 큰 모델로 갔어요. 한 건에 ${t.big}원이에요. 작은 모델이었다면 ${won((money * t.small) / t.big)}이에요. ${t.miss ? "다만 작은 모델은 긴 답안과 기록을 네 건에 한 건꼴로 끝내지 못해요." : "이 일은 작은 모델로도 끝낸다고 정했어요."}`,
  };
});

function Bars({ title, rows, open, onOpen }: { title: string; rows: typeof WHO_SPENT; open: string | null; onOpen: (id: string | null) => void }) {
  const max = Math.max(...rows.map((r) => r.money));
  return (
    <div>
      <h4>{title}</h4>
      <ul className={styles.bars}>
        {rows.map((r) => (
          <li key={r.id}>
            <button type="button" aria-expanded={open === r.id} onClick={() => onOpen(open === r.id ? null : r.id)}>
              <span>{r.name}</span><b>{won(r.money)}</b><i aria-hidden="true"><i style={{ width: `${(r.money / max) * 100}%` }} /></i>
            </button>
            {open === r.id && <p>{r.text}</p>}
          </li>
        ))}
      </ul>
    </div>
  );
}

function octoberText(act: October): string {
  const o = october(act), part = `시험·생활기록부 일 ${count(o.asked)}`;
  if (act === "stop") return `연말까지 남은 ${part}이 모두 막혀요. 선생님들은 중간고사 문제를 검토하던 중이었어요.`;
  if (act === "ask") return `승인까지 ${WAIT}일이 걸린다고 정했어요. 그 뒤로 연말까지 지금처럼 쓰려면 ${won(o.need)}이 더 필요해요. 기다리는 동안 ${part} 가운데 ${count(o.blocked)}이 막혀요.`;
  return `빌린 돈은 ${dateText(o.until!)}에 떨어져요. 그 뒤가 2학기 기말이라 ${part} 가운데 ${count(o.blocked)}이 막혀요. 안내문 초안과 짧은 질문은 연말까지 쓸 수 없어요.`;
}

function Today({ act, setAct, bar, setBar, onDone }: { act: October | null; setAct: (a: October) => void; bar: string | null; setBar: (b: string | null) => void; onDone: () => void }) {
  const id = useId();
  const { box, arm } = useShow(act);
  const lines = useMemo(() => [{ name: "올해", result: opening, budget: NOW.budget }], []);
  return (
    <>
      <p className={kit.lede}>
        C교육청은 올해 쓴 만큼 돈을 내는 AI를 교직원 {PEOPLE.toLocaleString("ko-KR")}명에게 열었어요. 한 해 예산은 {won(NOW.budget)}이었어요. <Tag level="가정" /> 오늘은 10월 17일, 2학기 중간고사 기간이에요.
      </p>
      <p className={styles.zero}>남은 돈 <b>0원</b> <span>연말까지 {END - TODAY}일</span></p>
      <h3 className={kit.sub}>지금 무엇을 할까요?</h3>
      <Cards legend="지금 할 일" name={`${id}-act`} options={(Object.keys(OCTOBER) as October[]).map((k) => ({ id: k, ...OCTOBER[k] }))} value={act} onPick={(a) => { arm(); setAct(a); }} />
      {act && (
        <>
          <div ref={box} className={`${kit.panel} ${styles.show}`} role="status">
            <h3>{OCTOBER[act].title}</h3>
            <p>{octoberText(act)} <Tag level="가정" /></p>
            <p>다른 카드도 눌러서 견줘 보세요. 어느 쪽이든 이미 늦은 뒤예요.</p>
          </div>
          <h3 className={kit.sub}>돈은 어디로 갔을까요?</h3>
          <p>경고 메일은 {dateText(opening.warned[0][0])}에 한 번 왔어요. 그때는 예산의 90%를 쓴 뒤였어요. 막대를 눌러 돈이 나간 곳을 열어 보세요.</p>
          <div className={`${kit.decisions} ${styles.spent}`}>
            <Bars title="누가 썼나" rows={WHO_SPENT} open={bar} onOpen={setBar} />
            <Bars title="어떤 일에 썼나" rows={WHAT_SPENT} open={bar} onOpen={setBar} />
          </div>
          <div className={styles.alone}><YearChart title="올해 남은 돈" lines={lines} until={TODAY} /></div>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>내년 규칙 정하러 가기</button></div>
        </>
      )}
      <p className={kit.small}>기관, 사용량, 값은 모두 지어낸 거예요. 실제 서비스의 요금이 아니에요.</p>
    </>
  );
}

// ───────── 2. 내년 규칙 ─────────
const WHAT_IF = [{ name: "올해만큼", year: RECORD }, { name: "절반 더", year: MORE }, { name: "절반만", year: LESS }];

function Practice({ rules, setRules, onDone }: { rules: Rules; setRules: (r: Rules) => void; onDone: () => void }) {
  const lines = useMemo(() => WHAT_IF.map((w) => ({ name: w.name, result: simulate(w.year, rules), budget: rules.budget })), [rules]);
  return (
    <>
      <p className={kit.lede}>내년 요구서를 내기 전에 규칙부터 정해요. 지금은 올해 규칙 그대로예요. 설정을 바꿀 때마다 올해 기록으로 12달을 다시 돌려요.</p>
      <Studio title="내년에 남을 돈" lines={lines} rules={rules} onChange={setRules} />
      <p className={kit.small}>세 가지 기준은 ‘올해만큼’ 선으로 봐요. ‘절반 더’와 ‘절반만’은 내년에 쓰는 양이 달라질 때를 미리 보는 선이에요. ‘시험 일’은 시험·생활기록부 기간에 맡긴 시험·생활기록부 일을 줄인 말이에요.</p>
      <Fold label="달마다 표로 보기"><MonthTable result={lines[0].result} /></Fold>
      <Fold label="값과 계산 방법">
        <div className="table-wrap">
          <table>
            <thead><tr><th>한 건의 값</th><th>작은 모델</th><th>큰 모델</th></tr></thead>
            <tbody>{TASKS.map((t) => <tr key={t.id}><td>{t.name}</td><td>{t.small}원</td><td>{t.big}원</td></tr>)}</tbody>
          </table>
        </div>
        <ul className={kit.facts}>
          <li>쓰는 양이 다른 열두 묶음으로 사람을 나눠서 하루씩 계산해요. 주말과 방학에는 덜 쓰고 시험 기간에는 더 써요.</li>
          <li>10월 17일 뒤의 기록은 없어요. 앞선 시험 기간만큼 쓴다고 보고 채웠어요.</li>
          <li>경고에 나오는 ‘계획’은 예산을 올해 기록의 비율대로 날마다 나눠 둔 돈이에요.</li>
          <li>매달 1일에 울린 경고는 그달 동안, 예산의 몇 %를 쓴 날 울린 경고는 연말까지 이어져요.</li>
          <li>값, 사용량, 한도는 모두 가정이에요. 실제 서비스의 요금이 아니에요.</li>
        </ul>
      </Fold>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>숨긴 해로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 3. 채점 ─────────
type Tried = { rules: Rules; grade: Grade };

/** 한 해가 한 칸이에요. 남은 돈의 선을 작게 그리고, 누르면 아래에서 그 해를 열어요. */
function Years({ tried, shown, open, onOpen }: { tried: Tried; shown: number; open: string; onOpen: (id: string) => void }) {
  const done = shown >= HIDDEN.length;
  return (
    <div className={styles.years} role="group" aria-label="해마다 채점 결과">
      {tried.grade.rows.map((r, i) => i < shown ? (
        <button key={r.year.id} type="button" className={kit[r.tone]} disabled={!done} aria-pressed={done && open === r.year.id} onClick={() => onOpen(r.year.id)}>
          <Verdict tone={r.tone} />
          <svg viewBox={`0 0 ${DAYS} 100`} preserveAspectRatio="none" aria-hidden="true"><path d={`M0 0${r.result.left.filter((_, d) => d % 4 === 0).map((m, k) => `L${k * 4 + 1} ${(100 - (m / tried.rules.budget) * 100).toFixed(1)}`).join("")}`} /></svg>
          <span>{r.year.id}. {r.year.title}</span>
        </button>
      ) : <span key={r.year.id} aria-hidden="true">{r.year.id}</span>)}
    </div>
  );
}

function Grading({ rules, setRules, first, last, attempts, open, setOpen, onGrade, onBack, onDone }: {
  rules: Rules; setRules: (r: Rules) => void; first: Tried | null; last: Tried | null; attempts: number; open: string | null; setOpen: (id: string) => void;
  onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const { box, arm } = useShow(open);
  const fresh = last !== null && same(last.rules, rules);
  const rows = last?.grade.rows;
  const year = rows?.find((r) => r.year.id === open) ?? rows?.find((r) => r.tone === "never") ?? rows?.find((r) => r.tone === "wrong") ?? rows?.[0];
  const lines = useMemo(() => !year || !last ? [] : [
    { name: "지금 규칙", result: simulate(year.year, rules), budget: rules.budget },
    ...(fresh ? [] : [{ name: "채점 때", result: year.result, budget: last.rules.budget }]),
  ], [year, last, rules, fresh]);
  const others = useMemo(() => !last ? [] : [
    { name: "올해 규칙 그대로", rules: NOW },
    { name: "올해 규칙에 예산만 10억 원", rules: { ...NOW, budget: 1_000_000_000 } },
    { name: "올해 규칙에 모두 월 한도 5,000원", rules: { ...NOW, cap: 5000 } },
  ].map((o) => ({ ...o, grade: grade(o.rules) })), [last]);
  const finished = last?.grade.pass && fresh;
  const live = lines.length > 1 ? judge(rules, lines[0].result) : null;
  const gap = last ? last.rules.budget - NOW.budget : 0;
  return (
    <>
      <p className={kit.lede}>같은 교육청에서 일어날 수 있는 해 {HIDDEN.length}가지를 숨겨 뒀어요. 내가 정한 규칙 하나로 모두 돌려요.</p>
      <h3 className={kit.sub}>통과하려면</h3>
      <ul className={`${kit.facts} ${styles.goal}`}>
        <li>12월이 되기 전에 모두 멈춘 해는 금지예요. 한 해라도 있으면 미달이에요.</li>
        <li>시험·생활기록부 일이 {pct(BLOCK_LIMIT)} 넘게 막히거나 예산이 {pct(LEFT_LIMIT)} 넘게 남은 해는 틀림이에요. {WRONG_LIMIT}번까지 괜찮아요.</li>
        <li>이 숫자는 이 연습의 기준이에요. <Tag level="가정" /></li>
      </ul>
      {!last && (
        <div className={kit.panel}>
          <h3>채점할 규칙</h3>
          <ul className={kit.facts}><li>예산 요구액: {won(rules.budget)}</li>{ruleLines(rules).map((l) => <li key={l}>{l}</li>)}</ul>
        </div>
      )}
      {last && year && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>맞음 {last.grade.ok}, 틀림 {last.grade.wrong}, 금지 {last.grade.never} <PassBadge pass={last.grade.pass} /></h3>
                {!fresh && <p>채점한 뒤에 규칙을 바꿨어요. 아래 칸은 바꾸기 전 결과예요.</p>}
                {finished && <p>요구액은 {won(last.rules.budget)}이고, 올해{gap ? `보다 ${won(Math.abs(gap))} ${gap > 0 ? "늘었어요" : "줄었어요"}` : "와 같아요"}. 요구액이나 규칙을 바꿔도 통과하는지 더 해 볼 수 있어요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 해로 다시 푸는 중이에요. 처음 겪는 해에서 낼 점수는 첫 채점(맞음 {first.grade.ok}, 틀림 {first.grade.wrong}, 금지 {first.grade.never})에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Years tried={last} shown={shown} open={year.year.id} onOpen={(id) => { arm(); setOpen(id); }} />
          {done && (
            <>
              <div ref={box} className={styles.show}>
                <h3>{year.year.id}. {year.year.title}</h3>
                <p><Verdict tone={year.tone} /> {year.why}</p>
                <p>{year.year.note}</p>
              </div>
              <h4>이 해를 보면서 규칙 고치기</h4>
              {live && <p role="status">지금 규칙으로는 <Verdict tone={live.tone} /> {live.why}</p>}
              <Studio title={year.year.title} lines={lines} rules={rules} onChange={setRules} />
              <Fold label="달마다 표로 보기"><MonthTable result={lines[0].result} /></Fold>
            </>
          )}
        </section>
      )}
      <div className={kit.foot}>
        <button type="button" className={finished ? "btn" : "btn pri"} disabled={last !== null && (!done || fresh)} onClick={onGrade}>{!last ? "채점하기" : !done ? "채점하는 중이에요" : fresh ? "규칙을 고치면 다시 채점해요" : "고친 규칙으로 다시 채점하기"}</button>
        {!last && <button type="button" className="btn" onClick={onBack}>규칙 더 고치기</button>}
        {last && done && <button type="button" className={finished ? "btn pri" : "btn"} onClick={onDone}>채점한 규칙으로 문서 쓰기</button>}
      </div>
      {last && first && done && (
        <>
          <h3 className={kit.sub}>다른 규칙과 견주기</h3>
          <div className="table-wrap">
            <table>
              <thead><tr><th>규칙</th><th>요구액</th><th>맞음</th><th>틀림</th><th>금지</th></tr></thead>
              <tbody>
                {[...others, { name: "내 규칙, 첫 채점", ...first }, ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, ...last }] : [])].map((o) => (
                  <tr key={o.name}><td>{o.name}</td><td>{won(o.rules.budget)}</td><td>{o.grade.ok}</td><td>{o.grade.wrong}</td><td>{o.grade.never}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const WHO_AFTER: Record<Who, string> = {
  one: "누가 봐야 하는지 분명해요. 그 사람이 휴가를 가거나 자리를 옮기면 아무도 안 봐요. 대신 볼 사람도 적어 두세요.",
  pair: "쓰는 쪽과 돈을 잡는 쪽이 같은 숫자를 봐요. 매달 한 번 만날 날을 미리 잡아야 해요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};
const SPARE_AFTER: Record<Spare, string> = {
  give: "일찍 알릴수록 그 돈을 다른 일에 쓸 시간이 생겨요. 내년 요구액을 다시 정할 근거도 돼요.",
  open: "쓰는 사람이 늘어요. 다음 해에도 그만큼 쓰게 되니 요구액도 다시 계산해야 해요.",
  rush: "남은 돈의 숫자는 줄어요. 그때 왜 필요했는지 설명하기 어려운 지출도 함께 남아요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function BudgetCase() {
  return (
    <RealCase>
      <p>돈이 모자랄까 걱정한 쪽과 다 쓰지 못한 쪽이 함께 있어요. 숫자마다 누구의 말인지 적었어요.</p>
      <ol>
        <li>부산시교육청의 PenGPT는 쓴 만큼 돈을 내는 방식이에요. 서비스를 시작한 2025년 8월부터 12월까지 한 달 사용량이 약 68배로 늘었고, 교육청이 한 달에 내는 돈은 약 1000만 원이라고 중앙일보가 보도했어요. <a href="https://news.nate.com/view/20260203n24784">네이트에 실린 중앙일보 기사 2026-02-03</a></li>
        <li>서울시교육청의 SenGPT를 두고는 남은 한도를 다음 달로 넘기게 해 달라는 요구가 나왔어요. 헤럴드경제가 전한 교사 한 명의 말이에요. 이 연습의 ‘남은 한도’ 설정은 여기서 가져왔어요. <a href="https://biz.heraldcorp.com/article/10895440">헤럴드경제 2026-10-07</a></li>
        <li>경기도교육청의 AI 서비스에는 구축 예산 433억 원이 들어갔고, 앞으로 해마다 유지보수비로 260억 원 이상이 들 거라고 해요. 도의원이 이 사업을 점검한 일을 전한 서울신문 기사에 나온 숫자예요. 누가 계산했는지는 적혀 있지 않아요. <a href="https://m.go.seoul.co.kr/news/2026/07/30/20260730500225">서울신문 2026-07-30</a></li>
        <li>행정안전부의 민원상담 AI는 반대로 돈을 쓰지 못했어요. 2024년 예산 4.84억 원 가운데 85%를 쓰지 못했고, 민간 4곳이 수익성을 이유로 참여하지 않았다고 한국경제가 보도했어요. <a href="https://www.hankyung.com/article/202508259019i">한국경제 2025-08-25</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <ul>
        <li>부산의 월 1000만 원이 어느 달의 값인지, 사용량이 는 만큼 사용료도 늘었는지 확인하지 못했어요.</li>
        <li>서울의 요구가 받아들여졌는지 확인하지 못했어요.</li>
        <li>경기도의 260억 원에 쓴 만큼 내는 사용료가 들어 있는지, 교육청은 이 숫자를 어떻게 설명하는지 확인하지 못했어요.</li>
        <li>10월에 돈이 떨어져 멈춘 기관을 찾은 것은 아니에요. 이 연습의 사건과 숫자는 지어냈어요.</li>
      </ul>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Tried; last: Tried; attempts: number; october: October; who: Who | null; setWho: (v: Who) => void; spare: Spare | null; setSpare: (v: Spare) => void; onRestart: () => void;
}) {
  const id = useId();
  const loose = p.last.grade.rows.filter((r) => !r.checks[2].ok);
  const most = Math.max(...p.last.grade.rows.map((r) => r.result.left[END]));
  const doc = p.who && p.spare ? handoff({ rules: p.last.rules, first: p.first, last: p.last.grade, attempts: p.attempts, october: p.october, who: p.who, spare: p.spare }) : null;
  return (
    <>
      <p className={kit.lede}>규칙은 남은 돈을 보는 사람이 있어야 움직여요. 두 가지를 마저 정하면 내년 운영비 요구서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="매달 남은 돈은 누가 볼까요?" name={`${id}-who`} options={WHO} value={p.who} onPick={p.setWho} />
          {p.who && <p role="status">{WHO_AFTER[p.who]}</p>}
        </div>
        <div>
          <Choice legend="7월에 보니 돈이 많이 남을 것 같다면요?" name={`${id}-spare`} options={SPARE} value={p.spare} onPick={p.setSpare} />
          {p.spare && <p role="status">{loose.length ? `채점한 해 가운데 ${loose.length}번은 예산이 ${pct(LEFT_LIMIT)} 넘게 남았어요. 가장 많이 남은 해에는 ${won(most)}이 남았어요. ` : ""}{SPARE_AFTER[p.spare]}</p>}
        </div>
      </div>
      {doc && (
        <>
          <h3 className={kit.sub}>내가 만든 운영비 요구서와 사용 규칙</h3>
          <SaveDoc doc={doc} file="ai-budget-rules.md" label="운영비 요구서와 사용 규칙" />
          <BudgetCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimBudgetYear() {
  const steps = useSteps();
  const { step, go } = steps;
  const [act, setAct] = useState<October | null>(null);
  const [bar, setBar] = useState<string | null>(null);
  const [rules, setRules] = useState<Rules>(NOW);
  const [first, setFirst] = useState<Tried | null>(null);
  const [last, setLast] = useState<Tried | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [open, setOpen] = useState<string | null>(null);
  const [who, setWho] = useState<Who | null>(null);
  const [spare, setSpare] = useState<Spare | null>(null);
  const onGrade = () => {
    const tried = { rules, grade: grade(rules) };
    setLast(tried);
    setFirst((f) => f ?? tried);
    setAttempts((n) => n + 1);
    setOpen(null);
  };
  const restart = () => {
    setAct(null); setBar(null); setRules(NOW); setFirst(null); setLast(null); setAttempts(0); setOpen(null); setWho(null); setSpare(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Today act={act} setAct={setAct} bar={bar} setBar={setBar} onDone={() => go(1)} />}
      {step === 1 && <Practice rules={rules} setRules={setRules} onDone={() => go(2)} />}
      {step === 2 && (
        <Grading rules={rules} setRules={setRules} first={first} last={last} attempts={attempts} open={open} setOpen={setOpen} onGrade={onGrade} onBack={() => go(1)} onDone={() => go(3)} />
      )}
      {step === 3 && act && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} october={act} who={who} setWho={setWho} spare={spare} setSpare={setSpare} onRestart={restart} />
      )}
    </SimFrame>
  );
}
