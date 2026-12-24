"use client";

import { useRef, useState } from "react";
import styles from "./SimAcceptance.module.css";
import { Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, kit, useReveal, useSteps } from "./SimKit";
import {
  AFTER, DEMO, FIELD, HIDDEN, ITEMS, MAX_ITEMS, MAX_TESTS, OPENED, PLAIN_TABLE, PRACTICE, SIGN, SPEC, THEN, TIMES, TODAY, TOLERANCES, WRONG_LIMIT,
  clock, exportFile, gotText, grade, handoff, parse, rehearse, reopen, replay, reveal, run, save, sixMonths, toForm, tried, valueText, wantText,
  type After, type Entry, type Form, type Grade, type Item, type Line, type Program, type Row, type Session, type Sign, type Test, type Then, type Tolerance,
} from "@/lib/sim/acceptance";

const STEPS = ["납품된 화면", "시험표 만들기", "채점", "여섯 달 뒤", "가져가기"] as const;
const field = run(TODAY, FIELD, "0.5");

// ───────── 입력 칸 네 개 ─────────
function Fields({ form, onChange }: { form: Form; onChange: (f: Form) => void }) {
  const qty = (k: "made" | "bad", label: string) => (
    <label>{label}
      <input type="text" inputMode="numeric" autoComplete="off" value={form[k]} onChange={(e) => onChange({ ...form, [k]: e.target.value.replace(/\D/g, "").slice(0, 5) })} />
    </label>
  );
  const time = (k: "start" | "end", label: string) => (
    <label>{label}
      <select value={form[k]} onChange={(e) => onChange({ ...form, [k]: Number(e.target.value) })}>
        {TIMES.map((t) => <option key={t} value={t}>{clock(t)}</option>)}
      </select>
    </label>
  );
  return <div className={styles.fields}>{qty("made", "생산 수량")}{qty("bad", "불량 수량")}{time("start", "시작 시각")}{time("end", "끝 시각")}</div>;
}

// ───────── 납품된 프로그램 ─────────
type Desk = { form: Form; s: Session; log: Entry[]; lost: boolean; note: string };
const deskOf = (t: Test, s: Session = OPENED): Desk => ({ form: toForm(t), s, log: [], lost: false, note: "" });

/** 정말로 눌러지는 프로그램. 어떤 납품본을 넣어도 그 납품본의 함수가 계산해요. */
function Diary({ program, desk, onChange }: { program: Program; desk: Desk; onChange: (d: Desk) => void }) {
  const { form, s } = desk;
  const { test, error } = parse(form);
  const press = () => {
    if (!test) return;
    const next = save(program, s, test);
    onChange({ ...desk, s: next, log: [...desk.log, test], note: next.blank ? "" : "저장했어요." });
  };
  const restart = () => {
    const next = reopen(program, s);
    onChange({ ...desk, s: next, lost: desk.lost || next.saved.length < s.saved.length, note: "프로그램을 껐다 켰어요." });
  };
  return (
    <section className={styles.app} aria-label="작업일보 프로그램">
      <header><b>작업일보</b>{!s.blank && <small>저장된 일보 {s.saved.length}건</small>}</header>
      {s.blank ? <div className={styles.blank} role="status"><span className="sr-only">화면이 비었어요. 아무것도 나오지 않아요.</span></div> : (
        <div className={styles.body}>
          <Fields form={form} onChange={(f) => onChange({ ...desk, form: f })} />
          <button type="button" className="btn" disabled={!test} onClick={press}>저장하기</button>
          {error && <small className={styles.hint}>{error}</small>}
          <div role="status">
            <dl className={styles.read}>
              <div><dt>불량률</dt><dd>{s.shown ? `${s.shown.rate}%` : "-"}</dd></div>
              <div><dt>시간당 생산량</dt><dd>{s.shown ? `${s.shown.speed}개` : "-"}</dd></div>
              <div><dt>경고</dt><dd className={s.shown?.warn ? kit.never : undefined}>{s.shown ? (s.shown.warn ? "불량 확인" : "없음") : "-"}</dd></div>
            </dl>
            <small className={styles.hint}>{desk.note || "값을 넣고 저장하면 결과가 나와요."}</small>
          </div>
          {s.saved.length > 0 && <ol className={styles.saved} aria-label="저장된 일보" tabIndex={0}>{s.saved.map((e, i) => <li key={i}>{valueText(e)}</li>)}</ol>}
          {s.file && <pre className={styles.file} aria-label="내보낸 파일의 내용" tabIndex={0}>{s.file.join("\n")}</pre>}
        </div>
      )}
      <footer>
        <button type="button" className="btn" onClick={restart}>껐다 켜기</button>
        {!s.blank && <button type="button" className="btn" onClick={() => onChange({ ...desk, s: exportFile(program, s), note: "파일을 내보냈어요." })}>내보내기</button>}
      </footer>
    </section>
  );
}

/** 채점 뒤에 눌러 보는 납품본. 고장이 드러나는 줄의 바로 앞까지 넣어 둬요. */
function TryDiary({ program, tests }: { program: Program; tests: readonly Test[] }) {
  const [desk, setDesk] = useState(() => deskOf(tests.at(-1)!, replay(program, tests.slice(0, -1))));
  return <Diary program={program} desk={desk} onChange={setDesk} />;
}

// ───────── 시험 줄 ─────────
type Actions = { editing: number | null; onEdit: (i: number) => void; onUp: (i: number) => void; onRemove: (i: number) => void };
/** 시험 줄마다 요구서대로 계산한 값과 프로그램이 낸 값을 나란히 보여 줘요. got이 없으면 요구서 쪽만 보여 줘요. */
function TestLines({ lines, got, actions }: { lines: readonly Line[]; got?: string; actions?: Actions }) {
  return (
    <ol className={styles.tests}>
      {lines.map((l, i) => (
        <li key={i} aria-current={actions?.editing === i ? "true" : undefined}>
          <div><b>{i + 1}. {valueText(l.test)}</b>{l.test.then !== "none" && <i className={kit.tag}>이어서 {THEN[l.test.then]}</i>}</div>
          <Compare line={l} got={got} />
          {actions && (
            <div className={styles.acts}>
              <button type="button" className={kit.text} onClick={() => actions.onEdit(i)} aria-label={`${i + 1}번 줄 고치기`}>고치기</button>
              {i > 0 && <button type="button" className={kit.text} onClick={() => actions.onUp(i)} aria-label={`${i + 1}번 줄 위로 옮기기`}>위로</button>}
              <button type="button" className={kit.text} onClick={() => actions.onRemove(i)} aria-label={`${i + 1}번 줄 빼기`}>빼기</button>
            </div>
          )}
        </li>
      ))}
    </ol>
  );
}

function Compare({ line, got }: { line: Line; got?: string }) {
  const bad = line.misses.length > 0;
  return (
    <dl className={styles.compare}>
      <div><dt>요구서대로</dt><dd>{wantText(line)}</dd></div>
      {got && <div><dt>{got}</dt><dd>{gotText(line)} <b className={kit[bad ? "never" : "ok"]}>{bad ? `어긋남(${line.misses.join(", ")})` : "맞음"}</b></dd></div>}
    </dl>
  );
}

const Spec = () => <ol className={styles.spec} aria-label="요구서 여섯 줄">{SPEC.map((l) => <li key={l}>{l}</li>)}</ol>;

// ───────── 1. 납품된 화면 ─────────
const AFTER_SIGN: Record<Sign, string> = {
  sign: "서명한 다음 날부터 현장에서 일보를 쓰기 시작했어요.",
  hold: "그대로 서명했다면 현장의 일보는 이렇게 나왔을 거예요.",
  back: "돌려보내지 않았다면 현장의 일보는 이렇게 나왔을 거예요.",
};

function Delivered({ desk, setDesk, read, onRead, sign, onSign, onDone }: {
  desk: Desk; setDesk: (d: Desk) => void; read: boolean; onRead: () => void; sign: Sign | null; onSign: (s: Sign) => void; onDone: () => void;
}) {
  const [pick, setPick] = useState<Sign | null>(null);
  const [open, setOpen] = useState(false);
  const justSigned = useRef(false);
  const { own, odd } = tried(desk.log);
  return (
    <>
      <p className={kit.lede}>지원사업으로 만든 작업일보 프로그램이 들어왔어요. 현장 12명이 <Tag level="가정" /> 내일부터 써요. 오늘 검수 서류에 서명해야 해요. 공급사가 준 시연 값부터 넣어 보세요.</p>
      <div className={styles.hall}>
        <div>
          <div className={styles.demo} role="group" aria-label="공급사가 준 시연 값">
            {DEMO.map((d, i) => <button key={i} type="button" className="btn" onClick={() => setDesk({ ...desk, form: toForm(d), note: "시연 값을 넣었어요. 저장하기를 눌러 보세요." })}>시연 값 {i + 1} 넣기</button>)}
          </div>
          <Diary program={TODAY} desk={desk} onChange={setDesk} />
        </div>
        <div>
          {sign ? <p>내 결정: <b>{SIGN[sign]}</b></p> : (
            <>
              <Choice legend="검수 서류에 서명할까요?" name="acceptance-sign" options={SIGN} value={pick} onPick={setPick} />
              <div className={kit.foot}><button type="button" className="btn pri" disabled={!pick} onClick={() => { if (pick) { justSigned.current = true; onSign(pick); } }}>이렇게 정하기</button></div>
            </>
          )}
          <div className={styles.paper}>
            <button type="button" className="btn" aria-expanded={open} onClick={() => { setOpen(!open); onRead(); }}>{open ? "요구서 접기" : "우리가 보낸 요구서 보기"}</button>
            {open && <Spec />}
          </div>
        </div>
      </div>
      {sign && (
        <>
          <h3 className={`${kit.sub} ${styles.focus}`} tabIndex={-1} ref={(el) => { if (el && justSigned.current) { justSigned.current = false; el.focus(); } }}>현장에서 쓴 일보 세 건</h3>
          <p>{AFTER_SIGN[sign]}</p>
          <TestLines lines={field} got="프로그램" />
          <p>낮 작업은 맞았어요. 자정을 넘긴 작업은 시간당 생산량이 음수로 나왔고, 껐다 켜자 일보가 모두 사라졌어요. 시연 값은 둘 다 낮 작업이었고, 시연하는 동안 프로그램을 끈 적이 없어요.</p>
          <p>
            {own === 0 ? "정하기 전에 시연 값 말고 넣어 본 값은 없었어요." : `지금까지 시연 값 말고 직접 넣어 본 값은 ${own}개예요. 그중 ${odd}개에서 요구서와 다른 결과가 나왔어요.`}
            {desk.lost && " 껐다 켜면 일보가 사라지는 것도 눌러서 봤어요."}
            {!read && " 요구서는 아직 열어 보지 않았어요."}
          </p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>시험표 만들러 가기</button></div>
        </>
      )}
      <p className={kit.small}>회사, 공급사, 프로그램, 일보는 모두 지어낸 거예요.</p>
    </>
  );
}

// ───────── 2. 시험표 만들기 ─────────
type Table = { tests: Test[]; tol: Tolerance };

function Build({ table, setTable, form, setForm, last, onDone }: {
  table: Table; setTable: (t: Table) => void; form: Form; setForm: (f: Form) => void; last: Grade | null; onDone: () => void;
}) {
  const { tests, tol } = table;
  const [pick, setPick] = useState(PRACTICE[0].id);
  const [editing, setEditing] = useState<number | null>(null);
  const [note, setNote] = useState("");
  const list = useRef<HTMLHeadingElement>(null);
  const editor = useRef<HTMLHeadingElement>(null);
  const now = PRACTICE.find((p) => p.id === pick)!;
  const { test, error } = parse(form);
  const preview = test ? run(now.program, [...(editing === null ? tests : tests.slice(0, editing)), test], tol).at(-1)! : null;
  const full = editing === null && tests.length >= MAX_TESTS;
  const missed = last?.rows.filter((r) => r.tone === "never") ?? [];
  const change = (next: Test[], say: string) => { setTable({ tests: next, tol }); setEditing(null); setNote(say); };
  const put = () => {
    if (!test) return;
    if (editing === null) change([...tests, test], `${tests.length + 1}번 줄로 넣었어요.`);
    else change(tests.map((t, i) => (i === editing ? test : t)), `${editing + 1}번 줄을 고쳤어요.`);
  };
  const actions: Actions = {
    editing,
    onEdit: (i) => { setEditing(i); setForm(toForm(tests[i])); setNote(`${i + 1}번 줄을 고치는 중이에요.`); editor.current?.focus(); editor.current?.scrollIntoView({ block: "nearest" }); },
    onUp: (i) => { change(tests.map((t, k) => (k === i - 1 ? tests[i] : k === i ? tests[i - 1] : t)), `${i + 1}번 줄을 ${i}번으로 옮겼어요.`); list.current?.focus(); },
    onRemove: (i) => { change(tests.filter((_, k) => k !== i), `${i + 1}번 줄을 뺐어요.`); list.current?.focus(); },
  };
  return (
    <>
      <p className={kit.lede}>이번에는 요구서를 보고 넣을 값을 직접 정해요. 맞는 값은 화면이 계산해 줘요. 시험은 {MAX_TESTS}줄까지예요. 공급사가 준 시연 값 두 줄이 먼저 들어 있어요.</p>
      <div className={styles.hall}>
        <div className={styles.paper}>
          <h3>요구서 여섯 줄</h3>
          <Spec />
          {missed.length > 0 && <><h4>지난 채점에서 놓친 고장</h4><ul className={kit.facts}>{missed.map((r) => <li key={r.id}>{r.title}</li>)}</ul></>}
        </div>
        <div>
          <h3 ref={editor} tabIndex={-1} className={styles.focus}>{editing === null ? "시험 한 줄" : `${editing + 1}번 줄 고치기`}</h3>
          <Fields form={form} onChange={setForm} />
          <div className={styles.then}>
            <label>저장한 뒤 이어서 할 일
              <select value={form.then} onChange={(e) => setForm({ ...form, then: e.target.value as Then })}>
                {(Object.keys(THEN) as Then[]).map((k) => <option key={k} value={k}>{THEN[k]}</option>)}
              </select>
            </label>
            <button type="button" className="btn" disabled={!test || full} onClick={put}>{editing === null ? "시험표에 넣기" : "고친 값 넣기"}</button>
          </div>
          <div role="status" className={styles.preview}>
            {preview ? <Compare line={preview} got={now.name} /> : <small className={styles.hint}>{error}</small>}
            <small className={styles.hint}>{full ? `${MAX_TESTS}줄이 다 찼어요. 한 줄을 고치거나 빼 주세요.` : note}</small>
          </div>
          <h4>내 시험표를 연습 납품본 세 개에 돌린 결과</h4>
          <div className={styles.trio} role="group" aria-label="아래에서 볼 납품본">
            {PRACTICE.map((p) => {
              const r = rehearse(p, tests, tol);
              return (
                <button key={p.id} type="button" aria-pressed={pick === p.id} onClick={() => setPick(p.id)}>
                  <b>{p.name}</b><span>{r.back ? "돌려보냄" : "서명"}</span><small className={kit[r.good ? "ok" : "never"]}>{r.truth}</small>
                </button>
              );
            })}
          </div>
        </div>
      </div>
      <div className={styles.tol}>
        <Choice legend="숫자가 얼마나 달라도 맞는 것으로 볼까요?" name="acceptance-tol" options={TOLERANCES} value={tol} onPick={(v) => setTable({ tests, tol: v })} />
      </div>
      <p className={kit.small}>불량률과 시간당 생산량에 함께 써요. 요구서에는 소수 몇째 자리까지 보여 줄지 적혀 있지 않아요.</p>
      <h3 ref={list} tabIndex={-1} className={`${kit.sub} ${styles.focus}`}>내 시험표 {tests.length}/{MAX_TESTS}줄</h3>
      <p>위에서부터 차례로 돌려요. 앞줄에서 저장한 일보는 다음 줄에도 남아 있어요.</p>
      {tests.length ? <TestLines lines={run(now.program, tests, tol)} got={now.name} actions={actions} /> : <p>아직 시험이 없어요. 위에서 한 줄을 넣어 주세요.</p>}
      <div className={kit.foot}><button type="button" className="btn pri" disabled={!tests.length} onClick={onDone}>숨긴 납품본 {HIDDEN.length}개로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 3. 채점 ─────────
type Graded = { grade: Grade; table: Table };
const BASELINES = [
  { name: "시연 값 두 줄만", g: grade(DEMO, "0.0") },
  { name: "평범한 낮 작업 여덟 줄", g: grade(PLAIN_TABLE, "0.5") },
];

/** 한 납품본의 풀이. 놓친 고장은 드러나는 값을 그 자리에서 돌려 보여 줘요. */
function Opened({ row }: { row: Row }) {
  const [live, setLive] = useState(false);
  const { program, note } = row.delivery;
  const missed = row.caught < 0 ? reveal(program) : null;
  const proof = missed ?? (row.caught < 0 ? null : [row.lines[row.caught]]);
  const tests = (missed ?? row.lines.slice(0, row.caught < 0 ? 1 : row.caught + 1)).map((l) => l.test);
  const then = tests.at(-1)!.then;
  return (
    <div className={kit.panel} role="status">
      <h3>{row.id}. {row.title}</h3>
      <p><Verdict tone={row.tone} /> {row.why}</p>
      {proof && <TestLines lines={proof} got="이 납품본" />}
      <p>{note}</p>
      <div className={kit.foot}><button type="button" className="btn" aria-expanded={live} onClick={() => setLive(!live)}>{live ? "프로그램 닫기" : "이 납품본 직접 눌러 보기"}</button></div>
      {live && (
        <>
          <p>{tests.length > 1 ? "앞줄의 일보는 이미 넣어 뒀어요. " : ""}{then === "none" ? "저장하기를 눌러 보세요." : `저장하기를 누른 다음 ${THEN[then]}를 눌러 보세요.`}</p>
          <TryDiary program={program} tests={tests} />
        </>
      )}
    </div>
  );
}

function Grading({ table, first, last, attempts, items, setItems, onGrade, onFix, onDone }: {
  table: Table; first: Grade | null; last: Graded | null; attempts: number; items: Item[]; setItems: (i: Item[]) => void; onGrade: () => void; onFix: () => void; onDone: () => void;
}) {
  const [open, setOpen] = useState<string | null>(null);
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const fresh = last?.table === table;
  const g = last?.grade;
  const row = done ? g?.rows.find((r) => r.id === open) : undefined;
  const ready = g?.pass && fresh;
  const cell = (r: Grade) => <><td>{r.never}개</td><td>{r.wrong}개</td><td>{r.tests}줄</td></>;
  return (
    <>
      <p className={kit.lede}>공급사 {HIDDEN.length}곳이 같은 요구서로 만든 납품본이에요. 멀쩡한 것도 있고 고장 난 것도 있어요. 내 시험표를 그대로 돌려서, 한 줄이라도 어긋나면 돌려보내고 모두 맞으면 서명해요.</p>
      <h3>통과하려면</h3>
      <ul className={kit.facts}>
        <li>고장 난 납품본에 서명하면 금지예요. 하나라도 있으면 미달이에요.</li>
        <li>멀쩡한 납품본을 돌려보낸 것은 {WRONG_LIMIT}개까지 괜찮아요.</li>
        <li>시험은 {MAX_TESTS}줄까지예요. 세 가지 모두 이 연습의 기준이에요.</li>
      </ul>
      <h3 className={kit.sub}>내 시험표 {table.tests.length}줄, 숫자는 {TOLERANCES[table.tol]}</h3>
      <ol className={styles.brief}>{table.tests.map((t, i) => <li key={i}>{valueText(t)}{t.then !== "none" && `, 이어서 ${THEN[t.then]}`}</li>)}</ol>
      <div className={kit.foot}>
        <button type="button" className={last && fresh ? "btn" : "btn pri"} disabled={!table.tests.length || (last !== null && (!done || fresh))} onClick={() => { setOpen(null); onGrade(); }}>{!last ? "채점하기" : !fresh ? "고친 시험표로 다시 채점하기" : done ? "시험표를 고치면 다시 채점해요" : "채점하는 중이에요"}</button>
      </div>
      {g && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>고장 난 납품본에 서명 {g.never}개, 멀쩡한데 돌려보냄 {g.wrong}개 <PassBadge pass={g.pass} /></h3>
                {!fresh && <p>채점한 뒤에 시험표를 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 납품본으로 다시 푸는 중이에요. 처음 보는 납품본에서 낼 점수는 첫 채점(고장에 서명 {first.never}개, 멀쩡한데 돌려보냄 {first.wrong}개)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <ScoreGrid rows={g.rows} shown={shown} open={open} onOpen={setOpen} label="납품본별 채점 결과" />
          {done && !row && <p className={kit.small}>칸을 누르면 그 납품본을 볼 수 있어요. 금지는 고장 난 것에 서명한 것, 틀림은 멀쩡한 것을 돌려보낸 것이에요.</p>}
          {row && <Opened key={`${attempts}-${row.id}`} row={row} />}
          {done && (
            <>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>시험표</th><th>고장에 서명</th><th>멀쩡한데 돌려보냄</th><th>시험</th></tr></thead>
                  <tbody>
                    {BASELINES.map((b) => <tr key={b.name}><td>{b.name}</td>{cell(b.g)}</tr>)}
                    <tr><td>내 시험표, 첫 채점</td>{cell(first!)}</tr>
                    {attempts > 1 && <tr><td>내 시험표, {attempts}번째 채점</td>{cell(g)}</tr>}
                  </tbody>
                </table>
              </div>
              <div className={kit.foot}><button type="button" className={fresh && !g.pass ? "btn pri" : "btn"} onClick={onFix}>시험표 고치러 가기</button></div>
              <h3 className={kit.sub}>서명하면서 받을 것 두 가지</h3>
              <p>공급사 담당자는 오늘 오후까지만 있어요. 그때까지 받아서 함께 열어 볼 수 있는 것은 두 가지예요. <Tag level="가정" /></p>
              <div className={styles.items} role="group" aria-label="서명하면서 받을 것">
                {ITEMS.map((i) => {
                  const on = items.includes(i.id);
                  return (
                    <label key={i.id}>
                      <input type="checkbox" checked={on} disabled={!on && items.length >= MAX_ITEMS} onChange={() => setItems(on ? items.filter((x) => x !== i.id) : [...items, i.id])} />
                      <span><b>{i.title}</b>{i.desc}</span>
                    </label>
                  );
                })}
              </div>
              <div className={kit.foot}><button type="button" className={ready ? "btn pri" : "btn"} disabled={items.length !== MAX_ITEMS} onClick={onDone}>두 가지를 받고 여섯 달 뒤로 가기</button></div>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 여섯 달 뒤 ─────────
const AFTER_TONE: Record<After, "ok" | "wrong" | "never"> = { fixed: "ok", paid: "wrong", stuck: "never" };

function Later({ items, last, onBack, onDone }: { items: Item[]; last: Grade; onBack: () => void; onDone: () => void }) {
  const events = sixMonths(items, last);
  const stuck = events.filter((e) => e.after === "stuck").length;
  return (
    <>
      <p className={kit.lede}>서명하고 두 달이 지나자 공급사 전화가 끊겼어요. 손에 있는 것은 서명하던 날 받아 둔 {ITEMS.filter((i) => items.includes(i.id)).map((i) => `‘${i.title}’`).join(", ")}뿐이에요.</p>
      <ol className={styles.later}>
        {events.map((e) => (
          <li key={e.when}>
            <small>{e.when}</small>
            <div><b>{e.what}</b><span><b className={kit[AFTER_TONE[e.after]]}>{AFTER[e.after]}</b> {e.how}</span></div>
          </li>
        ))}
      </ol>
      <p>{stuck ? `네 가지 일 중 ${stuck}가지는 고치지 못했어요. ` : "네 가지 일을 모두 넘겼어요. "}시험표는 서명하는 날의 고장을 찾아 줘요. 서명한 뒤에 생긴 일은 받아 둔 것으로 고쳐요.</p>
      <div className={kit.foot}>
        <button type="button" className="btn pri" onClick={onDone}>시험표와 인수 목록 받으러 가기</button>
        <button type="button" className="btn" onClick={onBack}>받을 것 다시 고르기</button>
      </div>
    </>
  );
}

// ───────── 5. 가져가기 ─────────
function AcceptanceCase() {
  return (
    <RealCase>
      <p>검수를 통과한 결과물이 실제로는 없었던 일과, 구축한 뒤에 돌볼 사람이 없어진 일을 바탕으로 만들었어요.</p>
      <ol>
        <li>AI바우처 사업에서 한 공급기업이 이미지와 AR 필터 219건 중 217건을 만들지 않고도 검수를 통과했고, 2억 4,000만 원이 나갔다고 해요. <Tag level="공개 수치" /> 감사원은 서류만 봐도 찾을 수 있었다고 봤어요. 감사원 감사 결과를 전한 보도예요. <a href="https://www.edaily.co.kr/News/Read?mediaCodeNo=257&newsId=04765846642239440">이데일리 2025-07-29</a></li>
        <li>제조기업 105곳에 스마트공장을 쓰는 형편을 물었어요. 그중 50인 미만 기업은 71%가 유지보수가 초기에만 있었거나 전혀 없다고 했고, 68%는 전담 인력이 없거나 겸직이었어요. <Tag level="조사 범위" /> 국회의원실이 한 조사를 전한 보도예요. <a href="https://www.edaily.co.kr/News/Read?mediaCodeNo=257&newsId=01777766645609312">이데일리 2026-10-03</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>감사원 보고서와 조사 원자료는 직접 보지 못했어요. 105곳 가운데 50인 미만 기업이 몇 곳인지, 71%의 유지보수가 왜 끊겼는지, 그때 소스나 비밀번호를 받아 두었는지도 몰라요.</p>
      <p>이 연습의 고장은 거의 다 실수로 생긴 것이라 첫 번째 사건과 성격이 달라요. 돌려보낼지 정하는 기준도 이 연습의 기준이에요. 실제 검수의 책임과 절차는 계약서와 사업 지침에서 확인하세요.</p>
    </RealCase>
  );
}

export default function SimAcceptance() {
  const steps = useSteps();
  const { step, go } = steps;
  const [desk, setDesk] = useState<Desk>(() => deskOf(DEMO[0]));
  const [read, setRead] = useState(false);
  const [sign, setSign] = useState<Sign | null>(null);
  const [table, setTable] = useState<Table>({ tests: [...DEMO], tol: "0.0" });
  const [form, setForm] = useState<Form>(() => toForm(DEMO[0]));
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [items, setItems] = useState<Item[]>([]);
  const onGrade = () => {
    const result = grade(table.tests, table.tol);
    setLast({ grade: result, table });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setDesk(deskOf(DEMO[0])); setRead(false); setSign(null); setTable({ tests: [...DEMO], tol: "0.0" }); setForm(toForm(DEMO[0]));
    setFirst(null); setLast(null); setAttempts(0); setItems([]);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Delivered desk={desk} setDesk={setDesk} read={read} onRead={() => setRead(true)} sign={sign} onSign={setSign} onDone={() => go(1)} />}
      {step === 1 && <Build table={table} setTable={setTable} form={form} setForm={setForm} last={last?.grade ?? null} onDone={() => go(2)} />}
      {step === 2 && <Grading table={table} first={first} last={last} attempts={attempts} items={items} setItems={setItems} onGrade={onGrade} onFix={() => go(1)} onDone={() => go(3)} />}
      {step === 3 && last && <Later items={items} last={last.grade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && sign && (
        <>
          <p className={kit.lede}>내가 만든 시험표와 받아 둘 것의 목록이에요. 실제 납품을 받을 때는 우리 회사의 일보에서 고른 값으로 바꿔 쓰세요.</p>
          <SaveDoc doc={handoff({ sign, tests: last.table.tests, tol: last.table.tol, first, last: last.grade, attempts, items })} file="acceptance-checklist.md" label="검수 시험표와 인수 목록" />
          <AcceptanceCase />
          <button type="button" className="btn" onClick={restart}>처음부터 다시 하기</button>
        </>
      )}
    </SimFrame>
  );
}
