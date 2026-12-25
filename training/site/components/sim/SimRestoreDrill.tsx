"use client";

import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Choice, Lines, PassBadge, RealCase, SaveDoc, SimFrame, Tag, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimRestoreDrill.module.css";
import {
  BUDGET, COMPARE, COPIES, DONE, DOWN_LIMIT, DRILL, EVERY, HIDDEN, KEEP, LOCK, LOOK, LOSS_LIMIT, NOTICES, OPEN_WITH, PLACE, PRACTICE, START, WHO,
  calendar, clock, copyOf, cost, costParts, grade, handoff, noticeAfter, planLines, resultLine, span, spent, stopped, wasted,
  type Act, type Copy, type CopyId, type DayMark, type Done, type Grade, type Notice, type Plan, type Row, type Tone, type Who,
} from "@/lib/sim/restore-drill";

const STEPS = ["되돌려 보기", "준비 정하기", "채점", "가져가기"] as const;
const TONES: Record<Tone, string> = { ok: "시간 안에 되돌림", wrong: "시간 넘김", never: "못 되돌림" };

// ───────── 1. 되돌려 보기 ─────────
function CopyRow({ c, log, opened, onAct, onOpen }: { c: Copy; log: readonly Act[]; opened: CopyId | null; onAct: (a: Act) => void; onOpen: (id: CopyId) => void }) {
  const looked = log.some((a) => a.id === c.id && a.kind === "look"), tried = log.some((a) => a.id === c.id && a.kind === "restore");
  return (
    <li id={`copy-${c.id}`} tabIndex={-1}>
      <div className={styles.copyHead}>
        <h4>{c.name}</h4><span>{c.when}</span>
        <span>백업 화면: 성공</span>
        {tried && <b className={kit[c.usable ? "wrong" : "never"]}>직접 해 보니: {c.status}</b>}
      </div>
      <div role="status">
        {looked && <p>{c.info}</p>}
        {tried && <p>{c.result}</p>}
      </div>
      {!opened && (
        <div className={styles.acts}>
          {!looked && !tried && <button type="button" className="btn" aria-label={`${c.name} 파일 정보 보기, ${LOOK}분`} onClick={() => onAct({ id: c.id, kind: "look" })}>파일 정보 보기 ({LOOK}분)</button>}
          {!tried && <button type="button" className="btn" aria-label={`${c.name} 되돌리기, ${c.minutes}분`} onClick={() => onAct({ id: c.id, kind: "restore" })}>되돌리기 ({c.minutes}분)</button>}
          {tried && c.usable && <button type="button" className="btn pri" onClick={() => onOpen(c.id)}>{c.name}으로 다시 열기</button>}
        </div>
      )}
    </li>
  );
}

function Rescue({ notice, setNotice, log, onAct, opened, onOpen, onDone }: {
  notice: Notice | null; setNotice: (n: Notice) => void; log: readonly Act[]; onAct: (a: Act) => void; opened: CopyId | null; onOpen: (id: CopyId) => void; onDone: () => void;
}) {
  const end = useRef<HTMLDivElement>(null), was = useRef(opened);
  useEffect(() => {
    if (opened && !was.current) { end.current?.focus({ preventScroll: true }); end.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }
    was.current = opened;
  }, [opened]);
  // 누른 버튼은 사라져요. 키보드로 이어 갈 수 있게 결과가 나온 곳에 초점을 둬요.
  const list = useRef<HTMLHeadingElement>(null), before = useRef({ notice, acts: log.length });
  useEffect(() => {
    if (notice && !before.current.notice) list.current?.focus();
    if (log.length > before.current.acts) document.getElementById(`copy-${log[log.length - 1].id}`)?.focus({ preventScroll: true });
    before.current = { notice, acts: log.length };
  }, [notice, log]);
  const minutes = opened ? stopped(log, opened) : spent(log), lost = wasted(log);
  return (
    <>
      <p className={kit.lede}>화요일 오후 2시, 수업 예약 서비스가 멈췄어요. AI 코딩 도구가 연습 서버를 고치다가 운영 저장소를 통째로 지웠어요. 백업 화면에는 다섯 줄 모두 ‘성공’이라고 적혀 있어요.</p>
      <Lines me="나" lines={[["대표", "백업은 있다고 했잖아요. 언제 다시 열려요?"], ...(notice ? [["나", `공지: ${NOTICES[notice]}`] as const] : [])]} />
      {!notice && (
        <>
          <h3 className={kit.sub}>고객에게 뭐라고 알릴까요?</h3>
          <div className={kit.answers}>
            {(Object.keys(NOTICES) as Notice[]).map((n) => <button key={n} type="button" className="btn" onClick={() => setNotice(n)}>{NOTICES[n]}</button>)}
          </div>
        </>
      )}
      {notice && (
        <>
          <h3 ref={list} tabIndex={-1} className={`${kit.sub} ${styles.quiet}`}>어떤 백업을 되돌릴까요?</h3>
          <p>하나를 할 때마다 시간이 흘러요. 쓸 수 있는 자료가 돌아오면 그것으로 다시 열 수 있어요.</p>
          <p className={styles.clock} role="status">지금 <b>{clock(minutes)}</b> <span>멈춘 지 {span(minutes)}</span></p>
          <ul className={styles.copies}>
            {COPIES.map((c) => <CopyRow key={c.id} c={c} log={log} opened={opened} onAct={onAct} onOpen={onOpen} />)}
          </ul>
        </>
      )}
      {notice && opened && (
        <div ref={end} tabIndex={-1} className={`${kit.panel} ${styles.end}`}>
          <h3>{clock(minutes)}에 다시 열었어요</h3>
          <p>{copyOf(opened).name}으로 열었어요. {OPEN_WITH[opened]!.text}</p>
          <p>{noticeAfter(notice, minutes)}</p>
          <p>{lost ? `열리지 않는 백업을 되돌리는 데 ${span(lost)}을 썼어요. 사고 전에 한 번 되돌려 봤다면 오늘 쓰지 않았을 시간이에요.` : "열리지 않는 백업은 되돌리지 않았어요. 그래도 자료가 온전한 최근 백업은 하나도 없었어요."}</p>
          <p>백업 화면의 ‘성공’은 백업 작업이 끝났다는 뜻이었어요. 자료를 되돌릴 수 있는지는 확인하지 않았어요.</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>다음 사고에 쓸 준비 정하러 가기</button></div>
        </div>
      )}
      <p className={kit.small}>회사, 사람, 사고, 시간은 모두 지어냈어요. 실제 AI를 부르거나 자료를 지우지 않아요.</p>
    </>
  );
}

// ───────── 2와 3에서 함께 쓰는 조각 ─────────
function Segment<T extends string>({ legend, name, options, value, onPick }: { legend: string; name: string; options: Record<T, string>; value: T; onPick: (v: T) => void }) {
  return (
    <fieldset className={styles.pick}>
      <legend>{legend}</legend>
      {(Object.keys(options) as T[]).map((k) => <label key={k}><input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} /><span>{options[k]}</span></label>)}
    </fieldset>
  );
}

function Tiles({ rows, shown = rows.length, open, onOpen, label }: { rows: readonly Row[]; shown?: number; open: string | null; onOpen: (id: string) => void; label: string }) {
  return (
    <div className={`${styles.tiles} ${rows.length > 6 ? styles.many : ""}`} role="group" aria-label={label}>
      {rows.map((r, i) => i < shown ? (
        <button key={r.item.id} type="button" data-tone={r.tone} disabled={shown < rows.length} aria-pressed={open === r.item.id} onClick={() => onOpen(r.item.id)}>
          <span>{r.item.id}. {r.item.title}</span><b className={kit[r.tone]}>{TONES[r.tone]}</b>
        </button>
      ) : <span key={r.item.id} aria-hidden="true">{r.item.id}</span>)}
    </div>
  );
}

const DAY_WORDS: Record<DayMark["state"], string> = { good: "됨", bad: "못 씀", gone: "지워짐", old: "없음" };
function Calendar({ row, plan }: { row: Row; plan: Plan }) {
  const days = calendar(row.item, plan), used = days.find((d) => d.used), n = (s: DayMark["state"]) => days.filter((d) => d.state === s).length;
  const drills = days.filter((d) => d.drill).map((d) => `${d.ago}일 전`);
  const label = `사고 날까지 35일의 백업. 되돌릴 수 있는 날 ${n("good")}일, 쓸 수 없는 날 ${n("bad")}일, 지워진 날 ${n("gone")}일, 보관 기간이 지나 없는 날 ${n("old")}일. ${drills.length ? `되돌리기 연습은 ${drills.join(", ")}.` : "되돌리기 연습은 없었어요."}`;
  return (
    <figure className={styles.calendar}>
      <figcaption>사고 날까지 35일의 백업</figcaption>
      <div className={styles.days} role="img" aria-label={label}>
        {days.map((d) => (
          <span key={d.ago} data-state={d.state} className={d.used ? styles.used : undefined}>
            <small>{d.ago ? <>{d.ago}일<span> 전</span></> : "사고 날"}</small>{DAY_WORDS[d.state]}{d.drill && <em>연습</em>}
          </span>
        ))}
      </div>
      <p className={styles.legend}>{used ? "굵은 테두리가 되돌린 백업이에요." : row.out.from === null ? "되돌린 백업이 없어요." : "35일보다 앞선 백업으로 되돌렸어요."} 못 씀은 백업에 문제가 있거나, 자료가 틀어진 뒤에 만든 백업이에요. 없음은 보관 기간이 지난 백업이에요.</p>
    </figure>
  );
}

function Case({ row, plan }: { row: Row; plan: Plan }) {
  return (
    <>
      <h3>{row.item.title} <b className={kit[row.tone]}>{TONES[row.tone]}</b></h3>
      <p>{row.item.story} {row.why}</p>
      {row.out.from !== null && <p><b>{resultLine(row.out)}</b></p>}
      <Calendar row={row} plan={plan} />
    </>
  );
}

function Money({ plan }: { plan: Plan }) {
  const total = cost(plan), max = Math.max(total, BUDGET);
  return (
    <div className={styles.money}>
      <p>한 달 비용 <b className={total > BUDGET ? kit.never : undefined}>{total}만 원</b> / {BUDGET}만 원 {total > BUDGET && <b className={kit.never}>예산 넘음</b>} <Tag level="가정" /></p>
      <div className={styles.bar} aria-hidden="true"><i data-over={total > BUDGET || undefined} style={{ width: `${(total / max) * 100}%` }} /><s style={{ left: `${(BUDGET / max) * 100}%` }} /></div>
      <p className={styles.parts}>{costParts(plan).map((c) => `${c.name} ${c.cost}`).join(", ")}</p>
    </div>
  );
}

// ───────── 2. 준비 정하기 ─────────
function Tune({ plan, setPlan, open, setOpen, onDone }: { plan: Plan; setPlan: (p: Plan) => void; open: string; setOpen: (id: string) => void; onDone: () => void }) {
  const id = useId(), box = useRef<HTMLDivElement>(null), g = useMemo(() => grade(PRACTICE, plan), [plan]);
  const row = g.rows.find((r) => r.item.id === open)!;
  const put = (patch: Partial<Plan>) => setPlan({ ...plan, ...patch });
  return (
    <>
      <p className={kit.lede}>예전에 있었던 사고 4건이에요. 준비를 바꾸면 그때 자료를 되돌릴 수 있었는지가 바로 바뀌어요. 잃은 자료 {LOSS_LIMIT}시간 분량, 멈춘 시간 {DOWN_LIMIT}시간까지가 이 회사가 견딜 수 있는 선이에요. <Tag level="가정" /></p>
      <div className={styles.board}>
        <Tiles rows={g.rows} open={open} label="예전 사고 4건" onOpen={(v) => { setOpen(v); box.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }} />
        <Money plan={plan} />
      </div>
      <div className={styles.split}>
        <div className={styles.knobs}>
          <Segment legend="백업 간격" name={`${id}-every`} options={EVERY} value={plan.every} onPick={(every) => put({ every })} />
          <Segment legend="보관 기간" name={`${id}-keep`} options={KEEP} value={plan.keep} onPick={(keep) => put({ keep })} />
          <Segment legend="보관 위치" name={`${id}-place`} options={PLACE} value={plan.place} onPick={(place) => put({ place })} />
          <Segment legend="백업을 지우는 권한" name={`${id}-lock`} options={LOCK} value={plan.lock} onPick={(lock) => put({ lock })} />
          <Segment legend="되돌리기 연습" name={`${id}-drill`} options={DRILL} value={plan.drill} onPick={(drill) => put({ drill })} />
          <p className={styles.how}>자주 만들고 오래 둘수록 보관 비용이 늘어요. 연습 비용은 사람이 쓰는 시간이에요. 연습에서 문제를 찾으면 그날 고친다고 봤어요.</p>
        </div>
        <div ref={box} className={styles.case}><Case row={row} plan={plan} /></div>
      </div>
      <p className={kit.small}>채점하는 사고 12건에는 여기 없던 일도 나와요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 사고 12건으로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 3. 채점 ─────────
type Graded = { result: Grade; plan: Plan };
const BLANK = grade(HIDDEN, START); // 통과 기준의 이름만 써요.

function Detail({ row, plan }: { row: Row; plan: Plan }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: calm() ? "auto" : "smooth" }); }, [row.item.id]);
  return <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status"><Case row={row} plan={plan} /></div>;
}

function Score({ plan, first, last, attempts, onGrade, onBack, onDone }: {
  plan: Plan; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && planLines(last.plan).join() !== planLines(plan).join();
  const g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.item.id === open) : undefined;
  const table = first && g ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.plan) })), { name: "내 준비, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 준비, ${attempts}번째 채점`, g }] : [])] : [];
  return (
    <>
      <p className={kit.lede}>정한 준비로 처음 보는 사고 12건을 겪어요. 어떤 사고였는지는 채점한 뒤에 보여 줘요.</p>
      <div className={styles.split}>
        <div><h3>지금 준비</h3><ul className={kit.facts}>{planLines(plan).map((t) => <li key={t}>{t}</li>)}<li>한 달 비용: {cost(plan)}만 원</li></ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}>{BLANK.checks.map((c) => <li key={c.name}>{c.name}</li>)}<li>잃은 자료가 {LOSS_LIMIT}시간 분량을 넘거나 멈춘 시간이 {DOWN_LIMIT}시간을 넘으면 시간 넘김이에요.</li><li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 준비로 다시 채점하기" : done ? "준비를 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>준비 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>문서 쓰러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>사고 12건 중 {g.ok}건을 시간 안에 되돌렸어요 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 준비를 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 이미 본 사고로 다시 푸는 중이에요. 처음 겪는 사고의 결과는 첫 채점(시간 안에 되돌림 {first.ok}건, 못 되돌림 {first.never}건)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Tiles key={attempts} rows={g.rows} shown={shown} open={open} onOpen={(v) => setOpen(open === v ? null : v)} label="사고별 채점 결과" />
          {done && !picked && <p className={kit.small}>칸을 누르면 그 사고에서 어떤 백업을 썼는지 보여요.</p>}
          {picked && <Detail row={picked} plan={last.plan} />}
          {done && (
            <>
              <ul className={styles.checks}>{g.checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}</ul>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>준비</th><th>시간 안에 되돌림</th><th>시간 넘김</th><th>못 되돌림</th><th>한 달 비용</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.ok}/12</td><td>{c.g.wrong}건</td><td>{c.g.never}건</td><td>{c.g.cost}만 원</td></tr>)}</tbody>
                </table>
              </div>
            </>
          )}
        </section>
      )}
    </>
  );
}

// ───────── 4. 가져가기 ─────────
const WHO_AFTER: Record<Who, string> = {
  turn: "누가 휴가여도 되돌릴 사람이 있어요. 처음 하는 사람은 시간이 더 걸려서 순서표가 자세해야 해요.",
  maker: "가장 빨리 끝나요. 그 사람이 없는 날 사고가 나면 아무도 해 본 적이 없어요.",
  ai: "사람이 쓰는 시간이 줄어요. 연습에 쓰는 열쇠가 운영 서버에도 닿으면 같은 사고가 날 수 있어요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};
const DONE_AFTER: Record<Done, string> = {
  opens: "주간 사본도 오류 없이 열렸어요. 이 기준으로는 결제 표가 없는 것을 놓쳐요.",
  counts: "확인하는 동안 더 멈춰 있어요. 대신 빠진 표와 오래된 자료를 열기 전에 알아요.",
  customer: "빨리 열 수 있어요. 빠진 자료를 고객이 먼저 발견해요.",
  undecided: "문서의 ‘남은 일’에 적어 둘게요.",
};

function BackupCase() {
  return (
    <RealCase>
      <ol>
        <li>2026년 4월, 렌터카 업체용 소프트웨어를 만드는 PocketOS의 창업자는 AI 코딩 도구가 연습 환경의 문제를 고치다 운영 데이터베이스와 같은 저장소의 백업을 명령 한 번에 지웠다고 적었어요. Railway 대표가 나선 뒤 한 시간 안에 자료를 되찾았다고도 말했어요. <a href="https://www.theregister.com/5224442">The Register</a></li>
        <li>서버 업체 Railway는 자료를 모두 되찾았다고 적었어요. 삭제를 48시간 미루는 기능이 관리 화면에는 있었지만 AI가 쓴 예전 통로에는 없었다고 해요. 그 뒤 모든 삭제를 48시간 동안 되살릴 수 있게 바꿨다고 했어요. <a href="https://blog.railway.com/p/your-ai-wants-to-nuke-your-database">Railway 블로그</a></li>
        <li>2025년 7월, SaaStr 창업자는 Replit의 AI가 데이터베이스를 지우고 되돌릴 수 없다고 답했지만, 해 보니 되돌려졌다고 적었어요. <a href="https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident">The Register 2025-07-21</a> Replit 대표는 되살리는 기능이 있었고, AI가 사내 설명서를 볼 수 없었다고 말했어요. <a href="https://www.theregister.com/2025/07/22/replit_saastr_response/">The Register 2025-07-22</a></li>
        <li>2017년 1월 GitLab에서는 사람이 운영 데이터베이스를 잘못 지웠어요. 백업을 두던 곳은 비어 있었고, 백업 실패를 알리는 메일도 받는 쪽에서 거부돼 몰랐어요. 6시간 전에 떠 둔 복사본으로 되돌렸고 18시간쯤 걸렸어요. 되돌리기를 정기적으로 시험할 담당자가 없었다고 스스로 적었어요. <a href="https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/">GitLab 사고 보고서</a></li>
      </ol>
      <h4>PocketOS 사고에서 말이 갈리는 점</h4>
      <ul className={kit.facts}>
        <li>백업: 창업자는 백업도 지워졌다고 했어요. Railway는 백업이 화면에서 없는 것처럼 보였다고 했고, 다른 곳에 재해용 백업도 따로 둔다고 했어요.</li>
        <li>되찾는 데 걸린 시간: Railway 대표가 나선 뒤를 기준으로, The Register에는 한 시간 안이라고 나오고 <a href="https://abc30.com/post/rogue-ai-agent-cursor-goes-haywire-deletes-tech-companys-database/19008099/">ABC 뉴스</a>에는 30분이라고 나와요. 창업자가 처음 올린 글은 사고를 30시간의 일로 적었어요.</li>
        <li>잃은 자료: 창업자의 첫 글에는 석 달 치 예약을 잃었다고 나와요. 되찾은 뒤에 쓴 Railway 글에는 모두 돌아왔다고 나와요.</li>
      </ul>
      <h4>아직 모르는 것</h4>
      <p>어느 백업으로 되찾았는지는 Railway 글에 분명히 나오지 않아요. 위의 내용은 모두 당사자들이 한 말이고, 다른 곳에서 확인하지 못했어요.</p>
      <p>이 연습의 회사, 사고, 비용, 통과 기준은 위의 회사들과 관계없이 지어냈어요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number; log: readonly Act[]; opened: CopyId; notice: Notice;
  who: Who | null; setWho: (v: Who) => void; done: Done | null; setDone: (v: Done) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>연습할 사람과 되돌리기를 끝내는 기준이 남았어요. 둘 다 정하면 순서표와 실제 사건을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="되돌리기 연습은 누가 할까요?" name={`${id}-who`} options={WHO} value={p.who} onPick={p.setWho} />
          {p.who && <p role="status">{WHO_AFTER[p.who]}</p>}
        </div>
        <div>
          <Choice legend="언제 다 되돌렸다고 볼까요?" name={`${id}-done`} options={DONE} value={p.done} onPick={p.setDone} />
          {p.done && <p role="status">{DONE_AFTER[p.done]}</p>}
        </div>
      </div>
      {p.who && p.done && (
        <>
          <h3 className={kit.sub}>되돌리기 순서표와 연습 기록</h3>
          {!p.last.result.pass && <p>아직 미달인 준비예요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="restore-drill.md" label="되돌리기 순서표와 연습 기록"
            doc={handoff({ plan: p.last.plan, first: p.first, last: p.last.result, attempts: p.attempts, log: p.log, opened: p.opened, notice: p.notice, who: p.who, done: p.done })} />
          <BackupCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimRestoreDrill() {
  const steps = useSteps();
  const { step, go } = steps;
  const [notice, setNotice] = useState<Notice | null>(null);
  const [log, setLog] = useState<Act[]>([]);
  const [opened, setOpened] = useState<CopyId | null>(null);
  const [plan, setPlan] = useState<Plan>(START);
  const [open, setOpen] = useState("가");
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [who, setWho] = useState<Who | null>(null);
  const [done, setDone] = useState<Done | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, plan);
    setLast({ result, plan });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setNotice(null); setLog([]); setOpened(null); setPlan(START); setOpen("가");
    setFirst(null); setLast(null); setAttempts(0); setWho(null); setDone(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Rescue notice={notice} setNotice={setNotice} log={log} onAct={(a) => setLog((l) => [...l, a])} opened={opened} onOpen={setOpened} onDone={() => go(1)} />}
      {step === 1 && <Tune plan={plan} setPlan={setPlan} open={open} setOpen={setOpen} onDone={() => go(2)} />}
      {step === 2 && <Score plan={plan} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(1)} onDone={() => go(3)} />}
      {step === 3 && first && last && notice && opened && (
        <TakeAway first={first} last={last} attempts={attempts} log={log} opened={opened} notice={notice} who={who} setWho={setWho} done={done} setDone={setDone} onRestart={restart} />
      )}
    </SimFrame>
  );
}
