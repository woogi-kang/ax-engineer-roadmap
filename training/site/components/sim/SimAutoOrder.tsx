"use client";

import { useId, useMemo, useState } from "react";
import { Choice, Lines, PassBadge, RealCase, SaveDoc, SimFrame, Slider, Tag, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimAutoOrder.module.css";
import {
  ALWAYS, AS_IS, CHANGES, DAYS_IN_WEEK, EDITS, EDIT_MINUTES, FILL_MINUTES, FIRST_DAYS, HIDDEN, HIDDEN_DAYS, JUDGED, LIMITS, OUTSIDE, PRACTICE, RANGE, REVIEW,
  SIGNALS, SIGNAL_KEYS, SOLDOUTS, START, TONES, VIEWS, WEEKDAYS,
  advice, applyWidth, dayName, grade, groupEdits, handoff, judge, minutes, play, ruleKey, run, total, widthText,
  type Grade, type Judged, type Line, type Outside, type Review, type Rule, type Signal, type View,
} from "../../lib/sim/auto-order";

const STEPS = ["2주 발주하기", "고친 기록 보기", "규칙 정하고 채점하기", "가져가기"] as const;
type Graded = { rule: Rule; result: Grade };

// ───────── 1. 직접 발주 ─────────
const TOP = 240;
const result = (l: Line) => l.short
  ? `${l.order}개를 받아 ${l.sold}개를 모두 팔았고 ${l.soldOutAt}시쯤 품절됐어요. 그 뒤에 온 손님 수는 기록에 없어요.`
  : l.waste ? `${l.order}개를 받아 ${l.sold}개를 팔고 ${l.waste}개를 버렸어요.` : `${l.order}개를 받아 남김없이 팔았어요.`;

function OrderChart({ lines, reveal }: { lines: readonly Line[]; reveal: boolean }) {
  const high = (n: number) => `${(Math.min(n, TOP) / TOP) * 100}%`;
  return (
    <figure className={styles.figure}>
      <figcaption>도시락 하루 발주
        <span className={styles.key}><span>팔린 양</span><span className={styles.leftKey}>버린 양</span>{reveal && <span className={styles.needKey}>손님이 찾은 양</span>}</span>
      </figcaption>
      <div className={styles.plot}>
        {[0, 100, 200].map((t) => <span key={t} className={styles.tick} style={{ bottom: high(t) }} aria-hidden="true">{t}</span>)}
        <div className={styles.columns} role="img" aria-label={lines.length ? `${lines.length}일 동안의 발주 결과예요. 숫자는 아래 표에 있어요.` : "아직 발주한 날이 없어요."}>
          {FIRST_DAYS.map((_, i) => {
            const l = lines[i];
            return (
              <span key={i} className={styles.column}>
                {l && <><i className={styles.left} style={{ height: high(l.waste), visibility: l.waste ? "visible" : "hidden" }} /><i className={styles.sold} style={{ height: high(l.sold) }} /></>}
                {l && l.short > 0 && !reveal && <span className={styles.dry} style={{ bottom: high(l.order) }}>품절</span>}
                {l && reveal && <span className={styles.need} style={{ bottom: high(l.need) }} />}
              </span>
            );
          })}
        </div>
      </div>
      <div className={styles.names} aria-hidden="true">{FIRST_DAYS.map((_, i) => <span key={i}>{WEEKDAYS[i % DAYS_IN_WEEK]}</span>)}</div>
      {lines.length > 0 && (
        <details className={styles.numbers}>
          <summary>숫자로 보기</summary>
          <div className="table-wrap">
            <table>
              <thead><tr><th>날</th><th>추천</th><th>발주</th><th>팔림</th><th>버림</th><th>품절</th>{reveal && <th>찾은 양</th>}</tr></thead>
              <tbody>{lines.map((l) => <tr key={l.day}><td>{dayName(l.day)}</td><td>{l.rec}</td><td>{l.order}</td><td>{l.sold}</td><td>{l.waste}</td><td>{l.soldOutAt ? `${l.soldOutAt}시쯤` : "없음"}</td>{reveal && <td>{l.need}</td>}</tr>)}</tbody>
            </table>
          </div>
        </details>
      )}
    </figure>
  );
}

function Order({ picks, onPick, onRest, onDone }: { picks: readonly number[]; onPick: (n: number) => void; onRest: () => void; onDone: () => void }) {
  const { lines, next } = useMemo(() => play(picks), [picks]);
  const asIs = useMemo(() => total(play(FIRST_DAYS.map(() => 0)).lines), []);
  const day = picks.length, last = lines[day - 1], mine = total(lines);
  return (
    <>
      <p className={kit.lede}>D푸드는 회사와 병원 건물 안 매점에 도시락을 대요. 하루가 지나면 남은 도시락은 버려요. 추천 프로그램이 수량을 알려 주면 담당자가 고쳐서 보내요. 오늘부터 담당자는 나예요.</p>
      {day === 0 && <Lines me="나" lines={[["대표", "추천을 자꾸 고친다던데, 고친 게 더 맞긴 해요?"], ["나", "아직 견줘 본 적이 없어요. 2주만 직접 해 볼게요."]]} />}
      {next ? (
        <div className={`${styles.today} ${kit.panel}`} style={{ maxWidth: "none" }}>
          <div>
            <h3>{dayName(day)}요일에 팔 도시락</h3>
            <p className={styles.memo}><b>들어온 소식</b>{FIRST_DAYS[day].memo}{next.signals.includes("soldout") && " 어제는 품절이었어요."}</p>
            <p className={styles.rec}>추천 수량 <b>{next.rec}개</b></p>
            <div className={styles.orders} role="group" aria-label="몇 개를 시킬까요?">
              {CHANGES.map((c) => (
                <button key={c} type="button" onClick={() => onPick(c)} aria-label={`${c === 0 ? "추천 그대로" : `추천보다 ${Math.abs(c)}% ${c > 0 ? "많이" : "적게"}`} ${applyWidth(next.rec, c)}개 시키기`}>
                  <small>{c === 0 ? "그대로" : `${c > 0 ? "+" : "−"}${Math.abs(c)}%`}</small><b>{applyWidth(next.rec, c)}</b>
                </button>
              ))}
            </div>
          </div>
          <div className={styles.yesterday} role="status">
            <h4>{last ? `${dayName(last.day)}요일 결과` : "어제 결과"}</h4>
            <p>{last ? result(last) : "수량을 누르면 그날의 결과가 여기에 나와요. 12일을 이어서 해요."}</p>
            {day >= 3 && <button type="button" className={kit.text} onClick={onRest}>남은 날은 추천대로 시키기</button>}
          </div>
        </div>
      ) : (
        <div className={kit.panel} role="status">
          <h3>2주가 끝났어요</h3>
          <p>{result(last)}</p>
          <p>나는 {mine.edits}일을 고쳤어요. 도시락 {mine.waste}개를 버렸고, 찾는 손님보다 {mine.short}개가 모자랐어요. 추천 그대로 시켰다면 {asIs.waste}개를 버리고 {asIs.short}개가 모자랐을 거예요.</p>
          <p>가로선이 손님이 찾은 양이에요. 시뮬레이션이라서 보여 줄 수 있어요. 실제 매점의 판매 기록에는 품절 뒤에 온 손님이 남지 않아요.</p>
        </div>
      )}
      <OrderChart lines={lines} reveal={!next} />
      {!next && <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>팀이 고친 기록 보기</button></div>}
      <p className={kit.small}>회사, 매점, 소식, 숫자는 모두 지어냈어요. 추천도 정해 둔 계산으로 나오고, 실제 AI를 부르지 않아요.</p>
    </>
  );
}

// ───────── 2. 고친 기록 ─────────
type Guess = "most" | "half" | "few";
const GUESSES: Record<Guess, string> = { most: "대부분 나았다", half: "절반쯤 나았다", few: "거의 낫지 않았다" };
type Read = "same" | "more";
const READS: Record<Read, string> = { same: "20%면 맞다", more: "20%보다 더 필요했는데 얼마인지는 모른다" };
const COUNT = (j: Judged) => EDITS.filter((e) => judge(e) === j).length;
const EVENT = groupEdits("reason").find((g) => g.name === SIGNALS.event)!;
const JUDGE_KEYS = Object.keys(JUDGED) as Judged[];

function Records({ guess, setGuess, view, setView, read, setRead, onDone }: {
  guess: Guess | null; setGuess: (g: Guess) => void; view: View; setView: (v: View) => void; read: Read | null; setRead: (r: Read) => void; onDone: () => void;
}) {
  const id = useId(), groups = groupEdits(view), most = Math.max(...groups.map((g) => g.n));
  return (
    <>
      <p className={kit.lede}>지난 석 달 동안 팀이 도시락 추천을 {EDITS.length}번 고쳤어요. 다행히 고치기 전의 추천 수량도 남아 있어요.</p>
      <Choice legend={`${EDITS.length}번 가운데 고친 쪽이 추천보다 나았던 건 얼마나 될까요?`} name={`${id}-guess`} options={GUESSES} value={guess} onPick={setGuess} />
      {guess && (
        <>
          <p role="status">{COUNT("better")}번은 나아졌고, {COUNT("worse")}번은 나빠졌어요. 나머지 {COUNT("unknown")}번은 기록만으로 알 수 없어요. 어떤 날에 나아졌는지 나눠 보세요.</p>
          <div className={styles.views} role="group" aria-label="기록을 나누는 기준">
            {(Object.keys(VIEWS) as View[]).map((v) => <button key={v} type="button" aria-pressed={view === v} onClick={() => setView(v)}>{VIEWS[v]}</button>)}
          </div>
          <div className={styles.key} aria-hidden="true"><span className={styles.betterKey}>나아짐</span><span className={styles.worseKey}>나빠짐</span><span className={styles.unknownKey}>알 수 없음</span></div>
          <ul className={styles.groups}>
            {groups.map((g) => (
              <li key={g.name}>
                <b>{g.name}</b>
                <div className={styles.stack} aria-hidden="true">{JUDGE_KEYS.map((j) => g[j] > 0 && <i key={j} className={styles[j]} style={{ width: `${(g[j] / most) * 100}%` }} />)}</div>
                <small>{g.n}번: {JUDGE_KEYS.filter((j) => g[j]).map((j) => `${JUDGED[j]} ${g[j]}`).join(", ")}. 품절 {g.dry}번. 팔린 양은 추천보다 평균 {Math.abs(g.seen)}% {g.seen < 0 ? "적음" : "많음"}</small>
              </li>
            ))}
          </ul>
          <p className={kit.small}>줄였는데 품절이 났다면 얼마나 더 찾았는지 몰라서 ‘알 수 없음’으로 뒀어요.</p>
          <h3 className={kit.sub}>행사 날 기록을 다시 볼게요</h3>
          <p>행사 날에는 보통 추천보다 20% 늘렸고, {EVENT.n}번 가운데 {EVENT.dry}번 품절됐어요.</p>
          <div className={styles.ask}><Choice legend="행사 날에는 얼마나 늘려야 했을까요?" name={`${id}-read`} options={READS} value={read} onPick={setRead} /></div>
          {read && (
            <div role="status">
              <p>{read === "more" ? "맞아요. " : "아직 그렇게 말할 수 없어요. "}품절 난 날의 판매량은 가져다 둔 양과 같아요. 손님이 더 찾았어도 기록에는 그만큼만 남아요. 그래서 기록에 보이는 {EVENT.seen}%보다 크게 잡아 보고 결과를 확인해야 해요.</p>
              <p>추천 프로그램도 같은 기록을 봐요. 품절이 이어지면 추천 수량이 점점 낮아져요.</p>
              <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>고치는 규칙 정하기</button></div>
            </div>
          )}
        </>
      )}
    </>
  );
}

// ───────── 3. 규칙과 채점 ─────────
const HINTS: Record<Signal, string> = {
  event: "건물 관리실 공문이 온 날", closed: "입주사가 쉰다는 공문이 온 날", rain: "예보가 빗나가는 날도 있어요",
  talk: "느낌이나 전해 들은 말", soldout: "어제 품절이 난 상품만", none: "위의 어느 것도 없는 날",
};

function Knobs({ rule, setRule }: { rule: Rule; setRule: (r: Rule) => void }) {
  const id = useId(), lines = useMemo(() => run(PRACTICE, rule), [rule]), t = total(lines);
  return (
    <>
      <div className={styles.knobs}>
        {SIGNAL_KEYS.map((k) => (
          <div key={k}>
            <Slider label={SIGNALS[k]} value={rule.widths[k]} unit="%" {...RANGE} onChange={(n) => setRule({ ...rule, widths: { ...rule.widths, [k]: n } })} />
            <small>{HINTS[k]}. 지금 규칙: {widthText(rule.widths[k])}</small>
          </div>
        ))}
      </div>
      <Choice legend="품절 난 날의 판매 기록은 다음 추천에 어떻게 넣을까요?" name={`${id}-soldout`} options={SOLDOUTS} value={rule.soldout} onPick={(soldout) => setRule({ ...rule, soldout })} />
      <h3 className={kit.sub}>지난 2주에 이 규칙을 썼다면</h3>
      <dl className={styles.preview} role="status">
        <div><dt>버린 양</dt><dd>{t.waste}개</dd></div>
        <div><dt>품절</dt><dd>{lines.length}번 중 {t.dry}번</dd></div>
        <div><dt>사람이 본 시간</dt><dd>{minutes(lines, rule)}분</dd></div>
      </dl>
      <p className={kit.small}>세 상품을 12일 동안 시킨 결과예요. 모자란 양은 판매 기록에 없어서 품절 횟수만 보여 줘요. 추천을 한 번 고칠 때 {EDIT_MINUTES}분, 품절 난 날의 양을 어림할 때 {FILL_MINUTES}분이 들어요. <Tag level="가정" /></p>
    </>
  );
}

function DayDetail({ g, day }: { g: Grade; day: number }) {
  const d = g.days[day];
  return (
    <div className={`${kit.panel} ${styles.detail}`} role="status">
      <h3>{dayName(day)}요일: {TONES[d.tone]}</h3>
      <p>{HIDDEN_DAYS[day].memo}</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>상품</th><th>추천</th><th>발주</th><th>찾은 양</th><th>버림</th><th>모자람</th></tr></thead>
          <tbody>{d.lines.map((l) => <tr key={l.good}><td>{l.good}{l.signals.includes("soldout") && " (전날 품절)"}</td><td>{l.rec}</td><td>{l.order}</td><td>{l.need}</td><td>{l.waste}</td><td>{l.short}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}

function Weeks({ g }: { g: Grade }) {
  const top = Math.max(...g.weeks.flatMap((w) => [w.rec, w.need]));
  return (
    <>
      <h3 className={kit.sub}>추천은 4주 동안 어떻게 달라졌을까요?</h3>
      <div className={styles.key} aria-hidden="true"><span className={styles.recKey}>고치기 전 추천</span><span>손님이 찾은 양</span></div>
      <ul className={styles.weeks}>
        {g.weeks.map((w, i) => (
          <li key={i}><b>{i + 1}주</b>
            <span className={styles.rec}><i style={{ width: `${(w.rec / top) * 75}%` }} aria-hidden="true" /><span className="sr-only">추천 </span>{w.rec}개</span>
            <span><i style={{ width: `${(w.need / top) * 75}%` }} aria-hidden="true" /><span className="sr-only">찾은 양 </span>{w.need}개</span>
          </li>
        ))}
      </ul>
      <p className={kit.small}>행사, 휴무, 비, 이야기가 없던 날만 더했어요. 주마다 그런 날의 수가 달라서 같은 주의 두 막대를 견주세요.</p>
    </>
  );
}

function RuleStep({ rule, setRule, first, last, attempts, onGrade, onDone }: {
  rule: Rule; setRule: (r: Rule) => void; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN_DAYS.length, attempts);
  const [open, setOpen] = useState<number | null>(null);
  const stale = last !== null && ruleKey(last.rule) !== ruleKey(rule), g = last?.result;
  const compare = useMemo(() => [{ name: "추천 그대로", g: grade(HIDDEN, AS_IS) }, { name: "모든 날 고치기", g: grade(HIDDEN, ALWAYS) }], []);
  const rows = g && first ? [...compare, { name: "내 규칙, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, g }] : [])] : [];
  const tips = g && last ? advice(g, last.rule) : [];
  return (
    <>
      <p className={kit.lede}>지금 팀이 고치는 방식으로 맞춰 뒀어요. 어떤 날에 얼마나 고칠지 바꿔 보세요. 소식이 겹치면 폭을 더해요.</p>
      <Knobs rule={rule} setRule={setRule} />
      <h3 className={kit.sub}>처음 보는 4주로 채점하기</h3>
      <p>세 상품을 24일 동안 규칙대로 시켜요. 버린 양 {LIMITS.waste}개, 모자란 양 {LIMITS.short}개, 사람이 본 시간 {LIMITS.minutes}분을 넘지 않으면 통과예요. <Tag level="가정" /></p>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 규칙으로 다시 채점하기" : done ? "규칙을 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        {done && <button type="button" className={!stale && g?.pass ? "btn pri" : "btn"} onClick={onDone}>채점한 규칙으로 문서 쓰기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>4주 결과 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 규칙을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이미 본 4주로 다시 푸는 중이에요. 첫 채점은 버린 양 {first.waste}개, 모자란 양 {first.short}개, {first.minutes}분이었어요. 새로운 4주에서는 지금 점수보다 나쁠 수 있어요.</p>}
                <ul className={styles.checks}>{g.checks.map((c) => <li key={c.name}><span>{c.name}</span><b className={c.ok ? kit.ok : kit.never}>{c.value}, {c.ok ? "지킴" : "넘음"}</b></li>)}</ul>
                {tips.length > 0 && !g.pass && <><h4>다시 볼 곳</h4><ul className={kit.facts}>{tips.map((t) => <li key={t}>{t}</li>)}</ul></>}
              </>
            )}
          </div>
          <div className={styles.head} aria-hidden="true">{WEEKDAYS.map((d) => <span key={d}>{d}</span>)}</div>
          <div className={styles.tiles} role="group" aria-label="날마다 채점 결과">
            {g.days.map((d) => d.day < shown ? (
              <button key={d.day} type="button" data-tone={d.tone} disabled={!done} aria-pressed={open === d.day} aria-label={`${dayName(d.day)}요일 ${TONES[d.tone]}, 버림 ${d.waste}개, 모자람 ${d.short}개`} onClick={() => setOpen(open === d.day ? null : d.day)}>
                {TONES[d.tone]}<small className={styles.wide}>버림 {d.waste}, 모자람 {d.short}</small>
              </button>
            ) : <span key={d.day} aria-hidden="true" />)}
          </div>
          {done && (
            <>
              {open === null ? <p className={kit.small}>한 줄이 1주예요. 날을 누르면 소식과 수량이 나와요. 하루에 찾은 양의 15%보다 많이 틀린 날에 ‘남음’이나 ‘모자람’을 붙였어요.</p> : <DayDetail g={g} day={open} />}
              <div className="table-wrap">
                <table>
                  <thead><tr><th>방법</th><th>버림</th><th>모자람</th><th>시간</th><th>결과</th></tr></thead>
                  <tbody>{rows.map((r) => <tr key={r.name}><td>{r.name}</td><td>{r.g.waste}개</td><td>{r.g.short}개</td><td>{r.g.minutes}분</td><td>{r.g.pass ? "통과" : "미달"}</td></tr>)}</tbody>
                </table>
              </div>
              <Weeks g={g} />
              {last.rule.soldout !== "fill" && <p>품절 난 날에는 가져다 둔 만큼만 팔려요. 그 숫자를 넣어도, 그날을 빼도 손님이 더 찾았다는 사실은 추천에 전해지지 않아요.</p>}
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const OUTSIDE_AFTER: Record<Outside, string> = {
  log: "빨리 고칠 수 있어요. 대신 기록을 모아 보지 않으면 느낌으로 고치는 날이 다시 늘어요.",
  ask: "한 번 더 생각하게 돼요. 팀장이 없는 날에는 누가 답할지도 정해야 해요.",
  never: "규칙이 흔들리지 않아요. 처음 겪는 큰일에도 추천대로 나가요.",
};
const REVIEW_AFTER: Record<Review, string> = {
  four: "행사 날의 폭이 여전히 맞는지 새 기록으로 볼 수 있어요.",
  trouble: "품을 덜 들여요. 조금씩 낮아지는 추천은 늦게 알아챌 수 있어요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function OrderCase() {
  return (
    <RealCase>
      <p>발주 수량을 AI로 계산하는 편의점과 동네 마트가 있어요. 첫째와 둘째는 회사가 설명한 숫자예요. 셋째는 기사에 누가 밝힌 숫자인지 나오지 않아요.</p>
      <ol>
        <li>BGF리테일은 2023년 6월 편의점 CU의 자동 발주를 음료와 과자 등 4000여 종으로 넓혔어요. 먼저 시범 운영해 보니 결품이 20.8% 줄고 발주 시간이 하루 최대 1시간 줄었다고 설명했어요. <a href="https://www.sedaily.com/article/13696585">서울경제 2023-06-13</a></li>
        <li>동네 마트에 추천 발주를 제공하는 리테일앤인사이트는 도입 뒤 결품이 50%, 발주에 걸리는 시간이 87% 줄었다고 했어요. <a href="https://www.sedaily.com/article/13696585">서울경제 2023-06-13</a></li>
        <li>이마트24는 AI 수요 예측으로 1시간 넘게 걸리던 발주를 약 5분으로 줄였다고 보도됐어요. 기사가 나올 때 매장 13곳에서 시험하고 있었어요. <a href="https://www.m-i.kr/news/articleView.html?idxno=1305421">매일일보 2025-11-20</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>두 기사에는 점주가 추천을 얼마나 고쳤는지, 고친 쪽이 나았는지가 나오지 않아요. 결품을 어떻게 셌는지도 적혀 있지 않아요. 식품을 유통하는 국내 중견기업이 이름을 밝히고 결과를 공개한 사례는 찾지 못했어요.</p>
      <p>이 연습의 회사와 숫자, 고치는 폭, 통과 기준은 위 회사들과 관계없이 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway({ graded, first, attempts, picks, outside, setOutside, review, setReview, onRestart }: {
  graded: Graded; first: Grade; attempts: number; picks: readonly number[];
  outside: Outside | null; setOutside: (o: Outside) => void; review: Review | null; setReview: (r: Review) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>내일부터 팀이 이 규칙으로 발주해요. 두 가지를 더 정하면 규칙 문서와 실제 사례를 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="규칙에 없는 이유로 고치고 싶을 때는요?" name={`${id}-outside`} options={OUTSIDE} value={outside} onPick={setOutside} />
          {outside && <p role="status">{OUTSIDE_AFTER[outside]}</p>}
        </div>
        <div>
          <Choice legend="규칙은 언제 다시 볼까요?" name={`${id}-review`} options={REVIEW} value={review} onPick={setReview} />
          {review && <p role="status">{REVIEW_AFTER[review]}</p>}
        </div>
      </div>
      {outside && review && (
        <>
          <h3 className={kit.sub}>내가 정한 규칙과 기록표</h3>
          {!graded.result.pass && <p>아직 미달인 규칙이에요. 문서의 ‘남은 일’에 다시 볼 곳을 적었어요.</p>}
          <SaveDoc file="auto-order-rule.md" label="추천을 고치는 규칙과 기록표" doc={handoff({ rule: graded.rule, first, last: graded.result, attempts, mine: picks, outside, review })} />
          <OrderCase />
          <button type="button" className="btn" onClick={onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimAutoOrder() {
  const steps = useSteps();
  const { step, go } = steps;
  const [picks, setPicks] = useState<readonly number[]>([]);
  const [guess, setGuess] = useState<Guess | null>(null);
  const [view, setView] = useState<View>("way");
  const [read, setRead] = useState<Read | null>(null);
  const [rule, setRule] = useState<Rule>(START);
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [outside, setOutside] = useState<Outside | null>(null);
  const [review, setReview] = useState<Review | null>(null);
  const runGrade = () => {
    const g = grade(HIDDEN, rule);
    setLast({ rule, result: g });
    setFirst((f) => f ?? g);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setPicks([]); setGuess(null); setView("way"); setRead(null); setRule(START); setFirst(null); setLast(null); setAttempts(0); setOutside(null); setReview(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Order picks={picks} onPick={(n) => setPicks([...picks, n])} onRest={() => setPicks(FIRST_DAYS.map((_, i) => picks[i] ?? 0))} onDone={() => go(1)} />}
      {step === 1 && <Records guess={guess} setGuess={setGuess} view={view} setView={setView} read={read} setRead={setRead} onDone={() => go(2)} />}
      {step === 2 && <RuleStep rule={rule} setRule={setRule} first={first} last={last} attempts={attempts} onGrade={runGrade} onDone={() => go(3)} />}
      {step === 3 && first && last && <TakeAway graded={last} first={first} attempts={attempts} picks={picks} outside={outside} setOutside={setOutside} review={review} setReview={setReview} onRestart={restart} />}
    </SimFrame>
  );
}
