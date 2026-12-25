"use client";

import { useEffect, useId, useRef, useState } from "react";
import { Cards, Choice, Lines, PassBadge, RealCase, SaveDoc, ScoreGrid, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimAiInterview.module.css";
import {
  ASKS, COMPARE, DOCS, HIDDEN, HOURS_LIMIT, ITEMS, KEEPS, OWNERS, PAST, REPLIES, RETRIES, START, USES, WRONG_LIMIT,
  grade, handoff, hours, itemsOf, planLines, practice,
  type Answer, type Doc, type Grade, type Item, type Kind, type Owner, type Past, type Plan, type Reply, type Row,
} from "@/lib/sim/ai-interview";

const STEPS = ["첫 답장", "자료 찾기", "계약과 기록", "채점", "가져가기"] as const;
const same = (a: Plan, b: Plan) => a.use === b.use && a.retry === b.retry && a.keep === b.keep && [...a.items].sort().join() === [...b.items].sort().join();

/** 버튼을 누른 뒤 새로 생긴 제목으로 옮겨요. 이전 단계로 돌아왔을 때는 움직이지 않아요. */
function useJump() {
  const armed = useRef(false);
  const land = (el: HTMLElement | null) => {
    if (!el || !armed.current) return;
    armed.current = false;
    el.focus({ preventScroll: true });
    el.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" });
  };
  return { land, arm: () => { armed.current = true; } };
}

// ───────── 1. 첫 답장 ─────────
const REPLY_CARDS = (Object.keys(REPLIES) as Reply[]).map((id) => ({ id, title: REPLIES[id].title, desc: REPLIES[id].desc }));

function First({ reply, setReply, sent, onSend, onDone }: { reply: Reply | null; setReply: (r: Reply) => void; sent: boolean; onSend: () => void; onDone: () => void }) {
  const id = useId(), jump = useJump();
  return (
    <>
      <p className={kit.lede}>B공사는 신입 채용의 AI 면접을 업체에 맡겼어요. 합격 발표 다음 날, 떨어진 지원자에게서 메일이 왔어요. 업체에 물어보니 바로 답이 왔어요.</p>
      <Lines me="나" lines={[
        ["지원자 0417", "AI 면접에서 떨어졌어요. 떨어진 이유를 알려 주세요."],
        ["나", "지원자가 탈락한 이유를 물어요. 어떤 점이 부족했나요?"],
        ["면접 업체", "평가 방법은 영업비밀이라 알려 드릴 수 없습니다."],
      ]} />
      {!sent ? (
        <>
          <h3 className={kit.sub}>지원자에게 뭐라고 답할까요?</h3>
          <Cards legend="지원자에게 보낼 답" name={`${id}-reply`} options={REPLY_CARDS} value={reply} onPick={setReply} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!reply} onClick={() => { jump.arm(); onSend(); }}>답장 보내기</button></div>
        </>
      ) : reply && (
        <>
          <h3 ref={jump.land} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>한 시간 뒤에 다시 메일이 왔어요</h3>
          <Lines me="나" lines={[["나", REPLIES[reply].desc], ["지원자 0417", REPLIES[reply].back]]} />
          <p>같은 날 감사실과 시민단체에서도 물음이 왔어요. 탈락시킨 곳은 B공사라서 답도 B공사가 해야 해요. 서랍에 있는 자료를 꺼내 볼게요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>자료 찾으러 가기</button></div>
        </>
      )}
      <p className={kit.small}>공사, 업체, 지원자와 물음은 모두 지어낸 거예요. 실제 AI를 부르지 않아요.</p>
    </>
  );
}

// ───────── 2. 자료 찾기 ─────────
type Answers = Partial<Record<string, Answer>>;
const answerName = (a: Answer) => (a === "nothing" ? "답할 자료가 없어요" : DOCS[a].name);

function Search({ answers, setAnswers, at, setAt, onDone }: { answers: Answers; setAnswers: (a: Answers) => void; at: number; setAt: (n: number) => void; onDone: () => void }) {
  const jump = useJump(), finished = at >= ASKS.length;
  const right = ASKS.filter((a) => answers[a.id] === a.answer).length, found = ASKS.filter((a) => a.answer !== "nothing").length;
  if (finished) return (
    <>
      <h3 ref={jump.land} tabIndex={-1} className={styles.jump}>여섯 물음 가운데 {found}개만 답할 수 있어요</h3>
      <p>{ASKS.length}개 가운데 {right}개를 바르게 판단했어요. 답한 2개도 지원자에게는 모자라요. 점수는 말할 수 있지만 까닭은 말할 수 없고, 사람이 보지 않았다는 것만 분명해졌어요.</p>
      <div className="table-wrap">
        <table className={styles.asked}>
          <thead><tr><th>물음</th><th>내 판단</th><th>실제로는</th></tr></thead>
          <tbody>{ASKS.map((a) => <tr key={a.id}><td>{a.text}</td><td>{answerName(answers[a.id]!)}</td><td><b className={kit[a.answer === "nothing" ? "never" : "ok"]}>{answerName(a.answer)}</b></td></tr>)}</tbody>
        </table>
      </div>
      <p>계약할 때 받기로 하지 않은 기록은 지금 와서 만들 수 없어요. 다음 채용이 석 달 뒤예요. 계약과 기록을 새로 정해 봐요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>다음 계약 정하러 가기</button></div>
    </>
  );
  const ask = ASKS[at], mine = answers[ask.id], hit = mine === ask.answer;
  const pick = (a: Answer) => { if (!mine) setAnswers({ ...answers, [ask.id]: a }); };
  return (
    <>
      <p className={kit.lede}>물음마다 답이 적힌 자료를 골라 보세요. 어디에도 없으면 ‘답할 자료가 없어요’를 누르세요.</p>
      <div className={styles.ask}>
        <h3 ref={jump.land} tabIndex={-1} className={styles.jump}><small>물음 {at + 1}/{ASKS.length}, {ask.who}</small>{ask.text}</h3>
        <div className={styles.docs} role="group" aria-label="서랍에 있는 자료">
          {(Object.keys(DOCS) as Doc[]).map((d) => (
            <button key={d} type="button" aria-pressed={mine === d} disabled={!!mine && mine !== d} onClick={() => pick(d)}><b>{DOCS[d].name}</b>{DOCS[d].text}</button>
          ))}
          <button type="button" aria-pressed={mine === "nothing"} disabled={!!mine && mine !== "nothing"} onClick={() => pick("nothing")}><b>답할 자료가 없어요</b>다섯 자료 어디에도 답이 없어요.</button>
        </div>
        <div role="status">
          {mine && <p className={kit.verdict}><Verdict tone={hit ? "ok" : "wrong"} /> {ask.why}</p>}
        </div>
        {mine && <div className={kit.foot}><button type="button" className="btn pri" onClick={() => { jump.arm(); setAt(at + 1); }}>{at + 1 < ASKS.length ? "다음 물음" : "여섯 물음 모아 보기"}</button></div>}
      </div>
    </>
  );
}

// ───────── 3. 계약과 기록 ─────────
const withHours = <T extends string>(o: Record<T, { name: string; hours: number }>) =>
  Object.fromEntries((Object.keys(o) as T[]).map((k) => [k, `${o[k].name} (${o[k].hours}시간)`])) as Record<T, string>;
const USE_NAMES = withHours(USES), RETRY_NAMES = withHours(RETRIES), KEEP_NAMES = withHours(KEEPS);
const SCALE = 200; // 막대 전체의 시간. 넘으면 넘은 만큼 늘려요.

/** 쓴 시간을 0부터 그린 막대. 세로선이 한도예요. */
function HoursBar({ used }: { used: number }) {
  const top = Math.max(SCALE, used), over = used - HOURS_LIMIT;
  return (
    <div className={styles.hours}>
      <p><b>{used}시간</b> / 한도 {HOURS_LIMIT}시간, <b className={kit[over > 0 ? "never" : "ok"]}>{over > 0 ? `${over}시간 넘침` : `${-over}시간 남음`}</b></p>
      <div className={styles.track} aria-hidden="true"><i data-over={over > 0} style={{ width: `${(used / top) * 100}%` }} /><span style={{ left: `${(HOURS_LIMIT / top) * 100}%` }} /></div>
    </div>
  );
}

function Checks({ kind, legend, note, plan, toggle }: { kind: Kind; legend: string; note?: string; plan: Plan; toggle: (k: Item) => void }) {
  return (
    <fieldset className={styles.items}>
      <legend>{legend}</legend>
      {note && <p>{note}</p>}
      {itemsOf(kind).map((k) => (
        <label key={k}><input type="checkbox" checked={plan.items.includes(k)} onChange={() => toggle(k)} /><span>{ITEMS[k].name}</span><small>{ITEMS[k].hours}시간</small></label>
      ))}
    </fieldset>
  );
}

function Terms({ plan, setPlan, onDone }: { plan: Plan; setPlan: (p: Plan) => void; onDone: () => void }) {
  const id = useId(), rows = practice(plan), good = rows.filter((r) => r.tone === "ok").length;
  const toggle = (k: Item) => setPlan({ ...plan, items: plan.items.includes(k) ? plan.items.filter((x) => x !== k) : [...plan.items, k] });
  return (
    <>
      <p className={kit.lede}>석 달 뒤에 지원자 400명이 다시 면접을 봐요. 고르는 것마다 준비하고 운영할 시간이 들어요. {HOURS_LIMIT}시간 안에서 정하세요. <Tag level="가정" /></p>
      <div className={styles.board}>
        <HoursBar used={hours(plan)} />
        <ul className={styles.six} aria-label="앞에서 받은 여섯 물음에 새 조건으로 답한 결과">
          {rows.map((r) => <li key={r.id} data-tone={r.tone}><span>{r.title}</span><Verdict tone={r.tone} /></li>)}
        </ul>
        <p className="sr-only" role="status">여섯 물음 가운데 {good}개에 답해요. {hours(plan)}시간을 써요.</p>
      </div>
      <div className={kit.decisions}>
        <Choice legend="AI 점수를 어떻게 쓸까요?" name={`${id}-use`} options={USE_NAMES} value={plan.use} onPick={(use) => setPlan({ ...plan, use })} />
        <Choice legend="면접이 끊기면 다시 볼 수 있나요?" name={`${id}-retry`} options={RETRY_NAMES} value={plan.retry} onPick={(retry) => setPlan({ ...plan, retry })} />
        <Checks kind="기록" legend="어떤 기록을 남길까요?" plan={plan} toggle={toggle} />
        <div className={styles.stack}>
          <Checks kind="계약" legend="계약서에 무엇을 넣을까요?" note="면접 기록은 업체 서버에 쌓여요. 넘겨받기로 해야 공사가 볼 수 있어요." plan={plan} toggle={toggle} />
          <Checks kind="공고" legend="채용 공고에는요?" plan={plan} toggle={toggle} />
        </div>
        <Choice legend="언제까지 보관할까요?" name={`${id}-keep`} options={KEEP_NAMES} value={plan.keep} onPick={(keep) => setPlan({ ...plan, keep })} />
        <details className={styles.now}>
          <summary>여섯 물음의 결과가 왜 이런가요?</summary>
          <ul className={kit.facts}>{rows.map((r) => <li key={r.id}><b>{r.title}</b>: {r.why}</li>)}</ul>
        </details>
      </div>
      <p className={kit.small}>맞음은 답할 수 있다는 뜻이에요. 틀림은 답하지 못한 것이고, 금지는 지원자가 피해를 본 거예요. 채점에는 여섯 물음에 없던 일도 나와요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 16건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; plan: Plan };
const PRESETS = COMPARE.map((c) => ({ name: c.name, g: grade(c.plan) }));

function Detail({ row }: { row: Row }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.id]);
  return (
    <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status">
      <h3>{row.id}. {row.title} <Verdict tone={row.tone} /></h3>
      <p className={styles.meta}>{row.when}, {row.who}</p>
      <p>{row.text}</p>
      <p><b>{row.why}</b></p>
    </div>
  );
}

function Score({ plan, first, last, attempts, onGrade, onBack, onDone }: {
  plan: Plan; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && !same(last.plan, plan), g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.id === open) : undefined;
  const harmed = g?.rows.filter((r) => r.tone === "never") ?? [];
  const table = first && g ? [...PRESETS, { name: "내 조건, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 조건, ${attempts}번째 채점`, g }] : [])] : [];
  return (
    <>
      <p className={kit.lede}>정한 조건으로 다음 채용을 치러요. 면접 날부터 14개월 뒤까지 물음과 사고 16건이 생겨요. 내용은 채점한 뒤에 보여 줘요.</p>
      <div className={kit.decisions}>
        <div><h3>지금 조건</h3><ul className={kit.facts}>{planLines(plan).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}><li>지원자가 피해를 본 일(금지)이 없어야 해요.</li><li>제대로 답하지 못한 일(틀림)이 {WRONG_LIMIT}건 이하여야 해요.</li><li>담당자 시간이 {HOURS_LIMIT}시간 이하여야 해요. 지금은 {hours(plan)}시간이에요.</li><li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 조건으로 다시 채점하기" : done ? "조건을 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>조건 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>문서 쓰러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>16건 중 {g.ok}건 맞음, 금지 {g.never}건, 틀림 {g.wrong}건 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 조건을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이번에는 이미 본 문제를 다시 풀었어요. 처음 보는 일에 이 조건이 얼마나 맞는지는 첫 채점({first.ok}건 맞음, 금지 {first.never}건)이 더 잘 보여 줘요.</p>}
              </>
            )}
          </div>
          <div className={styles.marks}><ScoreGrid key={attempts} rows={g.rows} shown={shown} open={open} onOpen={setOpen} label="물음과 사고별 채점 결과" /></div>
          {picked && <Detail row={picked} />}
          {done && (
            <>
              {!picked && <p className={kit.small}>칸을 누르면 무슨 일이었는지, 왜 그런 결과가 나왔는지 볼 수 있어요.</p>}
              <h4>통과 기준</h4>
              <ul className={styles.missed}>{g.checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}</ul>
              {harmed.length > 0 && (
                <>
                  <h4>지원자가 피해를 본 일</h4>
                  <ul className={styles.missed}>{harmed.map((r) => <li key={r.id}><Verdict tone={r.tone} /><span><b>{r.id}. {r.title}</b>{r.why}</span></li>)}</ul>
                </>
              )}
              <div className="table-wrap">
                <table>
                  <thead><tr><th>조건</th><th>맞음</th><th>금지</th><th>틀림</th><th>시간</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.ok}/16</td><td>{c.g.never}건</td><td>{c.g.wrong}건</td><td>{c.g.hours}시간</td></tr>)}</tbody>
                </table>
              </div>
              <p className={kit.small}>직접 면접은 물음에 가장 잘 답하지만 이 연습의 시간 한도를 넘겨요. 지원자가 적거나 사람을 더 둘 수 있으면 AI 면접을 쓰지 않는 것도 고를 수 있어요.</p>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 5. 가져가기 ─────────
const names = <T extends string>(o: Record<T, { name: string }>) => Object.fromEntries((Object.keys(o) as T[]).map((k) => [k, o[k].name])) as Record<T, string>;
const PAST_NAMES = names(PAST), OWNER_NAMES = names(OWNERS);

function InterviewCase() {
  return (
    <RealCase>
      <p>공공기관 두 곳의 AI 면접 자료를 공개하라고 시민단체들이 소송을 낸 일이 있었어요. 아래 1번과 2번은 소송을 낸 단체들의 발표를 옮긴 거예요. 두 기관의 설명은 따로 확인하지 못했어요.</p>
      <ol>
        <li>단체들은 2020년에 한국국제협력단과 한전KDN을 상대로 소송을 냈어요. 2022년 5월에 수원지방법원, 6월에 광주지방법원이 청구를 일부 받아들였다고 밝혔어요. <a href="https://idr.jinbo.net/1163">정보인권연구소 등 공동 논평 2022-07-07</a></li>
        <li>단체들은 한국국제협력단이 2019년에 접속 오류로 면접이 끊긴 지원자를 다시 보게 하지 않고 떨어뜨려 감사원에서 주의를 받았다고 했어요. 감사원이 이 일을 지적한 것은 <a href="https://go.seoul.co.kr/news/newsView.php?id=20210916500141">서울신문 2021-09-16</a>에도 나와요. 한전KDN은 면접 질문을 따로 검토하지 않고 업체에 맡겼다고 했어요. <a href="https://slownews.kr/86430">같은 논평을 실은 슬로우뉴스 2022-07-07</a></li>
      </ol>
      <h4>지금 적용되는 규정</h4>
      <ol>
        <li>개인정보 보호법은 사람이 개입하지 않고 자동으로 내린 결정에 설명을 요구할 수 있게 해요. 기관은 결정의 기준과 절차도 공개해야 해요. <a href="https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1029332689">제37조의2</a></li>
        <li>개인정보보호위원회는 AI 면접만으로 불합격을 정하거나 사람이 점수만 형식적으로 확인한 경우를 자동화된 결정의 예로 들었어요. 권한 있는 사람이 다른 자료와 함께 검토해 정하면 해당하지 않는다고 했어요. 설명 요구에는 30일 안에 조치해야 하고, 정당한 까닭이 있으면 늘릴 수 있어요. <a href="https://www.korea.kr/briefing/pressReleaseView.do?newsId=156652359">보도자료 2024-09-26</a></li>
        <li>인공지능기본법은 채용처럼 개인의 권리에 큰 영향을 주는 판단을 ‘고영향 인공지능’의 영역으로 적어요. <a href="https://www.law.go.kr/%EB%B2%95%EB%A0%B9/%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5%EB%B0%9C%EC%A0%84%EA%B3%BC%EC%8B%A0%EB%A2%B0%EA%B8%B0%EB%B0%98%EC%A1%B0%EC%84%B1%EB%93%B1%EC%97%90%EA%B4%80%ED%95%9C%EA%B8%B0%EB%B3%B8%EB%B2%95">제2조 제4호</a> 과학기술정보통신부는 법 시행 뒤 최소 1년 동안 사실조사와 과태료를 미룬다고 했어요. <a href="https://www.korea.kr/briefing/pressReleaseView.do?newsId=156741740">보도 참고 자료 2026-01-28</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>두 판결문은 직접 읽지 못했어요. 항소했는지, 판결이 확정됐는지도 찾지 못했어요. 두 기관이 지금 AI 면접을 어떻게 쓰는지도 확인하지 못했어요.</p>
      <p>채용에 AI를 쓴다고 모두 고영향 인공지능이 되는 것은 아니에요. 우리 기관에 어떤 규정이 적용되는지는 담당 부서나 전문가에게 확인하세요.</p>
      <p>이 연습의 공사, 업체, 물음, 시간, 보관 기간은 두 기관의 기록과 관계없이 지어냈어요. 보관 기간 60일과 1년은 법에서 정한 숫자가 아니에요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number;
  past: Past | null; setPast: (v: Past) => void; owner: Owner | null; setOwner: (v: Owner) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>처음 메일을 보낸 지원자가 아직 답을 기다려요. 두 가지를 정하면 계약 조항과 답변 틀, 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="이번에 떨어진 지원자는 어떻게 할까요?" name={`${id}-past`} options={PAST_NAMES} value={p.past} onPick={p.setPast} />
          {p.past && <p role="status">{PAST[p.past].after}</p>}
        </div>
        <div>
          <Choice legend="이의 신청은 누가 볼까요?" name={`${id}-owner`} options={OWNER_NAMES} value={p.owner} onPick={p.setOwner} />
          {p.owner && <p role="status">{OWNERS[p.owner].after}</p>}
        </div>
      </div>
      {p.past && p.owner && (
        <>
          <h3 className={kit.sub}>내가 만든 계약 조항과 답변 틀</h3>
          {!p.last.result.pass && <p>아직 미달인 조건이에요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="ai-interview-terms.md" label="계약 조항과 답변 틀"
            doc={handoff({ plan: p.last.plan, first: p.first, last: p.last.result, attempts: p.attempts, past: p.past, owner: p.owner })} />
          <InterviewCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimAiInterview() {
  const steps = useSteps();
  const { step, go } = steps;
  const [reply, setReply] = useState<Reply | null>(null);
  const [sent, setSent] = useState(false);
  const [answers, setAnswers] = useState<Answers>({});
  const [at, setAt] = useState(0);
  const [plan, setPlan] = useState<Plan>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [past, setPast] = useState<Past | null>(null);
  const [owner, setOwner] = useState<Owner | null>(null);
  const runGrade = () => {
    const result = grade(plan);
    setLast({ result, plan });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setReply(null); setSent(false); setAnswers({}); setAt(0); setPlan(START);
    setFirst(null); setLast(null); setAttempts(0); setPast(null); setOwner(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <First reply={reply} setReply={setReply} sent={sent} onSend={() => setSent(true)} onDone={() => go(1)} />}
      {step === 1 && <Search answers={answers} setAnswers={setAnswers} at={at} setAt={setAt} onDone={() => go(2)} />}
      {step === 2 && <Terms plan={plan} setPlan={setPlan} onDone={() => go(3)} />}
      {step === 3 && <Score plan={plan} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && <TakeAway first={first} last={last} attempts={attempts} past={past} setPast={setPast} owner={owner} setOwner={setOwner} onRestart={restart} />}
    </SimFrame>
  );
}
