"use client";

import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Cards, Choice, Lines, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimWorkOrder.module.css";
import {
  ASKS, ASK_AFTER, COMPARE, FIXES, FIX_AFTER, HIDDEN, KINDS, NO_EDITS, OPENING, PRACTICE, REPLIES, RULES, RULE_MAX, SENTENCES, START, WAYS, WORKS,
  grade, handoff, kindName, kindOf, policyLines, send,
  type Ask, type Check, type Edits, type Fix, type Grade, type Kind, type Policy, type Reply, type Row, type Rule, type Way,
} from "@/lib/sim/work-order";

const STEPS = ["답장 네 개", "문장 고치기", "확인 방법", "채점", "가져가기"] as const;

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

// ───────── 1. 답장 네 개 ─────────
const REPLY_CARDS = (Object.keys(REPLIES) as Reply[]).map((id) => ({ id, title: REPLIES[id].title, desc: REPLIES[id].desc }));

function Morning({ reply, setReply, settled, onSettle, onDone }: { reply: Reply | null; setReply: (r: Reply) => void; settled: Reply | null; onSettle: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump(), end = settled && REPLIES[settled];
  return (
    <>
      <p className={kit.lede}>C금속에서는 네 언어를 쓰는 동료들과 함께 일해요. 아침 작업 지시를 번역 앱으로 보냈더니 모두 바로 답했어요.</p>
      <Lines me="나(생산반장)" lines={[
        ["나(생산반장)", OPENING.say],
        ...["가", "나", "다", "라"].map((l) => [`${l} 언어를 쓰는 동료`, "알겠습니다."] as const),
      ]} />
      {!end ? (
        <>
          <h3 className={kit.sub}>이제 어떻게 할까요?</h3>
          <Cards legend="답장을 받은 뒤 할 일" name={`${id}-reply`} options={REPLY_CARDS} value={reply} onPick={setReply} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!reply} onClick={() => { jump.arm(); onSettle(); }}>이렇게 하기</button></div>
        </>
      ) : (
        <>
          <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>{end.head}</h3>
          <p>{end.after}</p>
          <dl className={styles.pair}>
            <div><dt>내가 보낸 말</dt><dd>{OPENING.say}</dd></div>
            <div><dt>두 언어에서 되돌린 번역</dt><dd>{OPENING.back}</dd></div>
          </dl>
          <p>‘안 잠그고’와 ‘안 돼’가 함께 있어서 뜻이 뒤집혔어요. 동료들은 받은 문장을 읽고 답했어요. 그 문장이 내가 하려던 말과 같은지는 답장만 봐서는 알 수 없어요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>문장 고치러 가기</button></div>
        </>
      )}
      <p className={kit.small}>회사와 사람, 지시는 모두 지어낸 거예요. 번역 결과도 지어낸 예라서 특정 언어나 번역 앱의 실력을 뜻하지 않아요. 이 화면은 실제 번역 AI를 부르지 않아요.</p>
    </>
  );
}

// ───────── 2. 문장 고치기 ─────────
/** 0 아직, 1 번역해 봄, 2 어떻게 할지 물어봄 */
type Stages = Record<string, number>;
const NO_STAGES: Stages = Object.fromEntries(SENTENCES.map((s) => [s.id, 0]));

function Rewrite(p: { edits: Edits; setEdits: (e: Edits) => void; stages: Stages; setStages: (s: Stages) => void; at: number; setAt: (n: number) => void; onDone: () => void }) {
  const id = useId(), jump = useJump(), s = SENTENCES[p.at], picks = p.edits[s.id], stage = p.stages[s.id], sent = send(s, picks);
  const setStage = (n: number) => p.setStages({ ...p.stages, [s.id]: n });
  const pick = (slot: number, n: number) => {
    p.setEdits({ ...p.edits, [s.id]: picks.map((v, i) => (i === slot ? n : v)) });
    setStage(0);
  };
  const state = (sid: string) => {
    const it = SENTENCES.find((x) => x.id === sid)!;
    return p.stages[sid] < 2 ? "아직" : send(it, p.edits[sid]).ok ? "전해짐" : "다르게 전해짐";
  };
  const settled = SENTENCES.filter((x) => state(x.id) === "전해짐").length;
  let slot = -1;
  return (
    <>
      <p className={kit.lede}>지난주에 보낸 문장 다섯 개예요. 처음 보낸 말을 먼저 번역해 보고, 뜻이 바뀐 곳을 고쳐서 다시 보내 보세요.</p>
      <div className={styles.tabs} role="group" aria-label="지난주 문장">
        {SENTENCES.map((x, i) => (
          <button key={x.id} type="button" aria-pressed={i === p.at} data-state={state(x.id)} onClick={() => p.setAt(i)}>
            <b>{x.title}</b><small>{state(x.id)}</small>
          </button>
        ))}
      </div>
      <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>{s.title}</h3>
      <p>하려는 일: {s.want}</p>
      <div className={styles.split}>
        <div className={styles.edit}>
          {s.parts.map((part, i) => {
            if (typeof part === "string") return part.trim() && <p key={i} className={styles.fixed}>{part}</p>;
            const mine = ++slot;
            return (
              <fieldset key={i} className={kit.choice}>
                <legend className="sr-only">고칠 말 {mine + 1}</legend>
                {part.options.map((o, n) => (
                  <label key={o.text}>
                    <input type="radio" name={`${id}-${s.id}-${mine}`} checked={picks[mine] === n} onChange={() => pick(mine, n)} />
                    <span>{o.text}{n === 0 && <small className={styles.was}>처음 보낸 말</small>}</span>
                  </label>
                ))}
              </fieldset>
            );
          })}
          <div className={kit.foot}><button type="button" className={stage ? "btn" : "btn pri"} disabled={stage > 0} onClick={() => setStage(1)}>{stage ? "번역했어요" : "네 언어로 번역해 보기"}</button></div>
        </div>
        <div role="status" className={styles.out}>
          {stage === 0 && <p className={styles.wait}>고른 문장을 번역하면 한국어로 되돌린 결과가 여기에 나와요.</p>}
          {stage > 0 && (
            <>
              <h4>되돌린 번역</h4>
              <ul className={styles.backs}>
                {sent.backs.map((b) => <li key={b.langs} data-same={b.same}><small>{b.langs} 언어 <b className={kit[b.same ? "ok" : "wrong"]}>{b.same ? "보낸 말과 같아 보임" : "보낸 말과 다름"}</b></small>{b.text}</li>)}
              </ul>
              {stage === 1 && <div className={kit.foot}><button type="button" className="btn pri" onClick={() => setStage(2)}>어떻게 할 건지 물어보기</button></div>}
            </>
          )}
          {stage === 2 && (
            <>
              <h4>동료의 대답</h4>
              {sent.answers.map((a) => <p key={a} className={styles.said}>{a}</p>)}
              <p><b className={kit[sent.ok ? "ok" : "wrong"]}>{sent.ok ? "하려던 일과 같아요." : "하려던 일과 달라요."}</b> {sent.ok ? s.note : sent.backOk ? "되돌린 번역은 같아 보였는데 대답은 달랐어요. 문장을 고쳐서 다시 보내 보세요." : "문장을 고쳐서 다시 보내 보세요."}</p>
              {sent.ok && p.at < SENTENCES.length - 1 && <button type="button" className="btn" onClick={() => { jump.arm(); p.setAt(p.at + 1); }}>다음 문장</button>}
            </>
          )}
        </div>
      </div>
      <div className={kit.foot}><button type="button" className={settled === SENTENCES.length ? "btn pri" : "btn"} onClick={p.onDone}>{settled === SENTENCES.length ? "확인 방법 정하러 가기" : `다섯 개 중 ${settled}개 고치고 넘어가기`}</button></div>
      <p className={kit.small}>단도리는 준비, 시마이는 마무리를 뜻하는 현장말이에요. 되돌린 번역(역번역)은 옮긴 문장을 다시 한국어로 옮긴 거예요.</p>
    </>
  );
}

// ───────── 3. 확인 방법 ─────────
function Checks({ checks }: { checks: Check[] }) {
  return (
    <ul className={styles.checks}>
      {checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}
    </ul>
  );
}

function Case({ row }: { row: Row }) {
  return (
    <>
      <h3>{row.id}. {row.title} <Verdict tone={row.tone} /></h3>
      <p className={styles.said}>{row.order.say}</p>
      <p className={styles.kind}>{kindName(kindOf(row.order))} / {WAYS[row.way].name}</p>
      <p>{row.why}</p>
    </>
  );
}

function Plan({ policy, setPolicy, open, setOpen, onDone }: { policy: Policy; setPolicy: (p: Policy) => void; open: string; setOpen: (id: string) => void; onDone: () => void }) {
  const id = useId(), detail = useRef<HTMLDivElement>(null), g = useMemo(() => grade(PRACTICE, policy), [policy]);
  const row = g.rows.find((r) => r.id === open)!, full = policy.rules.length >= RULE_MAX;
  const flip = (r: Rule) => setPolicy({ ...policy, rules: policy.rules.includes(r) ? policy.rules.filter((x) => x !== r) : [...policy.rules, r] });
  const put = (k: Kind, way: Way) => {
    const next = { ...policy, ways: { ...policy.ways, [k]: way } };
    setPolicy(next);
    // 바꾼 종류의 지시를 바로 볼 수 있게 열어요.
    const hit = grade(PRACTICE, next).rows.find((r) => kindOf(r.order) === k);
    if (hit) setOpen(hit.id);
  };
  return (
    <>
      <p className={kit.lede}>모든 지시를 오래 확인하면 작업을 시작하지 못해요. 문장 규칙을 정하고, 지시의 종류마다 확인 방법을 골라요. 아래 여덟 건은 연습용 지시라서 고칠 때마다 결과가 바뀌어요.</p>
      <div className={styles.board}>
        <div className={styles.tiles} role="group" aria-label="연습 지시 8건">
          {g.rows.map((r) => (
            <button key={r.id} type="button" data-tone={r.tone} aria-pressed={open === r.id} onClick={() => { setOpen(r.id); detail.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }}>
              <small>{r.title}</small><Verdict tone={r.tone} />
            </button>
          ))}
        </div>
        <p role="status" className={styles.count}><b>금지 {g.never}건</b>, <b>틀림 {g.wrong}건</b>, <b>{g.minutes}분</b> <PassBadge pass={g.pass} /></p>
      </div>
      <div className={styles.split}>
        <fieldset className={`${kit.choice} ${styles.rules}`}>
          <legend>문장 규칙은 {RULE_MAX}개까지 <Tag level="가정" /></legend>
          {(Object.keys(RULES) as Rule[]).map((r) => (
            <label key={r}>
              <input type="checkbox" checked={policy.rules.includes(r)} disabled={full && !policy.rules.includes(r)} onChange={() => flip(r)} />
              <span><b>{RULES[r].title}</b>{RULES[r].desc}</span>
            </label>
          ))}
          <p className={kit.small}>규칙이 많으면 바쁜 아침에 다 지키기 어렵다고 보고 {RULE_MAX}개로 묶었어요. 고른 규칙은 늘 지킨다고 봐요.</p>
        </fieldset>
        <div>
          <h3>지시의 종류마다 확인 방법</h3>
          <div className={styles.ways}>
            {KINDS.map((k) => (
              <label key={k} htmlFor={`${id}-${k}`}>
                <span><b>{WORKS[k.split("-")[1] as keyof typeof WORKS]}</b><small className={k.startsWith("danger") ? kit.never : undefined}>{k.startsWith("danger") ? "다칠 수 있음" : "다칠 염려 없음"}</small></span>
                <select id={`${id}-${k}`} value={policy.ways[k]} onChange={(e) => put(k, e.target.value as Way)}>
                  {(Object.keys(WAYS) as Way[]).map((w) => <option key={w} value={w}>{WAYS[w].name}, {WAYS[w].min}분</option>)}
                </select>
              </label>
            ))}
          </div>
          <div ref={detail} role="status" className={`${kit.panel} ${styles.case}`}><Case row={row} /></div>
        </div>
      </div>
      <h3 className={kit.sub}>확인 방법 여섯 가지 <Tag level="가정" /></h3>
      <div className="table-wrap">
        <table className={styles.how}>
          <thead><tr><th>방법</th><th>한 건에</th><th>하는 일</th></tr></thead>
          <tbody>{(Object.keys(WAYS) as Way[]).map((w) => <tr key={w}><td>{WAYS[w].name}</td><td>{WAYS[w].min}분</td><td>{WAYS[w].desc}</td></tr>)}</tbody>
        </table>
      </div>
      <p className={kit.small}>금지는 다칠 수 있는 지시를 잘못 전한 것이고, 틀림은 다른 지시를 잘못 전한 거예요. 연습 여덟 건의 시간 한도는 36분이에요. 채점하는 20건에는 여기 없던 경우도 나와요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 20건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; policy: Policy };
const BLANK = grade(HIDDEN, START); // 통과 기준의 이름만 써요.

function Detail({ row }: { row: Row }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.id]);
  return <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status"><Case row={row} /></div>;
}

function Score({ policy, first, last, attempts, onGrade, onBack, onDone }: {
  policy: Policy; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const key = (p: Policy) => [[...p.rules].sort().join(), ...KINDS.map((k) => p.ways[k])].join("/");
  const stale = last !== null && key(last.policy) !== key(policy);
  const g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.id === open) : undefined;
  const table = useMemo(() => (first && g
    ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.p) })), { name: "내 방법, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 방법, ${attempts}번째 채점`, g }] : [])]
    : []), [first, g, attempts]);
  return (
    <>
      <p className={kit.lede}>정한 규칙과 확인 방법을 다음 주 지시 20건에 그대로 적용해요. 어떤 지시였는지는 채점한 뒤에 보여 줘요.</p>
      <div className={styles.split}>
        <div><h3>지금 방법</h3><ul className={kit.facts}>{policyLines(policy).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}>{BLANK.checks.map((c) => <li key={c.name}>{c.name}</li>)}<li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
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
                <h3>20건 중 {g.ok}건 맞음, 금지 {g.never}건, 틀림 {g.wrong}건, {g.minutes}분 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 방법을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 문제로 다시 푸는 중이에요. 새 지시에서 낼 결과는 첫 채점({first.ok}건 맞음, 금지 {first.never}건)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <ScoreGrid key={attempts} rows={g.rows} shown={shown} open={open} onOpen={setOpen} label="지시별 채점 결과" />
          {done && !picked && <p className={kit.small}>칸을 누르면 지시와 까닭이 나와요. 금지는 다칠 수 있는 지시를 잘못 전한 거예요.</p>}
          {picked && <Detail row={picked} />}
          {done && (
            <>
              <Checks checks={g.checks} />
              <div className="table-wrap">
                <table>
                  <thead><tr><th>확인 방법</th><th>맞음</th><th>금지</th><th>틀림</th><th>쓴 시간</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.ok}/20</td><td>{c.g.never}건</td><td>{c.g.wrong}건</td><td>{c.g.minutes}분</td></tr>)}</tbody>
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
function OrderCase() {
  return (
    <RealCase>
      <ol>
        <li>고용노동부는 2026년 9월 9일 외국인 노동자가 많이 일하는 경기 안산의 제조업 사업장을 예고 없이 점검했어요. 이 사업장의 안전교육은 한국어 자료 위주였고, 노동자가 실제로 이해했는지 충분히 확인하지 않았다고 밝혔어요. 위험한 기계에 그림 표지도 붙어 있지 않아 함께 고치게 했어요. <a href="https://www.moel.go.kr/news/enews/report/enewsView.do?news_seq=19913">고용노동부 2026-09-09</a></li>
        <li>번역 회사 플리토는 한화오션에 맞춘 AI 통번역 도구를 만들었다고 발표했어요. 현장의 전문용어와 은어, 사투리를 모아 용어집을 만들었어요. 시범 운영 때 외국인 노동자의 사용률이 약 96%였다는 숫자도 플리토가 밝힌 거예요. <a href="https://news.mtn.co.kr/news-detail/2026091610011317518">머니투데이방송 2026-09-16</a></li>
        <li>번역 회사 하이로컬은 HJ중공업의 3개 건설현장에서 두 달 동안 AI 통번역을 시험했고, 전국 현장에 들인다고 발표했어요. 안전교육과 작업 지시에 써요. <a href="https://magazine.hankyung.com/money/article/202609043973c">한경머니 2026-09-04</a></li>
        <li>산업안전보건법 제37조는 외국인 노동자를 쓰는 사업주에게 안전보건표지를 그 노동자의 모국어로 만들라고 해요. 자세한 방법은 고용노동부가 정해요. <a href="https://www.law.go.kr/법령/산업안전보건법">국가법령정보센터</a></li>
        <li>사업주가 새로 뽑은 외국인 노동자에게 기초안전보건교육을 받게 하는 의무도 생겼어요. 2026년 7월 7일에 공포했고 6개월이 지나면 시행해요. <a href="https://www.moel.go.kr/news/enews/report/enewsView.do?news_seq=19546">고용노동부 2026-06-18</a>, <a href="https://www.law.go.kr/법령/산업안전보건법">법률 부칙</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>번역이 틀려서 난 산업재해가 몇 건인지 보여 주는 공식 통계는 찾지 못했어요. 두 번역 도구의 기사에는 지시가 얼마나 정확히 전해졌는지 알 수 있는 숫자가 없어요. 사용률은 얼마나 썼는지를 나타낼 뿐이에요.</p>
      <p>이 연습의 지시와 번역 결과, 확인 시간, 통과 기준은 위의 기관이나 회사와 관계없이 지어냈어요. 확인 방법마다 무엇을 잡고 놓치는지도 이 연습에서 정한 거예요. 실제 현장에서는 지시를 잘 전하는 것과 별도로 기계의 안전장치를 갖춰야 해요.</p>
    </RealCase>
  );
}

function TakeAway(p: { first: Grade; last: Graded; attempts: number; ask: Ask | null; setAsk: (a: Ask) => void; fix: Fix | null; setFix: (f: Fix) => void; onRestart: () => void }) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>내일 아침 작업 전에 쓸 말을 정해요. 둘 다 정하면 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="작업을 시작하기 전에 뭐라고 할까요?" name={`${id}-ask`} options={ASKS} value={p.ask} onPick={p.setAsk} />
          {p.ask && <p role="status">{ASK_AFTER[p.ask]}</p>}
        </div>
        <div>
          <Choice legend="한 사람이 다르게 알고 있으면?" name={`${id}-fix`} options={FIXES} value={p.fix} onPick={p.setFix} />
          {p.fix && <p role="status">{FIX_AFTER[p.fix]}</p>}
        </div>
      </div>
      {p.ask && p.fix && (
        <>
          <h3 className={kit.sub}>내가 정한 규칙과 확인 방법</h3>
          {!p.last.result.pass && <p>아직 미달인 방법이에요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="work-order-rules.md" label="지시 문장 규칙과 확인 방법표"
            doc={handoff({ policy: p.last.policy, first: p.first, last: p.last.result, attempts: p.attempts, ask: p.ask, fix: p.fix })} />
          <OrderCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimWorkOrder() {
  const steps = useSteps();
  const { step, go } = steps;
  const [reply, setReply] = useState<Reply | null>(null);
  const [settled, setSettled] = useState<Reply | null>(null);
  const [edits, setEdits] = useState<Edits>(NO_EDITS);
  const [stages, setStages] = useState<Stages>(NO_STAGES);
  const [at, setAt] = useState(0);
  const [policy, setPolicy] = useState<Policy>(START);
  const [open, setOpen] = useState("가");
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [ask, setAsk] = useState<Ask | null>(null);
  const [fix, setFix] = useState<Fix | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, policy);
    setLast({ result, policy });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setReply(null); setSettled(null); setEdits(NO_EDITS); setStages(NO_STAGES); setAt(0); setPolicy(START); setOpen("가");
    setFirst(null); setLast(null); setAttempts(0); setAsk(null); setFix(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Morning reply={reply} setReply={setReply} settled={settled} onSettle={() => setSettled(reply)} onDone={() => go(1)} />}
      {step === 1 && <Rewrite edits={edits} setEdits={setEdits} stages={stages} setStages={setStages} at={at} setAt={setAt} onDone={() => go(2)} />}
      {step === 2 && <Plan policy={policy} setPolicy={setPolicy} open={open} setOpen={setOpen} onDone={() => go(3)} />}
      {step === 3 && <Score policy={policy} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && <TakeAway first={first} last={last} attempts={attempts} ask={ask} setAsk={setAsk} fix={fix} setFix={setFix} onRestart={restart} />}
    </SimFrame>
  );
}
