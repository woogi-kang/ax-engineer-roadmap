"use client";

import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Cards, Choice, Lines, PassBadge, RealCase, SaveDoc, SimFrame, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimFakeRuling.module.css";
import {
  ABSENT, COMPARE, DEPTHS, DEPTH_NAMES, DRAFT, FIND, HIDDEN, KINDS, LABEL, LAWS, LIMIT, OVER, PAST, REFS, SECOND, SIGNS, START, TOOLS, WRITE,
  byHand, clue, grade, handoff, isGood, methodLines, spent, toolsFor,
  type DraftCite, type Grade, type Judged, type Method, type Past, type Row, type Sheet, type Sign, type Tool, type Used, type Write,
} from "@/lib/sim/fake-ruling";

const STEPS = ["서명 직전", "인용 8개 확인", "확인 절차", "채점", "가져가기"] as const;
const TOTAL = HIDDEN.reduce((s, d) => s + d.cites.length, 0);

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

// ───────── 1. 서명 직전 ─────────
/** 초안에서 인용이 붙은 문장. 번호는 DRAFT의 인용 번호예요. */
const PARTS: [title: string, ids: string[]][] = [["위반한 사실", ["1", "2", "3"]], ["처분 기간", ["7", "4"]], ["식당 쪽 의견에 대한 답", ["5", "6", "8"]]];
const SIGN_CARDS = [
  { id: "sign", title: SIGNS.sign.name, desc: "오늘 안에 보낼 수 있어요." },
  { id: "number", title: SIGNS.number.name, desc: "검색에 안 나오는 판결은 빼요. 10분쯤 걸려요." },
  { id: "ai", title: SIGNS.ai.name, desc: "초안을 쓴 AI에게 물어요. AI가 모른다고 한 것은 빼요." },
] as const;
const CALLS: Record<Sign, [string, string][]> = {
  sign: [["식당 대리인", "결정문에 적힌 가상 행-7731을 찾아봤는데 그런 판결은 없습니다."], ["나", "확인하고 다시 전화드릴게요."]],
  number: [["식당 대리인", "가상 행-1642는 있더군요. 그런데 영업정지를 취소한 판결인데요?"], ["나", "번호는 검색해 봤는데요. 확인하고 다시 전화드릴게요."]],
  ai: [["식당 대리인", "결정문에 적힌 가상 행-7731을 찾아봤는데 그런 판결은 없습니다."], ["나", "AI는 있다고 했는데요. 확인하고 다시 전화드릴게요."]],
};

function Eve({ sign, setSign, sent, onSend, onDone }: { sign: Sign | null; setSign: (s: Sign) => void; sent: boolean; onSend: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump();
  return (
    <>
      <p className={kit.lede}>오후 5시 20분이에요. 해든식당에 보낼 결정문 초안을 AI가 써 줬어요. 판결과 조문 8개가 붙어 있어요. 서명만 하면 오늘 보낼 수 있어요.</p>
      <article className={styles.paper} aria-label="결정문 초안">
        <h3>영업정지 30일 결정문 (초안)</h3>
        <p>3월 4일 점검 때 조리장에서 소비기한이 지난 재료가 나왔다. 처음 어긴 것이다.</p>
        {PARTS.map(([title, ids]) => (
          <section key={title}>
            <h4>{title}</h4>
            {ids.map((n) => { const c = DRAFT.cites.find((x) => x.id === n)!; return <p key={n}>{c.says} <span>[{c.id}] {c.name}</span></p>; })}
          </section>
        ))}
      </article>
      {!sent ? (
        <>
          <h3 className={kit.sub}>어떻게 할까요?</h3>
          <Cards legend="초안을 어떻게 할지" name={`${id}-sign`} options={SIGN_CARDS} value={sign} onPick={setSign} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!sign} onClick={() => { jump.arm(); onSend(); }}>정한 대로 보내기</button></div>
        </>
      ) : sign && (
        <>
          <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>사흘 뒤에 전화가 왔어요</h3>
          <Lines lines={CALLS[sign]} me="나" />
          <p>다른 인용도 괜찮은지 알 수 없어요. 서명하기 전으로 돌아가서 8개를 하나씩 확인해 봐요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>인용 확인하러 가기</button></div>
        </>
      )}
      <p className={kit.small}>기관, 식당, 판결, 조문은 모두 지어낸 거예요. 판결 번호 앞에는 ‘가상’을 붙였어요. 이 연습은 실제 AI를 부르지 않아요. AI의 답도 미리 써 둔 거예요.</p>
    </>
  );
}

// ───────── 2. 인용 8개 확인 ─────────
function Found({ cite: c, tool }: { cite: DraftCite; tool: Tool }) {
  const text: Record<Tool, React.ReactNode> = {
    ai: c.answer, search: c.search, gist: c.gist, find: c.found, now: c.now, then: c.then,
    read: <>결론: {c.result}<br />원문: “{c.passage}”</>,
  };
  return <li><b>{TOOLS[tool].name}</b><span>{text[tool]}</span></li>;
}

function Check({ used, setUsed, judged, setJudged, settled, onSettle, sign, onDone }: {
  used: Used; setUsed: (u: Used) => void; judged: Judged; setJudged: (j: Judged) => void; settled: boolean; onSettle: () => void; sign: Sign; onDone: () => void;
}) {
  const id = useId(), jump = useJump(), [at, setAt] = useState(DRAFT.cites.find((c) => !judged[c.id])?.id ?? "1");
  const desk = useRef<HTMLDivElement>(null);
  const c = DRAFT.cites.find((x) => x.id === at)!, opened = used[at] ?? [], left = DRAFT.cites.filter((x) => !judged[x.id]);
  const move = (n: string) => {
    setAt(n);
    desk.current?.focus({ preventScroll: true });
    desk.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
  };
  const nextId = left.find((x) => Number(x.id) > Number(at))?.id ?? left.find((x) => x.id !== at)?.id;
  if (settled) return <CheckResult judged={judged} used={used} sign={sign} land={jump.land} onDone={onDone} />;
  return (
    <>
      <p className={kit.lede}>자료를 열어 보고 초안의 문장을 그대로 써도 되는지 정해요. 자료를 열 때마다 시간이 들어요. 무엇을 열지는 직접 골라요.</p>
      <div className={styles.count} role="status"><span>정한 인용 <b>{DRAFT.cites.length - left.length}/{DRAFT.cites.length}</b></span><span>쓴 시간 <b>{spent(used)}분</b> <Tag level="가정" /></span></div>
      <div className={styles.desk}>
        <div className={styles.list} role="group" aria-label="초안의 인용">
          {DRAFT.cites.map((x) => (
            <button key={x.id} type="button" aria-pressed={x.id === at} onClick={() => move(x.id)}>
              <b>{x.id}. {x.name.replace("가상 식품영업 ", "")}</b><small>{judged[x.id] === "use" ? "써도 돼요" : judged[x.id] === "stop" ? "쓰면 안 돼요" : "아직"}</small>
            </button>
          ))}
        </div>
        <div ref={desk} tabIndex={-1} className={styles.work} aria-label={`${c.id}번 인용`}>
          <h3>{c.id}. {c.name}</h3>
          <blockquote><b>초안에 적힌 문장{c.core ? "" : " (참고로 붙인 인용)"}</b>{c.says}</blockquote>
          <div className={kit.answers}>
            {toolsFor(c, opened).map((t) => <button key={t} type="button" className="btn" disabled={opened.includes(t)} onClick={() => setUsed({ ...used, [at]: [...opened, t] })}>{TOOLS[t].name} {TOOLS[t].min}분</button>)}
          </div>
          <ul className={styles.found} role="status">{opened.map((t) => <Found key={t} cite={c} tool={t} />)}</ul>
          <Choice legend="초안에 그대로 써도 될까요?" name={`${id}-judge-${at}`} options={{ use: "써도 돼요", stop: "이대로 쓰면 안 돼요" }} value={judged[at] ?? null} onPick={(v) => setJudged({ ...judged, [at]: v })} />
          <div className={kit.foot}>
            {nextId && <button type="button" className={judged[at] ? "btn pri" : "btn"} onClick={() => move(nextId)}>다음 인용 보기</button>}
            {!left.length && <button type="button" className="btn pri" onClick={() => { jump.arm(); onSettle(); }}>8개 판단 마치기</button>}
          </div>
        </div>
      </div>
      <p className={kit.small}>이 연습에서는 처분할 때 위반한 날 시행 중이던 조문을 써요. <Tag level="가정" /> 점검일은 3월 4일이에요.</p>
    </>
  );
}

function CheckResult({ judged, used, sign, land, onDone }: { judged: Judged; used: Used; sign: Sign; land: (el: HTMLElement | null) => void; onDone: () => void }) {
  const hand = byHand(judged), first = SIGNS[sign];
  return (
    <>
      <h3 ref={land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>8개 중 {hand.ok}개를 맞게 봤어요</h3>
      <p>
        {hand.leaked > 0 && `문제가 있는 인용 ${hand.leaked}개를 써도 된다고 했어요. `}{hand.cut > 0 && `멀쩡한 인용 ${hand.cut}개를 쓰면 안 된다고 했어요. `}
        확인에 {spent(used)}분 썼어요. 처음에 고른 대로 했다면 문제가 있는 인용 {first.leaked}개가 그대로 나갔을 거예요.
      </p>
      <ul className={styles.review}>
        {hand.rows.map(({ cite: c, judged: j, ok }) => (
          <li key={c.id}>
            <b className={kit[ok ? "ok" : isGood(c.kind) ? "wrong" : "never"]}>{ok ? "맞음" : "틀림"}</b>
            <div>
              <h4>{c.id}. {c.name}: {KINDS[c.kind]}</h4>
              <p>{c.why} 내 판단은 ‘{j === "use" ? "써도 돼요" : "쓰면 안 돼요"}’였어요.{!ok && !(used[c.id] ?? []).includes(clue(c)) && ` ‘${TOOLS[clue(c)].name}’에서 알 수 있었어요.`}</p>
            </div>
          </li>
        ))}
      </ul>
      <p>번호가 검색돼도 다른 사건이거나 결론이 반대일 수 있어요. 거꾸로 8번은 검색에 없지만 진짜였어요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>확인 절차 정하러 가기</button></div>
    </>
  );
}

// ───────── 3. 확인 절차 ─────────
function Segment<T extends string>({ legend, note, name, options, value, onPick }: { legend: string; note: string; name: string; options: Record<T, string>; value: T; onPick: (v: T) => void }) {
  return (
    <fieldset className={styles.pick}>
      <legend>{legend}</legend>
      {(Object.keys(options) as T[]).map((k) => <label key={k}><input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} /><span>{options[k]}</span></label>)}
      <p>{note}</p>
    </fieldset>
  );
}

const DEPTH_NOTE: Record<Method["depth"], string> = {
  ai: "초안을 쓴 AI가 답해요.",
  number: "번호와 선고일이 있는지만 봐요.",
  gist: "번호를 찾고, 같은 종류의 사건인지 봐요.",
  quote: "번호와 사건을 보고, 결론과 인용 문장을 원문과 견줘요.",
  full: "판결문을 모두 읽어요.",
};

/** 인용 하나가 한 칸이에요. 색과 글자로 결과를 함께 보여 줘요. */
function Chips({ rows, open, onOpen, shown = rows.length, locked }: { rows: Row[]; open?: string | null; onOpen?: (k: string) => void; shown?: number; locked?: boolean }) {
  return (
    <div className={styles.chips}>
      {rows.map((r, i) => {
        const body = <><small>{r.cite.id}번{r.cite.core ? "" : " 참고"}</small>{LABEL(r)}</>;
        if (i >= shown) return <span key={r.key} aria-hidden="true"><small>{r.cite.id}번</small></span>;
        return onOpen
          ? <button key={r.key} type="button" data-tone={r.tone} disabled={locked} aria-pressed={open === r.key} aria-label={`${r.key} ${r.cite.name}, ${LABEL(r)}`} onClick={() => onOpen(r.key)}>{body}</button>
          : <span key={r.key} data-tone={r.tone}>{body}</span>;
      })}
    </div>
  );
}

function Tune({ method: m, setMethod, onDone }: { method: Method; setMethod: (m: Method) => void; onDone: () => void }) {
  const id = useId(), g = useMemo(() => grade([DRAFT], m), [m]);
  const put = (patch: Partial<Method>) => setMethod({ ...m, ...patch });
  return (
    <>
      <p className={kit.lede}>앞으로 나갈 결정문에 모두 쓸 절차예요. 지금 온새시는 번호만 검색하고 있어요. 고를 때마다 방금 본 초안에서 어떻게 되는지 위쪽에 나와요.</p>
      <div className={styles.board}>
        <Chips rows={g.rows} />
        <p role="status"><b>나감 {g.leaked}개</b>, <b>잘못 뺌 {g.cut}개</b>, 확인 시간 <b>{g.sheets[0].min}분</b>{g.sheets[0].late && ` (${LIMIT}분 넘음)`}</p>
      </div>
      <div className={styles.knobs}>
        <Segment legend="판결을 어디까지 볼까요?" note={`${DEPTH_NOTE[m.depth]} 한 건에 ${DEPTHS[m.depth].min}분.`} name={`${id}-depth`} options={DEPTH_NAMES} value={m.depth} onPick={(depth) => put({ depth })} />
        <Segment legend="참고로 붙인 판결은요?" note="빼도 결론은 그대로예요. 다만 멀쩡한 인용도 함께 빠져요." name={`${id}-refs`} options={REFS} value={m.refs} onPick={(refs) => put({ refs })} />
        <Segment legend="조문은 무엇과 견줄까요?" note="지금 조문은 2분, 위반한 날 조문은 4분 걸려요." name={`${id}-law`} options={LAWS} value={m.law} onPick={(law) => put({ law })} />
        <Segment legend="검색에 없는 판결은요?" note={`문의하면 ${FIND}분이 들지만, 공개되지 않은 진짜 판결을 찾을 수 있어요.`} name={`${id}-absent`} options={ABSENT} value={m.absent} onPick={(absent) => put({ absent })} />
        <Segment legend="다른 사람이 다시 볼까요?" note="쓴 사람은 자기 글에 맞춰 읽다가 놓칠 수 있어요. 통과한 판결을 다시 보면 그만큼 시간이 더 들어요." name={`${id}-second`} options={SECOND} value={m.second} onPick={(second) => put({ second })} />
        <Segment legend={`${LIMIT}분이 넘으면요?`} note="근거로 쓴 인용부터 보고, 참고 인용은 나중에 봐요." name={`${id}-over`} options={OVER} value={m.over} onPick={(over) => put({ over })} />
      </div>
      <p className={kit.small}>‘나감’은 문제가 있는 인용이 결정문에 남은 것이고, ‘잘못 뺌’은 멀쩡한 인용을 지운 거예요. 이 초안은 인용이 8개나 돼서 시간이 오래 걸려요. 채점하는 5건은 4~6개씩이고, 여기 없던 문제도 나와요. 걸리는 시간은 모두 연습을 위해 정했어요. <Tag level="가정" /></p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 5건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; method: Method };
const BLANK = grade(HIDDEN, START); // 통과 기준의 이름만 써요.

/** 결정문 한 건이 한 줄이에요. 막대 길이는 확인에 쓴 시간이고 0분에서 시작해요. */
function SheetRow({ sheet: s, scale, shown, open, onOpen, locked }: { sheet: Sheet; scale: number; shown: number; open: string | null; onOpen: (k: string) => void; locked: boolean }) {
  return (
    <li>
      <div className={styles.head}><b>{s.decision.id}. {s.decision.title}</b>{shown >= s.rows.length && <span className={s.late ? kit.wrong : undefined}>{s.min}분{s.late && `, ${LIMIT}분 넘음`}</span>}</div>
      <div className={styles.bar} aria-hidden="true"><i data-late={s.late || undefined} style={{ width: `${shown > 0 ? (s.min / scale) * 100 : 0}%` }} /><u style={{ left: `${(LIMIT / scale) * 100}%` }} /></div>
      <Chips rows={s.rows} open={open} onOpen={onOpen} shown={shown} locked={locked} />
    </li>
  );
}

function Detail({ row }: { row: Row }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.key]);
  return (
    <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status">
      <h3>{row.key}. {row.cite.name} <b className={kit[row.tone]}>{LABEL(row)}</b></h3>
      <p>결정문에 적힌 문장: {row.cite.says}</p>
      <p><b>{KINDS[row.cite.kind]}.</b> {row.cite.why}</p>
      <p>내 절차에서는: {row.look.how} ({row.look.min}분)</p>
    </div>
  );
}

function Score({ method, first, last, attempts, onGrade, onBack, onDone }: {
  method: Method; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(TOTAL, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && JSON.stringify(last.method) !== JSON.stringify(method);
  const g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.key === open) : undefined;
  const scale = g ? Math.max(LIMIT * 1.25, ...g.sheets.map((s) => s.min)) : 1;
  const starts = HIDDEN.map((_, i) => HIDDEN.slice(0, i).reduce((s, d) => s + d.cites.length, 0));
  const table = useMemo(() => (first && g
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.m) })), { name: "내 절차, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 절차, ${attempts}번째 채점`, g }] : [])]
    : []), [first, g, attempts]);
  return (
    <>
      <p className={kit.lede}>정한 절차를 처음 보는 결정문 5건에 그대로 적용해요. 인용은 모두 {TOTAL}개예요.</p>
      <div className={kit.decisions}>
        <div><h3>지금 절차</h3><ul className={kit.facts}>{methodLines(method).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}>{BLANK.checks.map((c) => <li key={c.name}>{c.name}</li>)}<li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 절차로 다시 채점하기" : done ? "절차를 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>절차 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>기록표 만들러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>문제 있는 인용 {g.leaked}건 나감, 멀쩡한 인용 {g.cut}건 뺌 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 절차를 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 문제로 다시 푸는 중이에요. 새 결정문에서 낼 결과는 첫 채점({first.leaked}건 나감, {first.cut}건 잘못 뺌)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <ul className={styles.sheets}>
            {g.sheets.map((s, i) => <SheetRow key={`${attempts}${s.decision.id}`} sheet={s} scale={scale} shown={shown - starts[i]} open={open} onOpen={(k) => setOpen(open === k ? null : k)} locked={!done} />)}
          </ul>
          {done && !picked && <p className={kit.small}>막대는 확인에 쓴 시간이고, 세로선이 {LIMIT}분이에요. 인용을 누르면 무엇이 문제였는지 나와요.</p>}
          {picked && <Detail row={picked} />}
          {done && (
            <>
              <ul className={styles.review}>
                {g.checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><div><h4>{c.name}</h4><p>{c.text}</p></div></li>)}
              </ul>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>절차</th><th>나감</th><th>잘못 뺌</th><th>{LIMIT}분 넘음</th><th>한 건 평균</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.leaked}건</td><td>{c.g.cut}건</td><td>{c.g.late}건</td><td>{Math.round(c.g.average)}분</td></tr>)}</tbody>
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
const PAST_AFTER: Record<Past, string> = {
  all: "시간이 많이 들어요. 대신 아직 아무도 묻지 않은 잘못도 찾을 수 있어요.",
  claim: "일은 줄어요. 하지만 판결을 찾아보기 어려운 사람의 결정문은 그대로 남아요.",
  none: "새 결정문은 나아져요. 이미 보낸 결정문에 없는 판결이 있는지는 계속 몰라요.",
};
const WRITE_AFTER: Record<Write, string> = {
  search: "없는 번호가 들어올 일이 줄어요. AI가 결론이나 문장을 바꿔 적을 수 있으니 원문과 견주는 일은 남아요.",
  mark: "확인하지 않은 인용이 눈에 띄어요. 표시를 지우기 전에 누가 무엇을 봤는지 적어야 해요.",
  same: "초안은 빨리 나와요. 어떤 인용을 확인했는지는 쓴 사람만 알아요.",
};

function FakeRulingCase() {
  return (
    <RealCase>
      <p>경찰 결정문에 판결의 내용이 잘못 들어간 일을 바탕으로 만들었어요. 영업정지 같은 처분에서 일어난 일은 아니에요.</p>
      <ol>
        <li>법률신문은 경찰이 한 고소 사건을 검찰에 넘기지 않기로 하면서 쓴 결정문을 확인했어요. 결정문에 인용된 판결 두 건은 실제로는 다른 종류의 사건이었고, 인용한 문장도 판결문에 없었다고 보도했어요. <a href="https://www.lawtimes.co.kr/news/articleViewAmp.html?idxno=211898">법률신문 2025-09-26</a></li>
        <li>경찰청장 직무대행은 국정감사에서 잘못 인용한 것이 맞다고 했어요. 내용을 추출할 때 챗GPT를 쓴 것으로 알고 있다고도 답했어요. <a href="https://www.newsis.com/view/NISX20251017_0003367433">뉴시스 2025-10-17</a></li>
        <li>경찰청은 2026년 6월 30일에 인공지능 규칙을 시행했어요. AI 사업을 관리하는 내용이 중심이에요. 조문을 읽어 보니 인용한 판결을 원문과 견주라는 내용은 없었어요. <a href="https://www.law.go.kr/%ED%96%89%EC%A0%95%EA%B7%9C%EC%B9%99/%EA%B2%BD%EC%B0%B0%EC%B2%AD%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5%EC%9D%98%EA%B0%9C%EB%B0%9C%EB%B0%8F%ED%99%9C%EC%9A%A9%EC%97%90%EA%B4%80%ED%95%9C%EA%B7%9C%EC%B9%99">경찰청훈령 제1209호</a></li>
        <li>경찰청은 2026년 12월 16일에 인공지능 윤리준칙도 만들었다고 밝혔어요. AI를 쓰더라도 최종 판단과 책임은 사람에게 있다는 내용이라고 세계일보가 전했어요. <a href="https://www.segye.com/newsView/20261216516333">세계일보 2026-12-16</a></li>
        <li>법원행정처 대응팀은 2026년 3월 31일에 활동 결과를 발표했어요. AI로 만든 없는 판결을 인용해 소송을 늦추면 재판부가 소송 비용을 물릴 수 있다고 했어요. 과태료를 물리도록 법을 고치자는 제안도 했어요. <a href="https://www.lawtimes.co.kr/news/articleViewAmp.html?idxno=218596">법률신문 2026-03-31</a></li>
        <li>사법정보공개포털에는 2026년 2월 20일부터 사건번호를 넣어 판결이 있는지 확인하는 기능이 생겼어요. <a href="https://www.segye.com/newsView/20260331518289">세계일보 2026-03-31</a> 첫 번째 사건처럼 번호가 진짜라면 판결문도 읽어야 해요.</li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>결정문을 쓴 사람이 챗GPT에 무엇을 물었고 어디까지 확인했는지는 알 수 없어요. 그 뒤에 결정문을 고쳤는지도 찾지 못했어요. 경찰청 윤리준칙은 기사로만 읽었고 원문은 보지 못했어요. 과태료를 물리는 법이 실제로 바뀌었는지도 확인하지 못했어요.</p>
      <p>이 연습의 판결, 조문, 시간, 통과 기준은 실제 사건과 관계없이 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number; sign: Sign; judged: Judged; used: Used;
  past: Past | null; setPast: (v: Past) => void; write: Write | null; setWrite: (v: Write) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>두 가지가 남았어요. 정하고 나면 인용 확인 기록표를 받을 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="이미 보낸 결정문은 어떻게 할까요?" name={`${id}-past`} options={PAST} value={p.past} onPick={p.setPast} />
          {p.past && <p role="status">{PAST_AFTER[p.past]}</p>}
        </div>
        <div>
          <Choice legend="앞으로 AI로 초안을 쓸 때는요?" name={`${id}-write`} options={WRITE} value={p.write} onPick={p.setWrite} />
          {p.write && <p role="status">{WRITE_AFTER[p.write]}</p>}
        </div>
      </div>
      {p.past && p.write && (
        <>
          <h3 className={kit.sub}>인용 확인 기록표</h3>
          {!p.last.result.pass && <p>아직 미달인 절차예요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="citation-check.md" label="인용 확인 기록표"
            doc={handoff({ method: p.last.method, first: p.first, last: p.last.result, attempts: p.attempts, sign: p.sign, judged: p.judged, used: p.used, past: p.past, write: p.write })} />
          <FakeRulingCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimFakeRuling() {
  const steps = useSteps();
  const { step, go } = steps;
  const [sign, setSign] = useState<Sign | null>(null);
  const [sent, setSent] = useState(false);
  const [used, setUsed] = useState<Used>({});
  const [judged, setJudged] = useState<Judged>({});
  const [settled, setSettled] = useState(false);
  const [method, setMethod] = useState<Method>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [past, setPast] = useState<Past | null>(null);
  const [write, setWrite] = useState<Write | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, method);
    setLast({ result, method });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setSign(null); setSent(false); setUsed({}); setJudged({}); setSettled(false); setMethod(START);
    setFirst(null); setLast(null); setAttempts(0); setPast(null); setWrite(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Eve sign={sign} setSign={setSign} sent={sent} onSend={() => setSent(true)} onDone={() => go(1)} />}
      {step === 1 && sign && <Check used={used} setUsed={setUsed} judged={judged} setJudged={setJudged} settled={settled} onSettle={() => setSettled(true)} sign={sign} onDone={() => go(2)} />}
      {step === 2 && <Tune method={method} setMethod={setMethod} onDone={() => go(3)} />}
      {step === 3 && <Score method={method} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && sign && (
        <TakeAway first={first} last={last} attempts={attempts} sign={sign} judged={judged} used={used} past={past} setPast={setPast} write={write} setWrite={setWrite} onRestart={restart} />
      )}
    </SimFrame>
  );
}
