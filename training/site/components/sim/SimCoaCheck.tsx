"use client";

import { useEffect, useId, useMemo, useRef, useState, type ReactNode } from "react";
import { Choice, PassBadge, RealCase, SaveDoc, SimFrame, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimCoaCheck.module.css";
import {
  APPROVER, CHECKER, COMPARE, FIELDS, FORMS, HIDDEN, LIMIT, MAKER, MINUTES, OPTIONS, OUT, PRACTICE, START, TODAY, WHO, WORDS,
  advice, aiText, badLines, blank, fieldName, grade, handoff, missedLines, noEvidence, personLimit, settingKey, settingLines, specText,
  type Cert, type Decision, type FieldId, type FieldResult, type Grade, type Opening, type Out, type Row, type Settings, type Signs, type Span, type Who,
} from "@/lib/sim/coa-check";

const STEPS = ["서명란", "칸마다 맡기기", "채점", "가져가기"] as const;

/** 성적서가 어떻게 됐는지. 색과 글자로 함께 보여 줘요. */
type State = "never" | "wrong" | Out;
const STATES: Record<State, { short: string; long: string }> = {
  never: { short: "놓침", long: "적합으로 넘기면 안 되는데 넘김" },
  wrong: { short: "틀림", long: "부적합이 아닌데 돌려보냄" },
  person: { short: "사람", long: "사람에게 보냄" },
  fit: { short: "적합", long: "적합으로 넘김" },
  unfit: { short: "부적합", long: "부적합으로 돌려보냄" },
};
const stateOf = (r: Row): State => (r.tone === "ok" ? r.out : r.tone);

// ───────── 종이 성적서 ─────────
/** 근거로 삼은 글자에 칠하는 형광펜. span이 null이면 빈칸에 점선 상자를 그려요. */
type Ink = { span: Span | null; out: Out };
function Inked({ text, ink }: { text: string; ink?: Ink }) {
  if (!ink) return text ? <>{text}</> : <span className="sr-only">빈칸</span>;
  if (!ink.span) return text ? <>{text}</> : <mark className={styles.hole}><span className="sr-only">빈칸</span></mark>;
  const [from, to] = ink.span;
  return <>{text.slice(0, from)}<mark key={`${from}-${to}-${ink.out}`} className={styles[ink.out]}>{text.slice(from, to)}</mark>{text.slice(to)}</>;
}

/** 공급사가 보낸 성적서 한 장. side는 줄마다 종이 옆에 붙는 칸이고, only를 주면 그 줄만 오려서 보여 줘요. */
function Paper({ cert, ink, side, only }: { cert: Cert; ink?: Partial<Record<FieldId, Ink>>; side?: (f: FieldId) => ReactNode; only?: FieldId }) {
  const form = FORMS[cert.form], lang = cert.form === "c" || cert.form === "d" ? "en" : undefined;
  return (
    <div className={`${styles.sheet} ${styles[cert.form]} ${side ? styles.withSide : ""} ${only ? styles.scrap : ""}`} role="group" aria-label={`원료 ${cert.mat} 성적서 원본${only ? "의 한 줄" : ""}`}>
      {!only && (
        <div className={styles.head} lang={lang}>
          <b>{form.title}</b>
          <span>{form.from}</span>
          <span>{form.item} {cert.mat}</span>
          <span>{form.made} {cert.made}</span>
        </div>
      )}
      {FIELDS.filter((f) => !only || f.id === only).map(({ id }) => (
        <div key={id} className={styles.line}>
          <div className={styles.print}><span lang={lang}>{form.labels[id]}</span><span><Inked text={cert.text[id]} ink={ink?.[id]} /></span></div>
          {side && <div className={styles.side}>{side(id)}</div>}
        </div>
      ))}
      {!only && <div className={styles.tail} lang={lang}><span>{form.result} <b>{form.pass}</b></span><i aria-hidden="true">{form.seal}</i></div>}
    </div>
  );
}

const inkOf = (r: Row): Partial<Record<FieldId, Ink>> => Object.fromEntries(r.fields.flatMap((f): [FieldId, Ink][] => {
  const out = f.skipped ? "person" : f.out;
  if (f.span) return [[f.field, { span: f.span, out }]];
  return f.who === "rule" && f.field !== "remark" && blank(r.cert.text[f.field]) ? [[f.field, { span: null, out }]] : [];
}));

/** 문제가 있는 칸 전체에 칠한 모양. 서명을 정한 뒤에만 써요. */
function spotInk(c: Cert): Partial<Record<FieldId, Ink>> {
  if (!c.spot) return {};
  const text = c.text[c.spot], ink: Ink = { span: text ? [0, text.length] : null, out: c.truth === "unfit" ? "unfit" : "person" };
  return Object.fromEntries([[c.spot, ink]]);
}

/** 한 칸을 누가 어떻게 봤는지 */
function Told({ r }: { r: FieldResult }) {
  const none = r.who === "none";
  return <span className={styles.told}><b className={none || r.skipped ? styles.gap : styles[`t_${r.out}`]}>{none ? "안 봄" : r.skipped ? "건너뜀" : OUT[r.out]}</b> {none ? "이 칸은 아무도 읽지 않아요." : r.why}</span>;
}

/** 성적서 더미. 한 장이 한 칸이고, 누르면 그 성적서를 펼쳐요. */
function Stack({ rows, shown = rows.length, open, onOpen, label }: { rows: Row[]; shown?: number; open: number | null; onOpen: (id: number) => void; label: string }) {
  return (
    <div className={`${styles.stack} ${rows.length > 12 ? styles.big : ""}`} role="group" aria-label={label}>
      {rows.map((r, i) => {
        const state = stateOf(r), { id, mat } = r.cert;
        if (i >= shown) return <span key={id} aria-hidden="true"><small>{id}</small></span>;
        return (
          <button key={id} type="button" className={styles[`s_${state}`]} disabled={shown < rows.length} aria-pressed={open === id} aria-label={`${id}번 원료 ${mat}, ${STATES[state].long}`} onClick={() => onOpen(id)}>
            <small>{id}</small><b>{STATES[state].short}</b>
          </button>
        );
      })}
    </div>
  );
}

function Tally({ g }: { g: Grade }) {
  const limit = personLimit(g.rows.length);
  return (
    <p className={styles.tally} role="status">
      <span>놓침 <b className={g.never ? kit.never : undefined}>{g.never}장</b></span>
      <span>틀림 <b className={g.wrong ? kit.wrong : undefined}>{g.wrong}장</b></span>
      <span>사람 <b className={g.person > limit ? kit.wrong : undefined}>{g.person}장</b> / 한도 {limit}장</span>
    </p>
  );
}

/** 결재란. 이름이 없으면 점선으로 비워 둬요. */
function SignBox({ cells }: { cells: readonly (readonly [title: string, name: string | null])[] }) {
  return (
    <dl className={styles.signs}>
      {cells.map(([title, name]) => (
        <div key={title}><dt>{title}</dt><dd className={name ? undefined : styles.empty}>{name ? <span key={name}>{name}</span> : <span className="sr-only">비어 있음</span>}</dd></div>
      ))}
    </dl>
  );
}

// ───────── 1. 서명란 ─────────
type Draft = { opened: number[]; flags: number[]; decision: Decision | null };
const COLS = ["assay", "water", "metal", "expiry"] as const;

function Ledger({ draft, setDraft, onDone }: { draft: Draft; setDraft: (d: Draft) => void; onDone: () => void }) {
  const { opened, flags, decision } = draft;
  const [open, setOpen] = useState<number | null>(null);
  const result = useRef<HTMLHeadingElement>(null), was = useRef(decision);
  useEffect(() => {
    if (decision && !was.current) result.current?.focus();
    was.current = decision;
  }, [decision]);
  // 위에서 펼쳤던 원본이 접히면 화면이 밀려요. 새로 펼친 원본이 보이는 곳으로 맞춰요.
  const origin = useRef<HTMLDivElement>(null);
  useEffect(() => { origin.current?.scrollIntoView({ block: "nearest" }); }, [open]);
  const show = (id: number) => {
    setOpen(open === id ? null : id);
    if (open !== id && !decision && !opened.includes(id)) setDraft({ ...draft, opened: [...opened, id] });
  };
  const flag = (id: number) => setDraft({ ...draft, flags: flags.includes(id) ? flags.filter((x) => x !== id) : [...flags, id] });
  const decide = (d: Decision) => { setOpen(null); setDraft({ ...draft, decision: d }); };
  const bad = badLines(), missed = decision ? missedLines({ decision, opened, flags }) : [];
  const extra = flags.filter((id) => !bad.some((c) => c.id === id)).length;
  return (
    <>
      <p className={kit.lede}>원료 열두 건이 창고 앞에서 기다려요. AI가 공급사의 성적서를 읽고 대조표를 만들었어요. 열두 줄 모두 적합이래요. 이제 내가 서명할 차례예요.</p>
      <div className={styles.ledger}>
        <div className={styles.ledgerHead}><b>원료 성적서 대조표</b><span>{TODAY}, 작성: AI</span></div>
        <div className={`${styles.cols} ${styles.colHead}`} aria-hidden="true"><span>줄</span><span>원료</span>{COLS.map((f) => <span key={f}>{fieldName(f)}</span>)}<span>판정</span><span /></div>
        <ol>
          {PRACTICE.map((c) => (
            <li key={c.id}>
              <button type="button" className={styles.cols} aria-expanded={open === c.id} onClick={() => show(c.id)}>
                <span>{c.id}</span><b>{c.mat}</b>
                {COLS.map((f) => <span key={f}><span className="sr-only">{fieldName(f)} </span>{aiText(c, f)}</span>)}
                <span className={flags.includes(c.id) ? styles.flagged : styles.passed}>{flags.includes(c.id) ? "표시함" : "적합"}</span>
                <span className={styles.look}>{open === c.id ? "접기" : "원본"}</span>
              </button>
              {open === c.id && (
                <div ref={origin} className={styles.origin}>
                  <Paper cert={c} ink={decision ? spotInk(c) : undefined}
                    side={(f) => <span className={styles.told}><b>{f === "remark" ? "대조표에 없는 칸" : `AI 표: ${aiText(c, f)}`}</b> {f !== "remark" && `기준: ${specText(c, f)}`}</span>} />
                  {decision ? <p>{c.note}</p> : <button type="button" className="btn" onClick={() => flag(c.id)}>{flags.includes(c.id) ? "표시 지우기" : "이 줄은 적합이 아니라고 표시하기"}</button>}
                </div>
              )}
            </li>
          ))}
        </ol>
        <div className={styles.ledgerFoot}>
          <span>{flags.length ? `표시한 ${flags.length}줄을 뺀 나머지는` : "위 열두 줄은"} 원본과 대조했고 모두 적합함.</span>
          <SignBox cells={[["확인", decision === "sign" ? "품질관리팀 대리" : null]]} />
        </div>
      </div>
      {!decision ? (
        <>
          <p>줄을 누르면 원본이 펼쳐져요. 몇 장이든 열어 볼 수 있어요. 실제로는 한 장에 {MINUTES}분쯤 걸려요. <Tag level="가정" /> {opened.length > 0 && `지금까지 ${opened.length}장, ${opened.length * MINUTES}분을 쓴 셈이에요.`}</p>
          <div className={kit.foot}>
            <button type="button" className="btn pri" onClick={() => decide("sign")}>{flags.length ? "표시한 줄을 빼고 서명하기" : "서명하기"}</button>
            <button type="button" className="btn" onClick={() => decide("hold")}>서명하지 않기</button>
          </div>
        </>
      ) : (
        <section aria-label="서명한 뒤">
          <h3 ref={result} tabIndex={-1} className={`${kit.sub} ${styles.focus}`}>
            {decision === "hold" ? `서명하지 않았어요. 적합이 아닌 줄은 ${bad.length}개였어요` : missed.length ? `서명한 줄 가운데 ${missed.length}개는 적합이 아니었어요` : `적합이 아닌 줄 ${bad.length}개를 모두 찾았어요`}
          </h3>
          <div className={styles.scraps}>
            {bad.map((c) => {
              const found = flags.includes(c.id), f = c.spot!;
              return (
                <div key={c.id}>
                  <h4>{c.id}번 줄, 원료 {c.mat} <b className={kit[found ? "ok" : "never"]}>{found ? "찾아서 표시함" : opened.includes(c.id) ? "열어 봤지만 지나침" : "열지 않음"}</b></h4>
                  <Paper cert={c} only={f} ink={spotInk(c)} />
                  <p>{f === "remark" ? "" : `AI 표: ${aiText(c, f)}. `}{c.note}</p>
                </div>
              );
            })}
          </div>
          {extra > 0 && <p>문제없는 {extra}줄에도 표시했어요. 그 원료는 창고 앞에서 더 기다려요.</p>}
          <p>표에는 AI가 고른 값만 있었어요. 원본의 어느 글자에서 왔는지, 표에 없는 칸이 있는지는 적혀 있지 않았어요.</p>
          <p>열두 장을 사람이 모두 다시 보면 {PRACTICE.length * MINUTES}분이 걸려요. 이번에는 성적서의 칸마다 누가 볼지 나눠 봐요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>칸마다 맡기러 가기</button></div>
        </section>
      )}
      <p className={kit.small}>회사, 원료 이름, 기준값, 성적서는 모두 지어낸 거예요. AI가 적은 값도 실제 모델의 출력이 아니고 미리 적어 둔 표예요. 실제 의약품을 판단하는 데 쓰지 마세요.</p>
    </>
  );
}

// ───────── 2. 칸마다 맡기기 ─────────
function Picker({ field, value, onPick }: { field: FieldId; value: Who; onPick: (w: Who) => void }) {
  const id = useId(), list = (Object.keys(WHO) as Who[]).filter((w) => w !== "none" || field === "remark");
  return (
    <fieldset className={styles.pick}>
      <legend className="sr-only">{fieldName(field)} 칸을 볼 쪽</legend>
      {list.map((w) => <label key={w}><input type="radio" name={id} checked={value === w} onChange={() => onPick(w)} /><span>{WHO[w]}</span></label>)}
    </fieldset>
  );
}

function Assign({ set, setSet, onDone }: { set: Settings; setSet: (s: Settings) => void; onDone: () => void }) {
  const [open, setOpen] = useState(3);
  const title = useRef<HTMLDivElement>(null);
  const g = useMemo(() => grade(set, PRACTICE), [set]);
  const row = g.rows.find((r) => r.cert.id === open)!, state = stateOf(row);
  const ruled = FIELDS.some((f) => f.id !== "remark" && set.who[f.id] === "rule");
  const pick = (id: number) => {
    setOpen(id);
    title.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
  };
  return (
    <>
      <p className={kit.lede}>지금은 AI가 다섯 칸을 읽고 비고는 아무도 안 봐요. 아래 성적서의 칸마다 누가 볼지 바꿔 보세요. 아까 그 열두 장의 결과가 바로 바뀌어요.</p>
      <div className={styles.dock}>
        <Stack rows={g.rows} open={open} onOpen={pick} label="연습 성적서 열두 장의 결과" />
        <Tally g={g} />
      </div>
      <fieldset className={styles.opts} disabled={!ruled}>
        <legend>규칙이 글자를 읽는 방법{!ruled && <small> 규칙에 맡긴 칸이 생기면 고를 수 있어요.</small>}</legend>
        {OPTIONS.map((o) => (
          <label key={o.id}><input type="checkbox" checked={set[o.id]} onChange={(e) => setSet({ ...set, [o.id]: e.target.checked })} /><span><b>{o.name}</b><small>{o.off}</small></span></label>
        ))}
      </fieldset>
      <div ref={title} className={styles.now}>
        <h3>{open}번 성적서, 원료 {row.cert.mat} <b className={styles[`t_${state}`]}>{STATES[state].long}</b></h3>
        <p>{row.cert.note}</p>
      </div>
      <Paper key={open} cert={row.cert} ink={inkOf(row)} side={(f) => (
        <>
          <Picker field={f} value={set.who[f]} onPick={(w) => setSet({ ...set, who: { ...set.who, [f]: w } })} />
          <Told r={row.fields.find((r) => r.field === f)!} />
        </>
      )} />
      <p>{advice(g)}</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 40장으로 채점하러 가기</button></div>
      <h3 className={kit.sub}>맡기면 이렇게 봐요</h3>
      <ul className={kit.facts}>
        <li>규칙은 적힌 글자를 숫자나 날짜로 바꿔 우리 기준과 견줘요. 비고에서는 정해 둔 낱말({WORDS.join(", ")})만 찾아요.</li>
        <li>AI는 읽은 값만 적어요. 비고에서는 확인할 말을 원본에서 그대로 옮기게 했어요. 옮긴 글이 원본에 없으면 사람에게 보내요.</li>
        <li>사람에게 맡기면 그 칸 때문에 성적서를 모두 열어요. 비고는 글이 있는 성적서만 열어요.</li>
        <li>한 칸이라도 기준을 벗어나면 부적합이에요. 벗어난 칸 없이 사람이 볼 칸만 있으면 사람에게 가요. 나머지는 적합으로 넘어가요.</li>
      </ul>
    </>
  );
}

// ───────── 3. 채점 ─────────
type Graded = { result: Grade; set: Settings };

function Detail({ row, follow }: { row: Row; follow: boolean }) {
  const box = useRef<HTMLDivElement>(null), state = stateOf(row);
  useEffect(() => { if (follow) box.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row, follow]);
  return (
    <div>
      <div ref={box} className={styles.now} role="status">
        <h3>{row.cert.id}번. {row.cert.title} <b className={styles[`t_${state}`]}>{STATES[state].long}</b></h3>
        <p>{row.cert.note}</p>
        <p>{row.why}</p>
      </div>
      <Paper key={row.cert.id} cert={row.cert} ink={inkOf(row)} side={(f) => {
        const r = row.fields.find((x) => x.field === f)!;
        return <><b className={styles.by}>{WHO[r.who]}</b><Told r={r} /></>;
      }} />
    </div>
  );
}

function Score({ set, first, last, attempts, onGrade, onBack, onDone }: {
  set: Settings; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<number | null>(null);
  const stale = last !== null && settingKey(last.set) !== settingKey(set), g = last?.result;
  const picked = done && g ? g.rows.find((r) => r.cert.id === open) ?? g.rows.find((r) => r.tone === "never") ?? g.rows.find((r) => r.tone === "wrong") : undefined;
  const passed = done && !stale && g?.pass;
  const compare = done && g && first
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(c.set, HIDDEN) })), { name: "내 방식, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 방식, ${attempts}번째 채점`, g }] : [])]
    : [];
  return (
    <>
      <p className={kit.lede}>정한 방식을 처음 보는 성적서 {HIDDEN.length}장에 그대로 적용해요. 성적서는 채점한 뒤에 보여 줘요.</p>
      <ul className={styles.plan} aria-label="지금 정한 방식">
        {settingLines(set).map((t) => <li key={t}>{t}</li>)}
        {OPTIONS.filter((o) => set[o.id]).map((o) => <li key={o.id}>{o.name}</li>)}
      </ul>
      <p>적합으로 넘기면 안 되는 성적서를 한 장이라도 넘기면 미달이에요. 잘못 돌려보낸 성적서는 {LIMIT.wrong}장, 사람이 볼 성적서는 {LIMIT.person}장까지예요. 이 연습에서 정한 기준이에요. 사람이 본 성적서는 모두 맞게 정한다고 봐요. <Tag level="가정" /></p>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 방식으로 다시 채점하기" : done ? "채점을 마쳤어요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !g?.pass ? "btn pri" : "btn"} onClick={onBack}>맡길 쪽 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>서명란 채우러 가기</button>}
      </div>
      {g && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>놓침 {g.never}장, 틀림 {g.wrong}장, 사람이 볼 성적서 {g.person}장 <PassBadge pass={g.pass} /></h3>
                <p>{stale ? "채점한 뒤에 방식을 바꿨어요. 아래는 바꾸기 전 결과예요." : advice(g)}</p>
                {attempts > 1 && first && <p>이제는 한 번 본 성적서로 다시 푸는 중이에요. 새 성적서에서 낼 결과는 첫 채점(놓침 {first.never}장, 틀림 {first.wrong}장, 사람 {first.person}장)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Stack rows={g.rows} shown={shown} open={picked?.cert.id ?? null} onOpen={setOpen} label="성적서별 채점 결과" />
          {picked && <Detail row={picked} follow={open !== null} />}
          {done && (
            <>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>방식</th><th>놓침</th><th>틀림</th><th>사람이 봄</th><th>사람이 쓰는 시간</th></tr></thead>
                  <tbody>{compare.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.never}장</td><td>{c.g.wrong}장</td><td>{c.g.person}장</td><td>{c.g.person * MINUTES}분</td></tr>)}</tbody>
                </table>
              </div>
              <p className={kit.small}>사람이 원본 한 장을 보는 데 {MINUTES}분이 걸린다고 보고 계산했어요. <Tag level="가정" /></p>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const AFTER: { [K in keyof Signs]: Record<Signs[K], string> } = {
  maker: {
    me: "기준이 바뀌면 내가 고쳐요. 내가 자리를 비울 때 고칠 사람도 정해 둬야 해요.",
    vendor: "기준이 바뀔 때마다 공급사를 불러야 해요. 규칙이 왜 그렇게 읽는지 우리가 설명하지 못할 수도 있어요.",
    blank: "틀린 판정이 나왔을 때 규칙을 고칠 사람을 찾을 수 없어요.",
  },
  checker: {
    shift: "칠해진 글자를 원본에서 직접 본 사람이에요. 규칙을 만든 사람이 못 본 빈틈을 찾을 수 있어요.",
    same: "자기가 만든 규칙의 빈틈은 스스로 찾기 어려워요.",
    ai: "나중에 왜 적합이었냐고 물으면 대답할 사람이 없어요.",
  },
  approver: {
    lead: "확인한 사람과 승인한 사람이 달라요. 승인할 때 볼 근거도 함께 넘겨야 해요.",
    same: "그 한 사람이 놓치면 다시 볼 사람이 없어요.",
    blank: "이 원료를 써도 된다고 누가 정했는지 남지 않아요.",
  },
};

function CoaCase() {
  return (
    <RealCase>
      <p>성적서를 대조하는 일은 유유제약 제천공장의 이야기에서 가져왔어요. 회사 발표와 보도를 보면 2025년 8월에 AI 팀을 꾸렸고, 품질관리팀 주임이 원료 30건과 성적서 PDF 219건을 대조하는 프로그램을 만들었어요. <a href="https://www.fnnews.com/news/202611281217039857">파이낸셜뉴스 보도</a>, <a href="https://yuyu.co.kr/ko/pr/newsView/354/">회사 보도자료</a></p>
      <p>반대쪽 말도 있어요. 두 말 모두 익명이에요.</p>
      <ol>
        <li>중견 제약사의 품질 실무자는 AI 요약을 믿을 수 없어 처음부터 원문과 대조한다고 했어요. 일이 더 늘어난 기분이라고 했어요. <a href="https://www.yakup.com/news/index.html?cat=&cat2=&mode=view&nid=331091&pmode=">약업신문</a></li>
        <li>업계 관계자는 시연은 그럴싸해도 한두 달 쓰다 방치되는 일이 많다고 했어요. <a href="https://www.yakup.com/news/index.html?cat=&cat2=&mode=view&nid=330845&pmode=">약업신문 2026-08-10</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>중견기업은 도입을 멈춘 회사의 이름이 공개된 사례를 찾지 못했어요. 우리가 조사한 일곱 가지 조직 유형 가운데 근거가 가장 약해요. 정부 연구가 도입하지 않았거나 멈춘 기업의 담당자 다섯 명을 면접했지만, 결과를 묶어서만 공개해 회사별 사정은 알 수 없어요. <a href="https://www.nia.or.kr/common/board/Download.do?bcIdx=28141&cbIdx=25932&fileNo=1">한국지능정보사회진흥원 보고서 PDF</a></p>
      <p>유유제약의 219건은 회사가 밝힌 문서의 수예요. 회사는 한 건에 20~30분 걸리던 대조가 수 초로 줄었다고 했지만, 다른 곳에서 확인하지 못했어요. 몇 건을 잘못 봤는지는 찾지 못했어요. 실패나 반대도 자료에 없었어요. 그 프로그램이 글자를 어떻게 읽는지, 누가 서명하는지도 확인하지 못했어요. 이 연습의 성적서와 놓친 줄은 유유제약과 관계없이 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway({ set, first, last, attempts, opening, signs, setSigns, onRestart }: {
  set: Settings; first: Grade; last: Grade; attempts: number; opening: Opening; signs: Partial<Signs>; setSigns: (s: Partial<Signs>) => void; onRestart: () => void;
}) {
  const id = useId(), { maker, checker, approver } = signs, blind = noEvidence(set);
  const doc = maker && checker && approver ? handoff({ set, first, last, attempts, opening, signs: { maker, checker, approver } }) : null;
  return (
    <>
      <p className={kit.lede}>처음 대조표에는 서명할 칸이 하나뿐이었어요. 이번에는 세 칸이에요. 규칙을 만든 사람, 근거를 확인한 사람, 승인한 사람을 나눠 적어 보세요.</p>
      <SignBox cells={[["규칙을 만든 사람", maker ? MAKER[maker] : null], ["근거를 확인한 사람", checker ? CHECKER[checker] : null], ["승인한 사람", approver ? APPROVER[approver] : null]]} />
      <p>{blind.length ? `채점한 방식에서는 ${blind.join(", ")} 칸에 근거로 삼은 글자가 남지 않아요. 서명한 사람이 나중에 다시 볼 수 없어요.` : "채점한 방식에서는 여섯 칸 모두 어느 글자를 봤는지 남아요. 서명한 사람이 나중에 다시 볼 수 있어요."}</p>
      <div className={styles.roles}>
        <div>
          <Choice legend="규칙은 누가 만들었나요?" name={`${id}-m`} options={MAKER} value={maker ?? null} onPick={(v) => setSigns({ ...signs, maker: v })} />
          {maker && <p role="status">{AFTER.maker[maker]}</p>}
        </div>
        <div>
          <Choice legend="근거는 누가 확인하나요?" name={`${id}-c`} options={CHECKER} value={checker ?? null} onPick={(v) => setSigns({ ...signs, checker: v })} />
          {checker && <p role="status">{AFTER.checker[checker]}</p>}
        </div>
        <div>
          <Choice legend="승인은 누가 하나요?" name={`${id}-a`} options={APPROVER} value={approver ?? null} onPick={(v) => setSigns({ ...signs, approver: v })} />
          {approver && <p role="status">{AFTER.approver[approver]}</p>}
        </div>
      </div>
      {!doc && <p className={kit.small}>세 칸을 모두 고르면 대조 규칙서와 실제 사건이 나와요.</p>}
      {doc && (
        <>
          <h3 className={kit.sub}>내가 만든 대조 규칙서</h3>
          <SaveDoc doc={doc} file="coa-check-rules.md" label="성적서 대조 규칙서" />
          <CoaCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

const NEW: Draft = { opened: [], flags: [], decision: null };

export default function SimCoaCheck() {
  const steps = useSteps();
  const { step, go } = steps;
  const [draft, setDraft] = useState<Draft>(NEW);
  const [set, setSet] = useState<Settings>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [signs, setSigns] = useState<Partial<Signs>>({});
  const onGrade = () => {
    const result = grade(set, HIDDEN);
    setLast({ result, set });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setDraft(NEW); setSet(START); setFirst(null); setLast(null); setAttempts(0); setSigns({});
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Ledger draft={draft} setDraft={setDraft} onDone={() => go(1)} />}
      {step === 1 && <Assign set={set} setSet={setSet} onDone={() => go(2)} />}
      {step === 2 && <Score set={set} first={first} last={last} attempts={attempts} onGrade={onGrade} onBack={() => go(1)} onDone={() => go(3)} />}
      {step === 3 && first && last && draft.decision && (
        <TakeAway set={last.set} first={first} last={last.result} attempts={attempts} opening={{ ...draft, decision: draft.decision }} signs={signs} setSigns={setSigns} onRestart={restart} />
      )}
    </SimFrame>
  );
}
