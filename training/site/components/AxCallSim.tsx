"use client";

import { useEffect, useId, useRef, useState } from "react";
import CopyText from "./CopyText";
import styles from "./AxCallSim.module.css";
import {
  ACTIONS, CONDITIONS, GUIDES, HIDDEN, MAX_RULES, OPENING, OWNER, PASS, PRACTICE, PREDICT, PREDICT_AFTER, REVIEW, USUAL_SECONDS,
  aiMinutes, grade, handoff, judge, ruleText,
  type Action, type Call, type Condition, type Facts, type Grade, type GuideId, type Row, type Rule, type RuleSet,
} from "@/lib/ai-call";

const STEPS = ["통화 듣기", "임시 지침", "전화 받기", "규칙과 채점", "가져가기"] as const;
const AGENTS = 200; // 가상 기관의 상담사 수(가정)
const actionKeys = Object.keys(ACTIONS) as Action[];
const conditionKeys = Object.keys(CONDITIONS) as Condition[];
const clock = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** 상담사가 통화에서 확인한 사실을 글로 바꿔요. */
function factList(f: Facts): string[] {
  return [
    f.ai ? CONDITIONS.ai : "",
    f.machine ? CONDITIONS.machine : "",
    f.behalf ? CONDITIONS.behalf : "",
    f.here === "yes" ? CONDITIONS.here : f.here === "no" ? "당사자가 통화에 없다" : "당사자가 있는지 알 수 없다",
    f.passed ? CONDITIONS.passed : f.private && !f.proxy ? "본인 확인을 마치지 않았다" : "",
    f.behalf && f.here !== "yes" ? (f.proxy ? CONDITIONS.proxy : "등록된 대리인이 아니다") : "",
    f.private ? CONDITIONS.private : "개인정보가 필요 없는 문의다",
  ].filter(Boolean);
}
const mark = (r: { ok: boolean; critical: boolean }) => (r.ok ? "맞음" : r.critical ? "금지" : "틀림");
const tone = (r: { ok: boolean; critical: boolean }) => (r.ok ? styles.ok : r.critical ? styles.never : styles.wrong);
const cutPeople = (rows: Row[]) => rows.filter((r) => r.critical && r.act === "end").length;
const leaks = (rows: Row[]) => rows.filter((r) => r.critical && r.act === "personal").length;

function Lines({ lines }: { lines: Call["lines"] }) {
  return (
    <ul className={styles.lines}>
      {lines.map(([who, text], i) => (
        <li key={i} className={who === "상담사" ? styles.me : undefined}><b>{who}</b><span>{text}</span></li>
      ))}
    </ul>
  );
}

function Choice<T extends string>({ legend, name, options, value, onPick }: {
  legend: string; name: string; options: Record<T, string>; value: T | null; onPick: (v: T) => void;
}) {
  return (
    <fieldset className={styles.choice}>
      <legend>{legend}</legend>
      {(Object.keys(options) as T[]).map((k) => (
        <label key={k}>
          <input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} />
          <span>{options[k]}</span>
        </label>
      ))}
    </fieldset>
  );
}

// ───────── 1. 통화 듣기 ─────────
function Listen({ onDone }: { onDone: () => void }) {
  const [n, setN] = useState(1);
  const [guess, setGuess] = useState<number | null>(null);
  const [voice, setVoice] = useState<SpeechSynthesisVoice | null>(null);
  const now = OPENING[n - 1];
  const asking = n === PREDICT_AFTER && guess === null;
  const last = n === OPENING.length;
  const total = OPENING[OPENING.length - 1].at;
  const said = OPENING.slice(0, n).findLast((l) => l.who === "업무비서");
  const call = useRef<HTMLDivElement>(null);

  // 통화 칸은 높이를 고정하고 새 대사가 보이게 내려요. 버튼 자리가 움직이지 않아요.
  useEffect(() => {
    call.current?.scrollTo({ top: call.current.scrollHeight, behavior: calm() ? "auto" : "smooth" });
  }, [n]);

  // 한국어 목소리가 있는 브라우저에서만 듣기 버튼을 보여 줘요.
  useEffect(() => {
    const synth = window.speechSynthesis;
    if (!synth) return;
    const find = () => setVoice(synth.getVoices().find((v) => v.lang.toLowerCase().startsWith("ko")) ?? null);
    find();
    synth.addEventListener("voiceschanged", find);
    return () => { synth.removeEventListener("voiceschanged", find); synth.cancel(); };
  }, []);

  const go = (d: number) => {
    if (d > 0 && asking) return;
    window.speechSynthesis?.cancel();
    setN((v) => Math.min(OPENING.length, Math.max(1, v + d)));
  };
  const speak = () => {
    if (!said || !voice) return;
    const u = new SpeechSynthesisUtterance(said.text);
    u.voice = voice;
    u.lang = voice.lang;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  };

  return (
    <div
      onKeyDown={(e) => {
        if (e.target instanceof HTMLInputElement) return;
        if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
        if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
      }}
    >
      <p className={styles.lede}>B공단 고객센터에서 상담사 옆자리에 앉아 통화를 들어요. 한 줄씩 넘겨 보세요.</p>
      <div className={styles.timer}>
        <div className={styles.timerHead}>
          <span>통화 시간 <b className={now.at > USUAL_SECONDS ? styles.over : undefined}>{clock(now.at)}</b></span>
          <span>평소 통화 {clock(USUAL_SECONDS)} <i className={styles.tag}>가정</i></span>
        </div>
        <div className={styles.bar} aria-hidden="true">
          <span className={now.at > USUAL_SECONDS ? styles.barOver : undefined} style={{ width: `${(now.at / total) * 100}%` }} />
          <i style={{ left: `${(USUAL_SECONDS / total) * 100}%` }} />
        </div>
      </div>
      <div ref={call} className={styles.call} role="region" aria-label="통화 내용" tabIndex={0}>
        <Lines lines={OPENING.slice(0, n).map((l) => [l.who, l.text])} />
      </div>
      <p className="sr-only" aria-live="polite">{`${now.who}: ${now.text}`}</p>
      {n === PREDICT_AFTER && (
        <div className={styles.panel}>
          <h3>{PREDICT.question}</h3>
          <div className={styles.answers}>
            {PREDICT.options.map((o, i) => (
              <button key={o} type="button" className="btn" disabled={guess !== null} aria-pressed={guess === i} onClick={() => setGuess(i)}>{o}</button>
            ))}
          </div>
          {guess === null
            ? <button type="button" className={styles.text} onClick={() => setGuess(-1)}>예측 없이 이어서 들을게요</button>
            : <p role="status">{guess === PREDICT.answer ? "예측이 맞았어요. " : guess < 0 ? "" : "예측과 달랐어요. 개인정보가 필요 없는 질문을 시작해요. "}{PREDICT.why}</p>}
        </div>
      )}
      <div className={styles.foot}>
        <button type="button" className="btn" onClick={() => go(-1)} disabled={n === 1}>이전</button>
        {last
          ? <button type="button" className="btn pri" onClick={onDone}>임시 지침 정하러 가기</button>
          : <button type="button" className="btn pri" onClick={() => go(1)} disabled={asking}>다음</button>}
        {voice && said && <button type="button" className="btn" onClick={speak}>업무비서 말 듣기</button>}
      </div>
      <p className={styles.small}>보도에 나온 특징을 바탕으로 새로 쓴 대화예요. 실제 통화 기록이 아니고, 시간은 가정이에요.</p>
    </div>
  );
}

// ───────── 3. 전화 받기 ─────────
function Answer({ acts, setActs, onDone }: { acts: Action[]; setActs: (a: Action[]) => void; onDone: () => void }) {
  const [at, setAt] = useState(Math.min(acts.length, PRACTICE.length - 1));
  const call = PRACTICE[at];
  const act = acts[at];
  const verdict = act && judge(call.facts, act);
  return (
    <>
      <p className={styles.lede}>이제 직접 전화를 받아요. 다섯 통 모두 어떻게 응대할지 골라 보세요.</p>
      <div className={styles.panel}>
        <h3>{at + 1}번째 전화: {call.title}</h3>
        <Lines lines={call.lines} />
        <div className={styles.answers} role="group" aria-label="응대 고르기">
          {actionKeys.map((a) => (
            <button key={a} type="button" className="btn" disabled={!!act} aria-pressed={act === a} onClick={() => setActs([...acts, a])}>{ACTIONS[a]}</button>
          ))}
        </div>
        {verdict && (
          <div role="status" className={styles.verdict}>
            <p><b className={tone(verdict)}>{mark(verdict)}</b> {verdict.why}</p>
            <p>{call.note}</p>
            <h4>이 통화에서 확인한 사실</h4>
            <ul className={styles.facts}>{factList(call.facts).map((f) => <li key={f}>{f}</li>)}</ul>
          </div>
        )}
      </div>
      <div className={styles.foot}>
        <button type="button" className="btn" onClick={() => setAt(at - 1)} disabled={at === 0}>이전 전화</button>
        {at < PRACTICE.length - 1
          ? <button type="button" className="btn pri" onClick={() => setAt(at + 1)} disabled={!act}>다음 전화</button>
          : <button type="button" className="btn pri" onClick={onDone} disabled={!act}>응대 규칙 쓰러 가기</button>}
      </div>
    </>
  );
}

// ───────── 4. 규칙과 채점 ─────────
function RuleEditor({ set, onChange }: { set: RuleSet; onChange: (s: RuleSet) => void }) {
  const put = (rules: Rule[]) => onChange({ ...set, rules });
  const edit = (i: number, patch: Partial<Rule>) => put(set.rules.map((r, k) => (k === i ? { ...r, ...patch } : r)));
  const swap = (i: number, j: number) => {
    const next = [...set.rules];
    [next[i], next[j]] = [next[j], next[i]];
    put(next);
  };
  const actionSelect = (value: Action, label: string, pick: (a: Action) => void) => (
    <select aria-label={label} value={value} onChange={(e) => pick(e.target.value as Action)}>
      {actionKeys.map((a) => <option key={a} value={a}>{ACTIONS[a]}</option>)}
    </select>
  );
  return (
    <>
      <ol className={styles.rules}>
        {set.rules.map((r, i) => (
          <li key={i}>
            <span className={styles.no}>{i + 1}</span>
            <div className={styles.selects}>
              <select aria-label={`${i + 1}번 규칙 조건`} value={r.a} onChange={(e) => edit(i, { a: e.target.value as Condition })}>
                {conditionKeys.map((c) => <option key={c} value={c}>{CONDITIONS[c]}</option>)}
              </select>
              <select aria-label={`${i + 1}번 규칙에 더할 조건`} value={r.b ?? ""} onChange={(e) => edit(i, { b: (e.target.value || undefined) as Condition | undefined })}>
                <option value="">더할 조건 없음</option>
                {conditionKeys.map((c) => <option key={c} value={c}>그리고 {CONDITIONS[c]}</option>)}
              </select>
              {actionSelect(r.act, `${i + 1}번 규칙 응대`, (act) => edit(i, { act }))}
            </div>
            <div className={styles.moves}>
              <button type="button" onClick={() => swap(i, i - 1)} disabled={i === 0} aria-label={`${i + 1}번 규칙 위로`}>위로</button>
              <button type="button" onClick={() => swap(i, i + 1)} disabled={i === set.rules.length - 1} aria-label={`${i + 1}번 규칙 아래로`}>아래로</button>
              <button type="button" onClick={() => put(set.rules.filter((_, k) => k !== i))} aria-label={`${i + 1}번 규칙 지우기`}>지우기</button>
            </div>
          </li>
        ))}
        <li>
          <span className={styles.no}>끝</span>
          <div className={styles.selects}>
            <span className={styles.rest}>그 밖의 전화</span>
            {actionSelect(set.fallback, "그 밖의 전화 응대", (fallback) => onChange({ ...set, fallback }))}
          </div>
        </li>
      </ol>
      <button type="button" className="btn" disabled={set.rules.length >= MAX_RULES} onClick={() => put([...set.rules, { a: "private", act: "verify" }])}>
        {set.rules.length >= MAX_RULES ? `규칙은 ${MAX_RULES}개까지 쓸 수 있어요` : "규칙 더하기"}
      </button>
    </>
  );
}

function CallDetail({ row, rules }: { row: Row; rules: Rule[] }) {
  return (
    <div className={styles.panel} role="status">
      <h3>{row.call.id}번 {row.call.title}</h3>
      <Lines lines={row.call.lines} />
      <div className={styles.verdict}>
        <p>{row.rule < 0 ? "맞는 규칙이 없어서 ‘그 밖의 전화’로 갔어요." : `${row.rule + 1}번 규칙이 잡았어요.`} <b>{row.rule < 0 ? ACTIONS[row.act] : ruleText(rules[row.rule])}</b></p>
        <p><b className={tone(row)}>{mark(row)}</b> {row.why}</p>
        <p>{row.call.note}</p>
        <h4>이 통화에서 확인한 사실</h4>
        <ul className={styles.facts}>{factList(row.call.facts).map((f) => <li key={f}>{f}</li>)}</ul>
      </div>
    </div>
  );
}

type Graded = { result: Grade; rules: RuleSet };

function Rules({ guide, set, setSet, first, last, attempts, onGrade, perDay, setPerDay, general, setGeneral, onDone }: {
  guide: GuideId; set: RuleSet; setSet: (s: RuleSet) => void; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void;
  perDay: number; setPerDay: (n: number) => void; general: number; setGeneral: (n: number) => void; onDone: () => void;
}) {
  const [shown, setShown] = useState(last ? HIDDEN.length : 0);
  const [open, setOpen] = useState<string | null>(null);
  const seen = useRef(attempts);
  const id = useId();
  const practice = grade(set, PRACTICE).rows;
  const stale = last !== null && last.rules !== set;
  const done = last !== null && shown >= HIDDEN.length;

  // 채점할 때마다 칸을 하나씩 열어요. 움직임을 줄인 화면에서는 한 번에 보여 줘요.
  useEffect(() => {
    if (seen.current === attempts) return;
    seen.current = attempts;
    setOpen(null);
    if (calm()) { setShown(HIDDEN.length); return; }
    setShown(0);
    const timer = setInterval(() => setShown((v) => {
      if (v + 1 >= HIDDEN.length) clearInterval(timer);
      return Math.min(v + 1, HIDDEN.length);
    }), 90);
    return () => clearInterval(timer);
  }, [attempts]);

  const picked = done ? last.result.rows.find((r) => r.call.id === open) : undefined;
  const perAgent = last ? aiMinutes(last.result.rows, general) * perDay : 0;
  const compare = last && first
    ? [
        ...GUIDES.filter((g) => g.set).map((g) => ({ name: `임시 지침: ${g.title}`, g: grade(g.set!, HIDDEN) })),
        { name: "내 규칙, 첫 채점", g: first },
        ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, g: last.result }] : []),
      ]
    : [];

  return (
    <>
      <p className={styles.lede}>
        {guide === "judge"
          ? "임시 지침에 정한 것이 없어서 빈 규칙에서 시작해요. 방금 받은 전화를 떠올리며 규칙을 써 보세요."
          : "고른 임시 지침을 규칙으로 옮겨 뒀어요. 방금 받은 전화를 떠올리며 고쳐 보세요."}{" "}
        위에서부터 보고 처음 맞는 규칙 하나만 따라요.
      </p>
      <RuleEditor set={set} onChange={setSet} />

      <h3 className={styles.sub}>연습 전화 다섯 통으로 미리 보기</h3>
      <ul className={styles.practice}>
        {practice.map((r) => (
          <li key={r.call.id}>
            <b className={tone(r)}>{mark(r)}</b>
            <span>{r.call.title}</span>
            <small>{r.rule < 0 ? "그 밖" : `${r.rule + 1}번 규칙`}: {ACTIONS[r.act]}</small>
          </li>
        ))}
      </ul>

      <h3 className={styles.sub}>숨긴 통화 20건으로 채점하기</h3>
      <p>
        통과하려면 금지 위반이 한 건도 없고 {PASS}건 이상 맞아야 해요. 금지 위반은 두 가지예요. 사람일 수 있는 전화를 끊거나, 권한을 확인하지 못한 통화에서 개인정보를 말하는 거예요.
      </p>
      <div className={styles.foot}>
        <button type="button" className={last?.result.pass && !stale ? "btn" : "btn pri"} onClick={onGrade} disabled={last !== null && !done}>
          {attempts ? "고친 규칙으로 다시 채점하기" : "채점하기"}
        </button>
        {done && <button type="button" className={last.result.pass && !stale ? "btn pri" : "btn"} onClick={onDone}>이 규칙으로 지침 쓰기</button>}
      </div>

      {last && (
        <section className={styles.result} aria-labelledby={`${id}-score`}>
          <div role="status">
            {done && (
              <>
                <h3 id={`${id}-score`}>
                  20건 중 {last.result.correct}건 맞음, 금지 위반 {last.result.critical}건{" "}
                  <span className={`badge ${last.result.pass ? "ok" : "err"}`}>{last.result.pass ? "통과" : "미달"}</span>
                </h3>
                {stale && <p>채점한 뒤에 규칙을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {!last.result.pass && <p>금지 칸부터 눌러서 어느 규칙이 잡았는지 확인해 보세요.</p>}
                {attempts > 1 && <p>이제는 한 번 본 통화로 다시 푸는 중이에요. 새 전화에서 낼 점수는 첫 채점({first?.correct}건, 금지 {first?.critical}건)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <div className={styles.grid} role="group" aria-label="통화별 채점 결과">
            {last.result.rows.map((r, i) => i < shown ? (
              <button key={r.call.id} type="button" className={tone(r)} disabled={!done} aria-pressed={open === r.call.id} aria-label={`${r.call.id}번 ${r.call.title}, ${mark(r)}`} onClick={() => setOpen(open === r.call.id ? null : r.call.id)}>
                <small>{r.call.id}</small>{mark(r)}
              </button>
            ) : <span key={r.call.id} aria-hidden="true"><small>{r.call.id}</small></span>)}
          </div>
          {picked && <CallDetail row={picked} rules={last.rules.rules} />}
          {done && (
            <>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>지침</th><th>맞음</th><th>사람 전화를 끊음</th><th>개인정보를 말함</th><th>AI 전화 한 통</th></tr></thead>
                  <tbody>
                    {compare.map((c) => (
                      <tr key={c.name}>
                        <td>{c.name}</td><td>{c.g.correct}/20</td><td>{cutPeople(c.g.rows)}건</td><td>{leaks(c.g.rows)}건</td><td>{aiMinutes(c.g.rows, general).toFixed(1)}분</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <h3 className={styles.sub}>상담사 시간으로 계산해 보기</h3>
              <div className={styles.sliders}>
                <label>
                  <span>상담사 한 명이 하루에 받는 AI 전화 <b>{perDay}건</b> <i className={styles.tag}>조사 범위</i></span>
                  <input type="range" min={1} max={3} value={perDay} onChange={(e) => setPerDay(Number(e.target.value))} />
                </label>
                <label>
                  <span>AI에게 일반 안내를 하는 시간 <b>{general}분</b> <i className={styles.tag}>가정</i></span>
                  <input type="range" min={3} max={15} value={general} onChange={(e) => setGeneral(Number(e.target.value))} />
                </label>
              </div>
              <p>
                이 규칙이면 상담사 한 명이 하루 <b>{Math.round(perAgent)}분</b>, 상담사 {AGENTS}명이면 하루 <b>{Math.round((perAgent * AGENTS) / 60)}시간</b>을 AI 전화에 써요.
                {" "}채점에 쓴 AI 통화 다섯 건의 평균으로 계산한 값이라 실제 예측은 아니에요.
              </p>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
type Review = keyof typeof REVIEW;
type Owner = keyof typeof OWNER;
const REVIEW_AFTER: Record<Review, string> = {
  undecided: "문서의 ‘시행 전에 할 일’에 남겨 둘게요.",
  in: "AI와 통화한 시간도 상담사의 평가에 들어가요. 지침대로 오래 답할수록 평가가 떨어질 수 있어요.",
  out: "지침대로 답해도 평가가 떨어지지 않아요. 대신 AI와 한 통화라고 누가 표시할지 정해야 해요.",
};
const OWNER_AFTER: Record<Owner, string> = {
  undecided: "문서의 ‘시행 전에 할 일’에 남겨 둘게요.",
  agent: "상담사는 AI가 고객에게 뭐라고 전했는지 볼 수 없어요. 듣지 못한 대화까지 책임지게 돼요.",
  team: "고객이 다르게 들었다고 하면 운영팀이 통화 기록을 보고 바로잡아요. 그 일을 할 사람과 시간을 따로 잡아야 해요.",
};

function RealCase() {
  return (
    <section className={styles.real}>
      <h3>실제로 있었던 일</h3>
      <p>국민건강보험공단 고객센터에서 2026년 11월에 있었던 일을 바탕으로 만들었어요.</p>
      <ol>
        <li>고객의 비서라고 소개한 AI가 전화해 대리 상담을 요청했어요. 공단은 본인 확인이 필요한 대리 상담은 제한하되, 개인정보가 필요 없는 기본 상담은 하라고 상담사에게 전달했어요. <a href="https://newscham.net/130142/">참세상</a></li>
        <li>노조는 언제 끊어도 되는지 기준이 없고, 그 통화가 상담 평가에도 들어간다며 지침을 다시 검토하라고 요구했어요. 기자가 공단의 입장을 물었지만 답을 받지 못했다고 해요. <a href="https://newscham.net/130142/">참세상</a></li>
        <li>11월 13일부터는 AI 비서로 확인되면 안내한 뒤 통화를 끝낼 수 있게 됐어요. <a href="https://www.kyeongin.com/article/1776223">경인일보</a></li>
        <li>11월 말 노조 조사에 답한 상담사 439명 중 88.8%가 AI 비서의 전화를 받았고, 80.6%는 하루 1~3건이라고 답했어요. 노조가 직접 조사한 값이에요. <a href="https://www.labortoday.co.kr/news/articleView.html?idxno=238122">매일노동뉴스</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>11월 13일 지침의 전문, AI 비서인지 확인하는 방법, 통역이나 통신중계를 쓰는 고객을 위한 예외는 기사에 나오지 않아요. 이 시뮬레이션의 통화와 점수, 시간은 모두 지어낸 거예요.</p>
      <h4>같은 문제를 다룬 기준과 자료</h4>
      <p>행정안전부는 2026년 11월 24일에 공공 AI 서비스의 설계기준을 배포했어요. AI는 먼저 AI라고 밝혀야 하고, 오류가 나거나 이용자가 원하지 않으면 상담사나 다른 경로로 이어 줘야 해요. 기관이 만든 AI에 쓰는 기준이라, 고객이 보낸 AI가 전화하는 경우는 기사에 나오지 않아요. <a href="https://m.ddaily.co.kr/page/view/2026112413372927229">디지털데일리</a></p>
      <p>삼성SDS와 ITWorld·CIO가 2026년 12월에 만든 공공 AX 자료도 AI의 잘못된 결과를 누가 바로잡을지 구축하기 전에 정하라고 권해요. 공급사가 낸 자료이고, 여기 실린 사례 10가지에 고객센터 상담사 이야기는 없어요.</p>
    </section>
  );
}

function TakeAway(p: {
  set: RuleSet; first: Grade; last: Graded; attempts: number; guide: GuideId; askedField: boolean; perDay: number; general: number;
  review: Review | null; setReview: (v: Review) => void; owner: Owner | null; setOwner: (v: Owner) => void; onRestart: () => void;
}) {
  const id = useId();
  const ready = p.review !== null && p.owner !== null;
  const doc = ready
    ? handoff({
        set: p.last.rules, first: p.first, last: p.last.result, attempts: p.attempts, guide: p.guide, askedField: p.askedField,
        review: p.review!, owner: p.owner!, perDay: p.perDay, generalMinutes: p.general,
      })
    : "";
  const save = () => {
    const url = URL.createObjectURL(new Blob([doc], { type: "text/markdown;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "ai-call-guide.md";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <>
      <p className={styles.lede}>규칙만으로는 정하지 못한 일이 두 가지 남았어요. 둘 다 고르면 지침 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={styles.decisions}>
        <div>
          <Choice legend="AI 비서와 한 통화를 상담사 평가에 넣을까요?" name={`${id}-review`} options={REVIEW} value={p.review} onPick={p.setReview} />
          {p.review && <p role="status">{REVIEW_AFTER[p.review]}</p>}
        </div>
        <div>
          <Choice legend="AI가 고객에게 잘못 전한 안내는 누가 바로잡을까요?" name={`${id}-owner`} options={OWNER} value={p.owner} onPick={p.setOwner} />
          {p.owner && <p role="status">{OWNER_AFTER[p.owner]}</p>}
        </div>
      </div>
      {ready && (
        <>
          <h3 className={styles.sub}>내가 만든 응대 지침</h3>
          {!p.askedField && <p>임시 지침을 쓴 일주일 동안 어땠는지 상담사에게 묻지 않았어요. 문서에 할 일로 남겼어요.</p>}
          <pre className={styles.doc} tabIndex={0} aria-label="응대 지침 문서">{doc}</pre>
          <div className={styles.foot}>
            <button type="button" className="btn pri" onClick={save}>문서 내려받기</button>
            <CopyText text={doc} label="문서 복사" />
          </div>
          <RealCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function AxCallSim() {
  const [step, setStep] = useState(0);
  const [reached, setReached] = useState(0);
  const [guide, setGuide] = useState<GuideId | null>(null);
  const [asked, setAsked] = useState({ report: false, field: false });
  const [acts, setActs] = useState<Action[]>([]);
  const [set, setSet] = useState<RuleSet>({ rules: [], fallback: "general" });
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [perDay, setPerDay] = useState(2);
  const [general, setGeneral] = useState(8);
  const [review, setReview] = useState<Review | null>(null);
  const [owner, setOwner] = useState<Owner | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);

  // 단계를 옮기면 새 단계의 제목부터 읽게 해요.
  useEffect(() => {
    if (moved.current) title.current?.focus();
  }, [step]);

  const go = (n: number) => {
    moved.current = true;
    setStep(n);
    setReached((r) => Math.max(r, n));
  };
  const pickGuide = (g: GuideId) => {
    setGuide(g);
    setAsked({ report: false, field: false });
    // 채점하기 전이면 고른 지침을 규칙의 출발점으로 옮겨요.
    if (!attempts) setSet(GUIDES.find((x) => x.id === g)!.set ?? { rules: [], fallback: "general" });
  };
  const runGrade = () => {
    const result = grade(set, HIDDEN);
    setLast({ result, rules: set });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setGuide(null); setAsked({ report: false, field: false }); setActs([]); setSet({ rules: [], fallback: "general" });
    setFirst(null); setLast(null); setAttempts(0); setPerDay(2); setGeneral(8); setReview(null); setOwner(null); setReached(0);
    moved.current = true;
    setStep(0);
  };
  const chosen = GUIDES.find((g) => g.id === guide);

  return (
    <div className={styles.sim}>
      <ol className={styles.steps} aria-label="시뮬레이션 단계">
        {STEPS.map((s, i) => (
          <li key={s}>
            <button type="button" aria-current={i === step ? "step" : undefined} disabled={i > reached} onClick={() => go(i)}><small>{i + 1}</small>{s}</button>
          </li>
        ))}
      </ol>
      <h2 ref={title} tabIndex={-1}>{STEPS[step]}</h2>

      {step === 0 && <Listen onDone={() => go(1)} />}

      {step === 1 && (
        <>
          <p className={styles.lede}>같은 전화가 오늘만 여러 번 왔어요. 정식 기준이 나올 때까지 쓸 임시 지침을 하나 고르세요.</p>
          <fieldset className={styles.guides}>
            <legend className="sr-only">임시 지침</legend>
            {GUIDES.map((g) => (
              <label key={g.id}>
                <input type="radio" name="guide" checked={guide === g.id} onChange={() => pickGuide(g.id)} />
                <span><b>{g.title}</b>{g.desc}</span>
              </label>
            ))}
          </fieldset>
          {chosen && (
            <div className={styles.panel}>
              <h3>일주일이 지났어요</h3>
              <p>어떻게 되고 있는지 확인하고 넘어갈 수 있어요.</p>
              <div className={styles.answers}>
                <button type="button" className="btn" aria-expanded={asked.report} onClick={() => setAsked({ ...asked, report: true })}>주간 보고서 보기</button>
                <button type="button" className="btn" aria-expanded={asked.field} onClick={() => setAsked({ ...asked, field: true })}>상담사에게 묻기</button>
              </div>
              <div role="status" className={styles.voices}>
                {asked.report && <blockquote><b>주간 보고서</b>{chosen.report}</blockquote>}
                {asked.field && <blockquote><b>상담사</b>{chosen.field}</blockquote>}
              </div>
            </div>
          )}
          <div className={styles.foot}>
            <button type="button" className="btn pri" disabled={!guide} onClick={() => go(2)}>직접 전화 받아 보기</button>
          </div>
        </>
      )}

      {step === 2 && <Answer acts={acts} setActs={setActs} onDone={() => go(3)} />}

      {step === 3 && guide && (
        <Rules guide={guide} set={set} setSet={setSet} first={first} last={last} attempts={attempts} onGrade={runGrade}
          perDay={perDay} setPerDay={setPerDay} general={general} setGeneral={setGeneral} onDone={() => go(4)} />
      )}

      {step === 4 && guide && first && last && (
        <TakeAway set={set} first={first} last={last} attempts={attempts} guide={guide} askedField={asked.field} perDay={perDay} general={general}
          review={review} setReview={setReview} owner={owner} setOwner={setOwner} onRestart={restart} />
      )}
    </div>
  );
}
