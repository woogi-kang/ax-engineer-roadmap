"use client";

import { memo, useId, useMemo, useRef, useState } from "react";
import styles from "./SimSilentJob.module.css";
import { Choice, PassBadge, RealCase, SaveDoc, SimFrame, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import {
  ALL_ON, DAY, FAIL_ONLY, FIX, GUESS, HIDDEN, JOBS, NIGHT, OPENING, PRACTICE, RULES, STATES, WAITS, WHO,
  dayName, dayNotes, handoff, nightCost, simulate, slots, span, stamp,
  type Alert, type Check, type Guess, type JobId, type Night, type Result, type Row, type RuleId, type Run, type Setting, type Settings, type State, type Tone, type Who,
} from "@/lib/sim/silent-job";

const STEPS = ["월요일 아침", "알림 붙이기", "채점", "가져가기"] as const;
const WEEK = [1, 2, 3, 4, 5, 6, 7]; // 첫 화면은 화요일부터 월요일까지예요.
const TWO_WEEKS = Array.from({ length: 14 }, (_, d) => d);
const FRAMES = 42; // 2주를 8시간씩 나눠 흘려요.
const TONE: Record<Tone, string> = { ok: "제때 앎", wrong: "늦게 앎", never: "하루 넘게 모름" };
const jobName = (id: JobId) => JOBS.find((j) => j.id === id)!.name;

const morning = simulate(OPENING, FAIL_ONLY);
const idle = simulate(PRACTICE, FAIL_ONLY);
const CHAT: FeedItem[] = [
  { time: "화 10:12", who: "배포 알림", text: "관리자 화면을 새로 올렸어요." },
  { time: "수 16:40", who: "배포 알림", text: "문의 게시판을 고쳤어요." },
  { time: "금 17:55", who: "동료 개발자", text: "이번 주는 빨간 알림이 하나도 없네요. 다들 잘 쉬어요." },
  { time: "월 08:50", who: "예약 작업 알림", text: `지난 이레 동안 온 실패 알림: ${morning.alerts.length}개` },
];

// ───────── 알림 채널 ─────────
type FeedItem = { time: string; who: string; text: string; tag?: [Tone, string] };
function Feed({ items, empty }: { items: FeedItem[]; empty: string }) {
  return (
    <div className={styles.feed} role="region" aria-label="알림 채널" tabIndex={0}>
      {items.length === 0 ? <span className={styles.none}>{empty}</span> : (
        <ul>
          {items.map((m) => (
            <li key={`${m.time}${m.who}${m.text}`}>
              <small>{m.time} {m.tag && <b className={kit[m.tag[0]]}>{m.tag[1]}</b>}</small>
              <b>{m.who}</b> {m.text}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
const toItem = (a: Alert): FeedItem => ({
  time: stamp(a.at), who: jobName(a.job), text: a.excuse ? `${a.text}. ${a.excuse}` : a.text,
  tag: a.rule === "done" ? undefined : a.excuse ? ["wrong", "잘못 울림"] : ["never", "사고"],
});

// ───────── 시간 축 ─────────
function status(runs: Run[]): [Tone | "", string] {
  const n = (...s: State[]) => runs.filter((r) => s.includes(r.state)).length;
  const fail = n("fail"), blank = n("absent", "hang"), zero = n("zero");
  if (fail) return ["never", `실패 ${fail}`];
  if (blank) return ["never", `빈칸 ${blank}`];
  return zero ? ["", `0건 ${zero}`] : ["ok", "성공"];
}

/** 하루 한 칸. 매시간 도는 작업은 칸 안에 실행 스물네 개가 있어요. */
const DayCell = memo(function DayCell({ job, day, runs, alerts, until, ready, pressed, onPick }: {
  job: JobId; day: number; runs: Run[]; alerts: Alert[]; until: number; ready: boolean; pressed: boolean; onPick: (key: string) => void;
}) {
  const plan = slots(job, day);
  const past = runs.filter((r) => r.due < until);
  const rang = alerts.filter((a) => a.at < until);
  const real = rang.filter((a) => a.incident && a.rule !== "done").length;
  const wrong = rang.filter((a) => a.excuse).length;
  const [tone, text] = !plan.length ? ["", "쉼"] : past.length ? status(past) : ["", "예정"];
  const bell = real ? `알림 ${real}` : wrong ? `잘못 ${wrong}` : rang.length ? `알림 ${rang.length}` : "";
  const blank = past.some((r) => r.end === null);
  return (
    <button type="button" className={`${styles.cell} ${blank ? styles.hole : ""}`} disabled={!ready} aria-pressed={pressed} onClick={() => onPick(`${job}:${day}`)}
      aria-label={`${dayName(day)}요일 ${jobName(job)}: ${text}${real ? `, 사고 알림 ${real}개` : ""}${wrong ? `, 잘못 울린 알림 ${wrong}개` : ""}`}>
      <span className={plan.length > 1 ? styles.many : styles.one} aria-hidden="true">
        {plan.map((due, i) => <i key={due} className={i < past.length ? styles[past[i].state] : undefined} />)}
      </span>
      <span className={tone ? kit[tone] : styles.quiet}>{text}</span>
      <span className={bell ? (real ? styles.real : wrong ? styles.wrongBell : styles.quiet) : undefined}>{bell}</span>
    </button>
  );
});

function Timeline({ result, days, until, ready }: { result: Result; days: number[]; until: number; ready: boolean }) {
  const [picked, setPicked] = useState<string | null>(null);
  const cells = useMemo(() => {
    const map = new Map<string, { runs: Run[]; alerts: Alert[] }>();
    for (const j of JOBS) for (const d of days) {
      const on = (t: number) => Math.floor(t / DAY) === d;
      map.set(`${j.id}:${d}`, { runs: result.runs.filter((r) => r.job === j.id && on(r.due)), alerts: result.alerts.filter((a) => a.job === j.id && on(a.at)) });
    }
    return map;
  }, [result, days]);
  const weeks = [days.slice(0, 7), days.slice(7)].filter((w) => w.length);
  const job = picked ? (picked.split(":")[0] as JobId) : null;
  const day = picked ? Number(picked.split(":")[1]) : 0;
  const rang = picked ? cells.get(picked)!.alerts.filter((a) => a.rule !== "done") : [];
  return (
    <>
      <div className={weeks.length > 1 ? styles.weeks : styles.single}>
        {weeks.map((w, i) => (
          <div key={i} role="group" aria-label={weeks.length > 1 ? `${i + 1}주 실행 기록` : "지난 이레 실행 기록"}>
            <div className={styles.days} aria-hidden="true">
              {w.map((d) => <span key={d} className={until > d * DAY && until <= (d + 1) * DAY && !ready ? styles.now : undefined}>{dayName(d)}</span>)}
            </div>
            {JOBS.map((j) => (
              <div key={j.id} className={styles.row}>
                <span>{j.name} <small>{j.when}</small></span>
                <div className={styles.cells}>
                  {w.map((d) => (
                    <DayCell key={d} job={j.id} day={d} {...cells.get(`${j.id}:${d}`)!} until={Math.min(Math.max(until, d * DAY), (d + 1) * DAY)}
                      ready={ready} pressed={ready && picked === `${j.id}:${d}`} onPick={setPicked} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
      <ul className={styles.legend} aria-label="칸 보는 법">
        {(Object.keys(STATES) as State[]).map((s) => <li key={s}><i className={styles[s]} aria-hidden="true" />{STATES[s]}</li>)}
      </ul>
      {ready && !picked && <p className={kit.small}>칸을 누르면 그날의 기록을 볼 수 있어요.</p>}
      {ready && job && (
        <div className={kit.panel} role="status">
          <h3>{days.length > 7 ? `${Math.floor(day / 7) + 1}주 ` : ""}{dayName(day)}요일, {jobName(job)}</h3>
          <ul className={`${kit.facts} ${styles.notes}`}>
            {dayNotes(result, job, day).map((n) => <li key={n}>{n}</li>)}
            {rang.map((a) => <li key={`${a.at}${a.rule}`}><b className={kit[a.excuse ? "wrong" : "never"]}>{a.excuse ? "잘못 울림" : "사고 알림"}</b> {stamp(a.at)}, {a.text}. {a.excuse}</li>)}
          </ul>
        </div>
      )}
    </>
  );
}

// ───────── 채점 조각 ─────────
function Checks({ checks }: { checks: Check[] }) {
  return (
    <ul className={styles.checks}>
      {checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}
    </ul>
  );
}

/** 사고 하나가 한 칸이에요. 언제 생겼고 언제 알았는지 보여 주고, 누르면 까닭을 열어요. */
function Incidents({ rows, shown, label }: { rows: Row[]; shown: number; label: string }) {
  const [open, setOpen] = useState<string | null>(null);
  const done = shown >= rows.length;
  const picked = done ? rows.find((r) => r.incident.id === open) : undefined;
  return (
    <>
      <div className={styles.incidents} role="group" aria-label={label}>
        {rows.map((r, i) => i < shown ? (
          <button key={r.incident.id} type="button" className={kit[r.tone]} disabled={!done} aria-pressed={open === r.incident.id} onClick={() => setOpen(open === r.incident.id ? null : r.incident.id)}>
            <b>{TONE[r.tone]}</b>
            <span>{r.incident.id}. {jobName(r.incident.job)}</span>
            <small>{stamp(r.incident.from)} 생김</small>
            <small>{r.alert ? `${stamp(r.alert.at)} 앎` : "알림 없음"}</small>
            <small>{r.alert ? `${span(r.delay)} 만에` : `${span(r.delay)} 동안 모름`}</small>
          </button>
        ) : <span key={r.incident.id} aria-hidden="true">{r.incident.id}</span>)}
      </div>
      {picked && (
        <div className={kit.panel} role="status">
          <h3>{picked.incident.id}. {picked.incident.title}</h3>
          <p><b className={kit[picked.tone]}>{TONE[picked.tone]}</b> {picked.why}</p>
          <p>{picked.incident.note}</p>
        </div>
      )}
    </>
  );
}

function Editor({ set, onChange }: { set: Settings; onChange: (s: Settings) => void }) {
  return (
    <div className={styles.jobs}>
      {JOBS.map((j) => {
        const s = set[j.id];
        const put = (next: Setting) => onChange({ ...set, [j.id]: next });
        return (
          <fieldset key={j.id}>
            <legend>{j.name}</legend>
            <div className={styles.about}>{j.when}에 돌아요. {j.what} 사고가 나면 {j.limitText} 알아야 해요. <Tag level="가정" /></div>
            {(Object.keys(RULES) as RuleId[]).map((k) => (
              <div key={k}>
                <label><input type="checkbox" checked={s[k]} onChange={(e) => put({ ...s, [k]: e.target.checked })} />{RULES[k]} 알림</label>
                {k === "silent" && (
                  <select aria-label={`${j.name}: 기다릴 시간`} value={s.wait} disabled={!s.silent} onChange={(e) => put({ ...s, wait: Number(e.target.value) })}>
                    {WAITS.map((w) => <option key={w} value={w}>{span(w)} 기다림</option>)}
                  </select>
                )}
              </div>
            ))}
          </fieldset>
        );
      })}
    </div>
  );
}

// ───────── 1. 월요일 아침 ─────────
type Guesses = Partial<Record<JobId, Guess>>;
const AFTER: Record<Guess, string> = {
  fine: "정산 파일 만들기를 ‘괜찮다’고 봤지만 멈춰 있었어요.",
  stopped: "멈췄다는 짐작이 맞았어요. 다만 채널에는 그렇게 볼 근거가 없었어요.",
  unknown: "채널만 보고는 알 수 없다는 판단이 맞았어요.",
};

function Morning({ guess, setGuess, opened, onOpen, onDone }: {
  guess: Guesses; setGuess: (g: Guesses) => void; opened: boolean; onOpen: () => void; onDone: () => void;
}) {
  const id = useId();
  const justOpened = useRef(false);
  return (
    <>
      <p className={kit.lede}>
        F핀테크의 개발자가 여섯 명에서 세 명으로 줄었어요. <Tag level="가정" /> 사람이 하던 일 세 가지는 AI가 짠 예약 작업이 대신해요. 월요일 아침, 알림 채널부터 열었어요.
      </p>
      <Feed items={CHAT} empty="" />
      {!opened ? (
        <>
          <h3 className={kit.sub}>예약 작업 세 개는 괜찮은가요?</h3>
          <div className={styles.guess}>
            {JOBS.map((j) => (
              <Choice key={j.id} legend={`${j.name} (${j.when})`} name={`${id}-${j.id}`} options={GUESS} value={guess[j.id] ?? null} onPick={(v) => setGuess({ ...guess, [j.id]: v })} />
            ))}
          </div>
          <div className={kit.foot}>
            <button type="button" className="btn pri" disabled={JOBS.some((j) => !guess[j.id])} onClick={() => { justOpened.current = true; onOpen(); }}>실행 기록 열기</button>
          </div>
        </>
      ) : (
        <>
          <h3 className={`${kit.sub} ${styles.focus}`} tabIndex={-1} ref={(el) => { if (el && justOpened.current) { justOpened.current = false; el.focus(); } }}>지난 이레의 실행 기록</h3>
          <Timeline result={morning} days={WEEK} until={OPENING.end} ready />
          <p>{AFTER[guess.nightly ?? "unknown"]} 정산 파일 만들기는 목요일 새벽부터 닷새 동안 한 번도 시작하지 않았어요. 오늘 아침에는 가맹점이 먼저 물어봤어요. 정산 파일이 안 보인다고요.</p>
          <p>실패 알림은 작업이 돌다가 실패할 때 보내요. 시작하지 않은 작업은 알림을 보낼 기회도 없었어요. 잘 돌던 두 작업과 멈춘 작업이 채널에서는 똑같이 조용했어요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>알림 붙이러 가기</button></div>
        </>
      )}
      <p className={kit.small}>회사, 작업, 대화, 사고는 모두 지어낸 거예요.</p>
    </>
  );
}

// ───────── 2. 알림 붙이기 ─────────
type Tried = { result: Result; set: Settings };

function Practice({ set, setSet, tried, runs, onRun, onDone }: {
  set: Settings; setSet: (s: Settings) => void; tried: Tried | null; runs: number; onRun: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(FRAMES, runs);
  const axis = useRef<HTMLHeadingElement>(null);
  const result = tried?.result ?? idle;
  const until = runs ? (shown * PRACTICE.end) / FRAMES : 0;
  const playing = runs > 0 && !done;
  const fresh = tried?.set === set;
  const came = result.alerts.filter((a) => a.at < until).reverse();
  const run = () => {
    onRun();
    axis.current?.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
  };
  return (
    <>
      <p className={kit.lede}>지금은 실패 알림만 켜져 있어요. 작업마다 알림을 켜고 끈 다음 2주를 돌려 보세요. 몇 번이든 다시 돌릴 수 있어요.</p>
      <Editor set={set} onChange={setSet} />
      <ul className={`${kit.facts} ${styles.rules}`}>
        <li>소식은 성공이나 실패 기록이에요. 시작했다는 기록은 소식으로 치지 않아요.</li>
        <li>같은 문제가 매시간 이어져도 알림은 처음 하나만 보내요. 풀렸다가 다시 생기면 새로 보내요.</li>
        <li>성공 알림은 실행이 끝날 때마다 하나씩 보내요. 안 온 성공 알림은 사람이 눈치채야 해서, 사고를 안 것으로 치지 않아요.</li>
        <li>알림을 받으면 {span(FIX)} 뒤에 고친다고 정했어요. <Tag level="가정" /> 빨리 알수록 빈칸이 줄어요.</li>
      </ul>
      <div className={kit.foot}>
        <button type="button" className={fresh && done ? "btn" : "btn pri"} disabled={playing} onClick={run}>{runs ? "2주 다시 돌리기" : "2주 돌리기"}</button>
        {runs > 0 && <button type="button" className={fresh && done ? "btn pri" : "btn"} disabled={playing} onClick={onDone}>다른 2주로 채점하러 가기</button>}
      </div>

      <h3 ref={axis} className={`${kit.sub} ${styles.axis}`}>연습 2주 <span>{!runs ? "아직 돌리지 않았어요" : done ? "2주가 지났어요" : stamp(Math.min(until, PRACTICE.end - 1))}</span></h3>
      {done && !fresh && <p>돌린 뒤에 알림을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
      <Timeline key={runs} result={result} days={TWO_WEEKS} until={until} ready={done} />

      <div className={`${kit.decisions} ${styles.under}`}>
        <div>
          <h4>알림 채널 (새 알림이 위)</h4>
          <Feed items={(playing ? came.slice(0, 20) : came).map(toItem)} empty={done ? "2주 동안 알림이 하나도 없었어요." : "2주를 돌리면 여기에 알림이 와요."} />
        </div>
        <div role="status">
          {done && <><h4>2주를 돌린 결과 <PassBadge pass={result.pass} /></h4><Checks checks={result.checks} /></>}
        </div>
      </div>
      {done && (
        <>
          <h3 className={kit.sub}>2주 동안 있었던 사고</h3>
          <Incidents key={runs} rows={result.rows} shown={result.rows.length} label="연습 사고" />
          <p className={kit.small}>채점하는 2주에는 다른 사고가 나와요. 여기서 겪지 않은 사고도 있어요.</p>
        </>
      )}
    </>
  );
}

// ───────── 3. 채점 ─────────
const BASELINES = [
  { name: "원래 설정 (실패 알림만)", r: simulate(HIDDEN, FAIL_ONLY) },
  { name: "모두 켜기 (1시간 기다림)", r: simulate(HIDDEN, ALL_ON) },
];

function Grading({ set, setSet, first, last, attempts, onGrade, onDone }: {
  set: Settings; setSet: (s: Settings) => void; first: Result | null; last: Tried | null; attempts: number; onGrade: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.incidents.length, attempts);
  const fresh = last?.set === set;
  const r = last?.result;
  const finished = r?.pass && fresh;
  return (
    <>
      <p className={kit.lede}>같은 회사의 다른 2주예요. 사고 {HIDDEN.incidents.length}개가 숨어 있어요. 여기서도 알림을 고칠 수 있어요.</p>
      <Editor set={set} onChange={setSet} />
      <h3 className={kit.sub}>통과하려면</h3>
      <p>세 가지를 모두 지켜야 해요. 숫자는 이 연습의 기준이에요. <Tag level="가정" /></p>
      <ul className={`${kit.facts} ${styles.rules}`}>
        {idle.checks.map((c) => <li key={c.name}>{c.name}</li>)}
        <li>하루가 지나도록 모른 사고는 금지예요. 하나라도 있으면 미달이에요.</li>
      </ul>
      <div className={kit.foot}>
        <button type="button" className={finished ? "btn" : "btn pri"} disabled={last !== null && (!done || fresh)} onClick={onGrade}>{!last ? "채점하기" : !fresh ? "고친 알림으로 다시 채점하기" : done ? "알림을 고치면 다시 채점해요" : "채점하는 중이에요"}</button>
        {done && <button type="button" className={finished ? "btn pri" : "btn"} onClick={onDone}>이 알림으로 문서 쓰기</button>}
      </div>
      {r && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>사고 {r.rows.length}개 중 {r.onTime}개를 제때 앎, 잘못 울린 알림 {r.falses}개 <PassBadge pass={r.pass} /></h3>
                {!fresh && <p>채점한 뒤에 알림을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 사고로 다시 푸는 중이에요. 처음 겪는 2주에서 낼 점수는 첫 채점(제때 안 사고 {first.onTime}개, 잘못 울린 알림 {first.falses}개)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Incidents key={attempts} rows={r.rows} shown={shown} label="사고별 채점 결과" />
          {done && (
            <>
              <Checks checks={r.checks} />
              <div className="table-wrap">
                <table>
                  <thead><tr><th>알림 설정</th><th>제때 앎</th><th>하루 넘게 모름</th><th>하루 평균 알림</th><th>잘못 울림</th><th>망가진 실행</th></tr></thead>
                  <tbody>
                    {[...BASELINES, { name: "내 알림, 첫 채점", r: first! }, ...(attempts > 1 ? [{ name: `내 알림, ${attempts}번째 채점`, r }] : [])].map((c) => (
                      <tr key={c.name}><td>{c.name}</td><td>{c.r.onTime}/{c.r.rows.length}</td><td>{c.r.never}개</td><td>{c.r.perDay.toFixed(1)}개</td><td>{c.r.falses}개</td><td>{c.r.lost}번</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <h3 className={kit.sub}>채점한 2주의 실행 기록</h3>
              <Timeline key={attempts} result={r} days={TWO_WEEKS} until={HIDDEN.end} ready />
              <h4>알림 채널 (새 알림이 위)</h4>
              <Feed items={[...r.alerts].reverse().map(toItem)} empty="2주 동안 알림이 하나도 없었어요." />
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const WHO_AFTER: Record<Who, string> = {
  channel: "세 명이 모두 봐요. 그래서 서로 봤겠거니 하고 넘길 수 있어요. 봤다는 표시를 누가 남길지도 정해야 해요.",
  duty: "누가 봐야 하는지 분명해요. 대신 세 명이 3주에 한 번씩 당번을 서요. 휴가 때 바꿀 순서도 정해야 해요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function SilentCase() {
  return (
    <RealCase>
      <p>로보텍스트라는 회사가 자동화 실패를 적은 글을 바탕으로 만들었어요. 자사 서비스를 알리는 글이기도 해요. <a href="https://robotext.co.kr/blog/ai-automation-failure-story">회사 글</a></p>
      <ol>
        <li>예약 작업 2개가 5일 동안 실패를 알리지 않았다고 해요. 이 연습의 ‘닷새’는 여기서 가져왔어요.</li>
        <li>사람 없이 돌린 작업이 4시간 18분 동안 멈췄는데, 보고에는 23분이라고 잘못 적혔다고 해요.</li>
      </ol>
      <p>개발자가 여섯 명에서 세 명으로 줄어든 설정은 올라핀테크의 글에서 본떴어요. 2025년 8월과 2026년 1월 사이에 백엔드팀이 그렇게 줄었다고 직접 적었어요. 예약 작업 사고는 그 회사와 관계없이 지어냈어요. <a href="https://allrafintech.co.kr/blog/139">올라핀테크 회고</a></p>
      <h4>아직 모르는 것</h4>
      <p>숫자는 모두 두 회사가 직접 낸 값이고, 다른 곳에서 확인하지 못했어요. 로보텍스트의 예약 작업이 멈춘 자세한 과정과 고객이 입은 피해도 확인하지 못했어요. 이 연습의 작업, 사고, 알림 한도는 실제 회사의 기록과 달라요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Result; last: Tried; attempts: number; guess: Guesses; who: Who | null; setWho: (v: Who) => void; night: Night | null; setNight: (v: Night) => void; onRestart: () => void;
}) {
  const id = useId();
  const cost = p.night && p.night !== "undecided" ? nightCost(p.last.result, p.night) : null;
  const doc = p.who && p.night
    ? handoff({ set: p.last.set, first: p.first, last: p.last.result, attempts: p.attempts, guess: p.guess as Record<JobId, Guess>, who: p.who, night: p.night })
    : null;
  return (
    <>
      <p className={kit.lede}>알림이 울려도 볼 사람이 없으면 조용한 채널과 같아요. 두 가지를 마저 정하면 알림 규칙 문서와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="알림을 누구에게 보낼까요?" name={`${id}-who`} options={WHO} value={p.who} onPick={p.setWho} />
          {p.who && <p role="status">{WHO_AFTER[p.who]}</p>}
        </div>
        <div>
          <Choice legend="밤 10시부터 아침 8시에 온 알림은요?" name={`${id}-night`} options={NIGHT} value={p.night} onPick={p.setNight} />
          {p.night && <p role="status">{cost ? `채점한 2주로 계산하면 밤에 ${cost.wakes}번 깨요. 제때 알았던 사고 가운데 새로 늦어지는 것은 ${cost.late}개예요.` : WHO_AFTER.undecided}</p>}
        </div>
      </div>
      {doc && (
        <>
          <h3 className={kit.sub}>내가 만든 알림 규칙</h3>
          <SaveDoc doc={doc} file="silent-job-alerts.md" label="알림 규칙 문서" />
          <SilentCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimSilentJob() {
  const steps = useSteps();
  const { step, go } = steps;
  const [guess, setGuess] = useState<Guesses>({});
  const [opened, setOpened] = useState(false);
  const [set, setSet] = useState<Settings>(FAIL_ONLY);
  const [tried, setTried] = useState<Tried | null>(null);
  const [runs, setRuns] = useState(0);
  const [first, setFirst] = useState<Result | null>(null);
  const [last, setLast] = useState<Tried | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [who, setWho] = useState<Who | null>(null);
  const [night, setNight] = useState<Night | null>(null);
  const run = () => {
    setTried({ result: simulate(PRACTICE, set), set });
    setRuns((n) => n + 1);
  };
  const grade = () => {
    const result = simulate(HIDDEN, set);
    setLast({ result, set });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setGuess({}); setOpened(false); setSet(FAIL_ONLY); setTried(null); setRuns(0);
    setFirst(null); setLast(null); setAttempts(0); setWho(null); setNight(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Morning guess={guess} setGuess={setGuess} opened={opened} onOpen={() => setOpened(true)} onDone={() => go(1)} />}
      {step === 1 && <Practice set={set} setSet={setSet} tried={tried} runs={runs} onRun={run} onDone={() => go(2)} />}
      {step === 2 && <Grading set={set} setSet={setSet} first={first} last={last} attempts={attempts} onGrade={grade} onDone={() => go(3)} />}
      {step === 3 && first && last && (
        <TakeAway first={first} last={last} attempts={attempts} guess={guess} who={who} setWho={setWho} night={night} setNight={setNight} onRestart={restart} />
      )}
    </SimFrame>
  );
}
