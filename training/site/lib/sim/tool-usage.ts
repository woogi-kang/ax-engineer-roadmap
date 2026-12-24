// "고쳐서 늘어난 걸까요?" 시뮬레이션(/ax/sim/tool-usage/)의 사용 기록과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-tool-usage.test.mjs)가 같은 함수를 써요. 회사, 도구, 숫자는 모두 지어낸 것이에요.
// 재는 함수(measure)는 관측 기록(Log)만 받아요. 실제 효과(truth)는 채점(grade)에서 견줄 때만 써요.

/** 기록은 고치기 전 8주와 고친 뒤 16주예요. 0~7번 칸이 고치기 전이에요. */
export const PRE = 8;
export const POST = 16;
export type Tool = { name: string; runs: number[]; done: number[] };
export type Log = { fixed: Tool; pool: Tool[] };
/** truth: 끝까지 쓴 횟수가 고친 덕분에 몇 % 늘었는지. 0이면 효과가 없어요. */
export type Case = { id: string; title: string; change: string; log: Log; truth: number; note: string };

// ───────── 사용 기록 만들기 ─────────
type Pattern = "flat" | "zig" | "monthly" | "rising" | "falling" | "hump";
/** 도구마다 평소에 움직이는 모양. 같은 모양끼리는 회사 일에도 똑같이 흔들려요. */
const PATTERNS: Record<Pattern, (i: number) => number> = {
  flat: () => 0,
  zig: (i) => (i % 2 ? 0.24 : -0.24),
  monthly: (i) => (i % 4 === 0 ? 0.6 : -0.2),
  rising: (i) => -0.3 + 0.075 * i,
  falling: (i) => 0.32 - 0.07 * Math.min(i, 14),
  hump: (i) => [-0.3, -0.1, 0.2, 0.4, 0.35, 0.1, -0.2, -0.35][i] ?? -0.05,
};
/** 고친 때에 회사에서 있었던 일. w는 고친 뒤 몇째 주인지예요. */
const EVENTS = {
  none: () => 0,
  promo: (w: number) => (w <= 8 ? 0.75 : 0.5),
  review: (w: number) => (w <= 6 ? 0.95 : 0.3),
  holiday: (w: number) => (w <= 6 ? -0.42 : -0.2),
};
/** 고친 효과가 늘 같지 않은 두 경우. pop은 첫 주만 늘고, slow는 3주쯤 걸려 퍼져요. */
const SHAPES = {
  pop: (w: number) => [0, 0.55, 0.08][w] ?? 0,
  slow: (w: number) => [0, 0.02, 0.15, 0.5, 0.7][w] ?? 0.75,
};
/** lift: 끝까지 쓴 횟수에 준 효과. opens: 연 횟수에 준 효과(없으면 lift와 같음). twin: 같은 모양인 도구의 자리. dip: 고치기 전 마지막 몇 주를 거의 못 썼는지 */
type Spec = {
  id: string; title: string; change: string; note: string; pattern: Pattern; event: keyof typeof EVENTS;
  lift: number | keyof typeof SHAPES; opens?: number; twin: number; dip?: number;
};

const POOL = [
  "회의록 요약기", "법무 질문 분류", "협력사 문의 분류", "견적 비교", "선박 사양 찾기", "안전 수칙 찾기", "부품 이름 통일", "통근 버스 안내", "비용 분류",
  "전화번호 찾기", "사내 용어 풀이", "계약서 요약", "식단 알림", "일지 맞춤법", "외국어 메일 답장", "시험 성적 정리", "게시판 요약",
];

/** 고정된 순서로 0 이상 1 미만의 수를 내요. 같은 seed면 늘 같은 순서예요. */
function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function build(spec: Spec, no: number, seed: number): Case {
  const roll = dice(seed * 1009 + no * 7919);
  const wobble = () => 1 + (roll() + roll() + roll() - 1.5) * 0.11;
  const none = () => 0;
  const use = (name: string, pattern: Pattern, share: number, opens: (w: number) => number, lift: (w: number) => number, dip = 0): Tool => {
    const base = 70 + Math.round(roll() * 110), rate = 0.5 + roll() * 0.25;
    const runs: number[] = [], done: number[] = [];
    for (let i = 0; i < PRE + POST; i++) {
      const w = i - PRE + 1;
      const usual = base * (1 + PATTERNS[pattern](i)) * (w > 0 ? 1 + share * EVENTS[spec.event](w) : 1) * (w <= 0 && w > -dip ? 0.3 : 1);
      runs.push(Math.round(usual * wobble() * (w > 0 ? 1 + opens(w) : 1)));
      done.push(Math.min(runs[i], Math.round(usual * rate * wobble() * (w > 0 ? 1 + lift(w) : 1))));
    }
    return { name, runs, done };
  };
  const steady = spec.lift;
  const lift = typeof steady === "number" ? () => steady : SHAPES[steady];
  const fixed = use(spec.title, spec.pattern, 1, spec.opens === undefined ? lift : () => spec.opens!, lift, spec.dip);
  const others = (Object.keys(PATTERNS) as Pattern[]).filter((p) => p !== spec.pattern);
  const pool = Array.from({ length: 6 }, (_, j) => {
    const name = POOL[(no * 5 + j) % POOL.length];
    return j === spec.twin ? use(name, spec.pattern, 1, none, none) : use(name, others[(no + j) % others.length], [0, 0.2, -0.3, 0.1][(no + j) % 4], none, none);
  });
  const truth = typeof steady === "number" ? Math.round(steady * 100) : steady === "slow" ? 75 : 0;
  return { id: spec.id, title: spec.title, change: spec.change, note: spec.note, log: { fixed, pool }, truth };
}

const PRACTICE_SPECS: Spec[] = [
  { id: "가", title: "규정 찾기", change: "답에 조항 번호를 붙였어요.", pattern: "zig", event: "promo", lift: 0, twin: 3, note: "사내 AI 주간에 고쳤어요. 손대지 않은 도구도 그 주부터 함께 늘었어요." },
  { id: "나", title: "메일 초안 쓰기", change: "사내 첫 화면에 바로 가기를 뒀어요.", pattern: "hump", event: "none", lift: 0, opens: 0.85, twin: 1, note: "여는 사람은 늘었지만 열어 보고 그냥 닫았어요. 연 횟수만 세면 성공처럼 보여요." },
  { id: "다", title: "주간 보고 모으기", change: "화면 색과 그림을 바꿨어요.", pattern: "flat", event: "none", lift: "pop", twin: 4, note: "첫 주에 구경하러 온 사람이 많았어요. 둘째 주부터 원래대로 돌아왔어요." },
  { id: "라", title: "자재 문의 답변", change: "답을 세 줄로 줄였어요.", pattern: "monthly", event: "holiday", lift: 0.6, twin: 2, note: "휴가철이라 다른 도구는 크게 줄었는데 이 도구는 버텼어요. 숫자가 안 늘어도 효과가 있을 때가 있어요." },
  { id: "마", title: "번역 도우미", change: "사내 용어집을 넣었어요.", pattern: "zig", event: "none", lift: 0.5, twin: 5, note: "회사에 별일이 없을 때 고쳤고, 늘어난 만큼 계속 썼어요." },
  { id: "바", title: "엑셀 수식 도우미", change: "도중에 멈추는 오류를 고쳤어요.", pattern: "hump", event: "none", lift: 0.55, opens: 0.02, twin: 3, note: "여는 횟수는 그대로예요. 전에는 쓰다가 멈췄고, 고친 뒤에는 끝까지 썼어요." },
];
const HIDDEN_SPECS: Spec[] = [
  { id: "1", title: "회의실 찾기", change: "예약 버튼을 키웠어요.", pattern: "hump", event: "promo", lift: 0, twin: 2, note: "사내 홍보 주간과 겹쳤어요. 비슷하게 움직이던 도구도 같은 만큼 늘었어요." },
  { id: "2", title: "용접 기록 정리", change: "말로 적을 수 있게 했어요.", pattern: "monthly", event: "holiday", lift: 0.6, twin: 4, note: "휴가철에 혼자 버틴 도구예요. 앞뒤만 보면 줄어든 것처럼 보여요." },
  { id: "3", title: "뉴스 모으기", change: "컴퓨터를 켜면 저절로 열리게 했어요.", pattern: "flat", event: "none", lift: 0, opens: 0.9, twin: 0, note: "저절로 열린 것도 연 횟수에 들어가요. 끝까지 읽은 횟수는 그대로예요." },
  { id: "4", title: "표 정리", change: "붙여 넣기 한 번으로 줄였어요.", pattern: "zig", event: "none", lift: 0.5, twin: 3, note: "조용한 때에 고쳐서 효과가 잘 보이는 경우예요." },
  { id: "5", title: "특허 찾기", change: "목록 글자를 키웠어요.", pattern: "rising", event: "none", lift: 0, twin: 5, note: "고치기 전부터 매주 조금씩 늘고 있었어요. 고치지 않았어도 이만큼 늘었을 거예요." },
  { id: "6", title: "도면 번호 찾기", change: "찾는 순서를 바꿨어요.", pattern: "hump", event: "none", lift: "slow", twin: 1, note: "새 순서에 익숙해지는 데 3주쯤 걸렸어요. 일찍 재면 효과가 없다고 나와요." },
  { id: "7", title: "교육 자료 찾기", change: "안내 문구를 바꿨어요.", pattern: "monthly", event: "review", lift: 0, twin: 3, note: "인사평가를 앞두고 교육 시간을 채우려는 사람이 몰렸어요. 문구 덕분이 아니에요." },
  { id: "8", title: "공문 초안 쓰기", change: "예문 열 개를 넣었어요.", pattern: "falling", event: "none", lift: 0.6, twin: 2, note: "줄어들던 도구예요. 앞뒤만 보면 제자리인데, 같이 줄던 도구는 훨씬 더 줄었어요." },
  { id: "9", title: "발표 자료 초안", change: "새 표지 그림을 넣었어요.", pattern: "zig", event: "none", lift: "pop", twin: 4, note: "첫 주에만 늘었어요. 1~2주만 재면 구경하러 온 사람까지 효과로 세요." },
  { id: "10", title: "품질 기록 요약", change: "긴 기록에서 멈추던 문제를 고쳤어요.", pattern: "rising", event: "none", lift: 0.55, opens: 0.03, twin: 1, note: "여는 횟수로는 보이지 않는 효과예요. 끝까지 쓴 횟수가 늘었어요." },
  { id: "11", title: "사진 이름 붙이기", change: "버튼 이름을 바꿨어요.", pattern: "zig", event: "none", lift: 0, dip: 1, twin: 5, note: "고치기 바로 전주에 서버 점검으로 거의 못 썼어요. 그 주만 기준으로 삼으면 무엇을 고쳐도 늘어 보여요." },
  { id: "12", title: "보고서 맞춤법", change: "고칠 곳에 밑줄을 그어 줬어요.", pattern: "hump", event: "promo", lift: 0.5, twin: 3, note: "홍보 주간에 다들 늘었지만 이 도구는 그보다 더 늘었어요." },
  { id: "13", title: "설문 정리", change: "메뉴 순서를 바꿨어요.", pattern: "falling", event: "none", lift: 0, twin: 2, note: "줄어들던 대로 계속 줄었어요. 메뉴 순서는 영향이 없었어요." },
  { id: "14", title: "일정 정리", change: "단축키를 넣었어요.", pattern: "flat", event: "none", lift: 0.12, twin: 4, note: "효과가 있지만 작아요. 주마다 흔들리는 폭과 비슷해서 잡으려면 훨씬 오래 재야 해요." },
  { id: "15", title: "성과 문장 쓰기", change: "평가 화면에 창을 띄웠어요.", pattern: "zig", event: "review", lift: 0, opens: 0.5, twin: 1, note: "평가 기간이라 다들 늘었고, 창까지 저절로 떠서 연 횟수가 부풀었어요." },
  { id: "16", title: "재고 확인", change: "현장 휴대폰에서 열리게 했어요.", pattern: "monthly", event: "none", lift: 0.6, twin: 3, note: "월말마다 튀는 도구예요. 월말이 어느 쪽에 들어가느냐에 따라 앞뒤 비교가 달라져요." },
];

/** 흔들림만 다른 같은 문제들. 테스트가 운으로 통과하지 않는지 여러 번 바꿔 봐요. */
export const practiceSet = (seed: number): Case[] => PRACTICE_SPECS.map((s, i) => build(s, i + 1, seed));
export const hiddenSet = (seed: number): Case[] => HIDDEN_SPECS.map((s, i) => build(s, i + 11, seed));
export const PRACTICE = practiceSet(7);
export const HIDDEN = hiddenSet(7);

// ───────── 첫 화면과 짝 고르기 ─────────
/** 고친 도구 4개와 고치지 않은 36개를 합친 주별 연 횟수. 앞 8주, 고친 뒤 4주예요. */
export const OPENING = {
  fixed: [402, 418, 395, 421, 409, 398, 415, 406, 561, 702, 748, 771],
  rest: [3410, 3545, 3380, 3492, 3561, 3437, 3520, 3475, 4602, 5718, 6089, 6270],
};
export const PAIRING = build(
  { id: "0", title: "출장비 정리", change: "영수증을 한 번에 여러 장 올리게 했어요.", pattern: "hump", event: "promo", lift: 0, twin: 4, note: "" }, 37, 7,
);
/** 후보를 고르고 싶게 만드는 까닭. 모두 움직임과는 관계가 없어요. */
export const PAIR_FACTS = ["만든 팀이 같아요", "쓰는 부서가 같아요", "화면이 가장 비슷해요", "같은 달에 만들었어요", "만든 팀도 부서도 달라요", "만든 회사가 같아요"];

// ───────── 재는 방법 ─────────
export const PAIRS = { none: "안 둬요", any: "아무 도구나", similar: "움직임이 비슷한 도구" } as const;
export const COUNTS = { runs: "연 횟수", done: "끝까지 쓴 횟수" } as const;
/** pre, post: 고치기 전과 고친 뒤에 재는 주 수. min: 효과로 볼 최소 차이(%p) */
export type Method = { pair: keyof typeof PAIRS; count: keyof typeof COUNTS; pre: number; post: number; min: number };
export const RANGE = { pre: [1, 8, 1], post: [1, 8, 1], min: [5, 60, 5] } as const;
/** 회사가 지금까지 쓰던 방법. 학습자도 여기서 시작해요. */
export const START: Method = { pair: "none", count: "runs", pre: 4, post: 4, min: 10 };

const mean = (a: readonly number[], from: number, to: number) => a.slice(from, to).reduce((s, v) => s + v, 0) / (to - from);
/** 고치기 전 평균과 견줘 고친 뒤 평균이 몇 % 달라졌는지 */
export const change = (a: readonly number[], pre: number, post: number) => Math.round((mean(a, PRE, PRE + post) / mean(a, PRE - pre, PRE) - 1) * 100);
/** 고치기 전 평균을 100으로 바꾼 값. 크기가 다른 도구를 한 그래프에 겹쳐요. */
export const scaled = (a: readonly number[], pre: number) => a.map((v) => (v / mean(a, PRE - pre, PRE)) * 100);
/** 고치기 전에 두 도구의 움직임이 주마다 평균 얼마나 어긋났는지. 0이면 똑같이 움직였어요. */
export function mismatch(a: readonly number[], b: readonly number[], pre: number): number {
  const x = scaled(a, pre), y = scaled(b, pre);
  return x.slice(PRE - pre, PRE).reduce((s, v, i) => s + Math.abs(v - y[PRE - pre + i]), 0) / pre;
}
const closest = (log: Log, m: Pick<Method, "count" | "pre">) => {
  const gaps = log.pool.map((t) => mismatch(log.fixed[m.count], t[m.count], m.pre));
  return gaps.indexOf(Math.min(...gaps));
};

export type Look = { post: number; own: number; other: number | null; diff: number };
/** again이 있으면 첫 결과가 애매해서 같은 기간을 한 번 더 잰 것이에요. */
export type Reading = { pick: number | null; first: Look; again: Look | null; last: Look; go: boolean };

/** 관측 기록에 재는 방법을 그대로 적용해요. 차이가 기준의 절반과 기준 사이면 한 번 더 재요. */
export function measure(log: Log, m: Method): Reading {
  const pick = m.pair === "none" ? null : m.pair === "any" ? 0 : closest(log, m);
  const look = (post: number): Look => {
    const own = change(log.fixed[m.count], m.pre, post);
    const other = pick === null ? null : change(log.pool[pick][m.count], m.pre, post);
    return { post, own, other, diff: own - (other ?? 0) };
  };
  const first = look(m.post);
  const again = first.diff < m.min && first.diff >= m.min / 2 ? look(m.post * 2) : null;
  const last = again ?? first;
  return { pick, first, again, last, go: last.diff >= m.min };
}

/** 짝 고르기 화면. 고치기 전 8주와 고친 뒤 4주의 연 횟수로 재요. */
export function pairing(pick: number) {
  const { fixed, pool } = PAIRING.log;
  const own = change(fixed.runs, PRE, 4), other = change(pool[pick].runs, PRE, 4);
  return { post: 4, own, other, diff: own - other, gap: Math.round(mismatch(fixed.runs, pool[pick].runs, PRE)) };
}
export const BEST_PAIR = closest(PAIRING.log, { count: "runs", pre: PRE });

// ───────── 채점 ─────────
export type Tone = "ok" | "wrong" | "never";
export type Row = { item: Case; reading: Reading; tone: Tone; why: string };
export type Check = { ok: boolean; name: string; text: string };
export type Grade = { rows: Row[]; ok: number; never: number; wrong: number; weeks: number; checks: Check[]; pass: boolean };
/** 재는 기간은 개선 한 건에 평균 6주까지, 틀림은 여덟 건에 하나까지예요(가정). */
export const WEEKS_LIMIT = 6;
export const wrongLimit = (n: number) => Math.floor(n / 8);

export const sign = (n: number) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : "0");
const moved = (n: number, end: "어요" | "고") => (n ? `${Math.abs(n)}% ${n > 0 ? "늘었" : "줄었"}${end}` : `그대로였${end}`);
export const action = (r: Reading) => `${r.again ? "더 재고 " : ""}${r.go ? "넓히기" : "멈추기"}`;

export function grade(cases: readonly Case[], m: Method): Grade {
  const rows = cases.map((item): Row => {
    const reading = measure(item.log, m);
    const tone: Tone = reading.go === (item.truth > 0) ? "ok" : reading.go ? "never" : "wrong";
    return { item, reading, tone, why: explain(item, reading, m) };
  });
  const count = (t: Tone) => rows.filter((r) => r.tone === t).length;
  const never = count("never"), wrong = count("wrong"), limit = wrongLimit(rows.length);
  const weeks = rows.reduce((s, r) => s + r.reading.last.post, 0) / rows.length;
  const checks: Check[] = [
    { name: "효과 없는 개선을 넓히지 않기", ok: never === 0, text: never ? `효과가 없는데 넓히기로 한 개선이 ${never}건이에요.` : "효과 없는 개선은 모두 멈췄어요." },
    { name: limit ? `효과 있는 개선을 멈춘 것은 ${limit}건까지` : "효과 있는 개선을 멈추지 않기", ok: wrong <= limit, text: wrong ? `효과가 있는데 멈춘 개선이 ${wrong}건이에요.` : "효과 있는 개선은 모두 넓혔어요." },
    { name: `재는 기간은 한 건에 평균 ${WEEKS_LIMIT}주까지`, ok: weeks <= WEEKS_LIMIT, text: `고친 뒤 결정할 때까지 평균 ${weeks.toFixed(1)}주가 걸렸어요.` },
  ];
  return { rows, ok: count("ok"), never, wrong, weeks, checks, pass: checks.every((c) => c.ok) };
}

function explain(item: Case, r: Reading, m: Method): string {
  const { first, again } = r;
  const seen = first.other === null
    ? `고친 뒤 ${first.post}주 동안 ${COUNTS[m.count]}는 ${moved(first.own, "어요")}. 견줄 도구가 없어서 이 숫자를 그대로 썼어요.`
    : `고친 도구는 ${moved(first.own, "고")}, 견줄 도구(${item.log.pool[r.pick!].name})는 ${moved(first.other, "어요")}. 빼면 ${sign(first.diff)}%p예요.`;
  const more = again ? ` 기준 ${m.min}%p에는 모자라지만 절반은 넘어서 ${first.post}주를 더 쟀어요. ${again.post}주로 다시 재니 ${sign(again.diff)}%p였어요.` : "";
  const end = r.go ? `기준 ${m.min}%p 이상이라 넓히기로 했어요.` : again ? "그래도 기준에 못 미쳐 멈췄어요." : `기준 ${m.min}%p의 절반에도 못 미쳐 멈췄어요.`;
  return `${seen}${more} ${end} ${item.truth ? `이 자료는 고친 뒤 끝까지 쓴 횟수가 ${item.truth}% 더 늘도록 만들었어요.` : "이 자료는 고친 효과가 없게 만들었어요."}`;
}

/** 채점 뒤에 내 방법과 견주는 네 가지 */
export const COMPARE: { name: string; m: Method }[] = [
  { name: "회사가 쓰던 방법 (앞뒤 4주의 연 횟수)", m: START },
  { name: "아무 도구나 하나 견주기", m: { pair: "any", count: "done", pre: 8, post: 4, min: 20 } },
  { name: "비슷한 도구와 견주되 1주만 재기", m: { pair: "similar", count: "done", pre: 8, post: 1, min: 20 } },
  { name: "비슷한 도구와 견주고 8주씩 재기", m: { pair: "similar", count: "done", pre: 8, post: 8, min: 20 } },
];

export const methodLines = (m: Method): string[] => [
  `견줄 도구: ${m.pair === "none" ? "두지 않음" : m.pair === "any" ? "목록 맨 위 도구 하나" : "고치기 전 움직임이 가장 비슷한 도구 하나"}`,
  `세는 것: ${COUNTS[m.count]}`,
  `고치기 전 ${m.pre}주와 고친 뒤 ${m.post}주를 견줌`,
  `차이가 ${m.min}%p 이상이면 넓히기, ${m.min / 2}%p보다 작으면 멈추기, 그 사이면 ${m.post}주 더 재기`,
];

// ───────── 보고와 문서 ─────────
const UP = change(OPENING.fixed, PRE, 4), REST_UP = change(OPENING.rest, PRE, 4);
export const RISE = { fixed: UP, rest: REST_UP };
export const CLAIMS = {
  credit: `고친 덕분에 사용이 ${UP}% 늘었다`,
  rise: `고친 뒤 사용이 ${UP}% 늘었다. 이유는 모른다`,
  hold: "숫자를 빼고 나중에 다시 보고한다",
} as const;
export type Claim = keyof typeof CLAIMS;
export const REPORTS = {
  both: `고친 도구는 ${UP}%, 고치지 않은 도구는 ${REST_UP}% 늘었다. 고친 덕분이라고 볼 근거는 아직 없다.`,
  credit: `고친 덕분에 사용이 ${UP}% 늘었다.`,
  later: "사용 숫자는 빼고, 견줄 도구를 정해 다시 잰 뒤에 보고한다.",
} as const;
export type Report = keyof typeof REPORTS;
export const NEXT = { before: "고치기 전에 견줄 도구를 적어 둔다", after: "고친 뒤에 결과를 보고 견줄 도구를 찾는다", split: "일부 부서에만 먼저 고쳐 준다", undecided: "아직 정하지 않음" } as const;
export type Next = keyof typeof NEXT;

const score = (g: Grade) => `맞음 ${g.ok}/${g.rows.length}, 금지 ${g.never}건, 틀림 ${g.wrong}건, 재는 기간 평균 ${g.weeks.toFixed(1)}주`;

/** 학습자의 결정으로 채우는 재는 방법 문서 */
export function handoff(o: { method: Method; first: Grade; last: Grade; attempts: number; claim: Claim; pick: number; report: Report; next: Next }): string {
  const { method: m, last } = o, pair = pairing(o.pick), name = PAIRING.log.pool[o.pick].name;
  const missed = last.rows.filter((r) => r.tone !== "ok");
  const todo = [
    last.never > 0 && `효과 없는 개선 ${last.never}건을 넓히기로 한 까닭을 찾아 방법 고치기`,
    !last.checks[1].ok && `효과 있는 개선 ${last.wrong}건을 멈춘 까닭을 찾아 방법 고치기`,
    !last.checks[2].ok && `재는 기간을 평균 ${WEEKS_LIMIT}주 이하로 줄이기`,
    m.pair === "none" && "회사 전체가 함께 늘거나 줄 때 견줄 도구 두기",
    m.pair === "any" && "견줄 도구를 고르는 기준 정하기",
    m.count === "runs" && "끝까지 쓴 횟수도 기록하기",
    o.report === "credit" && `보고한 ${UP}%에 고치지 않은 도구의 ${REST_UP}%가 섞여 있다고 다시 알리기`,
    o.report === "later" && "다시 보고할 날짜 정하기",
    o.next === "undecided" && "다음 개선을 어떻게 시작할지 정하기",
    o.next === "after" && "견줄 도구를 결과를 보기 전에 고르도록 순서 바꾸기",
    o.next === "split" && "먼저 고쳐 줄 부서와 나중에 줄 부서를 나누는 기준 정하기",
    "견줄 도구의 사용자가 고친 도구로 옮겨 가지 않았는지 확인하기",
    "움직임이 비슷한 도구가 없을 때 어떻게 잴지 정하기",
  ].filter(Boolean);
  return [
    "# AI 도구 개선 효과를 재는 방법 (연습)",
    "",
    "가상 회사 A조선의 시뮬레이션에서 만든 연습 문서다. 도구와 숫자는 모두 지어낸 것이다.",
    "",
    "## 임원 보고 문장",
    "",
    `- ${REPORTS[o.report]}`,
    "",
    "## 재는 방법",
    "",
    ...methodLines(m).map((t) => `- ${t}`),
    `- 다음 개선을 시작하는 방법: ${NEXT[o.next]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 금지 0건, 틀림 ${wrongLimit(last.rows.length)}건 이하, 재는 기간 평균 ${WEEKS_LIMIT}주 이하 → ${last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- ${r.tone === "never" ? "금지" : "틀림"} ${r.item.id}번 ${r.item.title}: ${action(r.reading)}, 계산한 차이 ${sign(r.reading.last.diff)}%p, 실제 효과 ${r.item.truth}%`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 처음 판단",
    "",
    `- 고친 도구의 그래프만 보고 적으려던 문장: ${CLAIMS[o.claim]}`,
    `- 출장비 정리와 견줄 도구로 고른 것: ${name} (고치기 전 어긋난 정도 ${pair.gap}, 계산한 효과 ${sign(pair.diff)}%p)`,
    "",
    "## 가정으로 정한 것",
    "",
    "- 끝까지 쓴 횟수가 늘어야 효과가 있다고 봤다.",
    "- 틀림과 재는 기간의 한도는 연습을 위해 정했다.",
    "",
  ].join("\n");
}
