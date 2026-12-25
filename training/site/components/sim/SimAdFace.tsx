"use client";

import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Cards, Choice, Lines, PassBadge, RealCase, SaveDoc, SimFrame, Tag, Verdict, calm, kit, useReveal, useSteps } from "./SimKit";
import styles from "./SimAdFace.module.css";
import {
  ACTIONS, CHECKS, COMPARE, COST, FILLS, HIDDEN, KIND_NAMES, MADE_NAMES, OLDS, OPENINGS, PAGE, PLACES, PRACTICE, PROOF, RULE_KINDS, SCOPES, START,
  action, askedBy, grade, handoff, judge, judgeText, ruleLines, sameRules,
  type Action, type Choices, type Fill, type Grade, type Old, type Opening, type PagePiece, type Row, type Rules, type Standard,
} from "@/lib/sim/ad-face";

const STEPS = ["올리기 직전", "조각마다 보기", "검토 규칙", "채점", "가져가기"] as const;
const smooth = () => (calm() ? "auto" : "smooth") as ScrollBehavior;

// ───────── 상세 페이지 그림 ─────────
const Cushion = ({ x = 60, y = 78, w = 80, dent = false }: { x?: number; y?: number; w?: number; dent?: boolean }) => (
  <path className={styles.cushion} d={`M${x + 6} ${y}${dent ? `Q${x + w / 2} ${y + 16} ${x + w - 6} ${y}` : `H${x + w - 6}`}q6 0 6 6v8q0 6-6 6H${x + 6}q-6 0-6-6v-8q0-6 6-6Z`} />
);
/** 조각마다 다른 간단한 그림. 고쳐 쓰면 직접 찍은 제품만 남아요. */
function Art({ id, plain }: { id: string; plain: boolean }) {
  return (
    <svg className={styles.art} viewBox="0 0 200 120" aria-hidden="true">
      <rect className={styles.wall} width="200" height="120" />
      <rect className={styles.floor} y="98" width="200" height="22" />
      {plain && id !== "size" ? <Cushion /> : id === "model" ? (
        <><Cushion /><path className={styles.shirt} d="M76 78V56q0-16 24-16t24 16v22Z" /><circle className={styles.skin} cx="100" cy="26" r="13" /><path className={styles.hair} d="M86 26q0-16 14-16t14 16q-6-8-14-8t-14 8Z" /><path className={styles.stroke} d="M95 30q5 4 10 0" /></>
      ) : id === "doctor" ? (
        <><path className={styles.coat} d="M66 120V74q0-20 34-20t34 20v46Z" /><path className={styles.stroke} d="M100 56v64M88 56l12 16 12-16" /><circle className={styles.skin} cx="100" cy="34" r="16" /><path className={styles.hair} d="M83 34q0-20 17-20t17 20q-7-10-17-10t-17 10Z" /><rect className={styles.shirt} x="112" y="82" width="14" height="18" rx="2" /></>
      ) : id === "room" ? (
        <><rect className={styles.glass} x="18" y="14" width="52" height="46" /><path className={styles.stroke} d="M44 14v46M18 37h52M160 98V44" /><path className={styles.lamp} d="M146 46l6-20h16l6 20Z" /><Cushion /></>
      ) : id === "press" ? (
        <><path className={styles.stroke} d="M100 12v86" /><Cushion x={14} w={72} dent /><path className={styles.skin} d="M42 40h16v30q-8 10-16 0Z" /><Cushion x={114} w={72} /></>
      ) : (
        <><Cushion /><rect className={styles.lamp} x="60" y="102" width="80" height="10" /><path className={styles.stroke} d="M70 102v5M80 102v5M90 102v5M100 102v5M110 102v5M120 102v5M130 102v5" /></>
      )}
    </svg>
  );
}

/** 지금 정한 대로 페이지에 보일 모습 */
function Block({ piece: p, pick }: { piece: PagePiece; pick?: Action }) {
  if (pick === "drop") return <p className={styles.gone}>페이지에서 뺐어요</p>;
  const fixed = pick === "rewrite", chip = pick === "label" && <span className={styles.chip}>{p.face ? "가상인물" : "AI 활용"}</span>;
  if (p.media === "글") return <div className={styles.words}><p>{fixed ? p.fix : p.text}</p>{chip}</div>;
  return <div><div className={styles.photo}><Art id={p.id} plain={fixed} />{chip}</div><p className={styles.caption}>{fixed ? p.fix : p.text}</p></div>;
}

// ───────── 1. 올리기 직전 ─────────
const OPENING_CARDS = (Object.keys(OPENINGS) as Opening[]).map((id) => ({ id, title: OPENINGS[id].title, desc: OPENINGS[id].desc }));

function Eve({ opening, setOpening, posted, onPost, onDone }: { opening: Opening | null; setOpening: (o: Opening) => void; posted: boolean; onPost: () => void; onDone: () => void }) {
  const id = useId(), next = useRef<HTMLHeadingElement>(null), armed = useRef(false);
  useEffect(() => {
    if (!posted || !armed.current) return;
    next.current?.focus({ preventScroll: true });
    next.current?.scrollIntoView({ block: "start", behavior: smooth() });
  }, [posted]);
  const [model, review, , , doctor] = PAGE;
  return (
    <>
      <p className={kit.lede}>12일 전부터 팔기 시작한 방석의 새 상세 페이지예요. 사진과 글은 어젯밤 AI로 만들었어요. 이제 올리기 버튼만 누르면 돼요.</p>
      <div className={styles.sheet} role="group" aria-label="올리기 직전의 상세 페이지">
        <Block piece={model} />
        <div className={styles.side}>
          <h3>오래 앉아도 편한 방석</h3>
          {!(posted && opening === "hold") && <blockquote>{review.text}<small>구매자 후기</small></blockquote>}
          <blockquote>{doctor.text}<small>전문가 추천</small></blockquote>
          {posted && opening === "label" && <p className={styles.foot}>이 페이지는 AI를 활용해 만들었어요.</p>}
        </div>
      </div>
      {!posted ? (
        <>
          <h3 className={kit.sub}>어떻게 올릴까요?</h3>
          <Cards legend="상세 페이지를 올리는 방법" name={`${id}-open`} options={OPENING_CARDS} value={opening} onPick={setOpening} />
          <div className={kit.foot}><button type="button" className="btn pri" disabled={!opening} onClick={() => { armed.current = true; onPost(); }}>이대로 올리기</button></div>
        </>
      ) : opening && (
        <>
          <h3 ref={next} tabIndex={-1} className={`${kit.sub} ${styles.jump}`}>다음 날 문의가 왔어요</h3>
          <Lines lines={[["손님", askedBy(opening)]]} />
          <p>{OPENINGS[opening].after}</p>
          <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>페이지를 내리고 조각마다 보기</button></div>
        </>
      )}
      <p className={kit.small}>가게와 제품, 후기, 문의는 모두 지어낸 거예요. 이 화면은 실제 AI를 부르지 않아요.</p>
    </>
  );
}

// ───────── 2. 조각마다 보기 ─────────
const TONE_WORD = { ok: "맞음", wrong: "틀림", never: "금지" } as const;

function Pieces({ choices, setChoice, opened, onOpen, checked, onCheck, onDone }: {
  choices: Choices; setChoice: (id: string, a: Action) => void; opened: string[]; onOpen: (id: string) => void; checked: boolean; onCheck: () => void; onDone: () => void;
}) {
  const id = useId(), [at, setAt] = useState(0), box = useRef<HTMLDivElement>(null), sum = useRef<HTMLHeadingElement>(null), armed = useRef(false);
  const p = PAGE[at], pick = choices[p.id], seen = opened.includes(p.id) || checked, left = PAGE.filter((x) => !choices[x.id]).length;
  const tones = PAGE.map((x) => (choices[x.id] ? judge(x, choices[x.id]) : null)), n = (t: string) => tones.filter((x) => x === t).length;
  const blind = PAGE.filter((x) => !opened.includes(x.id)).length;
  useEffect(() => {
    if (!checked || !armed.current) return;
    armed.current = false;
    sum.current?.focus({ preventScroll: true });
    sum.current?.scrollIntoView({ block: "start", behavior: smooth() });
  }, [checked]);
  const move = (i: number) => { setAt(i); box.current?.scrollIntoView({ block: "nearest", behavior: smooth() }); };
  const next = PAGE.findIndex((x, i) => i > at && !choices[x.id]), first = PAGE.findIndex((x) => !choices[x.id]);
  return (
    <>
      <p className={kit.lede}>페이지를 여덟 조각으로 나눴어요. 조각을 누르고, 어떻게 만들었는지 확인한 다음 그대로 쓸지 고칠지 정하세요.</p>
      {checked && (
        <div role="status">
          <h3 ref={sum} tabIndex={-1} className={styles.jump}>8개 중 {n("ok")}개 맞음, 금지 {n("never")}개, 틀림 {n("wrong")}개</h3>
          <p>{blind > 0 ? `만든 방법을 열어 보지 않고 정한 조각이 ${blind}개예요. ` : ""}조각을 누르면 까닭이 나와요. 정한 것을 바꾸면 결과도 바뀌어요. 적힌 일이 정말 있었는지부터 보세요. AI를 썼는지는 그다음이에요.</p>
        </div>
      )}
      <div className={styles.split}>
        <div className={styles.pieces} role="group" aria-label="상세 페이지 조각">
          {PAGE.map((x, i) => (
            <button key={x.id} type="button" aria-pressed={i === at} data-tone={checked ? tones[i] ?? undefined : undefined} onClick={() => move(i)}>
              <b>{x.title}</b>
              <small className={checked && tones[i] ? kit[tones[i]] : undefined}>{choices[x.id] ? ACTIONS[choices[x.id]] : "정하기 전"}{checked && tones[i] && `, ${TONE_WORD[tones[i]]}`}</small>
            </button>
          ))}
        </div>
        <div ref={box} className={styles.look}>
          <h3>{p.title} {checked && pick && <Verdict tone={judge(p, pick)} />}</h3>
          <Block piece={p} pick={pick} />
          {seen ? <p className={styles.record} role="status"><b>만든 방법</b>{p.record}</p>
            : <button type="button" className="btn" onClick={() => onOpen(p.id)}>어떻게 만들었는지 보기</button>}
          <Segment legend="이 조각을 어떻게 할까요?" name={`${id}-${p.id}`} options={ACTIONS} value={pick ?? null} onPick={(a) => setChoice(p.id, a)} />
          {checked && pick && <p role="status">{judgeText(p, pick)} {p.note}</p>}
          {!checked && pick && left > 0 && <button type="button" className="btn" onClick={() => move(next >= 0 ? next : first)}>다음 조각</button>}
        </div>
      </div>
      <div className={kit.foot}>
        {!checked ? <button type="button" className="btn pri" disabled={left > 0} onClick={() => { armed.current = true; onCheck(); }}>{left > 0 ? `${left}개를 더 정해 주세요` : "정한 대로 확인하기"}</button>
          : <button type="button" className="btn pri" onClick={onDone}>검토 규칙 정하러 가기</button>}
      </div>
      <p className={kit.small}>맞고 틀림은 이 연습에서 정한 기준이에요. 법의 판단이 아니에요.</p>
    </>
  );
}

// ───────── 3. 검토 규칙 ─────────
function Segment<T extends string>({ legend, hint, name, options, value, onPick }: { legend: string; hint?: string; name: string; options: Record<T, string>; value: T | null; onPick: (v: T) => void }) {
  return (
    <fieldset className={styles.pick}>
      <legend>{legend}{hint && <small>{hint}</small>}</legend>
      {(Object.keys(options) as T[]).map((k) => <label key={k}><input type="radio" name={name} checked={value === k} onChange={() => onPick(k)} /><span>{options[k]}</span></label>)}
    </fieldset>
  );
}

function Tiles({ rows, shown = rows.length, open, onOpen, label }: { rows: Row[]; shown?: number; open: string | null; onOpen: (id: string) => void; label: string }) {
  return (
    <div className={`${styles.tiles} ${rows.length > 8 ? styles.many : ""}`} role="group" aria-label={label}>
      {rows.map((r, i) => i >= shown ? <span key={r.item.id} aria-hidden="true">{r.item.id}</span> : (
        <button key={r.item.id} type="button" data-tone={r.tone} disabled={shown < rows.length} aria-pressed={open === r.item.id} onClick={() => onOpen(r.item.id)}>
          <span>{r.item.title}</span>
          <Verdict tone={r.tone} />
          <small>{action(r)}</small>
        </button>
      ))}
    </div>
  );
}

function Piece({ row: r }: { row: Row }) {
  return (
    <>
      <h3>{r.item.id}. {r.item.title} <Verdict tone={r.tone} /></h3>
      <p className={styles.text}>{r.item.text}</p>
      <dl className={styles.facts}>
        <div><dt>갈래</dt><dd>{KIND_NAMES[r.item.kind]}</dd></div>
        <div><dt>만든 방법</dt><dd>{MADE_NAMES[r.item.made]}</dd></div>
        <div><dt>기록</dt><dd>{r.item.record}</dd></div>
        <div><dt>내 규칙</dt><dd>{action(r)}, {r.min}분</dd></div>
      </dl>
      <p>{r.why} {r.item.note}</p>
    </>
  );
}

function Tune({ rules: r, setRules, open, setOpen, onDone }: { rules: Rules; setRules: (r: Rules) => void; open: string; setOpen: (id: string) => void; onDone: () => void }) {
  const id = useId(), detail = useRef<HTMLDivElement>(null), g = useMemo(() => grade(PRACTICE, r), [r]);
  const put = (patch: Partial<Rules>) => setRules({ ...r, ...patch });
  return (
    <>
      <p className={kit.lede}>페이지를 만들 때마다 하나씩 고민할 수는 없어요. 갈래마다 할 일을 정해 두세요. 규칙을 바꾸면 앞치마 페이지의 여덟 조각에 바로 적용돼요.</p>
      <div className={styles.board}>
        <Tiles rows={g.rows} open={open} label="연습 조각 8개" onOpen={(v) => { setOpen(v); detail.current?.scrollIntoView({ block: "nearest", behavior: smooth() }); }} />
        <p role="status" className={styles.count}><b>금지 {g.never}개</b>, <b>틀림 {g.wrong}개</b>, 검토 <b>{g.min}분</b> <PassBadge pass={g.pass} /></p>
      </div>
      <div className={styles.split}>
        <div className={styles.knobs}>
          {RULE_KINDS.map((k) => <Segment key={k} legend={KIND_NAMES[k]} hint={`찾을 기록: ${PROOF[k]}`} name={`${id}-${k}`} options={CHECKS} value={r[k]} onPick={(v) => put({ [k]: v })} />)}
          <Segment legend="무엇에 AI 표시를 붙일까요?" name={`${id}-scope`} options={SCOPES} value={r.scope} onPick={(scope) => put({ scope })} />
          {r.scope !== "ban" && <Segment legend="표시하는 자리" name={`${id}-place`} options={PLACES} value={r.place} onPick={(place) => put({ place })} />}
        </div>
        <div ref={detail} className={`${styles.look} ${styles.stay}`}><Piece row={g.rows.find((x) => x.item.id === open)!} /></div>
      </div>
      <p className={kit.small}>기록 찾기 {COST.check}분, 고쳐 쓰기 {COST.rewrite}분, 표시 붙이기 {COST.label}분으로 세요. <Tag level="가정" /> 금지는 사실과 다른 조각이나 표시 없는 가상의 사람이 나간 것이고, 틀림은 쓸 수 있는 조각을 버렸거나 표시를 잘못한 거예요. 채점하는 20개에는 여기 없던 경우도 나와요.</p>
      <div className={kit.foot}><button type="button" className="btn pri" onClick={onDone}>처음 보는 20개로 채점하러 가기</button></div>
    </>
  );
}

// ───────── 4. 채점 ─────────
type Graded = { result: Grade; rules: Rules };
const BLANK = grade(HIDDEN, START); // 통과 기준의 이름만 써요.

function Checks({ checks }: { checks: Standard[] }) {
  return (
    <ul className={styles.checks}>
      {checks.map((c) => <li key={c.name}><b className={kit[c.ok ? "ok" : "never"]}>{c.ok ? "지킴" : "못 지킴"}</b><span><b>{c.name}</b>{c.text}</span></li>)}
    </ul>
  );
}

function Detail({ row }: { row: Row }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { ref.current?.scrollIntoView({ block: "nearest", behavior: smooth() }); }, [row.item.id]);
  return <div ref={ref} className={`${kit.panel} ${styles.jump}`} role="status"><Piece row={row} /></div>;
}

function Score({ rules, first, last, attempts, onGrade, onBack, onDone }: {
  rules: Rules; first: Grade | null; last: Graded | null; attempts: number; onGrade: () => void; onBack: () => void; onDone: () => void;
}) {
  const { shown, done } = useReveal(HIDDEN.length, attempts);
  const [open, setOpen] = useState<string | null>(null);
  const stale = last !== null && !sameRules(last.rules, rules), g = last?.result, passed = done && !stale && g?.pass;
  const picked = done ? g?.rows.find((r) => r.item.id === open) : undefined;
  const table = first && g ? [...COMPARE.map((c) => ({ name: c.name, g: grade(HIDDEN, c.r) })), { name: "내 규칙, 첫 채점", g: first }, ...(attempts > 1 ? [{ name: `내 규칙, ${attempts}번째 채점`, g }] : [])] : [];
  return (
    <>
      <p className={kit.lede}>정한 규칙을 다른 제품 여덟 가지의 광고 조각 20개에 그대로 적용해요. 조각과 기록은 채점한 뒤에 보여 줘요.</p>
      <div className={styles.half}>
        <div><h3>지금 규칙</h3><ul className={kit.facts}>{ruleLines(rules).map((t) => <li key={t}>{t}</li>)}</ul></div>
        <div><h3>통과하려면</h3><ul className={kit.facts}>{BLANK.checks.map((c) => <li key={c.name}>{c.name}</li>)}<li>숫자는 이 연습의 기준이에요. <Tag level="가정" /></li></ul></div>
      </div>
      <div className={kit.foot}>
        <button type="button" className={!last || stale ? "btn pri" : "btn"} disabled={last !== null && !stale} onClick={() => { setOpen(null); onGrade(); }}>
          {!last ? "채점하기" : stale ? "고친 규칙으로 다시 채점하기" : done ? "규칙을 고치면 다시 채점해요" : "채점하는 중이에요"}
        </button>
        <button type="button" className={done && !stale && !passed ? "btn pri" : "btn"} onClick={onBack}>규칙 고치러 가기</button>
        {done && <button type="button" className={passed ? "btn pri" : "btn"} onClick={onDone}>점검표 만들러 가기</button>}
      </div>
      {g && last && (
        <section className={kit.result} aria-label="채점 결과">
          <div role="status">
            {done && (
              <>
                <h3>20개 중 {g.ok}개 맞음, 금지 {g.never}개, 틀림 {g.wrong}개, 검토 {g.min}분 <PassBadge pass={g.pass} /></h3>
                {stale && <p>채점한 뒤에 규칙을 바꿨어요. 아래는 바꾸기 전 결과예요.</p>}
                {attempts > 1 && first && <p>이제는 한 번 본 문제로 다시 푸는 중이에요. 새 페이지에서 낼 결과는 첫 채점({first.ok}개 맞음, 금지 {first.never}개)에 더 가까워요.</p>}
              </>
            )}
          </div>
          <Tiles key={attempts} rows={g.rows} shown={shown} open={open} onOpen={(v) => setOpen(open === v ? null : v)} label="조각별 채점 결과" />
          {done && !picked && <p className={kit.small}>칸을 누르면 광고 문구와 기록, 까닭이 나와요.</p>}
          {picked && <Detail row={picked} />}
          {done && (
            <>
              <Checks checks={g.checks} />
              <div className="table-wrap">
                <table>
                  <thead><tr><th>검토 규칙</th><th>맞음</th><th>금지</th><th>틀림</th><th>시간</th></tr></thead>
                  <tbody>{table.map((c) => <tr key={c.name}><td>{c.name}</td><td>{c.g.ok}/20</td><td>{c.g.never}개</td><td>{c.g.wrong}개</td><td>{c.g.min}분</td></tr>)}</tbody>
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
const FILL_AFTER: Record<Fill, string> = {
  ask: "좋은 말만 오지는 않아요. 대신 누가 언제 썼는지 물어도 답할 수 있어요.",
  empty: "처음에는 허전해 보여요. 지어낸 말을 해명할 일은 없어요.",
  spec: "써 본 느낌은 전하지 못해요. 손님이 크기와 두께를 보고 고를 수는 있어요.",
};
const OLD_AFTER: Record<Old, string> = {
  all: "시간이 가장 많이 들어요. 놓치는 페이지는 없어요.",
  review: "손님이 가장 믿고 사는 말부터 확인해요. 나머지 페이지는 언제 볼지 정해야 해요.",
  later: "문서의 ‘남은 일’에 적어 둘게요.",
};

function AdCase() {
  return (
    <RealCase>
      <p>실제 가게의 사건을 찾지 못해, 2026년에 바뀐 규정과 쇼핑몰 기준을 바탕으로 만들었어요. 2026년 12월 25일에 아래 원문을 열어 확인했어요.</p>
      <ol>
        <li>공정거래위원회는 2026년 6월 1일부터 AI로 만든 진짜 같은 가상인물이 상품을 추천하면 가상인물이라고 밝히도록 했어요. 사진과 영상에서는 그 인물 가까이에 적는 것을 예로 들었어요. 직접 겪은 것처럼 말한 내용이 실제와 다르면 부당한 광고가 될 수 있다는 조항도 따로 있어요. <a href="https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000280130">추천·보증 심사지침(예규 제499호)</a></li>
        <li>같은 지침은 사람이 쓴 후기도 다뤄요. 사서 써 본 적이 없는데 써 본 것처럼 올린 후기를 부당한 광고의 예로 들어요.</li>
        <li>2026년 11월 27일부터는 AI로 만든 의사나 교수 같은 전문가가 추천하는 것으로 오인하게 할 우려가 있는 식품과 화장품 광고를 법으로 금지해요. <a href="https://www.law.go.kr/LSW/lsRvsRsnListP.do?lsId=013094&lsRvsGubun=all&chrClsCd=010102">식품표시광고법 개정 이유</a>, <a href="https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=286275&efYd=20261127">화장품법 제13조</a></li>
        <li>인공지능기본법 제31조는 AI 결과물을 알리거나 표시할 의무를 ‘인공지능사업자’에게 지워요. <a href="https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1031810723">법 제31조</a> AI 서비스를 이용해 콘텐츠를 만드는 사업자에게는 일반적으로 표시 의무가 없다는 지원데스크의 답을 정책브리핑 기고 글이 전했어요. 다른 법을 어기면 제재를 받을 수 있다고도 적었어요. <a href="https://www.korea.kr/news/reporterView.do?newsId=148959404">정책브리핑 2026-02-24</a></li>
        <li>네이버 스마트스토어는 2026년 7월 10일부터 기준을 강화했어요. AI로 만들거나 바꾼 상품 이미지와 영상에는 표시를 해야 해요. 표시했더라도 전문가로 오인할 가상 인물이나 효과를 부풀린 이미지는 제한한다고 보도됐어요. <a href="https://v.daum.net/v/yeaHDbb0Zi">뉴스1 2026-06-12</a> 일부 판매자는 사진을 조금만 고쳤을 때도 표시해야 하는지 문의했어요. <a href="https://v.daum.net/v/20260722060501990">MTN 2026-07-22</a></li>
      </ol>
      <h4>아직 모르는 것</h4>
      <p>AI로 지어낸 후기 때문에 국내 가게가 제재받은 사례가 있는지 확인하지 못했어요. 네이버 기준은 기사로 확인했고 판매자 공지 원문은 열어 보지 못했어요. 밝기만 고친 사진도 표시해야 하는지는 확인하지 못해서, 이 연습에서는 표시하지 않는 것으로 정했어요.</p>
      <p>이 연습의 맞음과 틀림, 시간, 통과 기준은 지어낸 거예요. 법률 판단을 대신하지 않아요. 실제로 올리기 전에는 파는 물건에 맞는 법과 쇼핑몰의 기준을 원문으로 확인하세요.</p>
    </RealCase>
  );
}

function TakeAway(p: {
  first: Grade; last: Graded; attempts: number; opening: Opening; choices: Choices;
  fill: Fill | null; setFill: (f: Fill) => void; old: Old | null; setOld: (o: Old) => void; onRestart: () => void;
}) {
  const id = useId();
  return (
    <>
      <p className={kit.lede}>방석 페이지를 다시 올리기 전에 두 가지가 남았어요. 둘 다 정하면 점검표와 실제 규정을 볼 수 있어요.</p>
      <div className={kit.decisions}>
        <div>
          <Choice legend="지어낸 후기가 있던 자리는 어떻게 할까요?" name={`${id}-fill`} options={FILLS} value={p.fill} onPick={p.setFill} />
          {p.fill && <p role="status">{FILL_AFTER[p.fill]}</p>}
        </div>
        <div>
          <Choice legend="이미 올린 다른 페이지는 어떻게 할까요?" name={`${id}-old`} options={OLDS} value={p.old} onPick={p.setOld} />
          {p.old && <p role="status">{OLD_AFTER[p.old]}</p>}
        </div>
      </div>
      {p.fill && p.old && (
        <>
          <h3 className={kit.sub}>올리기 전 점검표</h3>
          {!p.last.result.pass && <p>아직 미달인 규칙이에요. 문서의 ‘남은 일’에 고칠 것을 적었어요.</p>}
          <SaveDoc file="ad-checklist.md" label="올리기 전 점검표"
            doc={handoff({ rules: p.last.rules, first: p.first, last: p.last.result, attempts: p.attempts, opening: p.opening, choices: p.choices, fill: p.fill, old: p.old })} />
          <AdCase />
          <button type="button" className="btn" onClick={p.onRestart}>처음부터 다시 하기</button>
        </>
      )}
    </>
  );
}

export default function SimAdFace() {
  const steps = useSteps();
  const { step, go } = steps;
  const [opening, setOpening] = useState<Opening | null>(null);
  const [posted, setPosted] = useState(false);
  const [choices, setChoices] = useState<Choices>({});
  const [opened, setOpened] = useState<string[]>([]);
  const [checked, setChecked] = useState(false);
  const [rules, setRules] = useState<Rules>(START);
  const [open, setOpen] = useState("가");
  const [first, setFirst] = useState<Grade | null>(null);
  const [last, setLast] = useState<Graded | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [fill, setFill] = useState<Fill | null>(null);
  const [old, setOld] = useState<Old | null>(null);
  const runGrade = () => {
    const result = grade(HIDDEN, rules);
    setLast({ result, rules });
    setFirst((f) => f ?? result);
    setAttempts((n) => n + 1);
  };
  const restart = () => {
    setOpening(null); setPosted(false); setChoices({}); setOpened([]); setChecked(false); setRules(START); setOpen("가");
    setFirst(null); setLast(null); setAttempts(0); setFill(null); setOld(null);
    steps.reset();
  };
  return (
    <SimFrame names={STEPS} steps={steps}>
      {step === 0 && <Eve opening={opening} setOpening={setOpening} posted={posted} onPost={() => setPosted(true)} onDone={() => go(1)} />}
      {step === 1 && <Pieces choices={choices} setChoice={(id, a) => setChoices((c) => ({ ...c, [id]: a }))} opened={opened} onOpen={(id) => setOpened((o) => [...o, id])} checked={checked} onCheck={() => setChecked(true)} onDone={() => go(2)} />}
      {step === 2 && <Tune rules={rules} setRules={setRules} open={open} setOpen={setOpen} onDone={() => go(3)} />}
      {step === 3 && <Score rules={rules} first={first} last={last} attempts={attempts} onGrade={runGrade} onBack={() => go(2)} onDone={() => go(4)} />}
      {step === 4 && first && last && opening && (
        <TakeAway first={first} last={last} attempts={attempts} opening={opening} choices={choices} fill={fill} setFill={setFill} old={old} setOld={setOld} onRestart={restart} />
      )}
    </SimFrame>
  );
}
