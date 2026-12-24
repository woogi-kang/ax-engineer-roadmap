// "검수 서류에 서명하기 전에" 시뮬레이션(/ax/sim/acceptance/)의 납품본과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-acceptance.test.mjs)가 같은 함수를 써요. 회사, 공급사, 납품본은 모두 지어낸 것이에요.
// 납품본마다 진짜 함수가 있어요. 어느 시험이 어느 고장을 잡는지는 적어 두지 않고, 돌려 본 결과로만 정해요.

// ───────── 작업일보 한 건 ─────────
/** 시각은 0시부터 센 분이에요. */
export type Entry = { made: number; bad: number; start: number; end: number };
export const THEN = { none: "화면만 보기", reopen: "껐다 켜기", file: "내보내기" } as const;
export type Then = keyof typeof THEN;
/** 시험 한 줄. 값을 저장해 화면을 보고, 정했으면 껐다 켜거나 내보내기까지 해요. */
export type Test = Entry & { then: Then };

export const MAX_TESTS = 8;
export const MAX_QTY = 99999;
export const WARN_AT = 5;
const DAY = 1440;
export const TIMES: readonly number[] = Array.from({ length: 48 }, (_, i) => i * 30);
const at = (hour: number, min = 0) => hour * 60 + min;
export const clock = (t: number) => `${String(Math.floor(t / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
export const comma = (n: number) => String(n).replace(/\B(?=(\d{3})+$)/g, ",");

export const SPEC = [
  "불량률(%)은 불량 수량 ÷ 생산 수량 × 100이에요.",
  "시간당 생산량은 생산 수량 ÷ 일한 시간이에요. 30분은 0.5시간으로 세고, 쉬는 시간은 빼지 않아요.",
  "끝 시각이 시작 시각보다 이르면 다음 날 끝난 작업이에요.",
  `불량률이 ${WARN_AT}% 이상이면 경고를 띄워요.`,
  `생산 수량은 0부터 ${comma(MAX_QTY)}까지 넣어요. 생산이 0이면 불량률도 0이에요.`,
  "저장한 일보는 껐다 켜도 모두 남아요. 내보낸 파일에도 모두 들어 있어요.",
] as const;

// ───────── 입력 칸 ─────────
export type Form = { made: string; bad: string; start: number; end: number; then: Then };
export const toForm = (t: Entry & { then?: Then }): Form => ({ made: String(t.made), bad: String(t.bad), start: t.start, end: t.end, then: t.then ?? "none" });
/** 입력 칸의 글자를 시험 한 줄로 바꿔요. 넣을 수 없는 값이면 까닭을 돌려줘요. */
export function parse(f: Form): { test: Test; error: null } | { test: null; error: string } {
  const no = (error: string) => ({ test: null, error });
  if (!/^\d+$/.test(f.made) || !/^\d+$/.test(f.bad)) return no("생산 수량과 불량 수량을 숫자로 넣어 주세요.");
  const made = Number(f.made), bad = Number(f.bad);
  if (made > MAX_QTY) return no(`생산 수량은 ${comma(MAX_QTY)}까지 넣어요.`);
  if (bad > made) return no("불량 수량이 생산 수량보다 많아요.");
  if (f.start === f.end) return no("시작과 끝 시각을 다르게 골라 주세요.");
  return { test: { made, bad, start: f.start, end: f.end, then: f.then }, error: null };
}

// ───────── 프로그램 ─────────
/** 프로그램 화면에 나온 글자 그대로예요. */
export type Shown = { rate: string; speed: string; warn: boolean };
export type Program = {
  /** 값을 넣었을 때 보이는 결과. null이면 화면이 비어 버린 거예요. before는 바로 앞에 보이던 결과예요. */
  read: (e: Entry, before: Shown | null) => Shown | null;
  /** 껐다 켠 뒤에 남아 있는 일보 */
  reopen: (saved: readonly Entry[]) => Entry[];
  /** 내보낸 파일의 줄. 첫 줄은 칸 이름이에요. */
  file: (saved: readonly Entry[]) => string[];
};

type Round = (n: number) => number;
/** num ÷ den을 소수 digits자리 글자로 바꿔요. */
const text = (num: number, den: number, digits = 1, round: Round = Math.round) => (den ? round((num * 10 ** digits) / den) / 10 ** digits : 0).toFixed(digits);
const minutes = (e: Entry) => (e.end < e.start ? e.end + DAY : e.end) - e.start;
const rate = (e: Entry, digits?: number, round?: Round) => text(e.bad * 100, e.made, digits, round);
const speed = (made: number, min: number, digits?: number, round?: Round) => text(made * 60, min, digits, round);
const over = (e: Entry) => e.made > 0 && e.bad * 100 >= WARN_AT * e.made;

const HEAD = "생산,불량,시작,끝";
const fileLine = (e: Entry) => [e.made, e.bad, clock(e.start), clock(e.end)].join(",");

/** 요구서대로 만든 프로그램. 채점할 때 맞는 값도 여기서 나와요. */
export const RIGHT: Program = {
  read: (e) => ({ rate: rate(e), speed: speed(e.made, minutes(e)), warn: over(e) }),
  reopen: (saved) => [...saved],
  file: (saved) => [HEAD, ...saved.map(fileLine)],
};
const calc = (read: (e: Entry, before: Shown | null, right: Shown) => Shown | null): Program => ({ ...RIGHT, read: (e, before) => read(e, before, RIGHT.read(e, null)!) });

/** 공급사가 준 시연 값 */
export const DEMO: readonly Test[] = [
  { made: 160, bad: 4, start: at(8), end: at(16), then: "none" },
  { made: 200, bad: 20, start: at(9), end: at(14), then: "none" },
];
const sameEntry = (a: Entry, b: Entry) => a.made === b.made && a.bad === b.bad && a.start === b.start && a.end === b.end;

// 오늘 납품된 프로그램에 든 고장 두 개. 하나씩 따로도 돌려서 몇 개를 찾았는지 세요.
const backwards = calc((e, _, r) => ({ ...r, speed: speed(e.made, e.end - e.start) }));
const forgets: Program = { ...RIGHT, reopen: () => [] };
export const TODAY: Program = { ...backwards, reopen: forgets.reopen };

export type Practice = { id: string; name: string; program: Program; faults: readonly Program[] };
const byCount = calc((e, _, r) => ({ ...r, warn: e.bad >= WARN_AT }));
export const PRACTICE: readonly Practice[] = [
  { id: "a", name: "오늘 납품된 것", program: TODAY, faults: [backwards, forgets] },
  { id: "b", name: "연습 납품본 둘", program: calc((e, _, r) => ({ ...r, rate: rate(e, 3), speed: speed(e.made, minutes(e), 3) })), faults: [] },
  { id: "c", name: "연습 납품본 셋", program: byCount, faults: [byCount] },
];

/** 채점에만 쓰는 납품본. 채점하기 전에는 화면에 제목도 보여 주지 않아요. */
export type Delivery = { id: string; title: string; broken: boolean; program: Program; note: string };
export const HIDDEN: readonly Delivery[] = [
  {
    id: "1", title: "요구서대로 만든 납품본", broken: false, program: RIGHT,
    note: "아무 문제가 없는 납품본도 있어요. 시험표는 이런 납품본을 그냥 보내 줘야 해요.",
  },
  {
    id: "2", title: "자정을 넘긴 시간을 거꾸로 셈", broken: true,
    program: calc((e, _, r) => ({ ...r, speed: speed(e.made, Math.abs(e.end - e.start)) })),
    note: "22시부터 다음 날 6시까지는 8시간인데 16시간으로 세요. 개발자가 음수만 막고 날짜가 바뀌는 것은 생각하지 못했어요.",
  },
  {
    id: "3", title: "천 개부터 쉼표 앞만 읽음", broken: true,
    program: calc((e) => RIGHT.read({ ...e, made: parseInt(comma(e.made), 10), bad: parseInt(comma(e.bad), 10) }, null)),
    note: "화면이 1,200으로 보여 준 글자를 다시 읽다가 쉼표에서 멈춰 1로 계산해요. 작은 수로만 시험하면 만든 사람도 몰라요.",
  },
  {
    id: "4", title: "소수 둘째 자리까지 보여 줌", broken: false,
    program: calc((e, _, r) => ({ ...r, rate: rate(e, 2), speed: speed(e.made, minutes(e), 2) })),
    note: "계산은 맞고 보여 주는 자리만 달라요. 요구서에 소수 자리를 적지 않았으니 이 연습에서는 고장으로 보지 않아요.",
  },
  {
    id: "5", title: "딱 5%에서 경고가 울리지 않음", broken: true,
    program: calc((e, _, r) => ({ ...r, warn: e.bad * 100 > WARN_AT * e.made })),
    note: "‘이상’을 ‘초과’로 만들었어요. 4%나 6%를 넣으면 맞게 나와서, 기준과 똑같은 값을 넣어야 보여요.",
  },
  {
    id: "6", title: "생산이 0이면 빈 화면이 나옴", broken: true,
    program: calc((e, _, r) => (e.made === 0 ? null : r)),
    note: "설비를 점검한 날처럼 하나도 만들지 않은 날도 일보는 써요. 0으로 나누다가 프로그램이 멈췄어요.",
  },
  {
    id: "7", title: "어떤 값을 넣어도 시연 결과가 나옴", broken: true,
    program: calc((e) => RIGHT.read(DEMO.find((d) => sameEntry(d, e)) ?? DEMO[0], null)),
    note: "시연용으로 만든 화면이 그대로 들어왔어요. 계산하는 부분이 아직 없어서 어떤 값을 넣어도 첫 시연 결과가 나와요.",
  },
  {
    id: "8", title: "내보낸 파일에 칸 이름만 있음", broken: true,
    program: { ...RIGHT, file: () => [HEAD] },
    note: "파일은 만들어지고 ‘내보냈어요’라는 말도 나와요. 파일을 열어 봐야 비어 있는 것을 알아요.",
  },
  {
    id: "9", title: "시간당 생산량을 정수로 보여 줌", broken: false,
    program: calc((e, _, r) => ({ ...r, speed: speed(e.made, minutes(e), 0) })),
    note: "반올림한 정수라 요구서대로 계산한 값과 0.5까지 벌어질 수 있어요. 소수까지 필요했다면 요구서에 적어야 했어요.",
  },
  {
    id: "10", title: "불량이 0이면 앞 결과가 남음", broken: true,
    program: calc((e, before, r) => (e.bad === 0 ? { ...r, rate: before?.rate ?? r.rate, warn: before?.warn ?? r.warn } : r)),
    note: "불량이 0이면 계산을 건너뛰어요. 그래서 바로 앞 일보의 불량률이 그대로 보여요. 첫 줄에 0을 넣으면 멀쩡해 보여서 순서도 시험이에요.",
  },
  {
    id: "11", title: "30분을 버리고 셈", broken: true,
    program: calc((e, _, r) => ({ ...r, speed: speed(e.made, minutes({ ...e, start: e.start - (e.start % 60), end: e.end - (e.end % 60) })) })),
    note: "16시 30분을 16시로 읽어요. 시작과 끝이 모두 정각이면 맞게 나와요.",
  },
  {
    id: "12", title: "소수 둘째 자리부터 버림", broken: false,
    program: calc((e, _, r) => ({ ...r, rate: rate(e, 1, Math.floor), speed: speed(e.made, minutes(e), 1, Math.floor) })),
    note: "반올림하지 않고 버려서 0.1쯤 작게 나와요. 요구서에 어느 쪽으로 할지 적지 않았으니 이 연습에서는 고장으로 보지 않아요.",
  },
  {
    id: "13", title: "여덟 시간이 넘으면 한 시간을 뺌", broken: true,
    program: calc((e, _, r) => ({ ...r, speed: speed(e.made, minutes(e) > 480 ? minutes(e) - 60 : minutes(e)) })),
    note: "공급사가 쉬는 시간을 빼 주면 더 좋겠다고 생각했어요. 요구서에는 빼지 않는다고 적혀 있어서, 물어봤다면 생기지 않았을 고장이에요.",
  },
  {
    id: "14", title: "껐다 켜면 마지막 일보만 남음", broken: true,
    program: { ...RIGHT, reopen: (saved) => saved.slice(-1) },
    note: "저장할 때마다 앞 일보를 덮어써요. 한 건만 저장하고 껐다 켜면 멀쩡해 보여요. 두 건이 쌓인 뒤에 꺼 봐야 해요.",
  },
];

// ───────── 눌러 보기와 시험 돌리기 ─────────
export type Session = { saved: Entry[]; shown: Shown | null; blank: boolean; file: string[] | null };
export const OPENED: Session = { saved: [], shown: null, blank: false, file: null };
export function save(p: Program, s: Session, e: Entry): Session {
  const shown = p.read(e, s.shown);
  return shown ? { saved: [...s.saved, e], shown, blank: false, file: null } : { ...s, shown: null, blank: true, file: null };
}
export const reopen = (p: Program, s: Session): Session => ({ ...OPENED, saved: p.reopen(s.saved) });
/** 시험 줄을 미리 넣어 둔 상태. 채점 뒤에 고장 직전부터 눌러 볼 때 써요. */
export const replay = (p: Program, tests: readonly Test[]): Session => tests.reduce((s, t) => (t.then === "reopen" ? reopen(p, save(p, s, t)) : save(p, s, t)), OPENED);
export const exportFile = (p: Program, s: Session): Session => ({ ...s, file: p.file(s.saved) });

// "0"처럼 정수로 읽히는 이름은 객체에서 앞으로 밀려요. 화면 순서를 지키려고 모두 소수로 적어요.
export const TOLERANCES = { "0.0": "똑같아야 맞음", "0.1": "0.1까지 맞음", "0.5": "0.5까지 맞음", "5.0": "5까지 맞음" } as const;
export type Tolerance = keyof typeof TOLERANCES;
const near = (a: string, b: string, tol: Tolerance) => Math.round(Math.abs(Number(a) - Number(b)) * 1000) <= Math.round(Number(tol) * 1000);

export type Line = { test: Test; want: Shown; got: Shown | null; kept: { want: number; got: number } | null; misses: string[] };
/** 시험표를 위에서부터 차례로 돌려요. 앞줄에서 저장한 일보는 다음 줄에도 남아 있어요. */
export function run(p: Program, tests: readonly Test[], tol: Tolerance): Line[] {
  let s = OPENED;
  const all: Entry[] = [];
  return tests.map((test) => {
    s = save(p, s, test);
    all.push(test);
    const want = RIGHT.read(test, null)!, got = s.shown;
    const misses = got
      ? [!near(got.rate, want.rate, tol) && "불량률", !near(got.speed, want.speed, tol) && "시간당 생산량", got.warn !== want.warn && "경고"].filter((m): m is string => typeof m === "string")
      : ["빈 화면"];
    let kept: Line["kept"] = null;
    if (test.then !== "none") {
      let left: string[];
      if (test.then === "reopen") {
        s = reopen(p, s);
        left = s.saved.map(fileLine);
      } else left = p.file(s.saved).slice(1);
      kept = { want: all.length, got: left.length };
      if (left.join("\n") !== all.map(fileLine).join("\n")) misses.push(test.then === "reopen" ? "껐다 켠 뒤 일보" : "내보낸 파일");
    }
    return { test, want, got, kept, misses };
  });
}
/** 한 줄이라도 어긋나면 돌려보내요. */
export const returned = (lines: readonly Line[]) => lines.some((l) => l.misses.length > 0);

export function rehearse(p: Practice, tests: readonly Test[], tol: Tolerance) {
  const lines = run(p.program, tests, tol), back = returned(lines);
  const found = p.faults.filter((f) => returned(run(f, tests, tol))).length;
  const truth = p.faults.length ? `숨은 고장 ${p.faults.length}개 중 ${found}개 찾음` : back ? "멀쩡한데 걸렸어요" : "실제로 멀쩡해요";
  return { lines, back, found, truth, good: p.faults.length ? found === p.faults.length : !back };
}

// ───────── 글로 바꾸기 ─────────
export const valueText = (t: Entry) => `${comma(t.made)}개 중 불량 ${comma(t.bad)}개, ${clock(t.start)}부터 ${t.end < t.start ? "다음 날 " : ""}${clock(t.end)}까지`;
export const shownText = (s: Shown | null) => (s ? `불량률 ${s.rate}%, 시간당 ${s.speed}개, ${s.warn ? "경고 뜸" : "경고 없음"}` : "빈 화면");
const keptText = (l: Line, n: number) => (l.kept ? `, ${l.test.then === "reopen" ? "껐다 켠 뒤" : "파일에"} 일보 ${n}건` : "");
export const wantText = (l: Line) => shownText(l.want) + keptText(l, l.kept?.want ?? 0);
export const gotText = (l: Line) => shownText(l.got) + keptText(l, l.kept?.got ?? 0);

/** 첫 화면에서 정한 뒤에 보여 주는 현장의 나흘. 오늘 납품된 프로그램에 그대로 돌려요. */
export const FIELD: readonly Test[] = [
  { made: 320, bad: 8, start: at(8), end: at(16), then: "none" },
  { made: 240, bad: 6, start: at(22), end: at(6), then: "none" },
  { made: 280, bad: 7, start: at(8), end: at(18), then: "reopen" },
];

/** 첫 화면에서 시연 값 말고 직접 넣어 본 값과, 그중 요구서와 다른 결과가 나온 수 */
export function tried(log: readonly Entry[]): { own: number; odd: number } {
  const own = run(TODAY, log.map((e) => ({ ...e, then: "none" as const })), "0.5").filter((l) => !DEMO.some((d) => sameEntry(d, l.test)));
  return { own: own.length, odd: own.filter((l) => l.misses.length > 0).length };
}

// ───────── 채점 ─────────
export const WRONG_LIMIT = 1;
export type Tone = "ok" | "wrong" | "never";
export type Row = { id: string; title: string; tone: Tone; delivery: Delivery; lines: Line[]; caught: number; why: string };
export type Grade = { rows: Row[]; never: number; wrong: number; tests: number; pass: boolean };

export function grade(tests: readonly Test[], tol: Tolerance): Grade {
  const rows = HIDDEN.map((d): Row => {
    const lines = run(d.program, tests, tol);
    const caught = lines.findIndex((l) => l.misses.length > 0);
    const back = caught >= 0;
    const tone: Tone = back === d.broken ? "ok" : back ? "wrong" : "never";
    const spot = back ? `내 시험표 ${caught + 1}번 줄에서 어긋나 돌려보냈어요(${lines[caught].misses.join(", ")}).` : "";
    const why = d.broken
      ? back ? spot : `내 시험표 ${tests.length}줄을 모두 통과해서 고장 난 채로 서명했어요. 아래 값을 넣으면 고장이 드러나요.`
      : back ? `${spot} 하지만 계산은 맞고 보여 주는 방식만 달라요.` : "시험을 모두 통과했고, 실제로도 멀쩡해요.";
    return { id: d.id, title: d.title, tone, delivery: d, lines, caught, why };
  });
  const count = (t: Tone) => rows.filter((r) => r.tone === t).length;
  const never = count("never"), wrong = count("wrong");
  return { rows, never, wrong, tests: tests.length, pass: never === 0 && wrong <= WRONG_LIMIT && tests.length > 0 && tests.length <= MAX_TESTS };
}

const plain: Test = { made: 240, bad: 6, start: at(8), end: at(16), then: "none" };
/** 놓친 고장을 보여 줄 때 차례로 넣어 보는 값. 어떤 고장을 드러내는지는 돌려 봐야 알아요. */
const PROBES: readonly (readonly Test[])[] = [
  [plain],
  [{ ...plain, made: 0, bad: 0 }],
  [{ ...plain, bad: 12 }],
  [{ ...plain, start: at(22), end: at(6) }],
  [{ ...plain, made: 1200, bad: 24 }],
  [{ ...plain, end: at(18) }],
  [{ ...plain, start: at(8), end: at(12, 30) }],
  [plain, { ...plain, bad: 0 }],
  [{ ...plain, then: "file" }],
  [plain, { ...plain, made: 300, then: "reopen" }],
];
/** 고장이 드러나는 가장 앞의 값을 찾아 그 결과를 돌려줘요. 멀쩡하면 null이에요. */
export function reveal(p: Program): Line[] | null {
  return PROBES.map((tests) => run(p, tests, "0.5")).find(returned) ?? null;
}

/** 채점표에서 견줄 두 시험표. 모두 화면에서 만들 수 있어요. */
export const PLAIN_TABLE: readonly Test[] = [
  ...DEMO, plain,
  { made: 300, bad: 9, start: at(8), end: at(16), then: "none" },
  { made: 180, bad: 3, start: at(9), end: at(15), then: "none" },
  { made: 420, bad: 12, start: at(10), end: at(17), then: "none" },
  { made: 250, bad: 5, start: at(8), end: at(13), then: "none" },
  { made: 360, bad: 30, start: at(8), end: at(16), then: "none" },
];

// ───────── 처음 판단과 인수 목록 ─────────
export const SIGN = { sign: "서명한다", hold: "서명을 미루고 더 확인한다", back: "돌려보낸다" } as const;
export type Sign = keyof typeof SIGN;

export const ITEMS = [
  { id: "source", title: "소스", desc: "프로그램을 만들 때 쓴 원본이에요. 다른 업체가 고치려면 있어야 해요." },
  { id: "admin", title: "관리자 비밀번호", desc: "경고 기준 같은 설정을 바꾸는 화면에 들어갈 때 써요." },
  { id: "data", title: "데이터 내보내기", desc: "일보 전체를 달마다 파일로 꺼내 다른 컴퓨터에 두는 일을 함께 해 봐요." },
  { id: "guide", title: "설정 문서", desc: "새 컴퓨터에 설치하는 순서와 설정값이 적혀 있어요." },
] as const;
export type Item = (typeof ITEMS)[number]["id"];
export const MAX_ITEMS = 2;

export type After = "fixed" | "paid" | "stuck";
export const AFTER: Record<After, string> = { fixed: "직접 고침", paid: "돈 들여 고침", stuck: "못 고침" };
export type Later = { when: string; name: string; what: string; after: After; how: string };
/** 받아 둔 것에 따라 여섯 달 동안 고칠 수 있는 일이 달라져요. */
export function sixMonths(items: readonly Item[], last: Grade): Later[] {
  const has = (i: Item) => items.includes(i);
  const missed = last.rows.find((r) => r.tone === "never");
  const pick = (when: string, name: string, what: string, own: string | false, paid: string | false, stuck: string): Later =>
    own ? { when, name, what, after: "fixed", how: own } : paid ? { when, name, what, after: "paid", how: paid } : { when, name, what, after: "stuck", how: stuck };
  return [
    pick("두 달 뒤", "경고 기준 바꾸기", "거래처가 경고 기준을 5%에서 3%로 낮춰 달라고 해요.",
      has("admin") && "관리자 화면에 들어가 숫자를 바꿨어요.",
      has("source") && "비밀번호가 없어서 새 업체가 소스를 고쳤어요.",
      "설정 화면이 있는데 들어갈 비밀번호를 몰라요. 경고가 뜨지 않는 일보를 사람이 다시 봐요."),
    pick("넉 달 뒤", missed ? "놓친 고장 고치기" : "설비 번호 칸 더하기", missed ? `채점에서 놓친 고장이 현장에서 나왔어요(${missed.title}).` : "일보에 설비 번호 칸을 더해야 해요.",
      false,
      has("source") && "새 업체에 소스를 넘겨 고쳤어요.",
      "새 업체는 소스가 없으면 처음부터 다시 만들어야 한대요."),
    pick("여섯 달 뒤", "새 컴퓨터에 다시 설치하기", "사무실 컴퓨터가 켜지지 않아서 새 컴퓨터에 다시 설치해야 해요.",
      has("guide") && "설정 문서를 보고 다시 설치했어요.",
      has("source") && "새 업체가 소스를 보고 설치하는 순서부터 알아냈어요.",
      "설치하는 순서를 아는 사람이 없어요. 종이 일보로 돌아갔어요."),
    pick("같은 날", "지난 일보 되살리기", "그 컴퓨터에 여섯 달 치 일보가 들어 있었어요.",
      has("data") && "지난달에 꺼내 둔 파일로 되살렸어요. 이번 달 것만 다시 적으면 돼요.",
      false,
      "꺼내 둔 파일이 없어서 지난 일보를 되찾지 못했어요."),
  ];
}

// ───────── 가져가는 문서 ─────────
const scoreText = (g: Grade) => `고장 난 납품본에 서명 ${g.never}개, 멀쩡한 납품본을 돌려보냄 ${g.wrong}개, 시험 ${g.tests}줄`;

export function handoff(o: { sign: Sign; tests: readonly Test[]; tol: Tolerance; first: Grade; last: Grade; attempts: number; items: readonly Item[] }): string {
  const events = sixMonths(o.items, o.last);
  const missed = o.last.rows.filter((r) => r.tone === "never"), blamed = o.last.rows.filter((r) => r.tone === "wrong");
  const left = ITEMS.filter((i) => !o.items.includes(i.id));
  const todo = [
    ...missed.map((r) => `‘${r.title}’ 고장을 드러내는 시험 더하기. 예: ${reveal(r.delivery.program)!.map((l) => `${valueText(l.test)} (${THEN[l.test.then]})`).join(" 다음에 ")}`),
    o.last.wrong > WRONG_LIMIT && `허용 차이 다시 정하기. 멀쩡한데 돌려보낸 납품본: ${blamed.map((r) => r.title).join(", ")}`,
    ...left.map((i) => `받지 못한 ‘${i.title}’: 언제 받을지 공급사와 문서로 정하기`),
    "요구서에 소수 몇째 자리까지 보여 줄지, 반올림할지 버릴지 적기",
    "실제 작업일보에서 야간 작업, 쉰 날, 가장 많이 만든 날을 골라 시험 값 바꾸기",
    "고장이 났을 때 연락할 사람과 공급사가 연락되지 않을 때 맡길 곳 정하기",
  ].filter((t): t is string => typeof t === "string");
  return [
    "# 작업일보 프로그램 검수 시험표와 인수 목록 (연습)",
    "",
    "가상 회사 E금속의 시뮬레이션에서 만든 연습 문서다. 회사, 공급사, 납품본, 숫자는 모두 지어낸 것이다.",
    "",
    "## 검수 시험표",
    "",
    "위에서부터 차례로 넣는다. 앞줄에서 저장한 일보는 지우지 않고 다음 줄로 넘어간다.",
    "",
    "| 줄 | 넣을 값 | 이어서 할 일 | 요구서대로 계산한 값 |",
    "| --- | --- | --- | --- |",
    ...run(RIGHT, o.tests, "0.0").map((l, i) => `| ${i + 1} | ${valueText(l.test)} | ${THEN[l.test.then]} | ${wantText(l)} |`),
    "",
    `- 불량률과 시간당 생산량의 허용 차이: ${Number(o.tol) ? `${Number(o.tol)}까지 맞는 것으로 본다` : "두지 않는다. 똑같아야 맞는 것으로 본다"}`,
    "- 한 줄이라도 어긋나면 서명하지 않고 돌려보낸다.",
    "- 고쳐서 다시 온 납품본은 첫 줄부터 모두 다시 돌린다.",
    "",
    "## 인수 목록",
    "",
    ...ITEMS.map((i) => `- [${o.items.includes(i.id) ? "x" : " "}] ${i.title}${o.items.includes(i.id) ? ": 서명하는 날 받아서 함께 열어 봤다" : ": 아직 받지 못했다"}`),
    "",
    "여섯 달 뒤를 따라가 본 결과다.",
    "",
    ...events.map((e) => `- ${e.when}, ${e.name}: ${AFTER[e.after]}`),
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 고장 난 납품본에 서명 0개, 멀쩡한 납품본을 돌려보냄 ${WRONG_LIMIT}개 이하, 시험 ${MAX_TESTS}줄 이하. 결과는 ${o.last.pass ? "통과" : "미달"}`,
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 처음 판단",
    "",
    `- 납품된 화면을 눌러 보고 내린 판단: ${SIGN[o.sign]}`,
    "- 그 프로그램에는 고장이 두 개 있었다. 자정을 넘긴 작업의 시간당 생산량이 음수로 나왔고, 껐다 켜면 일보가 사라졌다.",
    "",
  ].join("\n");
}
