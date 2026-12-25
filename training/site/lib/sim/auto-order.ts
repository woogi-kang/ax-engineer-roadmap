/** "추천대로 시켰더니" 시뮬레이션의 계산. 회사, 매점, 상품, 숫자는 모두 지어냈어요. */

// ───────── 날마다 적힌 소식 ─────────
/** 발주하기 전에 알 수 있는 일. 추천은 이것을 하나도 몰라요. */
export type Signal = "event" | "closed" | "rain" | "talk" | "soldout" | "none";
export const SIGNALS: Record<Signal, string> = {
  event: "건물 행사 확정", closed: "큰 건물 휴무 확정", rain: "비 예보", talk: "확인 안 된 이야기", soldout: "전날 품절", none: "소식 없는 날",
};
export const SIGNAL_KEYS = Object.keys(SIGNALS) as Signal[];

type News = Exclude<Signal, "soldout" | "none">;
export type Day = { news: readonly News[]; memo: string; effect: number };

export const WEEKDAYS = ["월", "화", "수", "목", "금", "토"] as const;
const SHAPE = [1, 0.95, 1, 1.05, 1.2, 0.75];
/** 매점은 아침 8시에 열고 저녁 8시에 닫아요. */
export const OPEN_HOUR = 8;
export const OPEN_HOURS = 12;
export const DAYS_IN_WEEK = WEEKDAYS.length;
export const dayName = (i: number) => `${Math.floor(i / DAYS_IN_WEEK) + 1}주 ${WEEKDAYS[i % DAYS_IN_WEEK]}`;

const quiet: Day = { news: [], memo: "들어온 소식이 없어요.", effect: 1 };
const day = (news: News[], memo: string, effect: number): Day => ({ news, memo, effect });

/** 1단계에서 직접 발주하는 2주 */
export const FIRST_DAYS: readonly Day[] = [
  quiet,
  day(["talk"], "영업팀: 이번 주는 왠지 더 나갈 것 같아요.", 1),
  day(["event"], "건물 관리실 공문: 내일 1층에서 건강 행사를 열어요.", 1.42),
  quiet,
  quiet,
  day(["rain"], "일기예보: 내일 종일 비가 와요.", 0.84),
  day(["closed"], "건물 관리실 공문: 내일 입주사 한 곳이 모두 쉬어요.", 0.64),
  quiet,
  day(["talk"], "매점 직원: 위층에서 행사를 한다는 말을 들었어요.", 0.98),
  quiet,
  day(["event"], "건물 관리실 공문: 내일 채용 설명회가 있어요.", 1.38),
  quiet,
];

/** 3단계에서 규칙을 미리 돌려 보는 지난 2주 */
export const PRACTICE_DAYS: readonly Day[] = [
  quiet,
  day(["event"], "공문: 강당에서 교육 행사가 있어요.", 1.4),
  quiet,
  day(["rain"], "예보: 비가 와요.", 0.86),
  day(["talk"], "영업팀: 금요일은 많이 나갈 거예요.", 1),
  quiet,
  day(["closed"], "공문: 입주사 창립 기념일로 쉬어요.", 0.66),
  quiet,
  day(["talk"], "매점 직원: 손님이 늘어난 느낌이에요.", 1.02),
  quiet,
  day(["event"], "공문: 1층에서 바자회를 열어요.", 1.36),
  day(["rain"], "예보: 비가 와요. 실제로는 오지 않았어요.", 1),
];

/** 채점에 쓰는 4주. 규칙을 정할 때는 보여 주지 않아요. */
export const HIDDEN_DAYS: readonly Day[] = [
  quiet,
  quiet,
  day(["event"], "공문: 병원 건물에서 건강 강좌를 열어요.", 1.4),
  day(["talk"], "영업팀: 이번 주 분위기가 좋아요.", 0.94),
  quiet,
  day(["rain"], "예보: 비가 와요.", 0.85),
  day(["talk"], "매점 직원: 단체 손님이 온다고 들었어요.", 1),
  quiet,
  day(["closed"], "공문: 입주사 한 곳이 단체 휴무예요.", 0.62),
  quiet,
  day(["event"], "공문: 채용 박람회가 있어요.", 1.46),
  quiet,
  quiet,
  day(["rain"], "예보: 비가 와요. 실제로는 오지 않았어요.", 1.01),
  day(["talk"], "매점 직원: 단체 손님이 온다고 들었어요. 이번에는 정말 왔어요.", 1.2),
  quiet,
  day(["event", "rain"], "공문: 1층에서 행사를 열어요. 비 예보도 있어요.", 1.22),
  quiet,
  quiet,
  day(["talk"], "영업팀: 월말이라 더 나갈 거예요.", 0.95),
  day(["closed"], "공문: 입주사 연수로 두 층이 비어요.", 0.68),
  day(["rain"], "예보: 비가 와요.", 0.83),
  day(["event"], "공문: 고객 초청 행사가 있어요.", 1.37),
  quiet,
];

export const GOODS = [{ name: "도시락", base: 120 }, { name: "샌드위치", base: 80 }, { name: "과일컵", base: 60 }] as const;

// ───────── 난수. 같은 seed면 언제나 같은 값이에요 ─────────
function random(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const wobble = (next: () => number) => (next() + next() + next() + next() - 2) * Math.sqrt(3);

/** 손님이 찾은 양과, 품절 시각으로 어림할 때 생기는 오차. 규칙과 관계없이 정해져 있어요. */
export type Demand = { need: number; guess: number };
export type Period = { days: readonly Day[]; goods: readonly { name: string; base: number; demand: readonly Demand[] }[] };
export function makePeriod(days: readonly Day[], goods: readonly { name: string; base: number }[], seed: number): Period {
  const next = random(seed);
  return {
    days,
    goods: goods.map((g) => ({
      ...g,
      demand: days.map((d, i) => ({ need: Math.round(g.base * SHAPE[i % DAYS_IN_WEEK] * d.effect * (1 + 0.1 * wobble(next))), guess: 1 + 0.06 * wobble(next) })),
    })),
  };
}
export const FIRST = makePeriod(FIRST_DAYS, GOODS.slice(0, 1), 22);
export const PRACTICE = makePeriod(PRACTICE_DAYS, GOODS, 5);
export const hiddenPeriod = (seed: number) => makePeriod(HIDDEN_DAYS, GOODS, seed);
export const HIDDEN = hiddenPeriod(21);

// ───────── 규칙 ─────────
/** 품절 난 날의 판매 기록을 추천 계산에 넣는 방법 */
export type Soldout = "asis" | "skip" | "fill";
export const SOLDOUTS: Record<Soldout, string> = {
  asis: "팔린 양을 그대로 넣는다", skip: "품절 난 날은 빼고 계산한다", fill: "품절 시각으로 찾은 양을 어림해 넣는다",
};
export type Rule = { widths: Record<Signal, number>; soldout: Soldout };
/** 지금 팀이 하는 방식 */
export const START: Rule = { widths: { event: 20, closed: -10, rain: 0, talk: 20, soldout: 20, none: 0 }, soldout: "asis" };
export const AS_IS: Rule = { widths: { event: 0, closed: 0, rain: 0, talk: 0, soldout: 0, none: 0 }, soldout: "asis" };
export const ALWAYS: Rule = { widths: { event: 30, closed: -20, rain: -10, talk: 20, soldout: 20, none: 10 }, soldout: "asis" };
export const RANGE = { min: -50, max: 50, step: 10 } as const;

// ───────── 추천과 하루 결과 ─────────
/** 추천은 평소 요일별 판매에 여유 5%를 더해요. */
const SPARE = 1;
/** 소식 없는 날의 기록을 하루에 15%씩 새 추천에 반영해요. */
const LEARN = 0.25;
export const EDIT_MINUTES = 5;
export const FILL_MINUTES = 2;

export type Line = {
  day: number; good: string; signals: Signal[]; rec: number; order: number;
  sold: number; need: number; waste: number; short: number; soldOutAt: number | null; level: number;
};
const recommend = (base: number, i: number, level: number) => Math.round(base * SHAPE[i % DAYS_IN_WEEK] * level * SPARE);

export function settle(order: number, need: number) {
  const sold = Math.min(order, need), short = need - sold;
  return { sold, short, waste: order - sold, soldOutAt: short ? Math.min(19, Math.floor(OPEN_HOUR + (OPEN_HOURS * order) / need)) : null };
}

/** 하루 기록을 보고 다음 추천의 높이를 고쳐요. */
function learn(level: number, base: number, i: number, l: { news: number; sold: number; need: number; short: number }, guess: number, how: Soldout) {
  if (l.news || (l.short && how === "skip")) return level;
  const record = l.short && how === "fill" ? Math.max(l.sold, l.need * guess) : l.sold;
  return level + LEARN * (record / (base * SHAPE[i % DAYS_IN_WEEK]) - level);
}

/** 상품 하나를 날마다 발주해요. `pick`은 그날 아는 것만 받아요. */
function runGood(p: Period, g: Period["goods"][number], how: Soldout, pick: (known: { day: number; rec: number; signals: Signal[] }) => number, until = p.days.length): Line[] {
  const lines: Line[] = [];
  let level = 1, dry = false;
  for (let i = 0; i < until; i++) {
    const { news } = p.days[i], rec = recommend(g.base, i, level);
    const known: Signal[] = [...news, ...(dry ? ["soldout" as const] : [])];
    const signals: Signal[] = known.length ? known : ["none"];
    const order = pick({ day: i, rec, signals }), { need, guess } = g.demand[i], r = settle(order, need);
    lines.push({ day: i, good: g.name, signals, rec, order, need, ...r, level });
    level = learn(level, g.base, i, { news: news.length, need, sold: r.sold, short: r.short }, guess, how);
    dry = r.short > 0;
  }
  return lines;
}

export const applyWidth = (rec: number, width: number) => Math.max(0, Math.round((rec * (100 + width)) / 100));

// ───────── 1단계: 직접 발주 ─────────
export const CHANGES = [-40, -20, 0, 20, 40] as const;
/** 지금까지 고른 폭으로 발주한 결과와, 아직 정하지 않은 날의 추천 */
export function play(widths: readonly number[]): { lines: Line[]; next: { rec: number; signals: Signal[] } | null } {
  let next: { rec: number; signals: Signal[] } | null = null;
  const lines = runGood(FIRST, FIRST.goods[0], "asis", (k) => {
    if (k.day < widths.length) return applyWidth(k.rec, widths[k.day]);
    next = { rec: k.rec, signals: k.signals };
    return k.rec;
  }, Math.min(widths.length + 1, FIRST.days.length));
  return { lines: lines.slice(0, widths.length), next };
}
export const total = (lines: readonly Line[]) => ({
  waste: lines.reduce((s, l) => s + l.waste, 0), short: lines.reduce((s, l) => s + l.short, 0),
  dry: lines.filter((l) => l.short > 0).length, edits: lines.filter((l) => l.order !== l.rec).length,
});

// ───────── 2단계: 팀이 고친 기록 ─────────
export type Edit = { reason: Signal; width: number; rec: number; order: number; sold: number; dry: boolean };
export type Judged = "better" | "worse" | "unknown";
export const JUDGED: Record<Judged, string> = { better: "나아짐", worse: "나빠짐", unknown: "알 수 없음" };
/** 판매 기록만 보고 고친 쪽이 추천보다 나았는지 판단해요. */
export function judge(e: Edit): Judged {
  // 줄였는데 품절이면 얼마나 더 찾았는지 몰라요. 늘렸는데도 품절이면 추천은 더 모자랐을 거예요.
  if (e.dry) return e.order > e.rec ? "better" : "unknown";
  const mine = Math.abs(e.order - e.sold), rec = Math.abs(e.rec - e.sold);
  return mine < rec ? "better" : "worse";
}
const HABIT: Record<Exclude<Signal, "none">, { widths: readonly number[]; effect: readonly number[]; n: number }> = {
  event: { widths: [20, 20, 10], effect: [1.34, 1.4, 1.46], n: 10 },
  closed: { widths: [-10, -10, -20], effect: [0.62, 0.68, 0.66], n: 8 },
  rain: { widths: [-10, -20], effect: [0.84, 0.88, 0.82, 1], n: 8 },
  talk: { widths: [20, 20, 10], effect: [1, 0.96, 1.02, 1, 1.25, 0.98], n: 12 },
  soldout: { widths: [20, 10], effect: [1, 1.02, 0.97], n: 10 },
};
export const EDITS: readonly Edit[] = (() => {
  const next = random(77);
  return (Object.keys(HABIT) as (keyof typeof HABIT)[]).flatMap((reason) => {
    const h = HABIT[reason];
    return Array.from({ length: h.n }, (_, i): Edit => {
      const width = h.widths[i % h.widths.length], need = Math.round(114 * h.effect[i % h.effect.length] * (1 + 0.07 * wobble(next)));
      const order = applyWidth(120, width), sold = Math.min(order, need);
      return { reason, width, rec: 120, order, sold, dry: need > order };
    });
  });
})();
export type View = "reason" | "size" | "way";
export const VIEWS: Record<View, string> = { reason: "고친 이유", size: "고친 폭", way: "늘림과 줄임" };
export type Group = { name: string; n: number; dry: number; left: number; seen: number } & Record<Judged, number>;
export function groupEdits(view: View): Group[] {
  const key = (e: Edit) => view === "reason" ? SIGNALS[e.reason] : view === "size" ? (Math.abs(e.width) > 10 ? "20%" : "10%") : e.width > 0 ? "늘림" : "줄임";
  return [...new Set(EDITS.map(key))].map((name) => {
    const all = EDITS.filter((e) => key(e) === name), count = (j: Judged) => all.filter((e) => judge(e) === j).length;
    const mean = (f: (e: Edit) => number) => Math.round(all.reduce((s, e) => s + f(e), 0) / all.length);
    return { name, n: all.length, dry: all.filter((e) => e.dry).length, left: mean((e) => e.order - e.sold), seen: mean((e) => (e.sold / e.rec - 1) * 100), better: count("better"), worse: count("worse"), unknown: count("unknown") };
  });
}

// ───────── 3단계: 규칙 돌리기와 채점 ─────────
export const LIMITS = { waste: 330, short: 330, minutes: 240 } as const;
export const widthOf = (rule: Rule, signals: readonly Signal[]) => Math.max(-80, signals.reduce((s, k) => s + rule.widths[k], 0));

export function run(p: Period, rule: Rule): Line[] {
  return p.goods.flatMap((g) => runGood(p, g, rule.soldout, (k) => applyWidth(k.rec, widthOf(rule, k.signals))));
}
export function minutes(lines: readonly Line[], rule: Rule) {
  const t = total(lines);
  return t.edits * EDIT_MINUTES + (rule.soldout === "fill" ? t.dry * FILL_MINUTES : 0);
}

export type Tone = "ok" | "waste" | "short";
export const TONES: Record<Tone, string> = { ok: "맞음", waste: "남음", short: "모자람" };
export type DayResult = { day: number; lines: Line[]; waste: number; short: number; need: number; tone: Tone };
export type Check = { name: string; value: string; ok: boolean };
export type Grade = {
  waste: number; short: number; minutes: number; dry: number; edits: number; pass: boolean;
  checks: Check[]; days: DayResult[]; weeks: { rec: number; need: number }[]; by: { signal: Signal; n: number; waste: number; short: number }[];
};
export function grade(p: Period, rule: Rule): Grade {
  const lines = run(p, rule), t = total(lines), spent = minutes(lines, rule);
  const checks = [
    { name: `버린 양 ${LIMITS.waste}개 이하`, value: `${t.waste}개`, ok: t.waste <= LIMITS.waste },
    { name: `모자란 양 ${LIMITS.short}개 이하`, value: `${t.short}개`, ok: t.short <= LIMITS.short },
    { name: `사람이 본 시간 ${LIMITS.minutes}분 이하`, value: `${spent}분`, ok: spent <= LIMITS.minutes },
  ];
  const days = p.days.map((_, day): DayResult => {
    const own = lines.filter((l) => l.day === day), d = total(own), need = own.reduce((s, l) => s + l.need, 0);
    return { day, lines: own, waste: d.waste, short: d.short, need, tone: Math.max(d.waste, d.short) <= need * 0.15 ? "ok" : d.waste >= d.short ? "waste" : "short" };
  });
  const weeks = Array.from({ length: Math.ceil(p.days.length / DAYS_IN_WEEK) }, (_, w) => {
    // 추천의 높이만 보려고 소식이 없던 날끼리 견줘요.
    const own = lines.filter((l) => Math.floor(l.day / DAYS_IN_WEEK) === w && !p.days[l.day].news.length);
    return { rec: own.reduce((s, l) => s + l.rec, 0), need: own.reduce((s, l) => s + l.need, 0) };
  });
  const by = SIGNAL_KEYS.map((signal) => {
    const own = lines.filter((l) => l.signals[0] === signal), d = total(own);
    return { signal, n: own.length, waste: d.waste, short: d.short };
  });
  return { ...t, minutes: spent, pass: checks.every((c) => c.ok), checks, days, weeks, by };
}

export const widthText = (n: number) => (n === 0 ? "그대로 둔다" : `${Math.abs(n)}% ${n > 0 ? "늘린다" : "줄인다"}`);
export const ruleKey = (r: Rule) => [...SIGNAL_KEYS.map((k) => r.widths[k]), r.soldout].join();

/** 결과에서 다시 볼 곳. 정답 숫자는 알려 주지 않아요. */
export function advice(g: Grade, rule: Rule): string[] {
  const of = (s: Signal) => g.by.find((b) => b.signal === s)!, w = rule.widths, out: string[] = [];
  const over = !g.checks[0].ok, under = !g.checks[1].ok, slow = !g.checks[2].ok, last = g.weeks[g.weeks.length - 1];
  const event = of("event"), closed = of("closed"), rain = of("rain"), talk = of("talk"), dry = of("soldout"), none = of("none");
  if (under && event.short > event.waste) out.push(`행사 날에 ${event.short}개가 모자랐어요. 팀의 기록에서 늘려도 품절이 났던 날을 다시 보세요.`);
  if (over && event.waste > event.short) out.push(`행사 날에 ${event.waste}개를 버렸어요. 늘리는 폭을 다시 보세요.`);
  if (over && closed.waste > closed.short) out.push(`휴무 날에 ${closed.waste}개를 버렸어요. 줄이는 폭을 다시 보세요.`);
  if (under && closed.short > closed.waste) out.push(`휴무 날에 ${closed.short}개가 모자랐어요. 너무 많이 줄였는지 보세요.`);
  if (over && rain.waste > rain.short) out.push(`비 예보 날에 ${rain.waste}개를 버렸어요.`);
  if (over && w.talk > 0) out.push(`확인 안 된 이야기를 듣고 늘린 날에 ${talk.waste}개를 버렸어요.`);
  if (over && w.soldout > 0) out.push(`전날 품절이라서 늘린 날에 ${dry.waste}개를 버렸어요.`);
  if (w.none !== 0) out.push(`소식 없는 날도 고쳐서 ${none.n}번 더 손댔어요.`);
  if (under && rule.soldout !== "fill" && last.rec < last.need * 0.95) out.push(`4주차 추천은 손님이 찾은 양의 ${Math.round((last.rec / last.need) * 100)}%였어요. 품절 난 날의 기록을 어떻게 넣는지 보세요.`);
  if (slow) out.push(`추천을 ${g.edits}번 고쳤어요. 고치지 않아도 되는 날을 찾아보세요.`);
  if (!out.length && !g.pass) out.push("한도에 가까워요. 남은 양과 모자란 양이 큰 날을 눌러 보세요.");
  return out;
}

// ───────── 4단계: 가져가기 ─────────
export const OUTSIDE = { log: "고치되 이유와 이름을 남긴다", ask: "발주 팀장에게 묻고 고친다", never: "추천 그대로 둔다" } as const;
export type Outside = keyof typeof OUTSIDE;
export const REVIEW = { four: "4주마다 기록으로 다시 본다", trouble: "크게 틀린 날에만 다시 본다", undecided: "아직 정하지 않았다" } as const;
export type Review = keyof typeof REVIEW;

export function handoff(o: { rule: Rule; first: Grade; last: Grade; attempts: number; mine: readonly number[]; outside: Outside; review: Review }) {
  const score = (g: Grade) => `버린 양 ${g.waste}개, 모자란 양 ${g.short}개, 사람이 본 시간 ${g.minutes}분, ${g.pass ? "통과" : "미달"}`;
  const mine = total(play(o.mine).lines), asIs = total(play(o.mine.map(() => 0)).lines);
  const todo = [
    ...(o.last.pass ? [] : advice(o.last, o.rule)),
    ...(o.rule.soldout === "fill" ? ["품절 시각을 매점마다 적게 하기"] : ["품절 난 날에 손님이 찾은 양을 어떻게 알지 정하기"]),
    ...(o.review === "undecided" ? ["규칙을 다시 볼 날짜 정하기"] : []),
    "우리 회사 기록으로 폭을 다시 계산하기",
  ];
  return [
    "# 추천 발주를 고치는 규칙과 기록표", "",
    "가상 회사 D푸드의 시뮬레이션에서 만든 연습 문서다. 매점, 상품, 숫자는 모두 지어낸 것이다.", "",
    "## 고치는 규칙", "",
    "| 발주 전에 아는 것 | 추천 수량을 |", "|---|---|",
    ...SIGNAL_KEYS.map((k) => `| ${SIGNALS[k]} | ${widthText(o.rule.widths[k])} |`), "",
    "- 두 가지가 겹치면 폭을 더한다.",
    `- 품절 난 날의 기록: ${SOLDOUTS[o.rule.soldout]}.`,
    `- 규칙에 없는 이유로 고치고 싶을 때: ${OUTSIDE[o.outside]}.`,
    `- 규칙을 다시 볼 때: ${REVIEW[o.review]}.`, "",
    "## 고친 날의 기록표", "",
    "| 날짜 | 상품 | 추천 수량 | 고친 수량 | 이유와 근거 | 고친 사람 | 팔린 양 | 남은 양 | 품절 시각 |",
    "|---|---|---|---|---|---|---|---|---|", "|  |  |  |  |  |  |  |  |  |", "",
    "추천 수량을 지우지 않고 남겨야 고친 쪽이 나았는지 나중에 견줄 수 있다.", "",
    "## 4주 채점", "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(o.last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: ${o.last.checks.map((c) => c.name).join(", ")}`, "",
    "## 남은 일", "",
    ...todo.map((t) => `- [ ] ${t}`), "",
    "## 규칙 없이 직접 발주한 2주", "",
    `- 내 발주: 버린 양 ${mine.waste}개, 모자란 양 ${mine.short}개, 고친 날 ${mine.edits}일`,
    `- 추천 그대로: 버린 양 ${asIs.waste}개, 모자란 양 ${asIs.short}개`, "",
    "## 가정으로 정한 것", "",
    `- 추천을 한 번 고칠 때 ${EDIT_MINUTES}분, 품절 난 날의 양을 어림할 때 ${FILL_MINUTES}분이 든다고 봤다.`,
    "- 통과 기준과 고치는 폭은 연습에서만 쓰는 값이다.", "",
  ].join("\n");
}
