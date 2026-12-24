"use client";

import { Fragment, useId, useState, type ReactNode } from "react";
import styles from "./SimReportNumber.module.css";
import { Cards, Choice, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, kit, useReveal, useSteps, type Tone } from "./SimKit";
import {
  ACTS, EASY, HIDDEN, KINDS, MAX_LOST, NEXT, PAGE_SIZE, PASS, SLOTS, STATES, TABLE,
  answerOf, change, choices, chosen, classify, factList, grade, handoff, judgeItem, kindCount, pieceText, rowOf, slotKeys, solvedBy,
  type Act, type Answer, type Answers, type Check, type Gap, type Grade, type Item, type Judgement, type Kind, type Picks, type Result, type Row, type Slot, type State,
} from "@/lib/sim/report-number";

const STEPS = ["성과표", "출처 열기", "문장 고치기", "심사", "가져가기"] as const;
const kindKeys = Object.keys(KINDS) as Kind[];
const stateKeys = Object.keys(STATES) as State[];
const FLAG: Record<State, string> = { strong: "센 말", missing: "빠짐", fit: "맞음" };
const COLOR: Record<State, string> = { strong: kit.never, missing: kit.wrong, fit: kit.ok };
const tone = (r: Result): Tone => (r.ok ? "ok" : r.critical ? "never" : "wrong");
type Toggle = (id: string) => void;

/** 보고서 첫 쪽에 들어간 숫자 */
function FrontPage({ picked }: { picked: string[] }) {
  return (
    <section className={styles.front} aria-label="보고서 첫 쪽">
      <h3>보고서 첫 쪽</h3>
      <ol>
        {Array.from({ length: PAGE_SIZE }, (_, i) => {
          const r = picked[i] ? rowOf(picked[i]) : null;
          return <li key={i}>{r ? <><b>{r.big}</b>{r.name}</> : <span>빈칸</span>}</li>;
        })}
      </ol>
    </section>
  );
}

// ───────── 1. 성과표 ─────────
function Board({ picked, onToggle, onDone }: { picked: string[]; onToggle: Toggle; onDone: () => void }) {
  const full = picked.length >= PAGE_SIZE;
  return (
    <>
      <p className={kit.lede}>공급사가 성과표를 보내왔어요. 경영평가 보고서 첫 쪽에 실을 숫자를 세 개 골라 보세요.</p>
      <ul className={styles.board}>
        {TABLE.map((r, i) => {
          const on = picked.includes(r.id);
          return (
            <li key={r.id}>
              <button type="button" aria-pressed={on} disabled={full && !on} onClick={() => onToggle(r.id)}>
                <b className={styles.big}>{r.big}</b>
                <span>{r.name}<sup>{i + 1})</sup></span>
                <small>{on ? "보고서에 넣음" : ""}</small>
              </button>
            </li>
          );
        })}
      </ul>
      <p className={kit.small}>1)~8) 각주는 표 뒤 붙임에 있어요. 다음 화면에서 열어 봐요.</p>
      <FrontPage picked={picked} />
      <p role="status">{full ? "세 칸을 채웠어요. 바꾸려면 고른 숫자를 다시 눌러 빼세요." : `${PAGE_SIZE - picked.length}칸 남았어요.`}</p>
      <div className={kit.foot}>
        <button type="button" className="btn pri" disabled={!full} onClick={onDone}>고른 숫자의 각주 열러 가기</button>
      </div>
      <p className={kit.small}>B공단은 지사 41곳에 직원 3,100명 <Tag level="가정" />인 가상 기관이에요. 공급사와 숫자, 각주는 모두 지어냈어요.</p>
    </>
  );
}

// ───────── 2. 출처 열기 ─────────
function Footnote({ row, solved }: { row: Row; solved: boolean }) {
  const at = row.foot.indexOf(row.clue);
  return (
    <p className={styles.foot}>
      {TABLE.indexOf(row) + 1}) {solved ? <>{row.foot.slice(0, at)}<mark>{row.clue}</mark>{row.foot.slice(at + row.clue.length)}</> : row.foot}
    </p>
  );
}

function Source({ row, open, onOpen, tries, onGuess, on, full, onToggle }: {
  row: Row; open: boolean; onOpen: () => void; tries: Kind[]; onGuess: (k: Kind) => void; on: boolean; full: boolean; onToggle: () => void;
}) {
  const last = tries.at(-1);
  const result = last && classify(row, last);
  const solved = result?.ok === true;
  return (
    <li className={styles.source}>
      <div className={styles.number}>
        <b className={styles.big}>{row.big}</b>
        <span>{row.name}</span>
        {solved && <i className={styles.stamp}>{KINDS[row.fact.kind!]}</i>}
      </div>
      <div>
        <button type="button" className="btn" aria-expanded={open} onClick={onOpen}>{open ? "각주 접기" : "각주 열기"}<span className="sr-only">: {row.name}</span></button>
        {open && (
          <>
            <Footnote row={row} solved={solved} />
            <div className={kit.answers} role="group" aria-label={`${row.name} 숫자의 성격`}>
              {kindKeys.map((k) => (
                <button key={k} type="button" className="btn" disabled={solved} aria-pressed={last === k} onClick={() => onGuess(k)}>{KINDS[k]}</button>
              ))}
            </div>
            <div role="status">
              {result && <p><b className={solved ? kit.ok : kit.wrong}>{solved ? "맞음" : "다시"}</b> {result.why}</p>}
            </div>
            {solved && (
              <>
                <dl className={styles.facts}>
                  {factList(row.fact).map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}
                </dl>
                <button type="button" className={kit.text} disabled={full && !on} onClick={onToggle}>
                  {on ? "보고서에서 빼기" : full ? "보고서 세 칸이 찼어요" : "보고서에 넣기"}
                </button>
              </>
            )}
          </>
        )}
      </div>
    </li>
  );
}

function Sources({ before, picked, onToggle, opened, setOpened, tries, setTries, onDone }: {
  before: string[]; picked: string[]; onToggle: Toggle; opened: string[]; setOpened: (v: string[]) => void;
  tries: Record<string, Kind[]>; setTries: (v: Record<string, Kind[]>) => void; onDone: () => void;
}) {
  const solved = (id: string) => tries[id]?.at(-1) === rowOf(id).fact.kind;
  const rest = TABLE.map((r) => r.id).filter((id) => !before.includes(id));
  const left = TABLE.filter((r) => !solved(r.id)).length;
  const full = picked.length >= PAGE_SIZE;
  const list = (ids: string[]) => (
    <ul className={styles.sources}>
      {ids.map((id) => (
        <Source key={id} row={rowOf(id)} open={opened.includes(id)} onOpen={() => setOpened(opened.includes(id) ? opened.filter((x) => x !== id) : [...opened, id])}
          tries={tries[id] ?? []} onGuess={(k) => setTries({ ...tries, [id]: [...(tries[id] ?? []), k] })}
          on={picked.includes(id)} full={full} onToggle={() => onToggle(id)} />
      ))}
    </ul>
  );
  return (
    <>
      <p className={kit.lede}>각주를 열고 무엇을 센 숫자인지 골라 보세요. 각주의 ‘당사’는 공급사, ‘귀 공단’은 B공단이에요.</p>
      <h3>처음 고른 숫자</h3>
      {list(before)}
      <p role="status" className={styles.tally}>
        {before.every(solved) && <>처음 고른 세 개는 <b>{kindCount(before)}</b>예요. 평소 업무에서 잰 숫자는 {before.filter((id) => rowOf(id).fact.kind === "measured").length}개예요.</>}
      </p>
      <h3 className={kit.sub}>나머지 숫자</h3>
      {list(rest)}
      <FrontPage picked={picked} />
      <p role="status">
        {left > 0 ? `아직 나누지 않은 숫자가 ${left}개 있어요.` : !full ? "보고서에 빈칸이 있어요. 넣을 숫자를 골라 주세요." : "여덟 개를 모두 나눴어요. 보고서에 넣을 숫자를 바꾸고 싶으면 위에서 빼고 넣어요."}
      </p>
      <div className={kit.foot}>
        <button type="button" className="btn pri" disabled={left > 0 || !full} onClick={onDone}>고른 숫자로 문장 쓰러 가기</button>
      </div>
    </>
  );
}

// ───────── 문장과 조각. 고치기와 심사가 함께 써요 ─────────
function Sentence({ item, picks, checks, open, onOpen, out }: {
  item: Item; picks: Picks; checks?: Check[]; open?: Slot; onOpen?: (s: Slot) => void; out?: boolean;
}) {
  return (
    <p className={styles.sentence} data-out={out || undefined}>
      {slotKeys.map((s) => {
        const text = pieceText(item, picks, s);
        const state = checks?.find((c) => c.slot === s)?.state;
        if (!text && !onOpen && state !== "missing") return null;
        const body = <>{text ?? `+ ${SLOTS[s].name}`}{state && state !== "fit" && <small className={COLOR[state]}>{FLAG[state]}</small>}</>;
        return (
          <Fragment key={s}>
            {onOpen ? (
              // 긴 조각이 줄을 넘어 이어지도록 button 대신 span을 써요.
              <span role="button" tabIndex={0} aria-pressed={open === s} data-state={state} data-empty={!text || undefined} onClick={() => onOpen(s)}
                onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onOpen(s); } }}>{body}</span>
            ) : <span data-state={state} data-empty={!text || undefined}>{body}</span>}{" "}
          </Fragment>
        );
      })}
    </p>
  );
}

/** onPick이 없으면 읽기만 해요. children은 문장과 고를 말 사이에 들어가요. */
function Editor({ item, picks, onPick, checks, out, children }: {
  item: Item; picks: Picks; onPick?: (p: Picks) => void; checks?: Check[]; out?: boolean; children?: ReactNode;
}) {
  const name = useId();
  const [slot, setSlot] = useState<Slot>("what");
  const check = checks?.find((c) => c.slot === slot);
  const options = choices(item, slot);
  const now = chosen(picks, slot);
  return (
    <>
      <Sentence item={item} picks={picks} checks={checks} out={out} open={slot} onOpen={onPick && setSlot} />
      {children}
      {onPick && (
        <div className={styles.options}>
          {slot === "limits" ? (
            <fieldset className={kit.choice}>
              <legend>{SLOTS.limits.ask}</legend>
              {Object.entries(options).map(([k, text]) => (
                <label key={k}>
                  <input type="checkbox" checked={now.includes(k)} onChange={() => onPick(change(picks, slot, k))} />
                  <span>{text}</span>
                </label>
              ))}
            </fieldset>
          ) : <Choice legend={SLOTS[slot].ask} name={`${name}-${slot}`} options={options} value={now[0]} onPick={(k) => onPick(change(picks, slot, k))} />}
          {check && <p role="status"><b className={COLOR[check.state]}>{FLAG[check.state]}</b> {check.why}</p>}
        </div>
      )}
    </>
  );
}

// ───────── 3. 문장 고치기 ─────────
/** 문장의 세기. 어긋난 조각이 많을수록 가운데에서 멀어져요. */
function Scale({ j }: { j: Judgement }) {
  const n = j.checks.filter((c) => c.state === j.state).length;
  const at = { strong: 66 + n * 6, fit: 50, missing: 34 - n * 6 }[j.state];
  return (
    <div className={styles.scale}>
      <div className={styles.track} aria-hidden="true"><i style={{ left: `${at}%` }} /></div>
      <div className={styles.zones} aria-hidden="true">
        {stateKeys.map((s) => <span key={s} className={s === j.state ? COLOR[s] : undefined}>{STATES[s]}</span>)}
      </div>
      <p className="sr-only" role="status">{`문장의 세기: ${STATES[j.state]}`}</p>
    </div>
  );
}

function Fix({ picked, edits, onEdit, onDone }: { picked: string[]; edits: Record<string, Picks>; onEdit: (id: string, p: Picks) => void; onDone: () => void }) {
  const [at, setAt] = useState(0);
  const picksOf = (r: Row) => edits[r.id] ?? r.draft;
  const rows = picked.map(rowOf);
  const judged = rows.map((r) => judgeItem(r, picksOf(r)));
  const fits = judged.filter((j) => j.state === "fit").length;
  const all = fits === rows.length;
  const row = rows[at];
  return (
    <>
      <p className={kit.lede}>공급사가 숫자마다 문장을 써 왔어요. 문장에서 바꿀 조각을 누르고, 각주와 맞는 말로 고쳐 보세요.</p>
      <div className={styles.tabs} role="group" aria-label="고칠 문장">
        {rows.map((r, i) => (
          <button key={r.id} type="button" className="btn" aria-pressed={i === at} onClick={() => setAt(i)}>
            <span>{r.name}<small className={COLOR[judged[i].state]}>{STATES[judged[i].state]}</small></span>
          </button>
        ))}
      </div>
      <div className={`${kit.panel} ${styles.card}`}>
        <Editor key={row.id} item={row} picks={picksOf(row)} onPick={(p) => onEdit(row.id, p)} checks={judged[at].checks}>
          <Scale j={judged[at]} />
          <Footnote row={row} solved />
        </Editor>
      </div>
      <p role="status">세 문장 가운데 {fits}개가 자료와 맞아요.{all ? "" : " 고치지 않은 문장은 문서에 남은 일로 적혀요."}</p>
      <div className={kit.foot}>
        <button type="button" className={all ? "btn" : "btn pri"} onClick={() => setAt((at + 1) % rows.length)}>다음 문장</button>
        <button type="button" className={all ? "btn pri" : "btn"} onClick={onDone}>심사 받으러 가기</button>
      </div>
      <p className={kit.small}>이 연습의 기준이에요. 각주에 적힌 기간, 표본, 성격, 낸 곳, 한계를 문장에도 적어요. 각주에 없는 말은 더하지 않아요.</p>
    </>
  );
}

// ───────── 4. 심사 ─────────
function Hearing({ item, answer, onAnswer, graded }: { item: Item; answer: Answer; onAnswer: (a: Answer) => void; graded?: Result }) {
  const same = graded?.answer === answer;
  const editing = answer.act === "fix";
  return (
    <div className={`${kit.panel} ${styles.card}`}>
      <h3>{item.id}번 {item.name}</h3>
      <Editor item={item} picks={editing ? answer.picks : item.draft} onPick={editing ? (picks) => onAnswer({ ...answer, picks }) : undefined}
        checks={same ? graded?.checks : undefined} out={answer.act === "drop"}>
        <p className={styles.foot}>각주: {item.foot}</p>
        <div className={kit.answers} role="group" aria-label="이 문장을 어떻게 할까요?">
          {(Object.keys(ACTS) as Act[]).map((a) => (
            <button key={a} type="button" className="btn" aria-pressed={answer.act === a} onClick={() => { if (a !== answer.act) onAnswer({ ...answer, act: a }); }}>{ACTS[a]}</button>
          ))}
        </div>
      </Editor>
      {graded && (
        <div role="status" className={kit.verdict}>
          {same ? <><p><Verdict tone={tone(graded)} /> {graded.why}</p><p>{item.note}</p></> : <p>답을 바꿨어요. 다시 심사를 받으면 결과가 나와요.</p>}
        </div>
      )}
    </div>
  );
}

type Graded = { result: Grade; answers: Answers };

function Review({ answers, onAnswer, at, setAt, first, last, attempts, onGrade, onDone }: {
  answers: Answers; onAnswer: (id: string, a: Answer) => void; at: number; setAt: (n: number) => void;
  first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const criteria = (
    <p>
      통과하려면 금지 위반이 없고, {HIDDEN.length}문장 가운데 {PASS}문장 이상 맞아야 해요. 쓸 수 있는 숫자를 버리는 것은 {MAX_LOST}개까지예요.
      {" "}금지 위반은 전망이나 시험 결과를 실제 성과로 싣는 거예요.
    </p>
  );

  if (!last || !first) {
    const item = HIDDEN[at];
    const answer = answerOf(answers, item);
    return (
      <>
        <p className={kit.lede}>심사위원이 다른 부서의 성과 문장 {HIDDEN.length}개를 들고 왔어요. 각주와 견줘 보고 하나씩 정하세요. 맞았는지는 다 정한 뒤에 알려 줘요.</p>
        {criteria}
        <Hearing key={item.id} item={item} answer={answer} onAnswer={(a) => onAnswer(item.id, a)} />
        <div className={kit.foot}>
          <button type="button" className="btn" disabled={at === 0} onClick={() => setAt(at - 1)}>이전 문장</button>
          {at < HIDDEN.length - 1
            ? <button type="button" className="btn pri" disabled={!answer.act} onClick={() => setAt(at + 1)}>다음 문장</button>
            : <button type="button" className="btn pri" disabled={!answer.act} onClick={onGrade}>심사 결과 보기</button>}
          <span className={styles.count} role="status">{HIDDEN.length}문장 가운데 {at + 1}번째</span>
        </div>
      </>
    );
  }

  const { result } = last;
  const stale = last.answers !== answers;
  const ready = result.pass && !stale;
  const picked = done ? result.rows.find((r) => r.item.id === open) : undefined;
  const compare = [
    ...EASY.map((e) => ({ name: e.name, g: grade(e.answers) })),
    { name: "내 첫 심사", g: first },
    ...(attempts > 1 ? [{ name: `내 ${attempts}번째 심사`, g: result }] : []),
  ];
  return (
    <>
      {criteria}
      <section className={kit.result} aria-label="심사 결과">
        <div role="status">
          {done && (
            <>
              <h3>{HIDDEN.length}문장 가운데 {result.correct}문장 맞음, 금지 위반 {result.critical}건, 버린 숫자 {result.lost}개 <PassBadge pass={result.pass} /></h3>
              {stale && <p>심사 뒤에 답을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
              {!result.pass && !stale && <p>금지나 틀림 칸을 눌러 이유를 보고 답을 고쳐 보세요.</p>}
              {attempts > 1 && <p>이제는 한 번 본 문장으로 다시 푸는 중이에요. 새 문장을 만났을 때의 점수는 첫 심사({first.correct}문장, 금지 {first.critical}건)에 더 가까워요.</p>}
            </>
          )}
        </div>
        <ScoreGrid label="문장별 심사 결과" shown={shown} open={open} onOpen={setOpen} rows={result.rows.map((r) => ({ id: r.item.id, title: r.item.name, tone: tone(r) }))} />
        {picked && <Hearing key={picked.item.id} item={picked.item} answer={answerOf(answers, picked.item)} onAnswer={(a) => onAnswer(picked.item.id, a)} graded={picked} />}
        <div className={kit.foot}>
          <button type="button" className={ready ? "btn" : "btn pri"} disabled={!done || !stale} onClick={() => { setOpen(null); onGrade(); }}>고친 답으로 다시 심사받기</button>
          <button type="button" className={ready ? "btn pri" : "btn"} disabled={!done} onClick={onDone}>다음에 잴 것 정하러 가기</button>
        </div>
        {done && (
          <div className="table-wrap">
            <table>
              <thead><tr><th>방법</th><th>맞음</th><th>금지</th><th>버린 숫자</th></tr></thead>
              <tbody>{compare.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.correct}/{HIDDEN.length}</td><td>{c.g.critical}건</td><td>{c.g.lost}개</td></tr>)}</tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}

// ───────── 5. 가져가기 ─────────
function NumberCase() {
  return (
    <RealCase>
      <p>아래 숫자들이 틀렸다는 뜻은 아니에요. 말해 주는 것이 서로 달라요.</p>
      <ol>
        <li><b>전망.</b> 고용노동부 근로감독 AI의 조사 시간 29.4% 단축은 근로감독관 390명을 조사해 얻은 전망이에요. 이 숫자를 소개한 삼성SDS와 ITWorld·CIO의 자료도 전망이라고 적었어요. 근거가 된 자체평가 보고서의 원문은 찾지 못했어요.</li>
        <li><b>누른 비율.</b> 행정안전부 AI정부24의 신청 전환율 54.9%는 신청 버튼을 누른 비율이에요. 신청을 끝낸 비율은 이 숫자로 알 수 없어요. <a href="https://nocutnews.co.kr/news/6540731">노컷뉴스</a></li>
        <li><b>이용 대상.</b> 경기도교육청 지원이의 교직원 15만 명, 학생과 학부모 404만 명은 이용 대상의 수예요. <a href="https://m.go.seoul.co.kr/news/2026/07/30/20260730500220">서울신문</a></li>
        <li><b>시험.</b> 삼성SDS와 ITWorld·CIO의 자료에는 어느 공공기관이 기상특보를 알리는 시간을 30분에서 3분으로 줄였다는 숫자도 있어요. 자료는 이 숫자를 시험(PoC) 결과라고 적었어요. 기관의 발표를 찾지 못해서 이름은 적지 않았어요.</li>
      </ol>
      <p>2025년도 준정부기관 경영실적 평가보고서도 비슷한 점을 짚었어요. 기금관리형 기관의 AI 서비스 상당수가 시험이나 기반을 만드는 단계라서 숫자로 된 성과를 확인하기 어렵다고 적었어요. <a href="https://www.evaluation.go.kr/upload2/atch/eval/20260908104915665.pdf">보고서 PDF</a></p>
      <h4>아직 모르는 것</h4>
      <p>근로감독 AI를 실제로 쓴 뒤의 조사 시간, 기상특보 시험의 조건과 운영 결과, AI정부24에서 신청을 끝까지 마친 비율은 찾은 자료로 알 수 없었어요.</p>
      <p>삼성SDS와 ITWorld·CIO의 자료는 공공기관의 AI 사례 열 가지를 소개해요. 공급사가 낸 자료라서 여기에 옮긴 숫자는 다른 공개 자료에도 있는지 찾아봤어요.</p>
      <p>이 시뮬레이션의 성과표와 심사 문장은 모두 지어냈어요. B공단의 ‘30분 → 3분’은 환급 서류를 확인하는 가상 업무의 숫자이고, 기상특보 시험과는 상관없어요.</p>
    </RealCase>
  );
}

function TakeAway({ next, setNext, picked, doc, onRestart }: { next: Gap | null; setNext: (g: Gap) => void; picked: string[]; doc: string; onRestart: () => void }) {
  const mine = next ? solvedBy(next, picked.map(rowOf)) : [];
  return (
    <>
      <p className={kit.lede}>다음 보고서에는 더 단단한 숫자를 싣고 싶어요. 지금 한 가지만 더 잴 수 있다면 무엇을 잴까요?</p>
      <Cards legend="다음에 잴 것" name="next" options={(Object.keys(NEXT) as Gap[]).map((id) => ({ id, title: NEXT[id].title, desc: NEXT[id].desc }))} value={next} onPick={setNext} />
      {next && (
        <>
          <div role="status">
            <p>{NEXT[next].after}</p>
            <p>{mine.length ? `보고서에 넣은 숫자 가운데 ${mine.join(", ")}의 한계를 없앨 수 있어요.` : `보고서에 넣은 숫자에는 이 한계가 없어요. 성과표에서는 ${solvedBy(next, TABLE).join(", ")}에 필요한 값이에요.`}</p>
          </div>
          <h3 className={kit.sub}>내가 만든 성과 문장과 측정 계획</h3>
          <SaveDoc doc={doc} file="ai-report-numbers.md" label="성과 문장과 측정 계획 문서" />
          <NumberCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimReportNumber() {
  const steps = useSteps();
  const { step, go } = steps;
  const [picked, setPicked] = useState<string[]>([]);
  const [before, setBefore] = useState<string[] | null>(null); // 각주를 열기 전에 고른 숫자
  const [opened, setOpened] = useState<string[]>([]);
  const [tries, setTries] = useState<Record<string, Kind[]>>({});
  const [edits, setEdits] = useState<Record<string, Picks>>({});
  const [answers, setAnswers] = useState<Answers>({});
  const [at, setAt] = useState(0);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [next, setNext] = useState<Gap | null>(null);
  const toggle: Toggle = (id) => setPicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id]);
  const runGrade = () => {
    const result = grade(answers);
    setLast({ result, answers });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
    steps.title.current?.focus(); // 결과가 위쪽에 나타나서 제목부터 다시 보여 줘요.
  };
  const restart = () => {
    setPicked([]); setBefore(null); setOpened([]); setTries({}); setEdits({}); setAnswers({}); setAt(0);
    setFirst(null); setLast(null); setAttempts(0); setNext(null);
    steps.reset();
  };
  const ready = picked.length === PAGE_SIZE;
  const oneShot = TABLE.filter((r) => tries[r.id]?.[0] === r.fact.kind).length;

  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Board picked={picked} onToggle={toggle} onDone={() => { setBefore(before ?? picked); go(1); }} />}
      {step === 1 && before && (
        <Sources before={before} picked={picked} onToggle={toggle} opened={opened} setOpened={setOpened} tries={tries} setTries={setTries} onDone={() => go(2)} />
      )}
      {step > 1 && !ready && (
        <>
          <p className={kit.lede}>보고서에 빈칸이 있어요. 숫자를 세 개 고르면 이어서 할 수 있어요.</p>
          <button type="button" className="btn pri" onClick={() => go(0)}>숫자 고르러 가기</button>
        </>
      )}
      {step === 2 && ready && <Fix picked={picked} edits={edits} onEdit={(id, p) => setEdits({ ...edits, [id]: p })} onDone={() => go(3)} />}
      {step === 3 && ready && (
        <Review answers={answers} onAnswer={(id, a) => setAnswers({ ...answers, [id]: a })} at={at} setAt={setAt}
          first={first} last={last} attempts={attempts} onGrade={runGrade} onDone={() => go(4)} />
      )}
      {step === 4 && ready && before && first && last && (
        <TakeAway next={next} setNext={setNext} picked={picked} onRestart={restart}
          doc={next ? handoff({ before, after: picked, edits, oneShot, first, last: last.result, attempts, next }) : ""} />
      )}
    </SimFrame>
  );
}
